"""Build the Chronicle characters, clips and props offline from versioned inputs."""
from __future__ import annotations

import argparse
import gc
import json
from pathlib import Path
import time

from kit import HERE, OUTPUT, check_sources, digest, export_json
from costume import SWATCHES, read_cast, make_outfit, clothe
from gltf import Model
from performance import clips, fit_handles, sockets
import presentation
import forearm
import face_shape
import gaze
import fittings
import staff
import drill
import carry
import charge
import defence
import catch_bowl
import exchange
import post
import lookouts
import watch_motion
from packet import PACKETS
from props import PROPS, build_prop
from purses import PURSES
from viewmodel import FirstPerson


def build_character(key, spec, recipe=None, folder=OUTPUT, courier=False, face=None):
    outfit = make_outfit(key, spec)
    model = Model(key,folder)
    forearm.equip(outfit)
    fit_handles(outfit)
    slots = sockets(outfit.rig)
    presentation.equip(outfit,slots)
    if key=='petros':
        charge.equip(outfit,slots)
    if key in lookouts.ROLES:
        watch_motion.equip(outfit,slots)
    item = post.slot(outfit.rig) if courier and key=='player' else None
    if item is not None:
        slots['item'] = item
    model.skin(outfit.rig, slots)
    hands = FirstPerson(outfit,folder,item) if key == 'player' else None
    profile = face_shape.profile(outfit,face if face is not None else face_shape.read()[key])
    clothe(outfit, model, spec, hands, profile)
    clips(outfit, spec, model, hands)
    presentation.clips(outfit,model)
    staff.clips(outfit,spec,model,hands)
    drill.clips(outfit,model,hands)
    carry.clips(outfit,spec,model,hands)
    defence.clips(outfit,model,hands)
    if key=='petros':
        charge.clips(outfit,model)
    if key=='leon':
        catch_bowl.clips(outfit,model)
    if courier:
        post.clips(outfit,model,hands)
        if key=='zoe':
            import haul
            haul.animate(outfit,model)
        if key=='player':
            import catch_player
            catch_player.clips(outfit,model,hands)
    if key in lookouts.ROLES:
        watch_motion.clips(outfit,model)
    swatches = {label:spec[label] for label in SWATCHES}
    item = model.save(kind='actor', height=spec['height'], name=spec['name'], trade=spec['trade'],
                      swatches=swatches, face=profile, gaze={'version':gaze.VERSION},
                      sockets=list(slots), appearance=digest(
                          json.dumps(spec, sort_keys=True, ensure_ascii=False).encode('utf8')))
    result = {key:item}
    if hands:
        result['player_view'] = hands.save(item['appearance'],swatches)
        result.update(fittings.garments(outfit,hands,recipe or fittings.read(),item['appearance']))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cast', type=Path, default=HERE/'cast.json',
                        help='Use an edited copy of cast.json for this build')
    parser.add_argument('--only', nargs='+', help='Space-separated IDs to rebuild, e.g. anna staff')
    parser.add_argument('--fittings',type=Path,default=HERE/'fittings.json',
                        help='Use a copy of fittings.json for player equipment')
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--faces',type=Path,help='Override selected adult portraits from a saved faces.json')
    choice.add_argument('--neutral-faces',action='store_true',
                        help='Use zero offsets on the original dressed heads, keeping all controls')
    parser.add_argument('--exchange',action='store_true',
                        help='Include the later crowd at the money changer’s table')
    parser.add_argument('--courier',action='store_true',
                        help='Include the exchange, the private letter, handoffs and lookouts')
    parser.add_argument('--output',type=Path,default=OUTPUT,
                        help='Write an independent library under Work/Characters')
    opt = parser.parse_args()
    folder = opt.output.resolve()
    if not folder.is_relative_to(OUTPUT.resolve()):
        parser.error('Choose a build directory under Work/Characters')
    manifest_path = folder / 'manifest.json'
    old = {}
    if opt.only and manifest_path.exists():
        previous = json.loads(manifest_path.read_text('utf8'))
        if previous.get('version')==1:
            old = previous['assets']
    # A partial clothing or player rebuild keeps the existing chapter.
    courier = opt.courier or bool({*PACKETS,*lookouts.ROLES} & (set(opt.only or ()) | old.keys()))
    extra = courier or opt.exchange or any(key in (*exchange.ROLES,*PURSES) for key in (opt.only or ()))
    cast = read_cast(opt.cast,extra,courier)
    faces = face_shape.read()
    if opt.faces:
        faces.update(face_shape.read(opt.faces))
    if opt.neutral_faces:
        faces = dict.fromkeys(cast,face_shape.ZERO)
    props = (*PROPS,*PURSES) if {'changer','maria'} & cast.keys() else PROPS
    if courier:
        props = (*props,*PACKETS)
    names = (*cast,*props)
    primary = tuple(key for key in cast if key not in (*exchange.ROLES,*lookouts.ROLES))
    order = (*primary,*exchange.ROLES,*lookouts.ROLES,*PROPS,*PURSES,*PACKETS,'player_view',*fittings.PIECES)
    attached = {'player_view', *fittings.PIECES}
    subset = list(dict.fromkeys('player' if item in attached else item for item in opt.only or names))
    # Earlier courier libraries kept the knot only as geometry. Upgrading
    # Zoe's delivery also needs the matching endpoint on the letter.
    if (courier and 'zoe' in subset and 'letter' not in subset
            and 'cord' not in old.get('letter',{}).get('sockets',())):
        subset.append('letter')
    for name in subset:
        if name not in names:
            parser.error('Expected one of ' + ', '.join(names))
    check_sources()
    folder.mkdir(exist_ok=True,parents=True)
    recipe = fittings.read(opt.fittings) if 'player' in subset else None
    keep = {key:old[key] for key in order if key in old and (folder / (key+'.glb')).is_file()}
    manifest = dict(version=1, unit='metre', up='+Y', forward='+Z', assets=keep)
    for name in subset:
        tick = time.perf_counter()
        batch = (build_character(name,cast[name],recipe,folder,courier,faces[name])
                 if name in cast else {name:build_prop(name,folder)})
        manifest['assets'].update(batch)
        for asset,item in batch.items():
            print(f"{asset:14} {item['triangles']:>7} triangles  {item['bytes']/1e6:>5.2f} MB  "
                  f"{len(item.get('clips', {})):>2} clips  {time.perf_counter()-tick:5.1f} s", flush=True)
        gc.collect()
    manifest['assets'] = {k: manifest['assets'][k] for k in order if k in manifest['assets']}
    export_json(manifest_path, manifest)
    print('Ready', manifest_path, flush=True)


if __name__ == '__main__':
    main()

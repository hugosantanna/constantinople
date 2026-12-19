"""Build the Chronicle characters, clips and props offline from versioned inputs."""
from __future__ import annotations

import argparse
import gc
import json
from pathlib import Path
import time

from kit import HERE, OUTPUT, check_sources, digest, export_json
from costume import read_cast, make_outfit, clothe
from gltf import Model
from performance import clips, sockets
from props import PROPS, build_prop


def build_character(key, spec):
    outfit = make_outfit(key, spec)
    model = Model(key)
    model.skin(outfit.rig, sockets(outfit.rig))
    clothe(outfit, model, spec)
    clips(outfit, spec, model)
    return model.save(kind='actor', height=spec['height'], name=spec['name'], trade=spec['trade'],
                      sockets=['grip_r', 'grip_l', 'eyes'], appearance=digest(
                          json.dumps(spec, sort_keys=True, ensure_ascii=False).encode('utf8')))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cast', type=Path, default=HERE/'cast.json',
                        help='Use an edited copy of cast.json for this build')
    parser.add_argument('--only', nargs='+', help='Space-separated IDs to rebuild, e.g. anna staff')
    opt = parser.parse_args()
    cast = read_cast(opt.cast)
    names = (*cast, *PROPS)
    subset = list(dict.fromkeys(opt.only or names))
    for name in subset:
        if name not in names:
            parser.error('Expected one of ' + ', '.join(names))
    check_sources()
    manifest_path = OUTPUT / 'manifest.json'
    manifest = dict(version=1, unit='metre', up='+Y', forward='+Z', assets={})
    if opt.only and manifest_path.exists():
        old = json.loads(manifest_path.read_text('utf8'))
        if old.get('version') == manifest['version']:
            manifest['assets'] = {key: old['assets'][key] for key in names
                                  if key in old['assets'] and (OUTPUT / (key+'.glb')).is_file()}
    for name in subset:
        tick = time.perf_counter()
        item = build_character(name, cast[name]) if name in cast else build_prop(name)
        manifest['assets'][name] = item
        print(f"{name:14} {item['triangles']:>7} triangles  {item['bytes']/1e6:>5.2f} MB  "
              f"{len(item.get('clips', {})):>2} clips  {time.perf_counter()-tick:5.1f} s", flush=True)
        gc.collect()
    manifest['assets'] = {k: manifest['assets'][k] for k in names if k in manifest['assets']}
    export_json(manifest_path, manifest)
    print('Ready', manifest_path, flush=True)


if __name__ == '__main__':
    main()

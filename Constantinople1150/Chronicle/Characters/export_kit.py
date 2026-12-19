"""Pack the traveller and a selected outfit for other tools without rebuilding.

The original parts remain in Parts/. The two dressed GLBs at the root each
have a single skeleton. Only the new renderable parts and their dependencies
are remapped. The export never retargets, samples or compresses a clip.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path

import numpy as np

from check import File, WEAPONS, check, expect, motion_reference
from gltf import pack
from kit import BODY, HERE, OUTPUT, check_sources, digest, export_bytes, export_json


def layers(armor, accessory):
    world = ['quilted'] if armor=='quilted' else []
    view = []
    if accessory=='wraps':
        world.append('wraps')
        view.append('wraps_view')
    elif accessory=='sash':
        world.append('sash_quilted' if world else 'sash')
    return {'player':world,'player_view':view}


class Assembly:
    """Join the known single-buffer Chronicle assets, preserving raw bytes."""
    def __init__(self, host):
        self.host = host
        self.doc = deepcopy(host.doc)
        self.binary = bytearray(host.binary)
        self.item = deepcopy(host.item)
        self.items = []
        self.images = {digest(self.view_data(host,im['bufferView'])):i
                       for i,im in enumerate(self.doc.get('images',[]))}

    @staticmethod
    def view_data(model, ix):
        view = model.doc['bufferViews'][ix]
        start = view.get('byteOffset',0)
        return model.binary[start:start+view['byteLength']]

    def put(self, name, record, share=False):
        objects = self.doc.setdefault(name,[])
        if share and record in objects:
            return objects.index(record)
        objects.append(record)
        return len(objects)-1

    def add(self, part):
        part.fitting(self.host,False)
        source = part.doc
        expect(len(source['skins'])==1 and not source.get('extensionsUsed'),
               'A fitting needs a plain glTF skin')
        views,values = {},{}
        def view(ix):
            if ix not in views:
                self.binary.extend(b'\0'*(-len(self.binary)%4))
                item = dict(source['bufferViews'][ix],byteOffset=len(self.binary))
                self.binary.extend(self.view_data(part,ix))
                views[ix] = self.put('bufferViews',item)
            return views[ix]
        def attribute(ix):
            if ix not in values:
                record = source['accessors'][ix]
                expect('sparse' not in record,'Sparse garment attribute')
                values[ix] = self.put('accessors',dict(record,bufferView=view(record['bufferView'])))
            return values[ix]

        textures = {}
        for i,texture in enumerate(source.get('textures',[])):
            expect(set(texture)=={'source'},'Unexpected garment sampler')
            im = source['images'][texture['source']]
            key = digest(self.view_data(part,im['bufferView']))
            if key not in self.images:
                self.images[key] = self.put('images',dict(im,bufferView=view(im['bufferView'])))
            textures[i] = self.put('textures',dict(source=self.images[key]),share=True)
        materials = {}
        for i,material in enumerate(deepcopy(source['materials'])):
            for props in (material,material.get('pbrMetallicRoughness',{})):
                for name,value in props.items():
                    if name.endswith('Texture'):
                        value['index'] = textures[value['index']]
            materials[i] = self.put('materials',material,share=True)
        roots = self.doc['scenes'][self.doc['scene']]['nodes']
        for node in source['nodes']:
            if 'mesh' not in node:
                continue
            expect(set(node)=={'name','mesh','skin','extras'} and node['skin']==0,
                   'Transformed fitting nodes are unsupported')
            mesh = deepcopy(source['meshes'][node['mesh']])
            for prim in mesh['primitives']:
                expect(set(prim)=={'attributes','indices','material'},'Unexpected fitting primitive')
                prim['attributes'] = {k:attribute(ix) for k,ix in prim['attributes'].items()}
                prim['indices'] = attribute(prim['indices'])
                prim['material'] = materials[prim['material']]
            ix = self.put('meshes',mesh)
            extras = dict(node['extras'],fitting=part.key)
            roots.append(self.put('nodes',dict(node,mesh=ix,extras=extras)))

        for count in ('vertices','triangles'):
            self.item[count] += part.item[count]
        key = 'maxDroppedInfluence'
        self.item[key] = max(self.item[key],part.item[key])
        a,b = self.item['bounds'],part.item['bounds']
        self.item['bounds'] = [np.minimum(a[0],b[0]).tolist(),np.maximum(a[1],b[1]).tolist()]
        self.items.append(part.key)

    def save(self, folder):
        self.doc['asset']['extras']['fitted'] = self.items
        payload = pack(self.doc,self.binary)
        self.item.update(sha256=digest(payload),bytes=len(payload),fitted=self.items)
        export_bytes(folder/self.item['file'],payload)
        return self.item


def provenance(folder, parts, cast):
    """Carry the project's source and rights records with the exported data."""
    files = {}
    def keep(name,payload):
        export_bytes(folder/name,payload)
        files[name] = digest(payload)
    for name,dest in (('source.json','Body.json'),('LICENSE.md','MPFB_LICENSE.md'),
                      ('Portraits.json','Portraits.json')):
        keep(dest,(BODY/name).read_bytes())
    raw = json.loads(cast.read_text('utf8'))['player']
    match = digest(json.dumps(raw,sort_keys=True,ensure_ascii=False).encode('utf8'))
    if match==parts['player'].item['appearance']:
        keep('Traveller.json',(json.dumps(raw,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
    else:
        expect(not (folder/'Traveller.json').exists(),
               'Choose a fresh kit destination or specify the matching --cast to keep the recipe')
        print('No matching traveller recipe. Preserving the exact source GLBs only.')
    sources = {key:model.item['sha256'] for key,model in parts.items()}
    images = {}
    for model in parts.values():
        for im in model.doc.get('images',[]):
            payload = Assembly.view_data(model,im['bufferView'])
            images[im['name']] = digest(payload)
    return dict(sourceGLBs=sources,embeddedImages=images,records=files)


NOTES = """# The traveller · Constantinople 1150

Open player.glb for the dressed character. It contains the selected pieces
on one skeleton and the original animations. Use player_view.glb for the
camera-relative arms. Attach one of the three weapons at grip_r with the
local +Y axis pointing from butt to tip. Use staff_ clips for two hands.
All meshes are in metres. Up is +Y and forward is +Z. No root motion is baked.

Parts contains the original clothed player and arms plus the selected modular
fittings. Each fitting is at rest. Bind its skinned meshes to its corresponding
wearer's skeleton without recomputing the bind pose. The manifest names each
part, gives hashes and records the animation timings, colours and contact cues.

## Source and permission records

The [MPFB data record](Body.json) identifies MakeHuman Community core geometry,
joints, weights and targets. The [skin record](Portraits.json) identifies
the system skin sources by hash. See the [asset terms](MPFB_LICENSE.md),
[MakeHuman licensing](https://static.makehumancommunity.org/about/license.html)
and [system assets](https://static.makehumancommunity.org/assets/assetpacks.html).
These inputs are documented as CC0. No MPFB program code is included.

Character design, materials, garments, animation and weapon designs also
include work from Constantinople 1150. This export grants no new license for
that work. Confirm permission with its contributors before distributing
it or using it in a separate title. Retain the records with the assets.

The originating recipes live in Constantinople1150/Chronicle/Characters and
Constantinople1150/District/Tools. The manifest records source GLB and embedded
image digests. Traveller.json is included only for a matching character recipe.
"""


def export(library, folder, armor, accessory, cast, full):
    manifest = json.loads((library/'manifest.json').read_text('utf8'))
    chosen = layers(armor,accessory)
    identifiers = [*chosen,*chosen['player'],*chosen['player_view']]
    expect(not manifest.get('kit') and all(k in manifest['assets'] for k in identifiers),
           'Use a complete character library. Rebuild player to add the optional fittings.')
    check_sources()
    assets = manifest['assets']
    parts = {key:File(library,key,assets[key]) for key in identifiers}
    weapons = {key:File(library,key,assets[key]) for key in WEAPONS}
    for model in weapons.values():
        model.prop()
    original = folder/'Parts'
    original.mkdir(exist_ok=True,parents=True)
    expect(original.resolve().parent==folder,'Unexpected link in the export path')
    header = dict(version=1,unit='metre',up='+Y',forward='+Z')
    collection = dict(**header,assets={},kit=dict(armor=armor,accessory=accessory,layers=chosen,motion={}))
    collection['kit']['provenance'] = provenance(folder,{**parts,**weapons},cast)
    for key,names in chosen.items():
        assembly = Assembly(parts[key])
        for name in names:
            assembly.add(parts[name])
        collection['assets'][key] = assembly.save(folder)
        model = File(folder,key,collection['assets'][key])
        collection['kit']['motion'][key] = motion_reference(model)
    for key,model in {**parts,**weapons}.items():
        payload = (library/model.item['file']).read_bytes()
        expect(digest(payload)==model.item['sha256'],'Library changed during export')
        if key in weapons:
            collection['assets'][key] = model.item
        export_bytes((original if key in parts else folder)/model.item['file'],payload)
    export_json(original/'manifest.json',dict(**header,assets={k:p.item for k,p in parts.items()}))
    export_bytes(folder/'KIT.md',NOTES.encode('utf8'))
    export_json(folder/'manifest.json',collection)
    check(folder,full)
    print('Ready',folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--library',type=Path,default=OUTPUT)
    parser.add_argument('--cast',type=Path,default=HERE/'cast.json')
    parser.add_argument('--armor',choices=('linen','quilted'),default='quilted')
    parser.add_argument('--accessory',choices=('none','sash','wraps'),default='sash')
    parser.add_argument('--output',type=Path,help='A dedicated folder beneath Work/Characters/Kits')
    parser.add_argument('--all-frames',action='store_true')
    opts = parser.parse_args()
    base,library = (OUTPUT/'Kits').resolve(),opts.library.resolve()
    folder = (opts.output or base/(opts.armor+'-'+opts.accessory)).resolve()
    if (folder==base or not folder.is_relative_to(base) or not base.is_relative_to(OUTPUT.resolve())
            or folder==library or library.is_relative_to(folder)):
        parser.error('Choose a separate kit folder under Work/Characters/Kits')
    if folder.exists() and any(folder.iterdir()):
        path = folder/'manifest.json'
        kit = json.loads(path.read_text('utf8')).get('kit',{}) if path.is_file() else {}
        if (kit.get('armor'),kit.get('accessory'))!=(opts.armor,opts.accessory):
            parser.error('Choose an empty folder or the same outfit as the existing kit')
    export(library,folder,opts.armor,opts.accessory,opts.cast,opts.all_frames)


if __name__=='__main__':
    main()

"""Run in an isolated Regia editor with the installed district materials.

Set REGIA_PORTRAIT_STUDY to the checked study label. This creates a separate
skeletal mesh and skeleton. It does not edit the map, active cast or clips.
"""
import hashlib
import json
import os
from pathlib import Path
import re

import unreal as u


def install(label):
    if not label.replace('_', '').isalnum():
        raise ValueError('Expected a portrait label')
    folder = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Checks' / 'Portraits' / label
    record = json.loads((folder / 'mesh.json').read_text('utf-8'))
    key, slots = record['key'], record['materials']
    if not all(re.fullmatch('[a-zA-Z0-9_]+', item) for item in [key, *slots]):
        raise ValueError('Invalid subject or material name')
    path = folder / (key + '.person')
    digest = hashlib.sha256(path.read_bytes() + json.dumps(slots).encode()).hexdigest()
    if record['hash'] != digest or len(record['lods']) != 4:
        raise ValueError('Regenerate and check the portrait first')
    name = 'Study_' + key + '_' + digest[:16]
    package = '/Game/People/' + name
    lib = u.EditorAssetLibrary
    finishes = []
    for slot in slots:
        target = '/Game/Minerals/MI_' + slot
        material = u.load_asset(target)
        if not material:
            raise RuntimeError('Install the district material first ' + target)
        finishes.append(material)
    if lib.does_asset_exist(package) or lib.does_asset_exist(package + '_Rig'):
        raise FileExistsError('Review the existing asset at ' + package)
    mesh = u.CityFabric.import_resident(name, str(path), finishes)
    if not mesh:
        raise RuntimeError('ImportResident rejected ' + key)
    u.CityFabric.finish_construction()
    rig = mesh.get_editor_property('skeleton')
    if not rig or len(mesh.get_editor_property('materials')) != len(slots):
        raise RuntimeError('Missing skeleton or material slots')
    if not lib.save_loaded_asset(rig, False) or not lib.save_loaded_asset(mesh, False):
        raise RuntimeError('Could not save the study')
    u.log('REGIA portrait study saved ' + package + ' source=' + digest)


install(os.environ['REGIA_PORTRAIT_STUDY'])

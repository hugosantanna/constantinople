"""Imperial riding stable, Constantinople c.1150. Writes Imperial.blend beside this file.

    blender --background --factory-startup --threads 3 --python build_imperial.py

Deterministic (seed 1150 in stable_kit.RNG). No downloads, no external files.
"""
import os
import sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'Imperial_Stable'
scene.unit_settings.system = 'METRIC'

import stable_shell as shell                               # noqa: E402  (needs the empty scene)
import stable_fittings as fittings                         # noqa: E402

shell.build()
fittings.build()

root = shell.ROOT
root['datum'] = 'Origin = left front wall corner at floor level. +X right, +Y into stalls, +Z up. Metres.'
root['envelope'] = '18.0 x 7.0 walls; roof 19.4 x 8.4; eave 3.80; ridge 5.80; ridge length 11.0'
layer = bpy.context.view_layer.layer_collection.children[root.name]
for n in ('Collision', 'Collision_Door'):
    shell.COL[n].hide_render = True
    layer.children[n].hide_viewport = True
bpy.data.orphans_purge(do_recursive=True)

tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if not o.name.startswith('UCX_'))
print('BUILD objects', len(bpy.data.objects), 'render triangles', tri)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'Imperial.blend'), compress=True)
print('SAVED Imperial.blend')

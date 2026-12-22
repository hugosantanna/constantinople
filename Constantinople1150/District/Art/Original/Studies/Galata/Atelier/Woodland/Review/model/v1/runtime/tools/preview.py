"""Rebuild the scene from runtime/ alone and render it through the master's proof cameras, to compare appearance.
Colours follow the engine path: the shader sees sRGB_encode(byte / 255), times the map, times the material colour.
usage: blender --background --factory-startup --disable-autoexec ../../Woodland_Coppice_Master.blend --threads 1 --python-exit-code 1 --python preview.py -- 01,15 [width] [samples]"""
import sys, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; RT = HERE.parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE), str(RT.parent / 'src')]
from regia import *
import bpy, scene
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; W = int(a[1]) if len(a) > 1 else 960; SPP = int(a[2]) if len(a) > 2 else 16
CAM = {'01': 'CAM_Saddle_ShadedBend_S471', '15': 'CAM_Saddle_Verge_S488', '16': 'CAM_Low_Verge_S488', '17': 'CAM_Wear_CrownAndRuts', '06': 'CAM_Walker_Footpath_Hornbeam', '08': 'CAM_Saddle_Ride_S118'}
w = json.loads((RT / 'Scene/world.json').read_text()); SC = bpy.context.scene
for c in list(SC.collection.children):
    if not c.name.startswith('95_'): c.hide_render = True
mats = {}
for n, r in w['materials'].items():
    m = bpy.data.materials.new('RT_' + n); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; L = t.links.new; p.inputs['Roughness'].default_value = r['rough']; p.inputs['Specular IOR Level'].default_value = .28 if 'normalMap' in r or 'foliage' in r else .4
    v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'C'; k = t.nodes.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = r['color']; L(v.outputs[0], k.inputs[0]); col = k.outputs[0]
    def im(f, s):
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(RT / 'Textures' / (f + '.png')), check_existing=True); i.image.colorspace_settings.name = s; return i.outputs[0]
    if 'colorMap' in r: q = t.nodes.new('ShaderNodeVectorMath'); q.operation = 'MULTIPLY'; L(col, q.inputs[0]); L(im(r['colorMap'], 'sRGB'), q.inputs[1]); col = q.outputs[0]
    L(col, p.inputs['Base Color'])
    if 'normalMap' in r:
        s = t.nodes.new('ShaderNodeSeparateColor'); c = t.nodes.new('ShaderNodeCombineColor'); f = t.nodes.new('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.inputs[0].default_value = 1.; L(im(r['normalMap'], 'Non-Color'), s.inputs[0]); L(s.outputs[0], c.inputs[0]); L(s.outputs[1], f.inputs[1]); L(f.outputs[0], c.inputs[1]); L(s.outputs[2], c.inputs[2]); nm = t.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; L(c.outputs[0], nm.inputs['Color']); L(nm.outputs[0], p.inputs['Normal'])
    if r.get('foliage'): tr = t.nodes.new('ShaderNodeBsdfTranslucent'); mx = t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .31; L(col, tr.inputs[0]); L(p.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], t.nodes['Material Output'].inputs[0])
    mats[n] = m
cache = {}
def mesh(n):
    if n in cache: return cache[n]
    v, f, s, _ = load(RT / 'Scene' / (n + '.regia')); me = bpy.data.meshes.new('RT_' + n); me.vertices.add(len(v)); me.vertices.foreach_set('co', (v['pos'] * np.float32([1, -1, 1])).ravel()); l = f[:, :3].astype(np.int32).ravel(); me.loops.add(len(l)); me.loops.foreach_set('vertex_index', l); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype=np.int32) * 3); me.polygons.foreach_set('material_index', f[:, 3].astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    uv = v['uv'][l].copy(); uv[:, 1] = 1 - uv[:, 1]; me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel()); c = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(v), 4), np.float32); q[:, :3] = enc(v['rgba'][:, :3] / 255.); c.data.foreach_set('color', q.ravel())
    for k in w['meshes'][n]['materials']: me.materials.append(mats[k])
    me.update(calc_edges=True); me.normals_split_custom_set_from_vertices((v['normal'] * np.float32([1, -1, 1])).tolist()); cache[n] = me; return me
sun = bpy.data.objects['STAGING_Sun']; bg = next(n for n in SC.world.node_tree.nodes if n.type == 'BACKGROUND'); sun.rotation_euler = (math.radians(44), 0, math.radians(180 - 232)); sun.data.energy = 7; bg.inputs[1].default_value = .34; out = RT / 'Reports/Preview'; out.mkdir(exist_ok=True)
for view in a[0].split(','):
    cam = bpy.data.objects[CAM[view]]; d = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); objs = []; tri = 0; cnt = 0
    for r in w['actors']:
        if w['meshes'][r[0]]['proxy']: continue
        x, y = game_to_local(r[1], r[2]); z = r[3] - SEA - DATUM; q = Vector((float(x), float(y), z)) - cam.location; ground = '_Ground_' in r[0]
        if not ground and (q.length > (r[8] or 230) or (q.dot(d) < -9 and q.length > 24)): continue
        o = bpy.data.objects.new('RT', mesh(r[0])); o.location = (float(x), float(y), z); o.rotation_euler.z = math.radians(BANK - r[4]); o.scale = r[5:8]; SC.collection.objects.link(o); objs.append(o); tri += w['meshes'][r[0]]['triangles']; cnt += 1
    scene.settings(SC, W, round(W / 1.5), SPP); SC.camera = cam; SC.view_settings.exposure = 1.; SC.render.filepath = str(out / f'{view}_from_runtime.png'); bpy.ops.render.render(write_still=True); print('PREVIEW', view, 'instances', cnt, 'triangles', tri, flush=True)
    for o in objs: bpy.data.objects.remove(o)

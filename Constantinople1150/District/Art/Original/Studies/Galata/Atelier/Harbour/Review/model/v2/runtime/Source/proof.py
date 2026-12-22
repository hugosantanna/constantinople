"""Put the written files back into the review stage, compare them with the frozen master and render one approved camera. Saves no blend file.

blender --background --factory-startup --disable-autoexec Galata_Harbour_v2.blend --threads 2 --python-exit-code 1 --python runtime/Source/proof.py -- [camera] [scale] [samples]
"""
import bpy, os, sys, json, struct, math
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); sys.path.insert(0, HERE); import frame as fr
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; CAM = A[0] if A else 'CAM_04_Painting_Quay'; K = float(A[1]) if len(A) > 1 else .5; N = int(A[2]) if len(A) > 2 else 24
VERTEX = np.dtype([('pos', '<3f4'), ('normal', '<3f4'), ('uv', '<2f4'), ('detail', '<2f4'), ('rgba', '4u1')]); W = json.load(open(os.path.join(OUT, 'Scene', 'world.json'), encoding='utf8')); sc = bpy.context.scene; bpy.context.view_layer.update()
UC = set(bpy.data.collections['HB_COLLISION'].all_objects); OLD = [o for o in bpy.data.collections['HB_MASTER'].all_objects if o.type == 'MESH' and o not in UC]
def soup(L):
    P = []; T = []; n = 0
    for o in L:
        me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); P.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); T.append(t.reshape(-1, 3) + n); n += len(me.vertices)
    P = np.concatenate(P); T = np.concatenate(T); q = P[T]; return P, T, float(np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1).sum() / 2)
MT = {}
for n, m in W['materials'].items():
    if 'colorMap' not in m: continue
    mt = bpy.data.materials.new(n); mt.use_nodes = True; T = mt.node_tree; ND = T.nodes; lk = T.links.new; b = next(q for q in ND if q.type == 'BSDF_PRINCIPLED')
    def tex(k, cs): q = ND.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(os.path.join(OUT, 'Textures', m[k] + '.png')); q.image.colorspace_settings.name = cs; return q
    a = ND.new('ShaderNodeAttribute'); a.attribute_name = 'Shader'; x = ND.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; lk(tex('colorMap', 'sRGB').outputs[0], x.inputs[0]); lk(a.outputs['Vector'], x.inputs[1]); lk(x.outputs[0], b.inputs['Base Color'])
    s = ND.new('ShaderNodeSeparateColor'); lk(tex('armMap', 'Non-Color').outputs[0], s.inputs[0]); lk(s.outputs[1], b.inputs['Roughness']); lk(s.outputs[2], b.inputs['Metallic'])
    s = ND.new('ShaderNodeSeparateColor'); lk(tex('normalMap', 'Non-Color').outputs[0], s.inputs[0]); i = ND.new('ShaderNodeMath'); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; lk(s.outputs[1], i.inputs[1]); c = ND.new('ShaderNodeCombineColor'); lk(s.outputs[0], c.inputs[0]); lk(i.outputs[0], c.inputs[1]); lk(s.outputs[2], c.inputs[2]); q = ND.new('ShaderNodeNormalMap'); q.uv_map = 'UV'; lk(c.outputs[0], q.inputs['Color']); lk(q.outputs[0], b.inputs['Normal']); MT[n] = mt
ME = {}; NEW = []; ox, oy = fr.drawing(0, 0); a0 = math.radians(-fr.YAW); CC = bpy.data.collections.new('RAW'); sc.collection.children.link(CC)
for r in W['actors']:
    n = r[0]; m = W['meshes'][n]
    if m['proxy']: continue
    if n not in ME:
        b = open(os.path.join(OUT, 'Scene', n + '.regia'), 'rb').read(); _, nv, nf, nm = struct.unpack_from('<4i', b); V = np.frombuffer(b, VERTEX, nv, 16); F = np.frombuffer(b, '<i4', nf * 4, 16 + 44 * nv).reshape(-1, 4); me = bpy.data.meshes.new(n); idx = F[:, :3].ravel()
        me.vertices.add(nv); me.vertices.foreach_set('co', (V['pos'] * [1, -1, 1]).astype('f').ravel()); me.loops.add(nf * 3); me.loops.foreach_set('vertex_index', idx); me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.arange(nf, dtype=np.int32) * 3); me.polygons.foreach_set('material_index', F[:, 3].copy())
        for k in m['materials']: me.materials.append(MT[k])
        me.uv_layers.new(name='UV').data.foreach_set('uv', (V['uv'][idx] * [1, -1]).astype('f').ravel()); c = V['rgba'][:, :3] / 255.; c = np.where(c > .0031308, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055, c * 12.92)   # as Unreal's mesh builder
        me.attributes.new('Shader', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', c.astype('f').ravel()); me.update(calc_edges=True); me.normals_split_custom_set((V['normal'][idx] * [1, -1, 1]).astype('f')); ME[n] = me
    x, y = r[1] - ox, r[2] - oy; bx = x * math.cos(a0) - y * math.sin(a0); by = x * math.sin(a0) + y * math.cos(a0)
    o = bpy.data.objects.new(n, ME[n]); CC.objects.link(o); o.matrix_world = Matrix.LocRotScale((bx, -by, r[3] - fr.SEA), Matrix.Rotation(math.radians(fr.YAW - r[4]), 3, 'Z'), r[5:8]); NEW.append(o)
bpy.context.view_layer.update(); P, T, a = soup(OLD); Q, U, b = soup(NEW); far = lambda t, p: max(t.find_nearest(v)[3] for v in p.tolist())
res = dict(master_area_m2=round(a, 3), files_area_m2=round(b, 3), master_triangles=len(T), files_triangles=len(U), farthest_file_vertex_from_master_mm=round(1000 * far(BVHTree.FromPolygons(P.tolist(), T.tolist()), Q[::9]), 3), farthest_master_vertex_from_files_mm=round(1000 * far(BVHTree.FromPolygons(Q.tolist(), U.tolist()), P[::9]), 3), note='Every ninth vertex, all visible pieces')
print('COMPARE', res, flush=True); json.dump(res, open(os.path.join(OUT, 'MasterMatch.json'), 'w', newline='\n'), indent=1); assert res['master_triangles'] == res['files_triangles'] and max(res['farthest_file_vertex_from_master_mm'], res['farthest_master_vertex_from_files_mm']) < 1
for o in OLD: o.hide_render = True
c = sc.cycles; sc.render.engine = 'CYCLES'; c.device = 'CPU'; c.samples = N; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.render.image_settings.file_format = 'PNG'
o = bpy.data.objects[CAM]; sc.view_settings.exposure += o.get('exposure', 0.); sc.camera = o; sc.render.resolution_x = int(o['res_x'] * K); sc.render.resolution_y = int(o['res_y'] * K); sc.render.resolution_percentage = 100; os.makedirs(os.path.join(OUT, 'Proof'), exist_ok=True); sc.render.filepath = os.path.join(OUT, 'Proof', CAM[4:] + '_from_files.png'); bpy.ops.render.render(write_still=True); print('RENDERED', CAM)

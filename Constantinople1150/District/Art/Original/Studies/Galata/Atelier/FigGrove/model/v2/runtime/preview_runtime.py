"""Rebuild the farm from Scene/ and Textures/ only and render one master camera, to compare with Renders/. Never saves a .blend.
Args after --: camera fragment, samples, percent. One-sided materials are shown with back faces removed, as in game."""
import bpy, json, math, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--')+1:]; W = json.load(open(os.path.join(HERE, 'Scene', 'world.json')))
VERTEX = np.dtype([('p', '<3f4'), ('n', '<3f4'), ('uv', '<2f4'), ('d', '<2f4'), ('c', '4u1')]); C = bpy.data.collections; D = bpy.data
farm = {o.name for o in C['FARM_MASTER'].all_objects}
for n in farm: D.objects.remove(D.objects[n])
def material(name, r):
    m = D.materials.new('RT_'+name); m.use_nodes = True; T = m.node_tree; N = T.nodes; L = T.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); o = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    def tex(k, cs):
        t = N.new('ShaderNodeTexImage'); t.image = D.images.load(os.path.join(HERE, 'Textures', r[k]+'.png'), check_existing=True); t.image.colorspace_settings.name = cs; return t
    def mul(x, y):
        q = N.new('ShaderNodeVectorMath'); q.operation = 'MULTIPLY'; L.new(x, q.inputs[0])
        if isinstance(y, (list, tuple)): q.inputs[1].default_value = y
        else: L.new(y, q.inputs[1])
        return q.outputs[0]
    v = N.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; c = mul(v.outputs[0], r['color']); b.inputs['Roughness'].default_value = r['rough']; b.inputs['Metallic'].default_value = r['metal']
    if 'colorMap' in r: c = mul(tex('colorMap', 'sRGB').outputs[0], c)
    L.new(c, b.inputs['Base Color'])
    if 'armMap' in r: s = N.new('ShaderNodeSeparateColor'); L.new(tex('armMap', 'Non-Color').outputs[0], s.inputs[0]); L.new(s.outputs[1], b.inputs['Roughness'])
    if 'normalMap' in r:
        s = N.new('ShaderNodeSeparateColor'); L.new(tex('normalMap', 'Non-Color').outputs[0], s.inputs[0]); i = N.new('ShaderNodeMath'); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; L.new(s.outputs[1], i.inputs[1]); j = N.new('ShaderNodeCombineColor')
        L.new(s.outputs[0], j.inputs[0]); L.new(i.outputs[0], j.inputs[1]); L.new(s.outputs[2], j.inputs[2]); n = N.new('ShaderNodeNormalMap'); L.new(j.outputs[0], n.inputs['Color']); L.new(n.outputs[0], b.inputs['Normal'])
    out = b.outputs[0]
    def blend(f, x, y): q = N.new('ShaderNodeMixShader'); L.new(f, q.inputs[0]) if not isinstance(f, float) else setattr(q.inputs[0], 'default_value', f); L.new(x, q.inputs[1]); L.new(y, q.inputs[2]); return q.outputs[0]
    if r.get('foliage'): t = N.new('ShaderNodeBsdfTranslucent'); L.new(c, t.inputs[0]); out = blend(.38, out, t.outputs[0])
    if not r.get('both'): g = N.new('ShaderNodeNewGeometry'); t = N.new('ShaderNodeBsdfTransparent'); out = blend(g.outputs['Backfacing'], out, t.outputs[0])
    L.new(out, o.inputs[0]); return m
mats = {k: material(k, r) for k, r in W['materials'].items()}; mesh = {}
for n, m in W['meshes'].items():
    if m['proxy']: continue
    b = open(os.path.join(HERE, 'Scene', n+'.regia'), 'rb').read(); _, nv, nf, _ = struct.unpack('<4i', b[:16]); V = np.frombuffer(b, VERTEX, nv, 16); F = np.frombuffer(b, '<i4', nf*4, 16+nv*44).reshape(-1, 4); me = D.meshes.new('RT_'+n)
    me.vertices.add(nv); me.loops.add(nf*3); me.polygons.add(nf); me.vertices.foreach_set('co', (V['p']*np.float32((1, -1, 1))).ravel()); me.loops.foreach_set('vertex_index', F[:, :3].ravel()); me.polygons.foreach_set('loop_start', np.arange(nf, dtype=np.int32)*3); me.polygons.foreach_set('material_index', F[:, 3])
    me.polygons.foreach_set('use_smooth', np.ones(nf, bool)); i = F[:, :3].ravel(); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', (V['uv'][i]*np.float32((1, -1))+np.float32((0, 1))).ravel()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', (V['c']/np.float32(255)).ravel())
    for k in m['materials']: me.materials.append(mats[k])
    me.update(); me.normals_split_custom_set_from_vertices((V['n']*np.float32((1, -1, 1))).tolist()); mesh[n] = me
def spin(x, y, d): d = math.radians(d); return x*math.cos(d)-y*math.sin(d), x*math.sin(d)+y*math.cos(d)
fx, fy = spin(-293.55, -1565.98, -33.5)
for n, x, y, z, yaw, sx, sy, sz, *_ in W['actors']:
    if n not in mesh: continue
    u, v = spin(x-fx, y-fy, 71.5); o = D.objects.new(n, mesh[n]); o.location = (u-201, -688.5-v, z+34.2-57.47); o.rotation_euler[2] = -math.radians(yaw+71.5); o.scale = (sx, sy, sz); bpy.context.scene.collection.objects.link(o)
sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = int(a[1]); c.use_denoising = True; c.max_bounces = 6; c.diffuse_bounces = 3; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 4; r.threads_mode = 'FIXED'; r.threads = 2; r.resolution_percentage = int(a[2]); r.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .45; next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = .85
cam = next(o for o in D.objects if o.type == 'CAMERA' and a[0] in o.name); sc.camera = cam; r.resolution_x, r.resolution_y = cam['res_x'], cam['res_y']; r.filepath = os.path.join(HERE, 'Preview_'+cam.name[4:]+'.png'); bpy.ops.render.render(write_still=True); print('RENDERED', cam.name)

"""Staging renders. Loads the locked GoldenHorn master and the game bank read-only in memory, appends RISE_ASSET, renders, saves no blend.
args: scene_folder out view mood width samples [flags]   flags: before | far=<fov>,<dyaw>,<pitch> | open (near bank out of the cloud shadow) | h=<m>
Scenery loading, sun angles and light rig follow Rise/Site/bank_review.py."""
import bpy, sys, json, math, struct, time, hashlib
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; import csv; EYE = [[float(r[k]) for k in ('x', 'y', 'h', 'yaw')] for r in csv.DictReader((ROOT/'inputs/RiderSight.csv').open(encoding='utf-8-sig'))]
a = sys.argv[sys.argv.index('--')+1:]; SRC = Path(a[0]); OUT = Path(a[1]).resolve(); S = int(a[2]); MOOD = a[3]; W = int(a[4]); SPP = int(a[5]); FL = {q.split('=')[0]: q.split('=')[1] if '=' in q else True for q in a[6:]}
b = bpy.data; own_scene = bpy.context.scene; FL_M = FL.pop('stage'); master = (ROOT/FL_M).resolve(); BLEND = Path(b.filepath); T00 = time.time(); names0 = set(b.objects.keys())
with b.libraries.load(str(master), link=False) as (f, t): t.scenes = f.scenes[:1]; t.worlds = f.worlds
sc = t.scenes[0]; print('stage appended', sc.name, round(time.time()-T00, 1), flush=True)
sys.path.insert(0, str(master.parent/'Source')); import staging; sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); h0 = sha(master)
x0, y0, z0, yaw = EYE[S]; yaw += float(FL.get('dyaw', 0)); fov = float(FL.get('fov', 72)); pitch = float(FL.get('pitch', -4)); z0 += float(FL.get('h', 0)); doc = json.loads((SRC/'world.json').read_bytes()); meta = doc['meshes']
def use(q):
    k, x, y, z, h, sx, sy, sz, cull = q[:9]
    if meta[k]['proxy']: return False
    if k in ('Sykai', 'Slopes', 'Lateen', 'Kentenarion', 'GalataTower') or k.startswith('Kastellion'): return True
    if not k.startswith(('SykaiBush', 'DistantTree', 'Prospect')): return False
    d = math.hypot(x-x0, y-y0)
    if cull and d > cull+25: return False
    an = math.degrees(math.atan2(y-y0, x-x0)); return x < -625 and y < -827 and d < 840 and (d < 60 or abs((an-yaw+180) % 360-180) < 36+14)
dt = np.dtype([('pos', '<3f'), ('normal', '<3f'), ('uv', '<2f'), ('detail', '<2f'), ('rgba', '4u1')]); mats = {}
def palette(k):
    if k in mats: return mats[k]
    i = doc['materials'][k]; m = b.materials.new('STAGEGAME_'+k); m.use_nodes = True; N, L = m.node_tree.nodes.new, m.node_tree.links.new; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = min(1, i['rough']); p.inputs['Metallic'].default_value = i['metal'] if 'armMap' not in i else 0
    v = N('ShaderNodeVertexColor'); v.layer_name = 'Pigment'; q = N('ShaderNodeMixRGB'); q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; q.inputs[2].default_value = (*i['color'], 1); L(v.outputs[0], q.inputs[1]); c = q.outputs[0]
    if i.get('colorMap'):
        t = N('ShaderNodeTexImage'); t.image = b.images.load(str(SRC.parent/'Textures'/(i['colorMap']+'.png')), check_existing=True); q = N('ShaderNodeMixRGB'); q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; L(c, q.inputs[1]); L(t.outputs[0], q.inputs[2]); c = q.outputs[0]
        if i.get('cutout'): g = N('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .333; L(t.outputs[1], g.inputs[0]); L(g.outputs[0], p.inputs['Alpha'])
    L(c, p.inputs['Base Color']); mats[k] = m; return m
def load(k):
    with (SRC/(k+'.regia')).open('rb') as f: mg, nv, nf, _ = struct.unpack('<4i', f.read(16)); v = np.fromfile(f, dt, nv); t = np.fromfile(f, '<i4', nf*4).reshape(-1, 4)
    assert mg == 115023; v['pos'][:, 1] *= -1; F = t[:, [0, 2, 1]]; me = b.meshes.new('STAGEGAME_'+k); me.vertices.add(nv); me.vertices.foreach_set('co', np.ascontiguousarray(v['pos']).ravel()); me.loops.add(3*nf); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.arange(0, 3*nf, 3, dtype=np.int32))
    for n in meta[k]['materials']: me.materials.append(palette(n))
    me.polygons.foreach_set('material_index', np.ascontiguousarray(t[:, 3])); u = v['uv'].copy(); u[:, 1] = 1-u[:, 1]; me.uv_layers.new(name='Surface').data.foreach_set('uv', u[F].ravel()); c = me.color_attributes.new('Pigment', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', (v['rgba']/255.).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.full(nf, k in ('Sykai', 'Slopes'))); me.update(calc_edges=True); return me
ME = {}; ST = b.collections.new('STAGING_GAME_DO_NOT_EXPORT'); sc.collection.children.link(ST)
for q in doc['actors']:
    if not use(q): continue
    k, x, y, z, h, sx, sy, sz = q[:8]; ME[k] = ME.get(k) or load(k); o = b.objects.new('STAGE_'+k, ME[k]); o.location = (x, -y, z+34.2); o.rotation_euler[2] = -math.radians(h); o.scale = (sx, sy, sz); ST.objects.link(o)
b.collections.remove(b.collections['RISE_ASSET']); GS = SRC; SRC = ROOT/'runtime/Scene'; doc = json.loads((SRC/'world.json').read_bytes()); meta = doc['meshes']; RT = b.collections.new('RUNTIME'); sc.collection.children.link(RT); mats.clear()
for q in doc['actors']:
    k, x, y, z, h, sx, sy, sz, cull = q[:9]
    if meta[k]['proxy'] or (cull and math.hypot(x-x0, y-y0) > cull): continue
    ME[k] = ME.get(k) or load(k); o = b.objects.new(k, ME[k]); o.location = (x, -y, z+34.2); o.rotation_euler[2] = -math.radians(h); o.scale = (sx, sy, sz); RT.objects.link(o)
SRC = GS; del doc['actors']; own = set(b.materials); ph = math.radians((677-360)*.3); hr = ph-.08*math.sin(ph); de, fi = math.radians(8.84205), math.radians(41.008); ma = math.cos(de)*math.cos(hr); sx, sy, sz = -math.cos(de)*math.sin(hr), math.sin(fi)*ma-math.cos(fi)*math.sin(de), math.sin(fi)*math.sin(de)+math.cos(fi)*ma; SY = (math.degrees(math.atan2(sy, sx))-33.5) % 360; EL = math.degrees(math.asin(sz)); print('SUN', SY, EL)
if MOOD in ('Sunset', 'Clear'):   # exactly the supplied 677 s rig
    thick = MOOD == 'Sunset'; staging.MOODS = {MOOD: (SY, EL, 9., (1., .507, .207), .8, [(0., (.63, .324, .144)), (.054, (.394, .25, .21)), (.144, (.153, .183, .225)), (.41, (.041, .080, .146))], (1, .39, .18), .63, 2.7, (.073, .061, .086), (.87, .387, .195), 2220 if thick else 8000, 48. if thick else 95., (.308, .209, .186))}; staging.moods(b, lambda o: (sc.collection.objects.link(o), o)[1])
sc.world = b.worlds['STAGE_'+MOOD]
for o in b.objects:
    if o.name.startswith('STAGE_') and o.name.endswith(('Sun', 'Shadow')) and (o.type == 'LIGHT' or len(o.data.vertices) == 4): o.hide_render = not o.name.startswith('STAGE_'+MOOD) or bool(FL.get('open') and o.name.endswith('Shadow'))
cols = []
if not FL.get('before'):
    pass
    if FL.get('nofar'): b.collections['40_FAR_SKYLINE_TREES'].hide_render = True
def haze():
    """The supplied aerial perspective, wrapped round the final shader so that leaf translucency survives."""
    keep = [m for m in b.materials if not m.name.startswith('M_Rise')]
    class F: materials = keep
    staging.haze(F, MOOD); sy_, el_, *_, glow, wide, tight, shade, lit, hz, ht, hc = staging.MOODS[MOOD]; sun = staging.heading(sy_, el_)
    for m in b.materials:
        if not m.name.startswith('M_Rise'): continue
        t = m.node_tree; N, L = t.nodes.new, t.links.new; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; cam = N('ShaderNodeCameraData'); g = N('ShaderNodeNewGeometry'); z = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], z.inputs[0])
        def mt(op, p, q): n = N('ShaderNodeMath'); n.operation = op; [L(x, n.inputs[i]) if hasattr(x, 'links') else setattr(n.inputs[i], 'default_value', x) for i, x in ((0, p), (1, q))]; return n.outputs[0]
        fall = mt('EXPONENT', mt('MULTIPLY', mt('MAXIMUM', z.outputs[2], 0), -1/ht), 0); f = mt('SUBTRACT', 1, mt('EXPONENT', mt('MULTIPLY', mt('MULTIPLY', cam.outputs['View Distance'], -1/hz), fall), 0)); f = mt('MULTIPLY', f, N('ShaderNodeLightPath').outputs[0]); nv = N('ShaderNodeVectorMath'); nv.operation = 'SCALE'; nv.inputs['Scale'].default_value = -1; L(g.outputs['Incoming'], nv.inputs[0]); c, _ = staging.lobes(t, nv.outputs[0], sun, wide*.8, tight*.25, glow); s = N('ShaderNodeVectorMath'); s.inputs[0].default_value = hc; L(c, s.inputs[1]); e = N('ShaderNodeEmission'); L(s.outputs[0], e.inputs[0])
        if m.name == 'M_Rise_Ground': al = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].links[0].from_socket; f = mt('MULTIPLY', f, al)
        x = N('ShaderNodeMixShader'); L(f, x.inputs[0]); L(src, x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])
haze(); b.materials['GH_Lamp'].node_tree.nodes['LampPower'].outputs[0].default_value = 60. if MOOD == 'Night' else 0.; b.objects['GH_LampsReserve'].hide_render = MOOD == 'Night'; b.objects['GUIDE_ExistingBarrier'].hide_render = True; b.objects['STAGE_NearBank'].hide_render = True
c = b.objects['CAM_Ridge72']; c.location = (x0, -y0, z0); c.rotation_euler = (math.radians(90+pitch), 0, math.radians(-yaw-90)); c.data.sensor_fit = 'HORIZONTAL'; c.data.angle = math.radians(fov); c.data.clip_start = .05; c.data.shift_y = 0; c.data.shift_x = 0; sc.camera = c
if FL.get('cam'): c = b.objects['CAM_'+FL['cam']]; c.data.clip_start = .05; c.hide_render = False; sc.camera = c; assert (c.location-b.objects['CAM_Ridge72'].location).length < .01, 'the supplied staging camera must stand at the rider eye'
v = sc.view_settings; v.view_transform = 'AgX'; v.exposure = dict(Day=.4, Magic=.1, Night=1.1, Sunset=.55, Clear=.55)[MOOD]+float(FL.get('ev', 0)); v.look = 'AgX - Medium High Contrast'; r = sc.render; r.engine = 'CYCLES'; r.threads_mode = 'FIXED'; r.threads = 2; r.use_simplify = False; q = sc.cycles; q.device = 'CPU'; q.samples = SPP; q.use_adaptive_sampling = True; q.adaptive_threshold = .02; q.seed = 1150; q.use_denoising = True; q.denoiser = 'OPENIMAGEDENOISE'; q.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; q.max_bounces = 5; q.diffuse_bounces = 2; q.glossy_bounces = 2; q.transmission_bounces = 3; q.transparent_max_bounces = 16; q.sample_clamp_indirect = 4.
r.resolution_x = W; r.resolution_y = round(W*float(FL.get('ratio', .5625))); r.resolution_percentage = 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.filepath = str(OUT); r.use_persistent_data = False; t0 = time.time(); print('render start', round(time.time()-T00, 1), flush=True); bpy.ops.render.render(write_still=True, scene=sc.name); h1 = sha(master)
OUT.with_suffix('.json').write_text(json.dumps(dict(station=S, eye_game=[x0, y0, z0-34.2], yaw=yaw, pitch=pitch, hfov=fov, mood=MOOD, sun=[SY, EL], flags=FL, samples=SPP, size=[W, r.resolution_y], seconds=round(time.time()-t0, 1), staging_master=[master.name, h0, h1], world=sha(SRC/'world.json'), asset=None if FL.get('before') else sha(BLEND)), indent=1)); print('FRAME', OUT.name, round(time.time()-t0, 1), flush=True)

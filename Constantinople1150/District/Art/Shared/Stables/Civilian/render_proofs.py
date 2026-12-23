"""CPU proof images. blender -b Asset.blend -t 2 -P render_proofs.py -- [name filter ...]   Temporary ground and lights are never saved."""
import bpy, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'Proofs'); os.makedirs(OUT, exist_ok=True)
want = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
sc = bpy.context.scene; LANDING = 'Landing' in bpy.path.basename(bpy.data.filepath); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.view_settings.view_transform = 'AgX'; sc.cycles.max_bounces = 5
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except TypeError: pass
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .68, .9, 1); bg.inputs[1].default_value = .75
s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(s); s.data.energy = 4.2; s.data.angle = .012; s.data.color = (1, .92, .8); s.rotation_euler = Vector((.62, .75, -.95)).to_track_quat('-Z', 'Y').to_euler()
me = bpy.data.meshes.new('g'); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); sc.collection.objects.link(g)
m = bpy.data.materials.new('g'); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (.36, .31, .24, 1); p.inputs['Roughness'].default_value = 1; me.materials.append(m)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02
def shot(name, eye, to, lens=None, ortho=None, size=(1500, 940), hide=()):
    if want and not any(q in name for q in want): return
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.startswith('UCX_'): o.hide_render = any(o.name.startswith(h) for h in hide)
    cam.location = eye; d = Vector(to)-Vector(eye); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale = ortho
    else: cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = os.path.join(OUT, name+'.png'); bpy.ops.render.render(write_still=True)
if LANDING:
    shot('Landing-01-Painting', (-3.0, -6.2, 1.75), (3.9, 1.6, 1.35), 33)
    shot('Landing-02-Front', (4, -20, 1.6), (4, 0, 1.6), ortho=9.4, size=(1500, 640))
    shot('Landing-03-RightEnd', (20, 2, 1.6), (0, 2, 1.6), ortho=5.6, size=(1200, 800))
    shot('Landing-04-Plan', (4, 2, 20), (4, 2.0001, 0), ortho=9.6, size=(1500, 840), hide=('Roof', 'Chestnut frame'))
    shot('Landing-05-Walk-Trough', (2.5, -.9, 1.65), (1.6, 2.4, .85), 26)
    shot('Landing-06-Walk-Saddle', (4.3, .75, 1.6), (4.95, 2.6, .78), 32)
    shot('Landing-07-Tether', (6.45, .15, 1.45), (7.42, .84, .80), 38, size=(1000, 1000))
    shot('Landing-08-UnderRoof', (6.3, .9, 1.6), (3.3, 2.6, 2.75), 22)
    shot('Landing-09-RoofAbove', (10.6, 7.6, 5.2), (4.6, 2.0, 2.2), 35)
    shot('Landing-10-RearSea', (-4.2, 7.6, 1.7), (2.0, 2.6, 1.5), 32)
else:
    shot('Market-01-Painting', (-1.9, -4.3, 1.7), (1.5, 1.35, 1.35), 32, size=(1300, 1000))
    shot('Market-02-Front', (1.6, -20, 1.45), (1.6, 0, 1.45), ortho=4.4, size=(1300, 1000))
    shot('Market-03-Plan', (1.6, 1.6, 20), (1.6, 1.6001, 0), ortho=3.8, size=(1000, 1000), hide=('Flax canopy', 'Flax lash', 'Canopy toggle'))
    shot('Market-04-Walk-Rail', (1.75, .35, 1.6), (.48, 1.65, .55), 28, size=(1300, 1000))
    shot('Market-05-Walk-Tie', (.95, .75, 1.75), (.13, .13, 2.68), 40, size=(1000, 1000))
    shot('Market-06-Canopy-Above', (4.6, -2.6, 4.2), (1.6, 1.6, 2.3), 38, size=(1300, 1000))

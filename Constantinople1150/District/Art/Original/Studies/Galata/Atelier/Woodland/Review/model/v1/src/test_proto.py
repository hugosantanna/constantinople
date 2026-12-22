"""Fast contact sheet of selected prototypes. Development aid. Args: out.png name [name ...]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from library import *; import materials
args = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); M = materials.make(); sc = bpy.context.scene
P = grow(M, args[1:]); x = 0; lod = 0
for n in args[1:]:
    o = bpy.data.objects.new(n, P[n]['mesh'][lod]); sc.collection.objects.link(o); r = P[n]['r']; x += r; o.location.x = x; x += r + .4
W = x; hmax = max(P[n]['h'] for n in args[1:]); import scene; scene.light(sc)
me = bpy.data.meshes.new('g'); me.from_pydata([(-20, -30, 0), (W + 20, -30, 0), (W + 20, 60, 0), (-20, 60, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); sc.collection.objects.link(g); me.materials.append(materials.flat('gr', (.2, .16, .1), .9))
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(W, hmax * 1.6) + .5; k = bpy.data.objects.new('c', c); sc.collection.objects.link(k); k.location = (W / 2, -29, hmax / 2 + 1.5); k.rotation_euler = (math.radians(87), 0, 0); sc.camera = k; scene.render(sc, args[0], 1400, int(1400 * (hmax + 1) / c.ortho_scale), 24)

"""CPU proofs of Imperial.blend. Ground, sky and lamps live only in this script and are never saved.

    blender --background Imperial.blend --threads 3 --python render_proofs.py -- [view ...] [--fast]
"""
import math
import os
import sys
import bpy
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
fast = '--fast' in args
want = [a for a in args if not a.startswith('--')]
sc = bpy.context.scene
root = bpy.data.collections['Imperial_Stable']

# name: camera, target, lens mm (0 = orthographic, then width), size, options
VIEWS = {
    '01-ThreeQuarter': ((-7.2, -13.2, 2.6), (8.0, 2.6, 2.3), 38, (1600, 900), ''),
    '02-CourtElevation': ((9, -30, 2.75), (9, 0, 2.75), -20.2, (1600, 560), ''),
    '03-LeftFlank': ((-30, 3.5, 2.75), (0, 3.5, 2.75), -9.4, (1000, 680), 'west'),
    '04-RearElevation': ((9, 37, 2.75), (9, 7, 2.75), -20.2, (1600, 560), 'back'),
    '05-RoofPlan': ((9, 3.5, 30), (9, 3.5, 0), -20.2, (1600, 760), ''),
    '06-SectionStall3': ((9.2, 3.5, 2.75), (18, 3.5, 2.75), -9.4, (1000, 680), 'section'),
    '07-RearThreeQuarter': ((24.5, 16.5, 1.7), (9.5, 4.5, 2.6), 32, (1600, 900), 'back'),
    '08-StallEyeLevel': ((5.0, 1.65, 1.65), (2.6, 6.3, 1.75), 20, (1600, 900), 'in'),
    '09-StallRoof': ((8.95, 1.0, 1.6), (6.2, 5.6, 4.2), 18, (1600, 900), 'in'),
    '10-DoorEyeLevel': ((14.9, -2.75, 1.65), (15.75, .2, 1.85), 24, (1000, 1200), ''),
    '11-CapitalClose': ((2.3, -1.75, 1.7), (3.75, .1, 3.2), 32, (1200, 1000), ''),
    '12-CourtWalkup': ((8.4, -4.2, 1.65), (5.2, 3.0, 1.95), 24, (1600, 900), ''),
    '13-TackFromDoor': ((15.95, .75, 1.65), (15.95, 5.8, 1.15), 17, (1600, 1000), 'tack open'),
    '14-TackHarnessWall': ((16.45, 2.45, 1.6), (14.45, 3.35, 1.2), 22, (1500, 1000), 'tack open'),
    '15-SaddleCloth': ((15.55, 2.0, 1.55), (17.1, 3.15, .85), 28, (1300, 1000), 'tack open'),
    '16-Medallion': ((15.75, -1.15, 2.75), (16.0, 0, 3.05), 55, (1000, 900), ''),
    '17-DoorOpenThrough': ((16.25, -2.1, 1.65), (15.95, 3.5, 1.5), 24, (1000, 1200), 'tack open'),
    '90-QuoinCheck': ((17.3, -1.6, 1.4), (17.45, 0, 1.45), 45, (1000, 1000), ''),
    '91-EaveCorner': ((-2.2, -2.6, 2.6), (-.1, -.1, 3.75), 35, (1000, 1000), ''),
    '18-Collision': ((-7.2, -13.2, 6.6), (8.0, 2.6, 1.4), 38, (1600, 900), 'collision'),
}

studio = bpy.data.collections.new('PROOF_ONLY')
sc.collection.children.link(studio)
temp = []


def put(ob, keep=False):
    studio.objects.link(ob)
    if not keep:
        temp.append(ob)
    return ob


# temporary court: a plane just under datum, omitted inside the walls
gm = bpy.data.materials.new('PROOF_Ground')
gm.use_nodes = True
b = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
nz = gm.node_tree.nodes.new('ShaderNodeTexNoise')
nz.inputs['Scale'].default_value = 9
nz.inputs['Detail'].default_value = 9
cr = gm.node_tree.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (.24, .185, .12, 1), (.42, .345, .24, 1)
tc = gm.node_tree.nodes.new('ShaderNodeNewGeometry')
gm.node_tree.links.new(tc.outputs['Position'], nz.inputs['Vector'])
gm.node_tree.links.new(nz.outputs[0], cr.inputs[0])
gm.node_tree.links.new(cr.outputs[0], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = .95
me = bpy.data.meshes.new('PROOF_Ground')
o_, i_ = ((-90, -90), (110, -90), (110, 100), (-90, 100)), ((0, 0), (18, 0), (18, 7), (0, 7))
me.from_pydata([(x, y, -.006) for x, y in o_ + i_], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
me.materials.append(gm)
ground = put(bpy.data.objects.new('PROOF_Ground', me), True)

w = bpy.data.worlds.new('PROOF_Sky')
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (.50, .66, .92, 1)
sc.world = w
sl = bpy.data.lights.new('PROOF_Sun', 'SUN')
sl.angle = math.radians(.8)
sl.color = (1, .90, .74)
sun = put(bpy.data.objects.new('PROOF_Sun', sl), True)
cam = bpy.data.cameras.new('PROOF_Camera')
co = put(bpy.data.objects.new('PROOF_Camera', cam), True)
sc.camera = co

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 24 if fast else 40
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = .03
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 7
sc.cycles.diffuse_bounces = 4
sc.render.threads_mode, sc.render.threads = 'FIXED', 3
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Base Contrast'
sc.render.image_settings.file_format = 'PNG'


def area(loc, target, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new('PROOF_Area', 'AREA')
    l.size, l.energy, l.color = size, power, col
    o = put(bpy.data.objects.new('PROOF_Area', l))
    o.location = loc
    o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()


if '--backface' in args:                                   # QA mode: red where a polygon is seen from behind
    m = bpy.data.materials.new('PROOF_Backface')
    m.use_nodes = True
    t = m.node_tree
    g, e, mx = t.nodes.new('ShaderNodeNewGeometry'), t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    ins = [q for q in mx.inputs if q.type == 'RGBA']
    ins[0].default_value, ins[1].default_value = (.35, .35, .35, 1), (1, 0, 0, 1)
    t.links.new(g.outputs['Backfacing'], mx.inputs[0])
    t.links.new([q for q in mx.outputs if q.type == 'RGBA'][0], e.inputs[0])
    t.links.new(e.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    bpy.context.view_layer.material_override = m
leaf = bpy.data.objects['Door_Leaf']
for name, (loc, tgt, lens, size, opt) in VIEWS.items():
    if not want and name[0] == '9':
        continue
    if want and not any(name.startswith(q) or q in name for q in want):
        continue
    while temp:
        bpy.data.objects.remove(temp.pop())
    leaf.rotation_euler = (0, 0, math.radians(100) if 'open' in opt else 0)
    co.location = loc
    d = V(tgt) - V(loc)
    co.rotation_euler = (0, 0, 0) if abs(d.x) + abs(d.y) < 1e-6 else d.to_track_quat('-Z', 'Y').to_euler()
    cam.type = 'ORTHO' if lens < 0 else 'PERSP'
    cam.clip_start = .02
    if lens < 0:
        cam.ortho_scale = -lens
    else:
        cam.lens = lens
    rot = (52, 0, -32)
    if 'back' in opt:
        rot = (54, 0, 140)
    if 'west' in opt:
        rot = (54, 0, -62)
    sun.rotation_euler = [math.radians(a) for a in rot]
    sl.energy, bg.inputs[1].default_value, sc.view_settings.exposure = 4.2, .8, .25
    if 'in' in opt.split():
        sc.view_settings.exposure = 1.0
    if 'tack' in opt:
        sc.view_settings.exposure = 1.1
        area((16.1, .55, 2.9), (15.9, 4.5, .8), .7, 26, (1, .9, .76))
        area((15.9, 4.0, 3.45), (15.9, 4.0, 0), 1.6, 34, (1, .93, .82))
    if 'section' in opt:
        area((9.3, -2.5, 3.0), (12, 4, 2), 3, 160)
        sc.view_settings.exposure = .8
    col = 'collision' in opt
    root.hide_render = False
    for c in root.children:
        c.hide_render = (c.name.startswith('Collision')) != col
    if col:
        ly = bpy.context.view_layer.layer_collection.children[root.name]
        for i, c in enumerate(('Collision', 'Collision_Door')):
            ly.children[c].hide_viewport = False
            for j, o in enumerate(bpy.data.collections[c].objects):
                o.hide_render = o.name.startswith('UCX_Roof')
                if not o.data.materials:
                    m = bpy.data.materials.new('PROOF_Collision')
                    m.use_nodes = True
                    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
                    h = (hash(o.name[4:].rsplit('_', 1)[0]) % 97) / 97
                    p.inputs['Base Color'].default_value = (.15 + .6 * h, .25 + .4 * ((h * 7) % 1), .2 + .6 * ((h * 3) % 1), 1)
                    o.data.materials.append(m)
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 60 if fast else 100
    sub = os.path.join(HERE, 'Proofs')
    os.makedirs(sub, exist_ok=True)
    sc.render.filepath = os.path.join(sub, name + ('-backface' if '--backface' in args else '') + '.png')
    bpy.ops.render.render(write_still=True)
    print('PROOF', name)

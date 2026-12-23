"""CPU proofs.   blender -b Horse.blend -t 2 -P Source/horse_render.py -- OUTDIR SAMPLES [view,view...]"""
import bpy, sys, math, os
from mathutils import Vector
import addon_utils; addon_utils.enable('cycles')
a = sys.argv[sys.argv.index('--') + 1:]; out, smp = os.path.abspath(a[0]), int(a[1]); sc = bpy.context.scene
os.makedirs(out, exist_ok=True)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = smp; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.cycles.max_bounces = 5
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[1].default_value = .75
nt = w.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')   # ground-to-sky gradient, so eyes and coat have something real to reflect
nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0])
cr.color_ramp.elements[0].position = .0; cr.color_ramp.elements[0].color = (.55, .50, .42, 1); cr.color_ramp.elements[1].position = .55; cr.color_ramp.elements[1].color = (1.05, 1.08, 1.15, 1); e_ = cr.color_ramp.elements.new(.10); e_.color = (.86, .80, .70, 1)
s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.0; s.angle = .12; s.color = (1, .95, .86); key = bpy.data.objects.new('s', s); sc.collection.objects.link(key)
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (.60, .50, .37, 1); b.inputs['Roughness'].default_value = .95; g.data.materials.append(m)
cam = bpy.data.cameras.new('c'); cam.clip_start = .01; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
# name: (horse, camera, target, lens mm, resolution, key light yaw)
V = {'bay_side': ('Bay', (-9.5, .28, 1.35), (0, .28, .99), 125, (1500, 1200), -60), 'bay_front': ('Bay', (0, 9.5, 1.45), (0, 0, .99), 130, (800, 1200), 200),
     'bay_34': ('Bay', (-4.2, 6.6, 1.75), (0, .22, .95), 100, (1200, 1200), -110), 'bay_head': ('Bay', (-1.55, 2.55, 1.72), (-.05, 1.17, 1.64), 70, (1200, 1200), -110),
     'bay_headside': ('Bay', (-2.4, 1.25, 1.68), (0, 1.17, 1.65), 78, (1200, 1050), -60), 'bay_eye': ('Bay', (-.95, 1.70, 1.76), (-.16, 1.225, 1.71), 85, (1000, 850), -110),
     'bay_muzzle': ('Bay', (-.8, 2.15, 1.50), (-.12, 1.43, 1.44), 80, (1000, 850), -120),
     'bay_lips': ('Bay', (-.55, 2.25, 1.12), (-.12, 1.45, 1.39), 85, (900, 750), -150),
     'grey_eye': ('Grey', (.95, 1.70, 1.72), (.15, 1.245, 1.665), 85, (1000, 850), 110), 'bay_headfront': ('Bay', (-.35, 4.2, 1.70), (-.06, 1.2, 1.66), 135, (900, 1100), -150),
     'bay_joints_fore': ('Bay', (-2.3, 2.0, .45), (-.10, .60, .33), 85, (800, 1000), -100), 'bay_joints_hind': ('Bay', (-2.6, .35, .5), (-.10, -.72, .36), 85, (800, 1000), -70),
     'bay_offside': ('Bay', (3.2, 2.6, 1.9), (0, .85, 1.55), 70, (1000, 850), 110),
     'grey_offside': ('Grey', (-3.2, 2.6, 1.9), (0, .85, 1.50), 70, (1000, 850), -110),
     'bay_rear': ('Bay', (-3.8, -5.6, 1.6), (0, -.05, .9), 90, (1100, 1100), -40), 'bay_legs': ('Bay', (-2.6, 2.4, .55), (-.05, .05, .42), 42, (1300, 850), -100),
     'grey_side': ('Grey', (9.5, .28, 1.35), (0, .28, .99), 125, (1500, 1200), 60), 'grey_head': ('Grey', (1.55, 2.55, 1.70), (.05, 1.17, 1.59), 70, (1200, 1200), 110),
     'grey_34': ('Grey', (4.2, 6.6, 1.75), (0, .22, .95), 100, (1200, 1200), 110), 'grey_rear': ('Grey', (3.8, -5.6, 1.6), (0, -.05, .9), 90, (1100, 1100), 40),
     'bay_sole': ('Bay', (-.35, 1.0, -.55), (-.14, .70, .03), 60, (800, 700), -110), 'pair_eye_level': ('Both', (-1.2, 6.2, 1.65), (.95, .1, 1.0), 45, (1500, 950), -120)}
for v in (a[2].split(',') if len(a) > 2 else list(V)):
    h, p, t, lens, res, yaw = V[v]; off = bpy.data.objects['Grey_Root'].location if h == 'Grey' else Vector((0, 0, 0))
    for c in ('Bay', 'Grey'): bpy.data.collections[c].hide_render = h not in (c, 'Both')
    g.hide_render = v == 'bay_sole'
    p = Vector(p) + off; t = Vector(t) + off; co.location = p; co.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.lens = lens
    key.rotation_euler = (math.radians(48), 0, math.radians(yaw)); sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(out, v + '.png'); bpy.ops.render.render(write_still=True)

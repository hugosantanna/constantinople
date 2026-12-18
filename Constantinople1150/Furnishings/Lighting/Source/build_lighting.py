"""Build the lighting kit of Hagia Sophia, c. 1150: polykandela, single lamps,
a standing candelabrum, glass lamps and a chain kit.

Run headless (after make_textures.py):
    blender -b --factory-startup -P build_lighting.py -- [--render all|none|a,b,...]
            [--res 1600 1000] [--samples 48] [--no-export]

Builds every piece twice (LOD0 and LOD1) at the origin, bakes a Grime
vertex-colour layer, exports one GLB per piece and LOD into the folder above,
arranges the LOD0 pieces in a catalogue room, saves LightingKit.blend, writes
LightingKit.report.json and renders EEVEE previews into ../Preview.
Everything is deterministic (fixed seeds, no time or machine input).
"""
import bpy
import json
import math
import os
import random
import sys

from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit as K          # noqa: E402
import pieces as P       # noqa: E402
from kit import MeshB, log, X, Y, Z  # noqa: E402

ROOT = os.path.dirname(HERE)
PREVIEW = os.environ.get('LIGHT_PREVIEW') or os.path.join(ROOT, 'Preview')   # LIGHT_PREVIEW: scratch folder for test renders


# ---------------------------------------------------------------- grime vertex colours
def bake_grime(piece):
    """Per-vertex dirt for the metal and wax of one piece, stored as the colour
    layer 'Grime' (white is clean): short-range occlusion, a veil of soot on
    whatever faces upward on a hanging fitting, more soot close above a flame,
    and rising dirt near the floor on a standing one."""
    meshes = [o for o in piece.objs if o.data.materials[0].name not in ('Glass', 'LampFill')]
    if not meshes:
        return
    verts, polys = [], []
    for o in piece.objs:
        mw = o.matrix_world
        base = len(verts)
        verts.extend(mw @ v.co for v in o.data.vertices)
        polys.extend(tuple(base + i for i in q.vertices) for q in o.data.polygons)
    tree = BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0)
    r = random.Random(7)
    dirs = []
    while len(dirs) < 8:
        dirs.append(Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1)) + 0.25)).normalized())
    flames = [f.matrix_world.translation.copy() for f in piece.flames]
    reach = 0.035
    tint = Vector((0.40, 0.36, 0.32))
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        rot = mw.to_3x3()
        ca = me.color_attributes.new('Grime', 'FLOAT_COLOR', 'POINT')
        cols = []
        wax = me.materials[0].name == 'Wax'
        for v in me.vertices:
            pt = mw @ v.co
            n = (rot @ v.normal).normalized()
            t = n.orthogonal().normalized()
            b = n.cross(t)
            occ = 0.0
            for d in dirs:
                hit = tree.ray_cast(pt + n * 0.0012, t * d.x + b * d.y + n * d.z, reach)
                if hit[0] is not None:
                    occ += 1 - hit[3] / reach
            k = min(1.0, occ / len(dirs) * 1.5)
            if piece.hanging:
                k += 0.34 * K.smooth(0.2, 0.9, n.z) * (0.75 + 0.25 * K.vnoise(pt.x * 14, pt.y * 14, pt.z * 9))    # soot settles on top
                k += 0.10 * K.smooth(-0.9, -0.2, -abs(n.z)) * 0
            else:
                k = max(k, 0.5 * math.exp(-max(pt.z, 0) / 0.10) * (0.6 + 0.4 * K.vnoise(pt.x * 9, pt.y * 9)))
                k += 0.16 * K.smooth(0.3, 0.9, n.z)
            for f in flames:                              # smoke straight above each flame
                dz = pt.z - f.z
                if 0.0 < dz < 0.6:
                    rad = math.hypot(pt.x - f.x, pt.y - f.y)
                    k += 0.5 * math.exp(-(rad / (0.03 + 0.12 * dz)) ** 2) * (1 - dz / 0.6)
            k = min(1.0, k) * (0.6 if wax else 1.0)
            c = Vector((1, 1, 1)).lerp(tint, k)
            cols.extend((c.x, c.y, c.z, 1.0))
        ca.data.foreach_set('color', cols)
        me.color_attributes.active_color = ca
        try:
            me.color_attributes.render_color_index = 0
        except Exception:
            pass


# ---------------------------------------------------------------- export
def export_glb(piece):
    objs = piece.all_objects()
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = piece.root
    path = os.path.join(ROOT, piece.name + piece.sfx + '.glb')
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_cameras=False,
              export_lights=False, export_yup=True, export_tangents=False, export_image_format='AUTO')
    try:
        bpy.ops.export_scene.gltf(export_vertex_color='ACTIVE', export_all_vertex_colors=False, **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    return os.path.getsize(path)


# ---------------------------------------------------------------- catalogue room (preview only)
PLACE = {  # LOD0 piece -> ('plate', x, y, height of its plate or pan above the floor) or ('at', x, y, z of the origin)
    'Polykandelon_Disc': ('plate', -3.55, 0.0, 2.55), 'Polykandelon_Cross': ('plate', -2.15, 0.0, 2.80),
    'Lamp_SilverDish': ('plate', 1.00, 0.0, 2.25), 'Lamp_GlassSingle': ('plate', 1.90, 0.0, 2.05),
    'Candelabrum_Standing': ('at', 0.10, -0.20, 0.0),
    'Lamp_Glass_Conical': ('at', 1.62, -1.325, 1.214), 'Lamp_Glass_Goblet': ('at', 1.90, -1.325, 1.213), 'Lamp_Glass_HandledCup': ('at', 2.18, -1.325, 1.238),
    'Chain_Large_1m': ('at', 2.85, 0.0, 2.722), 'Chain_Medium_1m': ('at', 3.15, 0.0, 2.722), 'Chain_Small_1m': ('at', 3.42, 0.0, 2.722),
    'Chain_Twisted_1m': ('at', 3.62, 0.0, 2.722), 'Chain_Rod_1m': ('at', 3.80, 0.0, 2.722), 'Hook_Large': ('at', 4.00, 0.0, 2.722), 'Hook_Small': ('at', 4.17, 0.0, 2.722),
    'SLink_Large': ('at', 4.33, 0.0, 2.722), 'SLink_Small': ('at', 4.50, 0.0, 2.722), 'Suspension_Roundel': ('at', 4.70, 0.0, 2.722),
    'Chain_SpacerDisc': ('at', 4.92, 0.0, 2.722),
}
CEIL = 6.2
RAIL_Z = 2.74


def stone(name, a, b, scale):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    no = nt.nodes.new('ShaderNodeTexNoise')
    no.inputs['Scale'].default_value = scale
    no.inputs['Detail'].default_value = 8.0
    nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*a, 1)
    ramp.color_ramp.elements[1].color = (*b, 1)
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[1].position = 0.7
    nt.links.new(no.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bsdf.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    nt.links.new(no.outputs[0], bump.inputs['Height'])
    nt.links.new(bump.outputs[0], bsdf.inputs['Normal'])
    bsdf.inputs['Roughness'].default_value = 0.85
    return m


def quad(mb, pts, facing):
    mb.face(pts, [(0, 0), (1, 0), (1, 1), (0, 1)], facing)


def boxm(mb, lo, hi):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    quad(mb, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], -Y)
    quad(mb, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], Y)
    quad(mb, [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], -X)
    quad(mb, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], X)
    quad(mb, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], Z)
    quad(mb, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], -Z)


def build_room(pieces):
    """A dim neutral stone room, a 1.70 m figure, and what the pieces hang from."""
    wall = MeshB('Room', stone('RoomStone', (0.12, 0.11, 0.10), (0.20, 0.185, 0.165), 3.0), None)
    x0, x1, y0, y1 = -5.8, 6.2, -12.0, 2.2
    quad(wall, [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], Z)
    quad(wall, [(x0, y0, CEIL), (x1, y0, CEIL), (x1, y1, CEIL), (x0, y1, CEIL)], -Z)
    quad(wall, [(x0, y1, 0), (x1, y1, 0), (x1, y1, CEIL), (x0, y1, CEIL)], -Y)
    quad(wall, [(x0, y0, 0), (x1, y0, 0), (x1, y0, CEIL), (x0, y0, CEIL)], Y)
    quad(wall, [(x0, y0, 0), (x0, y1, 0), (x0, y1, CEIL), (x0, y0, CEIL)], X)
    quad(wall, [(x1, y0, 0), (x1, y1, 0), (x1, y1, CEIL), (x1, y0, CEIL)], -X)
    wall.build(coll='PreviewOnly')
    # plinth and a lath rack for the three loose glass lamps
    pl = MeshB('Plinth', stone('PlinthStone', (0.20, 0.185, 0.165), (0.30, 0.28, 0.25), 9.0), None)
    boxm(pl, (1.40, -1.52, 0.0), (2.40, -1.13, 1.04))
    pl.build(coll='PreviewOnly')
    wd = MeshB('Rack', K.plain('RackWood', (0.16, 0.10, 0.06), rough=0.75), None)
    for xa in (1.42, 2.33):
        boxm(wd, (xa, -1.42, 1.04), (xa + 0.05, -1.23, 1.18))
    for ya in (-1.325 - 0.051, -1.325 + 0.023):
        boxm(wd, (1.42, ya, 1.18), (2.38, ya + 0.028, 1.208))
    wd.build(coll='PreviewOnly')
    # figure
    fg = MeshB('ScaleFigure_1m70', K.plain('PlaceholderCloth', (0.10, 0.075, 0.07), rough=0.9), math.radians(60))
    fg.lathe([(0.0, 0.0), (0.26, 0.0), (0.27, 0.05), (0.23, 0.5), (0.21, 0.95), (0.24, 1.18), (0.25, 1.34), (0.18, 1.43), (0.065, 1.47), (0.06, 1.50)], 14)
    fg.lathe([(0.0, 1.47)] + [(0.105 * math.sin(math.pi * k / 8), 1.595 - 0.105 * math.cos(math.pi * k / 8)) for k in range(1, 8)] + [(0.0, 1.70)], 12)
    fo = fg.build(coll='PreviewOnly')
    fo.location = (-0.95, 0.15, 0.0)
    # chains from the ceiling to every hanging piece, an iron rail for the chain kit, a swag on the wall
    ir = MeshB('Preview_Chains', K.pbr('Iron'), math.radians(40))
    for name in ('Polykandelon_Disc', 'Polykandelon_Cross', 'Lamp_SilverDish', 'Lamp_GlassSingle'):
        o = pieces[name].root.location
        kind = 'large' if 'Poly' in name else 'small'
        K.hang_chain(ir, (o.x, o.y, CEIL), (o.x, o.y, o.z + (0.004 if kind == 'large' else 0.002)), kind, seed=len(name), lod=1, twist=0.02, ref=X, roll0=math.pi / 2)
    ir.tube([(2.62, 0, RAIL_Z), (3.4, 0.004, RAIL_Z - 0.004), (4.3, -0.003, RAIL_Z + 0.002), (5.12, 0, RAIL_Z)], 0.011, sides=6)
    for xa in (2.66, 5.08):
        K.ring_link(ir, (xa, 0, RAIL_Z + 0.014), X, 0.028, 0.008, 1)
        K.hang_chain(ir, (xa, 0, CEIL), (xa, 0, RAIL_Z + 0.036), 'large', seed=int(xa * 10), lod=1, ref=X)
    for (xa, xb, za, zb, slack, kind) in ((2.7, 5.3, 4.25, 4.05, 0.10, 'large'), (2.9, 5.0, 3.55, 3.70, 0.05, 'medium')):
        for (xx, zz) in ((xa, za), (xb, zb)):
            K.hook(ir, (xx, 2.13, zz + 0.10), size=0.13, d=0.011, lod=0, yaw=math.pi / 2)
        K.hang_chain(ir, (xa, 2.13 - 0.03, za), (xb, 2.13 - 0.03, zb), kind, slack=slack, seed=int(xa * 7), lod=0, twist=0.06)
    ir.build(coll='PreviewOnly')


def arrange(pieces):
    for name, (how, x, y, z) in PLACE.items():
        pc = pieces[name]
        zz = z - pc.info['plate_z'] if how == 'plate' else z
        pc.root.location = (x, y, zz)
    bpy.context.view_layer.update()


def shots(pieces):
    """name -> (camera position, target, lens, mode, exposure)."""
    def o(n):
        return pieces[n].root.location
    d, c, s, g, cs = o('Polykandelon_Disc'), o('Polykandelon_Cross'), o('Lamp_SilverDish'), o('Lamp_GlassSingle'), o('Candelabrum_Standing')
    dz = d.z + pieces['Polykandelon_Disc'].info['plate_z']
    cz = c.z + pieces['Polykandelon_Cross'].info['plate_z']
    sz = s.z + pieces['Lamp_SilverDish'].info['plate_z']
    gz = g.z + pieces['Lamp_GlassSingle'].info['plate_z']
    sh = {
        '01_catalogue': ((0.55, -10.9, 2.35), (0.55, 0, 2.75), 35, 'cat', 1.4),
        '02_polykandelon_disc': ((d.x - 1.05, -1.75, dz + 0.80), (d.x, 0, dz + 0.22), 36, 'lit', 1.9),
        '03_polykandelon_cross': ((c.x + 1.10, -1.75, cz + 0.80), (c.x, 0, cz + 0.20), 36, 'lit', 1.9),
        '04_lamp_silver_dish': ((s.x - 0.46, -0.90, sz + 0.34), (s.x, 0, sz + 0.11), 45, 'lit', 2.4),
        '05_lamp_glass_single': ((g.x + 0.33, -0.93, gz + 0.33), (g.x, 0, gz + 0.115), 45, 'lit', 2.4),
        '06_candelabrum': ((cs.x + 1.0, -2.85, 1.15), (cs.x, cs.y, 0.84), 35, 'lit', 3.2),
        '07_candelabrum_top': ((cs.x + 0.42, cs.y - 0.72, 1.66), (cs.x, cs.y, 1.44), 50, 'lit', 2.2),
        '08_glass_lamps': ((1.90, -2.30, 1.37), (1.90, -1.325, 1.19), 50, 'lit', 2.4),
        '09_chain_kit': ((3.90, -2.75, 2.45), (3.90, 0.3, 2.42), 40, 'cat', 2.5),
        '10_polykandelon_from_below': ((d.x + 0.05, 0.08, 1.55), (d.x, 0, dz + 2.0), 22, 'lit', 2.2),
        '11_daylight_disc': ((d.x - 1.05, -1.75, dz + 0.80), (d.x, 0, dz + 0.22), 36, 'day', -0.9),
        '12_daylight_cross': ((c.x + 0.25, -1.30, cz - 0.75), (c.x, 0, cz + 0.25), 30, 'day', -0.6),
        '13_daylight_silver_dish': ((s.x - 0.42, -0.80, sz - 0.22), (s.x, 0, sz + 0.10), 45, 'day', -0.9),
        '14_daylight_candelabrum': ((cs.x + 1.0, -2.85, 1.15), (cs.x, cs.y, 0.84), 35, 'day', -0.9),
        '16_lod1_at_seven_metres': ((-1.2, -7.0, 1.65), (-1.2, 0, 2.55), 35, 'lod1', 1.7),
        '15_daylight_openwork_from_below': (((d.x + c.x) / 2, -0.05, 0.75), ((d.x + c.x) / 2, 0, 5.0), 21, 'day', -0.2),
    }
    return sh


STATE = {}


def setup_preview(pieces, samples):
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    ee = sc.eevee
    ee.taa_render_samples = samples
    for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True), ('shadow_ray_count', 2), ('shadow_step_count', 6),
                      ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('use_fast_gi', True), ('volumetric_tile_size', '4'), ('volumetric_samples', 128),
                      ('volumetric_end', 30.0), ('use_volumetric_shadows', False)):
        try:
            setattr(ee, attr, val)
        except Exception as e:
            log('eevee setting skipped:', attr, e)
    try:
        ee.ray_tracing_options.resolution_scale = '2'
        ee.ray_tracing_options.trace_max_roughness = 0.5
        ee.ray_tracing_method = 'SCREEN'
    except Exception as e:
        log('raytracing options skipped:', e)
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    w = bpy.data.worlds.new('World')
    w.use_nodes = True
    sc.world = w
    pc = K.collection('PreviewOnly')

    def light(name, kind, loc, energy, colour, **kw):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy
        d.color = colour
        for k, v in kw.items():
            try:
                setattr(d, k, v)
            except Exception as e:
                log('light setting skipped:', k, e)
        ob = bpy.data.objects.new(name, d)
        ob.location = loc
        pc.objects.link(ob)
        return ob
    lamps = []
    for name, p in pieces.items():
        for i, (pos, watts) in enumerate(p.lights):
            lo = light('Glow_%s_%d' % (name, i), 'POINT', p.root.matrix_world @ Vector(pos), watts, (1.0, 0.62, 0.30), shadow_soft_size=0.06, volume_factor=1.0)
            lamps.append(lo)
    fill = light('Fill', 'AREA', (0.5, -7.0, 5.6), 260.0, (0.70, 0.78, 1.0), shape='RECTANGLE', size=10.0, size_y=4.0, specular_factor=0.5, volume_factor=0.0)
    fill.rotation_euler = (math.radians(50), 0, 0)
    sun = light('DaySun', 'SUN', (0, 0, 8), 4.0, (1.0, 0.93, 0.82), angle=math.radians(3.0), volume_factor=0.0)
    sun.rotation_euler = (Vector((0.45, 0.75, -0.62))).to_track_quat('-Z', 'Y').to_euler()
    sky = light('DaySky', 'AREA', (0.5, -6.0, 4.5), 3800.0, (0.78, 0.86, 1.0), shape='RECTANGLE', size=11.0, size_y=6.0, specular_factor=1.0, volume_factor=0.0)
    sky.rotation_euler = (math.radians(62), 0, 0)
    bounce = light('DayBounce', 'AREA', (0.5, -2.5, 0.2), 900.0, (1.0, 0.92, 0.82), shape='RECTANGLE', size=11.0, size_y=6.0, specular_factor=0.3, volume_factor=0.0)
    bounce.rotation_euler = (math.radians(180 - 12), 0, 0)
    try:
        lp = bpy.data.lightprobes.new('RoomProbe', 'SPHERE')
        lp.influence_distance = 14.0
        lp.clip_start = 0.2
        lp.clip_end = 30.0
        po = bpy.data.objects.new('RoomProbe', lp)
        po.location = (0.5, -2.0, 2.2)
        pc.objects.link(po)
    except Exception as e:
        log('light probe skipped:', e)
    for name, (loc, target, lens, mode, expo) in shots(pieces).items():
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.sensor_width = 36
        cd.clip_start = 0.03
        cd.clip_end = 60
        co = bpy.data.objects.new('Cam_' + name, cd)
        co.location = loc
        co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        pc.objects.link(co)
    STATE.update(lamps=lamps, fill=fill, day=[sun, sky, bounce], world=w,
                 flames=[f for p in pieces.values() for f in p.flames])


def set_mode(mode, expo):
    sc = bpy.context.scene
    day = mode == 'day'
    for o in STATE['lamps'] + STATE['flames']:
        o.hide_render = day
    for o in STATE['day']:
        o.hide_render = not day
    STATE['fill'].hide_render = day
    STATE['fill'].data.energy = 420.0 if mode == 'cat' else 110.0
    bg = STATE['world'].node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.55, 0.66, 0.85, 1) if day else (0.30, 0.36, 0.50, 1)
    bg.inputs[1].default_value = 0.35 if day else 0.012
    sc.view_settings.exposure = expo


def render(pieces, pieces1, keys, res):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 90
    os.makedirs(PREVIEW, exist_ok=True)
    for name, (loc, target, lens, mode, expo) in shots(pieces).items():
        if keys != 'all' and name[:2] not in keys:
            continue
        if mode == 'lod1':                              # the distant models, standing in for the near ones
            lcs = bpy.context.view_layer.layer_collection.children
            lcs['Kit_LOD1'].exclude, lcs['Kit'].exclude = False, True
            for n, pc in pieces1.items():
                pc.root.location = pieces[n].root.location
            set_mode('cat', expo)
            sc.camera = bpy.data.objects['Cam_' + name]
            sc.render.filepath = os.path.join(PREVIEW, name + '.jpg')
            bpy.ops.render.render(write_still=True)
            lcs['Kit_LOD1'].exclude, lcs['Kit'].exclude = True, False
            log('rendered', name)
            continue
        set_mode(mode, expo)
        sc.camera = bpy.data.objects['Cam_' + name]
        sc.render.filepath = os.path.join(PREVIEW, name + '.jpg')
        bpy.ops.render.render(write_still=True)
        log('rendered', name)
    set_mode('lit', 1.0)


# ---------------------------------------------------------------- main
def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    keys, res, samples, do_export = 'all', (1600, 1000), 48, True
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--render':
            v = argv[i + 1]
            keys = v if v in ('all', 'none') else v.split(',')
            i += 1
        elif a == '--res':
            res = (int(argv[i + 1]), int(argv[i + 2]))
            i += 2
        elif a == '--samples':
            samples = int(argv[i + 1])
            i += 1
        elif a == '--no-export':
            do_export = False
        i += 1
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    try:
        bpy.context.preferences.filepaths.save_version = 0
    except Exception:
        pass
    report = {}
    pieces, pieces1 = {}, {}
    for lod in (0, 1):
        for name, fn, budget in P.BUILDERS:
            pc = fn(lod)
            bpy.context.view_layer.update()
            bake_grime(pc)
            size = export_glb(pc) if do_export else 0
            tris = pc.tris()
            rep = report.setdefault(name, {'budget': budget})
            rep['lod%d' % lod] = dict(triangles=tris, file=name + pc.sfx + '.glb', bytes=size, meshes=len(pc.objs), flames=len(pc.flames))
            if lod:
                pieces1[name] = pc
            if lod == 0:
                pieces[name] = pc
                bb = [o.matrix_world @ Vector(c) for o in pc.objs for c in o.bound_box]
                rep['size_m'] = [round(max(v[k] for v in bb) - min(v[k] for v in bb), 3) for k in range(3)]
                rep['lowest_m'] = round(min(v.z for v in bb), 3)
                rep['info'] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in pc.info.items()}
                rep['lights'] = [[round(c, 3) for c in pos] + [w] for pos, w in pc.lights]
            log('%-24s LOD%d %6d tris %8.2f MB' % (name, lod, tris, size / 1e6), ' '.join('%s=%d' % (o.name.replace('_LOD1', '').split('_')[-1], sum(len(q.vertices) - 2 for q in o.data.polygons)) for o in pc.objs))
    arrange(pieces)
    build_room(pieces)
    setup_preview(pieces, samples)
    lc = bpy.context.view_layer.layer_collection.children.get('Kit_LOD1')
    if lc:
        lc.exclude = True                               # LOD1 stays in the file, out of the way
    with open(os.path.join(ROOT, 'LightingKit.report.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(report, f, indent=1, sort_keys=True)
    set_mode('lit', 1.0)
    bpy.context.scene.camera = bpy.data.objects['Cam_01_catalogue']
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'LightingKit.blend'), relative_remap=True)
    log('saved LightingKit.blend')
    if keys != 'none':
        render(pieces, pieces1, keys, res)
    log('done')


main()

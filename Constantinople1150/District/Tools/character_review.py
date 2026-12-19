"""Matched CPU reference views of clothed street residents.

Use the district Python to export the posed, quantized runtime vertices,
then run this file in background Blender to render them. No game content
or fitted actors are loaded. See Docs/StreetDress.md for examples.
"""
import argparse
import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np


DISTRICT = Path(__file__).resolve().parents[1]


def export(opt, folder):
    from ensemble import motion, packed, sections, surfaces
    from wardrobe import TAILORS
    names = opt.cast
    figures = []
    for name in names:
        subject = TAILORS[name]()
        pose = motion(subject.rig, opt.phase, opt.clip, subject.name)
        eye = (pose.pos('globe_l') + pose.pos('globe_r')) * .5
        mats, v, f = packed(list(sections(subject)), opt.lod,
                            (np.mean(subject.a.eye, axis=0), subject.k))
        weights = np.zeros((len(v), len(subject.rig.names)), dtype='f')
        np.put_along_axis(weights, v['bones'], v['weights'] / 255., axis=1)
        corner = v['corner']
        pos, normal = pose.transform(corner['pos'], corner['normal'], weights)
        arrays = dict(xyz=pos.astype('f'), normal=normal.astype('f'),
                      uv=corner['uv'], detail=corner['detail'], rgba=corner['rgba'], faces=f)
        assert all(np.isfinite(arr).all() for arr in arrays.values()), name
        np.savez(folder / (name + '.npz'), **arrays)
        figures.append(dict(name=name, eye=list(eye), mats=mats))
        print(name, len(v), 'vertices', len(f), 'triangles', flush=True)
    recipes = {key: surfaces[key] for p in figures for key in p['mats']}
    if opt.freeze:
        maps = folder / 'Maps'
        maps.mkdir(exist_ok=True)
        keys = {r[f] for r in recipes.values()
                for f in ('colorMap', 'normalMap', 'armMap') if f in r}
        if any(r.get('relief') for r in recipes.values()):
            keys.update(('Expression_M', 'Expression_N'))
        if any(r.get('face') for r in recipes.values()):
            keys.add('Visage_N')
        for key in keys:
            shutil.copyfile(DISTRICT / 'Art' / 'Textures' / (key + '.png'),
                            maps / (key + '.png'))
    folder.joinpath('cast.json').write_text(json.dumps(dict(
        figures=figures, recipes=recipes, clip=opt.clip, phase=opt.phase,
        lod=opt.lod, frozen=opt.freeze), indent=2), 'utf-8')


def material(bpy, name, rec, maps):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    link = tree.links.new
    new = tree.nodes.new
    shader = tree.nodes['Principled BSDF'].inputs

    def texture(key, srgb=False, coords=None):
        tex = new('ShaderNodeTexImage')
        path = maps / (key + '.png')
        tex.image = bpy.data.images.load(str(path), check_existing=True)
        tex.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
        if coords is not None:
            link(coords, tex.inputs[0])
        return tex.outputs[0]

    def math_node(a, b, operation='MULTIPLY'):
        node = new('ShaderNodeVectorMath')
        node.operation = operation
        link(a, node.inputs[0])
        if isinstance(b, list):
            node.inputs[1].default_value = b
        else:
            link(b, node.inputs[1])
        return node.outputs[0]

    cloth = new('ShaderNodeVertexColor')
    cloth.layer_name = 'Tint'
    col = math_node(cloth.outputs[0], rec['color'])
    normal = None
    if rec.get('colorMap'):
        col = math_node(col, texture(rec['colorMap'], srgb=True))
    if rec.get('face'):
        uv = new('ShaderNodeUVMap')
        uv.uv_map = 'Fabric'
        tiled = math_node(uv.outputs[0], [17.3, 17.3, 1.])
        normal = texture('Visage_N', coords=tiled)
    if rec.get('relief'):
        uv = new('ShaderNodeUVMap')
        uv.uv_map = 'Expression'
        masks = new('ShaderNodeSeparateXYZ')
        link(texture('Expression_M', coords=uv.outputs[0]), masks.inputs[0])
        for channel, base, colour in [(0, .14, [-.946, -1., -1.]), (1, .19, [-.082, -.619, -.718])]:
            delta = math_node(masks.outputs[channel], [-base] * 3, 'ADD')
            factor = math_node(math_node(delta, colour), cloth.outputs[1])
            col = math_node(col, math_node(factor, [1.] * 3, 'ADD'))
        slope = texture('Expression_N', coords=uv.outputs[0])
        relief = math_node(math_node(slope, [-.5] * 3, 'ADD'), [.488, .488, 0.])
        normal = math_node(normal, math_node(relief, cloth.outputs[1]), 'ADD')
    link(col, shader['Base Color'])
    shader['Roughness'].default_value = rec['rough']
    shader['Metallic'].default_value = rec['metal']
    if rec.get('armMap'):
        masks = new('ShaderNodeSeparateXYZ')
        link(texture(rec['armMap']), masks.inputs[0])
        for i, slot in [(1, 'Roughness'), (2, 'Metallic')]:
            scale = new('ShaderNodeMath')
            scale.operation = 'MULTIPLY'
            scale.inputs[1].default_value = shader[slot].default_value
            link(masks.outputs[i], scale.inputs[0])
            link(scale.outputs[0], shader[slot])
    if rec.get('normalMap'):
        normal = texture(rec['normalMap'])
    if normal is not None:
        inv = math_node(normal, [1., -1., 1.])
        dx = new('ShaderNodeVectorMath')
        dx.operation = 'ADD'
        dx.inputs[1].default_value = (0., 1., 0.)
        link(inv, dx.inputs[0])
        tangent = new('ShaderNodeNormalMap')
        link(dx.outputs[0], tangent.inputs['Color'])
        link(tangent.outputs[0], shader['Normal'])
    if rec.get('face'):
        # Approximation only. Inspect the actual subsurface shader in Regia.
        shader['Roughness'].default_value = rec['rough'] * .64
        shader['Subsurface Weight'].default_value = .08
        shader['Subsurface Scale'].default_value = .002
    if rec.get('nap'):
        shader['Sheen Weight'].default_value = .09
    return mat


def figure(bpy, folder, person, materials):
    mesh = bpy.data.meshes.new(person['name'])
    with np.load(folder / (person['name'] + '.npz')) as a:
        xyz = a['xyz']
        faces = a['faces']
        ids = np.ascontiguousarray(faces[:, 2::-1].ravel())
        mesh.vertices.add(len(xyz))
        mesh.vertices.foreach_set('co', xyz.ravel())
        mesh.loops.add(len(ids))
        mesh.loops.foreach_set('vertex_index', ids)
        mesh.polygons.add(len(faces))
        mesh.polygons.foreach_set('loop_start', np.arange(len(faces), dtype='i') * 3)
        for key in person['mats']:
            mesh.materials.append(materials[key])
        mesh.polygons.foreach_set('material_index', faces[:, 3].copy())
        mesh.polygons.foreach_set('use_smooth', np.ones(len(faces), dtype=bool))
        mesh.update(calc_edges=True)
        uv = a['uv'][ids]
        uv[:, 1] = 1. - uv[:, 1]
        mesh.uv_layers.new(name='Fabric').data.foreach_set('uv', uv.ravel())
        if 'detail' in a:
            detail = a['detail'][ids]
            detail[:, 1] = 1. - detail[:, 1]
            mesh.uv_layers.new(name='Expression').data.foreach_set('uv', detail.ravel())
            mesh.uv_layers['Fabric'].active_render = True
        tint = mesh.color_attributes.new(name='Tint', type='FLOAT_COLOR', domain='POINT')
        tint.data.foreach_set('color', a['rgba'].astype('f').ravel() / 255.)
        mesh.normals_split_custom_set_from_vertices(a['normal'])
    obj = bpy.data.objects.new(person['name'], mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def render(opt, folder):
    import bpy
    from mathutils import Vector
    data = json.loads((folder / 'cast.json').read_text('utf-8'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = opt.samples
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.world = bpy.data.worlds.new('Daylight')
    scene.world.color = (.42, .49, .61)
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    maps = folder / 'Maps' if data.get('frozen') else DISTRICT / 'Art' / 'Textures'
    recipes = {k: material(bpy, k, r, maps) for k, r in data['recipes'].items()}
    people = [(figure(bpy, folder, p, recipes), Vector(p['eye'])) for p in data['figures']]
    for direction, power, size, color in [
            ((3., 3.2, 4.5), 520., 2.7, (1., .88, .77)),
            ((-3., -2., 3.6), 430., 2., (.86, .93, 1.))]:
        bpy.ops.object.light_add(type='AREA', location=direction)
        lamp = bpy.context.object
        lamp.rotation_euler = (Vector((0., 0., 1.2)) - lamp.location).to_track_quat('-Z', 'Y').to_euler()
        lamp.data.energy, lamp.data.size, lamp.data.color = power, size, color
    bpy.ops.mesh.primitive_plane_add(size=65.)
    floor = bpy.context.object
    stage = bpy.data.materials.new('Ground')
    stage.diffuse_color = (.12, .11, .10, 1.)
    floor.data.materials.append(stage)
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type = 'ORTHO'
    cam.data.clip_start = .1
    for view in opt.views:
        # Width per subject, field height, target z, relative to the eyes.
        span, height, z, relative = {
            'body': (.78, 2.05, .92, False),
            'bust': (.61, .78, 1.375, True),
            'eyes': (.335, .405, 1.563, True),
            'belt': (.64, .62, 1.04, False),
            'boots': (.55, .54, .234, False),
        }[view]
        width = len(people) * span
        for i, (obj, eye) in enumerate(people):
            obj.rotation_euler.z = math.radians(opt.angle)
            offset = Vector(((.5 * (len(people) - 1) - i) * span, 0., 0.))
            if relative:
                offset += Vector((0., 0., 1.6)) - obj.rotation_euler.to_matrix() @ eye
            obj.location = offset
        cam.location = (0., 5., z + .1)
        cam.rotation_euler = Vector((0., -5., -.1)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = max(width, height)
        scene.render.resolution_x = opt.width
        scene.render.resolution_y = int(round(opt.width * height / width))
        scene.render.filepath = str(folder / (view + '.png'))
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    rendering = '--' in sys.argv
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label')
    parser.add_argument('--views', nargs='+', default=['body', 'bust'])
    parser.add_argument('--angle', type=float, default=12.)
    parser.add_argument('--samples', type=int, default=4)
    parser.add_argument('--width', type=int, default=1184)
    parser.add_argument('--lod', type=int, choices=range(4), default=0)
    parser.add_argument('--freeze', action='store_true', help='Save copies of the charts for comparison')
    parser.add_argument('--cast', nargs='+', default=['Buyer', 'Carver', 'Dyer', 'Pilgrim'])
    parser.add_argument('--phase', type=float, default=.387)
    parser.add_argument('--clip', choices=['Idle', 'Talk', 'Walk'], default='Idle')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if rendering else None)
    if not args.label.replace('_', '').isalnum():
        parser.error('Use letters, numbers and underscores in the label.')
    out = DISTRICT / 'Checks' / 'StreetDress' / args.label
    out.mkdir(exist_ok=True, parents=True)
    (render if rendering else export)(args, out)

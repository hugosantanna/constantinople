"""Install or verify the exported rosette sword with Unreal Editor Python.

Run from a fresh import folder containing Rosette.json, six FBXs and Textures.
No level, pawn, equipment registry or project setting is modified.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import re

import unreal as u

SOURCE = Path(os.getenv('REGIA_ROSETTE_DIR', Path(__file__).resolve().parent)).resolve()
DEST = os.getenv('REGIA_ROSETTE_PACKAGE', '/Game/Arms/Rosette')
VERIFY = os.getenv('REGIA_ROSETTE_VERIFY') == '1'
PROBE = os.getenv('REGIA_ROSETTE_PROBE')
ASSETS = u.EditorAssetLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()
EDIT = u.MaterialEditingLibrary
MESH = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
CHANNELS = [('BaseColor', 'RGB', 'BASE_COLOR'), ('NormalDX', 'RGB', 'NORMAL'),
            ('ORM', 'R', 'AMBIENT_OCCLUSION'), ('ORM', 'G', 'ROUGHNESS'), ('ORM', 'B', 'METALLIC')]
MAPS = {'BaseColor': ('DEFAULT', 'COLOR'), 'NormalDX': ('NORMALMAP', 'NORMAL'), 'ORM': ('MASKS', 'MASKS')}


def check(condition, details):
    if not condition:
        raise RuntimeError('Rosette check failed · ' + str(details))


def set_properties(obj, **values):
    for key, value in values.items():
        obj.set_editor_property(key, value)
    return obj


def log(text):
    u.log('ROSETTE ' + str(text))


def finish_compilation(kind):
    # A newly opened editor can return the 32-pixel fallback until the first
    # platform build finishes, even when all 4096 source pixels are present.
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    u.SystemLibrary.execute_console_command(world, 'Editor.Async' + kind + 'CompilationFinishAll')


def load(name):
    obj = ASSETS.load_asset(DEST + '/' + name)
    check(obj, name)
    return obj


def save(asset, fingerprint):
    ASSETS.set_metadata_tag(asset, 'RosetteSourceSHA256', fingerprint)
    check(ASSETS.save_loaded_asset(asset, False), asset.get_name())


def import_one(source, expected_class, **params):
    task = set_properties(u.AssetImportTask(), automated=True, save=False, replace_existing=False,
                          filename=str(source), destination_path=DEST, **params)
    TOOLS.import_asset_tasks([task])
    objects = task.get_objects()
    check(len(objects) == 1 and isinstance(objects[0], expected_class), (source, objects))
    obj = objects[0]
    check(obj.get_name() == source.stem, obj.get_path_name())
    return obj


def maps(data):
    textures = {}
    for key, (format_name, _) in MAPS.items():
        name = 'T_Rosette_' + key
        compression = getattr(u.TextureCompressionSettings, 'TC_' + format_name)
        colour = key == 'BaseColor'
        if VERIFY:
            tex = load(name)
        else:
            tex = import_one(SOURCE / 'Textures' / (name + '.png'), u.Texture2D)
            set_properties(tex, compression_settings=compression, srgb=colour, flip_green_channel=False)
            save(tex, data['textures'][key])
        check(ASSETS.get_metadata_tag(tex, 'RosetteSourceSHA256') == data['textures'][key], name)
        check(tex.get_editor_property('srgb') == colour, name)
        check(tex.get_editor_property('compression_settings') == compression, name)
        check(not tex.get_editor_property('flip_green_channel'), name)
        if (tex.blueprint_get_size_x(), tex.blueprint_get_size_y()) != (4096, 4096):
            finish_compilation('Texture')
        size = (tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
        check(size == (4096, 4096), (name, size))
        textures[key] = tex
    return textures


def material(textures, fingerprint):
    if VERIFY:
        mat = load('M_Rosette')
    else:
        mat = TOOLS.create_asset('M_Rosette', DEST, u.Material, u.MaterialFactoryNew())
        check(mat, 'material creation')
        nodes = {}
        for row, (key, tex) in enumerate(textures.items()):
            sample = EDIT.create_material_expression(mat, u.MaterialExpressionTextureSample, -480, row*340-290)
            sampler = getattr(u.MaterialSamplerType, 'SAMPLERTYPE_' + MAPS[key][1])
            nodes[key] = set_properties(sample, texture=tex, sampler_type=sampler)
        for key, pin, prop in CHANNELS:
            target = getattr(u.MaterialProperty, 'MP_' + prop)
            check(EDIT.connect_material_property(nodes[key], pin, target), prop)
        # NullRHI can persist and inspect the graph. Shaders compile in a rendered editor.
        if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():
            errors = EDIT.recompile_material(mat)
            check(not errors, list(errors))
        save(mat, fingerprint)
    check(ASSETS.get_metadata_tag(mat, 'RosetteSourceSHA256') == fingerprint, mat.get_name())
    for key, pin, prop in CHANNELS:
        target = getattr(u.MaterialProperty, 'MP_' + prop)
        expr = EDIT.get_material_property_input_node(mat, target)
        check(expr and expr.get_editor_property('texture') == textures[key], (key, prop))
        channel = EDIT.get_material_property_input_node_output_name(mat, target)
        check(str(channel) == pin, (prop, channel))
    log('M_Rosette · base colour, tangent normal and three ORM channels')
    return mat


def import_mesh(path):
    opts = set_properties(u.FbxImportUI(), import_mesh=True, import_as_skeletal=False,
                          automated_import_should_detect_type=False,
                          mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,
                          import_animations=False, import_materials=False, import_textures=False)
    data = opts.get_editor_property('static_mesh_import_data')
    set_properties(data, combine_meshes=True, auto_generate_collision=False, build_nanite=False,
                   generate_lightmap_u_vs=True, convert_scene=True, convert_scene_unit=True,
                   force_front_x_axis=False, import_uniform_scale=1.0, remove_degenerates=True,
                   transform_vertex_to_absolute=True, bake_pivot_in_vertex=False,
                   normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS)
    return import_one(path, u.StaticMesh, options=opts, factory=u.FbxFactory())


def xyz(v):
    return (v.x, v.y, v.z)


def near(v, values):
    return math.dist(xyz(v), values) < .003


def check_probe():
    mesh = import_mesh(Path(PROBE))
    bounds = mesh.get_bounds()
    log('Axis marker centre %s, half size %s' % (xyz(bounds.origin), xyz(bounds.box_extent)))
    check(near(bounds.origin, [10., -20., 30.]) and near(bounds.box_extent, [1., 2., 3.]),
          'axis conversion')
    # This marker is confined to an unsaved test project.
    check(mesh.get_num_triangles(0) == 12, 'axis marker triangles')


def new_mesh(record, mat):
    lods = record['lods']
    mesh = import_mesh(SOURCE / lods[0]['file'])
    log('Created %s · %s' % (mesh.get_name(), mesh.get_bounds()))
    mesh.set_editor_property('allow_cpu_access', True)
    mesh.set_material(0, mat)
    for level, lod in enumerate(lods[1:], 1):
        # import_lod stores a path relative to the engine installation.
        # Copy authored geometry from a new, unsaved temporary mesh instead.
        source = SOURCE / lod['file']
        check(not ASSETS.does_asset_exist(DEST + '/' + source.stem), source.stem)
        temp = import_mesh(source)
        check(temp.get_path_name() == DEST + '/' + source.stem + '.' + source.stem, source.stem)
        try:
            temp.set_material(0, mat)
            index = MESH.set_lod_from_static_mesh(mesh, level, temp, 0, True)
            check(index == level, (mesh.get_name(), level, index))
        finally:
            check(ASSETS.delete_loaded_asset(temp), 'temporary mesh ' + source.stem)
        ASSETS.set_metadata_tag(mesh, 'RosetteLOD%dSHA256' % level, lod['sha256'])
    for name, coord in record['sockets'].items():
        socket = set_properties(u.StaticMeshSocket(outer=mesh), socket_name=name,
                                relative_location=u.Vector(*coord))
        mesh.add_socket(socket)
    if hasattr(u, 'CityFabric'):
        u.CityFabric.finish_construction()
    save(mesh, lods[0]['sha256'])
    return mesh


def verify_mesh(mesh, record, mat):
    name = mesh.get_name()
    if VERIFY and '-nullrhi' not in u.SystemLibrary.get_command_line().lower():
        finish_compilation('StaticMesh')
    check(ASSETS.get_metadata_tag(mesh, 'RosetteSourceSHA256') == record['lods'][0]['sha256'], name)
    check(mesh.get_num_lods() == 3, name + ' detail count')
    check(mesh.get_editor_property('allow_cpu_access'), name + ' CPU access')
    check(MESH.get_number_materials(mesh) == 1 and mesh.get_material(0) == mat, name + ' material')
    check(MESH.get_simple_collision_count(mesh) == 0, name + ' custom gameplay collision')
    box = mesh.get_bounding_box()
    bounds = record['lods'][0]['bounds_cm']
    check(near(box.min, bounds[0]) and near(box.max, bounds[1]), (name, box, bounds))
    for key, point in record['sockets'].items():
        socket = mesh.find_socket(key)
        check(socket and near(socket.get_editor_property('relative_location'), point), (name, key))
    for level, lod in enumerate(record['lods']):
        if level:
            check(ASSETS.get_metadata_tag(mesh, 'RosetteLOD%dSHA256' % level) == lod['sha256'],
                  (name, level, 'source'))
        count = mesh.get_num_triangles(level)
        log('%s LOD%d · %d triangles · %d UV sets · %d vertices' %
            (name, level, count, mesh.get_num_tex_coords(level), mesh.get_num_vertices(level)))
        check(count == lod['triangles'], (name, level, count, lod['triangles']))
        check(mesh.get_num_tex_coords(level) == 2, (name, level, 'atlas and lightmap UVs'))
        check(mesh.get_num_sections(level) == 1, (name, level, 'sections'))
        if hasattr(u, 'ProceduralMeshLibrary'):
            pts, indices, normals, uv, tangents = u.ProceduralMeshLibrary.get_section_from_static_mesh(
                mesh, level, 0)
            check(len(indices) == count*3 and len(pts) == len(normals) == len(uv) == len(tangents),
                  (name, level, 'render buffers'))
            tip = max(pts, key=lambda p: p.z)
            check(near(tip, record['sockets']['Tip']), (name, level, tip))
            check(all(0 < t.x < 1 and 0 < t.y < 1 for t in uv), (name, level, 'UV range'))
            check(all(.97 < n.x*n.x + n.y*n.y + n.z*n.z < 1.03 for n in normals),
                  (name, level, 'normals'))
    log('PASS %s · %s cm · %d sockets' % (name, bounds, len(record['sockets'])))


def main():
    check(MESH, 'Run in Unreal Editor or with -ExecutePythonScript to load the Static Mesh Editor')
    check(re.fullmatch('/Game/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+', DEST), DEST)
    data = json.loads((SOURCE / 'Rosette.json').read_bytes())
    check(data['units'] == 'centimetres' and set(data['variants']) == {'Reference', 'Regia'}, SOURCE)
    if not VERIFY:
        check(not ASSETS.does_directory_exist(DEST) or not ASSETS.list_assets(DEST),
              'Choose an empty destination or run verify. Existing assets are never replaced.')
        for key in MAPS:
            path = SOURCE / 'Textures' / ('T_Rosette_' + key + '.png')
            check(hashlib.sha256(path.read_bytes()).hexdigest() == data['textures'][key], key)
        for name, record in data['variants'].items():
            for level, lod in enumerate(record['lods']):
                expected = 'SM_Rosette_' + name + (('_LOD%d' % level) if level else '') + '.fbx'
                check(lod['file'] == expected, expected)
                check(hashlib.sha256((SOURCE / expected).read_bytes()).hexdigest() == lod['sha256'], expected)
        if PROBE:
            check_probe()
    mat = material(maps(data), data['source_sha256'])
    for name, record in data['variants'].items():
        mesh = load('SM_Rosette_' + name) if VERIFY else new_mesh(record, mat)
        verify_mesh(mesh, record, mat)
    log('SUCCESS · ' + ('verified ' if VERIFY else 'installed ') + DEST)


if __name__ == '__main__':
    main()

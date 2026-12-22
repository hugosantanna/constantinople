"""Create the editable Blender master from shape.py and the generated atlas."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shape


def node(tree, kind, xy, label=''):
    n = tree.nodes.new(kind)
    n.location = xy
    if label:
        n.label = n.name = label
    return n


def material(folder):
    mat = bpy.data.materials.new('M_Rosette')
    if not mat.node_tree:
        mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    shader.location = (220,320)
    tree.nodes['Material Output'].location = (570,320)
    def texture(key, y, rgb=False):
        path = folder/'Textures'/('T_Rosette_'+key+'.png')
        image = bpy.data.images.load(str(path), check_existing=True)
        image.colorspace_settings.name = 'sRGB' if rgb else 'Non-Color'
        image.pack()
        # Relative paths and packed bytes keep the master portable.
        image.filepath = '//Textures/'+path.name
        for item in image.packed_files:
            item.filepath = image.filepath
        n = node(tree,'ShaderNodeTexImage',(-790,y),key)
        n.image = image
        n.width = 272
        return n.outputs['Color']
    link = tree.links.new
    link(texture('BaseColor',435,True),shader.inputs['Base Color'])
    separate = node(tree,'ShaderNodeSeparateColor',(-393,85),'Occlusion · Roughness · Metal')
    link(texture('ORM',103),separate.inputs['Color'])
    link(separate.outputs['Green'],shader.inputs['Roughness'])
    link(separate.outputs['Blue'],shader.inputs['Metallic'])
    orm = bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
    orm.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
    occlusion = node(tree,'ShaderNodeGroup',(-50,-160))
    occlusion.node_tree = orm
    link(separate.outputs['Red'],occlusion.inputs['Occlusion'])
    bump = node(tree,'ShaderNodeNormalMap',(-386,-220),'Tangent · OpenGL')
    link(texture('NormalGL',-223),bump.inputs['Color'])
    link(bump.outputs['Normal'],shader.inputs['Normal'])
    mat.diffuse_color = (.53,.51,.48,1.)
    mat.use_backface_culling = True
    mat.metallic = .87
    mat.roughness = .32
    return mat


def part_object(part, mat, collection, suffix):
    name = part.name + '  |  ' + suffix
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(part.vertices,[],part.faces)
    if mesh.validate(verbose=True):
        raise ValueError('Invalid geometry on '+name)
    uv = mesh.uv_layers.new(name='Atlas')
    uv.data.foreach_set('uv',[n for face in part.uv for p in face for n in p])
    mesh.materials.append(mat)
    mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
    for e in mesh.edges:
        e.use_edge_sharp = e.key in part.sharp
    # Mark UV borders for further editing without automatically re-unwrapping.
    seen = {}
    borders = set()
    for poly, corners in zip(part.faces, part.uv):
        for j,v in enumerate(poly):
            pair = tuple(sorted((poly[j-1],v)))
            coords = (corners[j-1],corners[j]) if v==pair[1] else (corners[j],corners[j-1])
            if pair in seen and seen[pair] != coords:
                borders.add(pair)
            seen[pair] = coords
    for e in mesh.edges:
        e.use_seam = e.key in borders
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    obj['rosette_part']=part.name
    return obj


def stone(collection,parts):
    # Set the stone tangent to the sword in two places. Find a supporting
    # plane with contacts either side of a point just ahead of the guard.
    pts = [(v.co.x,v.co.z) for o in parts.objects for v in o.data.vertices]
    low, high = -.06, .06
    for _ in range(28):
        slope = (low+high)*.5
        _, contact = min((x-slope*z,z) for x,z in pts)
        if contact < .17:
            low = slope
        else:
            high = slope
    offset = min(x-slope*z for x,z in pts)-.000015
    contacts = [z for x,z in pts if x-(offset+slope*z)<.00003]
    assert max(contacts)-min(contacts)>.8
    mesh=bpy.data.meshes.new('Honed limestone')
    mesh.from_pydata([(offset+slope*z,y,z) for y,z in [(-10,-10),(10,-10),(10,10),(-10,10)]],
                     [],[(0,1,2,3)])
    obj=bpy.data.objects.new('Honed limestone',mesh)
    collection.objects.link(obj)
    mat=bpy.data.materials.new('Warm grey limestone · studio only')
    if not mat.node_tree:
        mat.use_nodes=True
    tree=mat.node_tree
    shader=tree.nodes['Principled BSDF']
    shader.inputs['Roughness'].default_value=.76
    shader.inputs['Specular IOR Level'].default_value=.22
    coords=node(tree,'ShaderNodeTexCoord',(-1150,280))
    def noise(x,y,scale,detail,roughness):
        n=node(tree,'ShaderNodeTexNoise',(x,y))
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=roughness
        tree.links.new(coords.outputs['Object'],n.inputs['Vector'])
        return n.outputs['Fac']
    large=noise(-940,400,19.,8.,.64)
    fine=noise(-940,40,840.,4.,.72)
    mix=node(tree,'ShaderNodeMixRGB',(-681,399))
    mix.inputs[0].default_value=.58
    tree.links.new(large,mix.inputs[1])
    tree.links.new(fine,mix.inputs[2])
    ramp=node(tree,'ShaderNodeValToRGB',(-420,465))
    ramp.color_ramp.elements[0].position=.22
    ramp.color_ramp.elements[0].color=(.105,.09,.077,1.)
    ramp.color_ramp.elements[1].position=.79
    ramp.color_ramp.elements[1].color=(.34,.305,.263,1.)
    tree.links.new(mix.outputs[0],ramp.inputs['Fac'])
    tree.links.new(ramp.outputs[0],shader.inputs['Base Color'])
    bump=node(tree,'ShaderNodeBump',(-410,-40))
    bump.inputs['Strength'].default_value=.29
    bump.inputs['Distance'].default_value=.00032
    tree.links.new(fine,bump.inputs['Height'])
    tree.links.new(bump.outputs[0],shader.inputs['Normal'])
    mesh.materials.append(mat)


def light(collection, name, xyz, focus, power, dimensions, rgb):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE'
    data.size,data.size_y=dimensions
    data.energy=power
    data.color=rgb
    lamp=bpy.data.objects.new(name,data)
    collection.objects.link(lamp)
    lamp.location=xyz
    lamp.rotation_euler=(Vector(focus)-lamp.location).to_track_quat('-Z','Y').to_euler()


def lighting(scene,collection):
    scene.world=bpy.data.worlds.new('North window')
    if not scene.world.node_tree:
        scene.world.use_nodes=True
    tree=scene.world.node_tree
    room=tree.nodes['Background']
    room.inputs['Color'].default_value=(.33,.345,.37,1.)
    light(collection,'01 · Window',(.65,.81,.3),(0.,0.,.29),49.,(.68,2.1),(1.,.91,.81))
    light(collection,'02 · Steel edge',(.405,-.875,.30),(0.,0.,.25),36.,(.4,2.35),(.84,.92,1.))
    light(collection,'03 · High strip',(1.26,-.11,.77),(0.,0.,.42),23.,(.31,2.65),(1.,.99,.98))
    light(collection,'04 · Grip skim',(.30,.33,-.63),(0.,0.,-.16),5.,(.47,.15),(1.,.86,.71))
    light(collection,'05 · Point rim',(.37,.35,1.42),(0.,0.,.89),6.,(.48,.31),(.88,.93,1.))


def place_camera(parts,collection,variant,name,back,angle,focus,distance,span,ortho=False):
    data=bpy.data.cameras.new(name+'  |  '+variant)
    cam=bpy.data.objects.new(data.name,data)
    collection.objects.link(cam)
    data.clip_start=.005
    data.clip_end=60.
    back=Vector(back).normalized()
    axis=Vector((0,0,1))
    a=(axis-back*axis.dot(back)).normalized()
    b=back.cross(a)
    theta=math.radians(angle)
    right=a*math.cos(theta)-b*math.sin(theta)
    up=a*math.sin(theta)+b*math.cos(theta)
    matrix=Matrix((right,up,back)).transposed().to_4x4()
    matrix.translation=Vector(focus)+back*distance
    cam.matrix_world=matrix
    if name in ('From pommel','Hilt','From point'):
        view=matrix.inverted()
        objs=list(parts.objects)[1:] if name=='Hilt' else list(parts.objects)
        p=[view@v.co for obj in objs for v in obj.data.vertices]
        xy=[(v.x*distance/-v.z,v.y*distance/-v.z) for v in p]
        (left,bottom),(right,top)=[list(map(f,zip(*xy))) for f in (min,max)]
        span=max((right-left)/.922,(top-bottom)*1.5/.885)
        data.shift_x=(left+right)*.5/span
        data.shift_y=(bottom+top)*.5/span
    if ortho:
        data.type='ORTHO'
        data.ortho_scale=span
    else:
        data.lens=data.sensor_width*distance/span
    data.display_size=.035
    data.passepartout_alpha=1.
    return cam


def setup_scene(scene,variant,mat):
    scene.name=variant
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='CENTIMETERS'
    scene.unit_settings.scale_length=1.
    scene.render.engine='CYCLES'
    scene.cycles.samples=48
    scene.cycles.max_bounces=4
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1800
    scene.render.resolution_y=1200
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.filepath='//Stills/'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-2.24
    scene['rosette_variant']=variant
    scene['attachment_points_m']=json.dumps(shape.sockets(variant))
    def group(name):
        collection=bpy.data.collections.new(name+'  |  '+variant)
        scene.collection.children.link(collection)
        return collection
    high=group('01 · Editable sword')
    for p in shape.build(variant,0):
        part_object(p,mat,high,variant)
    for lod in (1,2):
        low=group('0%d · LOD%d'%(lod+1,lod))
        for p in shape.build(variant,lod):
            part_object(p,mat,low,variant+' LOD'+str(lod))
        low.hide_render=low.hide_viewport=True
    marks=group('04 · Attachment points')
    for k,xyz in shape.sockets(variant).items():
        anchor=bpy.data.objects.new(k+'  |  '+variant,None)
        marks.objects.link(anchor)
        anchor.empty_display_size=.026
        anchor.empty_display_type='PLAIN_AXES'
        anchor.show_name=True
        anchor.location=xyz
    marks.hide_render=marks.hide_viewport=True
    stage=group('05 · Photographic studio')
    stage.hide_select=True
    stone(stage,high)
    lighting(scene,stage)
    cameras=group('06 · Views')
    heel=shape.HEEL[variant]*.001
    length=1.052-heel+.0305
    centre=(heel-.0305+1.052)*.5
    midpoint=(heel+.068)*.5
    # All frame markers are still views of the same unmoving meshes.
    shots=[
        ('From pommel',(.86,-.24,-.87),32.,(0,0,centre-.172),1.88,1.04*length,False),
        ('Hilt',(.92,.34,-.72),-36.,(0,0,midpoint+.022),.79,(.545 if variant=='Regia' else .440),False),
        ('Rosette',(1.,-.27,-.39),-31.,(0,0,heel+.014),.327,.147,False),
        ('Front',(1.,0,0),0.,(0,0,centre),2.1,1.07*length,True),
        ('Edge',(.156,-1.,0.),0.,(0,0,centre),6.2,1.07*length,True),
        ('From point',(.86,.3,.87),-151.,(0,0,centre+.165),1.89,1.01*length,False),
        ('Shoulders',(1.,-.25,.53),-103.,(0.,0.,.065),.475,.313,False),
    ]
    for i,shot in enumerate(shots,1):
        cam=place_camera(high,cameras,variant,*shot)
        mark=scene.timeline_markers.new(shot[0],frame=i)
        mark.camera=cam
        if i==1: scene.camera=cam
    scene.frame_start=1
    scene.frame_end=len(shots)
    scene.frame_set(1)
    return high


def build(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=material(folder)
    scene=bpy.context.scene
    parts=setup_scene(scene,'Regia',mat)
    setup_scene(bpy.data.scenes.new('Reference'),'Reference',mat)
    text=bpy.data.texts.new('Read me · Rosette')
    text.write('''ROSETTE   /   Development · Regia

Choose Regia or Reference from the Scene list. Both use metres and +Z to the tip.
Use the left and right arrows on frames 1–7 for seven camera views. F12 renders.
Press Numpad 0 to orbit. The object origins coincide at the right-hand grip.
Scene 1 keeps the left hand at −25.5 cm. Scene 2 follows the shorter photographed grip.
The wheel, guard, blade and leather are separate editable solids. The two low-detail
collections are independent. Update their geometry when changing the master.
All three surface maps are packed. Atlas is the non-overlapping first UV set.
The OpenGL normal map in this scene has a DirectX counterpart for Unreal Engine.
Studio props, reference materials and attachment guides stay out of mesh exports.
''')
    bpy.context.view_layer.objects.active=parts.objects[0]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='FILE_BROWSER' and area.spaces.active.params:
                area.spaces.active.params.directory=b'//'
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=False
                space.region_3d.view_location=(0.,0.,.31)
                space.region_3d.view_distance=1.29
                space.region_3d.view_rotation=scene.camera.matrix_world.to_quaternion()
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=13.
                space.clip_start=.003
                space.shading.type='MATERIAL'
                space.shading.use_scene_lights=True
                space.shading.use_scene_world=True
            elif area.type=='TEXT_EDITOR':
                area.spaces.active.text=text
    target=folder/'Rosette.blend'
    if target.exists():
        raise FileExistsError('Use a fresh folder to preserve edits to the existing master')
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)


if __name__=='__main__':
    if not bpy.app.background:
        raise RuntimeError('Build the studio in an empty background Blender process')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    build(parser.parse_args(sys.argv[sys.argv.index('--')+1:]).folder.resolve())

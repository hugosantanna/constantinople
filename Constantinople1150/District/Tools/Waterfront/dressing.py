"""Assemble the dressed and animated study inside Blender."""
import json
import math
import bpy
from mathutils import Matrix,Vector
import numpy as np
import character_review
import portrait_blender


def collar_fit(rest,origin):
    """Shape the sides of the neck to the linen without moving the face or hair roots."""
    x,y,z=((rest-origin)*1000.).T
    def ease(t):
        f=np.clip(t,0.,1.)
        return f*f*(3.-2.*f)
    # Ease from the nape into the yoke. Keep the buried edge of the neck
    # behind the facing, including at the two rear quarter turns.
    wrap=ease((-y-66.)/40.)
    start=ease((-z-86.)/39.)
    seat=ease((z+164.)/33.)
    lateral=(abs(x)/65.)**2
    relief=4.7+5.8*lateral
    dy=wrap*start*(seat*relief+2.7*lateral*ease((z+187.)/38.))
    # Paired neck extensors diverge towards the shoulders and leave a
    # narrow hollow down the centre. Lose their relief under the collar.
    bands=15.-.18*(z+88.)
    groove=1.05*np.exp(-(x/9.)**2)-1.22*np.exp(-((abs(x)-bands)/10.)**2)
    dy+=groove*ease((-y-116.)/22.)*ease((-z-87.)/21.)*ease((z+150.)/22.)
    dx=-x*wrap*ease((-z-86.)/34.)*ease((z+153.)/38.)*.071
    return rest+.001*np.column_stack((dx,dy,np.zeros_like(z)))


def bind(obj,rig,raw,name):
    portrait_blender.bind(obj,rig,dict(bones=raw[name+'_bones'],weights=raw[name+'_weights']))
    obj.modifiers.move(len(obj.modifiers)-1,0)


def bone_parent(obj,rig,name):
    matrix=obj.matrix_world.copy()
    obj.parent=rig
    obj.parent_type='BONE'
    obj.parent_bone=name
    obj.matrix_world=matrix


def tow(material,texture):
    """Mix unpigmented fibres into the dyed base using the mask's blue channel."""
    tree=material.node_tree
    source=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image.name==texture+'.png')
    shader=tree.nodes['Principled BSDF']
    start=shader.inputs['Base Color'].links[0].from_socket
    channels=tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(source.outputs[0],channels.inputs[0])
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MIX'
    mix.label='Exposed fibre'
    tree.links.new(channels.outputs[2],mix.inputs[0])
    tree.links.new(start,mix.inputs[1])
    mix.inputs[2].default_value=(.54,.417,.298,1.)
    tree.links.new(mix.outputs[0],shader.inputs['Base Color'])


def costume(folder,head,mesh,surface):
    scene=bpy.context.scene
    info=json.loads((folder/'body.json').read_text())
    scene.render.fps=60
    with np.load(folder/'body.npz') as raw:
        rig=portrait_blender.armature(scene,info,raw)
        rig['order']=json.dumps(info['bones'])
        rig.show_in_front=False
        portrait_blender.start_take(scene,'Portrait')
        bpy.context.view_layer.update()
        for obj in list(scene.objects):
            if obj.type not in {'CURVES','MESH'} or obj==head:
                continue
            name,_,side=obj.name.partition('.')
            joint='globe_'+side.lower() if name in ('Globe','Iris','Cornea') else 'head'
            bone_parent(obj,rig,joint)
        bind(head,rig,raw,'Face')
        maps=folder.parents[1]/'Art'/'Textures'
        for name in info['parts']:
            key=name+'_'
            desc=info['materials'][name]
            path=folder/'Textures' if desc.get('colorMap','').startswith('Resident') else maps
            material=character_review.material(bpy,name,desc,path)
            if path!=maps and name in ('Homespun','Linen','Hose','Brocade'):
                tow(material,desc['armMap'])
            f=raw[key+'f']
            obj=mesh(name,raw[key+'v'],f,material,raw[key+'uv'][f])
            tint=obj.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
            tint.data.foreach_set('color',raw[key+'rgba'].astype('f').ravel()/255.)
            obj.data.normals_split_custom_set_from_vertices(raw[key+'n'])
            bind(obj,rig,raw,name)
        # Shared hand maps keep the knuckles, creases and palm pads in
        # register when the FBX driver bends the fingers in Unreal.
        handmat=character_review.material(bpy,'Hands',dict(color=[1.,1.,1.],rough=1.,metal=0.,
            colorMap='Palm_C',normalMap='Palm_N',armMap='Palm_M'),folder/'Textures')
        shader=handmat.node_tree.nodes['Principled BSDF']
        shader.inputs['Subsurface Weight'].default_value=.117
        shader.inputs['Subsurface Scale'].default_value=.00125
        hands=mesh('Hands',raw['Hands_v'],raw['Hands_f'],handmat,raw['Hands_uv'],2)
        tint=hands.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
        tint.data.foreach_set('color',raw['Hands_tint'].ravel())
        nail=character_review.material(bpy,'Nails',dict(color=[1.,1.,1.],rough=1.,metal=0.,
            colorMap='Palm_C',normalMap='Palm_N',armMap='Palm_M'),folder/'Textures')
        ns=nail.node_tree.nodes['Principled BSDF']
        ns.inputs['Coat Weight'].default_value=.12
        ns.inputs['Subsurface Weight'].default_value=.078
        ns.inputs['Subsurface Scale'].default_value=.00068
        hands.data.materials.append(nail)
        hands.data.polygons.foreach_set('material_index',raw['Hands_nails'])
        bind(hands,rig,raw,'Hands')
    bpy.context.view_layer.update()
    assert np.linalg.norm(np.array(rig.pose.bones['head'].matrix)-np.array(rig.data.bones['head'].matrix_local)) < .00001
    return rig


def hand_cameras(scene):
    # Look down the metacarpals of the unposed mesh. Keep both sides
    # oriented fingers-down, including when the rig is rescaled.
    rig=bpy.data.objects['Motion']
    def loc(name):
        return rig.matrix_world@rig.data.bones[name+'_l'].head_local
    base=loc('hand')
    down=(loc('middle_03')-base).normalized()
    normal=(loc('pinky_01')-loc('index_01')).cross(loc('middle_01')-base).normalized()
    pivot=base+.090*down
    for name,view in [('Knuckles',normal),('Palm',-normal)]:
        camera=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        camera.data.clip_start=.008
        camera.data.lens=98.
        camera.data.sensor_fit='VERTICAL'
        camera.data.sensor_height=36.
        scene.collection.objects.link(camera)
        x=(-down).cross(view).normalized()
        y=view.cross(x).normalized()
        camera.matrix_world=Matrix((x,y,view)).transposed().to_4x4()
        camera.location=pivot+view*.682


def floor_and_views(surface,orient):
    scene=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=8.,location=(0,0,-.003))
    ground=bpy.context.object
    ground.name='Limestone floor'
    mat=surface('Limestone',(.235,.201,.162),.82)
    tree=mat.node_tree
    geo=tree.nodes.new('ShaderNodeNewGeometry')
    d=tree.nodes.new('ShaderNodeVectorMath')
    d.operation='LENGTH'
    fade=tree.nodes.new('ShaderNodeMapRange')
    fade.inputs['From Min'].default_value=.54
    fade.inputs['From Max'].default_value=2.79
    clear=tree.nodes.new('ShaderNodeBsdfTransparent')
    mix=tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(geo.outputs[0],d.inputs[0])
    tree.links.new(d.outputs[1],fade.inputs[0])
    tree.links.new(fade.outputs[0],mix.inputs[0])
    tree.links.new(tree.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    tree.links.new(clear.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs[0])
    ground.data.materials.append(mat)
    for name,yaw in [('Full',0),('Side',90),('Back',180),('Dress',-36),('Bust',25),('Detail',0),
                     ('Stitches',34),('Hand',58),('Belt',25),('Shoulder',116),('Footwear',31),('Sleeve',59)]:
        cam=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        scene.collection.objects.link(cam)
        cam.data.lens=105.
        cam.data.clip_start=.01
        radius=5.75
        pivot=Vector((0.,0.,.889))
        if name=='Bust':
            radius=1.91
            pivot=Vector((0.,.04,1.487))
        if name=='Detail':
            radius=.471
            pivot=Vector((.024,.145,1.628))
        if name=='Stitches':
            radius=.69
            pivot=Vector((.034,.084,1.445))
        if name=='Belt':
            radius=1.86
            pivot=Vector((.101,.159,1.012))
        if name=='Hand':
            radius=1.03
            pivot=Vector((.301,.097,.879))
        if name=='Footwear':
            radius=1.87
            pivot=Vector((0.,.065,.199))
        if name=='Sleeve':
            radius=2.35
            pivot=Vector((.23,.07,1.208))
        if name=='Shoulder':
            radius=1.16
            pivot=Vector((.008,.048,1.588))
        a=math.radians(yaw)
        cam.location=pivot+Vector((radius*math.sin(a),radius*math.cos(a),0.))
        if name=='Footwear':
            cam.location.z+=.257
        orient(cam,pivot)
    for name,pos,power in [('Cloth key',(1.62,1.63,.62),33),('Cloth back',(-.9,-1.81,.77),29)]:
        lamp=bpy.data.lights.new(name,'AREA')
        lamp.energy=power
        lamp.shape='RECTANGLE'
        lamp.size=1.5
        lamp.size_y=1.7
        obj=bpy.data.objects.new(name,lamp)
        obj.location=pos
        obj.visible_glossy=False
        scene.collection.objects.link(obj)
        orient(obj,(0.,0.,.80))
    hand_cameras(scene)
    ground.hide_set(True)

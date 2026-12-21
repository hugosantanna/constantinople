"""Assemble the dressed and animated study inside Blender."""
import json
import math
import bpy
from mathutils import Vector
import numpy as np
import character_review
import portrait_blender


def bind(obj,rig,raw,name):
    portrait_blender.bind(obj,rig,dict(bones=raw[name+'_bones'],weights=raw[name+'_weights']))
    obj.modifiers.move(len(obj.modifiers)-1,0)


def bone_parent(obj,rig,name):
    matrix=obj.matrix_world.copy()
    obj.parent=rig
    obj.parent_type='BONE'
    obj.parent_bone=name
    obj.matrix_world=matrix


def fabric(material):
    tree=material.node_tree
    shader=tree.nodes['Principled BSDF']
    shader.inputs['Sheen Weight'].default_value=.171
    uv=tree.nodes.new('ShaderNodeTexCoord')
    uv.location=(-1120,-380)
    threads=tree.nodes.new('ShaderNodeTexNoise')
    threads.location=(-885,-380)
    threads.inputs['Scale'].default_value=417.
    threads.inputs['Detail'].default_value=2.51
    tree.links.new(uv.outputs['UV'],threads.inputs['Vector'])
    bump=tree.nodes.new('ShaderNodeBump')
    bump.location=(-253,-530)
    bump.inputs['Distance'].default_value=.000342
    bump.inputs['Strength'].default_value=.521
    tree.links.new(threads.outputs[0],bump.inputs['Height'])
    if shader.inputs['Normal'].is_linked:
        tree.links.new(shader.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    tree.links.new(bump.outputs[0],shader.inputs['Normal'])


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
            material=character_review.material(bpy,name,info['materials'][name],maps)
            if name in ('Homespun','Brocade'):
                fabric(material)
            f=raw[key+'f']
            obj=mesh(name,raw[key+'v'],f,material,raw[key+'uv'][f])
            tint=obj.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
            tint.data.foreach_set('color',raw[key+'rgba'].astype('f').ravel()/255.)
            obj.data.normals_split_custom_set_from_vertices(raw[key+'n'])
            bind(obj,rig,raw,name)
        handmat=surface('Hands',(.432,.205,.128),.49)
        tree=handmat.node_tree
        shader=tree.nodes['Principled BSDF']
        shader.inputs['Subsurface Weight'].default_value=.18
        shader.inputs['Subsurface Scale'].default_value=.00145
        texture=tree.nodes.new('ShaderNodeTexNoise')
        texture.location=(-600,140)
        uv=tree.nodes.new('ShaderNodeTexCoord')
        uv.location=(-1250,71)
        scale=tree.nodes.new('ShaderNodeVectorMath')
        scale.operation='MULTIPLY'
        scale.location=(-910,62)
        scale.inputs[1].default_value=(1.17,.36,.318)
        tree.links.new(uv.outputs['Generated'],scale.inputs[0])
        tree.links.new(scale.outputs[0],texture.inputs['Vector'])
        texture.inputs['Scale'].default_value=682.
        texture.inputs['Detail'].default_value=3.7
        texture.inputs['Roughness'].default_value=.68
        bump=tree.nodes.new('ShaderNodeBump')
        bump.location=(-270,140)
        bump.inputs['Distance'].default_value=.00034
        bump.inputs['Strength'].default_value=.73
        tree.links.new(texture.outputs[0],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],shader.inputs['Normal'])
        hands=mesh('Hands',raw['Hands_v'],raw['Hands_f'],handmat,raw['Hands_uv'],2)
        tint=hands.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
        tint.data.foreach_set('color',raw['Hands_tint'].ravel())
        colour=tree.nodes.new('ShaderNodeVertexColor')
        colour.layer_name='Tint'
        colour.location=(-560,430)
        pigment=tree.nodes.new('ShaderNodeMixRGB')
        pigment.location=(-240,350)
        pigment.blend_type='OVERLAY'
        pigment.inputs[0].default_value=.51
        tree.links.new(colour.outputs[0],pigment.inputs[1])
        tree.links.new(texture.outputs[0],pigment.inputs[2])
        tree.links.new(pigment.outputs[0],shader.inputs['Base Color'])
        nail=handmat.copy()
        nail.name='Nails'
        ns=nail.node_tree.nodes['Principled BSDF']
        ns.inputs['Roughness'].default_value=.327
        ns.inputs['Coat Weight'].default_value=.25
        ns.inputs['Subsurface Weight'].default_value=.078
        hands.data.materials.append(nail)
        hands.data.polygons.foreach_set('material_index',raw['Hands_nails'])
        bind(hands,rig,raw,'Hands')
    bpy.context.view_layer.update()
    assert np.linalg.norm(np.array(rig.pose.bones['head'].matrix)-np.array(rig.data.bones['head'].matrix_local)) < .00001
    return rig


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
                     ('Stitches',34),('Hand',58),('Belt',25),('Shoulder',116)]:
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
        if name=='Shoulder':
            radius=1.16
            pivot=Vector((.008,.048,1.588))
        a=math.radians(yaw)
        cam.location=pivot+Vector((radius*math.sin(a),radius*math.cos(a),0.))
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
    ground.hide_set(True)

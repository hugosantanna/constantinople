"""Blender 5.3 CLI studio. Render the model under physically separate lights."""
from pathlib import Path
import argparse
import json
import math
import sys
import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parent))
DISTRICT = HERE.parents[1]
STUDY = DISTRICT/'Checks'/'Waterfront'


def surface(name, color, rough=.5):
    m = bpy.data.materials.new(name)
    m.use_nodes=True
    shader = m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color,1)
    shader.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*color,1)
    return m


def mesh(name, v, f, mat, uv=None, sub=0):
    data=bpy.data.meshes.new(name)
    data.from_pydata(v.tolist(),[],f.tolist())
    data.update()
    data.materials.append(mat)
    data.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None:
        layer = data.uv_layers.new(name='Surface')
        layer.data.foreach_set('uv',np.ascontiguousarray(uv,dtype='f').ravel())
    obj=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    if sub:
        mod=obj.modifiers.new('Limit surface','SUBSURF')
        mod.levels=min(sub,2)
        mod.render_levels=sub
        mod.uv_smooth='PRESERVE_BOUNDARIES'
    return obj


def orient(obj,dst):
    obj.rotation_euler=(Vector(dst)-obj.location).to_track_quat('-Z','Y').to_euler()


def photo_views(scene,origin):
    for name,params in json.loads((STUDY/'views.json').read_text()).items():
        yaw,pitch,d,scale,x,y=params
        a,b=map(math.radians,(yaw,pitch))
        axis=Vector((math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)))
        cam=bpy.data.objects[name]
        cam.location=Vector(origin)+axis*(d*.001)
        orient(cam,origin)
        cam.data.sensor_fit='VERTICAL'
        cam.data.sensor_height=36.
        cam.data.lens=36*d*scale/1448.
        cam.data.shift_x=(543.-x)/1448.
        cam.data.shift_y=(y-724.)/1448.


def studio(scene,origin):
    scene.world = bpy.data.worlds.new('Warm grey')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value=(.43,.4,.36,1.)
    bg.inputs['Strength'].default_value=.525
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Base Contrast'
    scene.view_settings.exposure=-.889
    for name, pos, watts, size, rgb in [
            ('Doorway',(.89,1.64,.57),55,1.39,(1.,.963,.917)),
            ('Bounce',(-1.45,1.25,.33),25,1.62,(.96,.99,1.)),
            ('Courtyard',(-.75,-1.22,1.25),17,1.27,(1.,.95,.89)),
            ('Eye light',(.31,1.25,.31),3.8,.157,(1.,1.,1.))]:
        data=bpy.data.lights.new(name,'AREA')
        data.energy=watts
        data.shape='DISK'
        data.size=size
        data.color=rgb
        lamp=bpy.data.objects.new(name,data)
        scene.collection.objects.link(lamp)
        lamp.location=Vector(pos)+Vector(origin)
        lamp.visible_glossy=name in ('Eye light','Courtyard','Doorway')
        orient(lamp,origin)
    # Three panes of one window seen in glossy surfaces. They are outside
    # the camera rays. The highlights move with the viewer and the globes.
    window=bpy.data.materials.new('Window reflection')
    tree=window.node_tree
    emitter=tree.nodes.new('ShaderNodeEmission')
    emitter.inputs['Strength'].default_value=83.
    tree.links.new(emitter.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,width,h in [(.118,.047,.14),(.199,.083,.14),(.299,.073,.096)]:
        bpy.ops.mesh.primitive_plane_add(size=1.,location=Vector(origin)+Vector((x,.89,.208)))
        pane=bpy.context.object
        pane.location.x-=.092
        pane.location.z-=.075
        pane.name='Window pane'
        pane.scale=(width,h,1)
        orient(pane,origin)
        pane.data.materials.append(window)
        pane.visible_camera=False
        pane.visible_diffuse=False
        pane.visible_shadow=False
        pane.visible_transmission=False
        pane.hide_set(True)
    for name,yaw in [('Front',0),('ThreeQuarterRight',42),('ProfileRight',90),
                     ('ThreeQuarterLeft',-42),('ProfileLeft',-90),('Body',12)]:
        lens=bpy.data.cameras.new(name)
        cam=bpy.data.objects.new(name,lens)
        scene.collection.objects.link(cam)
        angle=math.radians(yaw)
        lens.lens=120.
        lens.clip_start=.015
        axis=Vector((math.sin(angle),math.cos(angle),0.))
        pivot=Vector(origin)+Vector((0.,-.020-.042*abs(math.sin(angle))**2,-.019))
        distance=1.06
        if name=='Body':
            pivot=Vector((0.,0.,.88))
            distance=6.63
        cam.location=pivot+axis*distance
        orient(cam,pivot)
    photo_views(scene,origin)
    scene.camera=bpy.data.objects['ThreeQuarterRight']


def cycles(scene,quality,device):
    scene.render.engine='CYCLES'
    scene.render.image_settings.file_format='PNG'
    scene.render.resolution_percentage=100
    scene.cycles.samples=quality
    scene.cycles.max_bounces=6
    scene.cycles.use_denoising=True
    scene.cycles.adaptive_threshold=.008
    scene.render.filter_size=1.05
    if device!='CPU':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type=device
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use=d.type==device
        if any(d.use for d in prefs.devices):
            scene.cycles.device='GPU'


def strands(origin):
    with np.load(STUDY/'groom.npz') as a:
        for name in ('Curls','Forelock','Beard','Moustache','Brows','Lashes'):
            xyz=a[name]
            radius=a[name+'_width']
            hairs,points,_=xyz.shape
            data=bpy.data.hair_curves.new(name)
            data.add_curves([points]*hairs)
            data.set_types(type='CATMULL_ROM')
            data.attributes['position'].data.foreach_set('vector',np.asarray(origin+xyz*.001,'f').ravel())
            width=data.attributes.new('radius','FLOAT','POINT')
            width.data.foreach_set('value',(radius*.001).ravel())
            obj=bpy.data.objects.new(name,data)
            bpy.context.scene.collection.objects.link(obj)
            m=surface(name,(.041,.016,.008))
            tree=m.node_tree
            hair=tree.nodes.new('ShaderNodeBsdfHairPrincipled')
            hair.inputs['Roughness'].default_value=.235
            hair.inputs['Radial Roughness'].default_value=.314
            hair.inputs['Random Roughness'].default_value=.24
            info=tree.nodes.new('ShaderNodeHairInfo')
            ramp=tree.nodes.new('ShaderNodeValToRGB')
            tree.nodes.remove(tree.nodes['Principled BSDF'])
            info.location=(-660,230)
            ramp.location=(-375,175)
            tree.links.new(info.outputs['Random'],ramp.inputs[0])
            tree.links.new(ramp.outputs['Color'],hair.inputs['Color'])
            tree.links.new(hair.outputs[0],tree.nodes['Material Output'].inputs[0])
            fair=name in ('Beard','Moustache')
            gradient=ramp.color_ramp
            gradient.elements[0].color=(.004,.0018,.001,1.)
            gradient.elements[1].color=(.87,.756,.619,1.) if fair else (.19,.096,.043,1.)
            gradient.elements.new(.62).color=(.034,.014,.006,1.) if fair else (.025,.01,.005,1.)
            gradient.elements.new(.915).color=(.122,.057,.017,1.) if fair else (.051,.022,.011,1.)
            if fair:
                gradient.elements.new(.944 if name=='Beard' else .975).color=(.18,.093,.034,1.)
                gradient.elements.new(.959 if name=='Beard' else .992).color=(.62,.533,.44,1.)
            data.materials.append(m)
            if name in ('Curls','Beard','Moustache','Brows'):
                # Distinct silver and copper guard hairs catch the window
                # above the shadowed undercoat. Keep their real strand paths.
                rng=np.random.default_rng(1616+len(name))
                pick=rng.random(hairs)
                grey={'Curls':.0038,'Beard':.048,'Moustache':.036,'Brows':.016}[name]
                masks=pick<grey
                shades=surface(name+' · silver',(.47,.375,.269),.29)
                shades.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.48
                data.materials.append(shades)
                indices=data.attributes.new('material_index','INT','CURVE')
                indices.data.foreach_set('value',masks.astype('i'))
                radius[masks]*=1.33
                width=data.attributes['radius']
                width.data.foreach_set('value',(radius*.001).ravel())


def build(opt):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='Waterfront | Development'
    with np.load(STUDY/'form.npz') as raw:
        a=dict(raw)
    origin=a['origin']
    clay=surface('Clay',(.37,.288,.23),.56)
    import optics
    mat=optics.skin(surface('Skin',(.46,.2,.12)),STUDY/'Textures') if opt.skin else clay
    head=mesh('Waterfront',a['skin'],a['quads'],mat,a['uv'],3)
    optics.eyes(a,mesh,surface,None if opt.skin else clay)
    if opt.groom:
        strands(origin)
    if opt.body:
        import dressing
        import expression
        expression.sculpt(head,a)
        rig=dressing.costume(STUDY,head,mesh,surface)
    studio(scene,origin)
    if opt.body:
        dressing.floor_and_views(surface,orient)
        if opt.frame:
            scene.use_preview_range=False
            scene.frame_set(opt.frame)
    if opt.capture:
        dg=bpy.context.evaluated_depsgraph_get()
        geo=head.evaluated_get(dg)
        ev=geo.data
        ev.calc_loop_triangles()
        p=np.empty((len(ev.vertices),3),'f')
        ev.vertices.foreach_get('co',p.ravel())
        n=p.copy()
        ev.vertices.foreach_get('normal',n.ravel())
        uv=np.empty((len(ev.loops),2),'f')
        ev.uv_layers[0].data.foreach_get('uv',uv.ravel())
        tri=np.empty((len(ev.loop_triangles),3),'i')
        ev.loop_triangles.foreach_get('loops',tri.ravel())
        ids=tri.copy()
        ev.loop_triangles.foreach_get('vertices',ids.ravel())
        np.savez(STUDY/'surface.npz',p=(p-origin)*1e3,n=n,tri=ids,uv=uv[tri])
    cycles(scene,opt.samples,opt.device)
    scene.cycles.use_denoising=not opt.raw
    scene.render.resolution_x=opt.size*3//4
    scene.render.resolution_y=opt.size
    folder=STUDY/opt.label
    folder.mkdir(exist_ok=True)
    if opt.save:
        bpy.ops.file.pack_all()
        path=folder/'Waterfront.blend'
        if path.exists():
            raise FileExistsError(path)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    for name in opt.views:
        scene.camera=bpy.data.objects[name]
        scene.render.filepath=str(folder/(name+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label')
    parser.add_argument('--views',nargs='*',default=['Front','ThreeQuarterRight','ProfileRight'])
    parser.add_argument('--size',type=int,default=840)
    parser.add_argument('--samples',type=int,default=12)
    parser.add_argument('--device',default='OPTIX')
    parser.add_argument('--save',action='store_true')
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--raw',action='store_true')
    parser.add_argument('--skin',action='store_true')
    parser.add_argument('--groom',action='store_true')
    parser.add_argument('--body',action='store_true')
    parser.add_argument('--frame',type=int)
    opt=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not opt.label.replace('_','').isalnum():
        parser.error('Use a new alphanumeric study label')
    build(opt)

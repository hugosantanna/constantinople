"""Blender 5.3 CLI studio. Render the model under physically separate lights."""
from pathlib import Path
import argparse
import json
import math
import sys
import shutil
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


def plaster(scene,bg):
    """Soft, distant plaster seen by the camera, independent of the fill."""
    tree=scene.world.node_tree
    nodes=tree.nodes
    link=tree.links.new
    coords=nodes.new('ShaderNodeTexCoord')
    coords.location=(-1140,45)
    scale=nodes.new('ShaderNodeVectorMath')
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(42.,42.,19.)
    scale.location=(-892,45)
    link(coords.outputs['Generated'],scale.inputs[0])
    pigment=nodes.new('ShaderNodeTexNoise')
    pigment.location=(-690,45)
    pigment.inputs['Scale'].default_value=1.2
    pigment.inputs['Detail'].default_value=2.4
    pigment.inputs['Roughness'].default_value=.461
    link(scale.outputs[0],pigment.inputs[0])
    tint=nodes.new('ShaderNodeValToRGB')
    tint.location=(-425,45)
    tint.color_ramp.elements[0].color=(.196,.146,.096,1.)
    tint.color_ramp.elements[1].color=(.67,.602,.489,1.)
    link(pigment.outputs[0],tint.inputs[0])
    path=nodes.new('ShaderNodeLightPath')
    path.location=(-372,442)
    mix=nodes.new('ShaderNodeMixRGB')
    mix.location=(-120,276)
    mix.inputs[1].default_value=bg.inputs['Color'].default_value
    link(path.outputs['Is Camera Ray'],mix.inputs[0])
    link(tint.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bg.inputs['Color'])
    bg.location=(131,256)
    nodes['World Output'].location=(398,256)


def link_portrait_light(scene):
    # Broad rectangular reflections help to define the separate locks of
    # hair. Only the three small panes and eye light should reach the cornea.
    collection=bpy.data.collections.new('Diffuse window receivers')
    for obj in scene.objects:
        if obj.type in ('MESH','CURVES') and not obj.name.startswith(('Cornea','Window pane')):
            collection.objects.link(obj)
    light=bpy.data.objects['Doorway']
    light.visible_glossy=True
    light.light_linking.receiver_collection=collection


def oblique_views(scene,origin):
    for name,yaw,pitch,zoom in [('Glance',-15.,6.,1.17),('Quay',54.,-4.,1.28),
                                ('Reverse',-123.,8.,1.34),('Nape',180.,0.,1.41),
                                ('Study',-45.,3.,1.58)]:
        cam=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        cam.data.lens=119.
        cam.data.clip_start=.01
        scene.collection.objects.link(cam)
        a,b=math.radians(yaw),math.radians(pitch)
        forward=Vector((math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)))
        pivot=Vector(origin)+Vector((0.,-.053-.012*abs(math.sin(a)),-.022))
        if name=='Study':
            pivot.z-=.032
        cam.location=pivot+forward*zoom
        orient(cam,pivot)
        cam.data.dof.use_dof=True
        cam.data.dof.focus_distance=zoom-.067*max(0.,math.cos(a))-.026*abs(math.sin(a))
        cam.data.dof.aperture_fstop=13.5
        cam.data.dof.aperture_blades=9


def studio(scene,origin):
    scene['portrait_pivot']=list(map(float,origin))
    scene.world = bpy.data.worlds.new('Warm grey')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value=(.43,.4,.36,1.)
    bg.inputs['Strength'].default_value=.525
    plaster(scene,bg)
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.963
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
        lamp.visible_glossy=name in ('Eye light','Courtyard')
        orient(lamp,origin)
    # Three panes of one window seen in glossy surfaces. They are outside
    # the camera rays. The highlights move with the viewer and the globes.
    window=bpy.data.materials.new('Window reflection')
    tree=window.node_tree
    emitter=tree.nodes.new('ShaderNodeEmission')
    emitter.inputs['Strength'].default_value=61.
    tree.links.new(emitter.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,width,h in [(.118,.047,.14),(.199,.083,.14),(.299,.073,.096)]:
        bpy.ops.mesh.primitive_plane_add(size=1.,location=Vector(origin)+Vector((x,.89,.208)))
        pane=bpy.context.object
        pane.location.x-=.126
        pane.location.z-=.053
        pane.name='Window pane'
        pane.scale=(width,h*1.12,1)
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
    oblique_views(scene,origin)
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


def highlights(origin,name,xyz):
    # Longer, lighter guard hairs climb over the darker, curlier undercoat.
    # Vary bend, length and height to avoid a painted silver band.
    rng=np.random.default_rng(1150+len(name))
    x,y,z=xyz[:,0].T
    if name=='Beard':
        likelihood=(.073*np.exp(-((x+3.)/28.)**2-((z+99.)/19.)**2)+.0098)*np.clip((y+35.)/34.,0.,1.)
    else:
        likelihood=.0145
    q=xyz[rng.random(len(x))<likelihood].copy()
    n,m,_=q.shape
    if n==0:
        return
    u=np.linspace(0.,1.,m)[None,:]
    p=np.clip(u/.45,0.,1.)
    reach=p*p*(3.-2.*p)
    phase=rng.uniform(0.,6.28,(n,1))
    extent=2.8 if name=='Moustache' else 7.1
    q[:,:,1]+=reach*rng.uniform(.31,1.13,(n,1))*extent*(1.-.14*u)
    q[:,:,0]+=reach*np.sin(phase+u*6.9)*rng.uniform(.5,2.4,(n,1))
    q[:,:,2]+=reach*np.cos(phase+u*5.5)*rng.uniform(.3,1.8,(n,1))
    q[:,:,1]-=.16
    key=name+'_Silver'
    data=bpy.data.hair_curves.new(key)
    data.add_curves([m]*n)
    data.set_types(type='CATMULL_ROM')
    data.attributes['position'].data.foreach_set('vector',np.asarray(origin+q*.001,'f').ravel())
    radius=rng.uniform(.000046,.000086,(n,1))*(1.-.91*u**4)
    data.attributes.new('radius','FLOAT','POINT').data.foreach_set('value',radius.astype('f').ravel())
    obj=bpy.data.objects.new(key,data)
    bpy.context.scene.collection.objects.link(obj)
    mat=surface(key,(.396,.276,.185),.295)
    tree=mat.node_tree
    bsdf=tree.nodes['Principled BSDF']
    info=tree.nodes.new('ShaderNodeHairInfo')
    info.location=(-670,160)
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    ramp.location=(-393,160)
    ramp.color_ramp.elements[0].color=(.144,.068,.022,1.)
    ramp.color_ramp.elements[1].color=(.64,.52,.386,1.)
    tree.links.new(info.outputs['Random'],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],bsdf.inputs[0])
    bsdf.inputs['Coat Weight'].default_value=.32
    tree.links.new(ramp.outputs[0],bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value=.073
    data.materials.append(mat)


def strands(origin):
    with np.load(STUDY/'groom.npz') as a:
        for name in ('Curls','Forelock','Beard','Moustache','Brows','Lashes'):
            xyz=a[name]
            if name in ('Beard','Moustache'):
                highlights(origin,name,xyz)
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
            hair.inputs['Roughness'].default_value=.248
            hair.inputs['Radial Roughness'].default_value=.349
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
            gradient.elements[0].color=(.0021,.0008,.00043,1.)
            gradient.elements[1].color=(.87,.756,.619,1.) if fair else (.154,.069,.029,1.)
            gradient.elements.new(.62).color=(.023,.0088,.0031,1.) if fair else (.015,.006,.002,1.)
            gradient.elements.new(.915).color=(.108,.047,.011,1.) if fair else (.044,.018,.008,1.)
            if fair:
                gradient.elements.new(.944 if name=='Beard' else .975).color=(.18,.093,.034,1.)
                gradient.elements.new(.959 if name=='Beard' else .992).color=(.62,.533,.44,1.)
            data.materials.append(m)
            if name in ('Curls','Beard','Moustache','Brows'):
                # Distinct silver and copper guard hairs catch the window
                # above the shadowed undercoat. Keep their real strand paths.
                rng=np.random.default_rng(1616+len(name))
                pick=rng.random(hairs)
                grey={'Curls':.0027,'Beard':.023,'Moustache':.042,'Brows':.009}[name]
                if name=='Beard':
                    x,y,z=xyz[:,0,:].T
                    grey=grey+.108*np.exp(-((x+2.)/32.)**2-((z+104.)/21.)**2)*np.clip((y+23.)/27.,0.,1.)
                masks=pick<grey
                shades=surface(name+' · silver',(.611,.486,.341),.267)
                shades.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.48
                data.materials.append(shades)
                indices=data.attributes.new('material_index','INT','CURVE')
                indices.data.foreach_set('value',masks.astype('i'))
                radius[masks]*=1.52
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
    if opt.body:
        import dressing
        a['skin']=dressing.collar_fit(a['skin'],origin)
    head=mesh('Waterfront',a['skin'],a['quads'],mat,a['uv'],3)
    optics.eyes(a,mesh,surface,None if opt.skin else clay)
    if opt.groom:
        strands(origin)
    if opt.body:
        import expression
        expression.sculpt(head,a)
        rig=dressing.costume(STUDY,head,mesh,surface)
    studio(scene,origin)
    if opt.body:
        dressing.floor_and_views(surface,orient)
        if opt.frame:
            scene.use_preview_range=False
            scene.frame_set(opt.frame)
    link_portrait_light(scene)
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
    if opt.save and opt.body and opt.skin:
        import panel
        panel.prepare(scene,DISTRICT/'Art'/'Original'/'Studies'/'Waterfront')
    if opt.save:
        bpy.ops.file.pack_all()
        path=folder/'Waterfront.blend'
        if path.exists():
            raise FileExistsError(path)
        if opt.body:
            # Save a matching set of fitted arrays. Other studies overwrite
            # the intermediate files at the root of Checks/Waterfront.
            inputs=folder/'Inputs'
            inputs.mkdir()
            for name in ('body.json','body.npz','hand-bake.json','fabric-bake.json'):
                if (STUDY/name).is_file():
                    shutil.copyfile(STUDY/name,inputs/name)
            if opt.skin:
                for name in ('panel.py','Review.cmd'):
                    shutil.copyfile(HERE/name,folder/name)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    for name in opt.views:
        if opt.body:
            import panel
            panel.camera_pose(name)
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

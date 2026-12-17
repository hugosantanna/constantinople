# A presentation glazing pass. Keep direct solar illumination through the panes.
mat('Daylight','536662',.31,.32)
gl=materials['Daylight'].node_tree
shader=gl.nodes.get('Principled BSDF')
geo=gl.nodes.new('ShaderNodeNewGeometry')
geo.location=(-560,0)
mix=gl.nodes.new('ShaderNodeMixShader')
mix.location=(330,20)
lightpane=gl.nodes.new('ShaderNodeEmission')
lightpane.inputs[0].default_value=(.74,.875,1,1)
lightpane.inputs[1].default_value=3.28
lightpane.location=(0,300)
gl.links.new(geo.outputs['Backfacing'],mix.inputs[0])
gl.links.new(lightpane.outputs[0],mix.inputs[1])
gl.links.new(shader.outputs[0],mix.inputs[2])
gl.links.new(mix.outputs[0],gl.nodes.get('Material Output').inputs[0])
gl.nodes.get('Material Output').location=(590,20)
def build():
    for key,items in list(batches.items()):
        mesh=bpy.data.meshes.new(key)
        obj=bpy.data.objects.new(key,mesh)
        s.collection.objects.link(obj)
        mids={};verts={};faces=[];uvs=[];indices=[];smooth=[]
        for matname,points,uv,sm in items:
            ids=[verts.setdefault(tuple(round(x,5) for x in p),len(verts)) for p in points]
            ids0=list(dict.fromkeys(ids))
            if len(ids0)<3:continue
            faces.append(ids0)
            if uv is None:uvs.extend((0.,0.)*len(ids0))
            else:
                for i in ids0:uvs.extend(uv[ids.index(i)])
            indices.append(mids.setdefault(matname,len(mids)))
            smooth.append(sm)
        for m in mids:mesh.materials.append(materials[m])
        mesh.from_pydata(list(verts.keys()),[],faces)
        mesh.update()
        mesh.polygons.foreach_set('material_index',indices)
        mesh.polygons.foreach_set('use_smooth',smooth)
        layer=mesh.uv_layers.new()
        layer.data.foreach_set('uv',uvs)
        mesh.validate()
        print(key,len(mesh.polygons),flush=True)
        del batches[key]
build()
glass=bpy.data.objects['15 | Glazing']
glass.visible_shadow=False
glass.visible_diffuse=False
s.render.engine='CYCLES'
s.cycles.samples=32
s.cycles.max_bounces=5
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.028
try:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.get_devices()
    for device in prefs.devices:
        device.use=device.type=='OPTIX'
        print(device.name,device.use)
    if any(dev.use for dev in prefs.devices):s.cycles.device='GPU'
except Exception as e:print(e)
s.world=bpy.data.worlds.new('Sea of Marmara')
s.world.use_nodes=True
world=s.world.node_tree
bg=world.nodes.get('Background')
bg.inputs[0].default_value=(.42,.627,1,1)
bg.inputs[1].default_value=.46
def light(name,kind,position,target,color,energy,size):
    data=bpy.data.lights.new(name,kind)
    data.energy=energy
    data.color=color
    if kind=='AREA':data.shape='DISK';data.size=size
    elif kind=='SUN':data.angle=size
    else:data.shadow_soft_size=size
    ob=bpy.data.objects.new(name,data)
    s.collection.objects.link(ob)
    ob.location=position
    ob.rotation_euler=(V(target)-V(position)).to_track_quat('-Z','Y').to_euler()
    return ob
light('Late afternoon','SUN',(-73,-44,75),(0,0,0),(1,.82,.61),5.0,.025)
for y in [-18,0,18]:
    light('Reflected light','AREA',(0,y,18),(0,y,38),(1,.77,.48),880,12)
    light('Skylight bounce','AREA',(0,y,20),(0,y,0),(1,.85,.69),510,10)
for i in both:
    for y in [-14,0,14]:
        light('Oil lamps','POINT',(9*i,y,6.9),(0,0,0),(1,.54,.18),95,1.6)
views={
    'Overview':((-141,-220,148),(0,-27,5),42,0),
    'Threshold':((0,-52,1.84),(0,-30,4.55),25,.65),
    'West':((-124,-181,89),(0,-23,14),42,0),
    'Nave':((0,-31,1.76),(0,1,18.9),14.7,.55),
    'Atrium':((-13,-81,2),(0,-39,14),23,0),
    'East':((-111,142,82),(0,0,18),45,0),
    'Gallery':((-17.14,-4.34,13.39),(7.1,4.2,16.6),18,.46),
    'Dome':((0,0,11.35),(0,.01,47),19,.34),
    'Sanctuary':((-10,-13,2),(1,15,9),22,.44)}
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
for name,(pos,aim,lens,exp) in views.items():
    data=bpy.data.cameras.new(name)
    data.lens=lens
    data.clip_end=1500
    cam=bpy.data.objects.new(name,data)
    s.collection.objects.link(cam)
    cam.location=pos
    cam.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()
def select_view(name):
    s.camera=bpy.data.objects[name]
    assert s.camera.type=='CAMERA'
    s.view_settings.exposure=views[name][3]
s.render.resolution_percentage=100
s.render.resolution_x=2240;s.render.resolution_y=1400
select_view('West')
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active
            sp.clip_end=2000;sp.overlay.show_overlays=False
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=7
            sp.shading.color_type='TEXTURE'
            sp.shading.show_cavity=True
            sp.shading.show_shadows=True
if 'export' in args:
    for ob in s.objects:ob.select_set(ob.type=='MESH' and ob!=glass)
    bpy.ops.export_scene.gltf(use_selection=True,filepath=str(R/'Hagia Sophia.glb'),export_format='GLB',export_cameras=False,export_lights=False)
mat('Slate','223644',.91)
bpy.ops.mesh.primitive_plane_add(size=3500,location=(0,0,-3.145))
plinth=bpy.context.object
plinth.name='Studio floor | presentation only'
plinth.data.materials.append(materials['Slate'])
plinth.select_set(False)
if 'save' in args:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(R/'Hagia Sophia.blend'),compress=True)
if 'draft' in args:
    s.render.resolution_x=1040;s.render.resolution_y=650;s.cycles.samples=5
for name in args:
    if name not in views:continue
    select_view(name)
    s.render.filepath=str(R/'Preview'/(name+'.png'))
    bpy.ops.render.render(write_still=True)

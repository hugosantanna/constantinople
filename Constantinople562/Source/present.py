"""Reproducible cameras and city exports."""
s.render.engine='CYCLES'
s.cycles.samples=6 if 'draft' in args else 26
s.cycles.max_bounces=4
s.cycles.use_denoising=True
s.cycles.adaptive_threshold=.028
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
prefs.get_devices()
for device in prefs.devices:device.use=device.type=='OPTIX'
if any(dev.use for dev in prefs.devices):s.cycles.device='GPU'
s.world=bpy.data.worlds.new('Bosporus daylight')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.46,.695,1,1)
bg.inputs[1].default_value=.58
def light(name,kind,pos,aim,color,power,r):
    data=bpy.data.lights.new(name,kind)
    data.energy=power;data.color=color
    if kind=='SUN':data.angle=r
    else:data.shape='DISK';data.size=r
    ob=bpy.data.objects.new(name,data)
    groups['ST'].objects.link(ob)
    ob.location=pos
    ob.rotation_euler=(V(aim)-pos).to_track_quat('-Z','Y').to_euler()
    return ob
sun=light('West light','SUN',world(-81,-69,94),V((0,0,0)),(1,.8,.575),5.4,.029)
for y in [-18,0,18]:
    light('Bounced daylight','AREA',world(y,0,18),world(y,0,33),(1,.78,.56),900,12)
    light('Lamps','AREA',world(y,0,18),world(y,0,0),(1,.74,.59),620,11)
target=world(horse_x,horse_y,ground+column_top+3.63)
for j in range(-4,5):
    light('Narthex bounce','AREA',world(-37.09,6.1*j,4.82),world(-37.09,6.1*j,10.63),(1,.794,.544),178,3.75)
    light('Narthex fill','AREA',world(-37.09,6.1*j,7.75),world(-37.09,6.1*j,0),(1,.856,.73),114,3.2)
views={
'Narthex':(world(-37.1,12.2,1.65),world(-37.1,-3.4,7.68),18,.44),
'Capital':(world(-1.47,-10.7,6.46),world(-3.06,-15.67,6.84),46,.45),
'Nave':(world(-31,0,1.76),world(1,0,18.9),14.7,.55),
'Augustaion':(world(-138,-213,117),world(-22,-57,10),35,.03),
'Court':(square(-29,-24,1.72),square(2,20,12),21,-.06),
'Senate':(square(-24,6,1.75),square(32,0,9.3),39,0),
'Horseman':(target+V((-6.57,-16.7,2.97)),target,46,.18),
'Column':(square(28,-24,9.8),square(-18,17,25),22,.04),
'Portico':(square(-29.55,-31.51,1.7),square(-11,-26,2.96),24,.24),
'Peninsula':(V((-2750,-4150,8000)),V((-2750,780,-31)),35,0),
'Procession':(square(-5,-26,1.7),square(-5,23,24.9),17,.02),
'Church':(world(-47,-119,15),world(-18,-6,18),30,.06)}
s.render.resolution_x=1040 if 'draft' in args else 2240
s.render.resolution_y=650 if 'draft' in args else 1400
s.render.resolution_percentage=100
for key,(pos,aim,lens,exp) in views.items():
    d=bpy.data.cameras.new(key)
    d.lens=lens;d.clip_end=30000
    if key=='Peninsula':d.type='ORTHO';d.ortho_scale=10000
    ob=bpy.data.objects.new(key,d)
    groups['ST'].objects.link(ob)
    ob.location=pos
    ob.rotation_euler=(aim-pos).to_track_quat('-Z','Y').to_euler()
    ob['Exposure']=exp
def choose(key):
    s.camera=bpy.data.objects[key]
    s.view_settings.exposure=views[key][3]
    sun.rotation_euler=(-V((72,-83,53)) if key in ['Horseman','Column'] else -world(-81,-69,94)).to_track_quat('-Z','Y').to_euler()
choose('Augustaion')
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.clip_end=30000
            sp.overlay.show_overlays=False
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=6
            sp.shading.color_type='MATERIAL'
            sp.shading.show_cavity=True
            sp.shading.show_shadows=True
if 'save' in args:
    route=['Procession','Augustaion','Column','Horseman','Senate','Portico','Narthex','Capital','Nave']
    poses={}
    for name in route:
        pos,aim,lens,_=views[name]
        d=aim-pos
        poses[name]=[round(pos.x*100),round(-pos.y*100),round(pos.z*100),round(degrees(atan2(d.z,hypot(d.x,d.y))),2),round(degrees(atan2(-d.y,d.x)),2),round(degrees(2*atan(18/lens)))]
    (here/'cameras.json').write_text(json.dumps(poses,indent=2))
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'Augustaion.blend'),compress=True)
if 'export' in args:
    # Flatten the parent transforms in the export copy for Unreal static-mesh import.
    for ob in s.objects:
        if ob==glass:
            ob.select_set(False)
            continue
        ob.select_set(ob.type=='MESH')
        if ob.type=='MESH' and ob.parent:
            m=ob.matrix_world.copy()
            ob.parent=None
            ob.matrix_world=Matrix.Identity(4)
            ob.data.transform(m)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(root/'Augustaion.glb'),use_selection=True,export_format='GLB',export_lights=False,export_cameras=False)
for k in args:
    if k in views:
        choose(k)
        s.render.filepath=str(root/('Checks' if 'draft' in args else 'Preview')/(k+'.png'))
        bpy.ops.render.render(write_still=True)

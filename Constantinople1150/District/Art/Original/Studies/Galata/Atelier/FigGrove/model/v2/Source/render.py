"""Render matched views. Args after --: camera-name fragments (or all), optional samples=N scale=P. CPU, two threads."""
import bpy, sys, os, math
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['all']
want=[x for x in a if '=' not in x]; kv=dict(x.split('=') for x in a if '=' in x); sc=bpy.context.scene; r=sc.render
r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=int(kv.get('samples',64)); c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=4; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4
r.threads_mode='FIXED'; r.threads=2; r.resolution_percentage=int(kv.get('scale',100)); r.image_settings.file_format='PNG'; r.use_persistent_data=True; sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
ob=bpy.data.objects; col=bpy.data.collections; w=sc.world.node_tree.nodes; bg=next(n for n in w if n.type=='BACKGROUND')
def pose(deg):   # deg: object name -> fraction of the documented swing; saved master is not changed
    for o in col['06_Doors_Shutters'].objects:
        if o.get('kind')!='shutter': o.rotation_euler[2]=math.radians(o['closed_rot_z_deg']+o['open_delta_deg']*next((v for k,v in deg.items() if k in o.name),0))
fill=bpy.data.lights.new('RENDER_Fill','AREA'); fo=ob.new('RENDER_Fill',fill); sc.collection.objects.link(fo); fill.size=1.2; fo.hide_render=True
for cam in sorted((o for o in ob if o.type=='CAMERA'),key=lambda o:o.name):
    if not(want==['all'] or any(k in cam.name for k in want)): continue
    n=cam.name; sc.camera=cam; r.resolution_x,r.resolution_y=cam['res_x'],cam['res_y']; ortho=cam.data.type=='ORTHO'; plan='Plan' in n; interior='Interior' in n
    col['PREVIEW_Staging'].hide_render=ortho; ob['PREVIEW_Sun'].hide_render=False
    if ortho: ob['PREVIEW_Sun'].users_collection[0].hide_render=False
    for o in col['PREVIEW_Staging'].objects:
        if o.name!='PREVIEW_Sun': o.hide_render=ortho
    for k in ('03_Growth_Wood','04_Leaves_Dynamic'):
        for o in col[k].objects: o.hide_render=ortho and not plan and 'YardVine' not in o.name
    col['02_Grounds'].hide_render=ortho and not plan
    side=n[:6] in('CAM_03','CAM_17')
    for o in col['05_Props'].objects: o.hide_render=ortho and not plan and ('Garden_Fence' in o.name or 'CottageHearth' in o.name or (side or 'CAM_02' in n) and o.location.x<16 and o.name.startswith('PROP_') or side and 'ToolsAndTack' in o.name)
    for o in ob:
        if o.name.startswith('SM_Cottage') and side or o.name.startswith('SM_Spring') and ortho and not plan: o.hide_render=True
        elif o.name.startswith(('SM_Cottage','SM_Spring')): o.hide_render=False
    for o in col['06_Doors_Shutters'].objects: o.hide_render='Hurdle' in o.name and ortho and not plan or ('SM_Cottage' in o.name and side)
    pose({} if ortho else {'StoreArch_Leaf_R':.92,'StoreArch_Leaf_L':.25,'FamilyDoor':.7,'Cottage_C1_Door':.75,'Cottage_C2_Door':.5} if not interior else {'StoreArch':.95,'ServiceDoor':.0,'FamilyDoor':.95})
    c.samples=int(kv.get('samples',64))*(2 if interior else 1); sc.view_settings.exposure=float(kv.get('ev',{'CAM_12':1.3,'CAM_32':1.2,'CAM_31':1.5,'CAM_28':.7,'CAM_13':1.0,'CAM_14':.7,'CAM_15':1.3,'CAM_16':.7,'CAM_10':.75}.get(n[:6],.45))); bg.inputs[1].default_value=1.0 if ortho else .85
    fo.hide_render=not interior and 'Byre' not in n; fo.location=cam.location+cam.matrix_world.to_quaternion()@__import__('mathutils').Vector((0,.35,.1)); fo.rotation_euler=cam.rotation_euler; fill.energy={'CAM_12':42,'CAM_32':34,'CAM_13':42,'CAM_14':30}.get(n[:6],0); fill.color=(1,.93,.82); c.diffuse_bounces=6 if interior else 3; c.max_bounces=8
    if 'Section' in n: fo.hide_render=False; fo.location=(24.8,22.1,4.4); fo.rotation_euler=(math.radians(90),0,0); fill.energy=1500; fill.size=15
    else: fill.size=1.2
    r.filepath=os.path.join(ROOT,'Renders',n[4:]+'.png'); bpy.ops.render.render(write_still=True); print('RENDERED',n,flush=True)

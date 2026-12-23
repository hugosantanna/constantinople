"""Open the master, then: blender -b master.blend ... --python render.py -- [scale] [samples] [CAM filter,comma list] [out folder]"""
import bpy,sys,os,time
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];K=float(a[0])if a else 1.;N=int(a[1])if len(a)>1 else 64;F=a[2].split(',')if len(a)>2 else['CAM'];O=a[3] if len(a)>3 else 'renders'
sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=N;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=5;c.diffuse_bounces=3;c.glossy_bounces=2;c.transmission_bounces=2;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_persistent_data=True;sc.render.image_settings.file_format='PNG'
root=os.path.join(os.path.dirname(bpy.data.filepath),O);C=bpy.data.collections;B=[k for k in C if k.name.startswith('HB_')and k.name[3:]in('M1','M2','M3','M4','W1','W2','W3','W4','B1','B2','B3','S1','S2','T1')]
for o in sorted((o for o in bpy.data.objects if o.type=='CAMERA'),key=lambda o:o.name):
    if not any(f in o.name for f in F):continue
    t=time.time();hid=[]
    def hide(x):
        if not x.hide_render:x.hide_render=True;hid.append(x)
    if o.get('first_row'):
        [hide(k)for k in B if k.name not in('HB_B1','HB_W1','HB_M1')];hide(C['BACKDROP_NotForExport'])
        for q in list(C['HB_MovingLeaves'].objects)+list(C['HB_Props'].objects)+list(C['HB_Boats'].objects):
            if q.matrix_world.translation.y>25.5 or (q.matrix_world.translation.y<-4.2):hide(q)
        for n in('HB_Vine_W1','HB_Vine_W4','HB_Vine_M3','HB_Ground_Yards','HB_SilkRack_1','HB_SilkRack_2','HB_SilkSkeins','HB_HideRack','HB_CarrierRail','HB_TwineReelingTable','HB_AdzeBlocks','HB_SparRack','HB_Ground_PackLane','HB_Ground_JoiningBank','HB_Ground_Footpaths','HB_Ground_WestAisle','HB_Ground_Returns','HB_Ground_Aprons'):hide(bpy.data.objects[n])
        for q in C['HB_Berth'].objects:
            if q.name in('HB_Berth_Deck','HB_Berth_Piles'):hide(q)
    if o.get('only'):
        [hide(k)for k in B if k.name!='HB_'+o['only']];hide(C['BACKDROP_NotForExport']);hide(C['HB_Props']);hide(C['HB_Boats']);hide(C['HB_Ground']);hide(C['HB_Berth'])
        for q in C['HB_MovingLeaves'].objects:
            if q['building']!=o['only']:hide(q)
    ex=sc.view_settings.exposure;sc.view_settings.exposure=ex+o.get('exposure',0.);sc.camera=o;sc.render.resolution_x=int(o['res_x']*K);sc.render.resolution_y=int(o['res_y']*K);sc.render.resolution_percentage=100;sc.render.filepath=os.path.join(root,o.name[4:]+'.png');bpy.ops.render.render(write_still=True);print('RENDER',o.name,round(time.time()-t,1),flush=True)
    sc.view_settings.exposure=ex
    for x in hid:x.hide_render=False

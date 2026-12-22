"""Review stills. Nothing is saved to the .blend.
blender -b GoldenHorn_v2.blend -t 2 --python-exit-code 1 --python Source/render.py -- SCENE_FOLDER name[,name] [width] [samples]
Append _before to a name to hide the two ties. Morning and evening use the game's own sun path."""
import bpy, sys, os, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import staging, context
a=sys.argv[sys.argv.index('--')+1:]; W=int(a[2]) if len(a)>2 else 1600; N=int(a[3]) if len(a)>3 else 16; D=bpy.data; sc=bpy.context.scene; K=(-1327.91015,1430.24784,37.76046)
# name: eye, yaw, pitch, horizontal field, height over width
V={'RidgeTight':(K,48.5,-1.3,37,.4266),'Opening':(EYES['SurveyReveal'],44.5,-1.2,37,.36),'Saddle':(EYES['Saddle'],44.5,-1.,37,.36),'Pier':(EYES['Jetty'],38.5,.8,59,.36),'RidgeAnchorage':(K,35.5,-1.8,9,.4),
 'JointWest':((-516.,809.,13.),None,None,58,.56),'JointEast':((-452.,905.,12.),None,None,58,.56),'Above':((-560.,960.,95.),None,None,60,.62)}
AIM={'JointWest':(-492,763,4.5),'JointEast':(-419,857,4.),'Above':(-452,815,2)}
def rinse(sec,name,preset):
    """Sun bearing from the calendar convention in RegiaSky, as used in Rise/Site/bank_review.py."""
    phase=math.radians((sec-360.)*.30); hour=phase-.08*math.sin(phase); d=math.radians(8.84205); phi=math.radians(41.008); m=math.cos(d)*math.cos(hour); x=-math.cos(d)*math.sin(hour); y=math.sin(phi)*m-math.cos(phi)*math.sin(d); z=math.sin(phi)*math.sin(d)+math.cos(phi)*m
    sy=(math.degrees(math.atan2(y,x))-33.5)%360; el=math.degrees(math.asin(z)); print('SUN',name,sec,round(sy,2),round(el,2)); return (sy,el,*preset)
EVE=(9.,(1.,.55,.26),.8,[(0,(.60,.34,.18)),(.054,(.40,.28,.24)),(.144,(.16,.20,.27)),(.41,(.04,.085,.17))],(1,.42,.19),.63,2.4,(.09,.08,.11),(.90,.45,.25),9000,95,(.27,.22,.22))
MOR=(8.,(1.,.74,.50),.8,[(0,(.55,.46,.41)),(.05,(.38,.41,.47)),(.15,(.14,.25,.44)),(.5,(.03,.09,.24))],(1,.62,.34),.6,2.,(.18,.21,.29),(.92,.74,.60),8500,90,(.27,.31,.38))
staging.MOODS={'Evening':rinse(662.,'Evening',EVE),'Morning':rinse(80.,'Morning',MOR)}; staging.moods(D,lambda o:(sc.collection.objects.link(o),o)[1])
for o in D.objects:
    if o.name.startswith(('STAGE_','GUIDE_')) and o.name!='STAGE_Water': o.hide_render=True
context.load_context(a[0]); D.materials['GH_Lamp'].node_tree.nodes['LampPower'].outputs[0].default_value=0; D.objects['GH_LampsReserve'].hide_render=True
c=sc.cycles; sc.render.engine='CYCLES'; c.device='CPU'; sc.render.threads_mode='FIXED'; sc.render.threads=2; c.samples=N; c.seed=1150; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.sample_clamp_indirect=4; sc.render.use_simplify=True; c.texture_limit_render='1024'
v=sc.view_settings; v.view_transform='AgX'; v.look='AgX - Medium High Contrast'; v.exposure=.55; I=sc.render.image_settings; I.file_format='PNG'; I.color_mode='RGB'; os.makedirs(os.path.join(ROOT,'Renders'),exist_ok=True)
cd=D.cameras.new('REVIEW'); cam=D.objects.new('REVIEW',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.sensor_fit='HORIZONTAL'; cd.clip_start=.5; cd.clip_end=40000; done=None
for name in a[1].split(','):
    q=name.split('_'); mood='Morning' if 'Morning' in q else 'Evening'; E,y,p,f,r=V[q[0]]
    if y is None: y,p=yaw(E,AIM[q[0]]),pitch(E,AIM[q[0]])
    if done!=mood: sc.world=D.worlds['STAGE_'+mood]; staging.haze(D,mood); done=mood
    for m in staging.MOODS: D.objects['STAGE_'+m+'Sun'].hide_render=m!=mood; D.objects['STAGE_'+m+'Shadow'].hide_render=True
    for o in D.collections[TIES].objects: o.hide_render='before' in q
    cam.location=E; cam.rotation_euler=(math.radians(90+p),0,math.radians(-y-90)); cd.angle=math.radians(f); sc.render.resolution_x=W; sc.render.resolution_y=round(W*r/2)*2; sc.render.resolution_percentage=100; sc.render.filepath=os.path.join(ROOT,'Renders',name+'.png'); t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',name,round(time.time()-t,1),flush=True)

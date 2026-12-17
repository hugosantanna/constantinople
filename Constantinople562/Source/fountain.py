"""Animated phiale. Metric ballistic paths and wave fields, 4 s periodic boundary."""
from pathlib import Path
import sys,math,bpy,bmesh,numpy as np
from math import *
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.open_mainfile(filepath=str(root/'Augustaion.blend'))
s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
atr=bpy.data.objects['07 | Atrium and phiale']
bm=bmesh.new();bm.from_mesh(atr.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if atr.data.materials[f.material_index].name=='Spray'],context='FACES')
bm.to_mesh(atr.data);bm.free()
c=bpy.data.collections.new('12   Phiale | moving water')
s.collection.children.link(c)
a0=radians(-33.5)
center=np.array([64*-cos(a0),64*-sin(a0),0])
rng=np.random.default_rng(562)
fps=24;period=4;length=period*fps
def paint(key,color,metal,rough,glow=0):
    m=bpy.data.materials.new(key)
    m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    p.inputs['Coat Weight'].default_value=.46
    p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=glow
    return m
pool=paint('PhialeWater',(.032,.284,.255),.39,.128)
jet=paint('PhialeStream',(.30,.706,.77),.48,.102,.13)
spray=paint('PhialeSpray',(.77,.965,1),.28,.137,.28)
froth=paint('PhialeFoam',(.63,.938,.94),.1,.21,.15)
brass=paint('PhialeBrass',(.64,.302,.049),.81,.21)
for water,trans in [(jet,.977),(spray,.897),(pool,.96)]:
    p=water.node_tree.nodes.get('Principled BSDF')
    p.inputs['IOR'].default_value=1.333
    p.inputs['Transmission Weight'].default_value=trans
    p.inputs['Base Color'].default_value=(.68,.916,.931,1) if water==pool else (.96,.987,1.,1)
    p.inputs['Metallic'].default_value=0
    p.inputs['Coat Weight'].default_value=0
    p.inputs['Roughness'].default_value=.027 if water!=spray else .045
    p.inputs['Emission Strength'].default_value=.0 if water==pool else .011 if water==jet else .078
    nodes=water.node_tree.nodes
    links=water.node_tree.links
    tex=nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=27 if water==pool else 53
    tex.inputs['Detail'].default_value=2.3
    tex.noise_dimensions='4D'
    tex.inputs['W'].default_value=.0
    attr=tex.inputs['W'].driver_add('default_value')
    attr.driver.expression='sin((frame-1)*pi/48)*1.4'
    co=nodes.new('ShaderNodeTexCoord')
    links.new(co.outputs['Object'],tex.inputs['Vector'])
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.19 if water==pool else .31
    bump.inputs['Distance'].default_value=.0036 if water==pool else .007
    links.new(tex.outputs['Fac'],bump.inputs['Height'])
    links.new(bump.outputs['Normal'],p.inputs['Normal'])
    out=nodes.get('Material Output')
    transparent=nodes.new('ShaderNodeBsdfTransparent')
    light=nodes.new('ShaderNodeLightPath')
    mix=nodes.new('ShaderNodeMixShader')
    links.new(light.outputs['Is Shadow Ray'],mix.inputs[0])
    links.new(p.outputs[0],mix.inputs[1])
    links.new(transparent.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],out.inputs[0])
sim=np.load(root/'Source/Waves.npy',mmap_mode='r')
def xyz(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1).reshape(-1,3)
def uv(x,y):return np.stack(np.broadcast_arrays(x,1-y),axis=-1).reshape(-1,2)
def grid(n,m,groups=1):
    i=np.arange(n-1)[:,None]*m+np.arange(m)
    h=(i+1)%m+(i//m)*m
    faces=np.stack([i,i+m,h+m,h],axis=-1).reshape(-1,4)
    return (faces[None,:,:]+(np.arange(groups)*n*m)[:,None,None]).reshape(-1,4).tolist()
live=[];export=[]
def add(name,ma,pos,faces,coords,fn=None):
    data=bpy.data.meshes.new(name);ob=bpy.data.objects.new(name,data);c.objects.link(ob)
    data.from_pydata((pos+center).tolist(),[],faces);data.materials.append(ma);data.update()
    data.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    lay=data.uv_layers.new();ix=np.empty(len(data.loops),dtype=np.int32)
    data.loops.foreach_get('vertex_index',ix)
    lay.data.foreach_set('uv',np.asarray(coords[ix],dtype='f').ravel())
    if fn:live.append((ob,fn))
    export.append(ob)
    return ob
# The caustic atlas is a forward projection through each wave field.
floor=paint('Phiale floor mosaic',(.27,.47,.4),0,.32)
nodes=floor.node_tree.nodes;links=floor.node_tree.links
p=nodes.get('Principled BSDF')
t=nodes.new('ShaderNodeTexImage')
img=bpy.data.images.load(str(root/'Source/BasinWaves.tga'))
img.alpha_mode='CHANNEL_PACKED'
img.colorspace_settings.name='Non-Color'
img.pack()
t.image=img
co=nodes.new('ShaderNodeTexCoord')
scale=nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.125
links.new(co.outputs['UV'],scale.inputs[0])
offset=nodes.new('ShaderNodeVectorMath');offset.operation='ADD'
links.new(scale.outputs[0],offset.inputs[0])
for i,exp in enumerate(['(floor((frame-1)*2/3)%8)/8','(7-floor((frame-1)/12))/8']):
    offset.inputs[1].driver_add('default_value',i).driver.expression=exp
links.new(offset.outputs[0],t.inputs['Vector'])
ramp=nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.04;ramp.color_ramp.elements[0].color=(.029,.117,.112,1)
ramp.color_ramp.elements[1].position=.94;ramp.color_ramp.elements[1].color=(.49,.785,.69,1)
links.new(t.outputs['Alpha'],ramp.inputs[0])
links.new(ramp.outputs[0],p.inputs['Base Color'])
ang=tau*np.arange(128)/128
x=np.cos(ang)*np.array([[.49],[4.19]])
y=np.sin(ang)*np.array([[.49],[4.19]])
add('Bed',floor,xyz(x,y,.81),grid(2,128),uv(.5+x/8.4,.5-y/8.4)).visible_shadow=False
export.clear()
def sheet(name,r1,r2,z,n,m,upper=False):
    r=np.linspace(r1,r2,n)[:,None];a=tau*np.arange(m)/m+a0
    x=r*np.cos(a);y=r*np.sin(a)
    ix=np.rint((.5+x/8.4)*512-.5).astype(int)
    iy=np.rint((.5-y/8.4)*512-.5).astype(int)
    def wave(t):
        p=t*tau/period
        if upper:h=.0045*np.sin(36*r-11*p)+.0025*np.sin(13*x-17*y+8*p)
        else:
            f=t*16;k=int(f)
            h=(1-f+k)*sim[k%64,iy,ix]+(f-k)*sim[(k+1)%64,iy,ix]
            h+=.0025*np.sin(9*x+13*y-3*p)+.0018*np.cos(18*x-12*y+5*p)
        return xyz(x,y,z+h)
    add(name,pool,xyz(x,y,z),grid(n,m),uv(.5+x/10,.5-y/10),wave)
sheet('F01_LowerBasin',.468,4.122,1.045,135,544)
sheet('F02_UpperBowl',.08,1.227,3.107,28,112,True)
# Main jets travel under g, thinning as velocity increases. A travelling perturbation breaks the reflection.
g=9.81;h0=3.197;vz=1.09;vr=1.765
flight=(vz+sqrt(vz*vz+2*g*(h0-1.045)))/g
hit=1.485+vr*flight
print('Landing',flight,hit,flush=True)
def jets():
    n,m=151,12
    j=np.arange(12)[:,None,None];a=a0+j*pi/6
    u=np.linspace(0,1.02,n)[None,:,None]
    b=np.arange(m)*tau/m
    dt=u*flight;z=h0+vz*dt-.5*g*dt**2;r=1.485+vr*dt
    speed=np.sqrt(vr*vr+(vz-g*dt)**2)
    radius=.045*np.sqrt(speed[:,0:1,:]/speed)
    def stream(t=None):
        if t is None:
            return xyz(r*np.cos(a)+radius*(-np.sin(a)*np.cos(b)-np.cos(a)*np.sin(b)*(vz-g*dt)/speed),
                       r*np.sin(a)+radius*(np.cos(a)*np.cos(b)-np.sin(a)*np.sin(b)*(vz-g*dt)/speed),z+radius*np.sin(b)*vr/speed)
        h=tau*(dt-t)
        k=np.sin(5.5*h+j*4.42+.64*np.sin(2.25*h+j))
        q=np.cos(10.25*h+j*1.8+1.4*k)
        m1=np.sin(19.25*h+2.77*j+q)
        t1=np.clip((u-.22)*1.43,0,1)
        stretch=np.maximum(.025,1+.07*k+.1*q+t1*(.47*k+.39*q+.225*m1+.13*np.sin(4*b+7*h)-.295))
        size=radius*stretch
        side=size*np.cos(b)+(.003+u*.018)*u*k
        dz=size*np.sin(b)*vr/speed
        dr=r-size*np.sin(b)*(vz-g*dt)/speed+.024*u*u*np.cos(2.75*h+j*1.3)
        return xyz(dr*np.cos(a)-side*np.sin(a),dr*np.sin(a)+side*np.cos(a),z+dz+.01*u*(q-k))
    add('F03_TwelveJets',jet,stream(),[q[::-1] for q in grid(n,m,12)],uv(u+0*b,j+.5+0*b),stream)
jets()
# Brass nozzles and rings integrated into the existing marble bowl.
def fittings():
    pts=[];faces=[]
    def tube(start,end,r1,r2,m=18):
        first=len(pts);v=Vector(end)-Vector(start);v.normalize()
        p=v.orthogonal().normalized();q=v.cross(p)
        for at,r in [(start,r1),(end,r2)]:
            for j in range(m):pts.append(tuple(Vector(at)+r*(p*cos(tau*j/m)+q*sin(tau*j/m))))
        for j in range(m):
            i=first+j;k=first+(j+1)%m
            faces.append([i,k,k+m,i+m])
        faces.append(list(range(first+m-1,first-1,-1)));faces.append(list(range(first+m,first+m*2)))
    for j in range(12):
        a=a0+pi*j/6
        def pt(r,z):return (r*cos(a),r*sin(a),z)
        for s0,s1,h,k,r,v in [(1.27,1.42,3.098,3.158,.133,.084),(1.41,1.497,3.155,3.203,.079,.069),(1.469,1.497,3.188,3.203,.093,.092)]:
            tube(pt(s0,h),pt(s1,k),r,v)
    for z,r,w in [(2.769,1.537,.042),(2.928,1.536,.034),(3.099,1.539,.028),(1.212,.55,.062),(2.03,.56,.049),(3.475,.124,.041)]:
        for j in range(96):
            def p(i):return (r*cos(tau*i/96),r*sin(tau*i/96),z)
            tube(p(j),p(j+1),w,w,10)
    add('F04_GiltSpouts',brass,np.array(pts),faces,np.zeros((len(pts),2)))
fittings()
# Each spray droplet carries a repeatable phase and direction in its UV channel.
def drops(name,count,mode,ma):
    k=np.arange(count);j=k%12;angle=a0+pi*j/6
    seed=rng.uniform(.001,.999,count).astype(np.float16).astype(float)
    ang=seed*2*pi
    v=np.mod(seed*61.73,1);w=np.mod(seed*17.46,1)
    rad=.003+.008*w**2 if mode==0 else .004+.009*w**2
    if mode==1:rad=.005+.013*v
    if mode==2:rad=.005+.009*v
    off=xyz(np.cos(angle),np.sin(angle),0)
    direction=xyz(np.cos(ang),-np.sin(ang),0)
    base=off*hit+np.array([0,0,1.022])
    if mode==2:base=direction*.015+np.array([0,0,3.48])
    if mode==3:base=off*1.485+np.array([0,0,h0])
    ico=bmesh.new();bmesh.ops.create_icosphere(ico,subdivisions=1,radius=1.0);ico.verts.index_update()
    pts=np.array([tuple(v.co) for v in ico.verts]);size=len(pts)
    faces=np.array([[v.index for v in f.verts] for f in ico.faces]);ico.free()
    faces=(faces[None,:,:]+(k*size)[:,None,None]).reshape(-1,3).tolist()
    shape=pts[None,:,:]*rad[:,None,None]
    shape[:,:,2]*=[1.51,.69,1.7,3.15][mode]
    def ball(t=None):
        at=base.copy()
        if t is not None:
            cycles=[8,5,5,5][mode]
            u=(t*cycles/4+seed*8+j*.38198)%1
            if mode==0:
                speed=.74+1.72*v*v
                dt=u*speed*2/g
                at+=direction*(dt*(.46+.97*w)+.045)[:,None]
                at[:,2]+=speed*dt-.5*g*dt**2
            elif mode==1:
                at+=direction*(u*(.31+.18*v))[:,None];at[:,2]+=.028+.023*np.sin(pi*u)
            elif mode==2:
                dt=(.83+v*.15)*u
                at+=direction*(dt*(.39+.69*w))[:,None]
                at[:,2]+=(2.07+1.16*v)*dt-.5*g*dt**2
                at[:,2]=np.maximum(at[:,2],3.053)
            else:
                dt=u*(flight+.04)
                at+=off*(dt*(vr+.215*(w-.5)))[:,None]+direction*(dt*(.08+.29*v**3))[:,None]
                at[:,2]+=(vz+.22*(v-.5))*dt-.5*g*dt**2
        return (at[:,None,:]+shape).reshape(-1,3)
    add(name,ma,ball(),faces,uv(np.repeat(seed,size),np.repeat(j+.5,size)),ball)
drops('F05_Impact',12*112,0,spray)
drops('F06_Foam',12*84,1,froth)
drops('F07_Crown',276,2,jet)
drops('F08_Mist',12*121,3,spray)

# A bubbling crest continuously feeds the small crown of droplets.
def plume():
    n,m=30,21
    b=np.arange(m)*tau/m;u=np.linspace(0,1,n)[:,None]
    def crest(t):
        p=t*tau/4
        r=(.067+.015*np.cos(u*21-8*p+np.sin(b*3))+.012*np.sin(b*5+u*13-6*p))*(1-u**5)
        return xyz(r*np.cos(b)+.014*u*np.cos(5*u-4*p),r*np.sin(b)+.018*u*np.sin(6*u-5*p),3.45+u*(.393+.051*np.cos(6*p)+.033*np.cos(b*5+7*p)))
    add('F09_Bubble',jet,crest(0),[q[::-1] for q in grid(n,m)],uv(u,b/tau),crest)
plume()
# Short, perforated splash sheets round the impact craters.
def skirts():
    n,m=7,108
    i=np.arange(12)[:,None,None];a=a0+i*pi/6
    b=tau*np.arange(m)/m;u=np.linspace(0,1,n)[None,:,None]
    def coronas(t=None):
        p=0 if t is None else t*pi/2
        amp=.5+.31*np.sin(9*b+8*p+2.6*i)+.19*np.sin(17*b-11*p+4*i)
        rise=.048+.132*amp**2+.016*np.sin(4*b-8*p+i)
        r=.064+.089*u+.047*u*u+.018*np.cos(7*b-7*p+i)
        z=1.018+u*rise
        if t is None:r=.064+.12*u;z=1.018+u*.13
        return xyz(hit*np.cos(a)+r*np.cos(b),hit*np.sin(a)-r*np.sin(b),z+0*b+0*i)
    add('F10_Splash',spray,coronas(),grid(n,m,12),uv(u+0*b,i+.01+.98*b/tau),coronas)
skirts()
if 'export' in args:
    bpy.ops.object.select_all(action='DESELECT')
    for ob in export:ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(root/'Source/PhialeFlow.glb'),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_texcoords=True)
def camera(name,r,angle,z,aim,lens):
    d=bpy.data.cameras.new(name);d.lens=lens;d.clip_end=30000
    ob=bpy.data.objects.new(name,d);c.objects.link(ob)
    ob.location=Vector(center)+Vector((-r*cos(angle),-r*sin(angle),z))
    ob.rotation_euler=(Vector(center)+Vector((0,0,aim))-ob.location).to_track_quat('-Z','Y').to_euler()
    print('Camera',name,[round(float(v),3) for v in ob.location],degrees(atan2(aim-z,r)),-degrees(angle),degrees(2*atan(18/lens)),flush=True)
    return ob
s.camera=camera('Phiale',8.23,a0+.326,2.89,2.25,29)
camera('Drops',5.48,a0-.43,1.91,1.84,38)
s.frame_start=1;s.frame_end=length;s.render.fps=fps
s.render.resolution_x=1600;s.render.resolution_y=900
s.view_settings.exposure=.05
if 'save' in args:
    for ob,fn in live:
        ob.shape_key_add(name='Basis')
        keys=ob.data.shape_keys;keys.use_relative=False
        for f in range(length):
            block=ob.shape_key_add(name='Flow %03d'%(f+1),from_mix=False)
            block.interpolation='KEY_LINEAR'
            block.data.foreach_set('co',np.asarray(fn(f/fps)+center,dtype='f').ravel())
        keys.eval_time=10;keys.keyframe_insert(data_path='eval_time',frame=1)
        keys.eval_time=10*length;keys.keyframe_insert(data_path='eval_time',frame=length)
        for layer in keys.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        print('Animated',ob.name,flush=True)
    s.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'Phiale.blend'),compress=True)


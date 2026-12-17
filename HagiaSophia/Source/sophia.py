"""Hagia Sophia, an architectural impression of 562. Metres, Z up, liturgical east +Y."""
import bpy, sys, os, random, time
from pathlib import Path
from math import *
from mathutils import Vector as V
from collections import defaultdict
from contextlib import contextmanager
R=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.unit_settings.system='METRIC'
rand=random.Random(562)
tau=2*pi
sizes=dict(Marmara=4,Thessaly=2.6,Porphyry=1.7,Onyx=3,Plinthos=4,Meadow=6,Tessera=1.55,Lead=5,Paving=5,Lime=3,Bark=1,Tile=4)
materials={}
def mat(name,hexcolor='ffffff',rough=.52,metal=0,glow=0):
    m=bpy.data.materials.new(name)
    materials[name]=m
    m.use_nodes=True
    c=[(v/255)**2.2 for v in bytes.fromhex(hexcolor)]+[1]
    nd=m.node_tree.nodes
    link=m.node_tree.links.new
    surf=nd.get('Principled BSDF')
    surf.inputs['Base Color'].default_value=c
    surf.inputs['Roughness'].default_value=rough
    surf.inputs['Metallic'].default_value=metal
    m.diffuse_color=c
    if glow:
        surf.inputs['Emission Color'].default_value=c
        surf.inputs['Emission Strength'].default_value=glow
    if name in sizes:
        for idx,(code,slot) in enumerate(zip('crn',['Base Color','Roughness','Normal'])):
            t=nd.new('ShaderNodeTexImage')
            t.location=(-670,350-330*idx)
            t.image=bpy.data.images.load(str(R/'Textures'/(name+'_'+code+'.png')))
            if idx:t.image.colorspace_settings.name='Non-Color'
            out=t.outputs[0]
            if idx==2:
                normal=nd.new('ShaderNodeNormalMap')
                normal.location=(-305,-290)
                link(out,normal.inputs['Color'])
                out=normal.outputs[0]
            link(out,surf.inputs[slot])
for k in sizes:mat(k,metal={'Lead':.44,'Tessera':.58}.get(k,0))
for params in [('Gold','f9be4b',.25,.78),('Bronze','61442e',.36,.67),('Indigo','17263c',.36,.15),('Terra','953f2b'),('Seam','56616c',.5,.45),('Pool','388d88',.18,.45),('Ivory','f3e3be',.37),('Flame','ffaf41',.24,0,16),('Spray','b8e6db',.14,.25),('Cedar','43271b'),('Pine','193627'),('Cypress','294b32'),('Leaf','45602e'),('Sage','798049'),('Olive','535f30'),('Blossom','ddba8b')]:
    mat(*params)
W,G,T,P,L,B,D,A,I,F='Marmara','Gold','Thessaly','Porphyry','Lime','Plinthos','Lead','Tessera','Indigo','Bronze'
for shade in ('Sage','Olive','Cypress','Leaf','Pine'):
    surf=materials[shade].node_tree.nodes.get('Principled BSDF')
    surf.inputs['Roughness'].default_value=.88
    surf.inputs['Specular IOR Level'].default_value=.116
both=(-1,1)
batches=defaultdict(list)
section='Nave'
def part(a):
    global section
    section=a
origin=V((0,0,0));X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def pt(x,y,z):return origin+X*x+Y*y+Z*z
@contextmanager
def frame(x=0,y=0,z=0,a=0):
    global origin,X,Y
    old=origin,X,Y
    origin,X,Y=pt(x,y,z),X*cos(a)+Y*sin(a),Y*cos(a)-X*sin(a)
    try:yield
    finally:origin,X,Y=old
def face(m,*vs,uv=None,smooth=False):
    if len(vs)<3:return
    if uv is None and m in sizes:
        n=(vs[1]-vs[0]).cross(vs[-1]-vs[0]).normalized()
        u=Z.cross(n).normalized() if abs(n.z)<.75 else X
        v=n.cross(u)
        uv=[(p.dot(u)/sizes[m],p.dot(v)/sizes[m]) for p in vs]
    batches[section].append((m,vs,uv,smooth))
def slab(m,q,delta,caps=True):
    p=[v+delta for v in q]
    if caps:
        face(m,*q[::-1]);face(m,*p)
    for j in range(len(p)):face(m,q[j-1],q[j],p[j],p[j-1])
def box(m,x,y,z,w,d,h):
    if min(w,d,h)<=.00001:return
    slab(m,[pt(x+i*w/2,y+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],Z*h)
def wall(m,q,y,d):
    slab(m,[pt(x,y+d/2,z) for x,z in q],-Y*d)
def rod(m,a,b,r,r2=None,n=8):
    a,b=pt(*a),pt(*b)
    v=(b-a).normalized()
    u=(v.cross(Z) if abs(v.z)<.9 else v.cross(X)).normalized()
    w=v.cross(u)
    dirs=[u*cos(t*tau/n)+w*sin(t*tau/n) for t in range(n)]
    q=[a+k*r for k in dirs]
    p=[b+k*(r if r2==None else r2) for k in dirs]
    for j in range(n):face(m,q[j-1],q[j],p[j],p[j-1],smooth=True)
    face(m,*q[::-1]);face(m,*p)
def cyl(m,x,y,z,r,h,r2=None,n=32):
    rod(m,(x,y,z),(x,y,z+h),r,r2,n)
def ring(m,x,y,z,r,t,h,n=64,span=tau,start=0):
    def strip(a):
        return [pt(x+cos(a)*u,y+sin(a)*u,v) for u,v in [(r,z),(r,z+h),(r-t,z+h),(r-t,z)]]
    p=strip(start)
    for j in range(1,n+1):
        q=strip(start+span*j/n)
        for k in range(4):face(m,p[k-1],q[k-1],q[k],p[k])
        p=q
def arc(m,x,y,z,r,t,d,top=None,n=20):
    # Intrados and spandrel. The empty space below is a real aperture.
    for j in range(n):
        a=pi*j/n;b=pi*(j+1)/n
        u,v=[(x+r*cos(k),z+r*sin(k)) for k in (a,b)]
        if top is None:s1,s2=[(x+(r+t)*cos(k),z+(r+t)*sin(k)) for k in (a,b)]
        else:s1,s2=(u[0],top),(v[0],top)
        wall(m,[u,s1,s2,v],y,d)
def opening(m,x,y,base,w,h,pitch,top,depth,trim=W,grid=False,bottom=None,free=False):
    r=w*.5;z=base+h-r
    if bottom!=None:box(m,x,y,bottom,pitch,depth,base-bottom)
    low=z if free else base
    for sign in both:
        box(m,x+sign*(pitch+w)/4,y,low,(pitch-w)*.5,depth,top-low)
        if trim and not free:box(trim,x+sign*(r+.085),y,base,.17,depth+.14,z-base)
    arc(m,x,y,z,r,0,depth,top,14)
    if trim:arc(trim,x,y,z,r,.17,depth+.14,n=14)
    if grid:
        pane=[pt(x-r,y+.023,base),pt(x+r,y+.023,base)]+[pt(x+r*cos(k*pi/14),y+.023,z+r*sin(k*pi/14)) for k in range(15)]
        batches['15 | Glazing'].append(('Daylight',pane,None,False))
        box(W,x,y,base-.1,w+.43,depth+.37,.18)
        cnt=max(2,round(w/.58))
        for k in range(1,cnt):
            dx=(k/cnt-.5)*w
            box(W,x+dx,y,base,.115 if k*2==cnt else .048,.15,z-base+sqrt(r*r-dx*dx))
        for k in range(1,ceil(h/.81)):
            u=base+k*.805
            width=2*sqrt(max(0,r*r-max(0,u-z)**2))
            box(W,x,y,u,width,.11,.047)
def cross(x,y,z,h,m=G,t=.12):
    box(m,x,y,z,h*.112,t,h)
    box(m,x,y,z+h*.58,h*.73,t,h*.112)
    for i in both:
        box(m,x+i*h*.345,y,z+h*.536,h*.07,t,h*.2)
        box(m,x,y,z+(0 if i<0 else .925)*h,h*.21,t,h*.075)
def col(x,y,z,h,r,m,rich=False):
    cyl(m,x,y,z+r*.76,r,h-2.13*r,r*.84,24)
    for off,r1,r2,ht,ma in [(0,1.42,1.42,.26,W),(.26,1.32,1.05,.31,W),(.56,1.16,1.16,.13,G),(.69,1.13,1,.15,F),(-1.46,.97,.97,.16,G),(-1.3,1.01,1.37,.82,W),(-.47,1.42,1.53,.2,W),(-.29,1.57,1.57,.1,G)]:
        cyl(ma,x,y,z+off*r+(h if off<0 else 0),r*r1,r*ht,r*r2,16)
    box(W,x,y,z+h-r*.21,3*r,3*r,r*.21)
    box(W,x,y,z,2.95*r,2.95*r,.19*r)
    if rich:
        for j in range(16):
            with frame(x,y,z+h,j*tau/16):
                for i in both:rod(W,(0,1.04*r,-1.26*r),(i*.24*r,1.41*r,-.49*r),.052*r,.122*r,5)
                rod(F,(0,1.207*r,-.84*r),(0,1.259*r,-.84*r),r*.122,n=8)
def rosette(x,y,z,r,d=-1):
    for radius,m in [(1,W),(.91,F),(.83,G),(.72,I),(.6,P)]:
        rod(m,(x,y-d*.085,z),(x,y+d*.063*radius**-1,z),r*radius,n=24)
    cross(x,y+d*.114,z-r*.47,r*.96,G,.024)
def cornice(x,y,z,w,d):
    for offset,h,t,m in [(0,.21,.12,W),(.21,.1,.26,B),(.31,.2,.49,W),(.51,.09,.3,F)]:
        box(m,x,y,z+offset,w+t,d+t,h)
def edge(m,r,z,w,h):
    ring(m,0,0,z,r,w,h,120)


def shell(r,z,h,span=tau,count=40,ribs=3):
    # Elliptical shell on a circular plan, interior mosaic lining and raised exterior seams
    n=count*ribs
    def v(a,b,k=0):
        return ((r+k)*cos(b)*cos(a),(r+k)*cos(b)*sin(a),z+(h+k)*sin(b))
    for j in range(n):
        a=span*j/n;aa=span*(j+1)/n
        for k in range(18):
            b=k*pi/36;bb=(k+1)*pi/36
            for offset,m in [(.57,D),(0,A)]:
                verts=[pt(*v(t,u,offset)) for t,u in [(a,b),(aa,b),(aa,bb),(a,bb)]]
                if k==17:verts.pop()
                face(m,*(verts if offset else verts[::-1]),smooth=True)
            if k<17:
                for offs,width,mm in [(.607,.038,'Seam')]+([(-.06,.145,I),(-.175,.048,G)] if j%ribs==0 else []):
                    rod(mm,v(a,b,offs),v(a,bb,offs),width*(1-.58*sin(b)),n=5)
    for e,t,m in [(0,.1,G),(.036,.1,I),(.13,.08,G)]:
        ring(m,0,0,z+h*sin(e),r*cos(e)+.1,.24,t, n,span)
    if span<tau:
        for j in range(36):
            a=j*pi/36;b=(j+1)*pi/36
            wall(W,[(u*cos(t),z+q*sin(t)) for t,u,q in [(a,r,h),(a,r+.6,h+.6),(b,r+.6,h+.6),(b,r,h)]],0,.23)
def roundwall(r,z,h,count,w,aperture,span=tau,thick=.88,m=B,pilaster=False):
    step=span/count
    for j in range(count):
        with frame(a=step*(j+.5)-pi/2):
            pitch=2*(r+thick/2)*tan(step/2)
            opening(m,0,r,z+.23,w,aperture,pitch+.015,z+h,thick,W,True,z)
            if pilaster:
                x=-pitch/2
                box(B,x,r+.54,z,.78,.82,h-.1)
                box(W,x,r+.6,z+h-.25,.88,1.02,.24)
                box(D,x,r+.6,z+h-.01,.95,1.09,.11)
                box(A,x,r-thick*.5,z,.58,.135,h)
                box(I,x,r-thick*.5-.08,z,.079,.062,h)
    for at,matl in [(z,W),(z+h-.14,W)]:
        ring(matl,0,0,at,r+thick*.64,thick*1.36,.22,count*3,span)
exec((R/'Source/joins.py').read_text(encoding='utf-8-sig'))
part('01 | Crown and forty lights')
roundwall(15.85,40.18,4.04,40,1.39,3.27,thick=1.14,pilaster=True)
shell(15.5,44.22,11.46)
for z,r,t,h,m in [(39.81,16.4,1.21,.19,I),(40,16.63,1.36,.19,W),(40.2,16.34,1.11,.133,G),(44.3,16.78,1.44,.18,D)]:
    edge(m,r,z,t,h)
for r,z,m in [(3.63,55.22,I),(3.44,55.23,G),(3.27,55.27,P),(2.95,55.28,I)]:
    cyl(m,0,0,z,r,.21,n=80)
for a in [0,pi/2]:
    with frame(a=a):
        box(G,0,0,55.16,.48,4.6,.15)
        for i in both:box(G,0,2.2*i,55.16,1.03,.33,.15)
for j in range(40):
    with frame(a=j*tau/40):
        for r1,r2,width in [(4,7.6,.24),(8.4,10.5,.33)]:
            for sign in both:
                def p(r,dx):return pt(dx,r,44.09+11.46*sqrt(1-(r/15.5)**2))
                face(I,p(r1,0),p((r1+r2)/2,sign*width),p(r2,0))
cyl(F,0,0,56,.68,.47,.36)
cyl(G,0,0,56.45,.34,.38,.23)
cross(0,0,56.8,2.97,G,.26)
part('02 | Pendentives and great arches')
# The four curved spherical triangles transform the square bay into a circle.
r=15.5
for j in range(4):
    with frame(a=j*pi/2):
        for k in range(36):
            def pend(idx,f,dh):
                a=pi/2*idx/36
                radius=r*(1+f*(1/max(cos(a),sin(a))-1))
                return pt(radius*cos(a),radius*sin(a),24.5+sqrt(max(0,2*r*r-radius*radius))+dh)
            for i in range(12):
                for m,dz in [(A,0),(D,.49)]:
                    pts=[pend(k,i/12,dz),pend(k,(i+1)/12,dz),pend(k+1,(i+1)/12,dz),pend(k+1,i/12,dz)]
                    if k==0:pts.pop(1)
                    if k==35:pts.pop()
                    face(m,*(pts if dz else pts[::-1]),smooth=True)
        for dist,t,dep,m in [(15.38,.13,1.44,G),(15.51,.35,1.49,I),(15.86,.14,1.5,G),(16,.95,1.53,A)]:
            arc(m,0,15.55,24.5,dist,t,dep,n=48)
        arc(D,0,15.55,24.5,16.94,.135,1.61,n=48)
        for i in range(31):
            a=pi*(i+.5)/31
            rod(G,(16.46*cos(a),14.72,24.5+16.46*sin(a)),(16.46*cos(a),14.84,24.5+16.46*sin(a)),.157,n=8)
        # Crown the four main masonry piers
        box(B,17.55,17.55,23.6,4.25,4.25,9.8)
        box(L,17.55,17.55,33.4,3.96,3.96,3.7)
        cornice(17.55,17.55,36.7,4.12,4.12)
        box(D,17.55,17.55,37.29,4.88,4.88,.23)
        for sign in both:
            box(B,17.6,17.55+sign*1.76,33.4,3.97,.28,3.5)
part('03 | Half domes and conches')
for sg in both:
    with frame(0,sg*15.5,0,0 if sg==1 else pi):
        first=len(batches[section])
        shell(15.48,24.5,15.5,pi,20)
        ring(W,0,0,24.03,16,.74,.49,80,pi)
        open_conches(first)
        for a in [-.91,.91,0]:
            main=a==0
            rr=6.9 if main else 6.64
            with frame(a=a):
                conch_frame(main)
                with frame(0,14,0):
                    if main and sg<0:
                        # Western barrel over the imperial entrance
                        arc(A,0,2.31,24.5,rr,.38,5.1,n=32)
                        arc(D,0,2.31,24.5,rr+.38,.23,5.1,n=32)
                        for y in [0,2.4,4.7]:arc(I,0,y,24.5,rr-.13,.14,.19,n=32)
                        arc(L,0,4.58,24.5,rr,.57,.77,n=32)
                        for j in range(-3,4):
                            top=24.5+sqrt(rr**2-(abs(j)*1.965+.98)**2)
                            if j==0:top=31.3
                            if abs(j)<3:opening(B,j*1.965,4.58,24.63,1.19,top-25,1.965,top,.77,W,True,24)
                            else:box(B,j*1.965,4.58,24,1.965,.77,top-24)
                            for k in range(8):
                                u=j*1.965-.9825+k*1.965/8;v=u+1.965/8
                                wall(B,[(u,top),(v,top),(v,24.5+sqrt(max(0,rr**2-v*v))),(u,24.5+sqrt(max(0,rr**2-u*u)))],4.58,.77)
                        continue
                    shell(rr,24.6,6.45,pi,10,3)
                    roundwall(rr,19.8,4.8,7,1.53,3.82,pi,.95,L)
                    if main:
                        for z,h in [(0,10.2),(10.2,9.6)]:
                            roundwall(rr,z,h,7,1.75,h-2.45,pi,1.04,L)
                            ring(W,0,0,z+h-.42,rr+.8,1.6,.45,48,pi)
                    else:
                        # Curving double-storey exedra arcade
                        for z,h,nc,m,rad in [(0,10.9,3,P,.69),(11.5,8.3,5,T,.41)]:
                            pitch=2*rr*sin(pi/(2*nc))
                            for j in range(nc):
                                th=pi*(j+.5)/nc
                                with frame(a=th-pi/2):
                                    opening(A,0,rr*cos(pi/(2*nc)),z,pitch-.46,h-.62,pitch+.34,z+h,1.14,I,free=True)
                            for j in range(nc+1):
                                col(rr*cos(pi*j/nc),rr*sin(pi*j/nc),z,h-.62-(pitch-.46)/2,rad,m,True)
                            ring(W,0,0,z+h,rr+.68,1.66,.53,nc*12,pi)
                            ring(G,0,0,z+h+.18,rr+.7,1.72,.09,nc*12,pi)
            # The exedrae intersect the great half-dome at their chord.


def panel(x,y,z,w,h,m):
    box(I,x,y,z,w,.115,h)
    box('Onyx',x,y-.06,z+.095,w-.2,.055,h-.19)
    box(W,x,y-.09,z+.156,w-.32,.055,h-.312)
    box(m,x,y-.12,z+.233,w-.48,.05,h-.466)
def pier(x,y,dx,dy,h=24.5):
    box(W,x,y,0,dx,dy,h)
    for j in range(4):
        with frame(x,y,0,j*pi/2):
            w,d=(dx,dy) if j%2==0 else (dy,dx)
            for z,ht,mm,n in [(.44,1.38,P,2),(1.97,5.62,T,2),(7.78,2.76,'Onyx',1),(11.72,2.27,P,2),(14.24,4.85,T,2),(19.37,4.22,'Onyx',1)]:
                if z+ht>h:continue
                for i in range(n):panel((i+.5-n/2)*(w-.35)/n,-d/2,z,(w-.35)/n-.06,ht,mm)
            if h>22:rosette(0,-d/2-.33,21.42,min(w*.33,1.48))
    for z in [0,1.82,7.63,10.75,11.38,14.07,19.12,23.87]:
        if z<h-.1:
            box(W,x,y,z,dx+.34,dy+.34,.23)
            box(G,x,y,z+.23,dx+.36,dy+.36,.062)
def arcade(y,z,width,h,count,rad,m):
    w=width/count
    spring=h-w/2-.31
    for j in range(count):
        x=(j+.5-count/2)*w
        opening(A,x,y,z,w-.24,spring+(w-.24)*.5,w,z+h,1.24,I,free=True)
        arc(G,x,y,z+spring,w/2+.04,.077,1.49,n=24)
        for i in range(11):
            a=pi*(i+.5)/11
            rod(I,(x+(w/2+.26)*cos(a),y-.72,z+spring+(w/2+.26)*sin(a)),(x+(w/2+.26)*cos(a),y-.6,z+spring+(w/2+.26)*sin(a)),.078,n=6)
    for j in range(1,count):
        x=(j-count/2)*w
        col(x,y,z,spring,rad,m,True)
        rosette(x,y-.77,z+h-.98,.58 if rad>.5 else .4)
def fascia(x,y,z,width,depth):
    box(W,x,y,z,width,depth,.65)
    box(I,x,y,z+.16,width+.05,depth+.13,.32)
    for a in [0,.54]:box(G,x,y,z+a,width+.08,depth+.18,.105)
    for j in range(round(width)):
        rod(G,(x+j-(round(width)-1)/2,y-depth/2-.105,z+.32),(x+j-(round(width)-1)/2,y-depth/2,z+.32),.128,n=8)
part('04 | Piers, colonnades and galleries')
for sg in both:
    with frame(a=sg*pi/2):
        for side in both:
            pier(side*17.62,17.65,4.87,4.8)
            pier(side*27.84,6.55,4.37,2.72)
            pier(side*20.17,13.27,3.16,4.28)
        arcade(15.67,0,30.6,10.84,5,.84,T)
        arcade(15.67,11.49,30.6,8.86,7,.466,T)
        for z in [10.84,20.32,23.85]:fascia(0,15.66,z,31,2.04)
        box(A,0,15.72,20.96,31,1.5,2.92)
        for j in range(-6,7):
            rosette(j*2.32,14.78,22.38,.88)
        box(W,0,15.12,11.49,31,.21,.97)
        for j in range(-9,10):panel(j*1.6,15,11.54,1.54,.83,T)
        box(F,0,15.11,12.42,31,.35,.12)
        # Gallery walk, timber-free undercroft and transverse arches
        for z in [10.82,21.23]:
            box(W,0,24.37,z,31.5,16.94,.64)
            box(A,0,24.37,z-.085,31.5,16.94,.09)
            for i in range(-2,3):
                with frame(i*6.21,24.12,z,pi/2):
                    arc(A,0,0,-8.09,7.8,.36,.59,n=20)
                    arc(I,0,0,-8.16,7.72,.13,.64,n=20)
                    col(7.8,0,-10.48,2.49,.48,T)
            for end in both:
                box(W,end*25.22,26,z,19.2,13.5,.64)
                box(W,end*33.6,15,z,2.58,22,.64)
        # The great side arches and the north and south tympana
        arc(B,0,17.31,24.5,15.5,1.09,4.55,n=48)
        arc(D,0,17.31,24.5,16.58,.24,5.23,n=48)
        for y in [15.24,19.62]:
            arc(W,0,y,24.5,15.53,.29,.39,n=48)
            arc(W,0,y,24.5,16.36,.16,.39,n=48)
        for j in range(-5,6):
            w=31/11;x=j*w
            def ceiling(u):return 24.5+sqrt(max(0,15.5**2-u*u))
            top=ceiling(abs(x)+w/2)
            if abs(j)<5:
                opening(L,x,18.21,24.91,1.92,5.38,w,30.8,1.18,W,True,24.46)
                if abs(j)<4:opening(B,x,18.21,31.14,1.83,top-31.55,w,top,1.18,W,True,30.8)
                else:box(B,x,18.21,30.8,w,1.18,top-30.8)
                box(W,x,18.21,30.63,w,1.53,.21)
            for k in range(10):
                u=x-w*.5+w*k/10;v=u+w/10
                wall(B,[(u,top),(v,top),(v,ceiling(v)),(u,ceiling(u))],18.21,1.18)
        box(B,0,18.21,21.5,31,1.28,3)
        box(W,0,18.21,24.32,31,1.67,.23)
        for side in both:
            # Early lateral buttresses, stepped back toward the nave
            for d,z,h in [(14.32,21.33,4.24),(9.2,25.57,3.64),(5.52,29.21,3.1)]:
                y=19+d/2
                box(B,side*17.73,y,z,4.18,d,h)
                box(L,side*17.73,y+d/2,z+.44,3.12,.155,h-.95)
                cornice(side*17.73,y,z+h-.62,4.36,d+.24)
                box(D,side*17.73,y,z+h-.02,4.95,d+.81,.18)
part('05 | Outer aisles')
def facade(width,y,n,height=21.88):
    w=width/n
    for j in range(n):
        x=(j+.5-n/2)*w
        for z,h in [(0,10.84),(10.84,height-10.84)]:
            opening(L,x,y,z+1.97,min(w*.64,3.4),h-3.73,w,z+h,1.18,B,True,z)
            box(W,x,y,z+1.71,w,1.42,.19)
            for sgn in both:
                box(B,x+(w-.64)/2,y+sgn*.59,z,.68,.29,h)
                box(W,x+(w-.64)/2,y+sgn*.59,z+h-1.26,.92,.46,.25)
            for off in [.5,h-1.17,h-.76]:
                box(B,x,y,z+off,w,1.31,.19)
        box(W,x,y,.05,w,1.56,.53)
    for z in [10.48,height-.51]:cornice(0,y,z,width,1.64)
def lean(x,y,z,w,d,rise,m=D,seams=True):
    def p(i,j):return pt(x+i*w*.5,y+j*d*.5,z+(.5-j*.5)*rise)
    slab(m,[p(-1,-1),p(1,-1),p(1,1),p(-1,1)],Z*.23)
    if seams:
        for j in range(ceil(w/.81)):
            xx=x-w*.5+j*.81
            rod('Seam',(xx,y-d/2,z+.235+rise),(xx,y+d/2,z+.235),.041,n=5)
    for i in both:
        with frame(x+i*w/2,y,z,pi/2):
            wall(B,[(-d*.5,0),(d*.5,0),(-d*.5,rise)],0,.22)
for side in both:
    with frame(a=side*pi/2):
        facade(69.6,33.28,15)
        lean(0,27.13,21.98,70.27,14.4,1.62)
        box(B,0,20.31,21.64,69.5,.69,2.04)
        # Flat gutters link the side slopes to the curved conches.
        box(D,0,17.94,21.92,32,5.1,.24)
        for i in both:
            box(D,i*25.52,18.85,21.92,18.94,3.54,.24)
        for k in [-17.7,17.7,-31,31]:
            box(B,k,33.81,.25,3.7,2.15,21.91)
            for z in [.4,10.4,21.78]:cornice(k,33.92,z,3.85,2.34)
            box(D,k,33.91,22.34,4.51,2.88,.23)
            box(L,k,34.91,1.45,2.6,.16,8.33)
            box(L,k,34.91,11.6,2.6,.16,9.45)
    with frame(side*20.43,0):
        facade(26.84,34.36,6)
        box(D,0,33.84,21.98,26.84,3.16,.27)
# Close the gaps between the lobes and support their eaves.
for sign in both:
    with frame(0,sign*15.5,0,0 if sign==1 else pi):
        for i in both:
            with frame(a=i*.455):
                box(B,0,16.01,20.18,1.64,2.6,4.32)
                box(W,0,14.87,0,1.56,2.7,20.26)
            with frame(a=i*1.42):
                box(B,0,15.93,20,3.48,2.61,4.5)
        # Tracer for the union of three circular projections against the outer rectangle
        for j in range(128):
            def border(a):
                dx,dy=cos(a),sin(a)
                def intersection(th,r):
                    dot=14*cos(a-th)
                    return dot+sqrt(max(0,r*r+dot*dot-196))
                rad=max(15.4,*[intersection(pi/2+t,6.75) for t in (-.91,0,.91)])
                outer=min(20.56/max(abs(dx),.001),19.52/max(dy,.001))
                if sign<0:outer=min(20.56/max(abs(dx),.001),19.52/max(dy,.001))
                if sign<0 and abs(a-pi/2)<.4:rad=14
                if sign>0 and abs(a-pi/2)<.36:outer=rad
                return pt(dx*rad,dy*rad,21.99),pt(dx*max(rad,outer),dy*max(rad,outer),21.99)
            a,b=border(pi*j/128);c,d=border(pi*(j+1)/128)
            face(D,a,b,d,c)


part('06 | Narthex and imperial doors')
def doors(y,w,n,h,dep):
    pitch=w/n
    for j in range(n):
        x=(j+.5-n/2)*pitch
        center=j==n//2
        width=3.98 if center else 2.52
        height=6.36 if center else 4.53
        opening(W,x,y,0,width,height+width/2,pitch,h,dep,P)
        # Mosaic lunettes
        arc(A,x,y,height,.001,width/2,dep*.65,n=22)
        for k in both:
            with frame(x,y,0,pi if k==-1 else 0):
                box(F,0,dep*.49,height-.19,width+.43,.37,.33)
                cross(0,dep*.36,height+.21,width*.335,I,.11)
                box(W,0,dep*.55,height+.009,width+.8,.39,.18)
                for i in both:
                    box(T,i*(width/2+.27),dep*.49,0,.18,.4,height)
        for i in both:
            if center:
                withframe=frame(x+i*width/2,y,0,i*pi/2)
            else:withframe=frame(x+i*width/4,y,0)
            with withframe:
                u=0 if not center else i*width/4
                box('Cedar',u,0,0,width/2,.21,height-.2)
                for k in both:
                    for q in range(3):
                        z=.22+q*(height-.59)/3
                        box(F,u,k*.112,z,width/2-.14,.063,(height-.59)/3-.12)
                        box('Cedar',u,k*.15,z+.092,width/2-.32,.052,(height-.59)/3-.31)
                        cross(u,k*.19,z+.3,(height-.59)/3-.73,G,.044)
doors(-34,50,9,10.77,1.15)
for i in both:
    box(W,i*29.44,-34,0,8.89,1.15,10.77)
    with frame(i*20.45,-34,0,pi):
        for j in range(-3,4):
            opening(L,j*3.84,0,12.46,2.24,7.43,3.84,22,1.18,B,True,10.77)
for j in range(-1,2):
    opening(L,j*4.67,-34.05,12.51,3.55,10,4.67,24.5,1.19,B,True,10.77)
for z in [10.76,21.64]:
    if z<20:box(W,0,-37.11,z,54.12,6.7,.58)
    else:
        for i in both:box(D,i*17.03,-37.18,z,20.1,6.84,.41)
    cornice(0,-40.24,z,53.91,1.11)
with frame(0,-40.18,0,pi):
    doors(0,55,9,10.89,1.1)
    for k in range(-6,7):
        opening(L,k*4.48,0,12.78,2.73,7.49,4.48,21.78,1.27,B,True,10.87)
        box(B,k*4.48+2.18,.66,10.8,.4,.34,10.9)
    lean(0,.2,22.16,54.12,8.04,1.15)
    box(B,0,-3.65,21.93,54.04,.32,1.42)
    for i in both:
        box(W,i*30.30,0,0,5.9,1.29,10.93)
        # Return the end wall into the back of the tower. It used to
        # extend across the slits and through both horizontal stringcourses.
        box(L,i*33.04,-5.55,0,1.15,2.89,21.98)
        box(D,i*30.49,-5.17,21.94,6.58,2.27,.28)
        for z in [.4,10.74,21.52]:
            cornice(i*33.01,-5.3,z,1.25,2.26)
        with frame(i*30.17,-.51):
            box(B,0,0,0,6.46,7.31,24.66)
            for z in [.4,10.74,21.67,24.24]:cornice(0,0,z,6.59,7.39)
            for j in range(4):
                with frame(a=j*pi/2):
                    y=3.66 if j%2==0 else 3.24
                    for z in [1.23,11.73]:
                        box(L,0,y,z,5.52,.12,9.31)
                        for sg in both:slit(sg*1.28,y,z+1.94)
            box(D,0,0,24.85,7.08,7.94,.24)
    # Western porch
    for i in range(-6,7):
        opening(L,i*4.19,5.13,0,3.47,7.65,4.19,8.97,.95,B,free=True)
        if i<6:col((i+.5)*4.19,5.13,0,5.92,.48,T,True)
    cornice(0,5.13,8.69,55.36,1.18)
    lean(0,3.12,9.31,55.72,5.9,1.17,'Tile',False)
    for i in both:box(L,i*27.31,2.86,0,.99,5.69,9.32)
part('07 | Atrium and phiale')
def portico(w,n):
    pitch=w/n
    for j in range(n):
        x=(j+.5-n/2)*pitch
        opening(L,x,0,0,pitch-.22,6.23,pitch,7.33,.89,B,free=True)
        col(x-pitch/2,0,0,6.23-(pitch-.22)/2,.393,W)
        rosette(x-pitch/2,-.56,6.24,.39)
    col(w/2,0,0,6.23-(pitch-.22)/2,.393,W)
    cornice(0,0,7.04,w+.6,1.12)
    box(L,0,5.14,0,w+.45,.87,8.28)
    for i in range(n):
        x=(i+.5-n/2)*pitch
        box(B,x-pitch/2,5.57,0,.68,.39,7.95)
        arc(B,x,5.59,4.89,pitch*.397,.19,.19)
        for side in both:box(B,x+side*(pitch*.397+.095),5.59,0,.19,.19,4.89)
        rosette(x,5.63,5.48,.48,1)
    for at in [.16,1.06,4.77,7.3]:box(W,0,5.61,at,w,.42,.185)
    cornice(0,5.14,7.91,w+.32,.88)
for side in both:
    with frame(24.75*side,-63.98,0,-side*pi/2):portico(37.4,9)
with frame(0,-82.68,0,pi):
    for i in both:
        with frame(i*16.21,0):portico(27.18,7)
    opening(L,0,0,0,4.7,8.1,5.72,9.32,1.52,B)
    opening(L,0,5.19,0,4.7,8.1,5.72,9.32,1.52,B)
    cornice(0,2.56,9.04,5.8,6.57)
    box(D,0,2.57,9.63,6.41,7.22,.22)
    cross(0,2.57,9.85,2.04,G,.17)
atrium_roofs()
box('Paving',0,-63.84,-.34,60,48,.34)
for w,d in [(48,36),(44,32),(42,30)]:
    for i in both:
        box(P,0,-64+d/2*i,.002,w,.34,.015)
        box(P,w/2*i,-64,.002,.34,d,.015)
for i in [-1,1]:
    for j in [-1,1]:
        cyl(T,i*16,-64+j*10,.007,3,.02,n=56)
        cyl(W,i*16,-64+j*10,.027,2.66,.02,n=56)
        cyl(P,i*16,-64+j*10,.047,2.17,.02,n=56)
with frame(0,-64):
    for r,z,h,m in [(6,0,.14,W),(5.55,.14,.15,T),(5.12,.29,.15,W),(4.52,.44,.25,P),(4.21,.69,.11,'Pool'),(1.03,.8,.35,W),(.54,1.15,1.58,T),(1.53,2.73,.19,W)]:
        cyl(m,0,0,z,r,h,n=64)
    for r,z,h,m in [(4.33,.66,.47,W),(4.47,1.09,.16,P),(4.48,1.25,.07,G),(4.61,1.32,.12,W),(1.53,2.91,.23,W)]:
        ring(m,0,0,z,r,.34,h)
    cyl(W,0,0,2.08,.48,.7,1.52)
    cyl('Pool',0,0,2.98,1.24,.108)
    cyl(G,0,0,3.02,.24,.48,.1)
    for j in range(12):
        with frame(a=tau*j/12):
            for k in range(12):
                def jet(u):return (0,1.38+1.43*u,3.1+.69*u-3*u*u)
                rod('Spray',jet(k/12),jet((k+1)/12),.031,n=5)
            rosette(0,4.34,.921,.218,1)


part('08 | Proconnesian pavement')
box(I,0,-3.3,-.29,68.12,75.92,.26)
for x in range(-8,9):
    for j in range(-15,13):
        box(W,x*4,j*2.74,-.039,3.988,2.729,.039)
for i in both:
    for dx,m,w in [(13.86,T,.35),(13.47,P,.12),(13.25,I,.052)]:
        box(m,i*dx,0,0,w,63,.015)
    for y in [8.2,20.5]:
        box(T,0,i*y,0,27.6,.46,.015)
        box(P,0,i*y+.33,0,27.6,.078,.015)
with frame(-8,6):
    for r,ma in [(2.2,T),(2.06,'Onyx'),(1.92,P)]:cyl(ma,0,0,.02-r*.007,r,.02,n=64)
    for j in range(12):
        with frame(a=tau*j/12):
            for r,ma in [(.764,T),(.672,W),(.587,'Onyx' if j%2==1 else P)]:cyl(ma,0,2.86,.054-r*.04,r,.02,n=24)
part('09 | Sanctuary and lighting')
for r,z in [(6.86,0),(6.58,.18),(6.26,.36)]:
    box(W,0,23.92,z,2*r,18+r,.18)
    cyl(W,0,32,z,r,.18,n=48)
for i in range(6):
    ring(W,0,29.4,.54+i*.33,4.4+i*.39,.43,.35,48,pi)
    ring(P,0,29.4,.54+i*.33,4.41+i*.39,.45,.074,48,pi)
for i in both:
    for j in range(4):
        col(i*(1.44+j*1.49),14,.54,4.08,.17,W)
        if j<3:panel(i*(2.185+j*1.49),14,.54,1.48,1.33,T)
    for j in range(2):col(i*5.91,15.56+j*1.56,.54,4.08,.17,W)
    box(W,i*5.91,15.56,4.62,.35,3.45,.35)
    for j in both:col(i*2.07,23+j*2.07,.54,6,.28,P)
fascia(0,14,4.62,12.43,.54)
cross(0,14,5.25,1.86)
canopy()
box(P,0,23,.54,2.34,1.54,1.09)
box(W,0,23,1.63,2.56,1.75,.16)
cross(0,23,1.79,1.45)
def lamp(x,y,z,r,high,n):
    with frame(x,y,z):
        ring(F,0,0,0,r,.1,.14,n*2)
        ring(G,0,0,.08,r+.01,.13,.05,n*2)
        for j in range(n):
            with frame(a=tau*j/n):
                cyl(G,0,r,.12,.077,.156,.136,8)
                cyl('Flame',0,r,.26,.068,.154,.012,7)
                if j%(n//4)==0:
                    rod(F,(0,r,0),(0,r*.25,r*1.03),.022,n=5)
                    rod(F,(0,r*.25,r*1.03),(0,r*.25,(min(55.34,44.22+11.46*sqrt(max(0,1-(x*x+y*y)/240.25))) if abs(y)<15.5 else high)-z),.017,n=5)
                    rod(G,(0,0,.04),(0,r,.04),.027,n=6)
        cross(0,0,-.75,.82,G,.1)
for sg in both:
    for j in range(-2,3):lamp(10.48*sg,j*7.52,6.77,1.35,39.75,16)
    for j in [-1,1]:lamp(5.82*sg,14.2*j,7.55,1.86,38,20)
lamp(0,0,9.8,4.1,55.58,40)
part('10 | Precinct')
box('Paving',0,-23,-.66,85.3,146,.312)
box('Paving',0,-100,-.66,22,12,.31)
box(W,0,-3.5,-.375,69.54,78,.195)
box(W,0,-4,-.192,68.63,77.7,.14)
box(W,0,-64,-.365,61.24,49.7,.175)
exec((R/'Source/garden.py').read_text(encoding='utf-8-sig'))

exec((R/'Source/details.py').read_text(encoding='utf-8-sig'))
exec((R/'Source/finish.py').read_text(encoding='utf-8-sig'))

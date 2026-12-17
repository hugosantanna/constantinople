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

def panel(x,y,z,w,h,m):
    box(I,x,y,z,w,.115,h)
    box('Onyx',x,y-.06,z+.095,w-.2,.055,h-.19)
    box(W,x,y-.09,z+.156,w-.32,.055,h-.312)
    box(m,x,y-.12,z+.233,w-.48,.05,h-.466)


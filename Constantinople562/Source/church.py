"""City-only church enrichments. The relief and mosaic designs are original studies."""
# Bring the original Cycles light-diffusing panes back into the presentation.
with bpy.data.libraries.load(str(root.parent/'HagiaSophia/Hagia Sophia.blend'),link=False) as (src,dst):
    dst.objects=['15 | Glazing']
glass=dst.objects[0]
groups['ST'].objects.link(glass)
glass.parent=bpy.data.objects['Apse bearing 123.5 degrees']
glass.visible_diffuse=False
glass.visible_shadow=False
def basket(r):
    # Marble leaf lobes and cut-through shadows, with a boss on each principal face.
    for j in range(20):
        with frame(a=j*pi/10):
            def leaf(x,y,z):return pt(x*r,-y*r,z*r)
            for side in both:
                for k in range(5):
                    v=.137*k
                    a=leaf(.005,1.121+v*.43,-1.252+v)
                    b=leaf(.154*side,1.245+v*.43,-1.031+v)
                    c=leaf(.014,1.182+v*.43,-1.102+v)
                    d=leaf(.068*side,1.284+v*.43,-1.122+v)
                    face(W,a,b,d);face(W,b,c,d);face(W,c,a,d)
            rod(W,(0,-1.097*r,-1.276*r),(0,-1.475*r,-.47*r),.023*r,.045*r,6)
            rod(E,(0,-1.21*r,-1.07*r),(0,-1.232*r,-1.07*r),.043*r,n=7)
    for j in range(4):
        with frame(a=j*pi/2):
            for k in both:
                # corner scroll
                def spiral(t):
                    q=.2-.153*t
                    return (k*(.859+q*cos(t*3*pi))*r,-(1.24+t*.073)*r,(-.392+q*sin(t*3*pi))*r)
                line(W,[spiral(i/18) for i in range(19)],.042*r,6,2)
                rod(W,(.851*k*r,-1.26*r,-.39*r),(.851*k*r,-1.317*r,-.39*r),.061*r,n=12)
            for radius,y,material in [(.379,1.49,W),(.314,1.519,'Porphyry'),(.29,1.543,W),(.236,1.568,T)]:
                rod(material,(0,-1.18*r,-.827*r),(0,-y*r,-.827*r),radius*r,n=28)
            # A floral quatrefoil avoids inventing a legible imperial inscription.
            for a in range(8):
                angle=a*pi/4
                def petal(t,rad):return pt(r*rad*cos(angle+t),-1.582*r,r*(-.827+rad*sin(angle+t)))
                face(W,petal(0,.034),petal(-.316,.133),petal(0,.216),petal(.316,.133))
            rod(G,(0,-1.57*r,-.827*r),(0,-1.615*r,-.827*r),.061*r,n=10)
    for i in range(32):
        with frame(a=i*pi/16):
            rod(W,(0,-.96*r,-1.389*r),(0,-1.005*r,-1.389*r),.047*r,n=8)
def vault():
    # Four intersecting webs parametrized on the shorter transverse coordinate
    ax,ay=3.06,2.58
    def p(a,b,drop=0):
        return pt(ax*a,ay*b,8.384+2.239*sqrt(max(0,1-min(a*a,b*b)))-drop)
    for flip in [True,False]:
        for sign in both:
            def q(t,k,drop=0):
                u=sin(t*pi/2)
                v=sign*(abs(u)+(1-abs(u))*k)
                return p(v,u,drop) if flip else p(u,v,drop)
            for j in range(36):
                a,b=(j-18)/18,(j-17)/18
                for r1,r2,ma in [(0,.931,A),(.931,.965,P),(.965,1,I)]:
                    face(ma,q(a,r1),q(a,r2),q(b,r2),q(b,r1))
            for v in [-1,1]:
                for i in range(18):
                    a=v*i/18;b=v*(i+1)/18
                    for lo,hi,ma in [(0,.033,G),(.033,.065,I),(.065,.095,P),(.095,.112,G)]:
                        def offset(u,v):
                            t=sin(u*pi/2)
                            w=sign*(abs(t)+v*(1-abs(t)*.56))
                            return p(w,t,.026) if flip else p(t,w,.026)
                        face(ma,offset(a,lo),offset(b,lo),offset(b,hi),offset(a,hi))
            # Jewelled eight-point rosettes in the gold field
            for j in range(16):
                a=j*pi/8
                def petal(t,r):
                    x=r*cos(a+t);y=sign*(.623+r*sin(a+t))
                    return p(y,x,.056) if flip else p(x,y,.056)
                face(I if j%2==0 else P,petal(0,.017),petal(-.195,.122),petal(0,.24 if j%2==0 else .168),petal(.195,.122))
            for j in range(-6,7):
                u=j*.102
                for sign2 in both:
                    def gem(a,b):return p(b,a,.035) if flip else p(a,b,.035)
                    v=sign*.895
                    face(T,gem(u-.032,v),gem(u,v+.029*sign2),gem(u+.032,v))
    for radius,color,z0 in [(.919,I,10.441),(.834,G,10.425),(.78,P,10.416),(.686,I,10.403)]:
        cyl(color,0,0,z0,radius,.222,n=48)
    for k in range(4):
        with frame(a=k*pi/2):
            face(G,pt(-.072,0,10.397),pt(-.143,.554,10.397),pt(.143,.554,10.397),pt(.072,0,10.397))
    for i in range(40):
        with frame(a=i*pi/20):cyl(W,0,.733,10.394,.026,.04,n=6)
with frame(a=az-pi/2):
    part('HS01 Nave | carved baskets and volutes')
    for sign in both:
        with frame(a=sign*pi/2):
            for count,r,z in [(5,.84,10.84-30.6/10-.31),(7,.466,11.49+8.86-30.6/14-.31)]:
                for j in range(1,count):
                    with frame((j-count/2)*30.6/count,15.67,z):basket(r)
    part('HS02 Inner narthex | nine groin vaults')
    with frame(0,-37.09):
        for j in range(-4,5):
            with frame(j*6.1):vault()
        for i in range(10):
            with frame((i-4.5)*6.1,0,0,pi/2):
                arc(I,0,0,8.259,2.354,.115,.225,n=28)
                arc(G,0,0,8.259,2.469,.10,.282,n=28)
                for sign in both:
                    box(T,2.461*sign,0,0,.244,.436,8.272)
                    box(W,2.461*sign,0,7.985,.37,.591,.274)
        for i in both:
            for j in range(-4,5):
                with frame(j*(5.555 if i>0 else 6.111),i*2.461,0,0 if i>0 else pi):
                    for edge in both:
                        if j==0:continue
                        for z,h,mm in [(.42,1.146,P),(1.727,3.717,T),(5.621,1.96,'Onyx')]:
                            panel(edge*(2.214 if i>0 else 2.351),0,z,1.08,h,mm)
                    for z,h,mm in [(8.41,.186,W),(8.596,.261,T),(8.857,.084,G)]:
                        box(mm,0,0,z,5.555 if i>0 else 6.111,.225,h)
        for i in both:
            with frame(26.46*i,0,0,-i*pi/2):
                box(W,0,0,0,5.24,.36,10.76)
                panel(0,-.21,.34,4.28,7.79,T)
                panel(0,-.39,1,3.44,6.49,'Onyx')
                rosette(0,-.72,4.34,1.45)
    # Openwork rings, hinge bosses and metal rails on the two main doors
    part('HS03 Imperial threshold | bronze fittings')
    for y in [-34,-40.18]:
        for x in both:
            with frame(x*1.99*(1 if y>-38 else -1),y,0,x*pi/2+(0 if y>-38 else pi)):
                for face_side in both:
                    for edge in both:
                        box(F,x*.995+edge*.894,face_side*.16,0,.115,.116,6.194)
                        for j in range(22):
                            rod(H,(x*.995+edge*.894,face_side*.215,.155+.277*j),(x*.995+edge*.894,face_side*.256,.155+.277*j),.041,n=10)
                    for z in [.154,2.102,4.052,5.978]:
                        box(F,x*.995,face_side*.194,z,1.74,.068,.101)
                    u=x*1.611
                    rod(H,(u,face_side*.19,1.606),(u,face_side*.263,1.606),.149,n=20)
                    for k in range(20):
                        def handle(j):return (u+.103*cos(j*pi/10),face_side*.304,1.515+.122*sin(j*pi/10))
                        rod(E,handle(k),handle(k+1),.023,n=7)

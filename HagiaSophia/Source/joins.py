"""Junctions in the original church frame. All distances are metres."""
def open_conches(start):
    # Cut the backing, lead shell, ribs, bands and rosettes to the SAME three
    # openings. Intersection lines are buried in the deep, stepped archivolts.
    planes=[]
    for theta,cut in [(-.91,6.34),(0,6.56),(.91,6.34)]:
        planes.append((X*cos(theta)+Y*sin(theta),Y*cos(theta)-X*sin(theta),cut))
    buf=batches[section]
    new=buf[start:]
    del buf[start:]
    for mat,vertices,tex,smooth in new:
        verts=list(vertices)
        for axis,normal,cut in planes:
            if not verts:break
            def dist(v):
                q=v-origin
                if q.dot(normal)<9:return 100.
                return hypot(q.dot(axis),max(0,q.z-24.5))-cut
            d=[dist(v) for v in verts]
            if min(d)>=0:continue
            if max(d)<0:verts=[];break
            keep=[]
            for i,v in enumerate(verts):
                if (d[i]<0)!=(d[i-1]<0):
                    p=verts[i-1].lerp(v,d[i-1]/(d[i-1]-d[i]))
                    keep.append(p)
                if d[i]>=0:keep.append(v)
            verts=keep
        if len(verts)>=3:face(mat,*verts,smooth=smooth)

def conch_frame(main):
    r=6.12 if main else 5.92
    for m,off,w,y,depth in [
        (A,0,.77,14.08,1.45),(I,-.02,.103,13.36,.16),
        (G,.083,.056,13.35,.182),(W,.139,.285,13.355,.17),
        (G,.424,.052,13.35,.182),(I,.476,.133,13.36,.16),
        (G,.609,.044,13.354,.17)]:
        arc(m,0,y,24.5,r+off,w,depth,n=64)
    for i in range(33):
        t=(i+.5)*pi/33
        x,z=(r+.28)*cos(t),24.5+(r+.28)*sin(t)
        rod(P,(x,13.246,z),(x,13.284,z),.091,n=8)
        rod(G,(x,13.239,z),(x,13.251,z),.055,n=8)
    for side in both:
        box(W,side*(r+.36),14.03,23.88,.82,1.64,.636)
        box(G,side*(r+.36),14.03,24.391,.866,1.68,.065)

def canopy():
    # Align all roof edges to the four columns. The extrados is supported by
    # spandrels carrying a continuous square cornice, up to the hip below.
    with frame(0,23):
        for side in range(4):
            with frame(a=side*pi/2):
                y=2.07
                box(F,0,y,6.54,4.45,.31,.145)
                box(G,0,y,6.555,4.51,.363,.064)
                arc(G,0,y,6.68,1.863,.194,.284,n=40)
                arc(I,0,y,6.68,1.903,.081,.29,n=40)
                arc(G,0,y,6.68,2.054,0,.235,top=8.792,n=40)
                for sg in both:
                    box(G,sg*2.124,y,6.68,.147,.237,2.109)
                    box(G,sg*2.07,y,6.54,.385,.385,.36)
                    box(F,sg*2.07,y,6.85,.4,.4,.047)
                for k in range(17):
                    a=(k+.5)*pi/17
                    x=1.9435*cos(a);z=6.68+1.9435*sin(a)
                    rod(G,(x,2.21,z),(x,2.224,z),.031,n=8)
                for m,z,w,t,h in [(F,8.76,4.5,.37,.065),(G,8.824,4.62,.51,.087),(I,8.91,4.65,.52,.112),(G,9.02,4.76,.63,.075)]:
                    box(m,0,y,z,w,t,h)
                for j in range(-9,10):
                    rod(G,(j*.231,2.322,8.966),(j*.231,2.349,8.966),.033,n=8)
                def roof(x,q):
                    w=2.416+( .144-2.416)*q
                    return (w*x,w,9.09+1.595*q)
                face(G,pt(*roof(1,0)),pt(*roof(-1,0)),pt(*roof(-1,1)),pt(*roof(1,1)))
                rod(G,roof(1,0),roof(1,1),.047,.033,12)
                for i in range(-3,4):
                    rod(G,roof(i/4,0),roof(i/4,.932),.017,.009,8)
        box(G,0,0,9.064,4.832,4.832,.044)
        box(A,0,0,9.049,3.82,3.82,.03)
        for r,t,m in [(1.75,.068,G),(1.682,.103,I),(1.579,.045,G)]:
            ring(m,0,0,9.017,r,t,.04)
        box(G,0,0,10.669,.366,.366,.08)
        cyl(G,0,0,10.745,.176,.109,.097,24)
        cross(0,0,10.848,1.5,G,.096)

def slit(x,y,z):
    # A shadowed arched recess with full reveals, brick jambs and stone sill.
    spring=z+2.97
    box(I,x,y+.079,z,.546,.067,2.98)
    arc(I,x,y+.079,spring,.0001,.273,.067,n=18)
    for sg in both:box(B,x+sg*.345,y+.104,z,.145,.184,2.98)
    arc(B,x,y+.104,spring,.272,.146,.185,n=18)
    box(W,x,y+.118,z-.145,.952,.266,.157)
    for ht in [.85,1.73,2.61]:
        box(F,x,y+.121,z+ht,.555,.055,.042)
    box(F,x,y+.121,z,.042,.053,3.23)

def atrium_roofs():
    # Mitred L-shaped junction, sloping down to the open courtyard. Each
    # corner has one shared valley rather than two intersecting slabs.
    def plane(corners):
        a,b,c,d=corners
        p=[pt(*v) for v in corners]
        if (p[1]-p[0]).cross(p[2]-p[1]).z<0:p.reverse()
        slab('Tile',p,Z*.197)
    for side in both:
        inner=23.94; outer=30.49
        front=-81.87; rear=-88.42
        lo,hi=7.68,8.56
        # Terminate the east end below the porch, extend the rear wall to its corner.
        end=-45.19
        plane([(side*inner,front,lo),(side*inner,end,lo),(side*outer,end,hi),(side*outer,rear,hi)])
        plane([(side*inner,front,lo),(side*outer,rear,hi),(side*2.57,rear,hi),(side*2.57,front,lo)])
        box(L,side*29.89,-85.375,0,.865,5.47,8.35)
        cornice(side*29.89,-85.375,7.91,1.02,5.48)
        # Hip capping and two continuous eaves. No exposed diagonal gap.
        rod(F,(side*inner,front,lo+.218),(side*outer,rear,hi+.218),.099,n=12)
        for m,t,off in [(B,.141,.014),(W,.063,-.06)]:
            box(m,side*inner,(front+end)/2,lo+off,.174,end-front,t)
            box(m,side*(inner+2.57)/2,front,lo+off,inner-2.57,.175,t)
        for i in range(1,65):
            y=end-i*.654
            if y<rear:break
            d=max(0,front-y)
            rod('Terra',(side*(inner+d),y,lo+.20+.88*d/6.55),(side*outer,y,hi+.20),.04,n=8)
        for i in range(1,43):
            x=2.57+i*.653
            d=max(0,x-inner)
            rod('Terra',(side*x,front-d,lo+.20+.88*d/6.55),(side*x,rear,hi+.20),.04,n=8)
        # Close the triangular gable at the east end against the taller porch.
        wall(B,[(side*inner,lo),(side*outer,lo),(side*outer,hi)],end,.129)
        # The lower outer face of the tower and the porch hide this return.
        box(L,side*28.81,-45.44,0,3.17,.745,7.716)


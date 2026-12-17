"""Ornament, ambo, processional way, supporting masonry."""
part('12 | Ambo and solea')
with frame(0,-1):
    for i in both:
        for k in range(10):
            z=k*.188
            y=(4.76-k*.348)*i
            box(W,0,y,0,2.39,.355,z+.188)
            box(T,0,y+.161*i,z+.022,2.4,.046,.133)
        for q in both:
            with frame(q*1.18,0,0,pi/2):
                wall(T,[(1.36*i,0),(4.95*i,0),(4.95*i,1.06),(1.36*i,2.91)],0,.19)
                for z,t,m in [(.32,.08,P),(.49,.37,W),(.94,.072,G),(1.06,.16,W)]:
                    rod(m,(1.36*i,0,z+1.85),(4.95*i,0,z),t/2,n=10)
                col(i*4.96,0,0,1.26,.13,P)
        with frame(a=i*pi/2):
            for j in range(-2,3):
                with frame(a=j*pi/8):
                    with frame(0,1.74):
                        col(0,0,0,1.69,.151,P)
                        box(W,0,0,1.8,.75,.24,1.05)
                        box(T,0,.127,1.96,.59,.05,.74)
                        rosette(0,.17,2.36,.251,1)
            ring(G,0,0,2.86,1.94,.36,.12,24,pi*.625,pi*.1875)
    cyl(W,0,0,1.67,1.98,.23,n=32)
    cyl(P,0,0,1.88,1.82,.052,n=32)
    for i in both:
        box(T,i*1.18,9.95,.015,.22,10.06,1.04)
        box(W,i*1.18,9.95,1.05,.32,10.06,.122)
        for j in range(6):col(i*1.18,5+j*1.97,0,1.28,.146,P)
    box(W,0,9.34,0,2.18,8.8,.063)
    for k in range(4):box(W,0,13.64+.31*k,0,2.17,.323,.15+k*.129)
part('13 | Inlaid vaults')
def mosaic(r,z,h,num,span,main):
    def vertex(a,b,offset=.063):
        return pt((r-offset)*cos(b)*cos(a),(r-offset)*cos(b)*sin(a),z+(h-offset)*sin(b))
    for u,v,m in [(.206,.227,I),(.227,.291,P),(.291,.313,I),(.32,.337,G),(1.212,1.247,P),(1.247,1.27,I)]:
        for j in range(num*4):
            a=span*j/(num*4);b=a+span/(num*4)
            face(m,vertex(a,u),vertex(a,v),vertex(b,v),vertex(b,u))
    for j in range(num):
        a=(j+.5)*span/num
        step=span/num
        for center in [.259,.557,.987]:
            for k in range(8):
                t=k*tau/8
                def knot(theta,mul):
                    return vertex(a+step*.313*mul*cos(theta),center+(.029 if center<.3 else .051)*mul*sin(theta),.105)
                face(G if center<.3 else I,knot(t-.38,.39),knot(t,1),knot(t+.38,.39),vertex(a,center,.105))
        if main:
            for i in both:
                face(P,vertex(a,.665),vertex(a+i*.23*step,.758),vertex(a,.871))
            face(G,vertex(a,.71,.155),vertex(a+.12*step,.758,.155),vertex(a,.817,.155),vertex(a-.12*step,.758,.155))
mosaic(15.5,44.22,11.46,40,tau,True)
for sg in both:
    with frame(0,sg*15.5,0,0 if sg==1 else pi):
        first=len(batches[section])
        mosaic(15.48,24.5,15.5,20,pi,True)
        open_conches(first)
        for a in [-.91,.91,0]:
            if sg<0 and a==0:continue
            with frame(a=a):
                with frame(0,14):mosaic(6.64 if a else 6.9,24.6,6.45,10,pi,False)
for j in range(4):
    with frame(a=j*pi/2):
        # Radial medallions on the pendentives
        with frame(a=pi*.25):
            def med(u,v,offset=.0):
                y,z=18.19-v*.546,36.74+v*.838
                d=(21.81-offset)/sqrt(u*u+y*y+(z-24.5)**2)
                return pt(u*d,y*d,24.5+(z-24.5)*d)
            for sz,t,m in [(2.12,.105,I),(2.015,.09,G),(1.925,.23,P),(1.695,.087,G),(1.608,1.608,I)]:
                for k in range(48):
                    a=k*tau/48;b=(k+1)*tau/48
                    face(m,*[med(r*cos(th),r*sin(th)) for th,r in [(a,sz),(b,sz),(b,sz-t),(a,sz-t)]])
            for a in [0,pi/2,pi,pi*1.5]:
                face(G,*[med(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),.14) for x,y in [(-.15,0),(.15,0),(.315,1.22),(-.315,1.22)]])
        # Finish the cap of each arch, behind the indigo band
        box(D,0,15.92,41.21,5.26,1.11,.33)
# Additional porch details
part('14 | Porch ornament')
for j in range(-6,7):
    x=j*4.19
    with frame(x,-45.31,0,pi):
        for i in range(13):
            a=i*pi/12
            dx=2.03*cos(a)
            if i%2:
                rod(W,(dx,.48,5.91+2.03*sin(a)),(dx,.56,5.91+2.03*sin(a)),.083,n=8)
        rosette(0,.59,8.34,.337,1)
        box(T,0,.51,8.74,4.19,.19,.17)
for j in range(-6,7):
    x=j*4.48
    box(W,x,-40.87,12.16,4.48,.37,.23)
    for k in range(8):
        box(W,x-1.96+k*.56,-40.96,21.22,.27,.42,.31)
# Channeled flutes and gold bands at the western gate
for i in both:
    for j in both:
        col(i*2.61,-85.24+j*3.29,0,5.92,.398,P,True)
    rosette(i*2.08,-88.75,7.86,.51)
rosette(0,-88.77,8.67,.613)

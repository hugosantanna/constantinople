"""Monument. All architectural tiers are relative to the top of the pavement."""
column_top=43.2
with frame(*world(horse_x,horse_y,ground+.013),az):
    part('JC01 Seven steps and pedestal')
    for j in range(7):
        size=12.4-.82*j
        z=.292*j
        box(W,0,0,z,size,size,.256)
        box(J,0,0,z+.252,size+.051,size+.051,.041)
        for k in range(4):
            with frame(a=k*pi/2):
                for i in range(1,7):
                    box('Paving',size*(i/7-.5),size/2,z,.013,.013,.25)
    def tier(m,z,width,h):box(m,0,0,z,width,width,h)
    for m,z,w,h in [(T,2.044,7.21,.31),(W,2.35,7.02,.24),(H,2.59,6.78,.13),(W,2.72,6.45,.33),(W,3.05,6.06,3.9),(P,6.95,6.25,.17),(W,7.12,6.69,.29),(H,7.41,6.94,.11),(W,7.52,7.06,.32)]:
        tier(m,z,w,h)
    for j in range(4):
        with frame(a=j*pi/2):
            panel(0,-3.054,3.31,5.24,3.39,P)
            rosette(0,-3.313,5.04,1.19)
            for sign in both:
                box(T,sign*2.81,-3.044,3.05,.244,.14,3.92)
                for i in range(4):
                    rosette(sign*1.94,-3.26,3.96+i*.697,.167)
    part('JC02 Metal-clad drums')
    for z,r,r2,h,m in [(7.84,3.16,3.16,.34,C),(8.18,3.14,2.687,.26,H),(8.44,2.72,2.72,.18,E),(8.62,2.57,2.296,.4,H),(9.02,2.33,2.33,.26,C),(9.28,2.31,2.12,.29,H)]:
        cyl(m,0,0,z,r,h,r2,80)
    def radius(z):return 2.123-(z-9.57)*.00945
    for j in range(20):
        z=9.57+j*1.4
        r=radius(z)
        cyl(C,0,0,z,r,1.405,radius(z+1.4),72)
        ring(E,0,0,z,r+.022,.06,.021,72)
        for i in range(12):
            with frame(a=pi*i/6):
                rod(E,(0,r,z),(0,radius(z+1.4),z+1.4),.015)
                for k in both:
                    bead(k*.074,r,z+.095,.028)
                    bead(k*.074,r-.012,z+1.31,.028)
        if j%4==0:
            ring(H,0,0,z,r+.079,.15,.11,72)
            ring(H,0,0,z+.217,r+.079,.15,.091,72)
            for i in range(10):
                with frame(a=i*tau/10):
                    rosette(0,-r-.094,z+.075,.194)
                    def swag(f):
                        ang=f*tau/10
                        return ((r+.092)*sin(ang),-(r+.092)*cos(ang),z+.02-.448*sin(f*pi))
                    line(H,[swag(k/8) for k in range(9)],.039,9,2)
                    for k in range(1,13):
                        u,v,w=swag(k/13)
                        loft(H,[(u,v,w-.105,.014),(u,v,w,.069),(u,v,w+.105,.014)],7,1)
    part('JC03 Capital | acanthus and impost')
    for z,r,r2,h,m in [(37.57,2.02,2.02,.29,H),(37.86,1.9,2.59,2.55,C),(40.41,2.69,2.76,.32,H),(40.73,2.82,2.82,.35,E)]:
        cyl(m,0,0,z,r,h,r2,72)
    for i in range(24):
        with frame(a=tau*i/24):
            loft(H,[(0,-1.91,37.872,.094,.083),(0,-2.219,38.67,.15,.257),(0,-2.508,39.7,.14,.23),(0,-2.778,39.981,.138,.159),(0,-2.813,39.77,.039,.033)],12)
            for sign in both:
                line(C,[(0,-2.29,38.75),(sign*.178,-2.487,39.22),(sign*.262,-2.62,39.48)],.047)
    for m,z,w,h in [(C,41.08,5.901,.28),(H,41.36,6.14,.18),(E,41.54,5.37,1.24),(H,42.78,5.81,.235),(C,43.015,5.73,.185)]:
        tier(m,z,w,h)
    for i in range(4):
        with frame(a=i*pi/2):
            for j in range(-4,5):
                rosette(j*.559,-2.737,42.163,.219)
# Work in natural horse proportions and enlarge the completed group as a unit.
horseman()
matrix=Matrix.Translation(world(horse_x,horse_y,ground+.013+column_top)) @ Matrix.Scale(2.38,4)
for key in list(batches):
    if key.startswith('EQ'):
        batches[key]=[(m,[matrix@p for p in vs],uv,sm) for m,vs,uv,sm in batches[key]]

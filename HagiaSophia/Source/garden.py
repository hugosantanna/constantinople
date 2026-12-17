"""Independent, seeded planting. No external plant meshes."""
box('Meadow',0,-23,-1.1,108,166,.7)
box('Paving',0,-100,-.68,22,12.02,.35)
for i in both:
    for j in range(7):
        box('Paving',i*35.88,-51.5+j*14.5,-.4,13.36,2.3,.12)
    # Slender cypresses along flanking walks and olives at the west gate
    box('Meadow',i*36.7,-64,-.38,8.8,44,.07)
    for x in [32.28,41.12]:
        box(W,i*x,-64,-.34,.31,44.2,.22)
    for y in [-86,-42]:box(W,i*36.7,y,-.34,9.1,.35,.22)
    box('Paving',i*47.1,-23,-.43,1.54,164,.095)
    box('Paving',0,-23+i*78,-.43,102,1.54,.095)
    for y in range(-83,50,11):
        for x in [43.49,50.16]:
            box('Paving',i*x,y,-.43,6.57,1.2,.095)
    for x in range(-38,39,8):
        if i==-1 and abs(x)<12:continue
        box('Paving',x,-23+i*73,-.43,1.22,11,.095)
    for a in (0,pi/2):
        with frame(0,-23,0,a):
            w,d=(108,166) if a==0 else (166,108)
            for z,h,m,sz in [(-2.8,1.98,B,.33),(-2.82,.24,W,.82),(-.96,.21,F,.76),(-.77,.43,W,.66),(-.37,.22,'Paving',.91)]:
                box(m,0,i*d/2,z,w+.62,sz,h)
            for j in range(1,round(w/5.4)):
                x=w*(j/round(w/5.4)-.5)
                box(W,x,i*d/2,-2.66,.62,.87,2.28)
                box(W,x,i*d/2,-.37,.89,.97,.42)
box('Indigo',0,-23,-2.91,108.7,166.7,.31)
box('Paving',0,-23,-3.12,109.41,167.41,.25)
for j in range(4):
    box(W,0,-88.25-j*.41,-.34,20+j*.87,.45,.39-.077*j)
# Foliage built from a core plus clusters of irregular sprigs
part('11 | Gardens')
rng=rand
def blob(x,y,z,rx,ry,rz,shade,n=7,k=5):
    layers=[]
    for j in range(k+1):
        a=pi*(j/k-.5)
        vs=[]
        for i in range(n):
            b=tau*(i+j*.31)/n
            rr=cos(a)*rng.uniform(.75,1.23)
            vs.append(pt(x+rx*rr*cos(b),y+ry*rr*sin(b),z+rz*(sin(a)+rr*rng.uniform(-.19,.19))))
        layers.append(vs)
        if j:
            for i in range(n):
                p,q=layers[-2],layers[-1]
                face(shade,p[i-1],p[i],q[i],q[i-1],smooth=False)
    detail=random.Random(round(x*417+y*987+z*699))
    for j in range(int(17+rx*14)):
        a=detail.random()*tau
        b=detail.uniform(-1.22,1.42)
        def leaf(u,v,r):
            return pt(x+rx*cos(a+u)*cos(b+v)*r,y+ry*sin(a+u)*cos(b+v)*r,z+rz*sin(b+v)*r)
        face(shade,leaf(-.168,-.19,.79),leaf(.15,-.113,1.05),leaf(.05,.21,detail.uniform(1.02,1.41)))
def cypress(x,y,h):
    w=h*rng.uniform(.082,.115)
    with frame(x,y,-.39,rng.random()*tau):
        cyl('Bark',0,0,0,w*.145,h*.87,w*.03,9)
        blob(0,0,h*.54,.76*w,.76*w,h*.43,'Pine',9,9)
        for i in range(64):
            a=i*2.4
            f=i/64
            r=w*(.27+.36*sin(f*pi)**.42-.21*f)*rng.uniform(.64,1.2)
            z=(.14+.825*f)*h
            mm=rng.choice(['Cypress','Cypress','Pine','Leaf' if i%5==0 else 'Cypress'])
            blob(r*cos(a),r*sin(a),z,w*(.36-.17*f),w*(.42-.18*f),h*rng.uniform(.045,.127),mm,5,4)
def olive(x,y,h):
    with frame(x,y,-.4,rng.random()*tau):
        rod('Bark',(0,0,0),(.33,0,h*.32),.37,.23)
        for k in range(6):
            with frame(a=k*2.4):
                r=rng.uniform(.17,.4)*h
                z=rng.uniform(.55,.86)*h
                rod('Bark',(0,0,h*.25),(0,r*.65,z*.71),.18,.102,7)
                for side in both:
                    rod('Bark',(0,r*.65,z*.71),(side*.59,r,z),.12,.034,6)
                blob(0,r,z,r*.49,1.5,1.22,'Olive')
                for i in range(19):
                    u,v=rng.uniform(-1.67,1.67),rng.uniform(-1.17,1.17)
                    mm=rng.choice(['Sage','Olive','Leaf','Olive'])
                    blob(u,v+r,z+rng.uniform(-.7,1.01),.84,.78,.71,mm,5,4)
for sign in both:
    for j in range(10):
        y=-77.3+j*13.68
        x=sign*rng.uniform(49.3,51.5)
        cypress(x,y,rng.uniform(10,18))
        if j%2:olive(sign*50,y+5,rng.uniform(6.8,9.3))
        for k in range(9):
            blob(x+rng.uniform(-1.8,1.8),y+rng.uniform(-2.7,2.7),.21,1.05,.98,rng.uniform(.48,1.32),rng.choice(['Leaf','Cypress','Olive']))
    for j in range(5):
        y=-82+j*9
        cypress(sign*36.6,y,rng.uniform(9.5,14.8))
        if j<4:olive(sign*36.5,y+4,rng.uniform(5,7))
    for j in range(4):
        olive(sign*(15+j*9),-96+rng.uniform(-2,2),rng.uniform(5.4,7))
        olive(sign*(4+j*11),51,rng.uniform(7,10))
        cypress(sign*(9+j*11),54,rng.uniform(12,16))
    for j in range(83):
        for x,y in [(36.7,-85+j*.51),(43.7,-90+j*1.64)]:
            blob(sign*(x+rng.uniform(-1.5,1.5)),y,.15,.88,.83,rng.uniform(.42,1.03),rng.choice(['Leaf','Olive','Cypress','Sage']),6,4)
    for j in range(38):
        blob(sign*(14+j*.93),-91+rng.random(),.21,1.13,.93,.92,rng.choice(['Leaf','Olive','Cypress']),6,4)

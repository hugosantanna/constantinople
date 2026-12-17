"""Precinct. The western wall and Senate positions are hypotheses."""
def portico(width,count,gate,piers=False,east_end=0):
    # Local +Y is outboard, so openings face -Y.
    pitch=width/count
    r=pitch/2-.24
    spring=5.06
    high=7.64
    for j in range(count):
        x=pitch*(j+.5-count/2)
        opening(L,x,0,0,r*2,r+spring,pitch,high,.95,B,free=True)
        arc(W,x,0,spring,r+.169,.09,1.18,n=16)
        if j:
            u=x-pitch/2
            if piers:
                box(L,u,0,0,.78,.94,spring)
                box(W,u,0,0,1.16,1.29,.39)
                for sign in both:box(W,u,.476*sign,.48,.61,.08,4.2)
                box(W,u,0,4.67,1.19,1.22,.39)
            else:col(u,0,0,spring,.362,W,True)
            rosette(u,-.601,6.92,.267)
        if gate and abs(x)<pitch:
            opening(B,x,5.4,0,pitch-.8,6.5,pitch,8.5,.98,W)
        else:
            box(L,x,5.4,0,pitch,1.02,8.54)
            box(W,x,4.83,0,pitch,.24,.37)
            box(B,x,5.92,.17,pitch,.13,.39)
            for k in [1.65,6.57,7.34]:
                box(B,x,5.4,k,pitch,1.16,.163)
            box(T,x,4.87,.436,pitch-.41,.09,1.02)
            box(P,x,4.85,1.47,pitch-.17,.111,.092)
            box(W,x,4.84,1.86,pitch-.63,.16,3.24)
            box('Onyx',x,4.74,1.95,pitch-.88,.096,3.04)
            box(W,x,4.68,2.075,pitch-1.14,.058,2.79)
            arc(B,x,4.85,5.1,pitch*.38,.157,.24,n=14)
        box(B,x-pitch/2,5.36,0,.44,1.5,8.45)
        box('Cedar',x-pitch/2,2.58,7.39,.21,5.7,.34)
        box(A,x,2.64,7.65,pitch,5.34,.12)
        for i in range(6):
            box(W,x+pitch*(i/6-.425),-.58,7.52,.226,.33,.31)
    for y in [0,5.42]:
        cornice(0,y,7.72 if y==0 else 8.23,width,1.45)
    # In plan the shared hip runs from (-1.13,-1.13) to (6.21,6.21)
    # relative to the corner pier. Each slope terminates on that same line.
    def end(sg,y):return sg*(width/2+(y if not east_end or sg==east_end else .265))
    def h(y):return 8.29+.87*(y+1.13)/7.34
    slab('Tile',[pt(end(side,y),y,h(y)) for side,y in [(-1,-1.13),(1,-1.13),(1,6.21),(-1,6.21)]],Z*.23)
    lo,hi=end(-1,6),end(1,6)
    box(R,(lo+hi)/2,6,9.14,hi-lo,.46,.25)
    for side in both:
        if east_end and side!=east_end:
            with frame(end(side,0),0,0,pi/2):wall(B,[(-1.13,7.74),(6.21,7.74),(6.21,9.16),(-1.13,8.29)],0,.21)
            continue
        if piers or width==69:
            rod(R,(end(side,-1.13),-1.13,8.54),(end(side,6.21),6.21,9.435),.112,n=12)
    for i in range(-ceil((width/2+6.2)*4/pitch),ceil((width/2+6.2)*4/pitch)+1):
        x=i*pitch/4
        y=max(-1.13,abs(x)-width/2)
        if y>6.16 or x<lo or x>hi:continue
        rod(R,(x,y,h(y)+.235),(x,6.21,9.396),.054,n=8)
def senate():
    # Front columns and two returns against the facade, leaving the rear mass unbuilt
    part('SN01 Senate | marble steps and six columns')
    for i in range(5):
        box(W,0,3.5,.213*i,26.42-.59*i,11.82-.61*i,.219)
    for j in [-1.5,-.5,.5,1.5]:
        col(6.167*j,0,1.065,12.51,.901,W,True)
        for z in [2.1,12.16]:cyl(H,6.167*j,0,z,.945,.084)
    for i in both:col(i*9.2505,6.167,1.065,12.51,.901,W,True)
    box(W,0,7.73,0,23.1,1.68,14.8)
    for sg in both:
        for x in [4.24,7.4,10.49]:
            panel(x*sg,6.861,1.22,2.74,3.25,T)
            panel(x*sg,6.861,4.69,2.74,6.13,'Onyx')
    box(F,0,6.84,1.05,5.48,.36,8.64)
    for i in both:
        box(E,i*1.18,6.61,1.06,2.25,.094,8.21)
        for j in range(4):
            box(H,i*1.18,6.55,1.32+j*1.97,1.97,.087,1.73)
            box(F,i*1.18,6.48,1.41+j*1.97,1.8,.087,1.55)
            rosette(i*1.18,6.37,2.18+j*1.97,.43)
    arc(T,0,6.44,9.69,.01,2.77,.26,n=32)
    arc(H,0,6.44,9.69,2.77,.19,.28,n=32)
    cross(0,6.24,9.92,1.93,H,.13)
    part('SN02 Senate | vaulted porch')
    for z,h,d,m in [(13.56,.45,2.74,W),(14.01,.56,2.43,T),(14.57,.17,2.72,H),(14.74,.39,2.95,W)]:
        box(m,0,0,z,22.24,d,h)
        for i in both:box(m,i*9.25,4.46,z,d,6.6,h)
    for i in range(36):box(W,(i-17.5)*.61,-1.42,14.75,.265,.34,.31)
    for i in range(-8,9):rosette(i*1.214,-1.31,14.29,.227)
    def vault(radius,thickness,m,y,d):
        for i in range(48):
            a=i*pi/48;b=a+pi/48
            wall(m,[(r*cos(u),15.13+r*.475*sin(u)) for r,u in [(radius,a),(radius+thickness,a),(radius+thickness,b),(radius,b)]],y,d)
    vault(10.48,.47,A,3.62,9.46)
    vault(10.95,.34,D,3.62,10.22)
    vault(10.32,.63,W,-1.27,.42)
    vault(10.24,.1,H,-1.29,.51)
    for i in range(48):
        a=i*pi/48;b=(i+1)*pi/48
        wall(L,[(10.76*cos(t),15.105+v*sin(t)) for t,v in [(a,0),(a,5.18),(b,5.18),(b,0)]],7.77,1.57)
    for sg in both:
        box(W,sg*10.57,3.67,1.06,1.08,7.29,12.57)
        for j in range(3):
            with frame(sg*11.14,1.95+2.22*j,0,sg*pi/2):
                panel(0,0,2,2,10,T)
    # Roof statuary indicated by repeatable draped studies without portrait identifications.
    part('SN03 Roof sculptures | silhouettes')
    for i in range(-4,5):
        a=asin(i*.233)
        with frame(11.2*sin(a),-.85,15.13+5.33*cos(a)):
            box(W,0,0,-.21,.84,.92,.49)
            loft(C,[(0,0,.28,.31,.32),(.076,0,.7,.275,.292),(.017,0,1.42,.16,.206),(.038,0,1.78,.16,.292),(0,0,1.91,.09)],18,3,(0,1,0),6)
            egg(C,0,-.026,2.04,.131,.15,.184)
            line(C,[(-.21,0,1.75),(-.27,-.18,1.43),(.11,-.17,1.7)],.082)
            line(C,[(.22,0,1.75),(.25,-.091,1.37),(.25,-.16,1.136)],.074)
with frame(a=az):
    part('AG01 First Hill | approach and bedding')
    box('Paving',-21,-1,-1.41,147,89,1.055)
    box(W,-21,-1,-.354,141,81,.156)
    box(W,-23,-.5,-.201,135,76,.125)
    # Atrium perimeter has a narrower contour than the church
    for y in [-38.24,37.24]:box('Paving',-24,y,-.088,135,.7,.067)
    box('Paving',-33,-48.5,-1.1,94,14,.39)
    box('Paving',-99,0,-1.08,16,20,.43)
    for k in range(4):box(W,-88.27-.48*k,0,-.712,.53,9+k*.6,.7-.168*k)
    box('Paving',-83,-84,-1.1,24,83,.369)
    box('Paving',-100,-54,-1.08,12,101,.32)
    box('Paving',-32,-134,-1.13,122,17.5,.376)
    for k in range(3):
        box(W,-32,-44.38-.44*k,-.78,10.51+1.2*k,.46,.524-.155*k)
    with frame(cx,cy,ground):
        part('AG02 Augustaion | slab pavement')
        box('Paving',0,0,-.6,81.2,70,.54)
        rng=random.Random(562)
        for j in range(44):
            for i in range(41):
                # Offset each UV island to vary the pale quarry stone
                x=(i-20)*1.975;y=(j-21.5)*1.59
                a=rng.random();b=rng.random()
                q=[pt(x+u*.984,y+v*.792,0) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                face(W,*q,uv=[(a,b),(a+.491,b),(a+.491,b+.395),(a,b+.395)])
                slab(W,[p-Z*.065 for p in q],Z*.065,False)
        for sg in both:
            for offset,w,m in [(0,.38,T),(.48,.087,P),(-.48,.087,P)]:
                box(m,0,sg*(27.4+offset),.004,66.1+2*offset,w,.009)
                box(m,sg*(33.05+offset),0,.004,w,54.8+2*offset,.009)
            if sg<0:continue
            for j in range(4):
                with frame(a=j*pi/2):
                    width,depth=(69,28.76) if j%2==0 else (57.52,34.5)
                    box('Paving',0,depth+2.96,-.062,width+1.1,5.99,.20)
        for i in both:
            for j in both:
                box('Paving',i*37.37,j*31.45,-.059,5.68,5.29,.197)
        part('AG03 North | pier arcade')
        with frame(0,28.76):portico(69,20,True,True)
        part('AG04 South | Regia side')
        with frame(0,-28.76,0,pi):portico(69,20,True)
        part('AG05 West | approach')
        with frame(-34.5,0,0,pi/2):portico(57.52,16,True)
        part('AG06 East | flanking ranges')
        for sg in both:
            with frame(34.5,sg*20.38,0,-pi/2):portico(16.76,5,False,east_end=-sg)
            for i in both:
                x=34.5*i;y=28.76*sg
                box(W,x,y,0,1.37,1.37,7.98)
                for z in [.07,4.86,7.45]:cornice(x,y,z,1.29,1.29)
                box(L,x+i*3.12,y+sg*5.4,0,6.15,1,8.89)
                box(L,x+i*5.4,y+sg*3,0,1,6,8.89)
                box(A,x+i*2.96,y+sg*2.95,7.65,5.96,5.94,.12)
                box(B,x+i*5.41,y+sg*5.41,8.76,1.02,1.02,.405)
        with frame(31.86,0,0,-pi/2):senate()

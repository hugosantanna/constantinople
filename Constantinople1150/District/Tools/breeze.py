"""Street shades, motion of cloth and the fire at the back of the oven.
The load and support geometry is stationary. Alpha carries the free length
in cloth and the rise of hot gas above the coals.
"""
from wearing import streetFrame,columns,clone
from mason import *
from bread import LOT,OVEN

def canopies():
    clone('LinenTension','Linen',[1.13,1.137,1.14],rough=1.093,wind=True)
    # Imperial street layout and local trade are established. Textiles,
    # holes, wear and the choice of pigments are a conjectural dressing.
    # Open runs leave the bakery and the main square legible.
    plan=[
        (-1,-88.15,-84.32,3.91,.733,.618,0x9b4b36),
        (-1,-67.01,-63.2,3.44,1.682,.991,0xb8a381),
        (-1,-47.84,-41.14,4.24,1.352,.74,0x923625),
        (-1,-37.44,-31.86,3.98,.862,1.13,0x9d7753),
        (-1,-31.86,-27.94,4.08,1.673,.678,0xc3aa83),
        (-1,-22.22,-16.61,4.08,1.318,.793,0x4d666b),
        (1,-82.26,-77.88,3.81,1.246,.742,0xa98653),
        (1,-66.33,-60.69,3.74,1.237,.886,0x666c75),
        (1,-45.22,-40.93,3.75,1.382,.791,0x495457),
        (1,-35.31,-31.56,4.01,1.631,1.017,0xb36c42),
        (1,-25.89,-22.19,3.85,1.419,.786,0xd0b183),
        (1,-16.77,-11.52,4.01,.695,.853,0x9d543d)]
    for index,(side,left,right,z,span,drop,tint) in enumerate(plan):
        origin=streetFrame(None).pt(.5*(left+right),side*6.066,.012)
        theta=streetFrame(None).a+(180 if side>0 else 0)
        # All vertex positions and sway are local to these shallow bays.
        # Give every short run its own bounds and let distant ones cull.
        p=Frame(Piece('Suncloth%02d'%index,df=False,nanite=False))
        r=p.rng
        half=(right-left)*.5
        w=half-.17
        d=span+.35
        # Each spar sits on a lashing at the actual shaft surface. Thin,
        # short supports at the west end carry their stay below the capital.
        small=left<-54
        if small:
            # Preserve the height of the moving hem on the pedestrian side.
            fall=max(0.,z-3.292)
            z-=fall
            drop-=fall
        def radius(height):
            r,H=(.291,4.103) if small else (.331,5.473)
            f=min(1.,max(0.,(height-r*1.477)/(H-r*3.624)))
            return r*(1.-.122*f+.042*sin(pi*f))+.006
        high=radius(z+.038)
        low=radius(z-drop-.656)
        stay=min(.524,3.39-z if small else 4.596-z)
        for sideX in [-1,1]:
            q=p.sub(sideX*half,0,z)
            # Rounded offsets in the stall schedule are within 6 mm of
            # the stone axis. Let the cord bed slightly into the surface.
            for j in range(4):
                q.ring('Rope',0,0,.012+.028*j,high,.016,43,c=.783)
            foot=(0,high+.013,.038)
            tip=(-sideX*.116,d+.061,-drop-.028)
            q.rod('WallBeech',foot,tip,.034,n=11,c=.728,end=.868)
            q.rod('Rope',(0,low+.004,-drop-.657),(-sideX*.102,d-.185,-drop-.069),.013,n=7,c=.705)
            q.ring('Rope',0,0,-drop-.656,low,.013,43,c=.751)
            y=radius(z+stay)
            q.rod('Rope',(0,y+.002,stay),(-sideX*.12,d,-drop),.011,n=7,c=.834)
            q.ring('Rope',0,0,stay,y,.016,43,c=.731)
            # A turn around wood and the collar at each heel of the frame.
            for j in range(2):
                t=(.023+.016*j)/(d+.061-foot[1])
                u=q.sub(*blend(foot,tip,t))
                for k in range(14):
                    def pt(i):
                        a=i*tau/14
                        return .041*cos(a),.018*sin(a),.039*sin(a)
                    u.rod('Rope',pt(k),pt(k+1),.009,n=6,c=.71)
        p.rod('WallBeech',(-w-.134,d,z-drop),(w+.134,d,z-drop),.029,n=11,c=.819,end=.928)
        p.rod('Rope',(-half,high+.014,z+.06),(half,high+.014,z+.06),.018,n=9,c=.751)
        n=round(w*21)
        pal=np.array(linear(tint))
        stripe=np.array(linear(0xd2c6a5 if index%3 else 0x7a3d28))
        phase=r.uniform(-2.,3.1)
        hem=r.uniform(.246,.516)
        bottom=0.
        prev=None
        rows=list(np.linspace(0.,1.,16))+[1.+s for s in [.021,.057,.092,.13,.172,.197,.209,.228,.24,.267,.282,.298,.312]]
        for j,t in enumerate(rows):
            new=[]
            edge=max(0.,t-1.)/.312
            v=min(t,1.)
            for k in range(n+1):
                u=k/n
                x=(2*u-1.)*w
                # Span the two timbers, then roll over the front spar.
                sag=.131*sin(pi*v)**.83+.148*sin(pi*u)*(1.-v)
                scallop=(.87+.078*cos(17*u+phase)+.139*sin(25*u+phase))
                seam=.022*cos(59*u+.6*v+phase)+.046*cos(17*u+1.71*v+phase)+.021*sin(8*u-5*v+phase)
                ripple=sin(pi*u)**.74*seam
                y=high+.021+(d-high-.021)*v+edge*(.066+ripple*1.83)+.056*sin(min(1.,edge*4.52)*pi*.51)
                high=z+.064-drop*v-sag+ripple*sin(pi*v)-hem*edge*scallop
                high-=.022*edge*cos(55*u+.714*phase)
                val=.736+.071*sin(34.*u+phase)+.048*cos(131*u-2.3*edge+phase)-edge*.143
                free=sin(pi*v)*sin(pi*u)**.72*.285+edge**1.53
                dye=stripe if j in (22,23,25,26) or index%4==2 and k%13 in [2,3] else pal
                c=(*tone(dye*val),max(0,min(255,round(free*255.))))
                new.append(((x,y,high),((x+w)/.45,t*(d+.328)/.45),c))
                bottom=min(bottom,high) if bottom else high
            if prev:
                for k in range(n):
                    if j>=27 and (k+index*19)%67==12:continue
                    pos,uv,colors=zip(prev[k],prev[k+1],new[k+1],new[k])
                    p.face('LinenTension',pos,c=colors,uv=uv)
            prev=new
        assert bottom>2.165,(index,bottom)
        p.mesh.save(False)
        place(p.mesh.name,origin,theta,limit=77.,style='ShadeCloth')

def furnace():
    finish('Tongue',0x341706,.832,fire=2,both=True)
    finish('MealDust',0x7b7169,.997,dust=True)
    # Clean centre for the peel. The burn lives in the split billets and
    # bed of charcoal. Wrap a few flame envelopes around their edges.
    origin=streetFrame(None).sub(*LOT)
    p=Frame(Piece('BurningBillets',cast=False,df=False,nanite=False))
    rng=p.rng
    for i in range(46):
        x,y= (rng.uniform(.762,1.108),rng.uniform(-1.292,-.591)) if i<24 else (rng.uniform(-1.068,1.),rng.uniform(-1.501,-1.257))
        z=.126+max(0,x-.587)*.131 if i<24 else .006+.11*max(0,x-.523)
        tall=rng.uniform(.096,.298)*(1.13 if i%5==3 else .77)
        w=rng.uniform(.021,.076)
        turn=rng.random()*tau
        last=None
        for t,radius in [(0,.227),(.115,.783),(.271,1.),(.471,.748),(.67,.532),(.787,.35),(.898,.147),(1.,.012)]:
            row=[]
            for j in range(8):
                a=j/8*tau
                u=x+w*radius*cos(a)+t*.044*cos(4*t+turn)
                v=y+.69*w*radius*sin(a)-.051*t+.029*t*sin(7*t+turn)
                high=z+t*tall
                colour=shade((1.-t*.94)**2.61,.0021,t)
                row.append(((u,v,high),colour))
            if last:
                for j in range(8):
                    pos,col=zip(last[j-1],last[j],row[j],row[j-1])
                    p.face('Tongue',pos,c=col)
            last=row
    p.mesh.save(False)
    place(p.mesh.name,origin.pt(*OVEN),origin.a,limit=30.,style='LiveHearth')
    # Dust catching shafts of light at the entrance and dough board.
    p=Frame(Piece('MealMotes',df=False,nanite=False,cast=False))
    for i in range(214):
        if i<122:x,y,z=(rng.uniform(-3.377,3.7),rng.uniform(-1.66,.04),rng.uniform(.65,2.32))
        else:x,y,z=(rng.uniform(2.863,3.713),rng.uniform(-4.52,-3.317),rng.uniform(.938,1.701))
        s=rng.uniform(.0015,.0041)
        val=rng.uniform(.146,.781)
        p.round('MealDust',x,y,z,s,.72*s,n=5,c=shade(val,.024,rng.random()))
    p.mesh.save(False)
    place(p.mesh.name,origin.pt(0,0,0),origin.a,limit=15.,style='Dust')

def weather():
    canopies()
    furnace()

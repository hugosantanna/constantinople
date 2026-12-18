"""Civic works. Use control points from geography, never a regular ring."""
from churches import *
def chain_centres(pts,offset):
    # Continuous polyline with mitred corners, kept at one point per inner tower.
    out=[]
    for i,(x,z) in enumerate(pts):
        a=radians(bearing(pts[max(0,i-1)],pts[i])) if i else radians(bearing(pts[0],pts[1]))
        b=radians(bearing(pts[i],pts[i+1])) if i<len(pts)-1 else a
        ratio=offset/max(.45,1+cos(a-b))
        out.append((x-ratio*(sin(a)+sin(b)),z+ratio*(cos(a)+cos(b))))
    return out
def turret(p,width,top,no,style='square',marble=False):
    c=STONE if marble else choose((0xd8be94,0xc4ab8d,0xc4a585,0xcead91))
    mat='marble' if marble else 'band'
    n=8 if style=='polygon' else 12 if style=='round' else 4
    if n==4:
        p.box(0,-4,0,width,top+4,width,c,mat)
        for u in (top-.58,top*.48):
            p.box(0,u,0,width+.52,.36,width+.52,CHALK,'ashlar',lod=1)
        for k in range(4):
            b=p.sub(0,0,0,k*90)
            ct=max(3,round(width/2.28))
            for j in range(ct):
                b.box((j+.5-ct/2)*width/ct,top,width*.5-.36,1.33,1.44,.93,c,'ashlar',lod=1)
            for j in range(2 if width<11 else 3):
                x=(j-(1 if width>=11 else .5))*width*.25
                b.put(arch(.24,5),x,.64*top,width*.5+.02,.72,1.76,.09,SHADE,'glass',lod=1)
                b.put(frame(.22,6),x,.64*top+1.33,width*.5+.11,1.17,.61,.24,STONE,'brick',lod=2)
                b.box(x,.22*top,width*.5+.03,.219,1.21,.096,0x433227,'slate',lod=2)
    else:
        p.drum(0,-5,0,width,top+5,c,mat,n)
        p.drum(0,top-.5,0,width+.39,.41,IVORY,'ashlar',n,1)
        for j in range(n):
            b=p.sub(0,0,0,360*j/n)
            b.box(0,top,width*.5-.5,1.7,1.35,1.14,c,'ashlar',lod=1)
            b.put(arch(.24,5),0,top*.65,width*.5*cos(pi/n),.67,1.77,.14,SHADE,'glass',180/n,1)
def tower_line(pts,width,h,mode,skip=(),offset=0.):
    for j,pt in enumerate(pts):
        if j in skip:continue
        a=bearing(pts[max(0,j-1)],pts[min(len(pts)-1,j+1)])
        x,z=pos(*pt,a,0,offset)
        s='square'
        if mode=='blach':s='round' if j%2 else 'polygon'
        if mode=='land' and j%7 in (1,3):s='polygon'
        if mode=='sea' and j%8==2:s='round'
        turret(base(x,z,a),width*span(.93,1.08),h*span(.972,1.055),j,s)
def curtain(p,length,h,w,mat='band',merlons=True,gate=False):
    # Sloping crest rides above local grade. Quantized tilt avoids thousands of meshes.
    low=p.h(-length/2,0);high=p.h(length/2,0)
    slope=high-low
    basey=(high+low)*.5
    extension=5.3
    if gate:
        gap=6.28
        for s in [-1,1]:
            p.box(s*(length+gap)/4,-extension,0,(length-gap)/2+.12,h+extension,w,WALL,mat)
        p.put(spandrel(14),0,4.4,0,gap+.08,3.43,w,CHALK,'brick')
        p.box(0,7.81,0,gap+.08,h-7.81,w,STONE,mat)
        for side in [-1,1]:
            p.put(frame(.138,12),0,4.4,side*w*.5,7.09,3.56,.78,STONE,'ashlar')
            for sign in [-1,1]:p.box(sign*3.38,-.4,side*w*.5,.51,4.83,.62,STONE,'ashlar',lod=1)
        slope=0;basey=0
    else:
        p.put(tilt(round(slope/(h+extension),2)) if abs(slope)>.23 else BOX,
              0,low-extension,0,length+.22,h+extension,w,choose((WALL,0xc9ae88,0xc2a582)),mat)
    if merlons:
        p.put(tilt(round(slope/.39,1)),0,basey+h-.32-slope*.5,0,length+.28,.39,w+.19,CHALK,'ashlar',lod=1)
        n=max(1,round(length/2.53))
        for j in range(n):
            f=(j+.5)/n-.5
            p.box(f*length,basey+h+slope*f,-w*.5+.35,1.33,span(1.16,1.39),.93,0xd4b792,'ashlar',lod=1)
def golden_gate(p):
    for s in [-1,1]:
        turret(p.sub(s*24.5,0,-4.0),17,19.6,0,'square',True)
        p.box(s*24.5,18.2,-4.,18.06,.62,18.06,IVORY,'slab')
        p.box(s*24.5,16.7,-4.,17.53,.54,17.53,0xd4ba89,'marble')
        p.box(s*24.5,.02,-4,17.45,1.5,17.45,0xb1a48f,'marble')
    for s in [-1,0,1]:
        off=s*10.67
        spring=5.6 if s else 7.89
        w=4.76 if s else 8.45
        top=13.62
        p.put(spandrel(16),off,spring,0,w,w*.55,6.,0xe2d8bc,'marble')
        p.box(off,spring+w*.55,0,10.76,top-(spring+w*.55),6.,0xe5d7bc,'marble')
        side=(10.67-w)*.5
        for j in [-1,1]:
            p.box(off+j*(w+side)*.5,-1,0,side+.1,spring+w*.55+1,6.,0xe2d3b4,'marble')
            for fac in [-1,1]:
                p.box(off+j*(w*.5+.38),-.35,fac*3,.72,spring+.35,.65,IVORY,'marble')
                p.box(off+j*(w*.5+.38),spring-.33,fac*3,1.16,.54,.97,IVORY,'marble')
        for fac in [-1,1]:
            p.put(frame(.148,16),off,spring,fac*3.,w+1.47,w*.5+.76,.82,IVORY,'marble')
            if s:p.box(off,10.64,fac*3.02,5.23,1.74,.29,0xc9b996,'marble')
    p.box(0,13.48,0,33,.76,6.8,STONE,'marble')
    p.box(0,14.19,0,32.3,1.84,6.12,IVORY,'marble')
    for s in [-1,1]:
        p.box(0,14.73,3.05*s,19.5,.61,.24,GOLD,'gilt',lod=1)
    p.box(0,16,0,33.4,.47,6.84,STONE,'marble')
    # Lower outer portal. Relief panels marked with inset frames only.
    p.put(archbay(.257,.48,16),0,-.52,-21,15.5,11.5,4.,0xd3be97,'band')
    for side in [-1,1]:
        p.box(11.33*side,-.68,-21,8,11.12,4.05,CHALK,'marble')
        for tier in [0,1]:
            p.box(11*side,1.67+tier*3.22,-23.14,5.62,2.6,.26,IVORY,'marble',lod=1)
            p.box(11*side,1.87+tier*3.22,-23.31,5.21,2.18,.14,WALL,'marble',lod=1)
    p.box(0,10.46,-21,31.,.52,4.6,IVORY,'slab')
def defences():
    group('Land walls')
    outer=chain_centres(landwall,-21)
    ditch=chain_centres(landwall,-43)
    outerpoints=[]
    for j,(a,bp) in enumerate(zip(landwall,landwall[1:])):
        i=j+1
        th=bearing(a,bp)
        x,z=[(u+v)*.5 for u,v in zip(a,bp)]
        p=base(x,z,th)
        if i==9:
            golden_gate(p)
        elif i in gates:curtain(p,math.dist(a,bp),12.5,4.57,gate=True)
        else:
            for xx,zz,an,l in walkline([a,bp],24):curtain(base(xx,zz,an),l,12.5,4.57)
        # Outer defences follow a separate projected polyline. Gates run through all curtains.
        for run,h,w,merlons in [(outer,8.87,2.14,True),(ditch,2.3,1.26,False)]:
            u,v=run[j:j+2]
            centre=tuple(.5*(l+r) for l,r in zip(u,v))
            if i in gates:
                gap=30 if i==9 and run is outer else 8.7
                angle=bearing(u,v)
                if math.dist(u,v)>gap:
                    for s,end in [(-1,u),(1,v)]:
                        edge=pos(*centre,angle,s*gap/2,0)
                        for xx,zz,an,l in walkline([end,edge],21):curtain(base(xx,zz,an),l,h,w,merlons=merlons)
                if run is outer and i!=9:
                    q=base(*centre,angle)
                    q.put(archbay(.132,.43,10),0,-.14,0,8.88,h,2.98,CHALK,'band')
            else:
                for xx,zz,an,l in walkline([u,v],20):curtain(base(xx,zz,an),l,h,w,merlons=merlons)
                if run is outer and math.dist(u,v)>27:
                    outerpoints.append(centre)
        if i in gates:
            p.deck(0,.24,-49,8.12,49,0xcaba9f,'pave',1.5)
            for s in [-1,1]:
                p.box(s*4.28,.22,-56,.65,.96,26.,CHALK,'rubble')
                for k in range(5):
                    p.box(s*5.72,.07,-67+k*5.54,1.33,2.61,1.42,0xcbb797,'ashlar',lod=1)
    tower_line(landwall,10.85,19,'land',skip=(8,9),offset=-3.4)
    tower_line(outerpoints,8.95,12.,'outer',offset=-2.5)
    group('Blachernae walls')
    for x,z,a,l in walkline(blach,16):curtain(base(x,z,a),l,12.7,4.1)
    tower_line(blach,11.48,17.86,'blach',skip=[0],offset=-2.1)
    group('Sea walls')
    # Form a continuous ring but omit late/unknown towers rather than duplicating
    # modern marker locations at a single point.
    shore_towers=[]
    for i,(u,v) in enumerate(zip(coast,coast[1:])):
        length=math.dist(u,v)
        if not shore_towers or math.dist(u,shore_towers[-1])>32:shore_towers.append(u)
        if length>122:
            n=round(length/80)
            for k in range(1,n):
                shore_towers.append(tuple(l+(r-l)*k/n for l,r in zip(u,v)))
        # A few passages along working quays. Archway at the palace shore.
        gap=(i%5==2 and length>55) or (-450<u[0]<-310 and u[1]>612)
        if gap and length<276:
            x,z=(u[0]+v[0])*.5,(u[1]+v[1])*.5
            curtain(base(x,z,bearing(u,v)),length,8.65,2.8,gate=True)
        else:
            for x,z,a,l in walkline([u,v],34):curtain(base(x,z,a),l,8.65,2.8)
    tower_line(shore_towers,8.1,13.31,'sea',offset=-2.35)
def waterworks():
    group('Aqueduct')
    length=LineString(water_bridge).length
    traversed=0
    for a,bp in zip(water_bridge,water_bridge[1:]):
        th=bearing(a,bp)
        d=math.dist(a,bp)
        n=round(d/11.05)
        bay=d/n
        for i in range(n):
            x,z=pos(*a,th,(i+.5)*bay,0)
            y=60.9-(traversed+(i+.5)*bay)*.001
            h=y-ground(x,z)
            p=Local(x,y,z,th)
            p.put(archbay(.15,.49,10),0,-12.53,0,bay+.062,12.64,5.5,0xcaba93,'band')
            p.box(0,-.18,0,bay+.13,.72,5.72,CHALK,'slab')
            p.box(0,.48,0,bay+.11,.18,4.15,0x988973,'ashlar',lod=1)
            if h>10.54:
                p.put(archbay(.16,.58,10),0,-29.8,0,bay+.04,17.39,5.88,0xbfa57e,'band')
                p.box(0,-12.72,0,bay+.08,.51,6.1,0xd7c399,'ashlar',lod=1)
            if h>28:p.box(0,-33.6,0,bay+.01,3.91,6.,WALL,'ashlar')
            for s in [-1,1]:
                p.put(frame(.113,10),0,-6.32,s*2.79,bay*.801,5.72,.28,STONE,'brick',lod=1)
                if h>15:p.put(frame(.103,10),0,-19.71,s*2.96,bay*.77,6.23,.35,STONE,'brick',lod=1)
        traversed+=d
    group('Reservoirs')
    for i,(name,x,z,w,d,a) in enumerate(reservoirs):
        p=base(x,z,a)
        p.deck(0,.56,0,w-3,d-3,0x486f6e,'pool',2.)
        p.deck(0,4.85+i*.63,0,w-7,d-7,[0x3e6664,0x496451,0x386164][i],'pool',1.12)
        for s in [-1,1]:
            for k,ln,off in [(0,w,d),(90,d,w)]:
                q=p.sub(0,0,0,k)
                q.box(0,-.87,s*(off*.5-2.92),ln,13.44,8.46,0xc39a79,'band')
                q.box(0,12.56,s*(off*.5-2.92),ln+.22,.37,8.83,CHALK,'ashlar',lod=1)
                for j in range(int(ln/9.)):
                    q.box(ln*.5-5.-9*j,4.3,s*(off*.5-6.7),1.63,7.81,2.11,0xc3996c,'brick',lod=1)
if __name__=='__main__':defences();waterworks();export()

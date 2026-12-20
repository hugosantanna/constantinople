"""Working craft on the Bosporus. Original parametrically lofted hulls.

The coaster and larger freighter draw on published interpretations of
Yenikapi 12 and Serce Limani. Decks, rig, cargo and moorings are artistic.
See Docs/Mangana.md for sources and uncertainty.
"""

from courts import *
from tidewear import Exposed,exposed_pair
from shore_plan import (GATE,YAW,SEA,WHARF,MOLE,MERCHANT,COASTER,SKIFFS,
                        shore,breadth)
from wharf import cord,coil,BOARD,POSTS

DECK=1.372
STATIONS=(-1.,-.977,-.943,-.901,-.851,-.792,-.731,-.664,-.593,-.518,-.438,
          -.356,-.268,-.183,-.119,-.061,0.,.055,.119,.183,.268,.356,.438,
          .518,.593,.664,.731,.792,.851,.901,.943,.977,1.)


def secure(f,index):
    """Local hull solids and mooring lines pivoting at fixed posts.

    Chaos drives a single rigid body. The rope mesh starts at a post and
    is swung about its own origin when the corresponding cleat moves.
    """
    from scipy.spatial import ConvexHull
    from tide_model import CRAFT, eyes
    from stonework import mesh_records, place, digest
    import json
    name,(u,v,a,length,w),_=CRAFT[index]
    deck=.679 if index==0 else .239
    station=pattern(length,w,deck,index!=0)
    points=[]
    for s in (-1,1):
        for t in (-.945,-.71,-.411,0.,.416,.726,.939):
            for h in (0.,.337,.721,1.):
                x,y,z=station(t,s,h)
                # Do not bridge the open boat over its thwarts. Use a
                # low convex envelope for contact with the water and cargo.
                points.append((x,y,min(z,deck+.216)))
    points=np.array(points)
    cloud=points[ConvexHull(points).vertices].round(6).tolist()
    assert 4<=len(cloud)<=64
    x,y=shore(u,v)
    frame=Frame(None,x,y,SEA,YAW+a)
    for j,grip in enumerate(eyes(index)):
        # Register the visible cord at a belaying pin on the inside rail.
        r=.048 if index==0 else .031
        f.drum('Cedar',*grip[:2],deck-.052,r,grip[2]-deck+.136,9,c=.743)
        f.ring('Rope',*grip[:2],grip[2]-.027,r+.012,.016,13,6,c=.724)
        world=frame.pt(*grip)
        post=min(POSTS,key=lambda q:dist(q,world))
        label='PierLine%d_%d'%(index,j)
        rope=Frame(Piece(label,nanite=False,df=False))
        cord(rope,(0.,0.,0.),minus(world,post),.036 if index==0 else .022,
             min(.317,.119*dist(post,world)),n=20)
        rope.mesh.save(False)
        place(label,post,static=False,style=label)
    f.mesh.save(False)
    meta=mesh_records[name]
    meta['convex']=[cloud]
    meta['hash']=digest((meta['hash']+json.dumps(cloud,separators=(',',':'))).encode())
    place(name,(x,y,SEA),YAW+a,static=False,style='Berth%d'%index)


def rigging_materials():
    # Matt ochre, charcoal and red strakes below a worn oak gunwale.
    for k,color in [('OakRed',0xa3593b),('OakTar',0x483836),
                    ('OakBlue',0x37555b),('OakGold',0xb28a4b)]:
        base=surfaces['TideOldDoor']
        surfaces[k]=dict(base,color=list(linear(color)))
    for k,name in [('OiledCloth','Flax'),('ReefBand','Cinnabar')]:
        surfaces[k]=dict(surfaces[name],both=True)


def vessel(name):
    # The simulation and hulls use the waterline as their local origin.
    return Frame(Exposed(name,nanite=False,df=False))


def pattern(length,beam,deck,open_boat):
    """Interpolated mould coordinates from keel to rail.

    At each height the stem is slightly raked. Raised ends and a broad
    turn of bilge keep the loaded waterline distinct from the sheer.
    """
    draft=beam*(.211 if not open_boat else .177)
    side=.661 if length>12. else (.392 if not open_boat else .313)
    def at(t,s,h,skin=0.):
        section=sin(h*pi*.652)**.681 if h<.767 else 1.-(h-.767)*.279
        radius=.5*beam*(.024+section*.976*breadth(t))
        radius=max(.013,radius+skin)
        rise=t**4*(.138*length if t<0. else .113*length)
        stem=.877+.123*h
        z=-draft+(deck+side+draft)*h+rise*(.634+.366*h)
        return length*.5*stem*t,radius*s,z
    return at


def hull(f,length,beam,deck,open_boat=False,trim='OakRed',boarding=False):
    pt=pattern(length,beam,deck,open_boat)
    rows=14 if length>12 else (11 if length>7 else 6)
    for s in (-1,1):
        for j in range(rows):
            # Separate strakes, with edge caulking and a narrow inner face.
            u=j/rows
            v=(j+1)/rows
            tone=f.rng.uniform(.602,.842)
            if j in (rows-2,rows-3) and not open_boat:
                mat=trim if j==rows-2 else 'OakGold'
            else:mat='OldDoor' if j<rows*.43 or j%3==0 else 'Wood'
            for a,b in zip(STATIONS,STATIONS[1:]):
                if boarding and s<0 and abs((a+b)/2.)<.119 and j>=rows-3:continue
                outer=[pt(a,s,u),pt(b,s,u),pt(b,s,v),pt(a,s,v)]
                inner=[pt(a,s,u,-.054),pt(b,s,u,-.054),pt(b,s,v,-.054),pt(a,s,v,-.054)]
                uv=[(s*.163,u*2.381+length*(a+.5)*.412),(.163*s,u*2.381+length*(b+.5)*.412),
                    (.163*s+.539,v*2.381+length*(b+.5)*.412),(.163*s+.539,v*2.381+length*(a+.5)*.412)]
                step=s*-1
                f.face(mat,outer[::step],tone,uv=uv[::step])
                f.face('Wood',inner[::-step],.668,uv=uv[::-step])
                if j:
                    if j in (rows-4,rows-1):
                        f.beam('OakTar',outer[0],outer[1],.098 if length>10 else .054,.074,c=.838)
                    else:f.rod('OakTar',outer[0],outer[1],.007,n=5,c=.648)
                if j==rows-1:
                    f.beam('Cedar',outer[2],outer[3],.177 if length>10 else .107,
                           .127 if length>10 else .072,c=.756)
                if j>rows/2 and not open_boat and j%2:
                    f.rod('Iron',pt(a,s,(u+v)/2.,-.012),pt(a,s,(u+v)/2.,.01),
                          .016,n=7,c=.739,end=.762)
        # Frame heads, knees and futtocks, still visible above the deck.
        for t in STATIONS[2:-2:2]:
            if boarding and s<0 and abs(t)<.16:continue
            n=7
            for j in range(n):
                low=pt(t,s,j/n,-.089)
                high=pt(t,s,(j+1)/n,-.089)
                if high[2]<deck-.427:continue
                f.beam('OldDoor',low,high,.1,.112,c=.662)
    for t in (-1.,1.):
        for j in range(10):
            lo=pt(t,1,j/10.)
            hi=pt(t,1,(j+1)/10.)
            f.beam('OakTar',(lo[0],0.,lo[2]),(hi[0],0.,hi[2]),beam*.053,.239 if length>9 else .14,c=.793)
        x,_,z=pt(t,1,1.)
        f.rod('OldDoor',(x-t*.026,0.,z-.127),(x+t*.093,0.,z+.293),.037*beam,c=.808,n=11,end=.761)
        f.drum('OakGold',x+t*.068,0.,z+.219,beam*.035,.074,11,c=.781,b=.012)
    f.mesh.flush()
    return pt


def planking(f,length,beam,deck,open_boat,oars=True):
    # Planks run fore and aft. Shorter boards meet the rising floor at
    # either end. Cross-thwarts and end platforms close an open working boat.
    count=round(beam/(.238 if not open_boat else .176))
    width=beam*.867/count
    for i in range(count):
        y=(i+.5-count*.5)*width
        step=0.
        while step<.811 and breadth(step)*.44*beam>abs(y)+.031:step+=.009
        w=max(.73,step*length*.951)
        f.slab('Wood' if i%3 else 'Cedar',0,y,deck,w,width-.007,.119,.005,
               c=f.rng.uniform(.589,.832),grain=1,offset=True)
        if not open_boat:
            for x in np.arange(-w*.5+.179,w*.5-.09,1.157):
                f.drum('Iron',x,y,deck-.006,.016,.01,7,c=.691)
    # End decks and lockers meet the upward sweep of the planking.
    for side in (-1,1):
        for j in range(6):
            t=.613+.052*j
            x=length*t*.467*side
            z=deck+.102*length*max(.0,t-.613)*1.37
            w=beam*breadth(t*side)*.851
            f.slab('Cedar',x,0,z,.02423*length+.016,w,.297,.007,
                   c=.757,grain=2,offset=True)
    if open_boat:
        for x in (-.46,0.,.46):
            f.slab('OldDoor',x*length*.5,0,deck+.254,.23,breadth(x)*beam*.94,
                   .067,.009,c=.794,grain=2)
        if not oars:return
        for s in (-1,1):
            oar(f,(length*.36,s*.31,deck+.41),(-length*.26,s*.514,deck+.28),.53)


def oar(f,grip,blade,scale=1.):
    point=blend(grip,blade,.663)
    f.rod('Cedar',grip,point,.061*scale,n=11,c=.842,end=1.36)
    f.beam('OldDoor',point,blade,.314*scale,.127*scale,c=.678,end=.917)
    f.beam('OakTar',blend(point,blade,.659),blend(point,blade,.711),.326*scale,.139*scale,c=.798)


def rudders(f,length,beam,deck):
    # Paired steering oars slung at the quarters.
    a=length/15.66
    for side in (-1,1):
        base=(-length*.284,side*beam*.417,deck+.476*a)
        out=(-length*.326,side*beam*.541,deck+.27*a)
        pin=(-length*.278,side*beam*.295,deck-.076)
        f.beam('Cedar',pin,base,.163*a,.217*a,c=.786)
        f.beam('Wood',base,out,.161*a,.24*a,c=.781)
        top=(-length*.255,side*beam*.438,deck+1.38*a)
        tip=(-length*.474,side*beam*.619,-1.16*a)
        oar(f,top,tip,.284+.856*a)
        f.rod('OldDoor',top,plus(top,(.472*a,-side*1.208*a,.039)),.042*a,n=9,c=.788)
        for j in range(4):
            rope=blend(top,tip,.286+.014*j)
            cord(f,out,rope,.022*a,.026,n=6)


def furled(f,low,high,size,trim):
    """The canvas drops in short untidy folds between the gaskets."""
    intervals=9
    def cloth(t,k):
        x,y,z=blend(low,high,t)
        angle=k*tau/14
        sag=sin(pi*t*intervals)**2
        thick=(.058+.109*sin(pi*t)**.53+.083*sag)*size
        scallop=(1.+.082*sin(11*angle+137*t)+.073*sin(127*t))
        return (x,y+cos(angle)*thick*scallop,z-size*(.093+.281*sag)-thick*sin(angle)*scallop)
    n=intervals*14
    for i in range(n):
        m=trim if i in (8,9,n-7,n-8) else 'OiledCloth'
        for k in range(14):
            pts=[cloth(i/n,k),cloth((i+1)/n,k),cloth((i+1)/n,k+1),cloth(i/n,k+1)]
            f.face(m,pts,.723+.074*sin(i*.47),uv=[(i*.239,k*.18),((i+1)*.239,k*.18),
                   ((i+1)*.239,(k+1)*.18),(i*.239,(k+1)*.18)])
    for i in range(1,intervals):
        t=i/intervals
        x,y,z=blend(low,high,t)
        for j in range(12):
            def wrap(k):
                a=k*tau/12
                return (x+.031*cos(a),y+.199*size*sin(a),z+(.236*cos(a)-.12)*size)
            f.rod('Rope',wrap(j),wrap(j+1),.021*size,n=7,c=.74)
        tail=(x+.084,y-.09*size,z-size*(.62+.12*sin(i*2.42)))
        cord(f,(x,y,z-.246*size),tail,.014*size,.064,n=5)


def spar(f,bx,deck,beam,scale,trim='ReefBand'):
    base=(bx,0.,deck)
    mast=(bx+.533*scale,0.,deck+8.75*scale)
    f.rod('Cedar',base,mast,.177*scale,n=16,c=.823,end=.573)
    f.drum('OldDoor',bx,0,deck,.319*scale,.276*scale,n=13,c=.684,b=.019)
    for i in range(5):
        f.ring('Rope',bx+.021*scale,0,deck+(.291+.042*i)*scale,.184*scale,.024*scale,15,6,c=.742)
    tx,_,tz=mast
    for j in range(5):
        f.ring('Rope',tx-.03*scale,0.,tz-scale*(.169+.031*j),.119*scale,.017*scale,15,6,c=.802)
    # Slung at the masthead, lower end forward.
    low=(tx+4.2*scale,-.23*scale,tz-5.343*scale)
    high=(tx-5.316*scale,-.23*scale,tz+3.018*scale)
    f.rod('OldDoor',low,high,.113*scale,n=14,c=.837,end=.672)
    furled(f,blend(low,high,.035),blend(low,high,.957),scale,trim)
    clew=blend(low,high,.441)
    # Halyard and sheaved block. Two sides of the tackle return to deck.
    f.drum('Wood',tx,-.156*scale,tz-.312*scale,.158*scale,.34*scale,n=12,c=.632,b=.048*scale)
    for side in (-1,1):
        a=plus(mast,(side*.056*scale,-.182*scale,-.18*scale))
        cord(f,a,plus(clew,(side*.082,-.015,.067)),.032*scale,.018,n=9)
        cord(f,plus(mast,(0,side*.147*scale,-.214*scale)),
             (bx-.232*scale,side*.364*scale,deck+.138*scale),.023*scale,.026,n=11)
        for j in range(2):
            x=bx+(.338+.524*j)*scale
            y=side*beam*.405
            b=(x,y,deck+.444*scale)
            f.rod('OldDoor',(x,y,deck-.073),b,.068*scale,n=9,c=.742)
            f.ring('Rope',x,y,b[2]-.073,.084*scale,.021*scale,n=11,sides=6)
            cord(f,a,b,.028*scale,.04,n=17)
    return mast,low,high


def pennant(f,top):
    x,y,z=top
    f.rod('Wood',(x,0,z-.21),(x,0,z+.68),.04,n=8)
    def tip(u,v):
        return (x-2.197*u,.316*sin(u*7.136)+.093*u*sin(v*4.24+u*19.41),
                z+.54-.445*v*(1.-u)-.266*u+.079*sin(12.*u+v)*u)
    for j in range(16):
        u,v=j/16.,(j+1)/16.
        f.face('ReefBand' if j%11 else 'Flax',[tip(u,0),tip(v,0),tip(v,1),tip(u,1)],.852)


def gangplank(f,g):
    # U=0 passes between the masts and the hold. V begins on the timber
    # head. The hull at this opening carries a lowered gunwale.
    foot=WHARF-SEA
    start=MOLE-MERCHANT[1]-.423
    end=-1.87
    width=BOARD*2.-.137
    for k in range(6):
        x=width*((k+.5)/6.-.5)
        f.beam('Wood',(x,start,foot+.017),(x,end,DECK+.023),
               width/6.-.009,.091,c=f.rng.uniform(.66,.813))
    for j in range(5):
        y=start+(end-start)*(.093+.21*j)
        z=foot+(DECK-foot)*(y-start)/(end-start)+.071
        f.box('OldDoor',0,y,z,width+.036,.094,.027,.006,c=.746,grain=1)
    s=g.sub(a=90)
    s.profile('Collision',[(start,foot-.166),(end,foot-.166),(end,DECK+.076),(start,foot+.062)],0,width)
    for side in (-1,1):
        x=side*(BOARD-.083)
        anchor=(x,end-.084,DECK+1.08)
        f.drum('Wood',x,end-.084,DECK-.034,.067,1.161,11,c=.671)
        # Meet the actual rail post on the pier head.
        cord(f,(side*BOARD,start+.261,foot+.842),anchor,.032,.077)
        g.box('Collision',x,(start+end)*.5,foot-.16,.16,end-start,1.291)


def deck_bounds(q):
    # A separate smooth deck. A low bulwark stands behind each visible rail.
    q.slab('Collision',0,0,DECK,9.321,4.193,.249)
    for s in (-1,1):
        q.box('Collision',s*4.623,0,DECK-.239,.244,4.234,1.191)
        q.box('Collision',s*2.776,-2.039,DECK-.24,3.642,.261,1.201)
    q.box('Collision',0,2.023,DECK-.263,9.303,.247,1.186)
    for bx in (2.132,-3.597):
        q.drum('Collision',bx,0,DECK-.139,.341,4.267,n=11)


def tie(f,grip,r,sag):
    """Fasten the line at the nearest true pier post, in vessel space."""
    world=f.pt(*grip)
    x,y,z=min(POSTS,key=lambda a:dist(a,world))
    u,v=x-f.x,y-f.y
    anchor=(u*f.c+v*f.s,v*f.c-u*f.s,z-f.z)
    cord(f,grip,anchor,r,sag,n=16)


def freighter():
    p,q=exposed_pair('GlassCarrier',*shore(*MERCHANT[:2]),SEA,YAW)
    length,w=MERCHANT[3:]
    station=hull(p,length,w,DECK,trim='OakRed',boarding=True)
    # Let floating objects contact the hull under the deck. The trimmed
    # solid stops below the opening, so boarding uses the deck proxy.
    for side in (-1,1):
        for a,b in zip(STATIONS,STATIONS[1:]):
            for j in range(5):
                lo,hi=j*.14,(j+1)*.14
                outline=[station(t,side,h) for t,h in ((a,lo),(b,lo),(b,hi),(a,hi))]
                q.face('Collision',[(x,y,min(DECK-.189,z)) for x,y,z in outline[::(-side)]])
    planking(p,length,w,DECK,False)
    rudders(p,length,w,DECK)
    main,foot,head=spar(p,2.132,DECK,w,1.01)
    mizzen,end,tail=spar(p,-3.597,DECK,w,.688,'Indigo')
    pennant(p,main)
    cord(p,main,(7.3,0.,3.361),.034,.141,n=26)
    cord(p,mizzen,main,.032,.147,n=24)
    cord(p,tail,(-7.166,.18,3.598),.031,.343,n=20)
    cord(p,foot,(6.877,-.573,2.881),.029,.051)
    cord(p,head,(-6.294,1.441,2.516),.025,.279,n=22)
    for s in (-1,1):
        # Moor to the posts on the pier head. Woven fenders lie between.
        tie(p,(s*5.86,-1.289,2.252),.057,.239)
        for x in (s*1.859,s*3.824):
            a=(x,-2.176,2.167)
            b=(x,-2.774,.981)
            cord(p,a,b,.033,.132)
            for j in range(9):
                p.ring('Rope',x,-2.774,.611+j*.063,.168+.051*sin(j*.389),.039,14,6,c=.581)
    coil(p,1.366,.794,DECK+.021,.297,5,72)
    gangplank(p,q)
    deck_bounds(q)
    paired(p,q)


def boats():
    rigging_materials()
    freighter()
    p=vessel('LittleCoaster')
    length,w=COASTER[3:]
    hull(p,length,w,.679,trim='OakBlue')
    planking(p,length,w,.679,False)
    rudders(p,length,w,.679)
    mast,low,high=spar(p,.437,.679,w,.678)
    cord(p,mast,(4.331,0.,1.965),.026,.106,n=20)
    cord(p,high,(-4.326,.213,2.073),.021,.191,n=18)
    coil(p,-.811,-.602,.697,.233,4,-43)
    secure(p,0)
    for j,spec in enumerate(SKIFFS):
        p=vessel('MarketSkiff'+str(j))
        length,w=spec[3:]
        hull(p,length,w,.239,True)
        planking(p,length,w,.239,True)
        coil(p,.271,0,.256,.208,3,113)
        secure(p,j+1)

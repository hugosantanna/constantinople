"""Hand-built below-ground workrooms for the original Daphne play scenario.

These arrangements are entirely conjectural. The enclosing rooms, their
lighting and the floor belong to the level. Coordinates below are metres in
First Hill XY, with z=0 at the supplied floor. Both arguments are Frame.
"""
from math import cos, sin, hypot, pi, tau
from random import Random

from stonework import earcut, np
from mason import signedsweep


def _circle(r,n,a=0.):
    return [(r*cos(a+tau*i/n),r*sin(a+tau*i/n)) for i in range(n)]


def _carve(f,outer,holes,depth,material,vertical=False):
    """Real negative relief. Each channel has a worn lip, throat and bottom.

    The face is triangulated around the outer cut. The two inner contours
    keep a separate bevel even on the narrow end of a winding spiral.
    """
    def xyz(pt,z):
        x,y=pt
        return (x,z,-y) if vertical else (x,y,z)

    holes=[tuple(list(reversed(r)) for r in group) if signedsweep(group[0])<0
           else group for group in holes]
    flat=list(outer)
    ends=[len(flat)]
    for lip,_,_ in holes:
        flat.extend(lip)
        ends.append(len(flat))
    triangles=earcut.triangulate_float64(np.asarray(flat,'f8'),np.asarray(ends,'u4'))
    for tri in triangles.reshape(-1,3):
        f.face(material,[xyz(flat[i],0.) for i in tri])
    for index,(outside,throat,floor) in enumerate(holes):
        cut_depth=depth if isinstance(depth,float) else depth[index]
        for k in range(len(outside)):
            a,b=k-1,k
            # Looking into a channel, the side normals face its interior.
            f.face(material,[xyz(outside[a],0),xyz(outside[b],0),
                             xyz(throat[b],-cut_depth*.23),xyz(throat[a],-cut_depth*.23)],c=.836)
            f.face('HearthDark',[xyz(throat[a],-cut_depth*.23),xyz(throat[b],-cut_depth*.23),
                                 xyz(floor[b],-cut_depth),xyz(floor[a],-cut_depth)],c=.558)
        cut=np.asarray(floor,'f8')
        idx=earcut.triangulate_float64(cut,np.asarray([len(cut)],'u4'))
        for tri in idx.reshape(-1,3):
            f.face('Coal' if cut_depth>.031 else 'HearthDark',
                   [xyz(floor[i],-cut_depth) for i in tri],c=.687)


def _chip(f,rng,m,x,y,z,w,d,h,shade=.87,n=6):
    """Split stone with a sheared top and a stable underside."""
    a=rng.random()*tau
    r=rng.uniform
    slope=r(-.43,.43)
    bottom=[]
    top=[]
    for j in range(n):
        u,v=cos(a+tau*j/n)*r(.79,1.),sin(a+tau*j/n)*r(.79,1.)
        bottom.append((x+u*w,y+v*d,z))
        top.append((x+(u*r(.53,.92)+slope*.35)*w,y+v*d*r(.61,.95),
                    z+h*(.73+.53*slope*u+.11*v)))
    f.face(m,bottom[::-1],shade)
    # A broken stone is flat shaded. Split faces allow the irregularity
    # of the top to catch light from opposite sides of the room.
    for j in range(n):
        f.face(m,[bottom[j-1],bottom[j],top[j],top[j-1]],shade*r(.78,1.02))
        f.face(m,[top[j-1],top[j],(x,y,z+h)],shade*r(.85,1.12))


def _hammer(f,scale):
    p=f.sub(k=scale)
    p.rod('Cedar',(-.238,0,.029),(.217,0,.029),.021,n=10,end=.87)
    p.rod('Cedar',(-.243,0,.029),(-.209,0,.029),.026,n=9,end=.94)
    for i in range(7):
        x=-.196+i*.017
        p.rod('LeatherUmber',(x,0,.029),(x+.015,0,.029),.023,n=9)
    p.box('DullIron',.176,0,0,.071,.11,.061,.009,chip=.27)
    p.box('IronTools',.176,-.072,0,.062,.036,.059,.006)
    p.beam('IronTools',(.176,.046,.031),(.176,.119,.027),.057,.046,end=.48)
    p.box('Bronze',.176,0,.056,.039,.021,.008,.002)


def _anvil(p,q):
    """Squat iron block with a drawn horn held onto a banded timber stump."""
    p.lathe('Cedar',0,0,0,[(0,.348),(.075,.335),(.266,.284),(.538,.267),
                          (.577,.283)],15,smooth=False,warp=.032)
    for z,r in ((.096,.346),(.475,.289)):
        p.drum('DullIron',0,0,z,r,.049,16,top=r-.009,smooth=False)
        for i in range(8):
            x,y=cos(i*tau/8),sin(i*tau/8)
            p.rod('Bronze',((r-.014)*x,(r-.014)*y,z+.025),
                  ((r+.006)*x,(r+.006)*y,z+.025),.013,n=6)
    p.box('DullIron',0,0,.577,.369,.244,.065,.013,chip=.3)
    p.profile('DullIron',[(-.157,.628),(.157,.628),(.076,.689),(.086,.742),
                          (.226,.809),(-.209,.809),(-.086,.735),(-.077,.69)],0,.147)
    for side in (-1,1):
        p.box('IronTools',side*.134,0,.549,.035,.372,.028)
        p.box('IronTools',side*.134,0,.632,.033,.284,.026)
        for k in (-1,1):
            p.rod('IronTools',(side*.134,k*.158,.562),(side*.134,k*.136,.644),.012,n=7)
    p.box('IronTools',0,0,.802,.469,.165,.074,.011,chip=.32)
    p.rod('DullIron',(.212,0,.814),(.288,0,.826),.063,n=9,end=.782)
    p.rod('IronTools',(.288,0,.826),(.464,0,.837),.049,n=9,end=.106)
    _hammer(p.sub(-.013,0,.876,-10),.844)
    q.drum('Collision',0,0,0,.336,.583,10,top=.295)
    q.box('Collision',.042,0,.578,.568,.245,.359)


def _bellows(p,q):
    """Broken leather bellows, one board pulled loose at the hinge."""
    outline=[(-.134,-.532),(.134,-.532),(.268,-.261),(.345,.085),(.291,.336),
             (.169,.433),(.093,.457),(.07,.679),(-.07,.679),(-.093,.457),
             (-.169,.433),(-.291,.336),(-.345,.085),(-.268,-.261)]
    p.floorpoly('Cedar',outline,.046,.046,.683)
    for k in range(4):
        s=.96 if k%2 else 1.
        p.floorpoly('LeatherUmber',[(x*s,y*s) for x,y in outline if y<.48],
                    .073+k*.027,.028,.781+.042*(k%2))
    top=p.sub(.014,.013,0,6.)
    top.floorpoly('Cedar',outline,.192,.04,.741)
    for j in (-1,1):
        top.box('DullIron',0,-.274*j,.192,.44 if j>0 else .562,.042,.016)
        for k in (-1,1):
            top.drum('Bronze',k*.198,-j*.274,.208,.011,.009,7)
    top.drum('DullIron',0,0,.192,.102,.02,11)
    for j in range(6):
        top.box('IronTools',0,-.065+.026*j,.212,.133,.009,.011)
    p.rod('Bronze',(0,-.448,.097),(0,-.781,.075),.076,n=9,end=.34)
    q.box('Collision',0,-.006,0,.659,1.078,.224)


def _spear(p):
    """A chisel cut in the upright beside the ash pit, facing local +Y."""
    border=[(-.258,-.47),(-.191,-.527),(.224,-.527),(.267,-.47),
            (.267,.334),(.23,.468),(.164,.505),(-.244,.505),(-.275,.438)]
    p.profile('HearthChalk',[(x,-y) for x,y in border],-.094,.096,c=.886)
    for i in range(len(border)):
        a,b=border[i-1],border[i]
        p.face('HearthChalk',[(a[0],-.046,-a[1]),(b[0],-.046,-b[1]),
                              (b[0],0,-b[1]),(a[0],0,-a[1])])
    def spear(s):
        blade=[(.012,-.44+.03*(1.-s)),(.078*s,-.272),(.084*s,-.211),
               (.031*s,-.154),(.021*s,.233),(.043*s,.36),(.003,.427-.021*(1.-s))]
        return blade+[(-x,y+.004*sin(64*y)) for x,y in reversed(blade[1:-1])]
    holes=[[spear(s) for s in (1.,.83,.557)]]
    for side in (-1,1):
        def barb(s):
            shape=[(.065,.059),(.159,-.013),(.163,-.117),(.197,-.154),
                   (.191,.015),(.084,.097)]
            return [(side*(.153+(x-.153)*s),.008+(y-.008)*s) for x,y in shape]
        holes.append([barb(s) for s in (1.,.968,.921)])
        def slash(s):
            return [(side*(.124+s*(x-.124)),.214+s*(y-.214))
                    for x,y in [(.083,.164),(.197,.218),(.164,.245),(.074,.204)]]
        holes.append([slash(s) for s in (1.,.84,.595)])
    _carve(p,border,holes,.044,'HearthChalk',True)
    # Iron anchors either side of the incised stone.
    for s in (-1,1):
        for t in (-1,1):
            x,z=s*.184,t*.364
            p.rod('DullIron',(x,-.006,z),(x,.011,z),.018,n=7)
            p.rod('Bronze',(x,.009,z),(x,.015,z),.011,n=6)


def _forge(p,q):
    rng=Random(7)
    r=rng.uniform
    # East hearth. An unburnt jamb carries the mark. Several courses of
    # the opposite jamb have come down onto a cold bed of charcoal.
    h=p.sub(-55.131,334.1,0,90.)
    k=q.sub(-55.131,334.1,0,90.)
    h.box('HearthDark',0,.622,.017,2.977,1.176,.467,.019,c=.651)
    for side in (-1,1):
        for i in range(3):
            h.box('HearthDark',side*1.43,.655,.002+i*.17,.247,1.304,.169,.014,
                  chip=.612,offset=True)
    for j in range(2):
        count=5-j
        w=2.66/count
        for i in range(count):
            x=(i+.5-count*.5)*w
            h.box('HearthChalk',x,1.235,.004+.238*j,w-.01,.237,.234,.014,
                  c=r(.741,.917),chip=.507,offset=True)
    for i in range(4):
        h.box('HearthDark',-.822+i*.548,.721,.478,.547,1.392,.143,.02,
              c=r(.622,.87),chip=.518,offset=True)
    # The rear flue is stoned up. Soot obscures the inner lining.
    for j in range(6):
        n=4 if j%2 else 5
        w=2.884/n
        for i in range(n):
            cp=(i+.5-n*.5)*w
            if j==5 and cp>0.05 or j==4 and cp>.77:
                continue
            h.box('HearthDark',cp,.141,.536+j*.268,w-.003,.301,.272,.017,
                  chip=.732,offset=True,c=.161+.359*abs(cp)+.021*j)
    # Upright behind the face stone on the left.
    h.box('HearthDark',-1.173,.782,.518,.702,.995,1.167,.04,chip=.518)
    h.box('HearthChalk',-1.17,.82,1.664,.769,1.158,.168,.025,chip=.45)
    _spear(h.sub(-1.17,1.362,1.144))
    for j in range(2):
        h.box('HearthDark',1.195,.78,.506+j*.248,.684,1.046,.249,.026,
              chip=.599,offset=True)
    h.box('HearthChalk',1.235,.796,1.004,.783,1.226,.122,.019,chip=.66)
    # Partial voussoirs over the standing jamb. Inner curve framed in char.
    for j in range(4):
        h.arch('HearthDark',0,.736,1.575,.815,1.176-j*.077,.283,
               c=.704+j*.037,n=3,start=142+j*9.5,span=9.35)
    h.box('HearthDark',-1.223,.676,1.828,.557,1.136,.282,.024,chip=.71)
    h.box('HearthChalk',-1.269,.491,2.109,.476,.83,.141,.019,chip=.68)
    # Crushed coals, a slight ash tide and tongs lying across the lip.
    h.box('Coal',.032,.775,.604,1.593,.871,.048,.018,chip=.52)
    for _ in range(74):
        x,y=r(-.709,.741),r(.426,1.102)
        _chip(h,rng,'Coal' if rng.random()>.143 else 'HearthDark',x,y,.642,
              r(.052,.139),r(.06,.127),r(.049,.192),r(.571,.982),5)
    for s in (-1,1):
        h.rod('DullIron',(-.148,1.247+s*.06,.64),(.422,1.244,.649),.013,n=6)
        h.rod('IronTools',(.422,1.244,.649),(.535,1.24-s*.052,.648),.019,n=6)
        h.rod('IronTools',(.535,1.24-s*.052,.648),(.633,1.24-s*.026,.646),.016,n=6)
    h.drum('Bronze',.422,1.244,.634,.024,.042,7)
    k.box('Collision',0,.685,0,3.04,1.348,.632)
    k.box('Collision',0,.156,.529,2.833,.315,1.586)
    k.box('Collision',-1.161,.73,.207,.77,1.277,1.963)
    k.box('Collision',1.209,.737,.312,.795,1.205,.82)
    # A tilted wedge, a broken lintel and a few sherds below the right end.
    for x,y,a,w,d,t in [(1.463,1.874,14,.793,.561,.378),(.862,1.761,-9,.39,.54,.312),
                        (1.901,1.107,-10,.535,.877,.315),(1.975,2.394,17,.659,.485,.24)]:
        h.sub(x,y,0,a).box('HearthChalk',0,0,0,w,d,t,.068,chip=.85,c=.86,offset=True)
        k.sub(x,y,0,a).box('Collision',0,0,0,w,d,t)
    h.beam('HearthDark',(1.187,1.321,1.171),(1.442,1.911,.471),.349,.289,c=.766)
    for _ in range(52):
        a=r(-.75,1.35)
        x,y=1.078+cos(a)*r(.66,1.332),1.693+sin(a)*r(.611,1.178)
        size=r(.035,.136)
        _chip(h,rng,'HearthDark',x,y,0,size,size*.883,size*.629,r(.61,.913))
    for x,y,z in ((.273,.631,.771),(-.592,.509,.746),(-.169,.873,.731)):
        h.rod('Coal',(x,y,z),(x+.329,y+.112,z+.039),.058,n=7,end=.785)
        h.rod('HearthDark',(x+.307,y+.105,z+.037),(x+.348,y+.119,z+.042),.043,n=7,c=.83)
    # Separate large tools keep believable space for a smith beside the fire.
    _anvil(h.sub(.37,3.049,0,14.),k.sub(.37,3.049,0,14.))
    _bellows(h.sub(-2.48,1.089,0,64.),k.sub(-2.48,1.089,0,64.))
    _hammer(h.sub(-1.585,1.93,0,52.),1.36)
    for _ in range(36):
        x,y=r(-1.144,1.082),r(1.444,2.633)
        size=r(.019,.078)
        _chip(h,rng,'Coal',x,y,0,size,size*.756,size*.742,r(.694,.978),5)
    for i in range(2):
        h.box('DullIron',-1.911+i*.211,.799,0,.115,.733,.064,.006,grain=2)
    # The ash bed breaks up into clinker and black splinters on the flags.
    for i in range(37):
        x,y=r(-1.14,.817),r(1.353,1.715)
        _chip(h,rng,'HearthDark' if i%3 else 'Coal',x,y,0,r(.104,.261),
              r(.052,.154),r(.023,.108),r(.517,.967),6)
    for j in range(20):
        x,y=r(.724,1.962),r(2.196,2.815)
        scale=r(.062,.171)
        _chip(h,rng,'HearthDark',x,y,0,scale,.66*scale,.593*scale,r(.497,.913),6)
    for i in range(10):
        # Roughly squared, unburnt ends beside the tongs.
        x,y=r(-1.132,-.228),r(1.413,2.26)
        h.sub(x,y,0,r(-23.,42.)).box('Coal',0,0,.001,r(.153,.261),r(.039,.094),
                                      r(.027,.049),.008,chip=.728,offset=True)


# Cobalt fissures run through a darker mass. Different values on individual
# faces make the ore legible under warm lamps without an emissive texture.
_ORE=((13,58,214,255),(9,97,233,255),(16,126,255,255),(18,76,218,255))
_ICE=((42,166,255,255),(77,195,255,255),(121,212,249,255),(44,125,242,255))


def _crystal(p,rng,origin,direction,r):
    from mason import unit,cross
    x,y,z=origin
    dx,dy,dz=direction
    axis=unit(direction)
    u=unit(cross(axis,(1.,0.,0.)))
    v=cross(axis,u)
    sides=rng.choice((5,6))
    turn=rng.random()*tau
    start=[]
    end=[]
    for i in range(sides):
        a=turn+i*tau/sides
        w=tuple((s*cos(a)+t*sin(a))*r for s,t in zip(u,v))
        l=rng.uniform(.58,.827)
        root=tuple(b+j*.793 for b,j in zip(origin,w))
        start.append(root if z>.011 else (root[0],root[1],0.))
        end.append(tuple(b+j+d*l for b,j,d in zip(origin,w,direction)))
    tip=(x+dx,y+dy,z+dz)
    for j in range(sides):
        p.face('Chalk',[start[j-1],start[j],end[j],end[j-1]],c=rng.choice(_ORE))
        p.face('DaphneCrystal',[end[j-1],end[j],tip],c=rng.choice(_ICE))


def _matrix(p,rng,x,z,rad,relief,colour):
    """Broken, plate-like mineral crust. The back meets the wall."""
    r=rng.uniform
    a=tau*rng.random()
    f='SaltGrey'
    bottom=[]
    top=[]
    if colour==1:
        c=(r(.57,.76),r(.686,.794),r(.803,.912))
        tone=tuple(int(v*255) for v in c)+(255,)
    elif colour==2:
        f='Chalk'
        tone=rng.choice(_ORE)
    else:
        tone=r(.38,.849)
    dy=r(-.629,.389)
    shape=r(.368,.993)
    for i in range(6):
        u,v=rad*cos(a+tau*i/6),rad*sin(a+tau*i/6)
        y=v*shape+u*dy
        bottom.append((x+u,-.007,z+y))
        shrink=r(.41,.895)
        top.append((x+u*shrink,relief*r(.599,.856),z+y*shrink))
    for i in range(6):
        p.face(f,[bottom[i],bottom[i-1],top[i-1],top[i]],c=tone)
        p.face(f,[top[i],top[i-1],(x,relief,z)],c=tone)


def _vein(p,q,rng,path):
    """Cut a tapered mineral vein into the wall face, shattering its edge."""
    r=rng.uniform
    points=[]
    for (x,z,w),(u,v,h) in zip(path,path[1:]):
        n=max(1,round(hypot(u-x,v-z)/.145))
        for k in range(n):
            t=k/n
            points.append((x+(u-x)*t+(r(-.039,.039) if k else 0.),
                           z+(v-z)*t+(r(-.047,.047) if k else 0.),
                           (w+(h-w)*t)*r(.613,1.159)))
    points.append(path[-1])
    sections=[]
    for i,(x,z,w) in enumerate(points):
        a,b,_=points[max(0,i-1)]
        c,d,_=points[min(i+1,len(points)-1)]
        delta=max(.0001,hypot(c-a,d-b))
        dx,dz=(b-d)/delta,(c-a)/delta
        if (i==0 or i==len(points)-1) and w>.06:
            dx,dz=0.,1.
        # The dark matrix below each fracture also anchors the raised facets.
        section=[]
        for dist,out in ((-1.,-.007),(-.694,.187),(-.381,.304),(-.156,.478),
                         (0.,.379),(.161,.465),(.316,.391),(.677,.196),(1.,-.007)):
            t=dist*w*r(.684,1.316)
            y=out*w*r(.529,1.39) if out>0 else out
            section.append((x+t*dx,y,z+t*dz))
        sections.append(section)
        if w>.039 and 0<i<len(points)-1:
            # Fragments interrupt the strata. Large clusters at changes in
            # direction sit among tiny branching threads of the same ore.
            for j in range(rng.choice((1,2,4,5))):
                a=w*r(-1.48,1.482)
                u,v=x+dx*a,z+dz*a
                if min(v,2.27-v)<.083:
                    continue
                rad=min(w*r(.189,.694),.78*min(v,2.27-v))
                if x>200. and u-rad<311.51 or x<0. and u+rad>-48.012:
                    continue
                grade=rng.choices((0,1,2),(5,4,2))[0]
                _matrix(p,rng,u,v,rad,r(.311,.645)*rad,grade)
        if w>.164 and i%3==1:
            count=rng.randint(5,11)
            for _ in range(count):
                u=x+dx*w*r(-.376,.389)
                v=z+dz*w*r(-.416,.348)
                _crystal(p,rng,(u,w*.171,v),
                         (w*r(-.507,.502),w*r(.328,1.037),w*r(-.251,.789)),
                         w*r(.053,.239))
            if w>.225:
                q.box('Collision',x,.548*w,max(0.,z-.41*w),w*1.054,1.081*w,.966*w)
    for l,t in zip(sections,sections[1:]):
        for i in range(8):
            for patch in ([l[i],l[i+1],t[i+1]],[t[i+1],t[i],l[i]]):
                if i in (0,7):
                    m='HearthDark';c=r(.471,.941)
                elif i in (1,6) or rng.random()<.256:
                    m='SaltGrey';c=rng.choice(((61,104,131,255),(55,73,97,255),
                                              (109,133,134,255),(101,106,119,255)))
                elif i in (3,4) and rng.random()<.305:
                    m='DaphneCrystal';c=rng.choice(_ICE)
                else:
                    m='Chalk';c=rng.choice(_ORE)
                p.face(m,patch,c=c)


def _salt_tray(p,rng,size,load):
    """A shallow beaten-brass pan with side loops and a rolled rim."""
    f=p.sub(k=size)
    f.lathe('Bronze',0,0,0,[(0,.123),(.012,.167),(.043,.209),(.072,.223),
                            (.075,.21),(.049,.198),(.024,.147)],24,warp=.017)
    f.ring('BronzeEdge',0,0,.075,.219,.005,24,5)
    for side in (-1,1):
        f.ring('Bronze',side*.216,0,.062,.071,.008,12,5,
               a=90 if side<0 else -90,span=180.)
        for t in (-1,1):
            f.rod('Bronze',(side*.188,.071*t,.062),(side*.223,.071*t,.062),.013,n=6)
    if not load:
        return
    f.lathe('SaltGrey',0,0,.022,[(0,.156),(.023,.176),(.047,.112),(.097,.032)],
            12,warp=.072,smooth=False)
    for _ in range(24):
        a=rng.random()*tau
        r=rng.uniform(.03,.139)
        u,v=cos(a)*r,sin(a)*r
        size=rng.uniform(.01,.029)
        if load==2 and rng.random()<.68:
            _crystal(f,rng,(u,v,.096-.452*r),(size*.27,size*.59,size*2.695),size)
        else:
            _chip(f,rng,'Chalk',u,v,.115-.561*r,size,size*.872,size*.76,1.,5)


def _stool(p,q):
    for j in range(3):
        x,y=cos(tau*j/3),sin(tau*j/3)
        p.rod('Cedar',(x*.242,y*.242,.009),(x*.131,y*.131,.471),.037,n=8,end=.886)
        p.rod('Cedar',(x*.201,y*.201,.169),
              (.201*cos(tau*(j+1)/3),.201*sin(tau*(j+1)/3),.169),.019,n=7)
    p.drum('Cedar',0,0,.431,.219,.076,14,top=.229,b=.014,smooth=False)
    for x,y in _circle(.132,3):
        p.drum('DullIron',x,y,.504,.015,.005,7)
    q.drum('Collision',0,0,0,.252,.51,9,top=.225)


def _assay(p,q,rng):
    for s in (-1,1):
        for k in (-1,1):
            p.beam('Cedar',(s*.692,k*.365,.012),(s*.656,k*.268,.814),
                   .099,.104,end=.952)
        p.box('Cedar',s*.665,0,.593,.139,.745,.201,.019,grain=2,chip=.418)
        p.box('Cedar',s*.694,0,.166,.079,.73,.093,.008,grain=2)
        p.box('Cedar',0,s*.307,.635,1.497,.063,.16,.011,grain=1)
        for k in (-1,1):
            p.rod('IronTools',(k*.632,s*.329,.713),(k*.632,s*.357,.713),.014,n=6)
    p.box('Cedar',0,0,.216,1.647,.079,.123,.013,c=.731,grain=1)
    for j in range(4):
        y=(j-1.5)*.224
        p.box('Cedar',0,y,.798,1.873,.221,.074,.009,chip=.7,offset=True,grain=1)
        for k in (-1,1):
            p.drum('DullIron',k*.666,y,.87,.013,.006,7)
    q.box('Collision',0,0,0,1.872,.887,.88)
    _salt_tray(p.sub(-.533,.061,.872,-7.),rng,1.,1)
    _salt_tray(p.sub(.141,-.112,.872,8.),rng,1.157,2)
    _salt_tray(p.sub(.634,.11,.872,-75.),rng,.821,0)
    # A spatula and a tiny sample row, interrupted halfway along the bench.
    p.rod('Cedar',(.003,.32,.884),(.333,.215,.886),.016,n=8,end=.693)
    p.rod('Bronze',(.319,.222,.886),(.37,.203,.886),.017,n=7)
    p.sub(.404,.19,.872,-17).box('BronzeEdge',0,0,.002,.087,.051,.013,.006)
    for j in range(7):
        _crystal(p,rng,(-.294+.038*j,-.351+.012*sin(j),.872),
                 (.013,.059,.037+.017*sin(j)),.017)
    # Trace the intensely blue ore from the wall to a crushing cup.
    cup=p.sub(-.752,-.26,.872)
    cup.lathe('HearthDark',0,0,0,[(0,.073),(.022,.093),(.119,.126),(.153,.124),
                                 (.157,.105),(.123,.097),(.054,.067)],14,warp=.024)
    cup.ring('Bronze',0,0,.098,.119,.006,16,5)
    cup.drum('Chalk',0,0,.052,.069,.028,13,c=(22,74,178,255),top=.081)
    cup.rod('HearthChalk',(-.019,0,.101),(.161,-.059,.234),.038,n=9,end=.72)
    cup.rod('Bronze',(.134,-.051,.214),(.157,-.058,.231),.032,n=8,end=.904)
    chips=Random(148)
    for j in range(16):
        a=chips.uniform(-.103,.111)
        size=chips.uniform(.006,.017)
        _chip(p,chips,'Chalk',-.327+a,.319+chips.uniform(-.057,.059),.872,
              size,size*.842,size*.699,1.,5)
    for x,y,turn in ((-1.301,.019,21.),(.387,1.074,72.),(1.224,.512,37.)):
        _stool(p.sub(x,y,0,turn),q.sub(x,y,0,turn))


def _assay_room(p,q):
    rng=Random(117)
    _assay(p.sub(-54.97,313.69,0,-8.),q.sub(-54.97,313.69,0,-8.),rng)
    north=(
        [(-59.91,.363,.013),(-58.53,.85,.173),(-57.27,1.71,.242),(-56.7,1.493,.101),
         (-55.37,1.763,.298),(-54.03,1.387,.116),(-53.321,.627,.249),
         (-51.452,.39,.147),(-50.287,1.141,.331),(-48.003,1.211,.112)],
        [(-58.57,.86,.143),(-58.11,1.582,.12),(-58.241,2.177,.012)],
        [(-55.347,1.76,.165),(-54.426,1.986,.119),(-53.454,2.144,.016)],
        [(-53.309,.674,.139),(-52.678,1.271,.171),(-52.179,1.487,.093),
         (-51.639,1.916,.012)],
        [(-50.18,1.177,.16),(-49.537,1.824,.123),(-48.953,1.986,.006)])
    east=(
        [(311.501,1.211,.112),(312.798,.817,.198),(313.775,1.384,.324),
         (315.32,1.643,.154),(316.461,.529,.353),(317.694,.841,.152),
         (318.733,1.801,.273),(319.878,1.994,.011)],
        [(313.71,1.371,.149),(313.22,1.727,.115),(312.748,2.11,.015)],
        [(315.31,1.645,.106),(316.24,1.953,.132),(317.281,2.161,.013)],
        [(317.696,.854,.164),(318.541,.578,.125),(319.971,.318,.011)])
    for pos,paths in [((0.,311.508,0.,0.),north),((-48.008,0.,0.,90.),east)]:
        for path in paths:
            _vein(p.sub(*pos),q.sub(*pos),rng,path)
    # Fresh pale crust and loose shards beneath two of the wall seams.
    for x,y in ((-50.49,311.843),(-48.398,316.382)):
        for j in range(42):
            s=rng.uniform(.018,.084)
            u,v=x+rng.uniform(-.325,.262),y+rng.uniform(-.195,.381)
            if j%4:
                _chip(p,rng,'SaltGrey',u,v,0,s,s*.734,s*.629,1.)
            else:
                _crystal(p,rng,(u,v,.006),(s*.593,s*.285,s*1.467),s*.514)


def _spiral(rng):
    """Concentric chisel passes follow a single deteriorated cut."""
    edges=[[[],[]] for _ in range(3)]
    for i in range(183):
        t=i/182.
        a=-.869+tau*2.611*t
        r=.133+.552*t+.0032*sin(13*a)+.0021*sin(2.7*a)
        width=.029+.023*t
        for j,sign in enumerate((-1,1)):
            chip=rng.uniform(-.003,.005)+(.012 if rng.random()<.072 else 0.)
            for pair,worn in zip(edges,(1.,.741,.39)):
                d=r+sign*(width+chip)*worn
                pair[j].append((cos(a)*d,sin(a)*d))
    return [left+right[::-1] for left,right in edges]


def _dial(p,rng):
    # The centre is recessed into a worked stone. Outer teeth rise above
    # the circular face. A few are missing on the fractured west side.
    cuts=[_spiral(rng)]
    depths=[.069]
    # Small areas have spalled away between turns. Keep the path continuous
    # and leave the exposed surface almost entirely unadorned.
    for t,long in ((.057,.029),(.149,.058),(.167,.022),(.309,.034),(.422,.045),
                   (.523,.063),(.538,.024),(.542,.018),(.599,.033)):
        a=-.869+tau*2.611*t
        r=.133+.552*t+.1057
        flank=[]
        for i in range(6):
            b=tau*i/6
            flank.append((.017*cos(b)*rng.uniform(.37,1.42),long*sin(b)*rng.uniform(.65,1.)))
        def pit(scale):
            return [((r+s*scale)*cos(a)-v*scale*sin(a),(r+s*scale)*sin(a)+v*scale*cos(a))
                    for s,v in flank]
        cuts.append([pit(k) for k in (1.,.827,.479)])
        depths.append(rng.uniform(.005,.015))
    _carve(p,_circle(.77,64),cuts,depths,'HearthChalk')
    p.lathe('HearthChalk',0,0,0,[(-.119,.815),(-.028,.811),(.003,.795),
                                  (.003,.776),(0.,.77)],64,caps=False)
    p.ring('Bronze',0,0,.008,.794,.008,56,5)
    p.drum('DullIron',0,0,-.003,.087,.021,14,b=.006)
    p.lathe('Bronze',0,0,.015,[(0,.078),(.023,.066),(.041,.048),(.061,.048)],16)
    p.drum('BronzeEdge',0,0,.072,.063,.011,18,top=.055)
    p.lathe('Black',0,0,.083,[(0,.044),(.018,.038),(.027,.026),(.031,.012)],
            10,smooth=False)
    # The interrupted graduated wheel and its clamps.
    # Keep the backing annular. A solid disc would fill the lower half
    # of the chisel cut and ruin the moving shadow cast by the lip.
    p.lathe('DullIron',0,0,0,[(-.109,.816),(-.109,1.061),(-.092,1.097),
                             (-.049,1.103),(-.031,1.081),(-.031,.799)],
            36,caps=False)
    for k in range(12):
        if k==5:
            continue
        f=p.sub(a=30*k+6.)
        h=-.018+rng.uniform(0.,.006)
        f.lathe('Bronze',0,0,0,[(-.037,.805),(-.037,1.043),(h+.011,1.039),
                                (h+.016,1.026),(h+.016,.829),(h,.805)],
                8,smooth=False,caps=False,span=28.3,a=.85,c=.73 if k%3 else .909)
        for v in (.85,29.15):
            edge=f.sub(a=v)
            edge.box('DullIron',.925,0,-.036,.232,.024,.038,.004)
        for j in range(1,6):
            u=f.sub(a=j*5.)
            long=j==3
            u.box('BronzeEdge' if long else 'HearthDark',.914 if long else .89,0,
                  h+.015,.143 if long else .092,.019 if long else .012,.007)
        for v in (5.,25.):
            f.sub(a=v).drum('DullIron',.993,0,h+.014,.019,.013,7,top=.014)
        if k in (1,4,7,10):
            latch=f.sub(a=15.)
            latch.box('DullIron',1.033,0,-.073,.178,.116,.112,.018,chip=.34)
            latch.box('BronzeEdge',1.045,0,.039,.124,.065,.008,.003)
            latch.drum('Bronze',1.014,0,.046,.04,.058,10,top=.025,b=.007)
    # A sight pin on a low swinging arm. Its nose sits just over the cut.
    lever=p.sub(a=171.)
    lever.box('Bronze',.963,0,-.03,.224,.193,.08,.017)
    lever.drum('IronTools',.968,0,.041,.074,.047,14,b=.008)
    lever.floorpoly('Bronze',[(.606,-.007),(.701,-.047),(.843,-.029),(.967,-.064),
                              (1.017,-.025),(1.017,.025),(.967,.064),(.843,.029),
                              (.701,.047),(.606,.007)],.111,.028)
    lever.rod('BronzeEdge',(.674,0,.112),(.973,0,.112),.008,n=7)
    lever.rod('IronTools',(.674,0,.131),(.674,0,.018),.013,n=8,end=.37)
    lever.drum('IronTools',.967,0,.109,.047,.044,9,b=.006)
    # The small sight aperture is a complete ring in a vertical plane.
    lever.arch('Bronze',.969,0,.215,.067,.038,.021,n=22,span=360.)
    lever.rod('BronzeEdge',(.902,0,.215),(1.037,0,.215),.004,n=6)
    lever.rod('BronzeEdge',(.969,0,.148),(.969,0,.282),.004,n=6)


def _calibrator(p,q):
    rng=Random(53)
    p=p.sub(-35.,312.14)
    q=q.sub(-35.,312.14)
    # Low, stepped polygonal plinth with deep shadow between the legs.
    p.drum('HearthDark',0,0,0,1.071,.118,12,top=1.048,b=.022,smooth=False,a=15.)
    p.drum('HearthChalk',0,0,.117,.951,.083,12,top=.894,b=.017,smooth=False,a=15.)
    p.drum('Black',0,0,.192,.669,.417,12,top=.537,smooth=False,a=15.)
    for j in range(6):
        f=p.sub(a=30.+j*60.)
        f.profile('HearthChalk',[(.478,.198),(.836,.198),(.789,.273),(.714,.328),
                                 (.71,.456),(.881,.599),(.888,.633),(.47,.628)],
                  0,.242,c=.957)
        f.box('DullIron',.717,0,.309,.044,.135,.168,.007)
        f.rod('Bronze',(.716,0,.398),(.762,0,.398),.057,n=8)
        f.rod('Black',(.754,0,.398),(.774,0,.398),.036,n=7)
        for side in (-1,1):
            f.beam('Bronze',(.797,.114*side,.248),(.729,.114*side,.333),.027,.025)
    p.drum('Black',0,0,.578,.941,.091,12,top=1.032,b=.015,smooth=False,a=15.)
    p.ring('Bronze',0,0,.646,1.007,.019,36,6)
    p.lathe('HearthChalk',0,0,.667,[(0,1.039),(.047,1.143),(.194,1.143),
                                    (.227,1.097)],24,smooth=False,a=7.5)
    for k in range(24):
        f=p.sub(a=k*15.)
        if k%3:
            f.box('Bronze',1.137,0,.739,.015,.098,.083,.006)
            f.rod('HearthDark',(1.138,0,.779),(1.158,0,.779),.032,n=5)
        else:
            # Deep keys clasp the ring to the stone shell.
            f.box('DullIron',1.117,0,.655,.112,.129,.254,.016,chip=.417)
            for z in (.702,.856):
                f.rod('Bronze',(1.166,0,z),(1.188,0,z),.023,n=7)
    _dial(p.sub(0.,0.,.991),rng)
    q.drum('Collision',0,0,0,1.073,.209,12,top=.948,smooth=False,a=15.)
    q.drum('Collision',0,0,.192,.811,.426,12,top=.85,smooth=False,a=15.)
    q.drum('Collision',0,0,.568,.963,.099,18,top=1.039,smooth=False)
    q.drum('Collision',0,0,.667,1.14,.326,24,top=1.16,smooth=False)
    q.sub(a=171.).box('Collision',.871,0,.983,.437,.146,.309)


def dress(p,q):
    """Add art to p and player collision to q. Caller owns the two meshes."""
    _forge(p,q)
    _assay_room(p,q)
    _calibrator(p,q)

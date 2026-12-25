"""Working bakery at the end of the eastern portico.

The layout is a conjectural shop. All stations, hand tools and food use
one floor datum with the skeletal poses in bakers.py. +Y points outdoors.
"""
from trades import *
from bread import LOT,WIDTH,DEPTH,BOARD,COUNTER,PEOPLE,OVEN,stock as bread_stock
from street import streetFrame
from lanes import yardframe
from avenue import pier,cook_lamps
from dwellings import roof,roof_tiles
from house import wood_window
from occupied import mark
import mese_light
import mese_bread,mese_wares

def bake_shell(a,b):
    import mese_shell,mese_masonry
    W=WIDTH;D=DEPTH;top=3.611;h=7.241
    # Package 2a: the flags, joists, girders and braces below still run in
    # place but draw into a sink sharing this piece's random generator, so
    # every later draw is unchanged; mese_shell.shell rebuilds them.
    hidden=mese_shell.sink(a)
    a.slab('Ash',0,-.5*D+.042,-.02,W,D+.099,.513,c=.621)
    b.slab('Collision',0,-.5*D+.042,.0,W,D+.169,.38)
    # Individual hearth flags. The collision surface is continuous.
    for j in range(14):
        y=(.5+j)*D/14
        step=W/14
        edges=[-W/2]+[-W*.5+(i-.467*(j%2))*step for i in range(1,14+j%2)]+[W/2]
        for x0,x1 in zip(edges,edges[1:]):
            v=a.rng.uniform(.651,.862)
            m=a.rng.choice(['HearthDark','HearthFlag','HearthFlag','HearthChalk','HearthFlag'])
            hidden.slab(m,(x0+x1)/2,-y,a.rng.uniform(-.002,.001),x1-x0-.005,D/14-.006,.126,.009,c=v,offset=True,chip=1.296)
    # Package 2b: the threshold slabs keep their place, stone and draws; their
    # upper faces are laid by mese_front.threshold with meal painted on them.
    import mese_front
    sills=mese_front.slab_tops(a)
    for i in range(8):
        x=W*((i+.5)/8-.5)
        sills.slab(mese_front.SLAB,x,.101,-.007,W/8-.007,.428,.287,.019,c=.746,chip=1.)
    b.slab('Collision',0,.1,-.008,W,.424,.283)
    def return_wall(p,q,w,windows):
        # Storey wall with functional barred windows and bright reveals.
        last=-w/2
        for x,d,z,head in windows+[(w/2,.0,.0,.0)]:
            l=x-d*.5;r=x+d*.5
            if l>last:
                # Package 4: the wall without windows opens for the lamp niche.
                p.box('ShopPlaster',.5*(last+l),-.212,-.15,l-last,.429,top+.154,c=.893,omit=() if windows else (2,))
                if not windows:mese_light.wall_face(p,last,l,-.15,top+.004)
            last=r
            if not d:break
            p.box('OldBrick',x,-.212,-.151,d,.427,z+.151,c=.777)
            p.box('ShopPlaster',x,-.212,head,d,.428,top-head+.07,c=.813)
            # Final round: the sill runs into the sink; mese_shop_stone.sills lays a worn one.
            mese_shell.sink(p).box('Bedrock',x,-.213,z-.146,d+.321,.623,.164,.019,c=.811,chip=.89)
            p.box('Pine',x,-.193,head-.023,d+.497,.496,.171,.012,c=.679,grain=1)
            for s in (-1,1):p.box('Wood',x+s*(d*.5-.016),-.134,z,.107,.333,head-z,.008,c=.673,grain=3)
            # Package 2b: the round iron bars and rail run into a sink;
            # mese_front sets a wooden lattice in the opening.
            bars=mese_shell.sink(p)
            for i in range(1,9):
                u=x+d*(i/9-.5)
                bars.rod('Iron',(u,-.187,z),(u,-.187,head),.014,n=8,c=.793)
            bars.rod('Iron',(x-d*.5,-.194,z+.49),(x+d*.5,-.194,z+.49),.021,n=9)
            p.arch('ArchBrick',x,.034,head+.127,d*.49,.112,.137,.79,21,rise=.197)
        q.box('Collision',0,-.206,-.103,w,.418,h+.107)
        p.box('Rubble',0,-.218,-.127,w,.536,.529,.017,c=.691,chip=1.061)
        p.box('Limestone',0,-.22,.384,w,.562,.092,.009,c=.787)
        p.box('Reddle',0,-.447,.476,w,.048,.457,c=.77)
        # Fillet in dark red ochre (was cinnabar, a costly pigment).
        p.box('Reddle',0,-.452,.953,w,.051,.036,c=.45)
        p.box('Wood',0,-.421,3.176,w,.215,.276,.019,c=.673,grain=1)
    for s in (-1,1):
        e=(W*s*.5,-D*.5,0.,-90*s)
        return_wall(a.sub(*e),b.sub(*e),D,[(-.791,1.947,1.183,2.576),(2.006,1.243,1.607,2.63)] if s<0 else [])
    e=(0.,-D,0.,180.)
    return_wall(a.sub(*e),b.sub(*e),W,[(-3.698,1.793,1.183,2.54),(3.441,2.013,1.29,2.672)])
    points=[-W*.5+.283,-1.409,1.653,W*.5-.283]
    for j,x in enumerate(points):
        edge=j in (0,3)
        mese_shell.pier(a,b,x,0.,2.286,.578 if edge else .397,8 if edge else 7,edge)
        if not j:continue
        span=x-points[j-1];u=x-.5*span;rad=.5*span-.177
        rise=.661 if j!=2 else .792
        # Final round: spandrel and mortar ring open 2 cm wider, behind the bricks that
        # mese_shop_stone.soffit lays on the underside (no draws in either).
        import mese_shop_stone
        g=mese_shop_stone.HIDDEN
        a.spandrel('OldBrick',u,-.219,2.279,rad+g+.004,.54,3.434,29,.742,rise+g+.004)
        a.arch('Mortar',u,-.196,2.28,rad+g,.628,.276,.823,31,rise=rise+g)
        # Package C: the 29 thick blocks run into the sink (same draws);
        # mese_masonry lays the ring in thin bricks with wide joints.
        hidden.voussoirs('ArchBrick',u,-.208,2.28,rad,.702,.259,29,'Limestone',7,.834,rise,.013)
        mese_masonry.street_arch(a,u,rad,rise,j)
        mese_shop_stone.soffit(a,u,rad,rise,j)
        # Package C: the smooth stone moulding round each arch is left out (no draws).
        for side in [-1,1]:
            # Package C: flush with the spandrel (it stood 8.5 mm behind it, which drew a
            # dark line over each pier).
            a.box('OldBrick',u+side*(rad+.091),-.219,2.333,.188,.54,1.062,c=.742)
            # Turned-back shop leaves at the two outer piers.
            if (side<0 and j==1) or (side>0 and j==3):
                # Package C: the right one stood through the flour sack behind it.
                p=mese_masonry.right_leaf(a) if side>0 else a.sub(u+side*(rad-.167),-.348,.068,side*83.)
                for k in range(6):p.box('Wood',(k+.5)*.135*-side,.0,0,.133,.066,2.092,.009,c=.639,grain=3)
                for z in (.224,1.036,1.864):
                    p.box('Cedar',-side*.402,0,z,.772,.099,.109,.009,c=.846,grain=1)
                    for k in range(5):p.rod('Iron',(-side*(.088+.15*k),.067,z+.056),(-side*(.088+.15*k),-.066,z+.056),.011,n=8)
    a.box('Bedrock',0,-.187,3.378,W+.045,.654,.141,.014,c=.833)
    a.box('Wood',0,-.157,3.496,W+.022,.655,.169,.011,c=.786,grain=1)
    a.mesh.flush()
    # Floor joists bear on two transverse girders.
    for j in range(17):
        x=W*((j+.5)/17-.5)
        hidden.box('Wood',x,-D*.5,3.339,.162,D-.247,.216,.012,c=.71,grain=2,offset=True)
    for y in (-3.162,-6.032):
        hidden.box('Cedar',0,y,3.099,W-.618,.268,.273,.019,c=.624,grain=1)
        for s in (-1,1):hidden.beam('Wood',(s*4.992,y,2.495),(s*4.157,y,3.185),.146,.163,.748)
    a.box('FloorBoard',0,-D*.5,3.547,W-.052,D-.02,.134,c=.817)
    # Package 2b: the solid upper block runs into the sink; mese_front.loft
    # sets it up again, face for face, with an opening for the loading door.
    hidden.box('ShopPlaster',0,-D*.5,3.646,W,D,h-3.646,c=.845)
    for x,y,angle,w,count in [(0,0,0,W,5),(0,-D,180,W,4),(-W/2,-D*.5,90,D,3)]:
        t=a.sub(x,y,0,angle)
        # Package 2b: the storey is a store loft, not a home. The twelve
        # domestic windows run into the sink, so their random draws stay in
        # order; mese_front.loft adds the loading door, hoist and vents.
        for j in range(count):
            wood_window(hidden.sub(x,y,0,angle),w*((j+.5)/count-.5),.0,4.156,.879,1.253,j%3,(j+1)%3)
        for z in [3.654,6.916]:
            t.box('OldBrick',0,.036,z,w,.128,.168,c=.752)
            t.box('Limestone',0,.074,z+.166,w+.039,.118,.067,.009,c=.788)
    roof_tiles()
    roof(dict(width=W,depth=D,stage=False,kind='hip',eaves=[.361,.045,.407,.329],party=[1]),a.sub(z=h),'ShopPlaster',random.Random(467713))
    a.mesh.flush()


def splitwood(f,x,y,z,length,r,theta=0.,black=False):
    p=f.sub(x,y,z,theta)
    n=8
    c=p.rng.uniform(.591,.891)
    p.rod('Char' if black else 'Bark',(-length*.5,.0,0.),(length*.5,.0,0.),r,c,n=n,end=.908)
    for s in (-1,1):
        p.rod('Coal' if black else 'Pine',(length*.491*s,.0,0.),((length*.5+.003)*s,.0,0.),r*(.886 if s<0 else .799),c,n=n)
        if not black:
            for j in range(2):
                a=p.rng.uniform(-pi,pi)
                p.rod('Bark',((length*.5+.004)*s,0.,0.),((length*.5+.004)*s,.67*r*sin(a),.67*r*cos(a)),r*.031,.39,5)
    if black:
        for j in range(19):
            x=p.rng.uniform(-.48,.48)*length
            angle=p.rng.uniform(0.,pi)
            y=.926*r*cos(angle);z=.939*r*sin(angle)
            p.rod('HotCinder' if j%4 else 'Flame',(x,y,z),(x+.057,y-.007,z+.004),p.rng.uniform(.0017,.0064),c=p.rng.uniform(.701,1.),n=5,end=.508)
def bread_oven(a,b,neck=0.):
    x0,y0,h=OVEN
    f=a.sub(x0,y0);g=b.sub(x0,y0)
    # Roman-type raised hearth, with a storage arch in the substructure.
    W=3.376;r=.807
    p=f.sub(0,-.758)
    g.box('Collision',0,-.768,-.04,W,1.999,2.566)
    g.box('Collision',0,.326,-.053,W+.068,.416,.963)
    p.box('Rubble',0,0,-.146,W+.099,1.949,.268,.024,c=.642,chip=1.04)
    p.box('Char',0,-.422,.073,W-.067,1.047,.718,.019,c=.317)
    for s in [-1,1]:
        p.box('OldBrick',s*1.208,0,.047,.96,1.91,.766,c=.632)
        p.box('Limestone',s*1.23,.891,.113,.881,.247,.656,.029,c=.743,chip=1.272)
    f.spandrel('Rubble',0,-.207,.371,.772,.821,.811,24,.611,rise=.254)
    f.voussoirs('PaleBrick',0,.164,.367,.759,.267,.139,19,'ArchBrick',5,.766,.256)
    for j in range(4):
        for k in range(7-j):
            u=(k-(6-j)*.5)*.165
            # Cut ends towards the opening.
            splitwood(f,u,-.244+f.rng.uniform(-.087,.091),.176+.111*j,.681,f.rng.uniform(.067,.089),f.rng.uniform(83,96))
    p.slab('Limestone',0,.109,h-.078,W+.108,2.369,.101,.014,c=.598)
    for k in range(6):
        f.slab('Bedrock',(k-2.5)*.581,.217,h-.004,.575,.622,.081,.016,c=.518+.069*cos(k),offset=True,chip=1.311)
    f.slab('Char',0,-.921,h-.026,3.267,1.687,.102,.008,c=.316)
    for j in range(5):
        for i in range(7):
            f.slab('RedBrick',.373*(i-3),-.268-.325*j,h,.369,.321,.033,.006,c=.319+.083*sin(i-j),chip=1.532,offset=True)
    # Narrow mouth opens onto a wider sprung vault. The underface is
    # darkened towards the throat. A clear centre reserved for the peel.
    m=f.sub(z=h)
    for s in (-1,1):
        m.box('OldBrick',1.489*s,-.887,-.038,.393,1.767,.616,.016,c=.524,chip=1.079)
        m.box('RedBrick',1.234*s,-.132,-.008,.866,.424,.576,.012,c=.583,chip=1.154)
        m.box('Mortar',s*(r+.086),.081,-.007,.201,.248,.364,.004,c=.451)
        for j in range(4):
            m.box('ArchBrick',s*(r+.106),.163,j*.083,.199,.217,.079,.006,c=.704-.051*j,chip=1.082)
        for j in range(3):
            m.box('Limestone' if j==1 else 'PaleBrick',s*1.366,.046,.201*j,.657,.172,.194,.019,c=.646,chip=1.137)
    m.box('Char',0,-1.663,-.069,3.061,.187,1.356,c=.194)
    m.arch('Char',0,-.862,.496,1.307,1.744,.261,.36,33,rise=.558)
    m.arch('Mortar',0,-.089,.321,r,.446,.278,.391,31,rise=.449)
    m.spandrel('OldBrick',0,-.121,.324,r+.036,.43,1.294,32,.548,.476)
    m.voussoirs('ArchBrick',0,.138,.326,r,.284,.206,27,'Bedrock',7,.692,.448,.008)
    m.arch('Mortar',0,.127,.329,r+.209,.183,.043,.733,31,rise=.66)
    for s in [-1,1]:
        m.box('OldBrick',s*1.261,-.213,.506,.851,.586,.791,.017,c=.536)
        m.box('Rubble',s*1.506,-.886,.489,.359,1.724,.818,c=.517)
        m.box('Bedrock',s*1.347,.038,.57,.688,.309,.119,.013,c=.711)
    m.box('OldBrick',0,-.883,1.162,3.369,1.749,.186,.027,c=.661)
    # Tapered flue shoulder and chimney pot.
    m.box('Bedrock',0,-.833,1.288,3.581,2.067,.142,.021,c=.713,chip=1.316)
    m.box('Limestone',0,-.831,1.417,3.438,1.97,.064,.009,c=.724)
    for j in range(9):
        v=j/8.
        m.box('ArchBrick' if j in (1,2,6) else 'OldBrick',0,-.719,1.466+j*.111,3.351-2.227*v,1.841-.927*v,.117,.007,c=.642+.056*v,chip=.92,offset=True)
    m.box('OldBrick',0,-.721,2.444,.904,.822,5.638+neck,.016,c=.748)
    m.box('Limestone',0,-.731,7.673+neck,1.033,.941,.141,.018,c=.773)
    m.box('ArchBrick',0,-.728,7.979+neck,1.021,.927,.177,.017,c=.817)
    for i,s in product([-1,1],repeat=2):
        m.box('Bedrock',.363*s,-.732+.329*i,8.147+neck,.123,.128,.378,.011,c=.683)
    m.box('RoofClay',0,-.721,8.518+neck,1.119,1.07,.107,.014,c=.675)
    # A raked bed of charcoal and embers against the back and right side.
    bed=m.sub()
    for j in range(156):
        x=m.rng.uniform(-1.196,1.196);y=m.rng.uniform(-1.529,-1.19)
        if j<73:x=m.rng.uniform(.71,1.244);y=m.rng.uniform(-1.289,-.331)
        z=.061*max(0.,-y-.851)+max(.0,x-.552)*.232
        r=m.rng.uniform(.032,.081)
        k=m.rng.random()
        bed.round('Coal' if k<.542 else 'CharcoalRed' if k<.924 else 'HotCinder',x,y,z-.043,r,r*1.417,n=7,c=m.rng.uniform(.543,1.))
    for j in range(4):
        splitwood(bed,.944+.105*cos(j*3.),-.993+.147*sin(j*3.),.14+.061*j,.818,.076,74+j*13,True)
    for j in range(4):
        x=-.681-.296*(j%2);y=-.928+.37*(j//2)+.048*cos(j)
        m.instance('BreadBatch'+str(3-j%2),x,y,.001,23*j,.933,24.)
    lamp(m.pt(.818,-.598,.249),'Oil',37,217,1820)
    lamp(m.pt(.282,.327,.324),'Oil',12.6,322,2110)
    # Soot blooms, hookwork, loose fuel and raking-iron.
    for s in [-1,1]:
        for j in range(2):
            u=s*(1.317+.203*j)
            m.rod('Iron',(u,.086,1.379),(u,.331,1.379),.019,n=9)
            m.rod('Iron',(u,.331,1.379),(u,.319,1.441),.016,n=9)
    m.rod('Iron',(-1.497,.243,1.414),(-1.23,.247,-.792),.014,n=9)
    m.box('Iron',-1.225,.259,-.866,.286,.036,.116,.013,c=.758)
    a.mesh.flush()


def bread_views():
    base=streetFrame(None).sub(*LOT)
    def gaze(name,x,y,u,v,h,fov=74,night=False,z=0,wait=1.763):
        d=hypot(v-y,u-x)
        pitch=degrees(atan2(h-1.695-z,d))
        angle=degrees(atan2(v-y,u-x))+base.a
        return stop(name,*base.pt(x,y,z),pitch,angle,wait,True,night)+[float(fov)]
    inspection('BakeryFilm',[
        gaze('Knead',1.287,-3.034,3.418,-3.457,1.201,61,False,0.,5.28),
        gaze('Hearth',-.991,-3.314,.219,-5.887,1.178,73,False,0.,3.69),
        gaze('Carry',1.338,-1.529,1.607,-5.487,1.106,84,False,0.,17.89),
        gaze('Trade',-.846,-3.276,-2.636,-3.576,1.207,77,False,0.,10.8),
        gaze('Evening',.149,.237,.0,-3.749,1.213,98,True,0.,3.3)])
    inspection('BreadTrade',[
        gaze('Street',.088,1.041,.044,-3.43,1.139,82,z=-.052),
        gaze('Counter',-2.007,-2.186,-2.641,-4.066,1.308,82),
        gaze('Inspect',-2.007,-2.186,-2.641,-4.066,1.308,82),
        gaze('Relight',-.139,-1.634,.0,-5.172,1.178,82,True),
        gaze('Close',-2.246,-2.123,-2.644,-3.919,1.208,82,True)])
    inspection('Shoulder',[
        gaze('Mese',1.562,10.14,0.,.371,1.51,82,z=-.058),
        gaze('Arch',.071,1.028,.0,-3.91,1.189,82,z=-.052),
        gaze('Interior',-.055,-1.71,-1.89,-3.766,1.07,82),
        gaze('Baker',1.561,-3.118,3.612,-3.63,1.146,82),
        gaze('Seller',-1.875,-2.054,-2.641,-4.062,1.343,82),
        gaze('Wall',1.152,-1.156,1.377,-3.38,1.288,82,True)])
    inspection('Bread',[
        gaze('Outside',1.572,9.972,0.,-.126,2.69,76,z=-.058),
        gaze('Door',.088,1.041,.044,-3.43,1.139,82,z=-.052),
        gaze('Inside',.143,-.83,.223,-3.814,1.218,101),
        gaze('Knead',1.464,-3.318,3.441,-3.472,1.074,66),
        gaze('Press',2.032,-2.289,3.522,-3.552,1.027,62),
        gaze('Fire',-1.672,-4.367,.44,-5.974,1.329,67),
        gaze('Peel',1.941,-4.204,.104,-5.765,1.237,73),
        gaze('Sale',-.584,-3.579,-2.639,-3.608,1.229,69),
        gaze('Other',-4.57,-3.002,-2.641,-3.56,1.217,72),
        gaze('Walkup',-1.356,-1.103,-2.706,-4.08,1.211,76),
        gaze('Dusk',.121,.703,.13,-3.7,1.237,96,True),
        gaze('Coals',1.37,-4.206,.417,-6.286,1.221,71,True),
        gaze('Counter',-.88,-2.874,-2.61,-3.651,1.227,67,True),
        gaze('Flour',1.827,-2.452,3.541,-3.501,1.133,62,True)])


def shallow(f,x,y,z,r=.203,h=.065,kind=0):
    # Basket made of spiralling reed. A turned cloth edge lies over it.
    g=f.sub(x,y,z)
    mat='Flax' if kind==0 else 'Basket'
    g.lathe('Basket',0,0,0.,[(.0,r*.747),(.004,r*.889),(h-.011,r+.002),(h,r-.004),(h-.003,r-.016),(.013,r*.861)],29,c=.816,warp=.039)
    for i in range(3):
        g.ring('Rope',0,0,h*(i+1.)/3.,r*(.917+i*.043),.008,31,5,.779)
    for i in range(26):
        v=tau*i/26.
        a=(.879*r*cos(v),.879*r*sin(v),.01)
        b=(1.023*r*cos(v+.096),1.023*r*sin(v+.096),h-.007)
        g.rod('Rope',a,b,.005,n=5,c=.746)
    # One continuously lined tray with a turned rim, avoiding bare sectors
    # between the reeds when viewed from directly overhead at the counter.
    from scipy.interpolate import PchipInterpolator
    n=89
    arc=[(.002,.022),(.32,.022),(.59,.024),(.728,.032),(.811,.049),(.856,h-.002),(.91,h+.018),(.979,h+.022),(1.071,h+.019),(1.112,h+.008),(1.141,h-.015),(1.155,h-.034)]
    profile=PchipInterpolator(np.arange(len(arc)),arc,axis=0)(np.linspace(0,len(arc)-1,28))
    phase=x*10.
    def sample(i,k):
        a=tau*i/n
        v,high=profile[k]
        wave=sin(9.*a+phase+.31*v)+.672*sin(15.*a-2.13*v)+.262*sin(23.*a+3.*v)
        dip=max(0.,cos(3.*a+.141+phase))**6
        R=r*v+.0058*wave*v
        h1=high+.0038*wave*v+.0035*sin(14*a+v*.57)*v-.026*dip*max(0.,(v-1.)/.155)
        return (R*cos(a),R*sin(a),h1)
    P=np.array([[sample(i,j) for i in range(n)] for j in range(len(profile))])
    N=np.cross(np.gradient(P,axis=0),np.roll(P,-1,axis=1)-np.roll(P,1,axis=1))
    N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1.e-9)
    for j in range(len(profile)-1):
        for i in range(n):
            ix=[(j,i),(j+1,i),(j+1,(i+1)%n),(j,(i+1)%n)]
            pts=[P[k] for k in ix]
            normals=[N[k] for k in ix]
            uv=[(u/.37,v/.37) for u,v,z in pts]
            g.face('Indigo' if j==23 else mat,pts,c=.888,uv=uv,normal=normals)
            if j==26:g.rod('Flax',pts[1],pts[2],.00175,n=5,c=.821)
    g.drum(mat,0,0,.004,.019,.017,19,c=.841)
def cloth_edge(f,x,y,z,w,d,drop,rich=False):
    # A folded length of linen over the front of a shelf.
    n=59
    def uv(i,j):
        s=i/n
        point=[(-d,.0),(-.012,.003),(.009,.001),(.016,-.016),(.021,-drop*.236),(.027,-drop*.782),(.029,-drop*.856),(.031,-drop*.912),(.03,-drop*.937),(.033,-drop)][j]
        v=-point[1]
        crease=(.617*sin(s*48+v*2.1)+.337*sin(s*64.-v*3.96)+.451*sin(s*21.+v*1.74)+.19*cos(89*s))*.711
        return x+w*(s-.5)+.014*v*sin(11.*s+v),y+point[0]+.0053+(.003+.067*v)*crease,z+point[1]+(.0012+.046*v)*sin(14.*s-.819*v)+.87*v*.009*crease
    for i in range(n):
        for j in range(9):
            color=('Cinnabar' if rich else 'Indigo') if j in (5,7) else 'Flax' if rich else 'MilkCloth'
            pts=[uv(a,b) for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            f.face(color,pts,c=.836,uv=[(a/n*w/.46,b/9*.83) for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]])
            f.face(color,pts[::-1],c=.714)
def sell_bread(a,b):
    x,y,turn=PEOPLE['BreadSeller']
    p=a.sub(x,y);q=b.sub(x,y)
    # Package 3b: this shop's own trestles and worn tops. bench runs stallbench
    # into a sink, so its draws and its collision stay as they were.
    t=mese_wares.bench(p,q,0,.589,0.,3.226,.588,COUNTER,'Cedar',mese_wares.worn(3.226,.588,.62,.42,((-1.2,.1,.22,.45),(1.1,.05,.35,.40))))
    # Solid, pegged plank sides and cupboards hide the working reserve.
    for i in range(19):
        u=(i-9)*.163
        t.box('MeseOak',u,0.,-COUNTER+.122,.16,.393,COUNTER-.172,.006,c=.80*t.rng.uniform(.607,.779),grain=3,offset=True)
        if i%2==0:
            for z in [-.156,-.68]:t.rod('MeseOak',(u,.228,z),(u,.247,z),.009,c=.42,n=9)
    for z in [-.748,-.193]:t.box('MeseOak',0,0,z,3.194,.477,.106,.008,c=.58,grain=1)
    for s in (-1,1):
        t.box('MeseOak',1.524*s,0,-.767,.133,.469,.702,.009,c=.54,grain=3)
    mese_bread.linen(t,'MeseLinenRed',.017,.298,.008,1.588,.558,.405,'Counter',rumple=.003)
    # The two soft-lined trays bracket the exchange, exactly at hand height.
    mese_bread.lined_basket(p,.366,.449,COUNTER+.003,.187,.077,40.)
    mese_bread.lined_basket(p,-.367,.74,COUNTER+.003,.19,.084,10.)
    # Package 3b: a small hook-hung balance on the same spot, under the story's
    # copper balance (YardJournalTrace.cpp), and Byzantine weights.
    t.instance('MeseBalance',-1.133,-.033,.0005,-7,1.,29.);mese_wares.pan_coins(t.sub(-1.133,-.033,.0005,-7))
    t.instance('MeseWeights',-1.259,.194,.0005,-9,1.,20.)
    # Cup-shaped billon coins, not the shared gilt ones (no gold in a bread shop).
    t.instance('MeseTrachy0',-.916,.113,.0005,17,1.,13.)
    t.instance('MeseTrachy1',-.973,.127,.0005,-27,1.,13.)
    t.instance('MeseTrachy0',-.9715,.1280,.0019,-42,1.,13.)
    # Loaves to be sold. A few ring loaves cross-stacked at the near end.
    for i in range(3):
        for s in (-1,1):
            u=.781+.311*i+.018*s;v=(.126+.017*cos(i*.91+s))*s
            low=mese_bread.stock('BreadBatch'+str([0,3,2][i]),i+s)
            t.instance(low,u,v,.006,39*i+73*s,(.824+.053*sin(i+2.*s),.881,.861+.092*s),31.)
            if i>0:t.instance(mese_bread.stock('BreadBatch'+str([3,0,2][i]),i+s),u-.031,v+.017,.006+mese_bread.rise(low)*(.861+.092*s),19*s+47*i,(.813,.799,.779),30.)
    for i in range(39):
        u=t.rng.uniform(.667,1.561)
        t.round('Wheaten' if i%3 else 'HotCrust',u,t.rng.uniform(-.23,.28),.001,t.rng.uniform(.0014,.006),.005,6,c=.773)
    # The previous batch is cooling on open slats along the left wall.
    bread_rack(a,b,-4.622,-6.214,-90,3.162,False)
    # Package 3b: the three floor jars are amphorae in a board now
    # (mese_wares.amphora_stand), inside this unchanged collision box.
    b.box('Collision',-3.286,-7.289,.0,1.081,.949,.62)
    a.mesh.flush()

def bread_rack(a,b,x,y,yaw,w,raw):
    p=a.sub(x,y,.0,yaw);q=b.sub(x,y,0.,yaw)
    r=p.rng
    for side in [-1,1]:
        for j in [-1,1]:
            u=side*(w*.5-.085)
            p.box('Cedar',u,j*.287,.006,.085,.087,1.993,.009,c=.704,grain=3)
    mese_wares.rack_joints(p,w)     # package 3b: pegs and short braces, no iron
    q.box('Collision',0,0,.01,w,.634,1.97)
    for j in range(5):
        z=.178+.401*j
        for s in [-1,1]:
            p.box('Cedar',s*(w/2-.081),.0,z-.116,.068,.678,.084,.007,c=.736,grain=2)
            p.box('MeseOak',0,s*.249,z-.071,w-.021,.068,.067,.004,c=.58,grain=1)
        for i in range(5):
            p.slab('Pine',0.,(i-2)*.097,z,w-.026,.089,.029,.006,c=.736+r.uniform(-.038,.149),grain=1)
        if j==0 or j==4:
            for i in range(1+int(w/.74)):
                if j==4 and i>1:break
                u=(i+.5)*w/(1+int(w/.74))-w/2
                # Package 3b: the pair on top of the rack by the window stands in the
                # sun and is lined, so that no light falls through its weave.
                p.instance('MeseBasketLined' if j==4 and not raw else 'MeseBasket0' if j==4 or i%2 else 'MeseBasket1',u,0,z+.001,i*65.,.91,31.)
            continue
        nx=int((w-.186)/.34)
        # The top slats hold drying rings. Fold one cloth back where
        # the morning rush has already taken much of the middle shelf.
        half=j==2 and not raw
        mese_bread.linen(p,'MeseLinenRed' if j%2 else 'MeseLinenBlue',-.473 if half else .032,.277,z+.004,w-(1.397 if half else .391),
                         .463,.193 if j==1 else .112,'Rack%d%d'%(raw,j))
        cooled=[(0,1,3,3,0,0,1,1),(1,1,0,0,3,3,3,2),(2,2,2,2,3,1,1,2)]
        removed=[(1,1),(2,4),(2,5),(3,2),(3,7)]
        for i in range(nx):
            if raw and ((i*17+23*j+1)%7==3 or (j==1 and i>2)):continue
            if not raw and (j,i) in removed:continue
            u=(i+.5)*(w-.244)/nx-(w-.244)/2+r.uniform(-.021,.021)
            v=r.uniform(-.095,.076)
            kind=cooled[j-1][i%8]
            key=mese_bread.stock('Unbaked' if raw else 'BreadBatch'+str(kind),i+j)
            wide=r.uniform(.73,.987)
            length=wide*r.uniform(.917,1.208)
            high=wide*r.uniform(.717,1.258)
            base=z+(.001 if half and i>4 else .007)
            p.instance(key,u,v,base,r.uniform(0,180.),(wide,length,high),31.)
            if not raw and (j,i) in [(1,0),(1,4),(1,6),(2,2),(3,1),(3,5)]:
                lift=high*mese_bread.rise(key)
                p.instance(key,u+r.uniform(-.034,.039),v-.017,base+lift,
                           r.uniform(0,180.),(wide*.968,length*.945,high*.843),27.)
        if not raw:
            for i in range(21):
                x=r.uniform(.081,1.251) if half else r.uniform(-1.26,1.25)
                y=r.uniform(.09,.22)
                p.round('HotCrust' if i%3 else 'Wheaten',x,y,z+(.001 if half and x>.32 else .005),
                        r.uniform(.0011,.0041),.0043,6,c=r.uniform(.5,1.))
    a.mesh.flush()


def provisions(name='FlourStore',cloth='Sackcloth',meal='Milled',around=4.5,up=2.78,scoop=None):
    # Package 3b: called a second time for this shop's own sacks (MeseSack0-3),
    # the same shapes, seams and seam colours in a coarser cloth. The defaults
    # are what First Hill (home_shop.py) and the loft use.
    # The linen sacks are denser at the gathered neck, where the weight of
    # the meal pulls radial folds down to the wider belly. Each ring has
    # smooth vertex normals. The repair stitch follows the actual surface.
    from finishes import clone
    if cloth=='Sackcloth':clone('Sackcloth','Linen',[.822,.712,.523],rough=.978,weathered=True)
    from scipy.interpolate import PchipInterpolator
    from wearing import smooth
    for i in range(4):
        p=Frame(Piece(name+str(i),df=False))
        profile=[(0.,.136),(.021,.231),(.067,.268),(.127,.279),(.184,.282),(.281,.267),(.374,.256),(.443,.258),(.502,.232)]
        if i:
            profile+=[(.576,.228),(.651,.172),(.686,.114),(.739,.053),(.765,.043),(.789,.058),(.841,.114),(.85,.093),(.822,.064),(.789,.023)]
        else:
            profile+=[(.57,.223),(.535,.24),(.521,.252),(.537,.263),(.626,.238),(.66,.221),(.631,.193),(.55,.183)]
        n=72
        count=51
        arr=PchipInterpolator(np.arange(len(profile)),profile,axis=0)(np.linspace(0,len(profile)-1,count))
        t=.814+i*1.311
        def v(k,j):
            z,r=arr[k]
            a=j*tau/n
            angle=sin(7.*a+z*3.1+t)+.371*sin(15.*a-7*z+t)
            lower=exp(-((z-.15)/.167)**2)
            shoulder=exp(-((z-.695)/.119)**2)
            fold=sin(62*z+sin(3*a+2.8*z)*1.93+2.*t)*.0099*lower
            gather=sin(53*z+4.17*sin(a))*shoulder*.007
            d=r+min(1.,r/.171)*(.013*cos(5*a+z*1.82+t)+.0035*sin(12*a-z*9.21)+fold+gather+
              (.006+.016*shoulder)*angle+.007*sin(22.*z-2.*sin(4*a+z)+t))
            d+=.027*sin(9*a+t)*smooth((z-.79)/.04)
            return (d*cos(a)+(.051+cos(t)*.062)*z+.006*sin(24*z),d*sin(a)*(.887+.054*cos(t))+.032*z*sin(t),
                z*(1-.051*(i%2))+.021*(z+.04)*sin(4*a+1.9*z+t)+.026*smooth((z-.789)/.027)*cos(11.*a+t))
        def g(k,j):
            xyz=pos[k,j]
            z=xyz[2]
            seam=min((j+7)%n,n-(j+7)%n)
            hue=shade(.786-.47*exp(-z*15.)+.041*sin(.72*j+t)-.238*max(0.,(k-count+6)/6),.084)
            if i in (0,2,3) and seam in [2,4,5] and z<.713:
                hue=(106,35,24,255) if i==3 else (47,65,67,255)
            return (xyz,ns[k,j%n],(j*around/n,z*up),hue)
        pos=np.array([[v(k,j) for j in range(n+1)] for k in range(count)])
        grad=np.gradient(pos[:,:n],axis=0)
        tangent=np.roll(pos[:,:n],-1,axis=1)-np.roll(pos[:,:n],1,axis=1)
        ns=np.cross(tangent,grad)
        ns/=np.maximum(1e-8,np.linalg.norm(ns,axis=-1,keepdims=True))
        for k in range(count-1):
            for j in range(n):
                pts,normals,tex,c=zip(*[g(*q) for q in [(k,j),(k,j+1),(k+1,j+1),(k+1,j)]])
                p.face(cloth,pts,c=c,uv=tex,normal=normals)
        for k in range(1,count-6):
            a=pos[k,n-7]+ns[k,n-7]*.002
            b=pos[k+1,n-7]+ns[k+1,n-7]*.002
            p.rod('Rope',a,b,.0029,n=4,c=.521)
        if i:
            k=np.argmin(abs(arr[:,0]-.756)+abs(arr[:,1]-.045))
            centre=pos[k,:n].mean(0)
            for j in range(4):p.ring('Rope',*centre[:2],centre[2]-.012+.008*j,.067-.002*j,.0065,26,6,c=.596)
            f=p.sub(*centre,87*i)
            for j in [-1,1]:
                f.rod('Rope',(0.,-.051,.006),(.082*j,-.122,-.087-.024*j),.0047,n=6,c=.773,end=.81)
        else:
            if callable(meal):meal(p)
            else:p.round(meal,.042,0,.515,.196,.115,n=32,c=.83)
            if scoop:scoop(p)           # final round: this shop's own; no draws either way
            else:
                p.rod('Pine',(.092,-.056,.593),(.164,-.17,.782),.014,n=11,end=.722)
                p.round('Pine',.111,-.055,.577,.044,.068,13,c=.851)
        p.mesh.save(False)
def loading_board(a,b):
    """Two screened shelves, one for proving rounds, one for cooling.
    The openings face the oven hand and share the stone's elevation.
    """
    # The board stops short of the slat rack and kneading trestle.
    p=mese_wares.bench(a,b,3.687,-5.411,90.,1.139,.847,OVEN[2]-.032,'Wood',shelf=.213)
    p.slab('PeelWood',.0,.0,.032,1.151,.861,.035,.006,c=.914,grain=1)
    # Linen curtains tied back from the loading edge. A slatted shelter
    # keeps the top ventilated and the rear of each shelf in the shade.
    p.box('Cedar',.0,-.412,.034,1.159,.041,.364,.007,c=.713)
    for u in (-.548,.548):
        p.box('Cedar',u,.0,.033,.038,.835,.371,.006,c=.862,grain=2)
        for j in range(4):
            p.drum('Bronze',u,.247-j*.168,.411,.009,.005,9)
    p.box('Wood',.067,-.292,.031,.012,.181,.373,.003,c=.814)
    for i in range(7):
        p.box('Pine',.0,.105*i-.367,.394,1.149,.101,.036,.005,c=.821,grain=1)
    mese_bread.linen(p,'MeseLinenPlain',0.,.42,.433,1.119,.832,.127,'Hood')
    for u in (-.531,.534):
        p.rod('Rope',(u,-.358,.439),(u,.373,.437),.005,n=7)
    for j in range(13):
        x=p.rng.uniform(-.481,.509)
        p.round('Milled',x,p.rng.uniform(.248,.381),.032,.005,.004,n=7)
    p.instance('MeseDough0',.148,.043,.44,12.,.817,24.)
    p.instance('MeseDough1',.366,-.017,.44,26.,.765,24.)
    p.instance('BreadBatch3',-.247,.015,.44,39.,.879,24.)
    p.instance('MeseBasket0',0.,-.02,.2135-OVEN[2]+.032,.0,1.281,29.)
    a.mesh.flush()

def dough_board(a,b):
    x,y,angle=PEOPLE['Kneader']
    p=a.sub(x,y,0,angle);q=b.sub(x,y,0,angle)
    table=mese_wares.bench(p,q,0.,.643,0.,2.467,.851,BOARD-.042,'Wood',shelf=.212)
    t=p.sub(.0,.643,BOARD)
    # Package 3a: the slab, its scratches, splats and grains run into a sink
    # (same draws); board_top lays the same slab with the meal painted on it.
    import mese_shell
    hidden=mese_shell.sink(t)
    hidden.slab('PeelWood',0.,0.,0.,2.436,.827,.046,.012,c=.927,chip=.536,grain=1)
    mese_bread.board_top(t)
    t.box('Pine',.0,.4,-.033,2.447,.044,.109,.007,c=.84,grain=1)
    for s in (-1,1):
        t.box('Pine',s*1.196,0.,-.038,.038,.814,.086,.006,c=.798,grain=2)
        for v in [-.354,0,.342]:t.drum('IronTools',1.199*s,v,.047,.007,.005,9,c=.878)
    # Dusted board, scratches from the bench scraper and loose flour.
    for i in range(44):
        y=t.rng.uniform(-.331,.301)
        hidden.rod('Wood',(-.516,y,.0001),(t.rng.uniform(-.401,.35),y+.046,.0001),.00057,.543,4,end=.259)
    for j in range(13):
        mark(hidden,'WhiteDust',t.rng.uniform(-.491,.251),t.rng.uniform(-.25,.136),.0007+j*.00013,.29+t.rng.random()*.262,.219+t.rng.random()*.175,t.rng.uniform(0.,180.),.94)
    for i in range(87):
        u=t.rng.uniform(-.782,.974);v=t.rng.uniform(-.364,.317)
        hidden.round('Milled',u,v,-.001,t.rng.uniform(.001,.008),.005,n=6)
    for j in range(3):
        for s in (-1,1):
            if j==2 and s==1:continue
            t.instance(mese_bread.stock('Unbaked',j+s),-.514-.241*j,.151*s,.0005,17.+j*57,t.rng.uniform(.623,.784),18.)
    t.instance('MesePitcher',.988,-.209,.0005,-69.,1.,30.)
    mese_bread.leaven(t)
    t.instance('MeseBasin',.698,.144,.0005,0.,1.,56.)    # as far as the meal in it
    mese_bread.heap(t,.698,.144,.066,.136,.076,'Basin',lip=.1565)
    mese_bread.heap(t,.984,.115,.0,.080,.050,'Board')
    # Final round: was a bench knife of today; the three old calls made no draws.
    import mese_shop_small
    mese_shop_small.scraper(t.sub(.548,-.246,.0004,64.))
    mese_bread.linen(t,'MeseLinenBlue',.869,.426,.005,.46,.133,.332,'Towel')
    for i in range(2):p.instance('MeseBasket0' if i else 'MeseBasket1',.72-i*1.411,.603,.2125,0.,1.263,30.)
    a.mesh.flush()
    bread_rack(a,b,4.598,-6.479,90.,2.967,True)
    loading_board(a,b)
    for k,(u,v,r) in enumerate([(2.943,-7.546,1.),(3.561,-7.622,.881),(3.226,-6.923,.873),(4.569,-1.093,.973),(4.029,-1.199,1.054),(4.581,-1.677,.953)]):
        a.instance('MeseSack'+str([0,2,0,1,3,2][k]),u,v,.003,31*k,r,38.)
        b.drum('Collision',u,v,0,.263*r,.609*r,10)
        for j in range(3):
            mark(mese_shell.sink(a),'WhiteDust',u+a.rng.uniform(-.34,.341),v+a.rng.uniform(-.34,.34),.003+.00016*j,.526,.416,37*j,.71)
    a.mesh.flush()


def lighting(a):
    # Package 4: the lamps, their lights and the wall niche are in
    # mese_light; places, strengths and importer settings in mese_rig.
    cook_lamps()
    mese_light.lighting(a)
    mese_light.niche(a)


# First Hill is cut out of the scene file of the city. It finds there only the
# finishes in use and the goods that stand somewhere. This shop had the ones
# below until it was rebuilt, and nothing else in the city has them. The home
# bakery, the palace kitchens and the monastery's table on First Hill still do.
FINISHES_KEPT=('CharcoalRed','DoorStone','HearthChalk','HearthDark','WhiteDust')
GOODS_KEPT=('BreadBatch0','FlourStore0','FlourStore2','FlourStore3','Unbaked')
def hand_on(people):
    """Keep both in the scene file. One of each of the goods lies in the ground
    under the shop and is drawn only from within a metre. Call this last, after
    the joins and the contact shade, so that no other piece changes. Returns
    the finishes for the file: every one in use, and the five above."""
    import mese_rig
    for j,name in enumerate(GOODS_KEPT):place(name,mese_rig.world(j-2.,-4.1,-2.),limit=1.)
    worn={key for rec in [*mesh_records.values(),*people] for key in rec['materials']}
    return {key:surfaces[key] for key in sorted(worn.union(FINISHES_KEPT))}


def bakery():
    from finishes import clone
    from wearing import paving_finish
    import mese_bakery
    paving_finish()
    bread_stock()
    clone('WhiteDust','Spatter',[1.99,1.955,1.841],rough=.974)
    finish('CharcoalRed',0x94351b,.87,glow=[.472,.038,.0031])
    mese_bakery.materials()
    import mese_shell
    mese_shell.materials()
    import mese_front
    mese_front.materials()
    import mese_masonry
    mese_masonry.materials()
    mese_bread.materials()
    mese_light.materials();mese_light.meshes()
    mese_bread.basin_mesh();mese_bread.dough_meshes();mese_bread.bread_meshes()
    provisions()
    # Package 3b: weights, balance, coins, vessels, baskets, sacks.
    mese_wares.materials();mese_wares.meshes()
    import mese_shop_small
    provisions('MeseSack','MeseSackcloth',mese_wares.sack_meal,7.,3.9,mese_shop_small.scoop)
    p,q=yardframe('Bakehouse')
    a=p.sub(*LOT);b=q.sub(*LOT)
    bake_shell(a,b)
    # Package 2a: floor, wall finish, ceiling soot and the two fixes.
    import mese_shop_stone
    mese_shop_stone.shell(a,b)              # final round: mese_shell.shell, its skin cut clear of the new undersides
    # This bakery's own oven; bread_oven stays as it was for Vines Lane.
    mese_bakery.oven(a,b)
    lighting(a)
    # Package 2b: the loft, the window lattices and the floured threshold,
    # after everything else in the piece and on their own generators.
    mese_front.loft(a)
    mese_front.lattices(a)
    mese_front.threshold(a)
    import mese_shop_stone
    mese_shop_stone.sills(a)
    p.mesh.save()
    a=a.sub(mesh=Piece('BakeryTables',df=False))
    sell_bread(a,b)
    dough_board(a,b)
    workday(a,b)
    mese_bakery.gear(a,b)
    # Package 2b: bread, baskets and fuel at the shop front (art only).
    mese_front.display(a,b)
    # Package 3a: the trough (one new collision box), linen over proving
    # rounds and the sieves, after everything else and on their own generators.
    mese_bread.trough(a,b)
    mese_bread.proving(a)
    mese_bread.sieves(a)
    # Package 3b: vessels, chest, wall furniture, the signs of milling (two new
    # collision shapes), after everything else and on their own generators.
    mese_wares.furnish(a,b)
    a.mesh.save(limit=56.)
    q.mesh.save()
    bread_views()
    walking_bread()
    mese_bakery.views()
    mese_shell.views()
    mese_front.views()
    mese_masonry.views()
    mese_bread.views()
    mese_light.views()
    mese_wares.views()


def workday(a,b):
    # End-grain chopping block below the rear extent of the peel. Its
    # actual footprint doubles as the buffer for the cook's working space.
    u,v=.228,-4.296
    p=a.sub(u,v,.001,19.)
    # Package 3b: new skin, same place, footprint and height; the four old logs
    # still make their draws.
    import mese_shell
    for j in range(4):splitwood(mese_shell.sink(p),.041,-.131+j*.079,.581+.037*(j==2),.357+.061*sin(j),.04,7.3*j)
    mese_wares.chopping_block(a,u,v)
    b.drum('Collision',u,v,.0,.291,.572,13)
    for k in range(27):
        x=a.rng.uniform(-.684,.63);y=a.rng.uniform(-.53,.48)
        if abs(x)+abs(y)<.433:continue
        g=p.sub(x,y,.002,a.rng.uniform(0,180))
        g.box('PeelWood',0.,0.,0.,.056+.047*sin(k),.011,.008,.002,c=.776)
    # Side wall water stand, swab and extra oven peel.
    t=mese_wares.bench(a,b,-2.478,-7.796,.0,2.847,.586,.847,'Cedar',mese_wares.worn(2.847,.586,.45,.30,wet=mese_wares.WET,salt=3.))
    t.instance('MeseWaterJar',-.828,-.046,.0005,26.,1.15,32.)
    t.instance('Tub',.633,.0,.002,12.,1.036,56.)    # as far as the water in it
    t.drum('Liquid',.633,.0,.241,.224,.034,23,c=.71)
    t.instance('MesePitcher',-.394,.07,.0005,-5,1.08,28.)
    for j in range(2):
        x=-2.662+j*.551
        a.rod('PeelWood',(x,-7.857,1.142),(x,-7.857,2.76),.021,c=.839,n=12)
        # Package C: the first hook ended in the open window; it hangs from the lintel now.
        if j:a.rod('Iron',(x,-8.271,2.419),(x,-7.777,2.418),.014,n=8)
        else:
            import mese_masonry
            mese_masonry.peel_hook(a,x)
        hoop(a,'Rope',(x,-7.858,2.319),.057,.008,19)
        if j==0:
            for s in (-1,1):
                a.box('Pine',x+s*.096,-7.854,2.339,.191,.048,.427,.023,c=.845,grain=3)
            a.box('PeelWood',x,-7.859,2.459,.427,.051,.196,.025,c=.848)
        else:
            for i in range(13):a.rng.uniform(-.147,.147)       # the old fan's draws
            # Final round: limp rags in place of a fan of rods (no draw of this piece).
            import mese_oven_gear
            mese_oven_gear.materials();mese_oven_gear.spare_swab(a,x)
    # Batches resting by the street window.
    # Package 3b: the folded shop leaf stood in the left end of this bench, so its
    # art now ends beside the leaf; the collision is unchanged.
    t=mese_wares.bench(a,b,-4.173,-.951,-3.,1.578,.681,.886,'Pine',span=(-.470,.789))
    mese_bread.linen(t,'MeseLinenBlue',.125,.341,.0015,1.145,.598,.351,'Window')
    for i in range(5):
        u=(i-2.)*.26
        for j in range(2):
            turn=t.rng.uniform(0.,180.)
            # Package 3a: a basket of rusks stands in place of the last pair;
            # the first pair stood half inside the folded shop leaf.
            if 0<i<4:t.instance(mese_bread.stock('BreadBatch'+str((i+j)%4),i),u,(j-.5)*.27,.0045,turn,.791,42.)
    t.instance('MeseRuskBasket',.555,.0,.0045,24.,1.,42.)
    for j in range(5):
        u=2.497+.372*j
        a.rod('Iron',(u,-4.916,2.661),(u,-5.148,2.661),.012,n=8)
    a.box('Wood',3.242,-5.176,2.671,2.017,.116,.107,.009,c=.737,grain=1)
    for s in (-1,1):
        a.rod('Iron',(3.242+s*.827,-5.176,2.67),(3.242+s*.827,-5.176,3.56),.008,n=7)
    # Light ash and loose flour pulled along the footpaths.
    for j in range(24):
        x,y=(a.rng.uniform(-1.143,1.709),a.rng.uniform(-6.015,-4.102)) if j<11 else (a.rng.uniform(2.577,4.537),a.rng.uniform(-4.896,-2.143))
        w,d=a.rng.uniform(.211,.871),a.rng.uniform(.245,.948)
        if j<11:
            if j%2:continue
            w*=.317
            d*=.33
        # The six ink-like SootTrack decals are gone (package 2a: ash and
        # charcoal are now on the pavers, mese_shell); the draws above stay.
        # The 13 FallenLime decals are gone as well: package 3a paints the meal
        # on the floor stones (mese_bread.MealFloor).
    a.mesh.flush()


def walking_bread():
    f=streetFrame(None).sub(*LOT)
    def sight(name,x,y,u,v,h=1.178,night=False):
        theta=degrees(atan2(v-y,u-x))
        z=-.055 if y>.282 else 0.
        return stop(name,*f.pt(x,y,z),degrees(atan2(h-z-1.691,hypot(u-x,v-y))),theta+f.a,1.24,False,night)
    inspection('BreadWalk',[
        view('Approach',-27.212,3.134,-.019,-1.,26.,2.332),
        sight('_Road',2.523,5.031,.0,0.),sight('Portico',2.498,2.853,.23,-3.743),
        sight('_Piers',.074,1.147,0,-3.49),sight('Welcome',.074,.236,.22,-3.7),
        sight('_Visitor',-.097,-1.671,-2.69,-3.48),
        sight('Buy',-.642,-3.444,-2.697,-3.585),sight('Tend',-1.392,-4.739,.163,-5.45),
        sight('_Return',-.603,-3.392,2.6,-3.842),sight('_Cross',.934,-3.299,3.66,-3.542),
        sight('Oven',1.591,-4.102,.337,-5.996),
        sight('Kneading',1.671,-3.333,3.53,-3.473,1.06),
        sight('Scraper',2.133,-2.214,3.508,-3.547,.974),
        sight('_Round',1.319,-1.293,0.,0.),sight('_ToDoor',.141,-.791,0.,1.482),
        sight('Night',.137,.799,.132,-3.707,1.179,True),
        sight('_Back',.07,-1.5,-.2,-2.73,1.,True),
        sight('Payment',-.693,-3.305,-2.717,-3.661,1.168,True),
        sight('_Baskets',.061,-1.361,0.,.125,1.,True),
        sight('_Over',.133,.602,1.277,1.969,1.,True),
        sight('Home',2.114,2.391,2.618,5.511,1.372,True)])

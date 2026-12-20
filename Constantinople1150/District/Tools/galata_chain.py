"""Mooring gear for the moving chain at the Kastellion.

The links draw on much later examples. See galata_barrier for the
reversible span and Docs/Galata.md for the limits of the evidence.
"""
from mason import *
from tidewear import Exposed
from wharf import cord,coil
from galata_site import FORT,BEARING,SEA,LIP

def link(p,origin,axis,turn):
    # Closed oval, nominally .50 x .18 m including the .04 m bar.
    u=unit(cross(axis,(0.,0.,1.)))
    v=unit(cross(u,axis))
    broad=plus(times(u,cos(turn)),times(v,sin(turn)))
    def vertex(x,y):return plus(origin,plus(times(axis,x),times(broad,y)))
    pts=[]
    for side in (1,-1):
        for i in range(9):
            a=pi*(i/8-.5)
            pts.append(vertex(side*(.16+.07*cos(a)),side*.07*sin(a)))
    for i,a in enumerate(pts):
        p.rod('Iron',pts[i-1],a,.0214,n=7,c=.84)
    # A forge-welded crosspiece avoids distorting the long axes.
    p.rod('UmberBronze',vertex(0,-.074),vertex(0,.074),.017,n=6,c=.683)

def pile(f,x,y,z):
    f.drum('Wood',x,y,-2.7,.19,z+2.7,10,c=.718,top=.16)
    for h in (z-.231,z-.114):
        f.drum('Iron',x,y,h,.198,.093,10,c=.685)

def windlass(f):
    for s in (-1,1):
        f.box('Wood',s*1.224,0,0,.423,.426,1.823,.036,c=.772)
        for j in (-1,1):
            f.beam('Cedar',(s*1.224,0,.963),(s*1.224,1.221*j,.053),.237,c=.737)
        for h in (.145,1.51):
            f.box('Iron',s*1.224,0,h,.451,.46,.118,c=.744)

def drum(f):
    f.rod('Wood',(-1.676,0,0.),(1.676,0,0.),.293,n=13,c=.785)
    for x in (-1.571,-.863,.863,1.571):
        f.rod('Iron',(x-.067,0,0.),(x+.067,0,0.),.413,n=12,c=.751)
    for i in range(16):
        x=(i-7.5)*.097
        f.sub(x=x,a=90.).arch('LeatherRed',0,0,0.,.318,.081,.065,n=14,span=360.)
    for x in (-1.669,1.669):
        for i in range(3):
            a=pi*i/3.+x*.43
            y,z=cos(a),sin(a)
            f.rod('Cedar',(x,y,0.+z),(x,-y,0.-z),.064,n=7,c=.92)

def stage(f):
    # Open tow channel. The double-sided platform leaves the links free.
    for side in (-1,1):
        a=f.sub(x=side*3.412)
        for j in range(4):
            y=25.64+j*2.447
            a.box('OldDoor',0,y,.622,4.777,.31,.247,.021,c=.694)
            for k in (-1,1):
                x=2.067*k
                pile(a,x,y,LIP+.379+(j%2)*.131)
                if j<3:a.beam('Wood',(x,y,.627),(x,y+2.478,-.646),.24,c=.618)
        for j in range(26):
            a.box('Cedar',0,25.302+j*.319,.858,4.786,.309,.209,.019,
                  c=a.rng.uniform(.498,.897),grain=1)
        if side==1:
            # A hand windlass, with the drum transverse to the chain.
            windlass(a.sub(0,28.064,1.076,a=90.))
            # Messenger between the winding side of the drum and a guide.
            cord(f,(.041,28.163,1.966),(3.455,28.018,1.831),.053,.084)
            a.box('Wood',1.585,31.932,1.067,.68,.447,.303,.033,c=.657)
            a.box('Iron',1.585,31.932,1.372,.969,.273,.136,.031,c=.562)
        else:
            coil(a,1.11,30.777,1.079,.48,6,61.)
            cord(a,(1.414,30.963,1.131),(2.067,32.981,1.417),.031,.119)
            for j in range(3):a.ring('Rope',2.067,32.981,1.394+.052*j,.188,.033,14,5,c=.787)
        for i in (-1,1):
            g=a.sub(2.117*i,25.625,1.327)
            for h in (0,.084):g.ring('LeatherRed',0,0,h,.208,.042,12,6)
        f.rod('Iron',(side*.804,25.587,.845),(side*.804,25.587,2.537),.079,n=9)
    # Timber cheeks and a heavy roll above the apron.
    for s in (-1,1):
        f.box('OldDoor',s*.712,25.718,LIP,.314,1.232,1.819,.032,c=.711)
        f.box('Iron',s*.712,25.773,2.511,.37,1.142,.214,.012,c=.683)
    f.rod('Iron',(-.855,25.69,1.889),(.855,25.69,1.889),.166,n=14)
    f.rod('Wood',(-.523,25.69,1.889),(.523,25.69,1.889),.242,n=18,c=.718)
    f.mesh.flush()

def mooring(fairlead):
    p=Frame(Exposed('KastellionChain',df=False))
    stage(p)
    stage_at=Frame(None,*FORT,SEA,BEARING).pt(fairlead,0.,0.)
    # The metal guide at the outer edge carries the load where the
    # chain turns towards the opposite bank.
    for s in (-1,1):
        p.box('Wood',s*1.146,33.156,.932,.251,1.996,.222,.027,c=.713)
        p.rod('Iron',(s*.741,33.89,.77),(s*.741,33.89,1.626),.134,n=12)
        p.beam('Iron',(s*1.146,33.94,1.09),(s*.741,33.89,1.034),.135)
    p.rod('Iron',(-1.136,33.89,1.011),(1.136,33.89,1.011),.141,n=12)
    p.rod('Wood',(-.613,33.89,1.011),(.613,33.89,1.011),.151,n=15,c=.736)
    p.mesh.save(False)
    place('KastellionChain',stage_at,BEARING,style='ChainStage')
    g=Frame(Exposed('KastellionDrum',df=False))
    drum(g)
    g.mesh.save(False)
    place('KastellionDrum',Frame(None,*stage_at,BEARING).pt(3.412,28.064,2.173),
          BEARING+90.,style='ChainDrum')
    from galata_barrier import crossing,anchorage
    crossing()
    anchorage()

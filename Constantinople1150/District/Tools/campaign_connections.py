"""New public ways. The only edits to existing walls are in campaign_mesh."""

import stonework as sw
from campaign_mesh import EAST_EXIT, GARDEN_EXIT, QUAY_EXIT
from grove_site import Z, REAR, RIGHT
from mason import Frame
from shore_plan import HIGH, YAW, shore

# Stations of the masonry stair. Keep a short rest between flights. These
# heights leave room for the nosings even where the underlying hill bulges.
STAIR=((284.,Z,0),(287.,Z,0),(293.,-14.45,13),(294.18,-14.45,0),
       (300.8,-17.89,21),(302.,-17.89,0),(308.,-20.39,15),
       (309.34,-20.39,0),(312.1,-20.918,3),(313.2,-20.918,0))
BRIDGE=((-30.42,HIGH-.012),(-38.45,HIGH-.012),(-45.,-30.86),(-46.75,-30.86))


def pair(name):
    return (Frame(sw.Piece('FH_'+name,df=False)),
            Frame(sw.Piece('FH_'+name+'Body','Proxy')))


def pier(p,q,width,high,stone='Limestone'):
    """Key the short returns back into the cut end of each wall."""
    p.box('Rubble',0,0,-.62,width,width,high+.58,.012,c=.81)
    p.slab('OldBrick',0,0,high-.102,width+.04,width+.04,.14,c=.79)
    p.slab(stone,0,0,high+.067,width+.134,width+.134,.174,.018,c=.854)
    q.box('Collision',0,0,-.21,width+.047,width+.047,high+.27)


def oil(x,y,z,yaw,shadow=True):
    f=Frame(None,x,y,z,yaw)
    sw.place('GroveBeacon',(x,y,z),yaw,limit=204.)
    sw.place('GroveLantern',(x,y,z),yaw,limit=133.,style='Wick')
    sw.lamp(f.pt(0.,.867,2.106),'GrovePost' if shadow else 'Vesper',153,670,2560)


def quay():
    """Carry the quay paving across the recessed foot of the sea wall."""
    p,q=pair('PortersWay')
    x,y=shore(-30.7,QUAY_EXIT)
    a,b=p.sub(x,y,HIGH,YAW+180),q.sub(x,y,HIGH,YAW+180)
    for (u,h),(v,k) in zip(BRIDGE,BRIDGE[1:]):
        x0,x1=-u-30.7,-v-30.7
        y0,y1=h-HIGH,k-HIGH
        b.profile('Collision',[(x0,-2.),(x1,-2.),(x1,y1),(x0,y0)],0,4.93)
        a.profile('Rubble',[(x0,-2.15),(x1,-2.15),(x1,y1-.035),(x0,y0-.035)],0,4.95,.76)
        n=round((x1-x0)/.57)
        for i in range(n):
            t=(i+.5)/n
            for j in range(-2,3):
                a.slab('WardMarmaraPaving' if (i+j)%6 else 'TideSeaAsh',
                       x0+t*(x1-x0),j*.952,y0+t*(y1-y0)+.004,
                       (x1-x0)/n-.004,.945,.17,.005,c=a.rng.uniform(.764,.955))
    for sign in (-1,1):
        y=sign*2.31
        pier(a.sub(0,y),b.sub(0,y),.74,1.71,'TideSeaCut')
        for i in range(6):
            x=1.466+2.24*i
            h=.478 if i==5 else 1.03
            a.slab('TideSeaCut',x,y,h,2.236,.483,2.87,c=.845)
            a.slab('TideSeaAsh',x,y,h+.125,2.235,.588,.131,.012,c=.791)
            b.slab('Collision',x,y,h+.126,2.24,.53,1.7)
        if sign==1:
            oil(*a.pt(3.24,y,1.128),a.a+180.)
        else:
            for dx in (3.1,7.2,11.3):
                a.drum('OldDoor',dx,y,.947,.083,.833,9,c=.74)
                for dz in (1.33,1.39):
                    a.ring('Rope',dx,y,dz,.084,.017,10,5)
    p.mesh.save()
    q.mesh.save()


def wicket():
    p,q=pair('CypressGate')
    a,b=p.sub(GARDEN_EXIT,REAR,Z),q.sub(GARDEN_EXIT,REAR,Z)
    for s in (-1,1):
        pier(a.sub(1.844*s,-.21),b.sub(1.844*s,-.21),.71,2.67)
        a.box('OldDoor',s*1.441,-.261,-.14,.206,.308,2.74,c=.756)
        for z in (.34,1.44,2.097):
            a.box('Iron',1.446*s,-.258,z,.233,.344,.081,.006,c=.63)
    # Three heavy timbers shelter the lintel. Leave a clear head above the walk.
    for z,key,w in ((2.544,'OldDoor',.772),(2.805,'Rubble',.84),(2.989,'Bedrock',1.08)):
        a.box(key,0,-.208,z,4.611,w,.234,.011,c=.78,grain=1)
    b.box('Collision',0,-.211,2.535,4.5,1.,.741)
    a.slab('Shady',0,-.217,.014,3.34,1.53,.241,c=.78)
    b.slab('Collision',0,-.217,.017,3.34,1.53,.241)
    oil(*a.pt(-1.74,1.14,0.),0.)
    b.box('Collision',-1.74,1.14,-.12,.29,.29,3.197)
    p.mesh.save()
    q.mesh.save()


def dyes():
    """The upper threshold meets the original terrace at the east gate."""
    p,q=pair('DyerStair')
    for i,((x,h,_),(y,k,n)) in enumerate(zip(STAIR,STAIR[1:])):
        length=y-x
        f=p.sub(x,EAST_EXIT,h)
        g=q.sub(x,EAST_EXIT,h)
        g.profile('Collision',[(0.,-5.),(length,-5.),(length,k-h),(0.,0.)],0.,4.361)
        # Mortared substructure beneath the fine tread joints.
        f.profile('Rubble',[(0.,-5.),(length,-5.),(length,k-h-.112),(0.,-.112)],0.,3.76,.656)
        count=n or max(1,round(length/.792))
        depth=length/count
        for j in range(count):
            u=(j+.5)*depth
            z=(k-h)*(j+.52)/count
            for col in (-1,0,1):
                mat='Limestone' if (i*7+j*3+col)%11==2 else 'Steps' if n else 'WardManganaPaving'
                f.slab(mat,u,1.208*col,z,depth-.004,1.203,.341,.009,c=p.rng.uniform(.69,.887))
        for s in (-1,1):
            rail=s*1.972
            f.profile('Rubble',[(0.,-4.6),(length,-4.6),(length,k-h+.783),(0.,.783)],rail,.429,.757)
            g.profile('Collision',[(0.,-4.1),(length,-4.1),(length,k-h+.933),(0.,.933)],rail,.455)
            m=max(1,round(length/1.22))
            for j in range(m):
                a,b=length*j/m+.004,length*(j+1)/m-.004
                c,d=(k-h)*a/length+.914,(k-h)*b/length+.914
                f.profile('Bedrock',[(a,c-.157),(b,d-.157),(b,d),(a,c)],rail,.50,.793)
            if n==0 and i>0:
                pier(f.sub(.42,rail),g.sub(.42,rail),.59,1.267)
                if i in (2,6) and s==(-1 if i==2 else 1):
                    oil(*f.pt(.42,rail,1.325),0. if s<0 else 180.)
            if not i:
                pier(f.sub(-.21,rail),g.sub(-.21,rail),.728,1.893)
    p.mesh.save()
    q.mesh.save()


def build():
    quay()
    dyes()
    wicket()

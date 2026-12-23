"""Underplant existing east terraces, dress the three pergolas and soften the cuts.

Works only in the First Hill palace. No terrain changes, blocking geometry, street
actors, route or camera changes. The plant shapes are an artistic interpretation.
"""

from math import ceil, sin
from random import Random

from mason import Frame
import stonework as sw
import east_elysium_art as art


BEDS=frozenset(('FH_LiftedPavement','FH_HalfMoon','FH_ChurchWalk','FH_Bower',
                'FH_WaterGarden','FH_SeaReading','FH_SeaLoggias','FH_ShieldYard'))
MIXES=((0,1,3,4,5),(0,1,1,3),(1,2,4,4,5),(1,3,3,5),(0,2,4,5))


def _clump(p,i,x,y,z,a,width,depth,rise,limit=237.):
    p.instance(art.model('Leaf',i,art.herbs),x,y,z,a,k=(width,depth,rise),limit=limit)


def underplant(f,w,d,h,seed,kind):
    """Use the same frame and soil height as east_fabric.bed. Never consume its RNG."""
    if f.mesh.name not in BEDS:return
    rng=Random(53483+int(seed)+317*round(f.x)+819*round(f.y))
    mix=rng.choice(MIXES)
    w-=.17
    d-=.17
    nx,ny=ceil(w/3.541),ceil(d/3.541)
    dx,dy=w/nx,d/ny
    # Each drift spills into its neighbour, tapering before the marble coping.
    for j in range(ny):
        for i in range(nx):
            x=(i+.5-nx*.5+rng.uniform(-.058,.058))*dx
            y=(j+.5-ny*.5+rng.uniform(-.053,.053))*dy
            thick=rng.uniform(.649,.808)
            rx=min(dx*thick,(w*.5-abs(x))*.998)
            ry=min(dy*thick,(d*.5-abs(y))*.998)
            # Reduce the yaw as the bed grows narrower.
            turn=rng.choice((0.,180.))+rng.uniform(-17.,17.)*min(rx,ry)/max(rx,ry)
            rise=rng.uniform(.769,1.524) if kind!='low' else rng.uniform(.631,.873)
            _clump(f,rng.choice(mix),x,y,h,turn,rx,ry,rise)


def _orchard(f,rng,limit):
    """Open gaps by the irrigation slot, root bowls, fruit basket and picking ladder."""
    for sx in (-1,1):
        for sy in (-1,1):
            t=f.sub(sx*5.947,sy*6.804,.258)
            pockets=[(-1.947,-2.969,.767,1.348),(-1.966,-.077,.791,1.623),
                     (-1.977,2.792,.782,1.521),(2.24,2.847,.963,1.409),
                     (2.076,.049,.949,1.694),(2.158,-2.783,.981,1.431),
                     (.359,-3.477,1.594,.831),(-.274,3.501,1.617,.773)]
            if sx==sy:
                pockets.append((-.06,0.,1.631,1.267))
            for x,y,u,v in pockets:
                a=rng.choice((0.,180.))+rng.uniform(-5.,5.)
                _clump(t,rng.choice((0,1,2,4,5)),sx*x,sy*y,0.,a,u,v,rng.uniform(.59,1.12),limit)


def _raised(f,rng,limit):
    from east_garden_plants import QUARTERS, STEPS, _quarter
    for sx,sy in QUARTERS:
        t=_quarter(f,sx,sy)
        for i,(at,h) in enumerate(STEPS):
            # Keep the eastern 62 cm clear for the stepped waterway.
            typ=rng.choice((0,1,2,3,4))
            for x in (-2.582,-.312,1.91):
                _clump(t,typ,x,at,h-.039,rng.choice((0.,180.)),1.249,.719,
                       rng.uniform(.424,.691)+.078*i,limit)


def _pools(f,rng,limit):
    for sx in (-1,1):
        for sy in (-1,1):
            for j in (-1,1):
                _clump(f,rng.choice((0,3,5)),sx*5.831,sy*4.186+j*.986,.387,
                       rng.choice((0.,180.)),.702,1.029,rng.uniform(.649,.867),limit)


def _lattice(f,n,w,d,short=False):
    """Shade the battens. The foliage hangs deeper only at the side rails."""
    for s in (-1,1):
        for i in range(n):
            key=art.model('Shade',(i+int(s>0)+i//4)%3,art.shade)
            f.instance(key,0.,(i+.5-n*.5)*d,0.,180. if s<0 else 0.,
                       k=(w/5.338,d/5.58,.803 if short else 1.),limit=227.)
        if short:
            for i in range(n+1):
                key=art.model('Cane',(i+int(s>0))%2,art.climb)
                f.instance(key,w*.5*s,(i-n*.5)*d,-2.922,90. if s>0 else -90.,limit=167.)
        # Two open festoons either side of the light at each entrance.
        for side in (-1,1):
            key=art.model('Tendril',int(side==s),art.festoon)
            f.instance(key,0.,side*.5*n*d,0.,180. if s<0 else 0.,
                       k=(w/5.338,1.,.788 if short else 1.),limit=152.)


def _arbours():
    from east_grove_site import BOWER
    # Upper surface of the timber battens above the three different pavement levels.
    _lattice(Frame(None,-13.142,400.482,BOWER+3.47),2,5.429,4.1415,True)
    _lattice(Frame(None,123.3,364.,-9.32+3.977,90.),4,5.112,5.087)
    _lattice(Frame(None,166.,429.777,-13.6+3.977),8,5.338,5.58)


def _faces():
    """Existing west and east stairs interrupt these runs of wall."""
    for i,(x,y,a,w,h) in enumerate((
        (107.223,412.718,-90.,1.021,1.124),
        (107.223,417.332,-90.,.873,1.582),
        (107.223,420.938,-90.,.704,.871),
        (107.223,430.421,-90.,1.041,1.661),
        (107.223,435.619,-90.,1.263,1.302),
        (107.223,442.318,-90.,.889,1.581),
        (32.338,446.223,0.,.873,.872),
        (40.127,446.223,0.,1.248,.933),
        (45.143,446.223,0.,1.167,.749),
        (58.814,446.223,0.,.962,1.128),
        (67.344,446.223,0.,1.193,1.357),
        (86.743,446.223,0.,1.349,1.53),
        (97.021,446.223,0.,.907,1.02),
        (101.21,446.223,0.,1.092,1.787))):
        Frame(None).instance(art.model('Ivy',i%2,art.ivy),x,y,-4.51,a,k=(w,1.,h),limit=234.)


def _cuts():
    """Plant in sweeps on either side of the natural grade, leaving the centre open."""
    from district_land import ground_z
    from east_grove_canopy import BRAKE
    rng=Random(131737)
    banks=(
        # x, y, length, bearing, depth, inner bank
        (108.21,410.39,48.839,90.,8.02,-1),
        (130.51,410.39,48.839,90.,7.87,1),
        (107.81,335.21,46.881,0.,4.65,1),
        (107.81,347.48,46.881,0.,4.166,-1),
        (26.14,447.11,44.993,0.,4.139,1),
        (81.34,447.11,24.466,0.,4.338,1),
    )
    for j,(x,y,length,yaw,width,hand) in enumerate(banks):
        p=Frame(None,x,y,0.,yaw)
        n=round(length/2.97)
        gap=length/n
        for i in range(n):
            u=(i+.5+rng.uniform(-.087,.087))*gap
            k=.841+.217*sin(i*.619+j*1.118)+rng.uniform(-.086,.107)
            v=width*(.293 if width>6. else .479)
            top=rng.choice(MIXES)
            for t in range(3 if width>6. else 1):
                if t==2 and (k<.77 or i%7==1):continue
                offset=u
                if 0<i<n-1:offset+=.629*sin(i*1.97+j+t*.957)
                here=v*(1.+t*.891)+rng.uniform(-.276,.242)
                a,b,_=p.pt(offset,here*hand,0.)
                z=float(ground_z(a,b))
                h=k*(1.581-.179*t)
                turn=rng.choice((0.,180.))+rng.uniform(-17.,17.)
                if t==0 and k>.732:
                    p.instance(BRAKE,offset,here*hand,z-.051,turn,
                               k=(min(.929,offset/3.,(length-offset)/3.),.716,h),limit=215.)
                _clump(p,rng.choice(top),offset,here*hand,z-.072,turn,
                       min(2.243,offset,length-offset),
                       min(1.77,here,width-here),h+.185,218.)


def _midrange(rows):
    """Use exactly the existing bark transform and range for the internal leaf sprays."""
    from east_westwood_crowns import STOCK, _crown
    trees={tuple(r[:8]):r for r in rows if r[0] in ('FigBark','ShadeBark','GroveOakCrook')}
    paired={tuple(r[1:8]) for r in rows if r[0].startswith('FH_Westwood') and r[0].endswith('Spray')}
    for row in rows:
        key,x,y=row[:3]
        if key not in STOCK or not (24.<x<106. and 355.<y<527.):continue
        # Keep the two low forks above the visitors' turn and lower link in
        # their original form. No extra branches below rider head height.
        if key=='FigLeaves' and (round(x),round(y)) in ((50,392),(56,509)):continue
        if tuple(row[1:8]) in paired:continue
        support=trees.get((key.replace('Leaves','Bark'),*row[1:8]))
        if support is None:continue
        sw.chunks.append([_crown(key),*support[1:]])
        if key.endswith('Leaves'):row[8]=min(row[8],64.)


def build(world):
    start=len(sw.chunks)
    rows=sw.chunks[:]
    _midrange(rows)
    rng=Random(54871)
    stamps={'FH_EastGarden_Pool':_pools,'FH_EastGarden_Orchard':_orchard,
            'FH_EastGarden_Terraces':_raised}
    for r in rows:
        name,x,y,z,a,k=r[:6]
        if name in stamps and 355.<y<469. and 55.<x<218.:
            # Keep this garden's stone edging visible beyond its furthest leaf.
            # No change to the shared mesh, proxy, or other instances in the city.
            r[8]=max(r[8],236.)
            stamps[name](Frame(None,x,y,z,a,k),rng,r[8]-15.)
        elif name in ('FH_EastGarden_FruitTree0','FH_EastGarden_FruitTree1') and (
                (abs(x-148.)<8. and abs(y-422.)<10.) or
                (abs(x-196.)<11. and abs(y-364.)<8.) or
                (abs(x-197.)<11. and abs(y-419.)<8.)):
            key=art.model('Fruit',int(name[-1]),art.fruit)
            Frame(None).instance(key,x,y,z,a,k,limit=222.)
        elif name in ('FH_WestGardenHerbs0','FH_WestGardenHerbs1') and -25.<x<-5. and 394.<y<418.:
            _clump(Frame(None),rng.choice((0,1,3)),x,y,z,0.,1.832*k,1.284*r[6],.975)
    _arbours()
    _faces()
    _cuts()
    return dict(terracePlantings=len(sw.chunks)-start)

"""Distant Galata. The player remains in the walking district.

Build after Shore for the shared Bosporus material and tide-weathered
masonry. The settlements and vegetation are original scenery, not an
inventory of the city at the time of either monument.
"""
from mason import *
from galata_site import FORT,SUMMIT,BANK,SEA,bank,views
from galata_ground import inlet,slopes,terrain,roads
from galata_groves import groves
from galata_quay import fishing
from galata_fort import fort
from galata_tower import tower

def settlement(elevation):
    rng=random.Random(150982)
    used=[]
    def ok(u,v,r):
        if abs(u)<48.+r and abs(v)<52.+r:return False
        if roads(u,v)<3.+r:return False
        if hypot(u-SUMMIT[0],v-SUMMIT[1])<21.+r:return False
        if any(abs(x-u)<rad+r and abs(y-v)<rad+r for x,y,rad in used):return False
        return True
    def sites():
        # Ribbons of habitation on the protected slopes. Keep gaps for
        # plots and curved tracks between them. Sparse above the summit.
        for a,b,yaw,n,m in [(-93.,-137.,39.,6,3),(-52.,-203.,34.,7,3),
             (94.,-51.,-15.,7,3),(208.,-23.,9.,6,3),(329.,22.,7.,5,2),
             (39.,-258.,14.,7,2),(-126.,-326.,25.,8,3),(-174.,-389.,17.,4,3),
             (152.,-316.,-24.,5,2),(84.,-481.,-3.,5,2),(-55.,-457.,36.,4,3)]:
            for j in range(n):
                for k in range(m):
                    if rng.random()<.237:continue
                    p,q=rot(17.81*(j-n*.5)+rng.uniform(-1.,1.),
                            17.79*(k-m*.5)+rng.uniform(-1.,1.),yaw)
                    yield a+p,b+q,yaw+rng.uniform(-6.,6.)
    p=Frame(Piece('SykaiPlots',df=False),*FORT,SEA,BANK)
    for u,v,yaw in sites():
        x,y,_=bank(u,v,0)
        z=float(elevation(x,y))
        w=rng.uniform(.831,1.206)
        if z<SEA+2.01 or not ok(u,v,6.91*w):continue
        used.append((u,v,6.91*w))
        c=rng.randrange(12)
        place('Prospect'+str(c),(x,y,z-.06),BANK+yaw,w)
        if c%3==2:
            a=p.sub(u,v,z-SEA,yaw,w)
            a.box('OldBrick',0,5.422,-2.927,12.238,.493,3.824,c=.748)
            a.box('TileShade',0,5.42,.837,12.35,.64,.165,c=.685)
            a.box('Rubble',-6.05,0,-2.829,.413,10.442,3.791,c=.721)
    p.mesh.save()
    for j in range(346):
        u=rng.uniform(-416.,671.)
        v=rng.uniform(-963.,53.)
        x,y,_=bank(u,v,0.)
        z=float(elevation(x,y))
        if z<SEA+1.4 or not ok(u,v,2.62):continue
        k=rng.randrange(5)
        used.append((u,v,2.624))
        place('DistantTree'+str(k),(x,y,z-.394),rng.random()*360,rng.uniform(.86,1.638))
    groves(elevation,ok,used)
    for u,v,yaw,k in [(-73.,54.,15.,.834),(68.,59.,118.,.767),(171.,152.,149.,1.272),
                      (87.,274.,24.,.98),(-281.,136.,47.,1.26),(-460.,78.,68.,1.117)]:
        x,y,z=bank(u,v,0.)
        if elevation(x,y)<SEA-2.:place('Lateen',(x,y,z),BANK+yaw,k)

def galata():
    height=terrain()
    inlet()
    slopes(height)
    settlement(height)
    fishing(height)
    fort()
    tower()
    views()

"""Rural plots on the landward side of the Kastellion.

A set of planted slopes viewed from the Horn. The individual plots are
inventions, including the relative abundance of fruit and vine rows.
"""
from mason import *
from galata_site import bank,BANK,FORT,SEA

def clump(key):
    """Sparse edge sprays around the denser, shaded centre of a bush."""
    f=Frame(Piece('SykaiBush'+str(key),df=False))
    r=f.rng
    tall=key==2
    height=(1.67,1.24,2.61)[key]
    radius=(1.778,1.128,1.34)[key]
    cols=[(.721,.784,.643),(.923,.921,.633),(.527,.687,.563)]
    col=cols[key]
    def tint(v):return shade(tuple(min(255,round(255*a*v)) for a in col))
    for k in range(7):
        phi=2.4*k
        x,y,z=circle(0,0,radius*r.uniform(.201,.661) if k else 0.,phi,
                     height*(r.uniform(.229,.571) if k else .653))
        f.rod('Stem',(.183*x,.183*y,-.48),(x,y,z),.068 if tall else .046,end=.37,c=.587,n=5)
        for i in range(12):
            a=i*2.399+phi
            u,v,w=circle(x,y,r.uniform(.117,.658)*radius,a,z+r.uniform(-.56,.31)*height)
            tip=circle(u,v,.422*radius,a,w+r.uniform(.412,.773)*height)
            wide=r.uniform(.267,.627)*radius
            a+=r.uniform(-.67,.67)
            dx,dy=wide*sin(a),-wide*cos(a)
            low=tint(r.uniform(.384,.657))
            high=tint(r.uniform(.713,1.109))
            f.face('Garden_tree_small_02_leaves',[(u+dx,v+dy,w),(u-dx,v-dy,w),
                   plus(tip,(-dx,-dy,0.)),plus(tip,(dx,dy,0.))],[low,low,high,high],
                   [(.016,.991),(.483,.991),(.483,.033),(.016,.033)],
                   [unit((cos(a)+s*dx,sin(a)+s*dy,z1)) for s,z1 in
                    [(1,-.14),(-1,-.14),(-1,.63),(1,.63)]])
    f.mesh.save(False)

def groves(elevation,available,sites):
    for k in range(3):clump(k)
    rng=random.Random(584475)
    def level(u,v):
        x,y,_=bank(u,v,0.)
        return float(elevation(x,y))-SEA
    def plant(key,u,v,k,sink=.189):
        z=level(u,v)
        if z<1.:return
        place(key,bank(u,v,z-sink),rng.random()*360.,k)
    def tree(u,v,k,pine=False):
        if not available(u,v,2.61*k) or level(u,v)<1.27:return
        plant('DistantTree'+str(rng.randrange(2) if pine else rng.randrange(2,5)),u,v,k,.491)
        sites.append((u,v,2.61*k))
    # Keep the steeper slopes and the road open between groups.
    for a,b,n,yaw,spacing in [
            (-97.,-231.,34,19.,8.),(78.,-171.,43,-18.,9.),
            (-83.,-61.,16,33.,7.),(31.,-93.,23,12.,6.7),
            (169.,-122.,33,17.,8.),(271.,-111.,27,-9.,7.8),
            (-186.,-249.,32,38.,8.5),(119.,-442.,30,-9.,8.),
            (68.,-310.,24,-17.,7.5),(14.,-430.,28,10.,6.3),
            (-76.,-384.,35,20.,8.),(154.,-527.,43,-11.,9.2)]:
        for i in range(n):
            if rng.random()<.193:continue
            du,dv=rot((i%7-3+rng.uniform(-.177,.177))*spacing,
                      (i//7-2+rng.uniform(-.163,.163))*spacing,yaw)
            tree(a+du,b+dv,rng.uniform(.741,1.138),i%7==0 and i//7%2==0)
    # Upright trees behind the outbuildings with a few older specimens.
    for i in range(107):
        u,v=rng.uniform(-248.,192.),rng.uniform(-550.,-50.)
        tree(u,v,rng.uniform(.813,1.454),i%3!=0)
    # Dry-stone plot boundaries, stepped with the hill. Leave gaps for
    # the paths, house walls and planting, including at the summit.
    f=Frame(Piece('SykaiGardens',df=False),*FORT,SEA,BANK)
    for a,b,angle,length in [
            (-163.,-169.,39.,148.),(-125.,-116.,31.,101.),(-39.,-153.,6.,102.),
            (-70.,-203.,109.,83.),(14.,-130.,14.,88.),(49.,-211.,-15.,82.),
            (52.,-83.,10.,113.),(45.,-34.,23.,162.),(72.,-10.,19.,81.),
            (92.,-300.,-13.,99.),(122.,-254.,72.,185.),(-53.,-331.,7.,98.),
            (-87.,-436.,18.,148.),(-61.,-358.,-5.,97.),(85.,-363.,9.,117.),
            (107.,-422.,-9.,85.),(76.,-507.,78.,81.),(7.,-493.,6.,130.)]:
        count=round(length/2.712)
        k=length/count
        offsets=[rot((i+.5)*k,0.,angle) for i in range(count)]
        for i,(du,dv) in enumerate(offsets):
            u,v=a+du,b+dv
            z=level(u,v)
            if z<2.131 or not available(u,v,1.311):continue
            q=f.sub(u,v,z,angle)
            h=.81+.162*cos(i*.178)+rng.uniform(-.158,.197)
            q.box('Rubble',0,0,-1.49,k+.059,.681,h+1.49,c=rng.uniform(.591,.91))
            q.slab('Bedrock',0,0,h+.121,k+.021,.731,.179,c=rng.uniform(.558,.84))
            if rng.random()<.617:
                bx,by=rot(0.,-1.35,angle)
                plant('SykaiBush'+str(i%3),u+bx,v+by,rng.uniform(.598,1.186))
    f.mesh.save()
    # Densify the farmed hillside with lower foliage and vines. A little
    # offset between stems breaks the apparent repetition from the water.
    for a,b,yaw,n,m in [(-41.,-262.,27.,12,6),(87.,-253.,-25.,9,8),
             (57.,-128.,16.,10,5),(25.,-351.,-7.,8,5),(132.,-401.,9.,13,7)]:
        for i in range(n):
            for j in range(m):
                if rng.random()<.105:continue
                du,dv=rot(i*2.857+rng.uniform(-.38,.38),j*4.841+.061*i,yaw)
                u,v=a+du,b+dv
                if available(u,v,1.37):plant('SykaiBush1',u,v,rng.uniform(.661,1.093))
    for a,b in [(-112.,-614.),(21.,-518.),(209.,-661.),(-411.,-781.),
                (-144.,-539.),(147.,-549.),(-28.,-730.),(141.,-773.),
                (423.,-453.),(-211.,-353.),(-242.,-247.),(197.,-231.),
                (-29.,-111.),(-118.,-276.),(-27.,-336.),(35.,-392.),
                (-81.,-139.),(57.,-98.),(120.,-38.),(223.,-68.)]:
        for i in range(38):
            u,v=a+rng.gauss(0.,46.),b+rng.gauss(0.,23.)
            if not available(u,v,1.67):continue
            plant('SykaiBush'+str(rng.randrange(3)),u,v,
                  rng.uniform(.819,1.7)*(2.41 if b<-501 else 1.))

"""Two fishing stages and a rocky margin for the comparison views.

They share the working waterfront's boat construction and wet material
recipes. The stages are scenery. No new navigation or simulated hulls.
"""
from mason import *
from galata_site import FORT,SEA,BANK,bank
from tidewear import Exposed
from ships import hull,planking,rudders,spar
from wharf import cord,coil

def pots(p):
    for i in range(4):
        a=p.sub((i%2)*.551,(i//2)*.59,0.,i*39.,.908+i*.037)
        a.lathe('Pottery',0,0,0.,[(0.,.095),(.243,.211),(.503,.231),
                (.657,.136),(.687,.059),(.753,.058),(.764,.074),(.786,.074)],10,c=.677+.095*i)
        a.drum('Wood',0,0,.786,.049,.028,9,c=.526)
        for s in (-1,1):
            a.rod('Pottery',(s*.198,0,.537),(s*.184,0,.722),.028,n=6,c=.866)
            a.rod('Pottery',(s*.184,0,.722),(s*.059,0,.729),.028,n=6,c=.866)

def awning(f):
    # Wind-worn cloth on two pairs of unlike poles.
    for s in (-1,1):
        for t in (-1,1):
            f.rod('Wood',(s*2.03,t*2.318,-1.),(s*2.03,t*2.318,2.69+s*.29),
                  .094,n=7,c=.704,end=.72)
        f.rod('Wood',(s*2.03,-2.56,2.51+s*.29),(s*2.03,2.56,2.51+s*.29),.067,n=7,c=.717)
    def at(u,v):
        return (2.03*u,2.32*v,2.569+.29*u-.403*(1.-u*u)*(1.-.612*v*v)+.06*cos(23*v))
    for i in range(8):
        for j in range(12):
            x,y=i/4.-1.,j/6.-1.
            f.face('OiledCloth' if j not in (1,10) else 'ReefBand',
                   [at(x,y),at(x+.25,y),at(x+.25,y+1./6.),at(x,y+1./6.)],.796)
    pots(f.sub(-1.33,-1.21))
    for s in (-1,1):
        f.box('Wood',1.23,s*.572,0,1.212,1.047,.694,.036,c=.778,grain=1)
        for z in (.131,.524):f.box('Cedar',1.23,s*.572,z,1.287,1.109,.101,c=.712)

def jetty(f,long):
    count=10 if long else 7
    w=3.737 if long else 2.857
    for i in range(count):
        y=-11.+i*3.169
        f.box('OldDoor',0,y,.552,w+.413,.342,.318,c=.617)
        for side in (-1,1):
            x=side*(w*.5-.147)
            h=1.542+f.rng.random()*.198
            f.rod('Wood',(x,y,-3.86),(x,y,h),.188,n=8,c=.712,end=.88)
            f.drum('Iron',x,y,h-.211,.179,.11,9,c=.737)
            if i+1<count:
                f.beam('Cedar',(x,y,.686),(x,y+3.169,.686),.267,.334,c=.757)
                if i>1:f.beam('OldDoor',(x,y,.651),(x,y+3.169,-.85),.169,c=.698)
    for i in range(10*(count-1)+3):
        f.box('Wood',0,-11.317+i*.3169,.848,w,.308,.168,c=f.rng.uniform(.572,.907),grain=1)
    end=-11.+(count-1)*3.169
    if long:awning(f.sub(0,-5.718,1.021))
    else:pots(f.sub(-.96,2.499,1.021))
    coil(f,.42,end-.74,1.028,.405,4,18.)
    # Short lines to the outer piles. No state shared with the vessels
    # that can be boarded on the opposite shore.
    for s in (-1,1):
        merchant=s==1 and long
        length,beam,deck=(9.24,2.64,.679) if merchant else (5.71,1.853,.239)
        x=s*(w*.5+beam*.5+.707)
        y=end-4.89 if merchant else end-2.934
        g=f.sub(x,y,0.,90.)
        hull(g,length,beam,deck,not merchant,'OakBlue' if merchant else 'OakRed')
        planking(g,length,beam,deck,not merchant)
        if merchant:
            rudders(g,length,beam,deck)
            top,_,high=spar(g,.437,deck,beam,.678)
            cord(g,top,(4.331,0.,1.965),.028,.106)
            cord(g,high,(-4.326,.213,2.073),.024,.161)
        else:
            coil(g,0.615,0.,deck+.021,.218,3,64.)
        for k in (-1,1):
            cord(f,(x,y+k*length*.425,deck+.583),
                 (s*(w*.5-.147),end-(0. if k>0 else (9.507 if merchant else 6.338)),1.37),
                 .035,.182)
    f.mesh.flush()

def margin(elevation):
    # Sample the same surface used to build the headland. Drift between
    # successive clumps, with a clear landing at each timber stage.
    f=Frame(Exposed('SykaiStones',df=False),*FORT,SEA,BANK)
    rng=f.rng
    u=np.arange(-202.,246.,.5)
    v=np.zeros_like(u)
    lo,hi=v-201.,v+131.
    for j in range(14):
        v=.5*(lo+hi)
        land=elevation(*bank(u,v,0.)[:2])>SEA
        lo,hi=np.where(land,v,lo),np.where(land,hi,v)
    for i in range(122):
        a=rng.uniform(-184.,217.)
        if abs(a)<32. or abs(a-63.)<11. or abs(a+72.)<13.:continue
        for j in range(rng.randint(4,10)):
            x=a+rng.gauss(0.,2.11)
            y=np.interp(x,u,v)+rng.gauss(1.,2.11)
            z=float(elevation(*bank(x,y,0.)[:2]))-SEA
            r=rng.uniform(.356,1.851)*(.63+.38*cos(.129*x)**2)
            g=f.sub(x,y,z-.165,rng.uniform(-88.,104.),r)
            # Broken tilted blocks with flat facets and a paler upper rim.
            a0=rng.random()
            d=rng.uniform(.428,.906)
            rings=[]
            for k,(h,w) in enumerate(((-.62,.781),(.154,1.),(.487,.696),(.617,.327))):
                pts=[]
                for q in range(7):
                    t=tau*q/7.+.067*k
                    b=w*(1.+.139*cos(3.*t+a0)+rng.uniform(-.087,.101))
                    pts.append((b*cos(t),d*b*sin(t),h+.138*cos(t+a0)+rng.uniform(-.074,.059)))
                rings.append(pts)
            m=rng.choice(('LichenFace','MossFace','Bedrock'))
            tone=rng.uniform(.47,.832)
            for k,(p,q) in enumerate(zip(rings,rings[1:])):
                for h in range(7):
                    g.face(m,[p[h-1],p[h],q[h],q[h-1]],tone*(.71+.138*k))
            g.face(m,rings[-1],tone)
        if i%14==0:f.mesh.flush()
    f.mesh.save()

def fishing(elevation):
    p=Frame(Exposed('SykaiStages',df=False),*FORT,SEA,BANK)
    jetty(p.sub(-72.,-42.,0.,28.),False)
    jetty(p.sub(63.,21.,0.,11.),True)
    p.mesh.save()
    margin(elevation)

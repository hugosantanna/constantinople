"""Street fittings west of the crossing. All distances in the Mese frame."""
from lanes import *
from avenue import piers,portico

# Small trestles between columns. The arcade and the approach to each
# shop are still passable. Keep all wares clear of the central carriageway.
TABLES=[
    (-24.12,6.513,'grocer'),(-39.171,-6.492,'druggist'),
    (-48.489,6.512,'cloth'),(-65.051,-6.491,'tavern'),
    (-75.351,6.517,'silversmith'),(-86.241,-6.533,'dyer'),
    (-110.694,-7.311,'grocer'),(-105.126,7.179,'cloth'),
    (-116.812,7.119,'tavern'),(-120.319,-7.162,'potter')]
def trestles(p,q):
    from house import counter
    for j,(x,y,kind) in enumerate(TABLES):
        angle=180. if y>0 else .0
        a=p.sub(x,y,.012,angle);b=q.sub(x,y,.012,angle)
        if j not in (0,2,5,6):
            counter(a,.0,.0,kind)
            b.box('Collision',0,0,-.082,1.876,.711,.963)
        else:
            for i in range(3):
                k=i-1
                f=a.sub(k*.576,.097*sin(i*3.688),0.,-3+7*i)
                if j in (0,6):
                    f.instance(['ReedGrapes','ReedGrain','ReedGreen','ReedFruit'][(j+i)%4],k=.947,limit=51.)
                else:
                    f.instance('PlankBox',k=.866,limit=58.)
                    for n in range(2):
                        f.rod(['Indigo','Cinnabar','Saffron','Ivy','Flax'][(j+n+i)%5],(.123*(2*n-1),-.236,.532),(.123*(2*n-1),.25,.532),.117,n=18)
                        f.rod('Rope',(.123*(2*n-1),-.008,.532),(.123*(2*n-1),.009,.532),.121,n=18)
            b.box('Collision',0,.0,-.053,1.71,.574,.409 if j in (0,6) else .712)
        if j>5:
            a.instance('ReedGreen',1.31,-.021,.0,16.,1.19,41.)
            b.drum('Collision',1.31,-.021,.0,.28,.416,9)
    # A sheltered planter marks the end on the opposite pavement.
    p.instance('Storage',-12.762,-8.293,.024,9.,.971,limit=64.)
    herbs(p,p.rng,-12.762,-8.293,.874,'Fern',1.327)
    q.drum('Collision',-12.762,-8.293,.009,.286,.971,n=9)

def crossing(p,q,s):
    from plots import REQUESTS
    a=p.sub(a=180 if s>0 else 0);b=q.sub(a=180 if s>0 else 0)
    start=97.38 if s>0 else -138.
    house_line(a,0.,-12.15,start,138. if s>0 else -97.38,
               [1,8,12,7,6] if s>0 else [0,5,2,8,11],12+s,.078,True)
    rows=[]
    for house0 in REQUESTS[-5:]:
        w=house0['w']
        rows.append((start+w*.5,w,12.15,0))
        start+=w
    portico(a.sub(y=-6.38,z=.012),b.sub(y=-6.38,z=.012),piers(rows),6.12,arched=s==1)
    paving(p,q,-118.226,s*10.833,46.931,3.566,'PaleFlags',.009,.722)
    paving(p,q,-106.012,s*25.326,16.59,12.39,'Shady',-.028,.752)
    paving(p,q,-106.737,s*25.792,14.473,10.984,'Gravel',-.025,.836)
    # A throat opens from the lane between the end buildings.
    support_wall(p,q,-114.143,s*25.116,13.011,-90.,3.072,'Rubble',doors=(1,))
    support_wall(p,q,-106.462,s*31.392,15.947,0 if s<0 else 180.,3.344,'OldBrick',doors=(0,3))
    support_wall(p,q,-99.141,s*30.532,13.244,-90.,3.097,'Rubble')
    support_wall(p,q,-105.661,s*19.881,17.11,180 if s<0 else 0,2.951,'Battered',doors=(0,3))
    support_wall(p,q,-125.936,s*19.808,24.289,0,2.836,'Rubble',roots=False)
    support_wall(p,q,-138.384,s*16.524,7.933,90.,3.111,'OldBrick',roots=False)
    for j in range(3):
        tree(p,'Pillar' if j%2 else 'Orchard',-111.412+j*4.574,s*33.814,-.451,-42.+j*27.,1.349+j*.131)
    tree(p,'Pillar',-100.926,s*29.116,-.049,53.,1.231,proxy=q)
    for j in range(2):pots(p,-101.271-j*.652,s*30.11,-.033,j,'Bloom',1.22,61*j-33.)

def paving_works(p,q):
    from market import park
    # A line of freshly delivered drums and bedding stones in the last
    # playable bay, with trestles, cart and the road continuing beyond.
    for j,y in enumerate([-11.133,-8.224,-5.179,-2.376,.635,3.424,6.327,9.591,11.764]):
        # The two end shafts on the Mese have broad square bases. Set
        # the staging trestle and two adjacent stacks east of both feet.
        x=-136.912-.384*sin(j*1.68)+(.964 if j in (1,2,6,7) else 0.)
        a=p.sub(x,y,.0,-1.842+4.97*cos(j))
        b=q.sub(x,y,.0,-1.842+4.97*cos(j))
        if j in (2,4,5,7):
            for k in [-1,1]:
                a.box('Cedar',0,.817*k,.001,1.734,.227,.167,.016,c=.657,grain=1)
                a.box('Pine',.519,.817*k,.143,.277,.209,.239,.01,c=.753,grain=3)
            a.rod('Proconnesian' if j%2 else 'Limestone',(.0,-1.635,.713),(.0,1.642,.713),.559,n=24,c=.839,end=.917)
            for s in (-1,1):
                a.rod('Bedrock',(0,s*1.631,.713),(0,s*1.671,.713),.437,n=19,c=.753)
                for m in range(4):
                    u=.793*s+m*.036
                    a.rod('Rope',(0,u,.713),(0,u+.026,.713),.561-.013*s,n=24,c=.69)
            b.box('Collision',0,0,-.046,1.124,3.328,1.296)
        else:
            height=0.
            for n in range(3+(j%2)):
                h=a.rng.uniform(.273,.427)
                for k in (-1,1):
                    a.box(a.rng.choice(['Bedrock','MarbleCut','Limestone']),.03*cos(n*.84),k*.779,height,1.37,1.534,h-.009,.039,c=a.rng.uniform(.691,.873),chip=1.328,offset=True)
                height+=h
            b.box('Collision',0,0,-.07,1.327,3.09,height+.061)
    park(p,q,-132.014,-4.164,-.026,38.86,.974,'stone')
    for j in range(2):
        p.sub(-132.014,-4.164,-.026,38.86,.974).box('Limestone',0.,.0,.792+j*.374,1.741,1.122,.372,.021,c=.749,chip=1.217)
    for j in range(2):
        for s in [-1,1]:
            f=p.sub(-133.372+j*1.212,s*(8.836+j*.471),.013,21+j*11)
            for k in range(3):f.box('MarbleCut',0,0,.137*k,.936,1.068,.132,.018,c=.718,chip=1.311)
            q.box('Collision',-133.372+j*1.212,s*(8.836+j*.471),.0,1.04,1.13,.412)
    # Thin footprints of the last masonry courses against the abutments.
    for s in (-1,1):
        p.box('OldBrick',-137.316,12.394*s,-.184,1.727,1.098,3.611,.014,c=.784)
        q.box('Collision',-137.316,12.394*s,-.184,1.727,1.098,3.611)


def road_rise(p):
    # Beyond the works only. Repeated bays, a gentle grade and bend rather
    # than a wall across the vanishing point. No individual doorway actors.
    for i in range(5):
        f=Frame(Piece('FarMese'+str(i),df=False))
        h=[8.94,10.417,9.14,11.276,7.965][i]
        m=['RedLime','OldBrick','Ivory','Rubble','Ash'][i]
        w=8.8
        f.box(m,0,-8.957,-.779,w+.011,7.122,h+.787,c=.842)
        f.box('Bedrock',0,-5.321,-.711,w,.284,1.341,c=.682)
        f.box('Wood',0,-4.986,3.419,w,.369,.274,c=.639)
        for j in range(3):
            x=(j-1)*2.866
            f.box('Dark',x,-5.36,-.369,1.71,.194,2.925,c=.637)
            for z in (4.118,h-1.934):
                f.box('Dark',x,-5.334,z,.94,.204,1.283,c=.631)
                f.box('Bedrock',x,-5.237,z-.101,1.24,.314,.153,c=.759)
                f.box('Cedar',x,-5.243,z+1.232,1.19,.302,.167,c=.741)
        for x in (-2.2,2.2):
            f.drum('Bedrock',x,0,-.721,.423,1.242,n=10)
            f.drum('Limestone' if i%2 else 'Cipollino',x,0,.423,.337,4.09,14,c=.86,top=.274)
            f.box('MarbleCut',x,0,4.418,.843,.841,.366,c=.879)
            f.spandrel('OldBrick',x+2.2,0,4.772,2.196,.701,6.251,13,.794,1.196)
            f.arch('ArchBrick',x+2.2,.282,4.775,2.141,.267,.301,.874,12,rise=1.176)
            f.box('Limestone',x,-2.517,6.158,4.414,6.311,.164,c=.799)
            f.box('Lead',x,-2.467,6.303,4.418,6.298,.124,c=.777)
        f.box('Tiles',0,-8.799,h,w+.123,7.961,.366,c=.74)
        for s in (-1,1):
            f.sub(0,-8.799,h+.197,90.).beam('Tiles',(s*3.98,0,.0),(.0,0,1.43),w+.083,.247,c=.787)
        f.mesh.save(False)
    # Road and verges share one continuous cross-section.
    def point(t,y):
        u=max(.0,t-154.)
        return (-t,y+.00167*u*u,-.071+.059*u)
    for j in range(19):
        start=138.131+j*8.8
        t=start+4.4
        angle=degrees(atan2(-.00334*max(0.,t-154.),1.))
        for s in (-1,1):
            p.instance('FarMese'+str((j*7+s+(j//3))%5),*point(t,s*6.38),angle+(180 if s>0 else 0))
        for u,v in [(-42.,-5.3),(-5.3,5.3),(5.3,42.)]:
            p.face('Setts' if abs(u+v)>.1 else 'Causeway',[point(x,y)for x,y in [(start,u),(start,v),(start+8.8,v),(start+8.8,u)]],.829)
    p.mesh.flush()
def west_inspections():
    path=[view('Road',-88.3,2.711,-.025,1,173,2.2)]
    for name,x,y,yaw in [
        ('Crossing',-97.82,2.84,147),('Order',-113.713,2.95,139),
        ('Drums',-128.71,1.83,181),('Uphill',-134.258,2.623,180),
        ('Back',-129.211,1.41,-45),('West',-113.91,1.254,-11),
        ('North',-92.775,-1.356,-91),('_Lane',-92.87,-21.409,180),
        ('Workshop',-101.208,-21.939,-158),('Clay',-104.346,-24.696,-148),
        ('Passage',-101.483,-22.346,4),('_Exit',-92.879,-21.622,83),
        ('Street',-92.77,1.67,111),('South',-92.717,21.464,157),
        ('Cloth',-101.774,21.835,132),('Dry',-105.924,24.829,177),
        ('Tubs',-106.736,27.146,102),('_Step',-102.371,22.706,61),
        ('Shop',-92.463,21.996,-57),('Colonnade',-92.661,4.481,-1)]:
        path.append(view(name,x,y,-.02,3 if name not in ('Clay','Tubs') else -22,yaw,1.131,False))
    inspection('WesternWalk',path)

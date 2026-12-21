"""Household gardens, their working edges and a few places to stop in shade."""
from math import cos,sin,pi

from east_households_plan import datum
from east_households_rooms import fruit
from first_hill_garden import pot
from monastery_front_work import bench, herb, vessel, bowl
from quarters_yards import jar, pannier, leaf, crown
from quay_trades import oil_dish


def grade(f, x=0., y=0.):
    return datum(*f.pt(x,y,0.)[:2])-f.z


def private(parts,a,v):
    """Keep the survey's inherited latch and offset, including on hill lots."""
    f,q,b = (a.frame(g.mesh) for g in parts)
    side = -1 if (a.x-v['pose'][0])*f.c + (a.y-v['pose'][1])*f.s > .01 else 1
    seed = v['seed']
    x = side*(1.913+.194*((seed>>1)%4))
    z = grade(f,x,.528)+.081
    mode = seed%7
    if v['model'].startswith('QuarterHill'):
        # The far shell has no close joinery. Give its closed domestic
        # panel a real jamb, an iron strap and a weathered sill.
        index = int(v['model'][-1])
        extent = (1.22,1.71,1.03,1.44)[index%4]*v['pose'][4]
        h = 2.16 if index%2 else 2.02
        for sign in (-1,1):
            f.box('WardEastTimber',sign*(extent*.5+.056),.047,-.136,.11,.14,h+.174,.008,c=.706,grain=3)
        f.box('Limestone',0.,.056,h,extent+.42,.227,.176,.011,c=.788)
        f.slab('Blocks',0.,.271,.057,extent+.32,.668,.495,.013,c=.72)
        for z0 in (.446,1.61):
            q.box('Iron',-.187*extent,.047,z0,.55*extent,.061,.051,.004,c=.692)
        q.rod('Iron',(.224,.018,.998),(.224,.126,.998),.041,n=7)
    if mode in (0,1,2):
        f.drum('Battered',x,.528,z-.485,.287,.487,n=9,c=.726)
        f.drum('PaleBrick',x,.528,z-.003,.297,.088,n=9,c=.784)
        pot(f,x,.528,z+.085,('rose','herbs','iris')[mode],seed%360,.76+.046*(a.u%5),False)
        b.drum('Collision',x,.528,z-.245,.25,.649,n=8)
    elif mode in (3,4):
        # A load left on the doorstep, behind the path to the latch.
        f.slab('Rubble',x,.525,z,.953,.632,.611,c=.692)
        b.box('Collision',x,.525,z-.513,.941,.6,.944)
        if mode==3:
            pannier(q.sub(x-.142,.518,z+.065,seed%27),True)
            vessel(q.sub(x+.302,.583,z,a=236.,k=.701),'CreamSlip')
        else:
            jar(q.sub(x,.498,z+.119,seed%80),'Amphora')
    elif mode==5:
        oil_dish(q.sub(x,.143,2.528))
    else:
        q.rod('Cedar',(x-.67,.286,2.256),(x+.67,.286,2.256),.035,n=7)
        for n in (-1.,1.):
            q.beam('Iron',(x+n*.574,.054,2.109),(x+n*.574,.28,2.246),.036,.041)
        for j in range(3):
            herb(q.sub(x+(j-1)*.34,.283,2.249,a=61*j,k=.78+.164*(j%2)),hanging=True)
    return mode


def fruitwood(p,q,b,kind):
    """A forked fruit tree, with the lowest fruit growing on the branch."""
    height = (4.108,3.891,4.723)[kind%3]
    crown(p,height,1.237,False)
    for j in range(20):
        a = j*2.39996+kind*.635
        r = .739+.274*sin(a*2.+kind)
        branch=(r*cos(a),r*sin(a),height*(.463+.083*cos(5.*a)))
        p.rod('Bark',(.024,.02,height*.381),branch,.024,n=5,end=.194)
        leaf(p,*branch,.396,.629+.18*sin(a*3.),a)
    b.drum('Collision',0.,0.,-.247,.138,2.208,n=7)
    for i in range(5):
        a = i*2.39996
        stem = (.46*cos(a),.46*sin(a),height*.55)
        end = (1.03*cos(a+.124),1.03*sin(a+.124),height*(.527+.058*sin(4.*a)))
        p.rod('Bark',stem,end,.037,n=5,end=.54)
        for j in range(3):
            v = (end[0]+.124*(j-1),end[1]-.077*(j-1),end[2]-.177+.051*sin(i+j))
            q.rod('Bark',end,v,.007,n=4)
            q.round('Apples' if kind%2 else 'Ochre',*v[:2],v[2]-.112,
                    .058,.126,n=7,c=.738+.176*(j==1))
        for j in range(4):
            leaf(p,*end,.226,.49,a+j*1.568)


def bed(p,q,b,n):
    """Stone edged earth and tied stools of herbs in a working garden."""
    cap = .286
    for side in (-1.,1.):
        for j in range(5):
            y=(j-2)*.561
            p.box('PaleBrick' if (j+n)%3 else 'Rubble',side*.489,y,-.735,
                  .178,.552,1.041,.011,.694+.063*(j%2))
        p.box('Blocks',0.,side*1.476,-.589,1.149,.161,.905,.008,.767)
    p.slab('ClayLoam',0.,0.,cap,1.004,2.853,.524,c=.542)
    b.box('Collision',0.,0.,-.46,1.14,3.077,.771)
    for i in range(7):
        x = -.224+.448*(i%2)
        f=q.sub(x,.362*(i-3),cap-.015,36*i)
        for j in range(7):
            t=j*2.39996
            leaf(f,.117*cos(t),.127*sin(t),0.,.164,.354+.179*cos(t*3.),
                 t,'Garden_shrub_sorrel_01')
        if (i+n)%2:
            # Tiny flowering heads, in several colours on the same soil.
            u,v,h=.09*cos(i),.081*sin(i),.46+.08*sin(n+i)
            f.rod('VineGreen',(0.,0.,.03),(u,v,h),.009,n=4)
            for j in range(5):
                a=2*pi*j/5.
                f.round(('Saffron','MilkCloth','DyerRed')[n%3],u+.024*cos(a),
                        v+.024*sin(a),h-.012,.021,.028,n=5,c=.938)

def well(p,q,b):
    # Low, cut limestone lip with a worn rope guide and its returning bucket.
    p.drum('Rubble',0.,0.,-.703,.687,1.289,n=14,c=.749)
    p.drum('Char',0.,0.,.586,.526,.016,n=18,c=.46)
    p.drum('OilInJade',0.,0.,.606,.416,.006,n=16,c=.418)
    for j in range(14):
        h=j*360./14.
        f=p.sub(a=h)
        f.box('Blocks',.602,0.,.556,.234,.25,.227,.014,.756+.095*(j%4==1))
        f.box('Limestone',.608,0.,.781,.253,.254,.107,.009,.784)
    b.drum('Collision',0.,0.,-.455,.718,1.341,n=14)
    for s in (-1,1):
        p.box('Cedar',.812*s,0.,-.348,.144,.165,2.361,.009,c=.648,grain=3)
        q.rod('Iron',(.812*s,-.132,1.692),(.812*s,.132,1.692),.039,n=7)
        b.box('Collision',.812*s,0.,-.213,.144,.165,2.216)
    p.rod('WardEastTimber',(-1.138,0.,1.778),(1.009,0.,1.778),.072,n=10)
    q.rod('Cedar',(-1.047,0.,1.778),(-1.044,.144,1.528),.041,n=8)
    q.rod('Cedar',(-1.045,.144,1.528),(-1.259,.144,1.528),.033,n=7)
    for j in range(7):
        x=(j-3)*.021
        for k in range(12):
            t=k*pi/6.
            q.rod('Rope',(x,.079*cos(t),1.778+.079*sin(t)),
                  (x,.079*cos(t+pi/6.),1.778+.079*sin(t+pi/6.)),.009,n=5)
    q.rod('Rope',(0.,.078,1.772),(.018,.069,1.227),.012,n=6)
    q.drum('Cedar',.018,.069,.941,.114,.213,10,.824,top=.151)
    for s in (-1,1):
        q.rod('Iron',(.018,.069,1.227),(.018+s*.143,.069,1.137),.011,n=5)
    for h,r in ((.976,.123),(1.127,.147)):
        q.ring('Iron',.018,.069,h,r,.009,n=10,sides=5)


def beams(p,q,b,span,deep,h,closed=False):
    """Open on all four sides. A weather roof or a filtering vine canopy."""
    for x in (-span,span):
        for y in (-deep,deep):
            p.box('Rubble',x,y,-.813,.421,.426,1.117,.009,c=.74)
            p.box('Blocks',x,y,.304,.472,.469,.116,.013,c=.809)
            p.box('WardEastTimber',x,y,.42,.195,.191,h-.396,.011,.727,grain=3)
            p.beam('Cedar',(x,y,h-.721),(.74*x,y,h-.076),.102,.107,.66)
            b.box('Collision',x,y,-.652,.418,.423,1.072)
            b.box('Collision',x,y,.413,.201,.202,h-.367)
            for z in (.525,h-.374):
                q.box('Iron',x,y,z,.213,.213,.039,.003,c=.681)
        p.box('Cedar',x,0.,h-.047,.227,2*deep+.378,.171,.009,.765,grain=2)
    for y in (-deep,deep):
        p.box('WardEastTimber',0.,y,h,2*span+.652,.242,.194,.014,c=.795,grain=1)
    count = max(6,round(2*span/.415))
    for j in range(count):
        x = span*(2*j/(count-1)-1)
        p.box('Cedar',x,0.,h+.163,.086,2*deep+.88,.132,.007,c=.733,grain=2)
    if closed:
        g=p.sub(z=h+.312,a=90.)
        g.profile('UmberPans',[(-deep-.483,0.),(deep+.483,0.),(deep+.483,.132),
                                (0.,.601),(-deep-.483,.132)],0.,2*span+.831,.851)
        p.rod('PanCovers',(-span-.434,0,h+.92),(span+.434,0,h+.92),.099,n=9,c=.872)
        b.box('Collision',0.,0.,h+.178,2*span+.704,2*deep+.571,.45)
    else:
        for i in range(5):
            y=(i-2)*deep*.5
            q.rod('Rope',(-span,y,h+.32),(span,y,h+.32),.016,n=5)
        for i in range(round(span*deep*24)):
            x,y = q.rng.uniform(-span,span),q.rng.uniform(-deep,deep)
            leaf(q,x,y,h+.063*q.rng.uniform(-1.,4.),.261,.341,i*2.39996)
        for j in range(round(span*6)):
            x,y = q.rng.uniform(-span,span),q.rng.uniform(-deep,deep)
            z = h-.029-.18*(j%3==1)
            q.rod('VineGreen',(x-.019,y,z),(x+.052,y,h+.247),.016,n=5)
            for k in range(6):
                t = k*2.39
                q.round('Grape',x+.048*cos(t),y+.057*sin(t),z-.061-.026*k,
                        .043-.003*k,.074,n=6,c=.798+.1*(k%2))


def orchard(parts,a):
    p,q,b = (a.frame(g.mesh) for g in parts)
    i = a.u
    for side in (-1,1):
        x,y = side*2.22,-1.96
        z = grade(p,x,y)
        if side>0 and i in (96,98,99,100,103,105):
            crown(p.sub(x,y,z),6.82+.513*(i%4),.787,True)
            b.drum('Collision',x,y,z-.223,.138,3.873,n=7)
        else:
            fruitwood(p.sub(x,y,z),q.sub(x,y,z),b.sub(x,y,z),i+side)
    # Only short walls behind the trees. The central return into the lane
    # and the side approach to a well or the herb beds remain open.
    for s in (-1.,1.):
        x=s*2.107
        y=-3.064
        z=grade(p,x,y)+.641+.126*(s>0)
        p.box('Rubble',x,y,z-1.266,2.252,.323,1.268,c=.722)
        b.box('Collision',x,y,z-1.229,2.248,.353,1.347)
        for j in range(4):
            p.box('Blocks' if j%2 else 'PaleBrick',x+.579*(j-1.5),y,z,
                  .571,.386,.135,.011,c=.799+.039*(j%3))
    # Keep the middle open so a porter can carry a basket out of each yard.
    if i in (96,101,102,104):
        beams(p,q,b,1.699,1.03,2.82)
    if i in (100,103):
        z = grade(p,-2.137,.594)
        well(*(f.sub(-2.137,.594,z,90.) for f in (p,q,b)))
    elif i in (97,98,105):
        x,y=-2.274,.724
        z=grade(p,x,y)+.114
        p.slab('Bedrock',x,y,z,1.112,2.67,.772,.011,c=.708)
        b.box('Collision',x,y,z-.496,1.083,2.646,1.327)
        fp,fq,fb = (f.sub(x,y,z,-90.) for f in (p,q,b))
        bench(fp,fq,fb,0.,2.416,.768,.819,.0,trestle=True)
        for j in range(5):
            k=fq.sub((j-2)*.435,.102*sin(1.4*j),.768,a=31*j)
            if i==105:
                fruit(k,k=.87,ripe=j%2==1)
            elif i==97:
                bowl(k,'Ware_Clay')
                herb(k.sub(z=.097,k=.723))
            else:
                vessel(k.sub(k=.916+.116*sin(j)),'CreamSlip' if j%2 else 'Ware_Clay')
    else:
        x=-2.587 if i!=99 else -2.03
        bed(*(f.sub(x,1.05,grade(f,x,1.05)) for f in (p,q,b)),i)
    x=2.492 if i in (96,101,102,104) else 2.18
    bed(*(f.sub(x,.924,grade(f,x,.924)) for f in (p,q,b)),i+1)
    if i in (99,100,101,103):
        z=grade(p,1.644,-.548)
        jar(q.sub(1.644,-.548,z+.034,a=i*15.,k=.777))
        b.drum('Collision',1.644,-.548,z-.116,.19,.693,n=8)

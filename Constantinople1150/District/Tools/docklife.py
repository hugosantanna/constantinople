"""The work shift and night watch, from the garden gate to the ships.

The crews and children are fictional. The cooper works beside the east
warehouse. The two chasing games stay on dry, level stone well above the
water. Distances are in the same surveyed frames as the walking routes.
"""
from math import sin,cos,tau
import numpy as np
from stonework import inspection,stop
from mason import Frame
from shore_plan import GATE,HIGH,WHARF,YAW,ROAD,shore,reference
from dockhands import COOPER,BARREL_Y,RIM,KIDS,ORCHARD


def workshop(p,q):
    x,y=COOPER
    u,v=x,y+BARREL_Y
    # The visitor collides with the cask even at night. The worker's
    # hammer travels separately. Its lowest point meets the upper hoop.
    f=p.sub(u,v,0.)
    f.lathe('Cedar',0.,0.,0.,[(0.,.216),(.052,.235),(.425,.277),(.81,.242),
            (RIM,.243),(RIM,.217),(.825,.218)],n=18,c=.76,smooth=False)
    f.drum('Wood',0.,0.,RIM-.067,.219,.043,18,c=.71,b=.004)
    for k in range(18):
        a=k*tau/18
        def edge(r,h):return (r*cos(a),r*sin(a),h)
        for (r,z),(s,h) in [((.235,.05),(.277,.425)),((.277,.425),(.242,.81))]:
            f.rod('Wood',edge(r,z),edge(s,h),.0027,c=.385,n=5)
    for z,r in [(.036,.239),(.18,.256),(.685,.259),(RIM-.042,.247)]:
        f.drum('Iron',0.,0.,z,r,.042,n=18,c=.583,b=.0034)
        for j in range(3):
            a=tau*(j/3+z*.44)
            f.rod('Iron',(r*cos(a),r*sin(a),z+.021),((r+.006)*cos(a),(r+.006)*sin(a),z+.021),.008,c=.84,n=8)
    q.drum('Collision',u,v,-.027,.279,.901,n=14)
    for i in range(3):
        f.ring('Iron',.502+i*.009,.047+i*.012,.014+i*.022,
               .227+i*.003,.011,n=18,sides=5,c=.49)
    for j in range(13):
        a=tau*j/13
        length=.039+.067*sin(j*3.87)**2
        b=f.sub(.391*cos(a),.366*sin(a),.006,a*80.)
        b.box('Cedar',0.,0.,0.,length,.016,.008,.002,c=.712+.16*sin(a*7))


def game(c,models,team,x,y,rotation):
    from square import sample_ring
    ground=Frame(None,x,y,0.,rotation)
    circle=[ground.pt(u+26.934,v-20.074,0.)[:2] for u,v in sample_ring()]
    for j,offset in enumerate((0,16,47)):
        points=circle[offset:]+circle[:offset]
        z,d=c.terrain(np.array(points))
        assert np.ptp(z)<.052 and d.min()>.79,(team[j],d.min(),np.ptp(z))
        free,fault=c.inspect(points,True)
        assert not fault,(team[j],fault)
        track=[(*xy,float(h)-.004) for xy,h in zip(points,z)]
        c.add(models[team[j]],track,None,3+j,1,1.,.201+.24*j,.37+.194*j,
              1.,0.,.57,[.57]*len(track))
        c.records.append(dict(label=team[j],model=models[team[j]],xy=points,
                         minFree=round(free,3),space=.57,ground=[min(z)-.004,max(z)-.004],
                         day=True,count=len(track),speed=1.,warning=fault))


def streets(c,models):
    from streetscape import INDEX
    G=Frame(None,*GATE,HIGH,YAW)
    def actor(key):
        return models[key] if key in models else INDEX[key]
    # Two separate courts. The ring by the wharf is set back from the
    # steps, to the left when seen from inside the gate.
    game(c,models,KIDS,*shore(-8.129,5.553),YAW)
    game(c,models,ORCHARD,82.07,-129.001,-90.)
    c.fixed('Setting the hoops',models['DockCooper'],*COOPER,90.,G,scale=1.,pace=1.)
    c.fixed('Sweeping the shed',models['YardSweep'],22.733,19.533,58.,G,scale=1.,pace=.986)
    c.fixed('Sweeping the gate',models['YardSweep'],-5.831,-5.112,102.,G,scale=1.,pace=1.13)
    c.fixed('Clearing the paving',models['YardSweep'],75.97,-135.719,7.,scale=1.,pace=.895)
    c.fixed('Water at the inn',models['WaterCarrier'],46.829,-169.313,9.,scale=1.,pace=.96)
    c.fixed('Bales for the dyer',models['BalePorter'],207.128,-301.341,118.,pace=1.032)
    # Rounds on the two quays and moorings. A return along the other
    # side of a load keeps the narrow crossing by the boat available.
    harbour=[
        ('Watch the landing','Reader',[(-.715,33.),(-.71,53.,3.),(.74,55.,2.),(.751,28.),(.63,24.286),(-2.75,24.286,8.),(-.851,30.)],.941),
        ('Watch west quay','Courier',[(-22.648,23.61,4.),(-20.27,26.),(-20.413,40.6,7.),
                (-19.8,26.085),(-10.,23.281),(-3.671,22.221,5.)],1.047),
        ('Watch east quay','Baker',[(20.11,40.,8.),(20.527,25.531),(5.041,24.677,3.),
                (5.661,22.957),(20.024,22.414),(19.901,26.119)],.918),
        ('Watch the sea gate','Pilgrim',[(-1.213,-8.45),(0.,-4.216),(-.247,4.266),(.615,8.938),
                (.727,22.551,6.),(-.286,9.348),(.22,5.038),(.262,-5.633),(1.741,-9.009,9.)],.83),
        ('Watch the sheds','Guest',[(18.934,6.812),(8.764,7.214),(3.123,6.938,4.),
                (1.028,4.767),(10.834,4.754,7.),(12.884,6.743)],.917),
        ('Water to the watch','WaterCarrier',[(-13.3,-4.19,5.),(5.5,-4.151,6.),(6.215,-6.505),(-13.26,-6.99)],.961),
        ('Jugs to the warehouse','WaterCarrier',[(12.11,23.15,2.),(23.811,22.43,3.),
                (26.858,20.221,7.),(24.058,23.208),(12.068,23.817)],.913),
        ('Freight from the skiff','Carver',[(-19.925,39.271,8.),(-19.65,25.143),
                (-17.438,21.74),(-26.3,22.071,4.),(-20.525,25.277)],1.087),
        ('Choosing fish','Widow',[(-26.513,21.812,6.),(-24.15,19.732,3.),
                (-17.58,19.634,7.),(-15.028,21.422),(-24.931,21.659)],.823),
        ('A late delivery','Dyer',[(8.08,55.947,7.),(2.281,54.71),(-4.67,54.511,5.),
                (-6.471,55.613),(3.431,54.972)],.866),
        ('Counting moorings','Clerk',[(21.207,33.022),(20.996,41.13,4.),
                (19.709,30.4),(19.554,25.679),(9.112,25.682,5.),(20.713,25.29)],.909),
        ('Exchanging news','Guest',[(-9.055,25.619),(-15.813,25.811,3.),
                (-25.127,24.106,7.),(-12.54,23.862)],.93),
        ('Across the ramp','Gardener',[(6.148,17.),(6.425,6.125),(8.981,4.219,4.),
                (7.384,6.377),(7.175,23.1),(2.957,23.438,7.),(6.45,21.)],.839),
        ('From the sheds','Buyer',[(8.734,-7.471,3.),(-1.,-7.393),(-2.,-10.312),(-13.77,-9.914),(-19.412,-9.202,7.),
                (-16.307,-7.088),(-1.29,-6.32),(4.373,-6.882)],1.06)]
    for label,k,path,pace in harbour:
        late=label.startswith('Watch ') or label in ('A late delivery','Exchanging news','Water to the watch')
        c.pathway(label,actor(k),path,frame=G,day=not late,pace=pace)

    # Six terraces on the descent. Pair outbound and return journeys at
    # different lateral offsets, with pauses at each end. Start the pairs
    # on different landings so an encounter is possible straight away.
    slopes=[
        ('Watch the orchard','Tavern',0,3,2.36,1.87,.967),
        ('Watch the loom','Cloth',5,2,-2.51,-2.927,.92),
        ('Watch the well','Carver',6,9,2.34,2.88,.962),
        ('Watch the salt road','Reader',11,8,-2.44,-2.879,.843),
        ('Watch the postern','Spice',13,10,2.571,2.083,1.026),
        ('Bolts uphill','BalePorter',3,0,-.398,-1.006,.872),
        ('Bolts for the cloth hall','BalePorter',7,4,.26,-.29,.934),
        ('Bolts returned','BalePorter',12,9,.67,.079,.879),
        ('Full pitcher','WaterCarrier',1,4,-2.15,-1.803,.974),
        ('Visiting the hill','Widow',4,1,1.41,1.03,.854),
        ('At the drying terraces','Spinner',4,7,-2.038,-1.677,1.08),
        ('Carrying water uphill','WaterCarrier',8,5,-.986,-1.34,.918),
        ('Going to market','Cook',6,3,2.673,2.201,.89),
        ('Pottery for the sheds','Ceramist',9,13,-.65,-.179,.865),
        ('From the courtyard','Seller',11,7,1.13,1.623,1.016),
        ('Visit after work','Gardener',10,6,-1.231,-1.822,.929),
        ('An evening errand','Guest',12,8,2.399,2.944,1.081),
        ('Fuel for the ovens','Baker',13,11,1.41,1.03,.971)]
    for n,(label,k,b,e,d1,d2,pace) in enumerate(slopes):
        s=1 if b<e else -1
        path=[(ROAD[i][0],ROAD[i][1]+d) for d,l,r in [(d1,b,e),(d2,e,b)]
              for i in range(l,r+(s if l==b else -s),s if l==b else -s)]
        path[0]=(*path[0],4.+.467*(n%7))
        path[len(path)//2]=(*path[len(path)//2],5.1+.678*(n%6))
        late=n<5 or n in (9,12,15,16,17)
        c.pathway(label,actor(k),path,pace=pace,day=not late)
    for j,(label,k,path) in enumerate([
        ('Watch the north road','Potter',[(81.88,-104.),(82.103,-112.,5.),(81.41,-82.),(81.063,-72.,7.),(81.368,-98.)]),
        ('Watch the wine shop','Dyer',[(78.633,-148.111,3.),(78.429,-115.128),(78.188,-122.),(78.074,-147.105),(78.11,-172.,4.)]),
        ('Watch the lodgings','Gardener',[(49.3,-182.),(49.351,-120.,6.),(48.846,-133.),(48.92,-181.71),(48.994,-222.,5.)]),
        ('Watch the lookout','Clerk',[(79.293,-245.148),(79.39,-181.632,4.),(80.611,-245.),(82.171,-254.,6.)]),
        ('Watch the lane','Spice',[(46.922,-251.87,8.),(46.967,-221.7),(46.871,-197.,6.),(47.37,-248.)]),
        ('Up for supper','Buyer',[(80.017,-70.96),(80.6,-102.),(80.7,-127.31,5.),(80.181,-102.)]),
        ('The gate messenger','Visitor',[(79.211,-118.,3.),(50.21,-118.),(49.123,-159.11,6.),(48.77,-116.315),(76.,-116.245)]),
        ('Cloth for the houses','BalePorter',[(47.341,-149.13,7.),(47.321,-190.53,8.),(47.911,-185.),(47.816,-157.)]),
        ('From the upper well','WaterCarrier',[(69.43,-161.909,3.),(76.41,-161.68),(76.61,-145.,4.),(76.856,-162.04)]),
        ('Inn visitor','Cloth',[(76.311,-152.),(76.063,-118.34,6.),(75.476,-147.),(76.588,-163.,2.)]),
        ('Through the gardens','Pilgrim',[(81.303,-225.),(81.362,-164.,3.),(81.732,-172.),(81.681,-237.,7.)]),
        ('Pitcher to the lookout','WaterCarrier',[(77.251,-192.,6.),(77.712,-237.861),(76.453,-228.),(76.743,-194.,8.)]),
        ('Evening stroll','Guest',[(47.088,-249.78),(79.067,-249.481,4.),(76.185,-251.34),(47.659,-251.771,4.)]),
        ('Home down the lane','Cook',[(48.929,-235.),(48.84,-187.,4.),(48.36,-219.),(48.531,-243.,4.)]),
        ('To the orchards','Tavern',[(78.846,-213.),(78.412,-172.,8.),(78.663,-201.),(78.132,-229.,3.)])]):
        c.pathway(label,actor(k),path,day=j in (7,8,9,10,11),pace=.845+.051*(j%6))


def views():
    def street(label,x,y,pitch,yaw,wait=3.7,dusk=False,lens=66.):
        return stop(label,x,y,2.148,pitch,yaw,wait,True,dusk)+[lens]
    def quay(label,u,v,pitch,yaw,wait=3.7,dusk=False,lens=68.):
        x,y=shore(u,v)
        return stop(label,x,y,float(reference(x,y))-.012,pitch,YAW+yaw,wait,True,dusk)+[lens]
    # These are observation points. Keep them apart from the separate
    # clearance test that walks all the way to the pier and back.
    inspection('DockShift',[
        quay('AtWork',8.197,24.184,-5.,-42.),
        quay('Hoop',10.447,22.421,-13.,-41.,2.94,lens=57.),
        quay('Mallet',13.951,22.837,-17.,-121.,3.183,lens=53.),
        quay('Brushing',25.125,21.694,-17.,-137.,3.39,lens=60.),
        quay('Arrival',2.054,29.421,-6.,105.,4.9),
        quay('Bale',1.89,43.611,-8.,110.,6.493),
        quay('Cargo',-2.45,53.51,-6.,-88.,4.8),
        quay('YardGame',-4.045,8.628,-11.,-146.,4.8),
        quay('Tag',-8.021,8.852,-12.,-90.,8.637,lens=86.),
        quay('Clean',-3.462,-3.816,-17.,-147.,3.317,lens=54.),
        street('GardenGame',77.954,-130.251,-13.,14.,7.2,lens=87.),
        street('GardenSweep',78.838,-134.155,-14.,-148.),
        street('Water',49.19,-167.99,-16.,-151.,lens=54.),
        street('OrchardWatch',79.156,-153.24,-5.,90.,5.61,True),
        quay('NightMarket',12.207,24.82,-4.,166.,8.7,True),
        quay('Rest',10.447,22.421,-13.,-41.,3.26,True,57.),
        quay('Quiet',-4.045,8.628,-11.,-146.,3.9,True),
        quay('Watch',1.906,47.715,-6.,-94.,8.481,True),
        quay('Daybreak',-8.021,8.852,-12.,-90.,5.4,lens=86.)])
    inspection('QuayFilm',[
        quay('StoneCourt',-4.045,8.628,-11.,-146.,7.367,lens=74.),
        quay('Cask',10.447,22.421,-11.,-41.,6.5,lens=54.),
        quay('Sweep',25.125,21.694,-16.,-137.,5.1,lens=60.),
        quay('Freight',1.896,47.741,-6.,-102.,7.43,lens=68.),
        street('Orchard',77.954,-130.251,-12.,14.,6.3,lens=83.),
        quay('Lamps',1.906,47.715,-6.,-94.,8.633,True,lens=68.)])


if __name__=='__main__':
    views()

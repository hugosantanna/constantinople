"""Connect the high street and the Mangana landing in a single bake stage."""
from mason import Frame
from shore_plan import GATE, YAW, HIGH, ROAD


def build():
    from searoad import searoad
    from tidewear import finishes,mats,skerries
    from foreshore import sedges
    from mangana import postern,landing
    from wharf import wharf,PILES
    from strait import contacts
    from ships import boats
    from shorework import work
    from coastwalk import routes
    searoad()
    finishes()
    mats()
    sedges()
    postern()
    landing()
    wharf()
    contacts(PILES,skerries())
    boats()
    work()
    routes()
    from docklife import views
    views()


def activity(c,crew):
    from streetscape import INDEX
    from upper_trade import TAVERN
    shop=Frame(None,*TAVERN)
    c.fixed('Wine shop keeper',INDEX['Tavern'],3.682,-7.918,87.,shop,talk=True,day=False)
    c.fixed('Wine shop guest',INDEX['Guest'],4.667,-5.279,-84.,shop,talk=False,day=True)
    c.fixed('Guest under the vine',INDEX['Widow'],85.1,-166.9,170.,day=True)
    c.fixed('Orchard barrow',INDEX['Seller'],84.773,-156.37,168.,talk=True)
    c.fixed('Upper earthenware',INDEX['Potter'],84.773,-161.58,174.,talk=True)
    for n,(name,role,start,end,offset) in enumerate((
            ('To the dyer','Cloth',0,5,-1.614),('Down to the well','Gardener',3,7,1.742),
            ('On the last hill','Courier',6,13,-1.331),('Salt load','Buyer',9,13,1.336))):
        pts=[(x,y+offset) for x,y,z in ROAD[start:end+1]]
        pts[0]=(*pts[0],6.+n)
        pts[-1]=(*pts[-1],4.+n)
        c.pathway(name,INDEX[role],pts+list(reversed(pts[1:-1])),day=n!=2,pace=1.042+.027*n)
    for i,(x,y,a,k) in enumerate(((198.091,-305.722,90.,'Dyer'),(202.898,-305.701,90.,'Spinner'),
                                 (263.41,-315.2,191.,'Guest'),(359.317,-362.645,-91.,'Potter'))):
        c.fixed('Hill trade '+str(i),INDEX[k],x,y,a,talk=i%2==0)
    f=Frame(None,*GATE,HIGH,YAW)
    for name,k,x,y,angle,day in [
            ('Warehouse clerk','Clerk',16.708,-7.031,137.,True),
            ('Collecting oil','Baker',15.133,-6.141,-26.,True),
            ('Gate attendant','Courier',3.196,-3.807,205.,False),
            ('Carrying water','Widow',-12.183,-8.624,-3.,True),
            ('Market jars','Ceramist',-23.124,-8.931,113.,True),
            ('Nets','Carver',-15.427,-10.033,-91.,True),
            ('Selling catch','Seller',-25.463,15.423,84.,True),
            ('Preserving fish','Cook',-20.804,15.559,81.,True),
            ('Shellfish','Spice',-16.084,15.428,83.,True),
            ('Sorting fruit','Buyer',19.967,15.386,93.,True),
            ('Resting porter','Guest',24.904,18.673,-121.,False),
            ('Weighing jars','Potter',-7.934,53.753,-84.,True),
            ('Unloading','Baker',6.857,54.246,-67.,True),
            ('Pilot','Tavern',-3.975,63.278,-51.,False)]:
        actor=crew['WaterCarrier'] if name=='Carrying water' else INDEX[k]
        c.fixed(name,actor,x,y,angle,f,talk=k in ('Clerk','Seller','Spice'),day=day)
    for name,k,path in [
            ('Where the catch lands','Buyer',[(-26.21,20.4,7.),(-12.13,20.61),(-11.92,22.143,5.),(-25.23,22.384)]),
            ('Passing the quay','Reader',[(-22.,26.756,5.),(20.227,26.753),(20.313,24.861,6.),(-21.696,24.916)]),
            ('Bringing bales in','Carver',[(-1.173,25.,5.),(-1.152,49.861),(-1.485,52.113,6.),(-1.247,49.029)]),
            ('Ramp runner','Visitor',[(13.291,6.534,3.),(6.427,6.316),(6.445,23.524),(13.644,23.729,12.),
                                        (5.326,23.512),(5.341,6.359)]),
            ('Castle yard','Pilgrim',[(-19.04,-6.291,5.),(-6.92,-5.927),(7.43,-5.916),
                                        (7.854,-9.33,4.14),(-4.172,-9.341),(-7.319,-6.193)])]:
        actor=crew['BalePorter'] if name=='Bringing bales in' else INDEX[k]
        c.pathway(name,actor,path,frame=f,day=True,pace=.977)

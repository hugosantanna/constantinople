"""Linked acceptance walks and repeatable eye-height views of the strait."""
from math import atan2,degrees
from headwalk import APPROACH,ROUND,surface
from shore_plan import HIGH,WHARF,YAW,ROAD,APRON,TOE,BERTH,shore,reference
from stonework import inspection,stop,emit,OUT


def at(label,u,v,dz=0.):
    x,y=shore(u,v)
    return (label,x,y,float(reference(x,y))-.012+dz)


def follow(name,points,evening=False,looks=None):
    tests=[]
    for i,(label,x,y,z) in enumerate(points):
        _,u,v,_=points[min(i+1,len(points)-1)]
        yaw=degrees(atan2(v-y,u-x))
        view=(looks or {}).get(label,(yaw,-4.8))
        wait=1.173 if not label.startswith('_') else .123
        tests.append(stop(label,x,y,z,view[1],view[0],wait,i==0,evening))
    inspection(name,tests)


def routes():
    path=[(key,x,y,surface(x,y)) for key,x,y in APPROACH+ROUND[:8]]
    for i,(x,y,z) in enumerate(ROAD):
        label=('Descent','_Lip','Vines','_Drying','Dyers','_Lower','PilotsWell',
               '_Bend','SeaLane','_Roofs','Salters','_Ridge','GateRoad','InnerCourt')[i]
        path.append((label,x,y,z-.012))
    outward=[at('Mangana',0,-8.377),at('PassageOut',0,.0,.024),
             at('Stairs',0,9.635),at('Quay',0,21.42),at('Jetty',0,28.268),
             at('Piles',0,41.74),at('Cargo',0,52.73),at('Landing',*BERTH)]
    home=[at('FromDock',0,49.87),at('OnShore',0,25.434),
          at('CartWay',6.777,23.866),at('Ramp',6.777,20.834),
          at('AtTop',6.777,8.883),at('_Cross',0.,5.991),
          at('Postern',0.,0.,.024),at('Court',0.,-9.343)]
    back=[(('_Home' if i%4 else 'Home')+key.strip('_'),x,y,z)
          for i,(key,x,y,z) in enumerate(reversed(path))]
    trip=path+outward+home+back
    look={'Vines':(33.,4.),'Dyers':(-44.,-1.),'SeaLane':(-23.,4.),'Mangana':(YAW+90,11.),
          'Landing':(YAW+104.,6.),'Jetty':(YAW+42.,-5.),'Piles':(YAW+153.,-13.),
          'Quay':(YAW,-5.),'Stairs':(YAW+90.,-7.),'FromDock':(YAW-99.,4.),
          'HomeNorth':(118.,3.1)}
    # Use the actual route boundaries to profile the same walk on either
    # side of dusk. Keep the quay interval separate from the inland roads.
    street=len(path)-len(ROAD)
    pier=len(path)
    climb=pier+len(outward)+len(home)
    sections=[[0,street,'Upper'],[street,pier,'Downhill'],[pier,climb,'Landing'],
              [climb,climb+len(ROAD),'Uphill'],[climb+len(ROAD),len(trip),'Home']]
    for name in ('ManganaWalk','ManganaDusk'):
        follow(name,trip,name=='ManganaDusk',look)
        emit(OUT/(name+'Sections.json'),sections)
    from_route={key:(x,y,z) for key,x,y,z in trip}
    # Two brief passes cannot spend a discovery. Return to the pier, then
    # linger in the gardens within the old 32 second suppression window.
    inspection('AreaRun',[stop(title,*from_route[key],pitch,yaw,duration,True)
        for title,key,pitch,yaw,duration in [
            ('Landing','Cargo',-4.,YAW+90.,.19),
            ('SamePier','Jetty',-5.,YAW+102.,2.1),
            ('TooSoon','Houses',-4.,-88.,.31),
            ('Road','PilotsWell',-6.,-30.,5.2),
            ('Passing','GardenGate',-3.,-91.,.56),
            ('Return','Cargo',-3.,YAW+101.,2.5),
            ('Gardens','Houses',-4.,-88.,2.57),
            ('AlreadySeen','StepsAbove',-3.,-79.,2.1)]])
    follow('Moorings',[at(*k) for k in [
        ('Postern',0,-7.),('_Lintel',0,4.),('CartTrack',-6.9,8.),('Below',-6.9,23.682),
        ('Fish',-20.3,24.451),('Berth',-20.3,41.891),('_End',-20.3,25.386),
        ('East',20.4,25.386),('Fisher',20.4,42.747),('_Skiff',20.4,24.951),
        ('Wharf',0.,24.822),('Timber',0.,48.),('Mast',0.,55.131),
        ('View',-10.675,55.131),('Strait',10.751,55.131),
        ('Stern',0.,55.131),('Steps',0,23.931),('Gate',0,8.),('Court',0,-7.)]],
        False,{'Berth':(YAW+175.,-18.),'Fisher':(YAW,-15.),'View':(YAW+121.,-4.),
               'Strait':(YAW+75.,-7.),'Fish':(YAW-72.,-6.)})
    from ships import DECK
    from shore_plan import SEA
    aboard=DECK+SEA-WHARF+.012
    follow('Boarding',[at('Dock',0.,51.74),at('AtPlank',0.,57.84),
          at('Across',0.,59.58,.093),at('Deck',0.,61.33,aboard),
          at('Mainmast',.48,62.097,aboard),at('Hold',-1.83,62.143,aboard),
          at('Rails',-.17,62.092,aboard),at('Return',0.,61.275,aboard),
          at('Off',0.,58.13),at('Landed',0.,53.166)],
          False,{'Deck':(YAW-23.,7.),'Mainmast':(YAW+71.,14.),'Hold':(YAW+131.,-16.)})
    angles=[('Road',*ROAD[5],-38.,-11.),('Lookout',*ROAD[9],-18.,-6.),
            ('LastHill',*ROAD[11],-34.,-9.)]
    for k,u,v,yaw,pitch in [
            ('Gate',.22,-10.92,91.,6.),('Passage',.42,-2.08,90.,-2.),
            ('Apron',-4.26,8.51,76.,-5.),('FromWater',1.7,25.561,-92.,8.),
            ('Quay',-12.29,25.213,39.,-1.),('Keel',-19.21,35.84,163.,-14.),
            ('Piles',-19.211,41.61,4.,-12.),('Water',2.411,38.053,14.,-32.),
            ('Fishing',21.394,38.321,-13.,-29.),('Stones',15.533,28.535,-1.,-15.),
            ('Crossing',.03,39.994,89.,9.),('Merchant',-10.636,52.192,44.,7.),
            ('Bow',10.223,53.212,128.,5.),('OverSea',9.174,57.821,59.,-4.),
            ('Mooring',-3.842,57.816,145.,-18.),('Cargo',-.27,56.328,92.,-5.),
            ('Return',1.351,51.114,-94.,3.)]:
        angles.append((*at(k,u,v),yaw+YAW,pitch))
    for label,dusk in [('ShoreViews',False),('ShoreDusk',True),('ShoreShoulder',False)]:
        inspection(label,[stop(name,x,y,z,pitch,yaw,2.97,True,dusk)+[76.]
                          for name,x,y,z,yaw,pitch in angles])
    # Eye-level inspection along the projecting sea wall, its timberwork
    # and the rocks. Frame the vertical faces above the safety ropes.
    details=[]
    for name,u,v,yaw,pitch,fov in [
            ('Coping',9.414,27.036,89.,-45.,63.),
            ('Mussels',2.45,32.34,-44.,-37.5,57.),
            ('TideLine',19.185,32.712,-128.,-34.,53.),
            ('WestToe',-19.135,32.337,-41.,-37.,58.),
            ('Growth',29.613,28.43,27.,-23.,63.),
            ('Staves',1.359,42.706,4.,-46.,59.),
            ('Cable',-21.399,41.576,138.,-29.,66.),
            ('Prow',21.512,41.391,46.,-26.,57.)]:
        _,x,y,z=at(name,u,v)
        details.append(stop(name,x,y,z,pitch,YAW+yaw,3.65,True)+[fov])
    inspection('WetDetails',details)
    film={name:(x,y,z,pitch,yaw) for name,x,y,z,yaw,pitch in angles}
    inspection('TideWatch',[stop(name,*film[name],5.,True)+[76.]
              for name in ('Apron','Keel','Piles','Fishing','Mooring','OverSea')])


if __name__=='__main__':routes()

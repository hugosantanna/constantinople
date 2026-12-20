"""A dispersed population for public places outside the market.
Occupations and movements are interpretive. Coordinates in the church frame.
"""
from streetscape import *
def commons(c):
    walks=[
        ('Around horse','Visitor',[(-86.,111.),(-82.,81.,3.1),(13.5,81.),(14.,135.),(-81.,135.,4.)]),
        ('Clerks','Clerk',[(-64.,113.),(-13.,114.,7.),(13.43,115.),(40.,115.,4.2),(-94.,115.)]),
        ('Entry','Guest',[(-105.5,115.53),(-88.,115.6),(-67.4,115.9),(-69.,83.3,1.3),(-61.21,77.44),(-70.,87.1),(-68.,115.81),(-109.,115.8,7.82)]),
        ('Stoa South','Spinner',[(-52.,144.4),(-94.,144.4,2.3),(11.,144.4,8.)]),
        ('Stoa East','Reader',[(15.4,85.),(15.4,141.,6.45),(15.4,75.,1.13)]),
        ('Stoa west','Pilgrim',[(-95.67,132.),(-95.67,73.53,3.4),(-95.67,136.36,8.2)]),
        ('South garden','Widow',[(-60.77,53.6),(-60.77,30.9,4.),(-60.77,67.3,3.5)]),
        ('Palace','Courier',[(30.75,111.),(29.9,91.3),(29.9,80.89,2.),(29.9,122.1,1.73)]),
        ('Writers','Baker',[(-25.,63.42),(-55.,63.42,3.7),(47.,63.42,15.)]),
        ('Back way','Cook',[(41.3,39.63),(3.,39.63,5.),(55.,39.63,4.28)]),
        ('Bazaar','Carver',[(-116.62,118.63),(-116.62,129.5,2.3),(-116.62,108.2,14.)]),
        ('North wood','Potter',[(-141.,99.39),(-158.,102.71,4.57),(-141.,99.34),(-123.,99.13,14.4)]),
        ('Artisan','Visitor',[(-120.34,74.7),(-120.34,95.,4.77),(-120.34,52.,5.)]),
        ('Stone','Carver',[(-125.2,18.),(-125.2,38.,7.21),(-125.2,1.3,3.)]),
        ('North homes','Tavern',[(-108.,-14.5),(-108.,-39.1,4.6),(-108.,-1.6,5.8)]),
        ('College','Clerk',[(-58.,-40.21),(-98.,-40.21,7.),(-17.,-40.21,8.)]),
        ('Treasury','Reader',[(31.43,-39.52),(49.6,-39.52,1.2),(15.,-39.52,3.14)]),
        ('Garden','Gardener',[(53.5,-16.),(53.5,-34.,9.),(53.5,15.,8.12)]),
        ('Silk vendors','Dyer',[(-49.,169.4),(-34.,169.4,8.),(-59.,169.4,6.38)]),
        ('Dye house','Spinner',[(-22.,152.8),(-11.,152.8,7.),(-46.,152.8,12.)]),
        ('Gate house','Gardener',[(-74.,151.2),(-95.,151.2,5.),(-63.,151.2,7.)]),
        ('Cold water','Seller',[(-119.82,135.6),(-119.82,127.8,3.),(-119.82,143.,18.)])]
    for i,(name,role,route) in enumerate(walks):
        c.pathway(name,INDEX[role],route,day=i%3==0)

def clusters(c):
    # Companions face one another, and small groups watch the craftspeople.
    pairs=[
        ('Traders',-113.8,111.17,22,'Clerk','Tavern'),
        ('Well',-129.2,128.,41,'Spinner','Dyer'),
        ('Masons',-119.478,54.011,5,'Gardener','Carver'),
        ('Wool',-190.3,99.4,-8,'Spinner','Cloth'),
        ('Meeting',-60.,85.,57,'Reader','Guest'),
        ('Statue',-54.,112.,-18,'Ceramist','Widow'),
        ('Envoys',15.94,116.52,71,'Courier','Buyer'),
        ('Churchyard',-24.3,63.9,78,'Cloth','Pilgrim'),
        ('College',-4.18,-50.78,-59,'Guest','Reader'),
        ('Treasury',28.,-39.64,35,'Clerk','Baker'),
        ('Clerks',.514,42.1,17,'Reader','Clerk'),
        ('Gate',40.41,116.,-35,'Guest','Tavern'),
        ('Steps',57.33,63.82,83,'Courier','Spinner'),
        ('Yarn',-9.647,152.2,42,'Potter','Seller'),
        ('Carts',-98.997,155.401,66,'Cook','Visitor'),
        ('Drawloom',-50.66,167.,75,'Dyer','Buyer'),
        ('Patrons',-84.13,.2,51,'Baker','Spice'),
        ('Shoe',-67.45,19.3,-38,'Seller','Widow')]
    for j,(label,x,y,yaw,a,b) in enumerate(pairs):
        for s,role in enumerate([a,b]):
            dx,dy=rot(.621 if s==0 else -.621,0,yaw)
            c.fixed(label+' '+role,INDEX[role],x-dx,y-dy,yaw+180*s+(-8 if s else 13),talk=s==(j%2),day=j%4!=0)
    stock=[
        ('Carving','Carver',-109.57,34.29,1.),
        ('Tool','Tavern',-114.42,36.94,-31.),
        ('Passer','Potter',-125.77,23.32,162.),
        ('Granite','Visitor',-121.73,50.4,-13.),
        ('Water','Dyer',-136.57,101.4,99.),
        ('Treadles','Spinner',-191.31,88.41,-95.),
        # Leave two walking lanes to the well between home visits.
        ('Passage','Cook',-176.80,154.124,43.),
        ('Screen','Courier',-225.62,138.31,74.),
        ('Roof','Baker',-118.7,143.25,26.),
        ('Witness','Clerk',-67.33,104.5,-1.),
        ('Gold','Visitor',-15.58,119.03,147.),
        ('Column','Widow',-39.,80.244,-100.),
        ('Old','Pilgrim',-85.18,118.46,-79.),
        ('Gatekeeper','Reader',-59.64,70.27,133.),
        ('Letters','Clerk',-49.4,47.63,-2.),
        ('Library','Reader',-54.904,45.543,-163.),
        ('Book','Guest',-50.295,53.612,-103.),
        ('Font','Visitor',-28.825,48.8,63.),
        ('Fountain','Gardener',-9.73,51.69,148.),
        ('Mending','Widow',11.67,41.,57.),
        ('Stone basin','Carver',12.3,39.2,3.),
        ('Weights','Baker',31.71,97.6,-48.),
        ('Sentinel','Courier',45.9,146.47,-86.),
        ('Outside','Reader',50.4,125.83,-115.),
        ('Crimson','Dyer',-24.8,165.,173.),
        ('Saffron','Ceramist',-18.55,171.36,119.),
        ('Warp','Cloth',-44.6,171.4,66.),
        ('Thread','Spinner',-59.5,170.9,94.),
        ('Silks','Spice',-53.87,164.2,222.),
        ('Walk','Guest',-76.74,154.208,162.),
        ('WestGate','Reader',-85.,-3.,0.),
        ('Phiale','Ceramist',-73.07,2.08,-31.),
        ('Arch','Guest',-51.45,16.,133.),
        ('Narthex','Pilgrim',-43.39,-4.81,3.),
        ('Crossing','Reader',-34.28,7.99,-77.),
        ('Nave','Visitor',-15.521,-6.571,12.),
        ('Chapel','Clerk',-23.98,-21.29,41.),
        ('Aisle','Widow',-14.,24.45,-63.),
        ('Ambo','Cloth',-6.3,.8,8.),
        ('Marble','Potter',-2.177,10.,-12.),
        ('Apse','Pilgrim',3.281,-4.82,7.),
        ('North','Baker',-26.,-40.681,-12.),
        ('Coast','Spinner',61.315,-11.859,-77.),
        ('Hall','Reader',-13.,-54.,34.),
        ('Stair','Clerk',53.1,24.3,-106.),
        ('Lawn','Dyer',-95.,-39.71,-147.)]
    for j,(name,role,x,y,yaw) in enumerate(stock):
        c.fixed(name,INDEX[role],x,y,yaw,day=j%5!=1,talk=False)


def newviews(c):
    shots=[]
    # Use person-relative cameras where feasible, with a second vantage
    # for groups against a pillar. Reject closed floor and inadequate room.
    items={r['label']:r for r in c.records}
    for label,who,angle,distance,lens,pitch in [
        ('AtWell','Well Spinner',-22,3.56,67,-4),
        ('Partners','Traders Clerk',79,3.22,54,-7),
        ('Plaza','Meeting Reader',119,6.62,68,3),
        ('Bronze','Statue Ceramist',69,4.6,66,4),
        ('Portal','Gate Guest',-116,3.63,54,-6),
        ('Drawloom','Drawloom Buyer',-26,3.16,67,-8),
        ('Dyers','Yarn Seller',129,3.62,65,-4),
        ('Scribe','Letters',-23,3.7,65,-4),
        ('Courtyard','Churchyard Cloth',-15,3.28,59,-6),
        ('Garden','Fountain',125,3.1,63,-7),
        ('Mason','Carving',31,2.9,55,-5),
        ('Masons','Masons Gardener',78,3.98,59,-6),
        ('Atrium','Patrons Baker',138,4.32,66,-4),
        ('Water','Phiale',-71,3.71,56,-6),
        ('Narthex','Narthex',31,4.4,56,-2),
        ('Aisle','Aisle',-14,3.4,66,-3),
        ('Pilgrim','Apse',28,3.52,67,-4),
        ('Prayer','Ambo',-135,5.2,77,9),
        ('Treasury','Treasury Clerk',-78,3.64,59,-7),
        ('College','College Reader',21,3.7,65,-5),
        ('Sea','Coast',-132,3.55,73,1)]:
        target=np.array(items[who]['xy'][0])
        group=who.split(' ')[0]+' '
        if len(who.split())==2:
            matches=[r for r in c.records if r['label'].startswith(group) and r['count']==1]
            if len(matches)==2:target=np.mean([r['xy'][0] for r in matches],axis=0)
        for du in [0,-12,14,-25,26,-39,47,-58,62,92,-108,141,180]:
            a=angle+du
            pos=target+rot(distance,0,a)
            z,free=c.terrain(pos[None,:])
            if free[0]<.255 or z[0]>.29:continue
            eye=np.append(pos,z[0]+1.59)
            dst=np.append(target,items[who]['ground'][0]+1.16)
            if c.probe:
                ray,ob=c.probe.cast(eye[None,:],normalized(dst-eye))
                if ray[0]<distance-.09:continue
            shots.append(stop(label,*pos,float(z[0]),pitch,a+180,1.47)+[float(lens)])
            break
        else:raise ValueError('No camera for '+label)
    inspection('Crowd',shots)
    from street import view
    visits=[]
    for i,(x,y,head) in enumerate([
        (-97.9,-.61,0.),(-78.45,-.84,11.),(-60.27,-.81,4.),(-48.57,-.63,-14.),(-23.71,-.91,0.),
        (-10.78,-.26,178.),(-29.49,.921,182.),(-41.184,.75,178.),(-71.02,.787,170.),(-93.83,1.,181.),
        (-88.776,-1.15,0.),(-63.713,-.52,0.),(-53.248,.39,0.),(-27.89,.11,1.),
        (-19.125,.15,180.),(-38.139,.09,178.),(-59.574,.0,182.),(-74.393,.08,180.),(-84.764,-.58,178.)]):
        visits.append(view('Pass'+str(i),x,y,0.,-1.,head,.64,i==0))
    inspection('Against',visits)
def survey_before_guides():
    import bounds
    # Key the survey by the collision transforms, extent and probe heights.
    # A datum or map change alone must invalidate an older coverage mask.
    from pathlib import Path
    survey_code=[digest(Path(__file__).with_name(k+'.py').read_bytes())
                 for k in ('bounds','headland_plan','shore_plan','palacewalk')]
    manifest=dict(meshes=mesh_records,actors=chunks)
    signature=digest(json.dumps([.096,survey_code,[(mesh_records[r[0]]['hash'],r) for r in chunks if mesh_records[r[0]]['collision']]]).encode())
    file=OUT/'Survey.txt'
    if not file.exists() or file.read_text()!=signature or not (OUT/'MapAll.npz').exists() or np.load(OUT/'MapAll.npz')['unit']!=.096:
        bounds.render(unit=.096,manifest=manifest)
        file.write_text(signature)
def population(fresh=False):
    survey_before_guides()
    c=Streets()
    # Standing conversations also avoid the long walks. Generate those
    # paths now so a new checkout uses the same right of way as a rebake.
    from measure import circuit
    traders(c);commons(c);clusters(c);marketviews()
    circuit()
    seating(c);newviews(c)
    import bakers
    bakers.position(c,len(TAILORS))
    from plots import PARCELS
    from neighbours_cast import record,append_library
    from routines import populate,views
    from bread import PEOPLE
    extra=record(PARCELS)
    # The visitor follows the cast of the bakery.
    first=len(TAILORS)+len(PEOPLE)+1
    import square
    gathering=square.populate(c,first)
    first+=len(gathering)
    from dockhands import costumes,combine
    from docklife import streets
    crews=costumes()
    models={name:first+i for i,name in enumerate(crews)}
    first+=len(crews)
    if extra:
        assert populate(c,PARCELS,first)==len(extra)
        views(PARCELS)
    from headland import passers
    passers(c)
    from shore import activity
    activity(c,models)
    streets(c,models)
    from city_cast import populate as city_cast
    city_cast(c,models)
    count=c.save()
    people=library(list(TAILORS.values())) if fresh or not (OUT/'Residents.json').exists() else prior_library()
    if fresh:bakers.pack_crew(bakers.library_folder())
    cast=bakers.join_crew(people)
    cast=square.join(cast,gathering)
    cast=combine(cast,crews)
    assert len(cast['people'])==first
    from firebrands import watch
    from field_portraits import cameras
    full=append_library(cast,extra)
    cameras(c.records,c.visits,full['people'])
    return dict(full,population=count,watch=watch(c.records))

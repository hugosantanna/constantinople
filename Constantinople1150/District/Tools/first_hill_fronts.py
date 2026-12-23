"""A second use for the existing joinery, never a second house.

See quarters_models.verge and closework. Work locally, before the actor's
nonuniform scale. Retain each doorway, the shutters and all existing bodies.
Inside the small clearance above an oak counter use a shared piece of stock.
The balcony rail and masonry planter are separate, optional seats.
"""
from collections import Counter
from math import cos, radians, sin
import re

from mason import Frame
from quarters_plan import DOORS
from street_goods import (BONE, INDIGO, LAUREL, OCHRE, RUBIA, WELD, WINE, bolt,
                          bowl, coil, flower_crock, grain, harvest, jug, posy,
                          textile)
import stonework as sw

PREFIX = 'FH_Lane_'
HOUSE = re.compile(r'FH_(?:Quarter)?Joinery[A-Za-z]*([123])([0-7])_([A-Za-z]+)')
# Each occupation gets a dominant family and a few quieter secondary trades.
TRADE = {
    'Dyers':   ('Indigo','Madder','Indigo','Linen','Glaze','Loom'),
    'Porters': ('Cord','Cord','Oil','Grain','Rigging','Linen'),
    'Market':  ('Fruit','Honey','Grain','Figs','Oil','Glaze'),
    'Mese':    ('Glaze','Madder','Oil','Loom','Linen','Honey'),
    'Cypress': ('Herbs','Figs','Honey','Herbs','Glaze','Grain'),
    'Gardens': ('Herbs','Linen','Fruit','Oil','Figs','Glaze')
}
DYES = {'Dyers':(0,1,5), 'Porters':(0,2,4), 'Cypress':(4,2,3),
        'Market':(1,3,4), 'Mese':(5,2,0), 'Gardens':(4,5,2)}
APRON = {'Linen':2,'Madder':1,'Loom':5,'Indigo':0,'Glaze':2,'Oil':3,'Cord':0,
         'Rigging':2,'Herbs':4,'Figs':2,'Fruit':2,'Honey':3,'Grain':1}
# Prominent addresses chosen on the walks. These override the random draw,
# never a shutter restriction. Other buildings remain free of fixed roles.
STOPS = {
    (-224.94,9.75): ('Glaze',None),
    (-97.03,-336.33): (None,1),
    (402.29,-147.76): ('Cord',2),
    (369.94,-132.64): ('Indigo',None),
    (177.29,-42.30): ('Herbs',4),
}


def counter(f, trade):
    """Origin at the counter front centre, z=1.151. Projection is .712 m."""
    if trade in ('Linen','Madder','Loom','Indigo'):
        colours = {'Linen':(BONE,LAUREL,BONE,OCHRE), 'Indigo':(INDIGO,WELD,INDIGO,BONE),
                   'Loom':(WINE,LAUREL,BONE,WELD),'Madder':(RUBIA,OCHRE,WINE,BONE)}[trade]
        textile(f.sub(.354), .803, .536, APRON[trade])
        for i,colour in enumerate(colours):
            bolt(f.sub(-.925+i*.195,-.238,a=-4+i*2),colour,.36)
        for i,colour in enumerate(colours[0:3:2]):
            bolt(f.sub(-.827+i*.39,-.238,.118),colour,.395)
        for j in range(3):
            q=f.sub(.32,-.205,.009+.064*j,a=3-4*j)
            q.box('Linen',0,0,0,.53-j*.035,.281,.064,.019,c=colours[3-j])
            for s in (-1,1):
                q.box('Linen',s*.152,.141,.002,.017,.0025,.06,c=colours[j+1])
        f.drum('Wood',.922,-.21,0,.053,.265,10,c=.78)
        f.drum('Linen',.922,-.21,.024,.08,.213,12,c=colours[1],b=.007)
    elif trade in ('Glaze','Oil'):
        textile(f.sub(-.376),.839,.321,APRON[trade])
        for j,k in enumerate((.88,1.53,1.07)):
            jug(f.sub(y=-.389),.19+.375*j,k,'Ware_ClayPale' if j==1 else 'Pottery')
        for i in range(2):
            q=f.sub(-.19-i*.373,-.203,.007)
            for j in range(3-i):
                bowl(q.sub(z=.049*j),(LAUREL,WELD,INDIGO)[(j+i)%3],j==2-i)
        if trade=='Glaze':
            bowl(f.sub(-.955,-.198),WELD)
        else:
            jug(f.sub(y=-.371),-.945,1.175,'Glaze')
    elif trade in ('Cord','Rigging'):
        textile(f.sub(-.58),.704,.291,APRON[trade])
        coil(f.sub(-.595,-.229,.007),.167,5)
        coil(f.sub(-.595,-.229,.007+.155),.109,3,'Flax')
        coil(f.sub(.722,-.225),.177,3,'Basket')
        # The line is being weighed out. The free end crosses the oak lip.
        line=[(-.51,-.309,.252),(-.448,-.294,.159),(-.339,-.192,.029),
              (-.264,-.136,.019),(-.127,-.021,.017),(-.12,.015,-.019),
              (-.093,.033,-.251),(-.107,.042,-.327)]
        for a,b in zip(line,line[1:]):
            f.rod('Rope',a,b,.014,n=6)
        for x,h in ((.045,.287),(.264,.34)):
            f.drum('Cedar',x,-.249,0,.054,h,n=10)
            for z in (0,h-.025):
                f.drum('Wood',x,-.249,z,.093,.025,n=12,b=.004)
            for j in range(6):
                f.drum('Rope' if x<.15 else 'Flax',x,-.249,.025+j*(h-.05)/6,
                       .079-.003*(j%2),(h-.05)/6,n=10,b=.004)
    elif trade in ('Figs','Fruit','Herbs'):
        textile(f.sub(.69),.62,.358,APRON[trade])
        harvest(f.sub(-.829,-.23), RUBIA if trade!='Figs' else WINE, True)
        harvest(f.sub(-.329,-.23,k=.94), WELD if trade!='Herbs' else LAUREL)
        if trade=='Herbs':
            flower_crock(f.sub(.191,-.203,k=.86),BONE)
        else:
            harvest(f.sub(.148,-.235),OCHRE if trade=='Figs' else LAUREL,True)
        jug(f.sub(y=-.366,z=.007),.846,1.27,'Glaze')
        bowl(f.sub(.484,-.208,.007),LAUREL)
    else:
        assert trade in ('Honey','Grain')
        textile(f.sub(-.743),.633,.401,APRON[trade])
        for i,k in enumerate((.92,1.26,.77)):
            if trade=='Honey':
                jug(f.sub(y=-.355),.89-i*.368,k,'Earthenware')
            else:
                grain(f.sub(.872-i*.384,-.224,k=k))
        bowl(f.sub(-.359,-.218),WELD)
        f.round('Grain' if trade=='Grain' else 'OilInAmber',-.359,-.218,.042,.096,.035,12)
        jug(f.sub(y=-.364,z=.007),-.841,1.18,'Ware_Clay')


def make(f, kind, variant):
    if kind=='Counter':
        counter(f,variant)
    elif kind=='End':
        # A clear end beyond the sweep of the shutters. Body and flowers
        # stay entirely on the far side of both hinges.
        if variant==0:
            flower_crock(f.sub(k=.865),BONE)
        elif variant==1:
            harvest(f.sub(k=.91),WELD,True)
        elif variant==2:
            bolt(f.sub(x=-.09),INDIGO,.337)
            bolt(f.sub(x=.09),RUBIA,.382)
        else:
            coil(f.sub(k=.915),.173,5)
    elif kind=='Rail':
        width=(1.274,.923,1.09,.808,1.113,1.275)[variant]
        textile(f,width,(.941,1.125,.716,.857,.959,1.019)[variant],variant,True)
    elif kind=='Pot':
        flower_crock(f,(BONE,WELD,RUBIA)[variant])
    elif kind=='Border':
        for i,x in enumerate((-.949,-.601,-.284,.081,.512,.86)):
            q=f.sub(x,-.023+.056*(i%2),-.009,35*i,.85+.33*sin(variant*4+i*1.83))
            posy(q,(BONE,WELD,(221,94,113))[variant],n=6+i%3)
    else:
        raise ValueError(kind)


def hinges(actors):
    # World-space hinges are placed by campaign_life at a height of 1.261.
    # Quantisation buckets are just an index. Confirm actual centres so
    # round-off or an abutting house cannot mask a moving leaf.
    by_x={}
    for row in actors:
        if row[-1] in ('HillShutterL','HillShutterR'):
            by_x.setdefault(int(row[1]),[]).append(row)
    return by_x


def moving(row, k, by_x):
    _,x,y,z,yaw,sx,sy,*_=row
    u=-2.31 if DOORS[k]>=0 else 2.31
    a=radians(yaw)
    xx=x+(u-.373)*sx*cos(a)-3.74*sy*sin(a)
    yy=y+(u-.373)*sx*sin(a)+3.74*sy*cos(a)
    return any(abs(b[1]-xx)<.001 and abs(b[2]-yy)<.001 and abs(b[3]-z-1.261)<.001
               for key in range(int(xx)-1,int(xx)+2) for b in by_x.get(key,()))


def build(world):
    """Add instances after the campaign has assigned its six surface families."""
    actors=world['actors']
    leaves=hinges(actors)
    breakdown=Counter()
    addresses=Counter()
    parts=Counter()
    models={}
    start=len(sw.chunks)

    for row in actors:
        match=HOUSE.fullmatch(row[0])
        if not match:
            continue
        levels,k,ward=match.groups()
        k,levels=int(k),int(levels)
        _,x,y,z,a,sx,sy,sz,*_=row
        assert sz==1. and min(sx,sy)>.5
        addresses[ward]+=1
        f=Frame(None,x,y,z,a)
        side=1 if DOORS[k]<0 else -1
        ax=side*2.624
        seed=sw.seedfor(f'courtyard/{x:.3f}/{y:.3f}')
        special,colour=STOPS.get((round(x,2),round(y,2)),(None,None))
        featured=colour is not None
        inside=moving(row,k,leaves)
        trade=special or TRADE[ward][(seed//11)%len(TRADE[ward])]
        display=k%2 and not inside and (special or seed%7!=0)

        def install(kind,variant,u,v,h,limit=53.):
            key=f'{PREFIX}{kind}{variant}'
            if key not in models:
                if key in world['meshes']:
                    raise ValueError('repeated furnishing '+key)
                p=Frame(sw.Piece(key,df=False))
                make(p,kind,variant)
                p.mesh.save(False)
                models[key]=sw.mesh_records[key]
            f.instance(key,u*sx,v*sy,h,k=(sx,sy,1.),limit=limit)
            parts[kind]+=1
            breakdown[ward]+=1

        if k%2:
            if inside:
                if special or seed%5!=0:
                    install('End',{'Cypress':0,'Dyers':2,'Porters':3}.get(ward,1),
                            side*3.478,3.967,1.151)
            elif display:
                install('Counter',trade,ax,4.212,1.151)
        elif seed%5<3 or featured:
            # Root below the existing soil cap, not in the edge stones.
            install('Border',(seed//83)%3,ax,3.899,.59,42.)
        if levels>1 and k in (0,3,5):
            if featured or seed//17%7<4:
                dye=colour if featured else DYES[ward][(seed//7)%3]
                # A pair selected deliberately may match at a named house.
                # Elsewhere keep upstairs linen independent of counter stock.
                if display and not featured and dye==APRON[trade]:
                    dye=DYES[ward][(seed//7+1)%3]
                install('Rail',dye,side*(.38+.11*(seed%4)),4.241,4.255,68.)
            if seed//97%4 or featured:
                install('Pot',seed%3,-side*1.432,3.901,3.387,45.)
    actors.extend(sw.chunks[start:])
    world['meshes'].update(models)
    return dict(homes=dict(addresses),placed=dict(breakdown),parts=dict(parts),
                models=len(models),triangles=sum(p['triangles'] for p in models.values()))

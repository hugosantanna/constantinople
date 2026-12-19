"""Open ground floors for the inhabited lanes. Positive Y faces the lane.
The home, yard and workplace use a common, door-relative frame. Furniture
defines both collision and the activity anchors used by timetables.
"""
from mason import *
from house import hardware,drape
from households import seed
from workshops import cubby
from fireside import broadcloth
from plots import PARCELS

FRONTS={'oak':('Rubble','Flaking','Cedar'),'lime':('Lime','Ivory','Wood'),
        'brick':('OldBrick','PaleBrick','OldDoor'),'stone':('Blocks','HoneyLime','Panel'),
        'painted':('RedLime','Milk','Cedar')}
ROOFS={'kiln':('PanCovers',.943),'russet':('PanCovers',.706),
       'rose':('StrawTiles',.762),'buff':('StrawTiles',1.046),
       'smoked':('BurntTiles',.829)}
DATUM=.071
DOOR=(1.57,2.286)

def wall_proxy(row,p,w,d,h):
    # The upper galleries stay visible. Close their undersides for play.
    x=row['door']['x'];width,height=DOOR
    left=x-width*.5+.058
    right=x+width*.5-.058
    for a,b in [(-.5*w,left),(right,.5*w)]:
        p.box('Collision',.5*(a+b),-.176,-.53,b-a,.397,h+.53)
    p.box('Collision',x,-.176,height-.038,right-left,.397,h-height+.038)
    for s in (-1,1):
        p.box('Collision',s*(w*.5-.176),-d*.5,-.53,.386,d,h+.53)
    p.box('Collision',0.,-d+.178,-.53,w,.392,h+.53)
    p.slab('Collision',0.,-d*.5,DATUM,w-.031,d,.35)
    p.box('Collision',0.,-d*.5,h-.174,w,d,sum(row['heights'][1:])+.245)

def entrance(p,w,h,house):
    front=house['front']
    material=FRONTS[front][2]
    trim={'brick':'PaleBrick','stone':'Limestone','lime':'Bedrock','oak':'Cedar','painted':'Limestone'}.get(front,'Limestone')
    p.slab('Bedrock',0,-.021,DATUM,w+.272,.945,.174,.022,c=.82,chip=.66)
    for s in [-1,1]:
        p.box(material,(w*.5-.015)*s,-.175,.068,.112,.414,h-.058,.009,c=.74,grain=3,offset=True)
        if front=='brick':
            for i in range(13):
                p.box('RedBrick' if i%3 else 'PaleBrick',(w*.5+.116)*s,.063,.076+i*.166,
                      .267 if i%2 else .207,.207,.159,.009,c=.89,chip=1.)
        else:
            p.box(trim,s*(w*.5+.109),.026,.06,.201,.223,h-.082,.015,c=.821,chip=.85,grain=3)
        for z in (.026,h-.162):
            p.box('Limestone',s*(w*.5+.113),.056,z,.262,.302,.174,.021,c=.82,chip=.981)
        # Inward opening pair, leaves lie parallel with the passage.
        leaf=p.sub(s*(w*.5-.039),-.395,.088,-90.)
        hardware(leaf,.371,0.,0.,.735,h-.131,material,True,True,True)
        leaf.instance('RingPull',.613,-s*.046,1.037,0 if s<0 else 180,limit=21.)
        for high in (.311,h-.374):
            leaf.rod('Iron',(.02,.0,high),(.02,.0,high+.164),.021,n=9)
    p.box(trim,0,-.069,h-.032,w+.599,.556,.192,.019,c=.887,chip=.89,grain=1)
    if front in ('painted','stone','brick'):
        r=w*.557
        p.arch('Limestone',0.,.014,h+.16,r,.119,.151,n=18,rise=r*.413)
        p.voussoirs('RedBrick' if front=='brick' else 'Bedrock',0,.089,h+.164,r,.086,.146,15,'Cream',6,rise=r*.413,gap=.012)
        p.profile('Ivory' if front=='painted' else 'PaleBrick',
                  [(r*cos(i*pi/22),h+.158+r*.413*sin(i*pi/22)) for i in range(23)],.028,.064,.841)
        if front=='painted':
            for j in range(5):
                p.sub((j-2)*.251,.045,h+.26+.12*sin(j*pi/4),45).box('RedLime',0,0,0,.096,.081,.091,.012,c=.754)
    elif front=='oak':
        p.box('Pine',0,.19,h+.156,w+.678,.637,.073,.011,c=.73,grain=1)
        for s in (-1,1):p.beam('Cedar',(s*.923,.147,h-.162),(s*.923,.429,h+.155),.061,.074)

def prepare(p,q,house,w,d,h,x):
    # Local anchors are kept in the household record. No lane derives an
    # occupation from a character's texture or from a hard-coded region id.
    s=-1 if x>0 else 1
    house['at']={'door':[x,.83],'inside':[x,-1.54],
                 'home':[x,-d+1.57],'middle':[x,-d*.483]}
    house['goods']=[]
    for side in (-1,1):
        q.box('Collision',x+side*(DOOR[0]*.5-.039),-.757,DATUM,.097,.734,2.11)
    # Signs of use remain local to the module. Eliminate the old backdrop.
    p.slab('Shady' if house['means']=='modest' else 'Flags',0,-d*.5,DATUM,w-.384,d-.388,.129,c=.823)
    p.slab('Panel',0,-d*.5,h-.071,w-.481,d-.489,.097,c=.63)
    beams=max(4,round((w-.74)/.983))
    for j in range(beams):
        u=(w-.743)*((j+.5)/beams-.5)
        p.box('Cedar',u,-d*.5,h-.339,.151,d-.563,.192,.014,c=.68,grain=2,offset=True)
    for side in [-1,1]:
        p.box('Wood',side*(w*.5-.393),-d*.5,.079,.084,d-.694,.172,.013,c=.743,grain=2)
        p.box('Wood',side*(w*.5-.377),-d*.5,h-.441,.164,d-.677,.147,.011,c=.666,grain=2)
    return s

def partition(p,q,house,w,d,h,s):
    # Front workstation, sleeping area behind. A continuous aisle from
    # the door to the rear is kept clear on the other side of the house.
    layout=house['plan']
    if layout=='one_room':return
    span=min(w*.494,w-3.337)
    mid=s*(.5*w-.371-.5*span)
    z=-d*.541
    if layout in ('curtain','back_room','two_bays'):
        end=s*(w*.5-.388-span)
        p.box('Cedar',end,z,DATUM,.13,.136,h-.189,.009,c=.752,grain=3)
        if layout=='curtain':
            drape(p,mid,z,2.4,span-.136,2.22,'DyerRed' if house['means']=='wealthy' else 'Flax')
            p.box('Cedar',mid,z,2.472,span,.118,.126,.012,c=.72,grain=1)
        else:
            p.box('Ash',mid,z,DATUM,span,.103,h-.21,c=.828)
            p.box('Wood',mid,z,.074,span,.187,.169,.011,c=.73,grain=1)
            p.box('Cedar',mid,z,2.375,span,.166,.143,.01,c=.797,grain=1)
            for j in range(1,max(2,round(span/.694))):
                p.box('Wood',end+s*span*j/max(2,round(span/.694)),z,.16,.087,.138,h-.388,.009,c=.661,grain=3)
        q.box('Collision',mid,z,DATUM,span,.152,h-.237)
    if layout in ('side_bay','two_bays'):
        x=s*(.5*w-2.825)
        near=-d*.573
        width=d+near-1.816
        v=near-.5*width
        a=p.sub(x,v,.0,90)
        a.box('Wood',0.,0.,DATUM,width,.152,.769,.008,c=.762,grain=1)
        for j in range(max(3,round(width/.144))):
            n=max(3,round(width/.144))
            a.box('Walnut',(j+.5-n*.5)*width/n,0.,.83,.048,.058,1.221,.007,c=.743,grain=3)
        a.box('Cedar',0,0,2.031,width+.053,.157,.098,.016,c=.716)
        q.box('Collision',x,v,DATUM,.156,width,2.08)

def bench(p,q,x,y,w,d,h,wood='Cedar'):
    for i in [-1,1]:
        for j in [-1,1]:
            a=x+i*(w*.5-.086);b=y+j*(d*.5-.076)
            p.box('Wood',a,b,DATUM,.083,.084,h-.044,.009,c=.761,grain=3)
            p.rod('Iron',(a,b,.147),(a,b,.181),.056,n=8)
        p.box('Wood',x,y+i*(d*.5-.076),h-.09,w-.096,.047,.103,.006,c=.811,grain=1)
    for j in (-1,1):
        p.slab(wood,x,y+j*d*.25,DATUM+h,w,.5*d-.003,.062,.007,c=.857+.083*j,grain=1,chip=.617)
    q.box('Collision',x,y,DATUM-.013,w-.015,d-.009,h+.013)
    return p.sub(x,y,DATUM+h)

def add_goods(house,kind,x,y,z=DATUM,yaw=0.):
    house['goods'].append([kind,x,y,z,yaw])

def hall(row,p,q,w,d,h):
    house=row['household']
    x=row['door']['x']
    s=prepare(p,q,house,w,d,h,x)
    partition(p,q,house,w,d,h,s)
    tr=house['trade']
    # A piece of furniture occupies a reserved rectangle. Change its
    # dressing or replace the module without touching another house.
    gear=house['fittings']
    formal=house['means']=='wealthy'
    basic=house['means']=='modest'
    end=s*(w*.5-1.584)
    rear=-d+1.051
    floor=DATUM
    if gear=='sleep':
        p.instance('PlankBed',end,-d+1.818,floor,180,1.,47.)
        q.box('Collision',end,-d+1.818,floor,1.239,2.129,.823)
    elif gear=='chests':
        p.instance('CypressCoffer',end,rear,floor,0.,1.,49.)
        q.box('Collision',end,rear,floor,1.642,.748,.704)
        p.instance('ReedBasket',end+s*.471,rear,.706+floor,34.,.798,23.)
        p.instance('LidReed',end+s*.471,rear,.706+floor+.217,34.,.798,23.)
        broadcloth(p,end-s*.31,rear,.707+floor,.555,.348,row['seed']%5)
    elif gear=='meals':
        a=bench(p,q,end,rear+.104,1.821,.831,.646,'Pine')
        a.instance('ReedFruit',s*.438,-.05,.0,39.,.873,32.)
        add_goods(house,'Bowl',end-s*.41,rear+.276,floor+.646,12.)
        add_goods(house,'BreadLoaf',end-s*.49,rear-.072,floor+.646,53.)
        add_goods(house,'Cup',end-.017,rear+.225,floor+.646,27.)
        add_goods(house,'Stool',end,rear+.971,floor,-8.)
    elif gear=='books':
        p.instance('ReadingTable',end,rear,floor,0.,1.,45.)
        q.box('Collision',end,rear,floor,1.153,.716,.86)
        p.instance('ClerksSeat',end,rear+.92,floor,163.,1.,38.)
        q.box('Collision',end,rear+.92,floor,.556,.566,1.091)
        for j in range(4):
            a=p.sub(end+(j-1.5)*.196,rear,.871+floor,81.+j*7.35)
            a.rod('WaxIvory',(-.179,.0,.044),(.179,.0,.044),.044,c=.792,n=13)
            a.rod('RedCord',(-.022,.0,.044),(.0,.0,.044),.047,c=.932,n=13)
    elif gear=='textiles':
        cubby(p,end,rear,floor,1.881,.692,.921)
        q.box('Collision',end,rear,floor,1.883,.695,.921)
        for u in [-.523,.39]:
            for i in range(3 if u<0 else 2):broadcloth(p,end+u,rear,.921+floor+.057*i,.612,.37,1+i+(2 if u<0 else 0))
        p.instance('ReedBasket',end-.187,rear+.81,floor,19.,.935,32.)
        q.box('Collision',end-.187,rear+.81,floor,.419,.427,.336)
    # A wool mat, timber pegs, hanging garments and a night lamp.
    rng=random.Random(seed(house['key'],'domestic'))
    u=1.292 if basic else min(2.63,w*.311)
    v=min(2.08,d*.278)
    mat='Flatweave'+str(rng.randrange(5))
    p.face(mat,[(-u/2,-d*.437-v/2,floor+.006),(u/2,-d*.437-v/2,floor+.006),
                (u/2,-d*.437+v/2,floor+.006),(-u/2,-d*.437+v/2,floor+.006)],.777,
           uv=[(0,0),(1,0),(1,1),(0,1)])
    for i in [-1,1]:
        for j in range(31):
            a=(j-15)*u/31.
            p.rod('Flax',(a,-d*.437+i*v*.5,floor+.008),(a+.006,-d*.437+i*(v*.5+rng.uniform(.019,.049)),floor+.005),.004,n=4)
    # Side wall used for cloth and hanging objects. The peg rail is below
    # the high side windows on a corner house.
    a=p.sub(-s*(w*.5-.438),-d*.564,0.,-90*s)
    if -s in row['party']:
        a.box('Cedar',0,0.,1.929,1.806,.118,.133,.008,c=.752,grain=1)
        for j in [-2,-1,0,1,2]:
            a.rod('Pine',(j*.357,.042,1.925),(j*.357,.191,1.981),.018,n=8)
        drape(a,0,.132,1.918,1.174,1.311,'Indigo' if formal else 'Wheat',int(not basic))
    # The store side opposite the door never closes the entry aisle.
    tx=s*(w*.5-1.679)
    ty=-1.526
    if tr=='weaving':
        ty=-1.939
        p.instance('FrameLoom0',tx,ty,floor,0.,.921,44.)
        q.box('Collision',tx,ty,floor,1.702,2.22,2.08)
        add_goods(house,'SilkBolt',tx-s*1.369,-.929,floor,90.)
        house['at']['work']=[tx-s*1.513,ty-.269]
        house['face']=0. if s==1 else 180.
    else:
        t=bench(p,q,tx,ty,1.93,.799,.781)
        top=floor+.781
        if tr in ('vegetables','poultry'):
            t.instance('ReedGreen' if tr=='vegetables' else 'ReedGrain',.539,0,0.,37.,.94,37.)
            add_goods(house,'Basket_Round',tx-.437,ty,top,27.)
            add_goods(house,'Cup',tx+.031,ty+.193,top,96.)
        elif tr=='pottery':
            for i,kind in enumerate(('CookingPot','Jug','Cup','Bowl','OilLamp')):
                add_goods(house,kind,tx-.678+i*.334,ty-.051+.159*sin(i*4.1),top,46.*i+19.)
            add_goods(house,'Amphora_Round',tx+s*1.062,ty+.421,floor,79.)
            add_goods(house,'Amphora_Tall',tx+s*1.071,ty-.189,floor,25.)
        else:
            add_goods(house,'Balance',tx-.571,ty,top,4.)
            add_goods(house,'Weight_Bronze',tx-.221,ty+.174,top,32.)
            add_goods(house,'BreadLoaf',tx+.031,ty+.081,top,-4.)
            t.instance('ReedGrain',.518,.023,.0,12.,1.,43.)
        house['at']['work']=[tx,ty-.998]
        house['face']=90.
    if abs(tx-x)>4.07:
        a=(tx+x)*.5
        p.instance('Storage',a,-.943,floor,11.,.903,45.)
        q.box('Collision',a,-.943,floor,.652,.62,.816)
        add_goods(house,'Bucket',a-s*.65,-.864,floor,23.)
    if formal:
        # Timber ledge with one of the contemporary family's belongings.
        p.instance('PlankBox',x+s*1.39,-d+.982,floor,12.,.879,35.)
        q.box('Collision',x+s*1.39,-d+.982,floor,.669,.581,.427)
    # Allow a soft bounce from the open doorway by day, and warm lamp
    # light from the table side at night.
    lamp(p.pt(x+s*.782,-1.696,2.338),'HouseSky',126 if basic else 218,465,4690)
    lamp(p.pt(tx,ty-.328,1.539),'HouseLamp',91,446,2120)
    if house['trade'] in ('poultry','vegetables'):
        garden(row,p,q,s,tx)

def garden(row,p,q,s,tx):
    # The apron ends 2.14 m from the house, outside the pedestrian route.
    house=row['household']
    x=tx-s*.389
    width=3.134
    a=p.sub(x,1.189,-.053)
    b=q.sub(x,1.189,-.053)
    house['at']['yard']=[x,2.838]
    house['yardCenter']=[x,1.189]
    plant=house['trade']=='vegetables'
    a.slab('ClayLoam' if plant else 'Dust',0.,0.,.22 if plant else .036,width,1.386,.241,c=.671)
    b.box('Collision',0.,0.,-.138,width+.127,1.556,.562 if plant else 1.467)
    for sign in (-1,1):
        for j in range(2):
            l,t=(width,1.471) if not j else (1.427,width+.052)
            rail=a.sub(a=90*j+(180 if sign<0 else 0))
            if plant:
                n=round(l/.436)
                for k in range(n):
                    rail.box('Blocks' if k%3 else 'Bedrock',l*((k+.5)/n-.5),.5*t,-.067,
                             l/n-.007,.129,.389,.011,c=.754+.076*sin(k),chip=.711)
            else:
                for u in (-.46,.46):
                    rail.box('Wood',u*l,.5*t,-.067,.065,.062,.839,.008,c=.79,grain=3)
                for k in range(3):
                    rail.box('Cedar',0,.5*t-.036,.089+k*.282,l,.052,.078,.006,c=.767,grain=1)
                n=round(l/.144)
                for k in range(n):
                    rail.box('Pine',l*((k+.5)/n-.5),.5*t+.009,.011,.041,.044,.797,.006,c=.77+.12*cos(k),grain=3)
    if plant:
        for j in range(3):
            for i in range(8):
                u=(i-3.5)*.369+.031*sin(j*217+i)
                v=.416*(j-1)+.015*cos(i*5)
                a.instance('LeafBed'+str((row['seed']+i+j)%4),u,v,.215,i*106.+31*j,.78+.227*abs(sin(j*6+i)),28.)
        p.instance('HerbPot1',x+.27,2.338,-.05,27.,.647,25.)
    else:
        coop=a.sub(-s*1.02,-.181)
        for side in [-1,1]:
            coop.box('Panel',side*.478,0.,.039,.045,.915,1.029,.007,c=.681,grain=3)
            coop.box('Pine',side*.367,.443,.038,.211,.044,.832,.006,c=.79,grain=3)
        coop.box('Panel',0.,-.414,.02,.951,.051,1.017,.009,c=.576)
        coop.box('Pine',0,.433,.595,.936,.043,.45,.006,c=.775,grain=1)
        for k in range(6):
            u=(k-2.5)*.18
            coop.beam('Cedar',(u,-.51,1.19),(u,.57,.946),.177,.078,c=.86-.044*(k%3))
        coop.instance('ReedGrain',0.,.019,.042,43.,.883,24.)
        a.instance('Basin',s*1.246,-.344,.038,11.,.893,33.)
        for k,(u,v,yaw,colour) in enumerate([(-.117,.153,89,0),(.637,-.179,124,1),(.962,.394,178,2)]):
            place('YardHen'+str(colour),a.pt(u*s,v,.033),a.a+(yaw if s>0 else 180-yaw),limit=31.,static=False,style='Hen')
        for k in range(44):
            a.round('Grain',.91*s+.301*sin(k*32.4),.119+.24*cos(k*5.7),.037,.008,.009,n=5,c=.78)

def commodities():
    for j in range(4):
        f=Frame(Piece('LeafBed'+str(j),df=False,nanite=False))
        rng=f.rng
        for n in range(13):
            length=rng.uniform(.173,.312) if j<3 else rng.uniform(.219,.409)
            slope=.241+n*.097 if j<3 else .114+n*.038
            width=rng.uniform(.042,.079) if j<3 else .014
            a=f.sub(.017*sin(n),.017*cos(n),0.,n*137.08+j*7.)
            parts=[]
            for i in range(7):
                t=i/6.
                dx=length*(1.-cos(slope*t))/slope+.022*t
                z=length*sin(slope*t)/slope-.072*t*t*(n/13)
                w=.002+width*sin(pi*t)**.59
                fold=(.014*sin(8*t+3*j)+.014)*sin(pi*t)
                parts.append([(dx,w,z+fold),(dx-.007,0,z),(dx,-w,z+fold)])
            for r0,r1 in zip(parts,parts[1:]):
                for k in range(2):
                    quad=[r0[k],r0[k+1],r1[k+1],r1[k]]
                    m='VineGreen' if (j+n)%3 else 'Ivy'
                    a.face(m,quad,.619+.029*n)
                    a.face(m,quad[::-1],.71+.017*n)
                if j<3 and n%2==0:a.rod('VineGreen',r0[1],r1[1],.0026,n=4,c=.949)
        f.mesh.save(False)
    for j in range(3):
        f=Frame(Piece('YardHen'+str(j),df=False,nanite=False))
        feather=['Walnut','MilkCloth','Char'][j]
        def oval(x,y,z,rx,ry,rz,m,tint=.82,slope=0.,n=14):
            # Elliptical sections with the body carried forward on two legs.
            def point(i,k):
                a=tau*i/n;t=pi*k/9.
                dx=rx*sin(t)*cos(a)
                return (x+dx,y+ry*sin(t)*sin(a),z-rz*cos(t)+dx*slope)
            for k in range(9):
                for i in range(n):
                    points=[point(i,k),point(i+1,k),point(i+1,k+1),point(i,k+1)]
                    if k==0:points.pop(0)
                    if k==8:points.pop()
                    f.face(m,points,tint+.033*sin(i*45+k))
        for side in (-1,1):
            y=.054*side;u=.018*side
            f.rod('Saffron',(u,y,.012),(u-.012,y,.147),.0074,n=8,c=.735)
            for k in [-1,0,1]:
                f.rod('Saffron',(u,y,.015),(u+.047-.009*abs(k),y+k*.027,.004),.0046,c=.686,n=6)
            f.rod('Saffron',(u,y,.013),(u-.026,y,.005),.0043,n=5)
            oval(u,y,.137,.043,.035,.044,feather,.631,n=9)
        oval(.0,0,.202,.151,.094,.102,feather,.781,-.113)
        for side in (-1,1):
            oval(-.024,side*.074,.201,.126,.031,.066,feather,.64,.119)
            for k in range(5):
                oval(-.046+k*.018,side*(.09+.003*k),.169+.014*k,.076,.008,.016,feather,.627+.051*k,.267,n=8)
        for k in range(6):
            oval(-.149,(k-2.5)*.016,.275-.009*abs(k-3),.074,.019,.033,'Char' if j!=1 else 'Walnut',.682,-.633,n=8)
        oval(.098,0,.275,.064,.055,.082,feather,.973,.441)
        oval(.144,0,.341,.05,.041,.046,feather,.883)
        for side in [-1,1]:
            oval(.161,side*.037,.354,.007,.006,.007,'Char',.31,n=8)
        for k in range(4):
            oval(.122+.016*k,0,.384,.011,.009,.015+.012*sin(k*pi/3),'RedCord',.882,n=7)
        oval(.179,0,.315,.014,.012,.025,'RedCord',.856,n=7)
        f.rod('Saffron',(.183,0,.344),(.217,0,.337),.012,n=7,end=.002)
        f.mesh.save(False)

def residents_wares(book):
    from wares import Shop
    for row in PARCELS:
        if not row.get('household'):continue
        h=row['household']
        x,y,z,a=row['origin']
        shop=Shop(book,h['key'],(x,y,z),a)
        for i,(kind,u,v,height,yaw) in enumerate(h['goods']):
            shop.add(str(i),kind,u,v,height,yaw)

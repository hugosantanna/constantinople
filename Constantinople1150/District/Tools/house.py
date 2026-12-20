"""The eastern shopping street. Projecting rooms, shops, separate shutters,
demountable awnings, door leaves and service rooms with a walkable floor.
Reconstruction by analogy. No complete medieval elevation survives here.
"""
from goods import *
from finishes import external
from openings import back_wall,side_room,veil,lampshades,tile
from quarters_palette import SHOP_WASH
CLOTHS=['MilkCloth','Flax','Mulberry','Cinnabar','Saffron','Ivy','Lapis','Walnut','Turquoise','Indigo']
STOCK={
    'potter':['Hydria','Jug','Jar','Pitcher','Flask','Bowl','Basin'],
    'dyer':['Jug','Flask','Basin','Bowl','ReedBasket'],
    'silversmith':['SilverDish','SilverDish','MortarDish','Pitcher','Flask'],
    'druggist':['MortarDish','SpiceWhite','SpiceRed','SpiceYellow','SpiceBlack','Flask','Jug'],
    'grocer':['ReedFruit','ReedGreen','ReedGrapes','ReedGrain','Jar','Bowl'],
    'tavern':['Pitcher','Flask','Jug','Bowl','Jar','Hydria'],
    'cloth':['ReedBasket','Flask','Bowl','Pitcher']}
def hardware(p,x,y,z,w,h,material,bar=True,hinge=True,stud=True):
    # Edge-hung boards. +Y is outside.
    n=max(3,round(w/.155));step=w/n
    for i in range(n):
        px=x+(i+.5)*step-w*.5
        p.box(material,px,y,z,step-.004,.073,h,.004,c=p.rng.uniform(.68,1.),grain=3,offset=True)
    for i in (-1,1):
        at=z+h*(.5+i*.337)
        if bar:
            p.box('Cedar',x,y-.05,at-.057,w-.03,.067,.114,.007,c=.75,grain=1)
        if hinge:
            p.box('Iron',x-w*.137,y+.043,at-.021,w*.69,.019,.043,.003,c=.69)
            p.drum('Iron',x-w*.46,y+.05,at-.064,.023,.13,n=8)
            p.box('Iron',x+.19*w,y+.048,at-.031,.071,.025,.062,.007)
            if stud:
                for j in range(n):
                    px=x+(j+.5)*step-w*.5
                    p.rod('Bronze' if j==0 else 'Iron',(px,y+.038,at),(px,y+.067,at),.012,n=6)
    if bar:p.beam('Wood',(x-.374*w,y-.084,z+.23*h),(x+.374*w,y-.084,z+.77*h),.053,.093,c=.75)
def door(p,x,y,z,w=1.14,h=2.18,open=False,material='Cedar',arch=True,sign=1,fan=.73):
    q=p.sub(x,y,z)
    for s in (-1,1):
        q.box('Wood',s*(w*.5+.027),.01,-.027,.099,.167,h+.046,.009,c=.7,grain=3,offset=True)
        q.box('Limestone',s*(w*.5+.122),.074,-.02,.165,.169,h+.058,.018,c=.91,chip=.86)
        q.box('Mortar',s*(w*.5+.12),.085,h-.068,.228,.194,.161,.01)
    q.box('Limestone',0,.09,h+.027,w+.575,.262,.213,.019,c=.95,chip=.78,offset=True)
    q.box('Bedrock',0,.042,-.055,w+.269,.628,.126,.024,chip=.93)
    if arch:
        r=w*.55
        q.profile('Dark',[(r*cos(i*pi/16),h+.24+r*fan*sin(i*pi/16)) for i in range(17)],.016,.068)
        q.arch('Mortar',0,.032,h+.24,r,.135,.171,n=17,rise=r*fan)
        q.voussoirs('RedBrick',0,.096,h+.23,r,.108,.175,15,'Cream',7,rise=r*fan,gap=.012)
        for j in range(-6,7):
            ax=j*r/7.
            q.rod('Iron',(ax,.085,h+.237),(ax,.084,h+.24+(fan-.02)*sqrt(r*r-ax*ax)),.011,n=6)
        q.box('Bronze',0,.076,h+.417,r*1.86,.029,.025)
    if open:
        leaf=q.sub(-w*.5,.093,.087,107)
        hardware(leaf,w*.47,0,0,w*.94,h-.137,material)
        leaf.instance('RingPull',w*.79,.04,h*.47,limit=35)
    else:
        q.box('Dark',0,-.065,0,w+.03,.027,h+.065)
        hardware(q,0,.004,.071,w-.061,h-.085,material)
        q.instance('RingPull',w*.276,.05,h*.494,limit=39)
        q.box('Iron',w*.317,.07,h*.435,.055,.042,.095,.007)
def wood_window(p,x,y,z,w,h,style=0,opens=2,canopy=False,through=False):
    q=p.sub(x,y,z)
    # Dark shadow recess with stepped jambs, shutter pintles and hardware.
    if through:
        for side in (-1,1):
            q.box('Pine',side*(w*.5-.008),-.184,-.021,.082,.417,h+.08,.007,c=.853,grain=3)
            q.box('Wood',side*(w*.5+.017),-.369,-.111,.119,.119,h+.149,.011,c=.878,grain=3)
        for z1 in (-.013,h-.04):
            q.box('Cedar',0,-.199,z1,w+.297,.481,.092,.008,c=.873,grain=1)
        p.rng.uniform(.23,.71) # preserve the existing shutter opening angles
    else:
        q.box('Dark',0,.012,0,w,.027,h)
        v=p.rng.uniform(.23,.71)
        if opens:veil(q,w,h,style,.057,.459+v,style%2==1)
    for s in (-1,1):
        q.box('Wood',s*(w*.5-.03),.093,-.023,.101,.24,h+.078,.008,grain=3)
    q.box('Pine',0,.097,-.11,w+.39,.37,.133,.015,c=.77,grain=1,offset=True)
    q.box('Char',0,.103,h-.015,w+.21,.267,.143,.009,c=.9,grain=1)
    for j in range(1,4):
        q.box('Wood',w*(j/4.-.5),.11,.027,.039,.048,h-.053,.005,c=.71)
    for j in range(1,4):
        q.box('Wood',0,.131,j*h/4,w-.081,.048,.041,.002,c=.8)
    mat=('Shutter','Cedar','Wood','Pine')[style%4]
    for s in (-1,1):
        angle=p.rng.uniform(125,157) if opens==2 or opens==1 and s<0 else p.rng.uniform(0,3.5)
        # The right-hand leaf has an outside face on its back after rotation.
        leaf=q.sub(s*(w*.5-.014),.201,.03,-s*angle)
        if s<0:hardware(leaf,w*.24,0,0,w*.477,h-.067,mat,bar=True,hinge=True,stud=False)
        else:
            hardware(leaf,-w*.24,0,0,w*.477,h-.067,mat,bar=True,hinge=False)
            for k in (-1,1):
                leaf.box('Iron',-w*.18,.051,h*(.5+k*.286),.366*w,.033,.043,.003)
    if canopy:
        for s in (-1,1):
            q.beam('Pine',(.55*w*s,.025,h-.28),(.55*w*s,.51,h+.129),.065,.083)
        for j in range(8):
            ax=(j-3.5)*(w+.58)/8.
            q.beam('Cedar',(ax,-.03,h+.33),(ax,.593,h+.12),(w+.55)/8.,.066,c=.9)
        q.box('Wood',0,.58,h+.08,w+.611,.097,.106,.008,grain=1)
def shutter_unit(p,x,y,z,w,h,style,through=False):
    q=p.sub(x,y,z)
    # Flat marble string under an arcade of paired light openings.
    q.box('Limestone',0,.058,-.135,w+.417,.396,.162,.018,c=.94,chip=.7)
    for side in [-1,1]:
        r=w*.239;xc=side*(r+.018)
        if not through:q.box('Dark',xc,.027,0,r*2,.055,h)
        else:
            for s in (-1,1):
                q.box('Cedar',xc+s*(r-.019),-.118,.016,.069,.455,h-.009,.005,c=.729,grain=3)
            q.box('Wood',xc,-.136,-.043,2.*r,.427,.086,.006,c=.707,grain=1)
        q.profile('Dark',[(xc+r*cos(j*pi/13),h+r*sin(j*pi/13)) for j in range(14)],.039,.095)
        q.arch('Mortar',xc,.066,h,r,.15,.164,n=14)
        q.voussoirs('OldBrick',xc,.141,h,r,.088,.166,11,'MarbleCut',5)
        for j in range(-2,3):q.box('Wood',xc+j*r/3,.12,0,.034,.065,h+sqrt(max(0.,r*r-(j*r/3)**2)),.004)
        for k in [1,2,3]:q.box('Wood',xc,.125,h*k/3,2*r,.063,.041,.003)
    for s in (-1,1):q.box('Cream',s*(w*.5+.051),.073,0,.139,.238,h+.081,.009,chip=.67)
    q.drum('Proconnesian',0,.16,0,.065,h-.038,14)
    q.drum('Proconnesian',0,.16,h-.12,.073,.134,12,top=.124)
    q.box('Giallo',0,.121,h-.035,.251,.246,.075,.009)
def canopy(p,x,y,z,w,projection,main='Mulberry',stripe='Flax',slope=.64,scallops=True):
    q=p.sub(x,y,z)
    for s in [-1,1]:
        tx=w*.5*s
        q.beam('Cedar',(tx,-.09,.02),(tx,projection+.14,-slope),.079,.085)
        q.rod('Rope',(tx,.04,.83),(tx,projection+.071,-slope-.009),.009,n=6)
        q.rod('Iron',(tx,-.09,.815),(tx,.164,.815),.022,n=8)
    q.rod('Wood',(-w*.5-.19,projection,-slope-.031),(w*.5+.19,projection,-slope-.031),.045,n=10)
    n=round(w/.32)
    count=10
    sag=p.rng.uniform(.063,.184)
    def corner(j,i):
        u=i/count;v=j/n
        droop=-.041*sin(v*pi)
        return (w*(v-.5),projection*u,.055-slope*u-sag*4*u*(1-u)+droop+.012*sin(v*91+u*13)*u)
    for j in range(n):
        m=main if j%4 in (0,1,2) else stripe
        for i in range(count):
            q.face(m,[corner(j,i),corner(j+1,i),corner(j+1,i+1),corner(j,i+1)],.95,uv=[(u*w/(n*.48),v*projection/(count*.48)) for u,v in [(j,i),(j+1,i),(j+1,i+1),(j,i+1)]])
        x0,y0,z0=corner(j,count);x1,y1,z1=corner(j+1,count)
        for k in range(5):
            def hem(t):
                return (mix(x0,x1,t),y0+.026*sin(t*2*pi+j*.53),mix(z0,z1,t)-.162-(.086*sin(t*pi) if scallops else 0.))
            t=k/5;u=(k+1)/5
            q.face(m,[blend((x0,y0,z0),(x1,y1,z1),t),blend((x0,y0,z0),(x1,y1,z1),u),hem(u),hem(t)],.97)
            q.rod('Flax',hem(t),hem(u),.0055,n=5)
def drape(p,x,y,z,w,h,cloth,kind=0):
    q=p.sub(x,y,z)
    q.rod('Wood',(-w*.5-.16,0,.049),(w*.5+.16,0,.049),.025,n=9)
    n=17;rows=15
    def seam(t,s):
        return ((t-.5)*w+.053*s*s*sin(7*t+1.8*s),.05*sin(t*29+1.9*s)+.06*s*s+.014*sin(7*s-29*t),.049-s*h+.020*sin(t*13)*s+.039*s*s*sin(4*t+.94))
    for i in range(n):
        for j in range(rows):
            accent=j in (2,12,14) or i in (0,n-1)
            diamond=abs(i-8)+abs(j-7)
            m='Saffron' if accent or (kind and diamond in (1,4)) else 'Flax' if kind and diamond in (2,5) else cloth
            ab=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            q.face(m,[seam(a/n,b/rows) for a,b in ab],.94,uv=[(a/n*w/.44,b/rows*h/.44) for a,b in ab])
        q.rod('Flax',seam(i/n,1.),plus(seam(i/n,1.),(0,.015,-.076)),.0037,n=5)
def shelf(p,x,y,z,w,h,kind='potter',slats=4):
    q=p.sub(x,y,z)
    for s in [-1,1]:
        q.box('Cedar',s*w*.49,0,0,.061,.339,h,.006,c=.78,grain=3)
    for j in range(slats):
        at=.106+j*(h-.34)/(slats-1)
        q.box('Wood',0,0,at,w+.063,.368,.056,.007,c=.72,grain=1)
        across=max(3,round(w/.39))
        for i in range(across):
            if p.rng.random()<.24:continue
            key=p.rng.choice(STOCK[kind])
            s=p.rng.uniform(.53,.845)
            if key.startswith('Reed'):s*=.72
            q.instance(key,((i+.5)/across-.5)*(w-.205),p.rng.uniform(-.045,.045),at+.056,p.rng.uniform(0,180),s,limit=43)
def counter(p,x,y,kind,ax=0.):
    q=p.sub(x,y,0,ax)
    q.instance('OilTable',limit=68)
    if kind in ('dyer','cloth'):
        for i in range(5):
            orders=[0,1] if i in (0,2,3) else [0]
            for j in orders:
                mat=CLOTHS[(i+3*j+2)%len(CLOTHS)] if kind=='cloth' else ['Ivy','Indigo','Flax','Saffron','Cinnabar'][(i+2*j)%5]
                # Tangent to the lower pair. Bound ends expose the roll
                # of linen wound around a turned spindle.
                radius=.136
                z=.869+radius+j*sqrt((2*radius)**2-.148**2)
                x=(i-2)*.296+.148*j
                rear=-.318+.05*sin(i*1.64+j)
                front=.306+.039*sin(i*2.879+.114*j)
                q.rod(mat,(x,rear,z),(x,front,z),radius,n=24)
                for y0 in [rear+.041,rear+.055,front-.053,front-.078]:
                    q.rod('Flax' if mat!='Flax' else 'Lapis',(x,y0,z),(x,y0+.008,z),radius+.0015,n=24)
                for turn in range(6):
                    at=front+.00113*turn
                    q.rod('Rope' if turn%2 else 'Flax',(x,at,z),(x,at+.0013,z),radius*(.832-.084*turn),n=21)
                q.rod('Wood',(x,front,z),(x,front+.041,z),.033,n=12)
                q.rod('Char',(x,front+.041,z),(x,front+.042,z),.0171,n=10)
    else:
        keyset=STOCK[kind]
        for row in (-1,1):
            for i in range(5):
                key=keyset[(i+row+2)%len(keyset)]
                s=p.rng.uniform(.71,.98)
                if key.startswith('Reed'):s*=.71
                q.instance(key,(i-2)*.351,row*.171,.869,p.rng.random()*360,s,limit=50)
def commodity(p,kind,x,y,side=1):
    r=p.rng
    ox,oy=x,y
    if kind in ('cloth','dyer'):
        for j in range(3):
            t=p.sub(x+(j-1)*.73,y,.045)
            t.instance('Tub',0,0,-.04,r.random()*98,.95,limit=48)
            t.drum(('Cinnabar','Indigo','Saffron')[j],0,0,.275,.223,.034,18)
            t.rod('Cedar',(-.04,0,.11),(.21,.13,.8),.015,n=7)
    elif kind in ('potter','tavern'):
        for j in range(3):
            p.instance(('Hydria','Storage','Jar')[j],x+(j-1)*.72,y,0,r.random()*197,1.,limit=62)
    elif kind in ('druggist','grocer'):
        for i in range(3):p.instance(['ReedGrain','ReedFruit','ReedGreen'][i],x+(i-1)*.613,y,.01,r.random()*176,1.1,limit=55)
    else:
        for i in range(2):p.instance('PlankBox',x+(i-.5)*.82,y,.006,i*9,1.,limit=65)
        p.instance('OpenCrate',x-.357,y,.49,-6,.8,limit=51)

def hipped_roof(p,w,d,h,over=.45,pitch=.414,end=.46,tiles='Tiles',detail=0,proxy=None):
    width=w+over*2;depth=d+over*2
    q=p.sub(0,0,h)
    top=pitch*min(depth,width)*.5;hi=.14+top
    r=max(.16,width*.5-min(width*.46,depth*end))
    # Parts project on all four sides. An unbroken ridge, cap tiles, barge and
    # visible timber ends keep the underside from reading as a paper sheet.
    eaves=[(-width*.5,-depth*.5,.14),(width*.5,-depth*.5,.14),(width*.5,depth*.5,.14),(-width*.5,depth*.5,.14)]
    ridge=[(-r,0,hi),(r,0,hi)]
    # The underside carries the ceiling. Each pitch below is copied from
    # the very same vertices so a walker can follow the roof to the ridge.
    if proxy is not None:
        body=proxy.sub(0,0,h)
        body.box('Collision',0,0,-.03,width,depth,.17)
    q.box('Wood',0,0,-.03,width-.04,depth-.03,.167,.009,c=.69,grain=1)
    for k in range(4):
        a,b=eaves[k],eaves[(k+1)%4]
        z=0 if k in (0,3) else 1
        points=[a,b,ridge[1]] if k==1 else [a,b,ridge[0]] if k==3 else [a,b,ridge[1 if k==0 else 0],ridge[0 if k==0 else 1]]
        basis=unit(minus(b,a));rise=unit(cross(unit(cross(minus(b,a),minus(points[2],b))),basis))
        uv=[(dot(minus(v,a),basis)/2.78,-dot(minus(v,a),rise)/2.78) for v in points]
        q.face(tiles,points,.97,uv)
        if proxy is not None:
            body.face('Collision',points)
        q.rod('RoofClay',a,ridge[0 if k in (0,3) else 1],.115,c=.84,n=11)
        q.beam('Cedar',plus(a,(0,0,-.105)),plus(b,(0,0,-.105)),.093,.174,c=.83)
        if detail and (k==2 or detail>=2):
            count=max(1,round(dist(a,b)/.195))
            inward=times(rise,.242)
            for j in range(count):
                t=blend(a,b,(j+.5)/count);v=p.rng.uniform(.71,.96)
                e=plus(t,times(rise,-p.rng.uniform(.04,.113)))
                tile(q,e,plus(t,inward),.075,v)
            for j in range(round(dist(a,b)/.51)):
                t=blend(a,b,(j+.5)/round(dist(a,b)/.51))
                u=plus(t,(0,0,-.257))
                q.beam('Wood',u,plus(u,(-basis[1]*(over+.12),basis[0]*(over+.12),0.)),.102,.163,c=.83)
        q.rod('RoofClay',a,b,.073,c=.76,n=8)
    q.rod('RoofClay',*ridge,.142,n=12)
def lime_wear(p,w,h,offset=0.,top=True,gap=0.):
    # Variation in lower plaster. Sun bleaches one patch differently from the next.
    r=p.rng
    n=round(w/.326)
    def data(v):
        u=v/w
        return min(h,.14+abs(.39*sin(19.441*u+offset)+.298*sin(6.132*u+.431)+.179*cos(9.471*u))+.025*r.random())
    t=[(-w*.5+w*j/n,0.0027,data(w*j/n)) for j in range(n+1)]
    for i in range(n):
        a,b=t[i],t[i+1]
        if gap and a[0]<gap*.5 and b[0]>-gap*.5:continue
        p.face('Battered',[(a[0],a[1],.021),a,b,(b[0],b[1],.021)],c=[shade(.49),shade(.98),shade(.94),shade(.55)])
    if top:
        for i in range(round(w/2.24)):
            x=(r.random()-.5)*w*.77
            t=r.uniform(.24,.74)
            p.face('Battered',[(x-.047,.004,h),(x+.21,.004,h),(x+.012,.004,h-.51*t),(x-.018,.004,h-t)],c=.74)
def structure(p,wall,proxy,w,d,stories,plaster,variant,can_open=True):
    # Front at local Y=0. Main interior is the ground floor, from Y=-d+.4 to -.15.
    # An open lintelled stall and a smaller door are adjacent to one another.
    r=p.rng
    iw=w*.5;ix=iw-1.38;counterx=-1.07;sw=w-4.10
    left=counterx-sw*.5;right=counterx+sw*.5
    opens=[(left,right,3.04),(ix-.63,ix+.63,2.37)] if can_open else [(ix-.63,ix+.63,2.37)]
    base=r.choice(['Rubble','OldBrick','Blocks','Battered','Rubble'])
    grade=3.82
    # Floor deliberately visible between the paving and the sill.
    wall.box('Flags',0,-d*.5,-.12,w,d,.185,c=.84)
    proxy.box('Collision',0,-d*.5,-.215,w,d,.274)
    wall.box('Wood',0,-d*.5,3.57,w,d,.20,c=.69,grain=2)
    for k in [-1,1]:
        wall.box(base,(iw-.185)*k,-d*.5,-.69,.37,d-.04,4.41,.011,c=.91,chip=.74)
        proxy.box('Collision',(iw-.185)*k,-d*.5,-.71,.36,d,4.52)
        wall.box('Ochre',(iw-.358)*k,-d*.5,.55,.039,d-.43,3.11,c=.61)
    back_wall(wall,w,d,base,variant)
    proxy.box('Collision',0,-d+.215,-.6,w,.43,4.48)
    wall.box('Rubble',0,-d+.472,.078,w-.61,.075,.61,.009,c=.65)
    x=-iw
    for a,b,h in opens+[(iw,iw,0)]:
        if a-x>.001:
            wall.box(base,(x+a)*.5,-.247,-.711,a-x,.491,4.434,.012,c=r.uniform(.77,.96),chip=.78)
            wall.box('Mortar',(x+a)*.5,-.028,-.045,a-x+.015,.151,.367,.014,c=.81,chip=.75)
            proxy.box('Collision',(x+a)*.5,-.251,-.5,a-x,.49,4.52)
            lime_wear(wall.sub((x+a)*.5,.012,0),a-x,.93,r.uniform(0,5.),False)
        if b>a:
            wall.box(plaster,(a+b)*.5,-.237,h,b-a+.027,.49,3.741-h,.011,c=.89)
            proxy.box('Collision',(a+b)*.5,-.256,h,b-a,.457,3.75-h)
            if h==2.37:proxy.box('Collision',(a+b)*.5,-.056,-.01,b-a,.123,h)
        x=b
    if not can_open:
        wall.box(plaster,0,-.11,.45,w-.271,.226,3.127,.015,c=.81)
    from avenue import front_body,shop_roof,roof_level
    from dwellings import aperture
    if can_open:
        front_body(p,proxy,base,left,right,variant)
        wall.box('PaleFlags',counterx,-.102,-.059,sw-.114,.847,.174,.021,c=.95,chip=.81)
        proxy.box('Collision',counterx,-.09,-.038,sw-.117,.797,.147)
    door(p,ix,.017,.02,1.19,2.27,False,('Cedar','OldDoor','Shutter','Wood')[variant%4])
    p.box('Cedar',0,-.179,3.461,w+.033,.484,.249,.016,c=.73,grain=1,offset=True)
    for j in range(round(d/.85)):
        pos=-(j+.5)*d/round(d/.85)
        p.box('Cedar',0,pos,3.365,w-.286,.184,.251,.013,c=.7,grain=1,offset=True)
        if j%2==1:
            for side in [-1,1]:
                p.beam('Wood',(side*(iw-.331),pos,2.77),(side*(iw-.989),pos,3.425),.123,.177,c=.69)
    # Small lights into the portico. The second chamber, where it
    # survives, overlooks the street above the roof of the colonnade.
    width=w-.081
    for level in range(stories):
        h=roof_level(variant,level)
        height=roof_level(variant,level+1)-h
        color=(plaster if variant%4!=1 else 'PaleBrick') if level==0 else r.choice([plaster,'Ash','Wheat','OldBrick'])
        front=[.081,.167,.213,.091,.291,.108][variant%6]+level*.081
        q=p.sub(0,front,h)
        n=4 if w>10.7 and variant%4==3 else 3 if w>8.35 and variant%4!=1 else 2
        arched=variant%4==1 and level==0
        apertures=side_room(wall,w,d,front,h,height,color,variant,level,n,arched)
        q.box('Bedrock' if variant in (1,3,4,6,11) else 'Wood',0,-.12,-.061,w,.373,.188,.011,c=.711,grain=1)
        if level==0 and variant in (2,5,8,9,12):
            for j in range(round(w/.635)):
                a=w*((j+.5)/round(w/.635)-.5)
                q.box('Cedar',a,-front*.5-.074,-.141,.119,front+.419,.169,.011,c=.775,chip=.7,grain=2)
        if variant in (3,6,10,11):
            for s in (-1,1):
                for j in range(7):
                    q.box('Limestone' if j==0 else 'Bedrock',s*(w*.5-.268),-.098,.147+j*.356,.441 if j%2 else .371,.291,.345,.014,c=r.uniform(.719,.872),chip=.916)
        for i,(x,z,b,u) in enumerate(apertures):
            key=([4,11,5,8,2,5,0,1,7,10,5,6] if not level else [5,8,6,4,10,11,6,9,11,10,8,11])[variant-1]
            if i==1 and variant in (3,6,11):key=10
            aperture(q.sub(x,0,z),b,u,key)
        if variant in (2,5,8,9,12) and level==0:
            # Raised rail for collecting orders from below. No stool over
            # the pavement, and no sign projecting into the arcade.
            xx=w*.213
            q.box('Wood',xx,.158,.329,1.121,.316,.089,.011,c=.676,grain=1)
            for s in [-1,1]:q.beam('Wood',(xx+.399*s,.001,.016),(xx+.399*s,.262,.358),.078,.079,c=.687)
    top=roof_level(variant,stories)
    p.box('Wood',0,(front-d)*.5,top-.199,width,d+front,.283,c=.744,grain=1)
    shop_roof(p,width,d,front,top,color,variant)
    return counterx,sw,ix
def storefront(parent,x,y,a,w,d,variant,kind,has_awning=True,populated=True):
    name='House_'+str(variant).zfill(2)
    sub=parent.sub(x,y,0,a)
    vis=Frame(Piece(name))
    fac=Frame(Piece(name+'_Trim',df=False))
    coll=Frame(Piece(name+'_Body','Proxy'))
    # Work in local coordinates for the unique model. Props use their
    # additional instancing transform below so a whole shop stays movable.
    start=len(chunks)
    px,sw,ix=structure(fac,vis,coll,w,d,1+int(variant%5 in (0,3)),SHOP_WASH[variant],variant)
    floor=fac.sub(0,0,.069)
    if populated:
        table=-2.057 if variant in (1,2,3,5,9,10,12) else -1.693
        if variant not in (3,6,7,9,10,11):
            counter(floor,table,-.824,kind)
            coll.box('Collision',table,-.813,.06,1.857,.656,.82)
        # Stock, benches and cabinets are placed separately by workshops.
        # Keep the approach past the merchant's table open.
        stairside=w*.5-.798
        if kind in ('tavern','grocer','ceramics','druggist'):
            floor.instance('Cooperage' if kind!='ceramics' else 'Storage',stairside,-1.59,0,29,1.03,limit=59)
            floor.instance('Tub' if kind!='druggist' else 'ReedGreen',stairside-.52,-1.31,0,-7,.81,limit=49)
            floor.instance('Jar',stairside-.98,-1.23,0,-37,1.04,limit=45)
            coll.box('Collision',stairside-.43,-1.48,.05,1.376,.711,.87)
        if kind in ('cloth','skeins'):
            for j in range(3):
                drape(floor.sub(w*.5-.484,-d*.5,0,90),1.13*(j-1),0,2.981,1.04,2.31,CLOTHS[2*j+2],j%2)
        if variant in (3,4,7):
            commodity(fac,'potter' if kind=='ceramics' else kind,-2.207 if variant!=4 else -1.976,.657)
            coll.box('Collision',-2.125,.644,.026,2.117,.557,.561)
        from avenue import lantern
        lantern(floor,sub,variant,w,d)
    if has_awning and variant in (2,8):
        canopy(fac,px-.31,.19,3.217,sw-.183,1.252,'Ivy' if variant==2 else 'Lapis','Flax',.318,False)
    for row in chunks[start:]:
        row[1:4]=sub.pt(*row[1:4])
        row[4]+=sub.a
    for q in [fac,vis,coll]:
        q.mesh.save(auto=False)
        sub.instance(q.mesh.name,limit=121 if q==fac else 0)
    return sub

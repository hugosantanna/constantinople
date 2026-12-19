"""An open guardroom off the first court. Interpretive fittings, no roster.
A visitor can cross the portico, inspect the shields and return to the gate.
"""
from verger import *
from functools import partial
import civic_fittings as civic
bench=partial(civic.seat,style='Guard')
from courtlight import hang,standard
from scholars import scribe,chest
from courtcloth import hanging
from palace import COURT

FRONT=31.987
MID=169.371
D=10.946
SPAN=29.024
WALL=.855
HEIGHT=7.861

def shield(a,tone):
    # A convex wooden round with a bound edge, central boss, handle and
    # four radiating leaves. Work in vertical sections with the face on +Y.
    for r,y,d,m in [(.467,0,.062,'Wood'),(.474,.019,.053,'UmberBronze'),
                    (.442,.036,.056,tone),(.392,.049,.064,'Giallo'),
                    (.382,.057,.064,tone),(.281,.072,.061,tone),(.165,.082,.071,'Bronze')]:
        a.rod(m,(0,y,0),(0,y+d,0),r,n=32)
    for j in range(24):
        t=j*tau/24
        x=.456*cos(t);z=.456*sin(t)
        a.round('DullGold',x,.076,z-.013,.014,n=6)
        if j%3:continue
        blade=[(.148,.0),(.219,.043),(.329,.034),(.383,.0),(.297,-.03),(.202,-.034)]
        a.profile('Giallo' if j%2 else 'Ivory',
                  [(u*cos(t)-v*sin(t),u*sin(t)+v*cos(t)) for u,v in blade],.131,.011)
    a.rod('Iron',(0,.139,0),(0,.187,0),.136,n=20,end=.716)
    a.rod('Bronze',(0,.177,0),(0,.228,0),.102,n=20,end=.291)
    for h in (-.17,.17):
        a.rod('LeatherRed',(0,-.106,h),(0,.021,h),.031,n=7)
    a.rod('Wood',(0,-.106,-.179),(0,-.106,.179),.031,n=7)

def stand(p,q,x,y,yaw,seed):
    a,b=inset(p,q,x,y,0,yaw)
    b.box('Collision',0,.072,-.114,3.983,.938,2.563)
    for j in (-1,0,1):
        v=j*1.789
        a.box('Cedar',v,0,0,.159,.179,2.221,.022,grain=0)
        a.box('Wood',v,.014,.014,.247,.871,.146,.018,grain=2)
        a.beam('Wood',(v,.326,.14),(v,.037,.649),.094,d=.127,c=.647)
        a.box('Bronze',v,0,1.836,.181,.204,.128,.012)
    for z in (.174,1.416):
        a.box('Cedar',0,.008,z,3.958,.207,.171,.023,c=.853,grain=1)
        for j in range(6):
            u=(j-2.5)*.587
            a.rod('Iron',(u,.01,z+.119),(u,.297,z+.119),.024,n=8)
    for j in range(6):
        u=(j-2.5)*.587
        h=2.416+.107*((j+seed)%4)
        f=a.sub(u,.188)
        f.drum('Wood',0,0,.128,.031,h-.128,n=9)
        f.lathe('Bronze',0,0,.126,[(0,.013),(.054,.039),(.194,.038)],n=9)
        for k,m in enumerate(('RedLime','Ivory','RedLime')):
            f.drum(m,0,0,h-.637+.159*k,.033,.159,n=9)
        f.drum('Iron',0,0,h-.164,.039,.217,n=10)
        blade=[(-.023,h),(-.084,h+.094),(-.053,h+.211),(0,h+.423),(.053,h+.211),(.084,h+.094),(.023,h)]
        f.profile('Iron',blade,0,.024)
        f.rod('Silver',(0,.014,h-.016),(0,.014,h+.372),.013,n=6,end=.176)
    for j in range(3):
        u=(j-1)*1.157
        a.instance('WatchRound'+str((seed+j)%3),u,.352,.649,-4+4*j,limit=39.)
        a.rod('Iron',(u,.062,.687),(u,.363,.687),.036,n=7)
        a.box('Wood',u,.267,.132,.243,.416,.069,.012)
    a.mesh.flush()

def light_bay(p,q,w,n,top,head=2.234):
    r=min(2.981,w-.943)
    p.box('PaleBrick',0,0,-.756,w,WALL,head+.792,c=.857)
    q.box('Collision',0,0,-.731,w+.01,WALL+.053,top+.761)
    for s in (-1,1):
        p.box('OldBrick',s*(w+r)/4,0,head,(w-r)/2,WALL,top-head,c=.835)
    real_window(p,r,WALL,head,2.218,.757,2,'PaleBrick','Limestone',top,None,'RedBrick',False,True)
    for s in (-1,1):
        a=p.sub(y=s*WALL/2,a=0 if s==1 else 180)
        a.box('MarbleCut',0,.045,head-.128,r+.412,.377,.149,.018,c=.904)
        a.box('Limestone',0,.093,.012,w-.018,.321,.651,.016,c=.821,chip=.825,offset=True)
        for z in (.633,head-.312,top-.563):
            a.box('RedBrick',0,.08,z,w+.009,.133,.196,.011,c=.83)
        for j in (-1,1):
            a.voussoirs('OldBrick',j*r/4,.063,head+2.218,.25*r,.239,.28,17,'Chalk',3,rise=.759)
        if s==-1:
            f=a.sub(y=.114)
            for x in (-(w-.667)/2,(w-.667)/2):
                f.box('Wood',x,0,.681,.171,.222,top-.705,.013,c=.772)
        elif n%2:
            civic.tablet(a,0,.129,6.484,.372,'Verde','Giallo',6)

def hall():
    p,q=point_pair('WatchRoom',FRONT,MID,COURT+.105,-90.)
    # Front openings, end lights and ashlar back. Both returns enclose
    # the exposed rear of the strip between this hall and the perimeter.
    centre=9.112
    span=(SPAN-centre)*.25
    archway(p,q,centre,4.126,HEIGHT,thick=WALL,portal='WatchDoor',rose=True,fittings=civic)
    for s in (-1,1):
        for j in range(2):
            x=s*(centre/2+span*(j+.5))
            light_bay(*inset(p,q,x,0),span,j,HEIGHT)
        a,b=inset(p,q,s*SPAN/2,-D/2,0,-90*s)
        for j in (-1,1):
            light_bay(*inset(a,b,j*D/4.,0),D/2+.02,j,HEIGHT,2.096)
        decorated_rim(a.sub(y=WALL/2),D+.708,HEIGHT-.424,.836)
    p.box('OldBrick',0,-D,-.872,SPAN+.71,.909,HEIGHT+.931,c=.677)
    q.box('Collision',0,-D,-.816,SPAN+.84,.989,HEIGHT+.876)
    p.box('Cream',0,-D+.369,.692,SPAN,.266,HEIGHT-.801,c=.713)
    p.box('Blocks',0,-D+.474,-.113,SPAN,.272,.883,.021,chip=.721,c=.639)
    for z in (.774,3.81,4.007,6.996):
        p.box('RedBrick',0,-D+.517,z,SPAN,.267,.163,.011,c=.832)
    for t in (-1,1):
        decorated_rim(p.sub(0.,WALL/2 if t==1 else -D-WALL/2,a=0 if t==1 else 180),
                      SPAN+.786,HEIGHT-.403,.81)
    # The raised floor ends just beyond the woodwork of the open door.
    p.slab('PaleFlags',0,-D/2,-.021,SPAN+.412,D+.83,.423,.006,c=.74)
    q.slab('Collision',0,-D/2,0.,SPAN+.431,D+.812,.421)
    for j in range(9):
        x=(j-4)*3.121
        for k in range(3):
            p.slab('MarbleCut' if j%3 else 'Limestone',x,-2.11-k*3.341,
                   .0,3.102,3.316,.178,.016,c=p.rng.uniform(.658,.871),chip=1.,offset=True)
    for s in (-1,1):
        p.slab('Verde',s*1.566,-5.506,.007,.174,10.303,.122,.012,c=.781)
    hipped_roof(p.sub(y=-D/2),SPAN+.872,D+.847,HEIGHT+.107,.377,.404,.421,'TileShade',1)
    p.box('Cedar',0,-D/2,HEIGHT-.106,SPAN+.791,D+.644,.274,.017,c=.706,grain=1)
    for i in range(9):
        f=p.sub((i-4)*3.403,-D/2)
        f.box('Wood',0,0,HEIGHT-.601,.233,D+.868,.589,.023,grain=2)
        for s in (-1,1):
            f.beam('Cedar',(0,s*5.015,5.963),(0,s*3.616,7.386),.198,.229)
            f.box('Wood',0,s*4.99,5.901,.268,.426,1.507,.032,c=.753)
        if i%2==0:
            hang(f,0,0,7.213,3.412,'Hood',3.576,1.346)
    for j,m in enumerate(('RedLime','RedSmalt','BlueSmalt')):
        a=Frame(Piece('WatchRound'+str(j)))
        shield(a,m)
        a.mesh.save(False)
    for s in (-1,1):
        stand(p,q,s*3.477,-9.849,0,3+s)
        stand(p,q,s*13.275,-5.422,90*s,4-s)
        bench(p,q,s*5.608,-7.423,.018)
        bench(p,q,s*10.136,-3.171,.018,180)
        bench(p,q,s*5.661,-1.671,.018,180)
        chest(p,q,s*11.619,-9.434,15*s)
        scribe(p,q,s*9.433,-8.925,12*s,1 if s==1 else 0,.018)
        f=p.sub(s*8.436,-10.032)
        f.rod('Iron',(-1.478,0,6.686),(1.478,0,6.686),.038,n=8)
        for j in (-1,1):
            f.rod('Iron',(j*1.412,0,6.686),(j*1.412,-.482,6.991),.034,n=7)
        hanging(f,0,0,6.631,2.848,4.388,0 if s==1 else 3,folds=7,seed=47+s)
        standard(p,q,s*1.251,-9.536,.013,0,3.311)
        lamp(p.pt(s*7.516,-3.221,4.11),'SkyFill',252,772,5467)
        f=p.sub(s*11.758,-1.529)
        f.instance('Jar')
        f.instance('Pitcher',-.437,.081,.016,92,.741,limit=32.)
        q.drum('Collision',11.758*s,-1.529,0,.481,.986,n=10)
    f=p.sub(y=-10.341)
    civic.tablet(f,0,.036,2.421,.736,'Verde','Giallo')
    lamp(p.pt(0,-3.919,4.691),'SkyFill',292,795,5170)
    paired(p,q)

"""Metric houses for the secondary lanes. Street fronts are planned from
the actual free interval, with pierced openings into upper rooms, arcaded
galleries and stores at street level. Plans and finishes are conjectural.
"""
from plots import *
from house import hardware
from openings import veil,tile
from neighbours import HOMES
from envelope import ringwork,repair,runoff
from finishes import clone
import quarters_palette

def leaf(q,s,w,h,angle,material,backs=True):
    # Hinge on the outside of the wall so a wide leaf can fold flat.
    b=q.sub(s*(w*.5-.02),.082,0,-s*angle)
    offset=-s*w*.238
    hardware(b,offset,0,.015,w*.472,h-.022,material,backs,True,True)
    if angle>94.:
        for k in (-1,1):b.box('Iron',offset,-.085,h*(.5+.29*k),.384*w,.026,.029,.004,c=.743)
def grille(q,w,h,kind=0):
    if kind in (0,2):
        # Diagonal lattice, trimmed where the rails meet.
        step=.174 if kind==2 else .153
        for s in (-1,1):
            for k in range(-ceil(w/step),ceil(h/step)+1):
                shift=k*step+.027
                a=max(0.,-shift);b=min(w,h-shift)
                if b-a<.036:continue
                q.beam('Cedar' if kind==2 else 'Wood',(s*(a-w*.5),s*.014,a+shift),
                      (s*(b-w*.5),s*.014,b+shift),.027,.036,c=.78)
    elif kind==1:
        n=max(3,round(w/.152))
        for j in range(1,n):
            x=w*(j/n-.5)
            q.rod('Iron',(x,-.016,-.043),(x,-.016,h+.035),.018,c=.694,n=7)
        for k in range(2):q.box('Iron',0,.007,h*(.314+.397*k),w+.044,.041,.031,.004,c=.834)
    else:
        for j in range(1,5):q.box('Char',w*(j/5-.5),.015,0,.057,.089,h,c=.732)
    for s in (-1,1):
        q.box('Wood',s*(w*.5-.009),0,-.014,.069,.103,h+.046,.008,c=.69,grain=3)
        q.box('Cedar',0,.013,(h if s>0 else 0)-.033,w+.127,.117,.069,.007,c=.741,grain=1)
def hood(p,w,h):
    for s in (-1,1):
        p.beam('Cedar',(.383*w*s,.019,h-.217),(.383*w*s,.485,h+.128),.076,.096,c=.751)
    p.beam('Wood',(-.5*w,.477,h+.117),(.5*w,.477,h+.117),.092,.12,c=.843)
    n=round(w/.231)
    for j in range(n):
        x=(j+.5-n*.5)*w/n
        p.beam('Wood',(x,-.045,h+.391),(x,.66,h+.108),w/n-.003,.062,c=.621+.179*p.rng.random())
        tile(p,(x,.671,h+.137),(x,-.05,h+.422),.084,.774,6)
def arch_edge(p,w,h,rise,band=.196,heavy=False):
    r=w*.5
    p.arch('Mortar',0,.034,h,r-.014,.196,band+.041,n=19,rise=rise-.017,c=.779)
    n=max(9,round(pi*(r+rise+band)*.5/.093))
    for j in range(n):
        a=(j+.5)*180./n
        p.arch('ArchBrick',0,.099+p.rng.uniform(-.009,.008),h,r,.113,band+p.rng.uniform(-.013,.017),
                c=p.rng.uniform(.659,1.),n=1,start=a-49./n,span=98./n,rise=rise)
    if heavy:p.arch('Bedrock',0,.011,h,r+band+.008,.245,.065,n=22,rise=rise+band+.008,c=.838)
def store_gate(p,w,h,key):
    m=['Wood','OldDoor','Cedar','Wood','Panel','Cedar'][key%6]
    mat='Bedrock' if key%2 else 'Limestone'
    p.box('Char',0,-.265,-.046,w+.137,.083,h+.118,c=.377)
    if key in (2,3,5):
        hardware(p,0,-.161,.053,w-.012,h-.071,m)
        p.box('Iron',.312*w,-.097,.851,.123,.031,.191,.009,c=.761)
        at=w*.283
    else:
        for s in (-1,1):
            b=p.sub(s*.254*w,-.161,.026,0 if s<0 else 180.)
            hardware(b,0,0,.031,.492*w,h-.059,m,True,True,True)
        p.box('Cedar',0,-.103,.079,.069,.057,h-.112,.007,c=.728,grain=3)
        at=.119
    # Rod and pull cast into the same instance, so they travel with it.
    p.rod('Iron',(at,-.189,1.167),(at,-.043,1.167),.026,c=.762,n=10)
    for j in range(15):
        def a(k):return (at+.086*cos(k*tau/15),-.047,1.091+.087*sin(k*tau/15))
        p.rod('Bronze' if key==3 else 'Iron',a(j),a(j+1),.013,n=6)
    for s in (-1,1):
        x=s*(w*.5+.033)
        p.box('Wood',x,-.149,.017,.121,.354,h+.077,.013,c=.691,grain=3,offset=True)
        if key%3!=1:
            p.box(mat,s*(w*.5+.132),.027,-.034,.233,.317,h+.082,.023,c=.844,chip=.893,offset=True)
            p.box('Limestone',s*(w*.5+.121),.046,h-.117,.291,.363,.186,.017,c=.83,chip=.766,offset=True)
        else:
            for j in range(5):
                p.box('Bedrock' if j%2 else 'OldBrick',s*(w*.5+.148),.01,h*j/5.,.31+p.rng.uniform(-.031,.077),.282,h/5.-.007,.011,c=p.rng.uniform(.674,.884),chip=.894,offset=True)
    p.box('Limestone' if key%2 else 'Cedar',0,-.036,h-.032,w+.795,.451,.243,.018,c=.814,chip=.811,offset=True,grain=1)
    if key in (0,1,3):
        r=(w+.269)*.5
        rise=min(.462,r*.655)
        p.profile('RedBrick' if key else 'Rubble',[(r*cos(j*pi/19),h+.197+rise*sin(j*pi/19)) for j in range(20)],.011,.129,.691)
        arch_edge(p,2*r,h+.219,rise,.223)
        if key==0:
            p.drum('Iron',0,.114,h+.248,.052,.126,n=9)
            for j in [-1,1]:
                p.box('Cream',j*.343,.067,h+.261,.16,.077,.099,.011,c=.754)
    elif key!=5:hood(p,w+.626,h+.095)
    p.box('Bedrock',0,-.068,-.174,w+.617,.746,.239,.024,c=.712,chip=1.14,offset=True)
    if key%3:
        for s in (-1,1):
            p.box('Blocks',s*w*.425,.316,-.123,.85*w,.411,.158,.019,c=.674,chip=.986,offset=True)
    if key in (1,4,5):
        q=p.sub(-.5*w-.43,.019,2.374)
        q.box('Wood',0,.147,.156,.091,.461,.111,.013,c=.591,grain=2)
        q.rod('Iron',(0,.327,.219),(0,.321,-.172),.014,c=.72,n=7)
        q.beam('Wood',(0,.314,.166),(0,.032,-.147),.057,.083,c=.748)
def aperture(p,w,h,key):
    stone='Bedrock' if key%2 else 'Limestone'
    stud=key in (2,3,6,7,9,11)
    p.box(stone if not stud else 'Pine',0,-.106,-.143,w+.412,.627,.159,.017,c=.813,offset=True,chip=.89,grain=1 if stud else 0)
    if key%3!=2:p.box('Limestone' if not stud else 'Wood',0,-.037,-.221,w+.214,.433,.083,.009,c=.757,offset=True)
    if key in (0,1,4,5,8,10):
        for s in [-1,1]:
            p.box(stone,s*(w*.5+.051),-.111,-.029,.121,.471,h+.058,.013,c=.855,chip=.871)
            p.box(stone,s*(w*.5+.054),-.084,h-.072,.194,.497,.123,.009,c=.833)
    if key in (4,5,8,10):
        # Pair of arched lights with a reused central shaft, or a single
        # wide arch. Depth in the spandrel, with no sheet of glass.
        lights=2 if key in (5,8,10) else 1
        seg=w/lights
        for j in range(lights):
            a=p.sub((j+.5-.5*lights)*seg)
            r=.5*seg-.039
            s=min(.462,.955*r)
            a.spandrel('PaleBrick',0,-.193,h-s,r,.443,h+.019,n=16,rise=s)
            arch_edge(a,r*2,h-s,s,.164,lights==1)
            for t in [-1,1]:
                a.box('MarbleCut',t*(seg*.5-.021),-.116,h-s-.081,.114,.371,.11,.011,c=.845)
            if key!=10:grille(a.sub(0,-.219),seg-.082,h-s+.014,0 if key==8 else 3 if key==4 else 1)
            if j:
                x=-seg*.5
                a.drum('Proconnesian',x,-.067,.017,.087,h-s-.067,14,top=.067,b=.012)
                a.box('Limestone',x,-.046,h-s-.157,.241,.39,.174,.013,c=.851)
                a.box('Bedrock',x,-.067,.008,.241,.426,.179,.015,c=.751)
    else:
        p.box(stone if not stud else 'Wood',0,-.106,h-.031,w+.483,.492,.168,.017,c=.743,offset=True,chip=.936,grain=1 if stud else 0)
        if key!=9:grille(p.sub(y=-.214),w-.032,h,1 if key<2 else 2 if key==7 else 3 if key in (2,11) else 0)
    if key in (3,6,7,9,11):
        for s in [-1,1]:
            m=['OldDoor','Shutter','Pine','Wood'][key%4]
            a=(2,157) if key==3 else (138,161) if key==6 else (0,1) if key==7 else (172,124) if key==9 else (39,159)
            leaf(p,s,w,h,a[s>0],m)
    if key in (1,4,6,7,8,9,10):
        veil(p,w,h,key,-.403,.904,key!=7,True)
    if key==9:hood(p,w+.476,h)
def screens():
    global GA,WA
    for i,(w,h) in enumerate(GA):
        a=Frame(Piece('Domus_Gate%02d'%i,df=False))
        store_gate(a,w,h,i)
        a.mesh.save(False)
    for i,(w,h) in enumerate(WA):
        a=Frame(Piece('Domus_Light%02d'%i,df=False))
        aperture(a,w,h,i)
        a.mesh.save(False)
GA=[(1.526,2.163),(1.358,2.064),(1.031,2.166),(1.154,2.017),(1.41,2.087),(1.113,1.986)]
WA=[(.576,.619),(.749,.803),(.835,.647),(.902,1.063),(1.017,1.428),(1.431,1.38),(.917,1.192),(.843,1.318),(1.58,1.47),(.977,1.297),(1.512,1.561),(.942,1.286)]

def commit_skin(p,w,h,depth,m,openings,floor,stage=False,house=None):
    """Place solids between the specified voids. Wall surfaces on the
    same course use the same UV origin through jambs and spandrels.
    """
    left=-.5*w
    tint=p.rng.uniform(.776,.973)
    bed=-.626 if not floor else -.019
    thick=.387 if not floor else .302
    for right,z,b,u,key,isgate in sorted(openings)+[(w*.5,0.,0.,0.,0,False)]:
        if right-left>.0001:p.box(m,.5*(right+left),-.5*thick,bed,right-left,thick,h-bed+.006,c=tint)
        if not b:break
        x=right+.5*b
        if z-bed>.0001:p.box(m,x,-.5*thick,bed,b,thick,z-bed,c=tint)
        if h-z-u>.0001:p.box(m,x,-.5*thick,z+u,b,thick,h-z-u+.004,c=tint)
        if isgate and house:
            from courtyard import entrance
            entrance(p.sub(x,0,z),b,u,house)
        elif isgate:p.instance('Domus_Gate%02d'%key,x,0,z,limit=142 if not stage else 181)
        else:p.instance('Domus_Light%02d'%key,x,0,z,limit=132. if not stage else 174.)
        left=right+b
def apertures(row,face,w,floor,rng,m,grand):
    gate=row['door']
    fits=[]
    fields=[(-.5*w+.444,.5*w-.444)]
    if gate and gate['face']==face and floor==0:
        x=gate['x']
        key=rng.choice([0,1,3,4,0,1] if grand else [1,2,2,3,4,5,5])
        width,height=GA[key]
        if row.get('household') or row.get('emptyRoom'):
            from courtyard import DOOR
            width,height=DOOR
        fits.append((x-width*.5,0,width,height,key,True))
        fields=[(fields[0][0],x-width*.5-.823),(x+width*.5+.823,fields[0][1])]
    if row['exposure'][face]<.36 or face>1 and (1 if face==2 else -1) in row['party']:return fits
    if floor:
        paired=(grand and floor==1 or row['home'] in (5,1,10,12)) and face==0
        key=rng.choice([5,8,10,10] if paired else [3,4,6,9,11,4,7])
        n=max(1,round((w-.547)/rng.uniform(2.39,3.32)))
        if face>0:n=max(1,n-1)
        if row['stage'] and face>0:n=1
        step=(w-.413)/n
        z=rng.uniform(.618,.941)
        rhythm=rng.uniform(-.181,.181)
        for j in range(n):
            if face and rng.random()<.263:continue
            x=(j+.5-.5*n)*step+rhythm
            if key in (3,6,7,9,11):key=rng.choice([3,6,7,9,11])
            if WA[key][0]+.654>step:key=rng.choice([4,7])
            b,h=WA[key]
            if abs(x)+b*.5+.282>w*.5:continue
            fits.append((x-b*.5,z,b,h,key,False))
    else:
        for low,high in fields:
            if high-low<1.174:continue
            if face and rng.random()<.418:continue
            if not gate or face!=gate['face']:
                if rng.random()<.343:continue
            n=max(1,round((high-low)/rng.uniform(2.31,3.279)))
            if row['stage']:n=1
            key=rng.choice([0,1,1,2,4] if high-low>1.763 else [0,1])
            b,h=WA[key]
            sill=rng.uniform(1.226,1.649) if key!=4 else rng.uniform(.783,1.092)
            for j in range(n):
                x=low+(j+.5)*(high-low)/n+rng.uniform(-.112,.112)
                if abs(x)+b*.5+.342>w*.5:continue
                fits.append((x-b*.5,sill,b,h,key,False))
    return sorted(fits)
def vestiges(f,w,openings,top,base,grade,seed):
    # Discontinuous rubblestone foot, oak lacing and fired-tile repairs
    # follow the solid piers only. Never paint a patch across a window.
    from rooflines import crack
    rng=random.Random(seed)
    door=next((a for a in openings if a[-1]),None)
    spans=[(-w*.5,w*.5)]
    if door:spans=[(-w*.5,door[0]-.214),(door[0]+door[2]+.214,w*.5)]
    for low,high in spans:
        dx=high-low
        if dx<.119:continue
        u=(high+low)*.5
        f.box('Blocks' if base!='Blocks' else 'Rubble',u,-.054,-.48,dx,.183,.769,.018,c=.632,offset=True)
        n=max(1,round(dx/.847))
        for j in range(n):
            x=low+(j+.5)*dx/n
            m=rng.choice(['Bedrock','Bedrock','Mortar','Blocks','Bedrock'])
            f.box(m,x,-.033,.156,dx/n-.014,.214,rng.uniform(.166,.221),.013,c=rng.uniform(.535,.843),chip=.834,offset=True)
        if dx>.748 and grade and rng.random()<.41:
            extent=min(dx-.27,rng.uniform(.337,.776))
            x=low+extent*.5+rng.random()*(dx-extent)
            repair(f,x,.002,.241,extent,rng.uniform(.197,.731),'LimePatch' if base in ('OldBrick','RedBrick','PaleBrick') else 'FiredPatch',.008)
    feet=-.5*w
    for x,z,b,h,k,door in sorted(openings)+[(.5*w,0,0,0,0,False)]:
        gap=x-feet
        if gap>.972:
            u=feet+.5*gap
            if grade and gap>1.58 and rng.random()<.471:
                # A re-used lintel or a blocked opening remains in some piers.
                if gap>2.19 and rng.random()<.423:
                    lo=rng.uniform(.474,.821)
                    span=min(rng.uniform(.873,1.311),gap-.639)
                    f.box('OldBrick' if base!='OldBrick' else 'Battered',u,-.031,lo,span,.103,1.419,c=.655)
                    f.box('Bedrock',u,.011,lo-.127,span+.314,.179,.143,.017,c=.696,chip=.897,offset=True)
                    arch_edge(f.sub(u,.012,lo+1.411),span,0.,span*.362,.181)
                    f.profile('Rubble',[(u+.5*span*cos(pi*j/14),lo+1.411+.362*span*sin(pi*j/14)) for j in range(15)],.006,.063,.693)
                else:
                    span=min(1.669,(gap-.345)*rng.uniform(.399,.717))
                    pos=u+rng.uniform(-.291,.291)*(gap-span)
                    repair(f,pos,.001,rng.uniform(.31,.97),span,rng.uniform(.184,.831),rng.choice(['LimePatch','Mortar'] if base in ('OldBrick','PaleBrick','RedBrick') else ['FiredPatch','Mortar','FiredPatch']),.008)
            if grade and rng.random()<.189:
                f.box('Wood',u,.006,top-.681,.131,.261,.147,.012,c=.614,grain=2,offset=True)
                runoff(f,u,.001,top-.741,rng.uniform(.181,.426),.006)
        feet=x+b
        if b and not door and grade:
            if rng.random()<.46:crack(f,x+.013,z-.158,min(.76,z*.643),-1)
            if z>.59 and rng.random()<.419:
                runoff(f,x+b-.047 if rng.random()>.34 else x+.033,.001,z-.134,min(z-.283,rng.uniform(.27,.789)),.007)
    for s in [-1,1]:
        if not grade or rng.random()>.412:continue
        # Through stones at only some corners. Stop at a common wall.
        for k in range(rng.randrange(3,8)):
            a=min(.483,rng.uniform(.32,.607))
            f.box('Limestone' if k%3==0 else 'Bedrock',s*(w-a)*.5,-.081,.387+k*.342,a,.253,.327,.015,c=rng.uniform(.65,.864),chip=.921,offset=True)
def loggia(p,w,h,rng,grand):
    # Recessed gallery. Piers are integrated into the wall and a stone
    # screen or crossed timber railing protects the open edge.
    n=min(4,max(2,round((w-.766)/2.847)))
    space=(w-.685)/n
    r=(space-.446)*.5
    rise=min(.811,r*.816)
    spring=h-rise-.249
    p.box('OldBrick',0,-.199,.0,w,.406,.396,.021,c=.862)
    p.box('Bedrock',0,-.166,.371,w,.484,.102,.015,c=.826,offset=True)
    for j in range(n):
        q=p.sub(space*(j+.5-.5*n))
        q.spandrel('PaleBrick',0,-.211,spring-.016,r,.422,h+.026,n=16,rise=rise)
        arch_edge(q,2*r,spring,rise,.196)
        for s in (-1,1):
            q.box('PaleBrick',s*(r+.112),-.209,spring,.228,.419,h+.019-spring)
        if j%2==0 and rng.random()<.713:
            veil(q.sub(0,0,.343),r*2,spring-.302,rng.randrange(109),-.627,.834,True,True)
        if grand:
            q.box('Proconnesian',0,-.127,.425,2*r,.113,.496,.012,c=.742,offset=True)
            q.box('MarbleCut',0,-.137,.893,2*r+.141,.227,.106,.013,c=.8)
            for sign in [-1,1]:
                q.beam('Bedrock',(r*sign*.753,-.064,.458),(0.,-.068,.843),.056,.069,c=.821)
                q.beam('Bedrock',(r*sign*.753,-.064,.842),(0.,-.068,.458),.057,.069,c=.797)
        else:
            q.box('Wood',0,-.107,.924,2*r+.136,.104,.118,.009,c=.713,grain=1)
            for i in range(2):
                start=-r+r*i;end=start+r
                q.box('Cedar',end,-.123,.398,.104,.127,.563,.009,c=.718,grain=3)
                q.beam('Cedar',(start,-.113,.449),(end,-.113,.937),.071,.081,c=.741)
                q.beam('Wood',(end,-.125,.449),(start,-.125,.937),.063,.073,c=.86)
    for j in range(n+1):
        f=p.sub(space*(j-.5*n))
        if 0<j<n and grand:
            f.drum('Proconnesian',0,-.171,.38,.164,spring-.531,14,top=.14)
            f.drum('Chalk',0,-.171,spring-.318,.168,.231,12,top=.226)
            f.box('Bedrock',0,-.181,.394,.416,.472,.216,.019,c=.811)
        else:
            f.box('OldBrick',0,-.217,.172,.471,.48,spring-.164,.021,c=.866)
        f.box('Bedrock',0,-.184,spring-.151,.553,.553,.159,.02,c=.831,chip=.774)
    for s in [-1,1]:p.box('PaleBrick',s*(w*.5-.169),-.218,.0,.373,.433,h+.019)

def roof_tiles():
    if 'Domus_Ridge1' in mesh_records:return
    import fabric
    fabric.tiled_roof()
    finish('PanCovers',[.945,.934,.919],1.,1.,(4.2,4.2),
           colorMap='PanCovers_C',normalMap='PanCovers_N',armMap='PanCovers_M')
    clone('BurntTiles','PanCovers',[.656,.79,.911])
    clone('StrawTiles','PanCovers',[1.098,1.226,1.216])
    quarters_palette.register()
    for i,pitch in enumerate((.269,.345,.416,.48)):
        p=Frame(Piece('Domus_Tile'+str(i),df=False))
        tile(p,(0,0,.026),(0,-.422,.016+.422*pitch),.088,.756+.037*i)
        p.mesh.save(False)
    for k in range(2):
        p=Frame(Piece('Domus_Ridge'+str(k),df=False))
        tile(p,(0,0,.011),(0,-.489,.012),.139,.726+.129*k,9)
        p.mesh.save(False)
def roof_edge(row,f,a,b,pitch,close):
    # a--b follows roof boundary in CCW order, rise to the left.
    d=dist(a,b)
    if d<.15:return
    dx=unit(minus(b,a))
    inward=(-dx[1],dx[0],0.)
    q=f.sub(*blend(a,b,.5),degrees(atan2(dx[1],dx[0]))+180.)
    q.box('Cedar',0,-.062,-.211,d-.013,.114,.174,.013,c=.723,grain=1,offset=True)
    q.box('Panel',0,-.089,-.087,d-.014,.169,.081,.005,c=.812,grain=1,offset=True)
    if not close:return
    n=round(d/.35)
    for j in range(1,n):
        x=d*(j/n-.5)
        grade=min(range(4),key=lambda k:abs(pitch-[.269,.345,.416,.48][k]))
        q.instance('Domus_Tile'+str(grade),x,-.006,-.022,limit=57.)
    n=round(d/.552)
    for j in range(n):
        x=((j+.5)/n-.5)*d
        q.box('Wood',x,-.289,-.219,.113,.568,.169,.009,c=.744,grain=2,offset=True)
        if j%3==0:q.box('Iron',x,-.012,-.161,.029,.024,.027,c=.616)
def skin(row,f,points,pitch,m,tone,near=False):
    a,b=points[:2]
    tangent=unit(minus(b,a))
    along=unit(cross(unit(cross(minus(b,a),minus(points[2],b))),tangent))
    length=dist(a,b)
    step=length/max(1,round(length/.35))
    uv=[(dot(minus(t,a),tangent)/(12*step),-.005-dot(minus(t,a),along)/4.20) for t in points]
    f.face(m,points,tone,uv)
    f.face('Panel',[plus(t,(0,0,-.065)) for t in points[::-1]],.552)
    roof_edge(row,f,a,b,pitch,near)
def ridge_line(f,a,b,stage):
    f.rod('RoofClay',plus(a,(0,0,-.026)),plus(b,(0,0,-.026)),.083,n=8,c=.66)
    if stage:return
    length=dist(a,b)
    n=max(1,round(length/.448))
    # Ridge tiles and air gap at raised vents. Keep inside terminal gables.
    for j in range(n):
        p=blend(a,b,(j+.027)/n)
        v=minus(b,a)
        if hypot(v[0],v[1])<.02:continue
        rotation=90.+degrees(atan2(v[1],v[0]))
        if j==n-1:p=blend(a,b,max(0,1.-.49/length))
        f.instance('Domus_Ridge'+str((j//3)%2),*p,rotation,limit=96.)
def roof(row,f,mwall,rng):
    w,d=row['width'],row['depth']
    l,r,b,v=row['eaves']
    near=not row['stage']
    m=rng.choice(['PanCovers','PanCovers','BurntTiles','StrawTiles'])
    tint=rng.uniform(.699,.975)
    if row.get('household'):
        from courtyard import ROOFS
        m,tint=ROOFS[row['household']['roof']]
    else:
        m=quarters_palette.cover(row,f.mesh.name,m)
    if 'seed' in row:row['cover']=m
    kind=row['kind']
    W=w+l+r;D=d+b+v
    center=f.sub((r-l)*.5,(-d+v-b)*.5,.13)
    pitch=rng.uniform(.291,.436)
    if kind=='hip':
        # Four overhangs are independent on a corner plot.
        x=.5*W;y=.5*D
        h=min(x,y)*pitch
        g=max(.153,x-min(.83*x,.91*y))
        e=[(-x,-y,0.),(x,-y,0.),(x,y,0.),(-x,y,0.)]
        u=(-g,0,h);t=(g,0,h)
        center.box('Wood',0,0,-.146,W-.074,D-.062,.113,c=.597)
        for j in range(4):
            points=[e[j],e[(j+1)%4]]+[[t,u],[t],[u,t],[u]][j]
            skin(row,center,points,pitch,m,tint,near and (j==2 or (j==1 and 1 not in row['party']) or (j==3 and -1 not in row['party'])))
            center.rod('RoofClay',e[j],u if j in (0,3) else t,.101,c=.747,n=8)
        ridge_line(center,u,t,not near)
        row['rise']=h
        return
    if kind=='cross':
        center=center.sub(a=90)
        W,D=D,W
        w,d=d,w
        l,r,b,v=b,v,r,l
    x=.5*W;y=.5*D
    peak=0. if kind!='offset' else D*rng.uniform(-.127,.141)
    if kind=='shed':
        peak=-y
        pitch=rng.uniform(.197,.267)
    h=pitch*(y-peak)
    row['rise']=h
    # Keep the crest level and vary the rear pitch on a rebuilt roof.
    rear=h/max(.01,y+peak)
    a=(-x,peak,h);u=(x,peak,h)
    skin(row,center,[(x,y,0),(-x,y,0),a,u],pitch,m,tint,near)
    if kind!='shed':
        skin(row,center,[(-x,-y,0),(x,-y,0),u,a],rear,m,tint,near and kind=='cross')
        ridge_line(center,(-x+.062,peak,h),(x-.062,peak,h),not near)
    else:
        center.box(mwall,0,-y+.167,-.178,W-.018,.327,h+.159,.013,c=.846)
        center.box('Bedrock',0,-y+.199,h-.031,W-.016,.398,.123,.014,c=.785)
    for s in [-1,1]:
        # The solid gable belongs to the house, the eave projects beyond.
        gx=x-(r if s>0 else l)
        def height(t):return max(.0,h-((t-peak)*pitch if t>=peak else (peak-t)*rear))
        y0=-y+b;y1=y-v
        q=center.sub(s*(gx-.167),0,0,-90*s)
        path=[(-s*y0,-.211),(-s*y1,-.211),(-s*y1,height(y1)-.068)]
        if y0<peak<y1:path.append((-s*peak,h-.068))
        path.append((-s*y0,height(y0)-.068))
        q.profile(mwall,path,0,.329,.841)
        for j,t in enumerate([y] if kind=='shed' else [y,-y]):
            loc=min((r if s>0 else l)*.524,.044)
            A=(s*(x-.052),peak,h-.074);B=(s*(x-.052),t,-.077)
            center.beam('Wood',A,B,.097,.146,c=.674)
            if near and not loc: center.beam('Bedrock',(A[0],A[1],A[2]+.084),(B[0],B[1],B[2]+.087),.104,.092,c=.688)
        # Gable vents. Use dark recesses within stone reveals.
        if h>.949 and near and (kind=='cross' or s not in row['party']):
            for j in [-1,0,1]:
                q.box('Char',-.429*j,.15,h*.356,.157,.064,.217,c=.412)
                q.box('Bedrock',-.429*j,.172,h*.356+.206,.269,.079,.086,.009,c=.744)

def fit_room(row,p,w,d,h,floor,rng,gallery):
    # Recessed cupboard or timber partition, shaded bedding and storage.
    # Keep the ground level partially lit behind the ironwork. These are
    # visible chambers, the doors are shut and they are not playable.
    if w<2.6 or d<2.8:return
    behind=rng.uniform(.377,.605)*d
    glow=2 if row['light'] and floor==1 else 1 if rng.random()<.217 else 0
    if row['stage'] or row['occupation'].startswith('vacant'):glow=0
    p.box('Char',0,-behind,.028,w-.431,.159,h-.035,c=.717)
    if row['stage']:return
    p.box('Panel' if floor else 'Rubble',0,-behind+.073,.011,w-.453,.089,h-.029,c=.441,offset=True)
    # Slight return at the central partition and visible beams overhead.
    x=rng.uniform(-.171,.071)*w
    if floor or rng.random()<.564:
        p.box('Cedar',x,-behind*.679,.007,.167,.643*behind,h-.067,.017,c=.664,grain=3)
        p.box('OldDoor',x,-behind*.819,.007,.116,.357*behind,h-.067,c=.697,grain=2)
    if not floor:
        for j in range(min(5,round(w*.47))):
            a=(j+.5-round(w*.47)*.5)*1.379
            p.instance(rng.choice(['Storage','Cooperage','Hydria']),a,-1.172-rng.random()*.446,.028,rng.randrange(150),rng.uniform(.96,1.274),limit=32)
    else:
        for j in [-1,1]:
            u=j*w*.263
            p.box('Wood',u,-behind*.491,h-.237,.154,behind,.213,.012,c=.688,grain=2)
            if rng.random()<.718:
                p.box('Wood',u,-behind+.337,.025,w*.28,.663,.392,.027,c=.785,grain=1)
                p.box('Pine',u,-behind+.347,.408,w*.291,.714,.138,.019,c=.811,grain=1)
                p.instance(rng.choice(['Jug','Basin','Bowl','Pitcher']),u+.186,-behind+.354,.542,33*j,1.087,limit=41.)
        if glow==2:
            p.box('Panel',0,-behind+.121,.116,w-.96,.021,h-.385,c=.483)
            p.rod('Iron',(.449,-1.442,h-.091),(.449,-1.442,1.951),.011,n=6)
            p.instance('LampDish',.449,-1.442,1.551,17.,.942,limit=62.)
            p.instance('EveningWick',.449,-1.442,1.551,17.,.942,limit=47.,style='HouseGlow')
            lamp(p.pt(.449,-1.442,1.786),'HouseLamp',37.,339,2150)
    if gallery:
        p.box('Wheat',0,-2.167,.0,w*.427,.441,h+.026,.014,c=.721)
        if rng.random()<.75:
            s=rng.choice([-1,1]);a=.327*w*s
            p.instance('Storage',a,-.834,.051,33*s,1.193,limit=61.)
            for j in [-1,1]:
                p.instance('Jar',a+.472*j,-.785+j*.147,.06,88*j,.873,limit=63.)
def building(row,p,q):
    from rooflines import rubbed
    rng=random.Random(row['seed']+1121)
    w=row['width'];d=row['depth'];ID=row['home']
    near=not row['stage']
    grand=(ID in (1,6,10,12) or w>10.18) and w>6.936
    if row['section']=='MerchantStands':grand=True
    n=HOMES[ID][2]
    if w<5.451:n=min(n,1)
    if n and n<2 and w>9.676 and rng.random()<.267:n+=1
    port=row['section'] in ('MerchantStands','StreetEnd')
    if port:n=max(n,2)
    if row['section']=='EastOrchards':n=min(n,1)
    h0=rng.uniform(3.261,3.766)
    H=[h0]+[rng.uniform(2.852,3.366) for i in range(n)]
    if port:
        H[0]=3.753
        H[1]=3.206
    house=row.get('household')
    if house:
        from courtyard import FRONTS,hall
        grand=house['means']=='wealthy'
        n=house['floors']-1
        H=H[:n+1]
        while len(H)<=n:H.append(rng.uniform(2.931,3.217))
    room=house or row.get('emptyRoom')
    row['heights']=H
    total=sum(H)
    base=rng.choices(['OldBrick','PaleBrick','Battered','Rubble','Blocks','RedBrick'],[4,2,3,2,1,1])[0]
    upper=rng.choice(['PaleBrick','Ivory','Flaking','Lime','Ash','OldBrick','Milk','Flaking','HoneyLime','PaleBrick','Lime'])
    if grand and rng.random()<.684:upper=rng.choice(['OldBrick','PaleBrick','RedLime','Ivory'])
    if n and rng.random()<.129:base=upper
    if house:base,upper,_=FRONTS[house['front']]
    base,upper=quarters_palette.finish_plot(row,base,upper)
    row['materials']=[base,upper]
    gallery=near and n>0 and w>6.13 and d>5.4 and rng.random()<(.401 if ID in (2,5,6,11,12) else .164)
    if port:gallery=False
    row['gallery']=bool(gallery)
    row['openings']=[]
    if room:
        from courtyard import wall_proxy
        wall_proxy(row,q,w,d,h0)
    elif q:
        q.box('Collision',0,-.5*d,-.766,w,d+.017,total+.811)
    y=0
    for k,h in enumerate(H):
        m=base if k==0 else upper if k==1 or rng.random()<.735 else rng.choice(['Lime','Ash','PaleBrick'])
        bank=p.sub(0,0,y)
        if k:bank.box('Panel',0,-d*.5,-.121,w-.052,d-.052,.155,c=.788,grain=1)
        else:bank.box('Gravel',0,-d*.5,-.234,w-.054,d-.054,.26,c=.649)
        for j,(face,width) in enumerate(facades(row)):
            f=Frame(p.mesh,face.x,face.y,face.z+y,face.a)
            blind=bool(j>1 and (1 if j==2 else -1) in row['party'])
            if k==1 and j==0 and port:
                # Small, high lights looking into the covered street.
                nbay=max(2,round(width/3.24))
                kind=4 if ID%2 else 7
                b,ht=WA[kind]
                cells=[(width*((t+.5)/nbay-.5)-b*.5,.673,b,ht,kind,False) for t in range(nbay)]
                row['openings'].append([j,k,cells])
                commit_skin(f,width,h,d,m,cells,k,row['stage'])
            elif k==1 and j==0 and gallery:
                loggia(f,w,h,rng,grand)
            elif blind or row['stage'] and j!=0 and (j>1 or row['exposure'][1]<.47):
                f.box(m,0,-.168,-.634 if not k else -.034,width,.336,h+(.664 if not k else .057),c=rng.uniform(.794,.907))
            else:
                cells=apertures(row,j,width,k,rng,m,grand)
                row['openings'].append([j,k,cells])
                commit_skin(f,width,h,d,m,cells,k,row['stage'],room)
                if near and not k:
                    vestiges(f,width,cells,h,m,j==0 or row['exposure'][j]>.883,row['seed']+j)
                    for start,z,b,ht,typ,door in cells:
                        if door and q:
                            gate=Frame(q.mesh,f.x,f.y,f.z,f.a)
                            gate.slab('Collision',start+.5*b,.232,.071,b+.592,.481,.244)
                if near and k and width>3.211 and rng.random()<.574:
                    gaps=[(-.5*width,a[0]) if t==0 else (cells[t-1][0]+cells[t-1][2],a[0]) for t,a in enumerate(cells)]
                    gaps.append(((cells[-1][0]+cells[-1][2]) if cells else -.5*width,.5*width))
                    left,right=max(gaps,key=lambda v:v[1]-v[0])
                    if right-left>1.057 and m not in ('OldBrick','RedBrick','PaleBrick'):
                        rubbed(f,.5*(left+right),rng.uniform(.642,1.831),min(1.981,(right-left)*.613),rng.uniform(.484,.883),row['seed']%117+j+k)
            # Bed joints, timber ties and baked levelling courses.
            if blind:continue
            if not k or rng.random()<.528:
                stone=grand or base in ('OldBrick','RedBrick','PaleBrick') and k==0
                if stone:
                    f.box('PaleBrick' if m not in ('OldBrick','PaleBrick') else 'Bedrock',0,-.026,h-.233,width,.167,.191,c=.836)
                    if grand:f.box('Limestone',0,-.014,h-.089,width,.223,.112,.009,c=.879)
                else:
                    f.box('Wood',0,-.038,h-.214,width,.214,.2,.008,c=.689,offset=True,grain=1)
            if k>0 and near and j==0 and not gallery and m not in ('OldBrick','RedBrick','PaleBrick') and rng.random()<.344:
                for s in [-1,1]:
                    f.box('Wood',s*(width*.5-.122),-.051,-.014,.186,.163,h+.039,.011,c=.717,grain=3)
                    f.beam('Cedar',(s*(width*.5-.183),.036,h-.656),(s*(width*.5-.886),.014,h-.098),.103,.127,c=.743)
        if house and not k:hall(row,bank,q,w,d,h)
        elif room and not k:
            from house_life import vacant_room
            vacant_room(row,bank,q,w,d,h)
        else:fit_room(row,bank,w,d,h,k,rng,k==1 and gallery)
        y+=h
        p.mesh.flush()
    p.box('Wood',0,-d*.5,total-.174,w-.038,d-.026,.281,c=.774,grain=1)
    roof(row,p.sub(z=total),upper if n else base,rng)
    if row['stage'] and d>2.932:
        # A short paved apron on the stage-set lane. Wider road surfaces
        # and changes of grade belong to the terrain.
        p.slab('Gravel',0,1.181,-.047,w-.018,2.702,.483,c=.524)
    p.mesh.flush()
def build_streets():
    screens();roof_tiles()
    rows=setting(REQUESTS,dict(meshes=mesh_records,actors=chunks))
    from households import assign,typology
    from courtyard import commodities
    houses=assign(rows)
    from house_life import allocate,visits
    allocate(rows)
    visits(rows)
    commodities()
    print('Inhabited plots',len(houses),typology(houses))
    cells=defaultdict(list)
    for a in rows:
        x,y=a['origin'][:2]
        cells[(a['stage'],floor(x/36.),floor(y/36.))].append(a)
    for i,((stage,u,v),group) in enumerate(sorted(cells.items())):
        key='Domus_%03d'%i
        art=Piece(key,df=not stage)
        proxy=None if stage else Piece(key+'_Wall','Proxy')
        for a in group:
            a['model']=key
            frame=Frame(art,*a['origin'])
            building(a,frame,frame.sub(mesh=proxy) if proxy else None)
        art.save()
        if proxy:proxy.save()
    from housefronts import install
    install(rows)
    from house_life import lights
    lights(rows)
    PARCELS.extend(rows)
    print(len(cells),'cells,',sum(int(q['gallery']) for q in rows),'open upper galleries,',sum(len(wins) for q in rows for j,k,wins in q['openings']),'fitted apertures',flush=True)

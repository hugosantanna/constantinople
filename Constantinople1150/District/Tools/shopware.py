"""Original geometry for the interiors of the twelve commercial premises.
Bowl diameters and heights correspond to the three museum records. Surface
decoration uses a polar UV layout onto the CC0 obverse. Interior depth and
foot sections are interpretation, as are the contents of the shops.
"""
from weaving import *
from shop_sources import DB as VESSELS
from fixtures import hang
from finishes import clone
from street import market_blocks
from house import drape
from lanes import yardframe
from courts import inset
from scholars import chest,implements
from transfer import inject
SHAPES=['Bird','Cat','Whorl']
def glazed():
    clone('HoneyDip','Pottery',[1.416,2.15,1.87],rough=.236)
    clone('CreamSlip','Glaze',[7.44,3.21,2.01],rough=.254)
    clone('SmokeDip','Glaze',[2.19,1.39,1.23],rough=.271)
    clone('Earthenware','Pottery',[.817,.772,.628],rough=.544)
    clone('BronzeScales','Gilt',[.71,.758,.86],rough=.308)
    clone('SilverScales','Gilt',[.96,1.649,4.71],rough=.277)
    clone('IronTools','Iron',[1.51,1.516,1.531],rough=.408)
    finish('RubyDrop',0x5b0f0c,.14,.115)
    finish('Lentil',0x33614a,.18,.11)
    finish('HotCinder',0xe65b21,.68,.0,glow=[1.54,.187,.025])
    recipes=[
        (.122,.053,.507,.503,.441,.447,'HoneyDip'),
        (.1275,.098,.498,.505,.368,.407,'CreamSlip'),
        (.1175,.095,.494,.498,.435,.435,'SmokeDip')]
    records=json.loads((VESSELS/'manifest.txt').read_text('utf8'))
    for i,(name,record) in enumerate(zip(SHAPES,records)):
        image=record['images'][0]
        file=VESSELS/image['image']
        assert record['license']=='CC0' and digest(file.read_bytes())==image['sha256']
        key='Slipware'+name
        if not (TEXTURES/(key+'_C.png')).exists():
            inject(key+'_C',Image.open(file).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS))
        tint=[1.17,1.14,1.132] if i<2 else [1.37,1.23,.932]
        finish(key,tint,.297,.01,colorMap=key+'_C',normalMap='Pottery_N')
        r,h,u,v,du,dv,m=recipes[i]
        for show in [False,True]:
            f=Frame(Piece(('DishUp' if show else 'Dish')+name,df=False))
            # Wrap the interior so the incised field is continuous across
            # the pole. A second model displays it on an inclined wood stand.
            work=Piece('Unplaced',df=False) if show else f.mesh
            p=Frame(work)
            n=48
            p.lathe('Earthenware',0,0,0,[(0,r*.371),(.006,r*.39),(.011,r*.356),(.137*h+.006,r*.479),(.386*h,r*.677),(.679*h,r*.907),(.936*h,r*.981),(h,r),(h+.001,r-.006)],n,smooth=True,caps=False)
            p.lathe('Earthenware',0,0,0,[(0,r*.371),(.002,r*.319),(.007,.029),(.009,.002)],n)
            p.ring(m,0,0,h-.002,r-.0015,.0032,n,7)
            p.ring('HoneyDip',0,0,h-.009,r-.002,.00175,n,5)
            rings=[(0.,.286*h+.002),(.31,.29*h+.002),(.42,.318*h+.002),(.602,.403*h+.002),(.751,.556*h),(.833,.669*h),(.905,.817*h),(.947,.985*h),(.954,h+.0007)]
            for j,((a,z),(b,Z)) in enumerate(zip(rings,rings[1:])):
                for k in range(n):
                    q=[(a,z,k),(b,Z,k),(b,Z,k+1)]+([(a,z,k+1)] if j else [])
                    xyz=[];tex=[];normal=[]
                    for radius,high,id in q:
                        t=tau*id/n
                        x=radius*cos(t);y=radius*sin(t)
                        xyz.append((x*r,y*r,high))
                        normal.append(unit((-x*1.53*radius**4,-y*1.53*radius**4,1.)))
                        tex.append((u+du*x,v-dv*y))
                    p.face(key,xyz,uv=tex,normal=normal)
            if show:
                t=radians(-69.);ct,st=cos(t),sin(t)
                # The concave face points along +Y and a little upward.
                work.flush()
                V=np.concatenate([x[0] for x in work.batches])
                F=np.concatenate([x[1] for x in work.batches])
                def turn(w):
                    x,y,z=w.T
                    return np.column_stack((x,ct*y-st*z,st*y+ct*z))
                V['pos']=turn(V['pos'])
                V['pos'][:,1]-=.053
                V['pos'][:,2]-=V['pos'][:,2].min()-.019
                V['normal']=turn(V['normal'])
                # Keep the material ordering of the original piece.
                f.mesh.surfaces=work.surfaces.copy()
                f.mesh.batches.append((V,F))
                f.mesh.vertices=len(V)
                for s in [-1,1]:
                    f.box('Cedar',s*.041,.001,0,.018,.194,.017,.002,c=.71,grain=2)
                    f.beam('Cedar',(s*.041,-.079,.011),(s*.041,-.061,.147),.015,.013)
                    f.box('Cedar',s*.041,.083,0,.016,.017,.047,.002)
                f.box('Cedar',0,-.067,.064,.118,.017,.014,.002)
            f.mesh.save(False)


def weigh():
    p=Frame(Piece('TrayBalance',df=False))
    m='BronzeScales';edge='Gilt'
    # Cross beam on a knife edge. Three cords meet over each pan.
    p.lathe(m,0,0,0,[(0,.116),(.008,.117),(.015,.101),(.022,.079),(.028,.076),(.032,.051),(.048,.037),(.063,.023),(.067,.022),(.083,.033),(.107,.017),(.497,.013),(.51,.021),(.521,.014),(.529,.026),(.544,.019),(.591,.017),(.614,.028),(.633,.008)],31)
    for z in [.071,.107,.503,.519,.543]:
        p.ring(edge,0,0,z,.02,.003,20,5)
    p.rod('IronTools',(0.,-.033,.573),(0.,.074,.573),.0096,n=10)
    p.rod(m,(0,.047,.564),(0,.047,.709),.011,n=8,end=.139)
    p.box('Pewter',0,.047,.56,.703,.018,.021,.003,.93,grain=1)
    p.rod(m,(-.363,.047,.57),(.363,.047,.57),.007,n=12)
    for s in [-1,1]:
        u=s*.34
        q=p.sub(u,.047,.0,27*s)
        p.rod(edge,(u,.034,.573),(u,.06,.573),.014,n=12)
        q.lathe(m,0,0,.056,[(0,.031),(.017,.084),(.045,.125),(.056,.136),(.061,.132),(.043,.11),(.021,.08),(.006,.029)],32)
        q.ring('Gilt',0.,0.,.116,.135,.0031,32,6)
        for k in range(3):
            t=tau*k/3
            q.rod('Bronze',circle(0,0,.128,t,.111),circle(0,0,.005,t,.541),.0022,n=6)
            q.round(m,.127*cos(t),.127*sin(t),.11,.006,n=7)
        q.drum(m,0.,0.,.536,.008,.039,n=9)
        if s<0:
            q.drum('Bronze',0,0,.063,.036,.018,8,b=.003)
            q.ring('Gilt',0,0,.08,.024,.003,n=14,sides=5)
            for r in [0.,90.]:q.sub(a=r).box('Gilt',0,0,.08,.037,.006,.002)
        else:
            for j in range(11):
                x=p.rng.uniform(-.051,.04);y=p.rng.uniform(-.043,.04)
                q.drum('Pewter',x,y,.066+.003*j,.014,.0032,14,b=.00051)
    for j in range(-12,13):
        p.box(m,.026*j,.057,.56,.0018,.0009,.018 if j%4==0 else .009)
    p.mesh.save(False)
    t=Frame(Piece('NestedWeights',df=False))
    for j in range(6):
        q=t.sub((j%3-1)*.094,(j//3-.5)*.114,0,14*j,.965-.086*j)
        q.lathe('Bronze',0,0,0,[(0,.038),(.006,.041),(.026,.041),(.029,.039),(.029,.034),(.025,.034),(.025,.021)],8,smooth=False)
        q.ring('Gilt',0,0,.025,.024,.0011,24,5)
        for s in range(4):
            r=q.sub(a=90*s)
            r.box('SilverScales',0,.0085,.025,.0044,.0169,.00075)
            r.box('SilverScales',0,.016,.025,.009,.003,.00071)
    t.mesh.save(False)

def goblets():
    for j,m in enumerate(['BronzeScales','SilverScales','SmokeDip','HoneyDip']):
        p=Frame(Piece('Goblet'+str(j),df=False))
        p.lathe(m,0,0,0,[(0,.051),(.006,.052),(.009,.049),(.016,.023),(.024,.014),(.04,.009),(.046,.017),(.061,.017),(.069,.009),(.091,.012),(.093,.021),(.105,.034),(.119,.051),(.141,.062),(.183,.064),(.202,.063),(.206,.066),(.209,.062),(.207,.058),(.151,.057),(.123,.048),(.113,.03),(.108,.013)],32,c=.896)
        for z,r in [(.006,.052),(.041,.014),(.065,.015),(.094,.02),(.146,.062),(.195,.064),(.204,.065)]:
            p.ring('Gilt' if j<2 else 'CreamSlip',0,0,z,r,.0019,n=28,sides=5)
        for k in range(12):
            t=p.sub(a=30*k)
            for s in [-1,1]:
                t.rod('Gilt' if j<2 else 'CreamSlip',(.064,0,.148),(.0617,.0159*s,.191),.00153,n=6)
            if j in (0,1):
                t.round('RubyDrop' if k%2 else 'Lentil',.064,0,.165,.0048,.013,n=9)
        p.mesh.save(False)
    p=Frame(Piece('CensingDish',df=False))
    m='HoneyDip'
    p.lathe(m,0,0,0,[(0,.084),(.006,.092),(.022,.092),(.022,.089),(.026,.086),(.033,.084),(.034,.077),(.018,.075),(.014,.057)],28)
    p.lathe('Earthenware',0.,0.,0,[(.034,.084),(.087,.087),(.118,.091),(.129,.087),(.14,.081),(.14,.074),(.123,.081),(.087,.077),(.034,.075)],32,caps=False,a=129,span=282)
    p.lathe(m,0.,0.,0,[(.14,.084),(.163,.091),(.191,.111),(.202,.126),(.209,.131),(.218,.134),(.223,.129),(.216,.122),(.185,.086),(.179,.067),(.175,.028)],32)
    for z,r in [(.031,.083),(.141,.086),(.159,.088),(.213,.132)]:p.ring('CreamSlip',0,0,z,r,.004,24,6)
    for s in [-1,1]:
        t=p.sub(a=90*(1-s))
        for i in range(14):
            def pt(j):
                u=pi*j/14.
                return (.085+.058*sin(u),0.,.099-.075*cos(u))
            t.rod('HoneyDip',pt(i),pt(i+1),.0125,n=8)
        for k in range(4):
            t.rod('Blackware',(.085,.0,.061+.015*k),(.088,.0,.061+.015*k),.0055,n=10)
    p.drum('Coal',0.,0.,.019,.075,.021,n=15)
    for j in range(14):
        r=p.rng.uniform(.019,.057);a=p.rng.random()*tau
        p.round('HotCinder' if j%4==1 else 'Coal',r*cos(a),r*sin(a),.03,.017,.023,n=7,c=.7)
    p.drum('Paprika',0,0,.176,.087,.015,n=26)
    p.mesh.save(False)


def provisions():
    for i in range(3):
        p=Frame(Piece('FoliageTie'+str(i),df=False))
        m=['Olive','GreenSpray','Stem'][i];r=p.rng
        for j in range(17):
            t=j*tau/17+r.uniform(-.16,.16)
            size=r.uniform(.65,1.28);length=.467*size
            a=(.015*cos(t),.015*sin(t),-.019)
            b=(.022*cos(t),.022*sin(t),-.157*size)
            end=circle(0,0,.107*size,t,-length)
            p.rod('Stem',a,b,.0026,n=5)
            p.rod('Stem',b,end,.0025,n=5,end=.33)
            for k in range(9):
                u=(k+.478)/9
                anchor=blend(b,end,u)
                g=(-1)**k;s=.028*(.14+sin(pi*u))
                foot=lambda d,x,z:plus(anchor,circle(d*-sin(t),d*cos(t),x,t+g*.75,z))
                tip=foot(g*.0332,.025,-.077*size)
                high=foot(g*.017,.024,-.037*size)
                left=foot(g*.017-s,.015,-.046*size)
                right=foot(g*.017+s,.015,-.045*size)
                for a,b0 in [(left,high),(high,right)]:
                    P=[anchor,a,tip,b0]
                    f=r.uniform(.632,.99)
                    p.face(m,P,f);p.face(m,P[::-1],.74*f)
            if i==1:
                for k in range(5):
                    bud=plus(end,circle(.0,.0,.017,k*2.7,.018*k))
                    p.round('RedLime',*bud,.009,.026,7,c=.68+.075*k)
        for j in range(5):p.ring('Rope',0,0,-.112+j*.006,.0252,.0036,13,5,c=.791)
        p.rod('Rope',(0,.018,.044),(0.,-.025,-.112),.004,n=6)
        p.ring('Rope',0.,0.,.021,.024,.0034,13,5)
        p.mesh.save(False)
    p=Frame(Piece('RoundLoaf',df=False))
    p.lathe('Grain',0.,0.,.004,[(0,.104),(.021,.136),(.057,.158),(.082,.149),(.106,.11),(.111,.068),(.112,.036)],25,warp=.04,c=.843)
    for j in range(4):
        a=p.sub(a=90*j)
        a.rod('Basket',(0,.043,.112),(.016,.109,.103),.007,n=7)
        a.rod('Basket',(.016,.109,.103),(.026,.139,.085),.006,n=7,end=.27)
    p.drum('Basket',0.,0.,.112,.044,.003,19)
    p.ring('Grain',0.,0.,.115,.039,.0021,n=18,sides=6)
    for a in [0,90]:p.sub(a=a).box('Grain',0,0,.114,.056,.009,.003,.001,c=.991)
    p.mesh.save(False)
    for i,m in enumerate(['Lentil','Glaze','HoneyDip','Blackware']):
        p=Frame(Piece('Unguent'+str(i),df=False))
        p.lathe(m,0.,0.,0,[(0,.043),(.009,.045),(.021,.04),(.036,.046),(.067,.051),(.101,.047),(.13,.026),(.142,.016),(.201,.016),(.204,.023),(.214,.023),(.218,.01)],21,warp=.014,c=.89)
        p.drum('Cedar',0,0,.211,.017,.028,13,b=.002)
        for z in [.123,.141,.15]:p.ring('Rope',0,0,z,.017 if z>.126 else .032,.0024,15,6,c=.783)
        p.box('Uncut',.009,.051,.079,.044,.002,.049,.001,c=.79)
        p.rod('Rope',(0,.014,.131),(.009,.051,.122),.0012,n=5)
        p.box('Bark',.009,.052,.104,.026,.002,.002,c=.76)
        p.mesh.save(False)
    p=Frame(Piece('MortarPestle',df=False))
    p.lathe('Chalk',0,0,.0,[(0,.096),(.02,.107),(.029,.095),(.037,.101),(.144,.147),(.162,.161),(.184,.153),(.186,.115),(.107,.089),(.063,.046),(.059,.023)],28,c=.82)
    for i in range(4):p.sub(a=i*90).box('Chalk',.137,0.,.099,.066,.088,.073,.014,c=.851,chip=.8)
    p.rod('MarbleCut',(.01,.005,.109),(.223,.008,.313),.028,n=15,end=.891)
    p.round('Chalk',.019,.004,.062,.046,.091,n=12)
    p.round('MarbleCut',.223,.008,.281,.031,.064,n=12)
    p.drum('Olive',0.,0.,.061,.085,.063,20,c=.862)
    p.mesh.save(False)

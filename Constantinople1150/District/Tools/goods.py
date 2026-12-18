"""Reusable courtyard and workshop props. Pottery, bronze lamps, fibrework,
stave construction and the smallwares of a trading street, all in metres.
"""
from mason import *
from finishes import clone
def pottery():
    jars=[
        ('Jar', 'Amphora',[(0,.068),(.017,.078),(.057,.071),(.163,.117),(.309,.138),(.367,.124),(.422,.062),(.478,.049),(.492,.055),(.501,.063),(.519,.062),(.524,.047),(.486,.038),(.401,.048),(.31,.117),(.065,.049)],.343,.457,.125),
        ('Hydria','Pottery',[(0,.084),(.025,.091),(.045,.081),(.164,.161),(.289,.181),(.373,.159),(.432,.103),(.461,.072),(.513,.075),(.536,.092),(.544,.094),(.552,.073),(.53,.059),(.459,.053),(.30,.162),(.05,.067)],.34,.50,.165),
        ('Storage','Amphora',[(0,.168),(.038,.172),(.211,.248),(.412,.321),(.628,.335),(.782,.278),(.843,.163),(.879,.148),(.888,.18),(.934,.183),(.945,.147),(.909,.131),(.813,.143),(.573,.301),(.211,.204),(.042,.145)],.71,.812,.304),
        ('Jug','Glaze',[(0,.044),(.009,.046),(.021,.039),(.09,.085),(.14,.084),(.191,.051),(.208,.033),(.263,.031),(.278,.044),(.285,.043),(.285,.031),(.264,.024),(.206,.026),(.134,.073),(.03,.026)],.111,.26,.078),
        ('Flask','Blackware',[(0,.042),(.014,.043),(.079,.077),(.128,.073),(.161,.043),(.175,.024),(.226,.021),(.235,.031),(.247,.029),(.249,.018),(.177,.014),(.103,.064),(.018,.027)],0,0,0),
        ('Pitcher','Amphora',[(0,.042),(.007,.055),(.027,.049),(.115,.107),(.192,.099),(.238,.061),(.27,.044),(.32,.05),(.331,.062),(.339,.058),(.339,.041),(.264,.034),(.167,.09),(.04,.036)],.147,.291,.102)]
    for key,m,profile,z0,z1,r in jars:
        t=Piece(key,df=False);p=Frame(t)
        p.lathe(m,0,0,0,profile,24,warp=.013)
        tmat='Blackware' if m=='Glaze' else 'Pottery' if m=='Amphora' else 'Amphora'
        for i in (5,6):
            h,rim=profile[i]
            p.ring(tmat,0,0,h,rim,rim*.031+0.0007,n=24,sides=5)
        if r:
            scale=(z1-z0)*.112
            for side in ([1] if key in ('Jug','Pitcher') else [-1,1]):
                q=p.sub(0,0,0,0 if side>0 else 180)
                start=r*.91;end=profile[8][1]*.86
                prev=(start,0,z0)
                for j in range(1,13):
                    f=j/12;cur=(mix(start,end,f)+sin(pi*f)*r*.55,0,mix(z0,z1,f)+sin(pi*f)*r*.15)
                    q.rod(m,prev,cur,scale,n=8);prev=cur
        t.save(False)
    for key,m in [('Bowl','Glaze'),('Basin','Pottery'),('SilverDish','Pewter'),('MortarDish','MarbleCut')]:
        t=Piece(key,df=False);p=Frame(t)
        p.lathe(m,0,0,0,[(0,.062),(.018,.066),(.026,.09),(.044,.124),(.085,.162),(.098,.17),(.107,.17),(.108,.162),(.087,.153),(.047,.107),(.03,.065),(.031,.001)],24)
        p.ring('Gilt' if key=='SilverDish' else 'Blackware',0,0,.102,.169,.0037,n=24,sides=6)
        t.save(False)
    for key,m in [('SpiceRed','Paprika'),('SpiceYellow','SaffronGrain'),('SpiceWhite','Grain'),('SpiceBlack','Pepper')]:
        t=Piece(key,df=False);p=Frame(t)
        p.lathe('Pottery',0,0,0,[(0,.063),(.009,.068),(.021,.068),(.046,.125),(.091,.164),(.103,.170),(.106,.151),(.079,.14),(.042,.086)],20)
        p.lathe(m,0,0,0,[(.071,.129),(.092,.151),(.114,.106),(.147,.031),(.15,.007)],20,warp=.033)
        for i in range(39):
            theta=t.rng.random()*tau;r=t.rng.uniform(.012,.143)
            p.round(m,cos(theta)*r,sin(theta)*r,.143-r*.372,t.rng.uniform(.002,.006),.009,n=6,c=t.rng.uniform(.57,.99))
        t.save(False)
def traded_goods():
    for name,color in [('Paprika',0xae451f),('SaffronGrain',0xd78427),('Grain',0xd9b673),('Pepper',0x503627),('Olive',0x536331),('Apples',0xb74523),('Grape',0x46303b),('Citron',0xbfa134),('Coal',0x2d2521)]:
        clone(name,'Limestone',color,rough=1.)
    for name,color in [('Vellum',0xe8c384),('Cardinal',0x8e2d22),('Rope',0xb39770),('Basket',0xd7a264)]:
        clone(name,'Linen',color)
    pottery()
    for key in ('Cooperage','Tub'):
        barrel=key=='Cooperage'
        t=Piece(key,df=False);p=Frame(t)
        r=.273 if barrel else .275;h=.83 if barrel else .41
        rings=[(0,r*.89),(h*.11,r*.92),(h*.5,r),(h*.89,r*.92),(h,r*.89)] if barrel else [(0,r*.79),(h*.5,r*.91),(h,r)]
        n=19
        for i in range(n):
            col=t.rng.uniform(.57,.98)
            lo=(i+.012)*tau/n;hi=(i+.988)*tau/n
            for (z0,r0),(z1,r1) in zip(rings,rings[1:]):
                p.face('Cedar',[circle(0,0,r0,lo,z0),circle(0,0,r0,hi,z0),circle(0,0,r1,hi,z1),circle(0,0,r1,lo,z1)],col,uv=[(i*.31,z0),(i*.31+.23,z0),(i*.31+.23,z1),(i*.31,z1)])
                if not barrel:p.face('Wood',[circle(0,0,r0-.024,lo,z0),circle(0,0,r1-.024,lo,z1),circle(0,0,r1-.024,hi,z1),circle(0,0,r0-.024,hi,z0)],col)
            outer=rings[-1][1]
            p.face('Wood',[circle(0,0,outer,lo,h),circle(0,0,outer,hi,h),circle(0,0,outer-.024,hi,h),circle(0,0,outer-.024,lo,h)],col)
        for f in ([.075,.28,.72,.925] if barrel else [.1,.89]):
            w=float(np.interp(f*h,[z for z,r in rings],[r for z,r in rings]))
            p.lathe('Iron',0,0,0,[(h*f-.017,w+.004),(h*f-.013,w+.014),(h*f+.013,w+.014),(h*f+.017,w+.004)],n,caps=False,smooth=False)
        p.drum('Panel',0,0,h-.047 if barrel else .007,rings[0][1]-.012,.03,n=n)
        t.save(False)
    for k in ['ReedBasket','ReedFruit','ReedGrain','ReedGreen','ReedGrapes']:
        t=Piece(k,df=False);p=Frame(t)
        n=26
        p.lathe('Basket',0,0,0,[(0,.157),(.043,.185),(.18,.238),(.262,.244),(.269,.229),(.164,.218),(.05,.167),(.033,.143)],n)
        for j in range(14):
            z=.019+j*.018;r=.161+.088*sin(z/.275*pi/2)
            p.ring('Basket',0,0,z,r,.011,n,5,t.rng.uniform(.63,1.))
        for j in range(n):
            a=j*tau/n;pr=circle(0,0,.15,a,0)
            for z in (.047,.11,.16,.23,.266):
                r=.164+.09*sin(z/.275*pi/2)
                cur=circle(0,0,r,a,z)
                p.rod('Rope',pr,cur,.0065,n=5);pr=cur
        p.ring('Basket',0,0,.269,.247,.018,n,7)
        if k!='ReedBasket':
            m={'ReedFruit':'Apples','ReedGrain':'Grain','ReedGreen':'Olive','ReedGrapes':'Grape'}[k]
            p.lathe(m,0,0,0,[(.18,.212),(.245,.232),(.282,.095),(.304,.024)],n,c=.65)
            for i in range(70):
                a=t.rng.random()*tau;r=t.rng.random()**.5*.211
                v=t.rng.uniform(.022,.047) if k!='ReedGrain' else .008
                p.round(m,r*cos(a),r*sin(a),.297-.052*(r/.21)**2-v*.76,v,1.83*v,n=7,c=t.rng.uniform(.61,1.))
        t.save(False)
    for i,key in enumerate(['OpenCrate','PlankBox']):
        t=Piece(key,df=False);p=Frame(t)
        for s,k in product((-1,1),repeat=2):
            p.box('Wood',s*.297,k*.206,0,.049,.049,.461,.005,c=.68,grain=3,offset=True)
        for j in range(4):
            for s in [-1,1]:
                p.box('Pine',0,s*.239,.014+j*.11,.686,.027,.09,.003,c=t.rng.uniform(.66,1.),grain=1,offset=True)
                p.box('Pine',.34*s,0,.014+j*.11,.029,.468,.09,.003,c=t.rng.uniform(.66,1.),grain=2,offset=True)
                for x in [-.302,.302]:
                    p.rod('Iron',(x,.24*s,.055+j*.11),(x,.261*s,.055+j*.11),.0065,n=6)
        p.box('Panel',0,0,.022,.64,.428,.04,.004)
        if i:
            for j in range(5):p.box('Pine',0,(j-2)*.097,.463,.704,.094,.023,.003,c=t.rng.uniform(.66,1.),grain=1,offset=True)
            for v in [-1,1]:
                p.beam('Cedar',(-.3,v*.27,.018),(.3,v*.27,.449),.022,.076)
        t.save(False)
    t=Piece('OilTable',df=False);p=Frame(t)
    for a,b in product((-1,1),repeat=2):
        p.box('Wood',.78*a,.284*b,0,.086,.086,.823,.006,c=.74,grain=3)
    for s in [-1,1]:
        p.box('Cedar',0,.311*s,.678,1.679,.061,.143,.008,c=.85,grain=1)
        p.box('Cedar',.794*s,0,.17,.06,.609,.072,.005,c=.61,grain=2)
        p.beam('Wood',(.8*s,0,.23),(.39*s,0,.715),.063,.071)
    p.box('Wood',0,0,.215,1.58,.067,.071,.006,grain=1)
    for i in range(4):
        p.box('Pine',0,(i-1.5)*.182,.822,1.886,.178,.047,.009,c=.88+(-1)**i*.1,chip=1.,grain=1,offset=True)
    t.save(False)
def hardware():
    t=Piece('RingPull',df=False);p=Frame(t)
    p.box('Bronze',0,.014,-.043,.085,.028,.104,.008)
    p.rod('Bronze',(0,0,0),(0,.068,0),.017,n=12)
    p.round('Bronze',0,.073,-.026,.029,n=10)
    for j in range(20):
        point=lambda a:(cos(a)*.075,.06,-.082+.075*sin(a))
        p.rod('Bronze',point(tau*j/20),point(tau*(j+1)/20),.011,n=7)
    t.save(False)
    t=Piece('SpindleLamp',df=False);p=Frame(t)
    p.lathe('Bronze',0,0,0,[(0,.028),(.023,.047),(.064,.087),(.102,.103),(.113,.089),(.131,.063)],18)
    p.ring('Gilt',0,0,.096,.098,.007,18)
    for j in range(3):
        a=tau*j/3
        p.rod('Iron',(.1*cos(a),.1*sin(a),.094),(0,0,.403),.004,n=6)
    p.lathe('Flame',0,0,.122,[(0,.018),(.031,.033),(.067,.022),(.131,.002)],10)
    p.ring('Bronze',0,0,.399,.021,.005,12,5)
    t.save(False)
def make_goods():traded_goods();hardware()
if __name__=='__main__':
    from finishes import external
    external();make_goods()
    print('portable objects',len(mesh_records),'faces',sum(m['triangles'] for m in mesh_records.values()))

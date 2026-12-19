"""Cultivated courts along the inner hill road. These are compositions
from period analogies, with no claim to a known garden, burial or dedication.
"""
from courts import *
from arcades import cross_finial
from upper_trade import post
from headland_plan import LEVEL


def vine_walk(p,q,x,y,yaw,spans,span=2.917,width=2.731):
    f,g=inset(p,q,x,y,0.,yaw)
    w,d=spans*span,width
    # Slender trellis, lashings, crooked trunks and hanging bunches.
    rng=f.rng
    for sign in (-1,1):
        v=d*.5*sign
        f.box('Cedar',0,v,2.564,w+.857,.124,.16,.008,c=.761,grain=1)
        for j in range(spans+1):
            u=(j-.5*spans)*span
            post(f,g,u,v,.0,2.594,.15)
            f.beam('Wood',(u,v-.145*sign,2.552),(u,v-.57*sign,2.741),.073,.091,c=.776)
            if (j+(sign==1))%2:continue
            prev=(u+.154,v,-.029)
            for n in range(13):
                now=(u+.147+.057*sin(n*1.52),v+sign*.069*cos(.763*n),(n+1)*.217)
                f.rod('Bark',prev,now,.035-.001*n,c=.738,n=8)
                prev=now
                if n>5 and n%2:f.instance('VineSprig'+str(n%4),*now,n*46,.703,limit=44.)
            for k in (-1,1):
                base=prev
                for i in range(6):
                    a=u+k*(i+1)*.224
                    if abs(a)>w*.5+.417:break
                    end=(a,v+.124*cos(.814*i),2.786+.041*sin(2.381*i))
                    f.rod('Bark',base,end,.027-i*.003,c=.641,n=7)
                    base=end
                    f.instance('VineSprig'+str(rng.randrange(4)),*base,31*i+42*k,rng.uniform(.755,1.19),limit=47.)
                    if rng.random()<.452:
                        f.instance('Cluster'+str(i%2),a,v-.138*sign,2.682,i*131,rng.uniform(.795,1.051),limit=27.)
    for i in range(1+spans*6):
        u=(i-spans*3)*span/6.
        f.box('Wood',u,0,2.708,.081,width+.857,.093,.011,c=rng.uniform(.653,.805),grain=2,offset=True)
        for j in range(5):
            v=(j-2)*width/5.
            f.instance('VineSprig'+str(rng.randrange(4)),u+rng.uniform(-.18,.18),v,2.797,17*i+62*j,rng.uniform(.691,1.151),limit=52.)
        for s in (-1,1):
            for j in range(2):
                f.rod('Rope',(u-.082,d*.5*s-.113+j*.057,2.557),(u+.065,d*.5*s+.105-j*.042,2.809),.009,n=5)


def basin(p,q,x,y):
    f=p.sub(x,y)
    f.drum('Limestone',0,0,-.084,1.291,.223,16,b=.026,c=.755)
    f.drum('Giallo',0,0,.129,1.067,.142,16,b=.018,c=.739)
    profile=[(.219,1.047),(.297,.982),(.488,.953),(.514,1.018),(.606,1.026),
             (.647,.984),(.649,.851),(.587,.81),(.265,.837)]
    for i in range(12):
        f.lathe('MarbleCut' if i%3 else 'Proconnesian',0,0,0,profile,5,c=f.rng.uniform(.718,.89),
                caps=False,a=i*30,span=29.811)
    f.drum('Water',0,0,.542,.851,.013,n=41,c=.883)
    f.lathe('MarbleCut',0,0,0.,[(.271,.277),(.641,.233),(.742,.182),(.794,.119),
            (1.144,.107),(1.195,.154),(1.219,.153),(1.347,.41),(1.439,.457),
            (1.432,.399),(1.327,.148)],24,c=.824)
    f.drum('Water',0,0,1.391,.357,.012,n=34)
    for k in range(4):
        a=f.sub(a=k*90+20)
        a.rod('Bronze',(.384,0,1.347),(.481,0,1.316),.029,n=12)
        prev=(.481,0,1.316)
        for i in range(10):
            t=(i+1)/10.
            new=(.481+.153*t,0,1.316-.789*t*t)
            a.rod('Water',prev,new,.0096,n=6,c=.913)
            prev=new
        for j in (0,1):a.ring('Water',.636,0,.555,.04+.052*j,.004,17,4,c=.863)
    q.drum('Collision',x,y,-.123,1.281,.263,n=16)
    q.drum('Collision',x,y,.111,1.017,.547,n=16)
    q.drum('Collision',x,y,.492,.461,.965,n=12)


def garden():
    p,q=point_pair('OrchardCourt',62.54,-181.76,LEVEL)
    # The straight path leaves the private beds undisturbed. Two entries
    # connect the water to the well-side path and the court of the inn.
    for side in (-1,1):
        a,b=inset(p,q,side*8.844,0,0,side*-90)
        for j in (-1,1):
            support_wall(a,b,j*8.996,0,12.922,0,1.834 if j==side else 2.312,
                         'Battered' if j==1 else 'Rubble',roots=False)
            post(a,b,j*2.327,0,-.011,2.677,.213)
        canopy_roof(a.sub(y=-.813),5.439,1.691,2.705,.336,'TileShade')
        a.box('Wood',0,0,2.621,5.551,.219,.254,.018,c=.75,grain=1)
        hang(a,0,0,2.624,2.188,'Lamp_SilverDish',.94,.762)
        support_wall(p,q,0,side*15.256,17.621,0 if side<0 else 180,2.472,'OldBrick')
        vine_walk(p,q,0,side*9.911,90,2,2.537,2.879)
        sitting(p,q,0,side*13.814,0,180 if side>0 else 0)
        for s in (-1,1):
            x=s*5.374
            for j in range(2):
                y=side*(6.106+j*5.533)
                bed(p,q,x,y,5.455,4.671,-.023)
                tree(p,(['Fig','Orchard'] if s>0 else ['Orchard','Pillar'])[j],
                     x-.394*s,y,.199,j*143+side*89,.766 if not j else 1.136)
                for k in range(9):
                    herbs(p,p.rng,x+2.165*s,y+.464*(k-4),.18,'Bloom' if k%3 else 'Fern',.673+p.rng.random()*.644)
                for n in range(2):
                    pots(p,x-2.15*s,y-.787+n*1.71,.201,n,'Bloom' if j else 'Herb',1.133,n+43*j)
            sitting(p,q,s*6.249,side*2.743,0.,180 if side>0 else 0.)
        for n in range(7):
            p.slab('Steps',0,(n+1)*side*1.688,-.015,2.53,1.681,.115,.019,
                   c=p.rng.uniform(.732,.813),chip=1.085,offset=True)
    for i in range(19):
        p.slab('PaleFlags',(i-9)*.974,0,-.006,.962,2.218,.134,.024,
               c=p.rng.uniform(.694,.831),chip=.873,offset=True)
    p.drum('Flags',0,0,-.007,3.291,.238,n=24,b=.017,c=.835)
    basin(p,q,0,0)
    paired(p,q)


def memorial(p,q,x,y,i):
    # Low east-west covers, without invented inscriptions or modern
    # headstones. A few salvaged slabs carry a plain recessed cross.
    f=p.sub(x,y,-.012,p.rng.uniform(-2.3,2.3))
    h=.086+.031*(i%4)
    length=p.rng.uniform(1.912,2.131)
    f.slab('Blocks',0,0,h-.041,length+.149,.922,.176,.031,c=.653,chip=1.372)
    f.slab('MarbleCut' if i%3 else 'Limestone',0,0,h,length,.827,.138,.021,
           c=p.rng.uniform(.717,.852),chip=1.417,offset=True)
    if i%3!=2:
        for s in (-1,1):
            f.box('Bedrock',s*.446*length,0,h,.017,.691,.002,c=.511)
            f.box('Bedrock',0,s*.338,h,length*.897,.016,.002,c=.536)
        f.box('Rubble',-.449,0,h,.64,.041,.003,c=.625)
        f.box('Rubble',-.574,0,h,.047,.41,.004,c=.635)
    q.box('Collision',x,y,-.122,length+.127,.902,h+.106)
    for s in (-1,1):
        herbs(f,f.rng,s*.91,.453*s,-.066,'Sorrel',.764)


def oratory(p,q):
    # West approach and semi-circular east end. The little barrel-vaulted
    # chapel is a neighbourhood analogy. No dedication has been assigned.
    f,g=inset(p,q,33.699,-235.98,0,90)
    w,d=5.368,6.25
    paving(f,g,0,-d*.5,w,d+.451,'Flags',.081,.814)
    for sign in (-1,1):
        x=w*.5*sign
        a,b=inset(f,g,x,-d*.5,0,-90*sign)
        a.box('Battered',0,0,-.37,d+.469,.54,4.336,.019,c=.82)
        b.box('Collision',0,0,-.419,d+.472,.561,4.428)
        for z in (.49,2.92,3.61):
            a.box('OldBrick',0,0,z,d+.531,.641,.142,.013,c=.851,offset=True)
            a.box('PaleBrick',0,0,z+.142,d+.489,.597,.069,.009,c=.814)
        for i in range(3):
            c=a.sub((i-1)*2.031,.282)
            c.arch('PaleBrick',0,0,1.987,.779,.172,.188,c=.819,n=26)
            c.voussoirs('RedBrick',0,.073,1.987,.789,.133,.143,21,'Cream',6,c=.879)
            for s in (-1,1):
                c.box('Blocks',s*.88,.055,.446,.189,.213,1.561,.015,c=.884)
                c.box('Cream',s*.878,.049,1.878,.258,.271,.137,.013,c=.821)
            if i==1:
                c.box('Dark',0,.011,1.296,.568,.033,1.082)
                for j in range(4):c.box('Lead',(j-1.5)*.145,.049,1.261,.037,.049,1.164)
        f.box('OldBrick',sign*1.727,0,-.252,1.943,.55,4.244,.018,c=.892)
        g.box('Collision',sign*1.727,0,-.296,1.951,.56,4.291)
        f.box('OldBrick',sign*2.196,-d,-.275,1.147,.53,4.276,.013,c=.831)
        g.box('Collision',sign*2.196,-d,-.276,1.163,.55,4.287)
        f.box('Limestone',sign*.832,.188,.068,.181,.244,2.253,.013,c=.854)
        f.box('Cream',sign*1.047,.239,.029,.213,.16,2.438,.013,c=.841)
        f.box('Giallo',sign*.899,.187,2.264,.431,.411,.157,.014,c=.838)
    f.spandrel('OldBrick',0,0,2.333,.764,.546,3.985,24)
    g.spandrel('Collision',0,0,2.333,.764,.559,3.99,14)
    f.voussoirs('RedBrick',0,.329,2.333,.761,.171,.324,25,'Limestone',5)
    f.arch('Cream',0,.321,2.333,1.094,.181,.084,c=.832,n=27)
    f.arch('PaleBrick',0,-d*.5,3.34,2.404,d,.364,.812,32,rise=.957)
    g.box('Collision',0,-d*.5,3.946,5.891,d+.681,1.37)
    # Curved wall and conch at the end of the prayer space.
    f.lathe('OldBrick',0,-d,0.,[(-.44,1.601),(-.44,2.174),(3.779,2.174),(3.767,1.618),
            (2.81,1.614),(-.44,1.601)],26,c=.881,caps=False,a=180.,span=180.)
    for j in range(13):
        a=f.sub(0,-d,0,180+(j+.5)*180/13.)
        b=g.sub(0,-d,0,180+(j+.5)*180/13.)
        b.box('Collision',1.904,0,-.366,.579,.526,4.217)
        for z in (.37,1.137,1.437,2.734,3.569):
            a.box('PaleBrick',2.173,0,z,.079,.514,.127,.009,c=.848)
    f.drum('Flags',0,-d,-.151,1.91,.231,n=27,c=.779)
    g.drum('Collision',0,-d,-.157,1.913,.241,n=22)
    f.lathe('TileShade',0,-d,0,[(3.684,2.391),(3.822,2.363),(4.776,.041)],27,
            c=.754,caps=True,a=180.,span=180.)
    f.drum('Ivory',0,-d,3.501,1.74,.247,n=26)
    f.arch('OldBrick',0,-d,2.234,1.578,.541,.319,n=28,rise=1.027)
    f.box('PaleBrick',0,-d,3.624,4.58,.511,.711,.016,c=.714)
    f.box('Bedrock',0,-6.374,.083,.667,.612,1.036,.022,c=.726)
    f.slab('Proconnesian',0,-6.374,1.226,1.413,.838,.159,.022,c=.846)
    g.box('Collision',0,-6.374,0.,1.432,.842,1.224)
    cross_finial(f,0,-6.39,1.224,.697,'Bronze')
    for s in (-1,1):standard(f,g,s*1.326,-5.103,.084,0,1.037)
    hang(f,0,-3.761,4.157,2.392,'Lamp_SilverDish',2.09,1.113)
    hipped_roof(f.sub(0,-d*.5),6.071,6.99,3.963,.43,.421,.333,'TileShade',1)
    cross_finial(f,0,-2.944,5.512,1.09,'Bronze')
    lamp(f.pt(0,-4.06,2.167),'Vesper',72,587,2170)


def chapel_yard():
    p,q=point_pair('OratoryYard',0.,0.,LEVEL)
    segment(p,q,(30.,-209.643),(43.36,-209.643),h=1.638,finish='Battered',roots=True)
    segment(p,q,(43.36,-242.31),(30.,-242.31),h=1.784,finish='OldBrick',roots=True)
    for y1,y2 in [(-209.643,-220.237),(-224.201,-242.31)]:
        segment(p,q,(43.36,y2),(43.36,y1),h=1.24,finish='Battered',top=False)
    for s in (-1,1):
        y=-222.191+1.967*s
        p.box('OldBrick',43.36,y,-.266,.634,.631,2.418,.024,c=.793,chip=.874)
        p.slab('Limestone',43.36,y,2.32,.773,.773,.198,.023,c=.834)
        q.box('Collision',43.36,y,-.334,.637,.64,2.58)
        tree(p,'Spire',41.697,-222.191+3.76*s,-.043,43*s,1.15,proxy=q)
    p.slab('Dust',36.794,-225.891,-.014,13.041,32.333,.073,c=.826)
    p.slab('Steps',37.844,-222.19,.008,11.869,2.113,.117,.018,c=.74)
    p.slab('Steps',32.21,-229.187,.012,1.916,15.901,.126,.017,c=.767)
    for j,y in enumerate([-212.61,-214.641,-217.402,-219.531,-225.754,-228.295,-230.631]):
        for i,x in enumerate([35.326,39.116]):
            if (i,j) in ((0,0),(1,2),(0,5)):continue
            memorial(p,q,x+.187*(j%2),y+.239*i,i+2*j)
    tree(p,'Shade',34.231,-211.934,-.019,21,1.089,proxy=q)
    tree(p,'Orchard',34.771,-228.192,-.031,31,.824,proxy=q)
    for i in range(6):
        roots(p,41.971,-211.581-i*1.216,1.571,.543,-.057,6)
    oratory(p,q)
    paired(p,q)

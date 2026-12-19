"""The writing bench in the south-west hall.
A creative use of the room. Equipment after Cleveland 1942.1511–1512,
proportions and construction adapted for the game in metres.
"""
from baptism import *
from house import drape
from transfer import inject
from PIL import Image

def books():
    path=ART/'Reference'/'Cleveland'
    records=json.loads((path/'manifest.txt').read_text('utf8'))
    for rec,key in zip(records,['LeafLuke','LeafMatthew','LeafMark']):
        im=path/rec['image']
        assert rec['license']=='CC0' and digest(im.read_bytes())==rec['sha256']
        if not (TEXTURES/(key+'_C.png')).exists():
            # A power of two for mip streaming. The original page ratio is
            # recovered on the mesh. No text or artwork has been redrawn.
            inject(key+'_C',Image.open(im).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS))
        finish(key,[.992,.977,.951],.62,.023,colorMap=key+'_C')
    clone('Bark','OldDoor',[.357,.261,.238],rough=.895)
    clone('BlackInk','Glaze',[.036,.018,.027],rough=.925)
    clone('OchreInk','Glaze',[1.46,.114,.054],rough=.976)
    clone('LeatherRed','Pottery',[.391,.239,.167],rough=.803,fine=True)
    clone('LeatherUmber','Pottery',[.214,.247,.213],rough=.927,fine=True)
    clone('Uncut','MarbleCut',[1.,.811,.585],rough=1.719)
    clone('Bone','MarbleCut',[1.047,.941,.734],rough=.968)
    for j in range(3):closed_book(j)
    manuscript()
    scholar_chair()
    ink_case()
    desk()
    satchel()
def closed_book(k=0):
    # In plan front edges run along X and spine along the negative-X side.
    p=Frame(Piece('Binding'+str(k),df=False))
    rng=p.rng
    leather=['LeatherRed','LeatherUmber','Shutter'][k]
    dx,dy,h=[(.241,.287,.087),(.228,.294,.061),(.184,.237,.089)][k]
    for z in [0,h-.01]:p.box(leather,0,0,z,dx,dy,.01,.0031,c=.938,chip=.71)
    p.box('Uncut',-.002,0,.009,dx-.011,dy-.012,h-.018,.005,c=.836)
    p.box(leather,-dx*.5,0,.003,.023,dy-.003,h-.005,.009,c=.842)
    for z in np.linspace(.012,h-.014,18):
        p.box('Vellum',-.001,0,z,dx-rng.uniform(.007,.014),dy-rng.uniform(.009,.016),.0014,.0004,c=rng.uniform(.53,.874))
    for s in [-1,1]:
        for i in range(2):
            y=s*(dy*.5-.023-i*.018)
            p.box('LeatherUmber',-dx*.499,y,.002,.032,.004,h-.005,.0018,c=.82)
        for t in [-1,1]:
            x=s*(dx*.5-.019);y=t*(dy*.5-.019)
            if k==2:continue
            p.box('Bronze',x,y,h-.001,.029,.029,.0024,.001,c=.793)
            p.round('BronzeEdge',x,y,h,.0056,.0054,n=10,c=.773)
        p.box(leather,dx*.413,s*.059,h-.001,.052,.018,.002,.0007,c=.721)
        p.box(leather,dx*.505,s*.059,.002,.007,.018,h,.0014,c=.672)
        p.box('Bronze',dx*.499,s*.059,.025,.015,.023,.024,.0014,c=.851)
    if k!=1:
        for a in [0,90]:
            f=p.sub(a=a)
            f.box('Bronze',0,0,h-.001,.017,.127,.004,.001,c=.92)
            for s in [1,-1]:
                f.sub(0,.06*s,h,45).box('BronzeEdge',0,0,.001,.022,.022,.003,.001)
        p.drum('BronzeEdge',0,0,h,.027,.008,15,b=.003)
        p.round('Verde' if k else 'Porphyry',0,0,h+.006,.016,.006,n=13)
    p.mesh.save(False)
def leaf(p,m,x,y,z,w=.225,d=.28,side=1,angle=0.,bend=.017):
    # A leaf curves into the gutter, with a lightly rippled fore edge.
    a=p.sub(x,y,z)
    l,t,r,b={'LeafMark':(.021,.03,.954,.97),'LeafLuke':(.05,.022,.893,.974),'LeafMatthew':(.036,.03,.937,.971)}.get(m,(0,0,1,1))
    def pos(u,v):
        f=u if side>0 else (1-u)
        h=sin(pi*f)**.72*bend-.003*(1-f)**3+.002*sin(18*v+2*u)*f*f
        Y=v*d
        return (w*(u-.5),Y*cos(angle)+h*sin(angle),h*cos(angle)-Y*sin(angle))
    for i in range(19):
        for j in range(13):
            uv=[(x/19,y/13) for x,y in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            pp=[pos(u,v) for u,v in uv]
            a.face(m,pp,c=.966,uv=[(l+(r-l)*u,t+(b-t)*v) for u,v in uv])
            # Vellum is a two-sided woven material. Keep it off the face
            # of the sheet, including at grazing angles to the desk.
            a.face('Uncut',[(x,y-.00168*sin(angle),z-.00168*cos(angle)) for x,y,z in pp[::-1]],c=.769)
    for j in range(13):
        u=1 if side>0 else 0
        a.rod('Uncut',pos(u,j/13),pos(u,(j+1)/13),.00064,n=4)
def manuscript():
    p=Frame(Piece('Manuscript',df=False))
    # A folding wooden reading stand. Front apron on local +Y.
    t=radians(46)
    def point(x,y,h):return x,-.139+cos(t)*y+sin(t)*h,.315-sin(t)*y+cos(t)*h
    for j in range(6):
        x=(j-2.5)*.089
        p.beam('Cedar',point(x,-.021,-.012),point(x,.331,-.012),.087,.025,.698+.042*(j%3))
    for s in [-1,1]:
        x=.199*s
        p.box('Wood',x,-.021,0,.043,.27,.021,.004,c=.853,grain=2)
        p.beam('Cedar',(x,-.129,.016),point(x,.039,-.02),.032,.029)
        p.beam('Cedar',(x,.091,.016),point(x,.291,-.019),.026,.024)
        p.rod('Bronze',(x-.021,-.113,.254),(x+.021,-.113,.254),.006,n=7)
        p.box('Wood',x,.09,.013,.044,.034,.062,.003,c=.758)
    for h in [.0,.037]:
        p.beam('Cedar',point(-.278,.318,h),point(.278,.318,h),.039,.045)
    p.beam('Bronze',point(-.271,.345,.061),point(.271,.345,.061),.008,.015)
    # Backboards and quires touch the stand. The open page is mapped to the
    # sheet on the right and the verso rests in the left cradle.
    for s in [-1,1]:
        u=.117*s
        p.beam('LeatherUmber',point(u,.005,.007),point(u,.294,.007),.231,.015)
        p.beam('Uncut',point(u,.008,.029),point(u,.293,.029),.221,.033,.771)
        for j in range(7):
            h=.017+.004*j
            p.rod('Vellum',point(s*(.226+p.rng.uniform(.0002,.002)),.009,h),point(s*.227,.29,h),.0011,c=.75,n=4)
        W=.226
        leaf(p,'LeafMark' if s==1 else 'Uncut',*point(u,.009,.052),W,.286,s,t,.024)
    p.rod('Cinnabar',point(0,.007,.071),point(0,.149,.054),.004,n=5)
    p.rod('Cinnabar',point(0,.149,.054),point(-.032,.317,.071),.003,n=5)
    for j in range(7):
        p.rod('Cinnabar',point(-.032,.317,.071),point(-.032+.003*(j-3),.355,.071),.00097,n=4)
    p.mesh.save(False)
def scholar_chair():
    p=Frame(Piece('ClerksSeat',df=False))
    for s,t in product([-1,1],repeat=2):
        x,y=s*.269,t*.226
        h=1.117 if t<0 else .713
        p.lathe('Cedar',x,y,0,[(0,.035),(.044,.034),(.053,.023),(.371,.024),(.396,.033),(h-.123,.034),(h-.105,.026),(h-.084,.031),(h-.044,.023),(h-.033,.029),(h-.012,.018)],12,c=.721)
        p.round('Bronze',x,y,h-.016,.027,.039,n=11,c=.879)
        for z in [.065,.302,.373,h-.095]:p.ring('Bronze',x,y,z,.026,.006,12,6)
    for s in [-1,1]:
        p.box('Wood',.269*s,0,.591,.055,.478,.093,.007,c=.85,grain=2)
        p.box('Cedar',.269*s,0,.133,.041,.481,.043,.005,c=.753,grain=2)
        p.box('Cedar',0,.226*s,.212,.547,.041,.037,.007,c=.799,grain=1)
        for j in range(4):
            p.rod('Cedar',(.266*s,.102*(j-1.5),.414),(.266*s,.102*(j-1.5),.61),.016,n=9,end=.713)
    p.box('Cedar',0,0,.386,.556,.468,.055,.008,c=.797,grain=1)
    p.box('Wood',0,-.227,.574,.546,.048,.417,.012,c=.917)
    p.box('Cedar',0,-.227,.948,.573,.079,.058,.004,c=.778,grain=1)
    p.box('Cinnabar',0,-.203,.61,.472,.021,.304,.009,c=.901)
    p.box('Mulberry',0,0,.435,.491,.46,.081,.034,c=.973)
    for s in [-1,1]:
        p.box('Saffron',s*.226,-.186,.61,.012,.009,.301,.003)
        p.box('Saffron',0,-.186,.762+s*.143,.449,.012,.013,.003)
    for j in range(6):p.round('Bronze',.083*(j-2.5),-.229,1.,.011,.031,9,c=.901)
    p.mesh.save(False)
def ink_case():
    p=Frame(Piece('WritingKit',df=False))
    p.box('Bark',0,0,0,.32,.142,.018,.005,c=.847,grain=1)
    for s in [-1,1]:
        p.box('Cedar',0,s*.064,.015,.322,.016,.056,.004,c=.643,grain=1)
        p.box('Cedar',s*.154,0,.015,.008,.142,.056,.002,c=.691,grain=2)
        p.box('BronzeEdge',0,s*.064,.069,.319,.016,.002,.0006,c=.861)
        x=-.081*s
        p.lathe('Bronze',x,0,.013,[(0,.024),(.039,.041),(.062,.039),(.068,.024),(.078,.027),(.083,.025),(.082,.021),(.073,.02),(.064,.019)],16,c=.89)
        p.drum('BlackInk' if s==1 else 'OchreInk',x,0,.071,.022,.012,n=14,b=.0016)
    for j in range(5):
        x,y=p.rng.uniform(-.025,.025),p.rng.uniform(-.036,.033)
        tip=x+p.rng.uniform(-.062,.067),y+p.rng.uniform(-.104,.02),p.rng.uniform(.18,.258)
        p.rod('Pine',(x,y,.016),tip,.0048,c=.852,n=6,end=.781)
        p.rod('BlackInk',tip,plus(tip,(.002,-.002,.021)),.004,n=7,end=.083)
    p.mesh.save(False)
def desk():
    p=Frame(Piece('ReadingTable',df=False))
    p.box('Bark',0,0,.046,1.074,.591,.74,.009,c=.891,grain=1)
    for s,t in product([-1,1],repeat=2):
        p.box('Cedar',.499*s,.27*t,0,.071,.071,.841,.011,c=.79,grain=3)
        p.box('Bronze',.499*s,.271*t,.052,.073,.073,.029,.004,c=.947)
        p.box('BronzeEdge',.499*s,.271*t,.798,.073,.074,.017,.004,c=.794)
    for t in [-1,1]:
        a=p.sub(0,t*.304,0,0 if t==1 else 180)
        for s in [-1,1]:
            x=.231*s
            a.box('Cedar',x,0,.133,.451,.036,.603,.006,c=.798,grain=3)
            a.box('Bark',x,.011,.178,.364,.018,.506,.006,c=.69,grain=3)
            a.box('Wood',x,.014,.208,.298,.019,.453,.006,c=.59,grain=3)
            for k in [-1,1]:
                a.box('Pine',x+k*.167,.022,.19,.011,.012,.491,.002,c=.869)
                a.box('Pine',x,.022,.432+.245*k,.343,.012,.011,.002,c=.869)
                a.box('Bronze',x+.173*s,.031,.411+.21*k,.114,.014,.033,.004,c=.886)
            a.drum('Bronze',x-s*.151,.054,.434,.012,.083,n=8)
            a.rod('BronzeEdge',(x-s*.151,.019,.483),(x-s*.151,.078,.483),.012,n=9)
            for k in range(13):
                def pin(k):return x-s*.151+.039*cos(tau*k/13),.064,.448+.039*sin(tau*k/13)
                a.rod('BronzeEdge',pin(k),pin(k+1),.004,n=6)
        a.box('Cedar',0,.002,.748,1.097,.076,.089,.008,c=.818,grain=1)
    for j in range(4):
        p.box('Wood',0,.177*(j-1.5),.821,1.178,.176,.051,.004,c=.794,grain=1,chip=.782,offset=True)
    p.mesh.save(False)
def satchel():
    p=Frame(Piece('WritingBag',df=False))
    p.box('LeatherRed',0,0,.003,.334,.218,.226,.069,c=.903,chip=.857)
    p.box('LeatherUmber',0,.061,.121,.359,.128,.113,.038,c=.871)
    for s in [-1,1]:
        x=.111*s
        p.box('Bark',x,0,.187,.031,.228,.055,.009,c=.821)
        p.box('Bark',x,.124,.031,.032,.023,.204,.009,c=.817)
        p.box('BronzeEdge',x,.137,.089,.044,.006,.035,.002,c=.819)
    for j in range(21):
        def pos(j):
            t=j*pi/21
            return .168*cos(t),.208*sin(t),.166-.149*sin(t)
        p.beam('LeatherUmber',pos(j),pos(j+1),.019,.014,.891)
    p.mesh.save(False)

def implements(p,x,y,z,turn=0):
    a=p.sub(x,y,z,turn)
    # Two hinging legs of the measuring dividers, a bone handled knife
    # and a reed pen. Ink in the paired wells picks up the lamp above.
    for sign in (-1,1):
        a.rod('Iron',(-.051,0,.007),(.063,.028*sign,.006),.0056,c=.84,n=7,end=.316)
        a.rod('Pewter',(.055,.026*sign,.007),(.083,.033*sign,.003),.0026,c=.932,n=6,end=.047)
    a.drum('Bronze',-.051,0,.001,.009,.014,13,b=.002)
    a.drum('Pewter',-.051,0,.013,.004,.0031,10,b=.001)
    f=a.sub(-.016,.067,.0,-5.)
    f.rod('Bone',(-.078,0,.009),(-.009,0,.009),.009,n=11,end=.77)
    f.rod('Bronze',(-.008,0,.009),(.0,0,.009),.008,n=9)
    f.floorpoly('Silver',[(-.005,-.005),(.016,-.009),(.055,-.008),(.086,-.005),(.063,.003),(.05,.005),(.002,.006)],.008,.004,c=.958)
    f=a.sub(.047,-.062,0,8)
    f.rod('Pine',(-.102,0,.005),(.081,0,.005),.005,c=.867,n=7,end=.897)
    f.rod('BlackInk',(.081,0,.005),(.094,0,.003),.005,n=7,end=.164)
def scribe(p,q,x,y,a,kind,z=.0):
    f,g=inset(p,q,x,y,z,a)
    f.instance('ReadingTable')
    g.box('Collision',0,0,-.061,1.156,.682,.935)
    a=f.sub(z=.874)
    if kind==0:
        a.instance('Manuscript',-.167,-.067,0,4.,1.079,limit=38.)
        a.instance('WritingKit',.326,-.111,.0,-11,limit=26.)
        implements(a,.312,.146,.0,13.)
        a.instance('Flask',-.47,-.243,-.006,k=.587,limit=42.)
        a.instance('Bowl',.487,.198,.0,k=.413,limit=33.)
    elif kind==1:
        leaf(a,'LeafLuke',-.017,-.183,.009,.251,.306,bend=.009)
        a.instance('WritingKit',-.371,-.108,.0,9.,limit=28.)
        a.instance('Pitcher',-.42,.226,0,k=.71,limit=36.)
        implements(a,-.228,.172,.0,26)
        for j,(k,lev) in enumerate([(1,0),(2,.061),(0,.154)]):
            a.instance('Binding'+str(k),.341,-.043,lev,-31.+j*6,limit=48.)
    else:
        a.instance('Binding2',-.415,-.074,0.,17.,limit=49.)
        a.instance('Binding1',-.392,-.079,.09,6.,limit=49.)
        leaf(a,'LeafMatthew',-.036,-.161,.007,.248,.289,angle=0,bend=.012)
        a.instance('WritingKit',.362,-.178,0.,11.,limit=28.)
        implements(a,.292,.118,.001,19.)
        a.rod('Bone',(-.5,.234,.009),(-.189,.229,.009),.009,c=.93,n=11)
    # Leave the reading side open to the visitor.
    cx,cy,turn=[(-.982,.561,197),(.879,.639,149),(-.947,.619,226)][kind]
    f.instance('ClerksSeat',cx,cy,0.,turn,1.,75.)
    g.sub(cx,cy,0,turn).box('Collision',0.,0.,-.031,.582,.526,.823)
    if kind==1:f.instance('WritingBag',cx,cy,.518,-44,limit=35.)
    elif kind==2:f.instance('WritingBag',cx,.038,.014,-79,limit=35.)
def chest(p,q,x,y,a=0.,high=.672):
    f,g=inset(p,q,x,y,0.,a)
    f.box('Bark',0,0,.032,1.282,.594,high-.039,.019,c=.891,grain=2,chip=.967)
    for s in [-1,1]:
        for i in range(4):
            u=(i-1.5)*.152
            f.box('Cedar',s*.633,u,.081,.041,.148,high-.12,.004,c=.664+.011*i,grain=3)
        for i in [-1,1]:
            f.box('Iron',.57*s,.242*i,0,.093,.092,.071,.01,c=.754)
            f.box('Iron',.566*s,.302*i,.079,.053,.022,high-.131,.009,c=.838)
            for j in range(6):
                f.rod('Bronze',(.566*s,.299*i,.132+j*.088),(.566*s,.32*i,.132+j*.088),.009,n=9)
    f.box('Wood',0,0,high-.034,1.367,.674,.081,.009,c=.829,grain=1)
    f.instance('RingPull',0,.308,high-.047,limit=34.)
    g.box('Collision',0,0,-.046,1.314,.624,high+.069)
    f.instance('Binding0',.282,0,high+.047,-17,limit=48.)
    f.instance('Binding1',.269,0,high+.148,21,limit=48.)
    f.instance('WritingBag',-.299,0,high+.049,-13,limit=42.)
def barrel(p,w,d,z,rise,stone='Milk',n=48):
    # Plan width in X and length in Y. The barrel faces the room below.
    def point(t,side):
        return (w*.5*cos(t),side*d*.5,z+rise*sin(t))
    for j in range(n):
        a=j*pi/n;b=(j+1)*pi/n
        ps=[(a,-1),(b,-1),(b,1),(a,1)]
        uv=[(t*w*.5/matfactors(stone)[0],s*d*.5/matfactors(stone)[1]) for t,s in ps]
        ns=[unit((-rise*cos(t),0.,-w*.5*sin(t))) for t,s in ps]
        p.face(stone,[point(t,s) for t,s in ps],.918,uv,ns)
def audience_floor(p,q):
    # A lozenge and two circular fields under the groins. Inset strips in
    # alternating red and white marbles give direction to the entrance.
    p.slab('Black',0,0,-.053,10.179,20.197,.161,.011,c=.701)
    q.slab('Collision',0,0,.014,10.308,20.193,.276)
    for i in range(7):
        x=(i-3)*1.457
        for j in range(12):
            y=(j-5.5)*1.686
            p.slab('Proconnesian' if (i*2+j)%11 else 'Chalk',x,y,.002,1.447,1.675,.21,.008,c=p.rng.uniform(.679,.879),chip=.81,offset=True)
    for s in [-1,1]:
        p.slab('Black',3.069*s,0,.009,.568,20.045,.169,.008,c=.914)
        p.slab('RedMarble',3.069*s,0,.013,.427,20.028,.187,.004,c=.911)
        for t in [-1,1]:p.slab('Cipollino',(3.069+.279*t)*s,0,.018,.122,20.034,.141,.004,c=.911)
        for j in range(30):
            f=p.sub(3.069*s,(j-14.5)*.663,.018,45)
            f.slab('Giallo',0,0,.0,.192,.192,.011,.002,c=.841)
        for k,m in enumerate(['Black','RedMarble','Chalk','Porphyry']):
            p.drum(m,0.,7.294*s,.004*k,1.263-.092*k,.008,n=41,b=.002,c=.824)
        p.drum('Cipollino',0.,7.294*s,.016,.643,.01,39,b=.002,c=.944)
    # Interlaced opus sectile built from individual stone inserts.
    for k,m in enumerate(['Cipollino','Verde','Chalk','Giallo','Black','RedMarble']):
        p.drum(m,0,0,.006*k,2.314-.114*k,.008,n=73,c=.874)
    accent=['Chalk','Giallo','Verde','Porphyry']
    for j in range(24):
        f=p.sub(a=j*15.)
        f.floorpoly(accent[(j+1)%4],[(-.256,2.043),(.249,2.043),(0,2.244)],.033,.013,c=.863)
        if j%2:continue
        for u,m in enumerate(['Black','Giallo','Chalk']):
            f.floorpoly(m,[(0,.172+u*.123),(.392-u*.067,.982),(0,1.648-u*.143),(-.39+u*.064,.982)],.043+.004*u,.017,c=.899)
    for k,m in enumerate(['Cipollino','Black','Giallo','Porphyry']):
        p.drum(m,0,0,.041+k*.004,.633-.076*k,.016,n=43,b=.003,c=.826)

def hall_sides(p,q):
    # A conjectural use of the c.10 x 20 m Great Hall in 1150. The east
    # openings, triple northern arcade, three vaulted compartments and order
    # are based on Fig. 3 in BBBS 2011. The furniture is an analogy.
    spring=6.931
    for s in [-1,1]:
        f,g=inset(p,q,5.512*s,0,0,-s*90.)
        # Full-length collision is credible at sill height. No top-floor
        # visitor openings in this room. Solid flank below each leaded light.
        g.box('Collision',0,0,-.667,21.87,1.104,11.367)
        f.box('Blocks',0,.052,-.612,21.807,1.167,1.671,.029,c=.827)
        f.box('Chalk',0,.099,1.014,21.819,1.312,.177,.022,c=.917,chip=.846)
        f.box('Cipollino',0,.113,1.167,21.826,1.182,.071,.004,c=.834)
        for j in [-1,0,1]:
            length=9.786 if j==0 else 6.074
            dx=j*7.913
            a=f.sub(dx)
            b=a.sub(0,-.511,0,180.)
            width=1.482
            middle=j==0
            count=3 if middle else 1
            step=2.459
            z=1.723 if middle and s>0 else 3.836
            h=3.948 if middle and s>0 else 1.884
            a.box('OldBrick',0,0,1.164,length+.011,1.04,z-1.123,c=.862)
            revet(b,length-.353,z+.045,'Chalk','Cipollino',seed=22+6*s+j)
            side=(length-step*(count-1)-width)*.5
            for k in range(count+1):
                edge=k==0 or k==count
                u=(length-side)*.5*(1 if k else -1) if edge else (k-count*.5)*step
                w=side if edge else step-width
                a.box('OldBrick',u,0,z,w+.021,1.049,10.51-z,c=.877)
                a.box('Ivory',u,-.51,z-.057,w+.01,.084,spring-z+.17,.017,c=.89)
                for i in range(7):
                    z1=2.136+1.144*i
                    a.box('Limestone',u,.511,z1,w+.017,.187,.136,.014,c=.892,chip=.667)
                if w>1.653:panel(b,-u,.071,z+.11,w-.126,6.411-z,'Chalk','Black','Cipollino')
                elif w>.753:rosette(b,-u,.061,max(z+.661,4.277),.32,'Porphyry','Verde')
            for i in range(count):
                u=(i+.5-count*.5)*step
                c=a.sub(u,0.)
                real_window(c,width,1.067,z,h,width*.5,1,'OldBrick','MarbleCut',10.555,dense=False)
                for t in [-1,1]:
                    c.voussoirs('RedBrick' if t==1 else 'Pavonazzetto',0,.531*t,z+h,width*.5+.047,.219,.297,23,'Chalk',4)
                    c.box('Cipollino',0,.521*t,z-.31,width+.351,.418,.144,.014,c=.891,chip=.52)
                    for k in [-1,1]:
                        c.box('Chalk',k*(width*.5+.153),.532*t,z,.182,.176,h+.027,.012,c=.836)
                        c.box('Giallo',k*(width*.5+.149),.542*t,z+h-.114,.279,.261,.143,.014,c=.921)
            bands(b,length,6.651,.023,.41,1.117)
            festoon(b,length,6.213,'GreenSmalt',.834)
            bands(a,length,9.816,.547,.481,1.037)
            if middle:
                # A gently framed tympanum above the central windows.
                a.arch('Cream',0,.556,spring,4.438,.233,.361,n=46,rise=2.751)
                a.voussoirs('RedBrick',0,.611,spring,4.491,.215,.281,43,'MarbleCut',5,rise=2.759)
                rosette(b,0,.063,8.288,1.086,'RedMarble','Cipollino')
                for v in [-1,1]:rosette(b,2.452*v,.075,7.916,.538,'Gilt','Verde')
            a.mesh.flush()
        decorated_rim(f.sub(y=.554),22.097,10.119,1.097)
        for j in (-1,1):
            a=f.sub(4.934*j,.524)
            a.box('OldBrick',0,0,-.341,.989,.783,10.701,.022,c=.832)
            a.box('Blocks',0,.031,-.216,1.133,.91,1.394,.037,c=.91)
            for dz in [1.078,3.172,5.153,7.994,9.616]:a.box('Cream',0,.054,dz,1.144,.914,.199,.017,c=.843)
            g.box('Collision',4.934*j,.516,-.19,1.092,.911,10.336)
            b=f.sub(4.934*j,-.836,0,180.)
            b.box('Cipollino',0,0,-.249,.902,.787,spring+.24,.029,c=.901)
            b.box('Verde',0,.347,.591,.661,.181,spring-.829,.012,c=.879)
            b.box('Proconnesian',0,.076,.059,1.123,.967,.513,.019,c=.837,chip=.849)
            b.box('Black',0,.081,.511,1.177,.964,.126,.013,c=.829)
            bands(b,1.216,spring-.529,.124,1.176,1.424)
            g.box('Collision',4.934*j,-.918,-.233,1.159,1.017,spring+.366)
def three_arch(p,q):
    # The triple opening in the earlier fabric was subsequently altered.
    # We keep the two flanking spans walled up on both sides.
    for k in [-1,0,1]:
        f=p.sub(3.179*k)
        f.spandrel('Ivory',0,0,4.123,1.611,.873,10.602,n=32)
        for s in [-1,1]:
            a=f.sub(0,.437*s,0,0 if s>0 else 180)
            a.arch('Black',0,.082,4.123,1.373,.332,.593,n=31)
            a.voussoirs('Chalk',0,.118,4.123,1.411,.364,.502,29,'Cipollino',4,gap=.013)
        if k:
            f.box('OldBrick',0,.024,-.277,3.201,.474,4.514,c=.854)
            f.profile('Ivory',[(1.611,4.002)]+[(1.62*cos(i*pi/23),4.12+1.62*sin(i*pi/23)) for i in range(24)]+[(-1.617,4.002)],0,.409,c=.926)
            revet(f.sub(y=.244),2.78,4.231,'Chalk','Cipollino',seed=6+k)
            revet(f.sub(y=-.197,a=180),2.78,3.726,'Cipollino','Chalk',seed=9+k)
            rosette(f,0,.238,4.886,.57,'Gilt','Porphyry')
            q.box('Collision',3.179*k,0,-.184,3.176,.63,6.019)
    for j in range(4):
        x=(j-1.5)*3.179-(.473 if j==3 else -.473 if j==0 else 0.)
        # Keep the revetted wall and both masonry piers behind the shafts.
        p.instance('CourtLight',x,.903,0,k=(.882,.882,4.139/6.362))
        p.box('Chalk',x,.672,4.093,.963,1.394,.187,.023,c=.881)
        supports(q,x,.903,0,.326,4.161)
        if j in [0,3]:
            p.box('OldBrick',copysign(5.322,x),0,-.427,1.256,.847,10.993,c=.833)
            q.box('Collision',copysign(5.322,x),0,-.427,1.241,.818,10.993)
    b=p.sub(0,.458)
    festoon(b,10.143,6.148,'BlueSmalt',1.017)
    bands(b,10.113,6.691,0,.46,1.211)
    rosette(b,0,.135,8.257,1.018,'Gilt','Verde')
    for i in [-1,1]:
        rosette(b,i*2.166,.113,8.026,.573,'Gilt','Cipollino')
        standard(p,q,2.319*i,1.013,.015,54*i,.784)
    # A short antechamber abuts the existing outer vestibule.
    a=p.sub(0,-1.224)
    a.slab('MarbleCut',0,0,.012,11.066,2.173,.223,.011,c=.89)
    q.slab('Collision',0,-1.224,.015,10.977,2.534,.311)
    a.box('OldBrick',0,-.09,6.552,12.114,2.181,3.114,.017,c=.874)
    a.arch('Milk',0,0,5.349,5.014,2.618,.671,n=32,rise=1.542)
    for t in [-1,1]:
        a.box('PaleBrick',t*5.393,-.021,-.561,.988,2.119,7.64,.012,c=.841)
        q.box('Collision',t*5.357,-1.112,-.411,1.,2.469,7.542)
        a.box('Limestone',t*5.421,-.026,6.213,1.164,2.171,.329,.019,c=.901)
def hall_roof(p):
    spring=6.931
    vault(p,10.091,10.,spring,3.178,'GoldVault','Giallo',27)
    for s in [-1,1]:
        a=p.sub(0,s*4.937)
        a.spandrel('Ivory',0,0,spring,4.221,1.039,10.662,n=33,rise=3.097)
        a.arch('Chalk',0,0,spring,4.109,1.189,.541,n=39,rise=3.012)
        for t in [-1,1]:
            a.arch('Giallo',0,t*.574,spring,4.061,.077,.463,n=39,rise=3.007)
            a.arch('RedMarble',0,t*.587,spring,4.138,.078,.278,n=39,rise=3.093)
        barrel(a.sub(0,2.642*s),10.016,5.467,spring,2.56,'Milk')
        a.arch('GoldVault',0,2.718*s,spring,4.964,.316,.176,n=42,rise=2.554)
        hang(a,0,2.36*s,9.538,3.738,'Lamp_SilverDish',1.996,1.31)
        lamp(a.pt(0,.139*s,6.017),'SkyFill',123.,762,4931)
    wreath(p.sub(z=10.196),1.138)
    hang(p,0,0,10.094,4.019,'Polykandelon_Disc',1.287,1.344)
    p.box('OldBrick',0,0,10.194,11.962,21.712,.528,.017,c=.734)
    hipped_roof(p.sub(a=90),22.058,12.037,10.714,.522,.319,.447,'TileShade',1)
def secretariat():
    books()
    p,q=point_pair('HallOfLetters',-52.368,47.806,-.009)
    audience_floor(p,q);hall_sides(p,q)
    a,b=inset(p,q,0,10.398)
    archway(a,b,12.051,3.697,10.54,.851,True,True,'LettersEntrance','PaleBrick')
    decorated_rim(a.sub(y=.482),12.238,10.129)
    # Lintel and medallion at the blind tympanum on the inside.
    a=a.sub(0,-.47,0,180)
    festoon(a,10.131,6.149,'BlueSmalt',.928)
    bands(a,10.137,6.632,.071,.442,1.069)
    rosette(a,0,.097,8.139,.941,'Verde','Giallo')
    for s in [-1,1]:
        drape(a,3.293*s,.186,5.664,1.564,2.968,'Indigo',1)
        standard(p,q,2.732*s,9.094,.004,31*s,.792)
        sitting(p,q,4.106*s,7.529,.003,90*s)
        sitting(p,q,4.128*s,-7.613,.003,90*s)
        pots(p,4.184*s,-6.059,.007,0,'Nettle',.874,int(s+2))
        pots(p,4.062*s,6.113,.007,1,'Fern',1.167,int(s+6))
    a,b=inset(p,q,0,-10.307)
    three_arch(a,b);hall_roof(p)
    # Interior work corners. The open aisle remains wide enough to see from
    # the entrance to the church. Tall lamps are held back from the books.
    scribe(p,q,4.129,-.351,90.,0,.011)
    scribe(p,q,-4.134,-2.461,-90.,1,.011)
    scribe(p,q,-4.118,2.119,-90.,2,.011)
    chest(p,q,4.135,-2.672,90.)
    chest(p,q,3.949,2.412,90.)
    for side in [-1,1]:
        hang(p,3.359*side,.935,9.561,2.621,'Lamp_GlassSingle',.718,1.14)
    paired(p,q)

def letter_walks():
    inspection('Letters',[
        stop('Portal',-53.944,65.249,-.315,12,-82,1.85),
        stop('Court',-63.958,57.724,.001,21,-48,1.472),
        stop('Pen',-55.737,49.902,.004,-39,177,1.535),
        stop('Luke',-55.675,45.359,.007,-43,-181,1.648),
        stop('Desk',-50.611,46.873,.006,-14,20,1.539),
        stop('Script',-49.071,47.447,.007,-39,4,1.611),
        stop('Greek',-49.138,47.329,.007,-34,-3,1.746)+[38.],
        stop('Chest',-49.403,44.424,.003,-32,33,1.585),
        stop('Seat',-49.923,48.904,.012,-34,-61,1.592),
        stop('Arcade',-51.997,42.391,.007,14,-93,1.49),
        stop('Threshold',-52.336,36.429,.008,9,89,1.439),
        stop('Marbles',-53.743,44.357,.006,-8,59,1.473),
        stop('Vault',-52.383,47.826,.05,67,-1,1.446),
        stop('Window',-54.081,48.806,.036,15,-13,1.427),
        stop('Lamps',-50.611,46.873,.006,-14,20,3.585,True,True)])
    inspection('Copyist',[
        stop('Arch',-61.359,78.171,-.319,9,-88,2.096),
        stop('Gate',-61.378,63.29,-.315,15,-23,1.371,False),
        stop('_Station',-52.411,62.888,-.315,0,-90,.063,False),
        stop('Door',-52.368,59.696,-.161,5,-90,1.394,False),
        stop('West',-52.371,54.488,.003,3,-90,1.411,False),
        stop('Seats',-52.284,50.289,.009,2,-21,1.375,False),
        stop('Table',-49.278,47.442,.003,-31,1,1.363,False),
        stop('Cross',-51.683,47.038,.066,2,-149,1.414,False),
        stop('Ink',-54.993,45.356,.004,-22,179,1.383,False),
        stop('Windows',-52.314,42.196,.004,13,-83,1.35,False),
        stop('Sides',-52.371,36.766,.003,1,-85,1.383,False),
        stop('Church',-52.41,27.682,.0,11,-93,1.384,False),
        stop('Hall',-52.382,12.264,.0,8,-88,1.428,False)])

"""Secular lighting in the square, gate, offices and imperial court.

Original metalwork. Lamps sit in rings by their rims, with a wick above the
oil. The suspension, frame, glass, oil and flame form one reusable mesh.
Each light source belongs to a complete fitting, never to each flame.
"""
from mason import *

def materials():
    finish('CourtWick',0xffebbc,.541,glow=[13.44,6.65,1.64])
    finish('OilInAmber',0xf1ba6d,.281,.091,glow=[1.66,.534,.079])
    finish('OilInJade',0xbadaab,.241,.078,glow=[.811,.796,.364])
    finish('RainCopper',0xbe8652,.413,.787)
    finish('GreenCopper',0x659277,.494,.733)
    finish('TinnedRim',0xe0cd9d,.323,.824)

def cup(p,hue='OilInAmber'):
    # Deep glass stem below a flared shoulder. Thicker at the lip.
    p.lathe(hue,0,0,0,[(-.124,.011),(-.106,.028),(-.071,.031),(-.05,.057),
            (-.021,.073),(.017,.077),(.032,.086),(.038,.082)],14)
    for z,r in [(-.087,.031),(-.003,.078),(.03,.087)]:
        p.ring('Bronze',0,0,z,r,.007,14,5)
    p.drum('OilInAmber',0,0,.036,.066,.005,n=13)
    p.drum('Dark',0,0,.036,.007,.03,n=6)
    p.lathe('CourtWick',0,0,.051,[(0,.008),(.021,.019),(.039,.014),(.077,.001)],9)

def eye(p,x,y,z,r,t,metal='Bronze'):
    p.arch(metal,x,y,z,r-t,t*1.67,t*1.82,n=14,span=360)

def stem(p,r,h,j,tilt=0):
    f=p.sub(a=tilt)
    a=(r,0,j)
    b=(.025,0,h-.016)
    f.rod('Bronze',a,b,.009,n=6)
    for k in range(1,5):
        t=k/5.
        x,y,z=blend(a,b,t)
        f.round('TinnedRim',x,y,z-.012,.017,.029,n=7)
    eye(f,r,0,j-.021,.036,.008)

def beam(p):
    # Senate. Paired suspended rails with cradles for five glass cups,
    # pierced ends and a shallow raised centre. This reads as a long bar.
    for s in (-1,1):
        p.box('Bronze',0,.087*s,.153,1.718,.043,.073,.007)
        p.box('TinnedRim',0,.11*s,.166,1.69,.009,.014,.002)
        p.box('GreenCopper',0,.11*s,.19,1.69,.009,.019,.003)
        p.rod('Bronze',(.727*s,0,.248),(.343*s,0,.863),.013,n=8)
        p.rod('UmberBronze',(.343*s,0,.863),(0,0,1.013),.017,n=8)
        p.rod('TinnedRim',(.727*s,.096,.197),(.727*s,-.096,.197),.034,n=9)
        for k in range(3):
            eye(p,(.641-.116*k)*s,0,.393+.181*k,.052,.012)
        f=p.sub(.866*s,0,.188)
        f.box('TinnedRim',0,0,-.072,.083,.284,.159,.009)
        f.rod('Bronze',(0,0,0),(.109*s,0,.146),.024,n=8,end=.574)
        f.round('GreenCopper',.114*s,0,.124,.055,.099,n=10)
        f.round('Bronze',.114*s,0,.216,.021,.048,n=8)
    for i in range(-2,3):
        f=p.sub(.334*i,0,.205)
        cup(f,'OilInJade' if i%2 else 'OilInAmber')
        for s in (-1,1):
            f.arch('Bronze',0,.085*s,-.029,.126,.023,.018,n=12,start=180)
            f.round('TinnedRim',0,.098*s,-.178,.029,n=8)
    p.rod('Bronze',(0,0,.992),(0,0,1.11),.023,n=8)
    eye(p,0,0,1.119,.052,.013)

def flask(p):
    # A single pear-shaped glass vessel protected by a bronze cage.
    f=p.sub(z=.227,k=1.337)
    cup(f,'OilInJade')
    for i in range(4):
        r=p.sub(a=i*90)
        r.rod('Bronze',(0,0,.029),(.133,0,.172),.012,n=7)
        r.rod('Bronze',(.133,0,.172),(.122,0,.298),.009,n=6)
        r.rod('TinnedRim',(.122,0,.298),(.02,0,.526),.009,n=6)
    p.round('TinnedRim',0,0,0,.033,.072,n=8)
    p.ring('Bronze',0,0,.194,.133,.014,16,6)
    p.lathe('GreenCopper',0,0,.433,[(0,.117),(.023,.115),(.066,.052),(.105,.042)],16)
    eye(p,0,0,.561,.046,.012)

def hexagon(p):
    # Chalke. Six reservoirs linked by pierced cast triangles. The gilded
    # edges and dark metal respond differently when seen against the dome.
    for j in range(6):
        f=p.sub(a=j*60.)
        r=.589
        f.rod('Bronze',(.132,0,.231),(r,0,.231),.026,n=7)
        f.rod('TinnedRim',(.227,0,.216),(r,0,.216),.012,n=7)
        f.ring('Bronze',.416,0,.253,.113,.019,16,6)
        cup(f.sub(.416,0,.256,k=1.262))
        for h in (.197,.317):
            f.rod('Gilt' if h<.3 else 'Bronze',(r,0,h),(r*.5,.866025*r,h),.02,n=7)
        f.rod('Bronze',(r,0,.128),(r,0,.404),.036,n=8)
        f.round('Gilt',r,0,.091,.046,n=9)
        if j%2==0:stem(f,r,1.221,.426)
        else:eye(f,r,0,.425,.056,.012,'Gilt')
        for j2 in range(4):
            g=f.sub(r*.75,r*.433,.258,a=120)
            eye(g,(j2-1.5)*.128,0,0,.057,.011,'DullGold')
    p.lathe('DullGold',0,0,.019,[(0,.018),(.054,.073),(.094,.059),(.169,.145),(.209,.17),(.276,.104)],16)
    cup(p.sub(z=.291,k=1.38))
    p.round('Gilt',0,0,1.173,.065,.095,n=12)
    eye(p,0,0,1.281,.07,.014)

def crown(p):
    # Palace. Twelve upswept branches in alternating registers, with
    # polished leaves, a centre stem and suspended enamel pear drops.
    p.lathe('Bronze',0,0,.017,[(0,.013),(.104,.057),(.143,.116),(.274,.069),
            (.388,.176),(.447,.143),(.541,.078),(.623,.129),(.701,.056),
            (.866,.075),(1.022,.038),(1.133,.08),(1.196,.037)],18)
    for h,r in ((.153,.117),(.404,.172),(.651,.131),(.878,.079),(1.16,.088)):
        p.ring('Gilt',0,0,h,r,.019,18,6)
    for j in range(12):
        f=p.sub(a=30*j)
        k=j%2
        r=.78-.343*k
        h=.531+.352*k
        lo=.368+k*.263
        last=(.071,0,lo)
        for i in range(1,10):
            t=i/9.
            new=(.071+(r-.071)*t,0,lo+t*(h-lo)-.167*sin(t*pi))
            f.rod('Gilt',last,new,.024-.0007*i,n=7)
            last=new
        f.ring('DullGold',r,0,h,.103,.021,16,6)
        cup(f.sub(r,0,h+.012,k=1.22))
        if not k:
            f.rod('Bronze',(.526,0,h-.176),(.526,0,h-.303),.008,n=6)
            f.lathe('GreenSmalt',.526,0,h-.421,[(0,.014),(.067,.053),(.141,.012)],10)
            f.ring('Gilt',.526,0,h-.352,.051,.009,10,5)
            for s in (-1,1):
                f.rod('DullGold',(.288,0,.316),(.412,s*.106,.469),.012,n=6)
                g=f.sub(.383,s*.091,.454,a=s*28)
                g.profile('Gilt',[(-.049,-.033),(.041,.013),(.078,.126),(.013,.1),(-.049,.036)],0,.016)
            if j%4==0:stem(f,.632,1.514,.468)
    p.rod('Bronze',(0,0,1.116),(0,0,1.57),.021,n=10)
    p.round('Gilt',0,0,1.455,.077,.108,n=10)
    eye(p,0,0,1.6,.084,.016,'Gilt')

def tripod(p,royal=False):
    metal='Gilt' if royal else 'TinnedRim'
    for j in range(3):
        a=p.sub(a=j*120)
        a.rod('Bronze',(.236,0,.058),(.031,0,.374),.024,n=8,end=1.81)
        a.rod(metal,(.18,0,.022),(.264,0,.022),.027,n=8,end=.737)
        a.round(metal,.236,0,.017,.039,.063,n=10)
        a.arch('Bronze',.114,0,.201,.079,.037,.024,span=248,start=44)
    p.lathe('Bronze',0,0,.242,[(0,.049),(.084,.121),(.137,.111),(.189,.053),
            (.421,.034),(.657,.048),(.726,.088),(.831,.041),(1.104,.037),
            (1.168,.062),(1.244,.137),(1.273,.146),(1.314,.103)],14)
    for r,z in [(.127,.346),(.067,.427),(.091,.967),(.148,1.503)]:
        p.ring(metal,0,0,z,r,.016,16,6)
    if royal:
        for j in range(3):
            a=p.sub(a=j*120)
            a.rod('Gilt',(0,0,1.288),(.235,0,1.491),.014,n=7)
            a.rod('Gilt',(.235,0,1.491),(.235,0,1.592),.013,n=7)
            cup(a.sub(.235,0,1.593,k=.869))
    else:cup(p.sub(z=1.578,k=1.406))

def hood(p):
    # A copper rain hood over a glazed well, hung from bent iron straps.
    p.lathe('Bronze',0,0,.041,[(0,.029),(.043,.085),(.06,.124),(.083,.148)],8,smooth=False)
    cup(p.sub(z=.157,k=1.48))
    for j in range(4):
        a=p.sub(a=j*90)
        a.rod('Iron',(.144,0,.1),(.175,0,.383),.011,n=7)
    p.lathe('RainCopper',0,0,.368,[(0,.207),(.022,.219),(.139,.074),(.157,.033)],8,smooth=False)
    eye(p,0,0,.564,.052,.012)

# Height of the eye, height of light and nominal oil output, per fitting.
DESIGNS={'Rails':(beam,1.119,.273,87),'Flask':(flask,.561,.297,19),
         'Hexagon':(hexagon,1.281,.313,102),'Boughs':(crown,1.6,.677,137),
         'Hood':(hood,.564,.239,23)}

def hang(p,x,y,ceiling,base,design,power=1.,size=1.,a=0.):
    maker,top,h,output=DESIGNS[design]
    key='PalaceLamp'+design
    if key not in mesh_records:
        f=Frame(Piece(key,df=False))
        maker(f)
        f.mesh.save(False)
    size=min(size,(ceiling-base-.087)/top)
    if size<.28:raise ValueError((key,x,y,base,ceiling))
    p.instance(key,x,y,base,a,k=size,limit=82. if output>=70 else 53.)
    start=base+top*size
    # Solid cast suspension rods, pinned at both ends. The upper boss and
    # the plate share the same centre as the eye of the suspended fitting.
    p.rod('UmberBronze',(x,y,start),(x,y,ceiling+.041),.013 if output<70 else .021,n=7)
    p.drum('Bronze',x,y,ceiling-.058,.119,.097,n=14,top=.149)
    p.drum('DullGold',x,y,start+.034,.034,.109,n=9)
    if output>=70:
        for i in range(1,max(1,round((ceiling-start)/1.384))):
            p.round('DullGold',x,y,start+1.384*i,.044,.102,n=7)
    lamp(p.pt(x,y,base+h*size),'Oil',output*power,734 if output>=70 else 401,
         2260 if design!='Flask' else 2490)

def standard(p,proxy,x,y,z=0,a=0,power=1.,royal=False):
    name='PalaceTripod'+('Triad' if royal else 'Single')
    if name not in mesh_records:
        f=Frame(Piece(name,df=False))
        tripod(f,royal)
        f.mesh.save(False)
    p.instance(name,x,y,z,a,limit=47.)
    if proxy:proxy.drum('Collision',x,y,z-.051,.223,1.639,n=10)
    lamp(p.pt(x,y,z+1.687),'Oil',(27 if royal else 17)*power,384,2110)

def imperial(*args,**kwargs):
    standard(*args,**kwargs,royal=True)

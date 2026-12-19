"""Furnishings for the secular courts. All dimensions are design choices.

The Senate gets raised pads on crossed legs, the porters' room timber stools,
the audience garden pierced stone seats. Keep the collision footprint of
the earlier stone benches, including the turn in the porters' passage.
"""
from math import pi, sin, cos
from mason import Frame, Piece, mesh_records

def tablet(p,x,y,z,r,accent='Gilt',back='Verde',n=8):
    """Inlaid lozenge on a shallow enamel field with two radiating sprays."""
    a=p.sub(x,y,z,k=r)
    def diamond(m,w,h,depth):
        a.profile(m,[(-w,0.),(0.,-h),(w,0.),(0.,h)],depth,.066,c=.923)
    diamond('MarbleCut',1.045,1.049,.011)
    diamond('Bronze',.943,.966,.048)
    diamond(back,.877,.902,.094)
    diamond(accent,.352,.61,.136)
    diamond('Porphyry' if back!='Porphyry' else 'Verde',.212,.397,.173)
    for s in (-1,1):
        for j in range(3):
            d=.025*(j-1)
            a.profile(accent,[(s*.322,d-.038),(s*(.61+.065*(j==1)),(j-1)*.152),
                            (s*.582,(j-1)*.193+.071),(s*.361,d+.036)],.141,.052,c=.853)
    for i in range(n):
        f=(i+.5)/n
        for s in (-1,1):
            a.rod('Gilt',(s*.93*(1-f),.083,.94*f),(s*.93*(1-f),.142,.94*f),.026,n=7)
            a.rod('Gilt',(s*.93*(1-f),.083,-.94*f),(s*.93*(1-f),.142,-.94*f),.026,n=7)
    a.rod('Gilt',(0,.159,0),(0,.251,0),.087,n=10)

def laurel(p,w,z,colour,k=1.):
    """A tied double laurel with rectangular enamel clasps."""
    a=p.sub(z=z)
    span=max(2,round(w/(.769*k)))
    a.box('Porphyry',0,.061,-.19*k,w,.197,.389*k,.009,c=.677)
    for side in (-1,1):
        a.box('Giallo',0,.146,(side*.18-.023)*k,w,.117,.047*k,.008)
    for i in range(span):
        b=a.sub((i+.5)*w/span-.5*w,.171,k=k)
        length=w/span/k
        b.box('Gilt',0,.0,-.031,length,.056,.048,.005,c=.833)
        for side in (-1,1):
            for sign in (-1,1):
                for j in range(3):
                    x=side*(.046+j*.105)*length/.775
                    dx=side*.098*length/.775
                    b.profile('Gilt' if j!=1 else 'Giallo',
                        [(x,.0),(x+dx*.14,sign*.069),(x+dx*1.39,sign*.141),
                         (x+dx,sign*.062)],.036,.048,c=.814+.06*j)
        b.box('Bronze',0,.041,-.156,.128,.081,.299,.012)
        b.box(colour,0,.087,-.121,.083,.021,.231,.009)

def seat(p,q,x,y,z=0.,yaw=0.,style='Lane'):
    key='CivicBench'+style
    if key not in mesh_records:
        a=Frame(Piece(key))
        if style in ('Garden','Hall','Lane'):
            stone='Limestone' if style=='Lane' else 'Pavonazzetto'
            tint='Verde' if style=='Garden' else 'Porphyry'
            for s in (-1,1):
                b=a.sub(s*.763,a=90)
                b.box(stone,0,0,-.116,.557,.27,.253,.033,c=.888)
                for sign in (-1,1):
                    b.box(stone,sign*.205,0,.109,.12,.204,.271,.016,c=.915)
                b.arch(stone,0,0,.205,.145,.206,.099,n=12,rise=.109)
                b.box(stone,0,0,.346,.573,.302,.092,.019,c=.871)
                b.box(tint,0,0,.08,.578,.276,.036,.008,c=.912)
            a.box(stone,0,0,.387,2.12,.614,.125,.026,c=.9)
            if style!='Lane':
                a.box(tint,0,0,.388,2.116,.62,.037,.006)
                a.box(tint,0,0,.511,1.921,.435,.006,.002,c=.816)
                a.box(stone,0,0,.513,1.854,.371,.007,.003,c=.929)
        else:
            senate=style=='Senate'
            for s in (-1,1):
                b=a.sub(x=.771*s)
                for side in (-1,1):
                    b.beam('Bronze' if senate else 'Cedar',
                           (side*.052,side*.232,-.042),(side*.052,-side*.223,.421),
                           .092,.089,c=.892)
                    b.box('Bronze',side*.052,side*.213,-.074,.129,.132,.104,.014)
                b.rod('Gilt' if senate else 'Iron',(-.14,0,.208),(.14,0,.208),.067,n=12)
                b.box('Cedar',0,0,.364,.267,.586,.074,.009,c=.711)
            a.box('Cedar',0,0,.12,1.561,.106,.107,.01,c=.721,grain=1)
            for j in (-1,0,1):
                a.box('Wood',0,.196*j,.431,2.076,.19,.072,.012,c=.77,grain=1)
            if senate:
                for s in (-1,1):
                    a.box('OldDoor',s*.49,0,.48,.941,.535,.064,.027,c=.804)
                    for j in range(9):
                        a.rod('Gilt',(s*.49+(j-4)*.103,.247,.507),
                              (s*.49+(j-4)*.103,.27,.507),.013,n=7)
        a.mesh.save(False)
    p.instance(key,x,y,z,yaw,limit=82.)
    q.sub(x,y,z,yaw).box('Collision',0,0,-.133,2.089,.586,.644)

def shaft(key,r=.331,h=5.473):
    if key in mesh_records:return key
    a=Frame(Piece(key))
    green=key.endswith('Veined')
    royal=key.startswith('Hall')
    stone='Proconnesian' if not green else ('Cipollino' if royal else 'Verde')
    a.box('MarbleCut',0,0,0,r*3.011,r*3.011,.231,.033,c=.884)
    a.lathe('Pavonazzetto',0,0,.218,
            [(0,r*1.41),(.081,r*1.394),(.123,r*1.16),(.176,r*1.323),(.212,r*1.262),(.264,r)],n=28)
    top=h-.881
    a.lathe(stone,0,0,.454,[(f*(top-.454),r*(1.-.127*f+.035*sin(f*pi)))
                            for f in (0.,.25,.5,.767,1.)],n=42,c=.939)
    for z,radius in ((.477,r),(top-.082,r*.899)):
        a.drum('Bronze',0,0,z,radius+.03,.087,n=32,b=.009)
        a.ring('Gilt',0,0,z+.058,radius+.029,.013,n=32)
    a.lathe('MarbleCut',0,0,top,[(0.,r*.96),(.091,r*1.136),(.194,r*1.097),
             (.512,r*1.559),(.627,r*1.66)],n=8,smooth=False,phase=pi/8)
    for i in range(8):
        b=a.sub(a=45*i)
        b.beam('Giallo',(0,.329,top+.217),(0,.531,top+.568),.086,.057,c=.794)
        b.rod('Porphyry',(0,.486,top+.533),(0,.567,top+.533),.065,n=11)
    a.box('Chalk',0,0,h-.328,1.093,1.093,.18,.039,c=.909)
    a.box('MarbleCut',0,0,h-.153,1.217,1.217,.153,.017,c=.967)
    for i in range(4):
        b=a.sub(a=90*i)
        b.box('Verde',0,.524,top+.619,.787,.087,.068,.01,c=.844)
        for j in (-1,0,1):
            b.profile('Gilt',[(-.076+j*.193,top+.655),(j*.193,top+.581),
                        (.076+j*.193,top+.655),(j*.193,top+.718)],.553,.055,c=.881)
    a.mesh.save(False)
    return key


def leaf(key,width,height,royal):
    if key in mesh_records:return key
    a=Frame(Piece(key))
    core='BronzeDoor' if royal else 'Cedar'
    line='Gilt' if royal else 'BronzeEdge'
    a.box('Wood',width*.5,0,0,width,.139,height,.023,c=.823)
    for side in (-1,1):
        b=a.sub(width*.5,side*.069,0.,180 if side<0 else 0)
        for s in (-1,1):
            x=s*(width*.5-.087)
            b.box('BronzeDoor',x,0,0,.172,.071,height,.013,c=.95)
            b.box(line,x,.036,.061,.022,.021,height-.122,.003,c=.776)
            for j in range(15):
                z=.127+(height-.254)*j/14
                b.rod('BronzeEdge',(x,.042,z),(x,.072,z),.027,8)
        count=3 if width>2.84 else 2
        dx=(width-.327)/count
        n=max(4,int(height/dx+.5))
        dz=(height-.183)/n
        for j in range(n):
            z=.093+j*dz
            for i in range(count):
                f=b.sub((i+.5-.5*count)*dx,.008,z)
                f.box(core,0,0,.017,dx-.037,.062,dz-.034,.011,c=.795+.092*((i+j)%3))
                d=f.sub(z=dz*.5)
                d.profile(line,[(-.376*dx,0),(0,-dz*.381),(.376*dx,0),(0,dz*.381)],.034,.019)
                d.profile(core,[(-.347*dx,0),(0,-dz*.352),(.347*dx,0),(0,dz*.352)],.042,.018)
                rr=min(dx,dz)*.089
                d.rod('BronzeEdge',(0,.041,0),(0,.084,0),rr*1.179,n=8)
                d.rod(line,(0,.073,0),(0,.098,0),rr*.626,n=9)
            b.box('Bronze',0,.039,z-.032,width-.065,.032,.052,.006,c=.93)
        # The plate and swinging ring face outward on both sides of the leaf.
        x=side*(width*.5-.314)
        b.box('BronzeDoor',x,.069,1.078,.288,.093,.613,.023,c=.716)
        b.rod('BronzeEdge',(x,.094,1.498),(x,.177,1.498),.087,n=12)
        for j in range(20):
            def at(k):
                angle=k*pi*.1
                return x+.144*cos(angle),.152,1.361+.143*sin(angle)
            b.rod(line,at(j),at(j+1),.026,n=7)
    a.mesh.save(False)
    return key

def portal(p,q,w,h,thick,opened,kind,mat='Pavonazzetto',royal=False):
    """Pair of plated doors in a stepped frame with block imposts.

    Preserve the surveyed-in-game passage and hinge clearances for saved walks.
    The metal plates and their decoration are newly drawn for this suite.
    """
    r=w*.5
    t=thick*.5
    line='BronzeEdge' if royal else 'Giallo'
    for s in (-1,1):
        p.box(mat,s*(r+.047),0,-.11,.177,thick+.082,h+.393,.017,c=.917,offset=True)
        q.box('Collision',s*(r+.036),0,-.117,.181,thick+.558,h+.153)
        b=p.sub(0,t*s,0,180 if s<0 else 0)
        for sign in (-1,1):
            c=b.sub(sign*(r+.207))
            c.box(mat,0,.066,.006,.561,.264,h+.377,.028,chip=.27,c=.908)
            for offset in (-.186,.186):
                c.box(line,offset,.198,.015,.057,.058,h+.162,.012)
            c.box('BronzeDoor',0,.209,.077,.236,.052,h-.029,.005,c=.861)
            c.box('Gilt',0,.236,.081,.018,.031,h-.035,.004,c=.874)
            for level in (.013,h-.357):
                c.box('BronzeDoor',0,.117,level,.613,.351,.451,.022)
                c.box(line,0,.124,level+.066,.639,.393,.061,.009,c=.896)
                tablet(c,0,.301,level+.264,.149,back='Porphyry',n=2)
        b.box('BronzeDoor',0,.098,h-.079,w+.346,.374,.189,.031)
        b.box(mat,0,.085,h+.053,w+1.026,.419,.339,.029,c=.973)
        b.box(line,0,.094,h+.346,w+1.216,.493,.107,.017)
        b.box('MarbleCut',0,.085,h+.446,w+1.356,.553,.152,.013,c=.879)
        for j in range(-4,5):
            tablet(b,j*w*.11,.296,h+.221,.134,line,'Verde',n=2)
    p.box('BronzeDoor' if royal else mat,0,0,h-.082,w+.094,thick+.238,.194,.013)
    p.slab('MarbleCut',0,0,.056,w+.892,thick+.749,.163,.023,c=.874,chip=.94)
    q.slab('Collision',0,0,.043,w+.845,thick+.73,.217)
    key=leaf('CourtLeaf'+kind,r-.031,h-.197,royal)
    for sign in (-1,1):
        x=sign*(r-.058)
        pos=.096 if not opened else t-.176
        theta=(0. if sign==-1 else 180.)-sign*(99.7 if opened else .14)
        p.instance(key,x,pos,.073,theta)
        q.sub(x,pos,.073,theta).box('Collision',.5*(r-.046),0,-.082,r-.036,.213,h-.064)
        if opened:
            for z in (.457,h*.409,h*.811):
                p.drum('Bronze',x,pos,z,.096,.289,12)


# Earlier testimony (B) for the exterior order, six great white columns.
# https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Procopius/Buildings/1C%2A.html
# C for impost blocks in Constantinople and a carved basket-work comparison.
# https://www.thebyzantinelegacy.com/theodosius-cistern
# https://www.metmuseum.org/art/collection/search/456100
# The fan reliefs, woven chamber order and their proportions are D designs.
# Survival and placement in the 1150 Senate are E.
def _impost(p,stone,profile):
    """A splayed bearing block with changing corner cuts. Heights in shaft radii."""
    last=None
    for z,w,chamfer in profile:
        a=w-chamfer
        ring=[(-a,-w,z),(a,-w,z),(w,-a,z),(w,a,z),
              (a,w,z),(-a,w,z),(-w,a,z),(-w,-a,z)]
        if last is None:
            p.face(stone,ring[::-1],c=.811)
        else:
            for j in range(8):
                p.face(stone,[last[j-1],last[j],ring[j],ring[j-1]],c=.93)
        last=ring
    p.face(stone,last)


def _relief(p,stone,rows,shade):
    """Carved ribs. Both edges run back into the underlying stone."""
    for lower,upper in zip(rows,rows[1:]):
        for j in range(1,len(lower)):
            # Each half of a curved strip needs its own normal near the tip.
            p.face(stone,[lower[j],lower[j-1],upper[j-1]],c=shade)
            p.face(stone,[lower[j],upper[j-1],upper[j]],c=shade)


def _porch_head(p,stone,bearing):
    # A fan on each flat and paired folded leaves on the four oblique mitres.
    p.lathe(stone,0,0,0,[(0,1.038),(.054,1.132),(.111,1.161),
            (.177,1.122),(.203,1.075),(.257,1.141),(.302,1.139)],32)
    _impost(p,stone,[(.237,1.016,.558),(.332,1.063,.556),(.412,1.022,.540),
                     (1.506,1.387,.212),(1.557,1.427,.199),(1.618,1.427,.199)])
    for side in range(4):
        for corner in (False,True):
            a=p.sub(a=side*90+45*corner)
            for i in ((-1,1) if corner else range(-4,5)):
                rows=[]
                for j in range(9):
                    t=j/8.
                    if corner:
                        x=i*(.139-.077*t)
                        z=.436+t*1.031
                        width=.007+(.132-.082*t)*sin(pi*t)**.66
                    else:
                        x=i*(.056+.176*t*(.51+.49*t))
                        z=.491+t*(.984-.139*(i/4)**2)
                        width=.005+(.046+.089*t)*sin(pi*t)**.63
                    v=(z-.412)/1.094
                    y=1.022+.365*v
                    if corner:y=(2*y-(.54-.328*v))/2**.5
                    h=.142*sin(pi*t)**.65-.013
                    rows.append([(x+dx*width,y+lift,z) for dx,lift in
                                 ((-1.,-.017),(-.67,.53*h),(0.,h),(.67,.53*h),(1.,-.017))])
                _relief(a,stone,rows,.993 if i%2 else .965)
        f=p.sub(a=side*90)
        # A cabochon ties the spray at its foot. The amber below the
        # dentils is a recessed course between the two projecting lips.
        f.rod(stone,(0,.981,.525),(0,1.181,.525),.142,n=16)
        f.rod('Giallo',(0,1.169,.525),(0,1.217,.525),.083,n=12)
        for j in range(-4,5):
            f.box(stone,j*.313,1.388,1.573,.175,.151,.189,.013,c=.963)
    _impost(p,'Giallo',[(1.601,1.372,.176),(1.746,1.372,.176)])
    p.box(stone,0,0,1.724,3.01455,3.01455,bearing-1.724,.037,c=.97)


def _chamber_head(p,stone,bearing):
    # A rounded cup beneath a short square impost. Two opposite sweeps
    # of fourteen marble straps take turns passing over one another.
    p.lathe(stone,0,0,0,[(0,1.055),(.083,1.106),(.159,1.078),(.229,1.116),
            (.272,1.021),(1.258,1.356),(1.294,1.434),(1.359,1.462),
            (1.425,1.401),(1.462,1.353)],42,c=.848)
    p.ring('Giallo',0,0,.164,1.101,.044,36,sides=6)
    for j in range(14):
        for hand in (-1,1):
            rows=[]
            for k in range(17):
                t=k/16.
                theta=(j+hand*(.25+2.*t))*pi/7.
                z=.231+1.069*t
                r=1.021+.335*(z-.272)/.986
                rise=.083+hand*.053*sin(4*pi*t) if 0<k<16 else .047
                row=[]
                for d,lift in ((.088,-.024),(.074,rise-.024),(0,rise),
                               (-.074,rise-.024),(-.088,-.024)):
                    row.append(((r+lift)*cos(theta+d),(r+lift)*sin(theta+d),z))
                rows.append(row)
            _relief(p,stone,rows,.975)
    _impost(p,stone,[(1.388,1.207,.69),(1.509,1.313,.624),
                     (1.733,1.444,.137),(1.807,1.45,.127)])
    p.box(stone,0,0,1.788,3.01455,3.01455,bearing-1.788,.026,c=.95)


def senate_column(key,r,h,mat,capstone,*,porch):
    """Retain the seated shaft and collar dimensions of the existing colonnade."""
    if key in mesh_records:return key
    p=Frame(Piece(key))
    base=max(.12,.64*r)
    length=h-r*3.03-base
    p.box('MarbleCut',0,0,0,r*3.23,r*3.23,base,.044,c=.98,chip=1.3,offset=True)
    foot=[(0,1.46),(.126,1.49),(.222,1.42),(.285,1.317),(.31,1.394),(.41,1.395),
          (.474,1.175),(.611,1.111),(.717,1.261),(.83,1.232),(.91,1.047)]
    p.lathe(capstone,0,0,base,[(z*r,w*r) for z,w in foot],28)
    start=base+.907*r
    p.lathe(mat,0,0,start,[(u*length,r*(1.-.13*u+.035*sin(pi*u)))
            for u in (0,.142,.32,.54,.74,.91,1.)],28,c=.984,phase=.17)
    p.lathe('Bronze',0,0,start-.043,[(0,1.03*r),(.047,1.111*r),(.074,1.058*r),(.122,1.022*r)],28)
    top=start+length
    for i in (-.051,.023,.087):
        p.ring('Gilt' if i<0 else 'Bronze',0,0,top+i*r,r*.919,.049*r,28)
    p.drum(capstone,0,0,top-.004,.94*r,.39*r,n=24,top=r*1.08)
    spring=top+.28*r
    # Retain the existing overlap with the entablature and ceiling blocks.
    head=_porch_head if porch else _chamber_head
    head(p.sub(z=spring,k=r),capstone,1.048*(h-spring)/r)
    return p.mesh.save(False)

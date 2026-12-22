"""Transverse cut, upslope elevation and swale construction study in metres."""
from Botany import *
def rel(d):return z(cut,d)-z(cut)
def finish(d):
    if d<-3.05 or d>3.8:return rel(d)
    return np.interp(d,[-3.05,-2.6,-2.15,0,2,3.8],[rel(-3.05),-.0755,.0645,0,-.06,rel(3.8)])
def bank(b,pt,k):
    toe=rel(-3.25);rng=random.Random(220)
    # The rubble bank bears on a shallow bed just below the shoulder of the slope.
    def poly(qs,c,edge='none',w=1):b.poly([pt(x,y+toe) for x,y in qs],c,edge,w)
    poly([(-3.84,-.12),(-3.19,-.12),(-3.22,.00),(-3.81,.00)],'#9a8a70',peat,1.25)
    for j in range(4):
        bottom=.145*j;top=bottom+.145
        a=-3.80+.08*j/4;c=-3.25-.09*j/4
        bounds=[a,a+(c-a)*rng.uniform(.36,.64),c] if j%2==0 else [a,c]
        for x0,x1 in zip(bounds,bounds[1:]):
            pl=[(x0+.01,bottom+.018),(x0+.018,top-.031),(x0+.042,top-.008),(x1-.038,top),(x1-.007,top-.02),(x1,bottom+.028),(x1-.029,bottom),(x0+.03,bottom)]
            poly(pl,rng.choice([stone,'#aa9e87','#c3b69b','#9f9989']),peat,max(.9,k*.004))
            if k>=200:
                for i in range(7):
                    px=rng.uniform(x0+.04,x1-.05);py=rng.uniform(bottom+.03,top-.04)
                    b.line([pt(px,py+toe),pt(px+.02,py+.016+toe)],peat,1.25,.5)
                if j%2==0:b.line([pt(x0+.046,top+toe-.006),pt(x1-.049,top+toe-.002)],oak,5.2)
    if k>=200:
        for i in range(48):
            d=rng.uniform(-3.25,-2.20);y=finish(d)+rng.uniform(-.065,-.01)
            b.oval(*pt(d,y),rng.uniform(2,7),rng.uniform(1.6,4),rng.choice([stone,peat,'#84735a']),op=.82,angle=rng.uniform(-32,31))
def elevation(b,w,h,k,stx,sty,low=0):
    for a in range(low,h+1,2):
        p=(stx,sty-a*k);b.line([p,(w,p[1])],faint,.9,.62)
def plate3():
    b=Board(3,'Room for a mounted rider','A low stone bank on the left. Oak and hornbeam meet above the track.','Saddle section')
    k=80;cx=983;cy=1360;pt=lambda u,h:np.array([cx+k*u,cy-k*h])
    x0,x1=69,1845
    b.group('Datum and ground crossfall')
    b.head(70,236,'06    /    Section A – A     ·     S480.05     ·     Facing Spring Lane','1 : 50',1844)
    b.rect(x0,265,x1-x0,1196,'#f5f2df')
    elevation(b,x1-12,13,k,x0+13,cy)
    rng=random.Random(504)
    b.clip('sectionwood',x0,265,x1-x0,1196)
    # Distant foliage beyond the section plane, distinctly lighter in tone.
    for x in [-10,-8.5,-7.3,7.4,9.5,10]:
        p=pt(x,rel(x));r=rng.uniform(190,263);h=rng.uniform(620,900)
        b.poly(cloud(p[0],p[1]-h,r,r*.95,rng,61,.19),'#93a980',op=.18)
        b.line([p,(p[0]-7,p[1]-h*.4),(p[0]+rng.uniform(-24,34),p[1]-h*.84)],'#5c715d',rng.uniform(9,19),.18)
    b.stop();b.stop()
    b.group('True bases and drawn branches')
    b.clip('silva',x0,265,x1-x0,1196)
    for t in [trees[1],trees[0],trees[2],trees[3]]:
        d=t['d'];tree(b,*pt(d,rel(d)),k,t,True)
    b.stop();b.stop()
    b.group('Proposed track cut, original slope and verge')
    qs=np.linspace(-11.4,10.77,460)
    surf=[pt(d,finish(d)) for d in qs]
    b.poly([*surf,(x1,1461),(x0,1461)],'#cbbb94')
    b.poly([*surf,*[pt(d,finish(d)-.175) for d in qs[::-1]]],'#a4966c')
    b.line(surf,peat,2.1)
    b.line([pt(-1.5,finish(-1.5)),pt(1.5,finish(1.5))],gold,6)
    for d in np.arange(-11.35,10.71,.065):
        if -3.03<=d<2.12:continue
        p=pt(d,finish(d));v=rng.uniform(3,22);b.line([p,p+[rng.uniform(-5,5),-v]],rng.choice([oak,oak2,gold,ink]),rng.uniform(.5,1.8),.82)
    for d in [-10.4,-9.8,-9.1,-7.1,-6.5,-5.6,-4.35,-3.90,3.8,4.36,5.46,5.95,7.2,8.95,9.38,10.12]:
        fronds(b,*pt(d,finish(d)),rng.uniform(16,43),rng.uniform(18,52),d)
    b.line([pt(d,rel(d)) for d in np.linspace(-3.9,3.92,27)],sea,2.25,.95,'7 6')
    bank(b,pt,k)
    b.stop()
    b.group('Mounted eye and limiting volume')
    for d in [-2,2]:
        b.line([pt(d,finish(d)),pt(d,3.56)],rust,2,.96,'9 5')
    b.line([pt(-2,3.56),pt(2,3.56)],rust,2,.96,'9 5')
    b.dim(pt(-2,.06),pt(-2,3.56),'3.50 min',rust,-16,23)
    b.dim(pt(-2,3.95),pt(2,3.95),'4.00 clear',rust,-12,23)
    for d in [-2,2]:b.line([pt(d,3.56),pt(d,4.06)],rust,1.35)
    horse_front(b,cx,cy,k)
    b.circle(*pt(0,2.30),3.15,ivory,ink,1)
    b.line([pt(.17,2.3),pt(1.62,2.3)],sea,1.55)
    b.text(*pt(1.04,2.48),'2.30 eye',19,sea,'bold','middle',halo=5)
    b.line([pt(-1.5,0),pt(-1.5,-.86)],peat,1.2);b.line([pt(1.5,-.08),pt(1.5,-.86)],peat,1.2)
    b.dim(pt(-1.5,-.72),pt(1.5,-.72),'3.00 worn',peat,-9,22)
    for j,tx,dx,dy in [(0,'O001   /   Oak',68,-94),(1,'H001   /   Hornbeam',72,-149),(2,'C001   /   Regrowth',-30,-171),(3,'C002',34,-120)]:
        t=trees[j];d=t['d'];d0=1.5 if j<2 else .85
        datapt(b,lambda q:q,pt(d,rel(d)+d0),dx,dy,tx,ink,21)
    datapt(b,lambda q:q,pt(-3.5,rel(-3.25)+.58),-80,115,'Bank   /   W04',peat,21)
    datapt(b,lambda q:q,pt(-2.61,finish(-2.61)),-23,57,'Swale',sea,21)
    b.scale(120,1537,k,4,1)
    b.text(663,1540,'Z 55.8874    /    centreline',28,ink,font=SERIF)
    b.text(1840,1540,'Positive offsets to the rider’s right',25,subtle,'normal','end',font=SERIF,italic=True)
    b.stop()
    b.group('Station and tree schedule')
    b.line([(1871,215),(1871,1566)],faint,1.5)
    b.head(1901,236,'07    /    Tree set-out')
    b.lines(1901,297,['All four stems lie on A – A.','Heights start at each root.'],23,33,subtle)
    spec_rows(b,1901,397,401,[['ID','OFFSET','Z','HT']]+[[t['id'],f"{t['d']:+.2f}",f"{t['z']:.2f}",f"{t['h']:.2f}"] for t in trees[:4]],[0,.45,.75,1],46,22)
    b.line([(1901,619),(2304,619)],faint,1.25)
    b.text(1901,680,'High branches',34,ink,font=SERIF)
    b.lines(1901,728,['Keep the near limbs above','the rider. Let the far stems','show through gaps below','the oak’s outer branches.'],24,35)
    b.text(1901,941,'Low growth',34,ink,font=SERIF)
    b.lines(1901,990,['Fan young shoots out from','old cut bases. Use ferns at','the shaded toe and leave','the worn edge bare.'],24,35)
    b.text(1901,1196,'Where the lane turns',32,ink,font=SERIF)
    b.lines(1901,1244,['Hold the full 4 m width at','both junctions. Raise the','minimum from 3.50 to 3.60','at the Spring Lane entry.'],24,35)
    b.line([(1901,1415),(2304,1415)],faint,1.25)
    b.lines(1901,1468,['Campaign ground at the cut.','Illustrated branch form and','planting heights are proposals.'],22,31,subtle)
    b.stop();b.save('Saddle')
def plate4():
    b=Board(4,'Growth above the bank','The upper verge unrolled along the bend, with a cut through the dry stonework.','Planting & fabric')
    x0=139;y0=947;k=40
    def pt(t,h):return np.array([x0+40*(t-455),y0-(h-55)*40])
    b.group('Ground and measured station lines')
    b.head(70,236,'08    /    Upslope elevation    ·    Left verge','1 : 100',2305)
    b.rect(70,260,2235,752,'#f5f2df')
    for a in range(55,72,3):
        p=pt(455,a);b.line([p,(2298,p[1])],faint,.98,.72);b.text(108,p[1]+7,str(a),19,subtle,'bold','middle',halo=6)
    for a in range(455,510,5):
        p=pt(a,55);b.line([p,(p[0],269)],faint,1,.7);b.text(p[0],995,str(a),21,ink,'bold','middle',halo=6)
    b.stop()
    b.group('Unrolled planted elevation')
    b.clip('elev',128,263,2176,704)
    vals=np.linspace(454.6,509.3,274)
    for off,col in [(-16,'#e0e1bd'),(-11,'#d6d698'),(-8,'#c9ca84'),(-5,'#b4b571')]:
        e=[pt(a,z(a,off)) for a in vals]
        b.poly([*e,(2307,966),(123,966)],col,op=.89)
        b.line(e,oak,1.3,.65)
    for t in sorted([t for t in trees if 449<=t['st']<=514 and t['d']<-2 and t['id'] not in ['H010','O009','O010','H009']],key=lambda w:w['d']):
        if t['d']<-8:b.raw('<g opacity=".44">')
        tree(b,*pt(t['st'],t['z']),k,t)
        if t['d']<-8:b.stop()
    g=[pt(a,z(a,-3.25)) for a in vals]
    b.poly([*g,(2307,966),(123,966)],soil)
    b.line(g,peat,1.9)
    for a,h in cfg['bank']['runs']:
        for n in range(4):
            s0=a
            rng=random.Random(a*7+n)
            while s0<h:
                s1=min(h,s0+rng.uniform(.29,.63));p0=n*.145;p1=(n+1)*.145
                b.poly([pt(s0,z(s0,-3.25)+p0),pt(s1,z(s1,-3.25)+p0),pt(s1,z(s1,-3.25)+p1),pt(s0,z(s0,-3.25)+p1)],rng.choice([stone,'#afa891','#8d836d','#c1b392']),peat,.9)
                s0=s1
    axisline=[pt(a,z(a)) for a in vals]
    b.line(axisline,sea,2.6)
    horse_side(b,*pt(489.5,z(489.5)),k)
    b.stop()
    for a in [458.6,471.8,480.0485,488.3,495.1,504.4]:
        t=min((w for w in trees if w['d']<0 and w['kind']!='stool'),key=lambda q:abs(q['st']-a))
        datapt(b,lambda q:q,pt(t['st'],t['z']+2.2),44,-54,t['id'],ink,20)
    b.text(2292,991,'Z in m',19,sea,'bold','end',halo=5)
    b.stop()
    b.group('Masonry, shoulder and swale detail')
    b.line([(72,1033),(2304,1033)],faint,1.5)
    b.head(70,1081,'09    /    Stone bank at A – A','1 : 10',1449)
    def detail(d,v):return np.array([112+400*(d+4.35),1457-400*v])
    vals=np.linspace(-4.45,-1.06,220)
    g=[detail(d,finish(d)) for d in vals]
    b.poly([*g,(1428,1550),(72,1550)],'#dacaad')
    b.poly([*g,*[detail(d,finish(d)-.073) for d in vals[::-1]]],'#a4926c')
    b.line(g,peat,2)
    b.line([detail(d,rel(d)) for d in vals[::5]],sea,2.2,.93,'10 8')
    b.line([detail(-1.5,finish(-1.5)),detail(-1.06,finish(-1.06))],gold,8)
    bank(b,detail,400)
    for d in [-4.31,-4.22,-4.06,-3.94,-3.11,-2.99,-2.86]:
        fronds(b,*detail(d,finish(d)),37,38,d)
    a=rel(-3.25)
    b.dim(detail(-3.8,a-.22),detail(-3.25,a-.22),'0.55 base',peat,25,21)
    for d in [-3.8,-3.25]:b.line([detail(d,a-.13),detail(d,a-.25)],peat,1.5)
    b.dim(detail(-3.13,a),detail(-3.13,a+.58),'0.58',peat,-10,20)
    for d in [-3.05,-2.15]:
        b.line([detail(d,finish(d)),detail(d,.51)],sea,1.4)
    b.dim(detail(-3.05,.46),detail(-2.15,.46),'0.90 swale',sea,-12,21)
    b.dim(detail(-2.48,-.0755),detail(-2.48,.0645),'0.14',sea,24,18)
    b.line([detail(-2.6,-.0755),detail(-2.41,-.0755)],sea,1.4)
    b.line([detail(-2.6,.0645),detail(-2.15,.0645)],sea,1.3,.92,'4 5')
    datapt(b,lambda q:q,detail(-3.7,a-.06),-104,45,'0.12 bed',peat,20)
    datapt(b,lambda q:q,detail(-1.89,rel(-1.89)),65,-104,'Ground',sea,22)
    datapt(b,lambda q:q,detail(-1.39,finish(-1.39)),-54,69,'Wear',peat,21)
    b.scale(1026,1186,400,4,.2)
    b.line([(1487,1061),(1487,1566)],faint,1.4)
    b.text(1520,1120,'Stone left in short runs',35,ink,font=SERIF)
    b.lines(1521,1164,['Dry fieldstone from S463–473, 476–485 and 488–496.','Keep the toe 3.25 m left. Set the cap back 0.09 m.','Moss collects on shaded joints and the bed stays rough.'],24,34)
    b.text(1520,1320,'The riding surface',35,ink,font=SERIF)
    b.lines(1521,1364,['Hold the centreline Z. Shape a 3% fall to the right at','the cut. Let roots show beyond the worn shoulder.','The swale falls toward a gravel pocket near S469.','Test drainage and root contact on the final ground.'],24,34)
    b.line([(1522,1522),(1587,1522)],sea,2.6)
    b.text(1603,1531,'Riding line',22,ink)
    b.line([(1840,1522),(1905,1522)],sea,2.25,1,'10 8')
    b.text(1929,1531,'Existing cross-slope',22,ink)
    b.stop();b.save('Fabric')
if __name__=='__main__':plate3();plate4()

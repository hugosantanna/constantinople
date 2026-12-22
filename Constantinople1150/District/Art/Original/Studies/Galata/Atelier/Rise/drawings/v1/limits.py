from atmosphere import *
plots=read(OUT/'Verge.json')
def block(d,a,b,y0,x0,x1,centre,heading,scale,show,yy=0):
    # Game XY drawn in an orthonormal local frame. Right is downward.
    def m(p):
        v=np.array(p)-centre
        return (x0+x1)/2+scale*(v@vec(heading)),y0+yy+246+scale*(v@vec(heading+90))
    r=random.Random(1977)
    def rw(s,t=0):return m(layout(s,t))
    d.rect(x0,y0,x1-x0,492,'#efeddc',RULE)
    with d.clip(x0,y0,x1-x0,492):
        for p in plots:
            if p['end_m']<a or p['start_m']>b:continue
            q=[m(z[:2])for z in p['boundary_XYH']]
            d.poly(q,'#c3c99c',HERB,1.68,1,'8 4')
            for i in range(45):
                s=r.uniform(p['start_m'],p['end_m']);t=r.uniform(p['inner'],p['outer'])
                x,y=rw(s,t)
                if x<x0-15 or x>x1+15:continue
                leaf(d,x,y,scale*r.uniform(.45,1.8),scale*r.uniform(.15,.48),r.choice(['#6e8049','#859456','#ad8844']),i,.64,15*cos(s))
        for t in [-2,2]:
            d.lines([rw(s,t)for s in range(a-5,b+5)],'#836850',2)
        ink(d,[rw(s,-2)for s in range(a-5,b+5)]+[rw(s,2)for s in range(b+4,a-6,-1)],'#e6c99f')
        d.lines([rw(s)for s in range(a-5,b+5)],'#9e7c55',1.47,'13 5')
        for t in [-.91,.74]:
            d.lines([rw(s,t)for s in range(a-5,b+5)],'#bb905e',2.4)
        for q in oak:
            if not a<=q['s']<=b:continue
            x,y=m(xy(q));w=scale*q['crown_radius']
            d.dot(x,y,w,'#74884d',DEEP,1.7,.72)
            d.dot(x,y,q['trunk_radius']*scale,INK)
            d.tag(x,y-w-16,q['id'])
            d.arrow((x,y),m(xy(q)-SUN*4.3),SUB,2,9)
        for i,n in enumerate(show):
            x,y=rw(n)
            if n in (192,389):
                end=m(layout(n)+vec(float(C[n]['bearing']))*25)
                d.arrow((x,y),end,RUST,2.3,14)
                d.lines([(x,y),m(layout(n)+vec(YAW[n])*19)],DEEP,1.75,'8 4')
            d.dot(x,y,5,INK,WHITE,1)
            d.tag(x,y+scale*2+21 if n not in (337,386)else y-scale*2-21,str(n),RUST if n in (192,389)else DEEP)
        if a<220:
            p,q=rw(199,-11),rw(199,6);d.line(*p,*q,RUST,1.75,'10 7')
            d.tag(*q,'C',RUST)
    d.bar(x0+43,y0+450,scale,2,10)
    d.tx(x1-18,y0+468,'+X    ↗    game frame rotated '+f'{heading:.1f}°',18,INK,'end',b=True,halo=4)
def plan():
    d=Plate(3,'The living edge','Planting limits in game metres     ·     Existing alignment and land levels     ·     New work restricted to ground cover and three trees','plan and section','Station follows the road. Right offsets are positive. Open ground and all existing trees remain in place.')
    d.sub(65,248,'A    /    Under the trees    ·    1 : 288')
    d.sub(1254,248,'B    /    On the bend    ·    1 : 380')
    block(d,174,235,268,65,1219,layout(204),23.,4000/288,[174,180,185,192,211,217,235],24)
    block(d,334,416,268,1254,2335,layout(375),52.,4000/380,[337,346,353,377,386,389,397,411],-36)
    d.tx(65,797,'Green wash bounds the meadow work. Rust marks the direction of the cross at the two hero eyes. Grey arrows at stems give shadow direction.',23,TEXT)
    d.line(65,821,2335,821,RULE)
    d.sub(65,864,'C    /    Section at 199 m    ·    1 : 80    ·    looking downhill')
    X=735;Y=1390;k=50;H=EYE[199,2]-2.30
    def cut(t,h):return (X+k*t,Y-k*(h-H))
    items=[r for r in data(OUT/'Cuts.csv') if r['s']=='199']
    g=[cut(float(r['right_m']),float(r['H']))for r in items]
    d.poly(g+[(g[-1][0],1428),(g[0][0],1428)],SAND,NONE)
    d.poly(g+[(g[-1][0],1428),(g[0][0],1428)],'url(#cut)',NONE)
    d.lines(g,INK,2.6)
    q=oak[1];x,y=cut(q['right'],q['ground_H'])
    r=random.Random(219)
    for j in range(95):
        u=r.choice(g)
        if abs(u[0]-X)>109:d.line(*u,u[0]-r.uniform(-6,8),u[1]-r.uniform(5,19),HERB,1.9)
    d.line(x,y,x,y-303,'#654a3a',k*.58)
    for i in range(9):
        dx=r.uniform(-150,150)
        d.path(f'M{x} {y-130}Q{x+dx*.27} {y-255} {x+dx} {y-337}',NONE,'#684f3e',r.uniform(4,11))
    a=y-q['top_agl']*k;b=y-q['low_agl']*k;R=k*q['crown_radius']
    mass(d,r,x,(a+b)/2,R*.76,(b-a)*.41,'#354939','#627546','#9e9b55',36)
    d.rect(x-R,a,R*2,b-a,NONE,HERB,1.85,1,'7 6')
    d.vdim(x-R-29,a,y,x-R,'9.40 top')
    d.vdim(x+76,b,y,x,'4.65 to branch')
    d.dim(x-R,x+R,a-18,a,'7.44 crown')
    d.rect(X-100,Y-210,200,210,'#d3ebde',TEAL,2,.79,'6 4')
    d.line(X,Y,X,Y-115,INK,2.2,'5 4');d.dot(X,Y-115,6,INK)
    d.line(X-100,Y,X+100,Y,WARM,7)
    d.vdim(X+51,Y-115,Y,X,'2.30 eye',17,INK)
    d.vdim(X+133,Y-210,Y,X+100,'4.20 clear')
    d.dim(X-100,X+100,1469,Y+2,'4.00 track')
    d.dim(x,X-100,1469,y,'2.85')
    d.level(X+190,Y,'H 49.05 m')
    d.level(X+190,Y-115,'H 51.35 m')
    d.tx(130,1309,'O2',24,INK,b=True)
    d.sub(1337,865,'Set out from road centre')
    for j,v in enumerate(['Tree','Station','Left','Bole Ø','Crown Ø','Top']):
        d.tx([1337,1468,1649,1812,1971,2194][j],921,v,23,TEAL,b=True)
    for i,z in enumerate(oak):
        y=966+41*i
        for j,v in enumerate([z['id'],z['s'],-z['right'],2*z['trunk_radius'],2*z['crown_radius'],z['top_agl']]):
            d.tx([1337,1468,1649,1812,1971,2194][j],y,v if j==0 else f'{v:.2f}',24,INK,f=MONO)
    d.line(1337,1073,2333,1073,RULE)
    d.title(1337,1120,'Room to ride both ways')
    d.p(1337,1162,'Only O2 reaches the lane. Allow 0.87 m of crown over its left edge. The conservative clearance estimate is 4.51 m. Keep growth and wind motion inside the envelope. No collision on grass.',969,24,TEXT,34)
    d.p(1337,1286,'Three proposed stems sit outside the track. Existing trees give the opening its timing. Preserve them even where the first glimpse is partial.',961,24,TEXT,34)
    d.p(1337,1410,'Field checks still required at the shoulder and on the inside of the bend. The section shows the sampled surface and the proposed limits.',963,23,SUB,33)
    d.save('Limits')
if __name__=='__main__':plan()

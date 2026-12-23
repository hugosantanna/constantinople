from atmosphere import *
def ground(d,e,b,r,hero):
    ink(d,list(b[:,[0,2]])+[(1442,580),(-2,580)],'url(#field)')
    # Short parallel marks on the original inclined bank. A few longer sweeps read as grouped shadows.
    strokeset=defaultdict(list)
    for i in range(550 if hero else 130):
        x=r.uniform(-50,1450);t=(r.random()**1.8)
        y=np.interp(x,b[:,0],b[:,2])+t*280
        h=(.4+t)*r.uniform(5,81)
        col=r.choice(['#d3a85c','#6a522d','#d29444','#ecbe62','#473a2d'])
        strokeset[(col,.57)].append((x,y,h,-.061*h))
    strokes(d,r,strokeset,1.8)
    for i in range(31):
        x=r.uniform(-90,1510);y=r.uniform(362,580);k=r.uniform(81,290)
        ink(d,[(x-k,y-6),(x+5,y-13),(x+k,y+2),(x+16,y+11),(x-k*.6,y+1)],'#372e2c',r.uniform(.07,.26))
    # The width measured from the tangent is two metres on each side.
    last=min(699,e.n+100)
    st=np.arange(e.n+4,last+.01,.5)
    def edge(delta,noise=0):
        return [e.draw(layout(q,delta+r.uniform(-noise,noise)),route(q)[2]-2.30)for q in st]
    ink(d,edge(-1.98,.14)+edge(1.98,.14)[::-1],'url(#track)')
    for j in [-1.97,-1.06,-.78,.16,.83,1.46,1.94]:
        w=r.uniform(.07,.21)
        ink(d,edge(j-w,.08)+edge(j+w,.08)[::-1],'#815132' if j<0 or j>.75 else '#fae3aa',r.uniform(.2,.46))
    for j in range(11):
        t=r.uniform(-1.81,1.81)
        d.lines(edge(t,.033),'#f7d38d',r.uniform(.45,1.4),'5 3',.48)
    # The shadow vector runs towards the left of the road under the registered evening sun.
    for i in range(23 if e.n<220 else 10):
        x=r.uniform(310,1610);y=r.uniform(328,561);w=r.uniform(165,511)
        ink(d,[(x,y+12),(x-w,y-11),(x-w*1.03,y-18),(x-w*.51,y-12),(x,y-1)],'#342a32',r.uniform(.15,.38))
    for i in range(350 if hero else 80):
        s=e.n+r.uniform(6,29)
        t=r.uniform(-2,2);h=route(s)[2]-2.29;x,y=e.draw(layout(s,t),h)
        w=r.uniform(.9,5.9)*8/(s-e.n)
        c=r.choice(['#82573b','#794633','#c89260','#ffdfa4'])
        d.line(x,y,x+w,y+r.random(),c,w*.27+.5,a=.78)
        if w>3:d.line(x,y+1.2,x+w*.66,y+1.2,'#573c33',.7)
    for i in range(169 if hero else 25):
        s=e.n+r.uniform(6.5,24);t=r.choice([-1,1])*r.uniform(2.08,5.6);h=route(s)[2]-2.31
        x,y=e.draw(layout(s,t),h);w=F/(s-e.n)
        if x<-11 or x>1460:continue
        H=r.uniform(.049,.248)*w
        d.line(x,y,x-w*.5,y-.05*w,'#3e3629',H/7,a=.59)
        for j in range(14 if hero else 5):
            k=r.uniform(-.22,.22);u=x+w*k;a=H*r.uniform(.35,1.05);lean=r.uniform(-.49,.25)*a
            col=r.choice(['#363626','#433f28','#a87836','#806632','#ffc667'])
            ink(d,[(u-1.4,y),(u+lean*.3,y-.63*a),(u+lean,y-a),(u+1.35,y)],col)
            if a>6 and j%4==0:
                d.line(u,y,u+lean,y-a,'#d6ae6d',.76)
                d.line(u+lean,y-a,u+lean-.17*a,y-1.24*a,'#ffdf93',1.68)
    # Tufts spring out of a broken dark mat. Shrubs leave loose gaps around stones and shallow drains.
    seeds=random.Random(1990+e.n)
    sw=defaultdict(list);stem=defaultdict(list);heads=defaultdict(list)
    for side in [-1,1]:
        for j in range(270 if hero else 118):
            s=e.n+seeds.uniform(6.8,44.0);t=side*seeds.uniform(2.32,16.2)
            h=route(s)[2]-2.32;x,y=e.draw(layout(s,t),h)
            if x<-31 or x>1479 or y>622:continue
            w=F/(s-e.n)
            shade=seeds.choice(['#343929','#323327','#2d3026','#48432b','#464726'])
            if abs(t)>3.1 and j%4==0:
                width=w*seeds.uniform(.24,.89)
                ink(d,[(x-width*2,y-2),(x,y-4),(x+width,y+3),(x-width*.2,y+2)],'#2a2422',.65)
                mass(d,seeds,x,y-w*.093,width,w*.122,shade,'#625d2e','#9a7735',4)
            for i in range(32 if hero else 18):
                X=x+w*seeds.uniform(-.44,.44);Y=y+seeds.uniform(-4.2,4.2)
                H=w*seeds.uniform(.033,.272);lean=H*seeds.uniform(-.73,.42)
                sw[shade,.8].append((X,Y,lean*.6,-H*.75))
                col=seeds.choice(['#958235','#9e8945','#d3a643','#5e602b','#a57933','#746f34'])
                stem[col,.95].append((X,Y,lean,-H))
                if i%5==0:heads[seeds.choice(['#f8c169','#dbab58','#e7c17d']),.9].append((X+lean,Y-H,-H*.11,-H*.18))
    strokes(d,r,sw,2.17);strokes(d,r,stem,.92);strokes(d,r,heads,1.46)
def shrubs(d,e,b,r,hero):
    # Actor boxes supply the plan and height. Irregular foliage silhouettes are illustrative.
    for a in sorted(observed,key=lambda a:-e.reach(xy(a))):
        if a['name']=='Lateen':continue
        z=e.reach(xy(a))
        if not 5<z<720:continue
        u,v=float(a['H0']),float(a['H1'])
        x,y=e.draw(xy(a),u);_,Y=e.draw(xy(a),v)
        w=F*.49*float(a['width'])/z;h=y-Y
        if x<-w or x>1440+w or Y>575 or y<0 or h<1.4:continue
        j=int(min(len(b)-1,max(0,x/4)))
        edge=b[j,2];deep=b[j,3]
        if z>deep+15 and Y>edge+3:continue
        if z>deep+15:y=min(y,edge+3);h=y-Y
        if h<1.1:continue
        a0='#232d27' if z<140 else '#3d4432'
        a1='#475035' if z<140 else '#686043'
        a2='#9c853d' if z<140 else '#a88b52'
        t=a['name']
        if t.startswith('Prospect'):
            left=x-w;right=x+w;roof=Y+.24*h
            d.rect(left,roof,w*2,y-roof,'#5c4038')
            d.rect(x+.21*w,roof,w*.79,y-roof,'#cf8e4e')
            d.rect(left,roof,w*2,h*.052,'#332d2d')
            ink(d,[(left-w*.08,roof),(x-.24*w,Y),(x+.29*w,Y),(right+w*.06,roof)],'#ad5f36')
            ink(d,[(x+.29*w,Y),(x+.16*w,roof),(right+w*.06,roof)],'#e88b46')
            for xx in [.18,.65,1.11,1.62]:
                for yy in [.18,.56]:
                    d.rect(left+w*xx,roof+yy*h,w*.15,.12*h,'#31282b')
                    d.rect(left+w*xx,roof+(yy+.12)*h,w*.16,.018*h,'#dfa464')
        elif t in ('DistantTree0','DistantTree1'):
            d.line(x,y,x,Y+.25*h,'#46372c',max(.87,w*.14))
            p=[];q=[]
            for j in range(19):
                k=j/18.;a3=w*(sin(math.pi*k)**.54)*(.33+.85*k)
                p.append((x-a3*r.uniform(.88,1.05),Y+k*.91*h))
                q.append((x+a3*r.uniform(.81,1.02),Y+k*.91*h))
            ink(d,p+q[::-1],a0);ink(d,q+[ (x,Y+.78*h),(x+.16*w,Y+.25*h)],a1)
            d.lines(q,a2,min(w*.11,1.6))
            if w>5:leaf(d,x-.14*w,Y+.56*h,.54*w,h*.29,a0,j)
        else:
            tree=t.startswith('Distant')
            if tree:d.line(x,y,x-.15*w,Y+h*.25,'#423133',w*.135)
            k=.37 if tree else .45
            if w>6 and hero:mass(d,r,x,Y+.48*h,.93*w,k*h,a0,a1,a2,6)
            else:leaf(d,x,Y+.49*h,.87*w,k*h,a0 if w<8 else a1,int(x))
def crown(d,e,r):
    for a in oak[::-1]:
        p=xy(a);t=e.reach(p)
        if t<1:continue
        y0=a['ground_H'];ylow=y0+a['low_agl'];ytop=y0+a['top_agl']
        x,y=e.draw(p,y0);u,v=e.draw(p,ylow);X,Y=e.draw(p,ytop)
        if Y>575 or x<0 and v<0:continue
        w=a['trunk_radius']*F/t;R=a['crown_radius']*F/t;H=v-Y
        ink(d,[(x-w*1.8,y),(x-w,y-.07*(y-Y)),(u-.72*w,v),(u+.39*w,v),(x+.86*w,y-.07*(y-Y)),(x+w*1.21,y)],'#241f21')
        d.line(x+w*.69,y,u+w*.37,v,'#826046',w*.18)
        for i in range(11):
            q=r.uniform(-.8,.8);h=(.53+.25*r.random())*H
            tx=u+R*q;ty=Y+h
            d.path(f'M{x} {y-(y-v)*.46}Q{u+q*R*.12} {v-H*.07} {tx} {ty}',NONE,'#282323',w*r.uniform(.21,.75))
            d.line(tx,ty,tx+R*.18,ty-.19*h,'#332628',w*.144)
        for i in range(40):
            q=r.uniform(-.78,.78);h=r.uniform(.14,.83)
            mass(d,r,u+q*R,Y+h*H,R*r.uniform(.12,.26),H*r.uniform(.12,.24),'#16211f','#2a3223','#807738',6)
def scene(d,n,x,y,w,hero=False):
    e=Eye(n);r=random.Random(1827+n);b=np.asarray(skyline[str(n)])
    with d.group(f'ride-{n}',f'transform="translate({x},{y}) scale({w/1440})"'):
        with d.clip(0,0,1440,576):
            sky(d,e);ripple(d,e,b)
            with d.group('hills'):city(d,e,b);planting(d,e)
            with d.group('shore'):wall(d,e);ships(d,e);fort(d,e)
            with d.group('ground'):ground(d,e,b,r,hero)
            with d.group('vegetation'):shrubs(d,e,b,r,hero);crown(d,e,r)
    d.rect(x,y,w,w*.4,NONE,INK,1.6)
def plate(first):
    n=192 if first else 389
    t='A   /   Through the trees' if first else 'B   /   On the open bend'
    d=Plate(1 if first else 2,t,'A measured ride at sunset     ·     72° horizontal field     ·     4° down     ·     2.30 m saddle eye     ·     Same sky and light throughout','rider perspective','Original drawing   /   Lateen rig positions are one instant. The two short wall ties remain a separate proposal.')
    e=Eye(n);u,v=e.point(M['03']);r=norm(e.o[:2])
    d.sub(65,243,f'{n} m     /     heading {e.yaw:.2f}°     /     eye H {e.o[2]:.2f} m')
    d.tx(2335,243,f'Hagia Sophia     ·     {r/1000:.2f} km     ·     cross at {u/14.4:.1f}% of width',23,TEAL,'end',b=True)
    scene(d,n,65,262,2270,True)
    for j,s in enumerate([180,185,193]if first else[346,386,602]):
        x=65+j*771
        d.sub(x,1215,f'{s} m',21,RUST)
        d.tx(x+100,1215,{180:'Existing cypress hides the dome',185:'First sliver of lead above the trees',193:'G1 lamp clears the foreground',346:'A second opening over the Horn',386:'The dome passes through centre',602:'Near roofs rise into the view'}[s],22,TEXT,b=True)
        scene(d,s,x,1230,665)
    d.save('Trees'if first else 'Bend')
if __name__=='__main__':
    for i in sys.argv[1:] or ['1','2']:plate(i=='1')

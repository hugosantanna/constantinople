from brush import *
from cover import lane,fork,sector,paths
def polyfill(d,p,f,m,edge=NONE,l=1,a=1,dash=''):
    q=[]
    for g in bezpoly(p):
        for r in [g.exterior,*g.interiors]:
            q.append('M'+'L'.join(f'{x:.2f} {y:.2f}'for x,y in map(m,r.coords))+'Z')
    if len(q):d.add('<path fill-rule="evenodd" d="'+''.join(q)+'" '+paint(f,edge,l,a,dash)+'/>' )
def masks():
    d=Page(3,'Beyond the old verges','Two connected approaches     ·     180–235 m and 337–430 m     ·     Survey station increases toward the water','meadow limits','The outer line encloses an overlapping blend. Do not draw a hard green boundary at the limit.')
    d.sub(65,250,'Game plan    /    1 : 880    ·    +X right    ·    +Y down')
    k=4000/880
    def m(q):return 117+k*(q[0]+1551),315+k*(q[1]+1533)
    d.rect(65,277,1567,1200,'#f0ebd9',RULE)
    with d.clip(65,277,1567,1200):
        polyfill(d,unary_union([Polygon(q['shell'],q['holes'])for q in read(HERE/'FieldLimits.json')['active_polygons']]),'#b7c495',m,'#608361',1.7,1,'7 5')
        polyfill(d,base,'#5f8058',m,DEEP,1.6)
        r=random.Random(938)
        for i in range(0,len(pos),79):
            x,y=m(pos[i]);h=ht[i]
            leaf(d,x,y,4+h*4,1.5+h*3,('#6c873f' if kind[i]!='straw' else '#ab863c'),i,.38,8)
        for n,c in [(192,TEAL),(386,SLATE),(389,RUST)]:
            e=Lens(n);w=e.o[:2]
            for theta in [e.yaw-36,e.yaw+36]:
                d.line(*m(w),*m(w+vec(theta)*100),c,2,'9 6')
            q=[m(w+vec(th)*100)for th in np.linspace(e.yaw-36,e.yaw+36,80)]
            d.lines(q,c,2,'9 6')
        for dist in [45,100]:
            pts=[m(T.o[:2]+vec(th)*dist)for th in np.linspace(30,67,90)]
            d.lines(pts,DEEP,2.5)
        for th in (30,67):d.line(*m(T.o[:2]+vec(th)*45),*m(T.o[:2]+vec(th)*100),DEEP,2.5)
        for g in homes:
            polyfill(d,Polygon(g['roof']),'#b8a58e',m,'#7e6c57',1)
        for g in cottages:
            polyfill(d,Polygon(g['roof']),RUST,m,'#70452f',1.7)
        for g in orch:d.dot(*m(xy(g)),g['radius']*k,DEEP)
        for p in paths:d.lines([m(q)for q in p['xyz']],'#a67945',4)
        for x in read(V/'Oaks.json'):d.dot(*m(xy(x)),k*x['crown_radius'],DEEP,WHITE,1)
        tr=[m(q)for q in EYE[146:575,:2]]
        d.lines(tr,'#81643f',k*4+2.2);d.lines(tr,'#edd1a0',k*4);d.lines(tr,'#886b46',1.45,'8 4')
        for n in [180,192,235,302,337,346,389,405,430,455,490]:
            x,y=m(EYE[n])
            dx,dy={180:(0,-51),192:(0,52),235:(0,-57),302:(-7,55),337:(0,-52),346:(-8,51),389:(26,-57),405:(-56,-4),430:(-55,2),455:(-54,-4),490:(-53,9)}[n]
            d.dot(x,y,4,INK);d.line(x,y,x+dx,y+dy,INK,1.3);d.tag(x+dx,y+dy,str(n),RUST if n in [192,389]else DEEP)
        d.tx(181,974,'A    /    first opening',29,INK,b=True)
        d.tx(181,1021,'100 m fans every metre along the bend',23,SUB)
        d.tx(181,1086,'B    /    through the turn',29,INK,b=True)
        d.tx(181,1130,'The two solid arcs isolate the 45–100 m',23,SUB)
        d.tx(181,1163,'strip in the diagnostic lens.',23,SUB)
        d.tx(181,1262,'4 m riding surface remains clear',23,TEAL,b=True)
        d.tx(181,1304,'Tread blends from 159 m through 548 m.',22,SUB)
        d.bar(178,1417,k,4,80)
    X=1684
    d.title(X,319,'Read the overlap',37)
    for j,(c,name) in enumerate([('#b7c495','New rough meadow'),('#5f8058','Retained low verges'),(RUST,'Two orchard cottages'),(DEEP,'Orchard crowns and old oaks')]):
        d.rect(X,355+j*46,45,25,c)
        d.tx(X+65,378+j*46,name,24,INK)
    d.line(X,553,2335,553,RULE)
    d.sub(X,605,'Measured off-track area')
    for j,(a,b) in enumerate([('All v1 verges','1,740 m²'),('Additional ground','38,027 m²'),('Gross blend area','39,767 m²')]):
        y=657+j*43;d.tx(X,y,a,24,INK,b=j==2);d.tx(2320,y,b,24,TEAL,'end',b=True)
    d.p(X,804,'After the existing roofs and hard surfaces are excluded, 38,858 m² remain. Scatter unevenly and combine clumps at distance.',635,23,TEXT,34)
    d.line(X,955,2335,955,RULE)
    d.sub(X,1009,'389 m    /    open bend')
    d.p(X,1059,'Inside the 100 m field, 185 m² fell within the old verge polygons. The new plan assigns 5,767 m² to varied meadow cover and 144 m² to orchard access and roof aprons.',637,23,TEXT,34)
    d.p(X,1246,'Keep sparse ground visible through the blades. Overlap the two heights on the original edge. Break up the outer transition in shallow, overlapping curves.',637,23,TEXT,34)
    d.tx(X,1455,'Set-out in FieldLimits.json',24,TEAL,b=True)
    d.save('Limits')
def transect():
    d=Page(4,'A broken edge in the light','A low root mat, flowering pockets and uneven taller stalks     ·     Height limits above sampled grade     ·     No planting in the 4 m lane','grass section','Planting heights are proposed envelopes. Preserve the original slope, track collision and v1 planting.')
    d.sub(65,254,'Across station 405    /    1 : 32    ·    looking downhill')
    r=random.Random(891);k=125
    X=1200;Y=658;z=EYE[405,2]-2.3
    def f(t):return (X+k*t,Y-k*(H(layout(405,t))-z))
    offsets=np.arange(-8.8,8.81,.05)
    q=[f(t)for t in offsets]
    d.poly(q+[(q[-1][0],830),(q[0][0],830)],SAND,NONE)
    d.poly(q+[(q[-1][0],830),(q[0][0],830)],'url(#cut)',NONE)
    d.lines(q,INK,2)
    roadq=[f(t)for t in np.arange(-2,2.01,.05)]
    d.lines(roadq,WARM,7)
    for a,b in [(-5.15,-2.24),(2.38,3.62)]:
        left=f(a);right=f(b)
        d.lines([left,right],DEEP,7)
        d.line(left[0],left[1]-37,right[0],right[1]-37,DEEP,1.25,'6 5')
    def sprig(x,y,h,c):
        a=r.uniform(-.55,.44)*h
        d.path(f'M{x} {y}q{a*.09} {-h*.77} {a} {-h}',NONE,c,r.uniform(.65,1.6))
        if h>66:
            for j in range(6):
                b=.79+j*.04
                d.line(x+b*b*a,y-h*b,x+b*b*a+(-1)**j*5,y-h*b-7,BRASS,1.26)
    for t in offsets:
        if abs(t)<2.04:continue
        x,y=f(t);maxh=min(.85,.11+max(0,abs(t)-2.1)*.72)
        Hh=maxh*(.61+.36*sin(t*4.6))
        for i in range(17):
            h=k*r.uniform(.06,max(.12,Hh))
            sprig(x,y,h,r.choice(['#394726','#637b2e','#98823f','#b28843']))
        if 4<abs(t)<6 and r.random()<.52:sprig(x,y,k*r.uniform(.72,1.08),'#b88b3d')
        if (abs(t+3.26)<.25 or abs(t-5.88)<.35 or abs(t-7.4)<.7):
            canopy(d,r,x,y-25,23,22,1)
    for t in [-7.6,6.9]:
        x,y=f(t)
        canopy(d,r,x,y-74,87,76)
    d.vdim(X+72,Y-k*2.30,Y,X,'2.30 m saddle eye',22,DEEP)
    d.dot(X,Y-k*2.30,7,RUST,WHITE,1.3)
    d.dim(X-250,X+250,796,(f(-2)[1],f(2)[1]),'4.00 m clear',22)
    d.tx(86,357,'Low scrub',29,INK,b=True)
    d.tx(86,397,'Scattered to 1.35 m',22,SUB)
    d.tx(453,357,'Dry seed sprays',29,INK,b=True)
    d.tx(453,397,'0.68–0.94 m, tips to 1.08 m',22,SUB)
    d.tx(1437,333,'Low clover and herbs',26,INK,b=True)
    d.tx(1437,370,'0.10–0.35 m',22,SUB)
    d.tx(1964,333,'Green blades',26,INK,b=True)
    d.tx(1964,370,'0.32–0.64 m',22,SUB)
    d.line(65,877,2335,877,RULE)
    d.sub(65,933,'Orchard path    /    1 : 200    ·    a branch off the existing road')
    K=20
    def m(a):return 161+(a[0]+1326)*K,994+(a[1]+1367.5)*K
    with d.clip(65,960,1190,525):
        d.rect(65,960,1190,525,'#e8e7d0')
        for g in range(150):
            x,y=r.uniform(66,1250),r.uniform(972,1484)
            foliage_use(d,x,y,r.uniform(9,40),r.uniform(6,16),'#98a160',g,a=.38)
        for g in orch:
            x,y=m(xy(g))
            d.dot(x,y,g['radius']*K,'#697f45','#38583d',1.5,.78)
            d.tag(x,y,g['id'],DEEP)
        for a in paths:
            d.lines([m(q)for q in a['xyz']],'#a97843',K*1.2+2)
            d.lines([m(q)for q in a['xyz']],'#dfbf8c',K*1.2-.4)
        d.lines([m(q)for q in EYE[430:474]],'#c59f68',K*4)
        d.lines([m(q)for q in EYE[430:474]],INK,1.5,'6 4')
        for f0 in cottages:
            p=[m(q)for q in f0['roof']]
            d.poly(p,'#b16642',INK,2)
            d.poly([m(q)for q in f0['wall']],NONE,WHITE,1.3,1,'4 4')
            d.lines([m(q)for q in f0['ridge']],INK,2)
            d.tag(*m(xy(f0)),f0['id'],RUST)
            d.dot(*m(f0['door']),7,DEEP,WHITE,2)
        d.tag(*m(EYE[455]),'455')
        d.tx(353,1056,'1.20 m footpath',22,DEEP,b=True,halo=5)
        d.bar(325,1441,K,4,8)
    d.tx(1325,1010,'H1   /   C1 kit',24,RUST,b=True)
    d.tx(1325,1050,'5.10 × 5.50 m',22,INK)
    d.tx(1325,1087,'Turn 171°',22,INK)
    d.tx(1325,1158,'H2   /   C3 kit',24,RUST,b=True)
    d.tx(1325,1196,'5.50 × 4.30 m',22,INK)
    d.tx(1325,1233,'Turn 152°',22,INK)
    d.p(1325,1310,'Game +X right, +Y down. Dots mark the door centres. Retain every existing hedge and garden.',340,21,SUB,29)
    d.title(1730,1010,'Layer the original edges',29)
    d.p(1730,1064,'The dark line follows the old short verge. Keep that layer. Stagger fresh cover into it, starting low at the track and rising unevenly beyond the shoulder.',574,23,TEXT,34)
    d.p(1730,1264,'Use the field values for density and variation. Plant naturally grouped tufts, deeper shadow under leaves, a few open soil pockets and occasional exposed stones.',581,23,TEXT,34)
    d.save('Sections')
if __name__=='__main__':masks();transect()

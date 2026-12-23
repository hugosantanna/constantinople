from brush import *
from herbs import wild,atmosphere
import ride as oldride
def tightback(d):
    e=T
    d.rect(0,0,2560,1092,'url(#tightbay)')
    # Working wall and the actual crossing in this slice.
    for f in ('West','East'):
        v=[a for a in data(Z/'Curtain.csv')if a['run']==f]
        for a,b in zip(v,v[1:]):
            if min(e.reach(xy(a)),e.reach(xy(b)))<30:continue
            p,q=e.draw(xy(a),0),e.draw(xy(b),0);m,n=e.draw(xy(a),10),e.draw(xy(b),10)
            ink(d,[m,n,q,p],'#846051');d.line(*p,*q,'#4a433d',3)
    r=random.Random(14);wave=defaultdict(list)
    for j in range(2950):
        x=r.uniform(0,2560);y=r.uniform(603,915)
        wave[r.choice(['#b49c8d','#aa9783','#645962','#74696a'])].append(f'M{x:.1f} {y:.1f}l{r.uniform(.5,19):.1f} -.33')
    blade_segments(d,wave,1)
    a,b=[T.draw(v[:2],.65)for v in [bar['Start'],bar['Far']]]
    d.line(*a,*b,'#393638',3,'6 2')
    for i in range(52):
        t=i/52;p=a*(1-t)+b*t;d.rect(p[0],p[1]-2,7,4,'#815946')
    # The historical fort remains. This is the block outline measured in Hillside01.
    for x,y,w,h in [(1388,622,199,209),(1488,724,411,142),(1520,702,174,120)]:
        d.rect(x,y,w,h,'#674c42');d.rect(x+.51*w,y,w*.49,h,'#a97553')
        for v in [.11,.19,.5,.76]:
            d.rect(x,y+h*v,w,5,'#4d3d36');d.rect(x,y+h*v+4,w,2,'#c69265')
        for j in range(int(w/16)):d.rect(x+16*j,y-7,11,9,'#9d6a46')
        for j in range(int(w/32)):d.rect(x+32*j+9,y+h*.28,9,16,'#2a2220')
    ink(d,[(1514,705),(1606,670),(1700,706)],'#923a25')
    ink(d,[(1606,670),(1635,705),(1700,706)],'#d07745')
    for a in homes:
        if a['origin']!='Existing' or e.reach(xy(a))<70:continue
        p=np.array(a['roof']);t=e.draw(p,a['He']);q=e.draw(p,a['H0']);x,y=e.draw(xy(a),a['H1'])
        if not -80<x<2640:continue
        l,u=np.min(t[:,0]),np.max(t[:,0]);w=u-l;h=q[:,1].max()-t[:,1].mean()
        d.rect(l,t[:,1].mean(),w,h,'#564638')
        d.rect(l+w*.63,t[:,1].mean(),w*.37,h,'#c59e70')
        for m in range(4):
            for j in range(2):d.rect(l+w*(m*.22+.08),t[:,1].mean()+h*(.2+j*.37),w*.068,h*.16,'#292420')
        ink(d,[(l-3,t[:,1].mean()),(x-w*.16,y),(x+w*.11,y),(u+3,t[:,1].mean())],'#974629')
    for a in sorted(trees,key=lambda a:-T.reach(xy(a))):
        z=e.reach(xy(a))
        if z<15:continue
        x,y=e.draw(xy(a),float(a['H0']));_,Y=e.draw(xy(a),float(a['H1']))
        w=float(a['width'])*T.f*.5/z
        if not -w<x<2560+w or Y>1095:continue
        h=y-Y
        if a['name'].startswith('Distant'):
            d.line(x,y,x,Y+h*.14,'#3c3022',w*.11)
            if a['name'] in ('DistantTree0','DistantTree1'):
                leaf(d,x,Y+h*.5,w*.71,h*.39,'#192421',int(y));leaf(d,x+w*.22,Y+.47*h,w*.5,h*.37,'#2f3424',int(x))
                continue
        canopy(d,r,x,Y+h*.46,w,h*.39,0 if z<128 else 1)
def backdrop(d,e):
    if e is T:
        low_ground(d,e)
        return
    with d.group('existing-ridge','transform="scale(.888888889) translate(0 117)"'):
        e0=old.Eye(389)
        b=np.array(old.skyline['389'])
        d.rect(0,-118,1440,363,'url(#tintsky)')
        atmosphere(d)
        old.ripple(d,e0,b);old.city(d,e0,b);old.planting(d,e0)
        old.wall(d,e0);old.ships(d,e0);old.fort(d,e0)
    low_ground(d,e)
    with d.group('existing-slope','transform="scale(.888888889) translate(0 117)"'):
        oldride.shrubs(d,e0,b,random.Random(14),True)
    road(d,e)
def field(d,e):
    backdrop(d,e)
    if e is T:tightback(d);
    if e is T:
        # Foreground starts on the surveyed shelf, covering the buried portions of older trees.
        grid=np.arange(0,2561,12)
        line=[]
        for x in grid:
            q=e.ray(x);z=np.arange(46,127);p=e.o[:2]+q*z[:,None]
            line.append((x,min(e.draw(p,H(p))[:,1])))
        ink(d,[(0,line[0][1])]+line+[(2563,line[-1][1]),(2563,1093),(0,1093)],'url(#meadow)')
    orchard_trees(d,e,False);homes2(d,e);orchard_trees(d,e,True)
    grasses(d,e)
    wild(d,e)
def view(d,e,key,x,y,k,lo=0):
    with d.group(key,f'transform="translate({x} {y-lo*k}) scale({k})"'):
        with d.clip(0,lo,e.width,e.height-lo):
            d.add(f'<g id="{key}-art">')
            field(d,e)
            d.add('</g>')
def rider():
    d=Page(1,'Grass to the water','The whole 389 m rider view     ·     72° horizontal     ·     4° down     ·     eye 2.30 m above the track     ·     sunset at 677 s','field revision','Drawing at the existing rider camera. Retain the lane, both banks and all issue 1 planting.')
    k=2112/1280
    view(d,R,'rider',144,243,k)
    d.tx(144,1480,'Seed heads break the near edge. The grass changes with the shade and continues past the first bend.',26,INK,b=True)
    d.tx(2256,1480,'389 m   /   58.97°   /   H 37.76 m',23,RUST,'end',b=True)
    d.save('Rider',('Rider1280',144,243,2112,1188,1280,720))
def close():
    d=Page(2,'A field below the rider','Full lower band of the 37° study above     ·     Right-hand detail below     ·     Same rider position as sheet 01','foreground detail','Diagnostic crop of the 389 m eye. This lens is for comparison only. No field-of-view change in play.')
    d.sub(65,251,'A    /    Full width    ·    rows 611–1091')
    x=65;y=279;k=2270/2560;lo=611
    view(d,T,'tight',x,y,k,lo)
    d.sub(65,767,'B    /    Right edge    ·    columns 1750–2559    ·    rows 775–1091')
    with d.clip(65,802,1701,665.7):
        d.add(f'<use xlink:href="#tight-art" transform="translate({65-1750*2.1} {802-775*2.1}) scale(2.1)"/>')
    d.title(1816,856,'The last green strip',32)
    d.p(1817,907,'The plain shelf begins about 45 m from the camera. Cut through its edge with broken stalks and fine sprays of seed, then lower them under the fruit trees.',494,24,TEXT,35)
    d.p(1817,1144,'Keep the two cottage roofs among existing bushes. The track below them branches to both doors at 455 m.',490,24,TEXT,35)
    d.p(1817,1347,'No added building on the wooded lower bank. The original fort and chain remain.',490,22,SUB,32)
    d.save('Bank',('Bank2560',65,279,2270,481*k,2560,481))
if __name__=='__main__':
    if '1'in sys.argv:rider()
    if '2'in sys.argv:close()

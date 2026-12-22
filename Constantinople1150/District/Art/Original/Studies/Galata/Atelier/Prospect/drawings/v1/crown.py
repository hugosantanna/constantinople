"""Measured upper envelopes and the 40.657 degree section through the pier and dome."""
from folio import *
from scipy.ndimage import maximum_filter1d
def shape(k):
    a=np.array(FLATS[k]['pier']);u,z=a.T
    # Sparse vertices on the towers need a local upper envelope below their caps.
    if k.startswith('Tower')or k.startswith('LightWall')or k=='Landmark_Eirene':
        z=maximum_filter1d(z,size=3 if k=='Landmark_Eirene' else 7)
    elif k=='GreatDome':
        z=maximum_filter1d(z,size=3)
    return u,z
def elevation(d):
    x=lambda u:996+u*8
    y=lambda h:792-(h-34.2)*8
    d.title(66,258,'First Hill    /    Elevation along 40.657°')
    d.sub(1495,254,'Upper envelopes   ·   1∶500',an='end')
    with d.group('church-height'):
        for h in [34.2,59.78,75.68,90.80,96.36]:
            d.line(560,y(h),1461,y(h),RULE,1,'6 7')
            d.level(1457,y(h),'+'+num(h,2),s=18)
        def trace(k,h0,c):
            u,z=shape(k)
            q=[(x(xx),y(h))for xx,h in zip(u,z)]
            d.poly(q+[(x(u[-1]),y(h0)),(x(u[0]),y(h0))],c,LINE,1.32)
        d.rect(x(-49),y(57.2),98*8,23*8,'#e4cfae',LINE,1.4)
        for k in ['CrownEN','CrownES','CrownWS','CrownWN','CrownHall180','CrownHall0']:trace(k,55.33,'#a7876d')
        trace('Sanctuary',43,'#c69977');trace('WestWindow',46.66,'#ceaa85')
        trace('DomeTransitions',57.85,'#c39976')
        for k in ('Axial180','Axial0'):trace(k,56.82,'#918977')
        for k in ('Tower_WS','Tower_EN','Tower_ES','Tower_WN'):trace(k,34.2,'#cfa781' if k!='Tower_WN'else'#e5c8a1')
        for k in ('LightWall.1','LightWall.2'):trace(k,57.24,'#d2b89a')
        trace('GreatDome',74.422,'#6a797e')
        u,z=shape('GreatDome')
        q=[(x(xx),y(h))for xx,h in zip(u,z)if h>90.88]
        if q:d.lines(q,BRASS,2)
        d.line(x(-19.7),y(78.74),x(19.7),y(78.74),BONE,2)
        d.line(547,y(34.2),1460,y(34.2),INK,2)
        d.line(x(0),y(96.36)-17,x(0),y(34.2)+10,RUST,1.4,'14 6 2 6')
        d.dim(x(-19.704),x(19.704),694,y(74.42),'39.408    /    max. drum')
        d.leader((x(-13),y(86.6)),(765,331),(588,331),'Lead skin',19)
        d.leader((x(42.2),y(59.02)),(1353,530),(1410,530),'Roof',18)
        d.tx(1010,767,'O   /   nave floor',19,INK,b=True)
        d.tx(582,827,'Orthographic, looking inland. Fine lines show individual upper edges in the baked city.',20,SUB)
        d.bar(597,728,8,4,20)
    # Upper contour of the secondary church at the same orientation, reduced scale.
    d.sub(68,317,'Hagia Eirene   /   1∶800')
    t,z=shape('Landmark_Eirene');u=5*(t-t.min())+83
    q=list(zip(u,628-(z-33.05)*5))
    d.poly(q+[(u[-1],628),(u[0],628)],'#b9aa91',LINE,2.2)
    d.line(68,628,516,628,INK,1.7)
    d.leader(q[np.argmax(z)],(199,386),(82,386),'H 71.53',20)
    d.dim(u[0],u[-1],671,629,f'{(t[-1]-t[0]):.2f}    /    projected')
    d.p(68,726,'Its higher dome is offset from the centre of the box. Follow the crest coordinates in Markers.csv.',436,21,SUB,31)
    d.line(1579,247,1579,820,RULE)
    d.title(1620,273,'Keep the cap low')
    d.p(1620,320,'Only 3.36° separate the cross from eye level. The lead cap itself ends at 3.16°. Keep the small break where the cap meets the drum.',685,22,SUB,32)
    d.sub(1620,457,'Cap ordinates    /    VaultLead')
    data=list(csv.DictReader(open(SRC/'Lead.csv')))
    data=[(float(t['h']),float(t['max_radius']))for t in data if t['finish']=='VaultLead']
    for j in [0,1]:
        X=1622+j*341
        d.line(X,481,X+299,481,RULE)
        d.tx(X,513,'H',20,TEAL,b=True);d.tx(X+158,513,'Radius',20,TEAL,b=True)
        for i,h in enumerate([[79.03,79.65,80.24,84.68],[86.67,88.62,89.51,90.54]][j]):
            z,r=min(data,key=lambda t:abs(t[0]-h))
            d.tx(X,555+37*i,num(z,3),23,TEXT,f=MONO);d.tx(X+158,555+37*i,num(r,3),23,TEXT,f=MONO)
    d.line(1620,694,2270,694,RULE)
    d.p(1620,738,'Use the measured crest in three directions. The infill below each outline is illustrative. Preserve the paired half-domes and corner shoulders.',691,21,SUB,30)
def raysection(d):
    x=lambda r:126+r*1.25
    y=lambda h:1354-h*5
    h0=EYE[-1];r=MARK[2]['range_m'];delta=96.36-h0
    d.line(65,845,2335,845,RULE)
    d.title(65,926,'Jetty to centre of dome')
    d.sub(66,970,'Distance 1∶3200    /    Height 1∶800    /    4× vertical')
    a=typed('SectionHagia',{})
    p,q=np.array([[t['from_eye'],t['h']]for t in a]).T
    w=np.interp(0,q[220:250],p[220:250])
    u=x(w);c=x(r)
    with d.group('section-threshold'):
        d.rect(x(0),y(.0),u-x(0),110,LAKE)
        d.rect(x(0),y(.0),u-x(0),110,'url(#waves)')
        points=list(zip(x(p),y(q)))+[(c,y(-22)),(x(0),y(-22))]
        d.poly(points,'#d9ccaa',LINE,1.25);d.poly(points,'url(#cut)',NONE,a=.56)
        d.line(75,y(0),c,y(0),TEAL,1,'11 8')
        # Separate occupied roof controls cut by this section from lateral context.
        ln=LineString([EYE[:2],[0.,0.]])
        for t in PLOTS:
            m=Polygon(t['eaves']).intersection(ln)
            if m.is_empty:continue
            dd=np.linalg.norm(np.array(m.coords)-EYE[:2],axis=1)
            d.rect(x(min(dd)),y(t['h_ridge']),1.25*np.ptp(dd),(t['h_ridge']-min(np.interp(min(dd),p,q),t['h_foot']))*5,LINE)
        d.rect(x(583.9),y(1.35),8.25,1.2,LINE)
        d.rect(x(590.5),y(HAP),20,18,LINE)
        d.rect(x(593),y(8.37),11.5,24.1,TERRA)
        d.rect(x(616.2),y(10.10),3.3,50.5,LINE)
        d.rect(c-50,y(59.78),100,131,'#c4a581',LINE,1.5)
        d.rect(c-28,y(75.68),56,85,'#a78a6d',LINE,1)
        data=list(csv.DictReader(open(SRC/'Lead.csv')))
        t=[(float(t['h']),float(t['max_radius']))for t in data if t['finish']=='VaultLead']
        t.sort()
        d.poly([(c-24.6,y(74.42))]+[(c-1.25*m,y(h))for h,m in t]+[(c+1.25*m,y(h))for h,m in reversed(t)]+[(c+24.6,y(74.42))],SLATE,INK,1.1)
        d.line(c,y(90.65),c,y(96.36),INK,2)
        for h,col,dsh in [(59.78,TEAL,'10 6'),(96.36,RUST,'')]:
            d.line(x(0),y(h0),c,y(h),col,2,dsh)
        d.rect(83,y(1.32),87,6,LINE)
        d.line(102,y(1.32),102,y(-3),LINE,4)
        mark(d,x(0),y(h0),RUST,4)
        d.leader((x(0),y(h0)),(164,1229),(234,1229),'H 2.94    /    eye',20)
        d.leader((x(616.2),y(10.10)),(972,1280),(1106,1280),'Curtain',18)
        d.leader((x(592.39),y(0)),(835,1401),(672,1401),'Bank  592.39',19)
        d.leader((x(1452),y(45.6)),(1868,1177),(1716,1177),'Roof plots',18)
        d.leader((x(1030),y(h0+1030/r*delta)),(1339,971),(1096,971),'To cross   /   3.361°',21,RUST)
        d.leader((x(913),y(h0+913/r*(59.78-h0))),(1345,1246),(1190,1246),'To low roof   /   2.046°',20,TEAL)
        d.level(c+52,y(96.36),'+96.36');d.level(c+52,y(59.78),'+59.78')
        d.level(c+52,y(34.2),'+34.20');d.level(c+52,y(0),'±0.00')
        d.dim(x(0),c,1500,y(-22),'1590.81 m to the dome axis')
        d.tx(1440,1417,'Only terrain and selected section cuts shown',18,LINE,'middle',b=True,halo=6,bg='#d9ccaa')
def plate():
    d=Sheet(6,'The dome on the ridge','The existing church fixes the scale of the city. The waterline, the curtain and each step of the ridge stay below its shoulders.','Sightline  /  section','Source heights in measured game metres   ·   Cross and cap have separate controls   ·   Ground sampled every 2.50 m')
    elevation(d);raysection(d);d.save('Crown')
if __name__=='__main__':plate()

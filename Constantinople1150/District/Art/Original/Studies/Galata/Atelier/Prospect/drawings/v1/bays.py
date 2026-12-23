"""Selected front elevations and stair return for the two busiest reaches."""
from folio import *
A=LOTS['W3'];G=next(t for t in TOWERS if t['id']=='G1')
K=40
def face(d):
    x=lambda u:648+u*K
    y=lambda h:707-h*K
    d.title(66,257,'W3    /    Front from the Horn')
    d.sub(1247,255,'1∶100   ·   U right',an='end')
    with d.group('W3-front'):
        for t in A['sheds']:
            b,e=t['u0'],t['u1'];m=(b+e)/2;c=roofink(t)
            g=t['ridge_along']=='v'
            q=[(x(b),y(HAP)),(x(e),y(HAP)),(x(e),y(t['eave']))]
            if g:q.append((x(m),y(t['ridge'])))
            q.append((x(b),y(t['eave'])))
            d.poly(q,'#edd8b6',LINE,2.4)
            d.poly(q,'url(#rock)',NONE)
            d.rect(x(b),y(HAP),t['width']*K,-.42*K,'#c29669',LINE,1.2)
            r,s=x(b-.28),x(e+.28)
            if g:
                d.lines([(r,y(t['eave'])),(x(m),y(t['ridge'])),(s,y(t['eave']))],LINE,12)
                d.lines([(r,y(t['eave'])-1),(x(m),y(t['ridge'])-1),(s,y(t['eave'])-1)],c,8)
            else:
                d.rect(r,y(t['ridge']),s-r,(t['ridge']-t['eave'])*K,c,LINE,1.8)
                d.rect(r,y(t['ridge']),s-r,(t['ridge']-t['eave'])*K,'url(#tiles)')
                d.line(r,y(t['eave']),s,y(t['eave']),LINE,5.7)
            d.line(x(b),y(t['eave'])+4,x(e),y(t['eave'])+4,'#b88a61',4)
            e0=x(m-t['door_width']/2);w0=t['door_width']*K;top=y(HAP+t['door_height'])
            d.rect(e0,top,w0,y(HAP)-top,'#493a32',LINE,2.1)
            d.rect(e0-6,top-7,w0+12,7,'#80573e')
            d.tx(x(b+1.35),top+57,t['id'],19,INK,'middle',MONO,True)
            d.dim(x(b),x(e),326,y(t['eave'])-8,f"{t['width']:.2f}")
        d.rect(x(-12.5),y(HAP),25*K,y(-1.2)-y(HAP),'#d8bd92',LINE,2)
        d.rect(x(-12.5),y(HAP),25*K,y(-1.2)-y(HAP),'url(#bands)')
        for u in [A['stair_u']-1.2]:
            d.rect(x(u),y(HAP),2.4*K,y(HDECK)-y(HAP),SAND,LINE,2)
            for h in np.linspace(HAP,HDECK,13):d.line(x(u),y(h),x(u+2.4),y(h),LINE,1)
        d.rect(x(-12.15),y(1.35),24.3*K,.24*K,DECK,LINE,1.9)
        for a in A['posts']:
            xp=x(a['u']);yp=y(a['h'])
            d.rect(xp-4.4,yp,8.8,y(-1.2)-yp,'#966343',LINE,1.4)
            if a['h']>3:
                d.rect(xp-4,yp-18,8,18,LINE)
                d.dot(xp,yp-18,7,AMBER,LINE,2)
        for a in [-9,-2.25,6,9.2]:d.rect(x(a)-4.4,y(1.11),8.8,y(-1.2)-y(1.11),LINE)
        human(d,x(7.83),y(HAP),K)
        d.rect(66,y(0),1181,54,LAKE,a=.79);d.rect(66,y(0),1181,54,'url(#waves)')
        d.line(66,y(0),1247,y(0),TEAL,2.1)
        d.level(x(8.75),y(8.40),'+8.40')
        d.line(x(7.6),y(8.4),x(8.7),y(8.4),TEAL,1.4)
        d.level(x(-13.15),y(6.7),'+6.70',s=18)
        d.level(x(-13.15),y(3.55),'+3.55',s=18)
        d.level(x(-13.15),y(1.35),'+1.35',s=18)
        d.leader((x(-5),y(4.92)),(x(-4.22),y(5.48)),(x(-2),y(5.48)),'L08',18)
        d.leader((x(2.83),y(4.92)),(x(4.13),y(5.54)),(x(4.70),y(5.54)),'L09',18)
        d.dim(x(-12.5),x(12.5),806,y(-1.2)+2,'25.00   /   apron')
        d.vdim(1205,y(HAP),y(HDECK),x(12.5),'2.20',18)
def gate(d):
    k=32;xx=1706;yy=792
    x=lambda u:xx+k*u
    y=lambda h:yy-h*k
    d.title(1302,257,'G1    /    Gate and adjacent wall')
    d.sub(2330,255,'1∶125',an='end')
    with d.group('G1-front'):
        near=next(i for i,row in enumerate(NODES)if row['station']==G['station'])
        c=NODES[near]['crown']
        for w,j in [(-11.85,1),(11.6,-1)]:
            c1=c+(NODES[near+j]['crown']-c)*abs(w/(NODES[near+j]['station']-G['station']))
            r=[(xx,y(.0)),(x(w),y(.0)),(x(w),y(c1)),(xx,y(c))]
            d.poly(r,WALLCOLOUR,LINE,2.1);d.poly(r,'url(#rock)',NONE)
        w=G['span']*.5
        d.rect(x(-w),y(G['crown']),k*2*w,k*G['crown'],'#d7bc92',LINE,2.1)
        d.rect(x(-w),y(G['crown']),k*2*w,k*G['crown'],'url(#rock)')
        for h in [4.72,7.32,11.42,13.37]:
            d.rect(x(-w),y(h),k*2*w,6,'#995339',a=.85)
            d.rect(x(-w),y(h)-4,k*2*w,1.6,'#995339',a=.85)
        a='M %.2f %.2f V%.2f A60.8 60.8 0 0 1 %.2f %.2f V%.2f'% (x(-1.9),y(3.55),y(6.4),x(1.9),y(6.4),y(3.55))
        d.path(a,'#44332a',LINE,14);d.path(a,'#3e342d',SAND,9)
        d.line(x(-12),y(HAP),x(11.75),y(HAP),LINE,2)
        d.rect(x(-12),y(HAP),23.75*k,HAP*k,'url(#cut)',a=.62)
        d.line(x(-12),y(0),x(11.75),y(0),TEAL,2.1)
        human(d,x(3.25),y(HAP),k)
        d.dim(x(-1.9),x(1.9),731,y(HAP),'3.80')
        d.dim(x(-5.4),x(5.4),302,y(G['crown']),'10.80')
        d.level(x(6.6),y(G['crown']),'+14.52')
        d.level(x(6.6),y(c),'+'+num(c,2))
        d.level(x(6.6),y(HAP),'+3.55')
        d.level(x(6.6),y(.0),'±0.00')
        d.dot(xx,y(8.94),8,AMBER,LINE,2)
        d.leader((xx,y(8.94)),(x(-1.22),y(9.79)),(x(-8.31),y(9.79)),'L01   +8.94',18)
        d.leader((xx,y(8.30)),(x(1.5),y(8.52)),(x(4.24),y(8.52)),'+8.30',18)
        d.vdim(x(-4.24),y(6.40),y(HAP),x(-1.90),'2.85')
        d.sub(2123,337,'G1')
        d.tx(2123,376,'S 4579.685',20,TEXT,f=MONO,b=True)
        d.p(2123,420,'9.00 m deep. Face the water. Mark the threshold in shadow.',212,20,SUB,29)
        d.p(2123,626,'Suggested brick bands. Omit small masonry from the model.',212,20,SUB,29)
def section(d):
    x=lambda v:485+v*K
    y=lambda h:1363-h*K
    d.title(65,916,'W3    /    Stair through U +10.15')
    d.sub(1247,914,'1∶100   ·   V right',an='end')
    with d.group('W3-section'):
        a=A['sheds'][1];v0=a['front'];v1=v0+a['depth']
        q=[(x(v0),y(HAP)),(x(v0),y(a['eave'])),(x((v0+v1)/2),y(a['ridge'])),(x(v1),y(a['eave'])),(x(v1),y(HAP))]
        d.poly(q,SAND,LINE,1.5);d.poly(q,'url(#rock)',NONE)
        d.lines([(x(v0-.28),y(a['eave'])),q[2],(x(v1+.28),y(a['eave']))],roofink(a),9)
        d.tx(x(4.74),y(5.28),'W3.2 beyond',19,LINE,'middle',b=True)
        d.leader((x(-7.97),y(4.92)),(x(-6.27),y(6.95)),(x(-3.47),y(6.95)),'L09    +4.92',19)
        d.rect(x(-7.97)-4.4,y(4.47),8.8,y(-1.2)-y(4.47),DECK,LINE,1.6)
        d.line(x(-7.97),y(4.47),x(-7.97),y(4.92),LINE,5)
        d.dot(x(-7.97),y(4.92),7,AMBER,LINE,1.5)
        d.rect(x(-2),y(3.55),16.4*K,y(-1.2)-y(3.55),PLINTH,LINE,2.2)
        d.rect(x(-2),y(3.55),16.4*K,y(-1.2)-y(3.55),'url(#cut)')
        d.rect(x(-8.6),y(1.35),6.6*K,.24*K,DECK,LINE,2.2)
        q=[(x(-5.85),y(1.35))]
        for i in range(12):
            xx=x(-5.85+i*.35)
            q.extend([(xx,y(1.35+i*2.2/12)),(xx,y(1.35+(i+1)*2.2/12))])
        q.append((x(-2),y(1.35)))
        d.poly(q,SAND,LINE,2);d.poly(q,'url(#cut)',NONE)
        d.rect(65,y(0),x(-2)-65,48,LAKE,a=.8);d.rect(65,y(0),x(-2)-65,48,'url(#waves)')
        d.line(65,y(0),x(-2),y(0),TEAL,2)
        d.level(1097,y(3.55),'+3.55')
        d.level(94,y(1.35),'+1.35')
        d.level(94,y(0),'±0.00')
        d.level(1097,y(-1.2),'−1.20')
        human(d,x(-6.42),y(1.35),K)
        d.dim(x(-5.85),x(-2),1128,(y(1.35),y(3.55)),'3.85')
        d.dim(x(-8.6),x(-2),1471,(y(1.35),y(-1.2)),'6.60')
        d.dim(x(-2),x(14.4),1471,y(-1.2),'16.40')
        d.bar(905,1030,K,5,5)
def plate():
    d=Sheet(5,'A stair, two sheds and the gate','W3 faces the water on its own local axis. G1 stands farther east. Its lamp sits just above the outer arch.','Elevation  /  section','The shaded aperture is a closed recess    ·    Lines for tile courses and steps explain scale')
    face(d);gate(d)
    d.line(65,851,2335,851,RULE)
    section(d)
    d.title(1303,916,'Dimensions to keep')
    for i,(title,subtitle,body)in enumerate([
        ('01    Two ridges','H 8.14   /   8.40','W3.1 is 7.20 m deep, with a 2.61 m opening. W3.2 is 7.80 m deep, with a 2.32 m opening. Both lintels sit 2.52 m above the apron. Allow 0.28 m at the eaves.'),
        ('02    A narrow return','2.40 m clear','Twelve rises share 2.20 m. Eleven treads of 0.35 m take the stair to the apron. Use a single wedge at range. Keep the contrast at the top and bottom.'),
        ('03    A timber edge','H 1.35   /   2.21','Use a 0.24 m deck on 0.22 m piles. Corner posts rise 0.86 m above it. Selected posts reach H 4.47 with the wick 0.45 m higher. No rail or continuous glow.')]):
        y=982+i*175
        d.line(1303,y-34,2335,y-34,RULE)
        d.tx(1303,y,title,25,TEAL,b=True)
        d.tx(2335,y,subtitle,22,RUST,'end',MONO,True)
        d.p(1303,y+40,body,1000,22,SUB,31)
    d.save('Bays')
if __name__=='__main__':plate()

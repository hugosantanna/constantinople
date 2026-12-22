from plates import *
from audit import strip as old_shapes
def plan(d):
    x,y,w,h=65,282,1686,618
    cx,cy=901,667
    def f(p):
        u,v=J.local(p)
        return (cx+10*v,cy-10*u)
    def poly(shape,c,k=LINE,l=1.8):
        d.poly([f(a)for a in J.coords(shape)],c,k,l)
    def label(k,m,dx,dy,col=TEAL):
        x0,y0=f(m)
        d.line(x0,y0,x0+dx,y0+dy,col,1.35)
        d.tag(x0+dx,y0+dy,k,col,17)
    d.title(65,256,'At the far end of the barrier')
    d.sub(1745,253,'Plan   /   1∶400    ·    chain points up',an='end')
    with d.clip(x,y,w,h):
        d.rect(x,y,w,h,LAKE);d.rect(x,y,w,h,'url(#waves)')
        coast=[f(p)for p in PATH[(PATH[:,0]>4680)&(PATH[:,0]<5080),1:3]]
        d.poly(coast+[(coast[-1][0],y-370),(coast[0][0],y-370)],'#e9e2c8',TEAL,1.65)
        shapes,indices=old_shapes()
        xs=Polygon([J.wxy([a,b])for a,b in [(-34,-91),(41,-91),(41,91),(-34,91)]])
        for r in shapes.values():poly(r.intersection(xs),WALLCOLOUR)
        d.tx(474,345,'CITY',18,SUB,'middle',b=True,sp=3)
        d.tx(355,780,'GOLDEN HORN',23,DEEP,'middle',SER,sp=4)
        d.line(cx,cy,cx,941,INK,2.5)
        for k in [1,2,3]:
            t=cy+82.6*k
            d.rect(cx-17.7,t-7.5,35.4,15,'#896044',INK,1.5)
            d.line(cx,t-9,cx,t+9,INK,3)
        d.line(cx-10,cy-158,cx-10,cy-312,TEAL,1,'6 6')
        d.arrow((cx-10,cy-291),(cx-10,cy-337),TEAL,2.2,12)
        d.tx(cx+7,cy-323,'+u',20,TEAL,f=MONO,b=True)
        d.arrow((cx+4,cy-282),(cx+98,cy-282),TEAL,2,12)
        d.tx(cx+105,cy-276,'+v',20,TEAL,f=MONO,b=True)
        d.poly([f(k)for k in J.K['envelope']],NONE,SUB,1.55,dash='8 7')
        for t in J.returns():
            d.poly([f(q) for q in t['rubble']],STONE,LINE,1.8)
            b=t['centre'];v=J.vec(t['yaw']);a=np.asarray(t['direction'])
            d.line(*f(b-v*.73-8.1*a),*f(b-v*.73+8.1*a),LINE,1.35)
            for i in range(7):
                mid=b+a*(i-3)*(16.21/7)-v*.73
                d.poly([f(mid+j*a*.769+l*v*.585)for j,l in [(-1,-1),(1,-1),(1,1),(-1,1)]],PLINTH,LINE,.76)
            xx,yy=f(b)
            d.tx(xx,yy-31,t['id'],19,INK,'middle',MONO,True,halo=4)
        poly(J.watch(),'#bc9669')
        xx,yy=f(J.wxy([6.012,0]))
        d.rect(xx-45,yy-44,90,88,PLINTH,LINE,1)
        d.rect(xx-44,yy-35,66,70,'#975b42',LINE,1.15)
        d.line(xx-11,yy-32,xx-11,yy+33,SAND,1.1)
        mark(d,cx,cy,INK,3.8)
        d.leader((cx,cy),(1013,786),(1199,786),'Pivot at chain end',19,DEEP,bg=LAKE)
        d.leader((cx+1,cy-106),(981,491),(1141,491),'Kentenarion',21,TEXT)
        d.leader((637,cy+3.5),(587,738),(424,738),'Actor bounds',17,SUB,bg=LAKE)
        for r in TIES:
            z=r['sections'];b=J.rowxy(z[1]);e=J.rowxy(z[-2]);xmid=J.rowxy(z[4])
            d.poly([f(a)for a in r['plan']],NECK,TIE,2.2)
            d.lines([f(J.rowxy(row))for row in z],DARKINK,1.1,'7 5')
            for i,c in enumerate(z):
                if i in [0,2,5,8]:continue
                d.line(*f([c['plusX'],c['plusY']]),*f([c['minusX'],c['minusY']]),TIE,1.3)
            if r['id']=='K-E':
                d.leader(f(e),(342,330),(464,330),'S 4936',18,INK)
                label(r['id'],xmid,105,-42,TIE)
                d.leader(f(b),(270,661),(115,661),'B    /    RE3 end',18,INK,bg=LAKE)
                mark(d,*f(BANK['waterline'][1]['bank_csv_cut_xy'][0]),TEAL,4)
                d.leader(f(BANK['waterline'][1]['bank_csv_cut_xy'][0]),(204,532),(101,532),'H 0',19,TEAL,bg=LAKE)
            else:
                d.leader(f(e),(1672,762),(1699,762),'S 4795',18,INK,'end',bg=LAKE)
                label(r['id'],xmid,-107,84,TIE)
                d.leader(f(b),(1502,495),(1580,495),'B    /    RW3 end',18,INK)
        d.tx(1248,376,'Kept clear of the chain',20,INK,b=True)
        d.tx(1248,410,'53.68 m to the nearest other actor',19,SUB)
        d.bar(124,865,10,4,20,DEEP,LAKE)
        d.tx(1717,874,'West',20,DEEP,'end',b=True)
        d.tx(98,374,'East',20,DEEP,b=True)
    d.rect(x,y,w,h,NONE,INK,1.3)
def joint(d):
    d.sub(1799,257,'Both terminations')
    d.tx(1799,301,'Lap in plan    /    1∶50',23,INK,b=True)
    x=2032;y=476;k=80
    # True-size local face at B. Both connections use this penetration.
    d.rect(x-225,y-1.3195*k,225,2.639*k,STONE,LINE,1.9)
    d.rect(x-225,y-1.3195*k,225,2.639*k,'url(#rock)')
    d.rect(x-J.LAP*k,y-1.21*k,278,2.42*k,NECK,TIE,1.85)
    d.rect(x-J.LAP*k,y-1.21*k,J.LAP*k,2.42*k,'url(#cut)')
    d.line(x,y-146,x,y+142,INK,1.25,'4 6')
    d.line(x-230,y,x+265,y,LINE,1,'12 5 2 5')
    d.dim(x-J.LAP*k,x,352,y-1.21*k,'0.24',18)
    d.tx(1903,458,'Host',21,INK,'middle',b=True)
    d.tx(2158,458,'Tie',21,INK,'middle',b=True)
    d.vdim(2269,y-k*1.21,y+k*1.21,None,'2.42',18,TIE,'#dfae83')
    d.tx(x,y+149,'B',21,INK,'middle',MONO,True,halo=4)
    d.p(1799,683,'A sits 0.24 m inside the old return at B. Allow 0.1095 m on each side. At H, turn square into the approved curtain and keep 0.080 m each side.',525,21,SUB,30)
    d.p(1799,837,'Use the paired edges in Ends.csv at bends D and G. Keep each corner closed.',535,20,TEAL,29,True)
def section(d,r,x0):
    path=r['sections']
    xx=lambda length:x0+20*length
    yy=lambda h:1317-20*h
    start=xx(-.24);finish=xx(path[-1]['along'])
    z=SECTIONS;z=[m for m in z if m['run']==r['host']]
    east=r['host']=='East'
    tail=finish+50
    d.title(x0-50,1017,r['id']+'    /    '+r['host'],29)
    d.tx(tail,1016,f"{r['cut_length']:.3f} m    /    with laps",20,TEXT,'end',b=True)
    d.rect(start-45,yy(8.168),49.8,(8.168+3.814)*20,STONE,LINE,1.8)
    d.rect(start-45,yy(9.707),35.5,1.539*20,STONE,LINE,1.25)
    d.rect(start-45,yy(9.707),35.5,3.76,SAND,LINE,1.0)
    d.rect(finish-4.8,yy(r['old_wall_H']),55,(r['old_wall_H']+1.2)*20,WALLCOLOUR,LINE,1.8)
    top=[];base=[]
    for i,p in enumerate(path[:-1]):
        a,b=xx(p['along']),xx(path[i+1]['along'])
        top.extend([(a,yy(p['forward_H'])),(b,yy(p['forward_H']))])
        base.extend([(a,yy(p['forward_toe'])),(b,yy(p['forward_toe']))])
    poly=top+base[::-1]
    d.poly(poly,'#dfb28a',TIE,1.9)
    d.poly(poly,'url(#rock)',NONE)
    for h in [.731,3.61,6.71]:
        d.rect(start,yy(h+.395),finish-start,.395*20,'#a65436',a=.88)
    d.lines(top,TIE,2)
    for j in [1,3,4,5,6,7]:
        t=path[j];x=xx(t['along']);y=yy(t['forward_H'])
        d.line(x,y-27,x,yy(t['forward_toe']),LINE,1,'6 3')
        if j in [1,4,7]:d.tx(x,y-32,t['mark'],18,TIE,'middle',MONO,True,halo=4)
    if east:
        d.rect(start-45,yy(0),xx(19.69545)-start+45,106,LAKE,a=.63)
        d.line(start-45,yy(0),xx(19.69545),yy(0),TEAL,2)
        d.tx(start+9,yy(0)-9,'±0',18,TEAL,b=True,halo=4)
    q=[(xx(a['along']),yy(a['h']))for a in z]
    soil=q+[(finish,1424),(start,1424)]
    d.poly(soil,'#e1d8b9',NONE,a=.87);d.poly(soil,'url(#cut)',NONE,a=.51)
    d.lines(q,'#70553b',2.1)
    d.lines(base,TIE,1.8,'6 4')
    d.level(x0+63,yy(9.65),'+9.65',TEAL,s=17)
    d.level(finish-164,yy(r['old_wall_H']-.06),num(r['old_wall_H']-.06,2,True),TEAL,s=17)
    if east:
        d.tx(xx(5.3),yy(-4.90)-7,'−4.90',18,RUST,'middle',b=True,halo=4)
        d.tx(xx(17.92),yy(-2.74)-7,'−2.74',18,RUST,'middle',b=True,halo=4)
        d.tx(xx(26.4),yy(-1.48)-7,'−1.48',18,RUST,'middle',b=True,halo=4)
        d.leader((xx(19.69545),yy(0)),(xx(17.25),yy(2.0)),(xx(10.5),yy(2.0)),'Bank 19.695',17,TEAL)
    else:
        d.tx(xx(13),yy(-1.36)-7,'−1.36',18,RUST,'middle',b=True,halo=4)
        d.tx(xx(11.4),yy(.22),'Dry bank',18,LINE,'middle',b=True,halo=4)
    d.dim(xx(0),finish-4.8,1488,1428,f"{r['clear_path']:.3f}    /    B to H",18)
def plate():
    d=Rev(9,'The two closing lengths','Square the ends to their hosts. Turn the stone twice between them. Keep the dry side shallow and step the wet footing into the bank.','Plan  /  foundation','Each B is the outer face of the return   ·   Each H is an issue 1 wall end   ·   Heights refer to the game waterline')
    plan(d);joint(d)
    d.line(65,933,2335,933,RULE)
    d.sub(65,969,'Developed sections    /    1∶200    /    B to H along centreline')
    section(d,TIES[0],119)
    section(d,TIES[1],891)
    d.line(1666,963,1666,1490,RULE)
    d.title(1711,996,'The last course',30)
    d.p(1711,1046,'The outer rubble ends at H 8.168. Its limestone crest reaches H 9.707. Set A–C at H 8.12. At C, 0.32 m beyond B, rise to H 9.65.',605,21,SUB,30)
    d.p(1711,1192,'Step at E to H 9.98 west or H 10.21 east. Stay 0.06 m below the host crown through the final lap. Keep the brick courses recessed.',606,21,SUB,30)
    d.sub(1711,1352,'Ground and water')
    d.p(1711,1397,'The brown profile follows the source terrain. The deepest east corner reaches H −4.316. Its footing continues 0.584 m below that point.',608,21,TEXT,30)
    d.save('Junctions')
if __name__=='__main__':plate()

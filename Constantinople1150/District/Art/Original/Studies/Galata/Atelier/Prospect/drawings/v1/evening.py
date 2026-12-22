"""Oblique study and night strip sharing the plan and elevation schedules."""
from profile import *
def oblique(d):
    t=LOTS['W3']
    def p(u,v,h):return (613+28*u+14*v,1146+7*u-13*v-27*h)
    def quad(q,c,edge=LINE,l=1.6,alpha=1):
        d.poly([p(*a)for a in q],c,edge,l,alpha)
    def block(a,b,f,v,g,h,top,face,side):
        quad([(b,f,g),(b,v,g),(b,v,h),(b,f,h)],side)
        quad([(a,f,g),(b,f,g),(b,f,h),(a,f,h)],face)
        quad([(a,v,h),(b,v,h),(b,f,h),(a,f,h)],top)
    with d.group('W3-oblique'):
        for i in range(26):
            u=-11.8+i*.95
            d.line(*p(u-1,-13,0),*p(u+1.3,-13,0),LAKE,1.9)
            if i%3==0:d.line(*p(u-2,-14.9,0),*p(u+.8,-14.9,0),LAKE,1.5)
        block(-12.50,12.50,-2,14.4,0,HAP,'#e5d4b1','#ae8863','#a37a55')
        for h in [.5,1.35,2.3,3.25]:
            d.line(*p(-12.5,-2,h),*p(12.5,-2,h),'#714c35',.93)
        for sh in t['sheds']:
            a,b=sh['u0'],sh['u1'];f=sh['front'];v=f+sh['depth'];e=sh['eave'];g=sh['ridge']
            c=roofink(sh);m=(a+b)/2;o=(f+v)/2
            block(a,b,f,v,HAP,e,SAND,'#f2dfc2','#c4a27d')
            lo=m-sh['door_width']/2;ri=m+sh['door_width']/2
            quad([(lo,f,HAP),(ri,f,HAP),(ri,f,HAP+2.52),(lo,f,HAP+2.52)],'#4d392e')
            d.line(*p(lo-.12,f,HAP+2.6),*p(ri+.12,f,HAP+2.6),LINE,3.7)
            if sh['ridge_along']=='v':
                quad([(a,f,e),(b,f,e),(m,f,g)],'#f2dfc2')
                a-=.28;b+=.28;f-=.28;v+=.28
                quad([(m,f,g),(b,f,e),(b,v,e),(m,v,g)],c)
                quad([(a,f,e),(m,f,g),(m,v,g),(a,v,e)],hexmix(c,INK,.31))
                d.line(*p(m,f,g),*p(m,v,g),SAND,1.7)
            else:
                quad([(b,f,e),(b,v,e),(b,o,g)],'#c4a27d')
                a-=.28;b+=.28;f-=.28;v+=.28
                quad([(a,v,e),(b,v,e),(b,o,g),(a,o,g)],hexmix(c,INK,.31))
                quad([(a,o,g),(b,o,g),(b,f,e),(a,f,e)],c)
                d.line(*p(a,o,g),*p(b,o,g),SAND,1.7)
        for u in [-9,-2.25,6,9.2]:
            block(u-.11,u+.11,-8.06,-7.84,0,1.11,DECK,LINE,LINE)
        block(-12.15,12.15,-8.6,-2,1.11,1.35,DECK,'#936641',LINE)
        for v in np.linspace(-8.6,-2,17):
            d.line(*p(-12.15,v,1.35),*p(12.15,v,1.35),LINE,.88,'',.63)
        for i in reversed(range(11)):
            v=-5.85+i*.35;h=1.35+(i+1)*2.2/12
            block(8.95,11.35,v,v+.35,1.35,h,SAND,'#ad8463','#ba946c')
        for post in t['posts']:
            u=post['u'];v=post['v'];h=post['h']
            d.line(*p(u,v,0),*p(u,v,1.11),LINE,6.4)
            block(u-.11,u+.11,v-.11,v+.11,1.35,h,DECK,'#925e3d',LINE)
            if h>3.0:
                d.line(*p(u,v,h),*p(u,v,4.92),LINE,5)
                d.dot(*p(u,v,4.92),6,AMBER,INK,1.3)
        d.leader(p(-6.6667,4.2,8.14),(395,770),(252,770),'W3.1    /    clay',19)
        d.leader(p(4.25,4.74,8.4),(849,773),(982,773),'W3.2    /    umber',19)
        d.leader(p(-5,-7.97,4.92),(250,1087),(106,1087),'L08',19)
        d.leader(p(2.83,-7.97,4.92),(539,1268),(410,1268),'L09',19)
        d.leader(p(10.15,-3.75,2.45),(964,1153),(1071,1153),'12 rises',19)
        d.leader(p(10.15,11,3.55),(1124,933),(1191,933),'Aisle',19)
        d.leader(p(8.8,-8.6,1.35),(875,1382),(1071,1382),'24.30 m',19)
        d.arrow((161,1335),(273,1363),TEAL,2.4,12)
        d.arrow((161,1335),(217,1283),TEAL,2.4,12)
        d.arrow((161,1335),(161,1227),TEAL,2.4,12)
        for a,b,c in [(288,1381,'U'),(220,1272,'V'),(151,1212,'H')]:d.tx(a,b,c,19,TEAL,b=True)
        d.tx(68,1452,'Axonometric study    /    4 m per reference arrow',22,TEXT,b=True)
        d.tx(68,1490,'Both lamps occupy timber posts. The mast to the east belongs to the neighbouring W2 berth.',20,SUB)
def night(d):
    d.title(65,259,'The nine visible wicks')
    d.tx(2332,259,'Jetty   /   angular strip   /   18° to 84°   /   see 02 for daylight',21,TEAL,'end',b=True)
    a=Strip(d,'Jetty',65,284,2270,320,18,84,495,night=True);a.draw()
    with d.group('lamp-registration'):
        labels=[]
        for g in LAMPS[:9]:
            x=a.px(g['yaw']);y=a.py(g['pitch'])
            off={'L08':-14,'L09':14}.get(g['id'],0)
            d.lines([(x,y+35),(x+off,551),(x+off,565)],AMBER,1.4)
            d.tx(x+off,589,g['id'],19,WHITE,'middle',MONO,True)
            labels.append(x)
        d.tx(99,327,'HAGIA EIRENE',17,LIGHT,b=True,sp=2.8)
        d.lines([(262,323),(a.px(35.4)-37,323),(a.px(35.4),385)],LIGHT,1.25)
        x=a.px(40.657);d.tx(x,331,'40.657°',19,WHITE,'middle',MONO)
        d.line(x,344,x,367,LIGHT,1.15)
        d.tx((labels[4]+labels[5])/2,570,'22.51°   /   leave dark',20,LIGHT,'middle',b=True)
        d.tx(2300,329,'Lead holds the last edge of light',20,LIGHT,'end')
        d.tx(2300,360,'Reflections indicate mood only',20,LIGHT,'end')
def key(d):
    d.title(1329,691,'Colour in daylight')
    d.sub(2332,687,'sRGB swatches',an='end')
    codes=[('Quay','#b89e7d'),('Wall','#bbaa8f'),('Plaster','#d7bc92'),('Timber','#79513a'),('Clay','#ae5339'),('Umber','#9c6041'),('Lead','#60717a'),('Groves','#657855')]
    table(S/'Palette.csv','name sRGB role',[[n,c,'opaque'] for n,c in codes]+[['Rose','#be7253','opaque'],['Pale','#c88b60','opaque'],['Flame','#ffbd60','night only']])
    for i,(n,c) in enumerate(codes):
        x=1330+(i%4)*254;y=725+(i//4)*121
        d.rect(x,y,229,59,c)
        d.tx(x,y+89,n,20,TEXT,b=True)
        d.tx(x+226,y+89,c,20,SUB,'end',MONO)
    d.line(1329,969,2335,969,RULE)
    d.title(1329,1029,'Keep the lights apart')
    d.sub(2334,1026,'15 design anchors¹',an='end')
    d.rect(1330,1058,1004,213,DARK)
    for i,rr in enumerate([[0,5,'I    East'],[5,9,'II   West'],[9,13,'III  Turns'],[13,15,'IV  Reserve']]):
        a,b,group=rr;y=1099+i*46
        d.tx(1366,y,group,21,WHITE,b=True)
        for j,row in enumerate(LAMPS[a:b]):
            x=1555+152*j
            if i==3:d.dot(x,y-7,4,NONE,SMOKE,1.65)
            else:wick(d,x,y-7,4.4)
            d.tx(x+17,y,row['id']+'  '+row['host'],20,LIGHT,'start',MONO,True)
    d.p(1330,1319,'Set emission to zero in daylight. At night use a small unlit core with warm edges. Keep the wicks depth-tested. G1 and G2 stand above the roof groups.',986,22,SUB,32)
    d.p(1330,1433,'¹ Scenic positions on the measured bank. L14 and L15 stay dark unless a higher viewpoint reveals them. See Lamps.csv for all centres.',986,20,TEAL,29)
def plate():
    d=Sheet(7,'Small islands of light','Two sparse groups follow the busy shore. Their reflected colour should break up on the existing water. Leave the churches dark.','Oblique  /  light','Day and night share all coordinates    ·    Wick symbols enlarged    ·    No light sources on the hill')
    night(d)
    d.title(65,690,'W3 from the west')
    d.sub(1238,686,'Day  /  lamps off',an='end')
    oblique(d)
    d.line(1285,644,1285,1494,RULE)
    key(d)
    d.save('Lights')
if __name__=='__main__':plate()

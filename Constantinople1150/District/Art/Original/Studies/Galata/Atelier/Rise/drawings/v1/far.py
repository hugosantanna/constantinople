"""Comparative 2D colour strips, measured planting plan and evidence legend."""
from atmosphere import *
from groves import roofs
def cut(d,Y,layer):
    e=Eye(389);b=np.asarray(skyline['389'])
    with d.clip(65,Y,2270,306):
        with d.group('reach',f'transform="translate({65-170*3.2},{Y-172*3.2}) scale(3.2)"'):
            sky(d,e);ripple(d,e,b)
            city(d,e,b);planting(d,e,layer)
            wall(d,e)
    d.rect(65,Y,2270,306,NONE,INK,1.5)
def chart(d,x,y,width,h):
    # 1:5000. East headland on right of plan, Gulf at bottom, +X right, +Y up.
    k=.8
    def m(p):return (x+width*.5+(p[0]+770)*k,y+(100-p[1])*k*.0+(-p[1]-410)*k)
    d.rect(x,y,width,h,'#e8e2ce')
    with d.clip(x,y,width,h):
        wallpoints0=[xy(t)for t in data(Z/'Shore.csv')if float(t['station_m'])>3000]
        shoreline=[m(p)for p in wallpoints0]
        ink(d,shoreline+[(x+width+100,y+h+150),(x-500,y+h+150)],'#a7c8ca')
        for k0 in ['West','East']:
            a=[m(xy(t))for t in data(Z/'Curtain.csv') if t['run']==k0]
            d.lines(a,'#986446',3)
        for t in data(Z/'Towers.csv'):
            u,v=m(xy(t));d.rect(u-3,v-3,6,6,'#834835')
        _,plan,_=roofs()
        for q in plan:
            u,v=m(q[0])
            if x-17<u<x+width+17 and y-15<v<y+h+15:ink(d,[m(s)for s in q],'#9e8975')
        for a in data(OUT/'LockedSight.csv'):
            u,v=m(xy(a))
            if x-12<u<x+width+12 and y-12<v<y+h+12:d.dot(u,v,float(a['radius'])*k,'#78825c')
        for a in data(OUT/'GroveSight.csv'):d.dot(*m(xy(a)),6,NONE,HERB,1.6)
        for a in data(OUT/'FarTrees.csv'):
            u,v=m(xy(a))
            if a['type']=='broad':d.dot(u,v,5.2,DEEP,WHITE,1.05)
            else:d.poly([(u,v-7),(u+5.3,v+5.3),(u-5.3,v+5.3)],RUST,WHITE,.9)
        d.tag(*m(M['K']),'K',RUST)
        for key in ['L01','L04','L07']:d.tag(*m(M[key]),key,INK)
        d.bar(x+45,y+h-37,.8,2,200)
        d.arrow((x+width-83,y+h-47),(x+width-35,y+h-47))
        d.arrow((x+width-83,y+h-47),(x+width-83,y+h-93))
        d.tx(x+width-94,y+h-88,'+Y',18,DEEP,'end',b=True)
        d.tx(x+width-33,y+h-18,'+X',18,DEEP,'end',b=True)
    d.rect(x,y,width,h,NONE,INK,1.5)
def draw():
    d=Plate(4,'Trees behind the sea wall','Far shore only     ·     The same slice of the 389 m view at sunset     ·     Foreground, sails and chain set aside to see the planting','separate planting layer','The original 5,038 roof sites remain fixed. The wall links at K are the independent tie drawing, still pending.')
    d.sub(65,248,'Existing reserves    /    roof and planting study B')
    d.tx(2335,248,'Kentenarion     ·     Eirene     ·     Hagia Sophia     ·     Justinian',23,TEAL,'end',b=True)
    cut(d,262,False)
    d.sub(65,612,'Proposed pockets    /    dark broad crowns, narrow cypress accents')
    d.tx(2335,612,'136 broad     +     52 cypress     ·     188 proposed trees',23,TEAL,'end',b=True)
    cut(d,627,True)
    d.sub(65,979,'Central shore detail    /    1 : 5,000    ·    symbols enlarged')
    chart(d,65,1004,1473,485)
    d.title(1582,1043,'Keep the light between groups')
    d.dot(1595,1089,8,DEEP)
    d.tx(1622,1097,'Broad crown     ·     7.3–10.4 m high',24,INK)
    ink(d,[(1595,1125),(1603,1144),(1587,1144)],RUST)
    d.tx(1622,1142,'Cypress     ·     9.7–14.9 m high',24,INK)
    d.dot(1595,1182,8,NONE,HERB,2)
    d.tx(1622,1190,'Existing grove centre     ·     retain',24,INK)
    d.p(1583,1243,'Fill selected bare gaps behind the wall. Keep gardens, streets and roofs in place. This is artistic planting. The map covers the central strip only.',735,23,TEXT,32)
    d.p(1583,1379,'Screen estimates give 166 visible tips at A and 180 at B. Confirm against the actual slope and current crowns. Drop any tree that conflicts.',735,23,TEXT,32)
    d.save('Groves')
if __name__=='__main__':draw()

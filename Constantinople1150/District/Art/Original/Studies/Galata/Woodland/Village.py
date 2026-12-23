"""W05, the wider grove, walkable paths and protected village area."""
from Atlas import *
from Grove import *
def contour(b,pt,box):
    x0,y0,x1,y1=box; orig=(np.array([x0,y0])-np.array([76,268]))/8+np.array([122,-785])
    far=(np.array([x1,y1])-np.array([76,268]))/8+np.array([122,-785])
    us=uu[(uu>orig[0]-3)&(uu<far[0]+3)];vs=vv[(vv>orig[1]-3)&(vv<far[1]+3)]
    grid=grids[np.isin(vv,vs)][:,np.isin(uu,us),2]
    for I in range(len(us)-1):
        for J in range(len(vs)-1):
            ps=[[us[I],vs[J]],[us[I+1],vs[J]],[us[I+1],vs[J+1]],[us[I],vs[J+1]]]
            hs=[grid[J,I],grid[J,I+1],grid[J+1,I+1],grid[J+1,I]]
            for k in range(math.ceil(min(hs)),math.ceil(max(hs))):
                points=[]
                for n in range(4):
                    h0,h1=hs[n-1],hs[n]
                    if min(h0,h1)<=k<max(h0,h1):
                        f=(k-h0)/(h1-h0);points.append(pt((1-f)*np.array(ps[n-1])+f*np.array(ps[n])))
                if len(points)>=2:b.line(points,peat if k%5==0 else '#937857',1.35 if k%5==0 else .9,.56)
def plate5():
    b=Board(5,'The woods around the village','Leave the cottages on foot, cross the fig gardens and rejoin the summit track.','Wider grove')
    k=8;pt=lambda q:(np.asarray(q)-[122,-785])*k+[76,268]
    box=(76,268,1580,1564)
    b.group('Bank coordinates and one metre contours')
    b.head(74,236,'10    /    Woodland and domestic plots','1 : 500',1580)
    b.rect(76,268,1504,1296,'#f2edcf')
    b.clip('wideplot',76,268,1504,1296)
    for u in range(125,315,25): b.line([pt([u,-785]),pt([u,-620])],faint,1.55)
    for v in range(-775,-620,25): b.line([pt([120,v]),pt([315,v])],faint,1.55)
    contour(b,pt,box)
    b.stop();b.stop()
    b.group('Grove stands and existing stems')
    b.clip('outergrove',76,268,1504,1296)
    background(b,pt,k,box,.99)
    plotwood(b,pt,k,box,True)
    for q in older:
        u,v=pt(q)
        b.circle(u,v,9,ivory,ink,1.2)
        b.line([(u-6,v),(u+6,v)],ink,2);b.line([(u,v-6),(u,v+6)],ink,2)
    b.stop();b.stop()
    b.group('Access lines and beds')
    b.clip('trails',76,268,1504,1296)
    b.line([pt(q) for q in pack_ext[::2]],peat,4.22*k)
    b.line([pt(q) for q in pack_ext[::2]],sand,4*k)
    b.line([pt(q) for q in pack_ext[::2]],sea,1.91,1,'8 5')
    planlane(b,pt,k,335)
    b.line([pt(q) for q in along((335,end))],sea,2.7,.96,'10 7')
    for key,v in trails.items():
        summit=key=='Summit';breath=4 if summit else 1.6
        ps=[pt(q) for q in v[::3]]
        b.line(ps,peat,(breath+.23)*k,.88)
        b.line(ps,'#e6cb95' if summit else '#fbf0ce',breath*k)
        b.line(ps,sea if summit else rust,2 if summit else 1.8,.99,'9 5' if summit else '4 5')
    for poly in grove['plots']:
        ps=np.array([pt(q) for q in poly])
        b.poly(ps,'#c79862',peat,2)
        for p in np.linspace(.10,.90,6):
            a,z0=ps[0]*(1-p)+ps[1]*p,ps[3]*(1-p)+ps[2]*p
            b.line([a*.91+z0*.09,a*.09+z0*.91],oak,4.3,1,'4 3')
    b.stop();b.stop()
    b.group('Village reservation with indicative roofs')
    vpt=lambda q:pt([201+q[0],-688.5-q[1]])
    b.poly([vpt(q) for q in [[0,0],[0,29],[32,29],[32,0]]],'#fbf1d2',rust,2.2,.97,'9 4')
    lane=[pt(q) for q in cfg['village']['lane']]
    b.line(lane,sand,4*k)
    b.line(lane,sea,2,.96,'10 4')
    b.line([vpt(q) for q in [[15.8,4],[8.6,6.2],[6.6,8],[6.7,18],[8.9,24],[8.86,29]]],rust,1.9,.98,'4 4')
    b.line([vpt(q) for q in [[15.5,5.2],[21.3,8.8],[28.4,13.1],[29,17]]],sand,3.8*k)
    for x0,y0,x1,y1 in [[-.36,8.1,5.5,14.4],[-.05,16.6,5.65,22.35],[1.15,23.8,7.3,28.8],[19.5,18,26.9,26.5],[26.9,18.1,31.95,24.8]]:
        b.poly([vpt(q) for q in [[x0,y0],[x0,y1],[x1,y1],[x1,y0]]],'#bf7147',rust,1.6)
        b.line([vpt([x0,.5*(y0+y1)]),vpt([x1,.5*(y0+y1)])],rust,1.9)
    b.circle(*vpt([9.7,15]),4.8*k,horn,ink,1.7,.94)
    b.circle(*vpt([9.7,15]),.625*k,ink)
    b.poly([vpt(q) for q in [[8.15,8.1],[8.15,9.1],[11.5,9.1],[11.5,8.1]]],blue,ink,1.2)
    b.poly([vpt(q) for q in [[24,.8],[24,6.2],[31.5,6.2],[31.5,.8]]],oak2,peat,1.2)
    for u in [25,27,29,30.5]:b.line([vpt([u,1.4]),vpt([u,5.7])],peat,2.5,.88,'3 3')
    for q in [(2,2),(7,2),(9.7,3.1)]:b.circle(*vpt(q),12,'#438360',ink,1.4)
    b.stop()
    b.group('Field labels')
    for u in range(150,310,25):b.text(pt([u,-785])[0],296,str(u),18,ink,'bold','middle',halo=6)
    for v in range(-775,-620,25):b.text(87,pt([122,v])[1]+6,str(v),18,ink,'bold',halo=5)
    datapt(b,pt,[233,-717.5],136,-65,'Spring Lane',ink,25)
    datapt(b,pt,[190.2,-712.8],-150,15,'West figs',ink,24)
    datapt(b,pt,[240.3,-696.1],113,45,'East figs',ink,24)
    datapt(b,pt,[204.6,-733.3],-109,-42,'Garden beds',peat,23)
    datapt(b,pt,[205,-751],-104,-110,'Cottage path',rust,24)
    datapt(b,pt,[227,-768],100,-47,'Summit track',sea,24)
    datapt(b,pt,[258,-743],77,-17,'Byre path',rust,23)
    datapt(b,pt,[217,-688.5],-150,95,'Woodland threshold',ink,23)
    datapt(b,pt,pack(.8),103,49,'To Galata',sea,24)
    datapt(b,pt,xy(480),-38,63,'A – A',ink,23)
    b.rect(1087,1434,465,103,paper,op=.93);b.scale(1125,1510,k,4,10)
    b.rect(126,326,177,47,paper,op=.93);b.text(143,357,'+U   →    /    −V   ↑',19,sea,'bold')
    b.stop()
    b.group('Grove key')
    b.line([(1610,216),(1610,1563)],faint,1.5)
    b.head(1641,236,'11    /    Openings in the wood')
    b.text(1643,316,'From the cottages',37,ink,font=SERIF)
    b.lines(1643,363,['The footpath forks behind the cottages.','One branch passes the west figs. The other','rises through hornbeam and returns to the','summit track above the houses.'],24,34)
    b.text(1643,557,'From the byre',37,ink,font=SERIF)
    b.lines(1643,604,['The east path slips between fruit trees and','the deeper wood. Thin the undergrowth at','the forks. Let the taller crowns overlap.'],24,34)
    b.line([(1642,722),(2305,722)],faint,1.2)
    b.head(1643,767,'12    /    Clear widths')
    spec_rows(b,1644,819,658,[['ROUTE','WIDTH','HEADROOM'],['Summit & through lane','4.00','3.60'],['Pack track','4.00','3.50'],['Footpaths','1.60','2.40']], [0,.65,1],43,23)
    b.lines(1643,1010,['At U 216, V −717.5 the summit track takes','over from Spring Lane. The cottage path','leaves at U 209.86 on the same edge.'],23,33,subtle)
    b.line([(1642,1127),(2304,1127)],faint,1.2)
    b.head(1643,1175,'13    /    How to read the plan')
    for j,(col,tx) in enumerate([(sea,'Mounted route'),(rust,'Footpath'),('#478465','Fig')]):
        x=[1645,1917,2141][j]
        if j<2:b.line([(x,1225),(x+45,1225)],col,3,1,'9 4' if j==0 else '4 4')
        else:b.circle(x+21,1225,12,col,ink,1.3)
        b.text(x+59,1233,tx,21,ink)
    b.lines(1643,1301,['Contours at 1 m from the 2 m terrain grid.','Crosses mark existing trees. Crown groups,','fruit trees and paths are proposed. The red','outline protects the 32 × 29 m village.','Roof outlines are for orientation. Use the','Spring Lane sheets for the buildings.'],23,35,subtle)
    b.stop();b.save('Grove')
if __name__=='__main__':plate5()

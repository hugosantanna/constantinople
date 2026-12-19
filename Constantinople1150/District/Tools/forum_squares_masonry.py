"""Stone furniture, stepped porticoes and heavily reduced western gate fragments.

Only the grouped supports and carved shaft type at Tauros refer to excavated
pieces. Span, preservation, setting, colour and any reuse here are hypotheses.
"""
from math import cos, radians, sin, tan, tau
from mason import shade


def seating(p,length):
    for x in (-length*.38,0.,length*.38):
        p.box('Limestone',x,0,-.043,.36,.81,.435,.045,.736,chip=.31,omit=(4,))
        p.box('Verde',x,0,.291,.462,.83,.093,c=.802)
    p.box('MarbleCut',0,0,.362,length,.911,.193,.043,.811,chip=.61,offset=True)


def exedra(q,p,name,n=7):
    """Short, curved seat wall assembled on a fan of trapezoidal treads."""
    with q.group(p,name):
        hub = p.sub(y=8.1)
        for k in range(n):
            angle = (k-(n-1)/2)*11.35
            r = hub.sub(a=angle).sub(y=-8.1)
            for z,material,lo,hi,c in [(.143,'Steps',6.68,8.95,.82),(.3,'Steps',7.16,8.89,.87),
                                        (.698,'Rubble',7.61,8.84,.82),(.86,'Limestone',7.49,8.94,.93),
                                        (1.38,'PaleBrick',8.32,8.78,.74),(1.54,'MarbleCut',8.21,8.88,.85)]:
                if z>1. and k in (1,n-2):
                    continue
                outline = [(t*s*tan(radians(11.35/2)),8.1-t)
                           for t,s in ((hi,-1),(hi,1),(lo,1),(lo,-1))]
                base = { .143:-.051,.3:.143,.698:.3,.86:.698,1.38:.86,1.54:1.38 }[z]
                r.floorpoly(material,outline,z,z-base,c+r.rng.uniform(-.08,.04))
        # Broken ends make the low broad seating edge accessible.
        middle = hub.sub(y=-8.1)
        q.edge(name,middle,-.56,.56,.24,.86,.56)


def stepped(q,p,name,width,depth=5.6):
    # The three independent nosings stay legible in silhouette. Their
    # shallow front projections also provide continuous traversal references.
    for i,extra in enumerate((1.32,.69,0.)):
        z = .156*(i+1)
        front = depth*.5+extra
        p.slab('Steps' if i!=2 else 'PaleFlags',0.,0.,z,width+2.*extra,depth+2.*extra,
               .229,.021,c=.815+.04*i,omit=(4,))
        if i<2:
            q.edge(name+str(i+1),p,-width*.5+.4,width*.5-.4,front-.31,z,.52)
    return p.sub(z=.468)


def worn(p,r,h,stone,c):
    """Chipped top fracture and a gently worn shaft face."""
    n = 14
    rim,foot = [],[]
    for i in range(n):
        a = tau*i/n
        d = r*p.rng.uniform(.894,.981)
        z = h+min(h*.26,r)*(.48*cos(a)+p.rng.uniform(-.265,.284))
        rim.append((d*cos(a),d*sin(a),z))
        foot.append((r*cos(a),r*sin(a),-.031))
    for i in range(n):
        p.face(stone,[foot[i-1],foot[i],rim[i],rim[i-1]],c)
        p.face('Limestone',[rim[i-1],rim[i],(.034,.021,h-.021)],.76)


def column(p,whole):
    p.box('MarbleCut',0.,0.,-.026,1.202,1.191,.257,.039,.834,chip=.53,omit=(4,))
    p.lathe('Limestone',0.,0.,.216,[(0.,.592),(.083,.611),(.226,.479),(.293,.52),
                                     (.374,.481),(.392,.431)],12,.859)
    if whole<1.:
        worn(p.sub(z=.582),.419,3.91*whole,'MarbleCut',.802)
        return
    p.drum('MarbleCut',0,0,.575,.422,3.559,12,c=shade(.898,.027),top=.349)
    p.lathe('Limestone',0,0,4.104,[(0.,.392),(.116,.438),(.194,.389),(.515,.632),
                                   (.561,.634)],12,.78)
    p.box('MarbleCut',0,0,4.636,1.214,1.178,.204,.036,.864,chip=.37)
    # Shallow moulded impost with a stylised fluted collar.
    for i in range(8):
        a = tau*i/8
        p.face('MarbleCut',[(.414*cos(a),.414*sin(a),4.272),
                (.626*cos(a+.167),.626*sin(a+.167),4.538),
                (.655*cos(a),.655*sin(a),4.659),
                (.626*cos(a-.167),.626*sin(a-.167),4.538)],.986)


def back(p,width,colour):
    p.box('Rubble',0,-2.148,-.02,width,.718,1.147,c=.805)
    p.box('OldBrick',0,-2.148,1.105,width-.024,.697,5.467,c=.799)
    p.box(colour,0,-1.79,1.204,width-.184,.119,4.721,c=.842)
    p.box('PaleBrick',0,-1.743,1.062,width-.053,.284,.196,c=.91)
    p.box('MarbleCut',0,-1.693,5.979,width-.053,.359,.222,c=.786)
    p.box('Wood',0,-1.653,.022,2.791,.298,2.995,c=.554)
    p.box('Cedar',0,-1.552,2.96,2.934,.378,.246,c=.798,grain=1)
    for j in range(10):
        x = (j-4.5)*.247
        p.box('Wood',x,-1.47,.118,.237,.139,2.786,c=p.rng.uniform(.66,.927),grain=3)
    for s in (-1,1):
        for z in (.486,2.437):
            p.box('Wood',s*.609,-1.362,z,1.193,.123,.191,c=.782,grain=1)
    p.arch('PaleBrick',0,-1.55,3.215,1.186,.272,.251,c=.893,n=11,rise=.73)


def arcade(q,p,name,heights,colour='Flaking'):
    """Reuse selected bays under timber and tile. Leave others unroofed."""
    pitch = 4.39
    width = (len(heights)-1)*pitch+2.
    with q.group(p,name):
        f = stepped(q,p,name,width)
        for i,height in enumerate(heights):
            x = (i-.5*(len(heights)-1))*pitch
            column(f.sub(x,1.507),height)
            if i==0:
                continue
            g = f.sub(x-.5*pitch)
            if min(height,heights[i-1])<1.:
                if i%2:
                    seating(g.sub(y=-.967),3.54)
                else:
                    # A reused drum buffered by two wedge blocks.
                    h = g.sub(y=-.744,a=4.)
                    h.rod('MarbleCut',(-1.446,0,.429),(1.532,0,.429),.43,c=.775,n=11,end=.91)
                    for u in (-1.115,.997):
                        h.box('Rubble',u,0,-.024,.372,1.04,.173,c=.88)
                continue
            back(g,pitch-.007,colour)
            g.spandrel('PaleBrick',0,1.507,4.828,pitch*.5,.817,6.648,n=13,c=.79,rise=1.291)
            g.voussoirs('Limestone',0,1.507,4.829,1.885,.992,.31,
                        n=11,accent='MarbleCut',rise=1.146,c=.915)
            g.box('MarbleCut',0,1.507,6.583,pitch-.028,1.09,.184,c=.839)
            for j in range(4):
                a = (j-1.5)*pitch*.25
                g.beam('Cedar',(a,-2.417,6.687),(a,2.358,6.772),.162,.184,c=.777)
            g.box('Wood',0,-.162,6.782,pitch-.009,5.429,.176,c=.74)
            for side in (-1,1):
                a,b = pitch*.5,-.167
                points = [(-a,b,7.726),(a,b,7.726),
                          (a,b+side*2.784,6.931),(-a,b+side*2.784,6.931)]
                g.face('Tiles',points if side>0 else points[::-1],.712+.031*(i%5))
            g.rod('RoofClay',(-a,-.167,7.718),(a,-.167,7.718),.114,c=.77,n=7)
            for side,other in [(-1,i-2),(1,i+1)]:
                if other<0 or other>=len(heights) or heights[other]!=1.:
                    h = g.sub(side*(a-.109),-.167,a=90.)
                    h.profile('PaleBrick',[(-2.62,6.912),(2.62,6.912),(0.,7.717)],0.,.196,c=.798)


def stump(p,h):
    """Suggest the documented teardrop carving, without copying a drawing."""
    r = .734
    p.slab('MarbleCut',0,0,.327,1.79,1.79,.373,.061,c=.818,chip=.321)
    p.lathe('Limestone',0,0,.31,[(0.,.842),(.172,.914),(.319,.802),(.358,.852),
                                  (.443,.783)],14,.852)
    worn(p.sub(z=.732),r,h,'MarbleCut',.922)
    for j in range(max(0,int((h-.695)/.974))):
        for k in range(7):
            f = p.sub(a=k*360./7.+25.71*(j%2)).sub(y=.712,z=.865+j*.94)
            crest = [(0.,.741),(-.149,.43),(-.168,.136),(-.069,.032),
                     (.062,.022),(.174,.132),(.142,.432)]
            for a,b in zip(crest,crest[1:]+crest[:1]):
                f.face('MarbleCut',[(a[0],-.041,a[1]),(0.,.106,.195),(b[0],-.041,b[1])],.862)


def remnant(q,p,name,heights):
    with q.group(p,name):
        f = stepped(q,p,name,5.93,5.44)
        f.box('Limestone',0,0,-.034,5.286,5.061,1.064,.067,.761,chip=.59,omit=(4,))
        f.slab('MarbleCut',0,0,1.241,5.522,5.278,.24,.04,c=.946,chip=.38)
        for h,(i,j) in zip(heights,((-1,-1),(1,-1),(1,1),(-1,1))):
            stump(f.sub(i*1.141,j*1.089,1.241),h)


def collar(q,p,name,i):
    """Open collars dress the retained shafts without covering their faces."""
    with q.group(p,name):
        p.lathe('MarbleCut',0,0,.0,[(-.024,.802),(.114,.802),(.161,.698),
                (.246,.761),(.318,.709),(.387,.564)],12,.79,caps=False)
        p.lathe('Limestone',0,0,.0,[(6.005,.507),(6.084,.612),(6.142,.549),
                (6.356,.707),(6.425,.705),(6.537,.633)],12,.83,caps=False)
        for j in range(8):
            g = p.sub(a=45*j)
            g.face('MarbleCut' if (i+j)%5 else 'Verde',
                   [(.549,0.,6.104),(.666,.122,6.273),
                    (.719,0.,6.389),(.666,-.122,6.273)],.816)
        for m in (-1,1):
            p.box('MarbleCut',0.,.686*m,6.941,1.502,.19,.115,c=.805)


def portico(q,p,name,i):
    # Against the inner face of the existing brick drum. The rear edge
    # remains off the brick. No alteration to roof, columns or entrance gaps.
    with q.group(p,name):
        p.box('MarbleCut',0,0,-.021,5.12,.248,1.26,c=.763)
        p.box('Limestone',0,.023,1.178,5.266,.279,.21,c=.899)
        p.box('Flaking' if i%3 else 'EarthGreen',0,-.043,1.368,5.153,.183,4.411,c=.834)
        p.box('MarbleCut',0,.047,5.738,5.201,.251,.212,c=.811)
        for s in (-1,1):
            p.box('PaleBrick',2.441*s,.095,1.321,.21,.197,4.429,c=.91)
        if i%3==1:
            seating(p.sub(y=1.096),4.282)
            p.arch('Limestone',0,.08,2.749,1.534,.202,.221,n=12,c=.857)
        else:
            p.box('Wood',0,.129,1.388,3.841,.218,2.065,c=.466)
            p.box('Cedar',0,.214,3.421,4.062,.327,.227,c=.808,grain=1)
            for j in range(9):
                p.box('Wood',(j-4)*.379,.246,1.437,.359,.146,1.937,
                      c=p.rng.uniform(.631,.933),grain=3)
            for z in (1.621,3.023):
                p.box('Wood',0,.313,z,3.61,.143,.183,c=.695,grain=1)
            p.box('MarbleCut',0,.269,1.2,4.129,.721,.215,c=.947)

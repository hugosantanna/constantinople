"""Sculptural relief for the fictional sanctuary. No written inscriptions.

Local +X crosses the façade, +Y recedes into the portico, and Z is measured
from the court. The birds are modelled into the stone of the east tympanum.
"""
from math import sin, cos, pi, tau, hypot
from palace_apollo_order import AZURE, OXIDE, PALE


def _boss(p,m,x,z,rx,rz,plane,depth,tone,n=20):
    """A projecting elliptical boss with a sharply modelled rim."""
    def at(a,h):
        return x+rx*cos(a)*cos(h),plane-depth*sin(h),z+rz*sin(a)*cos(h)
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n
        for k in range(3):
            s,t=k*pi/8,(k+1)*pi/8
            p.face(m,[at(a,s),at(b,s),at(b,t),at(a,t)],tone)
        p.face(m,[at(a,3*pi/8),at(b,3*pi/8),(x,plane-depth,z)],tone)


def _plume(p,m,a,b,w,plane,depth,tone,sweep=0.,notch=0.):
    """Cut a swept feather into asymmetric facets, with a raised central barb."""
    x,z=a
    dx,dz=b[0]-x,b[1]-z
    length=hypot(dx,dz)
    ca,sa=dx/length,dz/length
    prev=None
    for t,r,h in ((0.,.18,.05),(.21,.71,.83),(.53,1.,1.),(.80,.61,.61),(1.,.028,.018)):
        ring=[]
        for side,rise in ((-1.,0.),(-.19,.77),(.07,1.),(.94,.02)):
            drift=sweep*sin(t*pi)+w*r*side
            if t==.80 and side<0.:drift+=w*notch
            ring.append((x+t*dx-sa*drift,plane-depth*rise*h,z+t*dz+ca*drift))
        if prev is not None:
            for i in range(3):
                p.face(m,[prev[i],ring[i],ring[i+1],prev[i+1]],tone)
        prev=ring


def _neck(p,side):
    # Cross-sections perpendicular to a long, curved neck. The right-hand
    # breast has lost some of its original relief.
    path=[(2.27,8.49,.185),(2.10,8.525,.198),(1.935,8.619,.188),
          (1.822,8.798,.144),(1.809,8.967,.10),(1.879,9.186,.091),
          (1.867,9.313,.086),(1.775,9.406,.088),(1.632,9.443,.088),
          (1.539,9.407,.112)]
    prev=None
    for j,(x,z,r) in enumerate(path):
        x0,z0,_=path[max(j-1,0)]
        x1,z1,_=path[min(j+1,len(path)-1)]
        h=hypot(x1-x0,z1-z0)
        u,v=-(z1-z0)/h,side*(x1-x0)/h
        ring=[]
        for k in range(9):
            a=pi*k/8
            t=-cos(a)
            ring.append((x*side+r*t*u,-.469-(r+.086)*sin(a),z+r*t*v))
        if prev is not None:
            for k in range(8):
                p.face('MarbleCut',[prev[k],ring[k],ring[k+1],prev[k+1]],PALE)
        prev=ring
    _boss(p,'StoaCap',1.495*side,9.394,.21,.14,-.462,.184,.956)
    # Tapered bill, with an oxidised tip and a dark inset eye.
    p.profile('Gilt',[(side*x,z) for x,z in
                ((1.384,9.397),(1.177,9.308),(1.097,9.224),
                 (1.164,9.224),(1.361,9.297),(1.424,9.341))],-.537,.202,c=.758)
    p.rod('UmberBronze',(1.427*side,-.578,9.417),(1.427*side,-.666,9.417),.036,n=12,end=.83)
    p.rod('Gilt',(1.423*side,-.658,9.422),(1.423*side,-.674,9.422),.012,n=8,end=.67)


def _swan(p,s):
    # Body, mantle and stepped flights. The two birds share a pose, but
    # the wing on the lost corner is missing its two outer pinions.
    _boss(p,'MarbleCut',s*2.512,8.606,.765,.325,-.449,.298,PALE,28)
    _neck(p,s)
    p.profile('StoaCap',[(s*x,z) for x,z in
          ((2.04,8.54),(2.26,8.849),(2.77,9.087),(3.208,9.078),
           (3.683,8.95),(4.026,8.973),(3.808,8.755),(3.282,8.58),
           (2.591,8.44),(2.343,8.462))],-.538,.158,c=.839)
    _plume(p,'StoaCap',(s*2.69,8.462),(s*3.91,8.336),.116,-.451,.214,.99,.093*s)
    _plume(p,'MarbleCut',(s*2.697,8.512),(s*3.65,8.395),.090,-.466,.235,.914,.103*s)
    for j in range(7):
        end=4.612-.175*j
        if s>0 and j<2:end-=.63-.22*j
        start=(s*(2.5+.061*j),8.962-.074*j)
        finish=(s*end,8.931-.057*j)
        _plume(p,'MarbleCut',start,finish,.104-.006*j,-.465,
               .262+.009*j,.94-.019*j,(.158-.023*j)*s,.24 if j%3==0 else 0.)
    for j in range(5):
        _plume(p,'StoaCap',(s*2.151,8.525+j*.046),(s*(2.968-.061*j),8.526+.132*j),
               .118,-.566,.259,1.,.083*s)
    for j in range(4):
        _plume(p,'MarbleCut',(s*(2.071+.031*j),8.519),(s*(2.391+.094*j),8.715+.088*j),
               .071,-.597,.235,.95,.052*s)
    # Remnant wave beneath one bird, terminating in a bronze curl.
    p.beam('Lime',(1.497*s,-.495,8.292),(4.124*s,-.495,8.292),.073,.045,c=AZURE)
    for i in range(4):
        p.arch('Gilt',(1.79+.557*i)*s,-.512,8.25,.235,.049,.025,c=.69,
               n=8,start=0,span=180,rise=.087)


def _sun(p):
    for j in range(20):
        a=j*tau/20
        dx,dz=cos(a),sin(a)
        tip=.91 if j%2==0 else .732
        if j in (14,15,16):tip*=.839
        if j==8:tip*=.693
        _plume(p,'Gilt',(.33*dx,.33*dz),(tip*dx,tip*dz),
               .075 if j%2 else .101,-.472,.199,.852 if j%2 else .949,.023)
    p.rod('StoaFoot',(0,-.463,0),(0,-.681,0),.47,n=48,end=.968)
    p.rod('Lime',(0,-.667,0),(0,-.704,0),.427,n=40,c=AZURE)
    p.arch('Gilt',0,-.693,0,.411,.077,.036,n=48,c=.894,span=360)
    p.arch('UmberBronze',0,-.696,0,.32,.071,.019,n=48,c=.807,span=360)
    _boss(p,'Gilt',0.,0.,.332,.332,-.701,.164,.895,32)
    for i in range(20):
        a=tau*i/20
        x,z=.377*cos(a),.377*sin(a)
        p.rod('Gilt' if i%7 else 'GreenCopper',(x,-.691,z),(x,-.732,z),.017,n=7,end=.612)


def palmette(p):
    # The ridge ornament is broken across one edge. Each leaf has a stone
    # back, so the crown still has depth from the upper entrance.
    p.box('StoaCap',0,0,0,.782,.494,.164,.024,c=.784,chip=1.13)
    p.box('Lime',0,0,.134,.717,.404,.067,.014,c=OXIDE)
    for i in range(-3,4):
        a=pi/2-i*.309
        cut=.77 if i==3 else 1.
        r=(.733-.035*abs(i))*cut
        dx,dz=r*cos(a),r*sin(a)
        x,z=.103*i,.171
        p.profile('MarbleCut',[(x-.063,z),(x+.063,z),(x+dx*.81+.055,z+dz*.72-.04*i),
                   (x+dx,z+dz),(x+dx*.73-.052,z+dz*.806+.014*i)],0,.197,c=PALE)
        _plume(p,'Gilt',(x,z),(x+dx*.94,z+dz*.94),.045,-.095,.052,.76)


def relief(p):
    _sun(p.sub(z=9.064))
    for s in (-1,1):
        _swan(p,s)
    # Only the intact north end retains this long curling spray.
    for i in range(2):
        f=p.sub(-5.12-i*.987,-.479,8.5-i*.057)
        f.arch('StoaCap',0,0,0,.131,.149,.071,n=19,c=.93,start=-88,span=318)
        f.rod('GreenCopper',(0,.03,0),(0,-.083,0),.076,n=10,c=.76)
        _plume(f,'Gilt',(-.170,.107),(-.792,-.091),.079,.023,.098,.71,-.105)
    palmette(p.sub(y=-.113,z=10.424))

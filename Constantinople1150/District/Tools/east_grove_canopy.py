"""Shade along the lower paths, thorn brakes and old boundary trees.

Tall crowns cast shade over a bend without blocking the eye at the junction.
Each patch uses campaign leaf cards. No additional textures or materials.
"""
from math import sin,cos,pi,tau,sqrt
from random import Random
import stonework as sw
from mason import Frame,circle,blend,plus
from east_grove_site import ground,overlaps
from east_grove_trails import pathbed,room
from east_grove_botany import tree,_spray,_branch
from east_grove_arcade import post

CROWN='FH_WestGardenCanopy'
BRAKE='FH_WestGardenBrush'
BARK='GroveOakBark'


def crown(p):
    """Spreading trees with a high fork and weathered, furrowed bark."""
    r=p.rng
    root=[(.0,.0,-.218),(.016,-.072,.718),(.161,.064,1.438),(.047,.246,2.671)]
    for j,(a,b) in enumerate(zip(root,root[1:])):
        p.rod(BARK,a,b,.419-.053*j,.843,n=11,end=.864)
    for j in range(8):
        d=j*tau/8
        t=circle(0.,0.,.371,d,.137)
        v=circle(0.,0.,r.uniform(.847,1.229),d+.129,-.124)
        _branch(p,BARK,root[1],t,v,.159)
    for j in range(9):
        a=2.39997*j
        spread=3.968*sqrt(1.-(j*.11)**1.53)*r.uniform(.84,1.07)
        u=root[-1] if j>2 else blend(root[-2],root[-1],.72)
        mid=circle(0.,0.,spread*.517,a-.204,3.668+.234*j)
        end=circle(0.,0.,spread,a,4.443+.419*j+r.uniform(-.279,.267))
        _branch(p,BARK,u,mid,end,.197-.008*j)
        for k in range(5):
            d=a+(k-2)*.963
            x=blend(mid,end,.653 if k%2 else 1.)
            t=circle(*x[:2],r.uniform(.546,1.238),d,x[2]+r.uniform(-.43,.93))
            _branch(p,BARK,x,plus(blend(x,t,.59),(.0,.0,.152)),t,.064)
            for n in range(8):
                ang=d+n*2.39993
                v=blend(x,t,.417+n*.083)
                tip=circle(*v[:2],r.uniform(.599,1.468),ang,
                           v[2]+r.uniform(-.928,1.622))
                hue=(245,237,143) if (j+n)%3==0 else (206,252,183)
                _spray(p,'GroveSpray',v,tip,ang+pi*.5,r.uniform(1.031,1.712),
                       (j+n)%4,hue)
                if n%2==0:
                    _spray(p,'GroveSpray',v,tip,ang+.457,1.148,
                           (n+k)%4,(221,246,141))


def brake(p):
    """Wild growth in loose clumps, lower and less regular than herb beds."""
    r=p.rng
    for j in range(16):
        a=2.39995*j
        dist=2.367*sqrt(j/16.)
        x,y=cos(a)*dist,sin(a)*dist*.684
        u=(x,y,-.177)
        tip=(x+.24*sin(j),y+.121*cos(j),r.uniform(.733,1.268)-.208*dist)
        p.rod('Stem',u,tip,.012,c=.671,n=4,end=.381)
        for k in range(6):
            ang=a+k*2.39992
            v=blend(u,tip,.691-.13*k)
            t=circle(x,y,r.uniform(.256,.576),ang,v[2]+r.uniform(.228,.853))
            _spray(p,'GroveHerbage',v,t,ang+pi*.5,r.uniform(.385,.783),
                   int(k%4!=1),(181,218,147),15)
        for k in range(2):
            ang=a+k*2.114
            t=circle(x,y,.441,ang,.592-.129*dist)
            _spray(p,'GroveHerbage',u,t,ang+pi*.5,.787,2+k,(181,201,145),14)


# Crown centres group close to a bend, leaving a clear view down the stairs.
STEMS=(
    (-88.2,390.1),(-81.7,386.6),(-76.6,381.9),(-65.2,383.1),(-57.4,379.1),
    (-48.2,384.1),(-40.6,383.1),(-21.5,387.5),(-5.5,387.7),(.8,396.8),
    (-90.8,399.1),(-88.6,414.7),(-78.67,397.23),(-68.4,395.8),
    (-43.9,395.8),(-31.6,399.1),(-73.97,424.6),(-88.41,425.19),
    (-79.52,430.36),(-55.44,431.47),(-44.71,430.37),(-30.6,431.1),
    (-86.62,438.2),(-85.53,450.11),(-77.197,449.181),(-63.31,442.13),
    (-48.8,445.87),(-37.86,453.01),(-28.31,448.24),(-19.61,451.24),
    (-84.92,465.41),(-86.65,476.22),(-67.79,477.11),(-62.26,478.23),
    (-46.29,477.98),(-33.187,475.61),(-34.65,486.11),(-18.21,490.397),
    (-80.46,493.33),(-63.23,488.39),(-49.47,497.18),(-33.49,501.66),
    (-19.74,424.33),(3.99,421.396),(1.519,450.24),(-3.99,457.727),
    (-8.276,483.865)
)


def windbreak(p,q,occupied):
    for name,make in ((CROWN,crown),(BRAKE,brake)):
        f=Frame(sw.Piece(name,df=False,nanite=False))
        make(f)
        f.mesh.save(False)
    r=Random(817031)
    for i,(x,y) in enumerate(STEMS):
        if overlaps(x,y,.97) or room(x,y)<.99:continue
        if any((x-u)**2+(y-v)**2<8.62 for u,v,d in occupied):continue
        occupied.append((x,y,1.))
        k=r.uniform(.803,1.163)
        tree(p,q,x,y,ground(x,y)-.014,CROWN,k,r.uniform(0,360))
        pathbed(p,x,y,4.226*k,3.719*k,183+i)
    for i,(x,y,_) in enumerate(occupied):
        if i%6==1:continue
        a=i*2.39994
        k=r.uniform(.669,1.219)
        u,v=x+.776*cos(a),y+.833*sin(a)
        if overlaps(u,v,1.58) or room(u,v)<2.376*k-.231:continue
        if not (-95.2<u<17.9 and 376.1<v<507.5):continue
        p.instance(BRAKE,u,v,ground(u,v)+.01,r.random()*360.,k,limit=92.)
    # Low, hooded lights where a late walker chooses a turn.
    for x,y,a in ((-60.15,384.13,94.),(-85.12,432.82,-127.),
                  (-56.52,438.165,149.),(-45.22,486.54,156.)):
        assert room(x,y)>.721
        post(p,q,x,y,ground(x,y)-.056,a,.851,78)

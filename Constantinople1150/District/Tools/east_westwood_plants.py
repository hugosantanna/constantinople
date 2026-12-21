"""Small shared models for the sloping grassland under the stands."""
from math import atan2, cos, degrees, pi, sin, sqrt, tau
import numpy as np
import stonework as sw
import district_land as land
from mason import Frame, blend, circle, plus
from east_grove_botany import _spray, _branch
from east_grove_site import ground
from east_garden_plants import _leaves

OLIVE='FH_WestwoodOlive'
MEADOW='FH_WestwoodMeadow'
BRUSH='FH_WestwoodThorn'
GRADES=(0.,.095,.194,.305)


def _olive(p):
    """Two twisted stems, exposed roots and a broken, silvery crown."""
    rng=p.rng
    bark='GroveOakBark'
    for j in range(7):
        a=j*tau/7.
        foot=circle(0.,0.,.305,a+.18,.084)
        toe=circle(0.,0.,rng.uniform(.599,.992),a,-.274)
        _branch(p,bark,(-.11,.02,.537),foot,toe,.121)
    fork=[(0.,0.,-.267),(-.104,.032,.515),(.016,.023,.872),(.219,.145,1.357)]
    snag=[(-.137,.058,.36),(-.354,-.119,.913),(-.379,.109,1.271),(-.478,.139,1.695)]
    for path,r in ((fork,.321),(snag,.203)):
        for i,(a,b) in enumerate(zip(path,path[1:])):
            p.rod(bark,a,b,r,.759,n=10,end=.81)
            for k in range(4):
                t=k*pi*.5+i*.418
                aa=circle(*a[:2],r*.857,t,a[2])
                bb=circle(*b[:2],r*.708,t+.418,b[2])
                p.rod(bark,aa,bb,.301*r,rng.uniform(.67,.977),n=6,end=.827)
            r*=.838
    blades=[]
    for j in range(9):
        d=2.4002*j
        root=snag[-1] if cos(d)<-.16 else fork[-1]
        span=(1.-.72*(j/9.)**2)*rng.uniform(1.32,1.82)
        elbow=circle(*root[:2],span*.62,d-.216,1.864+j*.167)
        tip=circle(*root[:2],span,d,2.263+j*.197+rng.uniform(-.107,.207))
        _branch(p,bark,root,elbow,tip,.107-.0054*j)
        for i in range(4):
            a=d+(i-1.5)*1.172
            base=blend(elbow,tip,.412 if i%2 else 1.)
            t=circle(*base[:2],rng.uniform(.356,.622),a,base[2]+rng.uniform(.108,.621))
            _branch(p,bark,base,plus(blend(base,t,.542),(0.,0.,-.095)),t,.036)
            for k in range(5):
                u=a+k*2.3999
                v=blend(base,t,.451+.137*k)
                bud=circle(*v[:2],rng.uniform(.208,.475),u,v[2]+rng.uniform(-.293,.417))
                p.rod('Stem',v,bud,.009,.788,n=4,end=.319)
                _spray(p,'GroveSpray',v,bud,u+pi*.5,.537,(j+k)%4,(229,248,245))
                if (k+j)%2:
                    _spray(p,'GroveHerbage',v,bud,u+.341,.324,1,(186,226,218),11)
                # Narrow flexible leaves. One pale turn and one darker
                # upper face on each pair interrupt the regular sprays.
                for s in (-1,1):
                    for n in range(3):
                        join=blend(v,bud,.339+n*.327)
                        blades.append((join,u+s*(.975-.147*n),rng.uniform(-.87,.88),
                                       rng.uniform(.112,.198),.024,rng.uniform(.743,1.205)))
    _leaves(p,blades,(196,214,247))


def _thorn(p,slope,roots):
    """Low domed bushes with rambling sides and young upward shoots."""
    rng=p.rng
    for j in range(17):
        a=2.3997*j
        h=sqrt(j/17.)
        x,y=1.319*cos(a)*h,.996*sin(a)*h
        z=slope*x
        foot=(x,y,z-.147)
        roots.append(foot)
        elbow=circle(x,y,.324*h,a,z+.48)
        bud=circle(x,y,.436*h,a-.37,z+rng.uniform(1.147,1.665)-.63*h)
        _branch(p,'Stem',foot,elbow,bud,.021)
        for k in range(9):
            d=a+k*2.39
            root=blend(foot,bud,.185+.101*k)
            reach=rng.uniform(.285,.603)
            tip=circle(*root[:2],reach,d,root[2]+rng.uniform(.163,.524))
            _spray(p,'GroveHerbage',root,tip,d+.5*pi,.671,1,(167,205,119),13)
            if k%3==2:
                _spray(p,'GroveSpray',root,tip,d+.149,.643,(j+k)%4,(188,216,177))


def _flower(p,x,y,z,index):
    rng=p.rng
    hue=((199,68,29),(249,207,104),(198,150,222),(248,240,209))[index%4]
    h=rng.uniform(.314,.671)
    dst=(x+.054,y+.113,z+h)
    p.rod('Stem',(x,y,z-.112),dst,.004,.885,n=4,end=.573)
    for s in (-1,1):
        a=p.sub(*blend((x,y,z),dst,.409+s*.136),a=s*91.)
        a.face('ManganaVine',[(0,0,0),(.048,-.022,.077),(.133,0.,.087),(.05,.021,.061)],
               [(113,149,75,0),(149,218,110,6),(206,239,135,15),(156,189,109,6)])
    for i in range(5):
        a=p.sub(*dst,a=i*72.,k=rng.uniform(.71,1.336))
        a.face('Linen',[(0.,-.007,0.),(.029,-.017,.006),(.045,.004,.016),
                        (.031,.021,.013),(0.,.006,.002)],hue)
    p.drum('Giallo',*dst,.012,.009,n=6)


def _meadow(p,slope,roots):
    """Wild grass with broken edges, heads of straw, daisies and poppies."""
    rng=p.rng
    for i in range(68):
        a=i*2.39977
        d=1.893*sqrt((i+.425)/68.)*rng.uniform(.771,1.089)
        x,y=cos(a)*d,sin(a)*d*.637
        z=slope*x
        h=rng.uniform(.311,.732)-.107*d
        roots.append((x,y,z-.104))
        tint=rng.choice(((229,204,155),(202,231,142),(214,222,166),(232,218,181)))
        for j in range(3):
            theta=a+j*2.217
            root=(x,y,z-.112)
            top=circle(x+.037,y+.067,rng.uniform(.097,.424),theta,z+h*rng.uniform(.68,1.24))
            tile=3 if (j+i)%3 else 2
            _spray(p,'GroveHerbage',root,top,theta+.5*pi,rng.uniform(.276,.617),tile,tint,26)
        if i%8==2:
            _flower(p,x,y,z,(i//8)%4)
        if i%4==1:
            # A broken halo of pale through-stems in front of the darker
            # underbrush. Vertex alpha fixes the root and frees the tips.
            for j in range(3):
                v=p.sub(x,y,z,a=degrees(a)+j*71.)
                length=h+rng.uniform(.029,.167)
                pt=[(0.,-.006,-.104),(.047,-.004,.67*length),(.13,-.001,length),
                    (.061,.006,.67*length),(0.,.009,-.104)]
                c=[(113,129,61,0),(191,206,99,7),(239,229,158,24),
                   (186,182,74,11),(127,149,63,0)]
                v.face('ManganaVine',pt,c)
                v.face('Linen',[(.122,.001,length-.057),(.13,-.011,length),
                                (.185,.004,length+.067),(.148,.011,length)],(218,184,128))


def botanical_models():
    anchors={}
    for name,make,args in [(OLIVE,_olive,())]+[
            (name+str(i),make,(s,)) for i,s in enumerate(GRADES)
            for name,make in ((MEADOW,_meadow),(BRUSH,_thorn))]:
        p=Frame(sw.Piece(name,df=False,nanite=False,cast=not name.startswith(MEADOW)))
        if name==OLIVE:make(p)
        else:
            roots=[]
            make(p,*args,roots)
            anchors[name]=np.array(roots).T
        p.mesh.save(False)
    return anchors


def rooted(p,x,y,kind,scale,rng,anchors):
    """Align a patch's local positive X uphill, fit its roots to grade."""
    h=ground(x,y)
    dx=(ground(x+1.,y)-ground(x-1.,y))*.5
    dy=(ground(x,y+1.)-ground(x,y-1.))*.5
    slope=(dx*dx+dy*dy)**.5
    index=min(range(len(GRADES)),key=lambda i:abs(GRADES[i]-slope))
    angle=degrees(atan2(dy,dx))+rng.uniform(-5.,5.) if index else rng.uniform(0.,360.)
    key=kind+str(index)
    u,v,z=anchors[key]*scale
    theta=angle*pi/180.
    xx=x+u*cos(theta)-v*sin(theta)
    yy=y+v*cos(theta)+u*sin(theta)
    # A patch crossing a terrain diagonal can have two different grades.
    # Test the far side of every root before choosing the final offset.
    seat=np.min(land.interpolate(land.peninsula_grid(),xx,yy)-z)-.008
    p.instance(key,x,y,min(h-.029,seat),angle,scale,limit=177. if kind==BRUSH else 85.)

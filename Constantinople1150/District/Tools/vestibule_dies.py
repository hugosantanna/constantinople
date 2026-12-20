"""Original casting dies for the west approaches of Hagia Sophia.

The silver paths are measured from figure 69 of the 1894 study. Their
ordering, compass rings and classic frame types follow the sources in
Docs/FirstHillRelief.md. Small details of the casting are reconstructed.
"""
from math import tau, sin, cos
from pathlib import Path

import cv2
import numpy as np

import chasing
from chasing import Plate, ramp, smooth
import inlay_lines
from stonework import digest


def stamp():
    return digest(b''.join(Path(module.__file__).read_bytes()
                           for module in (chasing,inlay_lines)))[:16]


def cable(x,width):
    return np.sqrt(np.clip(1-(x/width)**2,0,1))


def bead(x,y,width):
    return np.sqrt(np.clip(1-(x/width)**2-(y/width)**2,0,1))


def boss(x,y,n,inner=.25):
    """Cupped petals. Each has a central ridge and a hollow on either side."""
    r=np.hypot(x,y)
    a=(np.arctan2(y,x)*n/tau+.5)%1.-.5
    u=(r-.54)*2.25
    leaf=np.sqrt(np.clip(1-u*u-(a*2.22)**2,0,1))
    return (leaf*(.7+.3*np.cos(a*8.7))+.51*cable(r-.95,.041)
            +.44*cable(r-inner,.045)+1.26*bead(x,y,inner*.86))


def monograms(n):
    # One column per leaf, two rows per large panel. Each atlas cell has
    # an inset border so the carved strokes survive texture filtering.
    side=n//4
    plate=Plate(n,(2.56,2.56),92113)
    mask=np.zeros((n,n),'f')
    for i,lines in enumerate(inlay_lines.SIGNS):
        x=(i%2)*2*side+side
        y=(i//2)*side+side//2
        path=[np.int32(np.rint(np.asarray(seq)*(.86*side/500)+(x,y))) for seq in lines]
        # Supplied points are paths of the strokes, not font characters.
        cv2.fillPoly(mask,path,1.)
    x=(plate.u*2%1.-.5)*2/.43
    y=(plate.v*4%1.-.5)/.43
    r=np.hypot(x,y)
    ink=smooth(mask,.85*n/2048)
    beadwire=cable(r-.964,.026)
    edge=cable(r-.998,.008)+cable(r-.924,.009)
    plate.add(beadwire,-.76)
    plate.add(edge,-.72)
    plate.add(smooth(ink,2.75*n/2048),-3.76)
    plate.add(smooth(ink,1.6*n/2048),-.48)
    plate.silver(np.clip(ink+beadwire*1.27+edge*.53,0,1),3.71)
    # The engraved field continues out to the moulded frame.
    for s in (-1,1):
        for k in (.36,.387):
            plate.add(cable((plate.u*2%1.-.5)-s*k,.003),-.86)
    return plate.finish('Plate')


class Die:
    """Coordinates in thousandths of a repeat. The 4 strips share a plate."""
    def __init__(self,n):
        self.n=n
        self.cover=np.zeros((n,n),'u1')

    def path(self,pts,r):
        xy=np.rint(np.asarray(pts)*self.n/1000).astype('i')
        shifts=[0]
        if xy[:,0].min()<r:shifts.append(self.n)
        if xy[:,0].max()>self.n-r:shifts.append(-self.n)
        for s in shifts:
            cv2.polylines(self.cover,[xy+np.int32((s,0))],False,255,
                          max(1,round(self.n*r/500)),lineType=cv2.LINE_AA)

    def curve(self,a,b,c,r):
        u=np.linspace(0.,1.,24)[:,None]
        self.path((1-u)**2*a+2*(1-u)*u*b+u*u*c,r)

    def strike(self,plate,mm,soft):
        profile=self.cover.astype('f')/255.
        self.cover.fill(0)
        plate.add(smooth(profile,self.n*soft/1000),mm,bright=mm>0)


def mouldings(n):
    """Four running orders. A meander, a grape vine, a bead-and-reel
    and the silver bindings on the two flanking narthex entrances.
    """
    p=Plate(n,.614,88904)
    die=Die(n)
    u=p.u
    y=(p.v*4%1.-.5)*2
    course=(p.v*4).astype('i')
    p.add(cable(y-.871,.054)+cable(y+.871,.054),2.06,True)
    p.add(cable(abs(y)-.734,.036),-1.48)
    p.add(bead((u*48%1.-.5)*.17,abs(y)-.819,.052),1.98,True)
    # Key frets. The run comes back through the spiral before rising
    # into its successor. Raised beds have chased hairlines at their edges.
    for i in range(4):
        die.path([(250*i+x,125+y) for x,y in
                  ((0,72),(201,72),(201,-39),(91,-39),(91,-4),(161,-4),
                   (161,34),(47,34),(47,-74),(250,-74),(250,72))],10)
    die.strike(p,3.86,3.98)
    # Alternating upturned and downturned tendrils.
    for i in range(4):
        s=(-1)**i
        a=i*250
        def at(x,y):return a+x,375+s*y
        die.curve(at(0,0),at(125,-148),at(250,0),8)
        die.curve(at(40,-40),at(112,59),at(167,7),6)
        die.curve(at(167,7),at(194,-47),at(142,-40),6)
        die.curve(at(142,-40),at(108,-39),at(132,-16),5)
        # Palm leaves grow from the stems between bunches of grapes.
        for j in range(5):
            die.curve(at(31,-4),at(49-12*j,34+3*j),at(84-j*21,53+9*sin(j)),5)
        die.curve(at(218,-24),at(201,-3),at(206,24),5)
    die.strike(p,3.84,3.36)
    sprig=(u*4%1.)*250
    yv=(p.v-.375)*1000*np.where((u*4).astype('i')%2==0,1.,-1.).astype('f')
    for k in range(3):
        for j in range(3-k):
            p.add(bead(sprig-(204+(j+k*.5-1)*20),yv-21-18*k,11.66),4.96,True)
    # Elliptical hollows separated by pairs of chased florets.
    arc=(u*4%1.-.5)
    oval=np.hypot(arc/.237,y/.466)
    p.add((course==2)*(2.16*cable(oval-.96,.106)-2.62*ramp((1-oval)*2.1)),1.)
    side=((arc+.5)%1.)-.5
    p.add((course==2)*boss(side/.149,(abs(y)-.326)/.305,7),2.88,True)
    # Stepped terminal plaques and small seals. No repeated lettering.
    h=course==3
    straps=cable(abs(y)-.298,.047)
    x=(u*2%1.-.5)*4.
    g=np.minimum(np.maximum(abs(x)-.729,abs(y)-.309),
                 np.maximum(abs(x)-.854,abs(y)-.166))
    circ=np.hypot(abs(x)-.87,y)
    plate=ramp((.033-abs(g))/.018)*(circ>.27)
    p.silver(h*np.clip(plate+straps*(abs(x)>1.25)+
                       cable(circ-.247,.051)+cable(circ-.08,.06),0,1),-.69)
    p.add(h*bead(abs(x)-.88,y,.179),2.53,True)
    return p.finish('Fillet')


def make(request,n):
    key,_stamp=request
    if key=='Inlay':return monograms(n)
    if key=='Orders':return mouldings(n)
    raise KeyError(key)

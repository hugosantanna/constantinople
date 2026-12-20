"""Gold glass, dark lapis lettering and vine borders. The text follows
Anthologia Palatina I.1. Only the first and last few letters survive.
Mango and Hawkins, pp.125–127 and figs 13,14,19,21,22,24,41.
Two half arches meet on axis as in Hostetler's proposed layout. Letter
forms, punctuation, lost ornaments, spacing and tessera colour are our
own reconstruction. Units in metres, radians around the centre.
"""
from functools import lru_cache
import numpy as np
from mason import *
from shapely.geometry import Polygon,LineString,box as rectangle
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import apse

VERSES=('+ΑϹΟΙΠΛΑΝΟΙΚΑΘΕΙΛΟΝΕΝΘΑΔΕΙΚΟΝΑϹ','ΑΝΑΚΤΕϹΕϹΤΗΛΩϹΑΝΕΥϹΕΒΕΙϹΠΑΛΙΝ')
WIDTH={'Ι':.32,'Η':.73,'Τ':.72,'Λ':.73,'Α':.75,'Κ':.72,'Ε':.61,
       'Ν':.76,'Π':.74,'Ρ':.67,'Ϲ':.69,'Β':.66,'Θ':.8,'Ο':.79,'Ω':.91,
       'Δ':.83,'Υ':.78,'Ξ':.71,'Γ':.63,'Ϝ':.62,'Φ':.86,'Μ':.92,'+':.83,
       'Χ':.84,'ω':1.,'ΝΝ':1.16}

def polygons(s):
    if s.is_empty:return
    if isinstance(s,Polygon):yield orient(s,1)
    elif hasattr(s,'geoms'):
        for sub in s.geoms:yield from polygons(sub)

def glyph(c):
    """Monumental uncial capitals on a unit height grid, with small serifs."""
    strokes=[]
    def path(*xy,w=.085):
        strokes.append(LineString(xy).buffer(w*.5,cap_style=2,join_style=2))
    def edge(x,y,h=.248):path((x-h*.5,y),(x+h*.5,y),w=.054)
    def stem(x,y0=.027,y1=.973,serif=1):
        path((x,y0),(x,y1),w=.115)
        if serif:edge(x,y0);edge(x,y1)
    def arc(x,y,a,b,t0=-pi*.5,t1=pi*.5,steps=12,w=.086):
        path(*[(x+a*cos(t),y+b*sin(t)) for t in np.linspace(t0,t1,steps+1)],w=w)
    if c=='Ι':stem(.5)
    if c in 'ΑΛΔ':
        path((.07,.031),(.488,.93),w=.076)
        path((.456,.949),(.915,.035),w=.134)
        edge(.099,.027,.201);edge(.894,.027,.21)
        path((.366,.97),(.524,.97),w=.052)
        if c=='Δ':
            path((.043,.082),(.953,.082))
            for x in (.038,.958):path((x,.0),(x,.116))
        if c=='Α':
            path((.213,.365),(.426,.309),(.713,.419),w=.084)
    if c in 'ΟϹΘΕ':
        a,b=(.22*pi,1.78*pi) if c in 'ϹΕ' else (0.,2*pi)
        arc(.5,.5,.427,.45,a,b,24,.108)
        if c=='Ε':path((.08,.495),(.721,.495),w=.081)
        if c=='Θ':
            path((.209,.5),(.792,.5),w=.085)
            for x in (.209,.792):path((x,.41),(x,.589),w=.059)
    if c in 'ΗΝΠ':
        stem(.127);stem(.873)
        if c=='Η':path((.1,.511),(.9,.511),w=.078)
        if c=='Π':path((.023,.948),(.978,.948))
        if c=='Ν':path((.131,.954),(.869,.044),w=.116)
    if c in 'ΒΡ':
        stem(.16)
        for j in range(2 if c=='Β' else 1):
            y=.729 if not j else .275
            x=.425 if not j else .451
            arc(x,y,.417 if not j else .461,.222,w=.112)
            for u in (-1,1):path((.157,y+u*.221),(x+.04,y+u*.221),w=.074)
    if c=='Τ':
        stem(.5)
        path((.031,.947),(.968,.947),w=.092)
        for x in (.047,.953):path((x,.856),(x,.99),w=.054)
    if c=='Κ':
        stem(.137)
        path((.127,.471),(.868,.966),w=.075)
        path((.353,.615),(.89,.027),w=.13)
        for y in (.027,.973):edge(.88,y,.23)
    if c=='Υ':
        path((.044,.964),(.481,.502),(.944,.964))
        stem(.497,.026,.541,0);edge(.5,.027)
        for x in (.093,.899):edge(x,.973,.18)
    if c=='Ω':
        for s in (0,1):
            x=.297+.405*s
            arc(x,.378,.213,.316,pi,2*pi,12,.122)
            t=.084+.831*s
            path((t,.331),(t,.617),(t+(.09 if s==0 else -.09),.917))
        path((.50,.281),(.50,.666),w=.108)
    # Lettering for the tympana. The joined nus in ΙωΑΝΝΗϹ share a stem.
    if c=='ΝΝ':
        for x in (.115,.5,.885):stem(x)
        for x in (.115,.5):path((x,.95),(x+.385,.05),w=.109)
    if c=='Γ':
        stem(.156)
        path((.115,.946),(.949,.946),w=.097)
        path((.948,.987),(.948,.782),w=.078)
    if c=='Χ':
        path((.085,.966),(.913,.034),w=.118)
        path((.089,.036),(.913,.962),w=.087)
        for x in (.09,.91):
            for y in (.028,.972):edge(x,y,.174)
    if c=='Φ':
        stem(.498)
        arc(.5,.524,.422,.284,0.,2*pi,24,.106)
    if c=='Μ':
        stem(.13);stem(.87)
        path((.13,.96),(.485,.33),(.87,.96),w=.094)
    if c=='ω':
        arc(.298,.438,.201,.361,.56*pi,2.*pi,17,.111)
        arc(.702,.438,.201,.361,pi,2.44*pi,17,.111)
        path((.5,.385),(.5,.686),w=.108)
    if c=='+':
        path((.5,.005),(.5,.995),w=.118)
        path((.02,.517),(.98,.517),w=.095)
        for x in (.04,.96):path((x,.395),(x,.632),w=.07)
        for y in (.032,.968):edge(.5,y,.284)
    assert strokes,c
    return unary_union(strokes).intersection(rectangle(0,0,1,1))

@lru_cache(maxsize=None)
def form(c):
    t=glyph(c)
    for p in polygons(t):
        assert p.is_valid
    return t


def width(c):return WIDTH[c]*.43
def fit(text,first,last):
    gap=(last-first-sum(width(c) for c in text))/(len(text)-1)
    assert .012<gap<.128,(gap,text)
    x=first
    for c in text:
        yield x,c
        x+=width(c)+gap

def write_verses(p):
    from shapely.affinity import scale,translate
    radius=6.798
    half=pi*.5*radius
    pad=.842
    h=.4
    margin=.555*.5
    letters=[]
    for verse,first,last in [(VERSES[0],-half+pad,-.056),(VERSES[1],.056,half-pad)]:
        for x,c in fit(verse,first,last):
            letters.append(translate(scale(form(c),width(c),h,origin=(0,0)),x,-h*.5))
    ink=unary_union(letters)
    assert len(letters)==sum(map(len,VERSES))
    # Positive y is radial up, positive x reads from left to right.
    # Both gold and lettering use exactly the same plane and tile origin.
    def plane(x,y):
        a=x/radius
        return (-(radius+y)*sin(a),-.0023,apse.BASE+.263+(radius+y)*cos(a))
    # Keep long triangles out of the gold between letters by splitting
    # before mapping the inscription to the arch.
    def tessellate(material,shape):
        uvscale=matfactors(material)
        # Triangulate after the arc transformation. Mapping long thin
        # diagonals through the arch can otherwise reverse a serif.
        for poly in polygons(shape):
            rings=[np.array(q.coords,dtype='f8')[:-1,:2] for q in (poly.exterior,*poly.interiors)]
            end=np.cumsum([len(q) for q in rings]).astype('u4')
            xy=np.vstack(rings)
            xyz=np.array([plane(x,y) for x,y in xy],dtype='f4').astype('f8')
            idx=earcut.triangulate_float64(xyz[:,[0,2]].copy(),end).reshape(-1,3)
            for corners in idx:
                a,b,c=xyz[corners]
                if (b[0]-a[0])*(c[2]-a[2])-(c[0]-a[0])*(b[2]-a[2])<1.e-8:continue
                p.face(material,xyz[corners],.973,xy[corners]/uvscale,normal=(0.,-1.,0.))
    for j in range(148):
        start=half*(j/74-1.)
        end=half*((j+1)/74-1.)
        partition=rectangle(start,-margin,end,margin)
        interior=partition.intersection(ink)
        tessellate('LapisLazuli',interior)
        tessellate('GoldVault',partition.difference(interior))
    return radius,margin

def frieze(p,path,across,n,vertical=1.,origin=.0):
    """Horizontal silver ivy plate along a ribbon with curved shoulders.
    UV seams share endpoints. Both sides are attached to a real surface."""
    from mosaic import original
    mat=original('SilverVine')
    u,v=matfactors(mat)
    # Stretch the centre two cycles of the drawing between matching leaves.
    def layout(i,j):
        a=i/n;b=j/4.
        return path(a,b)
    widths=[0.]
    for i in range(1,n+1):
        widths.append(widths[-1]+dist(layout(i,2),layout(i-1,2)))
    length=widths[-1]
    cycles=max(1,round(length/(across*1.988)))
    for i in range(n):
        for j in range(4):
            xy=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            corners=[layout(x,y) for x,y in xy]
            # Match direction against the analytic inward normal supplied by
            # the ribbon. Faces wind into the space from which they are seen.
            guide=path((i+.5)/n,(j+.5)/4.,True)
            actual=cross(minus(corners[1],corners[0]),minus(corners[2],corners[0]))
            if sum(a*b for a,b in zip(guide,actual))<0:
                xy.reverse();corners.reverse()
            ns=[path(x/n,y/4.,True) for x,y in xy]
            uv=[(widths[x]/u,y*across/(4*v)) for x,y in xy]
            pigment=[(origin+widths[x]/length*cycles,(.5+(y/4.-.5)*vertical)) for x,y in xy]
            p.face(mat,corners,.912,uv,ns,pigment)

def rim(p):
    surfaces['LapisLazuli']=dict(surfaces['BlueSmalt'],color=[.017,.042,.89],rough=1.065)
    radius,margin=write_verses(p)
    # The three adjacent bands are part of the west face. They share
    # boundaries with the lettering, behind which there is no extra sheet.
    for j in range(148):
        a=pi*j/148.
        b=pi*(j+1)/148.
        def point(t,r):return (r*cos(t),-.0023,apse.BASE+.263+r*sin(t))
        def low(t):return (apse.R*cos(t),0.,apse.BASE+apse.H*sin(t))
        def high(t):return (7.248*cos(t),0.,23.654+7.248*sin(t))
        def inside(t):return point(t,radius-margin)
        def outside(t):return point(t,radius+margin)
        for lower,upper in [(low,inside),(outside,high)]:
            p.face('GoldVault',[lower(a),upper(a),upper(b),lower(b)])
        # The deeper shell closes behind the narrowing on the weather side.
        p.face('PaleBrick',[high(a),high(b),
             (8.55*cos(b),0.,23.654+8.55*sin(b)),
             (8.55*cos(a),0.,23.654+8.55*sin(a))],.786)
    # Solid marble backing at the two step changes behind the last letters.
    for sign in (-1,1):
        p.box('GoldVault',sign*6.739,.04,22.519,1.042,.08,.593)
        # Carry the bed behind the rolled edge of the vine. Recess it
        # just behind the lower step where the two faces overlap.
        p.box('GoldVault',sign*6.902,.041,23.084,.917,.078,.611)
    # Garlands on the inner rim and at the east edge of the bema soffit.
    # The lip rolls from the apse face over the conch.
    def lower(u,v,n=False):
        a=pi*u
        t=v*pi*.5;rad=(apse.R*cos(a),apse.H*sin(a))
        norm=unit((cos(a)/apse.R,0.,sin(a)/apse.H))
        if n:return (-norm[0]*sin(t),-cos(t),-norm[2]*sin(t))
        ext=.123-.139*sin(t)
        y=.37-.377*cos(t)
        return rad[0]+norm[0]*ext,y,apse.BASE+rad[1]+norm[2]*ext
    frieze(p,lower,.402,296)
    def upper(u,v,n=False):
        a=pi*u
        if n:return -cos(a),0.,-sin(a)
        r=7.22-.012*sin(pi*v)
        return r*cos(a),-.593*v-.002,23.654+r*sin(a)
    frieze(p,upper,.593,300)
    for sign in (-1,1):
        def under(u,v,n=False):
            if n:return -sign,0.,-.057
            angle=(.039+.495*v)/7.248
            r=7.235-.011*sin(pi*v)
            return sign*r*cos(angle),-.589-u*5.565,23.654+r*sin(angle)
        frieze(p,under,.495,76)
    # Vine at the base of the conch. The strip follows the real ellipsoid.
    def lower_band(u,v,n=False):
        phi=u*pi
        z=.489+.61*v
        r=apse.R*sqrt(1.-(z/apse.H)**2)-.009-.01*sin(pi*v)
        if n:return unit((-cos(phi),-sin(phi),-z/r))
        return r*cos(phi),r*sin(phi),apse.BASE+z
    frieze(p,lower_band,.61,250)
    from vaultlights import FORM
    foot,h,rw,depth,rows,cols=FORM['Apse']
    mid=foot+h
    arc=asin(rw/(apse.R*sqrt(1.-(mid/apse.H)**2)))
    for j in range(-2,3):
        phi=radians(apse.STEP*j)
        def surface(a,z,b,n):
            s,c=sin(a+phi),cos(a+phi)
            r=apse.R*sqrt(1-(z/apse.H)**2)-.008-.013*sin(pi*b)
            if n:return unit((-s,-c,-z/r))
            return r*s,r*c,z+apse.BASE
        def window(t,b,n=False):
            # Continuous returns around the arched head. The offset changes
            # with the local radius, defined from the cut at each latitude.
            r=rw+.303*b
            if t<.25:
                a=-arc-.303*b/5.67
                z=mix(1.096,mid,4*t)
            elif t<=.75:
                angle=(t-.25)*tau
                a=-cos(angle)*(arc+.303*b/5.67)
                z=mid+r*sin(angle)
            else:
                a=arc+.303*b/5.67
                z=mix(mid,1.096,4*t-3)
            return surface(a,z,b,n)
        frieze(p,window,.303,120)
        def sill(t,b,n=False):
            return surface((2*t-1)*arc,mix(foot-.26,foot,b),b,n)
        frieze(p,sill,.26,34,.54)
    p.mesh.flush()

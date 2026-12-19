"""Civic skyline markers and the aqueduct. All units are district metres."""
from math import cos, pi, sin
import numpy as np

from landmark_sites import geography, local
from landmark_shapes import Frame, Piece, bays, frame, levels, roof, span_frame, terrace


def valens():
    # Follow the individually surveyed map turns. Keep the water line
    # continuous, even where the stacked arches are partly buried.
    xy = [local(*q) for q in geography().water_bridge]
    ground = Frame(Piece('Landmark_Valens',df=False))
    crown = 24.66
    for j,(a,b,n) in enumerate(zip(xy,xy[1:],(18,18,18,17,15))):
        f,w = span_frame(ground,a,b)
        z = levels(f,np.linspace(-w/2,w/2,88)[None,:],np.array([[-3.],[0.],[3.]]))
        bottom = float(z.min())-.96
        if j in (1,2,3,4):
            bays(f,w+.21,n,min(bottom,5.98),6.47,11.44,5.68,3.4,'Limestone','OldBrick',6)
            bottom = 11.56
            f.box('PaleBrick',0,0,11.24,w+.23,5.96,.48,c=.82)
        bays(f,w+.23,n,bottom,18.83,crown,5.6,3.26,'Limestone','PaleBrick',7)
        f.box('OldBrick',0,0,crown+.12,w+.21,5.72,.47,c=.81)
        f.box('Limestone',0,0,crown+.58,w+.21,5.64,.91,c=.76)
        roof(f,w+.17,5.77,crown+1.55,.46,'PaleBrick',.08)
    ground.mesh.save()


def constantine():
    # The seven porphyry drums survive. No conjectural statue after 1106.
    f = frame('constantine','Constantine',0,-29.)
    z = levels(f,*np.mgrid[-54.:55.:2.,-54.:55.:2.])
    floor = float(z.max())+.08
    p = f.sub(z=floor)
    p.drum('Rubble',0,0,float(z.min())-floor-.47,51.2,
           floor-float(z.min())+.43,n=64,c=.81)
    p.drum('PaleFlags',0,0,-.18,51.4,.18,n=64,c=.81)
    for r in (14,39):
        p.lathe('RedMarble',0,0,.013,[(0,r+.6),(0,r-.6)],64,.83,caps=False)
    # Two portico arcs leave the Mese approaches open. The cladding,
    # preserved extent and form of the end bays are a visual hypothesis.
    for side in (-1,1):
        for i in range(-11,12):
            g = p.sub(a=i*6.64+90*side).sub(45.79,0,a=90)
            g.box('OldBrick',0,-3.12,.01,5.78,1.,7.45,c=.78)
            g.drum('Limestone',0,2.24,.01,.57,6.87,n=8,top=.48,c=.96)
            g.box('MarbleCut',0,2.24,6.53,1.34,1.41,.66,c=.88)
            g.box('PaleBrick',0,0,7.03,5.75,6.81,.74,c=.89)
            # Wedge-shaped roof bays close against one another on radii.
            for s in (-1,1):
                pts = [(-2.65,0,8.91),(2.65,0,8.91),
                       (2.65-.239*s,3.83*s,7.72),(-2.65+.239*s,3.83*s,7.72)]
                g.face('Tiles',pts if s>0 else pts[::-1],.92-.04*(i%3))
    for k in range(5):
        w = 11.-k*.95
        p.box('PaleFlags',0,0,.35*k,w,w,.36,c=.82+.04*(k%2))
    p.box('MarbleCut',0,0,1.74,5.84,5.84,4.49,c=.94)
    p.slab('MarbleCut',0,0,6.34,6.24,6.24,.53,c=.88)
    p.drum('Porphyry',0,0,6.29,1.98,1.36,top=1.71)
    for j in range(7):
        z = 7.47+j*3.61
        p.drum('Porphyry',0,0,z,1.45,3.62,n=24,c=.89-.035*(j%3))
        p.lathe('Porphyry',0,0,z,[(-.31,1.46),(-.19,1.64),(.1,1.66),(.27,1.46)],24,.98)
    p.lathe('MarbleCut',0,0,32.7,[(0,1.58),(.36,1.82),(2.56,1.92),(3.,2.16)],24,.88)
    p.box('MarbleCut',0,0,35.63,4.24,4.24,.54,c=.91)
    p.mesh.save()


def column(key, name, shaft, radius, stone, plinth, spiral=False):
    """Smaller sites get a distinctive silhouette and a protected square."""
    f = frame(key,name,0,-28)
    p = terrace(f,19 if spiral else 11.2,19 if spiral else 11.2)
    for i in range(3):
        width = radius*(4.31-i*.39)
        p.box('Limestone',0,0,.27*i,width,width,.28,c=.9)
    p.box('MarbleCut',0,0,.8,radius*3.04,radius*3.04,plinth-.82,c=.91)
    p.slab('PaleBrick',0,0,plinth,radius*3.18,radius*3.18,.42,c=.88)
    p.drum(stone,0,0,plinth,radius,shaft,n=16,top=radius*.91,c=.94)
    if spiral:
        # Model the oblique bands of a historiated column without inventing
        # a sequence of triumphal reliefs that has not been reconstructed.
        for i in range(176):
            def helix(k,delta):
                t = k/176
                a = t*pi*22
                r = radius*(1.-.09*t)+.055
                return r*cos(a),r*sin(a),plinth+t*(shaft-.27)+delta
            p.face('PaleBrick',[helix(i,0),helix(i+1,0),helix(i+1,.22),helix(i,.22)],.72)
    z = plinth+shaft
    p.drum('MarbleCut',0,0,z,radius*.93,radius,n=12,top=radius*1.22)
    p.box('Limestone',0,0,z+radius*.97,radius*2.68,radius*2.68,.47,c=.94)
    p.mesh.save()


def civic():
    constantine()
    valens()
    column('goths','Goths',15.,.87,'MarbleCut',2.16)
    column('marcian','Marcian',9.96,.93,'RedMarble',3.28)
    column('arcadius','Arcadius',28.7,2.29,'MarbleCut',8.31,True)
    column('theodosius-column','Taurus',25.4,2.14,'MarbleCut',7.64,True)

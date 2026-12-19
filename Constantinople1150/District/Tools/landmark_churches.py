"""Original distant exteriors. See Docs/Landmarks.md for dates and uncertainty."""
from math import cos, pi, sin, sqrt

from landmark_shapes import aperture, bays, dome, footprint, frame, roof, terrace


def finial(p, z, h=1.22):
    p.drum('Bronze',0,0,z-.07,.114*h,.23*h,n=8)
    p.box('Bronze',0,0,z,.068*h,.085*h,h,c=.94)
    p.box('Bronze',0,0,z+.61*h,.08*h,.62*h,.093*h,c=.94)


def apse(p, r, height, mat='OldBrick'):
    # Half a hexagon on the eastern face. The rear facets enter the nave.
    p.drum(mat,0,0,0,r,height,n=6,a=30,smooth=False,c=.89)
    d = r*sqrt(3)/2
    for a in (-60,0,60):
        face = p.sub(a=a-90).sub(y=d)
        aperture(face,0,height*.38,r*.34,height*.35)
    p.drum('PaleBrick',0,0,height-.38,r+.17,.39,n=6,a=30,smooth=False,c=.95)
    p.drum('Lead',0,0,height,r+.27,r*.45,n=6,a=30,top=.19,smooth=False)


def lantern(p, r, sill, h, lights, rise, mat='OldBrick', ribs=False):
    # Align each edge with a light. Buttresses stand at the vertices.
    p.drum(mat,0,0,sill,r,h,n=lights,smooth=False,a=180/lights,c=.9)
    for j in range(lights):
        f = p.sub(a=360*j/lights-90).sub(y=r*cos(pi/lights))
        aperture(f,0,sill+.27,r*sin(pi/lights),h*.77,trim='PaleBrick' if ribs else None)
        if ribs:
            f.box(mat,r*sin(pi/lights),.074,sill-.37,.41,.43,h*.87,c=.71)
    p.drum('PaleBrick',0,0,sill+h-.23,r+.12,.29,n=lights,a=180/lights,smooth=False)
    return dome(p,r+.29,sill+h,rise,lights,ribs=ribs)


def eirene():
    # Main axis follows the city plan. 57 by 32 m including the narthex
    # and polygonal sanctuary. Leave room for the separate Upper Ward.
    p = frame('eirene','Eirene',2.16,-3.5)
    z = footprint(p.sub(-19,0),79,36)
    assert z.max() < -.25
    p.box('Rubble',-19,0,z.min()-.52,78.8,35.92,-z.min()+.39,c=.82)
    p.slab('PaleFlags',-19,0,0,79,36,.21,c=.83)
    for i in range(7):
        p.box('Limestone',-58.5-i*.45,0,-.38*(i+1)-.12,.53,21,.49,c=.86)
    # A shallow west court with three short roofed walks.
    for sign in (-1,1):
        f = p.sub(-46.8,sign*14.)
        f.box('OldBrick',0,sign*1.68,0,20.5,.74,5.94,c=.9)
        bays(f.sub(y=-sign*1.68),20.4,5,0,3.7,5.95,pillar=.65,depth=.74,hood=None)
        roof(f,20.6,4.37,6.11,1.09)
    f = p.sub(-55.42,0,a=90)
    bays(f,26.2,7,0,3.71,6.,depth=2.91,pillar=.93)
    roof(f,26.64,3.24,6.13,1.24)

    # Recessed aisles behind three raised piers. The windows are placed
    # by bay, independently from the numbered rows of the clerestory.
    p.box('OldBrick',-10.7,0,0,51.42,30.62,12.3,c=.89)
    p.box('RedBrick',-14.2,0,0,45.41,31.87,6.98,c=.81)
    p.slab('Limestone',-14.2,0,7.16,45.65,32.08,.31,c=.94)
    p.slab('PaleBrick',-10.7,0,12.44,51.73,30.93,.29)
    for s in (-1,1):
        for u in (-29.9,-10.8,9.4):
            p.box('OldBrick',u,14.17*s,0,2.19,3.68,15.42,c=.81)
            roof(p.sub(u,14.17*s),2.41,3.74,15.47,.85,'Lead',.13)
        for x,n in ((-20.33,4),(-.48,5)):
            for i in range(n):
                u = x+(i-(n-1)*.5)*3.43
                aperture(p.sub(u,15.94*s,a=90-90*s),0,2.18,1.48,3.47)
            for i in range(n-1 if n==4 else n):
                u = x+(i-(n-2 if n==4 else n-1)*.5)*3.15
                aperture(p.sub(u,15.31*s,a=90-90*s),0,8.07,1.79,3.19)
        roof(p.sub(-11,s*11.64),50.49,7.53,12.48,1.37,'Lead',.17)
    apse(p.sub(13.36,0),7.86,14.04)
    roof(p.sub(11.14,0),7.67,18.29,14.24,2.02,'Lead')
    p.box('OldBrick',-33.68,0,0,6.3,31.9,12.96,c=.86)
    west = p.sub(-36.86,0,a=90)
    for i in range(-2,3):
        aperture(west,i*5.36,.03,2.86,5.78,'Cedar')
        aperture(west,i*5.36,7.64,2.34,3.79)
    roof(p.sub(-33.68,0),6.57,32.21,13,1.46,'Lead')

    # Two transverse vaults. Van Millingen describes five plus three
    # upper lights in the east and four plus two in the western bay.
    for x,a,n in [(-.41,9.46,5),(-20.18,9.2,4)]:
        f = p.sub(x)
        arc = [(a*cos(i*pi/16),14.12+8.1*sin(i*pi/16)) for i in range(17)]
        f.profile('OldBrick',[(-a,10.4),(a,10.4)]+arc,0,25.6,c=.88)
        f.arch('Lead',0,0,14.12,a,26.16,.29,n=16,rise=8.1,c=.93)
        for s in (-1,1):
            facade = f.sub(y=12.8*s,a=90-90*s)
            facade.arch('ArchBrick',0,.081,14.12,a-.63,.33,.55,n=15,rise=7.44)
            for count,z in [(n,14.23),(n-2,17.77)]:
                for i in range(count):
                    aperture(facade,(i-(count-1)*.5)*2.714,z,1.57,2.71)
    # Only the eastern dome has a tall window drum. The western vault
    # sits low and closely married to its supporting masonry.
    west = p.sub(-19.91)
    west.drum('OldBrick',0,0,17.06,9.08,4.52,n=20,c=.85)
    dome(west,9.37,21.53,3.45,20)
    east = p.sub(-.41)
    east.drum('OldBrick',0,0,17.46,9.32,5.34,n=20,c=.83)
    east.drum('Limestone',0,0,22.27,9.49,.43,n=20,c=.86)
    top = lantern(east,8.79,22.62,5.32,20,5.68,ribs=True)
    finial(east,top,1.55)
    p.mesh.save()


def sergios():
    # Octagon within a slightly oblique enclosure, short eastern projection
    # and a folded sixteen-part cap, with lights in alternating panels.
    base = frame('sergios','Sergios',0,-30.5)
    p = terrace(base.sub(-2,0),43,34).sub(2,0)
    case = p.sub(-1,0,a=3)
    case.box('RedBrick',0,0,0,26.8,27.6,11.36,c=.85)
    case.slab('PaleBrick',0,0,6.11,27.1,27.86,.39,c=.9)
    case.box('OldBrick',-15.3,0,0,4.1,27.4,10.51,c=.79)
    roof(case.sub(-15.3,0),4.35,27.88,10.53,1.09,'Lead')
    roof(case,27.05,27.66,11.39,2.76,'Lead')
    for s in (-1,1):
        f = case.sub(0,s*13.8,a=90-90*s)
        for i in range(-3,4):
            aperture(f,i*3.39,6.93,1.48,2.95,trim=None)
            aperture(f,i*3.39,1.2,1.69,3.27,trim=None)
    p.box('OldBrick',12.83,0,0,5.28,12.36,12.1,c=.89)
    apse(p.sub(15.12,0),5.62,11.69)
    p.drum('RedBrick',0,0,11.5,10.25,4.81,n=8,smooth=False,a=22.5)
    p.drum('Limestone',0,0,16.12,10.43,.33,n=8,smooth=False,a=22.5)
    p.drum('OldBrick',0,0,16.44,8.97,3.26,n=16,smooth=False,a=11.25)
    for i in range(8):
        aperture(p.sub(a=45*i).sub(y=8.8),0,16.83,1.38,2.26)
    # Alternate concave and flatter gores.
    def panel(j,k):
        u = j*pi/16
        t = k*pi/12
        r = (9.27-(.49 if j%4==1 else .04))*cos(t)
        return (r*cos(u),r*sin(u),19.57+7.62*sin(t))
    for j in range(32):
        for k in range(6):
            verts = [panel(j,k),panel(j+1,k),panel(j+1,k+1)]
            if k<5:
                verts.append(panel(j,k+1))
            p.face('Lead',verts,.89 if j%4<2 else .96)
    finial(p,27.19)
    p.mesh.save()


def pantokrator():
    # Two unequal cross-in-square churches share an intervening two-bay
    # funerary chapel. A court and projecting portico close the western edge.
    site = frame('pantokrator','Pantokrator',0,-14.5)
    p = terrace(site.sub(-6,0),56,55).sub(6,0)
    for s,scale in ((1,1.),(-1,.83)):
        q = p.sub(0,14.1*s,k=scale)
        q.box('RedLime',-3,0,0,28,18.7,10.2,c=.83)
        q.box('OldBrick',-2,0,0,23.2,8.46,13.09,c=.88)
        q.box('OldBrick',0,0,0,9.32,19.13,13.36,c=.83)
        roof(q.sub(-3),28.3,19,10.21,1.62,'Lead')
        roof(q.sub(-2),23.3,8.68,13.17,2.04,'Lead')
        roof(q,9.44,19.31,13.41,2.26,'Lead')
        for j in (-1,0,1):
            apse(q.sub(10.34,j*6.01),2.25 if j else 4.22,9.63 if j else 12.19)
        top = lantern(q,5.16,13.95,4.52,12,4.37,mat='RedBrick')
        finial(q,top)
        wall = q.sub(-17,0,a=90)
        for j in (-1,0,1):
            aperture(wall,j*4.51,.05,2.64,4.7,'Cedar')
            aperture(wall,j*4.51,5.64,2.17,3.5,trim=None)
        if s>0:
            dome(q.sub(-12),3.3,11.71,2.9,10)
    p.box('PaleBrick',-2,0,0,20,13,11.6,c=.8)
    for x in (-6,3):
        lantern(p.sub(x),4.1,11.53,3.62,10,3.41)
    apse(p.sub(8,0),3.29,10.34)
    bays(p.sub(-25,0,a=90),43.7,9,0,4.33,6.74,pillar=.73,mat='RedMarble',hood=None)
    roof(p.sub(-25,0),3.65,44.37,6.88,1.12)
    p.mesh.save()


def apostles():
    # The building was lost. Restrict this hypothesis to a five-domed cross
    # and an atrium, without copying the exterior of a surviving church.
    p = terrace(frame('apostles','Apostles',0,-10.5).sub(-10,0),121,90).sub(10,0)
    for angle in (0,90):
        f = p.sub(a=angle)
        f.box('PaleBrick',0,0,0,76,24,16.8,c=.86)
        f.box('OldBrick',0,0,0,68,15.63,21.74,c=.9)
        roof(f,76.1,24.31,16.89,3.17,'Lead')
        roof(f,68.51,16.12,21.86,2.52,'Lead')
        for side in (-1,1):
            for sign in (-1,1):
                g = f.sub(side*25,sign*12,a=90-90*sign)
                for i in range(-2,3):
                    aperture(g,i*4.58,9.26,2.08,5.12,trim=None)
    for j in range(4):
        f = p.sub(a=90*j).sub(24.71)
        f.drum('PaleBrick',0,0,19.1,9.6,4.96,n=12,smooth=False)
        dome(f,9.94,23.97,7.1,16)
    p.drum('PaleBrick',0,0,20.46,11.6,3.81,n=16)
    top = lantern(p,11.22,24.17,5.28,16,8.4)
    finial(p,top,1.71)
    apse(p.sub(37,0),7.82,15.42)
    for s in (-1,1):
        f = p.sub(-51.5,s*17.61)
        bays(f,27.1,5,0,4.85,7.44,hood=None)
        roof(f,28,3.12,7.54,1.19)
    p.mesh.save()

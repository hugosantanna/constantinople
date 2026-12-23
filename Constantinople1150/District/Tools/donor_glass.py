"""Local glass and two close colour studies for the southwest vestibule.

The room, Greek letters and offerings use the established project plate.
Only the two openings within the haloes use the larger studies. Both plugs
sit on precisely the same plane as the field. There is no decal or new light.
"""
from math import sin, cos, radians

import numpy as np
from shapely.geometry import Polygon


# Top-left pixel coordinates in the original colour plate. Follow the dark
# halo at its outside edge. The neck joins follow the purple collar.
BASE_SIZE = np.array([1536., 1024.])
STUDY_SIZE = np.array([1774., 887.])
STUDY = 'Emperors'
GLASS = 'DonorGlass'
MATERIAL = 'Panel_' + STUDY


def register():
    """Publish a single close-view plate and matching surface properties."""
    from stonework import ART, TEXTURES, finish
    from transfer import inject, writeimage
    from finishes import norm
    import cv2

    source = ART/'Original'/(STUDY + '.png')
    pigment = MATERIAL + '_C'
    inject(pigment, source)
    # Measure joints in the *authored* courses. A second repeating grid
    # across the eyelids and stones of the diadem obscures the drawing.
    tile = cv2.imread(str(source), cv2.IMREAD_COLOR)
    if tile is None or tuple(tile.shape[1::-1]) != tuple(STUDY_SIZE):
        raise ValueError('Check the registration of the portrait study')
    # Tangent space and roughness are shading data. The colour texture
    # above is passed to the engine byte-for-byte.
    tile = cv2.resize(tile, (2048, 1024), interpolation=cv2.INTER_CUBIC)
    b, g, r = cv2.split(tile.astype('f')/255.)
    level = .23*r + .64*g + .13*b
    def soft(a, scale):
        return cv2.GaussianBlur(a, (0,0), scale)
    def sat(a):
        return np.clip(a, 0., 1.)
    gap = cv2.morphologyEx(level, cv2.MORPH_CLOSE,
                           cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    # Keep dark hair and the outlines of noses in the glass. Only narrow,
    # relatively dark seams cut through the bed. Round their raised lips.
    joint = sat((gap - level - .029)/(.122 + .19*gap))
    joint = soft(joint, .52)
    metal = sat((r-1.73*b-.035)*3.1)*sat((g-.286)*3.2)
    grain = np.random.default_rng(11731)
    facets = soft(grain.standard_normal(level.shape, dtype='f'), 2.15)
    ridges = (.39*soft(level, .87) - .53*joint + .41*facets)
    height = soft(ridges, .52)
    rough = .49 + .28*joint - .184*metal + .23*facets
    rough += .019*grain.standard_normal(level.shape, dtype='f')
    # Gold leaf catches light. The pieces of stone and coloured glass
    # forming the cheeks remain mostly diffuse. Mortar stays matte.
    mask = np.dstack((1.-.39*joint,np.clip(rough,.23,.83),
                      (.022+.65*metal)*(1.-joint)))
    # The plain gold bed remains visible with the figurative layer hidden.
    value = .983 - .59*joint + .40*facets
    ground = value[:,:,None]*np.array([248.,190.,77.], dtype='f')
    writeimage(TEXTURES/(GLASS+'_C.png'), ground)
    writeimage(TEXTURES/(GLASS+'_N.png'), norm(height, 1.18))
    writeimage(TEXTURES/(GLASS+'_M.png'), 255.*mask)
    return finish(MATERIAL, [1.,.86,.83], 1., 1., (1.,1.), colorMap=GLASS+'_C',
                  normalMap=GLASS+'_N', armMap=GLASS+'_M', mosaic=pigment)


def rotation(angle):
    a = radians(angle)
    return np.array([[cos(a), sin(a)], [-sin(a), cos(a)]])


def arc(angles, radius=87.9):
    a = np.deg2rad(angles)
    return np.column_stack((np.cos(a), np.sin(a))) * radius


def courses(start, end, collar):
    # Work in one orientation for both shoulders. The two end stones of
    # the red halo are under the dark piping, where the gold field ends.
    # Carry the cut along purple fabric until it meets the other end.
    angles = np.r_[np.linspace(start, 166., 9),
                   np.linspace(169., 395., 69),
                   np.linspace(398., end+360., 11)]
    return np.vstack((arc(angles), np.asarray(collar)[::-1] - [374., 280.]))


def portraits():
    """Pin each face and carry the outer courses down into its own robe."""
    for center, study, turn, radius, cloak, neck in SETTINGS:
        sign = 1. if turn > 0. else -1.
        dst, src = courses(*cloak), courses(*neck)
        # At the two contacts with the mantle, stop on the red outer
        # course. A sliver of gold beyond the red would nick the piping.
        count = len(src) - len(neck[-1])
        ends = np.arange(count)
        s = np.minimum(ends, count - 1 - ends)
        src[:count] *= (1. - .028*np.clip(1. - s/4., 0., 1.)**2)[:, None]
        # An unaltered inner disc includes the entire face. Only adjust
        # registration between the outside of this disc and the garment.
        rays = (dst + src) / 2.
        disc = rays * (62. / np.linalg.norm(rays, axis=1))[:, None]
        points = center + np.vstack((dst, disc, (0., 0.))) * [sign, 1.]
        local = np.vstack((src, disc, (0., 0.))) * [sign, 1.]
        pixels = study + local @ rotation(-turn) * (radius / 86.)
        yield points, pixels


def layout(width, height, top):
    """Measure the cuts in the coordinate system of the lunette."""
    pieces = []
    for points, pixels in portraits():
        xy = (points/BASE_SIZE - [.5,top])*[width,-height]
        area = Polygon(xy[:len(xy)//2])
        if not area.is_valid or not (pixels>0).all() or not (pixels<STUDY_SIZE).all():
            raise ValueError('Invalid donor inlay')
        pieces.append((area, xy, pixels/STUDY_SIZE))
    return pieces


def triangles(length):
    n = length // 2
    i = np.arange(n, dtype='i4')
    j = (i+1) % n
    return np.vstack((np.column_stack((i, j, n+j)),
                      np.column_stack((i, n+j, n+i)),
                      np.column_stack((n+i, n+j, i*0+2*n))))


def lay(frame, depth, pieces):
    """Fill the exact holes once. Keep UV0 and UV1 registered at every join."""
    from tympana import submit, GOLD
    material = register()
    for area, xy, uv in pieces:
        tri = triangles(len(xy))
        def winding(coords):
            p = coords[tri]
            return np.linalg.det(p[:, 1:] - p[:, :1])
        signed = winding(xy)
        assert (signed * signed[0] > 0.).all()
        assert (signed * winding(uv) < 0.).all()
        assert abs(.5*abs(signed.sum())-area.area) < 1.e-9
        x,z = xy.T
        xyz = np.column_stack((x,np.full_like(x,depth),z))
        submit(frame,material,xyz,tri,np.tile(GOLD,(len(x),1)),uv=uv,art=uv)


# Reference marks are in 1536 x 1024 plate units, read from shoulder to
# throat. Each pair registers the purple edge of the large study with its
# counterpart on the original garment. The two cloaks hang differently.
SETTINGS = (
    ((374.,280.), (443.6,423.3), 15.7, 408.0,
     (137.3, 68.2, ((310,343),(316,348),(326,353.5),(337,361),(346,366),
                    (354,368),(364,367),(376,364),(383,361),(385,357),
                    (390,356),(399,358.7))),
     (144.6, 75.8, ((303,335),(311,343),(320,351),(330,361),(339,368),
                    (349,372),(360,370),(368,367),(373,365),(375,361),
                    (380,360),(389,362.7)))),
    ((1152.,280.), (1320.8,425.6), -16.4, 408.3,
     (145., 72.5, ((303,333),(313,341),(324,351),(334,359),(345,366),
                  (355,370),(365,370),(374,365),(380,361),(382,356),
                  (387,356),(395,360))),
     (142.5, 79.5, ((304,337),(313,347),(322,356),(332,364),(342,369),
                   (351,371),(358,372),(364,370),(370,366),(372,361),
                   (377,361),(385,365)))),
)

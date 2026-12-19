"""Mangana grove vegetation, original conjectural art for the gameplay district.

Each mesh starts at grade on its own axis. The more elaborate near view
includes pleated bark, root flares, fork scars and a hand-drawn branch
structure. Sprays, pinnate leaves and ground blades use separate cutouts
painted here. Trunks and their contact radii are independent of foliage.
"""
from math import atan2, cos, dist, hypot, pi, sin, sqrt, tau
from random import Random

import cv2
import numpy as np

from finishes import norm
from mason import Frame, blend, cross, dot, minus, plus, times, unit
from stonework import Piece, TEXTURES, finish, seedfor
from transfer import writeimage

TREES = ('GroveCypressHigh', 'GroveCypressFork', 'GroveCypressLean',
         'GroveOakCrook', 'GroveOakSnag')
UNDERGROWTH = ('GroveBramble', 'GroveFern', 'GroveGrass', 'GroveRush')
RADII = dict(zip(TREES, (.314, .385, .289, .626, .538)))
EXTENTS = {}
FLUTE, BARK, SPRIG, HERB = 'GroveFibre', 'GroveOakBark', 'GroveSpray', 'GroveHerbage'
UP = (0., 0., 1.)


def _noise(rng, x, y, width, height):
    # Periodic even if the ribs bend through a border.
    noise = rng.standard_normal((height, width), dtype='f')
    return cv2.remap(noise, x*width, y*height, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)


def _bark(key, n=1024):
    """Long fibrous furrows or plates broken across the grain by short fissures."""
    oak = key == BARK
    rng = np.random.default_rng(seedfor(key))
    y, x = np.mgrid[:n, :n].astype('f') / n
    broad = _noise(rng, x, y, 6, 4)
    grain = rng.standard_normal(x.shape, dtype='f')
    u = x+.011*broad+.005*_noise(rng, x, y, 13, 8)+.0015*_noise(rng, x, y, 68, 27)
    v = y+.019*_noise(rng, x, y, 8, 4)+.005*_noise(rng, x, y, 42, 13)
    ribs = _noise(rng, u, v, 29 if oak else 37, 7 if oak else 4)
    furrow = np.clip(.245-abs(ribs), 0., 1.)*4.
    plates = _noise(rng, u, v, 9, 26)
    cracks = np.clip(1.-abs(plates)*10., 0., 1.)*np.clip(.7+ribs, 0., 1.)
    fibre = _noise(rng, u, v, 122, 17)
    split = np.clip(.4-abs(fibre), 0., 1.)*1.9
    fine = _noise(rng, u, v, 247, 47)
    flake = _noise(rng, u, v, 81, 48)
    shreds = np.clip(.37-abs(fine), 0., 1.)*np.clip(flake+.84,0.,1.)
    breaks = (1.18 if oak else .28)*cracks+2.24*furrow+.94*split+1.41*shreds
    relief = .47*abs(ribs)+.14*plates+.29*flake+.26*fibre+.25*fine+.21*grain-breaks
    worn = _noise(rng, u, v, 26, 16)+.44*broad+.51*flake+.26*grain
    silver = np.clip(2.8*(worn-1.37), 0., 1.)
    moss = np.clip(-1.35*(worn+1.25), 0., 1.)
    base = np.array([109, 103, 92] if oak else [110, 93, 78], 'f')
    rgb = base+(relief*20.+9.*broad+5.*grain)[..., None]
    rgb += silver[..., None]*[27, 35, 31]+moss[..., None]*[-19, 1, -18]
    ao = .96-.14*breaks+.035*flake
    rough = .83-.06*plates-.073*silver+.05*moss+.035*grain
    return rgb, norm(relief+.29*silver, .78), np.dstack((ao, rough, np.zeros_like(x)))*255.


def _pixel(x, y):
    return round(x), round(y)


def _ink(rgb, shade):
    return tuple(min(254, max(1, round(c * shade))) for c in rgb) + (255,)


def _spray(tile, rng, variant):
    """A 512 px cypress shoot. Branchlets splay from alternate sides of the rachis."""
    lean = (-24, 21, 36, -10)[variant]

    def stem(t):
        return 256+lean*t*t+9*sin(6*t), 511-481*t

    def draw(a, b, c, width):
        cv2.line(tile, _pixel(*a), _pixel(*b), c, width)

    for i in range(36):
        draw(stem(i/36.), stem((i+1)/36.), _ink((117, 93, 71), .66+i*.012), 8-i//6)
    count_stems = (40, 42, 36, 34)[variant]
    for i in range(count_stems):
        t = .014+.967*i/count_stems
        sign = 1 if i % 2 else -1
        root = stem(t)
        span = (.64+.36*sin(t*pi))*(1.-t**2)**.74
        dx = sign*span*rng.uniform(133., 211.)
        dy = -min((1-t)*459., span*rng.uniform(60., 213.))
        bend = rng.uniform(-5., 36.)

        def point(f):
            return root[0]+dx*f, root[1]+dy*f+bend*f*(1.-f)*3.

        tone = ((85, 110, 85), (87, 109, 81), (76, 103, 89), (97, 117, 80))[variant]
        light = rng.uniform(.71, 1.08)*(.79+.23*t)
        for j in range(9):
            draw(point(j/9.), point((j+1)/9.), _ink(tone, light*.83), 6-j//3)
        count = int(span*21)+4
        for j in range(count):
            u = .04+.94*j/count
            rootlet = point(u)
            tangent = minus(point(u+.013), rootlet)
            angle = atan2(tangent[1], tangent[0])+(-1)**j*rng.uniform(.36, .92)
            length = (1.24-u**2)*rng.uniform(20., 59.)*span+7.
            rise = length*sin(angle)
            tip = min(499, max(13, rootlet[0]+length*cos(angle))), min(499, max(8, rootlet[1]+rise))
            draw(rootlet, tip, _ink(tone, light), 4)
            for k in range(12):
                side = (-1)**k
                start = blend(rootlet, tip, .073*k)
                a = angle+side*rng.uniform(.21, .68)
                length = rng.uniform(6., 15.)
                end = start[0]+length*cos(a), max(4., start[1]+length*sin(a))
                draw(start, end, _ink(tone, light*rng.uniform(.89, 1.32)), 2 if k%3 else 3)


def _fern(tile, rng):
    """Tapered frond with alternating, serrated pinnae and fine lateral veins."""
    for j in range(24):
        cv2.line(tile, (256, 511-20*j), (256, 491-20*j), _ink((166, 174, 94), .8+.008*j), max(2, 7-j//4))
    for j in range(37):
        t = j/37.
        d = (-1)**j
        y = 445-396*t
        length = (100.+108.*sin(pi*(.11+.89*t)**.67))*(1.-t*t)**.59*rng.uniform(.93, 1.10)
        lift = min(y-7., length*(.19+t*t*.54))
        tint = (.71+.23*t)*rng.uniform(.9, 1.17)
        tone = (100, 140, 82)
        count = int(length/8)+4
        midrib = [_pixel(256+d*length*i/count, y-lift*(i/count)**1.28) for i in range(count+1)]
        for side in (-1, 1):
            edge = []
            for i in range(count):
                x, v = midrib[i]
                k = i/count
                w = side*(.72+.28*sin(pi*k))*(1.-k**3)*rng.uniform(11., 16.)
                edge += [_pixel(x, v+w*.53), _pixel(x+d*9., v+w)]
            boundary = midrib+edge[::-1]
            cv2.fillPoly(tile, [np.array(boundary, 'i')], _ink(tone, tint*(1.+side*.115)))
            for i in range(1, count, 2):
                cv2.line(tile, midrib[i], edge[i*2+1], _ink((153, 171, 91), tint), 1)
        cv2.polylines(tile, [np.array(midrib, 'i')], False, _ink((153, 173, 102), tint), 2)


def _leaf(tile, rng):
    """One tooth-edged bramble leaflet. Three to five meet at a petiole."""
    mask = np.zeros(tile.shape[:2], 'u1')
    for side in (-1, 1):
        edge = []
        for i in range(21):
            for j in (0., .49):
                t = (i+j)/21
                w = (183.+16.*sin(t*tau))*sin(pi*t**.73)**.97
                edge.append(_pixel(256+side*w*(.92 if j==0. else 1.), 490-472*t))
        loop = [(256, 18), (256, 497)]+edge
        cv2.fillPoly(tile, [np.array(loop, 'i')], _ink((90, 122, 74), 1.-.12*side))
        cv2.fillPoly(mask, [np.array(loop, 'i')], 255)
        for i in range(3, 42, 4):
            x, y = edge[i]
            b = 256, min(495, y+round(68*sin(pi*i/44.)+18))
            m = _pixel(.42*x+.58*256, .39*y+.61*b[1]+8)
            cv2.polylines(tile, [np.array([b,m,(x,y)],'i')], False, _ink((128, 150, 86), .97), 3)
            for t in (.4, .66, .78):
                q = _pixel(*blend(m,(x,y), t))
                cv2.line(tile, q, (q[0]+side*23,q[1]+rng.randrange(-7, 17)), _ink((114, 134, 75), .98), 2)
    tile[..., 3] = mask
    cv2.line(tile, (256, 510), (256, 21), _ink((165, 167, 91), 1.), 7)


def _blades(tile, rng, seeded):
    """Overlapping small blades with or without nodding seed heads."""
    for i in range(54 if not seeded else 32):
        u = rng.uniform(-1., 1.)
        h = .965 if i==1 else rng.uniform(.42, .97)
        x = 256+u*135
        lean = u*59.+rng.uniform(-52., 52.)
        top = 512*(1.-h)+ (95. if seeded else 0.)
        # Base and tips can taper independently.
        w = rng.uniform(4., 11.) if seeded else rng.uniform(5., 16.)
        c = rng.choice(((111, 133, 76), (126, 139, 88), (151, 147, 94), (93, 115, 77)))
        tint = rng.uniform(.77, 1.09)
        for j in range(16):
            t = j/16.
            a = _pixel(x+lean*t*t, 512*(1.-t)+top*t)
            end = t+1/16.
            b = _pixel(x+lean*end**2, 512*(1.-end)+top*end)
            cv2.line(tile, a, b, _ink(c, tint*(.66+.39*t)), max(1, round(w*(1.-t**3))))
            cv2.line(tile, a, b, _ink(c, tint*(.8+.46*t)), 2)
        if seeded:
            for j in range(14):
                z = top-5*j
                side = (-1)**j
                a = _pixel(x+lean+side*1.5,z)
                b = _pixel(a[0]+side*rng.uniform(8., 16.), z-rng.uniform(12., 29.))
                cv2.line(tile, a, b, _ink((176, 167, 118), tint), rng.randrange(3, 6))
                cv2.line(tile, a, _pixel(b[0]+side*2, b[1]-6), _ink((203, 186, 139), tint), 1)


def _atlas(key):
    """A gutter and solid colour bleed keep dark borders off distant branches."""
    rng = Random(seedfor(key))
    data = np.zeros((1024, 1024, 4), 'u1')
    for i in range(4):
        tile = np.zeros((512, 512, 4), 'u1')
        if key == SPRIG:
            _spray(tile, rng, i)
        elif i == 0:
            _fern(tile, rng)
        elif i == 1:
            _leaf(tile, rng)
        else:
            _blades(tile, rng, i == 3)
        y, x = i//2*512+8, i%2*512+8
        data[y:y+496, x:x+496] = cv2.resize(tile, (496, 496), interpolation=cv2.INTER_AREA)
    _, labels = cv2.distanceTransformWithLabels((data[..., 3]<247).astype('u1'),
                                                cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    # Nonzero labels point to the nearest solid pixel in scan order.
    rgb = data[..., :3][data[..., 3]>=247][labels-1].astype('f')
    rng = np.random.default_rng(seedfor(key))
    fine = rng.standard_normal((1024,1024), dtype='f')
    soft = cv2.resize(rng.standard_normal((64,64), dtype='f'), (1024,1024), interpolation=cv2.INTER_CUBIC)
    value = 1.+.044*fine+.069*soft
    data[..., :3] = np.clip(rgb*value[..., None], 0., 255.)
    relief = cv2.GaussianBlur(data[..., 3].astype('f')*.003+rgb[...,1]*.012+.07*fine, (3,3), .8)
    return data, norm(relief, 1.95)


def materials():
    for key in (FLUTE, BARK, SPRIG, HERB):
        leaf = key in (SPRIG, HERB)
        images = _atlas(key) if leaf else _bark(key)
        for suffix, image in zip('CNM', images):
            writeimage(TEXTURES/(key+'_'+suffix+'.png'), image)
        extra = dict(both=True, cutout=True, foliage=True, wind=key==HERB) if leaf else dict(armMap=key+'_M')
        finish(key, rough=.81 if leaf else 1., colorMap=key+'_C', normalMap=key+'_N', **extra)


def _radial(angle, reach=1., rise=0.):
    return reach*cos(angle), reach*sin(angle), rise


def _rgba(light, wind=0., tint=(1., 1., 1.)):
    return tuple(min(255, max(0, round(255*light*c))) for c in tint)+(round(wind*255),)


def _curve(path, radii):
    """Round long limbs while preserving each child branch's attachment."""
    points, widths = [path[0]], [radii[0]]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        step = dist(a,b)/3
        start = plus(a,times(unit(minus(b,path[max(0,i-1)])),step))
        end = minus(b,times(unit(minus(path[min(i+2,len(path)-1)],a)),step))
        for t in (1./3.,2./3.):
            u,v,w = blend(a,start,t),blend(start,end,t),blend(end,b,t)
            points.append(blend(blend(u,v,t),blend(v,w,t),t))
            widths.append(radii[i]*(1.-t)+radii[i+1]*t)
        points.append(b)
        widths.append(radii[i+1])
    return points, widths


def _wood(p, key, path, radii, sides, value=1., *, broken=False):
    """Rings follow the bend without twisting UVs. Coarser rings retain a seam."""
    rng = p.rng
    scale = 1.28 if key == BARK else 1.11
    if sides>=9 and len(path)>=4 and path[-1][2]>1.:
        path, radii = _curve(path,radii)
    segments = [unit(minus(b,a)) for a,b in zip(path, path[1:])]
    tangents = [segments[0]]+[unit(plus(a,b)) for a,b in zip(segments,segments[1:])]+[segments[-1]]
    t = tangents[0]
    x = unit(cross(t,(1.,0.,0.) if abs(t[0])<.8 else (0.,1.,0.)))
    offset, a0, b0 = (rng.random()*tau for _ in range(3))
    ratio = tau*radii[0]/scale
    turns = max(.028, round(ratio) if ratio>.69 else ratio)
    x0 = rng.random()
    v = rng.random()
    ring = []
    tex, color = [], []
    for k, (point, radius, t) in enumerate(zip(path, radii, tangents)):
        if k:
            v -= dist(point,path[k-1])/scale
        x = unit(minus(x,times(t,dot(x,t))))
        y = cross(t,x)
        ring.append([])
        for j in range(sides):
            angle = tau*j/sides+offset
            r = radius*(1.+.055*sin(3*angle+a0-1.2*v)+.042*sin(5*angle+2.3*v+b0)
                        +.062*sin(9*angle+b0+4*v) if sides>=12 else 1.+.029*cos(3*angle+v))
            a = plus(point,plus(times(x,cos(angle)*r),times(y,sin(angle)*r)))
            if broken and k==len(path)-1:
                a = plus(a,times(t,rng.uniform(-.22,.44)*r))
            ring[k].append(a)
        tex += [(x0+turns*j/sides,v) for j in range(sides+1)]
        c = value*min(1., .47+.48*point[2])
        # Wetter, olive-tinted flares where the bark meets the soil.
        if sides>=10:
            for j in range(sides+1):
                age = max(0.,min(1.,1.05-.72*point[2]+.22*sin(j*tau*3./sides+a0+2.*v)))
                color.append(_rgba(c,tint=(1.-.39*age,1.-.09*age,1.-.42*age)))
        else:
            color += [_rgba(c)]*(sides+1)
    vertices, normals, faces = [], [], []
    for k, row in enumerate(ring):
        for j in range(sides):
            around = minus(row[(j+1)%sides],row[j-1])
            along = minus(ring[min(k+1,len(ring)-1)][j],ring[max(k-1,0)][j])
            normals.append(unit(cross(around,along)))
            vertices.append(row[j])
            if k:
                a = len(vertices)-sides-2
                faces.extend(((a,a+1,a+sides+1),(a+1,a+sides+2,a+sides+1)))
        normals.append(normals[-sides])
        vertices.append(row[0])
    p.mesh.raw(key,vertices,normals,tex,faces,color)
    if radii[-1]>.008 or broken:
        # Old breaks curl at the rim and recede into a dark, weathered heart.
        tip = path[-1]
        if broken:
            col = _rgba(value)
            for size, depth, light in ((.81,.06,.94),(.49,-.24,.35),(.21,-.46,.14)):
                d = plus(tip,times(t,depth*radii[-1]))
                inner = [blend(d,a,size) for a in row]
                shade = _rgba(value*light)
                for j, a in enumerate(row):
                    i = (j+1)%sides
                    p.face(key,[a,row[i],inner[i],inner[j]],c=[col,col,shade,shade])
                row, col = inner, shade
            tip = plus(tip,times(t,-radii[-1]*.39))
        for j, a in enumerate(row):
            b = row[(j+1)%sides]
            p.face(key,[a,b,tip],c=col if broken else _rgba(value*1.08),
                   uv=[(dot(x,s)/scale,dot(y,s)/scale) for s in (a,b,tip)])


def _roots(p, key, radius):
    """Flares and tapering lateral roots, partly buried at their tips."""
    rng = p.rng
    n = 9 if key == BARK else 7
    for i in range(n):
        a = tau*i/n+rng.uniform(-.21, .21)
        length = rng.uniform(2.,3.2)*radius
        broad = radius*rng.uniform(.33,.49)
        s = rng.uniform(-.28,.28)
        tail = rng.uniform(-.24,.24)
        segments = [_radial(a+drift, length*t, z)
                    for drift,t,z in ((-s*.5,.14,radius*rng.uniform(1.21,2.1)),(0.,.33,radius*.37),
                                      (s*.5,.56,.04),(s,.77,.012),(s+tail,1.,-.043),(s+tail,1.19,-.15))]
        _wood(p,key,segments,[broad*k for k in (.38,1.,.61,.33,.13,.05)],10, .91)
        if i%2:
            hand = 1 if s>0. else -1
            root = segments[2]
            fork = [root]+[plus(root,_radial(a+hand*b,t*radius,z)) for b,t,z in
                           ((.58,.44,.012),(.87,.86,-.045),(.65,1.17,-.117))]
            _wood(p,key,fork,[broad*k for k in (.44,.27,.16,.09)],7, .83)


def _chart(p, key, tile, path, lateral, width, value, tilt, wind=0., tint=(1., 1., 1.)):
    """Fold a cutout along its own stem. The root edge stays pinned in wind."""
    vertices, normals, uvs, colors, faces = [], [], [], [], []
    for i, pt in enumerate(path):
        t = i/(len(path)-1)
        tangent = unit(minus(path[min(len(path)-1,i+1)],path[max(0,i-1)]))
        out = unit(cross(lateral,tangent))
        side = unit(cross(tangent,out))
        chord = width*(1.-.34*t*t) if key==HERB and tile==0 else width
        for j in (-1,0,1):
            a = plus(pt,times(side,j*chord*.5))
            if j:
                a = plus(a,times(out,tilt*chord))
            vertices.append(a)
            normals.append(unit(plus(out,times(side,-j*tilt*2))))
            uvs.append(((512*(tile%2)+256.+247.5*j)/1024,
                        (512*(tile//2)+503.5-495*t)/1024))
            colors.append(_rgba(value*(.64+.36*t), (t**1.3)*wind, tint))
        if i:
            a = 3*(i-1)
            faces.extend(((a,a+1,a+3),(a+1,a+4,a+3),(a+1,a+2,a+4),(a+2,a+5,a+4)))
    p.mesh.raw(key,vertices,normals,uvs,faces,colors)


def _cypress(p, i):
    rng = p.rng
    radius = RADII[p.mesh.name]
    _roots(p,FLUTE,radius)
    height = (15.38, 13.07, 10.63)[i]
    skirt = (2.32, 2.03, 2.42)[i]
    def centre(z):
        f = max(z,0.)/height
        return (.063*sin(z*1.52)*min(z,1.)+(.17,-.31,.78)[i]*f**1.18,
                .044*sin(z*1.86)-.12*f+(.09,.21,.12)[i]*sin(5*f)*f,z)

    zs = [-.26,.07,.46,1.08,1.85]+list(np.linspace(2.44,height,17))
    radii = [radius*t for t in (1.39,1.31,1.02,.94,.875)]
    radii += [max(.017,radius*.882*(1.-z/height)**.84) for z in zs[5:]]
    _wood(p,FLUTE,[centre(z) for z in zs],radii,19,.956)
    for j in range((8,7,12)[i]):
        z = rng.uniform(1.05, skirt+2.11)
        a = j*2.408
        start = centre(z)
        tip = plus(start,_radial(a,radius*rng.uniform(1.25,1.77),rng.uniform(.059,.39)))
        mid = blend(start,tip,.743)
        _wood(p,FLUTE,[start,mid,tip],[.126,.071,.036],7,.72,broken=True)

    def sprays(stem, top, low, reach, count):
        for j in range(count):
            t = (j+rng.uniform(.08,.92))/count
            a = j*2.39996 + rng.uniform(-.23,.23)
            z = low+(top-low-.49)*t
            amplitude = (1.-t**2.53)**.83
            # Separate lobes reach into the light around paired leaders.
            amplitude *= .70+.29*min(t*6.,1.)+.091*sin(3*a+t*4)+.09*sin(a+6*t)
            extent = reach*amplitude*rng.uniform(.71,1.03)
            start = stem(z)
            elevation = rng.uniform(.31,.83)
            edge = plus(start,_radial(a,extent,elevation))
            mid = plus(start,_radial(a+rng.uniform(-.28,.28),extent*.65,elevation*.18))
            _wood(p,FLUTE,[start,mid,edge],[.044*(1.-.68*t),.021*(1.-.62*t),.0055],5,.63)
            tint = rng.uniform(.66,1.02)*(.84+.16*t)
            for m in range(15):
                v = (m+rng.uniform(.01,1.))/15.
                root = blend(start,mid,v/.58) if v<.58 else blend(mid,edge,(v-.58)/.42)
                angle = a + (-1)**m*rng.uniform(.16,1.48)
                length = rng.uniform(.62,1.12)*min(1.,.45+(1.-t)*3.91)
                arc = rng.uniform(.11,.46)
                half = plus(root,_radial(angle,length*arc*.73,length*.414))
                tip = plus(root,_radial(angle,length*arc,length*.94))
                normal = _radial(angle+pi*.5,1.,rng.uniform(-.17,.16))
                lateral = unit(plus(times(normal,cos(m*1.19)),_radial(angle,sin(m*1.19))))
                var = rng.choices((0,1,2,3),weights=((4,2,3,1),(3,4,1,2),(2,3,4,1))[i])[0]
                _chart(p,SPRIG,var,[root,half,tip],lateral,rng.uniform(.46,.83)*length,
                       tint*(.54+.46*v),-.11)
        # Upturned tips carry the tree to its point even from far below.
        for j in range(12):
            a = j*2.39996
            h = top-.55
            tip = plus(stem(h), _radial(a,.22,.54+rng.uniform(0.,.31)))
            _chart(p,SPRIG,j%4,[stem(h),stem(h+.28),tip],_radial(a+pi/2),.316,.977,-.07)

    sprays(centre,height,skirt,(1.19,1.03,1.13)[i],(134,101,86)[i])
    if i==1:
        def second(z):
            s = max(0.,z-2.36)
            main = centre(z)
            return main[0]+1.27*(1.-1./(1.+.69*s)), main[1]-.047*s+.08*sin(s*1.81),z
        zz = np.linspace(2.36,10.13,16)
        _wood(p,FLUTE,[second(z) for z in zz],np.linspace(.197,.015,len(zz)),12,.87)
        sprays(second,10.13,3.02,.78,53)


def _boughs(p, point, direction, length, size, tier, broken):
    """Alternating axils with increasingly short terminal spurs."""
    rng = p.rng
    tangent = unit(direction)
    line = [point]
    aim = tangent
    segments = (3,4,5)[tier]
    for k in range(segments):
        aim = unit(plus(aim,_radial(rng.random()*tau,rng.uniform(.17,.61),
                                  rng.uniform(-.28,.30)+.14*(1.-aim[2]))))
        target = plus(line[-1],times(aim,length/segments))
        if target[2]<2.79:
            aim = unit((aim[0],aim[1],.53))
            target = plus(line[-1],times(aim,length/segments))
        line.append(target)
    taper = .42 if broken else (.17 if tier else .46)
    _wood(p,BARK,line,[size*(1.-(1.-taper)*k/segments) for k in range(segments+1)],
          (4,5,7)[tier],rng.uniform(.68,.89),broken=broken)
    if tier:
        angle = rng.random()*tau
        for j in range(1,segments+1):
            if (broken and j==segments) or rng.random() < (.09 if tier==2 else .24):
                continue
            angle += rng.uniform(1.86,3.89)
            direction = unit(minus(line[j],line[j-1]))
            a = unit(cross(direction,UP if abs(direction[2])<.87 else (1.,0.,0.)))
            b = cross(direction,a)
            side = plus(times(a,cos(angle)),times(b,sin(angle)))
            branch = plus(plus(side,times(direction,rng.uniform(.4,1.64))), (0.,0.,.29))
            _boughs(p,line[j],branch,length*rng.uniform(.35,.74),size*(.563-.25*j/segments),
                     tier-1,rng.random()<.063)


def _oak(p, split):
    rng = p.rng
    r = RADII[p.mesh.name]
    _roots(p,BARK,r)
    foot = [(0.,0.,-.38),(.01,.01,.04),(.04,.05,.53),(.064,-.054,1.03),
            (-.026,-.078,1.68),(-.109,.024,2.24),(-.08,.09,2.91)]
    if not split:
        trunk = foot+[(.28,.19,3.68),(.11,.34,4.47),(-.48,.28,5.26),(-.64,.08,6.13),
                      (-.41,-.31,6.74),(.11,-.56,7.39),(.04,-.87,8.33),(-.19,-.81,8.91)]
        radii = [.93,.88,.646,.576,.538,.551,.577,.49,.393,.289,.242,.188,.142,.094,.042]
        # Elbows and opposing low arms are drawn individually at full scale.
        limbs = [
            (6,.403,[(-.77,-.17,3.18),(-1.47,-.45,3.26),(-2.11,-.56,3.81),
                     (-2.66,-.92,3.87),(-3.22,-.84,4.54),(-3.41,-.98,5.29)]),
            (7,.321,[(.81,.05,4.31),(1.56,-.16,4.57),(2.27,-.39,4.41),
                     (2.84,-.67,4.85),(3.45,-.69,5.13),(3.55,-.57,5.59)]),
            (7,.246,[(.57,.83,4.01),(.83,1.72,3.96),(1.25,2.11,4.35),
                     (1.48,2.81,4.66),(1.36,3.27,5.22)]),
            (8,.236,[(.12,-.50,4.61),(.47,-1.21,5.08),(.29,-1.78,5.49),
                     (.26,-2.47,5.64),(-.14,-2.94,6.39)]),
            (9,.208,[(-.95,.85,5.81),(-1.55,1.44,6.12),(-2.16,1.92,5.95),
                     (-2.64,2.43,6.42),(-2.81,2.45,6.92)]),
            (10,.171,[(-1.21,-.48,6.68),(-1.77,-.65,6.87),(-2.02,-.54,7.62),(-2.21,-.72,8.04)]),
            (10,.162,[(-.16,.41,6.66),(.64,.72,6.92),(1.25,1.13,7.51),(1.37,1.58,8.42)]),
            (12,.109,[(.71,-.78,7.74),(.98,-.64,8.46),(1.58,-.96,8.69),(1.81,-1.27,9.02)]),
            (13,.061,[(.22,-.23,8.78),(.14,.35,9.39),(-.15,.72,9.61)])]
    else:
        trunk = foot+[(-.48,.33,3.74),(-.42,.58,4.61),(-.81,.61,5.14),(-1.17,.55,5.71),
                      (-1.07,.36,6.46)]
        radii = [.76,.70,.59,.501,.447,.437,.426,.383,.328,.276,.191,.16]
        limbs = [
            (6,.284,[(.54,.12,3.43),(1.03,.39,3.81),(1.78,.18,3.82),
                     (2.38,.03,3.45),(2.89,.29,3.88),(3.22,.25,4.32)]),
            (7,.207,[(-.98,-.18,4.12),(-1.61,-.45,4.27),(-2.29,-.44,4.33),
                     (-2.84,-.69,4.87),(-3.13,-.99,5.81)]),
            (8,.195,[(-.05,1.08,4.85),(.42,1.67,5.19),(.37,2.44,5.69),(.67,3.01,6.05)]),
            (9,.133,[(-.67,-.14,5.39),(-.78,-.69,5.52),(-.57,-1.22,5.82),(-.23,-2.19,5.67)]),
            (10,.109,[(-1.68,.94,5.84),(-2.37,1.43,6.04),(-2.92,1.72,6.79)])]
    _wood(p,BARK,trunk,radii,23,.93,broken=True)
    for index,(origin,size,points) in enumerate(limbs):
        path = [trunk[origin], *points]
        stub = split and index in (2,3)
        branch_r = [size*(1.-(.69 if stub else .86)*j/len(points))**1.14 for j in range(len(path))]
        _wood(p,BARK,path,branch_r,12 if size>.2 else 9,.87,broken=stub)
        for j in range(1,len(path)):
            if stub and j in (1,2,len(points)):
                continue
            if j==1 and not index%2:
                continue
            tip = j==len(points)
            reach = rng.uniform(.89,1.56)*(1. if not split else .81)
            travel = unit(minus(path[j],path[j-1]))
            a = atan2(travel[1],travel[0])+(-1)**(index+j)*rng.uniform(.47,1.26)
            goal = travel if tip else _radial(a,.71,rng.uniform(.07,1.14))
            width = min(.117,branch_r[j]*(.91 if tip else .52))
            _boughs(p,path[j],goal,reach,width,2,not tip and rng.random()<.14)

    if not split:
        for j in range(4):
            _boughs(p,trunk[-1-j%2], _radial(j*tau/4,.56,1.), rng.uniform(1.04,1.53),.036,2,False)
    # Snap scars, with a hollow rim and darker heart visible from the lane.
    scars = ((1.34,-.65),(2.03,2.35),(2.51,-2.54)) if split else (
        (1.09,-.89),(1.71,2.02),(2.41,-2.18),(2.12,-1.48))
    for j,(z,a) in enumerate(scars):
        axis = _radial(a,.92,.37)
        center = blend(foot[3],foot[5],(z-1.03)/1.21)
        radius = r*(.24,.29,.35,.19)[j]
        tip = (1.079,1.14,1.25,1.12)[j]
        points = [plus(center,times(axis,r*f)) for f in (.59,.91,1.02,tip)]
        _wood(p,BARK,points,[radius*k for k in (2.,1.21,.88,.77)],14,.71,broken=True)


def _bramble(p):
    rng = p.rng
    for i in range(7):
        a = i*2.413
        reach = rng.uniform(.51,.81)
        h = rng.uniform(.40,.79)
        tip = rng.uniform(.05,.38)
        cane = [_radial(a+.24*sin(i+5*t),reach*t,h*sin(t*pi*.86)+tip*t-.057)
                for t in np.linspace(0.,1.,10)]
        _wood(p,BARK,cane,np.linspace(.016,.0037,len(cane)),5,.77)
        for j,root in enumerate(cane[1:],1):
            side = (-1.)**j
            main = a+side*rng.uniform(.38,1.29)
            point = plus(root,_radial(main,.068,.034))
            p.rod(BARK,root,point,.0038,c=.73,n=4,end=.44)
            # A broad terminal leaflet with two smaller companions.
            for k in (0,1,-1):
                b = main+k*1.016
                size = rng.uniform(.117,.179)*(1.-abs(k)*.33)
                turn = rng.uniform(-.075,.046)
                rib = [plus(point,_radial(b,size*t,sin(pi*t)*size*.226+turn*t))
                       for t in (0.,.25,.5,.75,1.)]
                _chart(p,HERB,1,rib,_radial(b-pi/2,1.,rng.uniform(-.19,.19)),size*.83,
                       rng.uniform(.69,1.),.079,.095)
            if j in (3,6):
                tip = plus(root,_radial(main-pi,.037,.029))
                p.rod(BARK,root,tip,.0063,c=.68,n=4,end=.07)


def _fern_bank(p):
    rng = p.rng
    for j in range(3):
        origin = _radial(j*2.33, .18 if j else 0., -.044)
        for i in range(11):
            angle = i*2.4+rng.uniform(-.12,.12)+j*.57
            spread = rng.uniform(.36,.62)*(1.-.061*i)
            rise = rng.uniform(.31,.46)+i*.029
            sag = rng.uniform(.18,.43)*(1.-i*.065)
            spine = [plus(origin,_radial(angle+.048*sin(t*4), spread*t**1.21, rise*sin(t*1.67)-sag*t*t))
                     for t in np.linspace(0.,1.,7)]
            _chart(p,HERB,0,spine,_radial(angle-pi/2,1.,rng.uniform(-.048,.048)),
                   rng.uniform(.19,.368),rng.uniform(.57,.97),-.051,.22)


def _grass(p, seeded):
    rng = p.rng
    for i in range(15 if seeded else 19):
        angle = i*2.39
        center = _radial(angle,.39*sqrt(rng.random()),-.042)
        for j in range(4):
            a = angle+j*1.26+rng.uniform(-.25,.25)
            h = rng.uniform(.24,.75) if seeded else rng.uniform(.14,.41)
            t = rng.uniform(.13,.47) if seeded else rng.uniform(.26,.81)
            root = plus(center,_radial(a,.036))
            mid = plus(root,_radial(a,h*t*.23,h*.54))
            tip = plus(root,_radial(a,h*t,h*(1.-.54*t)))
            _chart(p,HERB,3 if seeded and j%2 else 2,[root,mid,tip],_radial(a-pi/2),
                   min(.209,h)*rng.uniform(.57,1.14),rng.uniform(.61,1.),-.16,.24 if seeded else .15)


def build():
    """Register nine reusable plants. Placement and collision belong to the site."""
    materials()
    for key in TREES+UNDERGROWTH:
        p = Frame(Piece(key, df=False))
        if key in TREES[:3]:
            _cypress(p,TREES.index(key))
        elif key in TREES[3:]:
            _oak(p,key==TREES[4])
        elif key==UNDERGROWTH[0]:
            _bramble(p)
        elif key==UNDERGROWTH[1]:
            _fern_bank(p)
        else:
            _grass(p,key==UNDERGROWTH[3])
        p.mesh.flush()
        EXTENTS[key] = max(float(np.linalg.norm(v['pos'][:,:2],axis=1).max())
                           for v,f in p.mesh.batches)
        p.mesh.save(False)

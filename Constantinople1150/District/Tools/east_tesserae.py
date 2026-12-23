"""One original 3.2 m square of the palace peristyle's earlier pavement.

A fish-scale marble ground meets curved courses of coloured stone. No
photographs, transfer textures, directional lighting or metal are used.
See Docs/EastTesserae.md for the evidence and the scope of the reconstruction.
"""
from pathlib import Path
import sys

import cv2
import numpy as np

import east_tesserae_cartoon as drawing
import house_craft as craft
import stonework as sw


NAME = 'PalaceTesserae'
SIDE, SIZE = 3.2, 2048
REPEAT = (SIDE, SIDE)
PITCH = .0056        # nominal joint-to-joint distance in metres


def register(world):
    from district_surfaces import material
    deps = sw.digest(b''.join(Path(m.__file__).read_bytes() for m in (drawing, craft)))
    material(sys.modules[__name__], (NAME, deps), NAME, SIZE)
    if tuple(sw.matfactors(NAME)) != REPEAT:
        raise ValueError('Palace pavement pitch changed')
    world['materials'][NAME] = sw.surfaces[NAME]
    return dict(textures=3, materials=[NAME], span=SIDE)


def lay(frame, x=0., y=0., z=.006, bounds=(0., 0., 1., 1.)):
    """One upward-facing surface. Bounds reveal a crop in its original place."""
    u0, v0, u1, v1 = bounds
    if not (0. <= u0 < u1 <= 1. and 0. <= v0 < v1 <= 1.):
        raise ValueError('Place a single portion of the peristyle mosaic')
    uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    pts = [(x+(u-.5)*SIDE, y+(v-.5)*SIDE, z) for u, v in uv]
    frame.face(NAME, pts, uv=uv)


def _stones(path, pitch, phase):
    """Distribute the centres of a course by arc length around a colour band."""
    if len(path) < 5:
        return np.mean(path, axis=0)
    p = cv2.approxPolyDP(path, .56, True)[:, 0, :].astype('f')
    if len(p) == 1:
        return p
    p = np.vstack((p, p[0]))
    distance = np.r_[0., np.hypot(*np.diff(p, axis=0).T).cumsum()]
    count = max(1, round(distance[-1]/pitch))
    steps = (np.arange(count)+phase)*distance[-1]/count
    return np.column_stack([np.interp(steps, distance, v) for v in p.T])


def _courses(paper, pitch):
    """Offset contours follow feathers, fur and leaves. Extend the outlines
    three light rows into the surrounding field before the fan work begins.
    """
    free = np.ones(paper.shape[:2], 'u1')
    for c in np.moveaxis(paper, 2, 0):
        free[1:] &= c[1:] == c[:-1]
        free[:, 1:] &= c[:, 1:] == c[:, :-1]
    depth = cv2.distanceTransform(free, cv2.DIST_L2, 5)
    field = paper[:, :, 0] == drawing.rgb(drawing.FIELD)[0]
    fans = field & (depth >= pitch*2.94)
    depth[fans] = pitch*2.94
    # Exactly one marker at each stone centre. Remove adjacent duplicates
    # where inward courses meet in a narrow feather tip.
    marks = np.zeros(free.shape, 'u2')
    rng = np.random.default_rng(5718)
    for step in np.arange(pitch*.39, depth.max(), pitch):
        paths, _ = cv2.findContours((depth >= step).view('u1'), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        if not paths:
            continue
        seats = [_stones(path, pitch, phase) for path, phase in zip(paths, rng.random(len(paths)))]
        x, y = np.rint(np.vstack(seats)).astype('i').T
        marks[y, x] = rng.integers(1, 65535, len(x), 'u2')
    del depth, field
    nearby = cv2.dilate(marks, None)
    seats = (marks > 0) & (marks == nearby)
    del marks, nearby
    # Catch slender details too narrow to carry two return rows.
    gap = cv2.distanceTransform((~seats).view('u1'), cv2.DIST_L2, 5)
    peaks = (~fans) & (gap > pitch*.94) & (gap == cv2.dilate(gap, None))
    seats |= peaks
    del gap, peaks
    distance, labels = cv2.distanceTransformWithLabels(
        (~seats).view('u1'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    del distance
    colours = np.empty((int(labels.max())+1, 3), 'u1')
    colours[labels[seats]] = paper[seats]
    colours[0] = (228, 215, 188)
    return labels, colours, fans


def _fans(u, v):
    """Interlock alternate circular arcs. The outer rows take more stones
    than the narrow throat of the fan. Every wedge receives a single key.
    """
    step = 67.8
    radius = step*.635
    rows = step*.368
    # u and v are millimetres. A slight wander prevents ruler-straight beds.
    x = u+.91*np.sin(v*.067)+.8*np.sin(v*.032+u*.044)
    y = v+.94*np.sin(u*.051)+.77*np.cos(v*.024-u*.037)
    j = np.floor((y+radius)/rows)
    def centre(j):
        stagger = .5*(j % 2.)
        i = np.rint(x/step-stagger)
        return i, x-(i+stagger)*step, j*rows-y
    i, dx, dy = centre(j)
    j = j-(dx*dx+dy*dy > radius*radius)
    i, dx, dy = centre(j)
    depth = (radius-np.hypot(dx, dy))/5.77
    ring = np.floor(depth)
    wedges = radius/5.77-ring-.5
    index = np.floor(np.arctan2(dx, dy)*wedges+.5*(ring % 2.))
    # Fans have negative IDs so the two styles of setting cannot alias.
    return -(((j.astype('i')*64+i.astype('i')+1)*12+ring.astype('i'))*32+index.astype('i')+16)


def _arrange(paper):
    size = len(paper)
    ids, palette, fans = _courses(paper, size*PITCH/SIDE)
    x = (np.arange(size, dtype='f')+.5)*(1000.*SIDE/size)
    for y in range(0, size, 64):
        block = slice(y, y+64)
        ids[block] = np.where(fans[block], _fans(x[None, :], x[block, None]), ids[block])
    return ids, palette


def _fractures(size):
    # Shrinkage and interrupted edge losses in the older bedding. Cracks
    # stop short of both faces. The later marble belongs to the architecture.
    rng = np.random.default_rng(1984)
    mask = np.zeros((size, size), 'u1')

    def fault(nodes, value):
        p = np.array(nodes, dtype='f')
        for i in range(5):
            mid = .5*(p[1:]+p[:-1])
            mid += rng.normal(0., 4.3*.62**i, mid.shape)
            p = np.vstack((np.stack((p[:-1], mid), axis=1).reshape(-1, 2), p[-1]))
        q = np.rint(p*size*.001).astype('i')
        cv2.polylines(mask, [q], False, value, 1, lineType=cv2.LINE_AA)

    fault([(-2, 359), (58, 347), (71, 310), (123, 284), (176, 238), (183, 201)], 238)
    fault([(71, 310), (97, 330), (119, 326), (162, 346)], 140)
    fault([(839, -3), (819, 35), (822, 47), (773, 103), (780, 154), (751, 190)], 203)
    fault([(822, 47), (854, 118), (873, 117)], 149)
    fault([(1003, 532), (970, 565), (921, 567), (882, 601)], 191)
    fault([(267, 1002), (283, 935), (344, 881), (380, 811), (446, 765),
           (467, 699), (464, 640), (448, 611)], 239)
    fault([(381, 811), (305, 793), (289, 766)], 178)
    return cv2.GaussianBlur(mask, (3, 3), .59)


def _noise(rng, size, step):
    count = round(SIDE/step)
    grid = rng.standard_normal((count, count), dtype='f')
    # Store wide fields compactly while working on the relief strips.
    noise = cv2.resize(grid, (size, size), interpolation=cv2.INTER_CUBIC)
    return np.clip(noise*40., -127., 127.).astype('i1')


def _shade(paper, ids, palette):
    height, width = ids.shape
    noise = np.random.default_rng(532)
    stock = noise.uniform(-1., 1., (65521, 7)).astype('f')
    cloud = _noise(noise, width, .25)
    chalk = _noise(noise, width, .053)
    pores = _noise(noise, width, .009)
    damage = _fractures(width)
    results = [np.empty_like(paper) for _ in 'CNM']
    for y in range(0, height, 48):
        stop = min(y+48, height)
        rows = np.arange(y-1, stop+1) % height
        tile = ids[rows]
        blank = tile < 0
        first, second, age, tilt, slope, wear, speck = np.moveaxis(stock[tile % len(stock)], 2, 0)
        # Per-pixel joint coverage. A mixed pixel carries a partial bevel.
        # Stone size is only 3–4 pixels at full resolution.
        left = (np.roll(tile, 1, 1) != tile).astype('f')
        right = (np.roll(tile, -1, 1) != tile).astype('f')
        up = (ids[(rows-1) % height] != tile).astype('f')
        down = (ids[(rows+1) % height] != tile).astype('f')
        edge = left+right+up+down
        joint = np.minimum(.91, (.17+.044*wear)*edge+.051*(left+right)*(up+down))
        haze, lime, grit = (im[rows].astype('f')*.025 for im in (cloud, chalk, pores))
        crack = damage[rows].astype('f')/209.
        tooth = noise.standard_normal(tile.shape, dtype='f')
        lost = np.clip((age+.28*grit+.18*lime+.11*haze-1.41)*9., 0., 1.)
        bite = np.clip((.59*wear+.5*grit+.21*tooth-.99)*2.1, 0., 1.)
        joint = np.clip(joint+.49*bite+.79*crack+.84*lost, 0., 1.)
        base = palette[np.maximum(0, tile)].astype('f')
        base[base[:, :, 0] == drawing.rgb(drawing.FIELD)[0]] = palette[0]
        # Cream, cool grey and golden chips mingle in the white ground.
        base[:, :, 0] += blank*(9.*second)
        base[:, :, 1] += blank*(3.*second)
        base[:, :, 2] -= blank*(7.*second)
        scale = .951+.074*first+.043*age+.036*haze+.03*lime+.022*grit
        warm = 7.1*second+3.1*tooth-11.*crack
        limewash = np.clip(.065+.065*haze+.048*lime+.039*grit, 0., .27)
        tint = np.array([206., 187., 153.], 'f')
        mortar = np.array([119., 104., 85.], 'f')
        base = craft.shade(base*scale[..., None], warm)
        base = craft.mix(base, tint, limewash)
        bed = craft.shade(mortar, 13.*grit+5.*haze+6.*tooth-39.*crack)
        base = craft.mix(base, bed, joint*.9)
        # Polished marble, rougher terracotta and the uneven bed share one
        # dielectric material. Height is in metres. Derive tangent normals
        # with the project convention on both sides of the strip overlap.
        clay = (base[:, :, 0]-base[:, :, 1] > 37.).astype('f')
        rough = .51+.123*speck+.038*haze+.024*grit+.025*tooth+.07*clay+.37*joint
        relief = (.00026*second+.00018*((right-left)*tilt+(down-up)*slope)
                  +.00016*grit+.00009*lime+.00004*tooth-.00021*edge
                  -.00125*joint-.00083*lost-.00118*crack)
        cavity = 97.*joint+35.*lost+62.*crack
        maps = craft.finish(base, relief, rough, cavity, (SIDE, SIDE*len(rows)/height))
        for out, im in zip(results, maps):
            out[y:stop] = im[1:-1]
    return *results, REPEAT


def make(key=NAME, size=SIZE):
    if isinstance(key, tuple):
        key = key[0]
    if key != NAME:
        raise ValueError('Unknown pavement '+str(key))
    previous = cv2.getNumThreads()
    try:
        cv2.setNumThreads(1)
        paper = drawing.draw(size)
        return _shade(paper, *_arrange(paper))
    finally:
        cv2.setNumThreads(previous)

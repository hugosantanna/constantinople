"""Small, original tileable materials for the Milion. No source images.

Metric wear lives here and in the varying cuts of the architectural mesh.
Colour and tangent normals use the district packing and axis conventions.
"""
from math import tau
import sys

import numpy as np

from finishes import noise, norm
from stonework import seedfor


# name, texture side in pixels, U and V coverage in metres
RECIPES = {
    'MilionMarble': (1024, (2.64, 2.64)),
    'MilionPier': (1024, (2.29, 4.59)),
    'MilionFlutes': (512, (2.58, 3.82)),
    'MilionRoad': (1024, (2.26, 2.26)),
    'MilionBronze': (512, (1.17, 1.17)),
    'MilionCasting': (512, (1.39, 1.39)),
    'MilionGilding': (512, (1.24, 1.24)),
    'MilionRoofLead': (1024, (2.4, 3.0)),
    'MilionRoofGold': (1024, (2.0, 2.4)),
    'MilionGlass': (256, (.647, .647)),
    'MilionAmber': (256, (.647, .647)),
}


def register():
    # The existing recipe cache checks code and all three file digests.
    # World bakes that resume after Forecourt restore these registrations.
    from district_surfaces import material
    for key, (n, _) in RECIPES.items():
        material(sys.modules[__name__], key, key, n)


def pack(a, rough, metal):
    return np.stack((a, rough, metal), axis=2) * 255.


def rgb(a):
    return np.clip(a, 0, 255).astype('u1')


def rolled(n, across, rng, down=None):
    # Cubic filtering needs two wrapped samples at each end. With only
    # one, the extrapolation at the tile boundary leaves a visible line in
    # roughness, especially across long strips of patinated bronze.
    import cv2
    down = down or across
    assert n % across == n % down == 0
    a = rng.standard_normal((down, across), dtype='f')
    w, h = 2*(n // across), 2*(n // down)
    b = cv2.resize(np.pad(a, 2, 'wrap'), (n + 2*w, n + 2*h),
                   interpolation=cv2.INTER_CUBIC)
    return b[h:h+n, w:w+n]


def roof_sheets(n, gilt, rng, u, v, s, f, grit):
    """Hand-worked sheet metal. V falls towards the eaves.

    The mesh supplies the folds, independent sheet offsets and light fall.
    Keep the broad weathering close in value so mineral trails, small dents
    and exposed substrate never read as a repeated emblem across the roof.
    """
    run = .52*rolled(n, 64, rng, 8) + .30*rolled(n, 128, rng, 16) + .23*rolled(n, 256, rng, 32)
    hammer = .46*rolled(n, 64, rng) + .33*f + .21*rolled(n, 256, rng)
    film = .21*u + .18*v + .39*s + .38*run + .38*hammer + .089*grit
    wear = np.clip(.48 + .54*film, 0, 1)
    # Oxidation breaks into fine, interrupted streaks. Only a few small
    # areas of the gilding expose the duller, darker copper below.
    freckle = np.clip(1.58*(film + .14*f + .132*grit - .94), 0, 1)
    pits = np.clip((-grit + .48*f - 2.15)*.89, 0, 1)
    if gilt:
        clean, worn, dark = [215, 164, 85], [183, 137, 72], [120, 83, 53]
        rough = .315 + .158*wear + .085*freckle
        metal = .947 - .096*wear - .29*freckle
    else:
        clean, worn, dark = [114, 119, 120], [139, 140, 134], [89, 93, 91]
        rough = .465 + .183*wear + .075*freckle
        metal = .57 - .365*wear - .087*freckle
    base = np.array(clean, 'f') + wear[..., None]*(np.array(worn, 'f') - np.array(clean, 'f'))
    base += freckle[..., None]*(np.array(dark, 'f') - base)
    base += (3.4*run + 2.3*grit + 3.4*hammer - 16*pits)[..., None]
    # Slight unevenness under specular light. Preserve smooth silhouettes
    # and relatively still highlights on the long approaches from the Mese.
    height = .89*v + .44*s + .198*hammer + .036*grit + .082*run - .069*pits
    normal = norm(height, .64 if gilt else .81)
    orm = pack(.985 - .118*pits - .038*freckle,
               rough + .028*hammer + .024*run + .051*pits, metal - .086*pits)
    return base, normal, orm


def make(name, n):
    rng = np.random.default_rng(seedfor(name))
    lane = np.arange(n, dtype='f') / n
    x, y = lane[None, :], lane[:, None]
    grain = rolled if name in ('MilionRoofGold', 'MilionRoofLead', 'MilionBronze',
                               'MilionCasting', 'MilionGilding') else noise
    u, v = grain(n, 4, rng), grain(n, 8, rng)
    s, f = grain(n, 32, rng), grain(n, 128, rng)
    grit = rng.standard_normal((n, n), dtype='f')

    if name in ('MilionMarble', 'MilionRoad', 'MilionFlutes', 'MilionPier'):
        fluted, pavement = name == 'MilionFlutes', name == 'MilionRoad'
        # Dark hairlines bifurcate inside broader smoke-coloured veins.
        # Warping at successive scales breaks the regular bedding rhythm.
        drift = .077 * u + .046 * v + .014 * s + .004 * f
        slope = 2 * x + y if fluted else x - y
        seam = np.abs(np.sin(tau * (slope + drift)))
        thread = np.exp(-seam * 58) * np.clip(.57 + .37 * v, 0, 1)
        ghost = np.exp(-seam * 8.8) * (.48 + .20 * u)
        haze = np.sin(tau * (2 * slope + drift + .21 * u))
        pits = np.clip(-1.76 - grit - .28 * s - .21 * f, 0, 1)
        tint = [204, 176, 133] if fluted else [207, 198, 179]
        tooth = .53 * u + .35 * v + .31 * s + .24 * f
        age = np.clip(.28 * u - .39 * s + .16 * f, 0, 1)
        drip = shear = 0.
        if name == 'MilionPier':
            # The UV origin lies at the impost on every return. Tracks
            # cross block boundaries. The bottom carries splash and salt.
            tangent = x + .002 * v + .00084 * s + .00046 * f
            stream = np.zeros_like(grit)
            for i in range(22):
                dx = abs(tangent - rng.random())
                dx = np.minimum(dx, abs(1 - dx))
                streak = np.exp(-dx / rng.uniform(.002, .024))
                stream += streak * np.exp(-y * rng.uniform(1., 8.))
            drip = np.clip(.69 * stream + np.exp(-y * 29) * (.74 + .118 * v) +
                           np.exp((y - 1) * 14) * (.728 + .154 * s + .112 * f), 0, 1)
            tool = np.sin(tau * (119 * x + 85 * y + .086 * s + .031 * f))
            shear = np.clip(.53 * s + .26 * v, 0, 1) * tool
            age += .51 * drip
            tint = [202, 190, 165]
        if pavement:
            tint = [168, 153, 131]
            # A pitted stone different from the marble. Fine transverse
            # cuts and irregular abraded streaks survive on the traffic lane.
            score = np.sin(tau * (23 * x + y + .061 * s + .13 * v + .002 * grit))
            scars = np.exp(-30 * np.abs(score)) * np.clip(s + .4 * f, 0, 1)
            pits = np.clip(pits * 1.9 + .58 * scars, 0, 1)
            age += np.clip(-.6 * v + .49 * f, 0, 1)
            thread *= .56
        tone = (12 * tooth + 3.9 * haze + 3.9 * grit - 36 * pits - 51 * thread
                - 24 * ghost - 56 * drip + 4 * shear)
        base = np.asarray(tint, 'f') + tone[..., None] - age[..., None] * np.array([9, 14, 18], 'f')
        height = .284 * tooth + .135 * f + .087 * grit - .41 * pits - .17 * thread
        height += .189 * shear - .21 * drip
        rough = (.687 if pavement else .492 if fluted else .572) + .063 * tooth + .17 * pits + .053 * f + .211 * drip
        orm = pack(.977 - .213 * pits - .053 * thread, rough, np.zeros_like(u))
        normal = norm(height, .669 if pavement else .512 if name == 'MilionPier' else .341)
    elif name in ('MilionRoofLead', 'MilionRoofGold'):
        base, normal, orm = roof_sheets(n, name == 'MilionRoofGold', rng, u, v, s, f, grit)
    elif name in ('MilionBronze', 'MilionGilding', 'MilionCasting'):
        gilt, cast = name == 'MilionGilding', name == 'MilionCasting'
        copper = np.array([213, 161, 77] if gilt else [151, 101, 64], 'f')
        oxide = np.array([108, 81, 47] if gilt else [59, 94, 82], 'f')
        if cast:
            copper, oxide = np.array([154, 103, 57], 'f'), np.array([63, 78, 68], 'f')
        crust = .59 * u + .41 * v + .25 * s + .126 * f + .059 * grit
        green = np.clip(1.46 * crust - (.718 if gilt else .283 if cast else .105), 0, 1)
        base = copper + green[..., None] * (oxide - copper)
        base += (9 * s + 7 * f + 4 * grit)[..., None]
        height = .147 * s + .081 * grit + .087 * f + .245 * green
        normal = norm(height, .479 if cast else .345)
        rough = (.393 if gilt else .511 if cast else .46) + .24 * green + .057 * s + .033 * u
        orm = pack(.965 - .115 * green, rough, .942 - .74 * green)
    else:
        assert name in ('MilionGlass', 'MilionAmber')
        # Small, uneven cubes laid in rows. Simulate their changing angle
        # through the normal map so they catch the light as the player moves.
        atlas = rng.standard_normal((32, 32, 3), dtype='f')
        tx, ty = x * 32 + .039 * v, y * 32 + .042 * u
        chip = atlas[np.floor(ty).astype(int) % 32, np.floor(tx).astype(int) % 32]
        fx, fy = tx % 1 - .5, ty % 1 - .5
        joint = np.clip(8.9 * (np.maximum(np.abs(fx), np.abs(fy)) - .371), 0, 1)
        tint = [197, 145, 67] if name == 'MilionAmber' else [44, 66, 81]
        base = np.asarray(tint, 'f') + (16 * chip[..., 0] - 27 * joint + 3.5 * grit)[..., None]
        height = .312 * (fx * chip[..., 1] + fy * chip[..., 2]) - .325 * joint
        normal = norm(height, .901)
        orm = pack(.988 - .17 * joint, .352 + .21 * joint + .038 * s, .44 - .306 * joint)
    return rgb(base), normal, rgb(orm), RECIPES[name][1]

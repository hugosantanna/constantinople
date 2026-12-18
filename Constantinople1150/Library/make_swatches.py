"""Stone library: one swatch per stone generator, for the catalogue page
Docs/stone-library.html.  CPU only.  The generators live in
SouthAisleBay/Source/texlib.py; this script only calls them.

    python make_swatches.py

Each swatch is 768 px square at 3.6 mm per pixel (2.76 m across), the
texel density of the hero wall and floor maps, plus a 384 px crop at
double size to show what a visitor sees from about one metre.
"""
import json
import os
import sys
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'SouthAisleBay', 'Source'))
import texlib as T  # noqa: E402
sys.path.insert(0, HERE)
import stones as S  # noqa: E402

PX = 0.0036
N = 768
OUT = os.path.join(HERE, 'Swatches')
STONES = [
    ('proconnesian', lambda: T.proconnesian((N, N), 2001)),
    ('white_marble', lambda: T.white_marble((N, N), 2002)),
    ('verde_antico', lambda: T.verde_antico((N, N), 2003, clasts=int(9000 * N * N / 2048 ** 2))),
    ('pavonazzetto', lambda: T.pavonazzetto((2048, 2048), 2004)),      # tuned for a full quarry block; cropped below
    ('porphyry', lambda: T.porphyry((N, N), 2005)),
    ('rosso', lambda: T.rosso((N, N), 2006)),
    ('giallo', lambda: T.giallo((2048, 2048), 2007)),
    ('bigio', lambda: T.bigio((N, N), 2008)),
    ('bosporus', lambda: T.bosporus((N, N), 2009)),
    ('brick', lambda: T.brick((N, N), PX, 2010)),
    # second generation (Library/stones.py), not yet used by any asset
    ('giallo_antico_2', lambda: S.giallo_antico((N, N), 2100)),
    ('bosporus_black_2', lambda: S.bosporus_black((N, N), 2100)),
    ('imperial_porphyry_2', lambda: S.imperial_porphyry((N, N), 2100)),
    ('cipollino_verde', lambda: S.cipollino_verde((N, N), 2100)),
    ('iasian_red_2', lambda: S.iasian_red((N, N), 2100)),
    ('onyx_alabaster', lambda: S.onyx_alabaster((N, N), 2100)),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    info = {}
    for name, fn in STONES:
        t = time.time()
        c = np.clip(fn()[0], 0, 1)[:N, :N]
        a = (c * 255 + 0.5).astype(np.uint8)
        Image.fromarray(a).save(os.path.join(OUT, name + '.jpg'), quality=90)
        k = N // 4
        Image.fromarray(a[k:3 * k, k:3 * k]).resize((N, N), Image.LANCZOS).save(os.path.join(OUT, name + '_close.jpg'), quality=90)
        info[name] = dict(mean_srgb=[round(float(v), 3) for v in c.reshape(-1, 3).mean(0)], seconds=round(time.time() - t, 1))
        print(name, info[name], flush=True)
    json.dump(info, open(os.path.join(OUT, 'swatches.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()

"""Vault2: the bay's hero vault map with the ageing eased (18 December 2026,
after the owner found the soot clouds and plaster patches blotchy in game).
Same design, layout and seeds as Vault; broad soot clouds flattened, large
plaster losses reduced to scattered lost tesserae, the repair patch dropped.
Writes Textures/Vault2_*.png and leaves Vault_* untouched.
    python tex_vault2.py"""
import numpy as np
import tex_mosaic as M
from texlib import F, smooth

real = M.set_tesserae


def eased(name, pat, R, Cn, loss, soot, px, seed, repair=None, wrap=False):
    loss = (0.010 + 0.22 * smooth(0.55, 1.0, loss)).astype(F)      # only the cores of the old patches, as thinning
    soot = np.clip(0.20 + 0.30 * (soot - float(soot.mean())), 0.08, 0.40).astype(F)
    return real('Vault2', pat, R, Cn, loss, soot, px, seed, None, wrap)


M.set_tesserae = eased
M.gen_vault()

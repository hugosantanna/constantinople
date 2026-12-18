"""Generate every PBR texture of the nave arcade on the CPU.

Usage (system Python 3 with NumPy, SciPy and Pillow):
    python make_textures.py                 # everything, about nine minutes
    python make_textures.py capital floor   # only the named sets

Sets: shafts capital volute spandrel soffit cornice aisle pier floor small

Each set writes <Name>_BaseColor.png, <Name>_Normal.png (OpenGL) and
<Name>_ORM.png (R occlusion, G roughness, B metallic) into ../Textures;
capital and spandrel also write the height maps the build script reads.
The stone generators are imported from SouthAisleBay/Source/texlib.py and
Library/stones.py (see texenv.py).  All random numbers come from fixed
seeds, so reruns are identical as long as those two libraries are unchanged.
Set NAVE_SCRATCH to a folder to get small check pictures.
"""
import sys
import importlib

SETS = {
    'shafts': ('tex_shafts', 'gen_shafts'),
    'capital': ('tex_capital', 'gen_capital'),
    'volute': ('tex_capital', 'gen_volute'),
    'spandrel': ('tex_spandrel', 'gen_spandrel'),
    'soffit': ('tex_misc', 'gen_soffit'),
    'cornice': ('tex_misc', 'gen_cornice'),
    'aisle': ('tex_misc', 'gen_aisle_face'),
    'pier': ('tex_misc', 'gen_pier'),
    'floor': ('tex_floor', 'gen_floor'),
    'small': ('tex_misc', 'gen_small'),
}

if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in SETS] or list(SETS)
    for n in names:
        mod, fn = SETS[n]
        getattr(importlib.import_module(mod), fn)()

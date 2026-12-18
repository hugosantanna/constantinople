"""Generate every PBR texture of the south aisle bay on the CPU.

Usage (system Python 3 with NumPy, SciPy and Pillow):
    python make_textures.py              # everything
    python make_textures.py floor wall   # only the named sets

Each set writes <Name>_BaseColor.png, <Name>_Normal.png (OpenGL) and
<Name>_ORM.png (R occlusion, G roughness, B metallic) into ../Textures.
All random numbers come from fixed seeds, so reruns are identical.
"""
import sys
import importlib

SETS = {
    'floor': ('tex_floor', 'gen_floor'),
    'wall': ('tex_wall', 'gen_wall'),
    'pier': ('tex_wall', 'gen_pier'),
    'vault': ('tex_mosaic', 'gen_vault'),
    'mosaic': ('tex_mosaic', 'gen_mosaic_tile'),
    'arch': ('tex_mosaic', 'gen_arch'),
    'shafts': ('tex_column', 'gen_shafts'),
    'capital': ('tex_column', 'gen_capital'),
    'small': ('tex_small', 'gen_small'),
    'detail': ('tex_detail', 'gen_detail'),
}

if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in SETS] or list(SETS)
    for n in names:
        mod, fn = SETS[n]
        getattr(importlib.import_module(mod), fn)()

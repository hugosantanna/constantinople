"""Pack the original lighting kit's hand-blown glass finish for Chronicle."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

SOURCE = Path(__file__).resolve().parents[2]/'Furnishings'/'Lighting'/'Source'/'make_textures.py'


def make_glass(directory):
    # The standalone kit changes sys.path and the output root of its shared
    # texlib. Use a temporary copy of the module state, even on a failed bake.
    spec = spec_from_file_location('lighting_kit', SOURCE)
    kit = module_from_spec(spec)
    original_path = sys.path[:]
    prior = sys.modules.pop('texlib', None)
    try:
        spec.loader.exec_module(kit)
        kit.OUT = kit.T.TEX_DIR = str(directory)
        kit.glass()
    finally:
        sys.path[:] = original_path
        sys.modules.pop('texlib', None)
        if prior is not None:
            sys.modules['texlib'] = prior


def bake_coating(output, publish):
    # Use the kit's alpha fallback for the WebGL material. Preserve the
    # original vertical order. Its V axis already runs from rim to base.
    with TemporaryDirectory(dir=output, prefix='lamp-') as tmp:
        make_glass(tmp)
        masks = np.empty((512, 512, 4), dtype='u1')
        with Image.open(Path(tmp)/'Glass_Normal.png') as data:
            masks[:, :, :2] = np.asarray(data)[:, :, :2]
        with Image.open(Path(tmp)/'Glass_ORM.png') as data:
            masks[:, :, 2] = np.asarray(data)[:, :, 1]
        with Image.open(Path(tmp)/'Glass_BaseColorAlpha.png') as data:
            masks[:, :, 3] = np.asarray(data)[:, :, 3]
        block = masks.reshape(256, 2, 256, 2, 4).mean(axis=(1, 3))
        content = np.rint(block).astype('u1').tobytes()
    key = 'materials/lamp-' + sha256(content).hexdigest()[:24] + '.bin'
    publish(key+'.gz', content)
    return {'version': 1, 'path': key}

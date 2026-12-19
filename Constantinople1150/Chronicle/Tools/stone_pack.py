"""Pack the district's original linear wear masks for a single WebGL sampler."""
from hashlib import sha256

import numpy as np
from PIL import Image


def stone_layers(textures, size):
    """Emit grain, marble, deposits and four padded panels of the Mese."""
    def layer(name, shape=None):
        with Image.open(textures / (name + '.png')) as image:
            image = image.convert('RGB')
            shape = shape or (size, size)
            if image.size != shape:
                image = image.resize(shape, Image.Resampling.LANCZOS)
            return np.asarray(image)

    masks = np.full((7, size, size, 4), 255, dtype='u1')
    masks[0, :, :, :2] = layer('Fine_Grain_N')[:, :, :2]
    masks[1, :, :, :2] = layer('Fine_Marble_N')[:, :, :2]
    fine = layer('Fine_Mask')
    masks[:2, :, :, 2] = fine[:, :, 0]
    masks[:2, :, :, 3] = np.rint(fine[:, :, 1] * (fine[:, :, 2] / 255.)).astype('u1')
    masks[2, :, :, :3] = layer('Mottling')

    # One continuous 85.4 by 19.3 metre chart. Outside the inner 15/16 of a
    # panel, sample its neighbour. The mip filter can cross the join safely.
    edge = size // 32
    panel = size - 2 * edge
    street = layer('MeseDrainage03', (4 * panel, panel))
    padded = np.pad(street, ((edge, edge), (edge, edge), (0, 0)), mode='edge')
    for i in range(4):
        masks[3+i, :, :, :3] = padded[:, panel * i:panel * i+size]
    return masks


def bake_stone(textures, publish):
    charts = {'version': 1}
    for key, size in [('high', 512), ('light', 256)]:
        content = stone_layers(textures, size).tobytes()
        path = 'materials/stone-' + sha256(content).hexdigest()[:24] + '.bin'
        publish(path + '.gz', content)
        charts[key] = path
    return charts

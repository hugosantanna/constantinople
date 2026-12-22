"""Read-only: write tables/CropInstances.csv from the plot point objects in the saved master."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *; import bpy
R = []
for k in (1, 2, 3):
    m = bpy.data.objects[f'SCATTER_CROP_Plot{k}'].data
    R += [[f'plot{k}', 'CROP_Leafy_A', *v.co, math.degrees(e.vector[2]), s.value] for v, e, s in zip(m.vertices, m.attributes['euler'].data, m.attributes['size'].data)]
write_csv(ROOT / 'tables/CropInstances.csv', ['plot', 'prototype', 'x_m', 'y_m', 'z_m', 'yaw_deg', 'scale'], R); print('CROPS', len(R))

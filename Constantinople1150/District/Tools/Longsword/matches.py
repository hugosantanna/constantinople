"""Comparison cameras for the five original concept images, in their native framing."""
from math import dist
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import light, place_camera


# Camera fit uses the point, wheel, guard terminals, grip band and silhouettes.
# The images disagree in perspective and wheel diameter. Keep one fixed model.
# Image size, back direction, angle, focus Z, distance, frame span, sensor shifts.
VIEWS = {
    'Front': ((793, 1983), (1., -.01481, -.01608), -90.0054, .417, 14.9633, 1.31050, -.000296, -.000330),
    'Hilt': ((1254, 1254), (1., .40906, .55181), -58.132, -.040, 1.86556, .30736, .09531, -.04381),
    'FromPommel': ((1024, 1536), (1., .38174, -1.83783), 58.7963, .417, 1.35868, .70654, -.13832, -.20343),
    'FromPoint': ((1536, 1024), (1., -.85835, 1.24999), -146.0892, .417, 4.02870, .85366, -.05950, -.02058),
    'Edge': ((1983, 793), (1., 7.05, -1.2831), -.58476, .417, 2.75, 1.32170, -.02790, -.00905)}
# The same 3D point and the centre of the rosette in the drawings, in pixels.
LANDMARKS = {
    'Front': ((397, 1951), (397, 71)), 'Hilt': (None, (245, 91)),
    'FromPommel': ((982, 33), (172, 1340)), 'FromPoint': ((87, 998), (1449, 48)),
    'Edge': ((1945, 388), (102, 338))}


def render(scene, out):
    if scene.name != 'Reference' or not bpy.app.background:
        raise RuntimeError('Use an isolated background process with the reference grip')
    # This is an in-memory copy of the studio. Keep the master and its timeline untouched.
    scene.timeline_markers.clear()
    for name, (dims, back, angle, z, distance, span, sx, sy) in VIEWS.items():
        scene.render.resolution_x, scene.render.resolution_y = dims
        cam = place_camera(None, scene.collection, scene.name, 'Compare ' + name,
                           back, angle, (0, 0, z), distance, span)
        cam.data.shift_x, cam.data.shift_y = sx, sy
        scene.camera = cam
        if name == 'Edge':
            # The grazing angle sees beyond the main window's pool of light.
            light(scene.collection, 'Far stone', (2.65, -3.3, .4), (0, -3.25, .4),
                  490., (4., 5.), (1., .85, .66))
        bpy.context.view_layer.update()
        for xyz, target, tolerance in zip(((0, 0, 1.052), (.01418, 0, -.1875)),
                                           LANDMARKS[name], (5., 22.)):
            if target is None:
                continue
            x, y, depth = world_to_camera_view(scene, cam, Vector(xyz))
            pixels = x * dims[0], (1 - y) * dims[1]
            if depth <= 0 or dist(target, pixels) > tolerance:
                raise ValueError((name, target, pixels))
        dest = out / ('Compare-' + name + '.png')
        scene.render.filepath = str(dest)
        bpy.ops.render.render(write_still=True, scene=scene.name)
        print('SAVED', dest, flush=True)

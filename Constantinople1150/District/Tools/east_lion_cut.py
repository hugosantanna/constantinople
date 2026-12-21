"""Small sculpting tools for the two animals on the western landing.

Blend the large volumes in a local distance field. A surface net puts one
vertex in each cell crossed by the form. Fine, separately chiselled sections
share the marble chart with the whole group. No external geometry is read.
"""
from math import tau

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

import stonework as sw


def unit(v):
    return v/np.maximum(1.e-12, np.linalg.norm(v, axis=-1, keepdims=True))


def basis(direction, side=(0., 1., 0.)):
    x = unit(np.asarray(direction, 'd'))
    if abs(np.dot(x, side)) > .966:
        side = (0., 0., 1.)
    z = unit(np.cross(x, side))
    return np.array([x, np.cross(z, x), z])


def normalise(points, faces):
    a, b, c = (points[row] for row in faces.T)
    flat = np.cross(b-a, c-a)
    normals = np.zeros_like(points)
    for row in faces.T:
        np.add.at(normals, row, flat)
    return unit(normals)


def surface(values):
    """Average edge crossings and connect the four cells around each cut."""
    # A checkerboard of opposite signs on a grid face would produce four
    # quads on the same edge. Resolve it at the sample closest to the skin.
    for _ in range(6):
        change = False
        for k in range(3):
            grid = np.moveaxis(values, k, 0)
            side = grid < 0.
            a, b = side[:, :-1, :-1], side[:, :-1, 1:]
            c, d = side[:, 1:, :-1], side[:, 1:, 1:]
            i, j, l = np.where((a != b) & (a == d) & (b == c))
            if not len(i):
                continue
            change = True
            choices = ((0, 0), (0, 1), (1, 0), (1, 1))
            selected = np.argmin([abs(grid[i, j+x, l+y]) for x, y in choices], axis=0)
            pts = (i, j+selected//2, l+selected%2)
            grid[pts] = np.where(grid[pts] < 0., .001, -.001)
        if not change:
            break
    inside = values < 0.
    if any(np.any(np.take(inside, [0, -1], axis=k)) for k in range(3)):
        raise ValueError('Animal reaches the boundary of the carving block')
    count = np.zeros(values.shape, 'u1')
    cuts = []
    for k in range(3):
        start = np.column_stack(np.where(np.diff(inside, axis=k))).astype('i')
        ea, eb, ec = np.roll(np.eye(3, dtype='i'), k, axis=1)
        lo, hi = values[tuple(start.T)], values[tuple((start+ea).T)]
        fraction = (lo/(lo-hi)).clip(.024, .976)
        xyz = start.astype('f')+fraction[:, None]*ea.astype('f')
        cells = start[:, None, :]+np.array([-eb-ec, -ec, (0, 0, 0), -eb])
        cells = np.ravel_multi_index(tuple(np.moveaxis(cells, 2, 0)), count.shape)
        cells[lo > 0.] = cells[lo > 0., ::-1]
        for row in cells.T:
            count.ravel()[row] += 1
        cuts.append((xyz, cells))
    used = count.ravel() > 0
    index = np.cumsum(used, dtype='i')-1
    points = np.zeros((int(index[-1])+1, 3), 'f')
    quads = []
    for xyz, cells in cuts:
        f = index[cells]
        quads.append(f)
        for row in f.T:
            points[row] += xyz
    points /= count.ravel()[used, None]
    q = np.concatenate(quads)
    a, b, c, d = (points[row] for row in q.T)
    shorter = ((b-d)**2).sum(1) < ((a-c)**2).sum(1)
    q[shorter] = np.roll(q[shorter], 1, axis=1)
    faces = np.vstack((q[:, [0, 1, 2]], q[:, [0, 2, 3]]))
    return points, faces


class Block:
    def __init__(self, low, high, step):
        self.origin = np.array(low, 'f')
        self.step = step
        self.volume = np.full(np.ceil((high-self.origin)/step).astype('i')+1, 5., 'f')

    def region(self, low, high):
        lo = np.maximum(0, np.floor((low-self.origin)/self.step).astype('i'))
        hi = np.ceil((high-self.origin)/self.step).astype('i')+1
        part = self.volume[tuple(slice(a, b) for a, b in zip(lo, hi))]
        return part, np.ogrid[tuple(slice(c, c+self.step*(n-.1), self.step)
                                    for c, n in zip(self.origin+lo*self.step, part.shape))]

    @staticmethod
    def blend(part, distance, radius, cut):
        if cut:
            part *= -1.
        h = np.maximum(radius-np.abs(part-distance), 0.)
        np.minimum(part, distance, out=part)
        part -= h*h*(.25/radius)
        if cut:
            part *= -1.

    def stone(self, centre, radii, radius, frame, cut=False):
        r = np.array(radii)
        extent = np.linalg.norm(frame*r[:, None], axis=0)*(1.+(radius+.06)/r.min())
        part, xyz = self.region(centre-extent, centre+extent)
        delta = [(a-b).astype('f') for a, b in zip(xyz, centre)]
        d = np.zeros(part.shape, 'f')
        for row, length in zip(frame, r):
            u = sum(a*s for a, s in zip(delta, row) if abs(s) > 1.e-8)
            d += (u/length)**2
        self.blend(part, (np.sqrt(d)-1.)*r.min(), radius, cut)

    def link(self, a, b, r, s, radius, cut):
        reach = max(r, s)+radius+.06
        part, xyz = self.region(np.minimum(a,b)-reach, np.maximum(a,b)+reach)
        delta = [(v-x).astype('f') for v, x in zip(xyz, a)]
        vector = b-a
        t = sum(v*k for v, k in zip(delta, vector))/max(1.e-9, np.dot(vector, vector))
        t = np.clip(t, 0., 1.)
        d = sum((v-t*k)**2 for v, k in zip(delta, vector))
        self.blend(part, np.sqrt(d)-r-(s-r)*t, radius, cut)

    def resolve(self, mesh, value):
        v = gaussian_filter(self.volume, .52)
        points, faces = surface(v)
        normals = normalise(points, faces)
        # The narrow contact areas darken where the cutting tool could not
        # polish the marble. Keep the colour independent of the sun angle.
        tint = np.full(len(points), float(value), 'f')
        for width, strength in ((.037, .25), (.098, .26)):
            sample = (points+normals*(width/self.step)).T
            free = map_coordinates(v, sample, order=1, mode='nearest')/width
            tint -= strength*np.clip(.69-free, 0., 1.)
        xyz = self.origin+points*self.step
        mesh.write(xyz, faces, normals, tint)
        self.volume = None


class Tool:
    def __init__(self, block, centre=(0., 0., 0.), direction=(1., 0., 0.)):
        self.block = block
        self.centre = np.asarray(centre, 'd')
        self.axes = basis(direction)

    def xyz(self, pt):
        return np.asarray(pt) @ self.axes+self.centre

    def lump(self, at, size, r=.04, axis=None, cut=False):
        frame = self.axes if axis is None else basis(axis) @ self.axes
        self.block.stone(self.xyz(at), size, r, frame, cut)

    def muscle(self, start, end, width, height, r=.045, overlap=.035):
        a, b = np.array(start), np.array(end)
        self.lump((a+b)*.5, (.5*np.linalg.norm(b-a)+overlap, width, height), r, b-a)

    def join(self, *sections, r=.034, cut=False):
        for a, b in zip(sections, sections[1:]):
            self.block.link(self.xyz(a[:3]), self.xyz(b[:3]), a[3], b[3], r, cut)


class Carving:
    def __init__(self, piece, z, material='PalatineVein', offset=(0., 0.)):
        self.piece, self.z, self.mat = piece, z, material
        self.span = np.asarray(sw.matfactors(material))
        self.first = len(piece.batches)
        self.shift = (*offset, z)

    def write(self, xyz, faces, normals, tint):
        x, y, z = xyz.T
        # A single oblique, metric projection. The stone continues from a
        # brow to an eyelid and from the neck into individual cut locks.
        uv = np.stack((x+.417*y+.109*z, .257*x-.519*y-z), axis=1)
        vein = np.sin(x*7.44+y*.69-z*2.15+.34*np.sin(17.*x-z*11.))
        salt = np.sin(5.3*x-3.7*y+2.76*z+vein)+np.sin(17.*y-11.*x+4.3*z)
        stain = np.clip(.4*salt+.25*np.sin(27.*x+2.*y+7.*z), 0., 1.)
        tone = np.clip(tint+.039*vein+.018*np.sin(31.*x+18.*z)-.117*stain, .058, .97)
        rgb = tone[:, None]*[1., .943, .841]
        rgba = np.column_stack((np.uint8(rgb*255.+.5), np.full(len(xyz), 255, 'u1')))
        self.piece.raw(self.mat, xyz+self.shift, normals, uv/self.span, faces,
                       colors=rgba, detail=uv)

    def recesses(self):
        """Darken the short-range sheltered cuts where salt and dust settle."""
        from embreex.mesh_construction import TriangleMesh
        from embreex.rtcore_scene import EmbreeScene
        parts = self.piece.batches[self.first:]
        vertices, faces = (np.concatenate(c) for c in zip(*parts))
        scene = EmbreeScene()
        keep = TriangleMesh(scene, vertices['pos'].copy(),
                            np.ascontiguousarray(faces[:, :3]-faces[:, :3].min()))
        # A fixed spherical sequence keeps successive bakes identical.
        count = 32
        ring = np.arange(count, dtype='f')+.5
        z = 1.-2.*ring/count
        r = np.sqrt(1.-z*z)
        d = np.stack([r*np.cos(2.39996*ring), r*np.sin(2.39996*ring), z], axis=1)
        for start in range(0, len(vertices), 4096):
            part = vertices[start:start+4096]
            p, n = part['pos'], part['normal']
            rays = unit(n[:, None, :]+d).reshape(-1, 3)
            source = np.repeat(p+.0023*n, count, axis=0)
            hit = scene.run(source, rays, output=True)
            blocked = np.where(hit['geomID'] >= 0,
                               np.exp(-np.minimum(3., np.abs(hit['tfar']))*6.3), 0.)
            shade = 1.-.857*blocked.reshape(-1, count).mean(1)
            part['rgba'][:, :3] = np.uint8(part['rgba'][:, :3]*shade[:, None]+.5)
        self.piece.batches[self.first:] = [(vertices, faces)]

    def lock(self, knots, val=.81, sides=10, steps=3, flat=1., guide=(0., 1., 0.),
             twist=0., grooves=0, tool=None, fit=None):
        """Chisel a tapered lock, horn or eyelid along a cubic centre line."""
        p = np.array(knots, 'd')
        a = np.vstack((p[0], p, p[-1]))
        indices = np.repeat(np.arange(len(p)-1), steps)
        t = np.tile(np.arange(steps)/steps, len(p)-1)[:, None]
        x0, x1, x2, x3 = (a[indices+i] for i in range(4))
        v = x1+.5*t*(x2-x0+t*(2*x0-5*x1+4*x2-x3+t*(-x0+3*x1-3*x2+x3)))
        v = np.vstack((v, p[-1]))
        centre, radius = v[:, :3], np.maximum(.0017, v[:, 3])
        if fit is not None:
            # Fit a carved eyelid or lip a little into its supporting skin.
            # Sample along the outward axis to follow the cheek's curvature.
            direction = unit(np.array(fit, 'd'))
            block = tool.block
            t = np.linspace(-.086, .086, 58)
            strip = centre[:, None, :]+direction*t[:, None]
            surface = (tool.xyz(strip)-block.origin)/block.step
            phi = map_coordinates(block.volume, np.moveaxis(surface, 2, 0), order=1, mode='nearest')
            delta = np.where((phi[:, :-1] <= .0) & (phi[:, 1:] > .0), np.abs(t[:-1]), 1.)
            idx = np.argmin(delta, axis=1)
            valid = delta.min(1) < 1.
            level = t[idx]+.0015-.31*radius
            centre[valid] += direction*level[valid, None]
        axis = unit(np.gradient(centre, axis=0))
        ref = np.asarray(guide)
        if abs(np.dot(ref, axis[0])) > .945:
            ref = basis(axis[0])[1]
        u = np.empty_like(axis)
        for i, tangent in enumerate(axis):
            ref = unit(ref-tangent*np.dot(ref, tangent))
            u[i] = ref
        b = np.cross(axis, u)
        j = np.linspace(0., 1., len(v))[:, None]
        angle = tau*np.arange(sides)[None, :]/sides
        ridges = np.cos(grooves*(angle+j*twist)) if grooves else np.zeros_like(j+angle)
        w = radius[:, None]*(1.+.115*ridges)
        ring = centre[:, None, :]+(w*np.cos(angle))[:, :, None]*u[:, None, :]
        ring += (w*np.sin(angle)*flat)[:, :, None]*b[:, None, :]
        xyz = np.vstack((ring.reshape(-1, 3), centre[0], centre[-1]))
        if tool:
            xyz = tool.xyz(xyz)
            if grooves:
                field = tool.block
                sample = ((xyz-field.origin)/field.step).T
                if map_coordinates(field.volume, sample, order=1, cval=5.).max() < -.006:
                    return   # A lock buried completely inside the neck.
        i = np.arange(sides*(len(v)-1))
        k = i+1-(i % sides == sides-1)*sides
        lo = np.arange(sides)
        hi = lo+(len(v)-1)*sides
        faces = np.vstack((np.stack((i, k, k+sides), axis=1), np.stack((i, k+sides, i+sides), axis=1),
                           np.stack((lo, np.full(sides, len(xyz)-2), np.roll(lo, -1)), axis=1),
                           np.stack((hi, np.roll(hi, -1), np.full(sides, len(xyz)-1)), axis=1)))
        normals = normalise(xyz, faces)
        tone = val*np.r_[(.935+.19*ridges-.127*j).ravel(), .8, .61]
        self.write(xyz, faces, normals, tone)

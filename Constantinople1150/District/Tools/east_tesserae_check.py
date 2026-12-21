"""Check the peristyle recipe, optional baked files, and produce CPU-lit proofs."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

import east_tesserae as tile
import stonework as sw


def placement():
    from mason import Frame
    piece = sw.Piece('TesseraeProof')
    frame = Frame(piece, 11., -13., 1., 43.)
    tile.lay(frame)
    tile.lay(frame, bounds=(.5, .25, .625, .75))
    piece.flush()
    vertices, triangles = piece.batches[0]
    assert vertices.shape == (8,) and triangles.shape == (4, 4)
    assert list(piece.surfaces) == [tile.NAME]
    for v in vertices:
        u, t = v['uv']
        assert np.allclose(v['pos'], frame.pt((u-.5)*tile.SIDE, (t-.5)*tile.SIDE, .006))
        assert np.allclose(v['normal'], (0., 0., 1.)) and (v['rgba'] == 255).all()
    a, b, c = (vertices['pos'][i] for i in triangles[:, :3].T)
    assert (np.cross(b-a, c-a)[:, 2] < 0.).all()


def baked(scene):
    from campaign_mesh import load
    world = json.loads((scene/'world.json').read_bytes())
    finish = world['materials'][tile.NAME]
    assert tuple(finish['metres']) == tile.REPEAT
    for field, suffix in zip(('colorMap', 'normalMap', 'armMap'), 'CNM'):
        assert finish[field] == tile.NAME+'_'+suffix
    placed = {a[0] for a in world['actors']}
    count = 0
    area = 0.
    for name, mesh in world['meshes'].items():
        if tile.NAME not in mesh['materials']:
            continue
        assert name in placed, name
        vertices, faces = load(scene/(name+'.regia'))
        p = vertices[faces[faces[:, 3] == mesh['materials'].index(tile.NAME), :3]]
        assert len(p) and np.all(p['normal'][:, :, 2] > .999)
        assert p['uv'].min() >= 0. and p['uv'].max() <= 1.
        xyz = p['pos'].astype('d')
        uv = p['uv'].astype('d')*tile.SIDE
        def lengths(a):
            return np.linalg.norm(np.roll(a, 1, axis=1)-a, axis=2)
        assert np.allclose(lengths(xyz), lengths(uv), atol=.00015), name
        a, b = uv[:, 1]-uv[:, 0], uv[:, 2]-uv[:, 0]
        signed = a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]
        assert np.all(signed < 0.)
        area += -.5*signed.sum()
        count += len(p)
    assert count >= 2 and 0. < area <= tile.SIDE**2+.0002
    return dict(faces=count, mapped_m2=round(float(area), 3))


def verify(folder=None, scene=None):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    placement()
    paper = tile.drawing.draw(tile.SIZE)
    ids, palette = tile._arrange(paper)
    count = len(np.unique(ids))
    assert 300000 < count < 385000 and .27 < np.mean(ids < 0) < .41
    assert not np.any(ids == 0)
    assert len(palette) > 185000
    del ids, paper, palette
    expected = tile.make()
    assert expected[3] == tile.REPEAT
    signatures = {}
    for suffix, image in zip('CNM', expected):
        assert image.shape == (tile.SIZE, tile.SIZE, 3) and image.dtype == np.uint8
        signatures[suffix] = sw.digest(image.tobytes())
        if folder:
            path = folder/(tile.NAME+'_'+suffix+'.png')
            disk = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
            assert disk is not None and np.array_equal(disk[:, :, ::-1], image), path
            del disk
        if suffix == 'C':
            assert image.std() > 33. and image.min() > 0
            def patch(x, y):
                i, j = int(y*tile.SIZE), int(x*tile.SIZE)
                return image[i-11:i+11, j-11:j+11].mean((0, 1))
            # Dark blue neck, ochre flank and cream ground retain contrast.
            bird, hare, field = patch(.335, .304), patch(.781, .605), patch(.461, .521)
            assert bird[2]-bird[0] > 10. and hare[0]-hare[2] > 26.
            assert field.mean()-bird.mean() > 70.
        if suffix == 'N':
            assert image[:, :, 2].min() >= 127 and image[:, :, 0].std() > 10.
            for row in np.array_split(image, 24):
                unit = row.astype('f')/127.5-1.
                assert np.abs((unit*unit).sum(2)-1.).max() < .017
        if suffix == 'M':
            ao, rough, metal = np.moveaxis(image, 2, 0)
            assert not metal.any() and 40 <= ao.min() < 110 and ao.max() > 230
            assert np.ptp(rough) > 95
    report = dict(pieces=count, mean_pitch_mm=round(1000.*tile.SIDE/np.sqrt(count), 3),
                  hashes=signatures)
    if scene:
        report.update(baked(scene))
    return expected[:3], report


def unit(a):
    return a / np.linalg.norm(a, axis=-1, keepdims=True)


def illuminate(rgb, normal, mask, eye):
    # One oblique sun, cool diffuse illumination and rough dielectric stone.
    sun = unit(np.array([-.56, -.58, .89], 'f'))
    n = unit(normal/127.5-1.)
    def dot(a, b):
        return (a*b).sum(axis=2, keepdims=True).clip(.001, 1.)
    half = unit(eye+sun)
    nl, nv, nh, vh = dot(n, sun), dot(n, eye), dot(n, half), dot(eye, half)
    rough = mask[:, :, 1:2]/255.
    ao = mask[:, :, :1]/255.
    a2 = rough**4
    d = a2/(np.pi*(nh*nh*(a2-1.)+1.)**2)
    k = (rough+1.)**2/8.
    visible = .25/((nv*(1.-k)+k)*(nl*(1.-k)+k))
    fresnel = .04+.96*(1.-vh)**5
    colour = (rgb/255.)**2.2
    sky = np.array([.36, .39, .46], 'f')
    key = np.array([2.86, 2.67, 2.31], 'f')
    linear = (colour*sky+.012)*ao+key*nl*(colour/np.pi+d*visible*fresnel)
    return (linear/(1.+.36*linear)).clip(0., 1.)


def render(textures, size, camera=None, centre=(0., 0.), width=3.2):
    """Sample the C/N/M maps on a plane. With camera, use a 1.65 m eye."""
    w, h = size
    result = np.empty((h, w, 3), 'u1')
    if camera:
        y, z = camera
        elevation = np.arctan2(z, y-centre[1])
        down, look = np.sin(elevation), np.cos(elevation)
    for j in range(0, h, 18):
        bottom = min(h, j+18)
        x = (np.arange(w*2, dtype='f')+.5-w)[None, :]/(w*2)
        t = (np.arange(j*2, bottom*2, dtype='f')+.5-h)[:, None]/(w*2)
        if camera:
            depth = z/(down+t*width*look)
            px = centre[0]+x*width*depth
            py = y-depth*(look-t*width*down)+0.*x
            eye = unit(np.stack((centre[0]-px, y-py, np.full_like(px, z)), axis=2))
        else:
            px, py = np.broadcast_arrays(x*width+centre[0], t*width+centre[1])
            eye = np.array([[[0., 0., 1.]]], 'f')
        u, v = [(p/tile.SIDE+.5)*tile.SIZE-.5 for p in (px, py)]
        maps = [cv2.remap(m, u.astype('f'), v.astype('f'), cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REPLICATE).astype('f') for m in textures]
        light = illuminate(*maps, eye)
        exterior = np.maximum(np.abs(px), np.abs(py)) > tile.SIDE/2
        light[exterior] = (.027, .029, .029)
        small = light.reshape(bottom-j, 2, w, 2, 3).mean((1, 3))
        result[j:bottom] = np.uint8(255.*small**(1./2.2)+.5)
    return result


def proof(folder, textures):
    folder.mkdir(parents=True, exist_ok=True)
    def write(title, im):
        path = folder/(title+'.jpg')
        if not cv2.imwrite(str(path), im[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94]):
            raise IOError(path)
    write('Peristyle', render(textures, (1280, 1280)))
    write('Standing', render(textures, (1536, 780), camera=(2.42, 1.65),
                             centre=(0., .62), width=1.94))
    write('Courses', render(textures, (1140, 760), centre=(.003, -.601), width=1.546))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--textures', type=Path)
    cli.add_argument('--scene', type=Path)
    cli.add_argument('--proof', type=Path)
    args = cli.parse_args()
    cv2.setNumThreads(1)
    cv2.ocl.setUseOpenCL(False)
    images, result = verify(args.textures, args.scene)
    print(json.dumps(result, indent=2))
    if args.proof:
        proof(args.proof, images)

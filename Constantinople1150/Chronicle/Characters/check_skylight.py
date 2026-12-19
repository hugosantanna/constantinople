"""Check sky access on known geometry and all 4-byte light fields in a cast."""
import argparse
import json
from pathlib import Path

from kit import OUTPUT
from check import File, expect
from skylight import directions, frame, sample, rtcore_scene, TriangleMesh
import numpy as np


def test_geometry():
    normals = np.array([[0,0,1], [0,0,-1], [1,0,0], [0,1,0], [.001,0,-.9999995]], dtype='f')
    bases = frame(normals)
    expect(np.allclose(bases @ bases.transpose(0,2,1), np.eye(3), atol=2.e-6), 'Degenerate sample basis')
    rays = directions(64) @ bases
    expect(np.allclose(np.linalg.norm(rays,axis=2), 1., atol=2.e-6), 'Distorted ray lengths')
    expect((rays * normals[:,None]).sum(2).min() > 0, 'A sample is behind the surface')

    scene = rtcore_scene.EmbreeScene()
    plane = np.array([[0,-5,.002],[5,-5,.002],[5,5,.002],[0,5,.002]], dtype='f')
    # A short left-facing edge, a point directly beneath and a clear point.
    mesh = TriangleMesh(scene, plane, np.array([[0,2,1],[0,3,2]], dtype='i'))
    p = np.array([[0,0,0],[1,0,0],[-1,0,0],[1,0,-.3]], dtype='f')
    n = np.tile(np.array([0.,0.,1.], dtype='f'), (len(p),1))
    a = sample(scene,p,n,64,radius=.042,bias=.00047)
    b = sample(scene,p,n,64,radius=.042,bias=.00047)
    expect(mesh is not None and np.array_equal(a,b), 'Lighting is not reproducible')
    expect(.42 < a[0,3] < .64 and a[0,0] < -.3, 'Edge should bend towards the opening')
    expect(a[1,3] < .17, 'Near cover should reduce diffuse light')
    expect(np.allclose(a[2:], [[0,0,1,1],[0,0,1,1]]), 'Open sky or distant cover lost light')


def test_cast(folder):
    items = json.loads((folder/'manifest.json').read_text('utf8'))['assets']
    total = 0
    count = 0
    for key,item in items.items():
        if item['kind'] not in ('actor','view','fitting'):
            continue
        model = File(folder,key,item)
        for node,attributes,_ in model.meshes():
            field = attributes.get('_SKY')
            expect(field is not None, 'Missing sky field on ' + node['name'])
            expect(field.dtype==np.uint8 and field.shape==(len(attributes['POSITION']),4), 'Wrong sky format')
            normals = field[:,:3].astype('f') / 127.5 - 1.
            expect(np.allclose(np.linalg.norm(normals, axis=1),1.,atol=.007), 'Invalid light direction')
            expect((normals*attributes['NORMAL']).sum(1).min() > -.01, 'Light direction points inward')
            count += 1
            total += field.nbytes
    expect(count > 0, 'No skinned surfaces found')
    print(f'OK  Open, half-covered, covered and distant samples. {count} light fields, {total} bytes.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, default=OUTPUT)
    args = parser.parse_args()
    test_geometry()
    test_cast(args.folder)

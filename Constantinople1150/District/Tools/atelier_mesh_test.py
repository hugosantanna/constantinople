"""Check both coordinate frames and every reviewed architectural master.

Run from District with: python -B Tools/atelier_mesh_test.py
"""
from pathlib import Path
import unittest
import numpy as np

from atelier_mesh import Finish, Master, fix_corners, rotation
import stonework as sw

ROOT=Path(__file__).resolve().parents[1]/'Art'/'Shared'/'Stables'
BUILDINGS=[
    ('Imperial','Imperial',535506,140,(18,7,5.8)),
    ('Civilian','Landing',422542,46,(8,4,3.19)),
    ('Civilian','Market',59556,28,(3.2,3.2,2.85)),
]


class Transfer(unittest.TestCase):
    def test_frame(self):
        # In game the local +X wall turns towards +Y at yaw 90.
        np.testing.assert_allclose((1.,0.,0.)@rotation(90.),(0.,1.,0.),atol=1.e-6)

    def test_projection(self):
        p=np.array(((0.,0.,0.),(0.,1.,0.),(1.,0.,0.)),dtype='f')
        f=np.array(((0,1,2),(1,2,2)),dtype='i')
        q,n,uv,_,t,stats=fix_corners(p,np.zeros_like(p),p[:,:2]*0.,np.ones((3,4)),f,False)
        self.assertEqual(stats,dict(folded=1,projected=1,tiny=1))
        np.testing.assert_array_equal(n[t[0],2],np.ones(3))
        np.testing.assert_array_equal(q[t[0],:2],uv[t[0]])

    def test_buildings(self):
        for group,name,count,hulls,extent in BUILDINGS:
            with self.subTest(name=name):
                m=Master(ROOT/group/(name+'.npz'))
                self.assertEqual(sum(r['nf'] for r in m.parts if not r['proxy']),count)
                self.assertEqual(sum(r['proxy'] for r in m.parts),hulls)
                self.assertTrue(all(r['proxy'] or (r['uv'] and r['attribute']=='Albedo') for r in m.parts))
                heights=[m.p[r['v0']:r['v0']+r['nv'],2].max() for r in m.parts if not r['proxy']]
                np.testing.assert_allclose(max(heights),extent[2],atol=.006)
                self.assertLess(m.p[:,2].max()-max(heights),.02)
                for proxy in (True,False):
                    piece=sw.Piece('Test'+name+str(proxy),'Proxy' if proxy else 'Art')
                    pick=lambda r:r['proxy']==proxy
                    ns={v:Finish(v) for v in m.materials.values()}
                    m.add(piece,pick,ns,origin=(extent[0]/2,extent[1]/2,0.))
                    if proxy:
                        self.assertEqual(set(piece.surfaces),{'Collision'})
                    else:
                        self.assertNotIn('(unassigned)',piece.surfaces)
                    self.assertLess(m.reports[piece.name]['tiny'],count*.003)
                    base=0
                    for v,t in piece.batches:
                        ids=t[:,:3]-base
                        self.assertGreaterEqual(ids.min(),0)
                        self.assertLess(ids.max(),len(v))
                        a,b,c=np.moveaxis(v['pos'][ids],1,0)
                        cross=np.cross(b-a,c-a)
                        self.assertTrue((np.einsum('ij,ij->i',cross,v['normal'][ids].sum(axis=1))<0.).all())
                        self.assertTrue(np.isfinite(v['uv']).all())
                        self.assertLess(np.abs(np.linalg.norm(v['normal'][ids],axis=2)-1).max(),.0001)
                        base+=len(v)
                    with self.assertRaisesRegex(ValueError,'repeated part'):
                        m.add(piece,pick,ns)
                m.complete()
                leaf=[r for r in m.parts if 'Door' in r['collections']]
                if name=='Imperial':
                    self.assertEqual(len(leaf),1)
                    np.testing.assert_allclose(leaf[0]['pivot'],(15.317,.425,0.),atol=.001)


if __name__=='__main__':
    unittest.main()

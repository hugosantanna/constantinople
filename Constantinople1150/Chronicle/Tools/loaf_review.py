"""Measure the held loaf and Anna's fingertip contact. Capture the actual scene at six angles."""
import argparse
from base64 import b64decode
import json
from pathlib import Path
import sys
from urllib.parse import urlencode

import numpy as np
from trial_cast import cast_argument, capture_argument, trial_cast
from views import WORK, browser_page

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Characters'))
from check import File, Article, Hands
from loaf import Mesh, elevation, unit


def surface(mesh):
    p, f, uv = mesh.points, mesh.faces, mesh.uv
    u, v, w = uv[f].transpose(1,0,2)
    a, b, c = p[f].transpose(1,0,2)
    ab, ac = b-a, c-a
    area = np.cross(ab,ac)
    normal = unit(area)
    front = (mesh.normals[f]*normal[:,None]).sum(axis=2).min(axis=1)
    # Weld positions for closure. UVs can differ at the underside seam.
    _, ids = np.unique(np.rint(p*1.e6).astype('i'),axis=0,return_inverse=True)
    edges = ids.ravel()[f[:,[[0,1],[1,2],[2,0]]]].reshape(-1,2)
    _, counts = np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    length = np.linalg.norm(ab,axis=1)[:,None]
    first = (v-u)/length
    second = ((w-u)*length-first*(ab*ac).sum(axis=1,keepdims=True))/np.linalg.norm(area,axis=1)[:,None]
    matrix = np.stack([first,second],axis=2)
    sv = np.linalg.svd(matrix,compute_uv=False)
    ratios = sv[:,0]/np.maximum(sv[:,1],1.e-10)
    height = p[f,2].mean(axis=1)
    side = (height>.016)&(height<.082)&(abs(normal[:,2])<.45)
    return dict(backwards=int((front<=0).sum()), openEdges=int((counts!=2).sum()),
                uvFolds=int(((np.linalg.det(matrix)<=0)&(height>.009)).sum()),
                sideStretch=np.percentile(ratios[side],[50,95]).round(4).tolist(),
                crownStretch=np.percentile(ratios[height>.082],[50,95]).round(4).tolist())


def measurements(folder):
    assets = json.loads((folder/'manifest.json').read_text('utf8'))['assets']
    loaf = File(folder,'loaf',assets['loaf'])
    loaf.geometry()
    loaf.prop()
    mapped = loaf.item.get('crustUV') == 1
    if mapped != (loaf.doc['asset']['extras'].get('crustUV') == 1):
        raise ValueError('Loaf and manifest disagree about the UV chart')
    # Undo the glTF axis swap and winding change to check the baked surfaces.
    meshes = {}
    for node, a, indices in loaf.meshes():
        p = a['POSITION'][:,[0,2,1]].astype('f8')
        n = a['NORMAL'][:,[0,2,1]].astype('f8')
        meshes[node['extras']['finish']] = Mesh(p,indices[:,::-1],a['COLOR_0'],a['TEXCOORD_0'],n)
    crust, grains = meshes['HotCrust'], meshes['Wheaten']
    measured = surface(crust)
    count = 10 if mapped else 30
    positions = grains.points.reshape(-1,count,3)
    gap = positions[:,:,2]-elevation(crust)(positions)
    high, low = gap.max(axis=1), gap.min(axis=1)
    measured.update(grains=len(low), floating=int((low>0).sum()), buried=int((high<0).sum()))
    if mapped:
        for key in ['backwards','openEdges','uvFolds','floating','buried']:
            if measured[key]:
                raise ValueError(f'Loaf failed {key} with {measured[key]}')
        if measured['sideStretch'][1] > 1.5 or measured['crownStretch'][1] > 2.2:
            raise ValueError('Check the crust texture around the rim and inside each score')
    anna = File(folder,'anna',assets['anna'])
    rest, _ = anna.transforms()
    xyz, basis = anna.transforms('show_loaf')
    article = Article(loaf)
    if anna.meta['show_loaf']['props'] != ['loaf']:
        raise ValueError('Recheck Anna’s prop list before using this fixture')
    error = Hands(anna,rest).test(xyz,basis,anna.meta['show_loaf'],lambda _: article,full=True)
    return dict(mapped=mapped,frames=len(xyz),maxTipMM=round(float(error)*1000,4),
                sha256=loaf.item['sha256'],anna=anna.item['sha256'],bytes=loaf.item['bytes'],
                triangles=loaf.item['triangles'],vertices=loaf.item['vertices'],**measured)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    cast_argument(p)
    capture_argument(p, WORK/'Chronicle'/'Loaf'/'review')
    p.add_argument('--profile',choices=['light','high','study'],default='high')
    p.add_argument('--hour',choices=['dawn','day','dusk','night'],default='night')
    p.add_argument('--weather',choices=['clear','overcast','rain','downpour','after'],default='rain')
    p.add_argument('--pose',type=float,default=.58,help='Seconds into the presentation')
    p.add_argument('--geometry-only',action='store_true')
    args = p.parse_args()
    if not 0 <= args.pose <= 2.4:
        p.error('Choose a moment between 0 and 2.4 seconds')
    report = measurements(args.library or WORK/'Characters')
    print(report,flush=True)
    out = args.output
    out.mkdir(parents=True,exist_ok=True)
    if not args.geometry_only:
        errors = []
        options = dict(hour=args.hour,weather=args.weather,profile=args.profile,pose=args.pose)
        with trial_cast(args.library), browser_page(1152,648,errors=errors) as page:
            query = urlencode(dict(hour=args.hour,profile=args.profile,weather=args.weather))
            page.goto('/Tools/blocking.html?'+query, wait_until='domcontentloaded')
            page.wait_for_function('window.initial !== undefined')
            frames = page.evaluate("async p => (await import('/Tools/loaf_review.mjs')).review(p)", options)
            for view, data in frames['captures'].items():
                (out/(view+'.png')).write_bytes(b64decode(data.pop('png')))
            report.update(settings=options,frameset=frames,errors=errors)
            if errors or frames['gl']:
                raise RuntimeError(str(errors or frames['gl'])[:1200])
    (out/'report.json').write_text(json.dumps(report,indent=2), encoding='utf8')


if __name__ == '__main__':
    main()

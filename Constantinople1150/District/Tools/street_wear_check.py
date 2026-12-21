"""Offline checks for First Hill's use-based material fields and capture routes.

These checks validate the prepared data, not a successful shader compilation
or an art review. Run after campaign.py and compare the two game routes too.
"""
from collections import Counter
import json
import cv2
import numpy as np
import shapely as shp

from stonework import OUT, TEXTURES
from campaign_mesh import load
from fig_paths import paths
from street_patina import SITES, CHARTS, FLOW, BED
from street_wear_plan import layout
from surface_policy import addressing


def read(path):
    return json.loads(path.read_text('utf8'))


def orchard(world,scene):
    """A path painted on the ground needs complete coverage below it.
    Test the actual triangles and their assigned materials at game scale.
    """
    key='FH_Slopes'
    assert 'GroveCartGrit' not in world['meshes']['FH_FigGarden']['materials']
    actors=[a for a in world['actors'] if a[0]==key]
    assert len(actors)==1 and actors[0][1:8]==[0.,0.,0.,0.,1.,1.,1.]
    idx=world['meshes'][key]['materials'].index('FH_OrchardFloor')
    v,f=load(scene/(key+'.regia'))
    region=paths().buffer(.84)
    x,y,X,Y=region.bounds
    q=v['pos'][f[f[:,3]==idx,:3],:2]
    lo,hi=q.min(axis=1),q.max(axis=1)
    take=(lo[:,0]<X)&(hi[:,0]>x)&(lo[:,1]<Y)&(hi[:,1]>y)
    surface=shp.union_all(shp.polygons(q[take]))
    assert region.difference(surface).area<.0001


def inspect(world,folder):
    def pixels(name,n):
        data=cv2.imread(str(folder/(name+'.png')),cv2.IMREAD_COLOR)
        assert data is not None and data.shape==(n,n,3),name
        return data[:,:,::-1]
    used=set()
    for model,(site,slots) in SITES.items():
        for source in slots.split():
            assert source in world['meshes'][model]['materials']
            target=world['surfaceOverrides'][model][source]
            used.add(target)
            original=world['materials'][source]
            active=world['materials'][target]
            assert all(active[key]==v for key,v in original.items())
            spec=active['laneWear']
            assert spec['chart']==FLOW+site and spec['bed']==BED
            assert tuple(spec['extent'])==CHARTS[site][:3]
    assert used=={k for k,v in world['materials'].items() if 'laneWear' in v}
    assert not any(name.startswith(('Naos_','GreatDome','End_','Bay_','FH_GeorgeFigured'))
                   for name in SITES)
    for m in ('RegiaVia','RegiaSilver','RegiaPaving','Slip'):
        assert m not in world['surfaceOverrides']['Weather_WornWay']
    rgb=pixels(BED+'_C',1024)
    assert rgb.std()>20
    n=pixels(BED+'_N',1024)/127.5-1.
    assert np.abs(np.linalg.norm(n,axis=-1)-1.).max()<.017 and n[:,:,2].min()>.05
    prop=pixels(BED+'_M',1024)
    assert prop[:,:,2].std()>30 and prop[:,:,1].mean()>150
    regions=Counter()
    scores={}
    for chart,(left,bottom,width,size) in CHARTS.items():
        name=FLOW+chart
        assert addressing(name,'Masks')[:3]==('clamp','clamp',False)
        a=pixels(name,size)
        if chart=='East':
            import fig_paths as fig
            for line in [fig.CROSS,fig.UPHILL,fig.EAST,*fig.SPURS]:
                pts=np.vstack([np.linspace(p,q,27) for p,q in zip(line,line[1:])])
                x,y=np.floor((pts-[left,bottom])*(size/width)).astype(int).T
                assert np.min(a[y,x,0])>160,('thin path',line)
        assert not (a[:2].any() or a[-2:].any() or a[:,:2].any() or a[:,-2:].any())
        # A clean area must be representable with zero treatment in all channels.
        assert 0<np.count_nonzero(a[:,:,0])<size*size*.38
        for area,label,finish,span,path in layout():
            if area!=chart:
                continue
            assert span>0
            at=np.vstack([np.linspace(p,q,41) for p,q in zip(path,path[1:])])
            x,y=np.floor((at-[left,bottom])*(size/width)).astype(int).T
            assert x.min()>0 and y.min()>0 and x.max()<size and y.max()<size
            hit=a[y,x].max(axis=0)
            assert hit.max()>23,(label,hit)
            regions[chart]+=1
            scores[label]=hit
        del a
    assert scores['B-C'][2]>160 and scores['L8'][2]>160
    assert scores['P-G'][2]<90 and scores['D-D'][2]<80
    assert scores['D-A'][1]>165 and scores['F-A'][1]>165
    assert 'L16' not in scores and regions['Mese']==13
    return dict(groundModels=len(SITES),materials=len(used),intervals=dict(regions))


if __name__=='__main__':
    scene=OUT/'Campaign'/'Scene'
    district=read(scene/'world.json')
    orchard(district,scene)
    print(json.dumps(inspect(district,TEXTURES),indent=2))

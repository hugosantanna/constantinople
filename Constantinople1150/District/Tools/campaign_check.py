"""Independent ground survey and route checks for First Hill, in level metres."""
import argparse
import json
import math
from pathlib import Path

import cv2 as cv
import numpy as np
from shapely import contains_xy
from shapely.geometry import Point, Polygon
from campaign_area import REGION, AREA, arena
from campaign import DEST, SOURCE
from district_land import ground_z, SEA
from sight import Probe

cv.setNumThreads(2)

def measure(world,step):
    """Estimate unbroken ground from the actual triangle collision export.

    Probe at walking height to avoid roofs. Use the measured original
    pavement heights for the multilevel core. The buried vault is separate.
    """
    x0,y0,x1,y1=REGION.bounds
    w=math.ceil((x1-x0)/step)
    h=math.ceil((y1-y0)/step)
    ray=Probe(False,manifest=world,folder=DEST)
    with np.load(DEST.parents[1]/'MapAll.npz') as old:
        ox,oy,u=[float(old[k])for k in ('x','y','unit')]
        oz,reach=old['z'],old['reach']
    floor=np.zeros((h,w),'f')
    valid=np.zeros((h,w),bool)
    track=Polygon(arena(36.37))
    for j in range(0,h,48):
        iy,ix=np.mgrid[j:min(j+48,h),:w]
        x=x0+ix*step
        y=y0+iy*step
        k=np.rint((x-ox)/u).astype('i').clip(0,oz.shape[1]-1)
        t=np.rint((y-oy)/u).astype('i').clip(0,oz.shape[0]-1)
        covered=reach[t,k] & (abs(ox+k*u-x)<=u) & (abs(oy+t*u-y)<=u)
        base=ground_z(x,y)
        base[contains_xy(track,x,y)]=-.33
        base[covered]=oz[t,k][covered]
        o=np.stack((x,y,base+1.36),axis=-1)
        down,index,norm=ray.cast(o,[0.,0.,-1.],True)
        z=o[:,:,2]-np.minimum(down,8.)
        # Embree sees the engine's clockwise winding.
        ok=contains_xy(REGION,x,y)&(index>=0)&(z>SEA+.11)&(down<2.7)
        ok&=(-norm[:,:,2]>.73*np.linalg.norm(norm,axis=2))
        o[:,:,2]=z+.061
        up,idx,n=ray.cast(o,[0.,0.,1.],True)
        ok&=(up>1.709)&((idx<0)|(n[:,:,2]>=0))
        for dz in (.38,1.16):
            o[:,:,2]=z+dz
            for d in ([1.,0.,0.],[0.,1.,0.]):
                hit,_=ray.cast(o,d)
                ok&=hit>=step
        floor[j:j+len(x)]=z
        valid[j:j+len(x)]=ok
    # Do not connect the two sides of a retaining wall through a grid diagonal.
    for axis in (0,1):
        jump=np.abs(np.diff(floor,axis=axis))>max(.29,step*1.03)
        if axis==0:valid[:-1,:]&=~jump
        else:valid[:,:-1]&=~jump
    clearance=cv.distanceTransform(valid.astype('uint8'),cv.DIST_L2,5)*step
    free=clearance>.31
    def key(x,y):
        return round((x-x0)/step),round((y-y0)/step)
    source=key(-171.,129.)
    connected=free.astype('uint8')
    assert connected[source[::-1]]
    cv.floodFill(connected,None,source,2,flags=4)
    reach=(connected==2)
    total,ids,stats,_=cv.connectedComponentsWithStats(free.astype('uint8'),connectivity=4)
    labels={'market':(-171.,129.),'arch':(-214.,210.),'track':(-209.,242.),
            'return':(-190.,654.),'pier':(460.98,-427.45),'grove':(224.,-146.),
            'orchard':(166.,-223.),'hillside':(143.,-124.),'basin':(205.,-58.),
            'vines':(256.,-53.),'lowRoad':(291.,-133.),
            'church':(0.,0.),'bakery':(-141.62,128.72),'well':(-173.,153.56),
            # CampaignProof approaches the people after map travel.
            'witness approach':(-169.20,151.95),'seller approach':(-138.71,131.24)}
    points={}
    for name,pt in labels.items():
        j,i=key(*pt)[::-1]
        points[name]=dict(xy=pt,connected=bool(reach[j,i]),component=int(ids[j,i]),
                          z=round(float(floor[j,i]),3),clearance=round(float(clearance[j,i]),2))
    sizes=sorted([round(int(s[4])*step**2) for s in stats[1:]],reverse=True)
    result=dict(step=step,area=AREA,reachable=round(reach.sum()*step**2),
                clear=round(free.sum()*step**2),components=sizes[:12],points=points)
    np.savez_compressed(DEST.parent/'Ground.npz',x=x0,y=y0,unit=step,
                        reach=reach,open=free,z=floor,clear=clearance)
    (DEST.parent/'Ground.json').write_text(json.dumps(result,indent=1),'utf8')
    print(json.dumps(result,indent=1))
    missing=[k for k,v in points.items() if not v['connected']]
    if missing:
        raise ValueError(f'Unreachable destinations {missing}')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--step',type=float,default=.24)
    measure(json.loads((DEST/'world.json').read_text('utf8')),parser.parse_args().step)

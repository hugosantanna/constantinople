"""Survey the opposite shore for the Galata background study in city metres.

Run after a full-city bake. The final directory contains only derived tables
and depth studies. The game and the model sources are read only.
"""
import argparse
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import shapely as sh
import stonework as sw
from campaign_mesh import load
from galata_site import SEA,bank,rot
import galata_barrier as barrier


HERE=Path(__file__).resolve().parent
SCENE=sw.ROOT/'Art'/'Scene'
# Yaw and horizontal field of view (degrees), full width, crop aspect.
# A zero aspect requests the narrow skyline strip centred above the horizon.
VIEWS={
    'Across':(51,66,2400,2.5),
    'Dome':(40.65,24,2880,2.5),
    'Hero01':(51,66,4096,0),
    'Headland':(10,51,2304,3),
    'WesternHills':(119,84,3200,3),
    'UpperHorn':(167,55,2360,3)
}


def read(f):
    return json.loads(f.read_text(encoding='utf-8-sig'))


def save(f,data):
    f.write_bytes((json.dumps(data,separators=(',',':'),ensure_ascii=False,
                              allow_nan=False)+'\r\n').encode('utf8'))


def jetty(x,y,z):
    u,v=rot(x,y,28)
    return bank(u-72,v-42,z)


def outline(scene):
    # Intersect the triangle edges with game sea level. The Galata region
    # named Sykai also contains part of the shore across the Horn.
    parts=[]
    for key in ('Sykai','Peninsula','Slopes'):
        v,faces=load(scene/(key+'.regia'))
        pos=v['pos'].astype('f8')
        f=faces[:,:3]
        land=pos[:,2]>SEA
        edge=f[np.ptp(land[f].astype(int),axis=1)>0]
        next_edge=np.roll(edge,1,axis=1)
        split=land[edge]!=land[next_edge]
        p,q=pos[edge[split]],pos[next_edge[split]]
        cut=p+(q-p)*((SEA-p[:,2])/(q[:,2]-p[:,2]))[:,None]
        parts.extend(sh.linestrings(np.round(cut[:,:2].reshape(-1,2,2),5)))
    # Keep the original vertex sequence for repeatable along-shore stations.
    # Orient using the western and southern limits. Do not rely on the order
    # or winding of the lines that GEOS returns.
    rows=list(sh.get_parts(sh.line_merge(sh.union_all(parts))))
    west,=[r for r in rows if r.bounds[0]<-4900 and -1400<r.bounds[1]<-1150]
    south,=[r for r in rows if -4100<r.bounds[0]<-3600 and r.bounds[3]>6200]
    a=list(west.coords)
    b=list(south.coords)
    if a[0][0]>a[-1][0]:a.reverse()
    if b[0][1]>b[-1][1]:b.reverse()
    assert np.linalg.norm(np.subtract(a[-1],b[0]))<.01
    xy=np.asarray(a+b[1:])
    distances=np.linalg.norm(np.diff(xy,axis=0),axis=1)
    return xy[np.r_[True,distances>1.e-4]]


def shore(folder,eye):
    xy=outline(SCENE)
    delta=np.diff(xy,axis=0)
    steps=np.linalg.norm(delta,axis=1)
    station=np.r_[0,np.cumsum(steps)]
    t=delta/steps[:,None]
    t=np.vstack((t[0],t))+np.vstack((t,t[-1]))
    t/=np.linalg.norm(t,axis=1)[:,None]
    normals=np.c_[-t[:,1],t[:,0]]
    yaw=np.degrees(np.arctan2(xy[:,1]-eye[1],xy[:,0]-eye[0]))
    yaw[yaw<-90]+=360
    assert np.isfinite(normals).all() and np.all(np.diff(station)>0)
    with (folder/'Bank.csv').open('w',newline='',encoding='utf-8') as f:
        table=csv.writer(f)
        table.writerow(('station_m','X','Y','inland_normal_x','inland_normal_y','yaw_from_jetty'))
        table.writerows(np.round(np.c_[station,xy,normals,yaw],6))
    print('Bank',len(xy),round(station[-1],3),'m including Marmara coast')


def limits(actor,meshes):
    k,x,y,z,yaw,sx,sy,sz=actor[:8]
    (xl,yl,zl),(xr,yr,zr)=meshes[k]['bbox']
    q=[rot(u*sx,v*sy,yaw) for u,v in [(xl,yl),(xr,yl),(xr,yr),(xl,yr)]]
    return [[round(x+u,6),round(y+v,6)] for u,v in q],round(z+zl*sz,6),round(z+zr*sz,6)


def records(folder,j):
    b=barrier
    safe={'Start':b.across(0,0,0),'Far':b.across(b.DIST,0,0),'Width':b.WIDTH,
          'Length':b.DIST,'Yaw':b.AZ,'Sea':SEA,'Actors':[]}
    other=[]
    seen={}
    for actor in j['actors']:
        k,x,y=actor[:3]
        seen[k,round(x,4),round(y,4)]=actor
        if k.startswith(('Kastellion','Kentenarion')):
            box,z0,z1=limits(actor,j['meshes'])
            safe['Actors'].append(dict(model=k,pose=actor[1:8],envelope=box,z_min=z0,z_max=z1))
        elif re.fullmatch(r'Prospect\d+',k) and not j['meshes'][k]['proxy']:
            box,z0,z1=limits(actor,j['meshes'])
            other.append(dict(model=k,pose=actor[1:8],bbox=box,min_z=z0,max_z=z1,cull=actor[8]))
    save(folder/'Barrier.json',safe)
    save(folder/'Scenery.json',other)
    plots=[]
    land=[]
    for i,lot in enumerate(read(sw.OUT/'Quarters.json')['lots']):
        k=lot['model']
        x,y,z,yaw,sx,sy,sz=lot['pose']
        key=(k,round(x,4),round(y,4))
        if key not in seen:continue
        if 'roof' not in lot:
            land.append(lot)
            continue
        top=z+j['meshes'][k]['bbox'][1][2]*sz
        plots.append(dict(index=i,model=k,pose=lot['pose'],zone=lot['zone'],block=lot['block'],
                          levels=lot['levels'],roof=lot['roof'],footprint=lot['footprint'],
                          eaves=lot['eaves'],ridge=lot['ridge'],bbox_top=round(top,5),cull=seen[key][8]))
    save(folder/'Parcels.json',plots)
    save(folder/'OpenLand.json',land)
    domus=[]
    for a in j['parcels']:
        if a['model'] not in j['meshes']:continue
        row={k:a[k] for k in ('name','model','section','origin','plan','roof','kind','heights','materials','rise','cover')}
        row['wall_top']=round(a['origin'][2]+sum(a['heights']),5)
        domus.append(row)
    save(folder/'Domus.json',domus)
    print('Roof footprints',len(plots),'gardens',len(land),'near houses',len(domus),
          'prospects',len(other),'protected actors',len(safe['Actors']))


def stations(folder):
    eye=jetty(-61.5,13.9,1.32+1.62)
    eyes=dict(Jetty=eye,West=jetty(-68,.5,3.46),East=jetty(-31,1.40,3.46),
              Step=jetty(-61.5,-51.9,5.2+1.62),Saddle=bank(-5,-170,9.3954+2.30))
    # Use the same approach cameras as the drawing check. The survey script
    # writes beside itself, so regenerate the inputs in a private directory.
    with tempfile.TemporaryDirectory(prefix='GalataEyes-') as tmp:
        study=Path(tmp)
        shutil.copyfile(HERE/'grids.py',study/'grids.py')
        shutil.copyfile(HERE/'survey.py',study/'survey.py')
        for name in ['Coppice','RidgeRoad']:
            shutil.copyfile(HERE/(name+'.json'),study/(name+'.json'))
        subprocess.run([sys.executable,'-B','-X','utf8','grids.py'],cwd=study,check=True)
        poses=read(study/'QuarterArt.json')['stops']
    for name,x,y,z,*_ in poses:
        if name in ('Reveal','Ridge','Climb','RideIn','Glimpse','Slope','Village','Grove',
                    'Gate','Fields','Fort','Inland','Town'):
            eyes['Survey'+name]=(x,y,z+1.699)
    save(folder/'Eyes.json',eyes)
    save(folder/'Hero.json',dict(eye=eye,sea=SEA,hfov=66.,yaw=51.,pitch=0.,aspect='16:9'))
    return eye


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--library',type=Path,help='Build of Profile.cpp for the optional perspective trace')
    args=parser.parse_args()
    folder=args.output.resolve()
    folder.mkdir(exist_ok=True,parents=True)
    eye=stations(folder)
    shore(folder,eye)
    records(folder,read(SCENE/'world.json'))
    if args.library:
        # These camera decimals reproduce the depth studies given to the artist.
        camera=[f'{eye[0]:.7f}',f'{eye[1]:.5f}',f'{eye[2]:.5f}']
        assert np.allclose(np.array(camera,float),eye,atol=5.e-6,rtol=0)
        for name,(yaw,hfov,width,crop) in VIEWS.items():
            subprocess.run([sys.executable,'-B','-X','utf8',str(HERE/'measure.py'),str(SCENE),
                            str(folder/name),*camera,str(yaw),str(hfov),str(width),'1',
                            str(crop),str(args.library.resolve(strict=True))],check=True)


if __name__=='__main__':
    main()

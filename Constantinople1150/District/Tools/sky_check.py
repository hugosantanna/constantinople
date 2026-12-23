"""Validate the sky masks, camera schedule and optional live SkyCycle capture.

Use --capture with the folder containing result.txt and sky.csv. Add
--images for a first-pass scan. A human should still compare the frames.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image
from lunar_surface import landscape
from sky_1150 import stars,direction
from sky_atlas import SIZE as MOON_SIZE, MOON, STARS, HEMISPHERE, RADIUS
from sky_charts import ROOT, SIZE, route, masks
from stellar_chart import chart, positions

def require(ok,what):
    if not ok:
        raise ValueError(what)

def disks():
    textures=ROOT/'Art'/'Textures'
    moon=np.asarray(Image.open(textures/(MOON+'.png')))
    require(moon.shape==(4096,4096) and MOON_SIZE==4096,'4K lunar source')
    # Render a second time with different strip boundaries.
    require(np.array_equal(moon,landscape(strip=64)),'lunar source or strip discontinuity')
    for x,y in ((1024,1320),(2048,2048),(3120,2800),(2048,3336),(1360,1720)):
        a=moon[y:y+96,x:x+96].astype('f')
        level=a.reshape(24,4,24,4).mean(axis=(1,3))
        require(np.mean(np.abs(a-level.repeat(4,0).repeat(4,1)))>1.8,'lost fine lunar detail')
    del moon
    lights=np.asarray(Image.open(textures/(STARS+'.png')))
    require(lights.shape==(HEMISPHERE*2,HEMISPHERE*2,4),'bright star index size')
    entries=list(stars())
    require(len(entries)==525 and np.array_equal(lights,chart(entries)),'stale star chart')
    samples=0
    for (x,y,z),u,v,centre,*_ in positions(entries):
        a,b=(u-centre)/RADIUS,(v-.5*HEMISPHERE)/RADIUS
        if (centre<HEMISPHERE)==(z>=0.):
            # Repeat the actual shader lookup on the visible hemisphere.
            k=1./math.sqrt(1.+abs(z))
            require(abs(a-k*x)+abs(b-k*y)<1.e-6,'star reprojection')
        # Reconstruct directions from actual indexed bytes in the same
        # cell and across the edges, including the hemisphere join.
        for i in {int(u+offset*RADIUS) for offset in (-.019,0.,.019)}:
            for j in {int(v+offset*RADIUS) for offset in (-.019,0.,.019)}:
                ax,ay,count=map(int,lights[j,i,:3])
                require(1<=count<=5 and ay>=HEMISPHERE and
                        ax+count*2<=HEMISPHERE*2,'invalid star range')
                hi=lights[ay,ax:ax+count*2:2].astype(float)/255.
                lo=lights[ay,ax+1:ax+count*2:2].astype(float)/255.
                directions=(hi[:,:3]*256.+lo[:,:3])*(2./257.)-1.
                error=np.linalg.norm(directions-(x,y,z),axis=1)
                require(error.min()<.000027 and hi[error.argmin(),3]>.05,'lost star')
                samples+=1
    print(f'Checked native lunar detail and {len(entries)} stellar positions in {samples} cell samples.')

def source():
    atlas=np.asarray(Image.open(ROOT/'Art'/'Textures'/'VaultSky_M.png'))
    require(atlas.shape==(SIZE,SIZE,3),'sky atlas size')
    require(np.array_equal(atlas,masks()),'stale or nondeterministic sky atlas')
    for i,name in enumerate(('cirrus','lanes','dust')):
        layer=atlas[:,:,i].astype(float)
        require(25.<layer.std()<105.,name+' contrast')
        for k in (0,1):
            join=np.abs(np.take(layer,0,k)-np.take(layer,-1,k)).mean()
            internal=np.abs(np.diff(layer,axis=k)).mean()
            require(join<internal*1.65,name+' seam')
    disks()
    path=ROOT/'Saved'/'DistrictReview'/'SkyCycle.json'
    require(json.loads(path.read_text('utf8'))==route(),'stale sky route')
    require(json.loads(path.with_name('SkyEclipse.json').read_text('utf8'))==route(True),'stale eclipse route')
    shots=route()['stops']
    require(len(set(s[0] for s in shots))==len(shots),'duplicate shot')
    for row in shots:
        t=int(row[0][-4:])
        require(0<=t<1200 and row[7] and row[8]==(t>=720) and row[10]==(t>=1020),row)
    for match in ('East','West','Pier'):
        group=[tuple(row[1:6]) for row in shots if row[0].startswith(match)]
        require(len(group)>1 and len(set(group))==1,match+' cameras differ')
    print(f'Atlas deterministic at {SIZE} x {SIZE}. Checked {len(shots)} stops and three repeated cameras.')

def point_profile(shot,picture):
    """Read the widths of actual catalogue stars at the camera's hour.

    A field of bright dots alone cannot show a clipped close pair, a
    drifting sky or a compression square magnified in the lunar lens.
    Report detections and half-peak widths for comparison between runs.
    Exposure, cloud cover and temporal sampling affect individual stars.
    """
    label=shot[0]
    angle=(int(label[-4:])-360.)*math.tau/1200.
    angle-=.08*math.sin(angle)
    pole=np.array(direction(0.,90.))
    pitch,yaw,fov=np.radians([shot[4],shot[5],shot[9]])
    forward=np.array([math.cos(yaw)*math.cos(pitch),math.sin(yaw)*math.cos(pitch),math.sin(pitch)])
    right=np.array([-math.sin(yaw),math.cos(yaw),0.])
    up=np.cross(forward,right)
    h,w,_=picture.shape
    scale=.5*w/math.tan(.5*fov)
    radius=35 if label.startswith('Moon') else 11
    visible=0
    widths=[]
    for x,y,z,_,_ in stars():
        v=np.array([x,y,z])
        ray=v*math.cos(angle)+np.cross(pole,v)*math.sin(angle)+pole*(pole@v)*(1.-math.cos(angle))
        front=forward@ray
        if front<=0.:
            continue
        i=round(.5*w+(right@ray)*scale/front-.5)
        j=round(.5*h-(up@ray)*scale/front-.5)
        if not (radius<=i<w-radius and radius<=j<h-radius):
            continue
        visible+=1
        patch=picture[j-radius:j+radius+1,i-radius:i+radius+1].mean(axis=2)
        peak=patch[radius-2:radius+3,radius-2:radius+3].max()
        background=np.percentile(patch,34)
        if peak-background>18.:
            area=np.count_nonzero(patch>.5*(peak+background))
            widths.append(2.*math.sqrt(area/math.pi))
    print(f'{label} catalogue points {len(widths)}/{visible}, '
          f'median half-peak diameter {np.median(widths):.2f} px' if widths else f'{label} no clear points')


def check_capture(path,images):
    result=dict(row.split('=',1) for row in (path/'result.txt').read_text('utf8').splitlines() if '=' in row)
    require(result['passed']=='1','engine reported a failed sky run')
    with (path/'sky.csv').open(encoding='utf8',newline='') as file:
        rows=list(csv.DictReader(file))
    eclipse=any(s['view'].startswith('Eclipse') for s in rows)
    shots=route(eclipse)['stops']
    require(int(result['skyChecks'])>=24009 and int(result['skyShots'])==len(rows)==len(shots),'sky checks or samples')
    for entry,shot in zip(rows,shots):
        label=entry['view']
        require(shot[0]==label and int(label[-4:])==float(entry['seconds']),label+' sampled wrong hour')
        require(shot[8]==bool(int(entry['night'])) and shot[10]==bool(int(entry['late'])),label+' street flags')
        require(all(math.isfinite(float(v)) for k,v in entry.items() if k!='view'),label+' non-finite value')
        for key in ('dusk','twilight','stars'):
            require(0.<=float(entry[key])<=1.,label+' '+key)
    by_id={r['view']:{k:float(v) for k,v in r.items() if k!='view'} for r in rows}
    require(abs(by_id['East0122']['sunAltitude']-23.)<.1,'opening sunlight')
    require(by_id['East0360']['sunAltitude']>55. and by_id['East0360']['sunLux']>=25.,'midday')
    night=by_id['East1062']
    require(night['sunLux']==0.,'night sunlight')
    if night.get('lunarDay',0.)==0.:
        require(night['moonLux']>.37,'opening night moonlight')
    if 'lunarDay' in night:
        for label,sample in by_id.items():
            for key in ('illuminated','moonDim','moonGain'):
                require(0.<=sample[key]<=1.,label+' '+key)
            require(math.isclose(sample['moonLux'],.426*sample['moonDim']*sample['moonGain'],
                                 abs_tol=2.e-5),label+' lunar light')
            require(sample['eclipse']==0. or 1.<=sample['eclipse']<=2.,label+' lunar eclipse')
    if eclipse:
        require(by_id['Eclipse0786']['lunarDay']==2. and
                abs(by_id['Eclipse0786']['eclipse']-1.5)<.012,'eclipse centre')
        require(by_id['Eclipse0786']['moonDim']<.06,'totality too bright')
        require(by_id['Eclipse0724']['moonDim']>by_id['Eclipse0786']['moonDim'] and
                by_id['Eclipse0852']['moonDim']>by_id['Eclipse0786']['moonDim'],'eclipse ingress or egress')
    require(by_id['Stars0910']['stars']==1.,'absent star field')
    # Older evidence only recorded the zero-to-one twilight visibility.
    if 'starRadiance' in night:
        for label,sample in by_id.items():
            visible=sample['stars']
            moonlight=sample['moonGain']*sample['moonDim']
            expected=visible*(1.+visible*(1.45-.90*moonlight))
            require(abs(sample['starRadiance']-expected)<.00001,label+' star material gain')
    for key,threshold in [('sunAltitude',.5),('sunLux',2.),('dusk',.07),('moonLux',.04)]:
        require(abs(by_id['West0719'][key]-by_id['West0721'][key])<threshold,'dusk discontinuity in '+key)
    print(f"Validated {result['skyChecks']} engine checks and {len(rows)} samples.")
    if not images:return
    skies={}
    for item,shot in zip(rows,shots):
        label=item['view']
        picture=np.asarray(Image.open(path/(label+'.png')).convert('RGB'))
        if label=='Stars0910' or (label=='Moon0758' and not eclipse):
            point_profile(shot,picture)
        h,w,_=picture.shape
        stripe=picture[:max(1,h//4)].astype('f')
        require(stripe.max()>5 and stripe.mean()<253,label+' blank or blown out')
        skies[label]=stripe.mean(axis=(0,1))
        print(label,w,h,*np.round(skies[label],1))
    require(np.linalg.norm(skies['East0360']-skies['East1062'])>35,'day/night sky unchanged')
    require(np.linalg.norm(skies['West0719']-skies['West0721'])<65,'inspect dusk pair for a jump')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',type=Path)
    parser.add_argument('--images',action='store_true')
    args=parser.parse_args()
    source()
    if args.capture:check_capture(args.capture,args.images)
    elif args.images:parser.error('--images needs --capture')

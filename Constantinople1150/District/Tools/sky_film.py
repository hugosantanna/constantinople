"""Check a SkyFilm take, optionally verify the sightline or encode an MP4."""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image
from sky_charts import ROOT, film
from sky_check import require

def sightline():
    import sight
    _,x,y,z,pitch,yaw,_,_,_,fov,_=film()['stops'][0]
    eye=(x,y,z+1.699)
    probe=sight.Probe(bounds=(np.array([-145.,-60.,2.]),np.array([95.,151.,88.])))
    w=math.tan(math.radians(fov*.5))
    a,b=map(math.radians,(yaw,pitch))
    forward=np.array([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)])
    right=np.array([-math.sin(a),math.cos(a),0.])
    up=np.cross(forward,right)
    r,c=np.mgrid[:270,:480]
    rays=forward+(2.*((c+.5)/480.-.5)*w)[:,:,None]*right+(2.*(.5-(r+.5)/270.)*w*9./16.)[:,:,None]*up
    distances,ids=probe.cast(eye,rays)
    names=probe.names[ids]
    sky=float((ids<0).mean())
    dome=int((names=='GreatDome').sum())
    nearest=float(distances.min())
    print(f'Local proxy sample from {eye}. {sky:.1%} open rays, {dome} on GreatDome, nearest hit {nearest:.2f} m.')
    require(.36<sky<.86 and dome>100 and nearest>2.,'The Milion camera needs a new visual review.')

def check(path,images,movie):
    result=dict(row.split('=',1) for row in (path/'result.txt').read_text('utf8').splitlines() if '=' in row)
    require(result['passed']=='1' and int(result['skyChecks'])>=24009,'incomplete engine take')
    with (path/'sky.csv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f))
    name,_,_,_,_,_,duration,*_=film()['stops'][0]
    fps=int(result['framesPerSecond'])
    count=int(result['frames'])
    require(round(fps*duration)==count==len(rows)==int(result['skyShots']),'frame count')
    seconds=np.array([float(row['seconds']) for row in rows])
    steps=np.mod(np.roll(seconds,-1)-seconds,1200.)
    require(steps.min()>0. and steps.max()<2.*1200./count and abs(steps.sum()-1200.)<.01,'orbit or loop seam')
    for key,limit in (('sunAltitude',.25),('moonAltitude',.25),('dusk',.04),('stars',.06)):
        v=np.array([float(row[key]) for row in rows])
        require(np.all(np.abs(v-np.roll(v,1))<limit*np.roll(steps,1)+.003),key+' jump')
    for key,cutoff in (('night',720.),('late',1020.)):
        require(all(bool(int(r[key]))==(s>=cutoff) for r,s in zip(rows,seconds)),key+' timing')
    print(f'Complete {count}-frame orbit at {fps} fps. Street and torch transitions checked.')
    luma=[]
    contrast=[]
    for i,row in enumerate(rows):
        stem=f'{name}_{i:04d}'
        require(row['view']==stem,stem+' label')
        if not (images or movie):continue
        with Image.open(path/(stem+'.png')) as im:
            require(im.size==(int(result['width']),int(result['height'])),stem+' size')
            thumb=np.asarray(im.resize((64,36)).convert('L'))
        luma.append(thumb.mean())
        contrast.append(thumb[5:31,11:51].std())
    if luma:
        require(min(luma)>1. and max(luma)<250.,'blank or clipped frames')
        require(np.percentile(contrast,90)>6.,'camera centre lacks contrast, check for a wall covering the lens')
        peak=int(np.argmax(np.abs(np.diff(luma))))
        print(f'Mean luma from {min(luma):.1f} to {max(luma):.1f}. Largest step at {peak} to {peak+1} is {abs(luma[peak]-luma[peak+1]):.1f}.')
    if movie:
        require(movie.suffix.lower()=='.mp4' and not movie.exists(),'choose a new MP4 path')
        subprocess.run(['ffmpeg','-nostdin','-v','warning','-n','-framerate',str(fps),
            '-i',str(path/(name+'_%04d.png')),'-frames:v',str(count),'-an','-c:v','libx264',
            '-threads','2','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],check=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sight',action='store_true')
    parser.add_argument('--capture',type=Path)
    parser.add_argument('--images',action='store_true')
    parser.add_argument('--movie',type=Path)
    args=parser.parse_args()
    require(json.loads((ROOT/'Saved'/'DistrictReview'/'SkyFilm.json').read_text('utf8'))==film(),'stale SkyFilm route')
    if args.sight:sightline()
    if args.capture:check(args.capture,args.images,args.movie)
    elif args.images or args.movie:parser.error('--images and --movie need --capture')

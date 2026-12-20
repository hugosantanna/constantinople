"""Assemble 30 Hz TideWatch and SeaFilm proofs with their own engine mix.

Run both packaged reviews with -Fps 30 -CaptureMix in a fresh label.
Pass the Saved/DistrictReview directory under that label and an .mp4 path.
Use --throws for the uninterrupted throws, --people for QuayFilm or --street for the two climbs.
"""
import argparse
from pathlib import Path
import json
import struct
import subprocess
import wave
import numpy as np


def read_shots(folder):
    record=dict(row.split('=',1) for row in
        (folder/'result.txt').read_text('utf-8-sig').splitlines() if '=' in row)
    assert record['passed']=='1' and int(record['framesPerSecond'])==30
    width,height=int(record['width']),int(record['height'])
    if folder.name=='SeaFilm':
        assert record['throws']=='2' and record['clippedHeights']=='0'
        assert int(record['spray'])>80 and record['spray']==record['landed']
        assert abs(float(record['bedGapCm']))<=8. and float(record['claySpeedCmSec'])<=6.
        shots=[('Surf',5,float(record['leadIn']),int(record['frames']))]
    else:
        shots=[]
        for key,value in record.items():
            if key.startswith('shot.'):
                lead,count=value.split(',')
                shots.append((key[5:],4,float(lead),int(count)))
        assert len(shots)==int(record['stops'])>0
    peak=0.
    with wave.open(str(folder/'Room.wav'),'rb') as mix:
        assert mix.getnchannels()==2 and mix.getsampwidth()==2 and mix.getframerate()==48000
        for name,digits,start,count in shots:
            paths=sorted(folder.glob(name+'_*.png'))
            assert len(paths)==count>29,(name,len(paths),count)
            for index,path in enumerate(paths):
                assert path.name==name+'_'+str(index).zfill(digits)+'.png',path
                with path.open('rb') as image:
                    header=image.read(24)
                assert header[:8]==bytes.fromhex('89504e470d0a1a0a')
                assert struct.unpack('>II',header[16:])==(width,height)
            mix.setpos(round(48000*start))
            data=np.frombuffer(mix.readframes(1600*count),dtype='<i2').astype('f')/32768.
            assert abs(len(data)/96000-count/30.)<.15,(name,'audio drift')
            level=np.max(abs(data))
            assert .0001<level<1.,(name,'mix peak',level)
            peak=max(peak,float(level))
    return shots,(width,height),peak

def encode(review,output,throws=False,people=False,street=False):
    folders=[review/'SeaFilm'] if throws else [review/'TideWatch',review/'SeaFilm']
    if people:folders=[review/'QuayFilm']
    if street:folders=[review/'StreetFilm']
    reports=[read_shots(folder) for folder in folders]
    assert len(set(r[1] for r in reports))==1
    gain=min(6.,.90/max(r[2] for r in reports))
    shots=[(j,*s) for j,(records,_,_) in enumerate(reports) for s in records]
    flags=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n']
    filters=[]
    total=0
    for i,(j,name,digits,start,count) in enumerate(shots):
        flags+=['-threads','2','-framerate','30','-i',str(folders[j]/(name+'_%0'+str(digits)+'d.png'))]
        filters.append(f'[{i}:v]trim=end_frame={count},setpts=PTS-STARTPTS[v{i}]')
        t=count/30.
        audio=len(shots)+j
        filters.append(f'[{audio}:a]atrim=start={start:.5f}:duration={t:.6f},asetpts=PTS-STARTPTS,'
                       f'apad,atrim=duration={t:.6f},volume={gain:.5f},afade=t=in:st=0:d=0.04,'
                       f'afade=t=out:st={t-.06:.6f}:d=0.058[a{i}]')
        total+=count
    for folder in folders:
        flags+=['-i',str(folder/'Room.wav')]
    pair=''.join(f'[v{i}][a{i}]' for i in range(len(shots)))
    filters.append(f'{pair}concat=n={len(shots)}:v=1:a=1[v][a]')
    assert output.suffix.lower()=='.mp4' and not output.exists()
    output.parent.mkdir(exist_ok=True,parents=True)
    tmp=output.with_suffix('.partial.mp4')
    flags+=['-filter_complex',';'.join(filters),'-map','[v]','-map','[a]',
            '-c:v','libx264','-threads','5','-crf','16','-preset','medium',
            '-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',
            '-metadata','title=Constantinople 1150 - '+('Harbour street' if street else 'Mangana landing')+' (development)',str(tmp)]
    subprocess.run(flags,check=True)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames',
                      '-show_streams','-of','json',str(tmp)]))
    video,audio=info['streams']
    assert int(video['nb_read_frames'])==total and video['r_frame_rate']=='30/1'
    assert (video['width'],video['height'])==reports[0][1]
    assert abs(float(audio['duration'])-total/30.)<.05 and audio['channels']==2
    tmp.rename(output)
    print(output,total,'frames,',round(total/30.,2),'seconds, gain',round(gain,3))


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('review',type=Path)
    args.add_argument('output',type=Path)
    selection=args.add_mutually_exclusive_group()
    selection.add_argument('--throws',action='store_true')
    selection.add_argument('--people',action='store_true')
    selection.add_argument('--street',action='store_true')
    encode(**vars(args.parse_args()))

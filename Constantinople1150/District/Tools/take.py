"""Encode the complete 30 Hz WalkFilm proof, with the Unreal audio mix.

Usage: python Tools/take.py Checks/Dawn78/Saved/DistrictReview/WalkFilm Preview/Mese.mp4
Needs ffmpeg and ffprobe on PATH. Never accept proof-only frames, a stale
test folder or an incomplete transaction.
"""
from pathlib import Path
from subprocess import run,check_output
import json,sys,wave,os,struct
import numpy as np

def encode(folder,destination):
    record=dict(line.split('=',1) for line in (folder/'result.txt').read_text('utf-8-sig').splitlines() if '=' in line)
    for field,value in [('framesPerSecond',30),('passed',1),('orders',1),('bread',1),('coins',2),('contactFrames',0),('thirdPerson',1)]:
        assert int(record[field])==value,field
    count=int(record['frames'])
    frames=sorted(folder.glob('Walk_*.png'))
    assert count==len(frames) and count>30,'Missing shots or stale capture'
    w,h=int(record['width']),int(record['height'])
    for i,path in enumerate(frames):
        assert path.name=='Walk_%05d.png'%i
        with path.open('rb') as f:
            header=f.read(24)
            assert header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:])==(w,h)
    lead=float(record['leadIn'])
    with wave.open(str(folder/'Room.wav'),'rb') as f:
        hz=f.getframerate()
        assert f.getnchannels()==2 and f.getsampwidth()==2 and hz==48000
        duration=f.getnframes()/hz
        take=count/30.
        print(f'{count} frames of {w}x{h}, lead {lead:.3f}, duration {take:.3f}, mix {duration:.3f}')
        assert abs(duration-(take+lead))<.2,'Audio drift'
        f.setpos(round(lead*hz))
        data=np.frombuffer(f.readframes(round(take*hz)),dtype='<i2').astype('f')/32768.
        peak=float(np.max(np.abs(data)))
        rms=float(np.sqrt(np.mean(data**2)))
        assert .001<peak<1 and rms>.00016,(peak,rms)
        gain=min(4.,.842/peak)
        print('peak',peak,'rms',rms,'audio gain',round(gain,3))
    destination.parent.mkdir(parents=True,exist_ok=True)
    tmp=destination.with_suffix('.check.mp4')
    audio=f'atrim=start={lead:.6f},asetpts=PTS-STARTPTS,apad,atrim=duration={take:.6f},volume={gain:.5f},afade=t=in:st=0:d=0.06,afade=t=out:st={take-.096:.6f}:d=0.094'
    run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',
         '-threads','2','-framerate','30','-i',str(folder/'Walk_%05d.png'),'-i',str(folder/'Room.wav'),
         '-map','0:v','-map','1:a','-af',audio,'-c:v','libx264','-threads','5','-crf','17','-preset','medium',
         '-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',
         '-metadata','title=Constantinople 1150 | From the Mese to the bakery',str(tmp)],check=True)
    info=json.loads(check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(tmp)]))
    v,a=info['streams']
    assert int(v['nb_read_frames'])==count and (v['width'],v['height'])==(w,h)
    assert v['avg_frame_rate']=='30/1' and v['codec_name']=='h264' and a['codec_name']=='aac'
    assert abs(float(v['duration'])-float(a['duration']))<.045
    if destination.exists() and os.environ.get('REGIA_REPLACE_VIDEO')!='1':raise FileExistsError(destination)
    tmp.replace(destination)
    print('Verified',destination.name,count,'frames with stereo sound,',destination.stat().st_size,'bytes')

if __name__=='__main__':
    encode(Path(sys.argv[1]),Path(sys.argv[2]))

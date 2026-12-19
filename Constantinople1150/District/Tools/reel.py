"""Cut the bakery or the well at the recorded simulation times.
Requires the rendered frames and 48 kHz recording from Run.ps1 Review
-Route BakeryFilm -Fps 30 -Width 1920 -Height 1080 -CaptureMix.
Use -Route WellFilm and pass WellFilm after the output name for the square.
This uses the engine's audio output. No microphone or added music.
"""
from pathlib import Path
from subprocess import run,check_output
import json,sys,re,wave

def make(folder,output):
    checks=folder.parents[2]/'Checks'
    log=(checks/(folder.name+'.log')).read_text('utf8',errors='replace')
    clips=dict((name,int(n)) for name,n in re.findall(r'REGIA filmed (\w+) frames=(\d+)',log))
    times={}
    for f,name in re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "(\w+)_0000"',log):
        t=int(f)
        if times:
            while t<=max(times.values()):t+=1000
        times[name]=t
    with wave.open(str(folder/'Room.wav'),'rb') as f:
        sr=f.getframerate()
        assert f.getnchannels()==2 and sr==48000
        size=f.getnframes()/sr
    # Use the wide shot all the way from the first batch on the stone
    # through loading the second. The closer view from the rear obscures
    # one end of the peel so it stays in the rushes.
    order=['Knead','Carry','Trade','Evening']
    title='The bakery on the Mese'
    if folder.name=='WellFilm':
        order=['Bench','Talk','Play','Turn']
        title='An afternoon by the well'
    assert set(order)<=clips.keys() and set(order)<=times.keys()
    total=sum(clips[k] for k in order)
    flags=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y']
    fragments=[];segments=[]
    for j,name in enumerate(order):
        assert all((folder/(name+'_%04d.png'%i)).is_file() for i in range(clips[name]))
        flags+=['-threads','2','-framerate','30','-i',str(folder/(name+'_%04d.png'))]
        n=clips[name]
        start=times[name]/30.
        assert start+n/30.<size+.05,(name,start,n/30.,size)
        fragments.append(f'[{j}:v]trim=end_frame={n},setpts=PTS-STARTPTS[v{j}]')
        fragments.append(f'[{len(order)}:a]atrim=start={start:.6f}:duration={n/30:.6f},asetpts=PTS-STARTPTS,volume=4,afade=t=in:st=0:d=0.06,afade=t=out:st={n/30-.076:.6f}:d=0.075[a{j}]')
        segments.append(f'[v{j}][a{j}]')
    flags+=['-i',str(folder/'Room.wav')]
    fragments.append(''.join(segments)+f'concat=n={len(order)}:v=1:a=1[v][a]')
    flags+=['-filter_complex_threads','3','-filter_complex',';'.join(fragments),
            '-map','[v]','-map','[a]','-c:v','libx264','-pix_fmt','yuv420p','-crf','16',
            '-threads','6','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',
            '-metadata','title=Constantinople 1150 | '+title,str(output)]
    print(clips,times,size,total,flush=True)
    run(flags,check=True)
    info=json.loads(check_output(['ffprobe','-v','error','-show_streams','-of','json',str(output)]))['streams']
    assert len(info)==2 and int(info[0]['nb_frames'])==total and int(info[1]['channels'])==2
    assert abs(float(info[1]['duration'])-total/30.)<.07
    print(output,output.stat().st_size,'bytes,',total,'frames,',total/30.,'seconds')
if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    route=sys.argv[2] if len(sys.argv)>2 else 'BakeryFilm'
    if route not in ('BakeryFilm','WellFilm'):raise ValueError(route)
    make(root/'Saved'/'DistrictReview'/route,Path(sys.argv[1]).resolve())

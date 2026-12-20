"""Publish one verified 38-second Unreal arrival take without overlays, retiming or music.

The fixed-clock recording has two complementary stems. Unreal records the
environment from session start, including warm-up. Arrival.wav begins on
frame zero and suppresses its live component while filming.
"""
from argparse import ArgumentParser
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import wave

import numpy as np
from PIL import Image
from scipy.signal import correlate, resample_poly

from yard_hunt_film import ARTIST, arguments, verify
import yard_reel as reel
from yard_reel_audio import RATE, SPF, rms

SHOT = 'Landfall'
COUNT = 1140
LEAD = 120
PIXELS = (1920, 1080)
SAMPLES = COUNT * SPF
CALLINGS = ('warden', 'breaker', 'scout', 'lancer', 'sage', 'duelist')
PREVIEW = 618
SPAN = 57
HEARD = 958
LAND = 1040
LIVE_GAIN = .91


def flags(group, data):
    args = arguments(data)
    for flag in ('-yardfilm=landfall', '-yardgroup='+group.lower(), '-yardstep=1',
                 '-yardframes=1140', '-resx=1920', '-resy=1080',
                 '-usefixedtimestep', '-fps=30', '-reviewmix', '-deterministicaudio', '-forcesound'):
        values = [a for a in args if a.partition('=')[0] == flag.partition('=')[0]]
        if values != [flag]:
            raise ValueError('Expected exactly one '+flag)
    if any(a.partition('=')[0] in {'-nosound','-yardclean','-yardview'} for a in args):
        raise ValueError('Record the arrival with its native HUD, player camera and -Mix')
    return 'pt' if '-yardpt' in args else 'en'


def marks(log, stamps):
    if stamps.strip().lower() != 'landfall\t120\t1140':
        raise ValueError('Expected 1,140 frames after 120 warm-up ticks')
    lines = [line.strip().lower() for line in log.splitlines() if line.strip()]
    if not lines or lines[-1] != 'complete=1' or any(line.startswith('failed') for line in lines):
        raise ValueError('Arrival failed or never completed')
    expected = ['pass arrival skiff and reader', 'pass 0 aboard the skiff in an isolated profile',
                'pass 614 reader asks the passenger']
    for i, item in enumerate(CALLINGS):
        expected.append(f'pass {PREVIEW+(i+1)*SPAN-6} calling {i} {item}')
    expected.extend(['pass 970 confirmed identity', 'pass 970 read back equipment and origin',
                     'pass 1067 on foot at the pier wearing the chosen kit', 'pass landfall',
                     'mixed=1', 'complete=1'])
    previous = -1
    for mark in expected:
        if lines.count(mark) != 1 or lines.index(mark) <= previous:
            raise ValueError('Missing or unordered marker '+mark)
        previous = lines.index(mark)
    fit = [line for line in lines if line.startswith('landing ')]
    m = re.search(r'\bwardrobe=(\d+)$',fit[0]) if len(fit) == 1 else None
    if not m or int(m[1]) < 5:
        raise ValueError('Incomplete street kit')
    return dict(verified=expected,street_pieces=int(m[1]))


def cues(tsv):
    with tsv.open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.DictReader(stream, delimiter='\t')
        if rows.fieldnames != ['frame', 'sample', 'cue', 'variant']:
            raise ValueError('Check Arrival.tsv headers')
        events = []
        previous = -1
        for row in rows:
            if None in row or not all(row.values()):
                raise ValueError('Invalid audio event')
            f, sample, kind, variant = int(row['frame']), int(row['sample']), row['cue'].lower(), int(row['variant'])
            if not 0 <= sample < SAMPLES or sample < previous or f != sample//SPF:
                raise ValueError(f'Check {kind} event at frame {f}')
            if re.fullmatch('[a-z0-9_-]+',kind) is None or not 0<=variant<=99:
                raise ValueError('Invalid cue or variation')
            previous = sample
            events.append(dict(frame=f,sample=sample,kind=kind,variant=variant))
    def pattern(kind, timings):
        actual = [e for e in events if e['kind']==kind]
        if len(timings) != len(actual):
            raise ValueError(f'Expected {len(timings)} {kind} events')
        for i,(e, frame) in enumerate(zip(actual,timings)):
            if abs(e['frame']-frame)>1 or (kind == 'choice' and e['variant'] != i):
                raise ValueError(f'Check {kind} at frame {frame}')
    for name, offset in [('catch',17), ('lift',41)]:
        pattern(name,[60*i+offset for i in range(6)])
    pattern('step',[402,448])
    pattern('throw',[489])
    pattern('check',[515])
    pattern('tablet',[540])
    pattern('choice',[PREVIEW+i*SPAN for i in range(len(CALLINGS))])
    pattern('seal',[HEARD])
    return events


def stereo(path, exact):
    with wave.open(str(path),'rb') as w:
        channels,bits,rate,n,codec,_ = w.getparams()
        trim = n-SAMPLES
        if (channels,bits,rate,codec)!=(2,2,RATE,'NONE'):
            raise ValueError(f'Expected 48 kHz stereo PCM16 in {path.name}')
        if (exact and trim!=0) or (not exact and abs(trim-LEAD*SPF) > 3*SPF):
            raise ValueError(f'Wrong lead or duration in {path.name}, offset {trim} samples')
        data = w.readframes(n)
        if len(data) != n*4:
            raise ValueError('Truncated '+path.name)
    raw = np.frombuffer(data,'<i2').reshape(n,2)[trim:]
    signal = raw.astype(np.float32)/32768.
    if min(rms(ch) for ch in signal.T)<=1.e-5 or rms(signal[:,0]-signal[:,1])<.000001:
        raise ValueError('Silent or collapsed stereo signal in '+path.name)
    return signal,trim


def stereo_mix(folder,events):
    arrival,_=stereo(folder/'Arrival.wav',True)
    room,trim=stereo(folder/'Room.wav',False)
    # The sound actor is silent on the device only on recorded takes.
    # Reject a second copy of the dry stem instead of echoing every cue.
    a,b = room.mean(axis=1),arrival.mean(axis=1)
    x=correlate(a,b,'full',method='fft')
    coherence=float(np.max(np.abs(x[SAMPLES-3*SPF:SAMPLES+3*SPF])))/max(1e-6,rms(a)*rms(b)*SAMPLES)
    if coherence>.33:
        raise ValueError(f'Potential duplicate of the arrival bus in Room.wav ({coherence:.3f})')
    for event in events:
        start=event['sample']
        if rms(arrival[start:start+6*SPF])<.00006:
            raise ValueError('Silent event '+str(event))
    mix=room+LIVE_GAIN*arrival
    # Preserve the game balance. Use a single trim only when needed to
    # keep reconstructed peaks below -1.5 dBTP. No normalizer or enhancer.
    peak=max(float(np.max(np.abs(resample_poly(ch,4,1)))) for ch in mix.T)
    gain=min(1.,.841/max(peak,.000001))
    mix*=gain
    if not .002<rms(mix)<.5:
        raise ValueError('Check unmodified game mix level')
    report=dict(events=events,sample_count=len(mix),sample_rate=RATE,channels=2,
                room_trim=trim,room_gain=1.,arrival_gain=LIVE_GAIN,
                master_gain=gain,overlap=round(coherence,5),input_peak=round(peak,5),
                room_rms=round(rms(room),6),arrival_rms=round(rms(arrival),6),rms=round(rms(mix),6))
    return mix,report


def write_wav(path,mix):
    if mix.shape!=(SAMPLES,2):
        raise ValueError('Audio duration changed')
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,RATE,0,'NONE',''))
        w.writeframes(np.rint(mix*32767.).astype('<i2').tobytes())


def plate(folder):
    expected=[folder/f'{SHOT}_{i:05d}.png' for i in range(COUNT)]
    if sorted(folder.glob(f'{SHOT}_*.png'))!=expected:
        raise ValueError('Expected a consecutive Landfall_00000 to Landfall_01139 sequence')
    sig=sha256()
    for path in expected:
        raw=path.read_bytes()
        if not raw.endswith(b'IEND\xaeB\x60\x82'):
            raise ValueError('Truncated PNG '+path.name)
        with Image.open(BytesIO(raw)) as img:
            if img.size!=PIXELS or img.format!='PNG':
                raise ValueError('Expected native 1080p in '+path.name)
            img.verify()
        sig.update(raw)
    return sig.hexdigest()


def acquire(group):
    base,log=reel.find_group([group],SHOT)
    folder=base/SHOT
    args=log.with_name('arguments.txt')
    language=flags(group,args.read_bytes())
    status=folder/'result.txt'
    stamp=folder/'stamps.tsv'
    report=marks(status.read_text(encoding='utf-8-sig'),stamp.read_text(encoding='utf-8-sig'))
    cue_file=folder/'Arrival.tsv'
    events=cues(cue_file)
    sound,audio=stereo_mix(folder,events)
    checks={p.name:reel.digest(p) for p in [args,status,stamp,cue_file,folder/'Arrival.wav',folder/'Room.wav']}
    print(f'Checking all {COUNT} native frames',flush=True)
    digest=plate(folder)
    return folder,sound,dict(group=group,shot=SHOT,artist=ARTIST,language=language,stats=report,
                             files=checks,png_sha256=digest,audio=audio)


def headings(report):
    pt=report['language']=='pt'
    labels=['A travessia','Quem é você?','Escolha seu personagem','O selo','No cais'] if pt else [
        'Aboard the skiff','Who are you?','Choose your character','The seal','On the pier']
    name='Constantinopla 1150 · Chegada' if pt else 'Constantinople 1150 · Landfall'
    def first(kind):
        return next(e['frame'] for e in report['audio']['events'] if e['kind']==kind)
    # The game can consume a queued button on the following tick. Seek to
    # the actual pose and seal cues. Both final Enter edges use that clock.
    seal=first('seal')
    starts=[0,first('tablet'),first('choice'),seal,LAND+(seal-HEARD),COUNT]
    points=list(zip(starts[:-1],starts[1:],labels))
    text=[';FFMETADATA1','title='+name,'artist='+ARTIST,'comment=Unreal Engine · Development build']
    for a,b,label in points:
        text+=['[CHAPTER]','TIMEBASE=1/30',f'START={a}',f'END={b}','title='+label]
    return '\n'.join(text)+'\n',points


def publish(path,output,report):
    receipt=output.with_suffix('.json')
    if output.exists() or receipt.exists():
        raise FileExistsError(f'Output already exists: {output}')
    with output.open('xb') as export:
        with receipt.open('x',encoding='utf-8') as doc:
            doc.write(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
            with path.open('rb') as source:
                while block:=source.read(1024*1024):
                    export.write(block)
    if reel.digest(output)!=report['movie']['sha256']:
        raise ValueError('Published file differs from verified delivery')


def encode(folder,mix,report,output,thread_count=2):
    output=Path(output).resolve()
    if output.suffix.lower()!='.mp4' or output.exists() or output.with_suffix('.json').exists():
        raise ValueError('Choose a fresh MP4 path')
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix='Landfall-',dir=output.parent) as work:
        stage=Path(work)
        audio,movie,meta=stage/'Mix.wav',stage/'Take.mp4',stage/'Chapters.txt'
        write_wav(audio,mix)
        raw,points=headings(report)
        report['chapters']=points
        meta.write_text(raw,encoding='utf-8')
        force=','.join(f'{a/30:.9f}' for a,_,_ in points)
        print('Encoding one uninterrupted take',flush=True)
        reel.ffmpeg('-threads',thread_count,'-framerate',30,'-start_number',0,'-start_number_range',1,
                    '-i',folder/'Landfall_%05d.png','-i',audio,'-f','ffmetadata','-i',meta,
                    '-map','0:v:0','-map','1:a:0','-map_metadata',2,'-map_chapters',2,
                    '-vf','scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p',
                    '-r',30,'-fps_mode','cfr','-video_track_timescale',30000,'-movie_timescale',30000,
                    '-c:v','libx264','-profile:v','high','-level:v','4.1','-preset','veryfast','-crf',16,
                    '-threads',thread_count,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                    '-force_key_frames',force,'-c:a','aac','-b:a','256k','-ar',RATE,'-ac',2,'-movflags','+faststart',movie)
        report['movie']=verify(movie,points,thread_count)
        keys=subprocess.check_output([reel.tool('ffprobe'),'-v','error','-threads',str(thread_count),'-skip_frame','nokey',
             '-select_streams','v:0','-show_frames','-show_entries','frame=pts_time','-of','json',str(movie)])
        seeks={round(float(frame['pts_time'])*30) for frame in json.loads(keys)['frames']}
        if any(a not in seeks for a,_,_ in points):
            raise ValueError('Missing chapter keyframe')
        report['movie']['chapter_keyframes']=True
        publish(movie,output,report)
    print(output,report['movie'])


def main(argv=None):
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--group',required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--threads',type=int,choices=(1,2),default=2)
    args=ap.parse_args(argv)
    folder,mix,report=acquire(args.group)
    encode(folder,mix,report,args.output,args.threads)

if __name__=='__main__':
    try:
        main()
    except (EOFError,OSError,ValueError,subprocess.CalledProcessError,wave.Error) as exc:
        raise SystemExit(str(exc)) from None

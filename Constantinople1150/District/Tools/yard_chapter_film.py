"""Publish The Bell Below directly from one timed Unreal campaign take.

Each chapter opens on the native scene change. Cut only optional pre-roll
and the spare hold after the epilogue. Retain every live caption, keyboard
prompt and combat frame in between. No reconstructed title or sound bed.
"""
from argparse import ArgumentParser
import csv
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import wave

import numpy as np
from PIL import Image,ImageDraw
from scipy.signal import resample_poly

from yard_hunt_film import ARTIST, HITS, arguments, verify
from yard_landfall_film import publish
import yard_reel as reel
from yard_reel_audio import RATE,SPF,rms,source_mix

SHOT='TheBell'
FPS=30
FRAME=(1920,1080)
LIMIT=3600  # FYardAudio::Capture truncates nothing. It refuses longer takes.
TITLE=('I · The Bell Below','I · O sino sob a igreja')
INTRO=('The Blue Knot','O nó azul')
TITLES=[
    ('The Upper Lykos Valley','O alto vale do Lico'),
    ('The missing cart','A carroça sumida'),
    ('Under the floor','Sob o piso'),
    ('The broken seal','O selo partido'),
    ('Three cut cords','Três cordões cortados'),
    ('Wheat among the dead','Trigo entre os mortos'),
    ('The bell keeper','O sineiro'),
    ('A token for wheat','Uma ficha de trigo'),
    ('Yesterday’s fare','A passagem de ontem'),
]


def flags(group,data):
    args=arguments(data)
    def one(key):
        values=[arg for arg in args if arg.partition('=')[0]==key]
        if len(values)!=1:
            raise ValueError('Expected one '+key)
        return values[0]
    for flag in ('-yardfilm=thebell','-yardgroup='+group.lower(),'-usefixedtimestep',
                 '-yardstep=1','-fps=30','-resx=1920','-resy=1080'):
        if one(flag.partition('=')[0])!=flag:
            raise ValueError('Expected '+flag)
    count=int(one('-yardframes').partition('=')[2])
    if not 1<=count<=LIMIT:
        raise ValueError('Both native stems require between 1 and 3,600 frames')
    if any(a.partition('=')[0] in ('-yardclean','-yardview') for a in args):
        raise ValueError('Use the original camera and live HUD')
    return count,'pt' if '-yardpt' in args else 'en'


def timeline(log,stamps,count):
    if stamps.split()!=[SHOT,'120',str(count)]:
        raise ValueError('Unexpected clock or warm-up')
    lines=[line.strip().lower() for line in log.splitlines() if line.strip()]
    if (not lines or lines[-1]!='complete=1' or lines.count('pass the bell below')!=1
            or any(line.startswith('failed') for line in lines)):
        raise ValueError('The native campaign did not pass')
    ordered=[]
    who=0
    names=0
    previous=-1
    wins=[]
    for line in lines:
        if line.startswith('scene '):
            match=re.fullmatch(r'scene step=(\d+) verdict=(\d+) room=(\w+) names=(\d+) frame=(\d+)',line)
            if not match:
                raise ValueError('Bad scene marker '+line)
            step,verdict,mask,frame=map(int,(match[1],match[2],match[4],match[5]))
            if step!=len(ordered)+1 or not previous<frame<count:
                raise ValueError('Missing or unordered scene '+line)
            if verdict not in (1,2) or who not in (0,verdict):
                raise ValueError('The bakery verdict changed')
            if not 0<=mask<=7 or names&mask!=names:
                raise ValueError('Recovered name disappeared')
            if match[3]!=('nave' if step<=2 else 'crypt'):
                raise ValueError('Unexpected chapter room')
            who,names,previous=verdict,mask,frame
            ordered.append(dict(step=step,verdict=who,room=match[3],names=names,frame=frame))
        elif line.startswith('pass battle '):
            match=re.fullmatch(r'pass battle step=(\d+) kills=(\d+) hp=([0-9.]+)',line)
            if not match or int(match[1])!=len(ordered):
                raise ValueError('Missing or unordered victory marker '+line)
            step,kills,hp=int(match[1]),int(match[2]),float(match[3])
            if kills<1 or not math.isfinite(hp) or hp<=0:
                raise ValueError('Unconfirmed victory '+line)
            wins.append(dict(step=step,kills=kills,hp=hp))
    if len(ordered)!=8 or [row['step'] for row in wins]!=[2,4,6]:
        raise ValueError('Expected eight scenes and three completed combat encounters')
    return dict(scenes=ordered,battles=wins,verdict=who,rescued_mask=names)


def rehearsal(log,record,language):
    # The film walks the ordinary player route from the bakery verdict.
    # Keep these executable checks separate from the scene log and mix.
    expected=['isolated campaign','consider bakery verdict','bakery unlocks upper valley',
              'main campaign tracked','optional page is separate','approach the church with residents',
              'daylight street','valley closes at dusk and the dead emerge','the nave is present',
              'the stair reaches the crypt','finish all eight chapter beats','recover all three names',
              'chapter exit or held epilogue']
    found={}
    for row in log.splitlines():
        match=re.fullmatch(r'pass (\d+) (.+)',row.strip().lower())
        if match and match[2] in expected:
            if match[2] in found:
                raise ValueError('Repeated campaign test '+match[2])
            found[match[2]]=int(match[1])
    for key in expected:
        if key not in found:
            raise ValueError('Missing native campaign test '+key)
    ordered=[found[tag] for tag in expected]
    if ordered!=sorted(ordered) or not 0<=ordered[0]<=ordered[-1]<record['source_frames']:
        raise ValueError('Out-of-order campaign confirmations')
    if record['rescued_mask']!=7 or record['verdict']!=(2 if language=='pt' else 1):
        raise ValueError('Wrong campaign route or incomplete side quest')
    if not (found['daylight street']<found['valley closes at dusk and the dead emerge']<record['scenes'][0]['frame']):
        raise ValueError('Day and night must precede the church')
    record['tests']=found
    record['ending']=record['verdict']


def cues(path,count):
    with path.open(encoding='utf-8-sig',newline='') as f:
        rows=csv.DictReader(f,delimiter='\t')
        if rows.fieldnames!=['frame','sample','cue','variant']:
            raise ValueError('Check Crypt.tsv format')
        result=[]
        previous=-1
        for row in rows:
            if None in row or not all(row.values()):
                raise ValueError('Invalid Crypt.tsv row')
            frame,sample,variant=map(int,(row['frame'],row['sample'],row['variant']))
            cue=row['cue'].lower()
            if (not 0<=sample<count*SPF or frame!=sample//SPF or sample<previous
                    or not re.fullmatch(r'[a-z0-9_]+',cue) or not 0<=variant<=999):
                raise ValueError('Audio event outside the capture clock')
            previous=sample
            result.append(dict(frame=frame,sample=sample,kind=cue,variant=variant))
    return result


def chronicle(record,events,combat):
    scenes=record['scenes']
    starts={s['step']:s['frame'] for s in scenes}
    def at(name):
        return [e for e in events if e['kind']==name]
    chapters=[e for e in at('chapter') if e['variant']!=0]
    if [e['variant'] for e in chapters]!=list(range(1,9)):
        raise ValueError('Missing chapter audio changes')
    offsets=[]
    for event in chapters:
        step=event['variant']
        offset=event['frame']-starts[step]
        if abs(offset)>1 and not (step==1 and offset<0):
            raise ValueError(f'Scene {step} differs from its sound marker by {offset} frames')
        offsets.append(offset)
    for key,step in [('seal',4),('bell',6),('resolve',8)]:
        matches=at(key)
        if len(matches)!=1 or abs(matches[0]['frame']-starts[step])>1:
            raise ValueError(f'Missing or displaced {key} transition')
    if not any(e['variant']==1 and abs(e['frame']-starts[3])<=1 for e in at('space')):
        raise ValueError('Crypt acoustics did not start at the descent')
    speech=at('speech')
    for step,first in starts.items():
        prior=[e for e in speech if e['frame']<=first+1]
        if not prior or prior[-1]['variant']!=1:
            raise ValueError(f'The dialogue bus did not open in scene {step}')
    tags=at('tag')
    if len(tags)!=record['rescued_mask'].bit_count():
        raise ValueError('Recovered name count differs from the audio record')
    for scene in scenes:
        if sum(e['frame']<scene['frame'] for e in tags)!=scene['names'].bit_count():
            raise ValueError('Name recovery timing differs from the scene record')
    for win in record['battles']:
        step=win['step']
        a,b=starts[step],starts[step+1]
        # If a defeat led to a real retry, retain its footage and report
        # only the eventual winning attempt against the final kill count.
        defeats=[e['frame'] for e in at('loss') if a<=e['frame']<b]
        final_attempt=defeats[-1]+1 if defeats else a
        falls=[e['frame'] for e in at('win') if final_attempt<=e['frame']<=b+1]
        if len(falls)!=win['kills'] or abs(falls[-1]-b)>1:
            raise ValueError(f'Victory cues do not match battle {step}')
        impacts=[int(e['frame']) for e in combat if e['kind'].lower() in HITS and a<=int(e['frame'])<b]
        if not impacts:
            raise ValueError(f'No recorded combat contacts in scene {step}')
        win['falls']=falls
        win['defeats']=defeats
        win['contacts']=impacts
    return dict(chapter_offsets=offsets,tags=[e['frame'] for e in tags],speech=speech)


def crypt(path,count):
    with wave.open(str(path),'rb') as w:
        if w.getparams()[:5]!=(2,2,RATE,count*SPF,'NONE'):
            raise ValueError('Crypt.wav must cover the whole take at 48 kHz in stereo PCM16')
        data=w.readframes(count*SPF)
    if len(data)!=count*SPF*4:
        raise ValueError('Truncated Crypt.wav')
    return np.frombuffer(data,'<i2').reshape(-1,2).astype('f')/32768.


def journal(folder,record,count,stereo):
    # Before entering the valley, the menu is open over the real city.
    # Crypt and Yard intentionally output digital silence there. Keep the
    # district bus only in that silent prefix, never under a combat sound.
    path=folder/'Room.wav'
    at=record.get('tests',{}).get('approach the church with residents')
    if not path.is_file() or not at:return None
    probe=stereo[:at*SPF].reshape(at,SPF*2)
    playing=np.flatnonzero(np.any(probe!=0.,axis=1))
    frames=int(playing[0]) if len(playing) else 0
    if frames<3 or not at-7<=frames<at:return None
    end=frames*SPF
    with wave.open(str(path),'rb') as w:
        lead=w.getnframes()-count*SPF
        if w.getparams()[:3]!=(2,2,RATE) or w.getcomptype()!='NONE':
            raise ValueError('Expected 48 kHz stereo PCM from the district')
        if lead<0 or min(abs(lead),abs(lead-120*SPF))>3*SPF:
            raise ValueError('District clock does not match the campaign')
        w.setpos(lead)
        raw=w.readframes(end)
    if len(raw)!=4*end:raise ValueError('Truncated district recording')
    intro=np.frombuffer(raw,'<i2').reshape(-1,2).astype('f')/32768.
    if rms(intro)<.00002:return None
    fade=min(end//3,round(.045*RATE))
    ramp=np.sin(np.linspace(0,np.pi*.5,fade,dtype='f'))[:,None]
    intro[:fade]*=ramp
    intro[-fade:]*=ramp[::-1]
    stereo[:end]=intro
    return dict(stem=path.name,lead=lead,frames=frames,samples=end,rms=rms(intro))


def soundtrack(folder,record,count):
    events=cues(folder/'Crypt.tsv',count)
    ambience=crypt(folder/'Crypt.wav',count)
    combat={}
    yard=source_mix(folder,count,combat)
    if combat['native_mix']!='Yard.wav' or yard is None or yard.shape!=ambience.shape:
        raise ValueError('Expected the exact 32 kHz Yard.wav combat render')
    checks=chronicle(record,events,combat['events'])
    for label,stereo in [('Crypt',ambience),('Yard',yard)]:
        if min(rms(x) for x in stereo.T)<.00002 or rms(stereo[:,0]-stereo[:,1])<.000001:
            raise ValueError('Silent or collapsed stereo in '+label)
    for e in events:
        if e['kind'] in ('seal','bell','resolve','win','tag') and rms(ambience[e['sample']:e['sample']+6*SPF])<.00002:
            raise ValueError('Silent '+e['kind']+' event')
    for battle in record['battles']:
        values=[rms(yard[k*SPF:(k+5)*SPF]) for k in battle['contacts']]
        if min(values)<.00005:
            raise ValueError('Silent Yard.wav combat event')
    report=dict(crypt_rms=rms(ambience),yard_rms=rms(yard),checks=checks,events=events,combat=combat)
    # Crypt.wav already has the procedural music, voices and reflections.
    # The isolated Yard.wav already has event positions and gains applied.
    mixed=ambience+yard
    prefix=journal(folder,record,count,mixed)
    if prefix:report['district_intro']=prefix
    return mixed,report


def edit(record,count,language,start=0,hold=330):
    scenes=record['scenes']
    if not 0<=start<=scenes[0]['frame'] or hold<0:
        raise ValueError('The edit must retain all eight scenes')
    stop=min(count,scenes[-1]['frame']+hold) if hold else count
    if stop<=scenes[-1]['frame']:
        raise ValueError('No epilogue left')
    markers=[(item['frame'],item['step']) for item in scenes]
    if start<markers[0][0]:
        approach=record.get('valley_frame',record.get('tests',{}).get('approach the church with residents',start))
        if start+9<=approach<markers[0][0]:
            markers[:0]=[(start,None),(approach,0)]
        else:
            markers.insert(0,(start,0))
    lang=1 if language=='pt' else 0
    marks=[(a-start,b-start,(INTRO if i is None else TITLES[i])[lang])
           for (a,i),(b,_) in zip(markers,markers[1:]+[(stop,0)])]
    meta=[';FFMETADATA1','title='+TITLE[lang],'artist='+ARTIST,
          'comment=Constantinople 1150 · Unreal Engine · Development build']
    for a,b,label in marks:
        meta+=['[CHAPTER]','TIMEBASE=1/30',f'START={a}',f'END={b}','title='+label]
    return stop,marks,'\n'.join(meta)+'\n'


def master(stereo,start,stop):
    mix=stereo[start*SPF:stop*SPF].copy()
    if mix.shape!=((stop-start)*SPF,2):
        raise ValueError('Invalid stereo edit')
    # One common fade at the two outside edges, never across a scene or hit.
    fade=min(len(mix)//4,int(.44*RATE))
    mix[-fade:]*=np.cos(np.linspace(0,np.pi/2,fade,dtype='f'))[:,None]
    if start:
        fade=min(fade,int(.055*RATE))
        mix[:fade]*=np.sin(np.linspace(0,np.pi/2,fade,dtype='f'))[:,None]
    peak=0.
    for offset in range(0,len(mix),RATE*4):
        chunk=mix[max(0,offset-128):offset+RATE*4+128]
        peak=max(peak,float(np.max(np.abs(resample_poly(chunk,4,1,axis=0)))))
    trim=min(1.,.818/max(peak,.00001))
    mix*=trim
    if not .002<rms(mix)<.5:
        raise ValueError('Invalid mix level')
    return mix,dict(samples=len(mix),channels=2,sample_rate=RATE,master_gain=trim,input_peak=peak,rms=rms(mix))


def valley(pictures,passed):
    # The test confirms residents five frames after Enter. Chapter seeking
    # should show the actual street starting on its first visible frame.
    if not 8<=passed<len(pictures):
        raise ValueError('Missing exterior confirmation or journal frames')
    images=[]
    for frame in range(passed-8,passed+1):
        with Image.open(pictures[frame]) as picture:
            images.append(np.asarray(picture.convert('RGB').reduce(12),dtype='i2'))
    changes=np.mean(np.abs(np.diff(np.asarray(images),axis=0)),axis=(1,2,3))
    best=int(np.argmax(changes))
    if changes[best]<20 or changes[best]<2*float(np.median(changes)):
        raise ValueError('Check first exterior after the journal')
    return passed-7+best


def inputs(group):
    home,log=reel.find_group([group],SHOT)
    folder=home/SHOT
    args=log.with_name('arguments.txt')
    count,language=flags(group,args.read_bytes())
    result=folder/'result.txt'
    stamps=folder/'stamps.tsv'
    logtext=result.read_text(encoding='utf-8-sig')
    record=timeline(logtext,stamps.read_text(encoding='utf-8-sig'),count)
    record['source_frames']=count
    rehearsal(logtext,record,language)
    pictures=[folder/f'{SHOT}_{k:05d}.png' for k in range(count)]
    if sorted(folder.glob(SHOT+'_*.png'))!=pictures:
        raise ValueError('A consecutive source capture is required')
    record['valley_frame']=valley(pictures,record['tests']['approach the church with residents'])
    sound,report=soundtrack(folder,record,count)
    files=[args,result,stamps]+[folder/name for name in ('Crypt.wav','Crypt.tsv','Yard.wav','Yard.tsv')]
    if 'district_intro' in report:files.append(folder/'Room.wav')
    story=reel.DISTRICT/'Source'/'Regia'/'ChapterStory.cpp'
    if story.is_file():
        files.append(story)
    record.update(artist=ARTIST,group=group,shot=SHOT,language=language,audio=report,
                  source_frames=count,files={f.name:reel.digest(f) for f in files})
    return folder,pictures,sound,record


def plate(files):
    digest=sha256()
    for file in files:
        raw=file.read_bytes()
        if not raw.endswith(b'IEND\xaeB\x60\x82'):
            raise ValueError('Truncated image '+file.name)
        with Image.open(BytesIO(raw)) as pic:
            if pic.format!='PNG' or pic.size!=FRAME:
                raise ValueError('Native resolution or format changed in '+file.name)
            pic.verify()
        digest.update(raw)
    return digest.hexdigest()


def sheet(files,record,path):
    # This is a separate inspection artifact. The film has no added graphics.
    choices=[]
    for a,b,label in record['chapters']:
        choices.append((a+min(14,(b-a)//2)+record['source_start'],label))
    for battle in record['battles']:
        points=battle['contacts']
        choices.append((points[len(points)//2],f"Contact · {battle['step']}"))
    choices.sort()
    w,h=512,288
    out=Image.new('RGB',(3*w,math.ceil(len(choices)/3)*(h+32)),(6,19,24))
    paint=ImageDraw.Draw(out)
    font=reel.face(19,560)
    for i,(frame,label) in enumerate(choices):
        x=(i%3)*w
        y=(i//3)*(h+32)
        with Image.open(files[frame]) as image:
            out.paste(image.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y))
        paint.text((x+10,y+h+4),f'{frame:04d}    {label}',font=font,fill='#f8e6c4')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:
        out.save(f,format='PNG')


def keyframes(marks):
    # A six-decimal timestamp can round upward to just after the source
    # frame. Force numbered pictures directly to preserve scene seeking.
    return 'expr:'+'+'.join(f'eq(n,{a})' for a,_,_ in marks)


def encode(folder,pictures,mix,record,meta,output,threads):
    output=output.resolve()
    if output.suffix.lower()!='.mp4' or output.exists() or output.with_suffix('.json').exists():
        raise ValueError('Choose a new MP4 path')
    start,stop=record['source_start'],record['source_end']
    print(f'Checking native 1080p frames {start} through {stop-1}',flush=True)
    record['png_sha256']=plate(pictures[start:stop])
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix='TheBell-',dir=output.parent) as work:
        folder_out=Path(work)
        movie,audio,index=folder_out/'Film.mp4',folder_out/'Stereo.wav',folder_out/'Index.txt'
        with wave.open(str(audio),'wb') as w:
            w.setparams((2,2,RATE,0,'NONE',''))
            w.writeframes(np.rint(mix*32767.).astype('<i2').tobytes())
        index.write_text(meta,encoding='utf-8')
        force=keyframes(record['chapters'])
        print(f'Encoding {(stop-start)/30:.1f}s, {len(record["chapters"])} chapter points',flush=True)
        reel.ffmpeg('-threads',threads,'-framerate',30,'-start_number',start,'-start_number_range',1,
                    '-i',folder/(SHOT+'_%05d.png'),'-i',audio,'-f','ffmetadata','-i',index,
                    '-map','0:v:0','-map','1:a:0','-map_metadata',2,'-map_chapters',2,
                    '-vf',f'trim=end_frame={stop-start},setpts=PTS-STARTPTS,scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p',
                    '-r',30,'-fps_mode','cfr','-video_track_timescale',30000,'-movie_timescale',30000,
                    '-c:v','libx264','-profile:v','high','-level:v','4.1','-preset','veryfast','-crf',16,
                    '-threads',threads,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                    '-force_key_frames',force,'-forced-idr','1','-c:a','aac','-b:a','256k','-ar',RATE,'-ac',2,
                    '-movflags','+faststart',movie)
        record['movie']=verify(movie,record['chapters'],threads)
        raw=subprocess.check_output([reel.tool('ffprobe'),'-v','error','-threads',str(threads),'-skip_frame','nokey',
             '-select_streams','v:0','-show_frames','-show_entries','frame=pts_time','-of','json',str(movie)])
        keys={round(float(frame['pts_time'])*FPS) for frame in json.loads(raw)['frames']}
        if not all(start in keys for start,_,_ in record['chapters']):
            raise ValueError('Missing chapter keyframes')
        record['movie']['chapter_keyframes']=True
        publish(movie,output,record)
    print(output,record['movie'])


def main(argv=None):
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--group',required=True)
    parser.add_argument('--output',type=Path,help='New MP4 and JSON. Omit to inspect timing and sound only.')
    parser.add_argument('--proof',type=Path,help='Separate native-frame inspection sheet (PNG)')
    parser.add_argument('--start',type=int,default=0,help='First retained source frame before the nave')
    parser.add_argument('--hold',type=int,default=330,help='Frames to keep after scene 8. Zero retains the full take.')
    parser.add_argument('--threads',type=int,choices=(1,2),default=2)
    args=parser.parse_args(argv)
    folder,pictures,stereo,record=inputs(args.group)
    end,marks,meta=edit(record,len(pictures),record['language'],args.start,args.hold)
    mix,stats=master(stereo,args.start,end)
    record.update(source_start=args.start,source_end=end,chapters=marks)
    record['audio']['mix']=stats
    print('Native timeline',marks,'\nMix',stats,flush=True)
    if args.proof:
        sheet(pictures,record,args.proof)
    if args.output:
        encode(folder,pictures,mix,record,meta,args.output,args.threads)


if __name__=='__main__':
    try:
        main()
    except (EOFError,OSError,ValueError,subprocess.CalledProcessError,wave.Error) as exc:
        raise SystemExit(str(exc)) from None

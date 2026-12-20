"""Index the native 24-frame Collection turns or make a slower inspection cut.

Both preserve the HUD and avoid synthesizing intermediate poses. A music
source for the study cut is optional. Supply one original stereo 48 kHz
PCM16 composition at 2.4 s per piece. It replaces the room during the
slower edit so the game sounds never drift against the picture.
"""
from argparse import ArgumentParser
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

from yard_collection_review import catalogue, load_take, STEP_PER_ITEM
from yard_hunt_film import ARTIST, arguments, verify
from yard_landfall_film import publish
import yard_reel as reel
from yard_reel_audio import RATE, SPF, rms, source_mix

WIDTH, HEIGHT = 160, 90
HOLD = tuple(20 if i == 0 else 8 if i == 12 else 2 for i in range(24))
NATIVE = tuple(1 for _ in range(STEP_PER_ITEM))
STUDY = tuple(i for i, n in enumerate(HOLD) for _ in range(n))
EXTRA = {'red': ('Healing flask','Frasco de cura'), 'blue': ('Mana flask','Frasco de mana'),
         'green': ('Stamina flask','Frasco de vigor'), 'arrow': ('Arrow','Flecha'), 'bolt': ('Bolt','Virote'),
         'bowcase': ('Quiver','Aljava'), 'boltcase': ('Bolt case','Estojo de virotes')}


def labels(root, ids):
    game = root/'Source'/'Regia'
    kit = (game/'YardKit.cpp').read_text(encoding='utf-8-sig')
    draw = (game/'YardCollectionDraw.cpp').read_text(encoding='utf-8-sig')
    entries = re.findall(r'\b(?:Armor|Weapon)\("([a-z0-9_]+)"[^\n]*?TEXT\("([^"]+)"\),TEXT\("([^"]+)"\)', kit)
    items = {name: (english, portuguese) for name, english, portuguese in entries}
    for key, pair in EXTRA.items():
        if 'TEXT("{}"),TEXT("{}")'.format(*pair) not in draw:
            raise ValueError('Check the collection label for '+key)
        items[key] = pair
    if list(items) != list(ids) or len(items) != len(entries) + len(EXTRA):
        raise ValueError('Review the item order and translations')
    return items


def checks(group):
    folder, ids, meshes, step, size = load_take(reel.DISTRICT,group)
    if size != (1920,1080) or step!=1 or STEP_PER_ITEM != 24:
        raise ValueError('Use a 1920×1080 capture with 24 frames per turn at -Step 1')
    command = reel.DISTRICT/'Checks'/'Yard'/group/'Collection'/'arguments.txt'
    args = arguments(command.read_bytes())
    if args.count('-usefixedtimestep')!=1 or '-yardclean' in args:
        raise ValueError('Keep the native collection HUD and fixed time step')
    names = labels(reel.DISTRICT,ids)
    for record in meshes:
        record['en'],record['pt'] = names[record['name']]
    files=[command,folder/'result.txt',folder/'stamps.tsv']
    digest={p.name:reel.digest(p) for p in files}
    return folder,dict(artist=ARTIST,group=group,shot='Collection',frames=len(ids)*STEP_PER_ITEM,
                       items=meshes,language='pt' if '-yardpt' in args else 'en',files=digest)


def pictures(folder, count):
    digest=sha256()
    expected=np.empty((count,HEIGHT,WIDTH,3),dtype='u1')
    for index in range(count):
        path=folder/f'Collection_{index:05d}.png'
        raw=path.read_bytes()
        if not raw.endswith(b'IEND\xaeB\x60\x82'):
            raise ValueError('Truncated '+path.name)
        digest.update(raw)
        with Image.open(BytesIO(raw)) as img:
            if img.format!='PNG' or img.size!=(1920,1080):
                raise ValueError('Unexpected capture '+path.name)
            expected[index]=np.asarray(img.convert('RGB').reduce(12))
        if index%STEP_PER_ITEM==STEP_PER_ITEM-1:
            sequence=expected[index-STEP_PER_ITEM+1:index+1,12:-12,13:-13]
            if len({p.tobytes() for p in sequence})<12:
                raise ValueError(f'Check turntable motion for item {1+index//STEP_PER_ITEM}')
    return digest.hexdigest(),expected


def headings(report, study):
    pt = report['language']=='pt'
    title = 'Constantinopla 1150 · Coleção' if pt else 'Constantinople 1150 · Collection'
    if study:
        title += ' · Estudo' if pt else ' · Study'
    text = [';FFMETADATA1','title='+title,'artist='+ARTIST,'comment=Unreal Engine · Development build']
    marks = []
    span = len(STUDY) if study else STEP_PER_ITEM
    for i, item in enumerate(report['items']):
        label = f'{i+1:02d} · '+item[report['language']]
        start, end = i*span, (i+1)*span
        marks.append((start,end,label))
        text.extend(['[CHAPTER]','TIMEBASE=1/30',f'START={start}',f'END={end}','title='+label])
    return '\n'.join(text)+'\n',marks


def timing(count):
    # Keep an additional final frame as a timestamp for the fps filter.
    pts = 'floor(N/24)*72+2*mod(N,24)+18*gt(mod(N,24),0)+6*gt(mod(N,24),12)'
    return ("tpad=stop_mode=clone:stop=1,settb=expr=1/30,setpts='"+pts+
            "',fps=fps=30:round=near,trim=end_frame="+str(count*len(STUDY)))


def audio(folder, study, score, count, destination):
    if study:
        if score is None:
            return None,dict(type='silent study')
        with wave.open(str(score),'rb') as track:
            if track.getparams()[:4]!=(2,2,RATE,count*SPF) or len(track.readframes(count*SPF))!=count*SPF*4:
                raise ValueError('Expected a complete stereo 48 kHz PCM16 score at 2.4 s per item')
        return score,dict(type='study score',sha256=reel.digest(score),samples=count*SPF)
    if score is not None:
        raise ValueError('The native cut keeps its recorded sound')
    info={}
    data=source_mix(folder,count,info,menu=True)
    if data is None:
        if 'room_rejected' in info and info['room_rejected']!='Silent or running on a different clock':
            raise ValueError('Corrupted room audio')
        return None,dict(type='no usable native recording')
    info['sha256']=reel.digest(folder/info['native_mix'])
    if data.shape!=(count*SPF,2):
        raise ValueError('Audio length')
    if rms(data)<.003:
        return None,dict(type='silent room',record=info)
    with wave.open(str(destination),'wb') as stream:
        stream.setparams((2,2,RATE,0,'NONE',''))
        stream.writeframes(np.clip(np.rint(data*32768.),-32768,32767).astype('<i2').tobytes())
    return destination,info


def match(movie, expected, study, threads):
    plan=STUDY if study else tuple(range(STEP_PER_ITEM))
    n=len(expected)//STEP_PER_ITEM * len(plan)
    pixels=WIDTH*HEIGHT*3
    cmd=[reel.tool('ffmpeg'),'-hide_banner','-nostdin','-xerror','-v','error','-threads',str(threads),
         '-filter_threads','1','-i',str(movie),'-map','0:v:0','-vf',
         'scale=iw:ih:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,'
         f'format=rgb24,scale={WIDTH}:{HEIGHT}:flags=area',
         '-fps_mode','passthrough','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    error=[]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as reader:
        for i in range(n):
            raw=reader.stdout.read(pixels)
            if len(raw)!=pixels:
                raise ValueError(f'Failed to decode frame {i}')
            image=np.frombuffer(raw,dtype='u1').reshape(HEIGHT,WIDTH,3)
            src=(i//len(plan))*STEP_PER_ITEM+plan[i%len(plan)]
            value=np.abs(image.astype('i2')-expected[src])
            # The dark background is stationary. Inspect edge detail too.
            sensitive=np.max(value[12:-12,13:-13],axis=-1)
            error.append((float(np.mean(value)),float(np.mean(np.partition(sensitive.ravel(),-80)[-80:]))))
        if reader.stdout.read() or reader.wait()!=0:
            raise ValueError('Unexpected output duration')
    mean, edges=np.array(error).T
    if np.max(mean)>5. or np.max(edges)>55.:
        raise ValueError(f'Compare the master against source near {np.argmax(mean)} and {np.argmax(edges)}')
    return dict(decoded=n,mean_error=round(float(np.mean(mean)),3),max_error=round(float(np.max(mean)),3),
                max_detail_error=round(float(np.max(edges)),3))


def silent(movie, marks):
    report=reel.probe(movie,marks[-1][1])
    raw=subprocess.check_output([reel.tool('ffprobe'),'-v','error','-show_chapters','-show_streams','-show_format','-of','json',str(movie)])
    info=json.loads(raw)
    if any(s['codec_type']=='audio' for s in info['streams']) or info['format']['tags']['artist']!=ARTIST:
        raise ValueError('Unexpected sound or missing credits')
    if len(info['chapters'])!=len(marks):
        raise ValueError('Missing chapter')
    for (a,b,label), chapter in zip(marks,info['chapters']):
        if (chapter['tags']['title']!=label or abs(float(chapter['start_time'])-a/30)>.002
                or abs(float(chapter['end_time'])-b/30)>.002):
            raise ValueError('Invalid chapter '+label)
    return dict(**report,sha256=reel.digest(movie))


def keyframes(marks):
    span=marks[0][1]
    if any((start,end)!=(i*span,(i+1)*span) for i,(start,end,_) in enumerate(marks)):
        raise ValueError('The turntable requires fixed chapter lengths')
    return f'expr:gte(n,n_forced*{span})'


def encode(group,output,study=False,score=None,threads=2):
    output=Path(output).resolve()
    if output.suffix.lower()!='.mp4' or output.exists() or output.with_suffix('.json').exists():
        raise ValueError('Choose a new MP4 path')
    folder,record=checks(group)
    print('Checking source turns',flush=True)
    record['png_sha256'],expected=pictures(folder,record['frames'])
    raw,marks=headings(record,study)
    count=marks[-1][1]
    record['chapters']=marks
    record['source_durations']=HOLD if study else NATIVE
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix='Collection-',dir=output.parent) as work:
        stage=Path(work)
        movie,meta=stage/'Collection.mp4',stage/'Index.txt'
        meta.write_text(raw,encoding='utf-8')
        sound,record['audio']=audio(folder,study,score,count,stage/'Room.wav')
        graph='scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p'
        if study:
            graph+=','+timing(len(marks))
        source=['-i',sound] if sound else []
        track=['-map','2:a:0','-c:a','aac','-b:a','256k','-ar',RATE,'-ac',2] if sound else ['-an']
        print(f'Encoding {len(marks)} pieces at {count/30:.1f} seconds',flush=True)
        reel.ffmpeg('-threads',threads,'-framerate',30,'-start_number',0,'-start_number_range',1,
                    '-i',folder/'Collection_%05d.png','-f','ffmetadata','-i',meta,*source,
                    '-map','0:v:0',*track,'-map_metadata',1,'-map_chapters',1,
                    '-vf',graph,'-r',30,'-fps_mode','cfr','-video_track_timescale',30000,'-movie_timescale',30000,
                    '-c:v','libx264','-profile:v','high','-level:v','4.1','-preset','veryfast','-crf',15,
                    '-threads',threads,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                    '-force_key_frames',keyframes(marks),'-forced-idr','1','-movflags','+faststart',movie)
        info=verify(movie,marks,threads) if sound else silent(movie,marks)
        probes=subprocess.check_output([reel.tool('ffprobe'),'-v','error','-threads',str(threads),'-skip_frame','nokey',
             '-select_streams','v:0','-show_frames','-show_entries','frame=pts_time','-of','json',str(movie)])
        frames={round(float(row['pts_time'])*30) for row in json.loads(probes)['frames']}
        if any(start not in frames for start,_,_ in marks):
            raise ValueError('A gear turn is missing its opening keyframe')
        info['chapter_keyframes']=True
        print('Comparing every decoded frame to its native source',flush=True)
        info['pictures']=match(movie,expected,study,threads)
        info['fully_decoded']=True
        record['movie']=info
        publish(movie,output,record)
    print(output,record['movie'])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--group',required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--threads',type=int,choices=(1,2),default=2)
    ap.add_argument('--study',action='store_true')
    ap.add_argument('--score',type=Path)
    args=ap.parse_args()
    try:
        encode(args.group,args.output,args.study,args.score,args.threads)
    except (EOFError,OSError,ValueError,subprocess.CalledProcessError,wave.Error) as exc:
        raise SystemExit(str(exc)) from None

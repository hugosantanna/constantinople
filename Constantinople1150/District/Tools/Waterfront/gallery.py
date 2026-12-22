"""Assemble a self-contained review folder with the original frames from Blender and UE."""
from pathlib import Path
import argparse
import hashlib
import json
import math
from shutil import copyfile, which
import subprocess
import tempfile
from PIL import Image, ImageStat


TOOLS=Path(__file__).resolve().parent
ROOT=TOOLS.parents[1]
ART=ROOT/'Art/Original/Studies/Waterfront'
ANGLES='Front ThreeQuarterLeft ThreeQuarterRight ProfileLeft ProfileRight'.split()
BODY='Front Side Back Stride Sleeve Pouch Boots Forearm Hands Palms'.split()
STILLS='Study Detail Glance Quay Reverse Nape Bust Shoulder SideLight Clay Full Dress Side Back Stitches Belt Hand Boots Step'.split()
ACTOR='Front Quarter Eye Blink Full Stride Return'.split()
ACTOR_BODY='Back Belt Sleeve Hand Footwear BeltStride BackWalk'.split()
STREET='Court Stoa OpenStreet Conversation Waist Standing Milion'.split()
MOVIES='Orbit Costume Idle Walk'.split()


def digest(file):
    result=hashlib.sha256()
    with file.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):
            result.update(block)
    return result.hexdigest()


def read(file):
    return json.loads(file.read_text('utf-8-sig'))


def ensure(condition,message):
    if not condition:
        raise ValueError(message)


def verify_frame(file):
    with Image.open(file) as image:
        ensure(image.format=='PNG' and min(image.size)>=320,file)
        image.load()
        # Some offscreen UE captures store unused alpha. RGB is authoritative.
        ensure(ImageStat.Stat(image.convert('L')).stddev[0]>3.,f'Empty frame {file}')
        return image.size


def check_street(street,log=None):
    result=dict(line.split('=',1) for line in (street/'result.txt').read_text('utf-8-sig').splitlines() if '=' in line)
    ensure(result.get('passed')=='1' and int(result['stops'])==len(STREET),result)
    files=[street/(name+'.png') for name in STREET]
    ensure(len({verify_frame(file) for file in files})==1,'Inconsistent captures')
    ensure(len({digest(file) for file in files})==len(files),'Repeated street frame')
    if log:
        text=log.read_text('utf-8-sig',errors='replace')
        ensure(any('REGIA Waterfront ready ' in line and 'joints=65/65 grooms=8 helmet=off' in line
                   for line in text.splitlines()),'Player replacement was not confirmed')
        for warning in ['REGIA Waterfront failed','REGIA Waterfront missing','Fatal error:','Assertion failed:',
                        'Ensure condition failed:','Unhandled Exception:']:
            ensure(warning not in text,warning)
    print('District walk passed',len(files),'different images',verify_frame(files[0]))


def chase(run,ffmpeg):
    """Encode the live camera without closing the gaps occupied by stop frames."""
    result=run/'result.txt'
    fields=dict(line.split('=',1) for line in result.read_text('utf-8-sig').splitlines() if '=' in line)
    ensure(all(fields.get(key)=='1' for key in ['passed','thirdPerson','visitorRig']),result)
    ensure(int(fields['footfalls'])>0 and float(fields['metres'])>0 and int(fields['chaseFrames'])>0,result)
    frames=sorted((int(p.stem[7:]),p) for p in run.glob('Moving_*.png') if p.stem[7:].isdigit())
    ensure(len(frames)>2 and frames[0][0]==1,'Missing the start of AvatarRun')
    cuts=['ffconcat version 1.0']
    hashes=hashlib.sha256(result.read_bytes())
    for i,(tick,file) in enumerate(frames):
        delta=frames[i+1][0]-tick if i+1<len(frames) else 3
        ensure(delta in (3,6),f'Unexpected gap near {file}')
        hashes.update(f'{tick}/{digest(file)}'.encode())
        cuts.extend([f"file '../{file.name}'",'option framerate 30',f'duration {delta/30.:.9f}'])
    # Concat requires the final file twice for its duration to be honoured.
    cuts.extend(cuts[-3:-1])
    count=frames[-1][0]+2
    poster=min(frames,key=lambda row:abs(row[0]-121))[1]
    width,height=verify_frame(poster)
    movie=run/'Chase.mp4'
    receipt=run/'Chase.json'
    key=hashes.hexdigest()
    if movie.exists() or receipt.exists():
        previous=read(receipt)
        ensure(key==previous['source'] and digest(movie)==previous['video'],'Stale district clip')
        return movie,poster
    encoder=which(str(ffmpeg))
    ensure(encoder,'Cannot locate FFmpeg')
    probe=Path(encoder).with_name('ffprobe'+Path(encoder).suffix)
    ensure(probe.is_file(),probe)
    with tempfile.TemporaryDirectory(dir=run) as tmp:
        folder=Path(tmp)
        listing=folder/'samples.ffconcat'
        listing.write_text('\n'.join(cuts)+'\n',encoding='ascii')
        clip=folder/movie.name
        subprocess.run([encoder,'-v','error','-xerror','-f','concat','-safe','0','-i',str(listing),
                        '-an','-vf','fps=30,format=yuv420p','-frames:v',str(count),
                        '-c:v','libx264','-threads','4','-preset','veryfast','-crf','16',
                        '-movflags','+faststart',str(clip)],check=True)
        stream=json.loads(subprocess.check_output([str(probe),'-v','error','-count_frames',
            '-show_entries','stream=codec_name,width,height,nb_read_frames,r_frame_rate',
            '-of','json',str(clip)]))['streams'][0]
        ensure((stream['codec_name'],stream['r_frame_rate'],stream['width'],stream['height'],
                int(stream['nb_read_frames']))==('h264','30/1',width,height,count),stream)
        clip.rename(movie)
    receipt.write_text(json.dumps(dict(source=key,video=digest(movie),stream=stream,
        samples=len(frames),metres=float(fields['metres'])),indent=2),'utf8')
    return movie,poster


def fitting(scene):
    """Show the rendered views already available, without waiting for a game or movies."""
    paths={}
    refs={}
    for key in ANGLES+STILLS+['Knuckles','Palm','Sleeve']:
        name=key+'.png'
        origins=['Compare'] if key in ANGLES else ['Stills','']
        src=next((scene/sub/name for sub in origins if (scene/sub/name).is_file()),None)
        if not src:
            continue
        verify_frame(src)
        paths[key]=src.relative_to(scene).as_posix()
        if key in ANGLES:
            refs[scene/'References'/name]=ART/name
    ensure(paths,'Render at least one named view before preparing a fitting')
    if any(key in paths for key in STILLS[STILLS.index('Full'):]+['Knuckles','Palm','Sleeve']):
        for key in BODY:
            name=key+'.png'
            refs[scene/'References/Body'/name]=ART/'Body'/name
    for dest,src in refs.items():
        ensure(not dest.exists() or digest(dest)==digest(src),f'Keep existing source study {dest}')
    for dest,src in refs.items():
        if not dest.exists():
            dest.parent.mkdir(exist_ok=True,parents=True)
            copyfile(src,dest)
    page=(TOOLS/'Gallery.html').read_text('utf8')
    page=page.replace('const hasBody=false;','const hasBody=true;')
    page=page.replace('const studyPaths=null;','const studyPaths='+json.dumps(paths)+';')
    (scene/'Fitting.html').write_text(page,encoding='utf8')
    print('Fitting ready',len(paths),'views at',scene/'Fitting.html')


def assemble(scene,actor,street,log,run=None,ffmpeg='ffmpeg'):
    check_street(street,log)
    blend=scene/'Waterfront.blend'
    source=digest(blend)
    report=read(scene/'check.json')
    installation=read(ROOT/'Saved/Waterfront/Resident_1150.json')
    ensure(source==installation['source_sha256'] and installation['saved'],'Stale Unreal import')
    ensure(report['bones']==installation['joints']==65 and len(installation['grooms'])==8,'Rig mismatch')
    poses=read(actor/'poses.json')
    details=bool(set(ACTOR_BODY)&set(poses))
    expected=ACTOR+(ACTOR_BODY if details else [])
    ensure(set(poses)==set(expected) and math.dist(poses['Stride']['hand_l'],poses['Return']['hand_l'])>=3.,
           'Unverified stride')
    copies={scene/'Gallery.html':TOOLS/'Gallery.html'}
    for keys,origin,group in [(ANGLES,ART,'References'),(ANGLES,scene/'Compare','Stills'),
                             (STILLS,scene/'Stills','Stills'),(expected,actor,'UnrealViews'),
                             (STREET,street,'District')]:
        for key in keys:
            name=key+'.png'
            path=origin/name
            verify_frame(path)
            copies[scene/group/name]=path
    body=(scene/'Inputs/body.json').is_file() and 'sections' in read(scene/'Inputs/body.json')
    if body:
        for key in BODY:
            name=key+'.png'
            path=ART/'Body'/name
            verify_frame(path)
            copies[scene/'References/Body'/name]=path
        for name in ('Knuckles.png','Palm.png','Sleeve.png'):
            path=scene/'Stills'/name
            verify_frame(path)
            copies[path]=path
    stride=(scene/'Motion/Run.mp4').is_file()
    for key in MOVIES+(['Run'] if stride else []):
        video=scene/'Motion'/(key+'.mp4')
        metadata=read(video.with_suffix('.json'))
        ensure(metadata['scene']==source and digest(video)==metadata['sha256'],f'Wrong video {key}')
        ensure(metadata['stream']['codec_name']=='h264' and metadata['stream']['r_frame_rate']=='30/1',key)
        if key=='Run':
            ensure(metadata['street']==digest(scene/'Inputs/street.npz'),'Stale street pose data')
        copies[video]=video
    for name in ['Review.cmd','panel.py']:
        copies[scene/name]=scene/name
    if run:
        movie,poster=chase(run,ffmpeg)
        copies[scene/'District/Chase.mp4']=movie
        copies[scene/'District/Chase.png']=poster
    for dest,src in copies.items():
        if src!=dest and dest.exists():
            ensure(digest(src)==digest(dest) or dest.name=='Gallery.html',f'Keep existing review file {dest}')
    hashes={}
    for dest,src in copies.items():
        if src!=dest and (not dest.exists() or dest.name=='Gallery.html'):
            dest.parent.mkdir(parents=True,exist_ok=True)
            if dest.name=='Gallery.html':
                page=src.read_text('utf8')
                if run:
                    page=page.replace('const hasRun=false;','const hasRun=true;')
                if stride:
                    page=page.replace('const hasStride=false;','const hasStride=true;')
                if details:
                    page=page.replace('const actorDetails=false;','const actorDetails=true;')
                if body:
                    page=page.replace('const hasBody=false;','const hasBody=true;')
                dest.write_text(page,encoding='utf8')
            else:
                copyfile(src,dest)
        hashes[dest.relative_to(scene).as_posix()]=digest(dest)
    (scene/'gallery.json').write_text(json.dumps(dict(source_sha256=source,files=hashes),indent=2),'utf8')
    print('Gallery verified',len(hashes),'files at',scene/'Gallery.html')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fitting',action='store_true',help='Make Fitting.html from the available Blender stills')
    parser.add_argument('street',nargs='?',type=Path,help='TravellerStreet directory containing result.txt and screenshots')
    parser.add_argument('--log',type=Path,help='Unreal log from this run, for player binding checks')
    parser.add_argument('--scene',type=Path,help='Folder containing the packed Waterfront.blend')
    parser.add_argument('--actor',type=Path,help='Unreal pose check folder containing poses.json')
    parser.add_argument('--run',type=Path,help='Optional AvatarRun directory with the live Moving_*.png sequence')
    parser.add_argument('--ffmpeg',default='ffmpeg',help='FFmpeg executable with ffprobe alongside it')
    args=parser.parse_args()
    if args.fitting:
        if not args.scene or args.street or args.actor or args.run or args.log:
            parser.error('For a fitting, pass --fitting and --scene alone.')
        fitting(args.scene)
    elif not args.street:
        parser.error('Provide a TravellerStreet folder or use --fitting with --scene.')
    elif args.scene and args.actor:
        assemble(args.scene,args.actor,args.street,args.log,args.run,args.ffmpeg)
    elif args.scene or args.actor or args.run:
        parser.error('Provide both --scene and --actor to build a gallery.')
    else:
        check_street(args.street,args.log)

"""Assemble a self-contained review folder with the original frames from Blender and UE."""
from pathlib import Path
import argparse
import hashlib
import json
import math
from shutil import copyfile
from PIL import Image, ImageStat


TOOLS=Path(__file__).resolve().parent
ROOT=TOOLS.parents[1]
ART=ROOT/'Art/Original/Studies/Waterfront'
ANGLES='Front ThreeQuarterLeft ThreeQuarterRight ProfileLeft ProfileRight'.split()
STILLS='Study Detail Glance Quay Reverse Nape Bust Shoulder SideLight Clay Full Dress Side Back Stitches Belt Hand Boots Step'.split()
ACTOR='Front Quarter Eye Blink Full Stride Return'.split()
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


def assemble(scene,actor,street,log):
    check_street(street,log)
    blend=scene/'Waterfront.blend'
    source=digest(blend)
    report=read(scene/'check.json')
    installation=read(ROOT/'Saved/Waterfront/Resident_1150.json')
    ensure(source==installation['source_sha256'] and installation['saved'],'Stale Unreal import')
    ensure(report['bones']==installation['joints']==65 and len(installation['grooms'])==8,'Rig mismatch')
    poses=read(actor/'poses.json')
    ensure(set(poses)==set(ACTOR) and math.dist(poses['Stride']['hand_l'],poses['Return']['hand_l'])>=3.,
           'Unverified stride')
    copies={scene/'Gallery.html':TOOLS/'Gallery.html'}
    for keys,origin,group in [(ANGLES,ART,'References'),(ANGLES,scene/'Compare','Stills'),
                             (STILLS,scene/'Stills','Stills'),(ACTOR,actor,'UnrealViews'),
                             (STREET,street,'District')]:
        for key in keys:
            name=key+'.png'
            path=origin/name
            verify_frame(path)
            copies[scene/group/name]=path
    for key in MOVIES:
        video=scene/'Motion'/(key+'.mp4')
        metadata=read(video.with_suffix('.json'))
        ensure(metadata['scene']==source and digest(video)==metadata['sha256'],f'Wrong video {key}')
        ensure(metadata['stream']['codec_name']=='h264' and metadata['stream']['r_frame_rate']=='30/1',key)
        copies[video]=video
    for name in ['Review.cmd','panel.py']:
        copies[scene/name]=scene/name
    for dest,src in copies.items():
        if src!=dest and dest.exists():
            ensure(digest(src)==digest(dest) or dest.name=='Gallery.html',f'Keep existing review file {dest}')
    hashes={}
    for dest,src in copies.items():
        if src!=dest and (not dest.exists() or dest.name=='Gallery.html'):
            dest.parent.mkdir(exist_ok=True)
            copyfile(src,dest)
        hashes[dest.relative_to(scene).as_posix()]=digest(dest)
    (scene/'gallery.json').write_text(json.dumps(dict(source_sha256=source,files=hashes),indent=2),'utf8')
    print('Gallery verified',len(hashes),'files at',scene/'Gallery.html')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('street',type=Path,help='TravellerStreet directory containing result.txt and screenshots')
    parser.add_argument('--log',type=Path,help='Unreal log from this run, for player binding checks')
    parser.add_argument('--scene',type=Path,help='Folder containing the packed Waterfront.blend')
    parser.add_argument('--actor',type=Path,help='Unreal pose check folder containing poses.json')
    args=parser.parse_args()
    if args.scene and args.actor:
        assemble(args.scene,args.actor,args.street,args.log)
    elif args.scene or args.actor:
        parser.error('Provide both --scene and --actor to build a gallery.')
    else:
        check_street(args.street,args.log)

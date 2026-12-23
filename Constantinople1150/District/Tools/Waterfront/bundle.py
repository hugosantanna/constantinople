"""Pack a verified dressed Waterfront study and its Unreal source assets for local review."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import json

from gallery import ART, ROOT, TOOLS, MOVIES, digest, ensure, read


def collect(scene,windows,run):
    blend=scene/'Waterfront.blend'
    hand=read(scene/'Unreal/handoff.json')
    book=read(scene/'gallery.json')
    street=read(scene/'Street/motion.json')
    installation=ROOT/'Saved/Waterfront/Resident_1150.json'
    actor=read(installation)
    build=windows/'RegiaBuild.json'
    game=read(build)
    source=digest(blend)
    ensure(actor['saved'] and source==hand['source_sha256']==book['source_sha256']==actor['source_sha256'],
           'The scene, export, installed actor and gallery must match')
    ensure(street['source_sha256']==source and street['street']==digest(scene/'Inputs/street.npz'),
           'Stale fitted motion')
    ensure(set(street['sha256'])=={'StreetIdle.fbx','StreetWalk.fbx','StreetJog.fbx','StreetRun.fbx'},
           'Missing game loops')
    ensure(game['shipping_sha256']==digest(windows/'Regia/Binaries/Win64/Regia-Win64-Shipping.exe'),
           'Executable does not match its build stamp')
    files={}

    def add(name,path,expected=None):
        ensure(name not in files and path.is_file() and name and not name.startswith('/') and
               '\\' not in name and ':' not in name and '..' not in Path(name).parts,name)
        value=digest(path)
        if expected is not None:
            ensure(value==expected,'Changed file '+name)
        files[name]=(path,value)

    for directory,hashes in [('',book['files']),('Unreal/',hand['sha256']),('Street/',street['sha256'])]:
        root=(scene/directory).resolve()
        for name,value in hashes.items():
            path=(root/name).resolve(strict=True)
            ensure(path.is_relative_to(root) and path.relative_to(root).as_posix()==name,name)
            add(directory+name,path,value)

    add('Waterfront.blend',blend,source)
    for name in ('gallery.json','Unreal/handoff.json','check.json','Inputs/body.json','Inputs/body.npz',
                 'Street/motion.json','Inputs/street.npz','Inputs/tracks.npz',
                 'Inputs/hand-bake.json','Inputs/fabric-bake.json'):
        add(name,scene/name)
    if (scene/'identity.json').is_file():
        ensure(read(scene/'identity.json')['source']==source,'Stale portrait comparison')
        add('identity.json',scene/'identity.json')
    for take in MOVIES+['Run']:
        path=scene/'Motion'/(take+'.json')
        clip=read(path)
        ensure(clip['scene']==source and clip['sha256']==files['Motion/'+take+'.mp4'][1],take)
        add('Motion/'+path.name,path)
    if 'District/Chase.mp4' in files:
        ensure(run is not None,'Provide --run with the AvatarRun receipt')
        ensure(read(run/'Chase.json')['video']==files['District/Chase.mp4'][1],'Wrong run')
        add('District/Chase.json',run/'Chase.json')
        stats=dict(line.split('=',1) for line in (run/'result.txt').read_text('utf8').splitlines() if '=' in line)
        ensure(stats.get('passed')=='1' and stats.get('thirdPerson')=='1','Failed street playtest')
        with (run/'Waterfront.csv').open(encoding='utf8') as stream:
            ensure(sum(1 for _ in stream)==int(stats['chaseFrames'])+1,'Motion trace is incomplete')
        add('District/Waterfront.csv',run/'Waterfront.csv')
        add('District/result.txt',run/'result.txt')
    for name in ('Review.cmd','panel.py'):
        ensure(files[name][1]==digest(TOOLS/name),name+' has changed')
    for name in ('handoff.py','studio.py','tour.py','check.py','check_identity.py','check_layers.py',
                 'check_fit.py','check_driver.py','fitting_poses.py','street_motion.py',
                 'street_export.py','check_street_fbx.py'):
        add(name,TOOLS/name)
    for name in ('unreal_import.py','unreal_view.py'):
        add('Unreal/'+name,TOOLS/name)
    add('WaterfrontHem.h',ROOT/'Source/Regia/WaterfrontHem.h')
    add('Unreal/Install.json',installation)
    add('District/RegiaBuild.json',build)
    add('References/Body/Prompt.md',ART/'Body/Prompt.md')
    add('References/Prompt.md',ART/'Prompt.md')
    add('References/Body/source.json',ROOT/'Art/PublicDomain/Body/source.json')
    add('Workflow.md',TOOLS/'README.md')
    add('SKILL.md',ROOT.parent.parent/'.agents/skills/regia-character/SKILL.md')
    return files,game['git_commit']


def bundle(scene,windows,output,run=None):
    files,revision=collect(scene,windows,run)
    intro=f"""Constantinople 1150   /   Waterfront resident   /   Development
Regia revision {revision}

Extract the whole folder. Open Gallery.html locally. In Body, switch between
the reference, a paired comparison and the model. Zoom and drag to inspect
the cut and the hands. Likeness has a portrait wipe. Motion contains silent
Blender renders. Unreal and District show captures from the engine.

See Contents.json for a SHA-256 list. On Windows, install Blender 5.3 and
open Review.cmd. Elsewhere open Waterfront.blend and run panel.py. Press N
in the 3D view. On the Portrait tab select Full, Side or Back. Under Game
motion choose Idle, Walk, Jog or Run. Space plays the loop. Save edits to a
new file. Keep Inputs beside it.
The ten face sliders preview changes. A lasting change to identity requires
a rest edit, rebake, export and import in the project.

The Unreal directory contains the skeletal FBX, three takes, eight Alembic
grooms and the material inputs. Street contains four extra in-place FBXs.
Leave REGIA_WATERFRONT unset so that Unreal/unreal_import.py reads the
local files. Set REGIA_STREET_TAKES=1 for the extra clips. Choose an unused
REGIA_PASS. The default is an in-memory check. Set REGIA_INSTALL=1 to save in
that fresh location. The playable game is distributed separately. The game
drives its own movement at runtime. The clips are for reuse and comparison.
Workflow.md and SKILL.md refer to paths in the project checkout.

This fictional adult uses synthetic study images. See References for the
original prompts, period evidence, interpretation and CC0 body data credit.
"""
    manifest={name:value for name,(_,value) in files.items()}
    manifest['Start here.txt']=sha256(intro.encode('utf8')).hexdigest()
    with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=3) as archive:
        archive.writestr('Waterfront/Start here.txt',intro.encode('utf8'))
        archive.writestr('Waterfront/Contents.json',json.dumps(manifest,indent=2,sort_keys=True))
        for name,(path,_) in sorted(files.items()):
            kind=ZIP_STORED if path.suffix.lower() in ('.mp4','.png','.blend') else ZIP_DEFLATED
            archive.write(path,'Waterfront/'+name,compress_type=kind)
    with ZipFile(output) as archive:
        ensure(len(archive.namelist())==len(manifest)+1,'Unexpected archive file count')
        ensure(json.loads(archive.read('Waterfront/Contents.json'))==manifest,'Wrong manifest')
        for name,value in manifest.items():
            result=sha256()
            with archive.open('Waterfront/'+name) as stream:
                for chunk in iter(lambda:stream.read(1024*1024),b''):
                    result.update(chunk)
            ensure(value==result.hexdigest(),name)
    print('Verified',len(manifest)+1,'files',round(output.stat().st_size/2**20,2),'MiB',digest(output))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('scene',type=Path,help='Assembled study directory with gallery.json')
    parser.add_argument('windows',type=Path,help='Tested package Windows directory')
    parser.add_argument('output',type=Path,help='New ZIP file')
    parser.add_argument('--run',type=Path,help='AvatarRun directory for a gallery with a market run')
    bundle(**vars(parser.parse_args()))

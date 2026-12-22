"""Render the actual packed study. No reference planes, camera warps or image interpolation."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import cycles,orient,surface
import panel

SHOTS=('Orbit','Costume','Idle','Walk','Run')


def aim(camera,pivot,distance,degrees,tilt):
    yaw=math.radians(degrees)
    pitch=math.radians(tilt)
    axis=Vector((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    camera.location=Vector(pivot)+axis*distance
    orient(camera,pivot)


def pose(scene,cam,shot,i,count,ranges):
    u=i/count
    if shot in ('Idle','Walk'):
        first,last=ranges[shot]
        f=first+2*i
        assert f<=last
        scene.frame_set(f)
        if shot=='Walk':
            aim(cam,(0.,.023,.894),5.92,47.,2.4)
        else:
            aim(cam,(0.,.062,1.585),1.285,-12.,1.7)
    elif shot=='Run':
        # Each game key gets one display frame for a slow view of the stride.
        first,last=ranges['Street run']
        at=first+u*(last+1-first)
        scene.frame_set(int(at),subframe=at-int(at))
        aim(cam,(0.,.047,.893),6.14,68.,2.)
    elif shot=='Orbit':
        aim(cam,(0.,.057,1.607),1.121,360.*u,2.6+3.2*math.sin(math.tau*u))
    elif shot=='Costume':
        aim(cam,(0.,.031,.888),5.79,360.*u,2.8)


def encode(folder,output,ffmpeg,repeat):
    exe=shutil.which(ffmpeg)
    if exe is None:
        raise RuntimeError('Could not find ffmpeg')
    args=[exe,'-v','error','-n','-framerate','30','-stream_loop',str(repeat-1),
          '-i',str(folder/'%04d.png'),'-an','-vf','scale=out_color_matrix=bt709:out_range=tv',
          '-c:v','libx264','-preset','medium','-threads','5','-crf','15',
          '-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709',
          '-colorspace','bt709','-movflags','+faststart',str(output)]
    subprocess.run(args,check=True)
    probe=Path(exe).with_name('ffprobe'+Path(exe).suffix)
    result=json.loads(subprocess.check_output([str(probe),'-v','error','-count_frames',
        '-show_entries','stream=codec_name,width,height,nb_read_frames,r_frame_rate,pix_fmt,duration',
        '-of','json',str(output)]))
    stream=result['streams'][0]
    assert int(stream['nb_read_frames'])==len(list(folder.glob('*.png')))*repeat
    assert stream['r_frame_rate']=='30/1' and stream['codec_name']=='h264'
    return stream


def dolly(scene):
    cam=bpy.data.objects.new('Review dolly',bpy.data.cameras.new('Portrait lens'))
    cam.data.lens=105.
    cam.data.sensor_fit='VERTICAL'
    cam.data.sensor_height=36.
    cam.data.clip_start=.012
    scene.collection.objects.link(cam)
    return cam


def still(scene,name,opt,ranges,path):
    scene.frame_set(opt.frame)
    panel.camera_pose(name)
    if name in ('Step','Boots'):
        camera=dolly(scene)
        if name=='Boots':
            aim(camera,(0.,.065,.203),1.96,31.,8.)
        else:
            pose(scene,camera,'Walk',3,32,ranges)
    else:
        camera=bpy.data.objects[{'SideLight':'ThreeQuarterLeft','Clay':'ThreeQuarterRight'}.get(name,name)]
    if camera.type!='CAMERA':
        raise ValueError(f'{name} is not a camera')
    scene.camera=camera
    panel.light(scene,'Evening' if opt.side or name=='SideLight' else 'Photo' if opt.photo else 'Window')
    previous=[]
    hidden=[]
    powers=[]
    try:
        if name=='Boots':
            for lamp in ('Cloth key','Cloth back'):
                light=bpy.data.objects[lamp].data
                powers.append((light,light.energy))
                light.energy*=2.25
        if name=='Clay':
            clay=surface('Clay study',(.31,.262,.225),.67)
            for obj in scene.objects:
                if obj.type=='CURVES' or obj.name.startswith(('Cornea','Lash roots')):
                    hidden.append((obj,obj.hide_render))
                    obj.hide_render=True
                elif obj.type=='MESH' and not obj.name.startswith('Window pane'):
                    for slot in obj.material_slots:
                        previous.append((slot,slot.material))
                        slot.material=clay
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
    finally:
        for slot,material in previous:
            slot.material=material
        for obj,state in hidden:
            obj.hide_render=state
        for lamp,power in powers:
            lamp.energy=power


def movie(scene,folder,opt,ranges):
    cam=dolly(scene)
    scene.camera=cam
    inputs=Path(bpy.data.filepath).parent/'Inputs'
    if 'Run' in opt.shots:
        panel.street_takes(scene,inputs)
        ranges=json.loads(scene['ranges'])
        if 'Street run' not in ranges:
            raise ValueError('Prepare Inputs/street.npz for the game run')
    for shot in opt.shots:
        count={'Orbit':opt.turn,'Costume':opt.turn,'Run':48}.get(shot)
        if not count:
            start,end=ranges[shot]
            count=(end+1-start)//2
        scene.frame_set(1)
        target=folder/shot
        target.mkdir(exist_ok=True)
        info=dict(scene=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
                  samples=opt.samples,size=opt.size,raw=opt.raw,frames=count,take=shot,
                  blender=bpy.app.version_string,recipe=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
        if shot=='Run':
            info['street']=hashlib.sha256((inputs/'street.npz').read_bytes()).hexdigest()
        stamp=target/'frames.json'
        if stamp.exists() and json.loads(stamp.read_text('utf8'))!=info:
            raise ValueError('Choose a fresh folder for a changed render')
        stamp.write_text(json.dumps(info,indent=2),'utf8')
        for i in opt.frames or range(count):
            assert 0<=i<count,(shot,i)
            frame=target/f'{i:04d}.png'
            if frame.exists():
                with frame.open('rb') as data:
                    data.seek(-8,2)
                    if data.read(4)==b'IEND':
                        continue
            pose(scene,cam,shot,i,count,ranges)
            scene.render.filepath=str(frame)
            bpy.ops.render.render(write_still=True)
        if opt.frames or not opt.ffmpeg:
            continue
        output=folder/(shot+'.mp4')
        if not output.exists():
            result=encode(target,output,opt.ffmpeg,4 if shot=='Walk' else 3 if shot=='Run' else 1)
            info.update(stream=result,sha256=hashlib.sha256(output.read_bytes()).hexdigest())
            (folder/(shot+'.json')).write_text(json.dumps(info,indent=2),'utf8')
            print('STUDY MOVIE',shot,result,flush=True)


def render(opt):
    if not bpy.app.background or not bpy.data.filepath:
        raise RuntimeError('Use a fresh background Blender with the packed portrait')
    if opt.size%8 or opt.size<128 or opt.turn<8:
        raise ValueError('Use a height divisible by 8 and at least 8 orbit frames')
    scene=bpy.context.scene
    scene.use_preview_range=False
    scene.frame_set(1)
    cycles(scene,opt.samples,opt.device)
    scene.cycles.use_denoising=not opt.raw
    scene.render.use_persistent_data=True
    scene.render.resolution_y=opt.size
    scene.render.resolution_x=opt.size*3//4
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.compression=15
    folder=Path(bpy.data.filepath).parent
    if opt.folder:
        if not opt.folder.replace('_','').isalnum():
            raise ValueError('Expected a folder name')
        folder/=opt.folder
    folder.mkdir(exist_ok=True)
    panel.light(scene,'Evening' if opt.side else 'Window')
    ranges=json.loads(scene['ranges'])
    if opt.views:
        for name in opt.views:
            out=folder/(name+'.png')
            if out.exists():
                raise FileExistsError(out)
            still(scene,name,opt,ranges,out)
    if opt.shots:
        panel.camera_pose('Full')
        panel.light(scene,'Window')
        movie(scene,folder,opt,ranges)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder',default='Motion')
    p.add_argument('--size',type=int,default=1024)
    p.add_argument('--samples',type=int,default=24)
    p.add_argument('--device',default='OPTIX')
    p.add_argument('--raw',action='store_true')
    p.add_argument('--side',action='store_true')
    p.add_argument('--photo',action='store_true')
    p.add_argument('--views',nargs='+')
    p.add_argument('--frame',type=int,default=1)
    p.add_argument('--shots',nargs='+',choices=SHOTS)
    p.add_argument('--frames',type=int,nargs='+')
    p.add_argument('--turn',type=int,default=240)
    p.add_argument('--ffmpeg')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not (args.views or args.shots):
        p.error('Choose some --views or --shots')
    render(args)

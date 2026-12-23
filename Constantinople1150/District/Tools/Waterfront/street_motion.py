"""Replay the traveller's shipping gait with the actual C++ clothing controls."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
from shutil import which
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.spatial.transform import Rotation

from check_driver import driver

HERE=Path(__file__).resolve().parent
HEADER=HERE.parents[1]/'Source/Regia/WaterfrontHem.h'
if (HERE/'WaterfrontHem.h').is_file():
    HEADER=HERE/'WaterfrontHem.h'

PROBE=r'''
#include "WaterfrontHem.h"
#include <iostream>
#include <iomanip>
int main()
{
    using namespace WaterfrontHem;
    std::cout<<std::setprecision(16);
    double W,X,Y,Z,A,B,WX,WY;
    while(std::cin>>W>>WX>>WY>>X>>Y>>Z>>A>>B)
    {
        const auto L=Measure(X,Y,Z,A,B,1.);
        if(!(std::cin>>X>>Y>>Z>>A>>B))return 1;
        const auto R=Measure(X,Y,Z,A,B,-1.);
        const auto Guide=ClearPouch(WX,WY,W);
        std::cout<<Weight(W)<<' '<<Guide.Forward<<' '<<Guide.Out;
        for(int I=0;I<8;++I)
        {
            const auto F=Fit(I,L,R);
            std::cout<<' '<<F.Pitch<<' '<<F.Tilt<<' '<<F.X<<' '<<F.Y<<' '<<F.Z;
        }
        std::cout<<'\n';
    }
    return std::cin.eof()?0:1;
}
'''


def solve(measures):
    with TemporaryDirectory() as folder:
        root=Path(folder).resolve()
        source=root/'hem.cpp'
        source.write_text(PROBE,encoding='ascii')
        exe=root/'hem.exe'
        cpp=which('g++') or which('clang++')
        if cpp:
            cmd=[cpp,'-std=c++17','-Wall','-Wextra','-Werror','-I',str(HEADER.parent),str(source),'-o',str(exe)]
        elif which('cl'):
            cmd=['cl','/nologo','/std:c++17','/W4','/WX','/I'+str(HEADER.parent),str(source),'/Fe:'+str(exe)]
        else:
            raise RuntimeError('Use a C++17 compiler or a Visual Studio developer prompt')
        subprocess.run(cmd,cwd=root,timeout=90,check=True)
        stream=io.StringIO()
        np.savetxt(stream,measures,fmt='%.15g')
        result=subprocess.run([str(exe)],cwd=root,input=stream.getvalue(),capture_output=True,
                              text=True,timeout=45,check=True)
        return np.loadtxt(io.StringIO(result.stdout),ndmin=2)


def blend(a,b,w):
    # FTransform::BlendWith takes the short quaternion arc and normalises.
    q=np.where(np.sum(a[...,:4]*b[...,:4],axis=-1,keepdims=True)<0,-b[...,:4],b[...,:4])
    out=a*(1-w)+b*w
    out[...,:4]=a[...,:4]*(1-w)+q*w
    out[...,:4]/=np.linalg.norm(out[...,:4],axis=-1,keepdims=True)
    return out


def project_tracks():
    sys.path.insert(0,str(HERE.parent))
    import bakers
    from portrait_study import clips
    outfit=bakers.outfit('Wayfarer')
    tracks={}
    for name,count,_,fn in clips(outfit):
        if name in ('Idle','Walk','Run'):
            tracks[name]=np.stack([fn(i/count).local()[:65] for i in range(count)])
    return list(outfit.rig.names[:65]),tracks


def cases(tracks):
    idle,walk,run=(tracks[k].astype(float) for k in ('Idle','Walk','Run'))
    if len(walk)!=48 or walk.shape!=run.shape or len(idle)!=105:
        raise ValueError('Review updated district key counts before using these tests')
    def half(q):
        return blend(q,np.roll(q,-1,axis=0),.5)
    yield 'Walk',walk,1.
    yield 'Run',run,1.
    yield 'Idle',idle,0.
    yield 'HalfWalk',half(walk),1.
    yield 'HalfRun',half(run),1.
    for percent in (25,50,75):
        yield 'Pace'+str(percent),blend(walk,run,percent/100.),1.
    rest=idle[np.arange(len(walk))*17%len(idle)]
    for key,track in [('Walk',walk),('Run',run)]:
        for percent in (8,16,25,50,75):
            weight=percent/100.
            yield 'Start'+key+str(percent),blend(rest,track,weight),weight


def drape(names,poses,weights):
    def leg(side):
        j,k,f=[names.index(part+'_'+side) for part in ('thigh','calf','foot')]
        upper=Rotation.from_quat(poses[:,j,:4])
        lower=upper*Rotation.from_quat(poses[:,k,:4])
        return np.column_stack([upper.apply(poses[:,k,4:]),-lower.apply(poses[:,f,4:])[:,1:]])
    # Follow the native right arm to the wrist in the pelvis frame.
    parent=Rotation.identity(len(poses))
    point=np.zeros((len(poses),3))
    for name in ('spine_01','spine_02','spine_03','clavicle_r','upperarm_r','lowerarm_r','hand_r'):
        j=names.index(name)
        if name=='upperarm_r':
            shoulder=parent
            arm=j
        point+=parent.apply(poses[:,j,4:])
        parent=parent*Rotation.from_quat(poses[:,j,:4])
    values=solve(np.column_stack([weights,point[:,:2],leg('l'),leg('r')]))
    if values.shape!=(len(poses),43) or not np.isfinite(values).all():
        raise ValueError('Invalid solver output')
    amount=values[:,:1,None]
    folds=values[:,3:].reshape(-1,8,5)
    index=[names.index('fold_'+str(i)) for i in range(8)]
    driven=poses[:,index].copy()
    driven[:,:,:4]=Rotation.from_euler('XY',folds[:,:,:2].reshape(-1,2)).as_quat().reshape(-1,8,4)
    driven[:,:,4:]+=folds[:,:,2:]
    output=poses.copy()
    output[:,index]=blend(poses[:,index],driven,amount)
    guide=Rotation.from_euler('XY',values[:,1:3])
    output[:,arm,:4]=(shoulder.inv()*guide*shoulder*Rotation.from_quat(poses[:,arm,:4])).as_quat()
    return output


def mirror(source,target,poses):
    # FName is case-insensitive. A cook can spell "pelvis" as "Pelvis".
    source=[n.casefold() for n in source]
    if len(source)!=65 or len(set(source))!=65 or set(source)!={n.casefold() for n in target}:
        raise ValueError('Unexpected character rig')
    if poses.shape[1:]!=(65,7) or not len(poses) or not np.isfinite(poses).all():
        raise ValueError('Invalid pose data')
    np.testing.assert_allclose(np.linalg.norm(poses[:,:,:4],axis=2),1,atol=1e-4)
    index=[source.index(driver(n).casefold()) for n in target]
    return (poses[:,index]*[1,-1,-1,1,-1,1,1]).astype('f')


def captured(file):
    with file.open(encoding='utf8') as stream:
        labels=stream.readline().rstrip().split(',')
        if labels[:2]!=['seconds','walking'] or len(labels)!=67:
            raise ValueError('Use the Waterfront.csv from a dressed AvatarRun')
        rows=np.loadtxt((line.replace(',',' ') for line in stream),ndmin=2)
    if rows.shape[1]!=457 or np.any(np.diff(rows[:,0])<0) or not np.isfinite(rows).all():
        raise ValueError('Invalid game trace')
    if rows[:,1].max()<.95 or len(rows)<96 or rows[-1,0]-rows[0,0]<54.:
        raise ValueError('Expected a complete AvatarRun including full strides')
    print(len(rows),'game poses, %.2f seconds'%(rows[-1,0]-rows[0,0]))
    return labels[2:],rows[:,2:].reshape(-1,65,7)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs',type=Path)
    parser.add_argument('output',type=Path)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--capture',type=Path,help='Waterfront.csv from a rendered AvatarRun')
    group.add_argument('--tracks',type=Path,help='Use the original small key set from an earlier bake')
    parser.add_argument('--save-tracks',type=Path)
    parser.add_argument('--unfitted',action='store_true',help='Negative control without costume corrections')
    opt=parser.parse_args()
    if opt.capture and (opt.unfitted or opt.save_tracks):
        parser.error('Captured joints are already fitted')
    for path in (opt.output,opt.save_tracks):
        if path is not None and (path.suffix!='.npz' or path.exists()):
            parser.error('Choose a new .npz output for '+str(path))
    if opt.save_tracks and opt.save_tracks.resolve()==opt.output.resolve():
        parser.error('Use separate source and test files')
    target=json.loads((opt.inputs/'body.json').read_text('utf8'))['bones']
    if opt.capture:
        names,poses=captured(opt.capture)
        out={'AvatarRun':mirror(names,target,poses)}
    else:
        if opt.tracks:
            with np.load(opt.tracks) as data:
                names=data['bones'].tolist()
                tracks={k:data[k] for k in ('Idle','Walk','Run')}
        else:
            names,tracks=project_tracks()
        if opt.save_tracks:
            np.savez_compressed(opt.save_tracks,bones=names,**tracks)
        tests=list(cases(tracks))
        if opt.unfitted:
            tests=tests[:2]
        samples=np.concatenate([q for _,q,_ in tests])
        if not opt.unfitted:
            weights=np.concatenate([np.full(len(q),w) for _,q,w in tests])
            samples=drape(names,samples,weights)
            print('Fitting source SHA256',sha256(HEADER.read_bytes()).hexdigest())
        result=mirror(names,target,samples)
        parts=np.split(result,np.cumsum([len(q) for _,q,_ in tests])[:-1])
        out={name:part for (name,_,_),part in zip(tests,parts)}
    np.savez_compressed(opt.output,**out)
    print('Prepared',sum(len(q) for q in out.values()),'poses in',opt.output)


if __name__=='__main__':
    main()

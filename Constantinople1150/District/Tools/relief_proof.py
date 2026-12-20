"""Trace the real campaign meshes at a fixed scale without opening Unreal.

For comparing the chased dies at different light angles only. Orthographic
camera, neutral environment and one oblique key. The Unreal walks remain
the reference for actual exposure, streaming, silhouettes and navigation.
"""
from functools import lru_cache
import json

from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import numpy as np
import cv2

from campaign import DEST, SOURCE
from campaign_mesh import load
from stonework import TEXTURES, OUT
from transfer import writeimage


def unit(x):
    return x/np.maximum(1.e-9,np.linalg.norm(x,axis=-1,keepdims=True))


def dot(a,b):return np.sum(a*b,axis=-1,keepdims=True)


@lru_cache(maxsize=21)
def texture(key):
    a=cv2.imread(str(TEXTURES/(key+'.png')),cv2.IMREAD_COLOR)
    if a is None:raise ValueError(key)
    return np.ascontiguousarray(a[:,:,::-1])


def sample(name,t):
    if len(t)>=32000:
        return np.vstack([sample(name,t[i:i+24000]) for i in range(0,len(t),24000)])
    a=texture(name)
    # Only UV0 is used for these solid metal materials.
    u,v=(t%1.*np.array(a.shape[1::-1],'f')-.5).T
    return cv2.remap(a,u[:,None],v[:,None],cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_WRAP)[:,0,:].astype('f')/255.


def paint(scene,xyz,view,light,normal,base,r,metal,ao):
    nl=dot(normal,light).clip(0,1)
    nv=dot(normal,view).clip(.001,1)
    h=unit(view+light)
    nh=dot(normal,h).clip(0,1)
    hit=scene.run((xyz+view*.00033).astype('f'),
                  np.tile(light,(len(xyz),1)),output=True)
    visible=(hit['geomID'][:,None]<0)
    # A compact GGX reference. It resolves the difference between actual
    # light-catching relief, dark colour alone and shiny unworked metal.
    r=r.clip(.13,.97)
    a2=r**4
    d=a2/(np.pi*(nh*nh*(a2-1.)+1.)**2)
    k=(r+1.)**2/8.
    v=.25/((nv*(1.-k)+k)*(nl*(1.-k)+k))
    f0=.04*(1.-metal)+base*metal
    f=f0+(1.-f0)*(1.-max(0.,h@view))**5
    diff=base*(1.-metal)
    sky=normal[:,2:3]*.5+.5
    ground=np.array([.27,.24,.21],'f')
    dome=np.array([.77,.83,1.],'f')
    env=.58*(ground+(dome-ground)*sky)
    reflection=2*nv*normal-view
    upper=reflection[:,2:3]*.5+.5
    softbox=np.exp(-((upper-.798)/(.129+.16*r))**2)
    reflected=(.54*ground+.54*(dome-ground)*upper+.98*softbox)*(1.-.47*r)
    indirect=(diff*env+reflected*f0)*ao
    direct=(diff/np.pi+d*v*f)*nl*visible
    return indirect+direct*np.array([5.18,4.77,4.39],'f')


def render(world,name,focus,eye,span,w,h,sun=(-.79,.36,.51)):
    meta=world['meshes'][name]
    v,f=load((DEST if name.startswith('FH_') else SOURCE)/(name+'.regia'))
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,v['pos'].copy(),f[:,:3].copy())
    normal=unit(np.array(eye,'f'))
    right=unit(np.cross(normal,np.array([0.,0.,1.],'f')))
    up=np.cross(right,normal)
    light=unit(right*sun[0]+normal*sun[1]+up*sun[2])
    centre=np.array(focus,'f')+normal*2.
    image=np.empty((h,w,3),'f')
    image[:]=[.019,.026,.034]
    slots=[world.get('surfaceOverrides',{}).get(name,{}).get(m,m) for m in meta['materials']]
    for first in range(0,h,96):
        block=image[first:first+96]
        y,x=np.indices(block.shape[:2],dtype='f').reshape(2,-1)
        pos=(centre+(x[:,None]+.5-w*.5)*right*(span/w)
             +(h*.5-first-y[:,None]-.5)*up*(span/w))
        hit=scene.run(pos,np.tile(-normal,(len(pos),1)),output=True)
        render=np.flatnonzero(hit['geomID']>=0)
        mats=f[hit['primID'][render],3]
        for slot in np.unique(mats):
            idx=render[mats==slot]
            recipe=world['materials'][slots[slot]]
            tri=v[f[hit['primID'][idx],:3]]
            a,b=hit['u'][idx],hit['v'][idx]
            bary=np.column_stack([1.-a-b,a,b])
            def point(field):return (tri[field]*bary[...,None]).sum(axis=1)
            p=point('pos')
            t=point('uv')
            n=unit(point('normal'))
            rgba=point('rgba')[:,:3]/255.
            base=rgba*np.array(recipe['color'],'f')
            if 'colorMap' in recipe:
                base*=sample(recipe['colorMap'],t)**2.2
            if 'armMap' in recipe:
                ao,r,metal=np.split(sample(recipe['armMap'],t),3,axis=1)
            else:
                ao=r=metal=np.ones((len(idx),1),'f')
            if 'normalMap' in recipe:
                e1,e2=np.moveaxis(tri['pos'][:,1:]-tri['pos'][:,0:1],1,0)
                s1,s2=np.moveaxis(tri['uv'][:,1:]-tri['uv'][:,0:1],1,0)
                det=np.sign(s1[:,0]*s2[:,1]-s1[:,1]*s2[:,0])[:,None]
                tu=(e1*s2[:,1:]-e2*s1[:,1:])*det
                tv=(e2*s1[:,:1]-e1*s2[:,:1])*det
                tangent=unit(tu-n*dot(n,tu))
                ortho=np.cross(n,tangent)
                down=ortho*np.sign(dot(tv,ortho))
                a,b,c=np.split(2.*sample(recipe['normalMap'],t)-1.,3,axis=1)
                n=unit(tangent*a+down*b+n*c)
            block.reshape(-1,3)[idx]=paint(scene,p,normal,light,n,base,
                       r*recipe['rough'],metal*recipe['metal'],ao)
    # Smooth highlight rolloff to show relief on the bright side.
    image=image*(1.89*image+.1)/(image*(1.92*image+.61)+.11)
    return np.uint8(np.clip(image,0,1)**(1/2.2)*255+.5)


def write(name,rgb):
    path=OUT/'Campaign'/(name+'.png')
    writeimage(path,rgb)
    print(path)


def church(world):
    leaves=['FH_WestBeautiful16530'+side for side in 'LR']
    shots=[]
    for sign,name in zip((-1,1),leaves):
        tile=render(world,name,(.8265,0.,2.4305),(0.,sign,0.),1.81,512,1420)
        shots.append(tile)
    write('Vestibule',np.hstack(shots))
    shots=[render(world,leaves[0],(.8265,0,1.23),(0.,-1.,0.),1.565,712,800,
                  sun=(x,.34,.27)) for x in (-.85,.85)]
    write('InlayLight',np.hstack(shots))


if __name__=='__main__':
    cv2.setNumThreads(2)
    church(json.loads((DEST/'world.json').read_text('utf8')))

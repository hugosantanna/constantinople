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
from justinian_rider import CAST, SOCKET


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


def render(world,name,focus,eye,span,w,h,sun=(-.79,.36,.51),distance=2.):
    vertices=[]
    indices=[]
    slots=[]
    for model in ([name] if isinstance(name,str) else name):
        meta=world['meshes'][model]
        v,f=load((DEST if model.startswith('FH_') else SOURCE)/(model+'.regia'))
        f[:,:3]+=sum(map(len,vertices))
        f[:,3]+=len(slots)
        slots.extend(world.get('surfaceOverrides',{}).get(model,{}).get(m,m) for m in meta['materials'])
        vertices.append(v)
        indices.append(f)
    v,f=np.concatenate(vertices),np.concatenate(indices)
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,v['pos'].copy(),f[:,:3].copy())
    normal=unit(np.array(eye,'f'))
    right=unit(np.cross(normal,np.array([0.,0.,1.],'f')))
    up=np.cross(right,normal)
    light=unit(right*sun[0]+normal*sun[1]+up*sun[2])
    centre=np.array(focus,'f')+normal*distance
    image=np.empty((h,w,3),'f')
    image[:]=[.019,.026,.034]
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
            if recipe.get('castPatina'):
                crust=point('rgba')[:,3:4]/255.
                r=1.+crust*(.48/recipe['rough'])
                metal=1.-crust*.78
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


def thresholds(world):
    write('CisternOak',render(world,'FH_BasilicaDoor',(-129.02,84.42,.79),
                              (0.,-1.,.01),3.05,956,837))
    write('CypressDoor',render(world,['GroveCryptEntryCarving','FH_FittingCrypt'],
                               (3.023,-.624,1.1),(-.105,-1.,0),2.345,731,735))
    shots=[]
    for model,plate in [('CourtLeafChalke','Chalke'),('CourtLeafGardenHall','Peacock')]:
        w,_,h=world['meshes'][model]['bbox'][1]
        shots.append(render(world,[model,'FH_Fitting'+plate],(w/2.,.082,1.34),
                            (-.103,1.,.0),w+.14,714,685))
    write('CourtDoors',np.hstack(shots))
    write('AugustaionBronze',render(world,[CAST,'FH_FittingAugustaion'],
                                   (-56.75,108.34,3.64),(0.,1.,0.),6.92,1064,598))
    write('JustinianRider',render(world,CAST,np.array(SOCKET)+(0.,0.,3.03),
                                  (1.,.31,.122),7.62,1056,1032,sun=(-.69,.62,.68),distance=5.))


def guardians(world):
    from guardians import PAIRS
    write('Gilding',render(world,PAIRS[0],(0.,.665,1.037),(.195,1.,.067),1.332,930,840))
    write('Guardian',render(world,PAIRS[1],(0.,0.,.797),(-.913,.861,.168),2.728,1040,779))


if __name__=='__main__':
    cv2.setNumThreads(2)
    scene=json.loads((DEST/'world.json').read_text('utf8'))
    church(scene)
    thresholds(scene)
    guardians(scene)

"""Writes runtime/ from the frozen GoldenHorn_v2.blend. The .blend is opened, never saved.
blender -b GoldenHorn_v2.blend -t 2 --python-exit-code 1 --python Source/runtime.py
Game metres = (x, -y, H - 34.2). Reflecting Y while keeping Blender's corner order gives the format's winding (cross . normal < 0)."""
import bpy, sys, os, hashlib, json, struct, zlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import atlas
FROZEN='6dfff434800a730c3c249c1ea7ffca8919e74e558b9f25ec9d1eba7e5ad38723'
OUT=os.path.join(ROOT,'runtime'); SCENE=os.path.join(OUT,'Scene'); TEX=os.path.join(OUT,'Textures'); SEA=-34.2
DT=np.dtype([('pos','<3f4'),('normal','<3f4'),('uv','<2f4'),('detail','<2f4'),('rgba','4u1')])
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
# The game mips its textures. The master's 3 px gutters suit an unmipped render only, so the same texels are respaced with 64 px gutters.
N2,G=2048,64
def layout():
    square=[c for c in atlas.CELL if c not in('curtain','white','low0','low1','low2')]; out={}
    for i,c in enumerate(square): out[c]=(G+(i%5)*384,G+(i//5)*384)
    for c,p in (('white',(2,2)),('low0',(3,2)),('low1',(4,2))): out[c]=(G+p[0]*384,G+p[1]*384)
    out['curtain']=(G,G+1152); out['low2']=(G+1152,G+1152); return out
SPOT=layout()
def respace(a):
    """a: 1024 x 1024 x 3 uint8, row 0 at the bottom, as Blender holds it."""
    b=np.full((N2,N2,3),235,'u1')
    for c,(x,y) in SPOT.items(): x0,y0,x1,y1=atlas.CELL[c]; b[y-G:y+y1-y0+G,x-G:x+x1-x0+G]=np.pad(a[y0:y1,x0:x1],((G,G),(G,G),(0,0)),'edge')
    return b
def cells(uv):
    """Index of the source cell for each triangle, from its UV centre. uv: n x 3 x 2 in master V-up units."""
    c=uv.mean(1)*1024; names=list(atlas.CELL); k=np.full(len(c),-1)
    for i,n in enumerate(names): x0,y0,x1,y1=atlas.CELL[n]; k[(c[:,0]>=x0)&(c[:,0]<x1)&(c[:,1]>=y0)&(c[:,1]<y1)]=i
    assert (k>=0).all(); return k
SHIFT=np.array([[SPOT[n][0]-atlas.CELL[n][0],SPOT[n][1]-atlas.CELL[n][1]] for n in atlas.CELL],float)
def png(p,a):
    h,w=a.shape[:2]; k=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); raw=np.concatenate([np.zeros((h,1),'u1'),a[::-1].reshape(h,-1)],1).tobytes()
    open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+k(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+k(b'sRGB',b'\0')+k(b'IDAT',zlib.compress(raw,9))+k(b'IEND',b''))
FLAME=[1.,.59,.21]                          # area mean of the master's outer and core flame tints. The game's glow ignores vertex colour
GREEN=.36                                   # darkest greens sit at 3/255, so their eight bits span 0 to .36
MATERIALS={'GT_S_Surface':dict(color=[1,1,1],rough=.88,metal=0.,metres=[1,1],colorMap='GT_S_Atlas'),
 'GT_S_Green':dict(color=[GREEN]*3,rough=.88,metal=0.,metres=[1,1],colorMap='GT_S_Atlas'),
 'GT_S_Lead':dict(color=[1,1,1],rough=.46,metal=.25,metres=[1,1],colorMap='GT_S_Atlas'),
 'GT_S_Flame':dict(color=FLAME,rough=.6,metal=0.,metres=[1,1],glow=[round(16*c,3) for c in FLAME])}
def read(o):
    """Triangles of a master object in game metres, one row per corner."""
    m=o.data; m.calc_loop_triangles(); n=len(m.loop_triangles); g=lambda a,k,w,t:(lambda b:(a.foreach_get(k,b),b)[1])(np.empty(n*w,t))
    li=g(m.loop_triangles,'loops',3,'i').reshape(-1,3); pi=g(m.loop_triangles,'polygon_index',1,'i')
    def full(a,k,w,t,c): b=np.empty(c*w,t); a.foreach_get(k,b); return b.reshape(c,w)
    L=len(m.loops); vi=full(m.loops,'vertex_index',1,'i',L)[:,0]; P=full(m.vertices,'co',3,'f',len(m.vertices)).astype(float); nr=full(m.corner_normals,'vector',3,'f',L); uv=full(m.uv_layers[0].data,'uv',2,'f',L).astype(float); co=full(m.color_attributes['Tint'].data,'color',4,'f',L)[:,:3]
    sm=full(m.polygons,'use_smooth',1,'?',len(m.polygons))[:,0][pi]; mi=full(m.polygons,'material_index',1,'i',len(m.polygons))[:,0][pi]; si=full(m.attributes['SourceIndex'].data,'value',1,'i',len(m.polygons))[:,0][pi]
    assert o.matrix_world.is_identity; p=P[vi[li]]*[1,-1,1]+[0,0,SEA]; nn=nr[li]*np.array([1,-1,1],'f')
    x=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12); bent=(nn@-x[:,:,None])[:,:,0].min(1)<=0; nn[bent]=-x[bent][:,None]      # a smoothed corner facing away from its own triangle would light black: 1 flat normal instead
    if bent.any(): print(o.name,int(bent.sum()),'triangles take their flat normal')
    return dict(p=p,n=nn/np.linalg.norm(nn,axis=2,keepdims=True),uv=uv[li],c=co[li],smooth=sm,mat=np.array([x.name for x in m.materials])[mi],src=si)
def take(t,k): return {a:b[k] for a,b in t.items()}
def write(world,name,t,green=False,solid=False,cast=True,style=''):
    a,b,c=t['p'].astype('f').transpose(1,0,2); ar=np.cross(b-a,c-a); keep=np.einsum('ij,ij->i',ar,ar)>1e-16; t=take(t,keep); n=len(t['p'])
    if t['mat'][0]=='GH_Lamp': mats=np.full(n,'GT_S_Flame'); uv=np.zeros((n,3,2)); rgb=np.ones((n,3,3))
    else:
        mats=np.where(t['mat']=='GH_Lead','GT_S_Lead','GT_S_Green' if green else 'GT_S_Surface'); uv=(t['uv']*1024+SHIFT[cells(t['uv'])][:,None])/N2; rgb=t['c']/(GREEN if green else 1.)
    assert rgb.max()<=1.0001,name; v=np.zeros((n,3),DT); v['pos']=t['p']; v['normal']=t['n']; v['uv']=np.stack([uv[...,0],1-uv[...,1]],-1); v['rgba'][...,:3]=np.rint(np.clip(rgb,0,1)*255); v['rgba'][...,3]=255
    ax=np.abs(np.cross(t['p'][:,1]-t['p'][:,0],t['p'][:,2]-t['p'][:,0])).argmax(1); ax[t['smooth']]=2; p=t['p']; v['detail']=np.where((ax==2)[:,None,None],p[...,:2],np.where((ax==1)[:,None,None],np.stack([p[...,0],-p[...,2]],-1),np.stack([p[...,1],-p[...,2]],-1)))
    used=sorted({str(m) for m in mats}); flat=np.frombuffer(v.reshape(-1).tobytes(),'V44'); _,first,inv=np.unique(flat,return_index=True,return_inverse=True); order=np.argsort(first); rank=np.empty(len(order),'i'); rank[order]=np.arange(len(order)); V=v.reshape(-1)[first[order]]; F=np.c_[rank[inv.reshape(-1)].reshape(-1,3),[used.index(m) for m in mats]].astype('<i4')
    rec=dict(materials=used,nanite=len(F)>=64,collision=solid,proxy=False,cast=cast,df=False,triangles=len(F),bbox=[np.round(V['pos'].min(0),4).tolist(),np.round(V['pos'].max(0),4).tolist()])
    pay=struct.pack('<4i',115023,len(V),len(F),len(used))+V.tobytes()+F.tobytes(); rec['hash']=hashlib.sha256(json.dumps(rec,sort_keys=True).encode()+pay).hexdigest()
    assert name not in world['meshes'] and name.startswith('GT_S_'); open(os.path.join(SCENE,name+'.regia'),'wb').write(pay); world['meshes'][name]=rec; world['actors'].append([name,0.,0.,0.,0.,1.,1.,1.,0.,True,style]); print(name,len(V),len(F),used)
# Object, output name, options. X bands keep the bounds of the big sets useful for culling.
SINGLE=[('GH_Land','Land',dict(green=True)),('GH_Curtain','Curtain',{}),('GH_Towers','Towers',{}),('GH_Yards','Yards',{}),('GH_Moored','Moored',{}),('GH_TieWest','TieWest',dict(solid=True)),('GH_TieEast','TieEast',dict(solid=True))]
def bands(t,edges):
    """Band of the source item each triangle belongs to, so no house or tree is cut."""
    s=t['src']; u,inv=np.unique(s,return_inverse=True); x=np.bincount(inv,t['p'][...,0].mean(1))/np.bincount(inv); return np.digitize(x,edges)[inv]
def main():
    assert sha(MASTER)==FROZEN and not bpy.data.is_dirty; [os.makedirs(p,exist_ok=True) for p in (SCENE,TEX)]
    world=dict(master=FROZEN,meshes={},materials=MATERIALS,actors=[]); D=bpy.data.objects
    im=bpy.data.images['GH_Atlas']; a=np.empty(1024*1024*4,'f'); im.pixels.foreach_get(a); png(os.path.join(TEX,'GT_S_Atlas.png'),respace(np.rint(a.reshape(1024,1024,4)[:,:,:3]*255).astype('u1')))
    for o,n,k in SINGLE: write(world,'GT_S_'+n,read(D[o]),**k)
    for o in sorted(x.name for x in D if x.name.startswith('GH_Mark')): write(world,'GT_S_'+o[3:],read(D[o]))
    t=read(D['GH_Roofs']); b=bands(t,[-3300,-2200,-1100])
    for label,pick in (('Roofs',t['src']<2038),('RoofsStudy',t['src']>=2038)):
        for i in range(4):
            if (pick&(b==i)).any(): write(world,f'GT_S_{label}_{i}',take(t,pick&(b==i)))
    for o,label in (('GH_Groves','Groves'),('GH_Gardens','Gardens')):
        t=read(D[o]); b=bands(t,[-3300,-2200,-1100])
        for i in range(4):
            if (b==i).any(): write(world,f'GT_S_{label}_{i}',take(t,b==i),green=True)
    t=read(D['GH_Lamps'])
    for i in range(1,14): write(world,f'GT_S_Lamp{i:02d}',take(t,t['src']==i),cast=False,style='Wick')
    json.dump(world,open(os.path.join(SCENE,'world.json'),'w'),indent=1); assert sha(MASTER)==FROZEN
    print('TOTAL',len(world['meshes']),'meshes',sum(m['triangles'] for m in world['meshes'].values()),'triangles')
if __name__=='__main__': main()

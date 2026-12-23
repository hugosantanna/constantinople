"""Reads baked game meshes for review only. They are never saved, copied or exported. Pass the Scene folder of the C94Rel source tree."""
import struct, hashlib
import bpy
from common import *
DT=np.dtype([('pos','<3f4'),('normal','<3f4'),('uv','<2f4'),('detail','<2f4'),('rgba','4u1')])
near=lambda x:np.interp(x,[-4918,-4300,-3000,-2400,-1900,-1206,-1000,-700,-560,-200,634],[-1330,-1330,-1180,-930,-800,-760,-820,-1000,-1120,-1330,-1330])      # Galata side of the water
def raw(scene,doc,k):
    b=open(os.path.join(scene,k+'.regia'),'rb').read(); rec=dict(doc['meshes'][k]); want=rec.pop('hash'); assert hashlib.sha256(json.dumps(rec,sort_keys=True).encode()+b).hexdigest()==want,k
    tag,nv,nf,nm=struct.unpack('<4i',b[:16]); assert tag==115023; v=np.frombuffer(b,DT,nv,16); return v,np.frombuffer(b,'<i4',nf*4,16+DT.itemsize*nv).reshape(-1,4)
def place(a,p):
    """Baked local points to Blender world metres."""
    k,x,y,z,h,sx,sy,sz=a[:8]; t=math.radians(h); q=p*[sx,sy,sz]; return np.c_[x+q[:,0]*math.cos(t)-q[:,1]*math.sin(t),-(y+q[:,0]*math.sin(t)+q[:,1]*math.cos(t)),q[:,2]+z+34.2]
def paint(scene,doc,k):
    i=doc['materials'][k]; m=bpy.data.materials.new('CONTEXT_'+k); m.use_nodes=True; N,L=m.node_tree.nodes.new,m.node_tree.links.new; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=min(1,i['rough']); p.inputs['Metallic'].default_value=0 if 'armMap' in i else i['metal']
    c=N('ShaderNodeVertexColor'); c.layer_name='Pigment'; s=c.outputs[0]
    def mul(a,b): q=N('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='MULTIPLY'; q.inputs[0].default_value=1; L(a,q.inputs[6]); (L(b,q.inputs[7]) if hasattr(b,'links') else setattr(q.inputs[7],'default_value',b)); return q.outputs[2]
    s=mul(s,(*i['color'],1))
    if i.get('colorMap'): t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(os.path.dirname(scene),'Textures',i['colorMap']+'.png'),check_existing=True); s=mul(s,t.outputs[0])
    L(s,p.inputs['Base Color']); return m
def load_context(scene,names=('Kentenarion','Kastellion*','Sykai','Slopes')):
    doc=json.load(open(os.path.join(scene,'world.json'))); col=bpy.data.collections.new('REVIEW_CONTEXT'); bpy.context.scene.collection.children.link(col); mats={}; seen={}; n=0
    for a in doc['actors']:
        k=a[0]
        if not any(k==q or q[-1]=='*' and k.startswith(q[:-1]) for q in names) or doc['meshes'][k]['proxy']: continue
        if k not in seen:
            v,f=raw(scene,doc,k)
            if k in('Sykai','Slopes'):       # keep Galata only, the other bank is GH_Land from the same survey
                p=place(a,v['pos'].astype(float)); f=f[(-p[f[:,:3],1]<near(p[f[:,:3],0])).all(1)]
                if not len(f): seen[k]=None; continue
            me=bpy.data.meshes.new('CONTEXT_'+k); pos=v['pos']*[1,-1,1]; me.vertices.add(len(v)); me.vertices.foreach_set('co',pos.astype('f').ravel()); me.loops.add(3*len(f)); me.loops.foreach_set('vertex_index',f[:,:3].astype('i').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,3*len(f),3,dtype='i'))
            for q in doc['meshes'][k]['materials']: mats[q]=mats.get(q) or paint(scene,doc,q); me.materials.append(mats[q])
            me.polygons.foreach_set('material_index',f[:,3].astype('i')); me.update(calc_edges=True); u=me.uv_layers.new(name='UVMap'); w=v['uv'][f[:,:3]].copy(); w[...,1]=1-w[...,1]; u.data.foreach_set('uv',w.astype('f').ravel()); c=me.color_attributes.new('Pigment','FLOAT_COLOR','POINT'); c.data.foreach_set('color',(v['rgba']/255.).astype('f').ravel()); seen[k]=me; me.polygons.foreach_set('use_smooth',[k in('Sykai','Slopes')]*len(f))
        if seen[k] is None: continue
        o=bpy.data.objects.new('CONTEXT_'+k,seen[k]); o.location=(a[1],-a[2],a[3]+34.2); o.rotation_euler[2]=-math.radians(a[4]); o.scale=a[5:8]; col.objects.link(o); n+=1
    print('CONTEXT',n,'actors from',len([1 for s in seen.values() if s]),'meshes'); return col

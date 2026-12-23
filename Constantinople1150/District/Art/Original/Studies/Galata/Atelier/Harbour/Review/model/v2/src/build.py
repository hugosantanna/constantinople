"""Deterministic master generator. Run with Blender --background. See README for the command."""
import sys,os,math,json,time,collections
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True;t0=time.time()
import bpy,numpy as np
from mathutils import Matrix,Vector,kdtree
from mathutils.geometry import tessellate_polygon
from kit import *
import setout as st,textures
pi=math.pi
OUT=os.path.dirname(HERE);TEX=os.path.join(OUT,'textures');BLEND=os.path.join(OUT,'Galata_Harbour_v2.blend')
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.name='Galata_Harbour';sc.unit_settings.system='METRIC'
MJ=os.path.join(TEX,'maps.json')
if '--keep-textures' in sys.argv and os.path.exists(MJ):MAPS=json.load(open(MJ))
else:MAPS=textures.make(TEX);json.dump(MAPS,open(MJ,'w'),indent=1)
print('textures',round(time.time()-t0,1))
def coll(n,p=None):
    c=bpy.data.collections.new(n);(p or sc.collection).children.link(c);return c
ROOT=coll('HB_MASTER');CB=coll('HB_Buildings',ROOT);CG=coll('HB_Ground',ROOT);CL=coll('HB_Berth',ROOT);CP=coll('HB_Props',ROOT);CBT=coll('HB_Boats',ROOT);CM=coll('HB_MovingLeaves',ROOT);CGD=coll('HB_Guides',ROOT);CU=coll('HB_COLLISION',ROOT)
BD=coll('BACKDROP_NotForExport');SG=coll('STAGING_NotForExport');BC={k:coll('HB_'+k,CB)for k in st.B}
# materials: image x Tint
METAL={'Iron':.75}
def img(n,cs):
    i=bpy.data.images.load(os.path.join(TEX,n));i.name=n;i.colorspace_settings.name=cs;i.filepath='//textures/'+n;return i
def material(name):
    mt=bpy.data.materials.new('HB_'+name);mt.use_nodes=True;nt=mt.node_tree;N=nt.nodes;p=next(q for q in N if q.type=='BSDF_PRINCIPLED')
    def tex(s,cs):q=N.new('ShaderNodeTexImage');q.image=img(f'T_{name}_{s}.png',cs);q.label=s;return q
    b=tex('BC','sRGB');a=N.new('ShaderNodeAttribute');a.attribute_name='Tint';x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY'
    ci=[s for s in x.inputs if s.type=='RGBA'];x.inputs[0].default_value=1;nt.links.new(b.outputs[0],ci[0]);nt.links.new(a.outputs['Color'],ci[1]);nt.links.new(next(s for s in x.outputs if s.type=='RGBA'),p.inputs['Base Color'])
    r=tex('R','Non-Color');nt.links.new(r.outputs[0],p.inputs['Roughness']);n=tex('N','Non-Color');nm=N.new('ShaderNodeNormalMap');nm.uv_map='UVMap';nt.links.new(n.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],p.inputs['Normal'])
    M=MAPS[name]['mean'];mt.diffuse_color=(*M[:3],1);mt.roughness=M[3];mt.metallic=METAL.get(name,0);p.inputs['Metallic'].default_value=mt.metallic;p.inputs['Base Color'].default_value=(*M[:3],1);p.inputs['Roughness'].default_value=M[3]
    if name=='Weave':p.inputs['Subsurface Weight'].default_value=0
    mt['uv_metres_per_repeat']=MAPS[name]['size'];mt['two_sided']=name in('Weave','Leaf','TimberFresh','Hide');mt['tint_rule']='linear corner colour Tint MULTIPLIES base colour';return mt
for k,v in MAPS.items():MATS[k]=v['size'];material(k)
from arch import *
import ground as gr,props
OBJ={};FRAME=None                      # FRAME: building id or matrix while a turned group is being made
DM={k:Matrix(M.tolist())for k,M in st.D.items()}
def land(o):
    '''The single place where a turned group is moved. Called once for each root object.'''
    if FRAME is not None:
        o.matrix_basis=(DM[FRAME]if isinstance(FRAME,str)else FRAME)@o.matrix_basis
        if isinstance(FRAME,str):o['turned_with']=FRAME
    return o
def FD(b):
    '''Wall footing depth: at least 0.75, deeper where the existing ground falls away.'''
    q=np.array([A(*p)+(A(*r)-A(*p))*t for p,r in zip(st.WALL[b['id']],st.WALL[b['id']][1:]+st.WALL[b['id']][:1])for t in np.linspace(0,1,9)]);return round(max(.75,b['ffl']-float(np.min(st.ground(q[:,0],q[:,1])))+.35),3)
def put(m,name,c,anchor=(0,0,0)):
    if not m.P:return None
    if isinstance(FRAME,str)and tuple(anchor)==(0,0,0):q=st.B[FRAME];anchor=(q['cx'],q['cn'],q['ffl'])
    o=bpy.data.objects.new(name,m.mesh(name,anchor));c.objects.link(o);o.location=anchor;land(o);OBJ[name]=o;return o
UC={}
def hull_proxy(owner,pts,anchor=(0,0,0)):
    import bmesh
    k=UC.get(owner,0);UC[owner]=k+1;name=f'UCX_{owner}_{k:02d}';P=[];
    for p in pts:
        q=tuple(round(float(v),4)for v in A(*p)-A(*anchor))
        if q not in P:P.append(q)
    bm=bmesh.new();[bm.verts.new(p)for p in P];h=bmesh.ops.convex_hull(bm,input=bm.verts);dead=[v for v in bm.verts if not v.link_faces];bmesh.ops.delete(bm,geom=dead,context='VERTS');bmesh.ops.dissolve_limit(bm,angle_limit=.002,verts=bm.verts,edges=bm.edges);bmesh.ops.dissolve_degenerate(bm,dist=.0004,edges=bm.edges);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);CU.objects.link(o);o.location=anchor;o.hide_render=True;o.display_type='WIRE';o['proxy_for']=owner
    if not owner.startswith('HB_Prop_'):land(o)
    return o
def ucx(owner,pts,anchor=(0,0,0)):
    if len(pts)==2:
        (a,b,c),(d,e,f)=lohi(A(*pts[0]),A(*pts[1]));pts=[(a,b,c),(d,b,c),(d,e,c),(a,e,c),(a,b,f),(d,b,f),(d,e,f),(a,e,f)]
    return hull_proxy(owner,pts,anchor)
def prism(owner,poly,zf,th=.35,anchor=(0,0,0)):
    z=[float(zf(*p))for p in poly];return hull_proxy(owner,[(*p,q-th)for p,q in zip(poly,z)]+[(*p,q)for p,q in zip(poly,z)],anchor)
def guide(name,loc,**kw):
    e=bpy.data.objects.new('GUIDE_'+name,None);e.empty_display_type='ARROWS';e.empty_display_size=.35;e.location=loc;e.hide_render=True;CGD.objects.link(e);land(e)
    for k,v in kw.items():e[k]=v
    return e
LEAF={}
def leaf(bid,label,hinge,d0,nout,w,h,deg,planks,th,limit,anchor):
    key=(round(w,3),round(h,3),planks)
    if key not in LEAF:LEAF[key]=leaf_mesh(w,h,planks,th).mesh('HB_Leaf_%dx%d'%(round(w*100),round(h*100)))
    a=math.radians(deg);d=d0*math.cos(a)+nout*math.sin(a);o=bpy.data.objects.new(f'HB_{bid}_{label}',LEAF[key]);CM.objects.link(o);o.location=hinge;o.rotation_euler=(0,0,math.atan2(d[1],d[0]));land(o)
    z0=(math.degrees(math.atan2(d0[1],d0[0]))+(st.RZ[FRAME]if FRAME else 0)+180)%360-180;sw=1 if np.cross(d0,nout)[2]>0 else -1;kw=dict(closed_yaw_deg=z0,open_sign=sw,limit_open_deg=limit)
    for k,v in{**kw,'modelled_open_deg':float(deg),'building':bid}.items():o[k]=v
    guide(f'{bid}_{label}_Hinge',hinge,**kw);return o
def run(f):exec(compile(open(os.path.join(HERE,f),encoding='utf8').read(),f,'exec'),globals())
run('houses.py')
run('streets.py')
run('dressing.py');run('backdrop.py')
json.dump(dict(total={k:sum(v[k]for v in CLEAN.values())for k in('repeated_corner','no_surface','resplit','lost_area_m2')},by_mesh={k:v for k,v in CLEAN.items()if any(v.values())}),open(os.path.join(OUT,'logs','FaceCleaning.json'),'w'),indent=1);sc['project']='Galata harbour A, model v2, drawing issue 2';sc['axes']='X quay X, Y inland (minus drawing Y), Z above game sea, metres';sc['tint_rule']='Tint multiplies base colour, linear'
CU.hide_render=True;bpy.context.view_layer.layer_collection.children['HB_MASTER'].children['HB_COLLISION'].hide_viewport=True
bpy.data.orphans_purge(do_recursive=False)
bpy.ops.wm.save_as_mainfile(filepath=BLEND,compress=True,relative_remap=False)
print('SAVED',round(time.time()-t0,1),'objects',len(bpy.data.objects))

"""Opens the unchanged 5,038 roof study, adds the two approved ties as their own collection and saves GoldenHorn_v2.blend.
blender -b --factory-startup -t 2 --python-exit-code 1 --python Source/build.py"""
import bpy, bmesh, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from atlas import uv
bpy.ops.wm.open_mainfile(filepath=BASE); D=bpy.data; sc=bpy.context.scene
C=D.collections.new(TIES); sc.collection.children.link(C); C['note']='Two approved ties, drawings/v2. Switch or export this collection alone.'
# Area means of the baked Kentenarion materials times their pigment, sRGB. The atlas brick cell averages about .94.
RUB,OLD,LIME,RED=[np.array(c) for c in ((.540,.490,.428),(.571,.439,.355),(.698,.653,.564),(.521,.365,.295))]
BANDS=[(.731,1.126),(3.610,4.005),(6.710,7.105)]; LAP,BODY,BAND,TOP,ACCENT,BASE_=range(6)
for run,S in ends().items():
    P=[(r['plusX'],-r['plusY']) for r in S]; M=[(r['minusX'],-r['minusY']) for r in S]; n=len(S)-1; top=[r['forward_H'] for r in S[:n]]; toe=[r['forward_toe'] for r in S[:n]]
    use=BANDS if run=='East' else BANDS[1:]      # the lowest west course would lie wholly inside the dry bank
    Zs=sorted({*top,*toe,*[z for b in use for z in b]}); lay=[(a,b) for a,b in zip(Zs,Zs[1:])]; on=lambda i,k:0<=i<n and toe[i]-1e-6<=lay[k][0] and lay[k][1]<=top[i]+1e-6
    bm=bmesh.new(); pool={}
    def v(p,z):
        k=(round(p[0],6),round(p[1],6),round(z,6)); pool[k]=pool.get(k) or bm.verts.new((*p,z)); return pool[k]
    def f(q,m): bm.faces.new([v(p,z) for p,z in q]).material_index=m
    for i in range(n):
        for k,(a,b) in enumerate(lay):
            if not on(i,k): continue
            lap=i in(0,n-1); m=LAP if lap else BAND if any(x-1e-6<=a and b<=y+1e-6 for x,y in use) else BODY
            for E in (P,M): f([(E[i],a),(E[i+1],a),(E[i+1],b),(E[i],b)],m)
            if not(k+1<len(lay) and on(i,k+1)): f([(P[i],b),(P[i+1],b),(M[i+1],b),(M[i],b)],LAP if lap else TOP)
            if not(k and on(i,k-1)): f([(P[i],a),(P[i+1],a),(M[i+1],a),(M[i],a)],BASE_)
            if not on(i-1,k): f([(P[i],a),(M[i],a),(M[i],b),(P[i],b)],ACCENT if i==2 else TOP if i else LAP)
            if not on(i+1,k): f([(P[i+1],a),(M[i+1],a),(M[i+1],b),(P[i+1],b)],BASE_ if i<n-1 else LAP)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.normal_update(); bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.4),verts=bm.verts[:],edges=bm.edges[:],delimit={'MATERIAL'}); line=lambda w:len(w.link_edges)==2 and (w.link_edges[0].other_vert(w).co-w.co).normalized().dot((w.link_edges[1].other_vert(w).co-w.co).normalized())<-.99998
    bmesh.ops.dissolve_verts(bm,verts=[w for w in bm.verts if line(w)]); print(run,'faces after merge',len(bm.faces),'verts',len(bm.verts)); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    assert all(e.is_manifold for e in bm.edges); me=D.meshes.new('GH_Tie'+run); bm.to_mesh(me); kind=[p.material_index for p in me.polygons]; bm.free(); me.materials.append(D.materials['GH_Surface']); me.polygons.foreach_set('material_index',[0]*len(kind)); me.polygons.foreach_set('use_smooth',[False]*len(kind))
    at=me.color_attributes.new('Tint','BYTE_COLOR','CORNER'); me.color_attributes.active_color=at; me.color_attributes.render_color_index=0; ul=me.uv_layers.new(name='Atlas'); shade={LAP:RUB,BODY:RUB,BAND:OLD,TOP:LIME,ACCENT:RED,BASE_:RUB*.8}
    for p,m in zip(me.polygons,kind):
        t=np.array([-p.normal.y,p.normal.x]); t=t/(np.linalg.norm(t) or 1); q=[np.array(me.vertices[me.loops[l].vertex_index].co) for l in p.loop_indices]; w=[c[:2]@t for c in q]; o=min(w)
        for l,c,u in zip(p.loop_indices,q,w):
            wet=.55 if run=='East' and c[2]<=.74 and m in(BODY,LAP) else 1; at.data[l].color_srgb=(*np.clip(shade[m]*wet,0,1),1); ul.data[l].uv=uv('brick',(u-o)/22,(c[2]+4.9)/15.7) if m in(LAP,BODY) else uv('white',.5,.5)
    me.attributes.new('SourceIndex','INT','FACE').data.foreach_set('value',[dict(West=0,East=1)[run]]*len(kind)); assert not me.validate(); ob=D.objects.new(me.name,me); C.objects.link(ob); ob['note']='K-'+run[0]+' from drawings/v2/Ends.csv. Optional, separate from issue 1.'; print('TIE',run,'triangles',len(me.polygons))
sc['issue']='Issue 1 study, 5,038 roofs, plus the two approved ties of drawing issue 2'
im=D.images['GH_Atlas']; assert im.packed_file; bpy.ops.wm.save_as_mainfile(filepath=MASTER,compress=True,relative_remap=True); print('SAVED',os.path.getsize(MASTER))

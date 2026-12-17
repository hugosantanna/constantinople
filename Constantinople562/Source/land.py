"""A working relief surface in metres. The shore control polygon is schematic."""
import numpy as np
sea=-32
# Start at inland cut, follow Propontis, Bosporus and Golden Horn. Return along cut.
shore=[(-6140,-2380),(-5200,-2190),(-4580,-1950),(-3900,-1610),(-3180,-1320),(-2700,-1040),(-2520,-776),(-2420,-546),(-2080,-485),(-1780,-582),(-1660,-808),(-1240,-894),(-1060,-852),(-915,-740),(-640,-794),(-351,-797),(-198,-673),(29,-571),(205,-407),(353,-135),(455,237),(411,528),(532,784),(544,907),(390,989),(66,991),(-252,1021),(-460,1121),(-801,1310),(-1239,1444),(-1534,1491),(-2100,1772),(-2565,2122),(-2849,2500),(-3194,2850),(-3600,3100),(-4230,3435),(-5015,3864),(-6140,4312)]
features=[dict(type='Feature',properties={'name':'Trial coastline, excluding inland cutoff','status':'Hand-set working outline only'},geometry=dict(type='LineString',coordinates=[(28.98+x/84125,41.00833+y/111054) for x,y in shore]))]
(root/'Trial shore.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),indent=1))
xs=np.arange(-6150,601,15)
ys=np.arange(-2400,4351,15)
xx,yy=np.meshgrid(xs,ys)
dist=np.full_like(xx,1e9,dtype=float)
inside=np.zeros_like(xx,dtype=bool)
for (x,y),(x2,y2) in zip(shore,shore[1:]+shore[:1]):
    dx=x2-x;dy=y2-y
    if dy:inside^=((y>yy)!=(y2>yy)) & (xx<x+dx*(yy-y)/dy)
    if not dx:continue
    t=np.clip(((xx-x)*dx+(yy-y)*dy)/(dx*dx+dy*dy),0,1)
    dist=np.minimum(dist,np.hypot(xx-x-t*dx,yy-y-t*dy))
def gauss(x,y,rx,ry):return np.exp(-((xx-x)/rx)**2-((yy-y)/ry)**2)
# Ridge envelope, separate seventh hill, broad Lycus depression and a level study pad
elev=9+sum(h*gauss(x,y,w,d) for x,y,w,d,h in [
(-70,140,490,680,26),(-810,210,650,740,31),(-1660,835,730,632,44),(-2660,1280,751,750,42),
(-3100,2140,740,566,36),(-4090,2350,839,837,53),(-3920,-462,1470,811,50),(-5280,1110,1233,1955,25)])
lycus=np.interp(yy,[-2300,-660,-200,430,940,1380,2000,4500],[-1950,-2180,-2460,-3250,-4280,-5300,-6140,-6800])
elev*=1-.75*np.exp(-((xx-lycus)/342)**2)
elev+=.68*np.sin(xx/129+yy/41)+.63*np.cos(yy/90+xx/51)
elev*=np.minimum(1.,(dist/433)**.79)
plateau=np.maximum(abs(xx+39)-164,abs(yy+25)-182)
alpha=np.clip(plateau/190,0,1)
elev=(31.15*(1-alpha)+elev*alpha)
height=np.where(inside,elev,-np.minimum(6,dist*.088))+sea
# Trim at the western survey limit, keeping this inland edge at height
height[:,0]=height[:,1]
material_steps=[solid('Relief %02d'%i,c,.93) for i,c in enumerate(['a59979','aba277','989469','899067','7a8860','748257','6b8157','66805a','647959','56745b','55725b','4f7059'])]
def meshgrid(label,verts,faces,mats,indices,g):
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    for k in mats:mesh.materials.append(materials[k])
    mesh.polygons.foreach_set('material_index',indices)
    mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
    ob=bpy.data.objects.new(label,mesh)
    groups[g].objects.link(ob)
    return ob
indices=np.arange(xx.size).reshape(xx.shape)[:-1,:-1].ravel()
keep=(height[:-1,:-1]>sea-2.4).ravel()
idx=indices[keep];nx=len(xs)
fs=np.stack((idx,idx+1,idx+1+nx,idx+nx),axis=1)
zz=height.ravel()[fs].mean(axis=1)
ms=np.clip(np.floor((zz-sea)/5),0,len(material_steps)-1).astype('i')
terrain=meshgrid('TR01 Peninsula | schematic 15 m grid',np.stack((xx,yy,height),axis=-1).reshape(-1,3).tolist(),fs.tolist(),material_steps,ms.tolist(),'TR')
terrain['Use']='Terrain hypothesis. No surveyed heights. Flat study terrace at 31.15 m.'
ocean=solid('Marmara water','306475',.34,.25)
water=meshgrid('WA01 Water datum',[(-16000,-13000,sea),(16000,-13000,sea),(16000,14000,sea),(-16000,14000,sea)],[(0,1,2,3)],[ocean],[0],'WA')
for ob in bpy.context.scene.objects:
    if 'Point source' in ob:
        x,y=ob.location[:2]
        h=height[np.argmin(abs(ys-y)),np.argmin(abs(xs-x))]
        print('SITE',ob.name,round(float(h-sea),1))
        assert h>sea,ob.name


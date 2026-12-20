"""Blender masters for the working district. Run through Tools/Masters.ps1.
The source geometry and UE inspection routes are in metres. Reflect world
Y for Blender and keep the reversed runtime winding. Share the mesh and
material data of repeated objects. No geometry from a rendered image.
"""
from pathlib import Path
from math import pi,sin,cos,tan,radians,atan2,dist
from mathutils import Vector,Matrix
import numpy as np
import bpy,sys,os,struct,json,argparse,re,hashlib,time,collections
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
from glass_pigment import field_join,lettering,INK,TINT
DATA=ROOT/'Art'/'Scene'
TESTS=ROOT/'Saved'/'DistrictReview'
MASTERS=ROOT/'Art'/'Masters'
TEX=ROOT/'Art'/'Textures'
vertex=np.dtype([('pos','<3f'),('normal','<3f'),('uv','<2f'),('detail','<2f'),('rgba','u1',4)])
world=json.loads((DATA/'world.json').read_text('utf8'))
objects=world['meshes']
areas={
    'Piers':((0.,0.),34.,['PierFlight']),
    'Glass':((0.,0.),51.,['Witnesses','Smalt','GoldStudy']),
    'Vestibule':((-43.2705,33.),10.,['Offerings','DonorFlight']),
    'Well':((-172.,167.),30.,['HousePortrait','WellHouse']),
    'Weaver':((-192.,88.),25.,['RoomLife','Hearth','HouseLoom']),
    'Bread':((-141.,132.),23.,['Bread','BreadWalk','Dough','Loaves']),
    'Regia':((-171.,126.),31.,['Enter','Work','Details','ShopEast','ShopWest']),
    'BackLane':((-182.,137.),52.,['Rears','Courts','SideWalk','WellHouse','Hearth','Lattice']),
    'Vault':((27.,24.),31.,['PorticoVault','CloakLight','PierVaults']),
    'Nave':((6.,0.),42.,['Joined','Ambo','Platform','Lower','Sacristy','Chasing','Coronet']),
    'Atrium':((-76.,0.),31.,['Passage','Artisans']),
    'East':((61.,-2.),37.,['Ambulatory','Terrace']),
    'Church':((-5.,0.),65.,['Plates','Audit','Dome','Passage','Garden','Outside']),
    'Blocks':((-135.,5.),107.,['Plates','Audit','Stones']),
    'Avenue':((-184.,133.),121.,['Plates','Audit','Headway','Exchange']),
    'Wash':((-7.5,166.9),17.,['RenewalFlight']),
    'Crossing':((12.,-13.),21.,['RenewalFlight']),
    'NorthEnd':((18.,0.),40.,['RenewalFlight']),
    'Stoa':((-159.,126.),35.,['RenewalFlight']),
    'Headland':((65.,-180.),134.,['HeadlandViews','HeadlandWalk','HouseHours','InnWalk','GardenWalk','ChapelYard','WineWalk']),
    'NorthGate':((72.,-68.),45.,['HeadlandViews','HeadlandWalk']),
    'UpperLane':((69.,-148.),51.,['HeadlandViews','HouseHours','WineWalk','GardenWalk','InnWalk']),
    'Lookout':((73.,-239.),59.,['HeadlandViews','ChapelYard']),
    'Galata':((-1310.,-1251.),943.,['Galata']),
    'Mangana':((446.,-403.),81.,['ShoreViews','ShoreDusk','Boarding','TideWatch']),
    'SeaRoad':((249.,-324.),163.,['ShoreViews','ShoreDusk','ManganaWalk']),
    'Postern':((425.,-399.),44.,['ShoreViews','ShoreDusk']),
    'Pier':((475.,-411.),38.,['ShoreViews','ShoreDusk','Boarding','TideWatch']),
    'Gallery':((-25.,0.),27.,['RenewalFlight']),
    'Chancel':((30.,6.),24.,['RenewalFlight']),
    'Porches':((-88.,-44.),30.,['PorchChecks','PorchFlight','College']),
    'Narthex':((-43.,0.),36.,['HallVaults']),
    'WestFront':((-49.,30.),32.,['LimeFlight','Plates']),
    'North':((-4.,-52.),39.,['College','Treasury']),
    'Chalke':((43.,117.),46.,['Chalke','Senate','Council','Guards','PalaceFlight']),
    'Palace':((54.,190.),63.,['Enclosure','Embassy','Garden','Audience','Porters','Lapidary','PalaceFlight']),
    'Writers':((-31.,58.),27.,['Font','Copyist','Clerks']),
    'Silk':((-39.,161.),29.,['Zeuxippos','Shuttles']),
    'Streets':((-209.,126.),32.,['Exchange','Beyond','Courts']),
    'Square':((-59.,100.),42.,['Headway','Civic','CrownFlight']),
    'Full':((-63.,63.),2500.,[])}
def args():
    parser=argparse.ArgumentParser()
    parser.add_argument('area',choices=areas)
    parser.add_argument('--reference',default='')
    parser.add_argument('--name',default='')
    parser.add_argument('--render',nargs='*',default=[])
    parser.add_argument('--samples',type=int,default=5)
    parser.add_argument('--width',type=int,default=960)
    parser.add_argument('--exposure',type=float,default=0.)
    parser.add_argument('--detail',type=int,default=1024)
    parser.add_argument('--out',default='MasterStudy')
    parser.add_argument('--replace-generated',action='store_true')
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--keep',type=float,default=0)
    opt=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if any(x and not re.fullmatch(r'[A-Za-z0-9_-]+',x) for x in [opt.name,opt.out,opt.reference]):raise ValueError('Use a local name')
    return opt
opt=args()
if opt.reference:
    if not opt.preview:raise ValueError('Use a reference only for comparison views')
    DATA=ROOT/'Checks'/opt.reference/'Scene'
    world=json.loads((DATA/'world.json').read_text('utf8'))
    objects=world['meshes']
here,radius,groups=areas[opt.area]
if opt.keep:radius=opt.keep
out=ROOT/'Checks'/opt.out
out.mkdir(exist_ok=True,parents=True)
MASTERS.mkdir(exist_ok=True,parents=True)
stamp=time.perf_counter()
def log(*v):print('DISTRICT',round(time.perf_counter()-stamp,2),*v,flush=True)
def hashfile(file):
    sha=hashlib.sha256()
    with open(file,'rb') as f:
        while chunk:=f.read(1024*1024):sha.update(chunk)
    return sha.hexdigest()
def wipe():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.use_global_undo=False
    bpy.context.preferences.filepaths.save_version=0
wipe()
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=opt.samples
scene.cycles.use_denoising=True
scene.cycles.use_adaptive_sampling=True
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=3
scene.cycles.transparent_max_bounces=9
scene.cycles.sample_clamp_indirect=4.
scene.render.threads_mode='FIXED'
scene.render.threads=2
scene.render.resolution_x=opt.width
scene.render.resolution_y=round(opt.width*9/16)
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.use_persistent_data=True
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.view_settings.exposure=opt.exposure
if opt.detail>0:
    scene.render.use_simplify=True
    scene.cycles.texture_limit_render=str(opt.detail)
scene.world=bpy.data.worlds.new('Sea of Marmara')
sky=scene.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.531,.691,1.,1.)
sky.inputs[1].default_value=.563
scene['source']='Art/Scene/world.json'
scene['source_sha256']=hashfile(DATA/'world.json')
scene['selection_radius_m']=radius
scene['centre_ue_xy']=list(here)
scene['notes']='Y reflected from UE. Turn off render simplification for full texture size. Lights and exposure for surface inspection. Dynamic crowds are present in the game.'
collections_by_name={}
def group(name):
    if name not in collections_by_name:
        col=bpy.data.collections.new(name)
        scene.collection.children.link(col)
        collections_by_name[name]=col
    return collections_by_name[name]
def actor(name,geometry,category,xyz):
    obj=bpy.data.objects.new(name,geometry)
    group(category).objects.link(obj)
    obj.location=(xyz[0],-xyz[1],xyz[2])
    return obj
def connect(nt,a,b):
    if isinstance(a,(int,float)):b.default_value=a
    elif isinstance(a,(tuple,list)):b.default_value=a
    else:nt.links.new(a,b)
def new(nt,kind,x,y):
    n=nt.nodes.new(kind)
    n.location=(x,y)
    return n
def product(t,a,b,x,y):
    n=new(t,'ShaderNodeVectorMath',x,y);n.operation='MULTIPLY'
    connect(t,a,n.inputs[0]);connect(t,b,n.inputs[1])
    return n.outputs[0]
def factor(t,a,b,x,y):
    n=new(t,'ShaderNodeMath',x,y);n.operation='MULTIPLY'
    connect(t,a,n.inputs[0]);connect(t,b,n.inputs[1])
    return n.outputs[0]
def image(t,label,x,y,linear=False):
    file=(TEX/(label+'.png'))
    if not file.is_file():raise FileNotFoundError(file)
    n=new(t,'ShaderNodeTexImage',x,y)
    n.image=bpy.data.images.load(str(file),check_existing=True)
    if linear:n.image.colorspace_settings.name='Non-Color'
    return n
def material(name):
    mat=bpy.data.materials.get(name)
    if mat:return mat
    r=world['materials'][name]
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=tuple(min(v,1.) for v in r['color'])+(1.,)
    mat.use_backface_culling=not r.get('both')
    mat['surface']=json.dumps(r,sort_keys=True)
    nt=mat.node_tree
    shader=nt.nodes.get('Principled BSDF');P=shader.inputs
    shader.location=(495,240);nt.nodes.get('Material Output').location=(878,220)
    v=new(nt,'ShaderNodeVertexColor',-830,370);v.layer_name='Tint'
    base=product(nt,v.outputs[0],r['color'],-536,527)
    if r.get('colorMap'):
        tex=image(nt,r['colorMap'],-858,129)
        base=product(nt,base,tex.outputs[0],-262,461)
        if r.get('cutout'):
            clip=new(nt,'ShaderNodeMath',-195,182);clip.operation='GREATER_THAN'
            connect(nt,tex.outputs[1],clip.inputs[0]);clip.inputs[1].default_value=.39
            connect(nt,clip.outputs[0],P['Alpha'])
    if r.get('thin'):
        P['Alpha'].default_value=r.get('opacity',.31)
        P['IOR'].default_value=1.42
    rough=r['rough'];metal=r['metal']
    if r.get('armMap'):
        arm=image(nt,r['armMap'],-859,-216,True)
        split=new(nt,'ShaderNodeSeparateColor',-499,-222)
        connect(nt,arm.outputs[0],split.inputs[0])
        rough=factor(nt,split.outputs[1],rough,-231,-191)
        metal=factor(nt,split.outputs[2],metal,-231,-369)
    if r.get('normalMap'):
        normal=image(nt,r['normalMap'],-857,-619,True)
        flip=new(nt,'ShaderNodeVectorMath',-505,-611);flip.operation='MULTIPLY_ADD'
        connect(nt,normal.outputs[0],flip.inputs[0])
        flip.inputs[1].default_value=(1.,-1.,1.)
        flip.inputs[2].default_value=(0.,1.,0.)
        mapped=new(nt,'ShaderNodeNormalMap',-218,-594)
        connect(nt,flip.outputs[0],mapped.inputs['Color'])
        connect(nt,mapped.outputs[0],P['Normal'])
    if r.get('mosaic'):
        # The second map only locates the subject. Keep the slope and
        # specular response on the primary, continuous tessera courses.
        coords=new(nt,'ShaderNodeUVMap',-1524,1590);coords.uv_map='Metres'
        art=image(nt,r['mosaic'],-1258,1590)
        connect(nt,coords.outputs[0],art.inputs[0])
        if lettering(r):
            # The Blender import flips V, so letters at -1 become +2.
            base=product(nt,base,TINT,-564,521)
            axes=new(nt,'ShaderNodeSeparateXYZ',-1306,1968)
            connect(nt,coords.outputs[0],axes.inputs[0])
            mark=new(nt,'ShaderNodeMath',-1085,1968);mark.operation='GREATER_THAN'
            connect(nt,axes.outputs[1],mark.inputs[0]);mark.inputs[1].default_value=1.
            face=new(nt,'ShaderNodeMixRGB',-858,1878)
            connect(nt,mark.outputs[0],face.inputs[0]);connect(nt,art.outputs[0],face.inputs[1])
            face.inputs[2].default_value=(*INK,1.)
            color=product(nt,face.outputs[0],(.96,.96,.96),-660,1550)
        else:color=product(nt,art.outputs[0],v.outputs[0],-895,1560)
        red=new(nt,'ShaderNodeSeparateColor',-915,1234)
        connect(nt,tex.outputs[0],red.inputs[0])
        relief=new(nt,'ShaderNodeMath',-661,1234);relief.operation='MULTIPLY_ADD'
        connect(nt,red.outputs[0],relief.inputs[0])
        relief.inputs[1].default_value=.462;relief.inputs[2].default_value=.736
        color=product(nt,color,relief.outputs[0],-434,1471)
        mix=new(nt,'ShaderNodeMixRGB',-136,1284)
        coverage=v.outputs[1]
        if field_join(r):
            # Suppress only the amber pixels at the feathered contour.
            # Keep dark writing opaque and the gold nimbus intact.
            def linear(port,a,b,x,y,clamp=True):
                scale=new(nt,'ShaderNodeMath',x,y)
                scale.operation='MULTIPLY_ADD';scale.use_clamp=clamp
                for item,pin in zip((port,a,b),scale.inputs):connect(nt,item,pin)
                return scale.outputs[0]
            rgb=new(nt,'ShaderNodeSeparateColor',-1194,2240)
            connect(nt,art.outputs[0],rgb.inputs[0])
            amber=linear(rgb.outputs[2],-4.6,rgb.outputs[0],-1008,2270,False)
            gold=linear(amber,4.18,-.275*4.18,-792,2270)
            rim=linear(coverage,-5.,5.,-824,2115)
            outside=linear(factor(nt,gold,rim,-566,2244),-1.,1.,-336,2244)
            coverage=factor(nt,coverage,outside,-97,2154)
        if r.get('drawing'):
            sheet=new(nt,'ShaderNodeSeparateColor',-722,1784)
            connect(nt,art.outputs[0],sheet.inputs[0])
            ink=new(nt,'ShaderNodeMath',-533,1784);ink.operation='MULTIPLY_ADD';ink.use_clamp=True
            connect(nt,sheet.outputs[1],ink.inputs[0])
            ink.use_clamp=False
            ink.inputs[1].default_value=-1.8;ink.inputs[2].default_value=1.16
            tint=new(nt,'ShaderNodeMath',-521,1931);tint.operation='SUBTRACT'
            connect(nt,sheet.outputs[0],tint.inputs[0]);connect(nt,sheet.outputs[2],tint.inputs[1])
            wash=new(nt,'ShaderNodeMath',-317,1888);wash.operation='MULTIPLY_ADD';wash.use_clamp=True
            connect(nt,tint.outputs[0],wash.inputs[0]);wash.inputs[1].default_value=1.73
            connect(nt,ink.outputs[0],wash.inputs[2])
            color=product(nt,color,(1.04,1.29,1.67),-244,1476)
            coverage=factor(nt,coverage,wash.outputs[0],-123,1762)
        connect(nt,coverage,mix.inputs[0])
        connect(nt,base,mix.inputs[1]);connect(nt,color,mix.inputs[2])
        base=mix.outputs[0]
    if r.get('weathered'):
        # Blender reflects Y and image V. The deposit field in install.py
        # uses absolute UE centimetres, here the geometry is in metres.
        geo=new(nt,'ShaderNodeNewGeometry',-1514,960)
        axes=new(nt,'ShaderNodeCombineXYZ',-1133,918)
        for k,vec in enumerate(((.0684,-.0719,0.),(-.0014,-.0017,.1071))):
            dot=new(nt,'ShaderNodeVectorMath',-1315,981-193*k)
            dot.operation='DOT_PRODUCT'
            connect(nt,geo.outputs['Position'],dot.inputs[0])
            connect(nt,vec,dot.inputs[1])
            connect(nt,dot.outputs['Value'],axes.inputs[k])
        stain=image(nt,'Mottling',-901,1101,True)
        connect(nt,axes.outputs[0],stain.inputs[0])
        channels=new(nt,'ShaderNodeSeparateColor',-588,1121)
        connect(nt,stain.outputs[0],channels.inputs[0])
        power=new(nt,'ShaderNodeMath',-357,1187);power.operation='MULTIPLY_ADD'
        connect(nt,channels.outputs[0],power.inputs[0])
        power.inputs[1].default_value=.471;power.inputs[2].default_value=.707
        lime=new(nt,'ShaderNodeVectorMath',-142,1276);lime.operation='MULTIPLY_ADD'
        connect(nt,channels.outputs[1],lime.inputs[0]);connect(nt,(.055,.076,.091),lime.inputs[1])
        connect(nt,power.outputs[0],lime.inputs[2])
        base=product(nt,base,lime.outputs[0],116,717)
        gloss=new(nt,'ShaderNodeMath',183,1172);gloss.operation='MULTIPLY_ADD'
        connect(nt,channels.outputs[2],gloss.inputs[0])
        gloss.inputs[1].default_value=.16;gloss.inputs[2].default_value=-.08
        g=new(nt,'ShaderNodeMath',426,846);g.operation='ADD';g.use_clamp=True
        connect(nt,rough,g.inputs[0]);connect(nt,gloss.outputs[0],g.inputs[1])
        rough=g.outputs[0]
    if r.get('patina'):
        # Still-image analogue for salt and wetting. The Unreal graph also
        # weighs projected rain, mould spores, normal response and spray.
        coords=new(nt,'ShaderNodeUVMap',-1570,1590);coords.uv_map='Metres'
        uv=product(nt,coords.outputs[0],(.417,.417,1.),-1360,1590)
        off=new(nt,'ShaderNodeVectorMath',-1140,1590);off.operation='ADD'
        connect(nt,uv,off.inputs[0]);connect(nt,(0.,.583,0.),off.inputs[1])
        patina=image(nt,r['growth'],-942,1671,True)
        connect(nt,off.outputs[0],patina.inputs[0])
        colour=new(nt,'ShaderNodeSeparateColor',-627,1694)
        connect(nt,patina.outputs[0],colour.inputs[0])
        amount=new(nt,'ShaderNodeMath',-389,1683);amount.operation='MULTIPLY_ADD'
        amount.use_clamp=True
        connect(nt,colour.outputs[1],amount.inputs[0])
        amount.inputs[1].default_value=3.17;amount.inputs[2].default_value=-2.329
        specks=factor(nt,amount.outputs[0],.691 if r['patina']=='Wall' else .29,-167,1648)
        mix=new(nt,'ShaderNodeMixRGB',135,1529)
        connect(nt,specks,mix.inputs[0]);connect(nt,base,mix.inputs[1])
        mix.inputs[2].default_value=(.053,.079,.018,1.)
        geo=new(nt,'ShaderNodeNewGeometry',-1187,2134)
        split=new(nt,'ShaderNodeSeparateXYZ',-952,2134)
        connect(nt,geo.outputs['Position'],split.inputs[0])
        wet=new(nt,'ShaderNodeMapRange',-649,2187)
        connect(nt,split.outputs[2],wet.inputs[0])
        wet.inputs[1].default_value=-34.13;wet.inputs[2].default_value=-33.54
        wet.inputs[3].default_value=.364;wet.inputs[4].default_value=1.
        base=product(nt,mix.outputs[0],wet.outputs[0],219,1362)
        rough=factor(nt,rough,wet.outputs[0],352,1179)
    if r.get('marine'):
        P['Transmission Weight'].default_value=.432
        P['IOR'].default_value=1.333
        P['Coat Weight'].default_value=.269
        P['Coat Roughness'].default_value=.082
        mapped.inputs['Strength'].default_value=1.327
    connect(nt,base,P['Base Color'])
    connect(nt,rough,P['Roughness']);connect(nt,metal,P['Metallic'])
    if r.get('glow'):
        if r.get('litWeave'):
            glow=product(nt,v.outputs[0],r['glow'],-379,832)
            connect(nt,product(nt,glow,tex.outputs[0],-129,832),P['Emission Color'])
        else:P['Emission Color'].default_value=tuple(r['glow'])+(1.,)
        P['Emission Strength'].default_value=13. if r.get('sunGlass') else 1.8
    if r.get('sunGlass') and not r.get('both'):
        # Cycles still shades the back of a viewport-culled diffuser.
        # Match the inward face in the game and keep the grille visible
        # to an exterior camera looking through the back of the glass.
        side=new(nt,'ShaderNodeNewGeometry',490,685)
        transparent=new(nt,'ShaderNodeBsdfTransparent',855,49)
        mix=new(nt,'ShaderNodeMixShader',1080,240)
        output=nt.nodes.get('Material Output')
        output.location=(1315,240)
        connect(nt,side.outputs['Backfacing'],mix.inputs[0])
        connect(nt,shader.outputs[0],mix.inputs[1])
        connect(nt,transparent.outputs[0],mix.inputs[2])
        connect(nt,mix.outputs[0],output.inputs['Surface'])
    if r.get('foliage'):
        P['Subsurface Weight'].default_value=.047
        P['Subsurface Scale'].default_value=.016
    if r.get('fine'):
        grain=new(nt,'ShaderNodeUVMap',-1070,-1104);grain.uv_map='Metres'
        grain.label='Secondary detail coordinates'
    return mat
def resize_bounds(key,xyz,yaw,scale):
    low,hi=objects[key]['bbox']
    c=cos(radians(yaw));s=sin(radians(yaw))
    x,y=((hi[i]+low[i])*scale[i]*.5 for i in (0,1))
    r,t=((hi[i]-low[i])*abs(scale[i])*.5 for i in (0,1))
    u=abs(xyz[0]+x*c-y*s-here[0])-(r*abs(c)+t*abs(s))
    v=abs(xyz[1]+x*s+y*c-here[1])-(r*abs(s)+t*abs(c))
    return max(u,0)**2+max(v,0)**2
def mesh(key):
    if key in bpy.data.meshes:return bpy.data.meshes[key]
    r=objects[key]
    with (DATA/(key+'.regia')).open('rb') as f:
        version,verts,tris,count=struct.unpack('<4i',f.read(16))
        assert version==115023 and count==len(r['materials']) and tris==r['triangles']
        v=np.fromfile(f,dtype=vertex,count=verts)
        faces=np.fromfile(f,'<i4',4*tris).reshape(tris,4)
    m=bpy.data.meshes.new(key)
    m['revision']=r['hash']
    m['collision_source']=bool(r['collision'])
    m['UE_nanite']=bool(r['nanite'])
    for label in r['materials']:m.materials.append(material(label))
    # Reverse the axis and leave the binary clockwise vertex order intact.
    coords=v['pos'].copy();coords[:,1]*=-1
    norms=v['normal'].copy();norms[:,1]*=-1
    if key=='Propontis':
        # Match t=0 of the six-component swell. The reference master stores
        # a fixed surface. Animated water and refraction are judged in UE.
        from water_material import COMPONENTS
        fade=v['rgba'][:,3].astype('f')/255.
        offset=np.zeros_like(coords)
        for angle,wavelength,amplitude,phase in COMPONENTS:
            a=radians(angle)
            direction=np.asarray([cos(a),-sin(a)])
            k=2*np.pi/wavelength
            phi=(coords[:,:2]@direction)*k+phase
            dy=(amplitude*fade*np.cos(phi))[:,None]*direction
            offset[:,:2]+=.36*dy
            offset[:,2]+=amplitude*fade*np.sin(phi)
            norms[:,:2]-=k*dy
        coords+=offset
        norms/=np.linalg.norm(norms,axis=1,keepdims=True)
    corners=faces[:,:3].copy().ravel()
    m.vertices.add(verts);m.loops.add(3*tris);m.polygons.add(tris)
    m.vertices.foreach_set('co',coords.ravel())
    m.loops.foreach_set('vertex_index',corners)
    m.polygons.foreach_set('loop_start',np.arange(0,3*tris,3,dtype='i4'))
    m.polygons.foreach_set('material_index',faces[:,3].copy())
    m.polygons.foreach_set('use_smooth',np.ones(tris,dtype='?'))
    m.update(calc_edges=True)
    for field,keyname in [('uv','Surface'),('detail','Metres')]:
        layer=m.uv_layers.new(name=keyname,do_init=False)
        q=v[field][corners].copy();q[:,1]=1.-q[:,1]
        layer.uv.foreach_set('vector',q.ravel())
    m.uv_layers.active_index=0
    m.uv_layers[0].active_render=True
    tint=m.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
    tint.data.foreach_set('color',(v['rgba'].astype('f')/255.).ravel())
    m.normals_split_custom_set_from_vertices(norms)
    m.update()
    return m
def category(name,rows):
    if objects[name]['proxy']:return '90  Ground and clearance'
    if name.startswith(('GlassCarrier','MarketSkiff','LittleCoaster','CargoHatch')):return '51  Ships'
    if name.startswith(('Propontis','PebbleBed','TideStones','ShellBed','MossClump')):return '52  Water and beach'
    if name=='GalataTower':return '52  Genoese tower and later work'
    if name.startswith('Kastellion'):return '51  Byzantine fort and chain'
    if name.startswith(('Mangana','TimberPier','PierLoads','FishQuay','LowerWharf','Landing')):return '50  Landing'
    if name.startswith(('GardenHouse','HouseUpper','HouseLower','WeavingLodging','Domus','House_','Trades','CraftRoom')):return '10  Dwellings and shops'
    if name.startswith(('Fit_','Glazing','Spindle','Candel','Hanging','Polyk')):return '33  Lanterns and chains'
    if name.startswith(('Herb','Shade','Orchard','Sorrel','Twig','Bloom','Fern','Pillar','Spire','Nettle','Shrub','Green','Root')):return '40  Planting'
    if name.startswith(('Aisle','Naos','Gate','Bay_','Apse','Narthex','Nave','GreatDome','Imperial','Templon','Bema','Ambo','Altar','Sacr')):return '21  Great church'
    if rows>1 or max(b-a for a,b in zip(*objects[name]['bbox']))<3.:return '30  Repeated fittings'
    return '20  Building fabric'
def build():
    counts=collections.Counter(row[0] for row in world['actors'])
    accepted=[]
    # The row of rear shutters and cills is a single long mesh. Clipping
    # its twelve individual load-bearing shells by radius independently
    # left orphaned shutters visible from an upper gallery. Keep the
    # reverse elevation intact wherever any stretch is in the selection.
    def nearby(row):
        name,x,y,z,yaw,sx,sy,sz,*_=row
        return resize_bounds(name,(x,y,z),yaw,(sx,sy,sz))<=radius**2
    backs=any(row[0]=='Backs' and nearby(row) for row in world['actors'])
    # Include visible submeshes of the same building under one transform
    # when a balcony or side fitting just crosses the study boundary.
    def home(row):
        match=re.match(r'^(Domus_\d+|House_\d+)(?:_|$)',row[0])
        return (match[1],*row[1:8]) if match else None
    included={home(row) for row in world['actors'] if home(row) and nearby(row)}
    for index,row in enumerate(world['actors']):
        name,x,y,z,yaw,sx,sy,sz,limit,static,style=row
        if not (nearby(row) or (backs and name.startswith('House_')) or home(row) in included):continue
        shape=mesh(name)
        obj=actor(name,shape,category(name,counts[name]),(x,y,z))
        obj.rotation_euler[2]=-radians(yaw);obj.scale=(sx,sy,sz)
        obj['placement']=index;obj['cull_metres']=float(limit)
        if style in ('Wick','DoorWick','HouseGlow'):
            obj['evening_wick']=True
            obj['evening_room']=style=='HouseGlow'
            obj.hide_render=True
        if objects[name]['proxy']:
            obj.hide_render=True;obj.display_type='WIRE';obj.hide_select=True
        accepted.append(index)
        if len(accepted)%1500==0:log('linked',len(accepted),'objects',len(bpy.data.meshes),'meshes')
    # Unreal spawns these objects on entering the level. Show their
    # initial placements in Blender too, including the tavern tables.
    for ware in world.get('wares',{}).get('places',()):
        x,y,z=ware['at']
        if (x-here[0])**2+(y-here[1])**2>radius**2:continue
        name=world['wares']['types'][ware['kind']]['mesh']
        if name not in objects:continue
        piece=actor(name,mesh(name),'32  Loose goods',(x,y,z))
        piece.rotation_euler[2]=-radians(ware['yaw'])
        piece['store']=ware['group']
        piece['ware']=ware['id']
    group('90  Ground and clearance').hide_viewport=True
    group('90  Ground and clearance').hide_render=True
    log('area',here,radius,len(accepted),'placements',len(bpy.data.meshes),'unique meshes',
        sum(len(i.polygons) for i in bpy.data.meshes),'unique triangles')
    return accepted

def direction(pitch,yaw):
    p,y=radians(pitch),radians(yaw)
    return Vector((cos(p)*cos(y),-cos(p)*sin(y),sin(p)))
def light():
    sun=bpy.data.lights.new('Sun over the Regia','SUN')
    sun.energy=5.7;sun.angle=.014;sun.color=(1.,.882,.756)
    m=actor('Sun',sun,'03  Lighting',(here[0],here[1],53.))
    m.rotation_euler=direction(*world['sun']).to_track_quat('-Z','Y').to_euler()
    for i,(x,y,z,kind,watts,reach,temp) in enumerate(world['lights']):
        if dist(here,(x,y))>radius+6.:continue
        data=bpy.data.lights.new(f'{kind} {i:03d}','POINT')
        data.energy=watts*(.716 if kind in ('Oil','Vesper','HouseLamp','DoorLamp') else .083)
        data.color=(1.,.465,.164) if kind in ('Oil','Vesper','HouseLamp','DoorLamp') else (.686,.819,1.)
        data.shadow_soft_size=.126 if kind in ('Oil','Vesper','HouseLamp','DoorLamp') else .986
        if hasattr(data,'use_shadow'):data.use_shadow=False
        data.use_custom_distance=True
        data.cutoff_distance=float(reach)*.01
        obj=actor(data.name,data,'03  Lighting',(x,y,z))
        obj['engine_intensity']=watts;obj['nominal_temperature']=temp
    log('lighting',len(bpy.data.lights))
def cameras():
    groupkeys=list(groups)
    for selection in opt.render:
        if selection.split('.')[0] not in groupkeys:groupkeys.append(selection.split('.')[0])
    for route in groupkeys:
        file=TESTS/(route+'.json')
        if not file.is_file():
            log('no route',route);continue
        for point in json.loads(file.read_text('utf8'))['stops']:
            key,x,y,z,pitch,yaw,wait,warp,night,*angles=point
            label=route+'.'+key
            if key.startswith('_') or (dist((x,y),here)>radius and label not in opt.render):continue
            lens=bpy.data.cameras.new(label)
            lens.sensor_fit='HORIZONTAL'
            lens.sensor_width=36
            lens.angle=radians(angles[0] if angles else 82.)
            lens.display_size=.112;lens.clip_start=.03;lens.clip_end=6200. if route in ('Galata','PalaceFlight','LandmarkFlight','QuarterFlight') else 510.
            c=actor(label,lens,'01  Views',(x,y,z+(1.71 if route=='Plates' else 1.699)))
            c.rotation_euler=direction(pitch,yaw).to_track_quat('-Z','Y').to_euler()
            c['UE_source_route']=route;c['UE_stop']=key
            c['UE_evening']=bool(night);c['UE_warp']=bool(warp)
            c['UE_late']=len(angles)>1 and bool(angles[1])
            if not scene.camera:scene.camera=c
    if opt.render:scene.camera=bpy.data.objects[opt.render[0]]
    group('01  Views').hide_render=True
    log('views',len(bpy.data.cameras))
def save(accepted):
    for item in bpy.data.images:
        if item.source=='FILE':
            path=Path(bpy.path.abspath(item.filepath))
            if not path.is_file():raise ValueError('Missing source '+str(path))
            item.filepath='//'+os.path.relpath(path,MASTERS).replace(os.sep,'/')
    file=MASTERS/((opt.name or opt.area)+'.blend')
    if file.exists():
        sidecar=file.with_suffix('.json')
        if not (opt.replace_generated and sidecar.exists() and json.loads(sidecar.read_text('utf8'))['master_sha256']==hashfile(file)):
            raise FileExistsError(str(file)+' exists. Use a new name for this master.')
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    data={'area':opt.area,'source':scene['source_sha256'],'master_sha256':hashfile(file),
          'radius_m':radius,'centre_UE_xy':here,'meshes':len(bpy.data.meshes),'objects':len(accepted),
          'materials':len(bpy.data.materials),'cameras':[c.name for c in bpy.data.cameras],'placements':accepted}
    file.with_suffix('.json').write_text(json.dumps(data,indent=1),'utf8')
    log('saved',str(file),file.stat().st_size)
def render():
    scene.render.use_persistent_data=True
    for label in opt.render:
        c=scene.camera=bpy.data.objects[label]
        assert c.type=='CAMERA'
        log('render',label)
        night=c['UE_evening']
        late=c.get('UE_late',False)
        for obj in bpy.data.objects:
            if obj.get('evening_wick'):obj.hide_render=not night or bool(late and obj.get('evening_room'))
        for data in bpy.data.lights:
            if 'baseline' not in data:data['baseline']=data.energy
            if not night:
                gain=0. if data.name.startswith(('Vesper','HouseLamp','DoorLamp')) else 1.
            elif data.name.startswith('HouseSky') or late and data.name.startswith('HouseLamp'):gain=0.
            elif late and data.name.startswith('DoorLamp'):gain=.19*1.624
            elif data.type=='SUN':gain=.0091
            else:gain=1.624 if data.name.startswith(('Oil','Vesper','HouseLamp','DoorLamp')) else .081
            data.energy=data['baseline']*gain
        sky.inputs[1].default_value=.063 if night else .563
        # Use a fixed exposure for each area and record the setting.
        exterior=label.endswith(('.Yard','.Gallery','.Doorpost','.Facade','.Balcony','.WalkUp','.View'))
        shade=label.startswith('Lattice.') or label in ('Rears.Joint','Rears.Vine','Rears.LowSun','Rears.Spice','Rears.Awning','Rears.UpperStore','Rears.Mercer')
        scene.view_settings.exposure=opt.exposure-(1.26 if exterior else 0.)+(.69 if shade else 0.)
        log('stop exposure',label,scene.view_settings.exposure)
        scene.render.filepath=str(out/(label+'.png'))
        bpy.ops.render.render(write_still=True)
        if not Path(scene.render.filepath).is_file():raise RuntimeError('No image')
        log('wrote',scene.render.filepath)
if __name__=='__main__':
    a=build();light();cameras()
    if not opt.preview:save(a)
    render();log('finished')

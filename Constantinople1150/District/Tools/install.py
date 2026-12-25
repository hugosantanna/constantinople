"""Unreal 5.9 Python commandlet for the Hagia Sophia district.
All generated editor assets live under this project's /Game. Rebuilds are
incremental and do not edit the engine or another project's packages.
"""
import unreal as u
from pathlib import Path
import os,sys,json,hashlib,time
from collections import defaultdict
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from surface_policy import addressing, check_architecture
from glass_pigment import field_join,lettering,INK,TINT
import mese_rig
import shops_light
import mese_room_fill
lib=u.EditorAssetLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
edit=u.MaterialEditingLibrary
factory=u.AssetToolsHelpers.get_asset_tools()
V,R,C=u.Vector,u.Rotator,u.LinearColor
data=root/'Art'/'Scene'
first_hill=os.environ.get('REGIA_FIRST_HILL')=='1'
layout=root/'Checks'/'Campaign'/'Scene' if first_hill else data
world=json.loads((layout/'world.json').read_text(encoding='utf8'))
galata_walk=os.environ.get('REGIA_GALATA_WALK')=='1'
shared_sources={}
shared_textures={}
if galata_walk:
    if first_hill:
        raise ValueError('The Galata walking test requires the full-city scene')
    from galata_walk import overlay, LEVEL, ENTRY, sha, write
    bank = root / ENTRY.parent
    receipt = sha(bank / 'Bundle.json')
    shared_sources,shared_textures=overlay(world,root)
if first_hill and world['campaign']['source']!=hashlib.sha256((data/'world.json').read_bytes()).hexdigest():
    raise RuntimeError('The full city has changed. Bake First Hill again before importing.')
rooms={}
models=world['meshes'].copy()
for name,digest in world.get('interiors',{}).items():
    if not first_hill or not name.startswith('FH_') or not name.replace('_','').isalnum():
        raise ValueError('Invalid First Hill level '+name)
    payload=(layout/(name+'.json')).read_bytes()
    if hashlib.sha256(payload).hexdigest()!=digest:
        raise ValueError('Stale First Hill level '+name)
    part=json.loads(payload)
    assert not set(models).intersection(part['meshes']),name
    models.update(part['meshes'])
    rooms[name]=part
check_architecture(models,world['materials'])
memo=root/'Saved'/'MaterialCache.json'
cache=json.loads(memo.read_text(encoding='utf8')) if memo.exists() else {}
MESHES=os.environ.get('REGIA_REIMPORT_MESHES')=='1'
SURFACES=os.environ.get('REGIA_REIMPORT_SURFACES')=='1'
target='/Game/OldCity/FirstHill' if first_hill else '/Game/OldCity/HagiaSophia'
if galata_walk:target=LEVEL
matfolder='/Game/Minerals/'
texfolder='/Game/Surfaces/'
meshfolder='/Game/Architecture/'
def info(text):u.log('REGIA '+str(text))
def savecache():
    tmp=memo.with_suffix('.tmp');tmp.write_text(json.dumps(cache,indent=1),encoding='utf8');tmp.replace(memo)
def lookup(path):
    return lib.load_asset(path) if lib.does_asset_exist(path) else None
def save(asset):
    assert asset and lib.save_loaded_asset(asset,False),'Could not save '+str(asset)
def setprops(obj,**values):
    for key,val in values.items():obj.set_editor_property(key,val)
    return obj
def req(condition,msg='Operation failed'):
    if not condition:raise RuntimeError(msg)
def asset(source,dest):
    task=setprops(u.AssetImportTask(),filename=str(source),automated=True,save=False,replace_existing=True,destination_path=dest)
    factory.import_asset_tasks([task])
    result=task.get_objects()
    if not result:raise RuntimeError('Failed to import '+source.name)
    return result[0]
def stamp(source):
    return str(source.stat().st_mtime_ns)+'_'+str(source.stat().st_size)
info('building '+str(len(models))+' models')
def sound_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

# Keep the actual imported bytes paired with the source. A re-synthesised
# sound can have the same name, byte length and timestamp as an earlier take.
sound_records={}
for f in sorted((root/'Art'/'Sound').glob('*.wav')):
    key='/Game/Soundscapes/'+f.stem
    dest=root/'Content'/'Soundscapes'/(f.stem+'.uasset')
    source_hash=sound_hash(f)
    record=dict(source=source_hash,asset=sound_hash(dest) if dest.is_file() else None)
    if not record['asset'] or cache.get(key)!=record or not lib.does_asset_exist(key):
        wave=asset(f,'/Game/Soundscapes')
        if f.stem.startswith('Air') or f.stem.startswith('Loop'):wave.set_editor_property('looping',True)
        save(wave)
        req(sound_hash(f)==source_hash,'Sound changed during import: '+f.name)
        record['asset']=sound_hash(dest)
        cache[key]=record
    sound_records[f.stem]=record
savecache()
guide_files=sorted((root/'Art'/'Guide').glob('*.png'))
if first_hill:
    pages=[layout.parent/'Guide'/('FH'+key+'.png') for key in
           ('PlanEN','PlanPT','ResidentEN','ResidentPT','ManganaBelow','Neighbourhood','PlaceEN','PlacePT')]
    req(all(f.is_file() for f in pages),'Missing First Hill guide plates')
    guide_files.extend(pages)
for f in guide_files:
    key='/Game/Guide/'+f.stem
    sig='GUI1_'+stamp(f)
    if cache.get(key)==sig and lib.does_asset_exist(key):continue
    page=asset(f,'/Game/Guide')
    req(isinstance(page,u.Texture2D),'guide file '+str(f))
    setprops(page,compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,
        srgb=True,never_stream=True,lod_group=u.TextureGroup.TEXTUREGROUP_UI,
        mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    save(page)
    cache[key]=sig
savecache()
textures={}
def texture(name,kind):
    if name in textures:return textures[name]
    ident=texfolder+name
    path=shared_textures.get(name,root/'Art'/'Textures'/(name+'.png'))
    x,y,pinned,version=addressing(name,kind)
    sig=stamp(path)+'_'+kind+version
    if not SURFACES and cache.get(ident)==sig and lib.does_asset_exist(ident):
        textures[name]=lib.load_asset(ident)
        return textures[name]
    info('surface '+name+' '+kind)
    obj=asset(path,texfolder.rstrip('/'))
    assert isinstance(obj,u.Texture2D),obj
    if kind=='Normal':
        setprops(obj,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False,flip_green_channel=False)
    elif kind=='Masks':
        setprops(obj,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
    else:
        setprops(obj,compression_settings=u.TextureCompressionSettings.TC_DEFAULT,srgb=True)
    # Reimport preserves previous address modes unless explicitly reset.
    # Only the painted plates and the close vault colours stay resident.
    addr={'wrap':u.TextureAddress.TA_WRAP,'clamp':u.TextureAddress.TA_CLAMP}
    setprops(obj,address_x=addr[x],address_y=addr[y],never_stream=pinned)
    req(obj.get_editor_property('address_x')==addr[x] and
        obj.get_editor_property('address_y')==addr[y],'Texture addressing '+name)
    save(obj)
    textures[name]=obj
    cache[ident]=sig;savecache()
    return obj
for recipe in world['materials'].values():
    for field,kind in [('colorMap','Color'),('normalMap','Normal'),('armMap','Masks')]:
        if field in recipe:texture(recipe[field],kind)
    if recipe.get('fine'):
        for key,kind in [('Fine_Grain_N','Normal'),('Fine_Marble_N','Normal'),('Fine_Mask','Masks')]:texture(key,kind)
    if recipe.get('weathered'):texture('Mottling','Masks')
    if recipe.get('laneWear'):
        from street_material import prepare as prepare_ground
        prepare_ground(texture,recipe['laneWear'])
    if recipe.get('patina'):
        texture(recipe['growth'],'Masks')
        texture('MossFace_N','Normal')
    if recipe.get('marine'):
        texture(recipe['marine']['foam'],'Masks')
        texture(recipe['marine']['distance'],'Masks')
        if recipe['marine'].get('outer'):texture(recipe['marine']['outer'],'Masks')
    if recipe.get('mosaic'):texture(recipe['mosaic'],'Color')
    if recipe.get('stableInk'):texture(recipe['stableInk'],'Color')
    if recipe.get('face'):
        texture('Visage_N','Normal')
        texture('Visage_M','Masks')
    if recipe.get('relief'):
        atlas=recipe.get('streetRelief','Expression')
        texture(atlas+'_M','Masks')
        texture(atlas+'_N','Normal')
    if recipe.get('roadway'):
        texture('MeseDrainage03','Masks')
        texture('Fine_Grain_N','Normal')
        texture('Fine_Mask','Masks')
u.CityFabric.finish_construction()
info('surface library prepared')
def output(pair):
    if isinstance(pair,tuple):return pair
    return pair,''
def wire(src,dst,socket):
    node,key=output(src)
    ok=edit.connect_material_expressions(node,key,dst,socket)
    if not ok:raise RuntimeError('Wire '+str(node)+'/'+key+' to '+str(dst)+'/'+socket)
def plug(src,key):
    node,socket=output(src)
    req(edit.connect_material_property(node,socket,getattr(u.MaterialProperty,'MP_'+key)),key)
def const(v,col=1):
    if isinstance(v,(int,float)):return expr('Constant',col,r=float(v))
    return expr('Constant3Vector',col,constant=C(*v,1.))
def node(arg):
    if isinstance(arg,(int,float,list)):return const(arg)
    return arg
def op(typename,a,b=None,col=3):
    out=expr(typename,col)
    wire(node(a),out,'A' if b is not None else '')
    if b is not None:wire(node(b),out,'B')
    return out
def mul(a,b,col=3):return op('Multiply',a,b,col)
def add(a,b,col=4):return op('Add',a,b,col)
def sample(kind,title,value,detailUV=False):
    if title:
        out=expr('TextureSampleParameter2D',1,parameter_name=title)
    else:out=expr('TextureSample',1)
    setprops(out,texture=textures[value],sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind.upper()))
    if detailUV:wire(detailUV,out,'UVs')
    return out
def scalar(name,value):
    return expr('ScalarParameter',1,parameter_name=name,default_value=float(value))
def vector(name,value):
    return expr('VectorParameter',1,parameter_name=name,default_value=C(*value,1.))
def expr(kind,col,**kwargs):
    row=nextrow[col];nextrow[col]+=1
    n=edit.create_material_expression(master,getattr(u,'MaterialExpression'+kind),-2600+col*265,-920+row*255)
    if not n:raise RuntimeError('Node class unavailable '+kind)
    return setprops(n,**kwargs)
def makeparent(label,r):
    global master,nextrow
    path=matfolder+label
    master=lookup(path)
    if master and not SURFACES and cache.get(path)==version:return master
    info('master '+label)
    nextrow=defaultdict(int)
    if not master:master=factory.create_asset(label,matfolder.rstrip('/'),u.Material,u.MaterialFactoryNew())
    else:edit.delete_all_material_expressions(master)
    setprops(master,two_sided=bool(r.get('both',False)))
    if r.get('haze'):
        # Smoke and flour of the Mese bakery. A volume has no surface
        # inputs, so the graph below does not apply.
        import mese_haze
        mese_haze.build(globals())
        save(master)
        cache[path]=version
        savecache()
        return master
    if r.get('thin'):
        setprops(master,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,translucency_lighting_mode=u.TranslucencyLightingMode.TLM_SURFACE)
        plug(scalar('Clarity',.34),'OPACITY')
    if r.get('cutout'):setprops(master,blend_mode=u.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.39)
    if r.get('groveMask'):
        # Only the four grove night costumes use this transition. A plain
        # actor without custom data is solid, including those in the crypt.
        setprops(master,blend_mode=u.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.5)
        dissolve=expr('ScalarParameter',1,parameter_name='GroveDissolve',default_value=0.,
                      use_custom_primitive_data=True,primitive_data_index=0)
        pixel=expr('ScreenPosition',0)
        x=expr('ComponentMask',1,r=True,g=False,b=False,a=False)
        y=expr('ComponentMask',1,r=False,g=True,b=False,a=False)
        wire((pixel,'PixelPosition'),x,'')
        wire((pixel,'PixelPosition'),y,'')
        # Stationary interleaved gradient noise in screen pixels. No new
        # textures or per-figure dynamic material instances are required.
        seed=add(mul(x,.06711056,2),mul(y,.00583715,2),3)
        noise=op('Frac',mul(52.982,op('Frac',seed,col=4),5),col=6)
        plug(add(add(noise,.5,7),mul(dissolve,-1.,6),8),'OPACITY_MASK')
    if r.get('foliage'):setprops(master,shading_model=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    v=expr('VertexColor',2)
    pigment=vector('Pigment',[1.,1.,1.])
    base=mul(pigment,v,3)
    rough=scalar('Roughness',1.)
    metal=scalar('Metallic',0.)
    normal=None
    glass=r.get('colorMap')=='Smalt_C'
    offering=r.get('mosaic')=='Panel_Vestibule_C'
    texUV=expr('TextureCoordinate',0,u_tiling=2.034,v_tiling=2.034) if glass else None
    if r.get('colorMap'):
        color=sample('Color','Albedo',r['colorMap'],texUV)
        body=color
        if glass:
            # Tiling a scanned light gradient paints giant dark squares on
            # otherwise continuous gold. Subtract a low frequency estimate
            # while preserving the measured mean and individual facets.
            low=sample('Color','','Smalt_C',texUV)
            setprops(low,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL,const_mip_value=6)
            # A slightly sharper mip supplies more of the narrow bedding
            # line when a cube covers just two or three screen pixels.
            setprops(color,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_BIAS,const_mip_value=-1)
            delta=add(color,mul(low,-1.,4),5)
            body=op('Saturate',add(mul(delta,1.24,5),[.58837,.32189,.05340],6),col=7)
        base=mul(base,body,4)
        if r.get('cutout'):plug((color,'A'),'OPACITY_MASK')
    if r.get('normalMap'):
        normal=sample('Normal','Relief',r['normalMap'],texUV)
        if r.get('marine'):
            from water_material import build as make_water
            base,rough,normal=make_water(globals(),r,base,rough,normal,v)
    if r.get('armMap'):
        mask=sample('Masks','Properties',r['armMap'],texUV)
        if not offering and not r.get('laneWear'):plug((mask,'R'),'AMBIENT_OCCLUSION')
        rough=mul((mask,'G'),rough)
        metal=mul((mask,'B'),metal)
    if r.get('stableInk'):
        # Flat painted marks share the relief of the wood and lime behind
        # them. The figure has its own colour, aged by the underlying grain.
        coords=expr('TextureCoordinate',0,coordinate_index=1)
        ink=sample('Color','StableInk',r['stableInk'],coords)
        wear=op('Saturate',add(.73,mul((color,'R'),.49,4),5),col=6)
        mix=expr('LinearInterpolate',7)
        wire(base,mix,'A')
        wire(mul(ink,v,4),mix,'B')
        wire(mul((ink,'A'),wear,6),mix,'Alpha')
        base=mix
    if offering:
        import donor_field
        base,normal,rough,metal=donor_field.build(globals(),r,v)
    elif r.get('mosaic'):
        # The image only changes pigment on the glass. One continuous
        # normal, dirt response and gloss cross the entire lining.
        coords=expr('TextureCoordinate',0,coordinate_index=1)
        image=sample('Color','Inlay',r['mosaic'],coords)
        relief=add(.736,mul((color,'R'),.462,3),4)
        if lettering(r):
            # UV1 projects the plate. A negative second coordinate
            # denotes a letter cut directly into the same field of glass.
            # Restore the blue or green ground. The reconstructed bishops'
            # inscriptions follow the same visibility as their portraits.
            base=mul(base,list(TINT),6)
            uvY=expr('ComponentMask',1,r=False,g=True,b=False,a=False)
            wire(coords,uvY,'')
            ink=op('Saturate',mul(uvY,-1.,2),col=3)
            face=expr('LinearInterpolate',5)
            wire(image,face,'A')
            wire(const(list(INK)),face,'B')
            wire(ink,face,'Alpha')
            figure=mul(mul(face,.96,6),relief,7)
        else:figure=mul(mul(image,v,4),relief,5)
        coverage=mul((v,'A'),scalar('ShowImage',1.),4)
        if field_join(r):
            # The warm tones outside the outline carry illustrative tiles
            # at an unrelated scale. Use the actual lining in these areas,
            # including between wing and staff. Vertex alpha isolates the
            # transition, protecting gold haloes and the Child's vesture.
            rim=op('Saturate',add(5.,mul((v,'A'),-5.,4),5),col=6)
            amber=add((image,'R'),mul((image,'B'),-4.6,4),5)
            gold=op('Saturate',mul(add(amber,-.275,5),4.18,6),col=7)
            coverage=mul(coverage,add(1.,mul(mul(rim,gold,7),-1.,7),8),8)
        if r.get('drawing'):
            # Fossati watercolours. Pale paper lets the gold shine through.
            # Ochre wash and lime ground have similar luminance. Isolate
            # the yellow/red pigments by chroma as well as the dark ink.
            tint=add((image,'R'),mul((image,'B'),-1.,4),5)
            line=add(1.16,mul((image,'G'),-1.8,4),5)
            ink=op('Saturate',add(line,mul(tint,1.73,5),6),col=6)
            figure=mul(figure,[1.04,1.29,1.67],6)
            coverage=mul(coverage,ink,6)
        blend=expr('LinearInterpolate',6)
        wire(base,blend,'A');wire(figure,blend,'B');wire(coverage,blend,'Alpha')
        base=blend
    if r.get('fine'):
        # UV1 is calibrated by object before import. Rougher surfaces receive
        # coarser grain. The jitter pass is omitted to keep inlay edges crisp.
        detail=expr('TextureCoordinate',0,coordinate_index=1)
        grain=sample('Normal','','Fine_Grain_N',detail)
        micro=sample('Normal','','Fine_Marble_N',detail)
        dust=sample('Masks','','Fine_Mask',detail)
        matte=op('Saturate',mul(add(rough,-.50,4),1./.35,5),col=6)
        smooth=mul(mul(matte,matte,6),add(3.,mul(matte,-2.,6),7),7)
        layer=expr('LinearInterpolate',7)
        wire(micro,layer,'A');wire(grain,layer,'B');wire(smooth,layer,'Alpha')
        normal=op('Normalize',add(normal or [0.,0.,1.],mul(layer,[1.,1.,0.],7),8),col=9)
        rough=op('Saturate',add(rough,mul(add((dust,'R'),-.5,4),.36,5),6),col=7)
        base=mul(base,mul(add(.89,mul((dust,'G'),.22,4),5),(dust,'B'),6),7)
    if r.get('weathered'):
        # An oblique world-space projection gives different lime, rain and
        # exposure over every bay. One extra lookup per weathered material.
        pos=expr('WorldPosition',0)
        x=op('DotProduct',pos,[.000684,.000719,0.],1)
        y=op('DotProduct',pos,[.000014,-.000017,-.001071],1)
        coords=op('AppendVector',x,y,2)
        deposits=sample('Masks','','Mottling',coords)
        level=add(.707,mul((deposits,'R'),.471,4),5)
        lime=mul((deposits,'G'),[.055,.076,.091],5)
        base=mul(base,add(level,lime,6),7)
        rough=op('Saturate',add(rough,mul(add((deposits,'B'),-.5,4),.16,5),6),col=7)
    if r.get('face'):
        # A low scatter radius preserves the shape of the lids and lip.
        setprops(master,shading_model=u.MaterialShadingModel.MSM_SUBSURFACE)
        coord=expr('TextureCoordinate',0,u_tiling=17.3,v_tiling=17.3)
        pores=sample('Masks','','Visage_M',coord)
        normal=sample('Normal','','Visage_N',coord)
        rough=op('Saturate',mul((pores,'G'),rough),col=6)
        base=mul(base,add(.918,mul((pores,'B'),.17),4),5)
        if r.get('relief'):
            face=expr('TextureCoordinate',0,coordinate_index=1)
            atlas=r.get('streetRelief','Expression')
            tone=sample('Masks','',atlas+'_M',face)
            slope=sample('Normal','',atlas+'_N',face)
            # The upper neck and both hands use the original pore chart.
            # Local marks follow the expression on the rig's second UV.
            k=(v,'A')
            dy=mul(add((tone,'G'),-.19),[-.082,-.619,-.718],4)
            dx=mul(add((tone,'R'),-.14),[-.946,-1.,-1.],4)
            base=mul(base,op('Saturate',add(1.,mul(add(dx,dy,5),k,6),6),col=7),8)
            depth=.674 if r.get('streetRelief') else .488
            weight=mul(k,[depth,depth,0.],4)
            normal=op('Normalize',add(normal,mul(slope,weight,5),6),col=7)
            rough=op('Saturate',add(rough,mul(mul(k,-.636),add((tone,'B'),-.42),5),6),col=7)
        plug(mul(base,[.59,.189,.102],7),'SUBSURFACE_COLOR')
        plug(scalar('SkinDensity',.876),'OPACITY')
        plug(scalar('Reflection',.326),'SPECULAR')
    if r.get('nap'):
        setprops(master,shading_model=u.MaterialShadingModel.MSM_CLOTH)
        plug(mul(base,[.64,.56,.52],7),'SUBSURFACE_COLOR')
        plug(scalar('Wool',.46),'CUSTOM_DATA0')
    if r.get('roadway'):
        # The second UV set is laid out once over the Mese and porticoes.
        # Large-scale deposits and water meet across individual paving joints.
        chart=expr('TextureCoordinate',0,coordinate_index=1)
        track=sample('Masks','','MeseDrainage03',chart)
        grainuv=expr('TextureCoordinate',0,u_tiling=4.97,v_tiling=4.97)
        stone=sample('Normal','','Fine_Grain_N',grainuv)
        pits=sample('Masks','','Fine_Mask',grainuv)
        worn=op('Saturate',add((track,'G'),mul(add((pits,'R'),-.51),.407),4),col=5)
        colour=add([1.,1.,1.],mul((track,'B'),[-.125,-.166,-.293],4),5)
        base=mul(mul(base,colour,6),mul((track,'R'),add(.859,mul((pits,'G'),.282),4),5),7)
        normal=op('Normalize',add(normal,mul(mul(stone,[.897,.897,0.],5),worn,6),8),col=9)
        rough=op('Saturate',add(.079,mul(rough,worn,5),6),col=7)
    if r.get('flour'):
        mealuv=expr('TextureCoordinate',0,u_tiling=1.79,v_tiling=1.79)
        meal=sample('Masks','','Fine_Mask',mealuv)
        powder=op('Saturate',add(mul((meal,'G'),2.67),-.959),col=4)
        if r.get('person'):
            veil=mul(powder,.217)
        else:
            veil=mul(powder,(v,'A'))
        dusted=expr('LinearInterpolate',7)
        wire(base,dusted,'A');wire(const([.747,.591,.354]),dusted,'B');wire(veil,dusted,'Alpha')
        base=dusted
        rough=op('Saturate',add(mul(rough,.891),mul(veil,.267)),col=7)
    if r.get('wind') or r.get('fire') or r.get('dust'):
        # World position in centimetres. Stable phase at attached edges and
        # a coherent wind across different meshes. Only loose ends move.
        loc=expr('WorldPosition',0)
        clock=expr('Time',0)
        loose=(v,'A')
        def wave(velocity,wavelength):
            phase=add(op('DotProduct',loc,wavelength,1),mul(clock,velocity,1),2)
            return op('Sine',phase,col=3)
        if r.get('wind'):
            # Long gusts lift the loose edge with a short lag in the
            # crosswind. The spar and the rope remain fixed at alpha zero.
            breeze=wave(.348,[.0016,.0012,.00075])
            curl=wave(.836,[.00473,-.00328,-.00317])
            hem=wave(1.163,[.01364,-.00706,-.00467])
            gust=add(.743,mul(wave(.129,[.000271,.000087,.000163]),.251,4),5)
            across=add(mul(breeze,[3.14,7.652,2.95]),mul(curl,[-1.12,2.17,2.04]),5)
            motion=add(mul(gust,across,6),mul(hem,[.404,1.42,1.01],5),7)
            plug(mul(motion,loose,8),'WORLD_POSITION_OFFSET')
        elif r.get('fire'):
            lift=wave(2.783,[.041,-.0182,-.00934])
            jet=wave(4.16,[-.062,.037,-.0121])
            roll=wave(1.379,[-.013,.021,-.00231])
            motion=add(add(mul(lift,[2.513,.57,4.702]),mul(jet,[-.932,1.641,1.772]),4),mul(roll,[1.708,1.06,3.37]),5)
            plug(mul(motion,loose,6),'WORLD_POSITION_OFFSET')
            setprops(master,shading_model=u.MaterialShadingModel.MSM_UNLIT)
            hot=mul(v,add(1.,add(mul(lift,.208),mul(roll,.34))),5)
            warm=add(mul(hot,[2.86,.127,.0031]),mul(mul(hot,hot),[2.92,1.371,.116]),7)
            plug(warm,'EMISSIVE_COLOR')
        else:
            rise=wave(.215,[.003,-.00331,.00238])
            drift=wave(.154,[.00267,-.003,.00366])
            sway=wave(.387,[.00861,.00241,.00345])
            pulse=wave(.415,[.013,-.021,.0042])
            motion=add(add(mul(rise,[12.,5.1,9.41]),mul(drift,[4.,2.3,8.5]),5),mul(sway,[3.71,5.9,1.8]),6)
            plug(mul(motion,add(.523,mul(loose,.452),4),7),'WORLD_POSITION_OFFSET')
            plug(mul(mul(v,add(.217,mul(.207,pulse))),[1.93,1.49,1.05],5),'EMISSIVE_COLOR')
    if r.get('brand'):
        import tow_fire
        tow_fire.build(globals(),v)
    if r.get('patina'):
        from water_material import growth
        base,rough,normal=growth(globals(),r,base,rough,normal)
    if r.get('laneWear'):
        from street_material import build as make_ground
        base,rough,normal,ground_ao=make_ground(globals(),r['laneWear'],base,rough,normal,(mask,'R'))
        plug(ground_ao,'AMBIENT_OCCLUSION')
    if r.get('castPatina'):
        # The new Justinian uses vertex albedo. Its alpha is oxidised
        # coverage, from polished alloy to a rough, porous crust.
        rough=add(rough,mul((v,'A'),.48,4),5)
        metal=add(metal,mul((v,'A'),-.78,4),5)
    if normal:plug(normal,'NORMAL')
    plug(rough,'ROUGHNESS')
    plug(metal,'METALLIC')
    plug(base,'BASE_COLOR')
    if r.get('sunGlass'):
        tint=mul(vector('Glow',[1.,.3,.1]),v,5)
        daylight=expr('AtmosphericLightColor',2)
        plug(mul(daylight,tint,6),'EMISSIVE_COLOR')
    elif r.get('litWeave'):
        glow=mul(vector('Glow',[1.,.3,.1]),v,5)
        plug(mul(glow,color,6),'EMISSIVE_COLOR')
    elif r.get('glow'):plug(vector('Glow',[1.,.3,.1]),'EMISSIVE_COLOR')
    if r.get('foliage'):plug(mul(base,.45,7),'SUBSURFACE_COLOR')
    if r.get('person'):
        edit.set_base_material_usage(master,u.MaterialUsage.MATUSAGE_SKELETAL_MESH,True)
    elif not r.get('brand'):
        edit.set_base_material_usage(master,u.MaterialUsage.MATUSAGE_NANITE,True)
        edit.set_base_material_usage(master,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES,True)
    # Recompilation requires a renderer. Material graphs are saved here and
    # compiled by the next rendering or cook pass.
    if os.environ.get('REGIA_PREVIEW_SHADERS')=='1':edit.recompile_material(master)
    save(master)
    cache[path]=version
    savecache()
    return master
parents={}
materials={}
version='Finish_v01'
def use(name,r):
    key=matfolder+'MI_'+name
    if r.get('person') and name in ('GroveMarrow','GroveSackcloth','GroveScale','GroveCold','GroveEmber'):
        r=dict(r,groveMask=True)
    label='M_Stone'+''.join('_'+tag for field,tag in [('colorMap','C'),('normalMap','N'),('armMap','M'),('fine','Detail'),('glow','Glow'),('both','Shell'),('cutout','Mask'),('foliage','Leaf'),('thin','Glass'),('sunGlass','SunGlass')] if r.get(field))
    sig=hashlib.sha256((version+json.dumps(r,sort_keys=True)).encode()).hexdigest()
    if r.get('colorMap')=='Smalt_C':
        label+='_Tessera02'
        sig+='-glass02'
        if field_join(r):
            label+='_Contour01'
            sig+='-contour01'
        if lettering(r):
            label+='_Bishop01'
            sig+='-bishop01'
    if r.get('colorMap')=='DonorGlass_C':
        # UV0 follows the small, individually sloped cuts in this plate.
        # Unlike the repeating ground it must be sampled at unit scale.
        label+='_PortraitGlass01'
        sig+='-portraitglass01'
    if r.get('mosaic')=='Panel_Vestibule_C':
        import donor_field
        variant=donor_field.signature()
        label+='_Offering'+variant
        sig+='-offering'+variant
    if r.get('marine'):
        label+='_Strait03'
        sig+='-strait03'
    if r.get('patina'):
        label+='_Littoral01'+r['patina']
        sig+='-littoral01'
    if r.get('castPatina'):
        label+='_CastPatina01'
        sig+='-cast-patina01'
    if r.get('litWeave'):label+='_Veil'
    if r.get('weathered'):label+='_Weather01'
    if r.get('person'):label+='_Portrayal'
    if r.get('groveMask'):label+='_GroveMask01'
    if r.get('face'):label+='_Visage'
    if r.get('streetRelief'):
        label+='_'+r['streetRelief']
        sig+='-'+r['streetRelief']
    elif r.get('relief'):label+='_Expression01'
    if r.get('nap'):label+='_Wool'
    if r.get('flour'):label+='_Dusting01'
    if r.get('mosaic'):
        label+='_Mosaic02'
        sig+='-coverage02'
    if r.get('stableInk'):
        label+='_StableInk01'
        sig+='-stableink01'
    if r.get('drawing'):
        label+='_Survey02'
        sig+='-survey02'
    if r.get('wind'):
        label+='_Wind02'
        sig+='-wind02'
    if r.get('fire'):label+='_Gas02'
    if r.get('brand'):
        import tow_fire
        revision=hashlib.sha256(tow_fire.VOLUME.encode()).hexdigest()[:9]
        label+='_Torch'+revision
        sig+='-torch'+revision
    if r.get('dust'):label+='_Dust01'
    if r.get('haze'):
        import mese_haze
        label+='_Haze'+mese_haze.REVISION
        sig+='-haze'+mese_haze.REVISION
    if r.get('roadway'):label+='_SurfaceWater03'
    if r.get('laneWear'):
        from street_material import signature as ground_signature
        variant=ground_signature(r['laneWear'])
        label+='_Street'+variant
        sig+='-street'+variant
    if label not in parents:parents[label]=makeparent(label,r)
    mi=lookup(key)
    if mi and cache.get(key)==sig and not SURFACES:return mi
    if not mi:mi=factory.create_asset('MI_'+name,matfolder.rstrip('/'),u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(mi,parents[label])
    for field,title in [('colorMap','Albedo'),('normalMap','Relief'),('armMap','Properties'),('mosaic','Inlay'),
                        ('stableInk','StableInk')]:
        if field in r:req(edit.set_material_instance_texture_parameter_value(mi,title,textures[r[field]]),title)
    req(edit.set_material_instance_vector_parameter_value(mi,'Pigment',C(*r['color'],1.)),'pigment')
    if r.get('thin'):req(edit.set_material_instance_scalar_parameter_value(mi,'Clarity',float(r.get('opacity',.34))),'clarity')
    if r.get('glow'):req(edit.set_material_instance_vector_parameter_value(mi,'Glow',C(*r['glow'],1.)),'glow')
    for field,title in [('rough','Roughness'),('metal','Metallic')]:
        req(edit.set_material_instance_scalar_parameter_value(mi,title,float(r[field])),title)
    edit.update_material_instance(mi)
    save(mi)
    cache[key]=sig
    return mi
for name,r in world['materials'].items():materials[name]=use(name,r)
savecache()
info('ready '+str(len(materials))+' materials in '+str(len(parents))+' families')
from vault_outline import install as install_vault_outline
install_vault_outline(globals())
meshes={}
pending=[]
def commit():
    if not pending:return
    u.CityFabric.finish_construction()
    for path,mesh,sig in pending:
        save(mesh)
        cache[path]=sig
    pending.clear();savecache()
# Cold starts can show the coarsest Nanite page for several seconds. Keep
# the arch and its order legible before the first stream. The arrival and
# loft share a smaller budget. All other pieces retain engine defaults.
opening_kb={'Milion':2048,'MilionOrder':128,'Augustaion':512,'FH_Justinian':512,
            'TimberPier':512,'FH_ManganaHome':512,'FH_ManganaFittings':256}
if first_hill:
    for key in opening_kb:
        req(key in models and models[key]['nanite'],'First Hill opening mesh '+key)
    info('opening mesh targets '+str(sum(opening_kb.values()))+' KiB')
for name,r in models.items():
    path=meshfolder+name
    obj=lookup(path)
    # Version 04 supplies the tangent basis and keeps an undamaged fallback mesh.
    resident=opening_kb.get(name,0) if r['nanite'] else 0
    sig='04'+r['hash']+(f':root{resident}' if resident else '')
    if not obj or MESHES or cache.get(path)!=sig:
        hulls=r.get('convex',[])
        points=[V(*point) for hull in hulls for point in hull]
        origin=shared_sources.get(name,(layout if name.startswith('FH_') else data)/(name+'.regia'))
        obj=u.CityFabric.import_piece(name,str(origin),
                                      [materials[k] for k in r['materials']],r['nanite'],r['collision'],r['df'],
                                      points,[len(h) for h in hulls],resident)
        req(obj,'import '+name)
        pending.append((path,obj,sig))
        if len(pending)>=8:commit()
    meshes[name]=obj
commit()
info('all static meshes ready')
people=[]
trial=world.get('trialCostume') if os.environ.get('REGIA_TRIAL_COSTUME')=='1' else None
horse=world.get('riding',{}).get('horse') if galata_walk else None
if galata_walk:
    req(horse and horse['key']=='GT_RidingHorse' and horse['bones']==49,'Missing the Galata bay')
    req(sha(bank/'Scene/GT_RidingHorse.person')==world['riding']['model_sha256'],'Stale horse')
for rec in world.get('people',[])+([trial] if trial else [])+([horse] if horse else []):
    key=rec['key']
    name='P_'+key+'_'+rec['hash'][:12]+'_01'
    obj=lookup('/Game/People/'+name)
    if not obj:
        info('resident '+key)
        directory=bank/'Scene' if rec is horse else (layout if key.startswith('FH_') else data)
        obj=u.CityFabric.import_resident(name,str(directory/(key+'.person')),[materials[k] for k in rec['materials']])
        req(obj,'import skeletal '+key)
        u.CityFabric.finish_construction()
        rig=obj.get_editor_property('skeleton')
        req(rig,'skeleton '+key)
        save(rig)
        save(obj)
    if rec is horse:horse_mesh=obj
    elif rec is trial:trial_mesh=obj
    else:people.append(obj)
if people:info('resident assets ready '+str(len(people)))

def prepare_level(target):
    if lib.does_asset_exist(target):
        req(level.load_level(target),'load study')
        prior=[a for a in actors.get_all_level_actors() if a.actor_has_tag('Regia')]
        if prior:
            req(actors.destroy_actors(prior),'remove previous generated actors')
            if first_hill and target=='/Game/OldCity/FirstHill':
                # This import may finish in one editor tick. Let the old
                # city components go before assembling the replacement.
                prior.clear()
                u.CityFabric.finish_construction()
                u.collect_garbage()
                info('released previous First Hill component references')
    else:
        req(level.new_level(target),'new level')
def tag(a,name,extra=''):
    req(a,'spawn '+name)
    setprops(a,tags=['Regia']+([extra] if extra else []))
    a.set_actor_label(name)
    return a
def spawn(cls,name,pos=(0.,0.,0.),rot=R(),extra=''):
    return tag(actors.spawn_actor_from_class(cls,V(*pos),rot),name,extra)
def place_scene(world):
    # Keep landmark materials local to this level. A mesh can appear in both
    # city maps, so altering its default slots would also recolour the master.
    finishes=world.get('surfaceOverrides',{})
    applied=set()
    def dress(name,component):
        if name not in finishes:return
        req(first_hill and component,'First Hill component '+name)
        slots=world['meshes'][name]['materials']
        for slot,new in finishes[name].items():
            i=slots.index(slot)
            req(component.get_material(i)==materials[slot],name+' unexpected slot '+slot)
            component.set_material(i,materials[new])
            req(component.get_material(i)==materials[new],name+' failed finish '+new)
            applied.add((name,slot))
    arrays=defaultdict(list)
    singles=[]
    for row in world['actors']:
        if row[-2] and not row[-1]:arrays[(row[0],row[-3])].append(row)
        else:singles.append(row)
    for (name,limit),rows in arrays.items():
        if len(rows)==1:
            singles.extend(rows)
            continue
        r=world['meshes'][name]
        obj=spawn(u.RegiaRow,name+' × '+str(len(rows)),extra='ChainPairs' if name=='KastellionPair' else '')
        transforms=[]
        for _,x,y,z,a,sx,sy,sz,*_ in rows:
            transforms.append(u.Transform(location=V(x*100,y*100,z*100),rotation=R(pitch=0,yaw=a,roll=0),scale=V(sx,sy,sz)))
        total=obj.arrange(meshes[name],transforms,limit*100,r['collision'],r['cast'],r['proxy'])
        req(total==len(rows),name+' instance count mismatch')
        if name in finishes:dress(name,obj.get_component_by_class(u.InstancedStaticMeshComponent))
    for row in singles:
        name,x,y,z,a,sx,sy,sz,limit,static,style=row
        r=world['meshes'][name]
        if name in ('Propontis','FH_Propontis'):style='StraitWater'
        obj=tag(actors.spawn_actor_from_object(meshes[name],V(x*100,y*100,z*100),R(pitch=0,yaw=a,roll=0)),name,style)
        if any(k.startswith('Panel_') for k in r['materials']):
            setprops(obj,tags=['Regia','ChurchGlass']+([style] if style else []))
        obj.set_actor_scale3d(V(sx,sy,sz))
        comp=obj.static_mesh_component
        dress(name,comp)
        comp.set_collision_profile_name('BlockAll' if r['collision'] else 'NoCollision')
        obj.set_actor_enable_collision(r['collision'])
        comp.set_cast_shadow(r['cast'])
        if style in ('Wick','DoorWick','HouseGlow') and limit:limit=max(112.,limit)
        if limit:comp.set_cull_distance(float(limit)*100)
        if style in ('Dust','LiveHearth','ShadeCloth'):setprops(comp,bounds_scale=1.34)
        if r['proxy']:
            obj.set_actor_hidden_in_game(True)
            comp.set_visibility(False)
        if not static:comp.set_mobility(u.ComponentMobility.MOVABLE)
    if finishes:
        req(len(applied)==sum(map(len,finishes.values())),'Unplaced First Hill finishes')
        info('verified '+str(len(applied))+' First Hill finishes on '+str(len(finishes))+' models')
    info('placed '+str(len(world['actors']))+' elements in '+str(len(singles)+sum(1 for a in arrays.values() if len(a)>1))+' components')
def light(cls,name,pos,lumens,rot=R(),extra=''):
    a=spawn(cls,name,pos,rot,extra)
    c=a.get_component_by_class(u.LightComponentBase)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    setprops(c,intensity=float(lumens))
    return a,c
# A separate UWorld for each streamed room. Never add a hard reference
# from the street to its contents, including the local work lights.
for name,part in rooms.items():
    prepare_level('/Game/OldCity/'+name)
    place_scene(part)
    for x,y,z,tagname,lumens,radius,temp in part['lights']:
        a,c=light(u.PointLight,tagname,(100*x,100*y,100*z),lumens,extra=tagname)
        key=tagname in ('BasinLamp','BasinRelief')
        setprops(c,attenuation_radius=float(radius),use_temperature=True,temperature=float(temp),
                 cast_shadows=tagname=='BasinRelief',source_radius=16. if key else 114.,
                 specular_scale=.73 if key else .17,volumetric_scattering_intensity=.1 if key else .28,
                 max_draw_distance=5800. if key else 9100.,max_distance_fade_range=1660.)
    u.CityFabric.finish_construction()
    req(level.save_current_level(),'save interior '+name)
    info('interior saved '+name)
prepare_level(target)
ride_ready=False
if people:
    ensemble=spawn(u.Passers,'Inhabitants')
    motions=world.get('motions','Motions.regiaanim')
    count=ensemble.cast_residents(people,str((layout if motions.startswith('FH_') else data)/motions),str(layout/'Visits.regiapath'))
    req(count==world['population'],'resident count mismatch')
    if trial:req(ensemble.cast_trial(trial_mesh),'traveller costume mismatch')
    if world.get('riding',{}).get('enabled'):
        riding=world['riding']
        if galata_walk:
            ensemble.set_editor_property('galata_horse',horse_mesh)
            req(ensemble.get_editor_property('galata_horse')==horse_mesh,'Galata horse binding')
        path=(bank/'Scene' if galata_walk else layout)/riding['file']
        req(hashlib.sha256(path.read_bytes()).hexdigest()==riding['sha256'],'stale riding data')
        req(ensemble.cast_riding(str(path)),'riding data mismatch')
        ride_ready=True
        info('Galata bay horse and pack road' if galata_walk else 'fitted riding donkey, bakery and arena routes')
    if world.get('scenicPopulation'):
        scenic=world['scenicPopulation']
        courses=layout/scenic['file']
        req(hashlib.sha256(courses.read_bytes()).hexdigest()==scenic['sha256'],'stale scenic courses')
        req(ensemble.cast_scenic(str(courses))==scenic['count'],'scenic resident count mismatch')
        info('scenic residents '+str(scenic['count'])+' day, '+str(scenic['night'])+' night')
    if world.get('watch'):
        req(ensemble.equip_torches(meshes['PineBrand'],world['watch']),'torch bearer route mismatch')
        info(str(len(world['watch']))+' torch bearers at dusk')
    info('resident population '+str(count))
if world.get('wares'):
    book=world['wares']
    store=spawn(u.RegiaProps,'Market wares')
    library=[meshes[v['mesh']] for v in book['types'].values()]
    library.extend(meshes[p['mesh']] for v in book['types'].values() for p in v.get('pieces',[]))
    req(store.stock(library,json.dumps(book,separators=(',',':'))),'invalid prop catalogue')
    if 'JetDrop' in meshes:
        barriers=world['meshes']['TimberPier']['wetSupports']
        req(store.equip_shore(meshes['JetDrop'],[V(*point) for point in barriers]),'invalid shore solids')
    info(str(len(book['types']))+' ware types at '+str(len(book['places']))+' places, '+
         str(len(library)-len(book['types']))+' fracture meshes')
place_scene(world)
from living_sky import install as install_sky
install_sky(globals())
spawn(u.SkyAtmosphere,'Above the Bosporus')
if os.environ.get('REGIA_CLEAR_SKY','0')!='1':
    cumulus=spawn(u.VolumetricCloud,'Clouds crossing the strait')
    layer=cumulus.get_component_by_class(u.VolumetricCloudComponent)
    setprops(layer,layer_bottom_altitude=1.521,layer_height=3.057,view_sample_count_scale=.612,shadow_view_sample_count_scale=.407,sky_light_cloud_bottom_occlusion=.28)
a,c=light(u.SkyLight,'Sky',(0,0,7250),3.38)
setprops(c,real_time_capture=True)
a,c=light(u.DirectionalLight,'Sun',(0.,0.,8200.),21.5,R(pitch=world['sun'][0],yaw=world['sun'][1],roll=0))
setprops(c,atmosphere_sun_light=True,use_temperature=True,temperature=5530.,volumetric_scattering_intensity=1.78,
    contact_shadow_length=12.8,contact_shadow_length_in_ws=True)
a=spawn(u.ExponentialHeightFog,'Air',(0.,0.,-300.))
fog=a.get_component_by_class(u.ExponentialHeightFogComponent)
setprops(fog,fog_density=.0061,fog_height_falloff=.073,fog_max_opacity=.77,fog_inscattering_luminance=C(.277,.397,.513,1.),enable_volumetric_fog=True,volumetric_fog_scattering_distribution=.32,volumetric_fog_extinction_scale=1.61,volumetric_fog_distance=9910.)
for x,y,z,tagname,lumens,radius,temp in world['lights']:
    # Keep the eight oil cages on the evening schedule. Limit each shadow
    # to the nearby road and porches while retaining the distant flame mesh.
    grove_post=tagname=='GrovePost'
    if grove_post:tagname='Vesper'
    a,c=light(u.PointLight,tagname,(100*x,100*y,100*z),lumens,extra=tagname)
    islamp=tagname in ('Oil','Vesper','HouseLamp','DoorLamp')
    isroom=tagname in ('ShopDay','HouseSky')
    # A lamp must keep its pool of light when viewed along a pier or an
    # arcade. Keep the radius local. The old 24.4 m viewing cutoff began
    # fading most lamps at 13.5 m, in full sight of the luminous wick.
    reach={'DoorLamp':1.34,'Vesper':1.32}.get(tagname,1.)
    setprops(c,attenuation_radius=float(radius*reach),use_temperature=True,temperature=float(temp),cast_shadows=isroom and lumens>17.,source_radius=23. if islamp else (43. if isroom else 102.),specular_scale=.135 if islamp else (.36 if isroom else .004),volumetric_scattering_intensity=.107)
    distance={'Vesper':14200.,'DoorLamp':11100.,'HouseLamp':9700.,'Oil':11600.}
    setprops(c,max_draw_distance=distance[tagname] if islamp else max(5250.,radius*6.),
             max_distance_fade_range=2640. if islamp else 1760.)
    if grove_post:
        setprops(c,cast_shadows=True,source_radius=13.,max_draw_distance=6100.,
                 max_distance_fade_range=1560.,volumetric_scattering_intensity=.26,
                 contact_shadow_length=18.,contact_shadow_length_in_ws=True)
    own=mese_rig.settings(x,y,z,tagname)
    if own:setprops(c,**own)
    # Daylight of the open shops: only inwards and only by day.
    day=shops_light.settings(x,y,z,tagname)
    if day:shops_light.dress(globals(),a,c,day)
    # Bounced light of the bakery's room: soft, without shadows and only by day.
    soft=mese_room_fill.settings(x,y,z,tagname)
    if soft:mese_room_fill.dress(globals(),a,c,soft)
mese_rig.spots(globals())
start=world['start']
position=[start[0]*100,start[1]*100,start[2]*100+94]
pose=R(pitch=world['aim'][0],yaw=world['aim'][1],roll=0)
spawn(u.PlayerStart,'Arrival',position,R(pitch=0.,yaw=world['aim'][1],roll=0))
u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(V(*position)+V(0,0,75),pose)
u.CityFabric.finish_construction()
req(level.save_current_level(),'save map')
if galata_walk:
    req(ride_ready and horse, 'Missing Galata riding layer')
    req(receipt == sha(bank / 'Bundle.json'), 'Galata changed during import')
    write(bank / 'Imported.json', dict(map=sha(root / 'Content/OldCity/GalataWalk.umap'),
                                      bundle=receipt, base=sha(data / 'world.json'), horse=horse['hash'],
                                      scene=sha(bank / 'Scene/world.json')))
if first_hill:
    def checksum(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    metadata=dict(map=checksum(root/'Content'/'OldCity'/'FirstHill.umap'),
                  riding=ride_ready,
                  scene=checksum(layout/'world.json'),base=world['campaign']['source'],
                  interiors={k:dict(map=checksum(root/'Content'/'OldCity'/(k+'.umap')),
                                    scene=checksum(layout/(k+'.json'))) for k in rooms},
                  guide={f.stem:checksum(f) for f in pages},sounds=sound_records)
    (layout.parent/'Imported.json').write_text(json.dumps(metadata,indent=1),encoding='utf8')
info('level saved '+target)

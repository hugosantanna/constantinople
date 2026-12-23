"""Run with UnrealEditor-Cmd -ExecutePythonScript=.../unreal_import.py.

The default is an in-memory import. REGIA_INSTALL=1 saves only fresh content
under /Game/WaterfrontDev/<REGIA_PASS>. AlembicHairImporter must be enabled.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import unreal as u

project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
label=os.environ.get('REGIA_PASS','Portrait')
if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',label):
    raise ValueError('Use a new alphanumeric study label')
if 'REGIA_WATERFRONT' in os.environ:
    source=project/'Checks'/'Waterfront'/os.environ['REGIA_WATERFRONT']/os.environ.get('REGIA_EXPORT','Unreal')
else:
    source=Path(__file__).resolve().parent
dest='/Game/WaterfrontDev/'+label
install=os.environ.get('REGIA_INSTALL')=='1'
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
edit=u.MaterialEditingLibrary
report={'folder':dest,'saved':install}


def log(*text):
    u.log('WATERFRONT '+' '.join(str(t) for t in text))


def require(ok,msg):
    if not ok:
        raise RuntimeError(str(msg))


def setprops(obj,**changes):
    obj.set_editor_properties(changes)
    return obj


def save(asset):
    if install:
        require(asset.get_path_name().startswith(dest+'/'),'Refuse to save outside the study')
        require(lib.save_loaded_asset(asset,False),asset)
    return asset


def load(filename,kind,options=None,factory=None,subfolder=''):
    task=setprops(u.AssetImportTask(),automated=True,save=False,replace_existing=False,
                  filename=str(source/filename),destination_path=dest+subfolder)
    if options:
        task.set_editor_property('options',options)
    if factory:
        task.set_editor_property('factory',factory)
    tools.import_asset_tasks([task])
    assets=[x for x in task.get_objects() if isinstance(x,kind)]
    require(len(assets)==1,'Expected one '+str(kind)+' for '+filename)
    return assets[0]


def animate_face(clip,skeleton,tracks,morphs):
    """Carry the sampled shape action across the armature-only FBX boundary."""
    fn=u.AnimationLibrary
    kind=u.RawCurveTrackTypes.RCT_FLOAT
    for key,pairs in tracks.items():
        require(key in morphs,key)
        if not fn.does_curve_exist(clip,key,kind):
            fn.add_curve(clip,key,kind,False)
        if key not in map(str,fn.get_curve_meta_data_names(skeleton)):
            fn.add_curve_meta_data(skeleton,key)
        fn.set_curve_meta_data_morph_target(skeleton,key,True)
        require(fn.get_curve_meta_data_morph_target(skeleton,key),key+' metadata')
        times,values=zip(*pairs)
        fn.add_float_curve_keys(clip,key,list(times),list(values))
        require(max(abs(fn.get_float_value_at_time(clip,key,t)-v) for t,v in pairs)<.001,key+' samples')
        log('Face curve',clip.get_name(),key,len(times),'keys')


def street(meta):
    """Optional in-place fitted loops exported from the same packed study."""
    if os.environ.get('REGIA_STREET_TAKES')!='1':
        return {}
    folder=source.parent/'Street'
    extra=json.loads((folder/'motion.json').read_text('utf8'))
    require(extra['source_sha256']==meta['source_sha256'],'Street take source differs')
    require(extra['bones']==meta['bones'] and extra['fps']==meta['fps'],'Street take rig differs')
    expected={'StreetIdle','StreetWalk','StreetJog','StreetRun'}
    require(set(extra['ranges'])==expected,'Unexpected street take names')
    for name in expected:
        clip=name+'.fbx'
        require(hashlib.sha256((folder/clip).read_bytes()).hexdigest()==extra['sha256'][clip],clip)
    return extra['ranges']


def character(meta,extra):
    imp=setprops(u.FbxImportUI(),import_mesh=True,import_as_skeletal=True,
        import_textures=False,import_materials=False,import_animations=False,
        automated_import_should_detect_type=False,create_physics_asset=False,
        mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH)
    setprops(imp.get_editor_property('skeletal_mesh_import_data'),import_morph_targets=True,
        import_meshes_in_bone_hierarchy=True,vertex_color_import_option=u.VertexColorImportOption.REPLACE,
        normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS)
    mesh=load('Waterfront.fbx',u.SkeletalMesh,imp,u.FbxFactory())
    skeleton=mesh.get_editor_property('skeleton')
    save(skeleton)
    ed=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
    height=mesh.get_bounds().box_extent.z*2
    count=len(ed.list_bones(mesh))
    require(170<height<180,height)
    require(count==meta['bones'],count)
    worst=0.
    for name,p in meta['joints_cm'].items():
        mat=ed.get_reference_pose_bone_transform(mesh,name,True)
        size=mat.scale3d
        require(max(abs(k-1.) for k in [size.x,size.y,size.z])<.0001,name+' scale')
        v=mat.translation
        worst=max(worst,math.dist((v.x,v.y,v.z),p))
    require(worst<.01,'Joint drift in cm '+str(worst))
    morphs=[m.get_name() for m in mesh.get_editor_property('morph_targets')]
    require(set(morphs)==set(meta['morphs']),morphs)
    report.update(height_cm=height,joints=count,max_joint_error_cm=worst,morphs=morphs)
    log('Mesh',height,'cm',count,'joints',len(morphs),'morphs',worst,'cm maximum joint error')
    save(mesh)
    clips={}
    for name,(first,last) in {**meta['ranges'],**extra}.items():
        anim=setprops(u.FbxImportUI(),import_mesh=False,import_as_skeletal=True,
            import_animations=True,automated_import_should_detect_type=False,
            mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,skeleton=skeleton)
        setprops(anim.get_editor_property('anim_sequence_import_data'),
                 use_default_sample_rate=False,custom_sample_rate=meta['fps'])
        file=name+'.fbx'
        if name in extra:
            file=str(source.parent/'Street'/file)
        clip=load(file,u.AnimSequence,anim,u.FbxFactory())
        seconds=clip.get_play_length()
        require(abs(seconds-(last+1-first)/meta['fps'])<.001,(name,seconds))
        require(clip.get_editor_property('skeleton')==skeleton,name+' skeleton')
        if name in meta.get('face_motion',{}):
            animate_face(clip,skeleton,meta['face_motion'][name],morphs)
        save(clip)
        clips[name]=clip
    save(skeleton)
    report['face_motion']={k:list(v) for k,v in meta.get('face_motion',{}).items()}
    report['seconds']={name:clip.get_play_length() for name,clip in clips.items()}
    log('Clips',report['seconds'])
    return mesh,clips


def maps(meta):
    textures={}
    for name in sorted(meta['images'].values()):
        texture=load('Textures/'+name,u.Texture2D,subfolder='/Textures')
        key=Path(name).stem
        kind='COLOR'
        if key.endswith('_N'):
            setprops(texture,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,
                     srgb=False,flip_green_channel=False)
            kind='NORMAL'
        elif key.endswith('_M') or key in ('Height','Roughness'):
            setprops(texture,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
            kind='MASKS'
        else:
            setprops(texture,compression_settings=u.TextureCompressionSettings.TC_DEFAULT,srgb=True)
        # The face can be the first thing shown on a camera cut. Keep these
        # four maps resident while the district streams in behind the visitor.
        if key in ('Face','Roughness','Chestnut_iris','Sclera_and_limbus'):
            setprops(texture,never_stream=True)
        textures[key]=(save(texture),kind)
    return textures


CLOTH={'Homespun':'ResidentWool','Brocade':'ResidentLinen','Linen':'ResidentLinen',
       'Cobbler':'ResidentHide','Hose':'ResidentHose'}


def material(slot,textures,existing=None):
    if existing is None:
        obj=tools.create_asset('M_'+slot.replace(' ','_'),dest+'/Materials',u.Material,u.MaterialFactoryNew())
    else:
        obj=existing
        require(obj.get_path_name().startswith(dest+'/Materials/M_'+slot+'.'),'Unexpected material path')
        edit.delete_all_material_expressions(obj)
    require(obj,'No material for '+slot)
    def expr(kind,**settings):
        node=edit.create_material_expression(obj,getattr(u,'MaterialExpression'+kind),-520,0)
        require(node,kind)
        if settings:
            setprops(node,**settings)
        return node
    def connection(node):
        if isinstance(node,tuple):
            return node
        if isinstance(node,(float,int)):
            node=expr('Constant',r=float(node))
        if isinstance(node,list):
            node=expr('Constant3Vector',constant=u.LinearColor(*node,1.))
        return node,''
    def plug(node,prop):
        node,pin=connection(node)
        require(edit.connect_material_property(node,pin,getattr(u.MaterialProperty,'MP_'+prop)),slot+' '+prop)
    def operation(kind,**pins):
        op=expr(kind)
        for pin,item in pins.items():
            node,socket=connection(item)
            require(edit.connect_material_expressions(node,socket,op,pin),slot+' '+pin)
        return op
    def mul(a,b):
        return operation('Multiply',A=a,B=b)
    def tex(key):
        asset,kind=textures[key]
        return expr('TextureSample',texture=asset,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
    if slot in ('DarkHair','SilverHair'):
        setprops(obj,shading_model=u.MaterialShadingModel.MSM_HAIR,two_sided=True)
        edit.set_base_material_usage(obj,u.MaterialUsage.MATUSAGE_HAIR_STRANDS,True)
        # The city sky and bronze yard put a much stronger grazing highlight
        # on a bundle of strands than the soft lights in the review room.
        dark=slot=='DarkHair'
        plug([.041,.016,.006] if dark else [.243,.179,.117],'BASE_COLOR')
        plug(.526 if dark else .463,'ROUGHNESS')
        plug(.097 if dark else .173,'SPECULAR')
    else:
        edit.set_base_material_usage(obj,u.MaterialUsage.MATUSAGE_SKELETAL_MESH,True)
        edit.set_base_material_usage(obj,u.MaterialUsage.MATUSAGE_MORPH_TARGETS,True)
        if slot in CLOTH:
            key=CLOTH[slot]
            if key+'_C' not in textures:  # Older portrait handoffs
                key='SkinHide' if slot=='Cobbler' else 'Kirtle'
            setprops(obj,two_sided=True)
            tint=expr('VertexColor')
            colour=mul(tint,tex(key+'_C'))
            if slot=='Homespun':
                # Only the madder changes with equipment. Test dye by ratio
                # so the shadow at the waist stays the same hue as the chest.
                pigment=expr('VectorParameter',parameter_name='Pigment',default_value=u.LinearColor(1.,1.,1.,1.))
                ratio=operation('Divide',A=(tint,'G'),B=operation('Max',A=(tint,'R'),B=.004))
                red=operation('Subtract',A=1.,B=mul(ratio,2.))
                mask=operation('Saturate',**{'':mul(red,3.33)})
                factor=operation('LinearInterpolate',A=[1.,1.,1.],B=pigment,Alpha=mask)
                colour=mul(colour,factor)
            mask=tex(key+'_M')
            if key.startswith('Resident') and slot!='Cobbler':
                colour=operation('LinearInterpolate',A=colour,B=[.54,.417,.298],Alpha=(mask,'B'))
            plug(colour,'BASE_COLOR')
            plug(tex(key+'_N'),'NORMAL')
            plug((mask,'R'),'AMBIENT_OCCLUSION')
            plug((mask,'G'),'ROUGHNESS')
            plug(.35 if slot=='Cobbler' else .203,'SPECULAR')
        elif slot=='Skin':
            setprops(obj,shading_model=u.MaterialShadingModel.MSM_SUBSURFACE)
            skin=tex('Face')
            plug(mul(skin,[.861,.896,.92]),'BASE_COLOR')
            plug((tex('Roughness'),'R'),'ROUGHNESS')
            plug(mul(skin,[.898,.553,.39]),'SUBSURFACE_COLOR')
            plug(.884,'OPACITY')
            plug(.247,'SPECULAR')
        elif slot in ('Hands','Nails') and 'Palm_C' in textures:
            if slot=='Hands':
                setprops(obj,shading_model=u.MaterialShadingModel.MSM_SUBSURFACE)
                colour=tex('Palm_C')
                plug(mul(colour,[.861,.896,.92]),'BASE_COLOR')
                plug(tex('Palm_N'),'NORMAL')
                plug((tex('Palm_M'),'G'),'ROUGHNESS')
                plug(mul(colour,[.85,.48,.34]),'SUBSURFACE_COLOR')
                plug(.91,'OPACITY')
                plug(.26,'SPECULAR')
            else:
                plug(tex('Palm_C'),'BASE_COLOR')
                plug(tex('Palm_N'),'NORMAL')
                plug((tex('Palm_M'),'G'),'ROUGHNESS')
        elif slot in ('Hands','Nails','CopperThin'):
            vertex=expr('VertexColor')
            plug(vertex if slot=='CopperThin' else mul(vertex,[1.34,1.16,1.05]),'BASE_COLOR')
            if slot=='Hands':
                setprops(obj,shading_model=u.MaterialShadingModel.MSM_SUBSURFACE)
                plug(mul(vertex,[.81,.38,.24]),'SUBSURFACE_COLOR')
                plug(.896,'OPACITY')
            plug({'Hands':.54,'Nails':.33,'CopperThin':.365}[slot],'ROUGHNESS')
            if slot=='CopperThin':
                plug(.781,'METALLIC')
        elif slot in ('Chestnut','Sclera'):
            eye=tex('Chestnut_iris' if slot=='Chestnut' else 'Sclera_and_limbus')
            plug(mul(eye,1.86) if slot=='Chestnut' else eye,'BASE_COLOR')
            plug(mul(eye,.655 if slot=='Chestnut' else .092),'EMISSIVE_COLOR')
            plug(.37 if slot=='Chestnut' else .24,'ROUGHNESS')
            plug(.16,'SPECULAR')
        elif slot=='Cornea':
            setprops(obj,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,
                     translucency_lighting_mode=u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
            plug([.13,.11,.098],'BASE_COLOR')
            plug(.064,'OPACITY')
            plug(.035,'ROUGHNESS')
            plug(.93,'SPECULAR')
        else:
            color={'Lash line':[.031,.009,.003],'Lower waterline':[.263,.082,.057],
                   'Caruncle':[.258,.081,.058]}[slot]
            plug(color,'BASE_COLOR')
            plug(.473 if slot=='Lash line' else .18,'ROUGHNESS')
    edit.layout_material_expressions(obj)
    if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():
        edit.recompile_material(obj)
    return save(obj)


def surfaces(mesh,meta):
    textures=maps(meta)
    # Iteration over Unreal's reflected array returns copies of structs.
    # Assign the updated copies back and re-read every material before saving.
    slots=list(mesh.get_editor_property('materials'))
    for slot in slots:
        name=str(slot.material_slot_name)
        log('Material',name)
        slot.set_editor_property('material_interface',material(name,textures))
    mesh.set_editor_property('materials',slots)
    for slot in mesh.get_editor_property('materials'):
        actual=slot.get_editor_property('material_interface')
        require(actual and actual.get_path_name().startswith(dest+'/Materials/'),str(slot.material_slot_name))
    save(mesh)
    report['materials']=[str(s.material_slot_name) for s in slots]
    report['textures']=list(textures)
    return [material(name,textures) for name in ('DarkHair','SilverHair')]


def grooms(meta,mesh,hair_materials):
    # Blender writes x,z,-y in metres. Apply scale first, then Unreal roll.
    # The FBX uses x,-y,z cm. A signed scale keeps left and right consistent.
    conversion=setprops(u.GroomConversionSettings(),scale=u.Vector(100,-100,100),rotation=u.Vector(90,0,0))
    groups={}
    report['grooms']={}
    for name,count in sorted(meta['grooms'].items(),key=lambda p:p[1]):
        settings=setprops(u.GroomImportOptions(),conversion_settings=conversion)
        hair=load(name+'.abc',u.GroomAsset,settings,u.HairStrandsFactory(),'/Grooms')
        info=hair.get_editor_property('hair_groups_info')
        actual=sum(int(re.search(r'NumCurves=(\d+)',group.export_text()).group(1)) for group in info)
        log('Groom',name,actual,'expected',count)
        require(actual==count,(name,actual,count))
        report['grooms'][name]=actual
        color=hair_materials[int(name.endswith('_Silver'))]
        materials=[setprops(u.HairGroupsMaterial(),slot_name=name,material=color)]
        hair.set_editor_property('hair_groups_materials',materials)
        rendering=list(hair.get_editor_property('hair_groups_rendering'))
        for group in rendering:
            # This slot is serialized but is not an editable Python
            # property in 5.9. Preserve the rest of the import settings.
            text=re.sub('MaterialSlotName="[^"]*"','MaterialSlotName="'+name+'"',group.export_text())
            group.import_text(text)
            require(('MaterialSlotName="'+name+'"') in group.export_text(),name+' slot')
        hair.set_editor_property('hair_groups_rendering',rendering)
        require(hair.get_editor_property('hair_groups_materials')[0].get_editor_property('material')==color,name+' material')
        save(hair)
        binding=None
        if install:
            binding=u.GroomLibrary.create_new_groom_binding_asset_with_path(
                dest+'/Grooms/'+name+'_Binding',hair,mesh,32)
            require(binding,name+' binding')
            require(binding.get_editor_property('target_skeletal_mesh')==mesh,name+' target')
            require(binding.get_editor_property('groom')==hair,name+' source')
            save(binding)
        groups[name]=(hair,binding)
    return groups


def assemble(mesh,clips,groups):
    # Keep an ordinary actor blueprint separate from the live player and AI.
    # Groom components inherit motion from a single skinned parent.
    factory=setprops(u.BlueprintFactory(),parent_class=u.Actor)
    bp=tools.create_asset('BP_Waterfront',dest,u.Blueprint,factory)
    require(bp,'Blueprint creation')
    api=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    util=u.SubobjectDataBlueprintFunctionLibrary
    handles=api.k2_gather_subobject_data_for_blueprint(bp)
    def part(parent,name,kind):
        params=setprops(u.AddNewSubobjectParams(),parent_handle=parent,new_class=kind,blueprint_context=bp)
        handle,reason=api.add_new_subobject(params)
        require(not str(reason),reason)
        require(api.rename_subobject(handle,name),name)
        obj=util.get_object_for_blueprint(util.get_data(handle),bp)
        require(isinstance(obj,kind),name+' component')
        return handle,obj
    root,body=part(handles[0],'Resident',u.SkeletalMeshComponent)
    body.set_skeletal_mesh_asset(mesh)
    single=setprops(u.SingleAnimationPlayData(),anim_to_play=clips['Idle'],saved_looping=True,saved_playing=True)
    setprops(body,animation_mode=u.AnimationMode.ANIMATION_SINGLE_NODE,animation_data=single)
    for name,(hair,binding) in groups.items():
        _,obj=part(root,name,u.GroomComponent)
        obj.set_groom_asset(hair)
        obj.set_binding_asset(binding)
        obj.set_material(0,hair.get_editor_property('hair_groups_materials')[0].get_editor_property('material'))
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    save(bp)
    report['actor']=bp.get_path_name()
    log('Assembled',report['actor'])
    return bp


def relight(meta):
    # Explicit opt-in for an existing generated study. Rebuild only the
    # portrait surfaces. The rig, clothing, clips and bindings stay intact.
    previous=project/'Saved'/'Waterfront'/(label+'.json')
    require(install and previous.is_file(),'Expected an installed local actor')
    receipt=json.loads(previous.read_text(encoding='utf8'))
    require(receipt['folder']==dest and receipt['saved'] and receipt['source_sha256']==meta['source_sha256'],
            'The installed actor belongs to a different scene')
    slots=('Skin','DarkHair','SilverHair','Homespun')
    resident=('Face','Roughness','Chestnut_iris','Sclera_and_limbus')
    wool=CLOTH['Homespun'] if CLOTH['Homespun']+'_C' in receipt['textures'] else 'Kirtle'
    keys=resident+tuple(wool+suffix for suffix in ('_C','_M','_N'))
    assets={key:lib.load_asset(dest+'/Textures/'+key) for key in keys}
    surfaces={slot:lib.load_asset(dest+'/Materials/M_'+slot) for slot in slots}
    require(all(isinstance(t,u.Texture2D) for t in assets.values()),'Missing portrait maps')
    require(all(isinstance(m,u.Material) for m in surfaces.values()),'Missing portrait surfaces')
    textures={}
    for key,asset in assets.items():
        if key in resident:
            setprops(asset,never_stream=True)
            save(asset)
        kind='NORMAL' if key.endswith('_N') else 'MASKS' if key=='Roughness' or key.endswith('_M') else 'COLOR'
        textures[key]=(asset,kind)
    for name in slots:
        material(name,textures,surfaces[name])
    log('Restored portrait maps and rebuilt skin, hair and mantle dye',label)


def run():
    meta=json.loads((source/'handoff.json').read_text(encoding='utf8'))
    for file,expected in meta['sha256'].items():
        require(hashlib.sha256((source/file).read_bytes()).hexdigest()==expected,file)
    if os.environ.get('REGIA_RELIGHT')=='1':
        relight(meta)
        return
    require(not lib.does_directory_exist(dest),'Use a new REGIA_PASS. Folder exists '+dest)
    log('Import',label,'install',install)
    mesh,clips=character(meta,street(meta))
    hair_materials=surfaces(mesh,meta)
    groups=grooms(meta,mesh,hair_materials)
    if install:
        assemble(mesh,clips,groups)
    report['source_sha256']=meta['source_sha256']
    out=project/'Saved'/'Waterfront'
    out.mkdir(exist_ok=True)
    (out/(label+'.json')).write_text(json.dumps(report,indent=2),'utf8')
    log('DONE',report['joints'],'joints',sum(report['grooms'].values()),'hairs')


if __name__=='__main__':
    run()

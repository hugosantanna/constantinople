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


def character(meta):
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
    for name,(first,last) in meta['ranges'].items():
        anim=setprops(u.FbxImportUI(),import_mesh=False,import_as_skeletal=True,
            import_animations=True,automated_import_should_detect_type=False,
            mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,skeleton=skeleton)
        setprops(anim.get_editor_property('anim_sequence_import_data'),
                 use_default_sample_rate=False,custom_sample_rate=meta['fps'])
        clip=load(name+'.fbx',u.AnimSequence,anim,u.FbxFactory())
        seconds=clip.get_play_length()
        require(abs(seconds-(last+1-first)/meta['fps'])<.001,(name,seconds))
        require(clip.get_editor_property('skeleton')==skeleton,name+' skeleton')
        save(clip)
        clips[name]=clip
    report['seconds']={name:clip.get_play_length() for name,clip in clips.items()}
    log('Clips',report['seconds'])
    return mesh,clips


def grooms(meta,mesh):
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
        save(hair)
        binding=None
        if install:
            binding=u.GroomLibrary.create_new_groom_binding_asset_with_path(
                dest+'/Grooms/'+name+'_Binding',hair,mesh,32)
            require(binding,name+' binding')
            save(binding)
        groups[name]=(hair,binding)
    return groups


def run():
    require(not lib.does_directory_exist(dest),'Use a new REGIA_PASS. Folder exists '+dest)
    meta=json.loads((source/'handoff.json').read_text(encoding='utf8'))
    for file,expected in meta['sha256'].items():
        require(hashlib.sha256((source/file).read_bytes()).hexdigest()==expected,file)
    log('Import',label,'install',install)
    mesh,clips=character(meta)
    groups=grooms(meta,mesh)
    report['source_sha256']=meta['source_sha256']
    out=project/'Saved'/'Waterfront'
    out.mkdir(exist_ok=True)
    (out/(label+'.json')).write_text(json.dumps(report,indent=2),'utf8')
    log('DONE',report['joints'],'joints',sum(report['grooms'].values()),'hairs')


if __name__=='__main__':
    run()

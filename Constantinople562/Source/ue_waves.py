"""Prepare the linear four-channel simulation atlas for sampling in the pixel and vertex stages."""
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
lib=u.EditorAssetLibrary
ed=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
dest='/Game/CisternWater'
def log(t):u.log("Water | "+str(t))
if not lib.does_asset_exist(dest+'/BasinWaves'):
    task=u.AssetImportTask()
    task.set_editor_property('filename',str(root/'Source/BasinWaves.tga'))
    task.set_editor_property('automated',True)
    task.set_editor_property('save',True)
    task.set_editor_property('destination_path',dest)
    tools.import_asset_tasks([task])
tex=lib.load_asset(dest+'/BasinWaves')
tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)
tex.set_editor_property('srgb',False)
tex.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS)
tex.set_editor_property('never_stream',True)
assert lib.save_loaded_asset(tex,False)
log('Water atlas saved')




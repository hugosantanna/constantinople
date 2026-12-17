"""Preserve lamp chains, inlay and thin profiles at full mesh resolution."""
import unreal as ue
lib=ue.EditorAssetLibrary
folder='/Game/Architecture/Hagia_Sophia'
meshes=[m for p in lib.list_assets(folder) if isinstance((m:=lib.load_asset(p)),ue.StaticMesh)]
assert len(meshes)==14
for mesh in meshes:
    ns=mesh.get_editor_property('nanite_settings')
    ns.set_editor_property('enabled',False)
    ns.set_editor_property('generate_fallback',ue.NaniteGenerateFallback.ENABLED)
    ns.set_editor_property('fallback_target',ue.NaniteFallbackTarget.RELATIVE_ERROR)
    ns.set_editor_property('fallback_relative_error',0.0)
    mesh.set_editor_property('nanite_settings',ns)
    assert lib.save_loaded_asset(mesh,only_if_is_dirty=False)
    ue.log('Sophia | Full mesh saved '+mesh.get_name())

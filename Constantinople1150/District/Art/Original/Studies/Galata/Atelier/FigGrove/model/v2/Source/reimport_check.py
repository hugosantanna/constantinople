"""Round-trip check of the transfer FBX files in an empty scene."""
import bpy, os, json, sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ok=True; man=json.load(open(R+'/Manifest.json')); J=json.load(open(R+'/Export/Instances.json')); L=[l for c in man['collections'].values() for l in c['items']]; rep=set(J['instances']); A={l['name']:l['triangles'] for l in L if l['mesh'] not in rep}; B={'SRC_'+l['mesh']:l['triangles'] for l in L if l['mesh'] in rep}
for f in ('SpringLane_Farm.fbx','SpringLane_InstanceSources.fbx'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{R}/Export/{f}'); M=[o for o in bpy.data.objects if o.type=='MESH']; want=B if 'Instance' in f else A
    miss=[k for k in want if k not in bpy.data.objects]; dif=[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),want[o.name]) for o in M if o.name in want and abs(sum(len(p.vertices)-2 for p in o.data.polygons)-want[o.name])>.01*want[o.name]+2]; nocol=[o.name for o in M if not o.name.startswith('UCX') and (not o.data.color_attributes or not o.data.uv_layers)]
    print('REIMPORT',f,'meshes',len(M),'missing',miss[:4],'tri differences',dif[:4],'without uv/colour',nocol[:4]); ok&=not miss and not dif and not nocol
    if 'Farm' in f: bpy.context.view_layer.update(); o=bpy.data.objects['SM_Villa_RoofTiles']; z=max((o.matrix_world@v.co).z for v in o.data.vertices); print('ridge crown after import',round(z,3)); ok&=abs(z-7.922)<.01
sys.exit(0 if ok else 1)

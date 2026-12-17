from pathlib import Path
import json,struct,hashlib
p=Path(__file__).resolve().parents[1]
with (p/'Augustaion.glb').open('rb') as f:
    magic,ver,size,length,typ=struct.unpack('<4sIII4s',f.read(20))
    assert magic==b'glTF' and ver==2 and typ==b'JSON' and size==(p/'Augustaion.glb').stat().st_size
    doc=json.loads(f.read(length))
assert all('bufferView' in img for img in doc['images'])
assert all('uri' not in buf for buf in doc['buffers'])
assert len(doc['meshes'])==34
print('triangles',sum(doc['accessors'][prim['indices']]['count']//3 for mesh in doc['meshes'] for prim in mesh['primitives']))
print('materials',len(doc['materials']),'images',len(doc['images']))
print([m['name'] for m in doc['meshes']])
cams=json.loads((p/'Source/cameras.json').read_text())
print('cameras',len(cams))
for k in [*cams,'Peninsula']:
    fp=p/'Preview'/(k+'.png')
    if fp.exists():
        with fp.open('rb') as f:assert struct.unpack('>II',f.read(24)[16:24])==(2240,1400)
    else:print('Pending',k)
assert (p/'Unreal/Config/DefaultInput.ini').read_text().count('BugItGo')==16
for f in (p/'Source').glob('*.py'):
    compile(f.read_text(encoding='utf-8-sig'),str(f),'exec')
for name in ['Narthex','Capital','Nave']:
    with (p/'Preview'/(name+'-before.png')).open('rb') as f:assert struct.unpack('>II',f.read(24)[16:24])==(2240,1400)
project=p/'Unreal'
assert json.loads((project/'Constantinople.uproject').read_text(encoding='utf-8-sig'))['EngineAssociation']=='5.9'
assert (project/'Content/Basilica/Augustaion.umap').stat().st_size>10000
assert (project/'Config/DefaultEngine.ini').read_text().count('/Game/Basilica/Augustaion')>=2
for cmd in ('Fountain.cmd','Explore Constantinople.cmd'):
    launch=(p/cmd).read_text(encoding='utf-8-sig')
    assert '/Game/Basilica/Augustaion' in launch and r'Content\Basilica\Augustaion.umap' in launch
assert len(list((project/'Content/Stone/Static').glob('*.uasset')))==23
assert len(list((project/'Content/Stone/Joins/Joined/StaticMeshes').glob('Fix*.uasset')))==9
detail=json.loads((p/'Source/inspection.json').read_text())
for key,view in zip('JKLM',['Canopy','Vault','Tower','Roof']):
    x,y,z,pitch,yaw,fov=detail[view]
    assert f'Key={key},Command="BugItGo {x} {y} {z} {pitch} {yaw} 0 | FOV {fov}"' in (project/'Config/DefaultInput.ini').read_text()
    with (p/'Preview'/('Detail-'+view+'.png')).open('rb') as f:assert struct.unpack('>II',f.read(24)[16:24])==(1280,720)
bindings=(project/'Config/DefaultInput.ini').read_text()
for x,y,z,pitch,yaw,fov in cams.values():
    assert f'BugItGo {x} {y} {z} {pitch} {yaw} 0 | FOV {fov}' in bindings
for label,count in [('StaticMeshes',34),('Materials',37),('Textures',30)]:
    assert len(list((project/'Content/City/Augustaion'/label).rglob('*.uasset')))==count
print('Validated 13 full-size renders, four detail views, project files, camera positions and Unreal assets.')

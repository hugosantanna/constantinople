"""Build a city study from a copy of the AD 562 church, with a pinned local frame."""
from pathlib import Path
import math, csv, json
import bpy
from mathutils import Quaternion, Vector
root=Path(__file__).resolve().parent
with (root/'sites.csv').open(encoding='utf-8-sig') as handle:
    sites=list(csv.DictReader(handle))
def xyz(p):
    # WGS84 ellipsoid at zero geodetic height, projected to a local tangent plane.
    phi,lon=map(math.radians,(float(p['latitude']),float(p['longitude'])))
    e2=.00669437999014
    n=6378137/math.sqrt(1-e2*math.sin(phi)**2)
    return (n*math.cos(phi)*math.cos(lon),n*math.cos(phi)*math.sin(lon),n*(1-e2)*math.sin(phi))
origin=xyz(sites[0])
lat,lon=[math.radians(float(sites[0][k])) for k in ['latitude','longitude']]
east=(-math.sin(lon),math.cos(lon),0)
north=(-math.sin(lat)*math.cos(lon),-math.sin(lat)*math.sin(lon),math.cos(lat))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
def group(name):
    c=bpy.data.collections.new(name)
    s.collection.children.link(c)
    return c
def marker(collection,name,x,y,size):
    ob=bpy.data.objects.new(name,None)
    collection.objects.link(ob)
    ob.location=(x,y,0)
    ob.empty_display_type='CIRCLE'
    ob.empty_display_size=size
    ob.show_name=True
    ob.show_in_front=True
    return ob
church=group('01   Great Church | architectural study')
anchors=group('02   Modern site references | approximate, no heights')
planning=group('03   Area for research | no footprint')
controls=[]
for i,p in enumerate(sites,1):
    delta=[a-b for a,b in zip(xyz(p),origin)]
    x,y=[sum(a*b for a,b in zip(delta,axis)) for axis in (east,north)]
    code=f'{i:02}'
    ob=marker(anchors,code+'  '+p['name'],x,y,5)
    ob['Qualification']=p['role']
    ob['Point source']=p['coordinate_reference']
    controls.append(dict(type='Feature',geometry=dict(type='Point',coordinates=[float(p['longitude']),float(p['latitude'])]),properties=dict(id=code,name=p['name'],role=p['role'],source=p['coordinate_reference'],east_m=round(x,1),north_m=round(y,1),elevation_m=None)))
(root/'Site references.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=controls),indent=2))
axis=marker(church,'Apse bearing 123.5 degrees',0,0,1)
axis.show_name=False
axis.rotation_euler.z=math.radians(-123.5)
axis['Bearing source']='https://sonar.rero.ch/documents/318840/files/Manipolare_la_luce.pdf#page=50'
with bpy.data.libraries.load(str(root.parent/'HagiaSophia/Hagia Sophia.blend'),link=False) as (src,dst):
    dst.objects=[name for name in src.objects if name[:2].isdigit() and int(name[:2]) in (*range(1,10),12,13,14)]
assert len(dst.objects)==12
for obj in dst.objects:
    church.objects.link(obj)
    obj.parent=axis
# This text has no spatial extent. It is a project note, not a monument.
planning['Research priority']='Augustaion, Column of Justinian, Senate House and Chalke. Establish elevations and independently verify edges before placing meshes.'
planning['Reference']='https://penelope.uchicago.edu/Thayer/E/Roman/texts/Procopius/buildings/1C%2A.html'
s['Working date']='After the dedication in December 562'
s['World frame']='Metres. X east, Y north. Z=0 is nave floor. Site markers carry no height data.'
s['Coverage']='The church alone has geometry. The other positions are gazetteer points, not verified archaeological survey controls.'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.clip_end=30000
            view.region_3d.view_location=(-40,22,0)
            view.region_3d.view_rotation=Quaternion((1,0,0,0))
            view.region_3d.view_perspective='ORTHO'
            view.region_3d.view_distance=309
            view.shading.color_type='TEXTURE'
            view.shading.show_cavity=True
            view.overlay.show_relationship_lines=False
            view.overlay.show_cursor=False
            view.overlay.show_axis_x=False
            view.overlay.show_axis_y=False
bpy.ops.file.pack_all()
path=str(root/'Constantinople 562.blend')
bpy.ops.wm.save_as_mainfile(filepath=path,compress=True)
bpy.ops.wm.open_mainfile(filepath=path)
objects=list(bpy.context.scene.objects)
assert sum(o.type=='MESH' for o in objects)==12
assert len([o for o in objects if 'Point source' in o])==13
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users>0)
assert not bpy.data.libraries
v=bpy.data.objects['Apse bearing 123.5 degrees'].matrix_world.to_3x3() @ Vector((0,1,0))
assert abs(math.degrees(math.atan2(v.x,v.y))-123.5)<.001
print('Checked 12 model groups, 13 local references, embedded textures and apse axis.')


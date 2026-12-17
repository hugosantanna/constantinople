"""Build a new district file, preserving the church and the gazetteer."""
import bpy, sys, math, random, json, csv
from math import *
from mathutils import Vector as V, Matrix
from pathlib import Path
from collections import defaultdict
from contextlib import contextmanager
here=Path(__file__).resolve().parent
root=here.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.open_mainfile(filepath=str(root/'Constantinople 562.blend'))
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
def include(name):
    file=here/(name+'.py')
    exec(compile(file.read_text(encoding='utf-8-sig'),str(file),'exec'),globals())
def collection(name):
    c=bpy.data.collections.new(name)
    s.collection.children.link(c)
    return c
def assign(ob,c):
    for parent in list(ob.users_collection):parent.objects.unlink(ob)
    c.objects.link(ob)
materials={m.name:m for m in bpy.data.materials}
def solid(name,hex,rough=.52,metal=0):
    m=materials[name]=bpy.data.materials.new(name)
    m.use_nodes=True
    c=[(v/255)**2.2 for v in bytes.fromhex(hex)]+[1]
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=c
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    m.diffuse_color=c
    return name
sizes=dict(Marmara=4,Thessaly=2.6,Porphyry=1.7,Onyx=3,Plinthos=4,Meadow=6,Tessera=1.55,Lead=5,Paving=5,Lime=3,Bark=1,Tile=4)
W,G,T,P,L,B,D,A,I,F='Marmara','Gold','Thessaly','Porphyry','Lime','Plinthos','Lead','Tessera','Indigo','Bronze'
C=solid('Cast bronze','976534',.38,.79)
H=solid('Imperial brass','d6a34d',.32,.79)
E=solid('Oiled bronze','553e2e',.45,.73)
K=solid('Patinated mounts','37514b',.47,.67)
O=solid('Deep cuts','211c1a',.62,.16)
J=solid('Pale limestone','ddc69f',.62)
R=solid('Clay ridge','aa5331',.62)
# The city uses geographic coordinates. In the precinct frame +u runs along the church towards the apse.
az=radians(-33.5)
cx,cy=-32,-90
ground=-.63
horse_x,horse_y=-50,-73
def world(x,y,z):return V((x*cos(az)-y*sin(az),x*sin(az)+y*cos(az),z))
def square(x,y,z):return world(cx+x,cy+y,z+ground)
groups={}
for key,label in [('AG','04   Augustaion | proposed enclosure'),('SN','05   Senate | west porch study'),('JC','06   Monument | architectural reconstruction'),('EQ','07   Horseman | interpretation of Procopius'),('TR','08   Terrain | provisional'),('WA','09   Water | provisional'),('ST','10   Study lights and cameras')]:
    groups[key]=collection(label)
for c in list(s.collection.children):
    if c.name.startswith(('02 ','03 ')):c.hide_viewport=True
s['Coverage']='First Hill study. Site position, elevations, shoreline and lost fabric remain approximate.'
s['World frame']='X east, Y north, metres above nave floor. Working sea level -32 m.'
include('geometry')
include('sculpt')
groups['HS']=collection('11   Great Church | city detail pass')
include('church')
include('plaza')
include('monument')
build()
for obj in list(s.objects):
    if obj.name[:2] in groups:assign(obj,groups[obj.name[:2]])
# Fuse the bronze casting so the neck and shoulders flow into the body.
horse=bpy.data.objects['EQ01 Horse | bronze casting']
bpy.ops.object.select_all(action='DESELECT')
horse.select_set(True)
bpy.context.view_layer.objects.active=horse
horse.data.remesh_voxel_size=.026
horse.data.use_remesh_preserve_volume=True
bpy.ops.object.voxel_remesh()
sm=horse.modifiers.new('Chased surface','SMOOTH')
sm.factor=.77;sm.iterations=9
bpy.ops.object.modifier_apply(modifier=sm.name)
for poly in horse.data.polygons:poly.use_smooth=True
print('Horse casting',len(horse.data.polygons),flush=True)
include('land')
include('present')

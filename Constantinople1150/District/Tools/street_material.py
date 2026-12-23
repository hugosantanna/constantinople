"""A single opaque layer of mineral dust and damp joint growth.

Build the new Unreal parent only for the requested campaign slots. Texture
samplers wrap for soil and clamp for the three fields. Place the field in
world XY in centimetres, so displaced or missing stones do not shift it.
"""
import hashlib
import json

# Keep this installer independent of NumPy, Shapely and the terrain bake.
CODE = r"""
float3 trace = saturate(Footprint.rgb);
float broken = saturate(Sediment.b);
float recess = saturate((.964 - BaseAO) * 4.12);
float exposed = saturate((trace.r + trace.g + trace.b) * 3.0);
float shade = smoothstep(.135, .78, broken + .25 * recess);
float wet = saturate(trace.g * (1.01 + .26 * (broken - .5) + .19 * recess));
float lichen = saturate(trace.b * (1.48 * recess + .37) * (.48 + .99 * shade));
float coverage = smoothstep(.24, .91, trace.r + (broken-.48)*.49 + .23*recess);
coverage = saturate(coverage * exposed + trace.r * .17);
float3 mineral = Silt.rgb * lerp(1.15, .57, wet);
float3 green = mineral * lerp(float3(.58,.86,.29),float3(.48,.74,.19), shade);
float3 old = Stone.rgb * lerp(float3(1.,1.,1.),float3(.55,.59,.63),wet);
float3 blend = lerp(old, mineral, coverage);
GroundPigment = lerp(blend, green, lichen);
float grain = saturate(coverage + .71*lichen);
float dirtRough = lerp(Sediment.g, .94, lichen);
float scuffed = lerp(BaseRough, dirtRough, grain);
GroundRough = clamp(scuffed - wet*(.37-.15*lichen), .25, 1.);
GroundAO = lerp(BaseAO, Sediment.r, .68*coverage);
float3 mixed = lerp(StoneN, EarthN, grain);
mixed.xy += exposed * (.073+.072*lichen) * EarthN.xy;
return normalize(mixed);
"""


def signature(spec):
    return hashlib.sha256((CODE+json.dumps(spec,sort_keys=True)).encode()).hexdigest()[:10]


def prepare(texture,spec):
    texture(spec['chart'],'Masks')
    for suffix,kind in zip('CNM',('Color','Normal','Masks')):
        texture(spec['bed']+'_'+suffix,kind)


def build(api,spec,base,rough,normal,ao):
    from water_material import custom
    sample,expr=api['sample'],api['expr']
    op,add=api['op'],api['add']
    pos=expr('WorldPosition',0)
    x,y,side=spec['extent']
    u=add(op('DotProduct',pos,[.01/side,0.,0.],1),-x/side,2)
    v=add(op('DotProduct',pos,[0.,.01/side,0.],1),-y/side,2)
    field=op('AppendVector',u,v,3)
    # The same small, oblique grain across joins and tallies of reused stone.
    # Keep placement independent of the walk mesh's atlas or packed UV1.
    k=.01/spec['repeat']
    s=op('DotProduct',pos,[k*.96,k*.28,0.],1)
    t=op('DotProduct',pos,[-k*.28,k*.96,0.],1)
    detail=op('AppendVector',s,t,2)
    key=spec['bed']
    layer=custom(api,'First Hill ground wear',CODE,
        dict(Stone=base,BaseRough=rough,StoneN=normal,BaseAO=ao,
             Footprint=sample('Masks','',spec['chart'],field),
             Silt=sample('Color','',key+'_C',detail),
             EarthN=sample('Normal','',key+'_N',detail),
             Sediment=sample('Masks','',key+'_M',detail)),
        [('GroundPigment',3),('GroundRough',1),('GroundAO',1)],col=12)
    return (layer,'GroundPigment'),(layer,'GroundRough'),(layer,'return'),(layer,'GroundAO')

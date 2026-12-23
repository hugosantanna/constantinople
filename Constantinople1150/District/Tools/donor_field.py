"""The donor lunette, from its inscribed margins to the faces on the throne.

The original colour plate remains the drawing. UV0 is the mason's continuous
metric chart, even on the separately cut letters. UV1 places the design. Use
a glass course about 6.8 mm across and progressively finer work on the hands
and the two small faces. The dimensions of individual chips are artistic.
No baked lamps, floating overlay or high-resolution copy of the whole wall.
"""

from hashlib import sha256


COURSES = r"""
float2 paper = Drawing * float2(1536.,1024.);
float2 field = Chart * 128.;
float2 master = field;
float2 right = float2(1.,0.);
float2 down = float2(0.,1.);
float scale = 1.;

// Turn the courses around both central haloes and the little blue roundels.
// Choose an integer number of stones for each course. The wrap is a joint.
float2 center = float2(766.,180.);
float radius = 99.;
if(paper.y > 276.) { center=float2(769.,339.); radius=57.; }
else if(paper.x < 640. || paper.x > 900.)
{ center=float2(paper.x < 640. ? 574. : 962.,192.); radius=54.; }
float2 delta = paper - center;
float radial = length(delta);
bool ring = radial < radius+2.;
bool mary = length((paper-float2(766.,185.))/float2(37.,49.)) < 1.;
bool child = length((paper-float2(768.,343.))/float2(22.,27.)) < 1.;
bool hands = (abs(paper.y-489.)<33. && abs(abs(paper.x-765.)-304.)<98.) ||
             (abs(paper.y-389.)<30. && abs(paper.x-747.)<80.) ||
             (abs(paper.y-462.)<26. && abs(paper.x-818.)<23.);
if(mary || child)
{
    // The small faces need a tighter setting. Bend the light courses
    // beneath eyes and jaw without changing the positions of the features.
    float2 d = paper - (mary ? float2(766.,186.) : float2(768.,344.));
    scale = mary ? 1.89 : 2.21;
    master = d*(scale*.469);
    master.y += (.0025*d.x*d.x-.43)*sin(d.y*.137);
}
else if(ring && radial>8.)
{
    float row = radial*.478;
    float around = max(8.,floor((floor(row)+.5)*6.283185+0.5));
    down = delta/max(radial,.001);
    right = float2(-down.y,down.x);
    master=float2((.5+atan2(delta.y,delta.x)*.159154943)*around,row);
}
else if(hands)
{
    scale = 1.52;
    master *= scale;
}
else if(abs(paper.y-625.) < 298. && abs(abs(paper.x-765.)-400.)<140.)
{
    // Let the darker courses fall with the imperial cloaks.
    right = normalize(float2(1.,.114*sin(paper.x*.052)));
    down = float2(-right.y,right.x);
    master.x += 1.31*sin(paper.y*.012+paper.x*.004);
    master.y += 1.04*sin(paper.x*.052);
}

// A slight wave of the bed, individually knocked corners and offsets.
// Keep this field stationary in the masonry as the viewer approaches.
float2 rowUV = master + .143*sin(master.yx*float2(.39,.32)) +
               .081*sin(master*.563+master.yx*.794);
float row = floor(rowUV.y);
rowUV.x += .218*sin(row*7.131)+.13*sin(row*1.745);
float2 id = floor(rowUV);
float2 offset = frac(rowUV)-.5;
float3 hashA = frac(id.xyx*float3(.1031,.1019,.0973));
hashA += dot(hashA,hashA.yzx+33.33);
float3 cut = frac((hashA.xxy+hashA.yzz)*hashA.zyx);
float3 tilt = frac(cut.zxy*float3(19.71,31.43,24.91))-.5;
float2 raw = offset + (cut.xy-.5)*.032 + float2(-offset.y,offset.x)*(.145*tilt.z);
float2 wall = abs(raw);
float2 corner = max(0.,wall-float2(.37,.365));
float edge = length(corner) + .013*sin(raw.x*19.+cut.z*15.)*sin(raw.y*16.);
float2 span = fwidth(field)*scale;
float fw = min(1.,max(span.x,span.y));
float clear = 1.-smoothstep(.34,1.04,fw);
float glaze = 1.-smoothstep(.058-.17*fw,.136+.122*fw,edge);
float bed = 1.-glaze;
float2 rim = sign(raw)*corner/(length(corner)+.014);
float2 spot = raw-.44*tilt.xy;
float glow = max(0.,1.-10.*dot(spot,spot));
float grit = sin(dot(raw,7.4+tilt.xy*16.)+cut.z*17.)*
             cos(dot(raw,5.4+tilt.zy*14.)+cut.x*19.);
float sparkle = .24*grit+.32*glow+.9*dot(raw,tilt.xy) +
                .39*tilt.z-.32*smoothstep(.018,.114,edge);
float2 slope = .245*tilt.xy + .23*rim*smoothstep(.016,.093,edge)
             + .042*float2(sparkle,sin(raw.y*18.+cut.y*12.));
float2 facet = slope.x*right+slope.y*down;
Cut = float4(facet*clear,bed*clear,clear);
Shards = float4(cut, sparkle);
float2 shift = (offset.x*right+offset.y*down)*float2(.874/4.899,.874/3.303)/(128.*scale);
return Drawing-shift*.92;
"""

PIGMENT = r"""
float nearView = Cut.w;
float seam = Cut.z;
float2 slope = Cut.xy;
float3 seed = Shards.xyz;
float scintilla = Shards.w;
float3 painted = lerp(Original,Stone,nearView*.87);
float v = dot(seed,float3(.29,.43,.28))-.5;
float glint = saturate(1.49*scintilla+.52*seed.z-.21);
float pale = glint*glint;
float3 silk = painted * (1. + nearView*(.48*v+.40*scintilla+.21*pale));
float3 leaf = float3(.858,.355,.005) + float3(.62,.68,.009)*v;
leaf += .50*float3(.81,.90,.045)*scintilla + float3(.18,.49,.35)*pale;
leaf = lerp(float3(.703,.315,.021),max(leaf,float3(.23,.054,.0006)),nearView);
float gilt = smoothstep(.18,.48,painted.r-.9*painted.b)*
             smoothstep(.11,.30,painted.g)*saturate(1.28-4.8*painted.b);
float border = saturate((1.-Weight)*6.);
float cover = Weight*(1.-border*gilt)*Show;
float3 foil = leaf*Ground;
bool grass = Ground.r<.7;
if(grass)
{
    // The four green courses are glass as well. Mix a few warmer and
    // colder cubes across each row to avoid bands of solid green.
    float stepGreen = saturate((Ground.r-.09)*2.91);
    float3 green = lerp(float3(.028,.092,.021),float3(.159,.224,.034),stepGreen);
    float chips = clamp(1.+nearView*(1.42*v+.58*scintilla),.39,1.91);
    foil = green*chips + float3(.022,.033,.012)*pale*nearView;
}
float3 detail = lerp(silk,leaf,gilt*.87);
float3 enamel = lerp(foil,detail,cover);
float gold = lerp(grass ? 0. : 1.,gilt,cover);
if(Letter < -1.5)
{
    enamel=float3(.38,.029,.016)*(1.+nearView*(.83*v+.47*scintilla));
    gold=0.;
}
else if(Letter < 0.)
{
    enamel=lerp(foil,float3(.009,.014,.055)*(1.+nearView*v),Show);
    gold*=1.-Show;
}
float3 joint = lerp(float3(.011,.007,.006),float3(.092,.021,.001),gold);
enamel=lerp(enamel,joint,seam*.91);
enamel*=1.-.089*(1.-nearView);
StoneNormal = normalize(float3(slope,1.));
float rough = .50-.18*gold+.29*seam+.106*(seed.x-.5)*nearView;
float metal = (.022+.63*gold)*(1.-seam);
Surface = float3(1.-.39*seam,clamp(rough,.23,.83),metal);
return saturate(enamel);
"""


def signature():
    return sha256((COURSES+PIGMENT).encode()).hexdigest()[:10]


def build(api, recipe, vertex):
    from water_material import custom
    expr = api['expr']
    uv = expr('TextureCoordinate', 0, coordinate_index=1)
    plate = recipe['mosaic']
    chips = custom(api, 'Cut glass across the offering panel', COURSES,
                   dict(Chart=expr('TextureCoordinate', 0), Drawing=uv),
                   [('Cut',4),('Shards',4)], size=2, col=3)
    whole = api['sample']('Color','Inlay',plate,uv)
    one = api['sample']('Color','',plate,chips)
    # At the edge of a chip the derivative of a snapped UV is discontinuous.
    # Fade to the ordinary filtered sample before individual joints get small.
    mode = api['u'].TextureMipValueMode.TMVM_MIP_LEVEL
    api['setprops'](one,mip_value_mode=mode,const_mip_value=0)
    letter = expr('ComponentMask', 1, r=False, g=True, b=False, a=False)
    api['wire'](uv,letter,'')
    feeds = dict(Original=whole, Stone=one, Cut=(chips,'Cut'), Shards=(chips,'Shards'),
                 Letter=letter, Ground=api['mul'](vertex,[1.,2.,6.],3),
                 Weight=(vertex,'A'), Show=api['scalar']('ShowImage',1.))
    base = custom(api, 'Gold leaf, stone and coloured glass', PIGMENT, feeds,
                  [('StoneNormal',3),('Surface',3)], col=5)
    def component(r,g,b):
        pin = expr('ComponentMask', 7, r=r, g=g, b=b, a=False)
        api['wire']((base,'Surface'),pin,'')
        return pin
    api['plug'](component(True,False,False),'AMBIENT_OCCLUSION')
    return base, (base,'StoneNormal'), component(False,True,False), component(False,False,True)

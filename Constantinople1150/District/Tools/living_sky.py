"""Back the Unreal atmosphere with a rotating stellar vault.

The material samples the same sky-view LUT and solar disc as the city
lights. The engine's volumetric cloud layer and fog composite in front.
The camera ray defines every direction, including from high in flight.
"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from sky_atlas import MOON, SIZE, STARS, HEMISPHERE, RADIUS, texture
from sky_1150 import GALACTIC_POLE, direction
from water_material import custom

SHADER="""
float3 ray = normalize(-EyeVector);
float high = saturate(ray.z);
float extinction = smoothstep(.007,.25,high);
float glow = Evening.x;
float dark = Evening.y;
float stars = Evening.z;
float forwardScatter = saturate(dot(ray,SunVector));
float horizon = exp2(-11.*high);
float solarHalo = exp2(-13.*(1.-forwardScatter));
float3 sky = max(Atmosphere,0.);
// Keep a clear blue opening over the strait against the pale marble.
// The ochre horizon cools more slowly than the zenith.
float day = smoothstep(.045,.38,SunVector.z);
float scatter = .12+.88*smoothstep(-.05,.62,high);
sky += day*scatter*(float3(.082,.397,.883)+sky*float3(.26,.67,1.02));
// Leave the warm morning and sunset unchanged. Lift the high clear sky
// towards noon so that the upper clouds stand out above the sea haze.
sky += smoothstep(.40,.82,SunVector.z)*smoothstep(.035,.57,high)*float3(.213,.739,1.53);
sky *= lerp(.80,1.,smoothstep(-.19,.002,ray.z));
float3 lastLight = float3(1.,.263,.066) * glow * (.011+.17*solarHalo);
sky += lastLight*horizon + dark*float3(.00084,.0017,.0053)*(.42+.58*high);

// Drift of feathered high cloud above the volumetric lower deck. One
// whole repeat each cycle guarantees continuity at the midnight seam.
float2 sheet = ray.xy/max(.14,.21+high);
float2 uv = sheet*.21 + float2(.13,Wheel.z);
float ice = Texture2DSample(Chart,ChartSampler,uv).r;
float loose = Texture2DSample(Chart,ChartSampler,uv*2.0+float2(.49,-Wheel.z)).r;
float veil = saturate(ice*.49+.17*loose)*smoothstep(.014,.17,high);
float3 blue = dot(sky,float3(.20,.42,.38))*float3(1.45,1.47,1.5);
float3 frost = max(blue,sky)*(.67+.42*forwardScatter);
frost += day*float3(.421,.405,.37)*scatter;
frost += lastLight*(.39+solarHalo*3.)+float3(.0014,.0021,.0049)*dark;
float3 result = lerp(sky,frost,veil);
// The disk node uses the enlarged visual diameter sent by LivingSky.
// Preserve integrated direct radiance, shadows and the old exposure.
result += (SunLight/(1.28*1.28))*(1.-.62*veil);

// Celestial north in the same coordinate frame as the city. Rotate a
// single sphere instead of repeating an equirectangular star texture.
float3 pole = normalize(CelestialNorth);
float3 field = ray*Wheel.y + cross(ray,pole)*Wheel.x + pole*dot(pole,ray)*(1.-Wheel.y);
float3 dustPlane = normalize(GalacticNorth);
float mistBand = abs(dot(field,dustPlane));
float2 clouds = Texture2DSample(Chart,ChartSampler,field.xy*.67+field.z*float2(.35,-.24)).gb;
float cloudB = Texture2DSample(Chart,ChartSampler,field.yz*2.1+field.x*.37).b;
float lane = .64*(1.-smoothstep(.004,.046,abs(mistBand-.03*clouds.x)))*clouds.x;
float milk = exp2(-8.*mistBand) * (.65*clouds.y+.35*cloudB)*(1.-lane);
float3 space = milk*milk*float3(.012,.015,.022);
float footprint = max(length(ddx(ray)),length(ddy(ray)));
float3 fieldX = ddx(field);
float3 fieldY = ddy(field);
[branch] if (stars>.0001 && high>0.)
{
    // Nearest reads retrieve exact stellar coordinates, never an image of
    // a star. Round light profiles retain their size under camera zoom.
    float2 hemisphere = field.xy*rsqrt(1.+abs(field.z));
    float2 starUV = float2(field.z>=0. ? .25 : .75,.25)+hemisphere*StarScale.xy;
    float3 cellData = round(Texture2DSampleLevel(BrightStars,BrightStarsSampler,starUV,0.).rgb*255.);
    [branch] if (cellData.z>0.)
    {
        // Invert the ray differential. This also prevents wide-angle
        // stretching near screen corners. Evaluate each close pair intact.
        float3 px = cross(fieldY,field);
        float3 py = cross(field,fieldX);
        float dp = dot(fieldX,px);
        float inverse = rcp(max(1.e-24,dp*dp));
        [loop] for (int j=0;j<min((int)cellData.z,5);j++)
        {
            float2 uvA = (cellData.xy+float2(2.*j+.5,.5))*StarScale.z;
            float4 a = Texture2DSampleLevel(BrightStars,BrightStarsSampler,uvA,0.);
            float4 b = Texture2DSampleLevel(BrightStars,BrightStarsSampler,uvA+float2(StarScale.z,0.),0.);
            float3 delta = field-((a.rgb*256.+b.rgb)*(2./257.)-1.);
            float2 q = float2(dot(delta,px),dot(delta,py));
            float d2 = dot(q,q)*inverse;
            float sigma = .510+.239*sqrt(a.a);
            float light = exp2(-.72135*d2/(sigma*sigma))+.024*exp2(-.235*d2);
            float3 tint = lerp(float3(.63,.783,1.),float3(1.,.803,.552),b.a);
            tint += float3(.176,.157,.162)*(1.-abs(2.*b.a-1.));
            space += (1.71*a.a)*light*tint;
        }
    }
    // Gaussian point spread and a bounded cell radius leave smooth stars
    // in the wide lens and keep bright pinpoints quiet under camera zoom.
    [unroll] for (int k=0;k<2;k++)
    {
        float density = k==0 ? 42. : 87.;
        float3 grid = field*density+17.43*k;
        float3 cell = floor(grid);
        float3 hash = frac(cell*float3(.1031,.11369,.13787));
        hash += dot(hash,hash.yzx+33.33);
        hash = frac((hash.xxy+hash.yzz)*hash.zyx);
        float3 delta = frac(grid)-(.24+.52*hash);
        float age = frac(dot(hash,float3(19.79,71.09,38.17)));
        float power = age*age*age*age;
        float radius = (k==0?.043:.049)*(.62+power*.92);
        radius = min(radius,footprint*density*(.61+.20*power));
        float width2 = radius*radius + min(.019,footprint*footprint*density*density*.32);
        float energy = exp2(-dot(delta,delta)/width2)*radius*radius/width2;
        float rarity = frac(dot(hash,float3(16.08,46.31,3.58)));
        float visible = smoothstep(.77-milk*.19,.84-milk*.19,rarity);
        float3 colour = lerp(float3(.62,.81,1.),float3(1.,.76,.49),hash.y*hash.y);
        float glint = 1.+.12*sin(6.283185*(Wheel.z*321.+age*13.))*(1.-.64*high);
        space += glint*colour*visible*energy*(.009+.078*power)*(k==0?1.:.54);
    }
}
result += space*extinction*stars*(1.-veil);

// Anchor the face to celestial north. Apparent diameter is 4.1 degrees
// aloft, approaching 4.8 degrees on the horizon. Use the centre's height
// for the whole disk, or a rising moon becomes egg-shaped.
float3 moon = normalize(MoonVector);
float lunarFace = dot(ray,moon);
float radius = .035771 + .006105*exp2(-11.*saturate(moon.z));
float3 right = normalize(cross(pole,moon));
float3 top = cross(moon,right);
float2 p = float2(dot(ray,right),dot(ray,top))/radius;
float rho = length(p);
float edge = clamp(footprint*.55/radius,.0001,.35);
float disc = (1.-smoothstep(1.-edge,1.+edge,rho))*step(0.,lunarFace);
float altitude = smoothstep(-.003,.18,moon.z);
float3 ivory = lerp(float3(1.,.50,.234),float3(.78,.89,1.),altitude);
float sunCos = dot(SunVector,moon);
float fullness = saturate(.5-.5*sunCos);
// Suppress artistic disk overlap during conjunction. No solar occultation.
float luna = smoothstep(0.,.008,ray.z)*(1.-smoothstep(.985,.9962,sunCos));
float glare = exp2(-105.*max(0.,1.-lunarFace));
result += ivory*.008*glare*luna*MoonDim*dark*(1.-.63*veil);
[branch] if (disc*luna>.000001)
{
    float2 lunarUV = .5+float2(.5,-.5)*p;
    float lod = max(0.,log2(max(footprint*LunarHalfSize/radius,.0001))-.19);
    float rock = Texture2DSampleLevel(LunarMap,LunarMapSampler,lunarUV,lod).r;
    float depth = sqrt(saturate(1.-dot(p,p)));
    float3 localNormal = p.x*right+p.y*top-depth*moon;
    float cosine = dot(localNormal,SunVector);
    float t = Eclipse-1.5;
    float inEvent = 1.-smoothstep(.37,.5,abs(t));
    float phase = lerp(cosine,depth,inEvent);
    float lit = pow(saturate(phase),.43)*smoothstep(-.006,.013,phase);
    float earthshine = dark*(.006+.043*(1.-fullness))*(.33+.67*depth);
    float albedo = (.048+1.34*rock);
    float3 face = ivory*albedo*(.91*lit+earthshine);
    // The umbra is 2.8 lunar radii. Its grazing chord meets the disk at
    // .178/.822, enclosing it at .353/.647. A wider penumbra leads it.
    // Colour varies across the shadow as well as over the crater mask.
    [branch] if (Eclipse>=1.)
    {
        float2 drift = float2(11.682*t,.539);
        float2 centre = float2(.94*drift.x-.34117*drift.y,.34117*drift.x+.94*drift.y);
        float shadow = distance(p,centre);
        float penumbra = 1.-smoothstep(2.8,4.866,shadow);
        float umbra = 1.-smoothstep(2.682,2.913,shadow);
        float rim = smoothstep(.19,2.86,shadow);
        float3 copper = lerp(float3(.109,.014,.008),float3(.564,.157,.041),rim*rim);
        copper += float3(.171,.107,.049)*exp2(-26.*abs(shadow-2.69));
        face *= lerp(float3(1.,1.,1.),float3(.517,.434,.422),penumbra);
        face = lerp(face,copper*albedo*(.38+.62*pow(depth,.53)),umbra);
    }
    // In daylight the same ice layer and atmospheric foreground cross
    // the lunar face. Preserve the night silhouette even on its dark side.
    float3 foreground = lerp(sky,frost,veil);
    float3 body = foreground*(1.-.73*dark)+face*(1.-.73*day)*(1.-.88*veil);
    result = lerp(result,body,disc*luna);
}
return max(0.,result);
"""

def install(api):
    u=api['u']
    tag=api['tag']
    edit=api['edit']
    setprops=api['setprops']
    label='M_CelestialVault'
    path=api['matfolder']+label
    pole=direction(0.,90.)
    geometry=(pole,GALACTIC_POLE,SIZE,HEMISPHERE,RADIUS,STARS,MOON)
    signature=sha256(Path(__file__).read_bytes()+repr(geometry).encode()).hexdigest()
    material=api['lookup'](path)
    atlas=api['texture']('VaultSky_M','Masks')
    moon=texture(api,MOON,SIZE,SIZE)
    stellar=texture(api,STARS,2*HEMISPHERE,2*HEMISPHERE)
    if not material or api['SURFACES'] or api['cache'].get(path)!=signature:
        if material:edit.delete_all_material_expressions(material)
        else:material=api['factory'].create_asset(label,api['matfolder'].rstrip('/'),u.Material,u.MaterialFactoryNew())
        setprops(material,shading_model=u.MaterialShadingModel.MSM_UNLIT,is_sky=True,two_sided=True)
        api['master']=material
        api['nextrow']=defaultdict(int)
        expr,vec=api['expr'],api['vector']
        eye=expr('CameraVectorWS',0)
        # Stop the virtual planet's black underside making a hard horizontal
        # seam between the atmosphere and the far sea in elevated views.
        atmosphere_ray=custom(api,'Fade over the distant water',
            'float3 d=normalize(-EyeVector); return normalize(float3(d.xy,max(d.z,.002)));',
            {'EyeVector':eye},col=2)
        atmosphere=expr('SkyAtmosphereViewLuminance',4)
        api['wire'](atmosphere_ray,atmosphere,'')
        solar=vec('SolarDisc',[.834,-.389,.391])
        sunlight=expr('SkyAtmosphereLightDiskLuminance',2,light_index=0)
        api['wire']((solar,'A'),sunlight,'')
        evening=vec('EveningLight',[0.,0.,0.])
        wheel=vec('CelestialTurn',[0.,1.,0.])
        masks=u.MaterialSamplerType.SAMPLERTYPE_MASKS
        shader=custom(api,'Cirrus, historical stars, lunar phases and Earth shadow',SHADER,{
            'EyeVector':eye,
            'Atmosphere':atmosphere,
            'SunLight':sunlight,
            'SunVector':solar,
            'MoonVector':vec('LunarDisc',[-.715,.304,-.629]),
            'Evening':evening, 'MoonDim':(evening,'A'),
            'Wheel':wheel, 'Eclipse':(wheel,'A'),
            'CelestialNorth':api['const'](pole),
            'GalacticNorth':api['const'](GALACTIC_POLE),
            'LunarHalfSize':api['const'](.5*SIZE),
            'StarScale':api['const']([RADIUS/(2*HEMISPHERE),RADIUS/(2*HEMISPHERE),1./(2*HEMISPHERE)]),
            'BrightStars':expr('TextureObject',0,texture=stellar,
                               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),
            'LunarMap':expr('TextureObjectParameter',0,texture=moon,
                            parameter_name='LunarSurface',sampler_type=masks),
            'Chart':expr('TextureObject',0,texture=atlas,sampler_type=masks)})
        api['plug'](shader,'EMISSIVE_COLOR')
        api['save'](material)
        api['cache'][path]=signature
        api['savecache']()
    sphere=api['lib'].load_asset('/Engine/BasicShapes/Sphere')
    dome=tag(api['actors'].spawn_actor_from_object(sphere,u.Vector(0,0,0),u.Rotator()),
             'Celestial vault','CelestialVault')
    dome.set_actor_scale3d(u.Vector(60000.,60000.,60000.))
    dome.set_actor_enable_collision(False)
    dome.set_actor_hidden_in_game(True)
    c=dome.static_mesh_component
    c.set_collision_profile_name('NoCollision')
    c.set_cast_shadow(False)
    c.set_visibility(False)
    c.set_material(0,material)
    setprops(c,affect_distance_field_lighting=False,affect_dynamic_indirect_lighting=False,
        visible_in_ray_tracing=False,receives_decals=False)
    api['info']('celestial dome prepared for the living cycle')

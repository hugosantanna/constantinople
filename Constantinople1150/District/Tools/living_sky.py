"""Back the Unreal atmosphere with a rotating stellar vault.

The material samples the same sky-view LUT and solar disc as the city
lights. The engine's volumetric cloud layer and fog composite in front.
The camera ray defines every direction, including from high in flight.
"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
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
result += SunLight*(1.-.62*veil);

// Celestial north in the same coordinate frame as the city. Rotate a
// single sphere instead of repeating an equirectangular star texture.
float3 pole = normalize(float3(-.41656,-.62929,.65617));
float3 field = ray*Wheel.y + cross(ray,pole)*Wheel.x + pole*dot(pole,ray)*(1.-Wheel.y);
float3 dustPlane = normalize(float3(-.702,.224,.688));
float mistBand = abs(dot(field,dustPlane));
float cloudA = Texture2DSample(Chart,ChartSampler,field.xy*.67+field.z*float2(.35,-.24)).b;
float cloudB = Texture2DSample(Chart,ChartSampler,field.yz*2.1+field.x*.37).b;
float milk = exp2(-9.*mistBand) * (.65*cloudA+.35*cloudB);
float3 space = milk*milk*float3(.009,.012,.018);
float footprint = max(length(ddx(ray)),length(ddy(ray)));
[branch] if (stars>.0001 && high>0.)
{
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
        float width2 = radius*radius + min(.019,footprint*footprint*density*density*.32);
        float energy = exp2(-dot(delta,delta)/width2)*radius*radius/width2;
        float rarity = frac(dot(hash,float3(16.08,46.31,3.58)));
        float visible = smoothstep(.77-milk*.19,.84-milk*.19,rarity);
        float3 colour = lerp(float3(.62,.81,1.),float3(1.,.76,.49),hash.y*hash.y);
        float glint = 1.+.12*sin(6.283185*(Wheel.z*321.+age*13.))*(1.-.64*high);
        space += glint*colour*visible*energy*(.032+.59*power)*(k==0?1.:.54);
    }
}
result += space*extinction*stars*(1.-veil);

// Gibbous moon. Finite radius, a soft limb and a spherical terminator.
// The crater albedo is original artwork and is not a measured lunar map.
float3 right = normalize(cross(float3(0.,0.,1.),MoonVector));
float3 top = cross(MoonVector,right);
float lunarFace = dot(ray,MoonVector);
float radius = .01414*(1.+.13*horizon);
float2 p = float2(dot(ray,right),-dot(ray,top))/radius;
float rho = length(p);
float edge = min(.43,footprint*.52/radius);
float disc = (1.-smoothstep(1.-edge,1.+edge,rho))*step(0.,lunarFace);
float crater = Texture2DSample(Chart,ChartSampler,.5+.47*p).g;
float phase = saturate(dot(float3(p.x,-p.y,sqrt(saturate(1.-rho*rho))),float3(.371,.14,.918)));
float altitude = smoothstep(-.003,.18,high);
float3 ivory = lerp(float3(1.,.48,.21),float3(.71,.85,1.),altitude);
float luna = smoothstep(-.007,.046,high)*smoothstep(.01,.6,dark);
float glare = exp2(-105.*max(0.,1.-lunarFace));
result += ivory*.008*glare*luna*(1.-.63*veil);
float3 relief = ivory*(.12+1.2*crater)*(.008+.83*pow(phase,.39));
result = lerp(result,relief+sky*.32,disc*luna*(1.-.75*veil));
return max(0.,result);
"""

def install(api):
    u=api['u']
    tag=api['tag']
    edit=api['edit']
    setprops=api['setprops']
    label='M_CelestialVault'
    path=api['matfolder']+label
    signature=sha256(Path(__file__).read_bytes()).hexdigest()
    material=api['lookup'](path)
    atlas=api['texture']('VaultSky_M','Masks')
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
        direction=custom(api,'Fade over the distant water',
            'float3 d=normalize(-EyeVector); return normalize(float3(d.xy,max(d.z,.002)));',
            {'EyeVector':eye},col=2)
        atmosphere=expr('SkyAtmosphereViewLuminance',4)
        api['wire'](direction,atmosphere,'')
        shader=custom(api,'High cirrus, far stars and a gibbous moon',SHADER,{
            'EyeVector':eye,
            'Atmosphere':atmosphere,
            'SunLight':expr('SkyAtmosphereLightDiskLuminance',0,light_index=0),
            'SunVector':vec('SolarDisc',[.834,-.389,.391]),
            'MoonVector':vec('LunarDisc',[-.715,.304,-.629]),
            'Evening':vec('EveningLight',[0.,0.,0.]),
            'Wheel':vec('CelestialTurn',[0.,1.,0.]),
            'Chart':expr('TextureObject',0,texture=atlas,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)})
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

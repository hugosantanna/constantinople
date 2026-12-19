"""Emissive gas over the burnt fibres of a hand torch.

The six faces of a local box provide the ray entry in vertex RGB. Units
inside the box are centimetres. Advection upwards is sampled in space,
so the flame has the same shape from the street, the hand or the side.
"""

VOLUME=r"""
struct Plume
{
    // Smooth value noise on adjacent horizontal planes.
    float noise3(float3 x)
    {
        float3 g = floor(x);
        float3 f = frac(x);
        f = f*f*(3.-2.*f);
        float4 k = dot(g,float3(1.,57.,113.)) + float4(0.,1.,57.,58.);
        float4 a = frac(k*.1031);
        float4 b = frac((k+113.)*.1031);
        a *= a+33.33;
        b *= b+33.33;
        float4 n = lerp(frac((a+a)*a),frac((b+b)*b),f.z);
        float2 ab = lerp(n.xz,n.yw,f.x);
        return lerp(ab.x,ab.y,f.y)-.5;
    }
};
Plume plume;
float3 size = float3(23.6,23.6,31.8);
float3 pos = saturate(Corner.rgb)*size;
float3 ray = -normalize(Toward.xyz);
float3 farPlane = lerp(pos,size-pos,step(0.,ray))/max(abs(ray),.00001);
float through = min(farPlane.x,min(farPlane.y,farPlane.z));
const int n=20;
float ds=through/float(n);
float3 p = pos-float3(11.8,11.8,2.15)+ray*(.5*ds);
float3 light = 0.;
float T=fmod(Seconds,600.);
float2 gust = float2(.57*sin(4.1*T)+.34*sin(9.12*T),-.95+.26*cos(4.7*T));
float flow = 1.73*sin(6.1*T)+1.35*cos(13.7*T);
float soot = 1.;
[loop] for(int i=0;i<n;i++,p+=ds*ray)
{
    float t=saturate(p.z/27.);
    float2 xy=p.xy-gust*t*(2.+3.*t);
    if(p.z<-.4||p.z>28.||dot(xy,xy)>69.) continue;
    float3 v=float3(xy,p.z-32.*T)*float3(.203,.203,.123);
    float drift=plume.noise3(v+float3(2.,0.,.2*T));
    float curl=plume.noise3(v*1.92-float3(.41*T,.525*T,0.));
    float grain=plume.noise3(v*float3(4.,4.,3.69)+float3(8.,17.,.835*T));
    float3 jet=float3(xy+float2(drift,curl)*(.64+t*4.1),p.z);
    float h=jet.z-flow*t;
    float kernel=length(jet.xy)+.153*max(h,0.);
    float layers=drift*3.63+curl*1.35+grain*.75;
    float burn=(4.19+.48*sin(h*.46)-kernel+layers)*.513;
    float density=smoothstep(-.32,.97,burn)*smoothstep(-.38,2.,p.z)*
                  (1.-smoothstep(17.,28.,p.z))*(.61+.63*abs(curl));
    float heat=saturate(.27+.64*burn-.392*t+.29*grain);
    float3 hue=lerp(float3(1.,.045,.002),float3(1.,.385,.056),heat);
    hue += float3(.32,.39,.29)*pow(heat,4.)*(1.-t);
    float alpha=1.-exp(-density*ds*.417);
    light+=hue*(.412+heat*3.6)*alpha*soot;
    soot*=1.-alpha;
}
return light*clamp(rcp(max(Exposure,.04)),.061,23.);
"""


def build(api,vertices):
    from water_material import custom
    u=api['u']
    api['setprops'](api['master'],blend_mode=u.BlendMode.BLEND_ADDITIVE,
                    shading_model=u.MaterialShadingModel.MSM_UNLIT)
    expr=api['expr']
    # Enum entries in generated Python bindings can include their C++
    # prefix depending on engine version.
    def value(owner,space):
        return getattr(owner,next(x for x in dir(owner) if x==space or x.endswith('_'+space)))
    to_hand=expr('Transform',2,
        transform_source_type=value(u.MaterialVectorCoordTransformSource,'WORLD'),
        transform_type=value(u.MaterialVectorCoordTransform,'LOCAL'))
    api['wire'](expr('CameraVectorWS',0),to_hand,'')
    feeds=dict(Corner=vertices,Toward=to_hand,Seconds=expr('Time',0),
               Exposure=expr('EyeAdaptation',1))
    api['plug'](custom(api,'Oil and tow',VOLUME,feeds),'EMISSIVE_COLOR')
    api['plug'](api['const'](1.),'OPACITY')

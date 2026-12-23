"""Smoke and flour in the air of the Bakery on the Mese (package 4, row 4.4).

A volume material on an ordinary box. The engine fills the box's own bounds
into the volumetric fog that install.py already switches on, so the haze is
lit and shadowed by every light with a volumetric scattering intensity.
Extinction goes to SUBSURFACE_COLOR in 1/metre; the box's vertex colours are
not available there. Pure Python: used by the bake (piece, recipe) and by
install.py (build).

The smoke hangs at the back: from the counter (y -4.4) to the open front
(y -1.2) it thins out to nothing, as fresh air comes in there. Spread evenly,
the sunbeam of the first window stood in the room like a sheet of gauze.
At the oven's mouth it is dense enough to be seen in the light of the fire, but
gone a metre higher: a plume before the whole chimney made its soot look grey.

Recipe parameters, so that a change of strength needs no new shader:
  opacity (Clarity)  extinction of the layer under the ceiling, 1/m
  color   (Pigment)  albedo of the smoke
  rough   (Roughness) strength of the wisps, 1 = as written below
"""
import hashlib
from mese_rig import ORIGIN,ANGLE
from math import cos,radians,sin

# Shop frame, metres. Kept in step with density() below, which the offline
# check runs instead of the shader.
CODE=r"""
struct Air
{
    float sq(float v){return v*v;}
    float n3(float3 x)
    {
        float3 g=floor(x);float3 f=frac(x);f=f*f*(3.-2.*f);
        float4 k=dot(g,float3(1.,57.,113.))+float4(0.,1.,57.,58.);
        float4 a=frac(k*.1031);float4 b=frac((k+113.)*.1031);
        a*=a+33.33;b*=b+33.33;
        float4 n=lerp(frac((a+a)*a),frac((b+b)*b),f.z);
        float2 ab=lerp(n.xz,n.yw,f.x);
        return lerp(ab.x,ab.y,f.y)-.5;
    }
};
Air air;
float2 d=At.xy*.01-float2(ORIGIN_X,ORIGIN_Y);
float3 p=float3(d.x*TURN_C+d.y*TURN_S,d.y*TURN_C-d.x*TURN_S,At.z*.01-(ORIGIN_Z));
float T=fmod(Seconds,900.);
float slow=air.n3(p*float3(.8,.8,1.7)+float3(.031*T,.043*T,-.05*T)+7.)
          +.5*air.n3(p*float3(1.9,1.9,3.1)-float3(.05*T,.02*T,.11*T));
float quick=air.n3(p*float3(2.6,2.6,1.9)+float3(0.,.06*T,-.62*T)+3.)
          +.5*air.n3(p*float3(5.7,5.7,4.1)-float3(.1*T,0.,1.3*T));
slow*=Wisps;quick*=Wisps;
float high=smoothstep(1.9,3.2,p.z);
float hot=exp(-air.sq((p.x-.7)/2.2)-air.sq((p.y+6.)/1.9));
float room=.14+.86*high*(.55+.75*hot)*saturate(1.+1.1*slow);
float t=saturate((p.z-1.55)/1.6);
float mouth=24.*exp(-air.sq((p.x-.7)/(.42+.35*t))-air.sq((p.y+6.2-.35*t)/(.13+.30*t)))
            *smoothstep(1.42,1.72,p.z)*pow(max(1.-.75*t,.001),3.5)*saturate(.75+1.9*quick);
float meal=.75*exp(-air.sq((p.x-3.2)/.80)-air.sq((p.y+3.55)/.75)-air.sq((p.z-1.10)/.38))*saturate(.9+1.3*slow);
float sun=.20*(1.-smoothstep(-4.9,-1.2,p.x))*(1.-smoothstep(2.3,2.9,p.z));
float edge=(1.-smoothstep(4.65,4.98,abs(p.x)))*smoothstep(-8.18,-7.9,p.y)*(1.-smoothstep(-4.4,-1.2,p.y));
return max(0.,(room+mouth+meal+sun)*edge*Gain);
"""
for _key,_value in (('ORIGIN_X',ORIGIN[0]),('ORIGIN_Y',ORIGIN[1]),('ORIGIN_Z',ORIGIN[2]),
                    ('TURN_C',cos(radians(ANGLE))),('TURN_S',sin(radians(ANGLE)))):
    CODE=CODE.replace(_key,'%.6f'%_value)
REVISION=hashlib.sha256(CODE.encode()).hexdigest()[:8]
# Shop box of the piece: inside the walls, up to the boards, open to the front.
BOX=((-4.99,-8.19,.02),(4.99,-.30,3.52))

def recipe(finish,strength=.05,wisps=1.):
    """Register the finish. thin and opacity keep the piece out of the cuts
    of joins.py and mark it as glass for the web edition."""
    return finish('MeseHaze',[.80,.75,.68],wisps,0.,haze=True,thin=True,opacity=strength)

def build(api):
    """Graph of the master material; install.makeparent calls it and returns."""
    from water_material import custom
    u=api['u'];expr=api['expr']
    api['setprops'](api['master'],material_domain=u.MaterialDomain.MD_VOLUME,
                    blend_mode=u.BlendMode.BLEND_ADDITIVE)
    feeds=dict(At=expr('WorldPosition',0),Seconds=expr('Time',0),
               Gain=api['scalar']('Clarity',.05),Wisps=api['scalar']('Roughness',1.))
    api['plug'](custom(api,'Smoke and flour',CODE,feeds,size=1),'SUBSURFACE_COLOR')
    api['plug'](api['vector']('Pigment',[.80,.75,.68]),'BASE_COLOR')

def density(p,seconds=0.,gain=1.,wisps=0.):
    """The same field in numpy for offline checks (without the noise)."""
    import numpy as np
    x,y,z=np.moveaxis(np.asarray(p,'f8'),-1,0)
    ss=lambda a,b,v:(lambda q:q*q*(3.-2.*q))(np.clip((v-a)/(b-a),0.,1.))
    hot=np.exp(-((x-.7)/2.2)**2-((y+6.)/1.9)**2)
    room=.14+.86*ss(1.9,3.2,z)*(.55+.75*hot)
    t=np.clip((z-1.55)/1.6,0.,1.)
    mouth=24.*np.exp(-((x-.7)/(.42+.35*t))**2-((y+6.2-.35*t)/(.13+.30*t))**2)*ss(1.42,1.72,z)*np.maximum(1.-.75*t,.001)**3.5*.75
    meal=.75*np.exp(-((x-3.2)/.80)**2-((y+3.55)/.75)**2-((z-1.10)/.38)**2)*.9
    sun=.20*(1.-ss(-4.9,-1.2,x))*(1.-ss(2.3,2.9,z))
    edge=(1.-ss(4.65,4.98,abs(x)))*ss(-8.18,-7.9,y)*(1.-ss(-4.4,-1.2,y))
    return np.maximum(0.,(room+mouth+meal+sun)*edge*gain)

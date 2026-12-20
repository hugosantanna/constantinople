"""Generate the Bell Vault's optional occlusion pass with the guide materials.

Only the posed resident and their gear write custom depth. No stencil mode,
scene capture, project-wide grading change or screen-space proxy for a body.
"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from water_material import custom


SHADER = r"""
// These are linear camera depths in cm. Reject background and distant
// custom-depth users before reading neighbours. Keep visible steel intact.
float3 original = Plate.rgb;
float heroZ = Worn.r;
float behind = heroZ - Nearest.r;
[branch] if (behind < 3.0 || abs(Heading.z - heroZ) > 345.0) return original;

float2 uv = GetDefaultSceneTextureUV(Parameters, PPI_CustomDepth);
float2 stepX = float2(View.BufferSizeAndInvSize.z, 0);
float2 stepY = float2(0, View.BufferSizeAndInvSize.w);
float4 around = float4(
    SceneTextureLookup(Parameters, uv-stepX, PPI_CustomDepth, false).r,
    SceneTextureLookup(Parameters, uv+stepX, PPI_CustomDepth, false).r,
    SceneTextureLookup(Parameters, uv-stepY, PPI_CustomDepth, false).r,
    SceneTextureLookup(Parameters, uv+stepY, PPI_CustomDepth, false).r);

// A broken bright line on every joint can hide a wind-up. Give the outer
// contour most of the light and carry only a trace along overlapping gear.
float4 jump = around-heroZ;
float4 rims = .22*smoothstep(16.0,42.0,jump) + .78*smoothstep(62.0,150.0,jump);
float rim = max(max(rims.x,rims.y),max(rims.z,rims.w));
float reach = clamp(View.ViewSizeAndInvSize.y / 720.0,1.0,2.4);
float2 x = stepX*reach, y = stepY*reach;
float4 diagonal = float4(
    SceneTextureLookup(Parameters,uv-x-y,PPI_CustomDepth,false).r,
    SceneTextureLookup(Parameters,uv+x-y,PPI_CustomDepth,false).r,
    SceneTextureLookup(Parameters,uv-x+y,PPI_CustomDepth,false).r,
    SceneTextureLookup(Parameters,uv+x+y,PPI_CustomDepth,false).r);
float4 farEdge = smoothstep(50.0,150.0,diagonal-heroZ);
rim = max(rim, .52*saturate(dot(farEdge,float4(.57,.57,.57,.57))));
float2 outward = float2(rims.y-rims.x,rims.w-rims.z);
float ahead = saturate(dot(outward, Heading.xy));
float3 silver = lerp(float3(.33,1.04,1.37),float3(1.55,1.32,.74),ahead);
float3 dyed = original * float3(.44,.58,.62) + float3(.009,.168,.235)*View.OneOverPreExposure;
float3 ink = lerp(dyed,original*.24 + silver*View.OneOverPreExposure,rim);
return lerp(original,ink,Opacity*smoothstep(3.0,10.0,behind));
"""


def install(api):
    """Always cook in /Game/Guide. No vault mesh is present in the city map."""
    u, edit = api['u'], api['edit']
    name = 'M_VaultOutline'
    key = '/Game/Guide/' + name
    revision = sha256(Path(__file__).read_bytes()).hexdigest()
    material = api['lookup'](key)
    if material and not api['SURFACES'] and api['cache'].get(key) == revision:
        return
    if material:
        edit.delete_all_material_expressions(material)
    else:
        material = api['factory'].create_asset(name, '/Game/Guide', u.Material, u.MaterialFactoryNew())
    api['setprops'](material, material_domain=u.MaterialDomain.MD_POST_PROCESS,
                    blendable_location=u.BlendableLocation.BL_SCENE_COLOR_BEFORE_DOF)
    api['master'] = material
    api['nextrow'] = defaultdict(int)
    view = u.SceneTextureId

    def plate(kind):
        return api['expr']('SceneTexture', 0, scene_texture_id=kind)

    inputs = dict(Plate=plate(view.PPI_POST_PROCESS_INPUT0), Nearest=plate(view.PPI_SCENE_DEPTH),
                  Worn=plate(view.PPI_CUSTOM_DEPTH), Heading=api['vector']('VaultHeading', [0., 0., 0.]),
                  Opacity=api['scalar']('VaultOpacity', 0.))
    result = custom(api, 'Resident behind a foe', SHADER, inputs, col=3)
    api['plug'](result, 'EMISSIVE_COLOR')
    api['save'](material)
    api['cache'][key] = revision
    api['savecache']()
    api['info']('vault outline ' + revision[:12])

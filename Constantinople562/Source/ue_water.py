"""Live fountain rendering, centimetres in UE, metres in the wave solver."""
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
ed=u.MaterialEditingLibrary
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
def log(t):u.log('Water | '+str(t))
target='/Game/CisternWater'
atlas=lib.load_asset(target+'/BasinWaves')
assert atlas
def make(name,color,rough=.07,spec=.28,opacity=None,ior=0,normal=None,wpo=None,emission=None,water=False,metal=0.,both=False):
    path=target+'/'+name
    if lib.does_asset_exist(path):
        mat=lib.load_asset(path)
        ed.delete_all_material_expressions(mat)
    else:mat=tools.create_asset(name,target,u.Material,u.MaterialFactoryNew())
    prop=mat.set_editor_property
    prop('two_sided',both)
    if water:
        prop('shading_model',u.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    elif opacity is not None:
        prop('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        prop('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        prop('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
        prop('screen_space_reflections',True)
        prop('output_translucent_velocity',True)
    if ior:prop('refraction_method',u.RefractionMode.RM_INDEX_OF_REFRACTION)
    if normal:prop('tangent_space_normal',False)
    def expr(cls,x,y):return ed.create_material_expression(mat,cls,x,y)
    ports={}
    def source(k):
        if k in ports:return ports[k]
        cls=dict(Coords='TextureCoordinate',ClockSec='Time',WaveMap='TextureObject',WS='WorldPosition',EyeDir='CameraVectorWS',FaceN='VertexNormalWS',Fres='Fresnel')
        m=expr(getattr(u,'MaterialExpression'+cls[k]),-1350,160*len(ports))
        if k=='WaveMap':
            m.set_editor_property('texture',atlas)
            m.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        ports[k]=m
        return m
    def node(key,code,x,y,dim=3):
        if isinstance(code,tuple):
            n=expr(u.MaterialExpressionConstant3Vector,x,y)
            n.set_editor_property('constant',u.LinearColor(*code,1))
        elif isinstance(code,(int,float)):
            n=expr(u.MaterialExpressionConstant,x,y)
            n.set_editor_property('r',code)
        else:
            n=expr(u.MaterialExpressionCustom,x,y)
            n.set_editor_property('description',name+' '+key)
            inputs=[]
            names=[k for k in ('Coords','ClockSec','WaveMap','WS','EyeDir','FaceN','Fres') if k in code]
            for k in names:
                pin=u.CustomInput()
                pin.set_editor_property('input_name',k)
                inputs.append(pin)
            n.set_editor_property('inputs',inputs)
            n.set_editor_property('output_type',getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
            n.set_editor_property('code',code)
            for k in names:assert ed.connect_material_expressions(source(k),'',n,k),k
        return n
    for i,(key,val,dim) in enumerate([('BASE_COLOR',color,3),('METALLIC',metal,1),('SPECULAR',spec,1),('ROUGHNESS',rough,1),('EMISSIVE_COLOR',emission,3),('OPACITY',opacity,1),('NORMAL',normal,3),('WORLD_POSITION_OFFSET',wpo,3),('REFRACTION',ior if ior else None,1)]):
        if val is None:continue
        assert ed.connect_material_property(node(key,val,-680,i*170,dim),'',getattr(u.MaterialProperty,'MP_'+key)),key
    if water:
        output=expr(u.MaterialExpressionSingleLayerWaterMaterialOutput,-200,-640)
        for i,(k,val) in enumerate([('ScatteringCoefficients',(.00072,.00175,.00215)),('AbsorptionCoefficients',(.0074,.0021,.0014)),('PhaseG',.22),('ColorScaleBehindWater',(1.09,1.41,1.48))]):
            assert ed.connect_material_expressions(node(k,val,-720,-840+i*140),'',output,k),k
    assert lib.save_loaded_asset(mat,False)
    log('Shader '+name)
    return mat

# One atlas sample shared conceptually by the surface, the displaced mesh and the stone beneath it.
sample="""
float fp=frac(ClockSec*.25)*64;
float idx=floor(fp);
float nx=fmod(idx+1,64.);
float2 uv0=clamp(P/8.4+.5,.002,.998);
float2 A=(uv0+float2(fmod(idx,8.),floor(idx*.125)))*.125;
float2 B=(uv0+float2(fmod(nx,8.),floor(nx*.125)))*.125;
float4 wave=lerp(Texture2DSampleLevel(WaveMap,WaveMapSampler,A,0),Texture2DSampleLevel(WaveMap,WaveMapSampler,B,0),frac(fp));
"""
uv='float2 P=(Coords-.5)*10.;\n'
impact="""
float delta=atan2(P.y,P.x)-.5846853;
float theta=.5846853+.523598776*round(delta/.523598776);
float2 R=P-2.869*float2(cos(theta),sin(theta));
float D=length(R);
float q=ClockSec*6.283185;
float f1=sin(dot(P,float2(9,13))-q*.75+sin(P.x*3+q*.5));
float f2=cos(dot(P,float2(-18,12))+q*1.25+f1*.8);
float f3=sin(dot(P,float2(33,-24))-q*1.75+f2*.8);
float w=sin(32*D-3*q+theta*3);
float turb=sin(P.x*102+q*2+2*f2)*cos(P.y*129+f3*3-q*2.25);
float froth=saturate((.23-D+.047*f1+.062*f2+.058*turb+.035*w)*6.8);
"""
height=uv+sample+impact+"""
return float3(0,0,(wave.b-.5)*9.+.22*f1+.13*f2+.06*f3+1.6*froth);
"""
norm=uv+sample+impact+"""
float2 micro=sin(P*79+sin(P.yx*32+q)+q*2.5);
float2 slope=(wave.rg-.5)*1.52+.024*micro+.024*float2(f1+f2,f2+f3);
slope+=R/max(D,.005)*(.114*w*exp(-1.45*D))+.36*froth*micro;
return normalize(float3(slope,1));
"""
pool=make('ClearBasin',uv+impact+'return lerp(float3(.008,.037,.042),float3(.76,.91,.94),froth);',rough=uv+impact+'return .057+.21*froth;',opacity=uv+impact+'return .045+.89*froth;',ior=1.333,normal=norm,wpo=height,water=True)
upper=make('Headwater',(.015,.052,.059),rough=.071,opacity=.12,ior=1.333,normal=uv+"""
float r=length(P);
return normalize(float3(.155*cos(r*49-19*ClockSec)*P/max(.01,r)+.035*sin(P.yx*53+ClockSec*13),1));
""",water=True)
bedsource='float2 P=(WS.xy+float2(5336.869,3532.397))*.01;\n'+sample+"""
float radius=length(P);
float2 cell=P*2.82;
float2 tile=abs(frac(cell)-.5);
float seam=smoothstep(.479,.497,max(tile.x,tile.y));
float vein=.55+.23*cos(P.x*6+sin(P.y*4+cos(P.x*3))+P.y*9)+.12*sin(P.x*23+P.y*25+sin(17*P.x));
float band=smoothstep(.014,.006,min(abs(radius-3.76),abs(radius-3.67)));
float3 stone=lerp(float3(.25,.39,.37),float3(.59,.64,.56),vein)*(1-.42*seam);
stone=lerp(stone,float3(.095,.181,.17),band);
float caustic=pow(max(.01,wave.a*3.52),1.52);
"""
bed=make('SubmergedStone',bedsource+'return stone*(.49+.39*caustic);',.32,.30,emission=bedsource+'return float3(.165,.385,.361)*(.49+caustic*.94);')
# Advection is measured from the orifice. The flow accelerates along a free-fall trajectory.
adv="""
float u=Coords.x;
float n=floor(Coords.y);
float angle=.5846853-n*.5235987756;
float2 radial=float2(cos(angle),sin(angle));
float age=u*.782-ClockSec;
float h=age*6.2831853;
float k=sin(h*5.5+4.42*n+sin(h*2.25+n)*.64);
float m=cos(10.25*h+n*1.8+1.4*k);
float small=sin(19.25*h+2.77*n+m);
"""
offset=adv+"""
float2 side=float2(radial.y,-radial.x);
float2 xy=radial*2.4*u*u*cos(2.75*h+n*1.3)+side*(.3+u*1.8)*u*k;
float speed=length(float2(1.765,1.09-9.81*u*.78274));
float radius=4.5*sqrt(2.074/speed);
float t=saturate((u-.22)*1.43);
float size=max(.025,1.+.07*k+.1*m+t*(.47*k+.39*m+.225*small+.132*sin(4.*dot(FaceN.xy,side)+7*h)-.295));
return float3(xy,u*(m-k))+FaceN*radius*(size-1.);
"""
glass=adv+"""
float shine=saturate(.44+.28*m+.2*small+.18*k);
float edge=pow(saturate(Fres),.46);
"""
jet=make('Falls',(.48,.69,.735),.058,.43,opacity=glass+"""
return saturate(.139+.105*u+.123*shine+edge*.5+.24*u*u*max(0.,small));
""",ior=1.042,wpo=offset,emission=glass+"""
return float3(.78,.94,1.)*(.041+1.21*edge*(.34+shine)+pow(shine,6)*(.47+.98*u));
""")

def ballistic(mode):
    return """
float seed=Coords.x;
float n=floor(Coords.y);
float v=frac(seed*61.73);
float w=frac(seed*17.46);
float a=.5846853-n*.523598776;
float2 dir=float2(cos(seed*6.2831853),sin(seed*6.2831853));
float2 radial=float2(cos(a),sin(a));
float phase=frac(seed*8.0+n*.38198);
float u=frac(ClockSec*"""+['2.0','1.25','1.25','1.25'][mode]+"""+phase);
""" + [
"""float vz=.73+1.72*v*v;
float dt=u*.5;
float3 vel=float3(dir*(.33+1.17*w),vz);
float3 at=vel*dt;
at.z-=4.905*dt*dt;
at.xy+=dir*.063;
return 100*at+FaceN*.12;""",
"""float r=u*(.31+.18*v);
float dz=.046+.043*exp(-u*2.)+.015*sin(u*27.+n);
return 100*float3(dir*r,dz)-FaceN*(.14+.26*u);""",
"""float dt=u*.80;
float vz=1.52+1.87*v;
float3 at=float3(dir*dt*(.21+1.11*w),vz*dt-4.905*dt*dt);
at.z=max(-.451,at.z);
return 100*at+FaceN*.09;""",
"""float dt=u*.8;
float spread=.08+.29*pow(v,3);
float3 at=float3((radial*(1.765+.215*(w-.5))+spread*dir)*dt,(1.09+.22*(v-.5))*dt-4.905*dt*dt);
return 100*at+float3(FaceN.xy*(-.22+.36*u),FaceN.z*(u*u*2.33-.49));"""
][mode]
spark='return .13+.57*sqrt(saturate(Fres))+.21*pow(saturate(.5+.5*sin(Coords.x*135.+ClockSec*16.)),4);'
glint='return float3(.84,.94,1.)*(.34+2.16*pow(saturate(.5+.5*sin(Coords.x*341.+ClockSec*23.)),7)+.69*Fres);'
spray=make('Ejecta',(.63,.82,.87),.079,.46,opacity=spark,wpo=ballistic(0),emission=glint)
foam=make('Air',(.76,.91,.925),.32,.29,opacity='return .61*(1.-frac(ClockSec*1.25+frac(Coords.x*8.+floor(Coords.y)*.38198)));',wpo=ballistic(1),emission=(.16,.21,.21))
crown=make('Spume',(.74,.851,.878),.071,.42,opacity=spark,wpo=ballistic(2),emission=glint)
mist=make('Strands',(.69,.83,.89),.058,.4,opacity=spark,wpo=ballistic(3),emission=glint)
bubble=make('Plume',(.64,.81,.854),.078,.43,opacity='return .31+.51*Fres;',ior=1.036,wpo="""
float u=Coords.x;
float t=ClockSec*1.57079633;
return u*float3(2*cos(7*t+5*u),1.9*sin(6*t+4*u),6*cos(8*t))+FaceN*(.76*sin(27*u-14*t)+1.1*cos(46*u-21*t));
""",emission='return float3(.64,.89,.97)*(.21+.53*Fres+.13*sin(Coords.x*32.-ClockSec*24.));')
crown_motion="""
float u=Coords.x;
float j=floor(Coords.y);
float b=6.2831853*(frac(Coords.y)-.01)/.98;
float p=ClockSec*1.57079633;
float life=.5+.31*sin(9*b+8*p+2.6*j)+.19*sin(17*b-11*p+4*j);
float small=sin(23*b+29*p+.7*j+sin(14*b-9*p));
float burst=sin(21*p+2.588*j)*.5+.5;
float rise=.045+.083*life*life+.012*sin(4*b-8*p+j)+.026*small*life+.014*burst;
float dr=-.051*u+.061*u*u+.021*cos(7*b-7*p+j)+.014*small*u;
"""
skirt=make('BreakingRims',(.72,.89,.9),.11,.43,opacity=crown_motion+'float flake=sin(57*b+41*p+11*u+small*3)*cos(32*u-22*p+life*9);return saturate(.369+.124*Fres-.43*u+.21*life+.29*flake+.12*small);',ior=1.017,wpo=crown_motion+'return 100*float3(dr*float2(cos(b),sin(b)),u*(rise-.13));',emission=crown_motion+'return float3(.76,.89,1.)*(.105+.65*Fres+.143*life);',both=True)
gold=lib.load_asset('/Game/City/Augustaion/Materials/Imperial_brass')
mats=[pool,upper,jet,gold,spray,foam,crown,mist,bubble,skirt]
assert levels.load_level('/Game/CisternWater/Augustaion')
current=actors.get_all_level_actors()
atrium=next(o for o in current if o.get_actor_label().startswith('07___Atrium'))
assert len([a for a in current if a.get_actor_label().startswith('HS0')])>=3
assert atrium.static_mesh_component.get_material(11).get_name() in ('Pool','SubmergedStone')
atrium.static_mesh_component.set_material(11,bed)
meshdir=target+'/Jets'
if not lib.does_directory_exist(meshdir):
    task=u.AssetImportTask()
    task.set_editor_property('filename',str(root/'Source/PhialeFlow.glb'))
    task.set_editor_property('automated',True)
    task.set_editor_property('save',True)
    task.set_editor_property('destination_path',meshdir)
    tools.import_asset_tasks([task])
meshes=sorted([m for p in lib.list_assets(meshdir) if isinstance((m:=lib.load_asset(p)),u.StaticMesh)],key=lambda m:m.get_name())
assert len(meshes)==len(mats),(len(meshes),len(mats))
for a in current:
    if a.get_actor_label().startswith('Phiale FX '):actors.destroy_actor(a)
for i,(mat,mesh) in enumerate(zip(mats,meshes)):
    assert mesh.get_name().startswith('F%02d_'%(i+1))
    ns=mesh.get_editor_property('nanite_settings')
    if ns.get_editor_property('enabled'):
        ns.set_editor_property('enabled',False)
        ns.set_editor_property('generate_fallback',u.NaniteGenerateFallback.ENABLED)
        ns.set_editor_property('fallback_target',u.NaniteFallbackTarget.RELATIVE_ERROR)
        ns.set_editor_property('fallback_relative_error',0)
        mesh.set_editor_property('nanite_settings',ns)
        assert lib.save_loaded_asset(mesh,False)
    ob=actors.spawn_actor_from_object(mesh,u.Vector(0,0,0))
    ob.set_actor_label('Phiale FX '+mesh.get_name())
    ob.set_actor_enable_collision(False)
    ob.static_mesh_component.set_editor_property('bounds_scale',2.8 if i!=6 else 120.0)
    if i!=3:ob.static_mesh_component.set_editor_property('cast_shadow',False)
    ob.static_mesh_component.set_material(0,mat)
    if i!=3:ob.static_mesh_component.set_editor_property('translucency_sort_priority',2 if i in (4,7) else 1)
    log(str(i)+' '+mat.get_name())
assert levels.save_current_level()
log('Level saved')

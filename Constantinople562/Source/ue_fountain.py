"""Real-time version of the ballistic fountain. Mesh positions use cm in the Unreal vertex stage."""
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
ed=u.MaterialEditingLibrary
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
def log(t):u.log('Phiale | '+str(t))
target='/Game/Phiale'
meshdir=target+'/Geometry'
def material(name,metal,rough,base,offset='',normal='',mask=False,emit=None):
    path=target+'/'+name
    if lib.does_asset_exist(path):
        mat=lib.load_asset(path)
        ed.delete_all_material_expressions(mat)
    else:
        mat=tools.create_asset(name,target,u.Material,u.MaterialFactoryNew())
    mat.set_editor_property('two_sided',True)
    if mask:mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    if normal:mat.set_editor_property('tangent_space_normal',False)
    def expr(cls,x,y):
        return ed.create_material_expression(mat,cls,x,y)
    def channel(key,node):
        assert ed.connect_material_property(node,'',getattr(u.MaterialProperty,'MP_'+key)),key
    def scalar(key,val,y):
        x=expr(u.MaterialExpressionConstant,-350,y);x.set_editor_property('r',val);channel(key,x)
    scalar('METALLIC',metal,-60);scalar('ROUGHNESS',rough,42)
    if mask:scalar('OPACITY_MASK',0,280)
    tex=expr(u.MaterialExpressionTextureCoordinate,-1100,160)
    clk=expr(u.MaterialExpressionTime,-1100,320)
    def custom(key,code,y):
        if not code:return
        if isinstance(code,tuple):
            value=expr(u.MaterialExpressionConstant3Vector,-350,y)
            value.set_editor_property('constant',u.LinearColor(*code,1))
        else:
            value=expr(u.MaterialExpressionCustom,-610,y)
            value.set_editor_property('description','Phiale '+key)
            inputs=[]
            for port in ('Coords','ClockSec'):
                pin=u.CustomInput()
                pin.set_editor_property('input_name',port)
                inputs.append(pin)
            value.set_editor_property('inputs',inputs)
            value.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
            value.set_editor_property('code',code)
            for port,src in [('Coords',tex),('ClockSec',clk)]:
                assert ed.connect_material_expressions(src,'',value,port),port
        channel(key,value)
    custom('BASE_COLOR',base,-270)
    custom('WORLD_POSITION_OFFSET',offset,390)
    custom('NORMAL',normal,125)
    custom('EMISSIVE_COLOR',emit,655)
    # Saving the graph allows compilation on first use with the renderer.
    assert lib.save_loaded_asset(mat,False)
    log('Saved '+name)
    return mat

wave="""
float2 P=(Coords-0.5)*10;
float phase=1.57079633*ClockSec;
float dAng=atan2(P.y,P.x)-0.5846853;
float ang=0.5846853+0.5235988*round(dAng/0.5235988);
float2 dv=P-2.868*float2(cos(ang),sin(ang));
float d=max(length(dv),.001);
float a=dot(P,float2(8,-6))-6*phase;
float b=dot(P,float2(-6,-13))+8*phase;
float c=dot(P,float2(18,-21))-11*phase;
float e=28*d-10*phase;
float f=47*d-16*phase;
float peak=exp(-1.8*d);
"""
height=wave+"""
float h=.7*sin(a)+.5*sin(b)+.3*sin(c)+2.3*cos(e)*peak+1.2*cos(f)*exp(-3*d);
return float3(0,0,h);
"""
normal=wave+"""
float2 G=.007*cos(a)*float2(8,-6)+.005*cos(b)*float2(-6,-13)+.003*cos(c)*float2(18,-21);
G-=dv/d*(.023*peak*(28*sin(e)+1.8*cos(e))+.012*exp(-3*d)*(47*sin(f)+3*cos(f)));
G+=.054*sin(P*62+sin(P.yx*26+phase*3)+phase*12);
return normalize(float3(-G,1));
"""
tint=wave+"""
float noise=sin(1.8*c+2*sin(b))*cos(a-b+sin(c));
float foam=saturate((.31-d+noise*.06)*4);
float lightlines=pow(saturate(.75+.25*cos(a+2.3*sin(b)+sin(c))),8);
return lerp(float3(.013,.185,.169)+float3(.08,.22,.163)*lightlines,float3(.72,.975,1),foam);
"""
jet="""
float u=Coords.x;
float n=floor(Coords.y);
float angle=.5846853-n*.5235988;
float2 radial=float2(cos(angle),sin(angle));
float q0=27.4*u+n*4.42;
float q=q0-34.55752*ClockSec;
float w=u*(.7+1.9*u);
float2 xy=radial*(cos(q*.5)-cos(q0*.5))+float2(radial.y,-radial.x)*(sin(q)-sin(q0));
return float3(w*xy,1.2*u*(sin(q)-sin(q0)));
"""
streak="""
float v=Coords.x*56-69.11504*ClockSec+floor(Coords.y)*4.42;
return lerp(float3(.046,.245,.253),float3(.66,.962,1),.4+.21*sin(v)+.16*sin(v*2.5));
"""
def droplets(mode,cycles):
    return """
float seed=Coords.x;
float u=frac(ClockSec*"""+str(cycles/4)+"""+seed*8);
float v=frac(seed*61.73);
float w=frac(seed*17.46);
float angle=.5846853-floor(Coords.y)*.5235988;
float2 dir=float2(cos(seed*6.2831853),sin(seed*6.2831853));
float2 radial=float2(cos(angle),sin(angle));
"""+[
"""float vz=.94+1.42*v;
float dt=u*vz*2/9.81;
return 100*float3(dir*(dt*(.46+.97*w)+.045),vz*dt-4.905*dt*dt);""",
"""return 100*float3(dir*u*(.17+.24*v),.037+.042*sin(3.141593*u));""",
"""float dt=(.83+v*.15)*u;
return 100*float3(dir*(dt*(.39+.69*w)),max(-.427,(2.07+1.16*v)*dt-4.905*dt*dt));""",
"""float dt=u*.824;
return 100*float3((radial*(1.765+.29*(w-.5))+.17*dir)*dt,(1.09+.34*(v-.5))*dt-4.905*dt*dt);"""
    ][mode]
crest="""float u=Coords.x;
return u*float3(1.3*cos(7.854*ClockSec+5*u),1.6*sin(6.283*ClockSec+4*u),5*cos(9.424778*ClockSec));"""

water=material('FlowingPool',.37,.145,tint,height,normal)
stream=material('Jet',.58,.105,streak,jet,emit=(.031,.059,.061))
spray=material('Spray',.35,.16,(.69,.902,.955),droplets(0,8),emit=(.13,.21,.23))
foam=material('Spindrift',.15,.21,(.64,.922,.955),droplets(1,12),emit=(.06,.106,.11))
crown=material('Crown',.32,.14,(.43,.804,.865),droplets(2,5),emit=(.05,.08,.09))
mist=material('Mist',.28,.16,(.67,.91,.95),droplets(3,5),emit=(.11,.16,.19))
bubble=material('Crest',.49,.105,(.38,.749,.822),crest,emit=(.079,.12,.12))
blank=material('RemoveRod',0,.5,(0,0,0),mask=True)
gold=lib.load_asset('/Game/City/Augustaion/Materials/Imperial_brass')
mats=[water,water,stream,gold,spray,foam,crown,mist,bubble]
if not lib.does_directory_exist(meshdir):
    task=u.AssetImportTask()
    task.set_editor_property('filename',str(root/'Source/Phiale.glb'))
    task.set_editor_property('automated',True)
    task.set_editor_property('save',True)
    task.set_editor_property('destination_path',meshdir)
    tools.import_asset_tasks([task])
meshes=sorted([m for p in lib.list_assets(meshdir) if isinstance((m:=lib.load_asset(p)),u.StaticMesh)],key=lambda m:m.get_name())
log('Meshes '+str([m.get_name() for m in meshes]))
assert len(meshes)==len(mats)
current=actors.get_all_level_actors()
atrium=next(o for o in current if o.get_actor_label().startswith('07___Atrium'))
assert len([a for a in current if a.get_actor_label().startswith('HS0')])>=3
assert atrium.static_mesh_component.get_material(12).get_name() in ('Spray','RemoveRod')
atrium.static_mesh_component.set_material(12,blank)
for a in current:
    if a.get_actor_label().startswith('Phiale FX '):actors.destroy_actor(a)
for idx,(mesh,mat) in enumerate(zip(meshes,mats)):
    assert mesh.get_name().startswith('F%02d_'%(idx+1))
    ns=mesh.get_editor_property('nanite_settings')
    ns.set_editor_property('enabled',False)
    ns.set_editor_property('generate_fallback',u.NaniteGenerateFallback.ENABLED)
    ns.set_editor_property('fallback_target',u.NaniteFallbackTarget.RELATIVE_ERROR)
    ns.set_editor_property('fallback_relative_error',0)
    mesh.set_editor_property('nanite_settings',ns)
    assert lib.save_loaded_asset(mesh,False)
    ob=actors.spawn_actor_from_object(mesh,u.Vector(0,0,0))
    ob.set_actor_label('Phiale FX '+mesh.get_name())
    ob.set_actor_enable_collision(False)
    comp=ob.static_mesh_component
    comp.set_material(0,mat)
    comp.set_editor_property('bounds_scale',2.8 if idx!=6 else 120.0)
    if idx!=3:comp.set_editor_property('cast_shadow',False)
    log(mesh.get_name()+' '+str(ob.get_actor_bounds(False)[0]))
assert levels.save_current_level()
log('Level saved')

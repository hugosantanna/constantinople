"""Editable Unreal 5.9 graphs for the Bosporus and the intertidal zone.

No runtime plugin or global shader edits. The material library persists
these nodes on import. Constants in this file are tuning values, not
observations of Byzantine water. The water mesh carries metre UVs / 8.
"""
from math import sin,cos,sqrt,pi,radians


def custom(api,title,code,inputs,outputs=(),size=3,col=6):
    u=api['u']
    edit=api['edit']
    def kind(k):return getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(k))
    n=api['expr']('Custom',col,description=title,code=code,output_type=kind(size))
    for key,src in inputs.items():
        if edit.add_custom_input(n,key)<0:raise RuntimeError((title,key))
        api['wire'](src,n,key)
    for key,k in outputs:
        if edit.add_custom_output(n,key,kind(k))<0:raise RuntimeError((title,key))
    return n


# Direction of travel, wavelength and amplitude in metres, phase in radians.
# Crossed directional groups keep any two crests from marching in lockstep.
COMPONENTS=((131.,11.86,.076,3.621),(102.,6.683,.057,.794),(169.,4.271,.039,5.671),
            (81.,3.132,.028,4.883),(-126.,2.162,.018,2.194),(136.,1.563,.012,1.345))


def gravity(offset):
    lines=['float2 posM = Chart * 8.0;', 'float3 d = float3(0.0,0.0,0.0);']
    for angle,length,amp,phase in COMPONENTS:
        t=radians(angle)
        k=2*pi/length
        lines.extend(['{',f'float2 travel = float2({cos(t):.8f},{sin(t):.8f});',
            f'float phi = dot(travel,posM)*{k:.8f} - Seconds*{sqrt(k*9.81):.8f} + {phase:.8f};'])
        if offset:
            # Unreal units are centimetres. Trochoidal horizontal motion
            # sharpens the crest without moving the horizon or coastline.
            lines.append(f'd += float3(.36*travel*cos(phi),sin(phi))*{amp*100:.7f};')
        else:
            lines.append(f'd += float3(-travel*cos(phi)*{k*amp:.8f},sin(phi)*{amp:.8f});')
        lines.append('}')
    return '\n'.join(lines+['return d * Fade;'])


def disturbance(api,domain):
    # From pier UVs to a 400 by 300 field at 20 cm per cell. Unloaded
    # levels, maps and editor thumbnails retain the unperturbed waves.
    expr=api['expr']
    coords=expr('TextureCoordinate',0,coordinate_index=1,u_tiling=96./80.,v_tiling=96./60.)
    shift=expr('Constant2Vector',0,r=-.1,g=-22./60.)
    local=api['op']('Saturate',api['add'](coords,shift,1),col=2)
    field=api['sample']('Masks','QuayField',domain['distance'],local)
    u=api['u']
    api['setprops'](field,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL,const_mip_value=0)
    gain=api['scalar']('QuayEnabled',0.)
    code='return (RGB*255.0-128.0)*float3(1./181.,1./181.,1./500.)*Gain;'
    wake=custom(api,'Local slopes and height in metres',code,dict(RGB=field,Gain=gain),col=4)
    return wake,api['mul']((field,'A'),gain,4)


OPTICS="""
// The first field ends 1.48 m from the nearest solid. The second
// interrupts waves in the lee of a pile. The third traces the shallows.
float shore = Contact.r;
float lee = Contact.g;
float shoal = Contact.b;
float2 distortion = Small.xy + 0.53*Rings.xy;
float gust = saturate(0.32 + 0.94*Streak.b - 0.28*lee);
float2 slopes = LongWave.xy + Wake.xy + (distortion*gust + Ripples.xy*0.47)*(1.0-0.28*lee);
// Retreating lace and a much finer, intermittent line on contact.
float pulse = sin(Seconds*3.61 + Streak.b*4.28 - shore*15.3);
float front = shore + 0.36*LongWave.z + 0.056*pulse;
float curl = 0.51*Streak.r + 0.31*Cells.g + 0.18*Cells.r;
float froth = smoothstep(0.981,1.177,front + curl*0.519);
float lace = pow(saturate(1.0-abs(front+curl*0.396-0.926)*14.0),2.0);
float crest = smoothstep(0.129,0.196,LongWave.z+Streak.r*0.043-0.031);
float foam = saturate(froth*(0.23+0.77*Cells.g) + 0.40*lace*Streak.g + crest*Cells.g*0.52);
foam *= saturate(0.27 + Streak.r + Cells.r*0.639);
// Air stays in the disturbed patch. The outgoing ripples change the
// reflected slope without turning into concentric bands of white water.
float bubbles = saturate((Aeration-.055)*1.31) * saturate(.118+1.27*Cells.g+.43*Cells.r);
foam = saturate(foam+bubbles);
float grain = lerp(0.82,1.18,Cells.b);
Gloss = saturate(GrainRough*grain + 0.051*lee + 0.368*foam);
Coverage = saturate(0.023 + 0.035*lee + 0.91*foam);
Surface = lerp(BodyTint,float3(0.68,0.789,0.754)*grain,foam);
// Coefficients in reciprocal centimetres. Reddish wavelengths fall off
// faster. A little suspended material in the shallows lightens the toe.
Absorb = lerp(float3(.00467,.00194,.00139),float3(.00543,.00254,.00291),shoal);
Scatter = lerp(float3(.00019,.00051,.00056),float3(.00073,.00122,.00091),shoal);
Bottom = 0.971 + shoal*(pow(saturate(1.0-abs(Streak.g-Cells.b)*5.9),3.0)*0.337 - 0.048);
return normalize(float3(slopes,1.0));
"""


def build(api,recipe,paint,rough,normal,vertices):
    u=api['u'];plug=api['plug'];expr=api['expr'];wire=api['wire']
    edit=api['edit'];sample=api['sample'];const=api['const']
    modes=u.MaterialShadingModel
    sea=next(getattr(modes,k) for k in dir(modes) if k.replace('_','')=='MSMSINGLELAYERWATER')
    api['setprops'](api['master'],shading_model=sea)
    clock=expr('Time',0)
    chart=expr('TextureCoordinate',0)
    def flow(x,y,scale):
        coords=expr('TextureCoordinate',0,u_tiling=scale,v_tiling=scale)
        node=expr('Panner',1,speed_x=x,speed_y=y)
        wire(coords,node,'Coordinate')
        return node
    params={'Chart':chart,'Seconds':clock,'Fade':(vertices,'A')}
    wakes,air=disturbance(api,recipe['marine'])
    swell=custom(api,'Crossed swells in centimetres',gravity(True),params,col=4)
    plug(api['add'](swell,api['mul'](wakes,[0.,0.,100.],5),6),'WORLD_POSITION_OFFSET')
    wave=custom(api,'Analytic sea slopes',gravity(False),params,col=4)
    wire(flow(.017,.047,1.),normal,'UVs')
    contact=expr('TextureCoordinate',0,coordinate_index=1)
    local=api['op']('Saturate',contact,col=2)
    domain=recipe['marine']
    field=sample('Masks','',domain['distance'],local)
    if 'outer' in domain:
        uv=expr('TextureCoordinate',0,coordinate_index=1,u_tiling=.25)
        shift=expr('Constant2Vector',0,r=.375,g=0.)
        uv=api['op']('Saturate',api['add'](uv,shift,1),col=2)
        field=api['op']('Max',field,sample('Masks','',domain['outer'],uv),4)
    feeds=dict(Seconds=clock,LongWave=wave,Wake=wakes,Aeration=air,BodyTint=paint,GrainRough=rough,
        Contact=field,
        Small=normal,
        Ripples=sample('Normal','',recipe['normalMap'],flow(.091,-.071,3.731)),
        Rings=sample('Normal','',recipe['normalMap'],flow(-.019,-.037,.416)),
        Streak=sample('Masks','',domain['foam'],flow(.012,-.022,.807)),
        Cells=sample('Masks','',domain['foam'],flow(-.025,-.073,3.353)))
    n=custom(api,'Foam and optical depth',OPTICS,feeds,
        [('Gloss',1),('Coverage',1),('Surface',3),('Absorb',3),('Scatter',3),('Bottom',1)],col=7)
    plug(const(.255),'SPECULAR')  # F0 ~.0204 in the dielectric water path
    plug((n,'Coverage'),'OPACITY')
    volume=expr('SingleLayerWaterMaterialOutput',8)
    inputs=edit.get_material_expression_input_names(volume)
    if len(inputs)!=4:raise RuntimeError(('Unexpected water output pins',inputs))
    for socket,value in zip(inputs,[(n,'Scatter'),(n,'Absorb'),const(.36),(n,'Bottom')]):
        wire(value,volume,socket)
    return (n,'Surface'),(n,'Gloss'),(n,'return')


BIOFILM="""
// Relative metres above the water. Ragged capillary edge, salt line,
// dark wet zone and sparse colonies above the splash band.
float h = Altitude + 0.211*(Colonies.g-0.5) + 0.093*(Pores.b-0.5);
float rise = smoothstep(-0.16,0.63,h);
float wet = 1.0-rise;
float spray = (1.0-smoothstep(0.66,1.82,h)) * smoothstep(-0.23,0.46,h);
float salt = saturate(1.0-abs(h-.416+.11*Colonies.r)*13.9)*Pores.g;
float water = (1.0-smoothstep(0.076,0.573,h))*smoothstep(-0.421,-.089,h);
// Concentrate moss in mortar recesses. Mildew and vertical wash patterns
// persist above the wet zone. Broad projection stops each block repeating.
float damp = saturate(.26*Streak.r+.34*Colonies.r+.21*Colonies.g+.13*Pores.r+.39*saturate(1.0-Relief.z));
float gathering = saturate(damp + .174*(Colonies.g-.366) + .166*(Pores.b-.366) + .16*spray);
float moss = smoothstep(.711,.849,gathering);
float mildew = smoothstep(.528,.793,damp+.18*Colonies.b) * (.411+.589*Pores.b);
float3 grime = lerp(float3(.034,.029,.017),float3(.049,.068,.025),Colonies.g);
float3 green = float3(.039,.059,.018) + float3(.049,.064,.014)*Pores.b;
float3 growth = lerp(grime,green,.61*Pores.g+.39*Colonies.g);
float mask = saturate((moss + .422*mildew)*Colonisation + water*.76);
float3 dry = Paint*lerp(1.116,.746,damp) + salt*float3(.089,.092,.071);
float3 tint = lerp(dry,growth,mask*.839);
Stained = tint*lerp(float3(1.,1.,1.),float3(.327,.393,.367),saturate(wet+.277*spray*Colonies.g));
WornRoughness = saturate(lerp(lerp(BaseRough,.862,mask),.138+.11*Pores.r,saturate(wet+.61*spray*damp)));
float2 raised = Rock.xy*(.062+.641*mask)*(.387+.613*rise);
return normalize(Relief+float3(raised,0.0));
"""


def growth(api,r,base,rough,normal):
    sample=api['sample'];expr=api['expr'];op=api['op'];const=api['const']
    def metric(scale):
        return expr('TextureCoordinate',0,coordinate_index=1,u_tiling=scale,v_tiling=scale)
    pos=expr('WorldPosition',0)
    a=op('DotProduct',pos,[.001811,-.001216,.000114],1)
    b=op('DotProduct',pos,[.000416,.000318,-.001693],1)
    z=api['add'](op('DotProduct',pos,[0.,0.,.01],1),34.2,2)
    wash=op('AppendVector',a,b,2)
    spec={'Oak':.42,'Wall':1.,'Way':.59}[r['patina']]
    n=custom(api,'Wetting and salt deposition',BIOFILM,
        dict(Paint=base,BaseRough=rough,Relief=normal,Altitude=z,
             Colonies=sample('Masks','',r['growth'],metric(.417)),
             Pores=sample('Masks','',r['growth'],metric(1.373)),
             Streak=sample('Masks','',r['growth'],wash),
             Rock=sample('Normal','','MossFace_N',metric(.591)),
             Colonisation=const(spec)),[('Stained',3),('WornRoughness',1)],col=10)
    return (n,'Stained'),(n,'WornRoughness'),(n,'return')

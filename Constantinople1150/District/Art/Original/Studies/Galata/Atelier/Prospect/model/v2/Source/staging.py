"""Review-only cameras, sky, water, near bank and guides. Everything here lives in STAGING_DO_NOT_EXPORT."""
import bpy
from kit import *
def build(CS):
    D=bpy.data; sc=bpy.context.scene
    def link(o): CS.objects.link(o); o['exclude_from_export']=True; return o
    def cam(n,p,yaw_,pit,fov,ortho=None):
        c=D.cameras.new('CAM_'+n); c.sensor_fit='HORIZONTAL'; c.clip_start=1; c.clip_end=40000; c.shift_y=.10 if 'Vista' in n else 0; o=link(D.objects.new('CAM_'+n,c)); o.location=p
        if ortho: c.type='ORTHO'; c.ortho_scale=ortho
        else: c.angle=math.radians(fov)
        o.rotation_euler=(math.radians(90+pit),0,math.radians(-yaw_-90)); return o
    J,R,T=EYES['Jetty'],EYES['SurveyReveal'],EYES['Saddle']
    cam('Jetty',J,51,0,66); cam('RevealWide',R,51,0,66); cam('TurnWide',T,51,0,66)
    for n,e in (('Reveal',R),('Turn',T),('JettySame',J)): cam(n,e,44.5,0,37)         # the common 26 to 63 degree field of sheet 03
    cam('RevealVista',R,50,0,78); cam('GlimpseVista',EYES['SurveyGlimpse'],49,0,78); cam('UpperHorn',J,128,0,70); cam('Headland',J,14,0,50); cam('Dome',J,40.657,2.2,9); cam('HarbourEast',J,42.5,.6,20); cam('HarbourWest',J,76.4,.4,9)
    # The rider's eye on the real road, Rise/sketches/v1/Ride.csv stations 389 and 386.
    K=(-1327.91015,1430.24784,37.76046); cam('Ridge72',K,58.96702,-4,72); cam('RidgeTight',K,48.5,-1.3,37); cam('Ridge386',(-1329.73023,1432.61455,38.18802),45.76877,-4,72)
    p,t=(-590,870,16.),(-490,745,4); cam('ChainOpening',p,yaw(p,t),pitch(p,t),62); p,t=(-1500,2350,900),(-1150,100,0); cam('Oblique',p,yaw(p,t),pitch(p,t),62)
    cam('Plan',(-2150,150,3000),0,0,0,ortho=6000).rotation_euler=(0,0,0)
    def mesh(n,v,f,colour,rough,smooth=False):
        me=D.meshes.new(n); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[smooth]*len(f)); m=D.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*colour,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular Tint'].default_value=(.60,.86,1,1) if n=='STAGE_Water' else (1,1,1,1); me.materials.append(m); return link(D.objects.new(n,me)),m.node_tree,b
    r=15000; _,t,b=mesh('STAGE_Water',[(-2000-r,-r,0),(-2000+r,-r,0),(-2000+r,r,0),(-2000-r,r,0)],[(0,1,2,3)],(.004,.046,.066),.12)
    g=t.nodes.new('ShaderNodeNewGeometry'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.16; n.inputs['Detail'].default_value=6; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=1.5; bu.inputs['Strength'].default_value=.8
    t.links.new(g.outputs['Position'],n.inputs['Vector']); t.links.new(n.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
    # Near bank from the same measured grid, only to screen water that is land in the game.
    s=2; X,Yg,Zg=GX[::s],GY[::s],GH[::s,::s]; idx={}; v=[]; f=[]; lim=lambda x:np.interp(x,[-4918,-4300,-3000,-2400,-1900,-1206,-1000,-700,-560,-200,634],[-1330,-1330,-1180,-930,-800,-760,-820,-1000,-1120,-1330,-1330])
    for j in range(len(Yg)-1):
        for i in range(len(X)-1):
            q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if max(Zg[a] for a in q)>-1 and -2700<X[i]<-300 and Yg[j+1]<lim(X[i]):
                for a in q:
                    if a not in idx: idx[a]=len(v); v.append((float(X[a[1]]),-float(Yg[a[0]]),float(Zg[a])-.15))
                f.append([idx[a] for a in q][::-1])
    _,t,b=mesh('STAGE_NearBank',v,f,(.10,.12,.06),1,True); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.05; n.inputs['Detail'].default_value=9; g=t.nodes.new('ShaderNodeNewGeometry'); q=t.nodes.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position=.38; q.color_ramp.elements[0].color=(.012,.020,.009,1); q.color_ramp.elements[1].position=.66; q.color_ramp.elements[1].color=(.045,.052,.022,1); t.links.new(g.outputs['Position'],n.inputs[0]); t.links.new(n.outputs[0],q.inputs[0]); t.links.new(q.outputs[0],b.inputs['Base Color'])
    v=[];f=[]
    for a in load(SITE,'Barrier.json')['Actors']:       # existing chain and terminal works, envelope boxes only
        q=ccw([(x,-y) for x,y in a['envelope']]); k=len(v); n=len(q); v+=[(*p,a['z_min']+34.2) for p in q]+[(*p,a['z_max']+34.2) for p in q]; f+=[tuple(range(k+n,k+2*n))]+[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n)]
    mesh('GUIDE_ExistingBarrier',v,f,(.75,.16,.05),1)[0].hide_render=True
    moods(D,link); sc.world=D.worlds['STAGE_Day']
    sc.camera=D.objects['CAM_Jetty']; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.render.threads_mode='FIXED'; sc.render.threads=2

# name: sun yaw, elevation, energy, colour, disc, sky stops, glow colour, wide, tight, cloud shade, cloud lit, haze metres, haze top, haze colour
MOODS={'Day':(163,19,8.5,(1,.72,.45),.8,[(0,(.56,.47,.42)),(.035,(.40,.43,.50)),(.12,(.13,.26,.50)),(.5,(.025,.09,.27))],(1,.60,.30),.45,.8,(.24,.28,.40),(1.05,.80,.62),8500,95,(.33,.39,.49)),
 'Magic':(-32,14,14.,(1,.66,.36),.9,[(0,(.50,.37,.29)),(.05,(.32,.33,.38)),(.16,(.13,.20,.31)),(.55,(.035,.07,.15))],(1,.57,.24),1.25,2.4,(.055,.075,.115),(.62,.46,.38),4600,62,(.20,.22,.27)),
 'Night':(-18,34,.24,(.62,.76,1),.6,[(0,(.030,.050,.095)),(.10,(.019,.034,.074)),(.5,(.006,.012,.034)),(1,(.003,.006,.02))],(.05,.08,.14),.25,.3,(.022,.034,.066),(.055,.08,.14),16000,120,(.026,.044,.084))}
def heading(yaw_,el): a,e=math.radians(yaw_),math.radians(el); return Vector((math.cos(a)*math.cos(e),-math.sin(a)*math.cos(e),math.sin(e)))
def lobes(t,view,sun,wide,tight,colour):
    """Warm forward scatter about the sun, as two powers of the view cosine."""
    N=t.nodes.new; L=t.links.new; d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L(view,d.inputs[0]); d.inputs[1].default_value=sun; m=N('ShaderNodeMath'); m.operation='MAXIMUM'; L(d.outputs['Value'],m.inputs[0]); m.inputs[1].default_value=0; tot=None
    for p,k in ((7,wide),(70,tight)):
        q=N('ShaderNodeMath'); q.operation='POWER'; L(m.outputs[0],q.inputs[0]); q.inputs[1].default_value=p; g=N('ShaderNodeMath'); g.operation='MULTIPLY_ADD'; L(q.outputs[0],g.inputs[0]); g.inputs[1].default_value=k; g.inputs[2].default_value=0
        if tot: L(tot,g.inputs[2])
        tot=g.outputs[0]
    c=N('ShaderNodeVectorMath'); c.operation='SCALE'; c.inputs[0].default_value=colour; L(tot,c.inputs['Scale']); return c.outputs[0],tot
def moods(D,link):
    for n,(sy,el,energy,col,disc,stops,glow,wide,tight,shade,lit,hz,ht,hc) in MOODS.items():
        l=D.lights.new('STAGE_'+n+'Sun','SUN'); l.energy=energy; l.color=col; l.angle=math.radians(disc); o=link(D.objects.new(l.name,l)); sun=heading(sy,el); o.rotation_euler=sun.to_track_quat('Z','Y').to_euler(); o.hide_render=n!='Day'
        if n!='Night':      # broken cloud shadow, seen by shadow rays only. The near bank stays in shade so that the light falls on the city.
            q=9000; me=D.meshes.new('STAGE_'+n+'Shadow'); hgt=700; me.from_pydata([(-1500-q,-q,hgt),(-1500+q,-q,hgt),(-1500+q,q,hgt),(-1500-q,q,hgt)],[],[(0,1,2,3)]); m=D.materials.new(me.name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; me.materials.append(m); g=link(D.objects.new(me.name,me)); g.visible_camera=g.visible_diffuse=g.visible_glossy=g.visible_transmission=False; g.hide_render=n!='Day'
            ge=N('ShaderNodeNewGeometry'); of=N('ShaderNodeVectorMath'); L(ge.outputs['Position'],of.inputs[0]); of.inputs[1].default_value=sun*(-(hgt-30)/sun.z); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.0021; ns.inputs['Detail'].default_value=2; L(of.outputs[0],ns.inputs['Vector']); mr=N('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; L(ns.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=.40; mr.inputs[2].default_value=.52; mr.inputs[3].default_value=.45 if n=='Day' else .20; mr.inputs[4].default_value=1
            sp=N('ShaderNodeSeparateXYZ'); L(of.outputs[0],sp.inputs[0]); nb=N('ShaderNodeMapRange'); nb.interpolation_type='SMOOTHSTEP'; L(sp.outputs['Y'],nb.inputs[0]); nb.inputs[1].default_value=820; nb.inputs[2].default_value=1000; nb.inputs[3].default_value=1; nb.inputs[4].default_value=.48 if n=='Day' else .20; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(mr.outputs[0],mu.inputs[0]); L(nb.outputs[0],mu.inputs[1]); tr=N('ShaderNodeBsdfTransparent'); L(mu.outputs[0],tr.inputs[0]); o_=N('ShaderNodeOutputMaterial'); L(tr.outputs[0],o_.inputs[0])
        w=D.worlds.new('STAGE_'+n); w.use_nodes=True; w.use_fake_user=True; t=w.node_tree; N=t.nodes.new; L=t.links.new; bg=t.nodes['Background']; tc=N('ShaderNodeTexCoord'); v=tc.outputs['Generated']; sp=N('ShaderNodeSeparateXYZ'); L(v,sp.inputs[0]); r=N('ShaderNodeValToRGB'); L(sp.outputs['Z'],r.inputs[0]); e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1)
        g,amount=lobes(t,v,sun,wide,tight,glow); sky=N('ShaderNodeVectorMath'); L(r.outputs[0],sky.inputs[0]); L(g,sky.inputs[1])
        # Clouds lie on a flat deck, so they crowd towards the horizon and leave a clear lit gap above it.
        den=N('ShaderNodeMath'); L(sp.outputs['Z'],den.inputs[0]); den.inputs[1].default_value=.17; dv=N('ShaderNodeVectorMath'); dv.operation='SCALE'; inv=N('ShaderNodeMath'); inv.operation='DIVIDE'; inv.inputs[0].default_value=1; L(den.outputs[0],inv.inputs[1]); L(v,dv.inputs[0]); L(inv.outputs[0],dv.inputs['Scale']); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.75,1.05,0); mp.inputs['Rotation'].default_value=(0,0,.75); mp.inputs['Location'].default_value=(3.1,1.7,0); L(dv.outputs[0],mp.inputs[0]); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.; ns.inputs['Detail'].default_value=8; ns.inputs['Roughness'].default_value=.56; L(mp.outputs[0],ns.inputs['Vector'])
        dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L(v,dt.inputs[0]); dt.inputs[1].default_value=sun; bank=N('ShaderNodeMapRange'); L(dt.outputs['Value'],bank.inputs[0]); bank.inputs[1].default_value=.95; bank.inputs[2].default_value=.35; bank.inputs[3].default_value=0; bank.inputs[4].default_value=.20 if n=='Magic' else 0; ad=N('ShaderNodeMath'); L(ns.outputs[0],ad.inputs[0]); L(bank.outputs[0],ad.inputs[1]); cr=N('ShaderNodeMapRange'); cr.interpolation_type='SMOOTHSTEP'; L(ad.outputs[0],cr.inputs[0]); cr.inputs[1].default_value=.47; cr.inputs[2].default_value=.62; gap=N('ShaderNodeMapRange'); gap.interpolation_type='SMOOTHSTEP'; L(sp.outputs['Z'],gap.inputs[0]); gap.inputs[1].default_value=.012; gap.inputs[2].default_value=.085; gap.inputs[4].default_value=.88; mk=N('ShaderNodeMath'); mk.operation='MULTIPLY'; L(cr.outputs[0],mk.inputs[0]); L(gap.outputs[0],mk.inputs[1])
        thick=N('ShaderNodeMapRange'); L(ad.outputs[0],thick.inputs[0]); thick.inputs[1].default_value=.50; thick.inputs[2].default_value=.74 if n!='Magic' else .64; thick.inputs[3].default_value=1; thick.inputs[4].default_value=0; cc=N('ShaderNodeMix'); cc.data_type='RGBA'; L(thick.outputs[0],cc.inputs[0]); cc.inputs[6].default_value=(*shade,1); cc.inputs[7].default_value=(*lit,1); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(mk.outputs[0],mx.inputs[0]); L(sky.outputs[0],mx.inputs[6]); L(cc.outputs[2],mx.inputs[7]); L(mx.outputs[2],bg.inputs[0])
def haze(D,mood):
    """Render-time aerial perspective on loaded copies of the materials. Never saved into the asset."""
    sy,el,*_,glow,wide,tight,shade,lit,hz,ht,hc=MOODS[mood]; sun=heading(sy,el)
    for m in D.materials:
        if m.name=='GH_Lamp' or 'Shadow' in m.name or not m.node_tree: continue
        t=m.node_tree; N=t.nodes.new; L=t.links.new; out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
        for n in [n for n in t.nodes if n.label=='HAZE']: t.nodes.remove(n)
        b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); before=set(t.nodes)
        cam=N('ShaderNodeCameraData'); g=N('ShaderNodeNewGeometry'); z=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],z.inputs[0])
        def mth(op,a,c): q=N('ShaderNodeMath'); q.operation=op; [L(x,q.inputs[i]) if hasattr(x,'links') else setattr(q.inputs[i],'default_value',x) for i,x in ((0,a),(1,c))]; return q.outputs[0]
        fall=mth('EXPONENT',mth('MULTIPLY',mth('MAXIMUM',z.outputs[2],0),-1/ht),0); depth=mth('MULTIPLY',mth('MULTIPLY',cam.outputs['View Distance'],-1/hz),fall); f=mth('SUBTRACT',1,mth('EXPONENT',depth,0)); lp=N('ShaderNodeLightPath'); f=mth('MULTIPLY',f,lp.outputs[0])
        nv=N('ShaderNodeVectorMath'); nv.operation='SCALE'; nv.inputs['Scale'].default_value=-1; L(g.outputs['Incoming'],nv.inputs[0]); c,_a=lobes(t,nv.outputs[0],sun,wide*.8,tight*.25,glow); s=N('ShaderNodeVectorMath'); s.inputs[0].default_value=hc; L(c,s.inputs[1]); em=N('ShaderNodeEmission'); L(s.outputs[0],em.inputs[0]); mix_=N('ShaderNodeMixShader'); L(f,mix_.inputs[0]); L(b.outputs[0],mix_.inputs[1]); L(em.outputs[0],mix_.inputs[2]); L(mix_.outputs[0],out.inputs[0])
        for n in set(t.nodes)-before: n.label='HAZE'

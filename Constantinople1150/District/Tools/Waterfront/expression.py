"""Editable facial keys with driver-linked eyelid trim and native curve offsets."""
import bpy
import numpy as np


def ease(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)


def positions(obj):
    xyz=np.empty((len(obj.data.vertices),3),'f')
    obj.data.vertices.foreach_get('co',xyz.ravel())
    return xyz.astype('d')


def driver(field,head,name):
    field.type='SUM'
    item=field.variables.new()
    item.name='weight'
    item.type='SINGLE_PROP'
    target=item.targets[0]
    target.id_type='KEY'
    target.id=head.data.shape_keys
    target.data_path=f'key_blocks["{name}"].value'


def key(obj,name,delta,head=None,minimum=0.):
    if obj.data.shape_keys is None:
        obj.shape_key_add(name='Basis',from_mix=False)
    side=obj.shape_key_add(name=name,from_mix=False)
    # Blender 5.3 initializes new relative keys at full weight. Leave the
    # fitted Basis as the neutral pose in both the viewer and the FBX.
    side.value=0.
    side.data.foreach_set('co',np.ascontiguousarray(positions(obj)+.001*delta,'f').ravel())
    side.slider_min=minimum
    if head:
        driver(side.driver_add('value').driver,head,name)
    return side


def lash_motion(obj,head,deltas):
    # Curves have no mesh shape keys. Offset their *points* in local space.
    # These ordinary SUM drivers also run with Python autoexecution disabled.
    tree=bpy.data.node_groups.new('Eyelash motion','GeometryNodeTree')
    tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    inlet=tree.nodes.new('NodeGroupInput')
    outlet=tree.nodes.new('NodeGroupOutput')
    inlet.location=(-690,280)
    outlet.location=(660,280)
    geom=inlet.outputs[0]
    for i,(name,delta) in enumerate(deltas.items()):
        a=obj.data.attributes.new(name,'FLOAT_VECTOR','POINT')
        a.data.foreach_set('vector',np.ascontiguousarray(.001*delta,'f').ravel())
        attr=tree.nodes.new('GeometryNodeInputNamedAttribute')
        attr.data_type='FLOAT_VECTOR'
        attr.inputs['Name'].default_value=name
        attr.location=(i*550-620,-350)
        scaled=tree.nodes.new('ShaderNodeVectorMath')
        scaled.operation='SCALE'
        scaled.location=(i*550-420,-60)
        driver(scaled.inputs['Scale'].driver_add('default_value').driver,head,name)
        tree.links.new(attr.outputs[0],scaled.inputs[0])
        add=tree.nodes.new('GeometryNodeSetPosition')
        add.location=(i*550-220,300)
        tree.links.new(scaled.outputs[0],add.inputs['Offset'])
        tree.links.new(geom,add.inputs['Geometry'])
        geom=add.outputs[0]
    tree.links.new(geom,outlet.inputs[0])
    mod=obj.modifiers.new('Follow lids','NODES')
    mod.node_group=tree


def close(xyz,eye,rims,j,which=None):
    """Carry concentric loops over the globe. All quantities are millimetres."""
    x,y,z=(xyz-eye).T
    g=1-2*j
    def sample(curve):
        return np.interp(g*x,g*(curve[:,0]-eye[0]),curve[:,2]-eye[2])
    lower,upper=map(sample,rims)
    span=np.maximum(upper-lower,0.)
    seam=lower+.165*span-.43*ease(span/3.)
    if which is None:
        up=ease(.5+(z-(lower+upper)*.5)/np.maximum(.62,span*.62))
    else:
        up=np.full_like(z,which)
    fade=ease((y+1.)/4.)*ease((16.7-np.abs(x))/2.)
    lid=upper*up+lower*(1.-up)
    upfold=np.maximum(0.,z-upper)
    lowfold=np.maximum(0.,lower-z)
    strength=fade*np.exp(-(upfold/4.96)**1.6-(lowfold/4.7)**2)
    dz=strength*(seam-lid+.28*(.5-up)*2*ease(span/2.))
    # A closing upper lid slides over the apex before reaching the lower
    # arc. Give the exposed lid enough body to clear the corneal dome.
    tx=x/17.5
    target=13.85*np.sqrt(np.clip(1.-tx**2-((z+dz+.42)/13.65)**2,0.,1.))
    bulb=np.maximum(0.,1.-(x*x+(z+dz+.42)**2)/42.)
    target+=1.37*bulb+.55
    centre=ease((15.-np.abs(x))/4.)*ease((y-4.)/7.)
    dy=(target-y)*strength*centre
    dy+=up*strength*centre*(.55+.92*ease(upfold/2.))
    return np.stack((x*0.,dy,dz),1)


def blink(head,a):
    origin=a['origin']
    p=(positions(head)-origin)*1e3
    lashes=bpy.data.objects.get('Lashes')
    if lashes:
        xyz=np.empty((len(lashes.data.points),3),'f')
        lashes.data.attributes['position'].data.foreach_get('vector',xyz.ravel())
        xyz=((xyz-origin)*1e3).reshape(-1,8,3)
    deltas={}
    for j,side in enumerate(('L','R')):
        name='Blink_'+side
        eye=(np.asarray(a['eyes'][j])-origin)*1e3
        trim=[bpy.data.objects[part+'.'+side] for part in ['Tear line','Lash roots']]
        rims=[]
        for i,obj in enumerate(trim):
            v=(positions(obj)-origin)*1e3
            rims.append(v.reshape(-1,8,3).mean(1)-[0.,.45,.04 if i else .12])
        delta=close(p,eye,rims,j)
        value=key(head,name,delta)
        for f in [156,348]:
            for offset,strength in [(-6,0.),(-3,.5),(0,1.),(1,1.),(5,.37),(10,0.)]:
                value.value=strength
                value.keyframe_insert(data_path='value',frame=f+offset,group='Blink')
        for i,obj in enumerate(trim):
            d=close(rims[i],eye,rims,j,i)
            d[:,1]+=(.87 if i else .1)*ease(abs(d[:,2])/.8)
            key(obj,name,np.repeat(d,8,axis=0),head)
        if lashes:
            # The lash fans turn downward as the eyelid rotates. This also
            # carries the lower tips slightly upwards at the meeting line.
            root=xyz[:,0]
            is_top=np.tile(np.r_[np.zeros(63),np.ones(174)],2)
            d=close(root,eye,rims,j,is_top)
            off=xyz-root[:,None,:]
            angle=-.79*is_top*ease(abs(d[:,2])/4.)
            c=np.cos(angle)[:,None]
            s=np.sin(angle)[:,None]
            out=np.broadcast_to(d[:,None,:],xyz.shape).copy()
            out[:,:,1]+=(c-1.)*off[:,:,1]-s*off[:,:,2]+.85*ease(abs(d[:,2,None])/.8)
            out[:,:,2]+=s*off[:,:,1]+(c-1.)*off[:,:,2]
            deltas[name]=out
    if lashes:
        lash_motion(lashes,head,deltas)
    bpy.context.scene.frame_set(1)


def sculpt(head,a):
    v=(positions(head)-a['origin'])*1e3
    x,y,z=v.T
    zero=x*0.
    def patch(x0,z0,w,h):
        return np.exp(-((abs(x)-x0)/w)**2-((z-z0)/h)**2)*ease((y-1.)/14.)
    def shape(name,dx=zero,dy=zero,dz=zero):
        key(head,name,np.stack((dx,dy,dz),1),minimum=-1.)
    nose=patch(0.,-34.,12.,22.)*ease((y-19.)/13.)
    shape('Bridge',dy=nose*3.3)
    shape('Ala_width',dx=2.3*np.tanh(x/7.)*patch(11.,-43.,9.,9.))
    shape('Tip',dz=2.7*patch(0.,-43.,13.,11.)*ease((y-25.)/14.))
    cheek=patch(44.,-29.,18.,15.)
    shape('Cheek',dx=1.6*cheek*np.sign(x),dy=3.*cheek)
    shape('Lip_fullness',dy=1.85*patch(6.,-75.,13.,5.7))
    shape('Lower_lip',dz=-1.6*patch(2.,-77.,17.,4.8)*ease((-z-72.)/3.))
    shape('Furrow',dy=-1.73*patch(2.,12.,4.2,11.))
    shape('Temple',dx=1.8*np.sign(x)*patch(55.,9.,13.,23.))
    if bpy.data.objects.get('Tear line.L'):
        blink(head,a)

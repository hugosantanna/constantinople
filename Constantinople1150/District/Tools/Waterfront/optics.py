"""Cycles portrait materials and distinct sclera, iris and corneal surfaces."""
import math
import bpy
import numpy as np


def image_node(m,path,name,space):
    node=m.node_tree.nodes.new('ShaderNodeTexImage')
    node.image=bpy.data.images.load(str(path/(name+'.png')),check_existing=True)
    node.image.colorspace_settings.name=space
    node.label=name
    return node


def skin(m,path):
    tree=m.node_tree
    shader=tree.nodes.get('Principled BSDF')
    shader.location=(300,250)
    tree.nodes['Material Output'].location=(630,250)
    for i,(name,channel) in enumerate([('Face','Base Color'),('Roughness','Roughness'),('Height','Normal')]):
        tex=image_node(m,path,name,'sRGB' if not i else 'Non-Color')
        tex.location=(-410,400-i*300)
        if channel=='Normal':
            bump=tree.nodes.new('ShaderNodeBump')
            bump.location=(35,-150)
            bump.inputs['Distance'].default_value=.00032
            bump.inputs['Strength'].default_value=.53
            tree.links.new(tex.outputs[0],bump.inputs['Height'])
            tree.links.new(bump.outputs[0],shader.inputs[channel])
        else:
            tree.links.new(tex.outputs[0],shader.inputs[channel])
    shader.inputs['IOR'].default_value=1.414
    shader.inputs['Subsurface Weight'].default_value=.365
    shader.inputs['Subsurface Scale'].default_value=.00155
    shader.inputs['Subsurface Radius'].default_value=(1.,.48,.29)
    return m


def ring(mesh,name,eye,positions,mat,uv=None):
    rows,cols=positions.shape[:2]
    ids=np.arange(rows*cols).reshape(rows,cols)
    a,b=ids[:-1],ids[1:]
    faces=np.stack((a,np.roll(a,-1,1),np.roll(b,-1,1),b),-1).reshape(-1,4)
    t=None if uv is None else uv.reshape(-1,2)[faces]
    return mesh(name,eye+positions.reshape(-1,3)*.001,faces,mat,t)


def irismap():
    size=512
    z,x=np.mgrid[-1:1:size*1j,-1:1:size*1j]
    r=np.hypot(x,z)
    u=np.arctan2(z,x)
    def ease(a):
        q=np.clip(a,0.,1.)
        return q*q*(3.-2.*q)
    rng=np.random.default_rng(1784)
    colour=np.zeros_like(r)
    for i in range(4):
        strands=47+93*i
        bundle=rng.normal(size=strands)
        index=(u/(2*math.pi)+.01*np.sin(8.*u+2*r)+.001*np.sin(46*u-21*r))*strands
        colour+=np.interp(index,np.arange(strands),bundle,period=strands)*[.17,.16,.105,.07][i]
    col=np.array([.095,.033,.007])*(1.+colour[:,:,None])
    col+=np.array([.037,.015,.005])*np.exp(-((r[:,:,None]-.53)/.07)**2)
    col*=1.-.68*ease((r-.77)/.17)[:,:,None]
    col*=.87+.18*np.sin(68.*r+3.*colour)[:,:,None]
    col*=1.-.47*ease((z+.29)/.83)[:,:,None]
    pupil=ease((.405+.013*colour-r)/.035)[:,:,None]
    col=col*(1.-pupil)+np.array([.0018,.0011,.001])*pupil
    img=bpy.data.images.new('Chestnut iris',width=size,height=size,alpha=False,float_buffer=False)
    img.colorspace_settings.name='sRGB'
    srgb=1.055*np.maximum(0,col)**(1/2.4)-.055
    rgba=np.concatenate((np.clip(srgb,0,1),np.ones((size,size,1))),axis=-1)
    img.pixels.foreach_set(rgba.astype('f').ravel())
    img.pack()
    return img


def eyes(a,mesh,surface,clay=None):
    sclera=surface('Sclera',(.43,.337,.275),.28)
    iris=surface('Chestnut',(.165,.058,.018),.56)
    t=iris.node_tree
    tex=t.nodes.new('ShaderNodeTexImage')
    tex.image=irismap()
    tex.location=(-380,165)
    t.links.new(tex.outputs[0],t.nodes['Principled BSDF'].inputs[0])
    t.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.13
    glass=surface('Cornea',(1.,1.,1.),.024)
    tree=glass.node_tree
    bsdf=tree.nodes['Principled BSDF']
    bsdf.inputs['Transmission Weight'].default_value=1.
    bsdf.inputs['IOR'].default_value=1.355
    # Ray-traced corneal refraction with transparent shadow paths for the iris.
    path=tree.nodes.new('ShaderNodeLightPath')
    transparent=tree.nodes.new('ShaderNodeBsdfTransparent')
    mix=tree.nodes.new('ShaderNodeMixShader')
    path.location=(-610,410)
    transparent.location=(-70,400)
    mix.location=(300,200)
    tree.nodes['Material Output'].location=(540,200)
    tree.links.new(path.outputs['Is Shadow Ray'],mix.inputs[0])
    tree.links.new(bsdf.outputs[0],mix.inputs[1])
    tree.links.new(transparent.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    tear=surface('Caruncle',(.36,.105,.077),.21)
    for j,eye in enumerate(a['eyes']):
        suffix=('.L','.R')[j]
        ang=np.arange(112)[None,:]*(2*math.pi/112)
        x,z=np.cos(ang),np.sin(ang)
        # Join an almost spherical limbus to the broader visible sclera.
        rs=np.linspace(6.,17.5,31)[:,None]
        rx,rz=rs,6.+(rs-6.)*(13.65-6.)/11.5
        sy=13.85*np.sqrt(np.maximum(0.,1.-(rx*x/17.5)**2-(rz*z/13.65)**2))
        scl=np.stack((rx*x,sy,rz*z),2)
        scl=np.concatenate((scl,scl[-2::-1]*[1,-1,1]))
        ring(mesh,'Globe'+suffix,eye,scl,clay or sclera)
        r=np.linspace(.0001,6.09,26)[:,None]
        uy=13.85*np.sqrt(1.-(6.*x/17.5)**2-(6.*z/13.65)**2)
        iris_depth=uy-.07-.49*(1.-(r/6.)**2)
        ring(mesh,'Iris'+suffix,eye,np.stack((r*x,iris_depth,r*z),2),clay or iris,
             np.stack((.5+r*x/12.18,.5+r*z/12.18),2))
        if not clay:
            dome=uy-.035+2.33*(1.-(r/6.05)**2)
            ring(mesh,'Cornea'+suffix,eye,np.stack((r*x,dome,r*z),2),glass)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=18,
            location=eye+[(-1 if j==0 else 1)*.0142,.00921,-.00367])
        node=bpy.context.object
        node.scale=(.00228,.0011,.00117)
        node.name='Canthus'+suffix
        node.data.materials.append(clay or tear)
        bpy.ops.object.shade_smooth()

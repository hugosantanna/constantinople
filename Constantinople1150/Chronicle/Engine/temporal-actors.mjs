import * as THREE from 'three'

// The original pose has already been uploaded by the HDR colour pass.
// Transform each skinned vertex again with the preceding pose. The clip
// matrix includes the actor root, bind correction and view for that frame.
const vertexShader = `
attribute vec4 skinWeight;
attribute vec4 skinIndex;
uniform highp sampler2D pose;
uniform highp sampler2D prevPose;
uniform mat4 clip;
uniform mat4 prevClip;
uniform mat4 bind;
varying vec4 previous;
mat4 bone(highp sampler2D tex, float index) {
  int size=textureSize(tex,0).x;
  int i=int(index)*4;
  ivec2 p=ivec2(i%size,i/size);
  return mat4(texelFetch(tex,p,0),texelFetch(tex,p+ivec2(1,0),0),
              texelFetch(tex,p+ivec2(2,0),0),texelFetch(tex,p+ivec2(3,0),0));
}
vec4 deform(highp sampler2D tex, vec4 q){
  vec4 v=skinWeight.x*(bone(tex,skinIndex.x)*q);
  if(skinWeight.y>0.) v+=skinWeight.y*(bone(tex,skinIndex.y)*q);
  if(skinWeight.z>0.) v+=skinWeight.z*(bone(tex,skinIndex.z)*q);
  if(skinWeight.w>0.) v+=skinWeight.w*(bone(tex,skinIndex.w)*q);
  return v;
}
void main(){
 vec4 rest=bind*vec4(position,1.);
 previous=prevClip*deform(prevPose,rest);
 gl_Position=clip*deform(pose,rest);
}`

const fragmentShader = `
varying vec4 previous;
uniform vec2 size;
uniform float signDepth;
void main(){
  if(previous.w<=0.)discard;
  vec2 uv=previous.xy*.5/previous.w+.5;
  vec2 move=uv*size-gl_FragCoord.xy;
  // Negative history depth marks reflective eyes and their tiny highlights.
  gl_FragColor=vec4(move,signDepth*previous.w,1./gl_FragCoord.w);
}`


function snapshot(bones) {
  const {width,height,data} = bones.image
  const texture = new THREE.DataTexture(data.slice(),width,height,THREE.RGBAFormat,THREE.FloatType)
  return {texture,frame:0}
}

function proxy(part, previous, size) {
  const uniforms = {
    pose:{value:part.skeleton.boneTexture}, prevPose:{value:previous}, bind:{value:part.bindMatrix},
    signDepth:{value:part.material.name==='Iris' ? -1 : 1},
    clip:{value:new THREE.Matrix4()}, prevClip:{value:new THREE.Matrix4()}, size:{value:size}
  }
  const mat = new THREE.ShaderMaterial({uniforms,vertexShader,fragmentShader,side:part.material.side})
  const mesh = new THREE.Mesh(part.geometry,mat)
  mesh.frustumCulled = false
  mesh.visible = false
  return {mesh,uniforms,frame:0}
}

export class ActorMotion {
  constructor() {
    this.scene = new THREE.Scene()
    this.rows = new Map()
    this.snapshots = new Map()
    this.size = new THREE.Vector2()
    this.view = new THREE.Matrix4()
    this.frame = 0
    this.tint = new THREE.Color()
    this.visible = new THREE.Frustum()
    this.sphere = new THREE.Sphere(new THREE.Vector3(),2.1)
  }

  // SkeletonUtils clones a Skeleton per primitive. Those wrappers can refer
  // to the exact same ordered bones and inverse binds. Compare only on entry
  // and keep distinct snapshots for fittings with a different bind pose.
  palette(skeleton) {
    for (const rig of this.snapshots.keys()) {
      if (rig === skeleton) return rig
      if (rig.bones.length === skeleton.bones.length &&
          rig.bones.every((b,i) => b === skeleton.bones[i] &&
            rig.boneInverses[i].equals(skeleton.boneInverses[i]))) return rig
    }
    return skeleton
  }

  // Render a small, independent scene without lights, shadow maps, or
  // colour textures. Only the nearby fully opaque, bone-driven meshes
  // can provide a reliable prior pose this way. The main depth still
  // decides visibility at each output pixel, including occlusion by walls.
  render(r,s,c,w,h,reset) {
    this.frame++
    this.size.set(w,h)
    this.view.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)
    this.visible.setFromProjectionMatrix(this.view)
    this.draws = 0
    s.traverseVisible(part => {
      if (!part.isSkinnedMesh || !part.material.visible || !part.layers.test(c.layers)) return
      if (part.material.transparent || part.material.alphaTest > 0) return
      const skeleton = part.skeleton
      const bones = skeleton.boneTexture
      if (!bones || !skeleton.bones[0] || part.morphTargetInfluences?.length) return
      this.sphere.center.setFromMatrixPosition(skeleton.bones[0].matrixWorld)
      if (c.position.distanceToSquared(this.sphere.center)>100 || !this.visible.intersectsSphere(this.sphere)) return

      // Cloth, hair and skin on one rig share one preceding bone palette.
      let item = this.rows.get(part)
      const key = item?.skeleton === skeleton ? item.key : this.palette(skeleton)
      let pose = this.snapshots.get(key)
      if (!pose) {
        pose = snapshot(bones)
        this.snapshots.set(key,pose)
      }
      pose.frame = this.frame
      pose.source = bones
      if (!item) {
        item = proxy(part,pose.texture,this.size)
        this.scene.add(item.mesh)
        this.rows.set(part,item)
      }
      const u = item.uniforms
      item.mesh.visible = !reset && item.key===key && item.frame===this.frame-1 && u.pose.value===bones
      if (item.mesh.visible) this.draws++
      item.skeleton = skeleton
      item.key = key
      u.pose.value = bones
      u.prevPose.value = pose.texture
      u.clip.value.copy(this.view).multiply(part.matrixWorld).multiply(part.bindMatrixInverse)
      item.frame = this.frame
    })
    for (const [key,p] of this.rows) if (p.frame!==this.frame) {
      this.scene.remove(p.mesh)
      p.mesh.material.dispose()
      this.rows.delete(key)
    }
    if (this.draws) {
      this.target ??= new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,depthBuffer:true,
        minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter})
      this.target.setSize(w,h)
      const alpha = r.getClearAlpha()
      r.getClearColor(this.tint)
      try {
        r.setClearColor(0,0)
        r.setRenderTarget(this.target)
        r.render(this.scene,c)
      } finally { r.setClearColor(this.tint,alpha) }
    }
    for (const [key,pose] of this.snapshots) {
      if (pose.frame!==this.frame) {
        pose.texture.dispose()
        this.snapshots.delete(key)
        continue
      }
      pose.texture.image.data.set(pose.source.image.data)
      pose.texture.needsUpdate = true
    }
    for (const {uniforms:u} of this.rows.values()) u.prevClip.value.copy(u.clip.value)
    return this.draws ? this.target.texture : null
  }

  release() {
    for (const p of this.rows.values()) p.mesh.material.dispose()
    for (const pose of this.snapshots.values()) pose.texture.dispose()
    this.rows.clear()
    this.snapshots.clear()
    this.scene.clear()
    this.target?.dispose()
    this.target = null
  }
}

'use strict';
// Surfaces are shaded in linear light. The colour atlas encodes reflectance
// ratios around 0.71. Physical repeats are in metres in the mesh's own frame.
window.CityShaders=(()=>{
const noise=`
float hash21(vec2 p) {
    vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.0931,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float n2(vec2 p){
    vec2 f=fract(p),i=floor(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash21(i),hash21(i+vec2(1,0)),f.x),
               mix(hash21(i+vec2(0,1)),hash21(i+1.),f.x),f.y);
}
float turbulence(vec2 p){
    float q=.53*n2(p);
    mat2 R=mat2(1.5,-1.25,1.25,1.5);
    p=R*p;
    q+=.25*n2(p);p=R*p;
    q+=.13*n2(p);p=R*p;
    return q+.09*n2(p);
}
`;
const atmosphere=`
uniform vec3 lightDir,solar,ambient,zenith,mist;
uniform float strength,haze,clockTime;
vec3 skyLight(vec3 dir){
    float h=max(.0,dir.y);
    float c=max(.0,dot(dir,lightDir));
    float alt=smoothstep(-.02,.12,h);
    vec3 base=mix(mist,zenith,1.-exp(-3.4*h));
    vec3 halo=solar*(.15*pow(c,12.)+.36*pow(c,122.)+1.22*pow(c,4100.));
    return base+halo;
}
vec3 air(vec3 base,vec3 p,vec3 v,float dist){
    float density=haze*.55/(1.+max(0.,cameraPosition.y)*.0017);
    float t=exp(-max(0.,dist-28.)*density);
    float farfade=smoothstep(7200.,10800.,length(p.xz-cameraPosition.xz));
    vec3 veil=skyLight(-v);
    return mix(veil,base,t*(1.-farfade));
}
`;
const skyVS=`
varying vec3 vDir;
void main(){
    vDir=position;
    vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);
    gl_Position=p.xyww;
}`;
const skyFS=noise+atmosphere+`
varying vec3 vDir;
void main(){
    vec3 ray=normalize(vDir);
    vec3 c=skyLight(ray);
    if(ray.y>.015){
        vec2 uv=ray.xz/(ray.y+.012)+vec2(16.2,1.55);
        float f=turbulence(uv*vec2(.56,.95));
        float billow=.70*f+.30*turbulence(uv*2.8+vec2(f,1.7));
        float mask=smoothstep(.54,.73,billow)*smoothstep(.018,.21,ray.y);
        float sunward=smoothstep(-.27,.95,dot(ray,lightDir));
        vec3 cloud=mix(.76*mist,solar+.55*mist,.5+.4*sunward-.5*mask);
        c=mix(c,cloud,.66*mask);
    }
    float cosSun=dot(ray,lightDir);
    c+=2.7*solar*smoothstep(.99994,.99997,cosSun);
    gl_FragColor=vec4(c,1.);
}`;
const objectVS=`
attribute vec4 paint;
varying vec3 worldPos,worldN,localP,localN,dimensions;
varying vec4 dye;
varying float shadeBase;
void main(){
    vec3 sc=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
    dimensions=sc;
    localP=position*sc;
    localN=normalize(normal/sc);
    worldN=normalize(mat3(instanceMatrix)*(localN/sc));
    worldPos=(instanceMatrix*vec4(position,1.)).xyz;
    dye=paint;
    shadeBase=1.-.22*exp(-max(0.,position.y*sc.y)*1.3)*smoothstep(.6,2.5,sc.y);
    gl_Position=projectionMatrix*viewMatrix*vec4(worldPos,1.);
}`;
const groundVS=`
varying vec3 worldPos,worldN;
void main(){
    worldPos=position;
    worldN=normal;
    gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);
}`;
const shadow=`
uniform sampler2D shadowNear,shadowWide;
uniform mat4 shadowA,shadowB;
uniform vec2 shadowRadius;
uniform vec2 depthStep;
uniform float penumbra;
float vis(sampler2D tex,vec3 q,float size,float bias){
    vec2 uv=q.xy;
    float value=0.;
    float angle=hash21(floor(gl_FragCoord.xy)) * 6.283185;
    vec2 rot=vec2(cos(angle),sin(angle));
    for(int i=0;i<9;i++) {
        float rad=sqrt(float(i)/9.);
        vec2 coord=uv+size*rot*rad;
        // Bilinear filtering of four binary tests keeps thin arcades attached.
        value+=step(q.z-bias,textureLod(tex,coord,0.).r);
        rot=mat2(-.737,.676,-.676,-.737)*rot;
    }
    return value/9.;
}
float lightVisibility(vec3 pos,vec3 normal){
    float slope=1.-abs(dot(lightDir,normal));
    vec3 pa=pos+normal*(.008+.78*shadowRadius.x*depthStep.x*slope);
    vec3 pb=pos+normal*(.045+.92*shadowRadius.y*depthStep.y*slope);
    vec3 a=(shadowA*vec4(pa,1.)).xyz*.5+.5;
    vec3 b=(shadowB*vec4(pb,1.)).xyz*.5+.5;
    float wa=1.-smoothstep(.405,.49,max(abs(a.x-.5),abs(a.y-.5)));
    float wb=1.-smoothstep(.38,.493,max(abs(b.x-.5),abs(b.y-.5)));
    float coarse=1.;
    if(wb>0.&&wa<1.){
        coarse=mix(1.,vis(shadowWide,b,depthStep.y*penumbra,
           (.029+shadowRadius.y*depthStep.y*(.15+1.15*slope))*.000065),wb);
    }
    if(wa<=.0)return coarse;
    float local=vis(shadowNear,a,depthStep.x*penumbra,
        (.009+shadowRadius.x*depthStep.x*(.16+1.1*slope))*.000065);
    return mix(coarse,local,wa);
}
`;
const lighting=noise+atmosphere+shadow+`
varying vec3 worldPos,worldN;
vec3 shade(vec3 base,vec3 n,vec3 eye,float rough,float metal,float shadowing,float ao) {
    float facing=dot(n,lightDir);
    float direct=max(.0,facing);
    float ndv=max(.04,dot(n,eye));
    vec3 halfV=normalize(lightDir+eye);
    float nH=max(.0,dot(n,halfV));
    float m=max(.025,rough*rough);
    float distribution=m*m/max(.0001,3.14159*pow(1.+nH*nH*(m*m-1.),2.));
    vec3 fresnel=mix(vec3(.028),base,metal);
    float F=pow(1.-max(0.,dot(halfV,eye)),5.);
    fresnel=mix(fresnel,vec3(1.),F);
    float g=.22+.38*rough;
    vec3 spec=fresnel*distribution/(4.*(ndv*(1.-g)+g)*(direct*(1.-g)+g));
    vec3 sky=ambient*(.67+.33*n.y)+vec3(.079,.049,.031)*max(-n.y,0.);
    vec3 fill=sky+solar*.064*(.45+.55*max(-facing,0.));
    vec3 ambientTerm=ao*(base*fill+fresnel*ambient*.24);
    vec3 sunTerm=(base*(1.-.72*metal)+spec)*solar*direct*shadowing;
    return ambientTerm+sunTerm;
}
`;
const objectFS=lighting+`
uniform sampler2D palette,grain;
uniform float repeats[24];
varying vec3 localP,localN,dimensions;
varying vec4 dye;
varying float shadeBase;
vec3 atlas(sampler2D tex,vec2 st,vec2 tile){
    vec2 uv=(tile+.0078+.9844*fract(st))/vec2(6.,4.);
    vec2 scale=.9844/vec2(6.,4.);
    return textureGrad(tex,uv,dFdx(st)*scale,dFdy(st)*scale).rgb;
}
void main(){
    vec3 n=normalize(worldN),ln=normalize(localN);
    if(!gl_FrontFacing)n=-n;
    vec3 look=cameraPosition-worldPos;
    float dist=length(look);
    vec3 v=look/dist;
    int facade=int(dye.a+.5);
    int m=facade<24?facade:(facade==25?4:(facade==26?3:0));
    vec2 tile=vec2(mod(float(m),6.),floor(float(m)/6.));
    vec3 axis=abs(ln);
    vec2 st=axis.y>max(axis.x,axis.z)?localP.xz:(axis.x>axis.z?localP.zy:localP.xy);
    if(m==1&&axis.y>.3)st=axis.z>axis.x?localP.xz:localP.zx;
    st=st/repeats[m]+.5;
    vec3 base=dye.rgb;
    float rough=.72,metal=0.;
    float nearDetail=1.-smoothstep(125.,560.,dist);
    if(nearDetail>.001){
        vec3 color=atlas(palette,st,tile);
        vec3 info=atlas(grain,st,tile);
        base*=mix(vec3(1.),pow(max(.02*vec3(1.),color/.71),vec3(1.66)),nearDetail);
        rough=mix(rough,info.b,nearDetail);
        vec3 c0=dFdx(worldPos),c1=dFdy(worldPos);
        vec2 a=dFdx(st),b=dFdy(st);
        vec3 tangent=normalize((c0*b.y-c1*a.y)*sign(a.x*b.y-a.y*b.x)+vec3(1.e-10));
        vec3 bitan=normalize((-c0*b.x+c1*a.x)*sign(a.x*b.y-a.y*b.x)+vec3(1.e-10));
        vec2 bump=(info.xy-.5)*1.7;
        n=normalize(n+nearDetail*(bump.x*tangent+bump.y*bitan));
    }
    if(m==5||m==9||m==10) {metal=m==5?.33:.61;rough=min(rough,.46);}
    if(facade>=24 && dist<690. && axis.y<.6){
        float width=axis.x>axis.z?dimensions.z:dimensions.x;
        float coord=axis.x>axis.z?localP.z:localP.x;
        float ht=dimensions.y-2.5;
        float y=localP.y-2.5;
        float levels=max(1.,floor(ht/2.77));
        float cols=max(2.,floor(width/2.69+.42));
        vec2 cell=vec2((coord/width+.5)*cols,y/ht*levels);
        vec2 cellId=floor(cell);
        vec2 uv=fract(cell);
        vec2 delta=abs(uv-vec2(.5,.556));
        float w=facade==26?.14:.191;
        float h=facade==26?.163:.234;
        float aa=min(.127,.002+dist*.00036);
        bool shop=facade==25 && y>=0. && y<ht/levels && ln.z>.75;
        bool door=ln.z>.75 && cellId.x==floor(cols*.39) && cellId.y==0.;
        if(door||shop){
            delta.y=abs(uv.y-.33);
            w=shop?.397:.231;
            h=.33;
        }
        float openings=1.-smoothstep(-aa,aa,max(delta.x-w,delta.y-h));
        float arches=1.-smoothstep(-aa,aa,max(delta.x-w-.048,delta.y-h-.036));
        float key=hash21(cellId+vec2(width,ht));
        vec3 inside=mix(vec3(.012,.008,.007),vec3(.043,.032,.024),key);
        if(door)inside=vec3(.107,.061,.029)*(.74+.27*sin(coord*44.));
        if(!shop&&!door){
            float mid=1.-smoothstep(.009,.017+aa,delta.x);
            inside+=.052*mid;
            if(key<.27)inside=vec3(.19,.108,.056)*(.93+.19*sin(uv.x*49.));
        }
        if(y<0.){
            openings=0.;arches=0.;
        }
        vec3 plaster=base;
        if(y<.38)base*=.58;
        if(facade==27&&y>ht/levels-.1){
            float wood=max(1.-smoothstep(.015,.037+aa,min(uv.x,1.-uv.x)),1.-smoothstep(.025,.047+aa,min(uv.y,1.-uv.y)));
            base=mix(base,vec3(.134,.077,.042),wood);
        }
        base*=1.-.21*exp(-.96*abs(y));
        base*=.69+.31*smoothstep(.03,.82,ht-y);
        base=mix(base,base*.55,arches);
        base=mix(base,inside,openings);
        base=mix(base,plaster,smoothstep(350.,690.,dist));
    }
    vec3 geomN=normalize(worldN);
    float vis=lightVisibility(worldPos,geomN);
    float patina=n2(worldPos.xz*.076+worldPos.y*.12);
    float occlusion=mix(.85,1.,patina)*shadeBase;
    if(m==12) {
        n=normalize(n+vec3(.12,1.,.08));
        base*=.82+.35*n2(worldPos.xz*.6);
        vis=.47+.53*vis;
    }
    vec3 result=shade(base,n,v,rough,metal,vis,occlusion);
    if(m==8||m==20){
        vec3 r=reflect(-v,n);
        result=mix(result,skyLight(r),(.042+.24*pow(1.-max(dot(n,v),0.),4.))*smoothstep(-.32,.17,r.y));
    }
    gl_FragColor=vec4(air(result,worldPos,v,dist),1.);
}`;
const groundFS=lighting+`
uniform sampler2D earth;
void main(){
    vec3 n=normalize(worldN);
    vec3 v=cameraPosition-worldPos;
    float dist=length(v);v/=dist;
    vec2 uv=(worldPos.xz+vec2(6144,4672))/8192.;
    float fade=smoothstep(0.,.037,min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y)));
    vec3 farm=texture2D(earth,uv).rgb;
    float scrub=turbulence(worldPos.xz*.003);
    vec3 ref=mix(vec3(.29,.34,.215),vec3(.543,.54,.295),scrub);
    vec3 base=pow(mix(ref,farm,fade),vec3(2.2));
    float variation=n2(worldPos.xz*.075)*.16+n2(worldPos.xz*.65)*.125+n2(worldPos.xz*3.)*.119;
    base*=.8+variation;
    base=mix(base,vec3(.104,.094,.058),1.-smoothstep(-1.2,1.6,worldPos.y));
    float vis=lightVisibility(worldPos,n);
    gl_FragColor=vec4(air(shade(base,n,v,.95,0.,vis,1.),worldPos,v,dist),1.);
}`;
const waterFS=lighting+`
float waves(vec2 x){
    return .55*n2(x)+.27*n2(x*vec2(1.99,2.24)+4.)+.18*n2(x*4.6-7.);
}
void main(){
    vec3 v=cameraPosition-worldPos;
    float dist=length(v);v/=dist;
    vec2 p=worldPos.xz;
    vec2 ripple=vec2(.115*p.x+.041*p.y,.32*p.y-.06*p.x)+vec2(0.,clockTime*.2);
    vec2 grad=vec2(waves(ripple+.33)-waves(ripple-.33),waves(.57*ripple+vec2(11.,.45))-waves(.57*ripple+vec2(11.,-.45)));
    grad+=.45*vec2(waves(ripple*.12)-.5,waves(ripple*.14+14.)-.5);
    vec3 n=normalize(vec3(.32*grad.x,1.,.42*grad.y));
    vec3 r=reflect(-v,n);
    float refl=.08+.86*pow(1.-max(dot(n,v),0.),4.);
    float glitter=pow(max(dot(r,lightDir),0.),235.);
    float vis=lightVisibility(worldPos,vec3(0.,1.,0.));
    vec3 color=mix(vec3(.009,.064,.092),vec3(.028,.178,.179),turbulence(p*.002));
    vec3 sea=color*(.69+.25*grad.y+.31*vis)*(.27+solar*.47);
    vec3 c=mix(sea,skyLight(r),refl)+glitter*solar*vis*.93;
    gl_FragColor=vec4(air(c,worldPos,v,dist),1.);
}`;
const postVS=`
varying vec2 st;
void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}
`;
const postFS=noise+`
varying vec2 st;
uniform sampler2D image,depth;
uniform vec2 pixel;
uniform vec2 planes;
uniform float exposure,aoStrength;
float linearZ(vec2 p){
    float z=textureLod(depth,p,0.).r;
    return planes.x*planes.y/(planes.y-(planes.y-planes.x)*z);
}
float ambientContact(float z){
    if(z>2300.)return 1.;
    float spread=clamp(2.45/z,.002,.08);
    float area=clamp(z*.033,.84,10.);
    float a=hash21(floor(gl_FragCoord.xy))*1.03;
    vec2 dir=vec2(sin(a),cos(a));
    float occ=0.;
    for(int i=0;i<16;i++){
        float k=(float(i)+.65)/16.;
        vec2 v=dir*vec2(pixel.x/pixel.y,1.)*spread*k;
        float h=z-linearZ(st+v);
        occ+=smoothstep(.015*area,.14*area,h)*(1.-smoothstep(.25*area,area,h));
        dir=mat2(-.737,.676,-.676,-.737)*dir;
    }
    return 1.-aoStrength*min(.48,occ*.053)*(1.-smoothstep(1300.,2250.,z));
}
vec3 film(vec3 v){
    // Shoulder keeps the sky, plaster and dark roofs in the same tonal range.
    vec3 a=(v*(2.51*v+.03))/(v*(2.43*v+.59)+.14);
    return clamp(a,0.,1.);
}
void main(){
    vec3 c=texture2D(image,st).rgb;
    float z=linearZ(st);
    c*=ambientContact(z);
    vec3 l=texture2D(image,st+vec2(pixel.x,0.)).rgb+texture2D(image,st-vec2(pixel.x,0.)).rgb+
           texture2D(image,st+vec2(0.,pixel.y)).rgb+texture2D(image,st-vec2(0.,pixel.y)).rgb;
    c+=clamp((c-l*.25)*.114,vec3(-.028),vec3(.028));
    c=film(max(vec3(0.),c)*exposure);
    c=pow(c,vec3(.4545));
    float luminance=dot(c,vec3(.2126,.7152,.0722));
    c=mix(vec3(luminance),c,.95);
    c+=vec3(.002,.012,.019)*(1.-luminance);
    c*=1.-.24*dot(st-.5,st-.5);
    c+=(hash21(gl_FragCoord.xy*.988)-.5)/188.;
    gl_FragColor=vec4(c,1.);
}`;
return {objectVS,objectFS,groundVS,groundFS,waterFS,skyVS,skyFS,postVS,postFS};
})();

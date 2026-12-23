// Measure a perspective projection of the existing Regia triangles. Metres.
// A pixel records actual source mesh id, material slot and view depth, no textures.
#include <algorithm>
#include <cmath>
#include <vector>
struct V {float x,y,z;};
struct Source {float x,y,z; float rest[8];};
struct Face {int a,b,c,m;};
struct Hit {float inv; int id, material; float light;};
static_assert(sizeof(Source)==44&&sizeof(Face)==16&&sizeof(Hit)==16);
extern "C" __declspec(dllexport) void trace(int w,int h,double f,double horizon,Hit *hits,
    int key, const Source *xyz,int nv, const Face *indices,int nf,const double *basis,int count){
    std::vector<V> pv(nv);
    for(int n=0;n<count;n++,basis+=12) {
        for (int i=0;i<nv;++i) {
            auto &p=xyz[i];
            auto coord=[&](const double *r){return r[0]*p.x+r[1]*p.y+r[2]*p.z+r[3];};
            const double d=coord(basis);
            auto &v=pv[i];
            if(d<.2){ v.z=-1.f;continue; }
            v.x=(float)(w*.5+f*coord(basis+4)/d);
            v.y=(float)(horizon-f*coord(basis+8)/d);
            v.z=(float)(1./d);
        }
        for (int i=0;i<nf;++i){
            auto &tri=indices[i]; auto a=pv[tri.a],b=pv[tri.b],c=pv[tri.c];
            if(a.z<0||b.z<0||c.z<0)continue;
            int left=std::max(0,(int)std::ceil(std::min({a.x,b.x,c.x})-.5f));
            int right=std::min(w-1,(int)std::floor(std::max({a.x,b.x,c.x})-.5f));
            if(left>right)continue;
            int top=std::max(0,(int)std::ceil(std::min({a.y,b.y,c.y})-.5f));
            int bottom=std::min(h-1,(int)std::floor(std::max({a.y,b.y,c.y})-.5f));
            if(top>bottom)continue;
            float bx=b.x-a.x,by=b.y-a.y,cx=c.x-a.x,cy=c.y-a.y;
            float det=bx*cy-by*cx;
            if(std::abs(det)<1.e-9f)continue;
            float dd=1.f/det;
            float zx=((b.z-a.z)*cy-(c.z-a.z)*by)*dd, zy=((c.z-a.z)*bx-(b.z-a.z)*cx)*dd;
            float m=(float)(-f*zx), k=(float)(f*zy), z=(a.z-(float)(a.x-.5*w)*zx-(float)(a.y-horizon)*zy);
            float light=(float)(std::abs(-.66*m+.68*k+.32*z)/std::sqrt(m*m+k*k+z*z+1.e-15f));
            for (int y=top;y<=bottom;++y){
                float ry=y+.5f-a.y;
                for (int x=left;x<=right;++x){
                    float rx=x+.5f-a.x;
                    float u=(rx*cy-ry*cx)*dd, v=(bx*ry-by*rx)*dd;
                    if(u<-1.e-5f || v<-1.e-5f || u+v>1.00001f)continue;
                    float depth=a.z+zx*rx+zy*ry;
                    auto &o=hits[y*w+x];
                    if(depth>o.inv)o={depth,key,tri.m,light};
                }
            }
        }
    }
}

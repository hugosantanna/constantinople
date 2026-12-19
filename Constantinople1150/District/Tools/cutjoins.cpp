// Subtract covering triangles in the local barycentric plane of the buried
// face. A half-plane split gives convex pieces, including when the removed
// region is wholly inside the face. No texture coordinates are rounded here.
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <vector>

struct Pt {
    double x,y;
    double cross(Pt p)const{return x*p.y-y*p.x;}
    Pt operator-(Pt p)const{return {x-p.x,y-p.y};}
    Pt operator+(Pt p)const{return {x+p.x,y+p.y};}
    Pt operator*(double k)const{return {x*k,y*k};}
};
struct Face {int face,pad;Pt a,b,c;};
static_assert(sizeof(Face)==56);
using Shape=std::vector<Pt>;
using Pieces=std::vector<Shape>;
static double area2(const Shape& contour){
    double v=0;
    for(size_t i=2;i<contour.size();++i)v+=(contour[i-1]-contour[0]).cross(contour[i]-contour[0]);
    return v;
}
static void cut(Pieces& polys,const Face& f){
    Pt tri[3]={f.a,f.b,f.c};
    if((tri[1]-tri[0]).cross(tri[2]-tri[0])<0)std::swap(tri[0],tri[2]);
    Pieces newparts;
    for(const Shape& face:polys){
        Shape in=face;
        size_t before=newparts.size();
        for(int e=0;e<3 && in.size()>=3;e++){
            Pt a=tri[e],b=tri[(e+1)%3];
            double eps=1.e-9*std::hypot(b.x-a.x,b.y-a.y);
            Shape inside,outside;
            for(size_t j=0;j<in.size();j++){
                Pt p=in[j],q=in[(j+1)%in.size()];
                double v=(b-a).cross(p-a),w=(b-a).cross(q-a);
                if(std::abs(v)<=eps)v=0;
                if(std::abs(w)<=eps)w=0;
                if(v<=0)outside.push_back(p);
                if(v>=0)inside.push_back(p);
                if(v*w<0){
                    Pt r=p+(q-p)*(v/(v-w));
                    inside.push_back(r);outside.push_back(r);
                }
            }
            if(area2(outside)>1.e-11)newparts.push_back(std::move(outside));
            in.swap(inside);
        }
        // An infinite edge can split a piece completely outside the other
        // two half-planes. Undo such splits to avoid gratuitous fragments.
        if(area2(in)<=1.e-11){
            newparts.resize(before);newparts.push_back(face);
        }
    }
    polys.swap(newparts);
}
int main(int argc,char** argv){
    if(argc!=3)return 1;
    std::ifstream in(argv[1],std::ios::binary);
    std::ofstream out(argv[2],std::ios::binary);
    if(!in||!out)return 2;
    Face f;
    bool have=bool(in.read(reinterpret_cast<char*>(&f),sizeof f));
    while(have){
        int id=f.face;
        Pieces polys={Shape{{0,0},{1,0},{0,1}}};
        do{
            if(!polys.empty())cut(polys,f);
            have=bool(in.read(reinterpret_cast<char*>(&f),sizeof f));
        }while(have&&f.face==id);
        double sum=0;
        for(const auto& contour:polys){
            for(size_t i=2;i<contour.size();i++){
                Face part={id,0,contour[0],contour[i-1],contour[i]};
                double k=(part.b-part.a).cross(part.c-part.a);
                if(k<-1.e-9||!std::isfinite(k))return 3;
                if(k<=1.e-11)continue;
                sum+=k;
                out.write(reinterpret_cast<const char*>(&part),sizeof part);
            }
        }
        if(sum>1.0000001)return 4;
    }
    return out&&in.eof()?0:5;
}

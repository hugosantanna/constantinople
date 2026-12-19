// Coplanar face audit of the placement list. The binary output holds two
// (actor, triangle) pairs and the area of intersection in square metres.
// Compile independently with a C++17 compiler. No editor libraries required.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
struct V {
    double x,y,z;
    double at(int i)const{return i==0?x:i==1?y:z;}
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(double t)const{return {t*x,t*y,t*z};}
    V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    double len()const{return std::sqrt(dot(*this));}
    int axis()const{
        const double a=std::abs(x),b=std::abs(y),c=std::abs(z);
        return a>b?(a>c?0:2):(b>c?1:2);
    }
};
double distanceLimit=.004;
double areaLimit=.03;
double minOverlap=.0005;
struct Box {
    V lo={1e20,1e20,1e20},hi={-1e20,-1e20,-1e20};
    void add(V a){
        lo={std::min(lo.x,a.x),std::min(lo.y,a.y),std::min(lo.z,a.z)};
        hi={std::max(hi.x,a.x),std::max(hi.y,a.y),std::max(hi.z,a.z)};
    }
    bool touches(const Box& b)const{
        return lo.x<=b.hi.x+distanceLimit && b.lo.x<=hi.x+distanceLimit &&
               lo.y<=b.hi.y+distanceLimit && b.lo.y<=hi.y+distanceLimit &&
               lo.z<=b.hi.z+distanceLimit && b.lo.z<=hi.z+distanceLimit;
    }
};
struct Face {V v[3],n;int ix;};
struct Node {Box bound;int start,end,left=-1,right=-1;};
struct Match {int ai,af,bi,bf;double sqm;};
static_assert(sizeof(Match)==24);
size_t countHits=0,subsets=0;
double areaHits=0.;
std::ofstream out;
double intersect(const Face& a,const Face& b){
    if(a.n.dot(b.n)<.999996)return 0.;
    for(V p:a.v)if(std::abs((p-b.v[0]).dot(b.n))>distanceLimit)return 0.;
    for(V p:b.v)if(std::abs((p-a.v[0]).dot(a.n))>distanceLimit)return 0.;
    V p[10],q[10];int m=3;
    for(int i=0;i<3;i++)p[i]=a.v[i]-a.v[0];
    for(int i=0;i<3;i++){
        V r=b.v[i]-a.v[0],normal=b.n.cross(b.v[(i+1)%3]-b.v[i]);
        int cnt=0;
        for(int j=0;j<m;j++){
            V x=p[j],y=p[(j+1)%m];
            double u=normal.dot(x-r),v=normal.dot(y-r);
            if(u>=0)q[cnt++]=x;
            if((u>0&&v<0)||(u<0&&v>0))q[cnt++]=x+(y-x)*(u/(u-v));
        }
        if(cnt<3)return 0.;
        m=cnt;
        for(int j=0;j<m;j++)p[j]=q[j];
    }
    V s={0,0,0};
    for(int j=2;j<m;j++)s=s+(p[j-1]-p[0]).cross(p[j]-p[0]);
    return .5*std::abs(s.dot(a.n));
}
struct Tree {
    int actor;
    std::string name;
    std::vector<Face> faces;
    std::vector<int> order;
    std::vector<Node> nodes;
    int build(int first,int last){
        int id=(int)nodes.size();
        nodes.push_back({});
        Box b,centres;
        for(int i=first;i<last;i++){
            auto& f=faces[order[i]];
            for(auto p:f.v)b.add(p);
            centres.add(f.v[0]+f.v[1]+f.v[2]);
        }
        nodes[id]={b,first,last};
        if(last-first<=7)return id;
        int mid=first+(last-first)/2,axis=(centres.hi-centres.lo).axis();
        auto k=[&](int i){auto& f=faces[i];return f.v[0].at(axis)+f.v[1].at(axis)+f.v[2].at(axis);};
        std::nth_element(order.begin()+first,order.begin()+mid,order.begin()+last,[&](int a,int c){return k(a)<k(c);});
        const int l=build(first,mid),r=build(mid,last);
        nodes[id].left=l;
        nodes[id].right=r;
        return id;
    }
    void prepare(){
        order.resize(faces.size());
        std::iota(order.begin(),order.end(),0);
        if(!order.empty())build(0,(int)order.size());
    }
    void query(int u,const Tree& other,int v)const{
        const bool same=this==&other;
        const Node& a=nodes[u];const Node& b=other.nodes[v];
        if((same&&a.start>=b.end)||!a.bound.touches(b.bound))return;
        if(a.left<0&&b.left<0){
            for(int i=a.start;i<a.end;i++)for(int j=b.start;j<b.end;j++){
                if(same&&i>=j)continue;
                const auto& x=faces[order[i]];const auto& y=other.faces[other.order[j]];
                double area=intersect(x,y);
                if(area<minOverlap)continue;
                auto hit=Match{actor,x.ix,other.actor,y.ix,area};
                if(same&&hit.af>hit.bf)std::swap(hit.af,hit.bf);
                out.write(reinterpret_cast<const char*>(&hit),sizeof hit);
                ++countHits;areaHits+=area;
            }
        } else if(a.end-a.start>=b.end-b.start){
            query(a.left,other,v);
            query(a.right,other,v);
        } else {
            query(u,other,b.left);
            query(u,other,b.right);
        }
    }
};
struct Vertex{float x,y,z,pad[8];};
static_assert(sizeof(Vertex)==44);
struct Tri {int i,j,k,m;};
struct Mesh {
    std::vector<Vertex> pts;
    std::vector<Tri> tris;
    void load(const std::string& name){
        std::ifstream file("Art/Scene/"+name+".regia",std::ios::binary);
        int header[4];
        if(!file.read(reinterpret_cast<char*>(header),16)||header[0]!=115023)throw std::runtime_error(name);
        pts.resize(header[1]);tris.resize(header[2]);
        file.read(reinterpret_cast<char*>(pts.data()),pts.size()*44);
        file.read(reinterpret_cast<char*>(tris.data()),tris.size()*16);
        if(!file)throw std::runtime_error(name+" size");
    }
};
}
int main(int argc,char** argv){
    if(argc!=7)return 1;
    std::ifstream table(argv[1]);out.open(argv[2],std::ios::binary);
    if(!table||!out)return 2;
    areaLimit=std::stod(argv[3]);distanceLimit=std::stod(argv[4]);minOverlap=std::stod(argv[5]);
    bool intra=std::stoi(argv[6])!=0;
    std::vector<Tree> trees;
    std::string prev,name;
    Mesh mesh;
    int actor;V offset,scale;double yaw;size_t total=0;
    while(table>>actor>>name>>offset.x>>offset.y>>offset.z>>yaw>>scale.x>>scale.y>>scale.z){
        bool first=prev!=name;
        if(first){mesh.load(name);prev=name;}
        double ang=yaw*.0174532925199432957692,c=std::cos(ang),s=std::sin(ang);
        auto loc=[&](int i){
            const auto& p=mesh.pts[i];
            return offset+V{scale.x*c*p.x-scale.y*s*p.y,scale.x*s*p.x+scale.y*c*p.y,scale.z*p.z};
        };
        Tree tree;tree.actor=actor;tree.name=name;
        int ix=0;
        for(const auto& t:mesh.tris){
            Face f={{loc(t.i),loc(t.j),loc(t.k)},{},ix++};
            V n=(f.v[1]-f.v[0]).cross(f.v[2]-f.v[0]);
            double size=n.len();
            if(size<2*areaLimit)continue;
            f.n=n*(1./size);
            tree.faces.push_back(f);
        }
        if(tree.faces.empty())continue;
        tree.faces.shrink_to_fit();
        tree.prepare();
        if(first&&intra)tree.query(0,tree,0);
        for(const auto& other:trees){
            if(!tree.nodes[0].bound.touches(other.nodes[0].bound))continue;
            ++subsets;tree.query(0,other,0);
        }
        total+=tree.faces.size();trees.push_back(std::move(tree));
    }
    std::cout<<total<<" faces, "<<subsets<<" actor pairs, "<<countHits<<" overlaps ("<<areaHits<<" m2)"<<std::endl;
    return out&&table.eof()&&total?0:3;
}

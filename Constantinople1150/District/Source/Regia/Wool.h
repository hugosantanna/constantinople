#pragma once
// Heavy wool draped behind the shoulders. Centimetres, +Y forward. The
// same solver runs in the game and the offline intersection test.
#include <cmath>

namespace RegiaCloth
{
constexpr int Width=13, Rows=13, Count=Width*Rows;
enum Anchor { ShoulderL,ElbowL,WristL,KnucklesL,HipL,KneeL,AnkleL,
    ShoulderR,ElbowR,WristR,KnucklesR,HipR,KneeR,AnkleR,
    Pelvis,Chest,Neck,Anchors };
inline float Min(float a,float b){return a<b?a:b;}
inline float Max(float a,float b){return a>b?a:b;}
inline float Limit(float a,float r){return Max(-r,Min(a,r));}
struct Point
{
    float x=0,y=0,z=0;
    Point operator+(Point b)const{return {x+b.x,y+b.y,z+b.z};}
    Point operator-(Point b)const{return {x-b.x,y-b.y,z-b.z};}
    Point operator*(float k)const{return {x*k,y*k,z*k};}
    float Size2()const{return x*x+y*y+z*z;}
    Point Clamp(float r)const{return Size2()>r*r?(*this)*(r/std::sqrt(Size2())):*this;}
};
inline Point Mix(Point a,Point b,float w){return a+(b-a)*w;}
struct Body
{
    // A capsule is projected along the warp of the coat. Keep each point
    // behind the sleeve even if a dropped frame skipped first contact.
    // The expanded radii include the lining and folds between knots.
    struct Ball { Point centre;float r; };
    Ball balls[156]{};
    int n=0;
    void Tube(Point a,Point b,float r0,float r1,int steps)
    {
        for(int i=0;i<=steps;++i)
        {
            const float w=float(i)/steps;
            balls[n++]={Mix(a,b,w),r0+w*(r1-r0)};
        }
    }
    explicit Body(const Point* a,const Point* hem=nullptr)
    {
        Tube(a[Pelvis],a[Chest],19.4f,15.4f,5);
        Tube(a[Chest],a[Neck],15.7f,11.6f,7);
        for(int side=0;side<2;++side)
        {
            const Point* b=a+side*7;
            Tube(b[ShoulderL],b[ElbowL],11.1f,10.3f,8);
            Tube(b[ElbowL],b[WristL],10.4f,7.3f,8);
            Tube(b[WristL],Mix(b[WristL],b[KnucklesL],1.34f),7.8f,7.6f,4);
            Tube(b[HipL],b[KneeL],14.6f,11.5f,9);
            Tube(b[KneeL],b[AnkleL],10.7f,7.2f,8);
        }
        if(hem)
        {
            // Cover the flared skirt between waist and hem, including
            // the span between the legs. Adds 38 balls to the usual 98.
            for(int i=0;i<3;++i)
                Tube(Mix(a[Pelvis],hem[i],.4f),hem[i],10.f,10.f,7);
            for(int i=0;i<2;++i)
                Tube(hem[i],hem[i+1],10.f,10.f,6);
        }
    }
    float Back(Point p)const
    {
        float y=999.f;
        for(int i=0;i<n;++i)
        {
            const auto& ball=balls[i];
            Point q=p-ball.centre;
            const float radius=ball.r;
            const float d=q.x*q.x+q.z*q.z;
            if(d>1.69f*radius*radius)continue;
            // A short straight tangent keeps the contact profile smooth.
            const float t=radius*radius-d;
            const float height=t>.25f*radius*radius?std::sqrt(t):.25f*radius+t/radius;
            y=Min(y,ball.centre.y-height);
        }
        return y;
    }
};
struct Mantle
{
    Point pos[Count]{},vel[Count]{},last[Count]{};
    bool ready=false;
    static float Mobility(int i)
    {
        int r=i/Width;
        return r==0?0.f:Min(1.f,.154f*r);
    }
    void Link(const Point* rest,int i,int j,float stiffness)
    {
        const Point d=pos[j]-pos[i];
        const Point edge=rest[j]-rest[i];
        if(d.Size2()<.00001f)return;
        float w0=Mobility(i),w1=Mobility(j);
        if(w0+w1<.0001f)return;
        float ratio=std::sqrt(edge.Size2()/d.Size2());
        const Point correction=d*((1.f-ratio)*stiffness/(w0+w1));
        pos[i]=pos[i]+correction*w0;
        pos[j]=pos[j]-correction*w1;
    }
    // The incoming displacement and yaw carry the previous frame into
    // the current body basis. Abrupt warps reset both the grid and velocity.
    void Step(const Point* target,const Point* body,Point shift,float yaw,
              float dt,float run,Point breeze,const Point* hem=nullptr)
    {
        const bool reset=!ready||dt>.12f||dt<=0.f||shift.Size2()>75.f*75.f||std::abs(yaw)>1.33f;
        const int steps=reset?1:int(std::ceil(dt*100.f));
        const float h=reset?.01f:dt/steps;
        const Body proxy(body,hem);
        // Allow the surrounding knots to follow a lifted hem backwards.
        // The forward limit still keeps the lining close to the body.
        const float trail=hem?24.f:8.7f;
        const float s=std::sin(yaw),c=std::cos(yaw);
        auto turn=[&](Point a)->Point{return {c*a.x-s*a.y,s*a.x+c*a.y,a.z};};
        for(int i=0;i<Count;++i)
        {
            if(reset){pos[i]=last[i]=target[i];vel[i]={};continue;}
            const float w=Mobility(i);
            const Point follow=shift*.33f;
            // The top is pinned. Heavy cloth initially retains some of
            // its world velocity in a turn, especially at the corners.
            pos[i]=Mix(pos[i],turn(pos[i])+follow,.74f*w);
            vel[i]=Mix(vel[i],turn(vel[i]),.74f*w);
            last[i]=Mix(last[i],turn(last[i])+follow,.74f*w);
        }
        Point rest[Count],before[Count];
        for(int k=1;k<=steps;++k)
        {
            for(int i=0;i<Count;++i)
            {
                const float free=Mobility(i),bottom=float(i/Width)/(Rows-1);
                const Point g={0.f,-18.f-109.f*run*bottom,-168.f+208.f*run*bottom};
                rest[i]=Mix(last[i],target[i],float(k)/steps);
                before[i]=pos[i];
                if(reset||i<Width){pos[i]=rest[i];continue;}
                const Point spring=(rest[i]-pos[i])*(245.f-148.f*free);
                vel[i]=(vel[i]+(spring+(g+breeze)*free)*h)*(1.f/(1.f+10.7f*h));
                pos[i]=pos[i]+vel[i]*h;
            }
            // A warp can put a raised skirt inside the rest grid. Settle
            // its neighbours on that frame before carrying velocity.
            const int passes=reset&&hem?16:4;
            for(int pass=0;pass<passes;++pass)
            {
                for(int id=0;id<Count;++id)
                {
                    const int i=pass%2?Count-1-id:id;
                    const int col=i%Width;
                    if(col)Link(rest,i-1,i,.81f);
                    if(i>=Width)
                    {
                        Link(rest,i-Width,i,.92f);
                        if(col)Link(rest,i-Width-1,i,.37f);
                        if(col<Width-1)Link(rest,i-Width+1,i,.37f);
                    }
                    if(i>=2*Width)Link(rest,i-2*Width,i,.24f);
                }
                for(int i=Width;i<Count;++i)
                {
                    const float w=Mobility(i);
                    Point d=pos[i]-rest[i];
                    d.x=Limit(d.x,1.25f*w+8.1f*w*w);
                    d.y=Min(2.f+8.7f*w,Max(d.y,-2.f-trail*w));
                    d.z=Limit(d.z,.77f*w+4.9f*w*w);
                    pos[i]=rest[i]+d;
                    // Do not let the fabric overtake its own upper edge.
                    pos[i].z=Min(pos[i].z,pos[i-Width].z-.75f);
                    if(pass%2)pos[i].y=Min(pos[i].y,proxy.Back(pos[i]));
                }
            }
            for(int i=Width;i<Count;++i)
            {
                if(!reset)vel[i]=((pos[i]-before[i])*(1.f/h)).Clamp(251.f);
                if(k==steps)last[i]=target[i];
            }
        }
        for(int i=0;i<Width;++i)last[i]=target[i];
        ready=true;
    }
};
}

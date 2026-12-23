#include "DelveGround.h"
#include "CryptLayout.h"

namespace DelveGround
{
namespace Detail
{
constexpr double Miss=2.,Skin=.00001,Tolerance=1.e-7;

FVector Flat(FVector P)
{
    P.Z=0.;
    return P;
}

struct FRoom
{
    TConstArrayView<FVector> Columns;
    double X,Y,R;
    FRoom(double Radius,int32 Layout) : Columns(CryptLayout::Columns(Layout))
    {
        const double Pad=FMath::Max(0.,Radius);
        X=1170.-Pad;
        Y=920.-Pad;
        R=CryptLayout::PillarRadius+Pad;
    }

    FVector Fit(FVector P)const
    {
        P=FVector(FMath::Clamp(P.X,-X,X),FMath::Clamp(P.Y,-Y,Y),0.);
        for(const auto& C:Columns)
        {
            const FVector V=P-C;
            const double D=V.SizeSquared2D();
            if(D<R*R)
                return C+(D>1.e-16?V*(R/FMath::Sqrt(D)):FVector(0.,C.Y>0.?-R:R,0.));
        }
        return P;
    }

    bool Inside(FVector P)const
    {
        return FMath::Abs(P.X)<=X+Skin&&FMath::Abs(P.Y)<=Y+Skin;
    }

    // The rectangle is convex. Within it only the columns can cut a segment.
    bool Direct(FVector A,FVector B)const
    {
        if(!Inside(A)||!Inside(B))return false;
        const FVector V=B-A;
        const double D=V.SizeSquared2D();
        for(const auto& C:Columns)
        {
            const double T=D>0.?FMath::Clamp(FVector::DotProduct(C-A,V)/D,0.,1.):0.;
            if((A+V*T-C).SizeSquared2D()<FMath::Square(R-Skin))return false;
        }
        return true;
    }
};

// Segment starts at offset P from a circle. A shot already touching a body
// hits immediately. A fighter on a column surface can leave or follow it.
double Circle(FVector P,FVector V,double R,bool Column)
{
    const double Gap=P.SizeSquared2D()-R*R;
    const double Along=FVector::DotProduct(P,V);
    const double Band=Tolerance*(2.*R+Tolerance);
    const double D=V.SizeSquared2D();
    // Account for loss of precision when subtracting a distant world origin.
    if(Gap<=Band)
    {
        if(Column&&Gap>=-Band&&Along>=-Tolerance*(R+FMath::Sqrt(D)))return Miss;
        return 0.;
    }
    if(Along>=0.)return Miss;
    const double Cross=P.X*V.Y-P.Y*V.X;
    const double Disc=D*R*R-Cross*Cross;
    if(Disc < -D*Band)return Miss;
    // Rationalized near root avoids subtracting nearly equal distances.
    const double T=Gap/(FMath::Sqrt(FMath::Max(0.,Disc))-Along);
    if(T<=1.)return T;
    return (P+V).SizeSquared2D()<=R*R+Band?1.:Miss;
}

struct FContact
{
    double Time=Miss;
    FVector Normal=FVector::ZeroVector;
    void Check(double T,FVector N)
    {
        if(T<=1.+1.e-10&&T<Time)
        {
            Time=FMath::Clamp(T,0.,1.);
            Normal=N;
        }
    }
};

FContact Trace(const FRoom& Room,FVector A,FVector V)
{
    FContact Hit;
    if(!Room.Inside(A)){Hit.Time=0.;return Hit;}
    if(V.X>0.)Hit.Check((Room.X-A.X)/V.X,FVector(-1.,0.,0.));
    if(V.X<0.)Hit.Check((-Room.X-A.X)/V.X,FVector(1.,0.,0.));
    if(V.Y>0.)Hit.Check((Room.Y-A.Y)/V.Y,FVector(0.,-1.,0.));
    if(V.Y<0.)Hit.Check((-Room.Y-A.Y)/V.Y,FVector(0.,1.,0.));
    for(const auto& C:Room.Columns)
    {
        const double T=Circle(A-C,V,Room.R,true);
        if(T<Hit.Time)Hit.Check(T,(A+V*T-C).GetSafeNormal2D());
    }
    return Hit;
}
}

FVector Constrain(FVector Centre,FVector At,float Radius,int32 Layout)
{
    return Centre+Detail::FRoom(Radius,Layout).Fit(At-Centre);
}

FVector Move(FVector Centre,FVector At,FVector Delta,float Radius,int32 Layout)
{
    const Detail::FRoom Room(Radius,Layout);
    FVector P=Room.Fit(At-Centre);
    FVector V=Detail::Flat(Delta);
    for(int32 I=0;I<8&&V.SizeSquared2D()>1.e-16;++I)
    {
        const auto Hit=Detail::Trace(Room,P,V);
        if(Hit.Time>=1.){P+=V;break;}
        P+=V*Hit.Time+Hit.Normal*Detail::Skin;
        V*=1.-Hit.Time;
        V-=Hit.Normal*FMath::Min(0.,FVector::DotProduct(V,Hit.Normal));
    }
    return Centre+Room.Fit(P);
}

bool Clear(FVector Centre,FVector Start,FVector End,float Radius,int32 Layout)
{
    return Detail::FRoom(Radius,Layout).Direct(Detail::Flat(Start-Centre),Detail::Flat(End-Centre));
}

float WallTime(FVector Centre,FVector Start,FVector End,float Radius,int32 Layout)
{
    return float(Detail::Trace(Detail::FRoom(Radius,Layout),Detail::Flat(Start-Centre),Detail::Flat(End-Start)).Time);
}

float BodyTime(FVector Start,FVector End,FVector Body,float Radius)
{
    return float(Detail::Circle(Detail::Flat(Start-Body),Detail::Flat(End-Start),FMath::Max(0.,double(Radius)),false));
}

FVector Steer(FVector Centre,FVector Start,FVector Goal,float Radius,int32 Layout)
{
    const Detail::FRoom Room(Radius,Layout);
    const FVector A=Room.Fit(Start-Centre),B=Room.Fit(Goal-Centre);
    if(Room.Direct(A,B))return (B-A).GetSafeNormal2D();

    // One circumscribed octagon per pillar. Neighbouring chords leave 10 cm of
    // clearance for a 28 cm body, so a steering tick can overshoot a vertex.
    constexpr double K=.7071067811865476;
    const FVector Ring[]={{1.,0.,0.},{K,K,0.},{0.,1.,0.},{-K,K,0.},
        {-1.,0.,0.},{-K,-K,0.},{0.,-1.,0.},{K,-K,0.}};
    constexpr int32 Capacity=8*CryptLayout::MaxPillars;
    const int32 N=8*Room.Columns.Num();
    constexpr double Far=1.e10;
    FVector Point[Capacity];
    double Cost[Capacity];
    bool Used[Capacity]={};
    for(int32 I=0;I<N;++I)
    {
        Point[I]=Room.Columns[I/8]+Ring[I%8]*(Room.R*1.18);
        Cost[I]=Room.Direct(Point[I],B)?FVector::Dist2D(Point[I],B):Far;
    }
    // Visit vertices in order of distance from the goal. A fixed order
    // also resolves symmetric approaches consistently between frames.
    double Best=Far;
    FVector Aim=B;
    for(int32 Step=0;Step<N;++Step)
    {
        int32 I=INDEX_NONE;
        double Next=Best;
        for(int32 J=0;J<N;++J)
            if(!Used[J]&&Cost[J]<Next){I=J;Next=Cost[J];}
        if(I==INDEX_NONE)break;
        Used[I]=true;
        const double Gap=FVector::Dist2D(A,Point[I]);
        if(Gap>Detail::Skin&&Gap+Next<Best&&Room.Direct(A,Point[I]))
        {
            Best=Gap+Next;
            Aim=Point[I];
        }
        for(int32 J=0;J<N;++J)
        {
            if(Used[J]||Cost[J]<=Next)continue;
            const int32 Diff=FMath::Abs(I-J);
            if(I/8==J/8&&Diff!=1&&Diff!=7)continue;
            const double Via=Next+FVector::Dist2D(Point[I],Point[J]);
            if(Via<Cost[J]&&Room.Direct(Point[I],Point[J]))Cost[J]=Via;
        }
    }
    return (Aim-A).GetSafeNormal2D();
}

bool Verify(FString& Report)
{
    auto Fail=[&Report](const TCHAR* Why)
    {
        Report+=FString::Printf(TEXT("FAILED delve ground (%s)\n"),Why);
        return false;
    };
    const FVector C(203071.,-350813.,517.);
    auto P=[C](double X,double Y){return C+FVector(X,Y,0.);};
    auto Near=[](double A,double B){return FMath::Abs(A-B)<.001;};
    const FVector Start=P(-500,440),End=P(500,440),Edge=P(-125,440);
    if(!Near(WallTime(C,Start,End,40.f),.375)||!Near(BodyTime(Start,End,P(-200,440),30.f),.27)||
       !Near(BodyTime(Start,End,P(200,440),30.f),.67)||!Near(WallTime(C,C,P(2000,0),70.f),.55))
        return Fail(TEXT("first segment contact"));
    if(!Clear(C,Edge,Start,40.f)||!Clear(C,Edge,P(-125,300),40.f)||Clear(C,Edge,End,40.f)||
       WallTime(C,Edge,Start,40.f)!=2.f||WallTime(C,Edge,End,40.f)!=0.f||
       BodyTime(C,C,C,40.f)!=0.f||BodyTime(C,C,End,40.f)!=2.f||WallTime(C,C,C)!=2.f)
        return Fail(TEXT("surface and stationary segments"));
    const FVector N=FVector(3.,7.,0.).GetSafeNormal2D();
    const FVector Tangent=FVector(-N.Y,N.X,0.)*32.;
    const FVector Touch=P(0,440)+N*125.;
    if(WallTime(C,Touch,Touch+Tangent,40.f)!=2.f||!Near(WallTime(C,Touch+N*80.,Touch,40.f),1.)||
       BodyTime(Touch,Touch,P(0,440),125.f)!=0.f||
       !Near(BodyTime(Touch-Tangent,Touch+Tangent,P(0,440),125.f),.5))
        return Fail(TEXT("oblique surface contact"));
    const FVector Stop=Move(C,Start,FVector(40000,0,99),40.f);
    const FVector Corner=Move(C,C,FVector(11300,8800,-520),40.f);
    if(!Near(Stop.X,Edge.X)||!Near(Stop.Y,Edge.Y)||!Near(Stop.Z,C.Z)||
       !Near(Corner.X,C.X+1130.)||!Near(Corner.Y,C.Y+880.)||!Near(Corner.Z,C.Z))
        return Fail(TEXT("fast strike and simultaneous walls"));
    const FVector Glance=Move(C,P(-500,500),FVector(10000,0,0),40.f);
    if(!Near(Glance.X,Corner.X)||!Near(Glance.Y,Corner.Y))
        return Fail(TEXT("column and two wall contacts"));
    const FVector Slide=Move(C,P(1000,0),FVector(300,225,0),40.f);
    if(!Near(Slide.X,C.X+1130.)||!Near(Slide.Y,C.Y+225.)||
       !Near(FVector::Dist2D(Constrain(C,P(0,440),40.f),P(0,440)),125.))
        return Fail(TEXT("wall slide and embedded start"));

    const FVector Stops[]={P(-1100,440),P(1100,440),P(0,900),P(0,-900),P(0,0),
        P(0,-440),P(0,440),P(-1200,-990),P(1200,990)};
    for(float R:{28.f,50.f,72.f})
    for(const auto& From:Stops)
    for(const auto& To:Stops)
    {
        FVector A=Constrain(C,From,R);
        const FVector B=Constrain(C,To,R);
        for(int32 I=0;I<240&&FVector::Dist2D(A,B)>.01;++I)
        {
            const FVector V=Steer(C,A,B,R);
            if(!Near(V.SizeSquared2D(),1.)||V.Z!=0.)return Fail(TEXT("planar steering"));
            const double Step=FMath::Min(19.,FVector::Dist2D(A,B));
            A=Move(C,A,V*Step,R);
            if(!Clear(C,A,A,R)||!Near(A.Z,C.Z))return Fail(TEXT("clear route"));
        }
        if(FVector::Dist2D(A,B)>.01)return Fail(TEXT("route around columns"));
    }
    Report+=TEXT("PASS delve ground, sweeps, contacts, sliding and 243 routes\n");
    return CryptLayout::Verify(Report);
}
}

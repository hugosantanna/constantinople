#include "ValleyDead.h"
#include "Passers.h"
#include "ProceduralMeshComponent.h"
#include "UpperLykos.h"
#include "Yard.h"

namespace RegiaValleyDead
{
using Vec=FVector;
using YardForge::FPoint;
using YardForge::FBench;
constexpr auto Cloth=YardForge::EFinish::Cloth;
constexpr double Degree=UE_DOUBLE_PI/180.;
static double Ease(double T,double Start,double End)
{
    const double A=FMath::Clamp((T-Start)/(End-Start),0.,1.);
    return A*A*(3.-2.*A);
}

// Each bank has nine short tracks by the road, plus three groups between
// the occupied doorways. Leave room for a hand reaching across the road.
static Vec Track(int32 I,double Time,double Retreat)
{
    if(I>=36)
    {
        // Six wandering tracks in each pre-cleared 12 m bank circle.
        constexpr double East[]={-490.,-165.,195.,620.,115.,-580.};
        constexpr double South[]={-460.,-210.,-590.,130.,420.,380.};
        const int32 Gap=(I-36)/6,J=I%6;
        const double T=Time*(.38+.032*(I%7))+1.54*I;
        const double U=East[J]+174.*FMath::Sin(T),V=South[J]+42.*FMath::Cos(T);
        const double C=FMath::Cos(Gap*.69),S=FMath::Sin(Gap*.69);
        return {C*U-S*V,S*U+C*V,0.};
    }
    const int32 K=I%18;
    const double S=I<18?-1.:1.;
    const double T=Time*(.57+.047*(I%6))+2.43*I;
    const double Wave=FMath::Sin(T);
    if(K<9)
    {
        const double X=-2230.+410.*K+S*31.;
        return {X+131.*Wave+164.*Retreat,S*(467.+7.*FMath::Cos(T)),0.};
    }
    constexpr double Gaps[]={-2180.,-535.,1260.};
    const int32 Gap=(K-9)/3;
    const double X=Gaps[Gap]+(Gap==0?122.:184.)*Wave;
    return {X+141.*Retreat,S*(705.+K%3*286.+49.*FMath::Cos(T)),0.};
}
}

FVector FCryptProcession::Centre()
{
    return FUpperLykos::Anchor();
}

FVector FCryptProcession::Lookout()
{
    FVector Eye=Centre()-FVector(2000.,0.,0.);
    Eye.Z=FUpperLykos::Floor(Eye.X,Eye.Y)+164.;
    return Eye;
}

void FCryptProcession::Travel(int32 I,float Dt,bool Returning)
{
    using namespace RegiaValleyDead;
    auto& W=Walkers[I];
    const int32 K=I%18;
    const bool Bank=I>=36;
    const bool Column=!Bank&&K>=6&&K<=8;
    const bool Corner=!Bank&&K>=15;
    const double S=I<18?-1.:1.;
    const Vec Site=Centre();
    const Vec Start=Bank?FUpperLykos::Pocket((I-36)/6):Site;
    const Vec Home=Site+Vec(1700.,0.,0.)-Start;
    // The leading pair comes up at the west corners. The call reaches the
    // rest of the lane, then the opposite bank. Dawn reverses that order.
    const double Delay=Bank?.46+.000009*Home.Size2D()+.012*(I%6):
        (K<9?.192+.038*(8-K):.25+.077*(2-(K-9)/3)+.021*(K%3))+(I>=18?.015:0.);
    const double Emergence=FMath::Clamp((Dark-Delay)/.22,0.,1.);
    const double Retreat=Returning?1.-Ease(Dark,.35,.97):0.;
    Vec Offset=Track(I,Clock,Column||Corner?0.:Retreat);
    if(Bank)Offset+=Home.GetSafeNormal2D()*(156.*Retreat);
    if(Column||Corner)
    {
        const Vec Exit=Column?Vec(1590.-265.*(8-K),S*467.,0.):Vec(1560.,S*(643.+184.*(K-15)),0.);
        Offset=FMath::Lerp(Exit,Offset,Ease(Dark,.43,.95));
    }
    Vec At=Start+Offset;
    if(W.Visible&&Dt>0.f)
    {
        // Smooth the district sky's discrete twilight updates without
        // accelerating an individual stride when the visitor skips time.
        const Vec Delta(At.X-W.Feet.X,At.Y-W.Feet.Y,0.);
        const double Gain=Column||Corner?FMath::Min(1.,8.*Dt):1.;
        At=W.Feet+(Delta*Gain).GetClampedToMaxSize(174.*Dt);
    }
    // The first short stretch of the rise comes out of the bank. On the
    // return the crouch finishes before the last silhouette slips below it.
    At.Z=FUpperLykos::Floor(At.X,At.Y)-112.*(1.-Ease(Emergence,0.,.24));
    W.Rise=float(Ease(Emergence,.18,1.));
    const bool WasVisible=W.Visible;
    W.Visible=Emergence>.01;
    if(!W.Visible)return;
    ++Active;
    const Vec Tangent=Track(I,Clock+.05,Retreat)-Track(I,Clock-.05,Retreat);
    Vec Facing=FMath::Lerp(Tangent.GetSafeNormal(),Home.GetSafeNormal2D(),Ease(Retreat,.03,.42));
    if(Column||Corner)
    {
        const Vec Out=Column?Vec(-1.,0.,0.):Vec(-.7,.7*S,0.);
        Facing=FMath::Lerp(Returning?Out*(-1.):Out,Facing,Ease(Dark,.75,.98));
    }
    const float Goal=float(FMath::Atan2(Facing.Y,Facing.X)/Degree);
    if(!WasVisible)W.Yaw=Goal;
    else W.Yaw+=FMath::Clamp(FMath::FindDeltaAngleDegrees(W.Yaw,Goal),-127.f*Dt,127.f*Dt);
    const Vec Velocity=WasVisible&&Dt>0.f?(At-W.Feet)/Dt:Vec::ZeroVector;
    const Vec Forward(FMath::Cos(W.Yaw*Degree),FMath::Sin(W.Yaw*Degree),0.);
    W.Speed=float(Velocity.Size2D());
    W.Forward=float(Vec::DotProduct(Velocity,Forward));
    W.Side=float(Vec::DotProduct(Velocity,Vec(-Forward.Y,Forward.X,0.)));
    W.Stride=FMath::Fmod(W.Stride+W.Speed*Dt*float(YardForge::Tau/96.),float(YardForge::Tau));
    W.Feet=At;
}

int32 FCryptProcession::ClosestIndex(const FVector& At) const
{
    int32 Best=INDEX_NONE;
    double Range=1.e9;
    for(int32 I=0;I<Count;++I)
    {
        if(!Walkers[I].Visible)continue;
        const double D=FVector::Dist2D(Walkers[I].Feet,At);
        if(D<Range){Range=D;Best=I;}
    }
    return Best;
}

double FCryptProcession::Nearest(const FVector& At) const
{
    const int32 I=ClosestIndex(At);
    return I==INDEX_NONE?1.e9:FVector::Dist2D(Walkers[I].Feet,At);
}

FVector FCryptProcession::Closest(const FVector& At) const
{
    const int32 I=ClosestIndex(At);
    return I==INDEX_NONE?At:Walkers[I].Feet;
}

int32 FCryptProcession::DetailedCount() const
{
    int32 N=0;
    for(const auto& Slot:Close)if(Slot.Index!=INDEX_NONE)++N;
    return N;
}

void FCryptProcession::Release()
{
    for(auto& Slot:Close)
    {
        Slot.Rig.Release();
        Slot.Sockets.Reset();
        Slot.Index=INDEX_NONE;
    }
    if(auto* Mesh=Group.Get())Mesh->DestroyComponent();
    Group.Reset();Owner.Reset();
    for(auto& W:Walkers)W=FWalker();
    Clock=Dark=NextBatch=NextRig=0.f;
    Active=0;
}

void FCryptProcession::Tick(APassers& Cast,const FVector& Eye,float Dt,float SkyDusk,bool LateNight,int32 Step)
{
    // The walk is on the south bank. The most distant groups must remain
    // visible from across the stream and on a low flight over either bank.
    const bool Eligible=Step<7&&FVector::DistSquared(Eye,Centre())<FMath::Square(44000.);
    if(Owner.Get()!=&Cast||!Eligible)
    {
        if(Owner.IsValid()||Active)Release();
        if(!Eligible)return;
    }
    Dt=FMath::Clamp(Dt,0.f,.1f);
    const float Target=FMath::Clamp(SkyDusk,0.f,1.f);
    // Match the closed houses when a flight or a walk starts after dusk.
    if(!Owner.IsValid()&&Dark==0.f&&Target>=.65f)Dark=Target;
    const bool Returning=Target<Dark||(LateNight&&Target<.995f);
    Dark=FMath::FInterpConstantTo(Dark,Target,Dt,Returning?.22f:.32f);
    if(Dark<=.19f)
    {
        if(Owner.IsValid())Release();
        return;
    }
    Owner=&Cast;
    Clock+=Dt;
    Active=0;
    int32 Order[Limit]={INDEX_NONE,INDEX_NONE,INDEX_NONE};
    double Scores[Limit]={1.e9,1.e9,1.e9};
    double NearestEye=1.e9;
    for(int32 I=0;I<Count;++I)
    {
        Travel(I,Dt,Returning);
        const auto& W=Walkers[I];
        if(!W.Visible)continue;
        const double Distance=FVector::Dist(W.Feet,Eye);
        NearestEye=FMath::Min(NearestEye,Distance);
        if(Distance>(W.Full?1260.:1000.))continue;
        // Favour residents of the close pool on a grazing pass. A camera
        // between two groups should not rebuild the same rig every frame.
        const double Score=Distance-(W.Full?144.:0.);
        for(int32 K=0;K<Limit;++K)if(Score<Scores[K])
        {
            for(int32 J=Limit-1;J>K;--J){Order[J]=Order[J-1];Scores[J]=Scores[J-1];}
            Order[K]=I;Scores[K]=Score;break;
        }
    }
    for(auto& Slot:Close)
    {
        if(Slot.Index==INDEX_NONE)continue;
        bool Keep=false;
        for(int32 I:Order)if(I==Slot.Index)Keep=true;
        if(!Keep)
        {
            Walkers[Slot.Index].Full=false;
            Slot.Rig.Release();
            Slot.Index=INDEX_NONE;
            NextBatch=Clock;
        }
    }
    for(auto& Slot:Close)
    {
        if(Slot.Index==INDEX_NONE&&Clock>=NextRig)
        {
            for(int32 I:Order)if(I!=INDEX_NONE&&!Walkers[I].Full)
            {
                Slot.Index=I;Walkers[I].Full=true;
                NextBatch=Clock;NextRig=Clock+.125f;
                break;
            }
        }
        if(Slot.Index==INDEX_NONE)continue;
        const auto& W=Walkers[Slot.Index];
        const int32 K=Slot.Index%3;
        FYardFighter F;
        F.ChapterSkin=K==0?"cryptdead":K==1?"cryptdead1":"cryptdead2";
        F.Feet=W.Feet;F.Yaw=W.Yaw;F.Clock=Clock+Slot.Index*.791f;
        F.Speed=W.Speed;F.Forward=W.Forward;F.Strafe=W.Side;
        F.HP=F.Stats.HP;F.LastHurt=-10.f;
        if(W.Rise<1.f){F.Action.Kind="rise";F.Action.Progress=W.Rise;}
        Slot.Rig.Update(Cast,F.ChapterSkin,F,FVector::Dist(Eye,W.Feet),Dt,Slot.Sockets);
    }
    if(Clock>=NextBatch)
    {
        Distant(Cast);
        NextBatch=Clock+1.f/(DetailedCount()?15.f:NearestEye<4000.?10.f:NearestEye<9000.?8.f:5.f);
    }
}

namespace RegiaValleyDead
{
// The first pass supplies the triangle indices, UVs and dyes. All later
// passes change just the positions and normals of the same closed rings.
struct FAnimatedCloth
{
    FBench& Bench;
    bool First;
    int32 Cursor=0;

    template<class TSample>
    void Ring(int32 Rows,int32 N,TSample Sample)
    {
        if(First){Bench.Grid(Cloth,Rows,N,true,Sample);return;}
        auto& Section=Bench.Sections[int32(Cloth)];
        auto& P=Section.Points;
        const int32 Step=N+1;
        for(int32 I=0;I<Rows;++I)
        {
            const int32 Row=Cursor+I*Step;
            for(int32 J=0;J<N;++J)P[Row+J]=Sample(I,J).At;
            P[Row+N]=P[Row];
        }
        for(int32 I=0;I<Rows;++I)
        {
            const int32 Row=Cursor+I*Step;
            for(int32 J=0;J<N;++J)
            {
                const int32 A=Row+J;
                const Vec Across=P[A+1]-P[J?A-1:Row+N-1];
                const Vec Along=P[I+1==Rows?A:A+Step]-P[I?A-Step:A];
                Section.Normals[A]=Vec::CrossProduct(Across,Along).GetSafeNormal(1.e-12,Vec::UpVector);
            }
            Section.Normals[Row+N]=Section.Normals[Row];
        }
        Cursor+=Rows*Step;
    }
};

struct FProfile
{
    int32 Count;
    double C[12]{},S[12]{};
    explicit FProfile(int32 N):Count(N)
    {
        for(int32 J=0;J<N;++J)
        {
            const double T=YardForge::Tau*J/N;
            C[J]=FMath::Cos(T);S[J]=FMath::Sin(T);
        }
    }
};
static const FProfile LimbRing(5),BankRing(8),ApronRing(12);

// Far figures have a continuous sackcloth silhouette and articulated limbs.
// Reuse one set of triangles for all 108 positions and one material slot.
// A promoted or buried figure has zero area until it rejoins this batch.
static void Figure(FAnimatedCloth& B,const Vec& Origin,double Yaw,double Rise,double Pace,double Stride,
                   double Time,int32 K,bool Visible,bool Apron)
{
    const double A=Yaw*Degree;
    const Vec X(FMath::Cos(A),FMath::Sin(A),0.),Y(-X.Y,X.X,0.),Z(0.,0.,1.);
    const double Stand=Ease(Rise,.23,.83);
    const double Walk=Stand*Ease(Pace,0.,65.);
    const double Step=FMath::Sin(Stride)*Walk,Load=FMath::Cos(Stride)*Walk;
    const double Drift=FMath::Sin(1.73*(Time+K*2.49))*Stand;
    const Vec Hip=FMath::Lerp(Vec(-21.,0.,39.),Vec(-4.,3.8*Load,86.+Drift-5.*Walk),Stand);
    const double Lean=Degree*FMath::Lerp(61.,17.+3.8*Walk+2.2*Step+1.7*Drift,Stand);
    const Vec Up(FMath::Sin(Lean),0.,FMath::Cos(Lean));
    const Vec Ahead(Up.Z,0.,-Up.X);
    const Vec Head=Hip+Up*72.+Ahead*5.;
    constexpr uint32 Flax[]={0xc9b698,0xb19b77,0xbcb49e};
    constexpr uint32 Flesh[]={0x94866a,0x786f55,0x9c8e76};
    constexpr uint32 Hair[]={0x3a352e,0x635c50,0x292627};
    constexpr uint32 Soil=0x534433,Clasp=0x805532;
    auto Point=[&](Vec P,uint32 Dye,double Value=1.)->FPoint
    {
        return {Visible?Origin+X*P.X+Y*P.Y+Z*P.Z:Vec::ZeroVector,Dye,Value};
    };
    // Horizontal cuts of the shroud gather over the knees when crouching.
    const Vec Hem=Hip+FMath::Lerp(Vec(33.,0.,-14.),Vec(11.,0.,-43.),Stand);
    const Vec Body[]={Hem,Hem+Z*7.,Hip,Hip+Up*6.,Hip+Up*9.,Hip+Up*12.,Hip+Up*37.,
                      Hip+Up*54.,Hip+Up*59.,Head};
    const auto& Rim=Apron?ApronRing:BankRing;
    B.Ring(10,Rim.Count,[&](int32 Row,int32 J)->FPoint
    {
        constexpr double R[]={21.,21.,15.,15.,15.,14.,14.,13.,8.,6.};
        constexpr double W[]={25.,25.,19.,19.,19.,17.,19.,22.,12.,5.};
        const uint32 Colour=Row==0?0x867055:Row==3||Row==4?Clasp:Row==9?Flesh[K]:
            Row>=6&&J==0?0x8a5036:Flax[K];
        const double Fringe=Row==0?3.3*FMath::Sin(J*3.8+K):0.;
        return Point(Body[Row]+Vec(R[Row]*Rim.C[J],W[Row]*Rim.S[J],Fringe),
                     Colour,J%2?.84:1.12);
    });
    // The sockets, projecting bridge and broken hairline still read when
    // the closer three rigs have already been claimed by other walkers.
    const FQuat Gaze(Vec(0.,1.,0.),Degree*(83.-76.*Ease(Rise,.03,.31)));
    B.Ring(9,Rim.Count,[&](int32 Row,int32 J)->FPoint
    {
        constexpr double H[]={-10.,-7.,-5.,-2.,1.,3.,7.,11.,13.};
        constexpr double R[]={2.4,7.,8.,9.1,9.4,10.4,10.5,8.,.4};
        constexpr double D[]={5.,1.,.5,.3,-.6,-.4,-1.,-1.6,-1.};
        const bool Eye=Row==4&&(J==1||J==Rim.Count-1);
        const double Nose=J==0&&Row==3?3.3:0.;
        const Vec P(D[Row]+R[Row]*Rim.C[J]+Nose,.81*R[Row]*Rim.S[J],H[Row]);
        const uint32 Dye=Eye||(!J&&Row==2)?0x312725:Row>6||Rim.C[J]<-.3?Hair[K]:Flesh[K];
        return Point(Head+Gaze.RotateVector(P),Dye);
    });
    auto Limb=[&](Vec Start,Vec End,double Top,double Base,uint32 Upper,uint32 Lower)
    {
        const Vec Ray=End-Start;
        const Vec Direction=Ray.GetSafeNormal();
        const Vec U=Vec::CrossProduct(Vec(0.,1.,0.),Ray).GetSafeNormal();
        const Vec V=Vec::CrossProduct(Ray,U).GetSafeNormal();
        B.Ring(4,LimbRing.Count,[&](int32 Row,int32 J)->FPoint
        {
            const double R=Row==0?.11*Top:Row==1?Top:Row==2?Base:.12*Base;
            const Vec P=Row==0?Start-Direction*(Top*.73):Row==1?Start:
                Row==2?End:End+Direction*(Base*.58);
            return Point(P+(U*LimbRing.C[J]+V*LimbRing.S[J])*R,Row<2?Upper:Lower);
        });
    };
    for(double S:{-1.,1.})
    {
        const bool Lead=K==1?S<0.:S>0.;
        const Vec Shoe(-S*(11.5-10.5*Walk)-S*Step*25.,S*13.,8.+7.*FMath::Max(0.,-Load*S));
        const Vec Knee=FMath::Lerp(Vec(19.,S*14.,34.),Vec(13.-S*Step*12.,S*13.,45.),Stand);
        const Vec Shoulder=Hip+Up*54.+Vec(0.,S*19.,0.);
        const Vec Elbow=Shoulder+Vec((Lead?10.:0.)+8.*S*Step,S*12.,-27.);
        const Vec Hand=FMath::Lerp(Vec(32.,S*28.,7.),
            Shoulder+Vec((Lead?47.:19.)+11.*S*Step+8.*Walk,S*9.,Lead?-47.:-67.),Stand);
        Limb(Hip+Vec(0.,S*9.,0.),Knee,7.4,7.1,Flax[K],Soil);
        Limb(Knee,Shoe,7.7,4.8,Soil,0x947e5e);
        Limb(Shoe-Vec(4.,0.,3.4),Shoe+Vec(17.,0.,3.4),4.5,4.4,Soil,Soil);
        Limb(Shoulder,Elbow,8.8,7.2,Flax[K],Soil);
        const Vec Wrist=FMath::Lerp(Elbow,Hand,.76);
        Limb(Elbow,Wrist,4.6,3.3,Flax[K],0x957f61);
        Limb(Wrist,Hand-Vec(1.,0.,1.),3.6,2.5,Flesh[K],Flesh[K]);
    }
}
}

void FCryptProcession::Distant(APassers& Cast)
{
    using namespace RegiaValleyDead;
    auto& Section=Batch.Sections[int32(Cloth)];
    FAnimatedCloth Shape{Batch,Section.Points.IsEmpty()};
    const FVector Origin=Centre();
    for(int32 I=0;I<Count;++I)
    {
        const auto& W=Walkers[I];
        Figure(Shape,W.Feet-Origin,W.Yaw,W.Rise,W.Speed,W.Stride,Clock+I*.791,I%3,W.Visible&&!W.Full,I<36);
    }
    TArray<FProcMeshTangent> Tangents;
    if(auto* Mesh=Group.Get())
    {
        Mesh->UpdateMeshSection_LinearColor(0,Section.Points,Section.Normals,{},{},Tangents,false);
        return;
    }
    auto* Crowd=NewObject<UProceduralMeshComponent>(&Cast);
    Crowd->SetMobility(EComponentMobility::Movable);
    Crowd->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Crowd->SetCanEverAffectNavigation(false);
    Crowd->SetGenerateOverlapEvents(false);
    Crowd->SetCastShadow(false);
    Crowd->SetWorldLocation(Origin);
    Crowd->RegisterComponent();
    Batch.Apply(*Crowd);
    Group=Crowd;
}

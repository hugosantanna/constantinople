#include "DelveSweep.h"
#include "DelveGround.h"
#include "DelveView.h"
#include "YardArms.h"
#include "YardForge.h"

namespace RegiaDelveSweep
{
constexpr int32 MaxSpans=36;
constexpr int32 FlameSpans=6;
constexpr double FlameLife=.108;
struct FWeaponEdge
{
    FVector End,Shoulder,Heel;
    double Speed=0.;
};

// Match the metal, not a cone drawn around the fighter. The axe socket is
// already 19 cm out from the shaft. The mace socket is inside its head.
// The leading side is chosen once per cut, including through a rebound.
static FWeaponEdge Shape(FName Id,FVector Root,FVector Tip,FVector Y,int32 Side)
{
    if(Id=="axe")
    {
        const auto Z=(Tip-Root-Y*19.).GetSafeNormal();
        return {Tip-Y*1.9+Z*8.3,Tip+Y*.399-Z*2.5,Tip-Y*1.9-Z*13.3};
    }
    const FVector Z=(Tip-Root).GetSafeNormal();
    if(Id=="mace")
    {
        const double A=(Side-1)*2.*UE_DOUBLE_PI/7.;
        const auto Fin=Y*FMath::Cos(A)+FVector::CrossProduct(Y,Z)*FMath::Sin(A);
        return {Tip+Z*9.6,Tip+Fin*7.4+Z*1.9,Tip+Fin*4.4-Z*6.9};
    }
    Y*=double(Side);
    if(Id=="spear")return {Tip,Tip-Z*13.1+Y*2.3,Tip-Z*29.4+Y*4.2};
    if(Id=="staff")return {Tip,Tip-Z*5.13+Y*2.24,Tip-Z*16.34+Y*1.71};
    if(Id=="froststaff")return {Tip,Tip-Z*9.43+Y*4.34,Tip-Z*21.91+Y*4.39};
    const double W=Id=="longsword"?2.9:Id=="emberblade"?3.6:2.7;
    return {Tip,FMath::Lerp(Root,Tip,.825)+Y*(W*.616),FMath::Lerp(Root,Tip,.61)+Y*(W*.799)};
}

// Hermite slopes bounded by the shorter neighbouring chord. A change of
// direction shortens the tangent, so a guard stays a stop instead of a loop.
static FVector Slope(FVector A,FVector B)
{
    const double L=A.Size(),R=B.Size();
    if(L<.001||R<.001||FVector::DotProduct(A,B)<=0.)return FVector::ZeroVector;
    return (A/L+B/R)*(.5*FMath::Min(L,R));
}

static FVector Curve(FVector P,FVector A,FVector B,FVector Q,double T)
{
    const FVector D=B-A;
    const FVector L=P==A?D:Slope(A-P,D),R=Q==B?D:Slope(D,Q-B);
    return A+D*T+((L-D)*(1.-T)-(R-D)*T)*(T*(1.-T));
}

struct FSlice
{
    FVector Tip,Heel,Outer,Across,Middle,Inner,Seam;
};

// An enchanted cut can ignite a body just beyond the steel.
// Peel a tapered flame off the swept edge towards the confirmed spark.
// Its root burns away first. Nothing follows the recovering hand.
static void Kindle(FVector Centre,FVector Source,FVector Along,FVector Target,double Age,
                   bool Full,FDelveSweep::FEmit Emit,int32 Layout=0)
{
    const auto Gap=Target-Source;
    const double Length=Gap.Size();
    if(Age<0.||Age>=FlameLife||Length<22.||Length>110.||Along.IsNearlyZero()||
       !DelveGround::Clear(Centre,Source,Target,5.f,Layout))return;
    const auto D=Gap/Length;
    const auto Curl=(Along-D*(Along|D)).GetSafeNormal();
    const auto Across=FVector::CrossProduct(D,Curl);
    if(Across.IsNearlyZero())return;
    const double Spent=Age/FlameLife;
    const double Fade=1.-Spent*Spent;
    const double Tail=FMath::SmoothStep(.07,1.,Spent);
    const auto Bend=Curl*(Length*(.33-.11*Spent))+FVector::UpVector*(Length*.14);
    const double Scale=FMath::Clamp(Length/59.,.63,1.23);
    FVector Line[FlameSpans+1],Rim[FlameSpans+1],Core[FlameSpans+1];
    for(int32 I=0;I<=FlameSpans;++I)
    {
        const double U=double(I)/FlameSpans;
        const double T=Tail+(1.-Tail)*U;
        Line[I]=Source+Gap*T+Bend*(4.*T*(1.-T));
        const double Open=Fade*(.06+4.*U*(1.-U))*Scale;
        Rim[I]=(Curl+Across*.42)*((19.-7.*U)*Open);
        Core[I]=(Curl+Across*.42)*(Open*(Full?3.2:1.06));
        if(!I)continue;
        if(!DelveGround::Clear(Centre,Line[I-1],Line[I],6.f,Layout))return;
        if(Full&&(!DelveGround::Clear(Centre,Line[I],Line[I]-Rim[I],3.f,Layout)||
           !DelveGround::Clear(Centre,Line[I-1]-Rim[I-1],Line[I]-Rim[I],3.f,Layout)))return;
    }
    for(int32 I=1;I<=FlameSpans;++I)
    {
        const auto& A=Line[I-1];
        const auto& B=Line[I];
        Emit(FDelveSweep::Edge,A-Core[I-1],B-Core[I],B+Core[I],A+Core[I-1]);
        if(!Full)continue;
        Emit(FDelveSweep::Glass,A,B,B-Rim[I],A-Rim[I-1]);
        // A cooler trailing lip and a crossing white core keep their
        // shape when the edge turns almost parallel to the camera.
        Emit(FDelveSweep::Ember,A-Rim[I-1]*.56,B-Rim[I]*.56,B-Rim[I]*.33,A-Rim[I-1]*.33);
        const auto L=Across*(.63*Core[I-1].Size()),R=Across*(.63*Core[I].Size());
        Emit(FDelveSweep::Silver,A-L,B-R,B+R,A+L);
    }
}
}

void FDelveSweep::Draw(const FDelveView& V,const FYardFighter& Hero,int32 Strength,FEmit Emit)
{
    if(!V.Game||!V.Game->Arms||Strength<=0)
    {
        Poses.Reset();
        return;
    }
    const auto& Arms=*V.Game->Arms;
    const auto Root=Arms.Socket(0,"haft");
    Paint(V,Hero,Strength,{Root,Arms.Socket(0,"tip"),Arms.Socket(0,"blade_y")-Root,Hero.Feet,V.Clock},Emit);
}

void FDelveSweep::Paint(const FDelveView& V,const FYardFighter& Hero,int32 Strength,const FPose& Now,FEmit Emit)
{
    using namespace RegiaDelveSweep;
    const auto& A=Hero.Action;
    const FName Id=Hero.Weapon();
    const bool Full=Strength>=2,Heavy=A.Kind=="heavy";
    // The last contact changes phase on the same step. Let that blade
    // spend its remaining arc under the offer or victory panel.
    const bool LastBlow=A.Fired&&V.Footwork.LeadPulse!=INDEX_NONE&&
        (V.Phase==EDelvePhase::Offer||V.Phase==EDelvePhase::Won);
    if(Strength<=0||(!LastBlow&&V.Phase!=EDelvePhase::Fight)||Hero.HP<=0.f||(!Heavy&&A.Kind!="light")||
       A.Contact<=0.f||YardForge::Launcher(Id)||YardForge::Length(Id)<18.||
       Now.Root.ContainsNaN()||Now.Tip.ContainsNaN()||Now.Y.ContainsNaN()||Now.Feet.ContainsNaN()||
       FMath::Abs(Now.Y.Size()-30.)>.5||FVector::DistSquared(Now.Feet,Now.Root)>280.*280.||
       !DelveGround::Clear(V.Centre,Now.Feet,Now.Root,2.f,V.Room.Layout))
    {
        Poses.Reset();
        return;
    }
    const float Life=Full?(Heavy?.258f:.211f):.125f;
    const float Begin=V.Clock-A.Elapsed;
    const float Lead=FMath::Min(Heavy?.29f:.235f,A.Contact*.78f);
    const float Follow=FMath::Min(Heavy?.2f:.155f,(A.Duration-A.Contact)*.48f);
    const auto Y=Now.Y.GetSafeNormal();
    const auto Shaft=Now.Tip-Now.Root-(Id=="axe"?Y*19.:FVector::ZeroVector);
    if(FMath::Abs(Shaft.Size()-YardForge::Length(Id))>1.||FMath::Abs(Shaft|Y)>1.||
       A.Elapsed<A.Contact-Lead||A.Elapsed>A.Contact+Follow+Life)
    {
        Poses.Reset();
        return;
    }
    if(!Poses.IsEmpty())
    {
        const auto& Last=Poses.Last();
        const double Dt=V.Clock-Last.Time;
        // A quick turn can legitimately carry the tip over a metre in one
        // rendered frame. Detect a teleport at the feet and hand instead.
        if(Id!=Weapon||FMath::Abs(Start-Begin)>.002f||Dt<0.||(A.Elapsed<=A.Contact+Follow&&Dt>.095)||
           FVector::Distance(Last.Feet,Now.Feet)>14.+Dt*1050.||
           FVector::Distance(Last.Root,Now.Root)>42.+Dt*1600.)Poses.Reset();
    }
    if(Poses.IsEmpty())
    {
        Leading=0;
        Flame={};
        Weapon=Id;
        Start=Begin;
    }
    if(A.Elapsed<=A.Contact+Follow&&(Poses.IsEmpty()||Now.Time>Poses.Last().Time))
    {
        if(!Leading&&!Poses.IsEmpty())
        {
            const auto Delta=Now.Tip-Poses[0].Tip;
            if(Delta.SizeSquared()>4.)
            {
                Leading=(Delta|Y)>=0.?1:-1;
                if(Id=="mace")
                {
                    const auto X=FVector::CrossProduct(Y,Shaft.GetSafeNormal());
                    const double Angle=FMath::Atan2(Delta|X,Delta|Y);
                    Leading=1+(7+int32(FMath::RoundToInt(Angle*7./(2.*UE_DOUBLE_PI))))%7;
                }
            }
        }
        const int32 N=Poses.Num();
        // Retain the newest endpoint at high display rates, and one old
        // sample for the exact tail crossing instead of dropping a whole rib.
        if(N>1&&Poses.Last().Time-Poses[N-2].Time<.0115f)Poses.Pop(EAllowShrinking::No);
        if(Poses.Num()>=26)Poses.RemoveAt(0,1,EAllowShrinking::No);
        Poses.Add(Now);
    }
    const float Tail=V.Clock-Life;
    while(Poses.Num()>1&&Poses[1].Time<=Tail)Poses.RemoveAt(0,1,EAllowShrinking::No);
    const int32 Last=Poses.Num()-1;
    if(!Leading||Last<1||Poses[Last].Time<=Tail)return;

    // A miss retains its natural sweep. Only a resolved melee contact can
    // briefly brighten the sampled edge. Clash already owns the hit sparks.
    double Burst=0.,Hit=-1.;
    const FDelvePulse* Fire=nullptr;
    bool FindRoot=false;
    if((Full||Id=="emberblade")&&A.Fired)for(int32 I=V.Pulses.Num()-1;I>=0;--I)
    {
        const auto& P=V.Pulses[I];
        const double Age=V.Clock-P.Time;
        if(Age>.118||P.Time<Begin)break;
        if(Age<0.||P.Serial!=V.Footwork.LeadPulse||P.Actor!=0||P.Target<=0||
           (P.Kind!="hit"&&P.Kind!="crit"&&P.Kind!="guard"))continue;
        Hit=P.Time;
        if(Full)Burst=FMath::Square(1.-Age/.118);
        if(Id=="emberblade"&&Age<FlameLife&&P.Type=="fire"&&P.Kind!="guard"&&
           !P.BrokeGuard&&!P.SecondaryMelee&&P.CatchPoint.IsSet()&&!P.CatchPoint.GetValue().ContainsNaN())
        {
            if(Flame.Serial!=P.Serial)
            {
                // Decide once. An ordinary hit must not grow a flame
                // after the hand has passed through the target.
                Flame={};
                Flame.Serial=P.Serial;
                const auto Mark=P.CatchPoint.GetValue();
                const auto Steel=FMath::ClosestPointOnSegment(Mark,Now.Root,Now.Tip);
                FindRoot=Flame.Glancing=Age<.052&&FVector::DistSquared(Mark,Steel)>24.*24.;
            }
            if(Flame.Glancing)Fire=&P;
        }
        break;
    }

    FWeaponEdge EdgeAt[26];
    double Dist[26]{};
    for(int32 I=0;I<=Last;++I)
    {
        const auto& P=Poses[I];
        auto& E=EdgeAt[I];
        E=Shape(Id,P.Root,P.Tip,P.Y.GetSafeNormal(),Leading);
        if(!I)continue;
        const auto& Old=EdgeAt[I-1];
        const double Travel=FVector::Distance(Old.End,E.End);
        Dist[I]=Dist[I-1]+Travel;
        const double Speed=FMath::SmoothStep(50.,820.,Travel/FMath::Max(.001,double(P.Time-Poses[I-1].Time)));
        E.Speed=Speed;
        EdgeAt[I-1].Speed=I==1?Speed:.5*(Old.Speed+Speed);
    }
    if(Dist[Last]<2.)return;
    const int32 Budget=MaxSpans-(Fire?FlameSpans:0);
    const int32 Extra=FMath::Clamp(int32(FMath::CeilToInt(Dist[Last]/8.))-Last,0,Budget-Last);
    double Nearest=110.*110.;
    const double Gain=FMath::SmoothStep(2.,30.,Dist[Last])*(Heavy?1.12:1.)*(Full?1.:.56);
    FSlice Prev{};
    bool Joined=false;
    int32 Spent=0;
    for(int32 I=1;I<=Last;++I)
    {
        const auto& L=EdgeAt[I-1];
        const auto& R=EdgeAt[I];
        const auto& P=EdgeAt[FMath::Max(0,I-2)];
        const auto& Q=EdgeAt[FMath::Min(Last,I+1)];
        const auto& From=Poses[I-1];
        const auto& To=Poses[I];
        const int32 Used=int32(FMath::RoundToInt(Extra*Dist[I]/Dist[Last]));
        const int32 Steps=1+Used-Spent;
        Spent=Used;
        const double First=FMath::Max(0.,double(Tail-From.Time)/(To.Time-From.Time));
        for(int32 J=I==1?0:1;J<=Steps;++J)
        {
            const double T=First+(1.-First)*J/Steps;
            const double At=From.Time+(To.Time-From.Time)*T;
            const double Age=FMath::Clamp((At-Tail)/Life,0.,1.);
            const double Speed=FMath::Lerp(L.Speed,R.Speed,T);
            const double Fade=FMath::SmoothStep(0.,.035,At-Poses[0].Time)*FMath::SmoothStep(0.,.93,Age);
            const double Pulse=Burst*(1.-FMath::SmoothStep(.0,.069,FMath::Abs(At-Hit)));
            const double Power=Gain*Fade*(.42+.58*Speed+.43*Pulse);
            FSlice S;
            S.Tip=Curve(P.End,L.End,R.End,Q.End,T);
            auto Mid=Curve(P.Shoulder,L.Shoulder,R.Shoulder,Q.Shoulder,T);
            auto Base=Curve(P.Heel,L.Heel,R.Heel,Q.Heel,T);
            // Sparse samples shorten the swing into a chord. Restore a
            // bounded amount of its radius, keeping both posed ends exact.
            const auto Grip=FMath::Lerp(From.Root,To.Root,T);
            const auto Radius=S.Tip-Grip;
            const double Reach=FMath::Lerp((L.End-From.Root).Size(),(R.End-To.Root).Size(),T);
            const auto Bow=Radius.GetSafeNormal()*FMath::Clamp(Reach-Radius.Size(),0.,11.);
            S.Tip+=Bow;Mid+=Bow*.84;Base+=Bow*.62;
            // A thrust can align the entire bevel with its path. Keep a
            // glint across the actual roll axis when the swept film vanishes.
            const auto D=(R.End-L.End).GetSafeNormal();
            auto U=Base-S.Tip;
            U-=D*(D|U);
            if(U.SizeSquared()<4.)
            {
                U=FMath::Lerp(From.Y,To.Y,T);
                U-=D*(D|U);
            }
            U=U.GetSafeNormal();
            auto N=FVector::CrossProduct(D,U).GetSafeNormal();
            if(Joined&&(Prev.Outer|U)<0.)U=-U;
            if(Joined&&(Prev.Across|N)<0.)N=-N;
            const double Open=FMath::Sqrt(Fade)*(.69+.31*Speed);
            S.Heel=FMath::Lerp(S.Tip,Base,Open);
            S.Middle=FMath::Lerp(S.Tip,Mid,Open);
            S.Outer=U*(2.5*Power);
            S.Across=(N+U*.63)*((1.05+.44*Pulse)*Power);
            S.Inner=U*((.82+.42*Pulse)*Power);
            S.Seam=S.Inner*.53;
            // The translucent leaf and every filament stop together at a
            // wall or column. Never connect disjoint samples across a pier.
            const bool Safe=DelveGround::Clear(V.Centre,Grip,S.Tip,5.f,V.Room.Layout)&&
                DelveGround::Clear(V.Centre,S.Tip,S.Heel,3.f,V.Room.Layout);
            if(Safe&&Joined&&(S.Tip-Prev.Tip).SizeSquared()>.008&&
               S.Outer.SizeSquared()+Prev.Outer.SizeSquared()>.0025&&
               DelveGround::Clear(V.Centre,Prev.Tip,S.Tip,5.f,V.Room.Layout)&&
               DelveGround::Clear(V.Centre,Prev.Heel,S.Heel,3.f,V.Room.Layout))
            {
                // Sample the visible curve. The closest bit of metal can
                // precede the resolved hit when another foe takes the lead.
                if(Fire&&FindRoot&&At>=Hit-.078)
                {
                    const auto Mark=Fire->CatchPoint.GetValue();
                    const auto Point=FMath::ClosestPointOnSegment(Mark,Prev.Tip,S.Tip);
                    const double Gap=FVector::DistSquared(Point,Mark);
                    if(Gap<Nearest)
                    {
                        Nearest=Gap;
                        Flame.Point=Point;
                        Flame.Along=(S.Tip-Prev.Tip).GetSafeNormal();
                    }
                }
                auto Band=[&](ELayer Ink,FVector A0,FVector B0,FVector W0,FVector& W1)
                {
                    // A near-stationary point can rotate farther than it
                    // travels on a rebound. Transport the preceding width
                    // if the two triangle normals would face opposite ways.
                    const auto Run=B0-A0;
                    const auto Twist=FVector::CrossProduct(W0,W1);
                    const auto Left=FVector::CrossProduct(Run,W1)+Twist;
                    const auto Right=FVector::CrossProduct(Run,W0)-Twist;
                    if((Left|Right)<0.)W1=W0.GetSafeNormal()*W1.Size();
                    Emit(Ink,A0-W0,B0-W1,B0+W1,A0+W0);
                };
                Band(Edge,Prev.Tip,S.Tip,Prev.Outer,S.Outer);
                Band(Full?Silver:Edge,Prev.Tip,S.Tip,Prev.Across,S.Across);
                if(Full)
                {
                    Emit(Glass,Prev.Tip,S.Tip,S.Heel,Prev.Heel);
                    Band(Wire,Prev.Middle,S.Middle,Prev.Inner,S.Inner);
                    Band(Edge,Prev.Heel,S.Heel,Prev.Seam,S.Seam);
                }
            }
            Joined=Safe;
            Prev=S;
        }
    }
    if(Fire&&!Flame.Along.IsNearlyZero())
        Kindle(V.Centre,Flame.Point,Flame.Along,Fire->CatchPoint.GetValue(),V.Clock-Hit,Full,Emit,V.Room.Layout);
}

// Follow the piece of metal that actually crossed the contact point. The
// hand and tip can move in opposite directions when the grip turns over.
FVector FDelveSweep::VelocityAt(const FVector& Contact)const
{
    if(Poses.Num()<2||Contact.ContainsNaN())return FVector::ZeroVector;
    const auto& Last=Poses.Last();
    int32 K=Poses.Num()-2;
    while(K>0&&Last.Time-Poses[K].Time<.016f)--K;
    const auto& Prior=Poses[K];
    const double Delta=Last.Time-Prior.Time;
    if(Delta<.001||Delta>.095)return FVector::ZeroVector;
    const auto Axis=Last.Tip-Last.Root;
    const double U=FMath::Clamp(((Contact-Last.Root)|Axis)/FMath::Max(1.,Axis.SizeSquared()),0.,1.);
    const auto End=Last.Root+Axis*U;
    if(FVector::DistSquared(Contact,End)>27.*27.)return FVector::ZeroVector;
    return (End-FMath::Lerp(Prior.Root,Prior.Tip,U))/Delta;
}

bool FDelveSweep::Verify(FString& Report)
{
    FDelveView V;
    V.Phase=EDelvePhase::Fight;
    FYardFighter H;
    H.HP=100;
    auto& A=H.Action;
    A.Kind="light";A.Contact=.24f;A.Duration=.64f;
    int32 Checks=0,Quads=0,Films=0;
    bool OK=true;
    double Width=0.;
    FVector End=FVector::ZeroVector;
    FVector Gold=FVector::ZeroVector;
    auto Check=[&](bool Good){++Checks;OK&=Good;};
    FDelveSweep S;
    auto Step=[&](float At,double Angle,int32 Level=2)
    {
        V.Clock=A.Elapsed=At;
        A.Fired=At>=A.Contact;
        const auto Root=H.Feet+FVector(20.,0.,118.);
        const FVector Z(FMath::Cos(Angle),FMath::Sin(Angle),0.),Y(-Z.Y,Z.X,0.);
        const auto Tip=Root+Z*YardForge::Length(H.Weapon())+(H.Weapon()=="axe"?Y*19.:FVector::ZeroVector);
        Quads=Films=0;Width=0.;Gold=FVector::ZeroVector;
        S.Paint(V,H,Level,{Root,Tip,Y*30.,H.Feet,At},[&](ELayer Ink,const FVector& P,
            const FVector& Q,const FVector& R,const FVector& U)
        {
            ++Quads;
            OK&=!P.ContainsNaN()&&!Q.ContainsNaN()&&!R.ContainsNaN()&&!U.ContainsNaN();
            if(Ink==Glass){++Films;End=Q;}
            if(Ink==Silver)Width=FVector::Distance(Q,R);
            if(Ink==Edge)Gold=(Q+R)*.5;
        });
        OK&=Quads<=5*RegiaDelveSweep::MaxSpans;
    };
    H.Gear.Add("weapon","sword");
    Step(.175f,-1.1);Check(!Quads);
    Step(.24f,.1);Check(Films>=10&&Quads==Films*5&&Width>0.);
    const auto Before=End;
    const auto Speed=S.VelocityAt(Before);
    Check(Speed.Size()>900.&&Speed.Y>0.&&FMath::Abs(Speed.Z)<.01);
    Check(S.VelocityAt(Before+FVector(0.,0.,75.)).SizeSquared()==0.);
    Check(S.VelocityAt(H.Feet+FVector(20.,0.,118.)).SizeSquared()<.01);
    const int32 Spans=Films;
    const double Plain=Width;
    Step(.24f,.7);Check(End.Equals(Before,.0001)&&Films==Spans);
    auto& Pulse=V.Pulses.AddDefaulted_GetRef();
    Pulse.Kind="hit";Pulse.Target=3;Pulse.Serial=V.Footwork.LeadPulse=16;Pulse.Time=.24f;
    Step(.24f,.1);Check(Width>Plain);
    V.Phase=EDelvePhase::Offer;Step(.24f,.1);Check(Width>Plain);
    V.Phase=EDelvePhase::Won;Step(.24f,.1);Check(Films==Spans);
    V.Phase=EDelvePhase::Fight;
    Step(.25f,.22,1);Check(Quads>0&&!Films&&Width==0.);
    Step(.26f,.3,0);Check(!Quads&&S.Poses.IsEmpty());
    for(FName Id:{FName("sword"),FName("longsword"),FName("axe"),FName("mace"),
                  FName("spear"),FName("staff"),FName("emberblade"),FName("froststaff")})
    {
        H.Gear.Add("weapon",Id);
        Step(.15f,-.9);Step(.20f,-.44);Step(.24f,.0);
        Check(Quads>0&&End.X>72.);
        H.Feet.X+=290.;Step(.27f,.48);Check(!Quads);
        H.Feet=FVector::ZeroVector;
    }
    Step(.3f,.7);Step(.34f,.92);
    A.Kind="dodge";Step(.35f,.8);Check(!Quads&&S.Poses.IsEmpty());
    Check(S.VelocityAt(Before).SizeSquared()==0.);
    H.Gear.Add("weapon","sword");
    A.Kind="heavy";
    for(int32 I=0;I<=120;++I)Step(.07f+I/480.f,-1.3+.021*I);
    Check(Films>0&&S.Poses.Num()<=26);
    Step(.38f,1.35);Step(.445f,1.42);Step(.51f,1.54);
    Check(Quads>0&&Width<Plain);
    Step(.63f,1.6);Check(!Quads);
    H.Feet=FVector(-154.,440.,0.);
    Step(.16f,-.23);Step(.21f,.11);Check(!Quads);
    H.Gear.Add("weapon","longbow");
    Step(.23f,0.);Check(!Quads&&S.Poses.IsEmpty());
    H.Feet=FVector::ZeroVector;
    H.Gear.Add("weapon","sword");
    Step(.18f,.1);Step(.245f,.4);Check(Films>0);
    V.Phase=EDelvePhase::Fallen;Step(.25f,.48);Check(!Quads&&S.Poses.IsEmpty());

    // The fire leaves one visible point on the old arc. Hold the same
    // frame, advance the arm, then watch it die without following the tip.
    V.Phase=EDelvePhase::Fight;
    H.Gear.Add("weapon","emberblade");
    const FVector Mark(164.,-62.,118.);
    Pulse.CatchPoint=Mark;
    Pulse.Type="fire";
    auto Ignite=[&](int32 Level=2)
    {
        Step(.18f,-1.,Level);Step(.21f,-.54,Level);Step(.24f,.05,Level);
        return Gold.Equals(Mark,.001);
    };
    Check(Ignite()&&S.Flame.Point.Y<-10.&&End.Equals(Mark,.001));
    const auto Seed=S.Flame.Point;
    const int32 Lit=Quads;
    Step(.24f,.7);Check(Gold.Equals(Mark,.001)&&S.Flame.Point==Seed&&Lit==Quads);
    Step(.28f,.92);Check(Gold.Equals(Mark,.001)&&S.Flame.Point==Seed);
    Step(.36f,1.3);Check(!Gold.Equals(Mark,.001));
    Check(Ignite(1)&&!Films&&Width==0.);
    Check(!Ignite(0)&&!Quads);
    Pulse.Kind="crit";Check(Ignite());
    Pulse.Kind="guard";Check(!Ignite());
    Pulse.Kind="hit";Pulse.BrokeGuard=true;Check(!Ignite());
    Pulse.BrokeGuard=false;Pulse.SecondaryMelee=true;Check(!Ignite());
    Pulse.SecondaryMelee=false;Pulse.Type="cut";Check(!Ignite());
    Pulse.Type="fire";++V.Footwork.LeadPulse;Check(!Ignite());
    V.Footwork.LeadPulse=Pulse.Serial;
    Pulse.CatchPoint=FVector(104.,4.,118.);
    Check(!Ignite()&&S.Flame.Along.IsNearlyZero());
    Step(.275f,1.12);Check(S.Flame.Along.IsNearlyZero());
    Pulse.CatchPoint=FVector(317.,-38.,118.);
    Check(!Ignite()&&S.Flame.Along.IsNearlyZero());
    Quads=0;
    RegiaDelveSweep::Kindle(V.Centre,FVector(-50.,365.,118.),FVector::RightVector,
        FVector(50.,365.,118.),0.,true,[&](ELayer,const FVector&,const FVector&,const FVector&,const FVector&){++Quads;});
    Check(!Quads);
    // The final sliver below the edge previously folded back across
    // itself. Test both triangles as the tail overtakes the bend.
    int32 Lips=0;
    bool Unfolded=true;
    RegiaDelveSweep::Kindle(V.Centre,FVector(106.49,9.41,118.),FVector(-.06646,.99779,0.),
        FVector(56.09,50.91,80.),.10722,true,[&](ELayer Ink,const FVector& P,const FVector& Q,
            const FVector& R,const FVector& U)
    {
        if(Ink==Ember)++Lips;
        const auto Left=FVector::CrossProduct(Q-P,R-P);
        const auto Right=FVector::CrossProduct(R-P,U-P);
        Unfolded&=(Left|Right)>=0.;
    });
    Check(Lips==RegiaDelveSweep::FlameSpans&&Unfolded);
    Report+=FString::Printf(TEXT("%s vault player sweep checks=%d\n"),OK?TEXT("PASS"):TEXT("FAILED"),Checks);
    return OK;
}

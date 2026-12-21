#include "DaphneTrail.h"

namespace DaphneTrail
{
// The first six positions correspond to EStop. Leave clear standing
// space beside each solid prop when placing the visitor.
enum ENode : int32
{
    Stair,Workshop,Winch,Watchers,Rack,Coffer,
    Hall,Corner,Gallery,HighEast,HighWest,Balcony,HighStep,LowStep,
    Crown,RestEast,RestWest,Foot,LeatherTurn,WinchTurn,Fork,
    RackTurn,CofferTurn,WatchTurn,Count
};
static const FVector At[]={
    {-200.,35290.,-76.},       // Stair
    {-2800.,34600.,-940.},     // Workshop
    {-4500.,35121.5,-940.},    // Winch
    {-6478.,34700.,-940.},     // Watchers
    {-4500.,35944.6,-940.},    // Rack
    {-5934.7,36290.,-940.},    // Coffer
    {976.,34200.,-76.},        // Hall
    {-200.,34200.,-76.},       // Corner
    {-200.,34991.,-76.},       // Gallery
    {-512.1,34394.,404.6},     // HighEast
    {-1834.,34394.,404.6},     // HighWest
    {-1834.,34991.,404.6},     // Balcony
    {-1480.,34991.,404.6},     // HighStep
    {-400.,34991.,-76.},       // LowStep
    {-400.,35290.,-76.},       // Crown
    {-1153.,35290.,-508.},     // RestEast
    {-1287.,35290.,-508.},     // RestWest
    {-2040.,35290.,-940.},     // Foot
    {-2800.,35290.,-940.},     // LeatherTurn
    {-4500.,34600.,-940.},     // WinchTurn
    {-4500.,34800.,-940.},     // Fork
    {-4500.,36200.,-940.},     // RackTurn
    {-5750.,36200.,-940.},     // CofferTurn
    {-5750.,34800.,-940.},     // WatchTurn
};
static_assert(UE_ARRAY_COUNT(At)==Count);
static_assert(int32(EStop::Coffer)==Coffer);

struct FPassage {int32 A,B;};
static constexpr FPassage Links[]={
    {Hall,Corner},{Corner,Gallery},{Gallery,Stair},
    {HighEast,HighWest},{HighWest,Balcony},{Balcony,HighStep},{HighStep,LowStep},{LowStep,Gallery},
    {Stair,Crown},{Crown,RestEast},{RestEast,RestWest},{RestWest,Foot},
    {Foot,LeatherTurn},{LeatherTurn,Workshop},{Workshop,WinchTurn},{WinchTurn,Fork},
    {Fork,Winch},{Winch,Rack},{Rack,RackTurn},{RackTurn,CofferTurn},
    {Fork,WatchTurn},{WatchTurn,Watchers},{WatchTurn,CofferTurn},{CofferTurn,Coffer},
};

// One immutable table for both directions around the loop. No quest state
// or saved waypoint index is needed after a detour, turn or teleport.
struct FPassageMap
{
    double Left[Count][Count];
    int32 Next[Count][Count];

    FPassageMap()
    {
        for(int32 A=0;A<Count;++A)
        for(int32 B=0;B<Count;++B)
        {
            Left[A][B]=A==B?0.:1.e9;
            Next[A][B]=INDEX_NONE;
        }
        for(const auto& [A,B]:Links)
        {
            Left[A][B]=Left[B][A]=FVector::Dist(At[A],At[B]);
            Next[A][B]=B;
            Next[B][A]=A;
        }
        for(int32 Via=0;Via<Count;++Via)
        for(int32 A=0;A<Count;++A)
        for(int32 B=0;B<Count;++B)
        {
            const double Cost=Left[A][Via]+Left[Via][B];
            if(Cost>=Left[A][B])continue;
            Left[A][B]=Cost;
            Next[A][B]=Next[A][Via];
        }
    }
};

FVector Point(EStop Stop)
{
    return At[int32(Stop)<=Coffer?int32(Stop):Stair];
}

static const FPassageMap& Network()
{
    static const FPassageMap Paths;
    return Paths;
}

struct FProjection
{
    int32 End=INDEX_NONE;
    FVector On=FVector::ZeroVector;
    double Gap=0.,Left=0.;
};

// Both the steering arrow and the inset start from this same point on
// the walk. Only the arrow anticipates the next turn.
static FProjection Project(const FVector& Feet,int32 Goal,const FPassageMap& Paths)
{
    if(Goal>Coffer)return {};
    double Best=1.e9,Gap=0.,Left=0.;
    int32 End=INDEX_NONE;
    FVector On=Feet;
    for(const auto& [A,B]:Links)
    {
        // Project in plan and check height separately. The two adjacent
        // stairways run in opposite grades over the same surface level.
        const FVector V=At[B]-At[A],Offset=Feet-At[A];
        const double T=FMath::Clamp((Offset.X*V.X+Offset.Y*V.Y)/V.SizeSquared2D(),0.,1.);
        const FVector P=At[A]+V*T;
        const double Side=FVector::DistSquared2D(P,Feet),Z=FMath::Abs(P.Z-Feet.Z);
        if(Side>600.*600.||Z>75.)continue;
        const double Score=Side+FMath::Square(4.*FMath::Max(0.,Z-16.));
        if(Score>=Best)continue;
        const double Length=V.Size();
        const double ViaA=Paths.Left[A][Goal]+T*Length;
        const double ViaB=Paths.Left[B][Goal]+(1.-T)*Length;
        End=ViaA<ViaB?A:B;
        Left=FMath::Min(ViaA,ViaB);
        On=P;
        Gap=FMath::Sqrt(Side);
        Best=Score;
    }
    return {End,On,Gap,Left};
}

bool Plan(const FVector& Feet,EStop Target,FPlan& Out)
{
    FVector Cursor=Feet;
    Out.Passages.Reset();
    Out.Route.Reset();
    const auto& Paths=Network();
    const int32 Goal=int32(Target);
    const auto Start=Project(Cursor,Goal,Paths);
    if(Start.End==INDEX_NONE)return false;

    // Ignore sub-centimetre joins and vertical foot offsets on the
    // inset. Carry the last emitted endpoint through every skipped join.
    auto Join=[&](const FVector& B)
    {
        if(FVector::DistSquared2D(Cursor,B)<1.)return;
        Out.Route.Add(FLine{Cursor,B});
        Cursor=B;
    };
    int32 End=Start.End;
    if(FVector::DistSquared2D(Start.On,At[End])>=1.)Join(Start.On);
    for(int32 I=0;I<Count&&End!=INDEX_NONE;++I)
    {
        Join(At[End]);
        if(End==Goal)
        {
            Out.Passages.Reserve(int32(UE_ARRAY_COUNT(Links)));
            for(const auto& [A,B]:Links)Out.Passages.Add(FLine{At[A],At[B]});
            return true;
        }
        End=Paths.Next[End][Goal];
    }
    Out.Route.Reset();
    return false;
}

FStep Guide(const FVector& Feet,EStop Target)
{
    const auto& Paths=Network();
    const int32 Goal=int32(Target);
    auto [End,On,Gap,Left]=Project(Feet,Goal,Paths);
    if(End==INDEX_NONE)return {};
    const bool Arrived=FVector::DistSquared2D(Feet,At[Goal])<=135.*135.&&FMath::Abs(Feet.Z-At[Goal].Z)<=45.;
    // Rejoin first if away from the walk. Keep a short lookahead and
    // take the turn just before the corner to avoid oscillating on it.
    if(End!=Goal)
    {
        const int32 Next=Paths.Next[End][Goal];
        if(Next==INDEX_NONE)return {};
        // On the flights, reach the landing before changing grade. An
        // early turn here would put the predicted feet under the treads.
        const bool Grade=At[End].Z!=At[Next].Z||FMath::Abs(On.Z-At[End].Z)>.01;
        const double Turn=Grade?6.:25.;
        if(FVector::DistSquared2D(Feet,At[End])<Turn*Turn)
        {
            On=At[End];
            End=Next;
        }
    }
    const FVector Aim=Gap>95.?Feet+(On-Feet).GetClampedToMaxSize(185.):
        On+(At[End]-On).GetClampedToMaxSize(185.);
    return {Arrived?At[Goal]:Aim,int32(FMath::RoundToInt((Left+Gap)*.01)),Arrived,true};
}

bool Verify(FString& Reason)
{
    auto Fail=[&Reason](const TCHAR* Why,int32 A,int32 B)
    {
        Reason=FString::Printf(TEXT("Daphne trail %s (%d to %d)"),Why,A,B);
        return false;
    };
    if(Guide(FVector::ZeroVector,EStop::Workshop).Visible||
       Guide(At[Winch]+FVector(0.,0.,360.),EStop::Winch).Arrived)
        return Fail(TEXT("wrong level"),Stair,Winch);
    FPlan Map;
    for(const auto& [A,B]:Links)
    {
        const auto V=At[B]-At[A];
        if(V.SizeSquared2D()<1.||V.Z*V.Z>.36*V.SizeSquared2D())
            return Fail(TEXT("grade"),A,B);
        const auto Side=FVector(V.Y,-V.X,0.).GetSafeNormal2D();
        for(double Offset:{-31.,31.})
        {
            const auto Here=At[A]+V*.5+Side*Offset+FVector(0.,0.,12.);
            const auto Step=Guide(Here,EStop::Workshop);
            if(!Step.Visible||FVector::Dist2D(Here,Step.Target)>220.)
                return Fail(TEXT("rejoin"),A,B);
            if(!Plan(Here,EStop::Workshop,Map)||Map.Route.IsEmpty()||
               FVector::Dist(Map.Route[0].A,Here)>.001||FVector::Dist(Map.Route[0].B,At[A]+V*.5)>.001)
                return Fail(TEXT("map projection"),A,B);
        }
    }
    if(Plan(FVector::ZeroVector,EStop::Workshop,Map)||!Map.Passages.IsEmpty()||!Map.Route.IsEmpty())
        return Fail(TEXT("stale map"),Stair,Workshop);

    // Rehearse every pair in both directions and both approaches from
    // above. Check which doorway was actually crossed on the two branches.
    for(int32 From:{Stair,Workshop,Winch,Watchers,Rack,Coffer,Hall,HighEast})
    for(int32 To=Stair;To<=Coffer;++To)
    {
        FVector Here=At[From];
        if(!Plan(Here,EStop(To),Map)||Map.Passages.Num()!=int32(UE_ARRAY_COUNT(Links)))
            return Fail(TEXT("map passages"),From,To);
        FVector Cursor=Here;
        double Length=0.;
        for(const auto& Line:Map.Route)
        {
            if(FVector::Dist(Cursor,Line.A)>.001||FVector::DistSquared2D(Line.A,Line.B)<1.)
                return Fail(TEXT("broken map route"),From,To);
            Length+=FVector::Dist(Line.A,Line.B);
            Cursor=Line.B;
        }
        if(FVector::Dist(Cursor,At[To])>.001||FMath::RoundToInt(Length*.01)!=Guide(Here,EStop(To)).Metres)
            return Fail(TEXT("map destination or distance"),From,To);
        bool Done=false,ViaRack=false,ViaWatch=false;
        for(int32 J=0;J<800;++J)
        {
            const auto Step=Guide(Here,EStop(To));
            if(!Step.Visible||Step.Metres<0||FVector::Dist2D(Here,Step.Target)>220.)
                return Fail(TEXT("lost guidance"),From,To);
            if(Step.Arrived)
            {
                Done=FVector::Dist2D(Here,At[To])<=135.&&FMath::Abs(Here.Z-At[To].Z)<=45.;
                break;
            }
            ViaRack=ViaRack||FVector::Dist2D(Here,(At[Winch]+At[Rack])*.5)<45.;
            ViaWatch=ViaWatch||FVector::Dist2D(Here,At[WatchTurn])<45.;
            Here+=(Step.Target-Here).GetClampedToMaxSize(23.);
        }
        if(!Done)return Fail(TEXT("stalled"),From,To);
        if(From==Winch&&(To==Rack||To==Coffer)&&(!ViaRack||ViaWatch))
            return Fail(TEXT("rack passage"),From,To);
        if(((From==Watchers&&To==Coffer)||(From==Winch&&To==Watchers))&&(!ViaWatch||ViaRack))
            return Fail(TEXT("watchers passage"),From,To);
    }
    return true;
}
}

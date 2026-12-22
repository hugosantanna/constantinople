#include "CryptLayout.h"
#include "DelveGround.h"
#include "DelveWater.h"

namespace CryptLayout
{
// A pure integer shuffle keeps a room reproducible without walking all
// preceding floors or consuming the random streams used by the fight.
static uint32 Mix(uint32 Bits)
{
    Bits^=Bits>>16;
    Bits*=0x7feb352du;
    Bits^=Bits>>15;
    Bits*=0x846ca68bu;
    return Bits^(Bits>>16);
}

static ECryptGuardian GuardianAt(uint32 Seed,uint32 Level)
{
    // The opening group keeps the Keeper, then the original precinct parity.
    // Give each subsequent pair of three-floor groups distinct final bosses.
    // This keeps any lookup local, even when asking for a deep floor first.
    const auto Closing=[Seed](uint32 Group)
    {
        if(!Group)return 2u-(Seed&1u);
        const uint32 Pair=(Group+1u)/2u;
        const uint32 Roll=Mix(Seed+0x51ed270bu*Pair);
        return Group%2u?Roll%3u:(Roll%3u+1u+((Roll>>8)&1u))%3u;
    };
    const uint32 Group=Level/3u;
    const uint32 Last=Closing(Group);
    uint32 First=0;
    if(Group)
    {
        // The opener cannot be either closing guardian. If those coincide
        // across pairs, open with the previous middle to avoid replaying
        // the whole group. That middle was its partner's closing guardian.
        const uint32 Previous=Closing(Group-1u);
        if(Previous!=Last)First=3u-Previous-Last;
        else First=Group==1u?3u-Last:Closing(Group-2u);
    }
    const uint32 Order[]={First,3u-First-Last,Last};
    return ECryptGuardian(Order[Level%3u]);
}

FCryptRoom Make(uint32 Seed,int32 Depth,int32 Index,int32 Route)
{
    FCryptRoom Room;
    Room.Depth=FMath::Max(1,Depth);
    const uint32 Level=uint32(Room.Depth-1);
    const uint32 Floor=Mix(Seed+0x9e3779b9u*(Level+1u));
    Room.Count=2+int32(Floor&1u);
    Room.Index=FMath::Clamp(Index,0,Room.Count-1);
    Room.Boss=Room.Index==Room.Count-1;
    if(Room.Boss)Room.Guardian=GuardianAt(Seed,Level);
    Room.Treasure=Route==1;
    const uint32 Door=2u*uint32(Room.Index)+uint32(Room.Treasure);
    Room.Seed=Mix(Floor+0x85ebca6bu*(Door+1u));

    // Visit all four precincts in each descent of four floors. An odd
    // stride and a fixed starting parity prevent repeats across cycles.
    const uint32 Cycle=Mix(Seed+Level/4u);
    const uint32 Start=(Seed&1u)|(Cycle&2u);
    const uint32 Step=(Cycle&1u)?3u:1u;
    Room.Theme=int32((Start+Step*(Level%4u))%4u);

    // Each room gets a different set of bays. Opposite doors reverse
    // which archer lanes have cover. Neither door changes the floor length.
    const int32 Set=(int32((Floor>>4)%3u)+Room.Index*((Floor&8u)?2:1))%3;
    const int32 Screen=(int32((Floor>>1)&3u)+Room.Index)%4;
    Room.Layout=1+4*Set+(Room.Treasure?3-Screen:Screen);
    return Room;
}

FVector Arrival(){return FVector(-425.,0.,0.);}

FVector Station(int32 Near)
{
    switch(Near)
    {
        case 1:return FVector(945.,-320.,0.); // Stair
        case 2:return FVector(945.,320.,0.);  // Bell
        case 3:return FVector(960.,0.,0.);    // Treasure
        default:return FVector::ZeroVector;
    }
}

TConstArrayView<FVector> Columns(int32 Layout)
{
    // Keep the channel rims clear. Within each set of four, the opening
    // view of the two archer perches is open, screened on the stair side,
    // screened on the bell side or screened on both sides.
    struct FPlan {int32 Count;FVector At[MaxPillars];};
    static const FPlan Plans[]={
        {2,{{0.,440.,0.},{0.,-440.,0.}}}, // Original practice hall

        {2,{{-100.,-440.,0.},{84.,620.,0.}}},
        {1,{{492.,-454.,0.}}},
        {1,{{492.,454.,0.}}},
        {2,{{468.,-440.,0.},{468.,440.,0.}}},

        {3,{{-220.,-532.,0.},{252.,588.,0.},{-194.,440.,0.}}},
        {2,{{-135.,463.,0.},{394.,-446.,0.}}},
        {2,{{-135.,-463.,0.},{394.,446.,0.}}},
        {3,{{-230.,-587.,0.},{411.,-445.,0.},{537.,492.,0.}}},

        {4,{{-213.,-441.,0.},{205.,-620.,0.},{-213.,441.,0.},{205.,620.,0.}}},
        {3,{{-190.,-588.,0.},{525.,-455.,0.},{65.,600.,0.}}},
        {3,{{-190.,588.,0.},{525.,455.,0.},{65.,-600.,0.}}},
        {4,{{-177.,-440.,0.},{520.,-500.,0.},{-177.,440.,0.},{520.,500.,0.}}}
    };
    static_assert(UE_ARRAY_COUNT(Plans)==LayoutCount+1);
    const auto& Plan=Plans[Layout>=1&&Layout<=LayoutCount?Layout:0];
    return TConstArrayView<FVector>(Plan.At,Plan.Count);
}

TArray<FVector> Pillars(int32 Layout)
{
    const auto View=Columns(Layout);
    return TArray<FVector>(View.GetData(),View.Num());
}

bool Verify(FString& Report)
{
    auto Fail=[&Report](const TCHAR* Why,int32 Where)
    {
        Report+=FString::Printf(TEXT("FAILED crypt layout (%s, case %d)\n"),Why,Where);
        return false;
    };
    // Pin the v1 room and loot rolls, including both fourth-floor doors.
    // Look up the deepest possible boss before visiting the preceding groups.
    const auto First=Make(0,0,-1);
    const auto Last=Make(0xffffffffu,MAX_int32,MAX_int32,1);
    const auto Bell=Make(1,4,2),Coffer=Make(1,4,2,1);
    if(First.Depth!=1||First.Index!=0||First.Layout!=6||First.Seed!=0xdd585422u||
       Last.Depth!=MAX_int32||Last.Index!=2||Last.Layout!=9||Last.Seed!=0x8948acc9u||
       Last.Guardian!=ECryptGuardian::Sentinel||Bell.Guardian!=ECryptGuardian::Sentinel||
       Bell.Seed!=0x7bac606eu||Coffer.Seed!=0x618d15fau||Coffer.Guardian!=Bell.Guardian)
        return Fail(TEXT("seed replay"),Version);

    // Query each group out of order. The first and last unique guardian
    // identify a permutation because the middle must be the remaining one.
    for(int32 End=6;End<=30;End+=3)
    {
        uint32 Orders=0;
        for(uint32 Seed=1;Seed<=256;++Seed)
        {
            auto At=[Seed](int32 D){return Make(Seed,D,MAX_int32).Guardian;};
            const auto C=At(End),A=At(End-2),B=At(End-1),Previous=At(End-3);
            if(A==B||A==C||B==C||A==Previous||(C==Previous&&A==At(End-5)))
                return Fail(TEXT("repeated guardian or group"),End);
            Orders|=1u<<(3*int32(A)+int32(C));
        }
        if(FMath::CountBits(Orders)!=6)return Fail(TEXT("missing guardian order"),End);
    }

    int32 Seen=0,Lengths=0;
    for(uint32 Run=0;Run<256u;++Run)
    {
        const uint32 Seed=Run*0x01010101u;
        int32 Previous=INDEX_NONE,Themes=0;
        for(int32 Depth=1;Depth<=32;++Depth)
        {
            const auto Floor=Make(Seed,Depth,0);
            if(Floor.Count<2||Floor.Count>3||Floor.Theme<0||Floor.Theme>3||Floor.Theme==Previous)
                return Fail(TEXT("floor length or theme"),Depth);
            Lengths|=1<<Floor.Count;
            Previous=Floor.Theme;
            Themes|=1<<Floor.Theme;
            if(Depth%4==0)
            {
                if(Themes!=15)return Fail(TEXT("missing precinct"),Depth);
                Themes=0;
            }
            int32 Used=0;
            for(int32 I=0;I<Floor.Count;++I)
            {
                const auto Bonus=Make(Seed,Depth,I,1);
                const auto Main=Make(Seed,Depth,I);
                if(Main.Seed==Bonus.Seed||Main.Treasure||!Bonus.Treasure)
                    return Fail(TEXT("treasure branch"),Depth);
                if(Main.Guardian!=Bonus.Guardian||Main.Boss!=(Main.Guardian!=ECryptGuardian::None))
                    return Fail(TEXT("guardian must match on both doors"),Depth);
                if(Main.Boss&&Depth<=3)
                {
                    const auto Original=Depth==1?ECryptGuardian::Keeper:
                        Main.Theme%2?ECryptGuardian::Ferryman:ECryptGuardian::Sentinel;
                    if(Main.Guardian!=Original)return Fail(TEXT("opening guardian changed"),Depth);
                }
                for(const auto& Room:{Main,Bonus})
                {
                    if(Room.Depth!=Depth||Room.Index!=I||Room.Count!=Floor.Count||Room.Theme!=Floor.Theme||
                       Room.Boss!=(I+1==Floor.Count)||Room.Layout<1||Room.Layout>LayoutCount)
                        return Fail(TEXT("room connection"),Depth);
                    const int32 Bit=1<<(Room.Layout-1);
                    if(Used&Bit)return Fail(TEXT("repeated room"),Depth);
                    Used|=Bit;
                }
            }
            Seen|=Used;
        }
    }
    if(Seen!=(1<<LayoutCount)-1||Lengths!=((1<<2)|(1<<3)))return Fail(TEXT("room variety"),Seen);

    for(int32 Id:{-1,0,LayoutCount+1})
    {
        const auto Hall=Pillars(Id);
        if(Hall.Num()!=2||Hall[0]!=FVector(0.,440.,0.)||Hall[1]!=FVector(0.,-440.,0.))
            return Fail(TEXT("practice fallback"),Id);
    }
    using namespace DelveGround;
    const FVector C(203071.,-350813.,517.);
    const FVector Entry=C+Arrival();
    int32 Routes=0;
    for(int32 Id=1;Id<=LayoutCount;++Id)
    {
        auto Walk=[&](FVector At,FVector Goal,float R)
        {
            if(!Clear(C,At,At,R,Id)||!Clear(C,Goal,Goal,R,Id))return false;
            for(int32 Step=0;Step<240;++Step)
            {
                const double Gap=FVector::Dist2D(At,Goal);
                if(Gap<.01){++Routes;return true;}
                const auto Aim=Steer(C,At,Goal,R,Id);
                At=Move(C,At,Aim*FMath::Min(Gap,19.),R,Id);
                if(!Clear(C,At,At,R,Id)||At.Z!=C.Z)return false;
            }
            return false;
        };
        for(int32 Choice:{1,2,3})
            if(!Walk(Entry,C+Station(Choice),34.f))return Fail(TEXT("blocked landing"),Id);
        for(int32 Side:{1,2})
        for(double Height:{560.,668.})
        {
            const auto Perch=C+FVector(795.,Side==1?-Height:Height,0.);
            const bool Cover=((Id-1)&Side)!=0;
            if(Clear(C,Perch,Entry,10.f,Id)==Cover||(WallTime(C,Perch,Entry,10.f,Id)<=1.f)!=Cover||
               !Walk(Perch,Entry,37.f))return Fail(TEXT("archer cover or approach"),Id);
        }
        const auto Hall=Pillars(Id);
        if(Hall.IsEmpty()||Hall.Num()>MaxPillars)return Fail(TEXT("pillar count"),Id);
        for(int32 I=0;I<Hall.Num();++I)
        {
            const auto P=Hall[I];
            if(P.X< -230.||P.X>540.||FMath::Abs(P.Y)<440.||FMath::Abs(P.Y)>620.||P.Z!=0.||
               FVector::Dist2D(P,DelveWater::Axis(P,P.Y<0.?0:1))<=PillarRadius+DelveWater::Radius+10.)
                return Fail(TEXT("pillar outside dry bays"),Id);
            for(int32 J=0;J<I;++J)
                if(FVector::Dist2D(P,Hall[J])<400.)return Fail(TEXT("pillar spacing"),Id);
            const FVector Span(185.,0.,0.),A=C+P-Span,B=C+P+Span;
            for(float Radius:{34.f,54.f,72.f})
            {
                const auto Stop=Move(C,A,B-A,Radius,Id);
                if(Clear(C,A,B,Radius,Id)||FMath::Abs(FVector::Dist2D(C+P,Stop)-PillarRadius-Radius)>.001||
                   !Walk(A,B,Radius))return Fail(TEXT("pillar sweep or detour"),Id);
            }
        }
    }
    Report+=FString::Printf(TEXT("PASS crypt layout v%d, 8192 floors, %d plans and %d routes\n"),
        Version,LayoutCount,Routes);
    return true;
}
}

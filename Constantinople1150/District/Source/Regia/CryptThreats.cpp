#include "CryptThreats.h"
#include "CryptChoice.h"
#include "CryptLayout.h"
#include "Delve.h"
#include "YardHunt.h"

namespace CryptThreats
{
    // The door preview and the duel read the same generated guardian.
    static FName Guardian(const FCryptRoom& Room)
    {
        if(Room.Guardian==ECryptGuardian::Ferryman)return "ferryman";
        if(Room.Guardian==ECryptGuardian::Sentinel)return "sentinel";
        return "keeper";
    }

    static bool First(const FCryptRoom& Room){return Room.Depth==1&&Room.Index==0&&!Room.Treasure;}

    // Start with a readable pair. Deeper versions keep the pair and add
    // support in order. One archer at most, even in the treasure rooms.
    struct FPatrol
    {
        const TCHAR* EN;
        const TCHAR* PT;
        FName Kind[6];
    };
    static const FPatrol& Patrol(const FCryptRoom& Room)
    {
        static const FPatrol Groups[]={
            {TEXT("Shield and bow"),TEXT("Escudo e arco"),
                {"sentinel","archer","hound","ferryman","hound","ferryman"}},
            {TEXT("Hook and fang"),TEXT("Gancho e presa"),
                {"ferryman","hound","hound","archer","sentinel","hound"}},
            {TEXT("Kiln pack"),TEXT("Matilha da fornalha"),
                {"hound","hound","archer","sentinel","ferryman","hound"}},
            {TEXT("The iron watch"),TEXT("Guarda de ferro"),
                {"sentinel","ferryman","hound","hound","archer","ferryman"}},
            {TEXT("Hook and bow"),TEXT("Gancho e arco"),
                {"ferryman","archer","hound","hound","sentinel","ferryman"}},
            {TEXT("The ash hunt"),TEXT("Caçada nas cinzas"),
                {"hound","archer","sentinel","ferryman","hound","hound"}}
        };
        // An offset of one between rooms excludes the previous three pairs.
        const uint32 Offset=uint32(Room.Theme+Room.Index);
        return Groups[(Offset+2u*((Room.Seed>>4)%3u))%UE_ARRAY_COUNT(Groups)];
    }

    FString Title(const FCryptRoom& Room,bool PT)
    {
        if(Room.Boss||First(Room))
            return YardHunt::Find(Room.Boss?Guardian(Room):FName("sentinel"))->Name(PT);
        const auto& Group=Patrol(Room);
        return PT?Group.PT:Group.EN;
    }
}

void FDelve::PopulateCrypt(const FCryptRoom& Room)
{
    // Rank grows fastest through floor six and stops at ten. Retain all
    // weapon reaches, tells and dodge timings from practice at every depth.
    const int32 Depth=FMath::Clamp(Room.Depth,1,10);
    const float Rank=FMath::Min(Depth-1,5)+.5f*FMath::Max(0,Depth-6)+(Room.Treasure?1.f:0.f);
    const int32 Side=(Room.Seed&1u)?1:-1;
    if(Room.Boss)
    {
        const FName Kind=CryptThreats::Guardian(Room);
        Spawn(Kind,335,Side*(35+int32((Room.Seed>>8)%130u)),1.14f,true);
        auto& E=Foes.Last();
        auto& S=E.Body.Stats;
        // Match the actual pole and shield rigs. Spawn's default boss
        // proportions and practice-duel health belong to the Bell Keeper.
        if(Kind!="keeper")
        {
            const bool Iron=Kind=="sentinel";
            E.Info.Height=Iron?205.f:190.f;
            E.Info.Radius=Iron?45.f:37.f;
            if(Iron)S.Armor=48.f;
        }
        // At 50–70 damage per second the first guardian previously fell
        // before its second attack. Leave room to read and counter both
        // phases. The Sentinel can brace before half health. The unarmoured
        // Ferryman needs a longer exchange to get his second hook away.
        const float Vitality=Kind=="sentinel"?.84f:Kind=="ferryman"?1.08f:1.f;
        S.HP=FMath::RoundToFloat((454.f+53.f*Rank)*Vitality);
        S.Poise=128.f+6.f*Rank;
        S.Damage*=.56f+.042f*Rank;
        E.Body.HP=S.HP;
        return;
    }

    const bool First=CryptThreats::First(Room);
    const int32 Count=First?1:2+(Depth>=3)+(Depth>=5)+(Depth>=8)+int32(Room.Treasure);
    const auto& Group=CryptThreats::Patrol(Room);
    // The middle aisle is open in every plan. High flanks approach around
    // cover while the archer must find a clear line from a side gallery.
    const int32 X[]={102,213,342,228,482,285};
    const int32 Y[]={-86,115,-222,792,202,-792};
    for(int32 I=0;I<Count;++I)
    {
        const auto Kind=First?FName("sentinel"):Group.Kind[I];
        const int32 Shift=int32((Room.Seed>>(6+4*I))&15u)*4-30;
        if(Kind=="archer")
            Spawn(Kind,795,(Room.Seed&2u?-Side:Side)*(Room.Seed&4u?668:560),1.80f+.27f*I);
        else
            Spawn(Kind,X[I]+Shift,Side*Y[I],1.06f+.38f*I);
        auto& F=Foes.Last().Body;
        auto& S=F.Stats;
        S.HP=FMath::RoundToFloat(S.HP*(.87f+.054f*Rank));
        S.Damage*=.65f+.060f*Rank;
        S.Poise*=.83f+.033f*Rank;
        F.HP=S.HP;
    }
}

bool CryptThreats::Verify(FString& Report)
{
    FYard Game;
    Game.TestOnly=true;Game.SaveEnabled=false;
    FDelve D(Game);
    auto& H=Game.Fighters[0];
    auto Reset=[&](const FCryptRoom& Room)
    {
        Game.Clock=0;Game.Shots.Reset();
        D.V=FDelveView{};D.V.Game=&Game;D.V.Phase=EDelvePhase::Fight;
        D.V.Expedition=true;D.V.Room=Room;D.V.Centre=FVector(100,200,-27600);
        H=FYardFighter{};H.Feet=D.V.Centre+CryptLayout::Arrival();
        H.HP=H.Stats.HP;H.Stats.Poise=85;
        D.Foes.Reset(6);
        D.PopulateCrypt(Room);
    };
    bool Pass=true;
    auto Check=[&](bool Valid,const TCHAR* What)
    {
        if(!Valid){Pass=false;Report+=FString::Printf(TEXT("FAILED crypt %s\n"),What);}
    };
    int32 Rooms=0;
    TArray<FString> Groups;
    for(uint32 Seed=0;Seed<16;++Seed)
    for(int32 Depth=1;Depth<=10;++Depth)
    {
        if(Depth%3==0)
        {
            const auto A=Guardian(CryptLayout::Make(Seed,Depth-2,2));
            const auto B=Guardian(CryptLayout::Make(Seed,Depth-1,2));
            const auto C=Guardian(CryptLayout::Make(Seed,Depth,2));
            Check(A!=B&&A!=C&&B!=C,TEXT("one of each boss every three floors"));
        }
        const int32 Count=CryptLayout::Make(Seed,Depth,0).Count;
        for(int32 I=0;I<Count;++I)
        for(int32 Route=0;Route<=1;++Route)
        {
            const auto Room=CryptLayout::Make(Seed,Depth,I,Route);
            ++Rooms;
            Reset(Room);
            const auto Previous=D.Foes;
            Reset(Room);
            const auto EN=Title(Room,false);
            bool Valid=EN!=Title(Room,true)&&D.V.Boss==Room.Boss&&D.V.Alive==D.Foes.Num()&&
                D.V.Alive>=1&&D.V.Alive<=6&&D.V.Alive==Previous.Num();
            if(First(Room)||Room.Boss)Valid&=D.V.Alive==1;
            else {Groups.AddUnique(EN);Valid&=D.V.Alive>=2;}
            if(Room.Depth==1&&Room.Index==0&&Room.Treasure)Valid&=D.V.Alive==3;
            int32 Bows=0;
            for(int32 J=0;Valid&&J<D.Foes.Num();++J)
            {
                const auto& E=D.Foes[J];
                const auto& F=E.Body;
                const auto P=F.Feet-D.V.Centre;
                const auto& Old=Previous[J];
                if(F.Creature=="archer")++Bows;
                if(First(Room))Valid&=F.Creature=="sentinel"&&F.HP<=100;
                if(Room.Boss)
                {
                    const auto Here=CryptLayout::Make(Seed,Depth,I-1);
                    const auto Forecast=FCryptChoice::Beyond(Seed,Here,Room.Treasure);
                    const auto* Boss=YardHunt::Find(F.Creature);
                    Valid&=Forecast.Seed==Room.Seed&&Guardian(Forecast)==F.Creature&&F.HP>=420.f&&
                        Boss->Name(false)==EN&&Boss->Name(true)==Title(Forecast,true);
                }
                Valid&=E.Info.Id==J+1&&E.Info.Boss==Room.Boss&&E.Recovery>=1.f&&
                    F.HP==F.Stats.HP&&F.HP>0&&F.HP<=(Room.Boss?950.f:155.f)&&F.Stats.Damage>0&&F.Stats.Damage<40&&
                    F.Creature==Old.Body.Creature&&F.HP==Old.Body.HP&&F.Feet==Old.Body.Feet&&
                    FMath::Abs(P.X)+E.Info.Radius<1170&&FMath::Abs(P.Y)+E.Info.Radius<920&&
                    FVector::Dist2D(F.Feet,H.Feet)>450;
                for(const auto& C:CryptLayout::Columns(Room.Layout))
                    Valid&=FVector::Dist2D(P,C)>CryptLayout::PillarRadius+E.Info.Radius;
                for(int32 Door=1;Door<=3;++Door)Valid&=FVector::Dist2D(P,CryptLayout::Station(Door))>220;
                for(int32 K=0;K<J;++K)
                    Valid&=FVector::Dist2D(F.Feet,D.Foes[K].Body.Feet)>E.Info.Radius+D.Foes[K].Info.Radius+6;
            }
            if(!Valid||Bows>1)
            {
                Report+=FString::Printf(TEXT("FAILED crypt spawns seed=%u depth=%d index=%d route=%d\n"),
                    Seed,Depth,I,Route);
                return false;
            }
        }
    }
    Check(Groups.Num()==6,TEXT("all patrols appear"));
    auto Deep=CryptLayout::Make(0,10,0);
    Reset(Deep);
    const auto Base=D.Foes[0].Body.Stats;
    Deep.Treasure=true;
    Reset(Deep);
    const auto Bonus=D.Foes[0].Body.Stats;
    Check(D.V.Alive==6&&Bonus.HP>Base.HP&&Bonus.Damage>Base.Damage,TEXT("treasure adds strength and support"));
    Deep.Depth=MAX_int32;
    Reset(Deep);
    Check(D.V.Alive==6&&D.Foes[0].Body.HP==Bonus.HP&&D.Foes[0].Body.Stats.Damage==Bonus.Damage,
        TEXT("strength is capped past floor ten"));

    // Keep the target planted. Advance real 120 Hz decisions, run-ups and
    // impacts. Never call the attack selector or resolver on their own.
    auto Duel=[&](int32 Depth,ECryptGuardian Kind,float Gap)->FDelveFoe&
    {
        FCryptRoom Room;
        Room.Boss=true;Room.Index=1;Room.Depth=Depth;Room.Guardian=Kind;
        Reset(Room);
        auto& E=D.Foes[0];
        E.Body.Feet=H.Feet+FVector(Gap,0,0);
        E.Recovery=0;
        return E;
    };
    auto WaitFor=[&](FName Threat,int32 Steps)
    {
        auto& E=D.Foes[0];
        while(Steps-- >0)
        {
            Game.Clock+=FDelve::FixedStep;
            D.Brain(E,FDelve::FixedStep);
            if(E.Info.Threat==Threat)return true;
        }
        return false;
    };
    auto& Bell=Duel(1,ECryptGuardian::Keeper,600);
    Bell.Body.HP*=.49f;
    Check(WaitFor("storm",1)&&WaitFor("echo",175)&&Bell.Info.Inner>FDelve::HeroSize,
        TEXT("Keeper answers the storm with a hollow ring"));
    auto& Hook=Duel(2,ECryptGuardian::Ferryman,270);
    Hook.Body.HP*=.49f;
    Check(WaitFor("lunge",1)&&WaitFor("cut",165)&&H.Impulse.X>0&&
        H.Effects.FindRef("silence")==0&&WaitFor("lunge",240)&&
        FVector::Dist2D(Hook.Body.Feet,H.Feet)>208,
        TEXT("Ferryman hooks, strikes and backs out for the next hook"));
    auto& Charge=Duel(2,ECryptGuardian::Sentinel,398);
    const auto Before=Charge.Body.Feet;
    const auto Health=H.HP;
    const bool Tell=WaitFor("lunge",1)&&Charge.Body.Action.Contact>.8f&&Charge.RunUp>200.f;
    const auto Aim=Charge.Info.Aim;
    const float Reach=Charge.Info.Reach;
    H.Feet.Y+=220.;
    Check(Tell&&WaitFor(NAME_None,168)&&H.HP==Health&&Charge.Recovery>1.f&&
        FVector::Dist2D(Charge.Body.Feet,Before)>200.&&Charge.Info.Aim==Aim&&
        FVector::Dist2D(Charge.Body.Feet,Before)+Charge.Info.Reach<=Reach+.1f,
        TEXT("Sentinel rush commits to a visible lane and misses a sidestep"));
    auto& Centre=Duel(2,ECryptGuardian::Sentinel,398);
    const float Planted=H.HP;
    Check(WaitFor("lunge",1)&&WaitFor(NAME_None,168)&&H.HP<Planted&&Centre.Recovery>1.f,
        TEXT("Sentinel closes on a stationary target"));
    auto& Shield=Duel(2,ECryptGuardian::Sentinel,135);
    Shield.Recovery=1;
    Check(WaitFor(NAME_None,1)&&Shield.Body.Guarding,TEXT("Sentinel braces"));
    Shield.Body.HP*=.49f;Shield.Recovery=0;
    Check(WaitFor("cut",1)&&WaitFor("slam",140)&&WaitFor(NAME_None,120)&&
        Shield.EchoDelay==0&&Shield.Recovery>1.f&&!Shield.Body.Guarding&&H.Effects.FindRef("silence")==0,
        TEXT("Sentinel drops guard for a double blow with no bell magic"));
    D.Foes.Reset();D.V.Alive=0;D.V.Boss=false;D.V.Room.Boss=false;
    D.Spawn("archer",690,0,0);
    Check(WaitFor("arrow",100),TEXT("archer closes the gap outside firing range"));
    if(Pass)Report+=FString::Printf(TEXT("PASS crypt threats rooms=%d patrols=%d bosses=3\n"),Rooms,Groups.Num());
    return Pass;
}

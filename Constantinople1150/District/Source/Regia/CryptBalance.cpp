#include "Delve.h"
#include "CryptChoice.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

// Optional headless sample. Each trial starts at home, then the same pilot
// as the rehearsal must fight, walk to each station and use it. No respawns,
// refills or teleports between chambers. The profile writer lives in memory.
bool FDelve::BalanceCrypt(FString& Report)
{
    const TCHAR* Args=FCommandLine::Get();
    int32 Seeds=2,FirstSeed=1,Floors=3,Delay=0;
    FParse::Value(Args,TEXT("CryptDelay="),Delay);
    FParse::Value(Args,TEXT("CryptSeeds="),Seeds);
    FParse::Value(Args,TEXT("CryptFirstSeed="),FirstSeed);
    FParse::Value(Args,TEXT("CryptFloors="),Floors);
    if((Delay!=0&&Delay!=4&&Delay!=8)||Seeds<1||Seeds>20||FirstSeed<1||FirstSeed>MAX_int32-(Seeds-1)||Floors<1||Floors>10)
    {
        Report+=TEXT("FAILED crypt sweep expects 1..20 seeds, positive serials, 1..10 floors and a 0, 4 or 8 frame delay\n");
        return false;
    }
    FString Tactic=TEXT("baseline");
    FParse::Value(Args,TEXT("CryptPilot="),Tactic,false);
    Tactic.ToLowerInline();
    EPilot Policy=EPilot::Baseline;
    if(Tactic==TEXT("nokite"))Policy=EPilot::NoKite;
    else if(Tactic==TEXT("earlyguard"))Policy=EPilot::EarlyGuard;
    else if(Tactic!=TEXT("baseline"))
    {
        Report+=TEXT("FAILED unknown crypt pilot\n");
        return false;
    }
    // Old reports and ordinary recordings remain byte-for-byte comparable.
    if(Policy!=EPilot::Baseline)Report+=TEXT("crypt pilot ")+Tactic+TEXT("\n");

    FString List=TEXT("sword+longsword");
    FParse::Value(Args,TEXT("CryptWeapons="),List,false);
    TArray<int32> Kits;
    if(List.Equals(TEXT("all"),ESearchCase::IgnoreCase))
    {
        for(int32 I=0;I<FCryptProfile::WeaponCount;++I)Kits.Add(I);
    }
    else
    {
        TArray<FString> Names;
        List.ReplaceInline(TEXT(","),TEXT("+"));
        List.ParseIntoArray(Names,TEXT("+"),false);
        for(const auto& Name:Names)
        {
            int32 Kit=0;
            while(Kit<FCryptProfile::WeaponCount&&
                !Name.Equals(CryptLoot::Weapon(Kit).ToString(),ESearchCase::IgnoreCase))++Kit;
            if(Kit==FCryptProfile::WeaponCount)
            {
                Report+=TEXT("FAILED crypt sweep unknown weapon ")+Name+TEXT("\n");
                return false;
            }
            Kits.AddUnique(Kit);
        }
    }
    if(Kits.IsEmpty()){Report+=TEXT("FAILED crypt sweep empty weapon list\n");return false;}

    constexpr int32 Hz=30;
    constexpr float Dt=1.f/Hz;
    int32 Runs=0,Rooms=0,Wins=0,Losses=0,Deposits=0,Stalls=0,Errors=0;
    for(int32 Offset=0;Offset<Seeds;++Offset)
    for(int32 Kit:Kits)
    for(bool Coffer:{false,true})
    for(int32 Rank:{1,FCryptProfile::MaxRank})
    {
        ++Runs;
        const int32 Seed=FirstSeed+Offset;
        const auto Weapon=CryptLoot::Weapon(Kit);
        FCryptProfile Disk;
        Disk.Serial=Seed-1;
        Disk.Equipped=Kit;
        Disk.Ranks[Kit]=Rank;
        auto Home=MakeShared<FCryptRun>(Disk,[&](FCryptProfile& Copy)
        {
            if(!CryptLoot::Valid(Copy)||Copy.Revision!=Disk.Revision)return false;
            ++Copy.Revision;
            Disk=Copy;
            return true;
        });
        if(!Home->Depart()||Home->Seed()!=uint32(Seed))
        {
            Report+=TEXT("FAILED crypt sweep departure\n");
            return false;
        }
        const auto Departed=Disk;
        FYard Game;
        Game.TestOnly=true;Game.SaveEnabled=false;
        FDelve D(Game);
        D.Begin(EDelveMode::Passage,Weapon,false,Home);
        const auto& Vw=D.V;
        const auto& H=Game.Fighters[0];
        if(!Vw.Expedition||Game.SaveEnabled||Vw.Phase!=EDelvePhase::Ready||
            H.Weapon()!=Weapon||D.RankPower!=CryptLoot::Power(Disk))
        {
            Report+=TEXT("FAILED crypt sweep loadout\n");
            return false;
        }
        FDelveInput Go;Go.Go=true;
        D.Play(Go,Dt);
        for(int32 Slot=0;Slot<3*Floors;++Slot)
        {
            ++Rooms;
            const auto Room=Vw.Room;
            const bool Bank=Room.Boss&&Room.Depth==Floors;
            const int32 Station=Bank?1:Coffer?3:2;
            const int32 Count=D.Foes.Num(),Flasks=Vw.Flasks;
            const float StartHP=H.HP,StartDamage=Vw.Damage;
            float EnemyHP=0,EnemyPower=0,Loss=0;
            FString Kind;
            for(const auto& E:D.Foes)
            {
                if(!Kind.IsEmpty())Kind+=TEXT("+");
                Kind+=E.Body.Creature.ToString();
                EnemyHP+=E.Body.Stats.HP;
                EnemyPower+=E.Body.Stats.Damage;
            }

            // The start/door input already consumed the first frame. Count
            // controller seconds including hit pauses. Count each wound once,
            // including chip damage even if a later flask heals it completely.
            // Apply the practice controller delay only during combat. Do not
            // carry held attacks through a door or into a different room.
            FDelveOrders Orders;
            Orders.Pending.SetNum(Delay);
            int32 Frames=1,Quiet=0,Last=0,Pressure=0,Overlap=0;
            while(Vw.Phase==EDelvePhase::Fight&&Frames<120*Hz&&Quiet<25*Hz)
            {
                const float Before=Vw.Damage;
                D.Play(Orders.Submit(D.Pilot(false,Station,Policy)),Dt);
                ++Frames;
                Quiet=Vw.Damage>Before?0:Quiet+1;
                int32 Tells=0;
                for(const auto& E:D.Foes)if(E.Body.HP>0&&!E.Info.Threat.IsNone())++Tells;
                Pressure+=Tells>0;Overlap+=Tells>1;
                for(const auto& P:Vw.Pulses)if(P.Serial>Last)
                {
                    Last=P.Serial;
                    if(P.Actor>0&&!P.Target&&(P.Kind=="hit"||P.Kind=="guard"))
                    {
                        Loss+=P.Amount;
                        Quiet=0;
                    }
                }
            }

            const float Dealt=Vw.Damage-StartDamage;
            const int32 Alive=Vw.Alive;
            int32 Walk=0;
            const TCHAR* Fault=nullptr;
            const bool Fallen=Vw.Phase==EDelvePhase::Fallen;
            if(!Count||!FMath::IsFinite(H.HP)||H.HP<0||Vw.SaveFailed||Disk!=Departed)
                Fault=TEXT("state");
            else if(Fallen)
            {
                if(H.HP>0||Home->Secured())Fault=TEXT("death");
            }
            else if(Vw.Phase==EDelvePhase::Offer)
            {
                if(Alive||Vw.Found.Empty()||Vw.Pack.Deepest!=Room.Depth||Vw.Pack.LastSlot!=Room.Index)
                    Fault=TEXT("claim");
                while(!Fault&&Walk<20*Hz)
                {
                    Go=D.Pilot(false,Station);
                    if(Go.Go)break;
                    D.Play(Go,Dt);
                    ++Walk;
                }
            }
            else if(Vw.Phase!=EDelvePhase::Fight)Fault=TEXT("phase");

            // A bolt can finish the last enemy while a flask is being
            // lifted. Its heal and cost land together on the walk out.
            // Read both before using the door or granting the next flask.
            const float EndHP=H.HP;
            const int32 OnHand=Vw.Flasks,Used=Flasks-OnHand;
            if(!Fault&&(!FMath::IsFinite(EndHP)||EndHP<0||OnHand<0||Used<0))Fault=TEXT("supplies");
            const bool FightStall=Vw.Phase==EDelvePhase::Fight;
            const bool DoorStall=Walk==20*Hz;
            const auto At=H.Feet-Vw.Centre;
            const int32 Near=Vw.Near;
            if(!Fault&&!Fallen&&!FightStall&&!DoorStall)
            {
                const auto Bag=Vw.Pack.Carried;
                if(Near!=Station)Fault=TEXT("station");
                else
                {
                    D.Play(Go,Dt);
                    if(Bank)
                    {
                        if(Vw.Phase!=EDelvePhase::Won||!Home->Secured()||Disk.Returns!=1||
                            Disk.Chest!=Bag||Disk.Receipt!=Bag)Fault=TEXT("deposit");
                    }
                    else if(Vw.Phase!=EDelvePhase::Fight||Vw.Room.Depth!=Room.Depth+int32(Room.Boss)||
                        Vw.Room.Index!=(Room.Boss?0:Room.Index+1)||Vw.Room.Treasure!=Coffer||
                        Vw.Pack.Carried!=Bag||Disk!=Departed)Fault=TEXT("advance");
                    else if(Vw.Flasks!=OnHand+int32(Room.Boss)||
                        !FMath::IsNearlyEqual(H.HP,FCryptChoice::OnEntry(EndHP,H.Stats.HP,Coffer),.01f))
                        Fault=TEXT("supplies");
                }
            }
            const TCHAR* Outcome=Fault?TEXT("error"):FightStall||DoorStall?TEXT("stall"):
                Fallen?TEXT("loss"):TEXT("win");
            const TCHAR* StageName=Fault?Fault:FightStall?TEXT("fight"):DoorStall?TEXT("door"):
                Fallen?TEXT("death"):Bank?TEXT("bank"):TEXT("advance");
            Report+=FString::Printf(TEXT("crypt balance weapon=%s rank=%d route=%s seed=%d floor=%d room=%d ")
                TEXT("delay=%d roomSeed=%u layout=%d treasure=%d boss=%d kind=%s foes=%d enemyHP=%.0f enemyPower=%.1f ")
                TEXT("seconds=%.2f pressure=%.2f overlap=%.2f dealt=%.0f startHP=%.1f hp=%.1f loss=%.1f ")
                TEXT("flasks=%d used=%d alive=%d station=%d near=%d walk=%.2f x=%.0f y=%.0f outcome=%s stage=%s\n"),
                *Weapon.ToString(),Rank,Coffer?TEXT("coffer"):TEXT("standard"),Seed,Room.Depth,Room.Index+1,
                Delay,Room.Seed,Room.Layout,int32(Room.Treasure),int32(Room.Boss),*Kind,Count,EnemyHP,EnemyPower,
                Frames*Dt,Pressure*Dt,Overlap*Dt,Dealt,StartHP,EndHP,Loss,Flasks,Used,Alive,Station,Near,
                Walk*Dt,At.X,At.Y,Outcome,StageName);
            if(Fault){++Errors;break;}
            if(FightStall||DoorStall){++Stalls;break;}
            if(Fallen){++Losses;break;}
            ++Wins;
            if(Bank){++Deposits;break;}
        }
        Home->Return();
    }
    const bool Pass=Stalls==0&&Errors==0&&Runs==Deposits+Losses;
    Report+=FString::Printf(TEXT("%s crypt sweep runs=%d rooms=%d wins=%d losses=%d deposits=%d stalls=%d errors=%d\n"),
        Pass?TEXT("PASS"):TEXT("FAILED"),Runs,Rooms,Wins,Losses,Deposits,Stalls,Errors);
    return Pass;
}

#include "Delve.h"
#include "DelveHUD.h"
#include "CryptChoice.h"
#include "CryptChest.h"

// Exercise ordinary controller orders, room changes and extraction on the
// same fixed clock as the playable game. No disk or street profile is used.
bool FDelve::VerifyExpedition(FString& Report)
{
    bool Pass=true;
    int32 Checks=0;
    const auto Expect=[&](bool Success,const FString& What)
    {
        ++Checks;
        if(!Success){Pass=false;Report+=TEXT("FAILED expedition ")+What+TEXT("\n");}
    };
    if(!FCryptChest::VerifyLayout(Report))Pass=false;
    Expect(FCryptChoice::ShownGain(131.2f,FCryptChoice::OnEntry(131.2f,140.f,false))==8&&
        FCryptChoice::ShownGain(139.8f,140.f)==0&&FCryptChoice::ShownGain(57.f,78.f)==21&&
        FCryptChoice::Rest(131.2f,140.f,false).StartsWith(TEXT("+8 "))&&
        FCryptChoice::Rest(131.2f,140.f,true).StartsWith(TEXT("+8 ")),
        TEXT("bell forecast and pulse use displayed health at the cap"));
    Expect(FCryptChoice::PalaceEntrance(1150,false).Reward==FCryptLoot{1,2,0,0}&&
        FCryptChoice::PalaceEntrance(1151,true).Reward==FCryptLoot{2,4,1,0}&&
        FCryptChoice::PalaceEntrance(1155,true).Reward==FCryptLoot{2,2,1,0},
        TEXT("the winch shows the exact patrol reward including low silver rolls"));
    for(bool Compact:{false,true})for(bool Narrow:{false,true})for(bool Carrying:{false,true})
    {
        const float Extra=Carrying?DelveHUD::WeaponRow:0.f;
        const float Heading=DelveHUD::HeadingTop(Compact,Narrow,Extra);
        const float Bottom=(Compact?90.f:108.f)+Extra;
        const float Alert=DelveHUD::NoticeTop(Compact,Narrow,Extra);
        const float LastAlert=Alert+2*DelveHUD::NoticeStep+38.f;
        const float Cards=(Narrow?1000.f:760.f)-18.f-DelveHUD::RouteHeight(Narrow);
        Expect((!Narrow||Heading>=Bottom+6)&&Alert>=Bottom+6&&Alert>=Heading+(Compact?48:78)+8&&
            LastAlert+68<Cards,TEXT("satchel, reward, save retry and withdrawal leave room for three doors"));
    }
    for(int32 Kit=0;Kit<FCryptProfile::WeaponCount;++Kit)
    {
        const bool Starter=Kit<=1;
        FCryptProfile Disk;
        Disk.Serial=Kit;
        Disk.Equipped=Kit;
        Disk.Ranks[Kit]=Starter?1:3;
        bool Writable=true;
        auto Home=MakeShared<FCryptRun>(Disk,[&](FCryptProfile& Copy)
        {
            if(!Writable||!CryptLoot::Valid(Copy)||Copy.Revision!=Disk.Revision)return false;
            ++Copy.Revision;
            Disk=Copy;
            return true;
        });
        if(!Home->Depart()){Expect(false,TEXT("could not start a new descent"));continue;}
        FYard Game;
        FDelve D(Game);
        D.Begin(EDelveMode::Pack,"mace",false,Home);
        auto& State=D.V;
        auto& H=Game.Fighters[0];
        const FString Name=H.Weapon().ToString();
        Expect(State.Expedition&&State.Room.Layout>0&&State.Phase==EDelvePhase::Ready&&State.Room.Depth==1&&
            H.Weapon()==CryptLoot::Weapon(Kit)&&State.Pack.Serial==Disk.Serial&&
            !Game.SaveEnabled&&State.Mode==EDelveMode::Passage,Name+TEXT(" loft loadout"));
        Expect(DelveHUD::Pick(State,1160,760,260,614)=="go"&&
            DelveHUD::Pick(State,1160,760,414,377).IsNone(),Name+TEXT(" briefing"));
        FDelveInput Select;
        Select.Weapon=Select.Mode=1;
        D.Play(Select,1.f/30);
        Expect(H.Weapon()==CryptLoot::Weapon(Kit)&&State.Mode==EDelveMode::Passage,Name+TEXT(" no practice kits"));
        Expect(D.RouteOpen&&State.Phase==EDelvePhase::Ready,Name+TEXT(" map before combat"));
        D.Play(Select,1.f/30);
        Expect(!D.RouteOpen&&!D.Tune.Open&&!State.Help,Name+TEXT(" close floor map"));
        D.Tune.Change(0,1,1,false);
        Expect(D.Tune.Power==100,Name+TEXT(" damage tuning locked"));
        FDelveInput Go;
        Go.Go=true;
        D.Play(Go,1.f/30);
        const float BeforeMap=State.Clock;
        const auto Contents=State.Pack.Carried;
        D.Play(Select,1.f/30);
        for(int32 I=0;I<90;++I)D.Play(Go,1.f/30);
        Expect(D.RouteOpen&&State.Clock==BeforeMap&&State.Pack.Carried==Contents&&
            State.Phase==EDelvePhase::Fight&&D.CloseOverlay()&&!D.CloseOverlay(),Name+TEXT(" map pauses fight"));
        int32 Rooms=0,Frames=0;
        bool FailedWrite=false;
        const bool Risk=Kit==1;
        FCryptChoice Pending;
        auto MapChoice=FCryptChoice::Preview(State.Pack,State.Room,false,Risk);
        for(;Frames<5400;++Frames)
        {
            if(State.Phase==EDelvePhase::Won||State.Phase==EDelvePhase::Fallen)break;
            if(State.Phase!=EDelvePhase::Offer){D.Play(D.Pilot(false),1.f/30);continue;}
            const bool Bank=!Starter||State.Room.Depth==2;
            const int32 Station=Bank?1:Risk&&Rooms==0?3:2;
            auto Intent=D.Pilot(Bank,Station);
            if(!Intent.Go){D.Play(Intent,1.f/30);continue;}
            Expect(!State.Found.Empty()&&State.Pack.LastSlot==State.Room.Index&&
                State.Pack.Deepest==State.Room.Depth&&State.Near==Station,Name+TEXT(" one drop and selected door"));
            for(int32 Id:{1,2,3})
            {
                const auto Selected=DelveHUD::Pick(State,1160,760,Id==1?201:Id==2?959:580,717);
                Expect((Selected=="go")==(Station==Id),Name+TEXT(" only the nearby door can be clicked"));
            }
            const auto Claim=State.Pack;
            if(Rooms>0)Expect(Pending.Room.Seed==State.Room.Seed&&Pending.Reward==State.Found&&
                Pending.Weapon==Claim.LastWeapon,Name+TEXT(" door forecast matches the defeated room"));
            // A failed deposit retries in this same room. Only replace the
            // expected reward when the pilot actually chooses a new fight.
            if(!Bank)
            {
                Pending=FCryptChoice::Preview(State.Pack,State.Room,true,Station==3);
                Expect(MapChoice.Room.Seed==Pending.Room.Seed&&!Pending.Reward.Empty()&&
                    MapChoice.Reward==Pending.Reward&&MapChoice.Weapon==Pending.Weapon&&Claim==State.Pack,
                    Name+TEXT(" map and cleared exit preview agree without granting loot"));
            }
            const auto Before=State.Pack.Carried;
            const auto Room=State.Room;
            const int32 Flasks=State.Flasks;
            const float HP=H.HP;
            if(Bank&&!FailedWrite)
            {
                Writable=false;
                D.Play(Intent,1.f/30);
                Expect(State.Phase==EDelvePhase::Offer&&State.SaveFailed&&State.Pack.Carried==Before&&
                    !Home->Secured()&&Disk.Chest.Empty()&&Claim==State.Pack,Name+TEXT(" retry failed extraction"));
                for(int32 I=2;I<FCryptProfile::WeaponCount;++I)
                    if(CryptLoot::FoundWeapon(Claim,I))Expect(!Disk.Ranks[I],Name+TEXT(" no free unlock on write error"));
                FailedWrite=Writable=true;
                continue;
            }
            D.Play(Intent,1.f/30);
            ++Rooms;
            if(!Bank)
            {
                const float Expected=FMath::Min(H.Stats.HP,HP+(Station==2?.15f*H.Stats.HP:0.f));
                Expect(State.Phase==EDelvePhase::Fight&&State.Room.Treasure==(Station==3)&&
                    State.Room.Depth==Room.Depth+(Room.Boss?1:0)&&State.Room.Index==(Room.Boss?0:Room.Index+1)&&
                    State.Room.Seed!=Room.Seed&&State.Pack.Carried==Before&&Disk.Chest.Empty()&&
                    State.Flasks==Flasks+(Room.Boss?1:0)&&FMath::IsNearlyEqual(H.HP,Expected,.01f),
                    Name+TEXT(" preserve supplies across a door"));
                MapChoice=FCryptChoice::Preview(State.Pack,State.Room,false,false);
            }
        }
        Report+=FString::Printf(TEXT("crypt walk %s frames=%d rooms=%d floor=%d room=%d phase=%d HP=%.1f foes=%d at %.0f %.0f\n"),
            *Name,Frames,Rooms,State.Room.Depth,State.Room.Index,int32(State.Phase),H.HP,State.Alive,H.Feet.X,H.Feet.Y);
        Expect(State.Phase==EDelvePhase::Won&&Home->Secured()&&Disk.Returns==1&&
            Disk.Chest==State.Pack.Carried&&Disk.Receipt==Disk.Chest&&FailedWrite&&
            (!Starter||(Disk.BestFloor==2&&Disk.Chest.Trophies==1&&Disk.Chest.Amber>=(Risk?2:1))),
            Name+TEXT(" carry loot back to the loft"));
        Expect(CryptLoot::DropCount(State.Pack)==int32(Starter)&&Disk.Equipped==Kit&&
            Home->Start()==State.Pack,Name+TEXT(" weapon receipt follows extraction"));
        for(int32 I=2;I<FCryptProfile::WeaponCount;++I)
            if(CryptLoot::FoundWeapon(State.Pack,I))Expect(Disk.Ranks[I]==1,Name+TEXT(" banked weapon ready"));
        Home->Return();
        if(Kit!=0)continue;
        const bool Started=Home->Change(0,true)&&Home->Depart();
        Expect(Started,TEXT("forge a better sword and leave again"));
        if(!Started)continue;
        FYard Again;
        FDelve Loss(Again);
        Loss.Begin(EDelveMode::Passage,"longbow",false,Home);
        Expect(Again.Fighters[0].Weapon()=="sword"&&Loss.RankPower>1&&Loss.RankGuard<1,
            TEXT("improvement follows the sword into the next run"));
        const auto Banked=Disk;
        Loss.Play(Go,1.f/30);
        for(int32 I=0;I<3000&&Loss.V.Pack.Carried.Empty();++I)Loss.Play(Loss.Pilot(false),1.f/30);
        for(int32 I=0;I<1200&&Loss.V.Phase==EDelvePhase::Offer;++I)Loss.Play(Loss.Pilot(false),1.f/30);
        for(int32 I=0;I<5400&&Loss.V.Phase==EDelvePhase::Fight;++I)Loss.Play({},1.f/30);
        Expect(Loss.V.Phase==EDelvePhase::Fallen&&!Loss.V.Pack.Carried.Empty()&&!Home->Secured()&&Banked==Disk,
            TEXT("death with a full satchel leaves the previous deposit intact"));
        Home->Return();
        Expect(!Home->Secure(Loss.V.Pack),TEXT("no recovery of a lost satchel"));
    }
    Report+=FString::Printf(TEXT("%s expedition checks=%d\n"),Pass?TEXT("PASS"):TEXT("FAILED"),Checks);
    return Pass;
}

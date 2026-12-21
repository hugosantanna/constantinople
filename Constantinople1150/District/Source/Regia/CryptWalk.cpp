#include "CryptResident.h"
#include "CryptStore.h"
#include "Delve.h"
#include "DelveDoor.h"
#include "DistrictMode.h"
#include "PauseMenu.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"

// Takes run only with the separate unattended profile checked in BeginPlay.
// Drive the normal street, menus and interactions. In combat the existing
// walker supplies aim and move orders, never teleports or deals test damage.
struct FCryptResident::FReplay
{
    FCryptProfile Before;
    FKey Release;
    int32 Cleared=0,Wait=0,ChoiceAt=0,Result=0,Home=0;
    bool Done=false;
};

void FCryptResident::Rehearse(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    const int32 F=M.FilmFrame;
    const bool Loading=M.FilmShot=="TestExpeditionLoad";
    if(F==-110)M.SetLight(FParse::Param(FCommandLine::Get(),TEXT("YardNight")));
    if(F<0)return;
    if(!Replay)Replay=MakeShared<FReplay>();
    auto& T=*Replay;
    auto& Log=M.FilmNotes;
    const auto Check=[&](bool OK,const TCHAR* Action)
    {
        Log+=FString::Printf(TEXT("%s %d crypt %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Action);
    };
    if(!Run){if(!F)Check(false,TEXT("save readable"));return;}
    if(F==M.FilmLength-1)
    {
        const bool Good=T.Done&&!Log.Contains(TEXT("FAILED"));
        Log+=Good?TEXT("PASS expedition walk\n"):TEXT("FAILED expedition walk\n");
        return;
    }
    const auto& Profile=Run->Read();
    const auto Send=[&](FKey Key,bool Pressed)
    {
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,Pressed?IE_Pressed:IE_Released,Pressed?1.f:0.f));
    };
    if(T.Release.IsValid()){Send(T.Release,false);T.Release=FKey();}
    const auto Tap=[&](FKey Key){Send(Key,true);T.Release=Key;};
    if(F==0)
    {
        T.Before=Profile;
        Check(AtHome(V)&&!M.Yard&&!M.Journal&&!M.Chapter&&!M.Arrival&&!M.SessionOutfit&&M.StreetGear.IsEmpty(),
            TEXT("resident upstairs"));
        if(Loading)Check(Profile.Returns==1&&Profile.BestFloor>=2&&Profile.Equipped==1&&
            Profile.Ranks[1]==2&&Profile.Chest.Trophies==1&&!Profile.Receipt.Empty(),TEXT("saved rank and trophies"));
        else Check(Profile==FCryptProfile{},TEXT("fresh chest"));
    }
    if(F==6)Tap(Loading?EKeys::Gamepad_DPad_Up:EKeys::I);
    if(F==12)Check(Chest.Open&&Chest.Selected==Profile.Equipped&&Chest.Pad==Loading,TEXT("chest controls"));
    if(F==17)Tap(Loading?EKeys::Gamepad_DPad_Down:EKeys::Down);
    if(F==21)Tap(Loading?EKeys::Gamepad_DPad_Up:EKeys::Enter);
    if(F==29)Check(Chest.Open&&Profile.Equipped==1&&Chest.Selected==1,TEXT("longsword selected"));
    if(F==36)Tap(Loading?EKeys::Gamepad_FaceButton_Right:EKeys::Escape);
    if(F==44)Check(!Chest.Open&&!PC.bShowMouseCursor&&!M.PauseMenu->Open,TEXT("loft input restored"));
    if(F==51)Tap(EKeys::Y);
    if(F==66)Check(M.bGroveReturn&&!FDelveDoor::Here(M,V),TEXT("south wing"));
    if(F==68||F==118){Send(EKeys::LeftShift,F==68);Send(EKeys::W,F==68);}
    if(F==125)Check(FDelveDoor::Here(M,V)&&!M.Yard,TEXT("landing on foot"));
    if(F==127)Tap(Loading?EKeys::Gamepad_FaceButton_Bottom:EKeys::E);
    if(F<133)return;
    auto* Game=M.Yard.Get();
    auto* D=Game?Game->Vault.Get():nullptr;
    if(F==133)Check(D&&D->V.Expedition&&D->V.Phase==EDelvePhase::Ready&&D->V.Room.Layout>0&&
        D->V.Room.Depth==1&&D->V.Room.Index==0&&Game->Fighters[0].Weapon()=="longsword"&&
        !Game->SaveEnabled&&Game->ProfileFile.IsEmpty()&&Run->Away()&&
        (Loading?D->RankPower>1.f&&D->RankRecovery<1.f:D->RankPower==1.f),TEXT("briefing and fitted weapon"));
    if(F==135)Tap(EKeys::Right);
    if(F==138)Tap(EKeys::Tab);
    if(F==141)Tap(EKeys::F2);
    if(F==144)Check(D&&D->Tune.Open&&D->Tune.Expedition,TEXT("expedition display options"));
    if(F==146)Tap(EKeys::Escape);
    if(F==151)Check(D&&!D->Tune.Open&&!M.PauseMenu->Open&&D->V.Mode==EDelveMode::Passage&&
        Game->Fighters[0].Weapon()=="longsword",TEXT("no practice kit changes"));
    if(F==154)Tap(EKeys::Escape);
    if(F==158)Check(M.PauseMenu->Open&&M.PauseMenu->View.Expedition,TEXT("pause in the crypt"));
    if(F==160)Tap(EKeys::Escape);
    if(F==170)Tap(Loading?EKeys::Gamepad_FaceButton_Top:EKeys::F);
    // The controller consumes a simulated press on its next input pass.
    // Give it the release frame too before the pilot takes over again.
    if(F<172)return;
    if(F==172)Check(D&&D->V.Phase==EDelvePhase::Fight,TEXT("first encounter"));
    if(D)
    {
        auto& S=D->V;
        if(T.ChoiceAt)
        {
            if(F==T.ChoiceAt+1)return;
            if(S.Phase==EDelvePhase::Offer)
            {
                if(F==T.ChoiceAt+2)Check(false,TEXT("door command consumed"));
                return;
            }
            T.ChoiceAt=0;
        }
        if(S.Phase==EDelvePhase::Won||S.Phase==EDelvePhase::Fallen)
        {
            Game->Playback=false;
            if(!T.Result)
            {
                T.Result=F;
                if(Loading)Check(S.Phase==EDelvePhase::Fallen&&!S.Pack.Carried.Empty()&&T.Cleared==1&&
                    !Run->Secured()&&Profile.Chest==T.Before.Chest,TEXT("lost satchel"));
                else Check(S.Phase==EDelvePhase::Won&&Profile.BestFloor==2&&Profile.Chest==S.Pack.Carried&&
                    Profile.Chest.Trophies==1&&T.Cleared>=3&&Run->Secured(),TEXT("banked at stairs"));
            }
            if(F==T.Result+39)Tap(EKeys::F);
            return;
        }
        if(S.Phase!=EDelvePhase::Fight&&S.Phase!=EDelvePhase::Offer)return;
        Game->Playback=true;
        const int32 Choice=Loading?2:S.Room.Depth>=2?1:S.Room.Index==0?3:2;
        auto Frame=Loading&&T.Cleared>0&&S.Phase==EDelvePhase::Fight?FDelveInput{}:D->Pilot(false,Choice);
        if(S.Phase==EDelvePhase::Offer)
        {
            if(++T.Wait==1)
            {
                ++T.Cleared;
                Log+=FString::Printf(TEXT("crypt room %d floor=%d slot=%d count=%d layout=%d theme=%d boss=%d treasure=%d kills=%d hp=%.1f iron=%d silver=%d amber=%d bells=%d\n"),
                    F,S.Room.Depth,S.Room.Index,S.Room.Count,S.Room.Layout,S.Room.Theme,int32(S.Room.Boss),
                    int32(S.Room.Treasure),S.Kills,Game->Fighters[0].HP,S.Pack.Carried.Iron,S.Pack.Carried.Silver,
                    S.Pack.Carried.Amber,S.Pack.Carried.Trophies);
                Check(!S.Found.Empty()&&S.Pack.Deepest==S.Room.Depth&&S.Pack.LastSlot==S.Room.Index&&
                    Profile.Chest==T.Before.Chest&&S.Room.Treasure==(!Loading&&S.Room.Depth==1&&S.Room.Index==1),
                    TEXT("room loot at risk"));
            }
            if(T.Wait<26)Frame={};
            if(Frame.Go)
            {
                Check(S.Near==Choice,TEXT("reach chosen station"));
                Log+=FString::Printf(TEXT("crypt choice %d station=%d\n"),F,Choice);
                T.Wait=0;T.ChoiceAt=F;
                Game->Playback=false;
                Tap(Loading?EKeys::Gamepad_FaceButton_Top:EKeys::F);
                return;
            }
        }
        int32 W=0,H=0;
        PC.GetViewportSize(W,H);
        D->Play(Frame,1.f/30,H?float(W)/H:16.f/9.f);
        return;
    }
    if(!T.Result)return;
    if(!T.Home)T.Home=F;
    const int32 At=F-T.Home;
    if(At==12)Check(AtHome(V)&&!M.bGroveReturn&&!M.Yard&&!Run->Away()&&!PC.bShowMouseCursor,
        TEXT("loft after expedition"));
    if(At==20)Tap(EKeys::I);
    if(At==29)Check(Chest.Open&&Chest.Selected==1,TEXT("inspect home chest"));
    if(At==49&&!Loading)Tap(EKeys::F);
    if(At==62)
    {
        FCryptProfile Saved;
        Check(CryptStore::Load(Saved)==CryptStore::ELoad::Loaded&&Profile==Saved&&Saved.Returns==1&&
            Saved.Ranks[1]==2&&Saved.Equipped==1&&Saved.Chest.Iron+1==Saved.Receipt.Iron&&
            (!Loading||(Saved.Chest==T.Before.Chest&&Saved.Receipt==T.Before.Receipt&&Saved.Serial==T.Before.Serial+1)),
            Loading?TEXT("chest protected after death"):TEXT("forge paid once"));
    }
    if(At==89)Tap(EKeys::I);
    if(At==98)
    {
        T.Done=!Chest.Open&&!M.Yard&&AtHome(V)&&!M.PauseMenu->Open;
        Check(T.Done,TEXT("ready to leave again"));
    }
}

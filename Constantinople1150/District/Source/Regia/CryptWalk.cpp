#include "CryptResident.h"
#include "CryptRoute.h"
#include "Components/CapsuleComponent.h"
#include "CryptStore.h"
#include "Delve.h"
#include "YardAudio.h"
#include "Misc/ScopeExit.h"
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
    TSharedPtr<FYardAudio> Track;
    bool Record=false;
    int32 Cleared=0,Wait=0,ChoiceAt=0,Result=0,Home=0;
    int32 StreetFrames=0;
    double Travel=0;
    FVector Last=FVector::ZeroVector;
    int32 Prize=INDEX_NONE;
    uint32 Prizes=0;
    bool Done=false,Sprint=false,Gap=false,Foot=false;
};

void FCryptResident::Rehearse(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    int32 F=M.FilmFrame;
    const bool Loading=M.FilmShot=="TestExpeditionLoad";
    if(F==-110)M.SetLight(FParse::Param(FCommandLine::Get(),TEXT("YardNight")));
    if(F<0)return;
    const bool Deep=FParse::Param(FCommandLine::Get(),TEXT("CryptDeep"));
    int32 PalaceSeed=0;
    const bool Workshop=FParse::Value(FCommandLine::Get(),TEXT("DaphneSeed="),PalaceSeed)&&PalaceSeed>0;
    if(Deep&&(Loading||Workshop||FParse::Param(FCommandLine::Get(),TEXT("ExpeditionWalk"))))
    {
        if(!F)M.FilmNotes+=TEXT("FAILED CryptDeep needs a fresh Bell Vault shortcut take\n");
        return;
    }
    if(Workshop)
    {
        WalkPalace(M,V,PC,PalaceSeed);
        return;
    }
    if(!Replay)Replay=MakeShared<FReplay>();
    auto& T=*Replay;
    auto& Log=M.FilmNotes;
    if(!F)T.Record=FParse::Param(FCommandLine::Get(),TEXT("ExpeditionAudio"));
    // The vault exists for only the middle of a take. Keep its dry recorder
    // until the last frame so the export aligns even after returning home.
    if(T.Record&&!T.Track&&M.Yard)T.Track=M.Yard->Audio;
    ON_SCOPE_EXIT
    {
        if(T.Track)T.Track->Capture(M.FilmFrame,M.FilmLength,M.FilmFolder);
    };
    const auto Check=[&](bool OK,const TCHAR* Action)
    {
        Log+=FString::Printf(TEXT("%s %d crypt %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),M.FilmFrame,Action);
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
        if(Loading)
        {
            int32 Owned=0;
            for(int32 I=2;I<FCryptProfile::WeaponCount;++I)
                if(Profile.Ranks[I]){++Owned;T.Prize=I;}
            Check(Owned==1&&Profile.Ranks[T.Prize]==1,TEXT("saved boss weapon"));
        }
        if(Loading)Check(Profile.Returns==1&&Profile.BestFloor>=2&&Profile.Equipped==1&&
            Profile.Ranks[1]==2&&Profile.Chest.Trophies==1&&!Profile.Receipt.Empty(),TEXT("saved rank and trophies"));
        else
        {
            FCryptProfile Expected;
            const bool Arrived=FParse::Param(FCommandLine::Get(),TEXT("TestSavedArrival"));
            if(Arrived)Expected.Revision=1;
            Check(Profile==Expected,Arrived?TEXT("saved arrival at the bakery"):TEXT("fresh chest"));
        }
    }
    if(F==6)Tap(Loading?EKeys::Gamepad_DPad_Up:EKeys::I);
    if(F==12)Check(Chest.Open&&Chest.Selected==Profile.Equipped&&Chest.Pad==Loading,TEXT("chest controls"));
    if(F==17)Tap(Loading?EKeys::Gamepad_DPad_Down:EKeys::Down);
    if(F==21)Tap(Loading?EKeys::Gamepad_DPad_Up:EKeys::Enter);
    if(F==29)Check(Chest.Open&&Profile.Equipped==1&&Chest.Selected==1,TEXT("longsword selected"));
    if(F==36)Tap(Loading?EKeys::Gamepad_FaceButton_Right:EKeys::Escape);
    if(F==44)Check(!Chest.Open&&!PC.bShowMouseCursor&&!M.PauseMenu->Open,TEXT("loft input restored"));
    // The longer take follows exactly the same bearing shown by the HUD.
    // Turn the camera and press movement keys. City collisions, pedestrians
    // and physical stairs remain active, with no waypoint teleports.
    if(F==0)T.Foot=FParse::Param(FCommandLine::Get(),TEXT("ExpeditionWalk"));
    if(T.Foot)
    {
        if(F>=51&&!T.StreetFrames)
        {
            const FVector Feet=V.GetActorLocation()-FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
            const auto Step=CryptRoute::Guide(Feet,M.bPortuguese);
            const auto Aim=Step.Target-Feet;
            const double Stride=F==51?0.:FVector::Dist2D(Feet,T.Last);
            T.Travel+=Stride;
            T.Last=Feet;
            if(!T.Gap&&(!Step.Nearby||Stride>40.||M.bGroveReturn))
            {
                T.Gap=true;Check(false,TEXT("stay on the walking route"));
            }
            if(F%90==51)Log+=FString::Printf(TEXT("crypt street %d left=%d at=%s target=%s\n"),
                F,Step.Metres,*Feet.ToString(),*Step.Target.ToString());
            if(!FDelveDoor::Here(M,V))
            {
                PC.SetControlRotation(FRotator(Aim.Z<-22.?-19.:-6.,Aim.Rotation().Yaw,0.));
                if(F==51)Send(EKeys::W,true);
                const bool Sprint=Aim.Size2D()>98.&&Step.Metres>6;
                if(Sprint!=T.Sprint){T.Sprint=Sprint;Send(EKeys::LeftShift,Sprint);}
                return;
            }
            Check(!T.Gap&&T.Travel>26500.&&T.Travel<32000.,TEXT("loft to crypt without shortcut"));
            Log+=FString::Printf(TEXT("crypt travelled %d cm=%.1f\n"),F,T.Travel);
            T.StreetFrames=F-119;
            Send(EKeys::W,false);Send(EKeys::LeftShift,false);
        }
        F-=T.StreetFrames;
    }
    else
    {
        if(F==51)Tap(EKeys::Y);
        if(F==66)Check(M.bGroveReturn&&!FDelveDoor::Here(M,V),TEXT("south wing"));
        if(F==68||F==118){Send(EKeys::LeftShift,F==68);Send(EKeys::W,F==68);}
    }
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
    if(F==138)Tap(Loading?EKeys::Gamepad_DPad_Down:EKeys::Tab);
    if(F==140)Check(D&&D->RouteOpen&&D->V.Phase==EDelvePhase::Ready,TEXT("map before descent"));
    if(F==141)Tap(EKeys::F2);
    if(F==144)Check(D&&!D->RouteOpen&&D->Tune.Open&&D->Tune.Expedition,TEXT("expedition display options"));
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
                else if(Deep)
                {
                    bool Stored=S.Phase==EDelvePhase::Won&&S.Room.Depth==4&&S.Room.Boss&&Run->Secured()&&
                        Profile.BestFloor==4&&Profile.Chest==S.Pack.Carried&&Profile.Receipt==Profile.Chest&&
                        Profile.Chest.Trophies==4&&T.Prizes==S.Pack.FoundMask&&CryptLoot::DropCount(S.Pack)==4;
                    for(int32 I=2;I<FCryptProfile::WeaponCount;++I)
                        Stored&=Profile.Ranks[I]==int32((T.Prizes>>I)&1u);
                    Check(Stored,TEXT("four guardians banked at stairs"));
                }
                else Check(S.Phase==EDelvePhase::Won&&Profile.BestFloor==2&&Profile.Chest==S.Pack.Carried&&
                    Profile.Chest.Trophies==1&&T.Cleared>=3&&Run->Secured()&&T.Prize>=2&&T.Prize<FCryptProfile::WeaponCount&&
                    Profile.Ranks[T.Prize]==1&&Profile.Equipped==1,TEXT("banked at stairs"));
            }
            if(F==T.Result+39)Tap(EKeys::F);
            return;
        }
        if(S.Phase!=EDelvePhase::Fight&&S.Phase!=EDelvePhase::Offer)return;
        Game->Playback=true;
        // A fresh serial-one run takes the bell at every exit until the fourth duel.
        const int32 Choice=Deep?(S.Room.Depth==4&&S.Room.Boss?1:2):
            Loading?2:S.Room.Depth>=2?1:S.Room.Index==0?3:2;
        auto Frame=Loading&&T.Cleared>0&&S.Phase==EDelvePhase::Fight?FDelveInput{}:D->Pilot(false,Choice);
        if(S.Phase==EDelvePhase::Offer)
        {
            if(++T.Wait==1)
            {
                ++T.Cleared;
                Log+=FString::Printf(TEXT("crypt room %d floor=%d slot=%d count=%d layout=%d theme=%d boss=%d treasure=%d kills=%d hp=%.1f iron=%d silver=%d amber=%d bells=%d\n"),
                    M.FilmFrame,S.Room.Depth,S.Room.Index,S.Room.Count,S.Room.Layout,S.Room.Theme,int32(S.Room.Boss),
                    int32(S.Room.Treasure),S.Kills,Game->Fighters[0].HP,S.Pack.Carried.Iron,S.Pack.Carried.Silver,
                    S.Pack.Carried.Amber,S.Pack.Carried.Trophies);
                if(S.Room.Boss)
                {
                    if(Deep)
                    {
                        // Record the actual victim and require the player's lethal hit.
                        const auto* Boss=D->Foes.Num()==1?&D->Foes[0]:nullptr;
                        const bool Killed=Boss&&Boss->Info.Boss&&Boss->Body.HP<=0&&S.Alive==0&&
                            S.Pulses.ContainsByPredicate([Boss](const FDelvePulse& P)
                            {return P.Kind=="kill"&&P.Actor==0&&P.Target==Boss->Info.Id&&P.Amount>0;});
                        Check(Killed,TEXT("guardian defeated"));
                        if(Killed)Log+=FString::Printf(TEXT("crypt guardian %d floor=%d kind=%s layout=v%d\n"),
                            M.FilmFrame,S.Room.Depth,*Boss->Body.Creature.ToString(),CryptLayout::Version);
                    }
                    T.Prize=S.Pack.LastWeapon;
                    Check(T.Prize>=2&&T.Prize<FCryptProfile::WeaponCount&&
                        CryptLoot::FoundWeapon(S.Pack,T.Prize)&&!Profile.Ranks[T.Prize],TEXT("boss weapon at risk"));
                    if(T.Prize>=2&&T.Prize<FCryptProfile::WeaponCount)
                    {
                        T.Prizes|=1u<<T.Prize;
                        Log+=FString::Printf(TEXT("crypt drop %d weapon=%s\n"),M.FilmFrame,*CryptLoot::Weapon(T.Prize).ToString());
                    }
                }
                Check(!S.Found.Empty()&&S.Pack.Deepest==S.Room.Depth&&S.Pack.LastSlot==S.Room.Index&&
                    Profile.Chest==T.Before.Chest&&S.Room.Treasure==(!Loading&&!Deep&&S.Room.Depth==1&&S.Room.Index==1),
                    TEXT("room loot at risk"));
            }
            if(T.Cleared==1&&T.Wait>=11&&T.Wait<=22)
            {
                Game->Playback=false;
                if(T.Wait==11)Tap(Loading?EKeys::Gamepad_DPad_Down:EKeys::Tab);
                if(T.Wait==15)Check(D->RouteOpen&&Profile.Chest==T.Before.Chest,TEXT("preview doors safely"));
                if(T.Wait==19)Tap(Loading?EKeys::Gamepad_FaceButton_Right:EKeys::Escape);
                if(T.Wait==22)Check(!D->RouteOpen&&!M.PauseMenu->Open,TEXT("resume at doors"));
                return;
            }
            // Allow the delayed trophy cue to play even if the duel ends beside the exit.
            if(T.Wait<(Deep&&S.Room.Boss?42:26))Frame={};
            if(Frame.Go)
            {
                Check(S.Near==Choice,TEXT("reach chosen station"));
                Log+=FString::Printf(TEXT("crypt choice %d station=%d\n"),M.FilmFrame,Choice);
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
    if(At==29)Check(Chest.Open&&Chest.Selected==1&&T.Prize>=2&&T.Prize<FCryptProfile::WeaponCount&&
        Profile.Ranks[T.Prize]==1&&Chest.NewWeapons==T.Prizes,TEXT("inspect home chest"));
    if(At==49&&!Loading&&!Deep)Tap(EKeys::F);
    if(At==62)
    {
        FCryptProfile Saved;
        const bool Reloaded=CryptStore::Load(Saved)==CryptStore::ELoad::Loaded&&Profile==Saved&&Saved.Returns==1;
        if(Deep)Check(Reloaded&&Saved.Serial==1&&Saved.LastDeposit==1&&Saved.Equipped==1&&Saved.Ranks[1]==1&&
            Saved.Chest==Saved.Receipt&&Saved.Chest.Trophies==4,TEXT("four trophies saved at home"));
        else Check(Reloaded&&
            Saved.Ranks[1]==2&&T.Prize>=2&&T.Prize<FCryptProfile::WeaponCount&&Saved.Ranks[T.Prize]==1&&Saved.Equipped==1&&Saved.Chest.Iron+1==Saved.Receipt.Iron&&
            (!Loading||(Saved.Chest==T.Before.Chest&&Saved.Receipt==T.Before.Receipt&&Saved.Serial==T.Before.Serial+1)),
            Loading?TEXT("chest protected after death"):TEXT("forge paid once"));
    }
    if(At==89)Tap(EKeys::I);
    if(At==102||At==124){Send(EKeys::W,At==102);Send(EKeys::A,At==102);}
    if(At==132)
    {
        Check(!M.ByBed(V)&&AtHome(V)&&!Chest.Open,TEXT("beside the chest"));
        Tap(Loading?EKeys::Gamepad_FaceButton_Bottom:EKeys::E);
    }
    if(At==139)Check(Chest.Open&&Chest.Pad==Loading,TEXT("use physical chest"));
    if(At==144)Tap(Loading?EKeys::Gamepad_FaceButton_Right:EKeys::Escape);
    if(At==152)
    {
        T.Done=!Chest.Open&&!M.Yard&&AtHome(V)&&!M.PauseMenu->Open;
        Check(T.Done,TEXT("ready to leave again"));
    }
}

#include "CryptResident.h"
#include "DaphneVisit.h"
#include "DaphnePanel.h"
#include "CryptChoice.h"
#include "CryptStore.h"
#include "Delve.h"
#include "DelveGround.h"
#include "DistrictMode.h"
#include "PauseMenu.h"
#include "YardAudio.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/ScopeExit.h"
#include "RHIGlobals.h"

// Invoked only for an isolated TestExpedition take. Use the ordinary input
// queue, including the public J shortcut. Once on the stair, the pilot must
// reach the workshop, capstan and chosen landmark under character movement.
struct FCryptResident::FPalaceReplay
{
    FCryptProfile Before;
    FKey Release;
    TSharedPtr<FYardAudio> Track;
    FVector Last=FVector::ZeroVector;
    int32 Ready=0,Wait=0,Next=0,Cleared=0,Offer=0,Result=0,Back=0,Panel=0;
    double Metres=0.;
    bool Start=false,Moving=false,Rich=false,Retreat=false,Record=false,Done=false,Carry=false;
    bool InitialPT=false,AfterClick=false,Crossed=false;
    bool SawStair=false,SawWorkshop=false,SawWinch=false,SawGoal=false,Returned=false;
};

void FCryptResident::WalkPalace(ADistrictMode& M,AVisitor& V,APlayerController& PC,int32 Seed)
{
    using EStage=FDaphneVisit::EStage;
    using EStop=FDaphneVisit::EStop;
    if(!PalaceReplay)PalaceReplay=MakeShared<FPalaceReplay>();
    auto& T=*PalaceReplay;
    const int32 F=M.FilmFrame;
    auto& Log=M.FilmNotes;
    const bool Load=M.FilmShot=="TestExpeditionLoad";
    const auto Check=[&](bool OK,const TCHAR* Label)
    {
        Log+=FString::Printf(TEXT("%s %d crypt %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Label);
    };
    if(!Run||!Palace){if(!F)Check(false,TEXT("palace profile readable"));return;}
    auto& P=*Palace;
    const auto& Home=Run->Read();
    constexpr int32 Rime=10; // Version-one rack. Two presses up from the longsword.
    const auto Balance=[&](const TCHAR* Stage)
    {
        Log+=FString::Printf(TEXT("daphne carry %s weapon=%s rank=%d iron=%d silver=%d amber=%d bells=%d\n"),
            Stage,*CryptLoot::Weapon(Home.Equipped).ToString(),Home.Ranks[Home.Equipped],
            Home.Chest.Iron,Home.Chest.Silver,Home.Chest.Amber,Home.Chest.Trophies);
    };
    const auto Feet=V.GetActorLocation()-FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    if(!F)
    {
        T.Before=Home;
        T.Rich=FParse::Param(FCommandLine::Get(),TEXT("DaphneRisk"));
        T.Retreat=FParse::Param(FCommandLine::Get(),TEXT("DaphneRetreat"));
        T.Carry=FParse::Param(FCommandLine::Get(),TEXT("DaphneCarry"));
        T.Record=FParse::Param(FCommandLine::Get(),TEXT("ExpeditionAudio"));
        Check(AtHome(V)&&!M.Yard&&!M.Chapter&&!M.Journal&&!M.SessionOutfit,TEXT("resident upstairs"));
        if(T.Carry)
        {
            Check(Load&&Seed==1150&&!T.Rich&&!T.Retreat&&Home.Serial==1&&Home.LastDeposit==1&&
                Home.Returns==1&&Home.BestFloor==2&&Home.Equipped==1&&Home.Ranks[1]==2&&
                Home.Ranks[4]==1&&!Home.Ranks[Rime]&&Home.Chest==FCryptLoot{3,9,2,1}&&
                Home.Receipt==FCryptLoot{4,9,2,1},TEXT("bell vault chest reloaded"));
            Balance(TEXT("loaded"));
        }
        else if(Load)Check(Home.Returns==1&&Home.BestFloor==1&&Home.Equipped==1&&Home.Receipt==Home.Chest&&
            !Home.Chest.Empty()&&Home.Chest.Iron==(T.Rich?2:1)&&Home.Chest.Amber==int32(T.Rich),TEXT("palace chest reloaded"));
        else Check(Home==FCryptProfile{},TEXT("fresh chest"));
        FString Why;
        const bool Good=DaphneTrail::Verify(Why);
        if(!Good)Log+=Why+TEXT("\n");
        Check(Good,TEXT("palace trail graph"));
        Log+=FString::Printf(TEXT("daphne seed=%d rich=%d retreat=%d load=%d\n"),Seed,int32(T.Rich),int32(T.Retreat),int32(Load));
    }
    if(T.Record&&!T.Track&&M.Yard)T.Track=M.Yard->Audio;
    ON_SCOPE_EXIT
    {
        if(T.Track)T.Track->Capture(M.FilmFrame,M.FilmLength,M.FilmFolder);
    };
    if(F==M.FilmLength-1)
    {
        if(!T.Done)Log+=FString::Printf(TEXT("FAILED daphne unfinished at=%s stage=%d frames=%d\n"),
            *Feet.ToString(),int32(P.Stage),F);
        Log+=T.Done&&!Log.Contains(TEXT("FAILED"))?TEXT("PASS expedition walk\n"):TEXT("FAILED expedition walk\n");
        return;
    }
    const auto Send=[&](FKey Key,bool Down)
    {
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,Down?IE_Pressed:IE_Released,Down?1.f:0.f));
    };
    if(T.Release.IsValid()){Send(T.Release,false);T.Release=FKey();}
    const auto Tap=[&](FKey K){Send(K,true);T.Release=K;};
    // On the reload, exercise the advertised pad actions through the player
    // controller. Send the modifier first and hold it through D-pad release.
    const auto Shortcut=[&](int32 Offset)
    {
        if(Load&&Offset==-2)Send(EKeys::Gamepad_RightShoulder,true);
        if(!Offset)Tap(Load?EKeys::Gamepad_DPad_Up:EKeys::J);
        if(Load&&Offset==2)Send(EKeys::Gamepad_RightShoulder,false);
    };
    const FKey ChestKey=Load?EKeys::Gamepad_DPad_Up:EKeys::I;
    const FKey Back=Load?EKeys::Gamepad_FaceButton_Right:EKeys::Escape;
    const FKey Action=Load?EKeys::Gamepad_FaceButton_Bottom:EKeys::E;
    const FKey Right=Load?EKeys::Gamepad_DPad_Right:EKeys::Right;
    const FKey Menu=Load?EKeys::Gamepad_Special_Right:EKeys::Escape;
    const FKey Go=Load?EKeys::Gamepad_FaceButton_Top:EKeys::F;
    const int32 Kit=T.Carry?Rime:1;
    if(F==5)Tap(ChestKey);
    if(F==12)Check(Chest.Open&&Chest.Pad==Load&&Chest.Selected==Home.Equipped,TEXT("home chest available"));
    if(F==16&&!Load)Tap(EKeys::Down);
    if(F==22&&!Load)Tap(EKeys::Enter);
    if(T.Carry&&(F==14||F==18))Tap(EKeys::Gamepad_DPad_Up);
    if(T.Carry&&F==22)
    {
        const bool Ready=!Log.Contains(TEXT("FAILED"))&&Chest.Open&&Chest.Pad&&Chest.Selected==Rime&&
            CryptLoot::Weapon(Rime)=="froststaff"&&
            Home==T.Before&&CryptLoot::Cost(Home,Rime)==FCryptLoot{2,3,1,0}&&CryptLoot::CanImprove(Home,Rime);
        Check(Ready,TEXT("guardian bell permits rime"));
        if(Ready)Tap(Go);
    }
    if(T.Carry&&F==26)
    {
        const bool Paid=Chest.Open&&Chest.Selected==Rime&&Home.Equipped==1&&Home.Ranks[Rime]==1&&
            Home.Chest==FCryptLoot{1,6,1,1}&&Home.Receipt==T.Before.Receipt&&Home.Revision==T.Before.Revision+1;
        Check(Paid,TEXT("rime forged without spending bell"));
        if(Paid)Tap(Action);
    }
    if(F==29)
    {
        Check(Chest.Open&&Home.Equipped==Kit,TEXT("equipped at home"));
        if(T.Carry)
        {
            FCryptProfile Saved;
            Check(CryptStore::Load(Saved)==CryptStore::ELoad::Loaded&&Saved==Home&&Home.Revision==T.Before.Revision+2&&
                Home.Ranks[1]==2&&Home.Ranks[4]==1&&Home.Receipt==T.Before.Receipt,TEXT("rime equipped and saved"));
            Balance(TEXT("equipped"));
            T.Before=Home; // Losing the next satchel must preserve this exact loadout.
        }
    }
    if(F==36)Tap(Back);
    Shortcut(F-50);
    if(F<62||T.Done)return;
    auto* G=M.Yard.Get();
    auto* D=G?G->Vault.Get():nullptr;
    if(D)
    {
        auto& S=D->V;
        if(!T.Ready)
        {
            T.Ready=F;
            const auto Room=FCryptChoice::PalaceEntrance(P.Winch.Seed,T.Rich).Room;
            Check(T.SawStair&&T.SawWorkshop&&T.SawWinch&&T.SawGoal&&T.Metres>42.&&
                S.Expedition&&S.Phase==EDelvePhase::Ready&&G->Fighters[0].Weapon()==(T.Carry?"froststaff":"longsword")&&
                S.Pack.PalaceSeed==uint32(Seed)&&S.Pack.TreasureEntry==T.Rich&&S.Room.Seed==Room.Seed&&
                S.Room.Treasure==T.Rich&&S.Alive==(T.Rich?3:1)&&!G->SaveEnabled&&Run->Away()&&
                Home.Serial==T.Before.Serial+1,TEXT("palace briefing and patrol"));
            Log+=FString::Printf(TEXT("daphne fight %d metres=%.2f layout=%d foes=%d rooms=%d\n"),
                F,T.Metres,S.Room.Layout,S.Alive,S.Room.Count);
        }
        if(F==T.Ready+15)Tap(Load?EKeys::Gamepad_DPad_Down:EKeys::Tab);
        if(F==T.Ready+22)Check(D->RouteOpen&&S.Pad==Load,TEXT("map before descent"));
        if(F==T.Ready+28)Tap(Back);
        if(F==T.Ready+35)Tap(Menu);
        if(F==T.Ready+41)Check(M.PauseMenu->Open&&M.PauseMenu->View.Palace&&M.PauseMenu->View.Pad==Load,TEXT("workshop pause"));
        if(F==T.Ready+46)Tap(Menu);
        if(F==T.Ready+53)Tap(Go);
        if(F<T.Ready+55)return;
        if(F==T.Ready+55)Check(S.Phase==EDelvePhase::Fight,TEXT("first encounter"));
        if(S.Phase==EDelvePhase::Won||S.Phase==EDelvePhase::Fallen)
        {
            G->Playback=false;
            if(!T.Result)
            {
                T.Result=F;
                if(Load)
                    Check(S.Phase==EDelvePhase::Fallen&&T.Cleared==1&&!S.Pack.Carried.Empty()&&
                        !Run->Secured()&&Home.Chest==T.Before.Chest,TEXT("lost satchel"));
                else
                    Check(!T.Retreat&&S.Phase==EDelvePhase::Won&&Home.Chest==S.Pack.Carried&&Home.Returns==1&&
                        Home.Receipt==Home.Chest&&T.Cleared==1&&Run->Secured(),TEXT("banked at stairs"));
            }
            if(F==T.Result+32)Tap(Go);
            return;
        }
        if(F<T.Next)return;
        if(S.Phase!=EDelvePhase::Fight&&S.Phase!=EDelvePhase::Offer)return;
        const int32 Station=Load?2:1;
        G->Playback=true;
        auto Frame=Load&&T.Cleared&&S.Phase==EDelvePhase::Fight?FDelveInput{}:D->Pilot(false,Station);
        Frame.Pad=Load;
        if(Load&&Frame.Pointer)
        {
            // Controller input deliberately cancels click-to-move. Walk around
            // pillars using the same left stick a player would use. A forced
            // position here would hide an unreachable bell or blocked landing.
            const auto& Hero=G->Fighters[0];
            const FVector Goal=Frame.Cursor;
            Frame.Pointer=false;
            if(S.Phase==EDelvePhase::Offer)
            {
                Frame.Press=NAME_None;
                if(!Frame.Go)Frame.Move=DelveGround::Steer(S.Centre,Hero.Feet,Goal,FDelve::HeroSize,S.Room.Layout);
            }
            else
            {
                Frame.Stick=(Goal-Hero.Feet).GetSafeNormal2D();
                if(Frame.Hold&&!FDelve::Ranged(Hero.Weapon())&&
                    FVector::Dist2D(Hero.Feet,Goal)>Hero.Stats.Reach+22.)
                {
                    Frame.Hold=false;
                    Frame.Press=NAME_None;
                    Frame.Move=DelveGround::Steer(S.Centre,Hero.Feet,Goal,FDelve::HeroSize,S.Room.Layout);
                }
            }
        }
        if(S.Phase==EDelvePhase::Offer)
        {
            if(!T.Offer)
            {
                T.Offer=F;
                ++T.Cleared;
                if(T.Carry)Check(G->Fighters[0].Weapon()=="froststaff"&&S.Damage>0&&D->Foes.Num()==1&&
                    D->Foes[0].Body.Creature=="sentinel"&&D->Foes[0].Body.HP<=0,TEXT("rime cleared west patrol"));
                Check(!Run->Secured()&&Home.Chest==T.Before.Chest&&S.Pack.Carried.Iron==(T.Rich?2:1)&&
                    S.Pack.Carried==FCryptChoice::PalaceEntrance(P.Winch.Seed,T.Rich).Reward&&
                    S.Pack.Carried.Amber==int32(T.Rich)&&S.Kills==(T.Rich?3:1),TEXT("room loot at risk"));
                Log+=FString::Printf(TEXT("crypt room %d floor=%d slot=%d count=%d layout=%d theme=%d boss=%d treasure=%d kills=%d hp=%.1f iron=%d silver=%d amber=%d bells=%d\n"),
                    F,S.Room.Depth,S.Room.Index,S.Room.Count,S.Room.Layout,S.Room.Theme,int32(S.Room.Boss),
                    int32(S.Room.Treasure),S.Kills,G->Fighters[0].HP,S.Pack.Carried.Iron,S.Pack.Carried.Silver,
                    S.Pack.Carried.Amber,S.Pack.Carried.Trophies);
            }
            if(T.Retreat&&F>=T.Offer+28)
            {
                G->Playback=false;
                if(F==T.Offer+28||F==T.Offer+43)Tap(EKeys::B);
                if(F==T.Offer+35)Check(Run->Away()&&!Run->Secured(),TEXT("retreat confirmation"));
                return;
            }
            if(F<T.Offer+36){Frame={};Frame.Pad=Load;}
            if(Frame.Go)
            {
                Check(S.Near==Station&&(!Load||S.Pad),TEXT("reach chosen station"));
                Log+=FString::Printf(TEXT("crypt choice %d station=%d\n"),F,Station);
                G->Playback=false;T.Next=F+2;Tap(Go);
                return;
            }
        }
        int32 W=0,H=0;
        PC.GetViewportSize(W,H);
        D->Play(Frame,1.f/30,H?float(W)/H:16.f/9.f);
        return;
    }
    if(T.Ready)
    {
        if(!T.Back)T.Back=F;
        const int32 At=F-T.Back;
        if(At==12)
        {
            T.Returned=P.Stage==EStage::Landing&&DaphneTrail::Guide(Feet,EStop::Workshop).Arrived&&
                !Run->Away()&&!M.Yard&&!MenuOpen();
            Check(T.Returned,TEXT("safe workshop landing"));
        }
        Shortcut(At-45);
        if(At==57)Check(AtHome(V)&&P.Stage==EStage::Idle,TEXT("loft after expedition"));
        if(At==61)Tap(ChestKey);
        if(At==77)
        {
            FCryptProfile Saved;
            Check(Chest.Open&&Chest.Pad==Load&&Chest.Selected==Kit&&CryptStore::Load(Saved)==CryptStore::ELoad::Loaded&&Saved==Home&&
                Home.Equipped==Kit&&Home.Serial==T.Before.Serial+1,TEXT("workshop chest saved"));
            if(T.Carry)
            {
                auto Expected=T.Before;
                ++Expected.Serial;++Expected.Revision; // Only departure writes after equipping.
                Check(Saved==Expected,TEXT("rime and bell kept after death"));
                Balance(TEXT("home"));
            }
            if(T.Retreat||Load)
                Check(Home.Chest==T.Before.Chest&&Home.Receipt==T.Before.Receipt&&Home.Returns==T.Before.Returns&&
                    Home.LastDeposit==T.Before.LastDeposit&&Home.BestFloor==T.Before.BestFloor,
                    T.Retreat?TEXT("chest protected after retreat"):TEXT("chest protected after death"));
        }
        // The rich patrol alone pays the material price of the Staff of
        // Rime. Trying the locked action must leave both chest slots alone.
        if(!T.Carry&&(At==100||At==105))Tap(Load?EKeys::Gamepad_DPad_Up:EKeys::Up);
        if(!T.Carry&&At==112)Tap(Go);
        if(!T.Carry&&At==118)
        {
            FCryptProfile Saved;
            Check(Chest.Open&&CryptLoot::Weapon(Chest.Selected)=="froststaff"&&
                CryptLoot::NeedsBell(Home,Chest.Selected)&&!CryptLoot::CanImprove(Home,Chest.Selected)&&
                !Home.Chest.Trophies&&CryptStore::Load(Saved)==CryptStore::ELoad::Loaded&&Saved==Home,
                TEXT("guardian bell required at forge"));
        }
        // Visit the two city pages that describe the expedition. Cancel the
        // quit confirmation and prove that the same resident can walk again.
        if(At==130||At==181||At==221||At==229)Tap(Back);
        if(At==137)Tap(Menu);
        if(At==146||At==152||At==189)Tap(Load?EKeys::Gamepad_DPad_Down:EKeys::Down);
        if(At==159||At==195)Tap(Load?EKeys::Gamepad_FaceButton_Bottom:EKeys::Enter);
        if(At==167||At==207)
        {
            const auto& Panel=M.PauseMenu->View;
            Check(M.PauseMenu->Open&&Panel.HasChest&&!Panel.Expedition&&!Panel.CanLeave&&
                Panel.Pad==Load&&Panel.Page==(At==167?2:3)&&Panel.Row==0,
                At==167?TEXT("home travel controls"):TEXT("home quit confirmation"));
        }
        if(At==238)
        {
            FCryptProfile Saved;
            T.Done=T.Returned&&AtHome(V)&&!MenuOpen()&&!M.PauseMenu->Open&&!M.Yard&&
                CryptStore::Load(Saved)==CryptStore::ELoad::Loaded&&Saved==Home;
            Check(T.Done,TEXT("ready to leave again"));
        }
        return;
    }
    if(F==62)
    {
        T.SawStair=P.Stage==EStage::Workshop&&DaphneTrail::Guide(Feet,EStop::Stair).Arrived;
        Check(T.SawStair,TEXT("palace stair"));
    }
    // NullRHI has no viewport for hit testing. Use the existing key path
    // for both first visits there and keep the pad on reload. A rendered
    // Coffer visit must exercise the pointer even if hit testing fails.
    const bool Pointer=T.Rich&&!Load&&!GUsingNullRHI;
    int32 Width=0,Height=0;
    if(Pointer)PC.GetViewportSize(Width,Height);
    const DaphnePanel::FBoard Board(Width,Height,1.f);
    const auto AimAt=[&](DaphnePanel::FBox Box,bool Click=true)
    {
        P.WalkPointer=FVector2D(Board.OX+Board.K*Box.CX(),Board.OY+Board.K*Box.CY());
        if(Click)Tap(EKeys::LeftMouseButton);
    };
    if(Pointer&&T.Panel)
    {
        const int32 At=F-T.Panel;
        if(At==2||At==6)AimAt(Board.Key(DaphnePanel::Language));
        if(At==4||At==8)Check(P.Open&&M.bPortuguese==(At==4?!T.InitialPT:T.InitialPT),
            TEXT("pointer winch language"));
        if(At==9)Tap(EKeys::RightMouseButton);
        if(At==12)
        {
            Check(!P.Open&&!PC.bShowMouseCursor&&P.Stage==EStage::Winch,TEXT("right click frees cursor"));
            Tap(Action);
        }
        if(At==15)
        {
            Check(P.Open&&PC.bShowMouseCursor,TEXT("reopen winch with cursor"));
            AimAt(Board.Key(DaphnePanel::Next));
        }
        if(At==18)
        {
            Check(P.Winch.Selected==1,TEXT("pointer next lever"));
            AimAt(Board.Key(DaphnePanel::Previous));
        }
        if(At==21)Check(P.Winch.Selected==0&&P.Winch.Total()==0,TEXT("pointer previous lever"));
        if(T.Start&&!T.Crossed&&F==T.Next-16)
        {
            Check(P.Open&&P.Winch.Selected==1&&P.Winch.Choice<0,TEXT("pointer selected without committing"));
            AimAt(Board.Route(0),false);
            T.Crossed=true;
        }
        if(T.AfterClick&&F>=T.Next-4)
        {
            Check(T.Crossed&&!P.Open&&P.Stage==EStage::Route&&P.Winch.Choice==1&&
                !PC.bShowMouseCursor&&!M.bCursorVisible,TEXT("pointer confirm restores play"));
            P.WalkPointer=FVector2D(-1.,-1.);
            T.AfterClick=false;
        }
    }
    if(F<T.Next)return;
    if(P.Open)
    {
        auto& S=P.Winch;
        T.SawWinch=true;
        if(!T.Panel)
        {
            T.Panel=F;T.InitialPT=M.bPortuguese;
            Log+=FString::Printf(TEXT("daphne winch input=%s renderer=%s\n"),
                Load?TEXT("pad"):Pointer?TEXT("pointer"):TEXT("keyboard"),
                GUsingNullRHI?TEXT("null"):TEXT("rendered"));
            Check(P.Pad==Load&&S.Seed==uint32(Seed)&&S.Total()==0&&!S.Solved()&&Home.Serial==T.Before.Serial,TEXT("winch unlatched"));
            Log+=FString::Printf(TEXT("daphne puzzle %d goal=%d weights=%d,%d,%d\n"),F,S.Goal,S.Weight[0],S.Weight[1],S.Weight[2]);
            T.Next=F+24;
            return;
        }
        if(!S.Solved())
        {
            const int Lever=S.NextLever();
            if(Pointer&&S.Selected==Lever)
            {
                if(S.Total()==0)AimAt(Board.Lever(Lever));
                else AimAt(Board.Weight(S,Lever));
            }
            else if(Pointer)AimAt(Board.Key(DaphnePanel::Next));
            else if(S.Selected==Lever)Tap(Action);
            else Tap(Right);
            T.Next=F+14;
        }
        else if(!T.Start)
        {
            T.Start=true;
            Check(S.Total()==S.Goal&&S.Choice<0&&S.Selected==0,TEXT("winch balanced"));
            if(Pointer)AimAt(Board.Route(1));
            else if(T.Rich)Tap(Right);
            T.Next=F+35;
        }
        else
        {
            Check(S.Selected==int32(T.Rich),TEXT("route selected"));
            if(Pointer)
            {
                Check(P.Hover==0&&S.Choice<0&&S.Selected==1,TEXT("hover preserves chosen route"));
                AimAt(Board.Key(DaphnePanel::Primary));
                T.AfterClick=true;
            }
            else Tap(Load?EKeys::Gamepad_FaceButton_Bottom:EKeys::Enter);
            T.Next=F+8;
        }
        return;
    }
    if(P.Stage==EStage::Idle||P.Stage==EStage::Landing)return;
    const auto Goal=P.Destination();
    const auto Step=DaphneTrail::Guide(Feet,Goal);
    const auto Aim=Step.Target-Feet;
    if(T.Moving)
    {
        const double Delta=FVector::Dist2D(Feet,T.Last);
        if(Delta>40.)Check(false,TEXT("unbroken palace walk"));
        T.Metres+=Delta*.01;
    }
    T.Last=Feet;
    if((F-62)%90==0)Log+=FString::Printf(TEXT("daphne path %d stop=%d at=%s target=%s left=%d\n"),
        F,int32(Goal),*Feet.ToString(),*Step.Target.ToString(),Step.Metres);
    if(!Step.Arrived)
    {
        if(!Step.Visible){if(F%90==0)Check(false,TEXT("palace guide visible"));return;}
        PC.SetControlRotation(FRotator(Aim.Z<-15.?-23.:-9.,Aim.Rotation().Yaw,0.));
        if(!T.Moving){Send(EKeys::W,true);T.Moving=true;}
        return;
    }
    if(T.Moving)
    {
        Send(EKeys::W,false);T.Moving=false;
        T.Next=F+9;
        return;
    }
    if(!T.Wait)
    {
        T.Wait=F;
        const double Yaw=Goal==EStop::Workshop?180.:Goal==EStop::Watchers?-90.:Goal==EStop::Coffer?90.:0.;
        PC.SetControlRotation(FRotator(-9.,Yaw,0.));
        T.Next=F+20;
        return;
    }
    T.Wait=0;
    if(Goal==EStop::Workshop)
    {
        T.SawWorkshop=true;
        Check(T.Metres>23.&&T.Metres<45.,TEXT("walked down to workshop"));
    }
    else if(Goal!=EStop::Winch)
    {
        T.SawGoal=PalaceDoor(M,V)&&P.Winch.Choice==int32(T.Rich)&&!Run->Away();
        Check(T.SawGoal,TEXT("landmark on foot"));
        Log+=FString::Printf(TEXT("daphne landmark %d room=%d\n"),F,P.Winch.Route(P.Winch.Choice));
    }
    Tap(Action);
    T.Next=F+5;
}

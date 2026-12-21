#include "PauseMenu.h"
#include "InterfaceStyle.h"
#include "CryptResident.h"
#include "Arrival.h"
#include "ChapterRun.h"
#include "DistrictMode.h"
#include "YardJournal.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"

// Separate silent route. The full district uses a temporary chapter checkpoint.
// First Hill keeps its local journal and enters training through the street.
// Neither route opens a visitor's saved game.
static void RehearseWarnings(ADistrictMode& Mode,APlayerController& PC,float& Clock,bool Dirty)
{
    const int32 F=Mode.FilmFrame-1;
    auto& Notes=Mode.FilmNotes;
    auto& C=*Mode.Chapter;
    auto& J=*Mode.Journal;
    auto* G=Mode.Yard.Get();
    auto* A=Mode.Arrival.Get();
    const bool Hill=Mode.IsFirstHill();
    if(!Mode.bFilm||Mode.bInspect||Mode.FilmLength!=402||!Mode.PauseMenu||
       (Hill?(C.Preview||C.Active||C.State.Step!=0||C.Book.Open):!C.Preview)||
       !C.State.File.IsEmpty()||!J.File.IsEmpty()||(G&&G->SaveEnabled))
    {
        if(!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("FAILED warning profile isolation\n");
        return;
    }
    const bool PT=FParse::Param(FCommandLine::Get(),TEXT("YardPT"));
    const auto& V=Mode.PauseMenu->View;
    const bool Open=Mode.PauseMenu->Open;
    const bool Paused=Open&&Mode.GetWorld()->IsPaused()&&!V.Pad&&V.PT==PT;
    const bool Street=!Open&&!G&&!A&&!C.Active&&!Mode.GetWorld()->IsPaused();
    auto Key=[&](int32 At,FKey Button)
    {
        if(F==At||F==At+1)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(Button,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
    };
    auto Check=[&](int32 At,bool OK,const TCHAR* What,const TCHAR* Local=nullptr)
    {
        if(F==At)Notes+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Hill&&Local?Local:What);
    };

    using S=EArrivalStep;
    Check(0,G&&A&&A->Started&&A->BoatReady&&A->Film&&!A->Existing&&A->Step==S::Voyage&&
        J.Stage==0&&C.State.Step==0&&!Open&&Mode.bPortuguese==PT,
        TEXT("isolated morning voyage"),TEXT("isolated First Hill morning voyage"));
    Key(14,EKeys::Escape);
    if(F==19&&A)Clock=A->Age;
    Check(24,Paused&&A&&A->Step==S::Voyage&&A->Age==Clock&&V.Page==0&&V.Row==0&&
        !V.CanLeave&&!V.Chapter&&V.Scene==(PT?TEXT("Porto de Mangana"):TEXT("Mangana Harbour")),
        TEXT("harbour pause locks street return"));
    Key(26,EKeys::Up);Key(30,EKeys::Up);
    Check(34,Paused&&A&&A->Age==Clock&&V.Page==0&&V.Row==2,TEXT("navigation skips locked row"));
    Key(35,EKeys::Escape);Key(41,EKeys::SpaceBar);
    Check(48,!Open&&A&&A->ArrivedBySkip&&A->Step==S::Question,TEXT("resume skiff and skip voyage"));
    Key(50,EKeys::Enter);Key(59,EKeys::Enter);Key(67,EKeys::Enter);
    Check(80,Street&&Mode.SessionOutfit&&Mode.ArrivalFade<=0.f,TEXT("land with temporary equipment"));

    Key(85,EKeys::Escape);Key(90,EKeys::Down);Key(95,EKeys::Enter);
    Check(99,Paused&&V.Page==1&&V.Row==0&&V.Mouse==100&&!V.SaveError&&!Dirty,TEXT("normal controls before edit"));
    Key(100,EKeys::Right);
    Check(108,Paused&&V.Page==1&&V.Row==0&&V.Mouse==105&&Mode.Preferences.MousePercent==105&&Dirty&&
        V.SaveError&&Mode.Message==RegiaGuide::ENotice::WriteFailed&&Mode.NoticeSeconds>0,
        TEXT("read only fixture shows unsaved controls"));
    Key(113,EKeys::Left);
    Check(120,Paused&&V.Page==1&&V.Mouse==100&&Mode.Preferences.MousePercent==100&&!V.SaveError&&!Dirty,
        TEXT("reverting the edit clears the warning"));
    Key(122,EKeys::Escape);Key(127,EKeys::Escape);
    if(F==134)
    {
        if(!Hill&&Street&&C.State.Step==0&&J.Stage==0)
        {
            J.Stage=6;J.Path=1;J.Witness="Anna";J.Meeting="Leontios";J.Method="drill";
            J.Compose(PT);
            C.State.Sync(J);
            C.State.Advance(1);C.State.Advance(2);C.State.Advance(3);
        }
        Check(134,Street&&(Hill?(!J.Open&&J.Stage==0):(C.State.Step==4&&C.State.Path==1)),
            TEXT("isolated crypt checkpoint"),TEXT("fresh local case on foot"));
    }
    Key(138,EKeys::Tab);Key(145,EKeys::Enter);
    Check(151,Hill?(Street&&J.Open&&J.Stage==1&&J.Path==0):(C.Active&&C.Under&&C.Talk&&G&&G->ChapterCombat),
        TEXT("enter crypt from ledger"),TEXT("accept the local case from Tab"));
    Key(153,Hill?EKeys::Escape:EKeys::Enter);
    if(Hill){Key(158,EKeys::B);Key(164,EKeys::F);}
    Check(211,Hill?(!J.Open&&J.Stage==1&&G&&!G->ChapterCombat&&G->Page=="arena"&&G->Phase=="ready"&&G->Clock>0.f):
        (C.Fighting&&G&&G->Phase=="fight"),TEXT("crypt fight started"),TEXT("private bout countdown"));
    Key(213,EKeys::Escape);Key(220,EKeys::Up);Key(226,EKeys::Enter);
    if(F==218&&G)Clock=G->Clock;
    Check(234,Paused&&V.Page==3&&V.Row==0&&V.CanLeave&&G&&G->Clock==Clock&&
        (Hill?(!V.Chapter&&G->Phase=="ready"&&V.Scene==(PT?TEXT("Pátio de Bronze"):TEXT("The Bronze Yard"))):
        (V.Chapter&&C.Under&&C.Fighting&&V.Scene==(PT?TEXT("Cripta de Santa Tecla"):TEXT("Saint Thekla’s crypt")))),
        TEXT("crypt quit defaults to cancel"),TEXT("countdown quit defaults to cancel"));
    Key(238,EKeys::Escape);Key(242,EKeys::Up);Key(246,EKeys::Enter);
    Key(250,EKeys::Right);Key(254,EKeys::Enter);
    Check(260,Street&&(Hill?(!J.Open&&J.Stage==1&&!PC.bShowMouseCursor):C.State.Step==4),
        TEXT("return with crypt checkpoint intact"),TEXT("return with local case intact"));

    Key(262,EKeys::B);
    // The storage test uses real scratch files in FYardJournal::Verify.
    // This capture is strictly in memory and shows the two player warnings.
    if(F==266&&G&&!G->SaveEnabled&&G->ProfileFile.IsEmpty())G->ProfileReadOnly=true;
    Check(268,G&&G->ProfileReadOnly&&G->Page=="menu"&&!G->SaveEnabled,
        TEXT("temporary equipment is identified in the yard"));
    Key(270,EKeys::F);
    Check(354,G&&G->Page=="arena"&&G->Phase=="fight"&&!C.Active&&!Open,TEXT("live training bout"));
    Key(356,EKeys::Escape);Key(361,EKeys::Up);Key(366,EKeys::Enter);
    if(F==360&&G)Clock=G->Clock;
    Check(370,Paused&&V.Page==3&&V.Row==0&&!V.Chapter&&V.CanLeave,TEXT("training quit defaults to cancel"));
    Key(371,EKeys::Right);
    Check(378,Paused&&V.Page==3&&V.Row==1&&!V.Chapter&&V.CanLeave&&G&&G->Clock==Clock&&
        V.Scene==(PT?TEXT("Pátio de Bronze"):TEXT("The Bronze Yard")),
        TEXT("training quit action focused"));
    Key(381,EKeys::Escape);Key(387,EKeys::Escape);
    Check(394,!Open&&G&&G->Page=="arena"&&G->Clock>Clock,TEXT("cancel and resume training"));
    Key(395,EKeys::B);
    Check(400,Street&&(Hill?(!J.Open&&J.Stage==1):C.State.Step==4)&&!Dirty&&Mode.bPortuguese==PT&&!PC.bShowMouseCursor&&
        Mode.SessionOutfit&&Mode.SessionOutfit->ReadOnly&&Mode.Message==RegiaGuide::ENotice::GearTemporary&&Mode.NoticeSeconds>0,
        TEXT("finish on foot without saving"));
    if(F==401&&!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS warning controls\n");
}

// Runs before the gameplay gate. A stalled paused world must fail, even if
// the action that opened the first menu was drawn correctly.
void FRegiaPause::Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC)
{
    const int32 F=Mode.FilmFrame-1;
    if(F<0||!Mode.Chapter||!Mode.Journal)return;
    if(Mode.FilmShot=="TestWarnings")
    {
        RehearseWarnings(Mode,PC,StartTime,Dirty);
        return;
    }
    auto& Notes=Mode.FilmNotes;
    auto& C=*Mode.Chapter;
    auto& J=*Mode.Journal;
    const bool Hill=Mode.IsFirstHill();
    auto* G=Mode.Yard.Get();
    if(Hill&&(!Mode.bFilm||Mode.bInspect||C.Preview||C.Active||C.Book.Open||C.State.Step!=0||
        !C.State.File.IsEmpty()||!J.File.IsEmpty()||(G&&G->SaveEnabled)))
    {
        if(!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("FAILED First Hill pause profile isolation\n");
        return;
    }
    if(F<16||F%10==0)
        Notes+=FString::Printf(TEXT("menu f=%d open=%d paused=%d row=%d page=%d trigger=%d mouse=%d time=%.2f\n"),
            F,int32(Open),int32(Mode.GetWorld()->IsPaused()),View.Row,View.Page,int32(AwaitRelease),View.Mouse,Mode.Time);
    auto Key=[&](int32 At,FKey Button,int32 Length=1)
    {
        if(F==At||F==At+Length)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(Button,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
    };
    auto Expect=[&](int32 At,bool OK,const TCHAR* What,const TCHAR* Local=nullptr)
    {
        if(F==At)Notes+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Hill&&Local?Local:What);
    };
    // Inject two Unreal relative axes, leaving the physical cursor alone.
    // Compare rotation with what PlayerInput actually delivered to Move.
    // This also catches a mouse that wrongly uses the 125% stick setting.
    auto Probe=[&](int32 Frame,double Scale,bool Invert)
    {
        const int32 Age=F-Frame;
        if(Age<0||Age>5)return;
        const auto R=PC.GetControlRotation().GetNormalized();
        if(Age==0)
        {
            ProbeOrigin={R.Yaw,R.Pitch};
            ProbeMotion=FVector2D::ZeroVector;
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,36.f,1));
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseY,IE_Axis,24.f,1));
        }
        if(Age<5)
        {
            float X=0,Y=0;
            PC.GetInputMouseDelta(X,Y);
            ProbeMotion+=FVector2D(X,Y);
            return;
        }
        const double Yaw=FMath::FindDeltaAngleDegrees(ProbeOrigin.X,R.Yaw);
        const double Pitch=FMath::FindDeltaAngleDegrees(ProbeOrigin.Y,R.Pitch);
        const double WantX=ProbeMotion.X*.135*Scale;
        const double WantY=ProbeMotion.Y*.124*Scale*(Invert?-1.:1.);
        Notes+=FString::Printf(TEXT("mouse input=%.4f,%.4f observed=%.4f,%.4f expected=%.4f,%.4f\n"),
            ProbeMotion.X,ProbeMotion.Y,Yaw,Pitch,WantX,WantY);
        Expect(F,!Open&&FMath::Abs(WantX)>.01&&FMath::Abs(WantY)>.01&&
            FMath::Abs(Yaw-WantX)<.002&&FMath::Abs(Pitch-WantY)<.002,
            Invert?TEXT("saved sensitivity and inverted mouse move the camera"):TEXT("default mouse moves the camera"));
    };
    Probe(113,1.05,true);
    Probe(445,1.,false);
    Expect(0,Visitor.GetWorld()&&C.State.File.IsEmpty()&&J.File.IsEmpty()&&!Open,
        TEXT("isolated controls profile"),TEXT("isolated First Hill controls profile"));
    Key(5,EKeys::Escape);
    if(F==12)StartTime=Mode.Time;
    Expect(12,Open&&PausedWorld&&Mode.GetWorld()->IsPaused()&&View.Page==0&&!View.CanLeave,TEXT("pause street"));
    Key(17,EKeys::Down);Key(20,EKeys::Enter);
    Expect(24,Open&&View.Page==1&&View.Row==0,TEXT("enter mouse settings"));
    Key(26,EKeys::Right);
    Key(32,EKeys::Down);Key(37,EKeys::Right);
    Key(42,EKeys::Down);Key(47,EKeys::Right);
    Expect(52,View.Mouse==105&&View.Invert&&View.Stick==125&&!View.SaveError,TEXT("independent controls"));
    Key(54,EKeys::Escape);Key(59,EKeys::Down);Key(64,EKeys::Enter);
    Expect(74,Open&&View.Page==2&&Mode.Time==StartTime,TEXT("read keys with time stopped"));
    Key(79,EKeys::Escape);Key(83,EKeys::Down);Key(87,EKeys::Enter);
    Expect(94,Open&&View.Page==3&&View.Row==0,TEXT("quit defaults to cancel"));
    Key(99,EKeys::Escape);Key(106,EKeys::Escape);
    if(F==112)
    {
        const bool Stored=Mode.LoadPreferences()&&Mode.Preferences.MousePercent==105&&
            Mode.Preferences.InvertMouse&&Mode.Preferences.Get(RegiaGuide::Speed)==1.25f;
        Expect(112,Stored&&!Open&&!Mode.GetWorld()->IsPaused()&&Mode.Time>StartTime,TEXT("street resumes with saved settings"));
        // Only the full district has a nave checkpoint. Keep the local
        // case unopened for the First Hill practice bout.
        if(!Hill)
        {
            J.Stage=6;J.Path=1;J.Witness="Anna";J.Meeting="Leontios";J.Method="drill";
            J.Compose(Mode.bPortuguese);
            C.State.Sync(J);
        }
        Expect(112,Hill?(!G&&!J.Open&&J.Stage==0):C.State.Advance(1),
            TEXT("prepare isolated defence"),TEXT("fresh local case before practice"));
    }
    if(Hill){Key(119,EKeys::B);Key(124,EKeys::F);}
    else{Key(119,EKeys::Tab);Key(128,EKeys::Enter);Key(141,EKeys::Enter);}
    Expect(137,Hill?(G&&G->Page=="arena"&&G->Phase=="ready"&&!G->ChapterCombat):(C.Active&&C.Talk&&C.State.Step==2),
        TEXT("enter nave"),TEXT("enter private practice from the street"));
    // The 2.55 s countdown can turn over on this sample. Require live
    // combat at the actual controller pause below.
    Expect(202,Hill?(G&&G->Page=="arena"&&G->Clock>2.f):(C.Fighting&&G&&G->Phase=="fight"),
        TEXT("defence started"),TEXT("practice clock advanced"));
    Key(207,EKeys::Gamepad_Special_Right);
    if(F==214)StartTime=G?G->Clock:-1.f;
    const bool Practice=G&&G->Page=="arena"&&G->Phase=="fight"&&!G->ChapterCombat;
    Expect(214,Open&&View.Pad&&View.CanLeave&&PausedWorld&&
        (Hill?(!View.Chapter&&Practice&&View.Scene==(View.PT?TEXT("Pátio de Bronze"):TEXT("The Bronze Yard"))):View.Chapter),
        TEXT("controller pauses combat"));
    Key(217,EKeys::Gamepad_DPad_Down);Key(221,EKeys::Gamepad_FaceButton_Bottom);
    Key(225,EKeys::Gamepad_DPad_Up);Key(229,EKeys::Gamepad_DPad_Left);
    Key(232,EKeys::Gamepad_FaceButton_Bottom);
    Expect(237,Open&&View.Page==1&&View.Mouse==100&&!View.Invert&&View.Stick==100,TEXT("restore defaults"));
    Key(239,EKeys::Gamepad_FaceButton_Right);
    Expect(243,Open&&G&&G->Clock==StartTime&&(Hill?Practice:C.Fighting),TEXT("combat clock frozen"));
    Key(245,EKeys::Gamepad_Special_Right);
    Expect(254,!Open&&(Hill?Practice:C.Fighting)&&G&&G->Clock>StartTime,TEXT("same combat resumes"));
    Key(260,EKeys::Escape);
    Key(265,EKeys::Down);Key(269,EKeys::Down);Key(273,EKeys::Down);Key(277,EKeys::Enter);
    Key(Hill?279:286,EKeys::Right);
    Expect(283,Open&&View.Page==4&&(Hill?(View.Row==1&&View.CanLeave&&!View.Chapter&&!View.Pad):View.Row==0),
        TEXT("leave requires confirmation"),TEXT("focus return to street during practice"));
    Key(291,EKeys::Enter);
    Expect(308,!Open&&!C.Active&&!G&&(Hill?(!J.Open&&J.Stage==0):C.State.Step==2)&&!PC.bShowMouseCursor,
        TEXT("leave preserves checkpoint"),TEXT("practice leaves local case untouched"));
    // The yard owns Back and Show collection in its own nested screens.
    // The global pause must only intercept Escape/Start in a live bout.
    Key(311,EKeys::B);
    Expect(320,G&&G->Page=="menu"&&!G->SaveEnabled&&!Open,TEXT("open training privately"));
    Key(322,EKeys::Gamepad_Special_Right);
    Expect(329,G&&G->Gallery&&!Open,TEXT("inventory Start still opens the collection"));
    Key(332,EKeys::Escape);
    Expect(340,G&&!G->Gallery&&G->Page=="menu"&&!Open,TEXT("escape returns from collection"));
    Key(343,EKeys::F);
    Expect(358,G&&G->Page=="arena",TEXT("start training"));
    Key(363,EKeys::X,8);Key(366,EKeys::Escape);
    if(F==374)StartTime=G?G->Clock:-1.f;
    Expect(374,G&&Open&&View.CanLeave&&!View.Chapter&&!G->Input[0].Block,TEXT("pause clears held guard"));
    Key(379,EKeys::Escape);
    Expect(389,G&&!Open&&G->Page=="arena"&&G->Clock>StartTime,TEXT("resume training"));
    Key(393,EKeys::Gamepad_Special_Left);
    Expect(400,G&&G->Page=="menu"&&G->HasKept,TEXT("equipment retains the bout"));
    // Controller focus uses the painted inventory's targets.
    if(!GUsingNullRHI)
    {
        // The axe follows the sword across the first grid row or down the list.
        Key(402,RegiaInterface::IronActive()?EKeys::Gamepad_DPad_Right:EKeys::Gamepad_DPad_Down);
        Key(407,EKeys::Gamepad_FaceButton_Left);
        Expect(412,G&&G->Profile.Gear.FindRef("weapon")=="axe",TEXT("stage a weapon change"));
    }
    Key(414,EKeys::Escape);
    Expect(422,G&&G->Page=="pause"&&G->HasNext&&!Open&&
        (GUsingNullRHI||(G->Fighters[0].Weapon()=="sword"&&G->NextBuild.Gear.FindRef("weapon")=="axe")),
        TEXT("inventory Back restores the previous fighter"));
    Key(425,EKeys::Gamepad_Special_Right);
    Expect(433,G&&G->Page=="arena"&&!Open,TEXT("resume the original duel from equipment"));
    Key(436,EKeys::B);
    Expect(444,!G&&!Open&&!Mode.GetWorld()->IsPaused(),TEXT("return from training to the street"));
    if(F==452&&!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS pause controls\n");

    // The optional 576-frame take continues from the same isolated checkpoint.
    // Keep the original 456-frame film and its two camera probes unchanged.
    if(F<456||Mode.FilmLength!=576)return;
    Expect(456,!G&&!Open&&!C.Active&&(Hill?(!J.Open&&J.Stage==0):C.State.Step==2)&&C.State.File.IsEmpty()&&J.File.IsEmpty(),
        TEXT("resume isolated pause review"));
    Key(457,EKeys::Tab);Key(464,EKeys::Enter);
    if(Hill)Key(468,EKeys::Escape);
    Expect(471,Hill?(!G&&!Open&&!J.Open&&J.Stage==1&&J.Path==0&&!PC.bShowMouseCursor):
        (C.Active&&C.Talk&&G&&!G->SaveEnabled),
        TEXT("revisit nave from the ledger"),TEXT("accept local case and close journal"));
    Key(472,EKeys::Gamepad_Special_Right);
    Key(477,EKeys::Gamepad_DPad_Down);Key(481,EKeys::Gamepad_DPad_Down);
    Key(485,EKeys::Gamepad_FaceButton_Bottom);
    Expect(492,Open&&PausedWorld&&Mode.GetWorld()->IsPaused()&&View.Page==2&&View.Pad&&
        (Hill?(!View.Chapter&&!View.CanLeave&&J.Stage==1):View.Chapter),
        TEXT("read chapter controls on gamepad"),TEXT("read street controls on gamepad"));
    Key(495,EKeys::Gamepad_FaceButton_Right);
    Key(499,EKeys::Gamepad_DPad_Down);Key(503,EKeys::Gamepad_FaceButton_Bottom);
    // On the street navigation skips the disabled return row. Cancel
    // Quit with Back and close the pause menu without confirming it.
    if(Hill&&F==507&&(!Open||!View.Pad||View.Page!=3||View.Row!=0||View.CanLeave))
        Notes+=TEXT("FAILED 507 street quit did not default to cancel\n");
    Key(507,Hill?EKeys::Gamepad_FaceButton_Right:EKeys::Gamepad_DPad_Right);
    Key(511,Hill?EKeys::Gamepad_Special_Right:EKeys::Gamepad_FaceButton_Bottom);
    Expect(518,!Open&&!G&&!C.Active&&(Hill?(!J.Open&&J.Stage==1&&!PC.bShowMouseCursor):C.State.Step==2)&&
        !Mode.GetWorld()->IsPaused(),
        TEXT("leave nave at the same checkpoint"),TEXT("cancel quit and keep the local case"));

    // Show Cancel first, opposite the focused First Hill action at frame 282.
    Key(519,EKeys::B);Key(527,EKeys::F);
    Key(535,EKeys::Escape);
    Key(540,EKeys::Down);Key(544,EKeys::Down);Key(548,EKeys::Down);Key(552,EKeys::Enter);
    Expect(558,G&&G->Page=="arena"&&!G->SaveEnabled&&Open&&PausedWorld&&Mode.GetWorld()->IsPaused()&&
        View.CanLeave&&!View.Chapter&&!View.Pad&&View.Page==4&&View.Row==0,
        TEXT("training exit defaults to cancel"));
    Key(561,EKeys::Right);Key(565,EKeys::Enter);
    Expect(573,!Open&&!G&&!C.Active&&!PC.bShowMouseCursor&&!Mode.GetWorld()->IsPaused(),
        TEXT("confirm training exit to the street"));
}

// This first-hill rehearsal owns a temporary profile, with the same safety
// gate as the winch routes. It never writes the resident's chest.
void FRegiaPause::RehearseOpening(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC)
{
    const int32 F=Mode.FilmFrame-1;
    if(F<0)return;
    auto& Notes=Mode.FilmNotes;
    if(!Mode.bFilm||Mode.FilmShot!="TestOpening"||!Mode.IsFirstHill()||Mode.FilmLength!=180||
        !Mode.CryptHome||!Mode.CryptHome->Run||!RegiaInterface::IronActive()||Mode.Yard||Mode.Chapter||Mode.Journal)
    {
        if(!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("FAILED invalid opening rehearsal\n");
        return;
    }
    const bool PT=FParse::Param(FCommandLine::Get(),TEXT("YardPT"))||FParse::Param(FCommandLine::Get(),TEXT("PT"));
    const auto Check=[&](int32 At,bool Good,const TCHAR* What)
    {
        if(F==At)Notes+=FString::Printf(TEXT("%s %d opening %s\n"),Good?TEXT("PASS"):TEXT("FAILED"),F,What);
    };
    const auto Press=[&](int32 At,FKey Key)
    {
        if(F==At||F==At+1)PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,
            F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
    };
    const auto Click=[&](int32 At,int32 Button)
    {
        // PlayerInput may deliver the edge on the next paused tick.
        // Hold the pointer over the same target throughout the gesture.
        if(F==At-1)WalkButton=Button;
        if(F==At+3)WalkButton=INDEX_NONE;
        Press(At,EKeys::LeftMouseButton);
    };
    const bool Page=Open&&View.Opening&&PausedWorld&&PC.IsPaused()&&View.HasChest;
    const auto& Chest=Mode.CryptHome->Run->Read();
    Check(4,Page&&View.Page==0&&View.Row==0&&View.PT==PT&&View.HomeWeapon==Chest.Equipped&&
        View.HomeRank==Chest.Ranks[Chest.Equipped]&&FCryptResident::AtHome(Visitor),TEXT("resident and loadout"));
    Press(8,EKeys::Down);Press(13,EKeys::Enter);
    Check(18,Page&&View.Page==1&&View.Row==0,TEXT("keyboard settings"));
    Press(20,EKeys::Gamepad_RightShoulder);
    Check(24,Page&&View.Pad&&View.Page==1&&View.Row==3,TEXT("pad settings group"));
    Press(27,EKeys::Gamepad_FaceButton_Right);
    Press(32,EKeys::Gamepad_DPad_Down);Press(36,EKeys::Gamepad_FaceButton_Bottom);
    Check(42,Page&&View.Page==2&&View.Pad,TEXT("key guide"));
    Press(46,EKeys::Escape);
    Click(54,3);
    Check(59,Page&&!View.Pad&&View.Page==0&&View.PT!=PT&&Mode.bPortuguese!=PT,TEXT("language pointer"));
    Press(65,EKeys::P);
    Check(70,Page&&View.PT==PT&&Mode.bPortuguese==PT,TEXT("language return"));
    Press(74,EKeys::Escape);
    Check(80,Page&&View.Page==3&&View.Row==0,TEXT("quit defaults to cancel"));
    Press(85,EKeys::Enter);
    Check(92,Page&&View.Page==0&&View.Row==4,TEXT("cancel returns to launch"));
    Click(98,0);
    Check(106,!Open&&!PC.IsPaused()&&!PC.bShowMouseCursor&&FCryptResident::AtHome(Visitor),TEXT("enter home"));
    Press(110,EKeys::I);
    Check(117,!Open&&Mode.CryptHome->Chest.Open&&Mode.CryptHome->Chest.Selected==Chest.Equipped,TEXT("home chest"));
    Press(121,EKeys::Gamepad_DPad_Right);
    Check(126,Mode.CryptHome->Chest.Pad&&Mode.CryptHome->Chest.Selected==4&&Chest.Equipped==0,TEXT("next column without spending"));
    Press(128,EKeys::A);
    Check(133,Mode.CryptHome->Chest.Open&&!Mode.CryptHome->Chest.Pad&&Mode.CryptHome->Chest.Selected==0,TEXT("previous column"));
    Press(137,EKeys::Escape);Press(143,EKeys::Escape);
    Check(149,Open&&!View.Opening&&View.Page==0&&View.HasChest&&PC.IsPaused(),TEXT("normal pause after launch"));
    Press(154,EKeys::Gamepad_FaceButton_Right);
    Check(165,!Open&&!PC.IsPaused()&&!PC.bShowMouseCursor&&!Mode.CryptHome->Chest.Open&&
        !Chest.Serial&&!Chest.Returns&&!Chest.Equipped&&Mode.bPortuguese==PT,TEXT("restored focus and original profile"));
    if(F==178&&!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS opening controls\n");
}

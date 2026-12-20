#include "PauseMenu.h"
#include "ChapterRun.h"
#include "DistrictMode.h"
#include "YardJournal.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"

// Runs before the gameplay gate. A stalled paused world must fail, even if
// the action that opened the first menu was drawn correctly.
void FRegiaPause::Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC)
{
    const int32 F=Mode.FilmFrame-1;
    if(F<0||!Mode.Chapter||!Mode.Journal)return;
    auto& Notes=Mode.FilmNotes;
    auto& C=*Mode.Chapter;
    auto& J=*Mode.Journal;
    if(F<16||F%10==0)
        Notes+=FString::Printf(TEXT("menu f=%d open=%d paused=%d row=%d page=%d trigger=%d mouse=%d time=%.2f\n"),
            F,int32(Open),int32(Mode.GetWorld()->IsPaused()),View.Row,View.Page,int32(AwaitRelease),View.Mouse,Mode.Time);
    auto Key=[&](int32 At,FKey Button,int32 Length=1)
    {
        if(F==At||F==At+Length)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(Button,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
    };
    auto Expect=[&](int32 At,bool OK,const TCHAR* What)
    {
        if(F==At)Notes+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,What);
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
    Expect(0,Visitor.GetWorld()&&C.State.File.IsEmpty()&&J.File.IsEmpty()&&!Open,TEXT("isolated controls profile"));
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
        // Begin at the nave checkpoint in this temporary profile. TestCampaign
        // and TestChapter cover the route from the pier and the bakery.
        J.Stage=6;J.Path=1;J.Witness="Anna";J.Meeting="Leontios";J.Method="drill";
        J.Compose(Mode.bPortuguese);
        C.State.Sync(J);
        Expect(112,C.State.Advance(1),TEXT("prepare isolated defence"));
    }
    Key(119,EKeys::Tab);Key(128,EKeys::Enter);
    Expect(137,C.Active&&C.Talk&&C.State.Step==2,TEXT("enter nave"));
    Key(141,EKeys::Enter);
    Expect(202,C.Fighting&&Mode.Yard&&Mode.Yard->Phase=="fight",TEXT("defence started"));
    Key(207,EKeys::Gamepad_Special_Right);
    if(F==214)StartTime=Mode.Yard?Mode.Yard->Clock:-1.f;
    Expect(214,Open&&View.Pad&&View.CanLeave&&View.Chapter&&PausedWorld,TEXT("controller pauses combat"));
    Key(217,EKeys::Gamepad_DPad_Down);Key(221,EKeys::Gamepad_FaceButton_Bottom);
    Key(225,EKeys::Gamepad_DPad_Up);Key(229,EKeys::Gamepad_DPad_Left);
    Key(232,EKeys::Gamepad_FaceButton_Bottom);
    Expect(237,Open&&View.Page==1&&View.Mouse==100&&!View.Invert&&View.Stick==100,TEXT("restore defaults"));
    Key(239,EKeys::Gamepad_FaceButton_Right);
    Expect(243,Open&&Mode.Yard&&Mode.Yard->Clock==StartTime&&C.Fighting,TEXT("combat clock frozen"));
    Key(245,EKeys::Gamepad_Special_Right);
    Expect(254,!Open&&C.Fighting&&Mode.Yard&&Mode.Yard->Clock>StartTime,TEXT("same combat resumes"));
    Key(260,EKeys::Escape);
    Key(265,EKeys::Down);Key(269,EKeys::Down);Key(273,EKeys::Down);Key(277,EKeys::Enter);
    Expect(283,Open&&View.Page==4&&View.Row==0,TEXT("leave requires confirmation"));
    Key(286,EKeys::Right);Key(291,EKeys::Enter);
    Expect(308,!Open&&!C.Active&&!Mode.Yard&&C.State.Step==2&&!PC.bShowMouseCursor,TEXT("leave preserves checkpoint"));
    // The yard owns Back and Show collection in its own nested screens.
    // The global pause must only intercept Escape/Start in a live bout.
    Key(311,EKeys::B);
    auto* G=Mode.Yard.Get();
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
        Key(402,EKeys::Gamepad_DPad_Down);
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
    Expect(456,!G&&!Open&&!C.Active&&C.State.Step==2&&C.State.File.IsEmpty()&&J.File.IsEmpty(),
        TEXT("resume isolated pause review"));
    Key(457,EKeys::Tab);Key(464,EKeys::Enter);
    Expect(471,C.Active&&C.Talk&&G&&!G->SaveEnabled,TEXT("revisit nave from the ledger"));
    Key(472,EKeys::Gamepad_Special_Right);
    Key(477,EKeys::Gamepad_DPad_Down);Key(481,EKeys::Gamepad_DPad_Down);
    Key(485,EKeys::Gamepad_FaceButton_Bottom);
    Expect(492,Open&&PausedWorld&&Mode.GetWorld()->IsPaused()&&View.Page==2&&View.Chapter&&View.Pad,
        TEXT("read chapter controls on gamepad"));
    Key(495,EKeys::Gamepad_FaceButton_Right);
    Key(499,EKeys::Gamepad_DPad_Down);Key(503,EKeys::Gamepad_FaceButton_Bottom);
    Key(507,EKeys::Gamepad_DPad_Right);Key(511,EKeys::Gamepad_FaceButton_Bottom);
    Expect(518,!Open&&!G&&!C.Active&&C.State.Step==2&&!Mode.GetWorld()->IsPaused(),
        TEXT("leave nave at the same checkpoint"));

    // Compare the training warning with the chapter warning at frame 282.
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

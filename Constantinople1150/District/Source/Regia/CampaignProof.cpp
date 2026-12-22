#include "CampaignProof.h"
#include "Arrival.h"
#include "ChapterRun.h"
#include "DistrictMode.h"
#include "InterfaceStyle.h"
#include "YardJournal.h"
#include "StreetTalk.h"
#include "StoryGuide.h"
#include "Misc/CommandLine.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "ProceduralMeshComponent.h"
#include "Templates/UnrealTemplate.h"

namespace RegiaCampaign
{
// Keep the existing TestChapter keyboard driver on its own clock. Stop
// between the verdict and Tab so the player can put on the earned seal.
static void Story(ADistrictMode& Mode,APlayerController& PC,int32 Offset)
{
    TGuardValue<int32> Frame(Mode.FilmFrame,Mode.FilmFrame-Offset);
    TGuardValue<int32> Length(Mode.FilmLength,Mode.FilmLength-Offset);
    Mode.Chapter->Rehearse(Mode,PC);
}

void FilmAudio(ADistrictMode& Mode)
{
    // RecordYard already advanced the clock. Frame zero of the stem is
    // the first tick of ChapterStart, including the quiet book pages.
    if(Mode.IsFirstHill()||Mode.FilmFrame<=ChapterStart)return;
    TGuardValue<int32> Frame(Mode.FilmFrame,Mode.FilmFrame-ChapterStart);
    TGuardValue<int32> Length(Mode.FilmLength,Mode.FilmLength-ChapterStart);
    Mode.Chapter->FilmAudio(Mode);
}

void Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC)
{
    const int32 F=Mode.FilmFrame;
    auto& Notes=Mode.FilmNotes;
    if(!Mode.bFilm||!Mode.Journal||!Mode.Chapter||Mode.FilmLength!=(Mode.IsFirstHill()?HillFrames:Frames))
    {
        Notes+=TEXT("FAILED TestCampaign needs an isolated film with the journal and campaign active\n");
        return;
    }
    const auto& J=*Mode.Journal;
    const auto& Chapter=*Mode.Chapter;
    const auto& Trade=Mode.Trade;
    const auto* G=Mode.Yard.Get();
    auto Check=[&](bool Good,const TCHAR* Note)
    {
        Notes+=FString::Printf(TEXT("%s campaign frame=%d %s\n"),Good?TEXT("PASS"):TEXT("FAILED"),F,Note);
        if(!Good)Notes+=FString::Printf(TEXT("stage=%d path=%d chapter=%d orders=%d meals=%d trade=%d page=%s mode=%s parries=%d\n"),
            J.Stage,J.Path,Chapter.State.Step,Trade.Orders,Trade.Meals,int32(Trade.State),
            G?*G->Page.ToString():TEXT("street"),G?*G->Profile.Mode.ToString():TEXT("none"),G?G->Record[0].Parried:0);
    };
    if(F==-120)
    {
        Notes+=TEXT("Guidance v1\n");
        if(GUsingNullRHI)Notes+=TEXT("LOGIC ONLY   SKIP rendered HUD, material, portrait, visible wardrobe and physical seal checks\n");
        Notes+=TEXT("TestCampaign at 30 Hz. Live controls for three map visits, the approaches and every interaction.\n");
        Check(Mode.Arrival&&J.File.IsEmpty()&&Chapter.State.File.IsEmpty()&&J.Stage==0&&J.Path==0&&
              Chapter.State.Step==0&&!Mode.SessionOutfit&&Trade.Orders==0,TEXT("start with an empty passenger record"));
    }
    if(F<PortFrames)
    {
        Mode.RecordArrival(&Visitor,&PC);
        return;
    }
    auto Dressed=[&]()
    {
        return J.Calling=="duelist"&&Mode.SessionOutfit&&Mode.SessionOutfit->Build==J.Calling&&
            Mode.SessionOutfit->Gear.OrderIndependentCompareEqual(Mode.StreetGear)&&
            Mode.StreetGear.FindRef("weapon")=="emberblade"&&Mode.StreetGear.FindRef("shield")=="buckler";
    };
    if(F==PortFrames)Check(!Mode.Arrival&&!G&&J.Stage==0&&Dressed()&&Visitor.bShoulder&&
        Notes.Contains(TEXT("PASS arrival controls")),TEXT("passenger and worn gear reached the street"));
    if(!Mode.IsFirstHill()&&F>=ChapterStart+26)
    {
        Story(Mode,PC,ChapterStart);
        if(F==ChapterStart+57)
            Check(Chapter.Active&&Chapter.Outside&&G&&!G->Playback&&!G->SaveEnabled&&Dressed()&&
                G->Profile.Build==J.Calling&&G->Profile.Gear.OrderIndependentCompareEqual(Mode.StreetGear)&&
                G->Profile.Gear.FindRef("charm")==J.Reward(),TEXT("valley entered with the passenger's fitted seal"));
        if(F==Frames-2)
        {
            Check(J.Stage==6&&J.Path==Chapter.State.Path&&(GUsingNullRHI||J.Trace.IsValid())&&Dressed()&&
                Mode.StreetGear.FindRef("charm")==J.Reward()&&!Chapter.Active&&!G&&
                Notes.Contains(TEXT("PASS the bell below")),TEXT("chapter returned control with the verdict and outfit intact"));
            if(!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS campaign continuity\n");
        }
        return;
    }
    if(!Mode.IsFirstHill()&&F>=Verdict&&F<Verdict+26)
    {
        Story(Mode,PC,Verdict);
        return;
    }

    // Inputs are ordinary pressed and released edges. RecordYard must allow
    // the same district, trade, journal and training ticks as a human walk.
    TArray<FKey,TInlineAllocator<4>> Keys;
    auto Press=[&](FKey Key){Keys.AddUnique(Key);};
    auto At=[&](int32 Frame,FKey Key){if(F==Frame)Press(Key);};
    const bool Meet=FParse::Param(FCommandLine::Get(),TEXT("MeetAtWell"));
    const auto Objective=StoryGuide::Resolve(Mode);
    auto Guidance=[&](bool Good,const TCHAR* What)
    {
        Notes+=FString::Printf(TEXT("%s guidance frame=%d %s\n"),Good?TEXT("PASS"):TEXT("FAILED"),F,What);
    };
    if(F==301)Guidance(Objective.Available&&Objective.Spatial&&Objective.Stop==9&&
        !Objective.Title.IsEmpty()&&!Objective.Action.IsEmpty(),TEXT("the well is visible before any journal input"));
    // Use the same map, crowd steering, capsule and interaction tests as
    // a player. FindLanding may shift an occupied landing by up to 108 cm.
    const FVector Here=Visitor.GetActorLocation();
    const double Yaw=PC.GetControlRotation().GetNormalized().Yaw;
    auto Report=[&](const TCHAR* Leg)
    {
        Notes+=FString::Printf(TEXT("travel frame=%d %s xy=%.1f,%.1f yaw=%.1f speed=%.1f reach=%d\n"),
            F,Leg,Here.X,Here.Y,Yaw,Visitor.GetVelocity().Size2D(),int32(Trade.bInReach));
    };
    auto Travel=[&](int32 Start,bool Bakery)
    {
        At(Start,EKeys::M);
        if(F==Start+2)
        {
            Check(Mode.bMap,TEXT("opened the district map"));
            Guidance(Mode.bMapPad&&Mode.MapIndex==(Bakery?2:9)&&Objective.Stop==Mode.MapIndex&&Objective.Spatial,
                TEXT("the tracked stop is selected on opening the map"));
            Press(Meet?(Bakery?EKeys::Gamepad_FaceButton_Bottom:EKeys::Enter):(Bakery?EKeys::Three:EKeys::Zero));
        }
        if(F==Start+4)
        {
            const FVector Base=Bakery?FVector(-14162.,12872.,0.):FVector(-17301.,15356.,0.);
            Report(Bakery?TEXT("M 3"):TEXT("M 0"));
            Check(!Mode.bMap&&Mode.MapIndex==(Bakery?2:9)&&FVector::Dist2D(Here,Base)<110.,
                TEXT("landed at the selected district stop"));
        }
    };
    auto Approach=[&](bool Bakery)
    {
        // Walk through the middle of the bakery door before moving left
        // across the shop. The straight line to the seller clips a post.
        const bool Door=Bakery&&FVector::DotProduct(Here-FVector(-14162.,12872.,0.),FVector(.278,.961,0.))<235.;
        const FVector Goal=Door?FVector(-14077.,13133.,0.):Bakery?FVector(-13871.,13124.,0.):FVector(-16920.,15195.,0.);
        const FVector Face=Bakery?FVector(-13755.,13297.,0.):FVector(-16810.,15344.,0.);
        const double Range=FVector::Dist2D(Goal,Here);
        const double Turn=FMath::FindDeltaAngleDegrees(Yaw,(Face-Here).Rotation().Yaw);
        if(!Door&&Range<160.&&FMath::Abs(Turn)>5.)Press(Turn<0.?EKeys::Left:EKeys::Right);
        if(Door||Range>24.)
        {
            const double Angle=FMath::FindDeltaAngleDegrees(Yaw,(Goal-Here).Rotation().Yaw);
            const double Bearing=FMath::Abs(Angle);
            if(Bearing<67.5)Press(EKeys::W);
            if(Bearing>112.5)Press(EKeys::S);
            if(Bearing>=22.5&&Bearing<=157.5)Press(Angle<0.?EKeys::A:EKeys::D);
            if(!Bakery&&Range>130.)Press(EKeys::LeftShift);
        }
        else if(FMath::Abs(Turn)<16.&&Visitor.GetVelocity().Size2D()<25.&&(!Bakery||Trade.bInReach)&&F%3==0)
        {
            Report(Bakery?TEXT("order"):TEXT("greet"));
            Press(EKeys::E);
        }
        if(F%20==0)Report(Door?TEXT("door"):Bakery?TEXT("counter"):TEXT("well"));
    };
    Travel(328,false);
    Travel(446,true);
    Travel(1592,false);
    if(!Meet)
    {
        At(304,EKeys::J);
        At(311,EKeys::Enter);
        At(318,EKeys::J);
    }
    At(322,EKeys::V);
    if(F==328)Check(!J.Open&&J.Stage==(Meet?0:1)&&!Visitor.bShoulder,Meet?
        TEXT("followed the marker without opening the journal"):TEXT("accepted the Blue Knot in the journal"));
    const auto* Talk=Mode.Conversation.Get();
    if(F>=332&&F<440&&J.Stage<=1&&!Talk)Approach(false);
    if(F==446)Check(!Talk&&J.Stage==2&&!J.Witness.IsNone(),TEXT("heard the first witness"));
    if(!Talk&&(F==393||F==405||F==558||F==570||F==1650||F==1660))
        Guidance(false,TEXT("expected an active conversation"));
    if(Talk)
    {
        using EReply=FStreetTalk::EReply;
        // Talk to the witness once, then make choices through normal input.
        // No test fixture writes the witness, stage, case outcome or sale.
        if(F<446)
        {
            if(F==393)Guidance(Talk->View.Quest&&Objective.Person&&J.Stage==(Meet?0:1),
                TEXT("a greeting alone did not advance the case"));
            At(395,EKeys::P);
            At(398,EKeys::P);
            At(401,EKeys::Two);
            if(F==405)Guidance(Talk->Topic==EReply::Stranger&&J.Stage==(Meet?0:1),
                TEXT("personal question and language change preserved the stage"));
            if(F>=408&&F%6==0)Press(Meet?EKeys::Gamepad_FaceButton_Bottom:EKeys::Enter);
        }
        else if(F<1030)
        {
            if(F==558)Guidance(Talk->Who=="seller"&&Trade.Coins==3&&J.Stage==2,TEXT("seller waits for a purchase decision"));
            At(560,EKeys::Two);
            if(F==570)Guidance(Talk->Topic==EReply::Sacks&&Trade.Orders==0&&Trade.Coins==3,
                TEXT("asking about price cannot spend a coin"));
            At(578,EKeys::One);
        }
        else
        {
            if(F==1650)Guidance(Objective.Return&&Objective.Person&&J.Stage==4,TEXT("return marker on the witness"));
            At(1653,EKeys::One);
            if(F==1660)Guidance(Talk->Topic==EReply::Seal&&J.Stage==5&&J.Path==0,TEXT("evidence leaves both verdicts open"));
            At(1663,EKeys::Escape);
        }
    }
    if(F>=450&&F<1020)
    {
        if(!Talk&&!Trade.Active()&&Trade.Orders==0)Approach(true);
        if(Trade.State==ETrade::Examine&&Trade.Clock>.4f&&F%3==0)Press(EKeys::F);
    }
    if(F==1030)
    {
        const TCHAR* Modes=Mode.bPortuguese?TEXT("Duelo ou Exercício"):TEXT("Duel or Drill");
        Check(J.Stage==3&&!Trade.Active()&&Trade.Orders==1&&Trade.Meals==1&&Trade.Coins==2&&
            Objective.Hint.Contains(Modes)&&J.Hint.Contains(Modes),
            TEXT("paid once for the loaf, ate it and received the receipt"));
    }
    At(1034,EKeys::B);
    At(1044,EKeys::Four);
    if(RegiaInterface::WardrobeActive())
        At(1061,EKeys::Gamepad_DPad_Down);
    else
    {
        At(1054,EKeys::Gamepad_DPad_Right);
        At(1061,EKeys::Gamepad_DPad_Right);
    }
    At(1068,EKeys::Gamepad_FaceButton_Bottom);
    if(F==1073)Check(G&&!G->Playback&&!G->SaveEnabled&&G->Page=="menu"&&G->Tab=="train"&&
        G->Profile.Mode=="drill"&&G->Profile.Build==J.Calling&&G->Profile.Gear.OrderIndependentCompareEqual(Mode.StreetGear),
        TEXT("chose the warden drill in the training menu without changing build"));
    At(1075,EKeys::Gamepad_FaceButton_Top);
    if(F==1090)Check(G&&G->Page=="arena"&&G->Phase=="ready"&&G->Passes==0&&G->Fighters[1].Build=="warden",
        TEXT("started a fresh drill with the normal countdown"));
    if(F>=1090&&F<1580&&G&&G->Page=="arena"&&G->Phase=="fight")
    {
        // Allow one controller tick in addition to the .112 s reaction
        // used by the headless drill. The trainee only touches guard.
        const auto& Swing=G->Fighters[1].Action;
        const float Until=Swing.Contact-Swing.Elapsed;
        if((Swing.Kind=="light"||Swing.Kind=="heavy")&&!Swing.Fired&&Until>0.f&&Until<.145f)Press(EKeys::X);
    }
    if(F==1580)Check(G&&G->Page=="result"&&G->Winner==0&&G->Passes==5&&G->Record[0].Parried==5&&
        G->Record[1].Deflected==5&&G->WonCoins==0&&J.Stage==4&&J.Method=="drill",
        TEXT("earned the drill result with five live parries"));
    At(1582,EKeys::B);
    if(F==1592)Check(!G&&Dressed(),TEXT("left the drill with the same equipment"));
    if(F>=1596&&F<1670&&J.Stage==4&&!Talk)Approach(false);
    At(1672,EKeys::V);
    if(F==1677)
    {
        Notes+=FString::Printf(TEXT("evidence first=%s return=%s method=%s\n"),
            *J.Witness.ToString(),*J.Meeting.ToString(),*J.Method.ToString());
        Check(!Talk&&!J.Open&&J.Stage==5&&!J.Meeting.IsNone()&&J.Path==0&&Chapter.State.Step==0&&Visitor.bShoulder,
            TEXT("returned to the witness before any verdict"));
    }
    if(F==Verdict+26)Check(!J.Open&&J.Stage==6&&(GUsingNullRHI||J.Trace.IsValid())&&!J.Reward().IsNone()&&
        (Mode.IsFirstHill()?(Chapter.State.Step==0&&Chapter.State.File.IsEmpty()):
         (Chapter.State.Step==1&&Chapter.State.Path==J.Path)),GUsingNullRHI?TEXT("confirmed a verdict and earned the seal"):
        TEXT("confirmed a verdict and placed its street sign"));
    At(1712,EKeys::B);
    if(F>=1720&&F<1814&&G&&G->Page=="menu"&&G->Tab=="gear"&&F%4==0)
    {
        // A preview alone is insufficient. Select the awarded charm in
        // inventory, apply it, then verify it again after returning to town.
        const auto Reward=J.Reward();
        if(!Reward.IsNone()&&G->Profile.Owned.Contains(Reward)&&G->Profile.Gear.FindRef("charm")!=Reward)
        {
            // From the weapon, wrap up to charms once. Left and right
            // visit choices for that slot without changing the other gear.
            if(G->Fighters[0].Gear.FindRef("charm")==Reward)Press(EKeys::Gamepad_FaceButton_Left);
            else if(RegiaInterface::WardrobeActive())Press(F==1720?EKeys::Gamepad_DPad_Up:EKeys::Gamepad_DPad_Right);
            else Press(EKeys::Gamepad_DPad_Down);
        }
    }
    if(F==1816)Check(G&&!G->SaveEnabled&&G->Profile.Owned.Contains(J.Reward())&&
        G->Profile.Gear.FindRef("charm")==J.Reward(),TEXT("equipped the awarded seal from inventory"));
    At(1818,EKeys::B);
    if(F==1824)Check(!G&&Dressed()&&Mode.StreetGear.FindRef("charm")==J.Reward(),
        TEXT("street gear retained the seal"));

    if(Mode.IsFirstHill())
    {
        // Sign either verdict in the local journal. The full rehearsal
        // continues into the chapter ledger on its own independent clock.
        At(Verdict+3,EKeys::J);
        if(Mode.bPortuguese)At(Verdict+7,EKeys::Right);
        At(Verdict+11,EKeys::Enter);
        if(F==Verdict+15)Check(J.Confirm&&J.Stage==5,TEXT("inspect the local verdict"));
        At(Verdict+18,EKeys::Enter);
        if(F==Verdict+22)Check(J.Stage==6&&J.Path==(Mode.bPortuguese?2:1)&&Chapter.State.Step==0,
                              TEXT("confirm without unlocking Upper Lykos"));
        At(Verdict+24,EKeys::J);
        At(1830,EKeys::Tab);
        if(F==1836)Check(J.Open&&!Chapter.Book.Open&&!Chapter.Active,TEXT("Tab reopens only the local case"));
        At(1840,EKeys::Tab);
        if(F==HillFrames-2)
        {
            Check(!J.Open&&J.Stage==6&&J.Path!=0&&Chapter.State.Step==0&&!Chapter.Active&&
                !Chapter.Book.Open&&!G&&Dressed()&&Mode.StreetGear.FindRef("charm")==J.Reward()&&
                StoryGuide::Resolve(Mode).Title.IsEmpty()&&Mode.IsFirstHill(),
                TEXT("First Hill returns to the street with no distant destination"));
            if(!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS First Hill local case\n");
        }
    }
    for(const auto K:{EKeys::Tab,EKeys::J,EKeys::Enter,EKeys::V,EKeys::E,EKeys::F,EKeys::B,EKeys::Four,EKeys::X,
        EKeys::Escape,EKeys::P,EKeys::One,EKeys::Two,
        EKeys::M,EKeys::Zero,EKeys::Three,EKeys::W,EKeys::A,EKeys::S,EKeys::D,EKeys::LeftShift,EKeys::Left,EKeys::Right,
        EKeys::Gamepad_DPad_Right,EKeys::Gamepad_DPad_Up,EKeys::Gamepad_DPad_Down,EKeys::Gamepad_FaceButton_Bottom,
        EKeys::Gamepad_FaceButton_Top,EKeys::Gamepad_FaceButton_Left})
    {
        // Consume the requested edges. Report a missing binding on the
        // exact tick of the input, before a later state check can fail.
        const bool Down=Keys.RemoveSingle(K)>0;
        if(PC.IsInputKeyDown(K)!=Down)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(K,Down?IE_Pressed:IE_Released,Down?1.f:0.f));
    }
    for(const auto& Key:Keys)
        Notes+=FString::Printf(TEXT("FAILED campaign frame=%d unhandled input %s\n"),F,*Key.GetFName().ToString());
}
}

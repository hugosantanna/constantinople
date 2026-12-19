#include "CampaignProof.h"
#include "Arrival.h"
#include "ChapterRun.h"
#include "DistrictMode.h"
#include "YardJournal.h"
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
    if(Mode.FilmFrame<=ChapterStart)return;
    TGuardValue<int32> Frame(Mode.FilmFrame,Mode.FilmFrame-ChapterStart);
    TGuardValue<int32> Length(Mode.FilmLength,Mode.FilmLength-ChapterStart);
    Mode.Chapter->FilmAudio(Mode);
}

void Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC)
{
    const int32 F=Mode.FilmFrame;
    auto& Notes=Mode.FilmNotes;
    if(!Mode.bFilm||!Mode.Journal||!Mode.Chapter||GUsingNullRHI||Mode.FilmLength!=Frames)
    {
        Notes+=TEXT("FAILED TestCampaign needs a rendered, isolated film with the journal and campaign active\n");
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
        Notes+=TEXT("TestCampaign at 30 Hz. Survey fast travel covers the links between the pier, well and bakery. Interactions use the live player controller.\n");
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
    if(F>=ChapterStart+26)
    {
        Story(Mode,PC,ChapterStart);
        if(F==ChapterStart+57)
            Check(Chapter.Active&&Chapter.Outside&&G&&!G->Playback&&!G->SaveEnabled&&Dressed()&&
                G->Profile.Build==J.Calling&&G->Profile.Gear.OrderIndependentCompareEqual(Mode.StreetGear)&&
                G->Profile.Gear.FindRef("charm")==J.Reward(),TEXT("valley entered with the passenger's fitted seal"));
        if(F==Frames-2)
        {
            Check(J.Stage==6&&J.Path==Chapter.State.Path&&J.Trace.IsValid()&&Dressed()&&
                Mode.StreetGear.FindRef("charm")==J.Reward()&&!Chapter.Active&&!G&&
                Notes.Contains(TEXT("PASS the bell below")),TEXT("chapter returned control with the verdict and outfit intact"));
            if(!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS campaign continuity\n");
        }
        return;
    }
    if(F>=Verdict&&F<Verdict+26)
    {
        Story(Mode,PC,Verdict);
        return;
    }

    // Inputs are ordinary pressed and released edges. RecordYard must allow
    // the same district, trade, journal and training ticks as a human walk.
    TArray<FKey,TInlineAllocator<4>> Keys;
    auto Press=[&](FKey Key){Keys.AddUnique(Key);};
    auto At=[&](int32 Frame,FKey Key){if(F==Frame)Press(Key);};
    auto Survey=[&](FName Stop)
    {
        Notes+=FString::Printf(TEXT("survey fast travel frame=%d stop=%s\n"),F,*Stop.ToString());
        Mode.YardFilm(Stop,-120,&Visitor,&PC);
    };
    At(304,EKeys::J);
    At(311,EKeys::Enter);
    At(318,EKeys::J);
    At(322,EKeys::V);
    if(F==328)
    {
        Check(!J.Open&&J.Stage==1&&!Visitor.bShoulder,TEXT("accepted the Blue Knot in the journal"));
        Survey("Well");
    }
    if(F>=370&&F<440&&J.Stage==1&&F%10==0)Press(EKeys::E);
    if(F==446)
    {
        Check(J.Stage==2&&!J.Witness.IsNone(),TEXT("heard the first witness"));
        Survey("Bakery");
    }
    if(F>=468&&F<1020)
    {
        if(!Trade.Active()&&Trade.bInReach&&Trade.Orders==0&&F%6==0)Press(EKeys::E);
        if(Trade.State==ETrade::Examine&&Trade.Clock>.4f&&F%3==0)Press(EKeys::F);
    }
    if(F==1030)
        Check(J.Stage==3&&!Trade.Active()&&Trade.Orders==1&&Trade.Meals==1&&Trade.Coins==2,
            TEXT("paid once for the loaf, ate it and received the receipt"));
    At(1034,EKeys::B);
    At(1044,EKeys::Four);
    At(1054,EKeys::Gamepad_DPad_Right);
    At(1061,EKeys::Gamepad_DPad_Right);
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
    if(F==1592)
    {
        Check(!G&&Dressed(),TEXT("left the drill with the same equipment"));
        Survey("Well");
    }
    if(F>=1624&&F<1670&&J.Stage==4&&F%8==0)Press(EKeys::E);
    At(1672,EKeys::V);
    if(F==1677)
    {
        Notes+=FString::Printf(TEXT("evidence first=%s return=%s method=%s\n"),
            *J.Witness.ToString(),*J.Meeting.ToString(),*J.Method.ToString());
        Check(!J.Open&&J.Stage==5&&!J.Meeting.IsNone()&&J.Path==0&&Chapter.State.Step==0&&Visitor.bShoulder,
            TEXT("returned to the witness before any verdict"));
    }
    if(F==Verdict+26)Check(!J.Open&&J.Stage==6&&J.Trace.IsValid()&&!J.Reward().IsNone()&&
        Chapter.State.Step==1&&Chapter.State.Path==J.Path,TEXT("confirmed a verdict and placed its street sign"));
    At(1712,EKeys::B);
    if(F>=1720&&F<1814&&G&&G->Page=="menu"&&G->Tab=="gear"&&F%4==0)
    {
        // A preview alone is insufficient. Select the awarded charm in
        // inventory, apply it, then verify it again after returning to town.
        const auto Reward=J.Reward();
        if(!Reward.IsNone()&&G->Profile.Owned.Contains(Reward)&&G->Profile.Gear.FindRef("charm")!=Reward)
            Press(G->Fighters[0].Gear.FindRef("charm")==Reward?EKeys::Gamepad_FaceButton_Left:EKeys::Gamepad_DPad_Down);
    }
    if(F==1816)Check(G&&!G->SaveEnabled&&G->Profile.Owned.Contains(J.Reward())&&
        G->Profile.Gear.FindRef("charm")==J.Reward(),TEXT("equipped the awarded seal from inventory"));
    At(1818,EKeys::B);
    if(F==1824)Check(!G&&Dressed()&&Mode.StreetGear.FindRef("charm")==J.Reward(),
        TEXT("street gear retained the seal"));

    for(const auto K:{EKeys::J,EKeys::Enter,EKeys::V,EKeys::E,EKeys::F,EKeys::B,EKeys::Four,EKeys::X,
        EKeys::Gamepad_DPad_Right,EKeys::Gamepad_DPad_Down,EKeys::Gamepad_FaceButton_Bottom,
        EKeys::Gamepad_FaceButton_Top,EKeys::Gamepad_FaceButton_Left})
    {
        const bool Down=Keys.Contains(K);
        if(PC.IsInputKeyDown(K)!=Down)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(K,Down?IE_Pressed:IE_Released,Down?1.f:0.f));
    }
}
}

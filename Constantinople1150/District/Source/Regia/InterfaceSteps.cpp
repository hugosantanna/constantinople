#include "InterfaceWalk.h"
#include "ChapterRun.h"
#include "DistrictMode.h"
#include "HillInterior.h"
#include "StreetTalk.h"
#include "StoryGuide.h"
#include "Yard.h"
#include "YardJournal.h"
#include "YardStudio.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"

// A fixed-clock, packaged rehearsal. Authors can change the itinerary without
// shipping a new game. Every input goes to this world's player controller.
// The wire format has neither filenames nor general console commands.
namespace InterfaceWalk
{
namespace Steps
{
struct FPress {int32 Start,End;FKey Key;};
struct FObservation {int32 Frame;FString Name;};

static bool Number(const FString& S,int32& N)
{
    if(S.IsEmpty()||S.Len()>4)return false;
    N=FCString::Atoi(*S);
    return N>=0&&S==FString::FromInt(N);
}

static TMap<FString,bool> Observe(const ADistrictMode& M)
{
    TMap<FString,bool> States;
    const auto& T=M.Trade;
    const auto& J=*M.Journal;
    const auto* Talk=M.Conversation.Get();
    const auto Goal=StoryGuide::Resolve(M);
    const bool Seller=Talk&&Talk->Who=="seller"&&!T.Active();
    // First Hill uses a separate cook. A district capture must never be
    // accepted for this itinerary. Test both the location and the notice.
    const auto* Controller=M.GetWorld()?M.GetWorld()->GetFirstPlayerController():nullptr;
    const APawn* Walker=Controller?Controller->GetPawn():nullptr;
    const bool Hill=M.IsFirstHill()&&Walker&&!M.bFlying&&M.GalataIndex==INDEX_NONE;
    auto At=[&](double X,double Y)
    {
        return Hill&&!M.bMap&&M.ArrivalFade<=0.f&&
            FVector::Dist2D(Walker->GetActorLocation(),FVector(X,Y,0.))<=115.;
    };
    const bool Course=At(-20900.,24200.);
    States.Add(TEXT("hill.plan"),Hill&&M.bMap&&M.bMapPad&&M.MapIndex==9&&Goal.Stop==9);
    States.Add(TEXT("hill.west"),Course);
    States.Add(TEXT("hill.grove"),At(22360.,-13227.));
    States.Add(TEXT("hill.bakery"),At(-14162.,12872.)&&M.MapIndex==2);
    States.Add(TEXT("hill.saved"),Course&&M.NoticeSeconds>0&&M.Message==RegiaGuide::ENotice::Saved);
    States.Add(TEXT("hill.restored"),Course&&M.NoticeSeconds>0&&M.Message==RegiaGuide::ENotice::Restored);
    const auto* Visitor=Cast<AVisitor>(Walker);
    States.Add(TEXT("hill.cistern"),Hill&&!M.bMap&&M.ArrivalFade<=0.f&&Visitor&&
               M.RoomVisit&&M.RoomVisit->AtDoor(*Visitor));
    const bool Inside=Hill&&M.BelowHill()&&!M.bMap&&Visitor;
    const bool Landing=Inside&&M.RoomVisit->AtExit(*Visitor);
    States.Add(TEXT("hill.air-help"),M.IsFirstHill()&&M.bFlying&&M.bHelp&&!M.bSources);
    States.Add(TEXT("room.help"),Inside&&M.bHelp&&!M.bSources);
    States.Add(TEXT("room.lens"),Inside&&M.bOptions&&M.Preferences.Get(RegiaGuide::Lens)==86.f);
    States.Add(TEXT("room.reset"),Inside&&M.bOptions&&M.Preferences.Get(RegiaGuide::Lens)==82.f);
    States.Add(TEXT("room.stairs"),Landing&&!M.bOptions&&!M.bHelp);
    States.Add(TEXT("room.walk"),Inside&&!Landing&&!M.bOptions&&!M.bHelp);
    States.Add(TEXT("guide.lens"),M.bOptions&&M.Preferences.Get(RegiaGuide::Lens)==86.f);
    States.Add(TEXT("guide.reset"),M.bOptions&&M.NoticeSeconds>0&&M.Message==RegiaGuide::ENotice::Reset);
    States.Add(TEXT("guide.mosaics"),M.GlassNotice>0&&!M.bShowInferred);
    States.Add(TEXT("guide.paused"),M.bHoldTime&&M.HourNotice>0);
    States.Add(TEXT("guide.hidden"),M.bPhotograph);
    States.Add(TEXT("guide.photo"),M.FlightNotice>0&&M.FlyStatus==1&&!M.bPhotograph);
    States.Add(TEXT("guide.blocked"),M.bFlying&&M.FlightNotice>0&&M.FlyStatus==3);
    States.Add(TEXT("light.before"),M.Study.bOpen&&M.Study.bCompare);
    States.Add(TEXT("light.saved"),M.Study.bOpen&&M.Study.Feedback==1&&M.Study.Seconds>0);
    States.Add(TEXT("light.loaded"),M.Study.bOpen&&M.Study.Feedback==2&&M.Study.Seconds>0&&
               M.Study.Read(FLightStudy::Elevation,false)==14.f);
    States.Add(TEXT("trade.emptybag"),!T.Active()&&!T.bBread&&T.Miss<=0&&T.Reminder>0);
    States.Add(TEXT("trade.seller"),Seller);
    States.Add(TEXT("trade.loaf"),T.State==ETrade::Examine&&T.bBread);
    States.Add(TEXT("trade.reopen"),Seller&&Talk->Carrying&&T.Orders==1);
    States.Add(TEXT("trade.empty"),Seller&&T.Coins==0&&T.Meals==3);
    States.Add(TEXT("story.offer"),J.Stage==0&&!Talk&&Goal.Spatial&&Goal.Person&&Goal.Stop==9&&!M.bMap);
    States.Add(TEXT("story.witness"),J.Stage==2&&!J.Witness.IsNone());
    States.Add(TEXT("story.receipt"),J.Stage==3&&T.Orders==1&&T.Coins==2&&!T.Active());
    const auto* G=M.Yard.Get();
    const auto* Review=G?G->Review.Get():nullptr;
    States.Add(TEXT("combat.hunt-study"),Review&&Review->Test.Hunting()&&
        Review->Test.Fighters[1].Creature=="sentinel"&&Review->Selected==FYardReview::Reply&&
        Review->Values[FYardReview::Reply]==2.f);
    States.Add(TEXT("combat.countdown-pause"),G&&!Review&&G->Page=="pause"&&G->Phase=="ready"&&
        G->Profile.Mode=="duel"&&G->Countdown>0&&G->FightSeconds==0);
    States.Add(TEXT("combat.next-bout"),G&&G->Page=="menu"&&G->Tab=="train"&&G->HasKept&&
        G->FromMenu!="result"&&G->Match.Difficulty=="regular"&&G->Profile.Difficulty=="easy");
    States.Add(TEXT("combat.trial-guidance"),G&&G->Page=="pause"&&G->Profile.Mode=="dummy"&&
        G->LeonCue()==FYard::ELeonCue::Trial&&!(G->HasNext&&(G->NextBuild.Mode=="duel"||G->NextBuild.Mode=="drill")));
    States.Add(TEXT("combat.resource-warning"),G&&G->Page=="arena"&&G->Phase=="fight"&&G->Profile.Mode=="dummy"&&
        G->Feedback<=0&&G->Fighters[0].HP>=G->Fighters[0].Stats.HP&&G->Fighters[0].Stock.FindRef("red")==3&&
        G->Events.ContainsByPredicate([G](const FYardEvent& E)
        {
            return E.Kind=="out"&&!E.Actor&&E.Resource=="red"&&G->Clock-E.Clock<=.5f;
        }));
    return States;
}

struct FSequence
{
    FString Code;
    TArray<FPress> Keys;
    TArray<FObservation> Checks;
    bool Valid=false;
    FString Problem=TEXT("expected unattended offscreen run");

    explicit FSequence(const ADistrictMode& M)
    {
        FString Profile;
        const auto* Command=FCommandLine::Get();
        if(!M.bFilm||M.bInspect||M.FilmShot!="TestSteps"||!FApp::IsUnattended()||
            !FParse::Param(Command,TEXT("RenderOffscreen")))return;
        Problem=TEXT("isolated profile required");
        if(!FParse::Value(Command,TEXT("UserDir="),Profile))return;
        // ProjectSavedDir includes a trailing slash. IsSamePath compares it
        // literally, even when both refer to the same Windows directory.
        FString Saved=FPaths::ProjectSavedDir();
        FPaths::NormalizeDirectoryName(Profile);
        FPaths::NormalizeDirectoryName(Saved);
        if(FPaths::GetCleanFilename(Profile)!=TEXT("TestSteps")||
           !FPaths::IsSamePath(Profile/TEXT("Saved"),Saved))return;
        Problem=TEXT("missing or oversized input");
        if(!FParse::Value(Command,TEXT("YardSteps="),Code)||Code.Len()>3800||M.FilmSamples.IsEmpty())return;
        Problem=TEXT("expected a fresh street profile");
        if(!M.Journal||!M.Chapter||M.Arrival||M.Yard||!M.Journal->File.IsEmpty()||!M.Chapter->State.File.IsEmpty()||
            M.Journal->Stage!=0||M.Chapter->State.Step!=0||M.Trade.Orders!=0)return;
        Problem=TEXT("invalid frame count or format");
        // frames@start.Key.hold_...@frame.state.name_...
        TArray<FString> Fields,Rows,Values;
        if(Code.ParseIntoArray(Fields,TEXT("@"),false)!=3||Fields[0]!=FString::FromInt(M.FilmLength))return;
        const FKey Allowed[]={
            EKeys::A,EKeys::B,EKeys::C,EKeys::D,EKeys::E,EKeys::F,EKeys::G,EKeys::H,EKeys::I,EKeys::J,
            EKeys::K,EKeys::L,EKeys::M,EKeys::O,EKeys::P,EKeys::R,EKeys::S,EKeys::T,EKeys::V,EKeys::W,EKeys::Y,
            EKeys::Zero,EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,
            EKeys::Eight,EKeys::Nine,EKeys::F3,EKeys::F4,EKeys::F5,EKeys::F6,EKeys::F7,EKeys::F8,EKeys::F9,EKeys::F10,
            EKeys::SpaceBar,EKeys::Enter,EKeys::Escape,EKeys::Tab,EKeys::LeftShift,EKeys::LeftControl,EKeys::F12,
            EKeys::Up,EKeys::Down,EKeys::Left,EKeys::Right,EKeys::LeftBracket,EKeys::RightBracket,
            EKeys::Gamepad_LeftShoulder,EKeys::Gamepad_Special_Left,EKeys::Gamepad_FaceButton_Bottom,
            EKeys::Gamepad_FaceButton_Left,EKeys::Gamepad_FaceButton_Right,
            EKeys::Gamepad_DPad_Left,EKeys::Gamepad_DPad_Right
        };
        Problem=TEXT("too many keys");
        if(Fields[1].ParseIntoArray(Rows,TEXT("_"),false)>192)return;
        for(const auto& Row:Rows)
        {
            Problem=FString::Printf(TEXT("invalid key or timing at input %d"),Keys.Num()+1);
            int32 Start=0,Hold=0;
            if(Row.ParseIntoArray(Values,TEXT("."),false)!=3||!Number(Values[0],Start)||!Number(Values[2],Hold)||
                Hold<1||Start+Hold>=M.FilmLength||(!Keys.IsEmpty()&&Start<Keys.Last().Start))return;
            FKey Button;
            // Underscores separate rows. A pad name travels without them.
            for(const auto& Key:Allowed)
                if(Key.GetFName().ToString().Replace(TEXT("_"),TEXT("")).Equals(Values[1],ESearchCase::IgnoreCase))
                {Button=Key;break;}
            if(!Button.IsValid())return;
            // A single native photo under the isolated Saved/Views per run.
            if(Button==EKeys::F12&&(Hold!=1||Keys.ContainsByPredicate(
                [](const FPress& P){return P.Key==EKeys::F12;})))return;
            for(const auto& Previous:Keys)if(Previous.Key==Button&&Previous.End>=Start)return;
            Keys.Add(FPress{Start,Start+Hold,Button});
        }
        const auto States=Observe(M);
        Problem=TEXT("too many observations");
        if(Fields[2].ParseIntoArray(Rows,TEXT("_"),false)>64)return;
        for(const auto& Row:Rows)
        {
            Problem=FString::Printf(TEXT("invalid observation %d"),Checks.Num()+1);
            int32 Frame=0;
            FString At,State;
            if(!Row.Split(TEXT("."),&At,&State)||!Number(At,Frame)||Frame>=M.FilmLength||
                !States.Contains(State)||(!Checks.IsEmpty()&&Frame<Checks.Last().Frame))return;
            for(const auto& Press:Keys)if(Frame>=Press.Start&&Frame<=Press.End)return;
            for(const auto& Check:Checks)if(Frame==Check.Frame&&State==Check.Name)return;
            Checks.Add(FObservation{Frame,State});
        }
        Problem=TEXT("every requested frame needs a matching observation");
        for(const int32 Frame:M.FilmSamples)
            if(!Checks.ContainsByPredicate([Frame](const FObservation& C){return C.Frame==Frame;}))return;
        Valid=!Checks.IsEmpty()&&!Keys.IsEmpty();
    }
};
}

void RunSteps(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    const int32 F=M.FilmFrame;
    if(F<0)return;
    auto& Notes=M.FilmNotes;
    // One fresh process per take. No state travels to the next world.
    static const Steps::FSequence Plan(M);
    if(!Plan.Valid)
    {
        if(F==0)Notes+=TEXT("FAILED rehearsal ")+Plan.Problem+TEXT("\n");
        return;
    }
    if(F==0)Notes+=TEXT("UI rehearsal v1 ")+Plan.Code+TEXT("\n");
    auto Trace=[&]()
    {
        const auto* G=M.Yard.Get();
        const auto Here=V.GetActorLocation();
        Notes+=FString::Printf(TEXT("step frame=%d xy=%.1f,%.1f yaw=%.1f speed=%.1f talk=%s stage=%d trade=%d coins=%d meals=%d ")
            TEXT("orders=%d page=%s tab=%s mode=%s phase=%s study=%d feedback=%d\n"),
            F,Here.X,Here.Y,PC.GetControlRotation().GetNormalized().Yaw,V.GetVelocity().Size2D(),
            M.Conversation?*M.Conversation->Who.ToString():TEXT("-"),M.Journal->Stage,int32(M.Trade.State),
            M.Trade.Coins,M.Trade.Meals,M.Trade.Orders,G?*G->Page.ToString():TEXT("-"),G?*G->Tab.ToString():TEXT("-"),
            G?*G->Profile.Mode.ToString():TEXT("-"),G?*G->Phase.ToString():TEXT("-"),int32(M.Study.bOpen),M.Study.Feedback);
    };
    for(const auto& Test:Plan.Checks)if(F==Test.Frame)
    {
        const bool OK=Steps::Observe(M).FindRef(Test.Name);
        Notes+=FString::Printf(TEXT("%s rehearsal frame=%d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,*Test.Name);
        Trace();
    }
    bool Pressed=false;
    for(const auto& Key:Plan.Keys)
    {
        if(F!=Key.Start&&F!=Key.End)continue;
        const bool Down=F==Key.Start;
        Pressed|=Down;
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key.Key,Down?IE_Pressed:IE_Released,Down?1.f:0.f));
    }
    if(Pressed)Trace();
    if(F==M.FilmLength-1&&!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS rehearsal controls\n");
}
}

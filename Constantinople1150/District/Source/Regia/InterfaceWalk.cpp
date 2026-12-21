#include "InterfaceWalk.h"
#include "ChapterRun.h"
#include "DistrictMode.h"
#include "Passers.h"
#include "StoryGuide.h"
#include "StreetTalk.h"
#include "YardJournal.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"

namespace InterfaceWalk
{
// Sample each screen between key edges. Let the district handle the input,
// landings, crowd avoidance, choice of speaker, lighting and all menu state.
void Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC)
{
    const int32 F=Mode.FilmFrame;
    auto& Notes=Mode.FilmNotes;
    if(!Mode.bFilm||Mode.FilmLength!=Frames||!Mode.Journal||!Mode.Chapter||Mode.Arrival||Mode.Yard)
    {
        if(!Notes.Contains(TEXT("FAILED interface setup")))
            Notes+=TEXT("FAILED interface setup requires an isolated street walk\n");
        return;
    }
    if(F<0)return;
    const auto& J=*Mode.Journal;
    const auto& Chapter=*Mode.Chapter;
    const bool PT=FParse::Param(FCommandLine::Get(),TEXT("YardPT"));
    const bool Fresh=J.File.IsEmpty()&&Chapter.State.File.IsEmpty()&&J.Stage==0&&J.Path==0&&
        Chapter.State.Step==0&&!Chapter.Active&&!Chapter.Book.Open&&!J.Open&&
        !Mode.Trade.Active()&&Mode.Trade.Coins==3&&Mode.Trade.Orders==0;
    const FVector Here=Visitor.GetActorLocation();
    const FRotator View=PC.GetControlRotation().GetNormalized();
    const auto* Talk=Mode.Conversation.Get();
    const auto* Crowd=Mode.Pedestrians.Get();
    const bool Street=!Mode.bMap&&!Mode.bHelp&&!Mode.bOptions&&!Mode.bFlying&&!Mode.bPhotograph&&
        !Mode.Study.bOpen&&Mode.GalataIndex<0&&Mode.Reading<0&&!Talk;
    const auto Goal=StoryGuide::Resolve(Mode);
    const bool Well=Goal.Available&&Goal.Stop==9&&!Goal.Title.IsEmpty()&&!Goal.Action.IsEmpty()&&!Goal.Hint.IsEmpty();
    const bool Day=Well&&!Mode.bNight&&Goal.Spatial;
    const bool Night=Well&&Mode.bNight&&!Goal.Spatial&&Goal.Hint.Contains(TEXT(" L "));
    const bool Tracked=Mode.bMap&&Mode.bMapPad&&Mode.MapIndex==Goal.Stop&&Well;
    FString Name,Reply;
    bool Pad=false;
    const bool Greeting=Crowd&&Crowd->Greeting(Name,Reply,Mode.bPortuguese,Pad);
    auto Check=[&](int32 At,bool Good,const TCHAR* Label)
    {
        if(F!=At)return;
        const bool OK=Good&&Fresh;
        Notes+=FString::Printf(TEXT("%s interface frame=%d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Label);
        if(!OK)Notes+=FString::Printf(TEXT("state xy=%.1f,%.1f yaw=%.1f speed=%.1f site=%d read=%d map=%d stop=%d ")
            TEXT("help=%d sources=%d options=%d night=%d speaker=%s talk=%d stage=%d coins=%d\n"),
            Here.X,Here.Y,View.Yaw,Visitor.GetVelocity().Size2D(),Mode.Nearby,Mode.Reading,int32(Mode.bMap),
            Mode.MapIndex,int32(Mode.bHelp),int32(Mode.bSources),int32(Mode.bOptions),int32(Mode.bNight),
            *Name,int32(Talk!=nullptr),J.Stage,Mode.Trade.Coins);
    };

    TArray<FKey,TInlineAllocator<6>> Keys;
    auto Hold=[&](FKey Key){Keys.AddUnique(Key);};
    auto Tap=[&](int32 At,FKey Key){if(F==At)Hold(Key);};
    auto Aim=[&](double Yaw,double Pitch)
    {
        const double Turn=FMath::FindDeltaAngleDegrees(View.Yaw,Yaw);
        if(FMath::Abs(Turn)>3.8)Hold(Turn<0.?EKeys::Left:EKeys::Right);
        if(FMath::Abs(Pitch-View.Pitch)>3.)Hold(Pitch<View.Pitch?EKeys::Down:EKeys::Up);
    };

    Check(12,Street&&Day&&Mode.bPortuguese==PT&&Crowd&&Crowd->HasVisitor(),TEXT("Mese street and available quest"));
    Tap(19,EKeys::H);
    Check(36,Mode.bHelp&&!Mode.bSources,TEXT("walking controls"));
    Tap(43,EKeys::F4);
    Check(60,Mode.bHelp&&Mode.bSources,TEXT("historical sources"));
    Tap(67,EKeys::Escape);
    Check(84,Street&&Day&&Mode.Intro<=0.f,TEXT("street with the opening hint dismissed"));
    Tap(91,EKeys::O);
    Check(108,Mode.bOptions&&Mode.Preferences.Row==RegiaGuide::Lens,TEXT("options and field of view"));
    Tap(115,EKeys::Down);
    Check(132,Mode.bOptions&&Mode.Preferences.Row==RegiaGuide::Speed,TEXT("look speed selected"));
    Tap(135,EKeys::Up);
    Tap(140,EKeys::Enter);
    Check(144,Street&&Mode.Preferences.Row==RegiaGuide::Lens,TEXT("options closed without changing settings"));

    // The first map stop is also the SignSophia position in Plaques.json.
    Tap(149,EKeys::M);
    Check(168,!Chapter.Pad&&Tracked&&Day&&(F!=168||VerifyFieldControls(Notes)),TEXT("city map highlights the well"));
    Tap(174,EKeys::One);
    if(F>=178&&F<202&&Street)Aim(-33.,-23.3);
    Check(204,Street&&Mode.MapIndex==0&&Mode.Nearby==0&&Mode.ArrivalFade<=0.f,
          TEXT("Hagia Sophia plaque prompt"));
    if(Mode.Nearby==0)Tap(211,EKeys::E);
    Check(228,Mode.Reading==0&&!Mode.bSignsHidden,TEXT("reading the Hagia Sophia plaque"));
    Tap(235,EKeys::Escape);
    Tap(246,EKeys::Gamepad_Special_Left);
    Check(264,Chapter.Pad&&Tracked&&Day&&Mode.Reading<0,TEXT("View reselects the quest after a different visit"));
    Tap(274,EKeys::Enter);
    Check(300,!Chapter.Pad&&Street&&Day&&Mode.MapIndex==9&&Mode.ArrivalFade<=0.f&&
          FVector::Dist2D(Here,FVector(-17301.,15356.,0.))<110.,TEXT("Enter lands at the lane by the well"));
    Tap(303,EKeys::V);

    // Tools/square.py, WellGreetings. Approach the two real conversation
    // positions from the well instead of using the inspection teleports.
    const FVector Spinner(-16476.,14803.,0.),Bench(-15558.,14531.,0.);
    auto Walk=[&](const FVector& Stop,const FVector& Person,double Pitch)
    {
        const double Gap=FVector::Dist2D(Here,Stop);
        const double Delta=FMath::FindDeltaAngleDegrees(View.Yaw,(Stop-Here).Rotation().Yaw);
        const double Angle=FMath::Abs(Delta);
        Aim(((Gap>280.?Stop:Person)-Here).Rotation().Yaw,Pitch);
        if(Gap>11.5&&(Gap<360.||Angle<65.))
        {
            if(Angle<67.5)Hold(EKeys::W);
            if(Angle>112.5)Hold(EKeys::S);
            if(Angle>=22.5&&Angle<=157.5)Hold(Delta<0.?EKeys::A:EKeys::D);
            if(Gap>195.&&Angle<36.)Hold(EKeys::LeftShift);
            if(Gap<72.)Hold(EKeys::LeftControl);
        }
        if(F%24==0)Notes+=FString::Printf(TEXT("walk frame=%d xy=%.1f,%.1f yaw=%.1f gap=%.1f focus=%s\n"),
            F,Here.X,Here.Y,View.Yaw,Gap,*Name);
    };
    if(Street&&F>=306&&F<477)Walk(Spinner,FVector(-16523.,14635.,0.),-7.);
    if(Street&&F>=590&&F<741)Walk(Bench,FVector(-15609.,14355.,0.),-17.);
    auto Ready=[&](const FVector& Stop,const TCHAR* Who)
    {
        return Street&&Day&&!Visitor.bShoulder&&Mode.Nearby<0&&!Mode.Trade.bInReach&&
            FVector::Dist2D(Here,Stop)<37.&&Visitor.GetVelocity().Size2D()<25.&&Greeting&&Name==Who&&Reply.IsEmpty();
    };
    Check(480,Ready(Spinner,TEXT("Thekla")),TEXT("Thekla greeting prompt"));
    if(Ready(Spinner,TEXT("Thekla")))Tap(486,EKeys::E);
    using EReply=FStreetTalk::EReply;
    auto Letter=[&](EReply Topic,bool Language,int32 Choices)
    {
        return Talk&&Talk->Who=="Thekla"&&Talk->Topic==Topic&&!Talk->View.Quest&&
            Talk->View.PT==Language&&Mode.bPortuguese==Language&&!Talk->View.Line.IsEmpty()&&
            Talk->View.Choices.Num()==Choices&&Talk->Replies.Num()==Choices;
    };
    Check(504,Letter(EReply::Welcome,PT,3),TEXT("Thekla asks about her son"));
    if(Talk&&Talk->Who=="Thekla")
    {
        Tap(510,EKeys::Two);
        Tap(534,EKeys::P);
        Tap(558,EKeys::P);
        Tap(564,EKeys::One);
    }
    Check(528,Letter(EReply::Story,PT,2),TEXT("last line of the letter"));
    if(F==528&&Talk)Notes+=TEXT("letter ")+Talk->View.Line+TEXT("\n");
    Check(552,Letter(EReply::Story,!PT,2)&&!Notes.Contains(TEXT("letter ")+Talk->View.Line+TEXT("\n")),
          TEXT("P translates the same reply"));
    Check(576,Letter(EReply::Sea,PT,2),TEXT("original language and the patched sail"));
    Tap(582,EKeys::Escape);
    Check(588,Street&&Mode.bPortuguese==PT,TEXT("left the letter without taking a quest"));

    Check(744,Ready(Bench,TEXT("Loukas")),TEXT("Loukas greeting prompt"));
    if(Ready(Bench,TEXT("Loukas")))Tap(750,EKeys::Gamepad_FaceButton_Bottom);
    const bool Quick=Street&&Greeting&&Name==TEXT("Loukas")&&!Reply.IsEmpty();
    Check(768,Quick&&Pad,TEXT("gamepad greeting from the bench"));
    if(F==768&&Quick)Notes+=TEXT("bench ")+Reply+TEXT("\n");
    if(Quick)Tap(774,EKeys::E);
    Check(792,Quick&&!Pad&&!Notes.Contains(TEXT("bench ")+Reply+TEXT("\n")),TEXT("repeat greeting continues the exchange"));

    Tap(804,EKeys::L);
    Check(828,Street&&Night&&!Mode.bLateNight&&Mode.HourNotice>0.f&&Reply.IsEmpty(),TEXT("evening hint and empty bench"));
    Tap(834,EKeys::M);
    Check(852,!Chapter.Pad&&Tracked&&Night,TEXT("map explains when the witnesses return"));
    Tap(858,EKeys::Escape);
    Tap(864,EKeys::L);
    Check(876,Street&&Night&&Mode.bLateNight&&Mode.HourNotice>0.f,TEXT("late night"));
    Tap(882,EKeys::L);
    Check(900,Street&&Day&&Mode.HourNotice>0.f&&Greeting&&Name==TEXT("Loukas"),TEXT("morning brings the neighbours back"));
    Tap(903,EKeys::V);
    Check(912,Street&&Day&&Visitor.bShoulder&&Mode.bPortuguese==PT,TEXT("street controls restored"));
    if(F==Frames-2&&!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS interface controls\n");

    for(const auto Key:{EKeys::H,EKeys::F4,EKeys::Escape,EKeys::O,EKeys::Up,EKeys::Down,EKeys::Enter,
        EKeys::M,EKeys::One,EKeys::E,EKeys::Gamepad_Special_Left,EKeys::V,EKeys::Left,EKeys::Right,
        EKeys::W,EKeys::A,EKeys::S,EKeys::D,EKeys::LeftShift,EKeys::LeftControl,EKeys::Two,EKeys::P,
        EKeys::Gamepad_FaceButton_Bottom,EKeys::L})
    {
        const bool Down=Keys.Contains(Key);
        if(PC.IsInputKeyDown(Key)!=Down)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,Down?IE_Pressed:IE_Released,Down?1.f:0.f));
    }
}
}

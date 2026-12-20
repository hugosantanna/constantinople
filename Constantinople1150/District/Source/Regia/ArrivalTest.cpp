#include "Arrival.h"
#include "DistrictMode.h"
#include "Passers.h"
#include "YardArms.h"
#include "YardJournal.h"
#include "RegiaProps.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"

// Rehearse from actual controller edges. The visitor's profile is never
// opened during a take, even when a local save exists in another folder.
void ADistrictMode::RecordArrival(AVisitor* V,APlayerController* PC)
{
    const int32 F=FilmFrame;
    if(F<0)return;
    const bool Returning=FilmShot=="TestReturning";
    const bool Short=FilmShot=="TestArrival"||FilmShot=="TestCampaign"||Returning;
    auto Check=[&](int32 At,bool OK,const TCHAR* Description)
    {
        if(F==At)FilmNotes+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),At,Description);
    };
    if(!Arrival)
    {
        if(F==0)FilmNotes+=TEXT("FAILED arrival unavailable\n");
        return;
    }
    auto& A=*Arrival;
    auto Key=[&](int32 At,FKey Which)
    {
        if(F==At||F==At+1)
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Which,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
    };
    using S=EArrivalStep;
    const int32 Ask=Short?18:618;
    const int32 Start=Short?64:Ask;
    const int32 Span=Short?19:57;
    const int32 Accept=Short?182:958,Leave=Short?206:1040;
    Check(0,Yard&&!Yard->SaveEnabled&&A.Started&&A.BoatReady&&A.Step==S::Voyage,
        TEXT("aboard the skiff in an isolated profile"));
    // Check one full gesture, both lines and the empty space the reader
    // leaves for the fitted preview. Include the short skip rehearsal.
    const bool Portrait=F==Start+Span-6;
    if((!Short&&F==Ask-38)||F==Ask-4||Portrait||F==Accept+12)
        Check(F,Yard&&A.Scribe.Inspect(Yard->Eye,!Portrait,FilmNotes),
              Portrait?TEXT("reader and writing tools hidden"):TEXT("reader gaze and grip"));
    if(Short)Key(8,EKeys::SpaceBar);
    Check(Ask-4,Yard&&A.Step==S::Question&&A.Scribe.Ready()&&A.ArrivedBySkip==Short,
        TEXT("reader asks the passenger"));
    Key(Ask,EKeys::Enter);
    if(Short)
    {
        const bool Language=FParse::Param(FCommandLine::Get(),TEXT("YardPT"));
        Key(24,EKeys::P);
        Check(30,Yard&&Yard->Portuguese!=Language&&bPortuguese!=Language&&A.Step==S::Choose,
              TEXT("change language in the calling register"));
        Key(35,EKeys::P);
        Check(41,Yard&&Yard->Portuguese==Language&&bPortuguese==Language&&A.Step==S::Choose,
              TEXT("restore passenger language without leaving the register"));
        if(F==72&&!GUsingNullRHI&&Yard&&!Yard->Cinematic)
        {
            int32 X=0,Y=0;
            PC->GetViewportSize(X,Y);
            const float K=FMath::Min(X/1240.f,Y/900.f);
            const float L=.5f*(X-FMath::Min(1800.f*K,float(X))),T=.5f*(Y-900.f*K);
            bool Good=K>0&&A.Register.Hit(.5f*X,.5f*Y)==INDEX_NONE;
            for(int32 I=0;I<6;++I)Good&=A.Register.Hit(L+94.f*K,T+(231.f+94.f*I)*K)==I;
            Check(F,Good,TEXT("six clickable rows and a clear portrait"));
        }
        Key(32,EKeys::Gamepad_DPad_Down);
        Check(39,Yard&&A.Step==S::Choose&&Yard->Profile.Build=="breaker",TEXT("gamepad preview"));
        Key(43,EKeys::Gamepad_FaceButton_Right);
        Check(52,Yard&&A.Step==S::Question&&!A.Committed&&Yard->Origin.IsNone()&&
            Yard->Profile.Gear.OrderIndependentCompareEqual(A.Original.Gear),TEXT("back preserves starting inventory"));
        Key(56,EKeys::Gamepad_FaceButton_Bottom);
        Key(60,EKeys::Gamepad_DPad_Up);
        if(F==122||F==136)
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Right,F==122?IE_Pressed:IE_Released,F==122?1.f:0.f));
        Check(135,A.Yaw>35.f,TEXT("turn the lancer for a side view"));
        if(Returning)
            Check(138,A.Existing&&A.Step==S::Choose&&Yard&&!Yard->SaveEnabled&&!Yard->UsingPad&&!A.Committed&&
                A.Original.Build!=Yard->Profile.Build,TEXT("offered to keep original equipment while inspecting a different kit"));
    }
    for(int32 I=0;I<6;++I)
    {
        const int32 T=Start+I*Span;
        if(I>0)Key(T,Short?EKeys::Gamepad_DPad_Down:EKeys::Down);
        if(F!=T+Span-6)continue;
        FYardProfile Expected=A.Original;
        const auto& Names=FArrivalDraw::Builds();
        const bool Ok=Yard&&Names.IsValidIndex(I)&&A.Step==S::Choose&&A.Index==I&&
            Yard->Trial(Expected,"build",Names[I])&&!A.Committed&&Yard->Profile.Coins==A.Original.Coins&&
            Yard->Profile.Owned==A.Original.Owned&&Yard->Fighters[0].Build==Expected.Build&&
            Yard->Fighters[0].Gear.OrderIndependentCompareEqual(Expected.Gear)&&
            Yard->Fighters[0].Spells==Expected.Spells&&Yard->Fighters[0].Talents==Expected.Talents&&
            Yard->Arms&&FVector::Dist(Yard->Arms->Socket(0,"eyes"),A.Voyage.Preview())<220.;
        Check(F,Ok,*FString::Printf(TEXT("calling %d %s"),I,*Expected.Build.ToString()));
    }
    Key(Accept,Short?EKeys::Gamepad_FaceButton_Bottom:EKeys::Enter);
    if(F==Accept+12)
    {
        const bool Ready=Yard&&!Yard->SaveEnabled&&A.Step==S::Welcome&&A.Committed&&
            Yard->Origin=="duelist"&&Yard->Profile.Build=="duelist";
        Check(F,Ready,TEXT("confirmed identity"));
        // The combined campaign is one live profile, with no auxiliary replay.
        if(Ready&&FilmShot!="TestCampaign")
        {
            FYard Out;Out.Init();Out.Profile=Yard->Profile;Out.Origin=Yard->Origin;
            Out.ProfileFile=FilmFolder/TEXT("Admission.json");
            Out.Save();
            FYard In;In.Init();In.ProfileFile=Out.ProfileFile;In.Load();
            Check(F,In.SaveEnabled&&In.Origin==Out.Origin&&In.Profile.Build==Out.Profile.Build&&
                In.Profile.Gear.OrderIndependentCompareEqual(Out.Profile.Gear)&&In.Profile.Spells==Out.Profile.Spells&&
                In.Profile.Coins==Out.Profile.Coins&&In.Profile.Talents==Out.Profile.Talents,TEXT("read back equipment and origin"));
            if(Short)
            {
                // The remembered passenger and the current combat kit can differ.
                FArrival Replay;
                Replay.Existing=true;
                const bool Changed=In.Trial(In.Profile,"build","scout");
                Replay.Original=In.Profile;
                Replay.Choose(In,Replay.Register.Builds().IndexOfByKey("sage"));
                const bool Tried=In.Profile.Build=="sage";
                Replay.Confirm(In,true);
                FYard Again;Again.Init();Again.ProfileFile=In.ProfileFile;Again.Load();
                Check(F,Changed&&Tried&&Replay.Committed&&Replay.Keep&&Again.SaveEnabled&&
                    Replay.Index==Replay.Register.Builds().IndexOfByKey("duelist")&&
                    Again.Origin=="duelist"&&Again.Profile.Build=="scout"&&
                    Again.Profile.Gear.OrderIndependentCompareEqual(Replay.Original.Gear)&&
                    Again.Profile.Talents==Replay.Original.Talents&&Again.Profile.Coins==Replay.Original.Coins,
                    TEXT("replay keeps the fitted kit and original answer after retraining"));
            }
        }
    }
    Key(Leave,EKeys::Enter);
    if(F==Leave+27)
    {
        const FVector P=V->GetActorLocation(),Target=FArrivalVoyage::Landing();
        const bool Landed=A.Complete&&!Yard&&V->bShoulder&&V->GetCharacterMovement()->IsMovingOnGround()&&
            FVector::Dist2D(P,Target)<340.&&FMath::Abs(P.Z-Target.Z-90.)<20.&&
            !StreetGear.FindRef("weapon").IsNone()&&Pedestrians.IsValid()&&
            (GUsingNullRHI?StreetGear.Num()>=5:Pedestrians->StreetPieces()>=5);
        FilmNotes+=FString::Printf(TEXT("landing %s wardrobe=%d\n"),*P.ToString(),
            Pedestrians.IsValid()?Pedestrians->StreetPieces():0);
        Check(F,Landed,GUsingNullRHI?TEXT("on foot at the pier with the chosen inventory"):
            TEXT("on foot at the pier wearing the chosen kit"));
        Check(F,Market.IsValid()&&Market->Harbour.HasPassengerSkiff(),
            TEXT("skiff still afloat with both lines fast after landing"));
        Check(F,Journal&&Journal->Calling=="duelist"&&!Journal->FirstThought(bPortuguese).IsEmpty(),
            TEXT("the Blue Knot remembers the answer"));
        if(!Short&&Landed)FilmNotes+=TEXT("PASS landfall\n");
    }
    if(Short)
    {
        Key(246,EKeys::B);
        Check(258,Yard&&Yard->Page=="menu"&&Yard->Profile.Build=="duelist"&&
            Yard->Profile.Gear.OrderIndependentCompareEqual(StreetGear),TEXT("carry choice into the yard"));
        Key(270,EKeys::B);
        Check(287,!Yard&&A.Complete&&!StreetGear.IsEmpty(),TEXT("resume the pier"));
        if(F==287&&!FilmNotes.Contains(TEXT("FAILED")))FilmNotes+=TEXT("PASS arrival controls\n");
        if(Returning&&F==287&&!FilmNotes.Contains(TEXT("FAILED")))FilmNotes+=TEXT("PASS returning controls\n");
    }
}

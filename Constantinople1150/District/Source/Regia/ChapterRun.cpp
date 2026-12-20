#include "ChapterRun.h"
#include "ChapterMap.h"
#include "StoryGuide.h"
#include "StoryHUD.h"
#include "ChapterStory.h"
#include "ChapelNave.h"
#include "CryptHall.h"
#include "CryptEvidence.h"
#include "DistrictMode.h"
#include "Passers.h"
#include "YardArms.h"
#include "YardAudio.h"
#include "YardCreature.h"
#include "YardJournal.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "UpperLykos.h"
#include "ChapelGate.h"
#include "ValleyHomes.h"
#include "ValleyDead.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Misc/CommandLine.h"

namespace ChapterStreet
{
    static void Pointer(APlayerController& PC,bool Visible)
    {
        if(PC.bShowMouseCursor==Visible)return;
        PC.SetShowMouseCursor(Visible);
        if(Visible)PC.SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        else PC.SetInputMode(FInputModeGameOnly());
    }

    static void Cut(APlayerController& PC)
    {
        if(PC.PlayerCameraManager)PC.PlayerCameraManager->SetGameCameraCutThisFrame();
    }
}

void FChapterRun::Init(ADistrictMode& Mode)
{
    auto& J=*Mode.Journal;
    const TCHAR* Args=FCommandLine::Get();
    // The small map ends after the city case. It never opens or migrates
    // a full-city chapter save, even if launched with a rehearsal flag.
    if(Mode.IsFirstHill())return;
    Preview=Mode.bFilm||FParse::Param(Args,TEXT("ChapterOne"));
    AutoStart=Preview&&!Mode.bFilm;
    // A rehearsal has its own in-memory street record. Never fill in, restore
    // or modify a visitor's actual bakery verdict to demonstrate a later scene.
    if(Preview)
    {
        J=FYardJournal{};
        J.Init(FString(),Mode.bPortuguese);
        if(!Mode.bFilm)
        {
            J.Stage=6;J.Path=FParse::Param(Args,TEXT("AnnaVerdict"))?2:1;
            J.Witness="Anna";J.Meeting="Leontios";J.Method="drill";
            J.Compose(Mode.bPortuguese);
        }
    }
    const bool Local=!Preview&&!FParse::Param(Args,TEXT("NoYardSave"))&&!FParse::Param(Args,TEXT("BellVault"));
    State.Init(Local?Mode.LocalFile(TEXT("ChapterOne.json")):FString(),J);
}

void FChapterRun::Announce(const FString& Text)
{
    Notice=Text;NoticeTime=5.f;
}

bool FChapterRun::Enter(ADistrictMode& Mode,AVisitor& V,APlayerController& PC,bool SideOnly)
{
    if(Mode.IsFirstHill()||State.Step<1||!Mode.Pedestrians.IsValid()||!Mode.Pedestrians->HasVisitor()||Mode.Yard)return false;
    if(SideOnly&&State.Step<3)return false;
    CloseValley();
    Book.Open=false;Mode.Journal->Open=false;Mode.Journal->Flash=0;
    SideVisit=SideOnly;
    Active=true;AutoStart=false;
    Seconds=0;Beat=0;Kills=Total=0;
    Focus=1;NoticeTime=0;Cue=NAME_None;
    Mode.Yard=MakeShared<FYard>();
    auto& G=*Mode.Yard;
    G.TestOnly=Preview;
    G.Start(&Mode,&V,&PC);
    // Read equipment once. Campaign victories and failures are recorded by
    // ChapterState. Training coins, quarry trophies and match records are separate.
    G.SaveEnabled=false;G.TestOnly=false;G.Playback=false;
    G.Profile.Relay=false;G.Profile.Rounds=1;
    G.Profile.Mode="hunt";G.Profile.Quarry="ferryman";
    G.Profile.Locked=false;G.Centre=Centre;G.Radius=432.f;
    G.Portuguese=Mode.bPortuguese;
    G.ChapterCombat=true;
    Mode.Intro=0;
    V.GetCharacterMovement()->StopMovementImmediately();
    if(!SideVisit&&(State.Step==1||State.Step==8))Approach(Mode,PC);
    else Scene(Mode,PC);
    if(!Active)return false;
    UE_LOG(LogTemp,Display,TEXT("REGIA chapter began step=%d optional=%d"),State.Step,SideOnly?1:0);
    return true;
}

void FChapterRun::HideDead()
{
    for(auto& R:Procession)
    {
        if(R)R->Release();
        R.Reset();
    }
}

void FChapterRun::Return(ADistrictMode& Mode,AVisitor& V,APlayerController& PC)
{
    if(!Active)return;
    HideDead();
    CloseValley();
    if(!Mode.bFilm)Sound.Release();
    if(Evidence)Evidence->Release();
    if(Nave)Nave->Release();
    if(Crypt)Crypt->Release();
    Evidence.Reset();Nave.Reset();Crypt.Reset();
    if(Mode.Yard)
    {
        Mode.bPhotograph=Mode.Yard->OldPhotograph;
        PC.SetControlRotation(Mode.Yard->ParkLook);
        Mode.Yard->Release();
        Mode.Yard.Reset();
    }
    Active=Talk=Failed=Fighting=false;Book.Open=false;
    Mode.bMap=false;
    ChapterStreet::Pointer(PC,false);ChapterStreet::Cut(PC);
    Mode.bSkipMouse=true;Mode.bCursorVisible=false;
    V.bResetCamera=true;
    if(Mode.Pedestrians.IsValid())Mode.Pedestrians->ShowTraveller(V.bShoulder);
    UE_LOG(LogTemp,Display,TEXT("REGIA chapter returned step=%d choice=%d names=%d"),State.Step,State.Choice,State.Rescued);
}

void FChapterRun::Scene(ADistrictMode& Mode,APlayerController& PC)
{
    auto& G=*Mode.Yard;
    if(Outside)CloseValley();
    Centre=FVector(0,0,-27600);
    G.Centre=Centre;
    const bool Basement=State.Step>=3;
    const bool NewRoom=Under!=Basement||(!Nave&&!Crypt);
    Under=Basement;
    if(NewRoom)
    {
        HideDead();
        Kills=0;
        for(auto& At:Fallen)At=FVector::ZeroVector;
        if(Nave){Nave->Release();Nave.Reset();}
        if(Under)
        {
            Crypt=MakeShared<FCryptHall>();
            Evidence=MakeShared<FCryptEvidence>();
            Crypt->Begin(*Mode.Pedestrians.Get(),Centre);
            Evidence->Begin(*Mode.Pedestrians.Get(),Centre);
        }
        else
        {
            Nave=MakeShared<FChapelNave>();
            Nave->Begin(*Mode.Pedestrians.Get(),Centre);
        }
        if((Nave&&!Nave->Ready())||(Crypt&&!Crypt->Ready()))
        {
            if(Mode.bFilm)Mode.FilmNotes+=TEXT("FAILED missing chapter room\n");
            if(auto* V=Cast<AVisitor>(PC.GetPawn()))Return(Mode,*V,PC);
            Announce(Mode.bPortuguese?TEXT("A igreja está fechada. Tente novamente."):TEXT("The church is closed. Try again."));
            return;
        }
    }
    const FVector Last=G.Fighters[0].Feet;
    const float Angle=G.Fighters[0].Yaw;
    G.Page="chapter";G.Phase="walk";
    G.Events.Reset();G.Shots.Reset();G.CameraHit=0;
    G.Fighters[1]=FYardFighter{};
    G.Preview(G.Profile);
    auto& A=G.Fighters[0];
    A.Feet=NewRoom?Centre+FVector(-660.,0.,0.):Last;
    A.Yaw=NewRoom?0.f:Angle;
    if(NewRoom)FreeYaw=FreePitch=0;
    LastStep=A.Feet;
    A.Clock=Seconds;A.Menu=false;A.LastHurt=-100.f;
    G.Fighters[1].Feet=Centre+FVector(0.,0.,-1300.);
    G.Fighters[1].Menu=true;
    G.Fighters[1].Side=1;
    Beat=0;Focus=1;NearTag=-1;AtGoal=false;Prompt.Reset();
    CanGreet=HasTarget=OptionalTarget=false;
    TargetTag=INDEX_NONE;
    Failed=Fighting=false;Total=0;
    NoticeTime=0.f;
    Talk=!SideVisit;
    G.ChapterInsert=Talk&&(State.Step==4||State.Step==6||State.Step==7);
    if(SideVisit)State.TrackSide(true);
    ChapterStreet::Pointer(PC,Talk&&!Pad&&!Mode.bFilm);
    Aim(G,0,true);ChapterStreet::Cut(PC);
    if(Mode.bFilm)Mode.FilmNotes+=FString::Printf(TEXT("scene step=%d verdict=%d room=%s names=%d frame=%d\n"),
        State.Step,State.Path,Under?TEXT("crypt"):TEXT("nave"),State.Rescued,Mode.FilmFrame-1);
}

void FChapterRun::Speak(ADistrictMode& Mode,APlayerController& PC)
{
    const int32 At=State.Step;
    if(At==1||At==7)
    {
        if(State.Advance(At,At==7?Focus:0))
        {
            if(At==7)Cue="resolve";
            Scene(Mode,PC);
        }
        return;
    }
    if(At==8)
    {
        if(auto* V=Cast<AVisitor>(PC.GetPawn()))Return(Mode,*V,PC);
        return;
    }
    Talk=false;Beat=0;
    Mode.Yard->ChapterInsert=false;
    ChapterStreet::Pointer(PC,false);
    if(At==2||At==4||At==6)Battle(*Mode.Yard,true);
    Aim(*Mode.Yard,0,true);
    ChapterStreet::Cut(PC);
}


bool FChapterRun::Tick(ADistrictMode& Mode,AVisitor& V,APlayerController& PC,float Dt,bool Available)
{
    if(!Mode.Journal)return false;
    const bool Film=Mode.bFilm;
    const bool PT=Mode.bPortuguese;
    auto& J=*Mode.Journal;
    if(!Film&&Mode.bInBackground)return Active||Book.Open;
    Dt=Film?1.f/30.f:FMath::Clamp(Dt,0.f,.06667f);
    NoticeTime=FMath::Max(0.f,NoticeTime-Dt);
    auto Press=[&](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    auto Down=[&](FKey Key){return PC.IsInputKeyDown(Key);};
    const bool Accept=Press(EKeys::Gamepad_FaceButton_Bottom);
    const bool Decline=Press(EKeys::Gamepad_FaceButton_Right);
    const bool ControllerJournal=Down(EKeys::Gamepad_RightShoulder)&&Press(EKeys::Gamepad_LeftThumbstick);
    const bool ControllerBook=Down(EKeys::Gamepad_RightShoulder)&&Press(EKeys::Gamepad_Special_Left);
    if(Accept||Decline||Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::Gamepad_DPad_Right)||
       Press(EKeys::Gamepad_Special_Left)||Press(EKeys::Gamepad_LeftThumbstick)||
       Press(EKeys::Gamepad_DPad_Up)||Press(EKeys::Gamepad_DPad_Down)||Press(EKeys::Gamepad_FaceButton_Top)||
       Down(EKeys::Gamepad_RightTrigger)||FMath::Abs(PC.GetInputAnalogKeyState(EKeys::Gamepad_LeftY))>.23f)Pad=true;
    if(Press(EKeys::Enter)||Press(EKeys::E)||Press(EKeys::LeftMouseButton)||Press(EKeys::Left)||
       Press(EKeys::Right)||Press(EKeys::W)||Press(EKeys::Tab)||Press(EKeys::Up)||Press(EKeys::Down)||
       Press(EKeys::M)||Press(EKeys::J)||(!Active&&Press(EKeys::L))||(Outside&&Press(EKeys::T))||
       (Talk&&State.Step==7&&(Press(EKeys::One)||Press(EKeys::Two))))Pad=false;
    if(Fighting)
    {
        // A guard, spell or potion can be the first input after switching
        // devices. Change the on-screen bindings on that same frame.
        if(Press(EKeys::Gamepad_LeftTrigger)||Press(EKeys::Gamepad_LeftShoulder)||
           Press(EKeys::Gamepad_RightShoulder)||Press(EKeys::Gamepad_RightThumbstick)||
           Press(EKeys::Gamepad_FaceButton_Left))Pad=true;
        if(Press(EKeys::Z)||Press(EKeys::X)||Press(EKeys::C)||Press(EKeys::Q)||Press(EKeys::SpaceBar)||
           Press(EKeys::RightMouseButton)||Press(EKeys::One)||Press(EKeys::Two)||Press(EKeys::Three)||
           Press(EKeys::Four)||Press(EKeys::Five)||Press(EKeys::Six))Pad=false;
    }
    if((Active||Book.Open)&&Press(EKeys::P))
    {
        Mode.bPortuguese=!PT;
        J.Compose(!PT);
        if(Mode.Yard)Mode.Yard->Portuguese=!PT;
        if(!Film&&!Preview)Mode.SavePreferences();
        return true;
    }
    if(!Active)
    {
        if(Mode.IsFirstHill())return false;
        ValleyView(Mode,Mode.ReviewPosition(&V),Dt);
        if(Mode.Yard)return false;
        const int32 Previous=State.Step;
        State.Sync(J);
        if(Previous==0&&State.Step==1)
        {
            Announce(PT?TEXT("Sinos no alto vale do Lico   ·   Tab   Campanha"):
                TEXT("Bells in the Upper Lykos Valley   ·   Tab   Campaign"));
        }
        if(AutoStart)
        {
            if(Mode.Pedestrians.IsValid()&&Mode.Pedestrians->HasVisitor())
                Enter(Mode,V,PC,false);
            return true;
        }
        if(!Available&&!Book.Open)return false;
        if(!Book.Open)
        {
            const bool Main=Press(EKeys::Tab)||ControllerBook;
            const bool After=!J.Open&&State.Step>=1&&(Press(EKeys::J)||ControllerJournal);
            if(!Main&&!After)return false;
            J.Open=J.Confirm=false;
            J.Flash=Mode.Intro=0;
            Book.Show(ControllerBook||ControllerJournal,State);
            if(After&&State.Step==1)Book.Focus=0;
            ChapterStreet::Pointer(PC,!Book.Pad&&!Film);
            V.GetCharacterMovement()->StopMovementImmediately();
            Mode.bSkipMouse=true;
            return true;
        }
        const int32 Command=Book.Handle(PC,State,J);
        if(Command==0||Command==4)ChapterStreet::Pointer(PC,!Book.Pad&&!Film);
        if(Command==4)
        {
            State.TrackSide(!State.TracksSide);
            return true;
        }
        if(Command<=0)return true;
        Pad=Book.Pad;
        Book.Open=false;
        Mode.bSkipMouse=true;
        ChapterStreet::Pointer(PC,false);
        if(Command==2||(Command==3&&State.Step==0))
        {
            J.Open=true;J.Pad=Pad;J.Focus=0;J.Confirm=false;J.Flash=0;
            J.Compose(PT);
            ChapterStreet::Pointer(PC,!Pad&&!Film&&!J.Choices.IsEmpty());
        }
        else if((Command==3||Command==5)&&State.Step>=1)
        {
            if(!State.SideDone)State.TrackSide(Command==5);
            if(!Enter(Mode,V,PC,Command==5&&State.Step>=3))
                Announce(PT?TEXT("Aguarde e tente de novo."):TEXT("Wait a moment and try again."));
        }
        return true;
    }

    if(!Mode.Yard){Return(Mode,V,PC);return true;}
    auto& G=*Mode.Yard;
    const bool Quiet=Down(EKeys::LeftShift)||Down(EKeys::RightShift);
    const bool MapKey=(!Quiet&&Press(EKeys::M))||Press(EKeys::Gamepad_Special_Left);
    if(Mode.bMap)
    {
        if(MapKey||Decline||Press(EKeys::Escape)||Press(EKeys::Gamepad_Special_Right))
        {
            Mode.bMap=false;
            Mode.bSkipMouse=true;
        }
        else if(!Fighting&&Under&&!State.SideDone&&(State.Step==3||State.Step==5)&&
                (Press(EKeys::T)||Press(EKeys::Gamepad_FaceButton_Left)))
        {
            Pad=Press(EKeys::Gamepad_FaceButton_Left);
            State.TrackSide(!State.TracksSide);
            if(!State.TracksSide)SideVisit=false;
        }
        return true;
    }
    if(!Talk&&!Failed&&MapKey)
    {
        Pad=Press(EKeys::Gamepad_Special_Left);
        Mode.bMap=true;
        Mode.bSkipMouse=true;
        return true;
    }
    Seconds+=Dt;Beat+=Dt;
    G.Sequence+=Dt;G.UsingPad=Pad;
    if(Quiet&&Press(EKeys::M))G.Sound=!G.Sound;
    if(Press(EKeys::Q)||Press(EKeys::Gamepad_RightThumbstick))G.LookSide*=-1;
    if((!Fighting&&Decline)||
        (Press(EKeys::B)&&!Talk)||(!Talk&&Press(EKeys::Gamepad_LeftThumbstick)))
    {
        Return(Mode,V,PC);
        return true;
    }
    if(Outside)
    {
        ValleyTick(Mode,PC,Dt);
        if(Active&&!Film){SoundTick(Mode);Cue=NAME_None;}
        return true;
    }
    if(Nave)Nave->Advance(Seconds,State.Step);
    if(Crypt)Crypt->Advance(Seconds,State.Step);
    if(Evidence)Evidence->Advance(Seconds,State.Step,State.Rescued);
    // The first click after using a controller only reveals the pointer.
    // Never confirm a verdict or retry from a hidden cursor position.
    const bool Reveal=(Talk||Failed)&&!Film&&!PC.bShowMouseCursor&&Press(EKeys::LeftMouseButton);
    if((Talk||Failed)&&!Film)ChapterStreet::Pointer(PC,!Pad);
    if(Talk)
    {
        float X=0,Y=0;
        const int32 Hit=!Reveal&&Press(EKeys::LeftMouseButton)&&PC.GetMousePosition(X,Y)?HUD.Hit(X,Y):INDEX_NONE;
        if(State.Step==7&&(Hit>0||Press(EKeys::One)||Press(EKeys::Two)||Press(EKeys::Left)||Press(EKeys::Right)||
            Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::Gamepad_DPad_Right)))
        {
            Focus=Hit>0?Hit:Press(EKeys::One)||Press(EKeys::Left)||Press(EKeys::Gamepad_DPad_Left)?1:2;
        }
        else if(!Reveal&&(Hit==0||Accept||Press(EKeys::Enter)))Speak(Mode,PC);
        if(Active&&Talk){G.Fighters[0].Clock=Seconds;Aim(G,Dt,false);}
    }
    else if(Failed)
    {
        float HitX=0,HitY=0;
        if(!Reveal&&(Press(EKeys::Enter)||Accept||
            (Press(EKeys::LeftMouseButton)&&PC.GetMousePosition(HitX,HitY)&&HUD.Hit(HitX,HitY)==0)))
        {
            ChapterStreet::Pointer(PC,false);
            Failed=false;Battle(G,true);Aim(G,0,true);ChapterStreet::Cut(PC);
        }
    }
    else if(Fighting)FightTick(Mode,PC,Dt);
    else WalkTick(Mode,PC,Dt);
    if(Active&&!Film)
    {
        SoundTick(Mode);
        Cue=NAME_None;
    }
    return true;
}

void FChapterRun::FilmAudio(ADistrictMode& Mode)
{
    if(!Mode.bFilm||Mode.FilmFrame<=0)return;
    if(Active&&Mode.Yard)SoundTick(Mode);
    else if(!Sound.Tick(nullptr,FCryptAudioState{},false,Mode.FilmFrame-1,Mode.FilmLength,Mode.FilmFolder)&&
        !Mode.FilmNotes.Contains(TEXT("FAILED silent chapter frames")))Mode.FilmNotes+=TEXT("FAILED silent chapter frames\n");
    Cue=NAME_None;
}

void FChapterRun::SoundTick(ADistrictMode& Mode)
{
    auto& G=*Mode.Yard;
    FCryptAudioState Mix;
    Mix.Seconds=Seconds;Mix.Step=State.Step;Mix.Cue=Cue;
    Mix.Dialogue=Talk;Mix.Underground=Under;Mix.Revealed=State.Step>=4&&State.Step<7;
    if(Fighting)
    {
        Mix.Action=G.Fighters[1].Action.Kind;
        Mix.Distance=G.Range;
        const auto Bearing=(G.Fighters[1].Feet-G.Eye).GetSafeNormal2D();
        Mix.Pan=float(FVector::DotProduct(Bearing,G.View.Quaternion().GetRightVector()));
    }
    const int32 Frame=Mode.bFilm?Mode.FilmFrame-1:INDEX_NONE;
    if(!Sound.Tick(Mode.bFilm?nullptr:Mode.GetWorld(),Mix,G.Sound,Frame,Mode.bFilm?Mode.FilmLength:0,Mode.FilmFolder)
        &&Mode.bFilm&&!Mode.FilmNotes.Contains(TEXT("FAILED crypt audio")))Mode.FilmNotes+=TEXT("FAILED crypt audio\n");
    if(G.Audio)
    {
        if(Mode.bFilm)G.Audio->Capture(Frame,Mode.FilmLength,Mode.FilmFolder);
        G.Audio->Update(Mode.bFilm?nullptr:Mode.GetWorld(),G,Mode.bFilm?1.f/30.f:Mode.GetWorld()->GetDeltaSeconds());
    }
}

void FChapterRun::LookAround(ADistrictMode& Mode,APlayerController& PC,float Dt)
{
    auto Held=[&](FKey Key){return PC.IsInputKeyDown(Key)?1.f:0.f;};
    auto Stick=[&](FKey Key){const float V=PC.GetInputAnalogKeyState(Key);return FMath::Abs(V)<.17f?0.f:V;};
    float X=0,Y=0;
    PC.GetInputMouseDelta(X,Y);
    if(Mode.bSkipMouse){X=Y=0;Mode.bSkipMouse=false;}
    const auto& Options=Mode.Preferences;
    const float Rate=Dt*Options.Get(RegiaGuide::Speed);
    FreeYaw=FMath::UnwindDegrees(FreeYaw+FMath::Clamp(X,-100.f,100.f)*.14f*Options.MouseScale()+
        Rate*105.f*(Held(EKeys::Right)-Held(EKeys::Left)+Stick(EKeys::Gamepad_RightX)));
    FreePitch=FMath::Clamp(FreePitch+FMath::Clamp(Y,-100.f,100.f)*.124f*Options.VerticalMouseScale()+
        Rate*71.f*(Held(EKeys::Up)-Held(EKeys::Down)+Stick(EKeys::Gamepad_RightY)),-26.f,31.f);
}

void FChapterRun::WalkTick(ADistrictMode& Mode,APlayerController& PC,float Dt)
{
    auto& G=*Mode.Yard;
    auto& A=G.Fighters[0];
    auto Held=[&](FKey K){return PC.IsInputKeyDown(K)?1.f:0.f;};
    auto Stick=[&](FKey K){const float X=PC.GetInputAnalogKeyState(K);return FMath::Abs(X)<.17f?0.f:X;};
    const bool PT=Mode.bPortuguese;
    LookAround(Mode,PC,Dt);
    const FRotator Bearing(0.,FreeYaw,0.);
    FVector Move(Held(EKeys::W)-Held(EKeys::S)+Stick(EKeys::Gamepad_LeftY),
        Held(EKeys::D)-Held(EKeys::A)+Stick(EKeys::Gamepad_LeftX),0.);
    Move=Bearing.RotateVector(Move.GetClampedToMaxSize(1.));
    const float Speed=Held(EKeys::LeftShift)>0.f?362.f:242.f;
    A.Velocity=FMath::VInterpTo(A.Velocity,Speed*Move,Dt,16.f);
    const FVector Was=A.Feet;
    FVector At=A.Feet-Centre+A.Velocity*Dt;
    At.X=FMath::Clamp(At.X,ChapterMap::West,ChapterMap::East);
    At.Y=FMath::Clamp(At.Y,-ChapterMap::Half,ChapterMap::Half);
    const auto& Tags=ChapterMap::Tags;
    const auto& Seal=ChapterMap::Seal;
    const auto& Bell=ChapterMap::Bell;
    // Keep the capsule on the path when an object can be examined up close.
    auto Avoid=[&](const FVector& Spot,double Clearance)
    {
        const FVector Gap=At-Spot;
        if(Gap.SizeSquared2D()<Clearance*Clearance)
            At=Spot+(Gap.IsNearlyZero()?FVector(-1,0,0):Gap.GetSafeNormal2D())*Clearance;
    };
    if(Under)
    {
        Avoid(Seal,65.);
        Avoid(Bell,91.);
        // The shrouds lie on long wooden biers. Keep the feet clear along
        // both ends of each bier while leaving every name within reach.
        for(const auto& P:Tags)
            Avoid(P+FVector(FMath::Clamp(At.X-P.X,-85.,85.),0.,0.),60.);
    }
    A.Feet=Centre+At;
    A.Clock=Seconds;
    // Animate the distance actually travelled after the wall and prop clamps.
    A.Velocity=Dt>0.f?(A.Feet-Was)/Dt:FVector::ZeroVector;
    A.Speed=float(A.Velocity.Size2D());
    if(A.Speed>9.f)A.Yaw=FMath::FixedTurn(A.Yaw,float(A.Velocity.Rotation().Yaw),Dt*475.f);
    A.Forward=A.Speed;A.Strafe=0;
    if(FVector::Dist2D(A.Feet,LastStep)>70.){LastStep=A.Feet;Cue="step";}
    NearTag=-1;
    const bool SealReady=State.Step==3&&!SideVisit;
    const bool BellReady=State.Step==5&&!SideVisit;
    FVector Destination=FVector::ZeroVector;
    HasTarget=ChapterMap::Target(*this,At,Destination,TargetTag);
    const bool SeekName=TargetTag!=INDEX_NONE;
    double Nearest=1.e8;
    for(int32 I=0;I<3;++I)
    {
        if((State.Rescued&(1<<I))!=0)continue;
        const double Dist=FVector::Dist2D(At,Tags[I]);
        if(Dist<Nearest)
        {
            Nearest=Dist;
            if(Dist<158.)NearTag=I;
        }
    }
    OptionalTarget=SeekName;
    WalkTarget=Centre+Destination+FVector(0.,0.,SeekName?114.:SealReady?90.:176.);
    AtGoal=(SealReady&&FVector::Dist2D(At,Seal)<146.)||
        (BellReady&&FVector::Dist2D(At,Bell)<165.);
    if(NearTag>=0)
        Prompt=(PT?FString(TEXT("Recuperar o nome de ")):FString(TEXT("Recover the name of ")))+ChapterStory::NameTag(NearTag,PT);
    else if(AtGoal)Prompt=ChapterStory::Action(State.Step,PT);
    else if(SideVisit&&State.SideDone)
        Prompt=PT?TEXT("Os três nomes   ·   Voltar à cidade"):TEXT("All three names   ·   Return to the city");
    else
    {
        const auto Local=Bearing.UnrotateVector(Destination-At);
        const auto Angle=FMath::RadiansToDegrees(FMath::Atan2(Local.Y,Local.X));
        const TCHAR* Dir=FMath::Abs(Angle)<25.?(PT?TEXT("Em frente"):TEXT("Ahead")):
            FMath::Abs(Angle)>142.?(PT?TEXT("Atrás"):TEXT("Behind")):
            Angle<0.?(PT?TEXT("Esquerda"):TEXT("Left")):(PT?TEXT("Direita"):TEXT("Right"));
        const TCHAR* What=SeekName?(PT?TEXT("Nome"):TEXT("Name")):SealReady?(PT?TEXT("Selo"):TEXT("Seal")):
            (PT?TEXT("Sino"):TEXT("Bell"));
        Prompt=FString::Printf(TEXT("%s   ·   %s   %.1f m"),What,Dir,FVector::Dist2D(At,Destination)/100.);
    }
    if(PC.WasInputKeyJustPressed(EKeys::E)||PC.WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom))
    {
        if(NearTag>=0&&State.Rescue(NearTag))
        {
            Cue="tag";
            Announce(ChapterStory::NameTag(NearTag,PT)+TEXT("   ·   ")+ChapterStory::SideGoal(State.Rescued,PT));
        }
        else if(AtGoal&&State.Advance(State.Step))
        {
            Cue=SealReady?FName("seal"):FName("bell");
            Scene(Mode,PC);return;
        }
        else if(SideVisit&&State.SideDone)
        {
            if(auto* V=Cast<AVisitor>(PC.GetPawn()))Return(Mode,*V,PC);
            return;
        }
    }
    Aim(G,Dt,false);
}


namespace ChapterChamber
{
    static void KeepAisle(FYard& G)
    {
        // The seal lies west of the aisle, the middle bier on its north edge.
        // The two southern biers and the grain stand clear the whole circle.
        for(auto& A:G.Fighters)
        {
            A.Feet.X=FMath::Max(A.Feet.X,G.Centre.X-280.);
            A.Feet.Y=FMath::Min(A.Feet.Y,G.Centre.Y+355.);
        }
        G.Range=float(FVector::Dist2D(G.Fighters[0].Feet,G.Fighters[1].Feet));
    }
    static const FVector Watch[6]={
        FVector(277,-84,0), FVector(412,249,0), FVector(-188,358,0),
        FVector(68,-357,0),FVector(645,-242,0),FVector(-491,382,0)
    };
    static FName Skin(int32 I)
    {
        return I%3==0?FName("cryptdead"):I%3==1?FName("cryptdead1"):FName("cryptdead2");
    }
}

void FChapterRun::Battle(FYard& G,bool First)
{
    const bool Keeper=State.Step==6;
    const auto Before=G.Fighters[0];
    const int32 Serial=G.Serial;
    if(First)
    {
        Kills=0;
        Total=Keeper?1:Under?5:2;
    }
    Fighting=true;Failed=false;Talk=false;G.ChapterInsert=false;
    Beat=0;G.Profile.Quarry=Keeper?"keeper":"ferryman";
    G.Profile.Mode="hunt";G.Profile.Rounds=1;G.Profile.Relay=false;
    G.Fight();
    auto& A=G.Fighters[0];
    auto& B=G.Fighters[1];
    if(!First)
    {
        // Do not refill a flask between the dead of the same aisle.
        A.Mana=Before.Mana;A.Stock=Before.Stock;A.Cooldowns=Before.Cooldowns;
        A.HP=FMath::Min(A.Stats.HP,Before.HP+A.Stats.HP*.08f);
        A.LastHurt=A.LastSpell=0.f;
    }
    const FVector Here=First?FVector(-238.f,-35.f,0.f):(Before.Feet-Centre).GetClampedToMaxSize(308.);
    const FVector Mark=Keeper?FVector(304.,35.,0.):ChapterChamber::Watch[Kills].GetClampedToMaxSize(370.);
    A.Feet=Centre+Here;B.Feet=Centre+Mark;
    if(FVector::Dist2D(A.Feet,B.Feet)<240.)
    {
        const FVector D=Mark.GetSafeNormal2D();
        B.Feet=Centre-D*360.;
    }
    if(Under)ChapterChamber::KeepAisle(G);
    A.Yaw=float((B.Feet-A.Feet).Rotation().Yaw);B.Yaw=A.Yaw+180.f;
    G.Range=float(FVector::Dist2D(A.Feet,B.Feet));
    G.Countdown=First?1.62f:1.16f;
    // Carry a monotonically increasing event id through a chain of fights.
    for(auto& Event:G.Events)Event.Seed+=Serial;
    G.Serial+=Serial;
    G.Dice.Initialize(115037+Kills*79+State.Step*117);
    if(!Keeper)
    {
        B.ChapterSkin=ChapterChamber::Skin(Kills);
        const float Difficulty=G.Profile.Difficulty=="easy"?.78f:G.Profile.Difficulty=="expert"?1.18f:1.f;
        B.Stats.HP=(Under?52.f+5.f*float(Kills):40.f+4.f*float(Kills))*Difficulty;
        B.Stats.Armor=Under?13.f:5.f;
        B.Stats.Damage=(Under?13.5f:10.8f)*Difficulty;
        B.Stats.Reach=121.f;
        B.Stats.Block=0.f;
        B.Stats.Move=Under?182.f+Kills*10.f:158.f;
        B.Stats.Speed=Under?.94f:.82f;
        B.Stats.Poise=28.f;B.Poise=B.Stats.Poise;
        B.Stats.Pierce=.08f;
        B.Action.Kind="rise";B.Action.Duration=G.Countdown;
        B.Action.Progress=0.f;
    }
    else
    {
        B.Stats.HP*=.83f;B.Stats.Damage*=.84f;
    }
    B.HP=B.Stats.HP;
    if(Procession[Kills]){Procession[Kills]->Release();Procession[Kills].Reset();}
    Aim(G,0,true);
}

void FChapterRun::AdvanceCombat(FYard& G,float Dt)
{
    auto& B=G.Fighters[1];
    const bool Keeper=State.Step==6;
    // The ordinary risen cannot cast the Ferryman's ranged attacks. They
    // close the last metre with their hands. The keeper uses his full AI.
    if(!Keeper)
    {
        if(G.Phase=="ready")
        {
            B.Action.Progress=FMath::Clamp(Beat/FMath::Max(.1f,B.Action.Duration),0.f,1.f);
            if(G.Countdown<=Dt+.012f)B.Action=FYardAction{};
        }
        if(G.Phase=="fight")
        {
            auto& In=G.Input[1];
            In.Ahead=G.Range>106.f?1.f:0.f;
            In.Right=G.Range>245.f?.17f*FMath::Sin(G.Clock*1.7f+Kills):0.f;
            if(G.Range<=119.f&&G.Clock>=G.NextStrike&&
               (B.Action.Kind=="idle"||B.Action.Kind=="move")&&B.Stamina>=B.Stats.Cost)
            {
                const bool Heavy=Under&&(G.AICycle+Kills)%3==1;
                In.Queue(Heavy?"heavy":"light");
                ++G.AICycle;
                G.NextStrike=G.Clock+(Heavy?1.95f:1.46f);
            }
        }
    }
    G.Advance(Dt,Keeper);
    if(Under)ChapterChamber::KeepAisle(G);
}

void FChapterRun::FightTick(ADistrictMode& Mode,APlayerController& PC,float Dt)
{
    auto& G=*Mode.Yard;
    auto& A=G.Fighters[0];auto& B=G.Fighters[1];
    G.Control(PC);
    AdvanceCombat(G,Dt);
    Aim(G,Dt,false);
    if(G.Page!="result"||!Fighting||Kills>=Total)return;
    if(G.Winner!=0)
    {
        Failed=true;Fighting=false;G.Page="arena";
        ChapterStreet::Pointer(PC,!Pad&&!Mode.bFilm);
        Cue="loss";
        Prompt=Mode.bPortuguese?TEXT("Tentar de novo"):TEXT("Try again");
        return;
    }
    if(State.Step!=6){Fallen[Kills]=B.Feet;FallenYaw[Kills]=B.Yaw;}
    ++Kills;Cue="win";
    if(Kills<Total)
    {
        Battle(G,false);
        ChapterStreet::Cut(PC);
        return;
    }
    if(Mode.bFilm)Mode.FilmNotes+=FString::Printf(TEXT("PASS battle step=%d kills=%d hp=%.1f\n"),State.Step,Kills,A.HP);
    if(State.Advance(State.Step))Scene(Mode,PC);
    else if(auto* V=Cast<AVisitor>(PC.GetPawn()))Return(Mode,*V,PC);
}

void FChapterRun::Pose(APassers& Cast,const FYard& G,float Dt)
{
    // Two figures wait in the naos. The lower aisles are crowded even
    // before the first shroud moves. Cleared bodies stay where they fell.
    if(!Active||Outside)return;
    const int32 Count=Under?6:2;
    TMap<FName,FVector> Sockets;
    for(int32 I=0;I<Count;++I)
    {
        const bool Gone=Under&&State.Step>=5;
        const bool BattleHere=State.Step==2||State.Step==4;
        if(BattleHere&&(Fighting||Failed)&&I==Kills)continue;
        if(!Procession[I])Procession[I]=MakeShared<FYardCreature>();
        const bool Defeated=Gone||(BattleHere&&I<Kills);
        FYardFighter F;
        F.Creature="ferryman";F.ChapterSkin=ChapterChamber::Skin(I);
        F.Feet=Defeated&&!Fallen[I].IsNearlyZero()?Fallen[I]:Centre+ChapterChamber::Watch[I].GetClampedToMaxSize(370.);
        F.Clock=Seconds+.73f*I;
        F.HP=Defeated?0.f:F.Stats.HP;F.LastHurt=-10.f;
        F.Yaw=Defeated&&!Fallen[I].IsNearlyZero()?FallenYaw[I]:float((Centre-F.Feet).Rotation().Yaw);
        F.Action.Kind=Defeated||I==5?"down":I==0&&!Under?"idle":"sleep";
        F.Action.Progress=Defeated||I==5?1.f:0.f;
        Procession[I]->Update(Cast,F.Creature,F,FVector::Dist2D(F.Feet,G.Fighters[0].Feet),Dt,Sockets);
    }
}

void FChapterRun::Aim(FYard& G,float Dt,bool Snap)
{
    const auto& A=G.Fighters[0];
    const bool Duel=Fighting||Failed;
    const FVector Towards=Duel?(G.Fighters[1].Feet-A.Feet).GetSafeNormal2D():FRotator(0,FreeYaw,0).Vector();
    const FVector Right=FVector::CrossProduct(FVector::UpVector,Towards);
    const double Wide=Duel?FMath::Clamp((G.Range-155.)/400.,0.,1.):0.;
    FVector Want=A.Feet-Towards*(Duel?268.+56.*Wide:262.)+
        Right*(G.LookSide*(Duel?146.-52.*Wide:69.))+FVector(0.,0.,Duel?203.+32.*Wide:192.);
    FVector AimAt=A.Feet+Towards*(Duel?FMath::Min(G.Range,530.f)*.52:173.)+
        FVector(0.,0.,Duel?(State.Step==6?129.:101.):91.);
    float Angle=Duel?73.f:78.f;
    if(Talk)
    {
        const float T=FMath::SmoothStep(0.f,6.f,Beat);
        const double Sway=FMath::Sin(Beat*.61)*2.;
        Want=Centre+FVector(-782.+T*64.,-174.+T*67.,214.+Sway);
        AimAt=Centre+FVector(188.,63.,147.);
        Angle=69.f;
        if(State.Step==4)
        {
            Want=Centre+FVector(-462.+24.*T,-66.,184.+Sway);
            AimAt=Centre+FVector(-352.,0.,76.);Angle=42.f;
        }
        if(State.Step==6)
        {
            Want=Centre+FVector(476.+49.*T,63.,150.+Sway);
            AimAt=Centre+FVector(626.,104.,98.);Angle=50.f;
        }
        if(State.Step==7)
        {
            // The token and its claim share the upper half above both choices.
            Want=Centre+FVector(574.+6.*T,111.,163.+Sway);
            AimAt=Centre+FVector(605.,119.,82.);Angle=42.f;
        }
        if(State.Step==8)
        {
            Want=Centre+FVector(716.,-193.+55.*T,177.+Sway);
            AimAt=Centre+FVector(-188.,0.,126.);
        }
    }
    FVector Delta=Want-Centre;
    const double Excess=FMath::Max(0.,FMath::Max(FMath::Abs(Delta.X)-838.,FMath::Abs(Delta.Y)-532.));
    Delta.X=FMath::Clamp(Delta.X,-838.,838.);
    Delta.Y=FMath::Clamp(Delta.Y,-532.,532.);
    Delta.Z+=FMath::Min(89.,Excess*.53);
    // The lowest oil dishes reach 225 cm. Keep a clear lens below them
    // when the wall shortens the boom or a long duel raises the camera.
    if(Under&&!Talk)Delta.Z=FMath::Min(Delta.Z,203.);
    Want=Centre+Delta;
    if(!Talk)
    {
        const double Arm=FVector::Dist2D(Want,A.Feet);
        Angle+=11.f*float(1.-FMath::SmoothStep(125.,195.,Arm));
    }
    const bool Cut=Snap||FVector::DistSquared(G.Eye,Want)>FMath::Square(680.);
    G.Eye=Cut?Want:FMath::VInterpTo(G.Eye,Want,Dt,Duel?13.f:11.f);
    G.View=(AimAt-G.Eye).Rotation();
    if(!Duel&&!Talk)G.View.Pitch+=FreePitch;
    G.Lens=Cut?Angle:FMath::FInterpTo(G.Lens,Angle,Dt,9.f);
    if(Duel&&G.CameraHit>0.f)
    {
        G.View.Pitch+=.44*G.CameraHit*FMath::Sin(G.Clock*67.f);
        G.CameraHit*=FMath::Exp(-16.f*Dt);
    }
}


bool FChapterRun::OpenValley(APassers& Crowd)
{
    const FVector Site=FUpperLykos::Anchor();
    FVector Foot=Site+FVector(1700.,0.,0.);
    Foot.Z=FUpperLykos::Floor(Foot.X,Foot.Y);
    Gate=MakeShared<FChapelGate>();
    Homes=MakeShared<FValleyHomes>();
    if(!Gate->Begin(Crowd,Foot)||!Homes->Begin(Crowd,Site))
    {
        CloseValley();
        return false;
    }
    ValleyHorde=MakeShared<FCryptProcession>();
    ValleyOwner=&Crowd;
    return true;
}

// Free flight and the walk share one exterior. Leave the ordinary district
// households on their own timetable, and never move the visitor for a view.
void FChapterRun::ValleyView(ADistrictMode& Mode,const FVector& Eye,float Dt)
{
    auto* Crowd=Mode.Pedestrians.Get();
    const double Range=FVector::DistSquared(Eye,FUpperLykos::Anchor());
    if(Mode.Yard||!Crowd||!Crowd->HasVisitor()||Range>=FMath::Square(Gate?44000.:40500.))
    {
        if(Gate)CloseValley();
        return;
    }
    if(Gate&&(ValleyOwner.Get()!=Crowd||!Homes->Ready()))CloseValley();
    const bool Entering=!Gate;
    if(Entering)
    {
        ExteriorTime=FMath::Min(0.f,ExteriorTime+Dt);
        if(ExteriorTime<0.f)return;
        if(!OpenValley(*Crowd)){ExteriorTime=-1.f;return;}
    }
    if(Mode.bFreeze&&!Entering)return;
    const float Delta=Mode.bFreeze?0.f:Dt;
    ExteriorTime+=Delta;
    if(Entering||Range<FMath::Square(4500.)||ExteriorTime>=.1f)
    {
        Gate->Tick(ExteriorTime,Mode.SkyDusk,State.Step>=7);
        Homes->Tick(ExteriorTime,State.Step>=7?0.f:Mode.SkyDusk);
        ExteriorTime=0.f;
    }
    ValleyHorde->Tick(*Crowd,Eye,Delta,Mode.SkyDusk,Mode.bLateNight,State.Step);
}

void FChapterRun::Approach(ADistrictMode& Mode,APlayerController& PC)
{
    using namespace ChapterStreet;
    auto& G=*Mode.Yard;
    Outside=true;AtGate=Talk=Fighting=Failed=Under=false;
    CanGreet=HasTarget=OptionalTarget=false;
    TargetTag=INDEX_NONE;
    FreeYaw=FreePitch=Shift=0;
    Centre=FUpperLykos::Anchor();
    G.Centre=Centre;
    G.Page="chapter";G.Phase="walk";G.Preview(G.Profile);
    auto& A=G.Fighters[0];
    A.Menu=false;A.Yaw=0.f;A.Feet=Centre+FVector(-2000,0,0);
    A.Feet.Z=FUpperLykos::Floor(A.Feet.X,A.Feet.Y);
    LastStep=A.Feet;
    A.LastHurt=-100.f;
    if(!OpenValley(*Mode.Pedestrians.Get()))
    {
        if(Mode.bFilm)Mode.FilmNotes+=TEXT("FAILED missing valley exterior\n");
        if(auto* V=Cast<AVisitor>(PC.GetPawn()))Return(Mode,*V,PC);
        return;
    }
    if(Preview&&State.Step<7)
    {
        if(Mode.Celestial.bActive)Mode.SeekSky(RegiaSky::Day-19.);
        else {Mode.SetStreetHour(false,false);Mode.HourSeconds=701.f;}
    }
    Homes->Tick(0.f,State.Step>=7?0.f:Mode.SkyDusk);
    Pointer(PC,false);Cut(PC);
    G.Eye=A.Feet+FVector(-295.,71.,191.);
    G.View=(A.Feet+FVector(200.,0.,111.)-G.Eye).Rotation();G.Lens=79.f;
    if(Mode.bFilm)Mode.FilmNotes+=FString::Printf(TEXT("lycos entry %s\n"),*Centre.ToString());
}

void FChapterRun::ValleyTick(ADistrictMode& Mode,APlayerController& PC,float Dt)
{
    auto& G=*Mode.Yard;
    auto& A=G.Fighters[0];
    if(PC.WasInputKeyJustPressed(EKeys::T)||PC.WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Top))
    {
        NoticeTime=0.f;
        // Wait locally at the approach. Use the district's own sunset and
        // sunrise curves, without touching NPC schedules in another quarter.
        const bool Dusk=Mode.SkyDusk<.5f;
        if(Mode.Celestial.bActive)
        {
            // The moving sun takes longer than the fixed lighting crossfade.
            // Waiting must still work while the city clock is held or sped up.
            Mode.SeekSky((Dusk?RegiaSky::Day:RegiaSky::Period)-38.);
            Shift=76.f;
        }
        else
        {
            Mode.SetStreetHour(!Dusk,!Dusk);
            Mode.HourSeconds=Dusk?702.f:162.f;
            Shift=18.f;
        }
    }
    const float Rate=Shift>0.f?(Mode.Celestial.bActive?7.6f:1.8f):1.f;
    if(Shift>0.f&&Mode.Celestial.bActive)
        Mode.SeekSky(Mode.Celestial.Frame.Seconds+FMath::Min(Shift,Dt*Rate),false);
    else if(Shift>0.f||!Mode.bHoldTime)Mode.AdvanceHour(Dt*Rate);
    Shift=FMath::Max(0.f,Shift-Dt*Rate);
    const bool Cured=State.Step>=7;
    Gate->Tick(Dt,Mode.SkyDusk,Cured);
    Homes->Tick(Dt,Cured?0.f:Mode.SkyDusk);
    auto Held=[&](FKey K){return PC.IsInputKeyDown(K)?1.f:0.f;};
    auto Stick=[&](FKey K){const float X=PC.GetInputAnalogKeyState(K);return FMath::Abs(X)<.17f?0.f:X;};
    LookAround(Mode,PC,Dt);
    const FRotator Look(0,FreeYaw,0);
    FVector Move(Held(EKeys::W)-Held(EKeys::S)+Stick(EKeys::Gamepad_LeftY),
                 Held(EKeys::D)-Held(EKeys::A)+Stick(EKeys::Gamepad_LeftX),0.);
    Move=Look.RotateVector(Move.GetClampedToMaxSize(1.));
    const auto Was=A.Feet;
    A.Velocity=FMath::VInterpTo(A.Velocity,Move*(Held(EKeys::LeftShift)>0.f?436.f:268.f),Dt,14.f);
    auto Local=A.Feet-Centre+Dt*A.Velocity;
    Local.X=FMath::Clamp(Local.X,ChapterMap::RoadStart,ChapterMap::RoadEnd);
    Local.Y=FMath::Clamp(Local.Y,-ChapterMap::RoadHalf,ChapterMap::RoadHalf);
    A.Feet=Centre+Local;
    A.Feet.Z=FUpperLykos::Floor(A.Feet.X,A.Feet.Y);
    A.Clock=Seconds;
    A.Velocity=Dt>0.f?(A.Feet-Was)/Dt:FVector::ZeroVector;
    A.Velocity.Z=0.;
    A.Speed=float(A.Velocity.Size2D());
    if(A.Speed>9.f)A.Yaw=FMath::FixedTurn(A.Yaw,float(A.Velocity.Rotation().Yaw),Dt*470.f);
    A.Forward=A.Speed;A.Strafe=0.f;
    if(FVector::Dist2D(A.Feet,LastStep)>75.){LastStep=A.Feet;Cue="step";}
    const auto Front=Look.Vector();
    auto Want=A.Feet-Front*302.+Look.RotateVector(FVector(0.,73.*G.LookSide,201.));
    // Residents walk beyond the 530 cm mark. Raise the shortened boom before
    // smoothing so looking back from the gate clears the helm and shield.
    Want.X=FMath::Min(Want.X,Centre.X+1620.);
    Want.Y=FMath::Clamp(Want.Y,Centre.Y-500.,Centre.Y+500.);
    Want.Z+=FMath::Clamp((174.-FVector::Dist2D(Want,A.Feet))*.65,0.,103.);
    G.Eye=FMath::VInterpTo(G.Eye,Want,Dt,12.f);
    G.View=(A.Feet+Front*194.+FVector(0.,0.,106.)-G.Eye).Rotation();
    G.View.Pitch+=FreePitch;
    G.Lens=FMath::Clamp(Mode.Preferences.Get(RegiaGuide::Lens)-3.f,62.f,100.f);
    ValleyHorde->Tick(*Mode.Pedestrians.Get(),G.Eye,Dt,Mode.SkyDusk,Mode.bLateNight,State.Step);
    const double Gap=FVector::Dist2D(A.Feet,Centre+ChapterMap::Gate);
    AtGate=Gap<250.;
    const bool PT=Mode.bPortuguese;
    HasTarget=State.Step<8;
    WalkTarget=Centre+ChapterMap::Gate+FVector(0.,0.,205.);
    const bool Use=PC.WasInputKeyJustPressed(EKeys::E)||PC.WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom);
    FString Resident,Line;
    CanGreet=!AtGate&&Homes->Neighbour(A.Feet,Front,PT,Use,State.Choice,Resident,Line);
    if(CanGreet)
    {
        Prompt=(PT?FString(TEXT("Falar com ")):FString(TEXT("Talk to ")))+Resident;
        if(Use&&!Line.IsEmpty())Announce(Resident+TEXT("   ·   ")+Line);
        return;
    }
    if(AtGate)Prompt=PT?TEXT("Entrar em Santa Tecla"):TEXT("Enter Saint Thekla’s");
    else Prompt=FString::Printf(TEXT("%s   ·   %.0f m"),PT?TEXT("Santa Tecla"):TEXT("Saint Thekla’s"),Gap*.01);
    if(AtGate&&Use)
    {
        Scene(Mode,PC);
    }
}

void FChapterRun::CloseValley()
{
    if(ValleyHorde)ValleyHorde->Release();
    if(Homes)Homes->Release();
    if(Gate)Gate->Release();
    Homes.Reset();Gate.Reset();ValleyHorde.Reset();Outside=false;
    ValleyOwner.Reset();ExteriorTime=0.f;
}

bool FChapterRun::Draw(ADistrictMode& Mode,AHUD& H,UCanvas& C)
{
    if(Book.Open)
    {
        Book.Draw(H,C,Mode.bPortuguese,State,*Mode.Journal);
        return true;
    }
    if(Active&&Mode.Yard)
    {
        if(Mode.Yard->Cinematic)return true;
        if(Mode.bMap)
        {
            ChapterMap::Draw(H,C,Mode);
            return true;
        }
        if(Fighting)Mode.Yard->Draw(H,C);
        HUD.Outside=Outside;HUD.Retry=Failed;
        HUD.CanUse=Outside?(AtGate||CanGreet):AtGoal||NearTag>=0||(SideVisit&&State.SideDone);
        // Count a won encounter while the enemy falls. FightTick records the
        // kill after the animation, when the final objective leaves the HUD.
        const bool Won=Fighting&&Mode.Yard->Phase=="finish"&&Mode.Yard->Winner==0;
        const int32 Shown=Won?FMath::Min(Kills+1,Total):Kills;
        if(!Talk&&!Fighting&&!Failed&&HasTarget)
            StoryHUD::Draw(H,C,StoryGuide::Resolve(Mode),Mode.bPortuguese,true);
        HUD.Draw(H,C,State,Mode.bPortuguese,Pad,Talk,Focus,Shown,Fighting?Total:0,
            Fighting?FString():Prompt);
    }
    if(NoticeTime>0.f&&!Notice.IsEmpty()&&!Talk&&!Mode.bMap&&!Mode.Journal->Open&&!Mode.bPhotograph&&
        (Active||!Mode.Yard)&&GEngine&&C.SizeX>0)
    {
        const float Scale=FMath::Clamp(C.SizeX/1600.f,.55f,1.7f);
        float W=0,Ht=0;
        auto* Font=GEngine->GetMediumFont();
        H.GetTextSize(Notice,W,Ht,Font,Scale);
        const float Fit=FMath::Min(1.f,(C.SizeX-60.f*Scale)/FMath::Max(W,1.f));
        W*=Fit;Ht*=Fit;
        const float X=(C.SizeX-W)*.5f,Y=C.SizeY*.20f;
        H.DrawRect(FLinearColor(.009f,.019f,.027f,.9f),X-18*Scale,Y-10*Scale,W+36*Scale,Ht+20*Scale);
        H.DrawText(Notice,FLinearColor(1.f,.79f,.43f),X,Y,Font,Scale*Fit);
    }
    return Active;
}

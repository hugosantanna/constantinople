#include "Arrival.h"
#include "CampaignProof.h"
#include "ChapterRun.h"
#include "DistrictMode.h"
#include "Passers.h"
#include "YardArms.h"
#include "YardJournal.h"
#include "RegiaProps.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"

void ADistrictMode::PrepareArrival()
{
    if(bInspect||bOpenYard)return;
    const bool Replay=bFilm&&FilmShot=="TestReturning";
    const bool Rehearsal=bFilm&&(FilmShot=="TestCampaign"||FilmShot=="Landfall"||FilmShot=="TestArrival"||Replay||FilmShot=="TestWarnings");
    if(bFilm&&!Rehearsal)return;
    const TCHAR* Args=FCommandLine::Get();
    const bool Requested=FParse::Param(Args,TEXT("Arrival"));
    const bool Local=!bFilm&&!FParse::Param(Args,TEXT("NoYardSave"));
    // Returning players go straight to the district. A replay only
    // replaces a loadout if its owner deliberately confirms a new one.
    const FString File=Local?LocalFile(TEXT("BronzeYard.json")):FString();
    const bool Existing=!File.IsEmpty()&&(IFileManager::Get().FileExists(*File)||
        IFileManager::Get().FileExists(*(File+TEXT(".bak"))));
    if(Existing&&!Requested)
    {
        FYard Saved;
        Saved.Init();Saved.ProfileFile=File;
        if(Journal&&!Journal->Reward().IsNone())Saved.Profile.Owned.AddUnique(Journal->Reward());
        Saved.Load();
        if(Saved.ProfileReadOnly)
        {
            SessionOutfit=Saved.RememberVisit();
            Notify(RegiaGuide::ENotice::GearTemporary);
        }
        if(Journal)Journal->Calling=Saved.Origin;
        if(!Saved.Origin.IsNone())StreetGear=Saved.Profile.Gear;
        return;
    }
    // A named sightseeing entry skips the prologue. A first visit to the
    // default First Hill pier still opens with the crossing.
    const bool Visit=bHippodromeStart||bGroveStart||FParse::Param(Args,TEXT("ManganaPier"))||
        FParse::Param(Args,TEXT("DistrictWalk"));
    if(!Rehearsal&&!Requested&&(!Local||FApp::IsUnattended()||Visit))return;
    Arrival=MakeShared<FArrival>();
    // The replay fixture uses the original starter kit in memory. Local is
    // false during a film so no real visitor profile is consulted.
    Arrival->Existing=Existing||Replay;
    Arrival->Film=Rehearsal;
    if(bFilm)bPortuguese=FParse::Param(Args,TEXT("YardPT"));
    Intro=0;
}

bool FArrival::Begin(FYard& Game,APassers& Cast,APlayerController& PC)
{
    Original=Game.Profile;
    Index=FMath::Max(0,Register.Builds().IndexOfByKey(Original.Build));
    BoatReady=Voyage.Begin(Cast);
    ShoreReady=Scribe.Begin(Cast);
    if(!BoatReady||!ShoreReady)return false;
    Game.Centre=Voyage.Preview();
    Game.Page="arrival";
    Game.Preview(Original);
    Game.Cursor=!Film;
    if(!Film)
    {
        PC.SetShowMouseCursor(true);
        PC.SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
    }
    if(PC.PlayerCameraManager)PC.PlayerCameraManager->SetGameCameraCutThisFrame();
    Aim(Game,0.f,nullptr);
    Started=true;
    return true;
}

void FArrival::Choose(FYard& Game,int32 Which)
{
    const auto& Options=Register.Builds();
    if(Options.IsEmpty())return;
    const int32 Next=(Which+Options.Num())%Options.Num();
    FYardProfile Draft=Original;
    if(!Game.Trial(Draft,"build",Options[Next]))return;
    Index=Next;
    Game.Profile=MoveTemp(Draft);
    Game.Preview(Game.Profile);
    // At zero yaw the long shaft overlaps the grip in the portrait.
    const FName Weapon=Game.Fighters[0].Weapon();
    Yaw=Weapon=="spear"?17.f:Weapon=="longsword"?14.f:0.f;
}

void FArrival::Confirm(FYard& Game,bool KeepGear)
{
    Keep=Existing&&KeepGear;
    if(Keep)
    {
        Game.Profile=Original;
        // A visitor may have trained for a different role since landing.
        const FName Name=Game.Origin.IsNone()?Original.Build:Game.Origin;
        Index=FMath::Max(0,Register.Builds().IndexOfByKey(Name));
    }
    if(!Keep||Game.Origin.IsNone())Game.Origin=Game.Profile.Build;
    Committed=true;
    if(Game.SaveEnabled)Game.Save();
}

bool FArrival::Update(FYard& Game,APlayerController& PC,float Dt)
{
    using S=EArrivalStep;
    Age+=Dt;Seconds+=Dt;Game.Sequence+=Dt;
    int32 Width=0,Height=0;
    PC.GetViewportSize(Width,Height);
    if(Width>0&&Height>0)Aspect=float(Width)/Height;
    if(!PC.GetMousePosition(PointerX,PointerY))PointerX=PointerY=-1.f;
    auto Press=[&](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    const bool Click=Press(EKeys::LeftMouseButton);
    const int32 Button=Click?Register.Hit(PointerX,PointerY):INDEX_NONE;
    const bool Accept=Press(EKeys::Gamepad_FaceButton_Bottom);
    const bool Decline=Press(EKeys::Gamepad_FaceButton_Right);
    const bool Current=Press(EKeys::Gamepad_FaceButton_Top);
    const bool PadNext=Press(EKeys::Gamepad_DPad_Down);
    const bool PadPrev=Press(EKeys::Gamepad_DPad_Up);
    const float Turn=PC.GetInputAnalogKeyState(EKeys::Gamepad_RightX);
    if(Accept||Decline||Current||PadNext||PadPrev||FMath::Abs(Turn)>.23f)Game.UsingPad=true;
    if(Click||Press(EKeys::Enter)||Press(EKeys::SpaceBar)||Press(EKeys::Escape)||
        Press(EKeys::Up)||Press(EKeys::Down)||Press(EKeys::K)||Press(EKeys::Left)||Press(EKeys::Right))Game.UsingPad=false;
    auto Switch=[&](S To)
    {
        if((Step==S::Choose||To==S::Choose||ArrivedBySkip)&&PC.PlayerCameraManager)
            PC.PlayerCameraManager->SetGameCameraCutThisFrame();
        if(Step==S::Choose&&Game.Arms)Game.Arms->Release();
        Step=To;Age=0.f;
    };
    // Process one rising edge in one stage. Holding skip cannot also
    // accept the inscription or seal a subsequent equipment selection.
    const bool Next=Press(EKeys::Enter)||Accept||Button==6;
    if(Step==S::Voyage)
    {
        ArrivedBySkip=Press(EKeys::SpaceBar)||Accept||Button==8;
        if(ArrivedBySkip||Age>=Voyage.Duration-.0002f)Switch(S::Question);
    }
    else if(Step==S::Question)
    {
        if(Next){Switch(S::Choose);Choose(Game,Index);}
    }
    else if(Step==S::Choose)
    {
        if(Press(EKeys::R)||Press(EKeys::BackSpace)||Button==7||Decline)
        {
            Game.Profile=Original;
            Switch(S::Question);
        }
        else if(Next||(Existing&&(Current||Button==11||Press(EKeys::K))))
        {
            Confirm(Game,Current||Button==11||Press(EKeys::K));
            Switch(S::Welcome);
        }
        else
        {
            if(Button>=0&&Button<Register.Builds().Num())Choose(Game,Button);
            else if(PadNext||Press(EKeys::Down))Choose(Game,Index+1);
            else if(PadPrev||Press(EKeys::Up))Choose(Game,Index-1);
            const float KeyTurn=float(PC.IsInputKeyDown(EKeys::Right))-float(PC.IsInputKeyDown(EKeys::Left));
            const float Stick=FMath::Abs(Turn)>.19f?Turn:0.f;
            Yaw=FMath::UnwindDegrees(Yaw+Dt*87.f*(KeyTurn+Stick)+(Button==9?-28.f:Button==10?28.f:0.f));
        }
    }
    else if(Step==S::Welcome&&Next)return true;
    return false;
}

void FArrival::Aim(FYard& Game,float Dt,const FHarbourWater* Water)
{
    const bool Choosing=Step==EArrivalStep::Choose;
    Voyage.SetTime(Step==EArrivalStep::Voyage?Age:Voyage.Duration,Water);
    FMinimalViewInfo View;
    if(Choosing)
    {
        Game.Fighters[0].Yaw=Voyage.PreviewYaw()+Yaw;
        Voyage.PreviewCamera(View,Game.Fighters[0].Weapon(),Game.Fighters[0].Yaw,Aspect);
        Game.Fighters[0].Clock=Game.Sequence;
    }
    else Voyage.Camera(View);
    Game.Eye=View.Location;Game.View=View.Rotation;Game.Lens=View.FOV;
    Scribe.Tick(Dt,Game.Eye,Step==EArrivalStep::Question||Step==EArrivalStep::Welcome,!Choosing);
}

void FArrival::Pose(APassers& Cast,FYard& Game,float Dt)
{
    Cast.ShowTraveller(false);
    if(Step==EArrivalStep::Choose&&Game.Arms)Game.Arms->Update(Cast,Game,Dt);
}

void FArrival::Draw(AHUD& HUD,UCanvas& Surface,const FYard& Game)
{
    if(!Game.Cinematic)Register.Draw(HUD,Surface,Game,Step,Index,Age,PointerX,PointerY,Existing);
}

void FArrival::Release()
{
    Scribe.Release();Voyage.Release();Sound.Release();
}

bool ADistrictMode::StepArrival(AVisitor* V,APlayerController* PC,float Dt)
{
    auto& A=*Arrival;
    // The capture driver has already issued the screenshot request and
    // advanced its counter. Tick the same stage once per played frame.
    const int32 Frame=bFilm?FilmFrame-1:INDEX_NONE;
    // The pause rehearsal stops the simulation between captures. It has no continuous audio clock.
    const int32 PortLength=FilmShot=="TestCampaign"?RegiaCampaign::PortFrames:FilmShot=="TestWarnings"?0:FilmLength;
    if(!A.Started)
    {
        if(!Pedestrians.IsValid()||!Pedestrians->HasVisitor())
        {
            if((A.Age+=Dt)<4.f)return true;
            if(bFilm)FilmNotes+=TEXT("FAILED arrival cast unavailable\n");
            Arrival.Reset();return false;
        }
        A.Age=0.f;
        Yard=MakeShared<FYard>();Yard->Start(this,V,PC);
        Yard->Playback=bFilm;
        Yard->Cinematic=bFilm&&FParse::Param(FCommandLine::Get(),TEXT("YardClean"));
        if(!A.Begin(*Yard,*Pedestrians.Get(),*PC))
        {
            if(bFilm)FilmNotes+=TEXT("FAILED arrival boat or reader unavailable\n");
            A.Release();Yard->Release();Yard.Reset();Arrival.Reset();
            return false;
        }
        if(bNight)SetLight(false);
        if(bFilm)FilmNotes+=TEXT("PASS arrival skiff and reader\n");
    }
    if(A.Complete)
    {
        if(bFilm&&!A.Sound.Tick(nullptr,A.Step,A.Age,A.Index,true,Frame,PortLength,FilmFolder))
            FilmNotes+=TEXT("FAILED shore sound mix\n");
        A.Age+=Dt;
        if(bFilm&&Frame==PortLength-1){A.Release();Arrival.Reset();}
        return false;
    }
    if(!bFilm&&bInBackground)return true;
    if(PC->WasInputKeyJustPressed(EKeys::P))
    {
        bPortuguese=!bPortuguese;
        Yard->Portuguese=bPortuguese;
        if(Journal)Journal->Compose(bPortuguese);
        if(!bFilm)SavePreferences();
    }
    const float Delta=bFilm?(Frame<0?0.f:1.f/30.f):FMath::Clamp(Dt,0.f,.08333f);
    const auto Previous=A.Step;
    const bool Land=A.Update(*Yard,*PC,Delta);
    FHarbourWater* Water=nullptr;
    if(auto* Props=Market.Get())
    {
        Water=&Props->Harbour;
        Water->Advance(GetWorld(),Yard->Eye,Dt);
        if(A.Step==EArrivalStep::Voyage)Water->ArrivalWake(A.Age,Delta);
    }
    A.Aim(*Yard,Delta,Water);
    if(A.Step!=Previous)
        UE_LOG(LogTemp,Display,TEXT("REGIA landing stage=%d time=%.2f kit=%s"),int32(A.Step),A.Seconds,*Yard->Profile.Build.ToString());
    if(!A.Sound.Tick(bFilm?nullptr:GetWorld(),A.Step,A.Age,A.Index,bFilm||Yard->Sound,Frame,bFilm?PortLength:0,FilmFolder)&&bFilm)
        FilmNotes+=TEXT("FAILED arrival sound mix\n");
    if(!Land)return true;

    // Resolve the spot at the instant of landing. A dock worker may have
    // crossed the approach while the visitor was reading the register.
    FVector Foot;
    const FVector Base=FArrivalVoyage::Landing();
    const bool Clear=FindLanding(V,Base,bNight,Foot,115.)||
        FindLanding(V,Base+FRotator(0.,FArrivalVoyage::ClerkYaw()+180.,0.).Vector()*240.,bNight,Foot,94.);
    if(bFilm&&!Clear)FilmNotes+=TEXT("FAILED occupied landing\n");
    if(Clear)
    {
        const double Height=V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+3.;
        Go(V,PC,Foot+FVector(0.,0.,Height),FRotator(-8.,FArrivalVoyage::ClerkYaw()+180.,0.));
        V->bShoulder=true;
        ArrivalFade=.36f;
    }
    else
    {
        // A missing pier or a changed map must never strand a player.
        ResetVisitor(V,PC);
        Notify(RegiaGuide::ENotice::Blocked);
    }
    if(PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    PC->SetShowMouseCursor(false);
    PC->SetInputMode(FInputModeGameOnly());
    bSkipMouse=true;bCursorVisible=false;Intro=0;
    StreetGear=Yard->Profile.Gear;
    if(Chapter)Chapter->Pad=Yard->UsingPad;
    if(Journal)Journal->Calling=Yard->Origin;
    if(!Yard->SaveEnabled)SessionOutfit=Yard->RememberVisit();
    if(Yard->ProfileReadOnly)Notify(RegiaGuide::ENotice::GearTemporary);
    A.Complete=true;
    if(Clear&&Water)Water->Moor(MoveTemp(A.Voyage));
    else A.Voyage.Release();
    A.Scribe.Release();
    Yard->Release();Yard.Reset();
    if(!bFilm||FilmShot=="TestWarnings"){A.Sound.Release();Arrival.Reset();}
    return true;
}

#include "Yard.h"
#include "Delve.h"
#include "CryptResident.h"
#include "DistrictMode.h"
#include "YardAudio.h"
#include "YardArms.h"
#include "YardHUD.h"
#include "YardJournal.h"
#include "YardStudio.h"
#include "YardModels.h"
#include "YardMenu.h"
#include "InterfaceStyle.h"
#include "WardrobeLayout.h"
#include "YardShowcase.h"
#include "YardCollectionDraw.h"
#include "YardEffects.h"
#include "RegiaProps.h"
#include "Passers.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Engine/Canvas.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Camera/CameraTypes.h"
#include "Misc/CommandLine.h"
#include "Misc/App.h"

void FYard::Preview(const FYardProfile& P)
{
    FYardFighter& A=Fighters[0];
    A=FYardFighter{};
    static_cast<FYardProfile&>(A)=P;
    A.Side=0;A.Stats=Attributes(P);A.Feet=Centre;A.Menu=true;
    A.HP=A.Stats.HP;A.Stamina=A.Stats.Stamina;A.Mana=A.Stats.Mana;A.Clock=Sequence;
    // Portrait takes face the eastern arcade. At the other bearing
    // its bright paving reflection obscures the shirt and the shield.
    A.Yaw=Site?-12.f:8.f;
    Fighters[1].Menu=true;Fighters[1].Side=1;
    Fighters[1].Feet=Centre+FVector(0,0,-700);
}

bool FYard::Change(FName Type,FName Id,FName Slot,int32 Index)
{
    bool Ok=Trial(Profile,Type,Id,Slot,Index);
    if(!Ok)
    {
        const bool PT=Portuguese;
        if(Profile.Locked)Notice=PT?TEXT("Reinicie o treino para trocar."):TEXT("Restart training to change gear.");
        else if(Type=="learn")Notice=PT?TEXT("Confira os pontos e o talento anterior."):TEXT("Check points and the preceding talent.");
        else if(Type=="refund")Notice=PT?TEXT("Devolva os talentos seguintes primeiro."):TEXT("Refund later talents first.");
        else if(Type=="sell")Notice=PT?TEXT("Desequipe primeiro. Empréstimos ficam aqui."):TEXT("Unequip it first. Loans stay here.");
        else if(Type=="buy")Notice=PT?TEXT("Confira a bolsa e o preço."):TEXT("Check your purse and the price.");
        else if(Type=="remove")Notice=PT?TEXT("Mantenha uma arma na mão."):TEXT("Keep one weapon in hand.");
        else if(const auto* D=Items.Find(Id);D&&D->Slot=="shield")
            Notice=PT?TEXT("Equipe uma arma de uma mão."):TEXT("Select a one-handed weapon first.");
        else Notice=PT?TEXT("Essa combinação não serve."):TEXT("That combination is unavailable.");
        Event("out",0);
    }
    else
    {
        if(const auto* D=Items.Find(Id))
        {
            const bool Stow=D->Hands==2&&Type=="equip";
            Notice=D->Name(Portuguese)+(Stow?(Portuguese?TEXT("  ·  duas mãos"):TEXT("  ·  two hands")):TEXT(""));
        }
        else if(const auto* T=Talents.Find(Id))
        {
            const TCHAR* Result=Type=="learn"?(Portuguese?TEXT("Você aprendeu "):TEXT("Learned ")):
                (Portuguese?TEXT("Ponto recuperado  ·  "):TEXT("Point refunded  ·  "));
            Notice=FString(Result)+T->Name(Portuguese);
        }
        else if(const auto* S=Spells.Find(Id))Notice=S->Name(Portuguese);
        else if(const auto* B=Builds.Find(Id))Notice=B->Name(Portuguese);
        else if(RegiaInterface::IronPolishActive()&&!ChapterCombat)Notice.Reset();
        else Notice=Portuguese?TEXT("Pronto"):TEXT("Ready");
        Preview(Profile);
        // An equipped item can be on any socket. The active weapon alone
        // does not identify which material the visitor has just fastened.
        if(Type=="equip"&&!Playback&&!TestOnly)Event("equip",0,0.f,NAME_None,false,Id);
        else Event(Type=="learn"?"learn":Type=="equip"?"equip":"select");
        if(SaveEnabled)Save();
    }
    Feedback=Ok?1.3f:2.2f;
    return Ok;
}

void FYard::OpenMenu(FName NewTab)
{
    if(Page!="menu")
    {
        FromMenu=Page;
        HasKept=Page=="arena"||Page=="pause"||Page=="result";
        if(HasKept)
        {
            Kept[0]=Fighters[0];Kept[1]=Fighters[1];
            Match=Profile;MatchSite=Site;
            ApplyNext();
            if(Audio)Audio->Release();
        }
    }
    Page="menu";Tab=NewTab;Profile.Locked=false;
    PreviewYaw=0;PreviewZoom=1;Feedback=0;
    if(!Menu)Menu=MakeShared<FYardMenu>();
    Menu->Reset();
    Preview(Profile);
    Input[0]=FYardIntent{};
}

void FYard::CloseMenu()
{
    if(!HasKept){Leave();return;}
    Fighters[0]=Kept[0];Fighters[1]=Kept[1];HasKept=false;
    NextBuild=Profile;NextSite=Site;HasNext=true;
    Profile=Match;
    // New purchases stay in the purse. The earlier match is resumed
    // with its two snapshots, including spell charges and cooldowns.
    Profile.Coins=NextBuild.Coins;
    Page=FromMenu=="result"?"result":"pause";
    SetSite(MatchSite);UpdateCamera(0,16.f/9.f);
    // The ongoing fight keeps the original two builds. Only a new match
    // takes the next equipment selection, so a menu cannot refill vitals.
    Feedback=0;
}

void FYard::ApplyNext()
{
    if(!HasNext)return;
    NextBuild.Coins=Profile.Coins;
    Profile=NextBuild;HasNext=false;SetSite(NextSite);
}

void FYard::Leave()
{
    ReturnRequested=true;
}

TSharedPtr<FYardVisit> FYard::RememberVisit()const
{
    auto Visit=MakeShared<FYardVisit>();
    static_cast<FYardProfile&>(*Visit)=HasNext?NextBuild:Profile;
    Visit->Locked=false;
    Visit->Seals=Seals;Visit->Crossed=Crossed;
    Visit->Wins=Wins;Visit->Losses=Losses;
    Visit->Site=HasNext?NextSite:Site;
    Visit->Sound=Sound;Visit->Origin=Origin;
    Visit->ReadOnly=ProfileReadOnly;
    return Visit;
}

void FYard::LoadVisitor(const FYardVisit* Session,const FYardJournal* Journal)
{
    const FName Seal=Journal?Journal->Reward():NAME_None;
    if(Session&&(!SaveEnabled||Session->ReadOnly))
    {
        Profile=*Session;
        if(Session->ReadOnly)
        {
            // The primary and backup stay untouched for the rest of this
            // visit. A fresh game process can check the files again.
            SaveEnabled=false;ProfileReadOnly=true;
            Wins=Session->Wins;Losses=Session->Losses;
            Seals=Session->Seals;Crossed=Session->Crossed;
            Origin=Session->Origin;Site=Session->Site;Sound=Session->Sound;
        }
    }
    // Load needs the journal's permission to restore an equipped seal.
    if(!Seal.IsNone())Profile.Owned.AddUnique(Seal);
    if(SaveEnabled)Load();
}

void FYard::Start(ADistrictMode* Mode,AVisitor* V,APlayerController* PC)
{
    Init();
    Stage=Mode->GetWorld();
    OldNight=Mode->bNight;OldPhotograph=Mode->bPhotograph;
    OldLate=Mode->bLateNight;OldHourSeconds=Mode->HourSeconds;OldSkyDusk=Mode->SkyDusk;
    OldSkySeconds=Mode->Celestial.bActive?Mode->Celestial.Frame.Seconds:-1.;
    OldTorchChoice=Mode->TorchChoice;
    Park=V->GetActorLocation();ParkLook=PC->GetControlRotation();
    V->GetCharacterMovement()->StopMovementImmediately();
    Mode->Intro=0;Mode->bPhotograph=false;
    Portuguese=Mode->bPortuguese;
    const bool Reviewing=!Vault&&!Mode->bInspect&&
        (Mode->bFilm?(Mode->FilmShot=="TestModels"||Mode->FilmShot=="Pose"):FParse::Param(FCommandLine::Get(),TEXT("RegiaModels")));
    SaveEnabled=!Reviewing&&!Vault&&!Mode->bInspect&&!Mode->bFilm&&!TestOnly&&!FParse::Param(FCommandLine::Get(),TEXT("NoYardSave"))
        &&!FParse::Param(FCommandLine::Get(),TEXT("BellVault"));
    ProfileFile=SaveEnabled?Mode->LocalFile(TEXT("BronzeYard.json")):FString();
    if(ProfileFile.IsEmpty())SaveEnabled=false;
    // Temporary weapons, armour and spells belong to the run from the
    // beginning. Do not load a saved build, a session outfit or its seals.
    if(!Vault&&!Reviewing)LoadVisitor(Mode->SessionOutfit.Get(),Mode->Journal.Get());
    // A direct trip to training bypasses the district's normal profile read.
    if(Mode->Journal&&!Origin.IsNone())Mode->Journal->Calling=Origin;
    ReturnRequested=false;Cursor=false;
    SetSite(Site);
    Arms=MakeShared<FYardArms>();
    // The district device records the walk, winch and street ambience.
    // For a dual recording, keep every vault voice on its own 32 kHz track.
    const bool SplitMix=Mode->bFilm&&Vault&&FCryptResident::Film(Mode->FilmShot)&&
        FParse::Param(FCommandLine::Get(),TEXT("ExpeditionAudio"))&&
        FParse::Param(FCommandLine::Get(),TEXT("ReviewMix"));
    Audio=MakeShared<FYardAudio>(SplitMix);
    if(SplitMix)Mode->FilmNotes+=TEXT("tracks=room+yard\n");
    if(!GUsingNullRHI)Visuals=MakeShared<FYardEffects>();
    Eye=FVector::ZeroVector;
    OpenMenu("gear");
    UpdateCamera(0,16.f/9.f);
    if(Reviewing)
    {
        Sound=false;
        Models=MakeShared<FYardModels>();
        Models->Start(*this);
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA native Bronze Yard open at %s"),*Centre.ToString());
}

void FYard::Control(APlayerController& PC)
{
    auto Held=[&](FKey K){return PC.IsInputKeyDown(K);};
    auto Press=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    auto& I=Input[0];
    I.Ahead=FMath::Clamp(float(Held(EKeys::W))-float(Held(EKeys::S))+PC.GetInputAnalogKeyState(EKeys::Gamepad_LeftY),-1.f,1.f);
    I.Right=FMath::Clamp(float(Held(EKeys::D))-float(Held(EKeys::A))+PC.GetInputAnalogKeyState(EKeys::Gamepad_LeftX),-1.f,1.f);
    const bool Left=Held(EKeys::Z)||Held(EKeys::LeftMouseButton)||Held(EKeys::Gamepad_RightTrigger);
    I.Hold=Left;
    I.Block=Held(EKeys::X)||Held(EKeys::RightMouseButton)||Held(EKeys::Gamepad_LeftTrigger);
    if(Phase!="fight")return;
    const FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six};
    const FName Drinks[]={"red","blue","green"};
    for(int32 J=0;J<6;++J)if(Press(Keys[J]))I.Queue(J<3?Fighters[0].Spells[J]:Drinks[J-3]);
    if(Press(EKeys::Gamepad_DPad_Left))I.Queue(Fighters[0].Spells[0]);
    if(Press(EKeys::Gamepad_DPad_Up))I.Queue(Fighters[0].Spells[1]);
    if(Press(EKeys::Gamepad_DPad_Right))I.Queue(Fighters[0].Spells[2]);
    if(Press(EKeys::Gamepad_DPad_Down))I.Queue("red");
    if(Press(EKeys::Gamepad_FaceButton_Left))I.Queue("blue");
    if(Press(EKeys::Gamepad_FaceButton_Right))I.Queue("green");
    if(Press(EKeys::SpaceBar)||Press(EKeys::Gamepad_FaceButton_Bottom))I.Queue("dodge");
    else if(Press(EKeys::E)||Press(EKeys::Gamepad_LeftShoulder))I.Queue("bash");
    else if(Press(EKeys::C)||Press(EKeys::Gamepad_RightShoulder))I.Queue("heavy");
    else if(Press(EKeys::Z)||Press(EKeys::LeftMouseButton)||Press(EKeys::Gamepad_RightTrigger))I.Queue("light");
}

bool FYard::Tick(ADistrictMode* Mode,AVisitor* V,APlayerController* PC,float Dt)
{
    if(!Active())return false;
    Sequence+=Dt;Feedback=FMath::Max(0.f,Feedback-Dt);
    auto Press=[&](FKey K){return PC->WasInputKeyJustPressed(K);};
    int32 Width=0,Height=0;
    PC->GetViewportSize(Width,Height);
    const float Aspect=Height>0?float(Width)/Height:16.f/9.f;
    if(Vault)
    {
        if(!ReturnRequested&&!Playback)Vault->Tick(*PC,Dt,Aspect);
        if(ReturnRequested)ReturnToStreet(Mode,V,PC);
        return true;
    }
    const bool Background=!Mode->bFilm&&!FApp::HasFocus();
    if(Background)
    {
        if(Page=="arena")
        {
            Page="pause";
            Input[0]=FYardIntent{};
            if(Audio)Audio->Release();
        }
        if(Review){Review->Playing=false;Review->Drag=INDEX_NONE;}
        if(Models)Models->Suspend();
        return true;
    }
    auto SetMenuCursor=[&](bool Visible)
    {
        if(Cursor==Visible)return;
        Cursor=Visible;
        PC->SetShowMouseCursor(Cursor);
        if(Cursor)PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
                .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        else PC->SetInputMode(FInputModeGameOnly());
    };
    if(Models)
    {
        SetMenuCursor(true);
        Models->Tick(*this,*PC,Dt);
        return true;
    }
    if(!Playback&&!GalleryRequest.IsNone()&&!Gallery&&Page=="menu"&&Tab=="gear")
    {
        // -YardGallery can enter before the inventory's first input tick.
        SetMenuCursor(true);
        Gallery=MakeShared<FYardShowcase>();
        Gallery->Start(GalleryRequest);
        GalleryRequest=NAME_None;
    }
    auto ToggleSound=[&]()
    {
        Sound=!Sound;if(!Sound&&Audio)Audio->Release();
        if(SaveEnabled)Save();
    };
    if(!Playback&&Gallery)
    {
        if(!ReturnRequested&&Press(EKeys::M))ToggleSound();
        if(!ReturnRequested&&Gallery->Tick(*this,*PC,Dt))return true;
        Gallery->Collection.Release();
        Gallery.Reset();
        UpdateCamera(0.f,Aspect);
        if(!ReturnRequested)return true;
    }
    const bool StudioUI=RegiaInterface::IronActive();
    const bool PadStudy=StudioUI&&Page=="menu"&&Tab=="train"&&Press(EKeys::Gamepad_Special_Right);
    if(!Playback&&!Pending&&!Review&&(Press(EKeys::F7)||PadStudy))
    {
        Review=MakeShared<FYardReview>();
        Review->StudyFile=Mode->LocalFile(TEXT("YardStudy.json"));
        Review->Start(*this);Review->Aim(Aspect);
        if(Audio)Audio->Release();
        Review->Test.UsingPad=PadStudy;
        SetMenuCursor(StudioUI);
        PC->SetShowMouseCursor(StudioUI&&!PadStudy);
        return true;
    }
    if(Review)
    {
        const bool ToStreet=Press(EKeys::B)||Press(EKeys::F6);
        const bool ExitStudy=ToStreet||Press(EKeys::F7)||Press(EKeys::Escape)||Press(EKeys::Gamepad_FaceButton_Right);
        if(!ExitStudy)
        {
            Review->Tick(*PC,Dt,Aspect,Background);
            if(!Review->ExitRequested)return true;
        }
        if(StudioUI)
        {
            UsingPad=Review->Test.UsingPad;
            PC->SetShowMouseCursor(Cursor);
            PC->FlushPressedKeys();
        }
        Review.Reset();Pending=true;
        Input[0]=FYardIntent{};
        if(Page=="arena")Page="pause";
        if(ToStreet)Leave();
    }
    // One active input scheme for the yard, training and supply prompts.
    // Ignore analogue drift and the cursor warp when the menu first opens.
    if(!Playback)
    {
        if(!UsingPad)
        {
            static const FKey PadKeys[]={
                EKeys::Gamepad_LeftThumbstick,EKeys::Gamepad_RightThumbstick,
                EKeys::Gamepad_Special_Left,EKeys::Gamepad_Special_Right,
                EKeys::Gamepad_DPad_Left,EKeys::Gamepad_DPad_Right,EKeys::Gamepad_DPad_Up,EKeys::Gamepad_DPad_Down,
                EKeys::Gamepad_FaceButton_Bottom,EKeys::Gamepad_FaceButton_Top,
                EKeys::Gamepad_FaceButton_Left,EKeys::Gamepad_FaceButton_Right,
                EKeys::Gamepad_LeftShoulder,EKeys::Gamepad_RightShoulder,
                EKeys::Gamepad_LeftTrigger,EKeys::Gamepad_RightTrigger};
            for(const FKey& Key:PadKeys)if(Press(Key)){UsingPad=true;break;}
            if(!UsingPad)UsingPad=FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX))>.35f||
                FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY))>.35f||
                FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX))>.35f||
                FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_RightY))>.35f;
        }
        else
        {
            static const FKey DesktopKeys[]={
                EKeys::LeftMouseButton,EKeys::RightMouseButton,EKeys::MouseScrollUp,EKeys::MouseScrollDown,
                EKeys::Enter,EKeys::Tab,EKeys::Escape,EKeys::Left,EKeys::Right,EKeys::Up,EKeys::Down,
                EKeys::W,EKeys::S,EKeys::A,EKeys::D,EKeys::SpaceBar,EKeys::E,EKeys::Z,EKeys::X,EKeys::C,
                EKeys::I,EKeys::K,EKeys::P,EKeys::Q,EKeys::F,EKeys::Y,EKeys::M,EKeys::T,
                EKeys::H,EKeys::LeftBracket,EKeys::RightBracket,
                EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six};
            for(const FKey& Key:DesktopKeys)if(Press(Key)){UsingPad=false;break;}
        }
    }
    const bool Folio=RegiaInterface::FolioActive();
    const bool EndScreen=Folio&&(Page=="pause"||Page=="result");
    int32 Picked=INDEX_NONE;
    if(Menu&&(!EndScreen||Playback))Menu->Bout.Reset();
    if(!Playback&&!Pending&&EndScreen&&Menu)
    {
        auto& Ring=Menu->Bout;
        const bool Iron=RegiaInterface::IronPolishActive()&&!ChapterCombat;
        const bool Prev=Press(EKeys::Gamepad_DPad_Up)||Press(EKeys::Up);
        const bool Next=Press(EKeys::Gamepad_DPad_Down)||Press(EKeys::Down);
        const bool Click=Press(EKeys::LeftMouseButton);
        float X=0,Y=0;
        const bool Probe=Mode->bFilm&&Ring.Probe.X>=0.;
        const bool Mouse=Probe||PC->GetMousePosition(X,Y);
        if(Probe){X=float(Ring.Probe.X);Y=float(Ring.Probe.Y);}
        const bool Move=Mouse&&Ring.Pointer.X>=0.&&FVector2D::DistSquared(Ring.Pointer,FVector2D(X,Y))>1.;
        if(Mouse)Ring.Pointer=FVector2D(X,Y);
        const bool Dressing=RegiaInterface::WardrobeActive()&&!ChapterCombat;
        const int32 Default=Ring.Hover==INDEX_NONE?0:Ring.Hover;
        if(Prev||Next)
        {
            const int32 From=Iron?Ring.Current(Page=="pause"):Ring.Choice==INDEX_NONE?(Dressing?Default:Prev?0:-1):Ring.Choice;
            Ring.Choice=(From+FolioBout::Count+int32(Next)-int32(Prev))%FolioBout::Count;
            Ring.Hover=INDEX_NONE;
        }
        else if(Click||Move)
        {
            UsingPad=false;
            Ring.Choice=INDEX_NONE;
            Ring.Hover=FolioBout::FLayout(Width,Height).Pick(X,Y);
        }
        // In the study the first row resumes a pause or starts a rematch.
        // Pointer, d-pad and Enter all agree with the visible ray.
        auto Action=[&](int32 Row)
        {
            if(Dressing&&Page=="result"&&(Row==0||Row==1))return 1-Row;
            return Row;
        };
        if(Click)Picked=Action(Ring.Hover);
        else if(Press(EKeys::RightMouseButton)||Press(EKeys::Gamepad_FaceButton_Right))Picked=FolioBout::Return;
        else if(Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom))
            Picked=Iron?Ring.Current(Page=="pause"):Action(Ring.Choice==INDEX_NONE?(Dressing?Default:int32(FolioBout::Again)):Ring.Choice);
    }
    if(!Playback&&!Pending)
    {
        if(Picked==FolioBout::City||Press(EKeys::B)||Press(EKeys::F6)||Press(EKeys::Gamepad_LeftThumbstick))Leave();
        else if(Press(EKeys::T))Mode->SetLight(!Mode->bNight);
        else if(Press(EKeys::M))ToggleSound();
        else if(Page=="menu")Menu->Input(*PC,*this,Dt);
        else if(Press(EKeys::P)||Picked==FolioBout::Language)Portuguese=!Portuguese;
        else if(Press(EKeys::I)||Press(EKeys::K)||Press(EKeys::Gamepad_Special_Left)||
                Picked==FolioBout::Gear||Picked==FolioBout::Talents)
            OpenMenu(Press(EKeys::K)||Picked==FolioBout::Talents?"talents":"gear");
        else if(Press(EKeys::Escape)||Press(EKeys::Gamepad_Special_Right)||Picked==FolioBout::Return)
        {
            if(Page=="result")OpenMenu("train");
            else if(Page=="pause")Page="arena";
            else {Page="pause";Input[0]=FYardIntent{};if(Audio)Audio->Release();}
        }
        else if(Picked==FolioBout::Again||((Page=="pause"||Page=="result")&&
            (Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom))))Fight();
        else if(Page=="arena")
        {
            if(Press(EKeys::Q)||Press(EKeys::Gamepad_RightThumbstick))LookSide*=-1.f;
            Control(*PC);
        }
    }
    Pending=false;
    if(ReturnRequested)
    {
        ReturnToStreet(Mode,V,PC);
        return true;
    }
    if(!Playback)
    {
        if(EndScreen&&Page=="arena"&&Picked!=INDEX_NONE)PC->FlushPressedKeys();
        SetMenuCursor(Page=="menu"||(Folio&&(Page=="pause"||Page=="result")));
    }
    if(Page=="arena"&&!Playback)Advance(Dt);
    if(Page=="menu")Fighters[0].Clock=Sequence;
    UpdateCamera(Dt,Aspect);
    if(Audio&&Sound&&Page=="arena")Audio->Update(Mode->GetWorld(),*this,Dt);
    return true;
}

void FYard::ReturnToStreet(ADistrictMode* Mode,AVisitor* V,APlayerController* PC)
{
    Release();Page="off";Mode->bPhotograph=OldPhotograph;
    // A training light change must not reset the walk to the start of
    // the evening, relight a sleeping house or lose a partial sunset.
    if(Mode->Celestial.bActive&&OldSkySeconds>=0.)Mode->SeekSky(OldSkySeconds);
    else
    {
        Mode->SetStreetHour(OldNight,OldLate);
        Mode->HourSeconds=OldHourSeconds;
        if(Mode->SkyDusk!=OldSkyDusk)
        {
            Mode->SkyDusk=OldSkyDusk;
            Mode->RefreshStreetLighting();
        }
    }
    Mode->TorchChoice=OldTorchChoice;
    Mode->bPortuguese=Portuguese;
    PC->SetShowMouseCursor(false);PC->SetInputMode(FInputModeGameOnly());PC->SetControlRotation(ParkLook);
    V->bResetCamera=true;
    if(Mode->Pedestrians.IsValid())Mode->Pedestrians->ShowTraveller(V->bShoulder);
    UE_LOG(LogTemp,Display,TEXT("REGIA native Bronze Yard closed, walking resumed"));
}

void FYard::UpdateCamera(float Dt,float Aspect)
{
    const auto& A=Fighters[0];
    const auto& B=Fighters[1];
    FVector Target;
    if(Page=="menu")
    {
        Lens=38.f;
        float Height=288.f/PreviewZoom,Azimuth=PreviewYaw;
        Target=A.Feet+FVector(0,0,84.+(PreviewZoom-1.)*41.);
        if(Menu)Menu->InspectCamera(*this,Dt,Target,Height,Azimuth);
        if(HuntPreview())
        {
            const bool Wings=Profile.Quarry=="gryphon";
            // Frame the feet above the stats ribbon. The Ferryman's hook
            // and the spread feathers need more room than the body alone.
            const bool Hound=Profile.Quarry=="hound";
            const bool Lion=Profile.Quarry=="lion",Keeper=Profile.Quarry=="keeper";
            Height=(Wings?522.f:Hound?354.f:Lion?431.f:Keeper?467.f:Profile.Quarry=="basilisk"?413.f:424.f)/PreviewZoom;
            const double Headroom=Wings?78.:Hound?42.:Lion?54.:Keeper?79.:62.;
            Target=A.Feet+FVector(0,0,Headroom+(PreviewZoom-1.)*(Hound?38.:75.));
            Azimuth+=Wings?34.f:Hound?47.f:Lion?42.f:Keeper?13.f:19.f;
        }
        // The visitor camera keeps vertical FOV from the 16:9 reference lens.
        // Reserve the actual opening between the two socket columns. A round
        // shield and its raised rim need 454 of the menu's 900 design units.
        const float CanvasWidth=FMath::Clamp(Aspect*900.f,1240.f,1800.f);
        const float SidePanel=FMath::Clamp(CanvasWidth*.267f,354.f,453.f);
        const float Opening=CanvasWidth-2.f*(30.f+SidePanel);
        const float Inset=FMath::Min(75.f,Opening*.105f);
        const float Gap=Opening-2.f*Inset-FMath::Clamp(Inset*.94f,54.f,68.f);
        const float MenuScale=FMath::Clamp(Aspect*900.f/1240.f,.25f,1.f);
        const bool Fitting=RegiaInterface::WardrobeActive()&&Tab=="gear";
        const Wardrobe::FLayout Fit(FMath::Max(.1f,Aspect)*900.f,900.f);
        const float Display=Fit.Stacked?Fit.Divider()-74.f:720.f;
        const float Clearance=Fitting?720.f/(Fit.Scale*Display):FMath::Max(1.f,454.f/(MenuScale*Gap));
        const float Distance=Height*(16.f/9.f)*Clearance/(2.f*FMath::Tan(FMath::DegreesToRadians(.5f*Lens)));
        const FRotator Orbit(-4.,A.Yaw+Azimuth+180.f,0);
        if(Fitting)
        {
            // Translate the orbit, keeping its sight line and all saved
            // camera settings intact, even when inspecting a moving socket.
            const float Cm=Height*Clearance*Fit.Scale/900.f;
            Target+=FRotationMatrix(Orbit).GetUnitAxis(EAxis::Y)*((Fit.Width*.5f-Fit.StageX())*Cm)
                  +FRotationMatrix(Orbit).GetUnitAxis(EAxis::Z)*((Fit.StageY()-Fit.Height*.5f)*Cm);
        }
        Eye=Target-Orbit.Vector()*Distance;View=Orbit;
    }
    else if(Playback&&!FilmView.IsNone())
    {
        // Use the same orbit convention as the F7 study. The visitor stays
        // on screen left for both views. Look down the axe at close range,
        // then ease back to a broadside for arrows and long spells.
        const FVector F=(B.Feet-A.Feet).GetSafeNormal2D();
        const double Gap=FVector::Dist2D(A.Feet,B.Feet);
        const double Detail=FilmView=="Contact"?1.-FMath::SmoothStep(174.,375.,Gap):0.;
        const FVector Mid=(A.Feet+B.Feet)*.5;
        Target=Mid+F*(Detail*FMath::Min(41.,.27*Gap))+FVector(0,0,103.+9.*Detail);
        double Angle=F.Rotation().Yaw-110.-45.*Detail;
        double Room=B.Creature=="gryphon"?358.:B.Creature.IsNone()?255.:285.;
        // Keep the raised mace and outer flight feathers in the wide shot.
        // Fixed framing per opponent avoids a zoom on every wind-up.
        if(FilmView=="Ringside"&&(B.Creature=="sentinel"||B.Creature=="gryphon"))
        {
            const bool Wings=B.Creature=="gryphon";
            Target=Mid+F*(Wings?96.:18.)+FVector(0.,0.,Wings?143.:122.);
            Angle=F.Rotation().Yaw-93.;
            Room=Wings?410.:348.;
        }
        if(FilmView=="Ringside"&&(B.Creature=="keeper"||B.Creature=="lion"))
        {
            const bool Lion=B.Creature=="lion";
            Target=Mid+F*(Lion?68.:23.)+FVector(0.,0.,Lion?105.:144.);
            Angle=F.Rotation().Yaw-(Lion?87.:95.);
            Room=Lion?330.:387.;
        }
        const double Span=FMath::Max((Room-81.*Detail)*FMath::Max(1.f,Aspect),Gap+195.-60.*Detail);
        const double Arm=FMath::Lerp(FMath::Min(.85*Radius,Span*.92),160.,Detail);
        const FVector Want=Target-FRotator(0.,Angle,0.).Vector()*Arm+FVector(0,0,42.+156.*Detail);
        const float Desired=FMath::RadiansToDegrees(2.*FMath::Atan2(Span*.5,FVector::Distance(Target,Want)));
        const bool Cut=Dt<=0.f||Eye.IsNearlyZero();
        Eye=Cut?Want:FMath::VInterpTo(Eye,Want,Dt,9.f);
        Lens=Cut?Desired:FMath::FInterpTo(Lens,Desired,Dt,9.f);
        View=(Target-Eye).Rotation();
    }
    else
    {
        const FVector F=(B.Feet-A.Feet).GetSafeNormal2D();
        const FVector Right=FVector::CrossProduct(FVector::UpVector,F);
        const bool Bow=Items[A.Weapon()].Family=="bow";
        const float Wide=FMath::Clamp((Range-180.f)/520.f,0.f,1.f);
        const float Pull=Bow&&A.Action.Kind=="draw"?A.Action.Progress:0.f;
        const float Desired=FMath::Clamp(68.f-Wide*7.f-10*Pull+FMath::Max(0.f,1.6f-Aspect)*28.f,47.f,93.f);
        Lens=Dt>0?FMath::FInterpTo(Lens,Desired,Dt,9.f):Desired;
        const double Back=B.Creature=="gryphon"||B.Creature=="keeper"?79.:B.Creature=="lion"?54.:Hunting()?26.:0.;
        const FVector Want=A.Feet-F*(257.+Wide*57.-Pull*86.+Back)+Right*(LookSide*(184.-Wide*75.-Pull*45.))
            +FVector(0,0,174.+Wide*39.-Pull*52.);
        Target=A.Feet+F*(FMath::Min(Range,560.f)*(.49+.17*Wide))+FVector(0,0,96.+Wide*8.+Pull*20.);
        if(Hunting())Target.Z+=B.Creature=="gryphon"?22.:B.Creature=="hound"?-12.:B.Creature=="keeper"?29.:8.;
        if(Eye.IsNearlyZero()||Dt<=0||FVector::DistSquared(Eye,Want)>FMath::Square(710.))Eye=Want;
        else Eye=FMath::VInterpTo(Eye,Want,Dt,Phase=="ready"?6.8f:12.5f);
        View=(Target-Eye).Rotation();
        if(CameraHit>.001f&&Page=="arena")
        {
            View.Pitch+=.59*CameraHit*FMath::Sin(Clock*87.f);
            View.Yaw+=.35*CameraHit*FMath::Cos(Clock*54.f);
            CameraHit*=FMath::Exp(-17.f*Dt);
        }
    }
}

bool FYard::Camera(FMinimalViewInfo& Out)const
{
    if(!Active())return false;
    if(Gallery&&Gallery->Collection.Camera(Out))return true;
    if(Models)return Models->Camera(Out);
    if(Review)return Review->Camera(Out);
    Out.Location=Eye;Out.Rotation=View;Out.FOV=Lens;
    if(Vault)
    {
        auto& P=Out.PostProcessSettings;
        P.bOverride_MotionBlurAmount=true;P.MotionBlurAmount=0;
        P.bOverride_VignetteIntensity=true;P.VignetteIntensity=.47f;
        Vault->Outline(Out);
    }
    return true;
}

void FYard::Pose(APassers& Cast,float Dt)
{
    if(Vault){Vault->Pose(Cast,Dt);return;}
    if(Gallery){Cast.ShowTraveller(false);return;}
    if(Models){Models->Render(Cast,*this);return;}
    if(Review){Review->Render(Cast,*this);return;}
    if(Arms)Arms->Update(Cast,*this,Page=="pause"||Page=="result"?0.f:Dt);
    if(Visuals)Visuals->Update(Cast,*this,Dt);
}

void FYard::Draw(AHUD& HUD,UCanvas& C)
{
    if(Cinematic)return;
    if(Vault){Vault->Draw(HUD,C);return;}
    if(Gallery){FCollectionDisplay::Draw(HUD,C,*this,Gallery->Collection,Gallery->Index,Gallery->AutoTurn);return;}
    if(Models){Models->Draw(HUD,C,*this);return;}
    if(Review){Review->Draw(HUD,C);return;}
    if(Page=="menu"){if(Menu)Menu->Draw(HUD,C,*this);}
    else FYardHUD::Draw(HUD,C,*this);
}

void FYard::Release()
{
    if(Vault){Vault->Release();Vault.Reset();}
    if(Gallery){Gallery->Collection.Release();Gallery.Reset();}
    GalleryRequest=NAME_None;
    Models.Reset();
    Review.Reset();
    if(Visuals)Visuals->Release();
    if(Arms)Arms->Release();
    if(Audio)Audio->Release();
    Visuals.Reset();Arms.Reset();Audio.Reset();Menu.Reset();Stage.Reset();
}

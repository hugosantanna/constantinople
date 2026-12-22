#include "DaphneVisit.h"
#include "DaphnePanel.h"
#include "DaphneSound.h"
#include "CryptResident.h"
#include "DistrictMode.h"
#include "RegiaProps.h"
#include "Riding.h"
#include "Acoustics.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"

namespace RegiaWorkshop
{
    static FVector Feet(const AVisitor& V)
    {
        return V.GetActorLocation()-FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    }

    static bool Within(const FVector& Feet,DaphneTrail::EStop Target)
    {
        const FVector D=Feet-DaphneTrail::Point(Target);
        return FMath::Abs(D.Z)<45.&&D.Size2D()<135.;
    }

}

bool FDaphneVisit::Free(const ADistrictMode& M)
{
    return !M.Yard&&!M.bOptions&&!M.bMap&&!M.bHelp&&!M.bFlying&&!M.bPhotograph&&!M.BelowHill()&&
        !M.Study.bOpen&&M.GalataIndex<0&&M.Reading<0&&!M.Trade.Active()&&M.ArrivalFade<=0&&
        !M.Conversation&&(!M.Ride||!M.Ride->InSaddle())&&(!M.Market.IsValid()||!M.Market->Holding());
}

FDaphneVisit::EStop FDaphneVisit::Destination()const
{
    if(Stage==EStage::Route)
    {
        switch(Winch.Route(Winch.Choice))
        {
        case DaphneWinch::Coffer:return EStop::Coffer;
        case DaphneWinch::Rack:return EStop::Rack;
        default:return EStop::Watchers;
        }
    }
    return Stage==EStage::Winch?EStop::Winch:EStop::Workshop;
}

bool FDaphneVisit::AtDoor(const AVisitor& V)const
{
    return Stage==EStage::Route&&Winch.Choice>=0&&!Open&&V.GetCharacterMovement()->IsMovingOnGround()&&
        RegiaWorkshop::Within(RegiaWorkshop::Feet(V),Destination());
}

bool FDaphneVisit::Travel(ADistrictMode& M,AVisitor& V,APlayerController& PC,EStop Place)
{
    if(Place!=EStop::Stair&&Place!=EStop::Workshop)return false;
    FVector Ground;
    if(!M.FindLanding(&V,DaphneTrail::Point(Place),M.bNight,Ground,85.))return false;
    const double Height=V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    M.Go(&V,&PC,Ground+FVector(0.,0.,Height+3.),FRotator(Place==EStop::Stair?-17.:-5.,180.,0.));
    Stage=Place==EStop::Stair?EStage::Workshop:EStage::Landing;
    Open=false;
    M.Intro=0.f;M.bSkipMouse=true;
    return true;
}

bool FDaphneVisit::Handle(ADistrictMode& M,AVisitor& V,APlayerController& PC,int32 Serial)
{
    using ECue=DaphneSound::ECue;
    const auto Press=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    const bool PadOK=Press(EKeys::Gamepad_FaceButton_Bottom);
    const bool Use=Press(EKeys::E)||PadOK;
    const auto Foot=RegiaWorkshop::Feet(V);
    const auto Play=[&](ECue Cue,int32 Weight=0)
    {
        DaphneSound::Play(M.Acoustics,Foot+FVector(0,0,115),Cue,Weight);
    };
    if(Open)
    {
        const bool Left=Press(EKeys::Gamepad_DPad_Left),Right=Press(EKeys::Gamepad_DPad_Right);
        const bool PadBack=Press(EKeys::Gamepad_FaceButton_Right);
        const bool Click=Press(EKeys::LeftMouseButton),Cancel=Press(EKeys::RightMouseButton);
        float X=0,Y=0;
        const bool Probe=M.bFilm&&M.FilmShot=="TestExpedition"&&WalkPointer.X>=0.;
        const bool Mouse=Probe||PC.GetMousePosition(X,Y);
        if(Probe){X=float(WalkPointer.X);Y=float(WalkPointer.Y);}
        const bool Moved=Mouse&&LastPointer.X>=0&&FVector2D::DistSquared(LastPointer,FVector2D(X,Y))>1.;
        const bool Keys=Press(EKeys::Left)||Press(EKeys::Right)||Press(EKeys::Enter)||Use||Press(EKeys::P);
        if(Left||Right||PadOK||PadBack)Pad=true;
        else if(Moved||Click||Keys)Pad=false;
        if(PC.bShowMouseCursor==Pad)PC.SetShowMouseCursor(!Pad);
        int32 SX=0,SY=0;
        PC.GetViewportSize(SX,SY);
        if(Mouse)LastPointer=FVector2D(X,Y);
        const int32 Hit=Mouse&&!Pad?DaphnePanel::Pick(Winch,SX,SY,X,Y):INDEX_NONE;
        const int32 Action=Click?Hit:INDEX_NONE;
        Hover=Keys||Pad||!Mouse?INDEX_NONE:Hit;
        // Hover can sight a lever. Once balanced, only a deliberate press
        // selects a route. Crossing its neighbour en route to Confirm is safe.
        if(!Keys&&Hit>=0&&Hit<3&&(Click||(!Winch.Solved()&&Moved)))Winch.Selected=Hit;
        const bool ClickedLever=Action>=0&&Action<3&&!Winch.Solved();
        const auto ClosePanel=[&]()
        {
            Open=false;
            Hover=INDEX_NONE;
            PC.SetShowMouseCursor(false);
            PC.SetInputMode(FInputModeGameOnly());
            PC.FlushPressedKeys();
            M.bCursorVisible=false;
            M.bSkipMouse=true;
        };
        if(Press(EKeys::Escape)||PadBack||Cancel||Action==DaphnePanel::Back)
            ClosePanel();
        else if(Press(EKeys::P)||Action==DaphnePanel::Language)
        {
            M.bPortuguese=!M.bPortuguese;
            if(!M.bFilm)M.SavePreferences();
        }
        else if(Left||Press(EKeys::Left)||Action==DaphnePanel::Previous)Winch.Move(-1);
        else if(Right||Press(EKeys::Right)||Action==DaphnePanel::Next)Winch.Move(1);
        else if(Use||Press(EKeys::Enter)||ClickedLever||Action==DaphnePanel::Primary)
        {
            if(Winch.Solved())
            {
                if(Winch.Choose())
                {
                    Play(ECue::Choose);
                    Stage=EStage::Route;
                    ClosePanel();
                }
            }
            else
            {
                const int Lever=Winch.Selected,Weight=Winch.Weight[Lever];
                if(Winch.Toggle())
                    Play(Winch.Solved()?ECue::Balanced:Winch.Total()>Winch.Goal?ECue::Overload:
                        Winch.Raised(Lever)?ECue::Lift:ECue::Lower,Weight);
            }
        }
        return true;
    }
    if(!Free(M))return false;
    const bool Shortcut=Press(EKeys::J)||
        (PC.IsInputKeyDown(EKeys::Gamepad_RightShoulder)&&Press(EKeys::Gamepad_DPad_Up));
    if(FCryptResident::AtHome(V))
    {
        Stage=EStage::Idle;
        if(!Shortcut)return false;
        if(!Travel(M,V,PC,EStop::Stair))M.Notify(RegiaGuide::ENotice::Blocked);
        return true;
    }
    // A map jump, resetting home or leaving the undercroft cannot arm
    // another vault. An exploratory detour to the reservoir is harmless.
    if(FVector::Dist2D(Foot,DaphneTrail::Point(EStop::Workshop))>9500.)
    {
        Stage=EStage::Idle;
        return false;
    }
    if(!V.GetCharacterMovement()->IsMovingOnGround())return false;
    if(Stage==EStage::Idle&&RegiaWorkshop::Within(Foot,EStop::Stair))Stage=EStage::Workshop;
    if(Shortcut&&Stage==EStage::Landing&&RegiaWorkshop::Within(Foot,EStop::Workshop))
    {
        if(M.StartAtHome(&V,&PC))Stage=EStage::Idle;
        else M.Notify(RegiaGuide::ENotice::Blocked);
        return true;
    }
    if((Stage==EStage::Winch||Stage==EStage::Route)&&
        ((Press(EKeys::B)&&!Press(EKeys::M))||Press(EKeys::Gamepad_FaceButton_Right)))
    {
        if(Travel(M,V,PC,EStop::Workshop))DaphneSound::Play(M.Acoustics,V.GetActorLocation(),ECue::Retreat);
        else M.Notify(RegiaGuide::ENotice::Blocked);
        return true;
    }
    if(!Use)return false;
    if(Stage!=EStage::Winch&&Stage!=EStage::Route&&RegiaWorkshop::Within(Foot,EStop::Workshop))
    {
        int32 Fixed=0;
        FParse::Value(FCommandLine::Get(),TEXT("DaphneSeed="),Fixed);
        Winch.Reset(Fixed>0?uint32(Fixed):1150u+uint32(Serial));
        Stage=EStage::Winch;
        Play(ECue::Engage);
        return true;
    }
    if(Stage==EStage::Winch&&RegiaWorkshop::Within(Foot,EStop::Winch))
    {
        V.GetCharacterMovement()->StopMovementImmediately();
        M.Intro=0.f;M.bSkipMouse=true;
        Pad=PadOK;
        LastPointer=FVector2D(-1.,-1.);
        Hover=INDEX_NONE;
        PC.SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        PC.SetShowMouseCursor(!Pad);
        PC.FlushPressedKeys();
        Open=true;
        Play(ECue::Engage);
        return true;
    }
    return false;
}

bool FDaphneVisit::Guide(const FVector& Feet,bool PT,FVector& Target,int32& Metres,bool& Ready,
    FString& Name,FString& Hint)const
{
    using namespace RegiaWorkshop;
    if(Stage==EStage::Idle&&!Within(Feet,EStop::Workshop))return false;
    const auto Stop=Destination();
    const auto Step=DaphneTrail::Guide(Feet,Stop);
    if(!Step.Visible)return false;
    Target=Step.Target;
    Metres=Step.Metres;
    Ready=Within(Feet,Stop);
    const auto T=[&](const TCHAR* EN,const TCHAR* BR){return PT?BR:EN;};
    if(Stage==EStage::Route)
    {
        Name=DaphnePanel::RouteName(Winch.Route(Winch.Choice),PT);
        const auto Cue=DaphnePanel::Landmark(Winch,Winch.Choice,PT);
        const auto Label=Winch.Choice?T(TEXT("Face the patrol"),TEXT("Enfrentar a patrulha")):
            T(TEXT("Face the sentinel"),TEXT("Enfrentar a sentinela"));
        Hint=FString(Ready?Label:Cue)+T(TEXT("   ·   B  Retreat"),TEXT("   ·   B  Recuar"));
    }
    else if(Stage==EStage::Winch)
    {
        Name=T(TEXT("Counterweight"),TEXT("Contrapeso"));
        Hint=FString(Ready?T(TEXT("Operate the winch"),TEXT("Acionar o guincho")):
            T(TEXT("Find the rope drum"),TEXT("Procure o tambor de corda")))+
            T(TEXT("   ·   B  Retreat"),TEXT("   ·   B  Recuar"));
    }
    else
    {
        Name=T(TEXT("Daphne workshop"),TEXT("Oficina de Dafne"));
        Hint=!Ready?T(TEXT("Follow the stairs to the leather workshop"),TEXT("Desça até a oficina de couro")):
            Stage==EStage::Landing?T(TEXT("New descent   ·   Home  J / RB + D-pad up"),
                TEXT("Nova descida   ·   Casa  J / RB + Direcional cima")):
            T(TEXT("Start a descent or walk on to explore"),TEXT("Inicie a descida ou siga explorando"));
    }
    return true;
}

void FDaphneVisit::Draw(AHUD& Hud,UCanvas& Canvas,bool PT)const
{
    if(Open)DaphnePanel::Draw(Hud,Canvas,Winch,PT,Pad,Hover);
}

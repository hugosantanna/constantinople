#include "DistrictMode.h"
#include "InterfaceStyle.h"
#include "GalataPanel.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "UnrealClient.h"
#include "DynamicRHI.h"

namespace GalataSurvey
{
    struct FView
    {
        double X,Y,Z,Pitch,Yaw;
        float Fov;
    };
    constexpr FView Views[]={
        #include "GalataViews.inl"
    };
    constexpr int32 Count=UE_ARRAY_COUNT(Views);
    static_assert(Count==5);
}

// A returnable camera over the inlet. No teleport, flight or change to
// movement mode. The tower and the fort have independent visibility.
void ADistrictMode::GalataView(AVisitor* V,APlayerController* PC,int32 View)
{
    if(View==INDEX_NONE)
    {
        GalataIndex=INDEX_NONE;
        bSkipMouse=true;
        V->bResetCamera=true;
    }
    else
    {
        if(GalataIndex<0)
        {
            V->GetCharacterMovement()->StopMovementImmediately();
            V->ConsumeMovementInputVector();
            GalataPark=V->GetActorLocation();
            GalataHeading=PC->GetControlRotation();
            bMap=bHelp=bOptions=bPhotograph=false;
            Intro=ArrivalFade=FlightNotice=NoticeSeconds=0.f;
            Area=PendingArea=Nearby=INDEX_NONE;
        }
        GalataIndex=View%GalataSurvey::Count;
        const auto& Lens=GalataSurvey::Views[GalataIndex];
        GalataEye=FVector(Lens.X,Lens.Y,Lens.Z)*100.;
        GalataFacing=FRotator(Lens.Pitch,Lens.Yaw,0.);
        GalataFov=Lens.Fov;
    }
    if(PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    UpdateCursor(PC);
}

void ADistrictMode::GalataTower(bool Visible)
{
    if(auto* Monument=LaterTower.Get())
    {
        Monument->SetActorHiddenInGame(!Visible);
        bLaterTower=Visible;
    }
}

void ADistrictMode::GalataInput(AVisitor* V,APlayerController* PC)
{
    const auto Press=[PC](const FKey& K){return PC->WasInputKeyJustPressed(K);};
    // The guide strip also acts as a row of buttons.
    float X=0,Y=0;
    int32 W=0,H=0;
    PC->GetViewportSize(W,H);
    const float K=FMath::Min(W/2048.f,H/1152.f);
    bool Hit=K>0.f&&Press(EKeys::LeftMouseButton)&&PC->GetMousePosition(X,Y);
    namespace Strip=RegiaGuide::Skyline;
    const bool Iron=RegiaInterface::IronActive();
    const int32 Control=Iron&&Hit?Strip::FLayout(W,H).Pick(X,Y,bBarrierReady):INDEX_NONE;
    const bool Lever=Iron?Control==Strip::Lever:
        Hit&&FMath::Abs(X-W*.5f)<352.f*K&&Y>=H-226.f*K&&Y<H-124.f*K;
    if(Press(EKeys::C)||Press(EKeys::Gamepad_RightShoulder)||Lever)
    {
        PullBarrier(V,PC);
        return;
    }
    if(Hit&&!Iron)
    {
        X=(X-W*.5f)/K+704.f;
        Y=(Y-H)/K+110.f;
        Hit=Y>=0.f&&Y<78.f&&X>=0.f&&X<1408.f;
    }
    auto Clicked=[&](int32 Id,float Left,float Right)
    {
        return Iron?Control==Id:Hit&&X>=Left&&X<Right;
    };
    if(Press(EKeys::G)||Press(EKeys::Escape)||(Iron&&Press(EKeys::RightMouseButton))||Press(EKeys::Gamepad_FaceButton_Right)||
       Press(EKeys::M)||Press(EKeys::Gamepad_Special_Left)||Clicked(Strip::Close,1090,1408))
    {
        bMap=Press(EKeys::M)||Press(EKeys::Gamepad_Special_Left);
        GalataView(V,PC,INDEX_NONE);
        return;
    }
    if(Press(EKeys::P)||Clicked(Strip::Language,825,1090))
    {
        bPortuguese=!bPortuguese;
        SavePreferences();
    }
    if(Press(EKeys::T)||Press(EKeys::Gamepad_FaceButton_Top)||Clicked(Strip::Tower,234,649))
        GalataTower(!bLaterTower);
    if(Press(EKeys::U))ChangeSkySpeed();
    if(Press(EKeys::L)||Press(EKeys::Gamepad_FaceButton_Left)||Clicked(Strip::Hour,649,825))
        ChangeHour(PC->IsInputKeyDown(EKeys::LeftShift)||PC->IsInputKeyDown(EKeys::RightShift));
    const bool Back=Press(EKeys::Left)||Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::MouseScrollUp)||Clicked(Strip::Earlier,0,67);
    const bool Next=Press(EKeys::Right)||Press(EKeys::Gamepad_DPad_Right)||Press(EKeys::MouseScrollDown)||
                    Press(EKeys::Gamepad_FaceButton_Bottom)||Clicked(Strip::Later,67,234);
    if(Next!=Back)GalataView(V,PC,GalataIndex+(Back?GalataSurvey::Count-1:1));
}

// Use the same camera selector and visibility switch in the packaged
// regression. Check the spectator and the real player separately.
void ADistrictMode::GalataCheck(AVisitor* V,APlayerController* PC,float Dt)
{
    if(Time<1.25f)return;
    const bool Cycle=Test==TEXT("GalataChain");
    if(!LaterTower.IsValid()||!bBarrierReady||Route.Num()<GalataSurvey::Count)
    {
        Finish(false,TEXT("Missing Galata landmark or cameras"));
        return;
    }
    if(!Route.IsValidIndex(Leg))
    {
        if(Wait==0.f)
        {
            GalataTower(true);
            SetLight(false);
            GalataView(V,PC,INDEX_NONE);
        }
        Wait+=Dt;
        if(Wait<.82f)return;
        const bool ParkedHere=V->GetActorLocation().Equals(GalataPark,5.)&&
            PC->GetControlRotation().Equals(GalataHeading,.05)&&V->GetCharacterMovement()->IsMovingOnGround();
        const bool Returned=GUsingNullRHI||FVector::Dist(PC->PlayerCameraManager->GetCameraLocation(),GalataPark)<500.;
        Finish(ParkedHere&&Returned&&GalataIndex<0&&!bFlying&&bLaterTower&&
               (!Cycle||(ChainCalls==4&&!bBarrierUp&&BarrierPhase==0.)),
               TEXT("Galata camera selection, skyline comparison and return"));
        return;
    }
    const auto& W=Route[Leg];
    const bool Early=W.Label.StartsWith(TEXT("Early"));
    if(Wait==0.f)
    {
        const int32 Camera=Cycle?((Leg>=3&&Leg<=6)?4:2):Leg%GalataSurvey::Count;
        GalataView(V,PC,Camera);
        if(Cycle&&(Leg==1||Leg==4||Leg==5||Leg==6))PullBarrier(V,PC);
        GalataTower(!Early);
        if(W.Dusk!=bNight)SetLight(W.Dusk);
        if(!GalataEye.Equals(W.Point+FVector(0.,0.,169.9),.12)||
           !GalataFacing.Equals(W.Rotation,.01)||FMath::Abs(W.Fov-GalataFov)>.01f)
        {
            Finish(false,TEXT("Galata cameras differ from the review route"));
            return;
        }
    }
    Wait+=Dt;
    if(Wait<W.Pause)return;
    if(!V->GetActorLocation().Equals(GalataPark,5.)||LaterTower->IsHidden()!=Early||
       (!GUsingNullRHI&&!PC->PlayerCameraManager->GetCameraLocation().Equals(GalataEye,.13)))
    {
        Finish(false,TEXT("Galata position, visibility or lens mismatch"));
        return;
    }
    if(Cycle&&!CheckBarrier(W.Label))
    {
        Finish(false,TEXT("Chain travel, attachment or return failed"));
        return;
    }
    if(!GUsingNullRHI)
        FScreenshotRequest::RequestScreenshot(CaptureDir/(W.Label+TEXT(".png")),false,false,false);
    UE_LOG(LogTemp,Display,TEXT("REGIA Galata %s tower=%d parked=1"),*W.Label,int32(bLaterTower));
    ++Leg;
    Wait=0.f;
}

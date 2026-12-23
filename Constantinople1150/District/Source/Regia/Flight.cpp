#include "DistrictMode.h"
#include "Folio.h"
#include "Passers.h"
#include "HillBoundary.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "InputCoreTypes.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "UnrealClient.h"
#include "DynamicRHI.h"

// Keep the character, inventory, controller and walking capsule in the street.
// Only the final point of view and distance-dependent presentation follow the lens.
void ADistrictMode::Depart(AVisitor* V,APlayerController* PC)
{
    V->GetCharacterMovement()->StopMovementImmediately();
    V->ConsumeMovementInputVector();
    V->bFocus=false;
    V->Sight->SetFieldOfView(Preferences.Get(RegiaGuide::Lens));
    Parked=V->GetActorLocation();
    ParkView=PC->GetControlRotation();
    FlyEye=Parked+FVector(0.,0.,80.);
    FlyFacing=ParkView.GetNormalized();
    FlyFov=V->Sight->FieldOfView;
    bFlying=bSkipMouse=true;
    bFlyCollide=bFreeze=bFast=false;
    Trade.bInReach=false;
    Nearby=INDEX_NONE;
    Intro=ArrivalFade=NoticeSeconds=FlightNotice=0.f;
}
void ADistrictMode::ReturnFromFlight(AVisitor* V,APlayerController* PC)
{
    bFlying=bFreeze=bFast=bFlyCollide=bPhotograph=false;
    PC->SetControlRotation(ParkView);
    V->bResetCamera=bSkipMouse=true;
    Area=PendingArea=Nearby=INDEX_NONE;
    AreaDwell=FlightNotice=0.f;
    Titles.Hide();
}
bool ADistrictMode::Land(AVisitor* V,APlayerController* PC)
{
    FCollisionQueryParams Query(SCENE_QUERY_STAT(FlightLanding),false,V);
    Query.AddIgnoredActor(Pedestrians.Get());
    FVector Top=FlyEye;
    const FVector Bottom(FlyEye.X,FlyEye.Y,RegiaGuide::BelowShore);
    const float Half=V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    for(int32 Try=0;Try<24&&Top.Z>Bottom.Z;++Try)
    {
        FHitResult Hit;
        if(!GetWorld()->LineTraceSingleByChannel(Hit,Top,Bottom,ECC_Visibility,Query))break;
        FVector Foot;
        if(!Hit.bStartPenetrating&&Hit.ImpactNormal.Z>=.74&&FindLanding(V,Hit.ImpactPoint,bNight,Foot,90.))
        {
            const FRotator Facing(FMath::Clamp(FlyFacing.Pitch,-65.,65.),FlyFacing.Yaw,0.);
            ReturnFromFlight(V,PC);
            Go(V,PC,Foot+FVector(0.,0.,Half+3.),Facing);
            return true;
        }
        Top.Z=FMath::Min(Top.Z-15.,Hit.ImpactPoint.Z-5.);
    }
    bPhotograph=false;
    FlightNotice=2.6f;
    FlyStatus=3;
    return false;
}
void ADistrictMode::FlyAdjust(int32 Steps)
{
    FlySpeed=FMath::Clamp(FlySpeed*FMath::Pow(1.32f,float(Steps)),.5f,60.f);
}
void ADistrictMode::FlyStep(AVisitor* V,const FVector& Axes,float Dt)
{
    const FVector Right=FRotator(0.,FlyFacing.Yaw+90.,0.).Vector();
    FVector Step=(FlyFacing.Vector()*Axes.X+Right*Axes.Y+FVector::UpVector*Axes.Z).GetClampedToMaxSize(1.);
    Step*=100.*ReviewSpeed()*FMath::Min(.1f,Dt);
    FlyVelocity=Dt>.0001f?Step/Dt:FVector::ZeroVector;
    if(!bFlyCollide){FlyEye+=Step;return;}
    FCollisionQueryParams Query(SCENE_QUERY_STAT(FlightCamera),false,V);
    Query.AddIgnoredActor(Pedestrians.Get());
    for(int32 Slide=0;Slide<3&&!Step.IsNearlyZero();++Slide)
    {
        FHitResult Hit;
        if(!GetWorld()->SweepSingleByChannel(Hit,FlyEye,FlyEye+Step,FQuat::Identity,
            ECC_Visibility,FCollisionShape::MakeSphere(10.f),Query))
        {
            FlyEye+=Step;
            break;
        }
        if(Hit.bStartPenetrating)break;
        FlyEye=Hit.Location+Hit.Normal*.15;
        Step=FVector::VectorPlaneProject(Step*(1.-Hit.Time),Hit.Normal);
    }
}
void ADistrictMode::ClampHillFlight()
{
    if(!bFirstHill)return;
    const FVector2D P=RegiaHill::OnMap({FlyEye.X*.01,FlyEye.Y*.01});
    FlyEye.X=P.X*100.;
    FlyEye.Y=P.Y*100.;
}

void ADistrictMode::FlyInput(AVisitor* V,APlayerController* PC,float Dt)
{
    auto Held=[PC](FKey K){return PC->IsInputKeyDown(K)?1.f:0.f;};
    auto Press=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if(UseStudy(V,PC,Dt)){UpdateCursor(PC);return;}
    if(!bOptions&&!bMap&&!bHelp&&(Press(EKeys::G)||Press(EKeys::Escape)))
    {
        ReturnFromFlight(V,PC);
        return;
    }
    const bool Guided=UseGuide(V,PC);
    UpdateCursor(PC);
    if(Guided)return;
    if(Press(EKeys::T)){Land(V,PC);return;}
    if(Press(EKeys::C))bFlyCollide=!bFlyCollide;
    if(Press(EKeys::N))bFreeze=!bFreeze;
    if(Press(EKeys::L))ChangeHour(Held(EKeys::LeftShift)||Held(EKeys::RightShift));
    if(Press(EKeys::U))ChangeSkySpeed();
    bFast=Held(EKeys::LeftShift)||Held(EKeys::RightShift);
    FlyAdjust(int32(Press(EKeys::MouseScrollUp))-int32(Press(EKeys::MouseScrollDown)));
    float X=0.f,Y=0.f;
    PC->GetInputMouseDelta(X,Y);
    if(bSkipMouse){X=Y=0.f;bSkipMouse=false;}
    const float Lens=Preferences.Get(RegiaGuide::Lens);
    FlyFov=FMath::FInterpTo(FlyFov,Held(EKeys::RightMouseButton)?24.f:Lens,Dt,14.f);
    const float Zoom=FlyFov/Lens;
    const float Look=Preferences.Get(RegiaGuide::Speed)*Zoom;
    FlyFacing.Yaw=FRotator::NormalizeAxis(FlyFacing.Yaw+Zoom*X*.135f*Preferences.MouseScale()+Look*(Held(EKeys::Right)-Held(EKeys::Left))*Dt*94.f);
    FlyFacing.Pitch=FMath::Clamp(FlyFacing.Pitch+Zoom*Y*.124f*Preferences.VerticalMouseScale()+Look*(Held(EKeys::Up)-Held(EKeys::Down))*Dt*71.f,-89.85,89.85);
    const float Down=FMath::Max(Held(EKeys::LeftControl),Held(EKeys::RightControl));
    FlyStep(V,FVector(Held(EKeys::W)-Held(EKeys::S),Held(EKeys::D)-Held(EKeys::A),Held(EKeys::SpaceBar)-Down),Dt);
    ClampHillFlight();
}

void ADistrictMode::Photograph()
{
    if(!ViewFile.IsEmpty()||GUsingNullRHI||FScreenshotRequest::IsScreenshotRequested())return;
    const FString Folder=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Views"));
    if(!IFileManager::Get().MakeDirectory(*Folder,true))
    {
        FlyStatus=2;FlightNotice=2.4f;return;
    }
    const auto Now=FDateTime::Now();
    ViewFile=Folder/FString::Printf(TEXT("Regia_v%d_%s_%03d"),ReviewBuild,*Now.ToString(TEXT("%Y%m%d_%H%M%S")),Now.GetMillisecond());
    bViewPending=true;
    FlightNotice=0.f;
    FScreenshotRequest::RequestScreenshot(ViewFile+TEXT(".png"),false,false,false);
}
// Called in DrawHUD after camera evaluation, including with hidden guides.
void ADistrictMode::DescribeView(APlayerController* PC)
{
    if(!bViewPending||!PC||!PC->PlayerCameraManager)return;
    bViewPending=false;
    const auto& Camera=PC->PlayerCameraManager->GetCameraCacheView();
    const FVector Eye=Camera.Location*.01;
    const auto Facing=Camera.Rotation.GetNormalized();
    int32 Width=0,Height=0;
    PC->GetViewportSize(Width,Height);
    FString Note=FString::Printf(TEXT("Regia v%d\nmetres=%.4f,%.4f,%.4f\npitch=%.4f\nyaw=%.4f\nroll=%.4f\nfov=%.4f\nviewport=%d x %d\narea=%d\ndusk=%d\nlate=%d\nflight=%d\ncollision=%d\nfrozen=%d\nhideHud=%d\n"),
        ReviewBuild,Eye.X,Eye.Y,Eye.Z,Facing.Pitch,Facing.Yaw,Facing.Roll,double(Camera.FOV),Width,Height,Area,int32(bNight),int32(bLateNight),
        int32(bFlying),int32(bFlyCollide),int32(bFreeze),int32(bPhotograph));
    if(bFirstHill)Note+=TEXT("level=FirstHill\n");
    Note+=FString::Printf(TEXT("weekday=%d\n"),Celestial.Week.Day);
    if(Celestial.bActive)
        Note+=FString::Printf(TEXT("skySeconds=%.6f\nskySpeed=%d\nskyHeld=%d\nlunarDay=%d\nmoonLit=%.6f\neclipse=%.6f\n"),
            Celestial.Frame.Seconds,Celestial.Speed(),int32(bHoldTime||bFreeze||bPhotograph),
            Celestial.Week.LunarDay,Celestial.Frame.Illuminated,Celestial.Frame.Eclipse);
    if(!FFileHelper::SaveStringToFile(Note,*(ViewFile+TEXT(".txt")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
        UE_LOG(LogTemp,Warning,TEXT("Failed to save review coordinates."));
}
void ADistrictHUD::DrawFlight(ADistrictMode* Mode)
{
    auto* Font=GEngine->GetMediumFont();
    if(!Font)return;
    const bool PT=Mode->bPortuguese;
    const float S=FMath::Clamp(FMath::Min(Canvas->SizeX/1350.f,Canvas->SizeY/810.f),.63f,2.5f);
    const FLinearColor Gold(1.f,.685f,.289f),Ivory(.98f,.95f,.883f),Shade(.003f,.012f,.016f,.84f);
    TArray<FString,TInlineAllocator<8>> Rows;
    int32 CalendarRow=INDEX_NONE;
    if(Mode->bFlying)
    {
        const auto Eye=Mode->FlyEye*.01;
        Rows.Add(FString::Printf(TEXT("%s   /   v%d      %4.1f m/s      %s"),PT?TEXT("VOO"):TEXT("FLIGHT"),ADistrictMode::ReviewBuild,
            Mode->ReviewSpeed(),Mode->bLateNight?(PT?TEXT("MADRUGADA"):TEXT("LATE NIGHT")):Mode->bNight?(PT?TEXT("ANOITECER"):TEXT("DUSK")):(PT?TEXT("DIA"):TEXT("DAY"))));
        Rows.Add(FString::Printf(TEXT("X  %.2f     Y  %.2f     Z  %.2f  m"),Eye.X,Eye.Y,Eye.Z));
        Rows.Add(FString::Printf(TEXT("%s  %.1f     %s  %.1f     FOV  %.0f"),
            PT?TEXT("Rumo"):TEXT("Yaw"),Mode->FlyFacing.Yaw,PT?TEXT("Inclin."):TEXT("Pitch"),Mode->FlyFacing.Pitch,Mode->FlyFov));
        Rows.Add(PT?TEXT("Espaço / Ctrl   Altura    Roda   Vel.    Shift   Turbo"):TEXT("Space / Ctrl   Height    Wheel   Speed    Shift   Boost"));
        Rows.Add(FString::Printf(TEXT("C   %s      N   %s"),
            Mode->bFlyCollide?(PT?TEXT("Colisão sim"):TEXT("Collision on")):(PT?TEXT("Colisão não"):TEXT("Collision off")),
            Mode->bFreeze?(PT?TEXT("Retomar"):TEXT("Resume people")):(PT?TEXT("Pausar pessoas"):TEXT("Freeze people"))));
        CalendarRow=Rows.Add(FString());
        if(Mode->Celestial.bActive)Rows.Add(Mode->Celestial.Caption(PT,Mode->bHoldTime||Mode->bFreeze));
        Rows.Add(PT?TEXT("G   Voltar     T   Pousar     F12   Foto     F10   HUD"):TEXT("G   Return     T   Land     F12   Photo     F10   HUD"));
    }
    if(Mode->FlightNotice>0)
    {
        if(Mode->FlyStatus==3)Rows.Add(PT?TEXT("Sem piso livre abaixo"):TEXT("No clear floor below"));
        else if(Mode->FlyStatus==2)Rows.Add(PT?TEXT("Falha ao salvar a foto"):TEXT("Could not save screenshot"));
        else Rows.Add(PT?TEXT("Foto salva em Regia / Saved / Views"):TEXT("Saved in Regia / Saved / Views"));
    }
    if(RegiaInterface::IronActive())
    {
        namespace UI=RegiaYardUI;
        const float Unit=FMath::Min(Canvas->SizeY/875.f,Canvas->SizeX/1280.f);
        if(Unit<=0)return;
        UI::FPaint P(*this,*Canvas,Unit,25*Unit,28*Unit);
        P.UseGuideType();
        const int32 Count=Rows.Num()-(Mode->FlightNotice>0?1:0);
        const float Height=Count?66.f+Count*29.f:0.f;
        if(Count)
        {
            const float Width=529;
            UI::Folio::Stone(P,0,0,Width,Height,.91f);
            P.Label(Rows[0],21,31,23,UI::Gold,Width-43);
            P.Rect(20,56,Width-40,1,UI::Edge);
            for(int32 I=1;I<Count;++I)
            {
                const float Centre=54+I*29;
                if(I==CalendarRow)continue;
                P.Label(Rows[I],21,Centre,20,I<=2?UI::Ivory:UI::Mist,Width-42);
            }
            P.Flush();
            if(CalendarRow!=INDEX_NONE)
            {
                const float Mid=P.Top+Unit*(54+CalendarRow*29);
                DayName(Mode->Celestial,P.Left+20*Unit,Mid,23*Unit,228*Unit,1.f);
                WeekStrip(Mode->Celestial,P.Left+269*Unit,Mid,16*Unit,238*Unit,1.f);
            }
        }
        if(Mode->FlightNotice>0&&Rows.Num())
        {
            const float Alpha=FMath::Min(1.f,Mode->FlightNotice*4);
            const float Y0=Count?Height+12:0;
            const float W0=FMath::Clamp(P.Measure(Rows.Last(),21)+40,270.f,529.f);
            P.Rect(0,Y0,W0,52,UI::Fade(UI::Ink,.94f*Alpha));
            P.Label(Rows.Last(),20,Y0+26,21,UI::Fade(Mode->FlyStatus==1?UI::Ivory:UI::Down,Alpha),W0-35);
            P.Flush();
        }
        return;
    }
    const float X=23.f*S,Y=21.f*S,K=1.14f*S;
    float Width=0.,Height=0.;
    for(const auto& Line:Rows)
    {
        float W,H;
        GetTextSize(Line,W,H,Font,K);
        Width=FMath::Max(Width,W);
        Height=FMath::Max(Height,H+4.f*S);
    }
    DrawRect(Shade,X,Y,Width+34*S,Height*Rows.Num()+19*S);
    if(CalendarRow!=INDEX_NONE)
    {
        const float Mid=Y+8*S+(CalendarRow+.5f)*Height;
        DayName(Mode->Celestial,X+17*S,Mid,Height*.96f,Width*.48f,1.f);
        WeekStrip(Mode->Celestial,X+17*S+Width*.51f,Mid,Height*.71f,Width*.49f,1.f);
    }
    DrawRect(Gold,X,Y,2.25f*S,Height*Rows.Num()+19*S);
    for(int32 I=0;I<Rows.Num();++I)
        DrawText(Rows[I],I==0||(Mode->FlightNotice>0&&I==Rows.Num()-1)?Gold:Ivory,X+17*S,Y+10*S+I*Height,Font,K);
}

void ADistrictMode::FlightCheck(AVisitor* V,APlayerController* PC,float Dt)
{
    if(Time<1.25f)return;
    auto Check=[this](bool Good,const TCHAR* Caption)
    {
        if(!Good){Finish(false,Caption);return false;}
        ++FlightChecks;
        return true;
    };
    if(FlightChecks==0)
    {
        Depart(V,PC);
        if(!Check(!bFlyCollide&&FlyEye.Equals(Parked+FVector(0.,0.,80.)),TEXT("departure")))return;
        FlyAdjust(-20);
        if(!Check(FlySpeed==.5f,TEXT("slow speed")))return;
        bFast=true;
        if(!Check(ReviewSpeed()==50.f,TEXT("slow wheel boost")))return;
        FlySpeed=5.f;
        const FVector Start=FlyEye;
        FlyStep(V,FVector::UpVector,.05f);
        if(!Check(ReviewSpeed()==100.f&&FMath::Abs(FlyEye.Z-Start.Z-500.)<.01,TEXT("default boosted distance")))return;
        bFast=false;
        if(!Check(ReviewSpeed()==5.f,TEXT("wheel restored")))return;
        FlyAdjust(30);
        if(!Check(FlySpeed==60.f,TEXT("top speed")))return;
        bFast=true;
        if(!Check(ReviewSpeed()==240.f,TEXT("maximum boost")))return;
        FlyEye=Start;
        bFast=false;
        if(!Check(Visit(V,PC,0),TEXT("map")))return;
        const FVector Above=FlyEye;
        bFlyCollide=true;
        bFast=true;
        FlyStep(V,-FVector::UpVector,.1f);
        bFast=false;
        if(!Check(FlyEye.Z<Above.Z-35.&&FlyEye.Z>Above.Z-174.,TEXT("floor sweep")))return;
        bFlyCollide=false;
        FlyStep(V,-FVector::UpVector,.1f);
        if(!Check(FlyEye.Z<Above.Z-500.&&!Land(V,PC)&&bFlying,TEXT("below map")))return;
        FlightNotice=0.f;
        Visit(V,PC,2);
        FlySpeed=5.f;
        bFreeze=true;
    }
    if(Route.IsValidIndex(Leg))
    {
        const auto& Here=Route[Leg];
        if(Wait<=0.f)
        {
            if(Leg>0){FlyEye=Here.Point;FlyFacing=Here.Rotation;}
            FlyFov=Here.Fov;
            if(bNight!=Here.Dusk)SetLight(Here.Dusk);
            bPortuguese=Leg==2;bPhotograph=Leg==3;
        }
        Wait+=Dt;
        if(Wait<Here.Pause)return;
        if(!Check(FVector::Dist(Parked,V->GetActorLocation())<4.&&Nearby<0,TEXT("parked")))return;
        if(!Check(Area>=0&&((Leg!=1&&Leg!=3)||Area==0),TEXT("site name and HUD-free view")))return;
        if(!GUsingNullRHI)
        {
            if(!Check(PC->PlayerCameraManager->GetCameraLocation().Equals(FlyEye,.1),TEXT("flight eye")))return;
            if(Leg==1||Leg==3)Photograph();
            else FScreenshotRequest::RequestScreenshot(CaptureDir/(Here.Label+TEXT(".png")),false,false,false);
        }
        if(auto* Crowd=Pedestrians.Get())Crowd->MarkCrowdStop(Here.Label);
        Wait=0.f;++Leg;
        return;
    }
    if(Leg==Route.Num())
    {
        Wait+=Dt;
        if(Wait<.75f)return;
        if(!GUsingNullRHI&&!Check(!bViewPending&&ViewFile.IsEmpty()&&FlyStatus==1,TEXT("F12 file")))return;
        ReturnFromFlight(V,PC);
        if(!Check(!bFlying&&!bFreeze&&PC->GetControlRotation().Equals(ParkView,.1)&&V->GetActorLocation().Equals(Parked,4.),TEXT("return")))return;
        Depart(V,PC);
        SetLight(false);
        Visit(V,PC,0);
        FlyEye.Z+=320.;
        const FVector At=FlyEye;
        if(!Check(Land(V,PC)&&!bFlying&&FVector::Dist2D(V->GetActorLocation(),At)<92.&&V->GetActorLocation().Z<At.Z-125.,TEXT("landing")))return;
        ++Leg;Wait=0.f;return;
    }
    Wait+=Dt;
    if(Wait<.9f)return;
    if(Check(V->GetCharacterMovement()->IsMovingOnGround(),TEXT("walking again")))Finish(true,TEXT("Fly, freeze, map, collision, sight, return and land"));
}

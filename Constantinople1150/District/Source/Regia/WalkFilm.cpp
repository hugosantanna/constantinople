#include "DistrictMode.h"
#include "Passers.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformProcess.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"

// Play a single take with the live capsule, moving crowd, shoulder camera
// and shop transaction. Only the starting point allows a teleport.
void ADistrictMode::WalkFilm(AVisitor* V,APlayerController* PC,float Dt)
{
    if(FMath::Abs(Dt-1.f/30.f)>.0001f||Route.Num()<3||!Route[0].Teleport)
    {
        Finish(false,TEXT("WalkFilm requires the fixed 30 Hz clock and a starting mark"));return;
    }
    static const bool Background=FParse::Param(FCommandLine::Get(),TEXT("BackgroundFilm"));
    static const bool Proof=FParse::Param(FCommandLine::Get(),TEXT("FilmProof"));
    if(Background&&!GUsingNullRHI)
    {
        // Pace the *wall* clock only. The movie, audio and input keep the same dt.
        const double Delay=LastProof+1./10.-FPlatformTime::Seconds();
        if(Delay>0.)FPlatformProcess::Sleep(float(Delay));
        LastProof=FPlatformTime::Seconds();
    }
    if(Time<1.f)return;
    if(!Leg)
    {
        const auto& Start=Route[0];
        if(bNight!=Start.Dusk)SetLight(Start.Dusk);
        Go(V,PC,Start.Point+FVector(0,0,91),Start.Rotation);
        V->Sight->SetFieldOfView(Start.Fov);
        Intro=0.f;
        ++Leg;return;
    }
    if(Time<1.f+Route[0].Pause)return;
    if(FilmStart<0.f)FilmStart=Time-Dt;
    const auto Here=V->GetActorLocation();
    const auto Failure=[&](const TCHAR* What)
    {
        Finish(false,FString::Printf(TEXT("Frame %d heading to %d, %s, at %s"),ProofFrame,Leg,What,*Here.ToString()));
    };
    auto* Crowd=Pedestrians.Get();
    if(!Crowd||!Crowd->HasVisitor()){Failure(TEXT("No traveller"));return;}
    LostGround=V->GetCharacterMovement()->IsMovingOnGround()?0.f:LostGround+Dt;
    MaxAirborne=FMath::Max(MaxAirborne,LostGround);
    if(LostGround>.43f||Time>78.f||Stall>3.f||Trade.Miss>0.f){Failure(TEXT("Blocked or transaction interrupted"));return;}
    if(Leg<Route.Num())
    {
        const auto& W=Route[Leg];
        if(W.Teleport||W.Dusk!=bNight){Failure(TEXT("Cut in a continuous take"));return;}
        const auto& Previous=Route[Leg-1];
        const FVector To=W.Point-Here;
        const double Gap=To.Size2D();
        const double Span=FMath::Max(1.,FVector::Dist2D(Previous.Point,W.Point));
        if(!bApproach){BestDistance=Gap;bApproach=true;}
        const double Fraction=FMath::SmoothStep(0.,1.,1.-Gap/Span);
        const FRotator Goal=FQuat::Slerp(Previous.Rotation.Quaternion(),W.Rotation.Quaternion(),Fraction).Rotator();
        const FRotator View=PC->GetControlRotation();
        const FRotator NextView=FMath::RInterpTo(View,Goal,Dt,3.52f);
        PC->SetControlRotation(FMath::RInterpConstantTo(View,NextView,Dt,65.f));
        V->Sight->SetFieldOfView(FMath::FInterpTo(V->Sight->FieldOfView,FMath::Lerp(Previous.Fov,W.Fov,float(Fraction)),Dt,4.25f));
        const bool Stop=W.Pause>0.f||Leg==Route.Num()-1;
        if(Gap>(Stop?8.5:22.)&&Wait<=0.f)
        {
            const float Pace=FMath::Lerp(129.f,195.f,FMath::SmoothStep(160.f,626.f,float(Span)));
            V->GetCharacterMovement()->MaxWalkSpeed=Stop?FMath::Clamp(float(Gap*3.7),45.f,Pace):Pace;
            FVector Aim=To.GetSafeNormal2D();
            if(!Stop&&Leg+1<Route.Num())
            {
                const FVector Next=(Route[Leg+1].Point-W.Point).GetSafeNormal2D();
                Aim=FMath::Lerp(Aim,Next,.33*FMath::SmoothStep(0.,1.,1.-Gap/74.)).GetSafeNormal2D();
            }
            V->AddMovementInput(Crowd->Guide(Here,Aim),1,true);
            if(Gap<BestDistance-1.){BestDistance=Gap;Stall=0.f;}else Stall+=Dt;
        }
        else if((Wait+=Dt)>=W.Pause)
        {
            TradeAudit+=FString::Printf(TEXT("at.%s=%d gap %.2f cm arm %.1f cm\n"),*W.Label,ProofFrame,Gap,V->Arm);
            MaximumFloorError=FMath::Max(MaximumFloorError,float(FMath::Abs(Here.Z-92.-W.Point.Z)));
            ++Leg;Wait=Stall=0.f;bApproach=false;
        }
        Deal(V,PC,Dt,FRegiaInput());
    }
    else
    {
        FRegiaInput Keys;
        if(!TradeCheck)
        {
            if(!Trade.bInReach){Failure(TEXT("Seller beyond reach"));return;}
            Keys.Use=true;TradeCheck=1;
        }
        if(Trade.State==ETrade::Examine)
        {
            const float U=FMath::Clamp((Trade.Clock-.32f)/2.2f,0.f,1.f);
            Keys.X=Dt*273.f*FMath::Sin(U*UE_PI*2);
            Keys.Y=Dt*108.f*FMath::Sin(U*UE_PI*2);
            if(Trade.Clock>2.75f){Keys.Back=true;TradeCheck=2;}
        }
        if(TradeCheck==2&&!Trade.Active()&&(TradeSeconds+=Dt)>1.68f)
        {
            const bool Pass=Trade.Orders==1&&Trade.Coins==2&&Trade.bBread&&Crowd->Contacts==0&&MaximumFloorError<10.;
            Finish(Pass,Pass?TEXT("One unbroken walk and purchase"):TEXT("Review collision, steps and inventory"));return;
        }
        const auto Before=Trade.State;
        Deal(V,PC,Dt,Keys);
        if(Before!=Trade.State)TradeAudit+=FString::Printf(TEXT("trade.%d=%d\n"),int32(Trade.State),ProofFrame);
    }
    if(!GUsingNullRHI&&(!Proof||ProofFrame%15==0))
        FScreenshotRequest::RequestScreenshot(CaptureDir/FString::Printf(TEXT("Walk_%05d.png"),ProofFrame),false,false,false);
    ++ProofFrame;
}

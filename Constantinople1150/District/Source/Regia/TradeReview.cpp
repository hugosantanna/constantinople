#include "DistrictMode.h"
#include "Passers.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "UnrealClient.h"

// Exercise the same input transition function and the same sweeps as a real
// visit. Run unattended with or without a viewport, at different tick rates.
void ADistrictMode::TestTrade(AVisitor* V,APlayerController* PC,float Dt)
{
    if(Time<1.15f)return;
    const auto* Crowd=Pedestrians.Get();
    if(Route.Num()!=5||!Crowd||!Crowd->HasVisitor())
    {
        Finish(false,TEXT("Missing scene, visitor or camera marks"));return;
    }
    FRegiaInput Keys;
    const auto Advance=[&](const TCHAR* Label)
    {
        const auto Note=FString::Printf(TEXT("test%02d=%s at %.3f state %d, orders %d, coins %d, meals %d, held %d\n"),
            TradeCheck,Label,Time,int32(Trade.State),Trade.Orders,Trade.Coins,Trade.Meals,Trade.bBread?1:0);
        UE_LOG(LogTemp,Display,TEXT("REGIA %s"),*Note);
        TradeAudit+=Note;
        if(!GUsingNullRHI&&Label[0]!='_')
            FScreenshotRequest::RequestScreenshot(CaptureDir/(FString(Label)+TEXT(".png")),false,false,false);
        ++TradeCheck;TradeSeconds=0;
    };
    const auto PlaceAt=[&](int32 J)
    {
        Leg=J+1;
        const auto& W=Route[J];
        Go(V,PC,W.Point+FVector(0,0,91.),W.Rotation);
        if(bNight!=W.Dusk)SetLight(W.Dusk);
        Intro=0;
    };
    TradeSeconds+=Dt;
    if(TradeSeconds>15.f||Trade.Coins+Trade.Orders!=3||Trade.Orders-Trade.Meals!=int32(Trade.bBread)||
        Trade.Coins<0||Trade.Orders>3||Trade.Miss>0.f)
    {
        Finish(false,FString::Printf(TEXT("Trade stage %d state %d t %.3f reach %d at %s"),TradeCheck,int32(Trade.State),
            Trade.Clock,int32(Trade.bInReach),*V->GetActorLocation().ToString()));return;
    }
    if(!GUsingNullRHI&&TradeCheck==7&&Trade.State==ETrade::Exchange&&
        Trade.Clock<.43f&&Trade.Clock+Dt>=.43f)
        FScreenshotRequest::RequestScreenshot(CaptureDir/TEXT("Greeting.png"),false,false,false);
    switch(TradeCheck)
    {
        case 0:PlaceAt(0);Advance(TEXT("_Start"));break;
        case 1:if(TradeSeconds>=3.f&&!Trade.bInReach){Keys.Use=true;Advance(TEXT("Arcade"));}break;
        case 2:if(!Trade.Active()){PlaceAt(1);Advance(TEXT("_Front"));}break;
        case 3:if(TradeSeconds>=1.25f&&Trade.bInReach){Advance(TEXT("Prompt"));}break;
        case 4:Keys.Use=true;Advance(TEXT("_Order"));break;
        case 5:if(Trade.State==ETrade::Waiting){Keys.Back=true;Advance(TEXT("_Cancel"));}break;
        case 6:if(!Trade.Active()&&Trade.Orders==0){Keys.Use=true;Advance(TEXT("_Again"));}break;
        case 7:if(Trade.State==ETrade::Exchange&&Trade.Phase>=.751f){Advance(TEXT("Coin"));}break;
        case 8:if(Trade.State==ETrade::Exchange&&Trade.Phase>.347f&&Trade.Phase<.402f){Advance(TEXT("Handoff"));}break;
        case 9:if(Trade.State==ETrade::Examine&&Trade.Clock>.38f){Advance(TEXT("Loaf"));}break;
        case 10:Keys.X=Dt*289.f;Keys.Y=Dt*132.f;if(TradeSeconds>1.2f){Advance(TEXT("Turn"));}break;
        case 11:Keys.Back=true;Advance(TEXT("_Stow"));break;
        case 12:if(!Trade.Active()&&Trade.bBread&&Trade.Coins==2&&TradeSeconds>1.16f){Advance(TEXT("Carrying"));}break;
        case 13:PlaceAt(3);Advance(TEXT("_Dark"));break;
        case 14:if(!Trade.bInReach&&TradeSeconds>1.4f){Keys.Bag=true;Advance(TEXT("_Open"));}break;
        case 15:if(Trade.State==ETrade::Examine&&Trade.Clock>.36f){Advance(TEXT("ByLamplight"));}break;
        case 16:Keys.Eat=true;Advance(TEXT("_Eat"));break;
        case 17:if(!Trade.Active()&&Trade.Meals==1){PlaceAt(4);Advance(TEXT("_Return"));}break;
        case 18:if(Trade.bInReach&&TradeSeconds>.8f){Keys.Use=true;Keys.Pad=true;Advance(TEXT("Evening"));}break;
        case 19:if(Trade.State==ETrade::Exchange&&Trade.Phase>.751f){Keys.Back=true;Advance(TEXT("_Withdraw"));}break;
        case 20:if(!Trade.Active()&&Trade.Coins==2){Keys.Use=true;Advance(TEXT("_Reorder"));}break;
        case 21:if(Trade.State==ETrade::Examine&&Trade.Coins==1){Keys.Eat=true;Advance(TEXT("Second"));}break;
        case 22:if(!Trade.Active()&&Trade.Meals==2&&Trade.bInReach){Keys.Use=true;Advance(TEXT("_Last"));}break;
        case 23:if(Trade.State==ETrade::Examine&&Trade.Coins==0){Keys.Eat=true;Advance(TEXT("_Third"));}break;
        case 24:if(!Trade.Active()&&Trade.Meals==3){Keys.Use=true;Advance(TEXT("_Empty"));}break;
        case 25:if(TradeSeconds>.8f&&!Trade.Active()&&Trade.Orders==3){Advance(TEXT("NoCoins"));}break;
        default:
            if(TradeSeconds>.49f)
            {
                const bool Passed=Crowd->OvenTrips>0&&Crowd->OvenTravel>330.f&&Crowd->WindowTrips>0&&
                    Crowd->HandoffGap>=0.f&&Crowd->HandoffGap<1.8f&&Crowd->Contacts==0&&Trade.Coins==0;
                Finish(Passed,Passed?TEXT("Payment, handoff, inspection, stow, meal, cancellation and empty purse"):TEXT("Contact or incomplete choreography"));
            }
            return;
    }
    Deal(V,PC,Dt,Keys);
}

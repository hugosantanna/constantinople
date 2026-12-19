#include "DistrictMode.h"
#include "RegiaProps.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "UnrealClient.h"

// Real reticle, Chaos constraint, rail and throws. Only the arrival uses
// Go(). Nothing is moved to the water or put to sleep by this inspection.
void ADistrictMode::TestSea(AVisitor* V,APlayerController* PC,float Dt)
{
    if(Time<1.15f)return;
    auto* G=Market.Get();
    if(!G||Route.IsEmpty()){Finish(false,TEXT("Missing wharf"));return;}
    const auto& W=Route[0];
    auto Index=[G](FName Id)
    {
        return G->Places.IndexOfByPredicate([Id](const auto& P){return P.Id==Id;});
    };
    const int32 Pail=Index(TEXT("Surf_Pail")),Jug=Index(TEXT("Surf_Pitcher"));
    if(Pail==INDEX_NONE||Jug==INDEX_NONE){Finish(false,TEXT("Missing quay wares"));return;}
    auto Fail=[this,G](const TCHAR* Msg)
    {
        const FString Focus=G->HasFocus()?G->Places[G->Focus].Id.ToString():TEXT("none");
        Finish(false,FString::Printf(TEXT("SeaDrop step %d %s (focus %s)"),Leg,Msg,*Focus));
    };
    auto Next=[this](const TCHAR* Label)
    {
        if(!GUsingNullRHI&&Label[0]!='_')
            FScreenshotRequest::RequestScreenshot(CaptureDir/(FString(Label)+TEXT(".png")),false,false,false);
        ++Leg;
        Wait=0.f;
    };
    auto Look=[V,PC,G](int32 I)
    {
        const FVector Eye=V->GetActorLocation()+FVector(0.,0.,80.);
        PC->SetControlRotation((G->Props[I]->GetCenterOfMass()-Eye).Rotation());
    };
    Wait+=Dt;
    auto& Water=G->Harbour;
    const int32 Item=Leg<=5?Pail:Jug;
    const auto& P=G->State[Pail].Immersion;
    const auto& J=G->State[Jug].Immersion;
    switch(Leg)
    {
        case 0:
            V->bShoulder=false;
            Go(V,PC,W.Point+FVector(0.,0.,91.),W.Rotation);
            Next(TEXT("_arrive"));
            return;
        case 1:
        case 6:
            if(Wait<.86f)return;
            if(!G->State[Item].Active){Fail(TEXT("inactive stock"));return;}
            if(!Water.HasSurface()){Fail(TEXT("water material missing"));return;}
            Look(Item);
            Next(Leg==1?TEXT("Pail"):TEXT("_return"));
            return;
        case 2:
        case 7:
            if(Wait<.55f)return;
            if(G->Focus!=Item||!G->Use(V,PC->GetControlRotation())||G->Held!=Item)
            {Fail(TEXT("could not pick up object"));return;}
            PC->SetControlRotation(FRotator(-3.,W.Rotation.Yaw+(Item==Pail?0.:-9.),0.));
            Next(TEXT("_grip"));
            return;
        case 3:
        case 8:
            if(Wait<1.24f)return;
            if(G->Held!=Item){Fail(TEXT("constraint lost before throw"));return;}
            G->Release(PC->GetControlRotation().Vector());
            PC->SetControlRotation(FRotator(-29.,W.Rotation.Yaw-3.,0.));
            Next(Item==Pail?TEXT("Bucket"):TEXT("Jug"));
            return;
        case 4:
        case 9:
            if(!G->State[Item].Immersion.Entered)
            {
                if(Wait>2.12f)Fail(TEXT("missed sea"));
                return;
            }
            if(Wait<.86f)return;
            Next(Item==Pail?TEXT("Splash"):TEXT("CeramicEntry"));
            return;
        case 5:
            if(Wait<1.25f)return;
            if(P.Sunken||FMath::Abs(P.SurfaceOffsetCm)>39.f||!G->Props[Pail]->IsSimulatingPhysics())
            {Fail(TEXT("bucket lost buoyancy"));return;}
            Next(TEXT("Float"));
            return;
        case 10:
            if(Wait<2.79f)return;
            if(!P.Entered||P.Sunken||FMath::Abs(P.SurfaceOffsetCm)>41.f||P.WetSeconds<1.1f)
            {Fail(TEXT("bucket left surface"));return;}
            if(!J.Entered||(!J.Sunken&&J.SurfaceOffsetCm>-66.f)||G->State[Jug].Broken)
            {Fail(TEXT("jug did not sink intact"));return;}
            if(Water.WakeSignals<2||G->Throws!=2||G->Grabs!=2||G->Holding())
            {Fail(TEXT("missing release or wave packet"));return;}
            if(!Water.BoatsReady()){Fail(TEXT("moorings or buoyancy outside limits"));return;}
            UE_LOG(LogTemp,Display,TEXT("REGIA immersion bucket %.1f cm, pitcher %.1f cm below surface. %d impulses"),
                -P.SurfaceOffsetCm,-J.SurfaceOffsetCm,Water.WakeSignals);
            Next(TEXT("Drift"));
            return;
        default:
            if(Wait>.45f)Finish(true,FString::Printf(TEXT("Floating wood %.1f cm, submerged clay %.1f cm relative to waves. Four moored boats active."),P.SurfaceOffsetCm,J.SurfaceOffsetCm));
    }
}

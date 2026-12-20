#include "DistrictMode.h"
#include "Acoustics.h"
#include "RegiaProps.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "UnrealClient.h"
#include "Engine/World.h"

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
    const bool Film=Test==TEXT("SeaFilm");
    if(Film&&Leg>0&&!(Leg==1&&Wait<.32f))
    {
        if(FilmStart<0.f)FilmStart=Time-Dt;
        if(!GUsingNullRHI)
            FScreenshotRequest::RequestScreenshot(CaptureDir/FString::Printf(TEXT("Surf_%05d.png"),ProofFrame),false,false,false);
        ++ProofFrame;
    }
    auto Next=[this,Film](const TCHAR* Label)
    {
        if(!Film&&!GUsingNullRHI&&Label[0]!='_')
            FScreenshotRequest::RequestScreenshot(CaptureDir/(FString(Label)+TEXT(".png")),false,false,false);
        ++Leg;
        Wait=0.f;
    };
    auto Gaze=[PC,Dt](const FRotator& R,float Speed)
    {
        PC->SetControlRotation(FMath::RInterpConstantTo(PC->GetControlRotation(),R,Dt,Speed));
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
        {
            const FVector Eye=V->GetActorLocation()+FVector(0.,0.,80.);
            Gaze((G->Props[Item]->GetCenterOfMass()-Eye).Rotation(),85.f);
            if(Wait<.86f)return;
            if(!G->State[Item].Active){Fail(TEXT("inactive stock"));return;}
            if(!Water.HasSurface()){Fail(TEXT("water material missing"));return;}
            Next(Leg==1?TEXT("Pail"):TEXT("_return"));
            return;
        }
        case 2:
        case 7:
            if(Wait<.55f)return;
            if(G->Focus!=Item||!G->Use(V,PC->GetControlRotation())||G->Held!=Item)
            {Fail(TEXT("could not pick up object"));return;}
            Next(TEXT("_grip"));
            return;
        case 3:
        case 8:
            Gaze(FRotator(-3.,W.Rotation.Yaw+(Item==Pail?-22.:-32.),0.),89.f);
            if(Wait<1.24f)return;
            if(G->Held!=Item){Fail(TEXT("constraint lost before throw"));return;}
            G->Release(PC->GetControlRotation().Vector());
            Next(Item==Pail?TEXT("Bucket"):TEXT("Jug"));
            return;
        case 4:
        case 9:
            Gaze(FRotator(-29.,W.Rotation.Yaw-26.,0.),52.f);
            if(!G->State[Item].Immersion.Entered)
            {
                if(Wait>2.12f)Fail(TEXT("missed sea"));
                return;
            }
            if(GetWorld()->GetTimeSeconds()-G->State[Item].Immersion.LastEntry<.22)return;
            Next(Item==Pail?TEXT("Splash"):TEXT("CeramicEntry"));
            return;
        case 5:
            if(Wait<1.25f)return;
            if(P.Sunken||FMath::Abs(P.SurfaceOffsetCm)>39.f||!G->Props[Pail]->IsSimulatingPhysics())
            {Fail(TEXT("bucket lost buoyancy"));return;}
            Next(TEXT("Float"));
            return;
        case 10:
        {
            if(Wait<5.32f)return;
            if(!P.Entered||P.Sunken||FMath::Abs(P.SurfaceOffsetCm)>41.f||P.WetSeconds<1.1f)
            {Fail(TEXT("bucket left surface"));return;}
            auto* Clay=G->Props[Jug].Get();
            if(!J.Entered||J.Sunken||J.SurfaceOffsetCm>-66.f||G->State[Jug].Broken||!Clay->IsSimulatingPhysics())
            {Fail(TEXT("jug did not sink intact"));return;}
            FHitResult Bed;
            const auto& C=Clay->Bounds;
            FCollisionQueryParams Query(SCENE_QUERY_STAT(Sounding),true);
            Query.AddIgnoredActor(G);
            if(!GetWorld()->LineTraceSingleByObjectType(Bed,C.Origin+FVector(0.,0.,43.),
                C.Origin-FVector(0.,0.,650.),FCollisionObjectQueryParams(ECC_WorldStatic),Query))
            {Fail(TEXT("no seabed"));return;}
            const double Gap=C.Origin.Z-C.BoxExtent.Z-Bed.ImpactPoint.Z;
            const double Speed=Clay->GetPhysicsLinearVelocity().Length();
            TradeAudit=FString::Printf(TEXT("bedGapCm=%.2f\nclaySpeedCmSec=%.2f\n"),Gap,Speed);
            TradeAudit+=FString::Printf(TEXT("pailWetSamples=%d\npailHeaveCm=%.2f\npailSpinDegSec=%.2f\npailDriftCm=%.2f\n"),
                P.RidingSamples,P.HighWaterCm-P.LowWaterCm,P.AngularSpeed,P.TravelCm);
            if(P.RidingSamples<32||P.HighWaterCm-P.LowWaterCm<1.||P.TravelCm<8.||P.AngularSpeed<1.)
            {Fail(TEXT("bucket did not respond to waves and current"));return;}
            UE_LOG(LogTemp,Display,TEXT("REGIA grounding %s gap %.1f cm speed %.1f cm/s"),
                *GetNameSafe(Bed.GetComponent()),Gap,Speed);
            if(FMath::Abs(Gap)>8.||Speed>6.)
            {Fail(TEXT("jug did not settle on bed"));return;}
            if(Water.WakeSignals<2||G->Throws!=2||G->Grabs!=2||G->Holding())
            {Fail(TEXT("missing release or wave packet"));return;}
            if(Acoustics->IsEnabled()&&Acoustics->WaterImpacts()!=2)
            {Fail(TEXT("expected two spatial water sounds"));return;}
            if(!Water.FieldReady()){Fail(TEXT("surface or splash outside limits"));return;}
            if(!Water.BoatsReady()){Fail(TEXT("moorings or buoyancy outside limits"));return;}
            UE_LOG(LogTemp,Display,TEXT("REGIA immersion bucket %.1f cm, pitcher %.1f cm below surface. %d impulses"),
                -P.SurfaceOffsetCm,-J.SurfaceOffsetCm,Water.WakeSignals);
            Next(TEXT("Drift"));
            return;
        }
        default:
            if(Wait>.45f)Finish(true,FString::Printf(TEXT("Floating wood %.1f cm, submerged clay %.1f cm relative to waves. Four moored boats active."),P.SurfaceOffsetCm,J.SurfaceOffsetCm));
    }
}

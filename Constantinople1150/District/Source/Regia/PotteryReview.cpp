#include "DistrictMode.h"
#include "RegiaProps.h"
#include "Passers.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/StaticMesh.h"
#include "PhysicsEngine/BodySetup.h"
#include "UnrealClient.h"

// The isolated Pottery fixture and the MarketDay test exercise
// the same collision and line-of-sight queries as free play.
void ADistrictMode::TestPottery(AVisitor* V,APlayerController* PC,float Dt)
{
    if(Time<1.15f)return;
    auto* G=Market.Get();
    if(!G||Route.Num()<1){Finish(false,TEXT("Missing market or route"));return;}
    const auto& W=Route[0];
    const FRotator Facing(0.,W.Rotation.Yaw,0.);
    const FVector Stand=W.Point+FVector(0.,0.,91.);
    const bool Lab=Test==TEXT("Pottery");
    const bool Quay=Test==TEXT("QuayTrade")||Test==TEXT("QuayShoulder");
    auto Item=[G,Lab,Quay](const TCHAR* S)
    {
        const FName Key(*(FString(Lab?TEXT("Proof_"):Quay?TEXT("Quay_"):TEXT("Head_"))+S));
        return G->Places.IndexOfByPredicate([Key](const auto& P){return P.Id==Key;});
    };
    const int32 Jug=Item(TEXT("Jug")),Board=Item(TEXT("Board")),Fruit=Item(TEXT("Fruit")),Sack=Item(TEXT("Sack"));
    if(FMath::Min(FMath::Min(Jug,Fruit),FMath::Min(Sack,Board))<0)
    {
        Finish(false,TEXT("Missing pickup, push or drop item"));return;
    }
    auto Fail=[this,G](const FString& Msg)
    {
        const FString Id=G->HasFocus()?G->Places[G->Focus].Id.ToString():TEXT("none");
        Finish(false,FString::Printf(TEXT("step %d %s (focus %s)"),Leg,*Msg,*Id));
    };
    auto Look=[V,PC,G](int32 Id)
    {
        const FVector Eye=V->GetActorLocation()+FVector(0.,0.,80.);
        PC->SetControlRotation((G->Props[Id]->GetCenterOfMass()-Eye).Rotation());
    };
    // Simulate turning until the rendered reticle is over the object.
    // The shoulder camera has lateral offset, tilt and a variable arm length.
    auto Track=[V,PC,G](int32 Id)
    {
        if(!V->bShoulder||!PC->PlayerCameraManager)return;
        const FVector Eye=V->GetActorLocation()+FVector(0.,0.,80.);
        const FVector Lens=PC->PlayerCameraManager->GetCameraLocation();
        const FVector Point=G->Props[Id]->GetCenterOfMass();
        const FRotator Error=((Point-Lens).Rotation()-PC->PlayerCameraManager->GetCameraRotation()).GetNormalized();
        const double Gain=FMath::Clamp(.68*FVector::Dist(Point,Lens)/FMath::Max(60.,FVector::Dist(Eye,Point)),.5,2.25);
        PC->SetControlRotation((PC->GetControlRotation()+FRotator(
            FMath::Clamp(Gain*Error.Pitch,-12.,12.),FMath::Clamp(Gain*Error.Yaw,-12.,12.),0.)).GetNormalized());
    };
    auto Advance=[this,G](const TCHAR* Note)
    {
        UE_LOG(LogTemp,Display,TEXT("REGIA proof %d %s %.2f hold=%d breaks=%d sounds=%d"),Leg,Note,Time,G->Held,G->Smashes,G->Taps);
        if(!GUsingNullRHI&&Note[0]!='_')
            FScreenshotRequest::RequestScreenshot(CaptureDir/(FString(Note)+TEXT(".png")),false,false,false);
        ++Leg;
        Wait=0.f;
    };
    auto Took=[G,PC,V](int32 Id)
    {
        return G->Focus==Id&&G->Use(V,PC->GetControlRotation())&&G->Held==Id;
    };
    Wait+=Dt;
    switch(Leg)
    {
        case 0:
            Go(V,PC,Stand,W.Rotation);
            V->bShoulder=Test==TEXT("MarketShoulder")||Test==TEXT("QuayShoulder");
            Advance(TEXT("_arrival"));
            break;
        case 1:
            if(Wait<.9f)return;
            if(!G->State[Jug].Active){Fail(TEXT("shop stayed inactive"));return;}
            for(int32 J=0;J<G->Props.Num();++J)
            {
                auto* B=G->Props[J].Get();
                if(!G->State[J].Active||G->State[J].Broken)continue;
                const auto& K=G->Kind(J);
                const double E=FVector::Dist(B->GetCenterOfMass(),B->GetComponentTransform().TransformPosition(K.Centre));
                if(!B->IsSimulatingPhysics()||FMath::Abs(B->GetMass()-K.Mass)>.01f||E>.32)
                {
                    Fail(FString::Printf(TEXT("invalid %s sim=%d kg=%.3f expected=%.3f centreError=%.3f cm"),
                        *G->Places[J].Id.ToString(),B->IsSimulatingPhysics(),B->GetMass(),K.Mass,E));return;
                }
                if(Lab&&B->IsAnyRigidBodyAwake()){Fail(TEXT("fixture should start asleep"));return;}
            }
            if(G->Kind(Board).Mesh->GetBodySetup()->AggGeom.ConvexElems.Num()!=3)
            {Fail(TEXT("table convex parts lost"));return;}
            Look(Jug);
            Advance(TEXT("_valid"));
            break;
        case 2:
            Track(Jug);
            if(Wait<.44f)return;
            if(G->Focus!=Jug){Fail(TEXT("unable to target jug"));return;}
            Advance(TEXT("Reach"));
            break;
        case 3:
            if(Wait<.22f)return;
            if(!Took(Jug)){Fail(TEXT("unable to lift jug"));return;}
            PC->SetControlRotation(FRotator(3.,Facing.Yaw,0.));
            Advance(TEXT("_grip"));
            break;
        case 4:
        {
            if(Wait<1.1f)return;
            auto* B=G->Props[Jug].Get();
            const double Lift=B->GetCenterOfMass().Z-G->Places[Jug].Home.GetLocation().Z;
            if(G->Held!=Jug||Lift<49.||Lift>117.)
            {Fail(FString::Printf(TEXT("constraint lost jug, lift %.1f cm"),Lift));return;}
            Advance(TEXT("Carry"));
            break;
        }
        case 5:
            if(Wait<.22f)return;
            G->Release(PC->GetControlRotation().Vector());
            Advance(TEXT("_toss"));
            break;
        case 6:
            if(Wait<.83f)return;
            if(!G->State[Jug].Broken||G->Props[Jug]->IsVisible()||G->Taps==0)
            {
                Fail(FString::Printf(TEXT("no clay fracture at %s, velocity %s"),*G->Props[Jug]->GetComponentLocation().ToString(),
                     *G->Props[Jug]->GetPhysicsLinearVelocity().ToString()));return;
            }
            if(Lab&&G->Props[Jug]->GetComponentLocation().X>470.){Fail(TEXT("CCD penetrated wall"));return;}
            if(!Lab)
            {
                if(G->Kind(Jug).Pieces.Num()<5||G->FragmentCount()!=G->Kind(Jug).Pieces.Num())
                {Fail(TEXT("incomplete fracture"));return;}
                for(const auto& Shard:G->Fragments)
                    if(!Shard->IsVisible()||!Shard->IsSimulatingPhysics()||
                        Shard->GetCollisionResponseToChannel(ECC_Pawn)!=ECR_Ignore)
                    {Fail(TEXT("invalid fragment physics"));return;}
                // Look down behind the trestle, which conceals the base
                // of the door from the normal player's position.
                const FVector At=G->Props[Jug]->GetComponentLocation();
                const FVector Low=FVector(At.X,At.Y,W.Point.Z+6.)-Facing.Vector()*51.;
                bFlying=true;
                FlyEye=Low-Facing.Vector()*48.+FVector(0.,0.,117.);
                FlyFacing=(Low-FlyEye).Rotation();
                FlyFov=64.f;
            }
            Advance(TEXT("_impact"));
            break;
        case 7:
            if(Wait<.72f)return;
            Advance(TEXT("Impact"));
            break;
        case 8:
            if(Wait<.3f)return;
            if(!Lab)
            {
                bFlying=false;
                V->bResetCamera=true;
                for(const auto& Shard:G->Fragments)
                    if(Shard->GetComponentLocation().Z<W.Point.Z-54.)
                    {Fail(TEXT("fragment fell through the street"));return;}
            }
            Look(Fruit);
            Advance(TEXT("_fruit"));
            break;
        case 9:
            Track(Fruit);
            if(Wait<.43f)return;
            if(!Took(Fruit)){Fail(TEXT("unable to pick up melon"));return;}
            PC->SetControlRotation(FRotator(-26.,Facing.Yaw-95.,0.));
            Advance(TEXT("_turn"));
            break;
        case 10:
            if(Wait<.91f)return;
            if(G->Held!=Fruit){Fail(TEXT("lost fruit before dropping"));return;}
            Advance(TEXT("Turn"));
            break;
        case 11:
            if(Wait<.25f)return;
            G->Drop();
            Advance(TEXT("_drop"));
            break;
        case 12:
            if(Wait<1.26f)return;
            if(G->State[Fruit].Broken||G->Holding()||G->Props[Fruit]->GetCenterOfMass().Z>W.Point.Z+47.||
               G->Props[Fruit]->GetCenterOfMass().Z<W.Point.Z-12.)
            {Fail(TEXT("fruit did not land intact"));return;}
            Look(Sack);
            Advance(TEXT("_heavy"));
            break;
        case 13:
            Track(Sack);
            if(Wait<.61f)return;
            if(G->Focus!=Sack||G->Kind(Sack).Lift){Fail(TEXT("push target not found"));return;}
            Advance(TEXT("Push"));
            break;
        case 14:
            if(Wait<.21f)return;
            if(!G->Use(V,PC->GetControlRotation())||G->Holding()){Fail(TEXT("heavy object lifted"));return;}
            Advance(TEXT("_push"));
            break;
        case 15:
            if(Wait<.74f)return;
            if(FVector::Dist2D(G->Props[Sack]->GetComponentLocation(),G->Places[Sack].Home.GetLocation())<3.)
            {Fail(TEXT("push did not move sack"));return;}
            if(!Lab)
            {
                int32 Rest=0;
                for(const auto& Shard:G->Fragments)
                {
                    if(Shard->GetComponentLocation().Z<W.Point.Z-54.)
                    {Fail(TEXT("fragment leaked below the district"));return;}
                    if(Shard->GetPhysicsLinearVelocity().SizeSquared()<25.)++Rest;
                }
                if(Rest*2<G->FragmentCount()){Fail(TEXT("pottery still in flight"));return;}
            }
            if(Lab)Go(V,PC,FVector(0.,195.,91.),FRotator(-49.,90.,0.));
            Advance(TEXT("_screen"));
            break;
        case 16:
            if(Wait<.45f)return;
            if(Lab&&G->HasFocus()){Fail(TEXT("reach through wall"));return;}
            if(Lab)Go(V,PC,FVector(4900.,0.,91.),Facing);
            else if(Route.Num()>=2)Go(V,PC,Route[1].Point+FVector(0.,0.,91.),Route[1].Rotation);
            else{Fail(TEXT("missing remote stop"));return;}
            Advance(TEXT("_leave"));
            break;
        case 17:
            if(Wait<.71f)return;
            if(G->State[Jug].Active||G->State[Jug].Broken||G->State[Fruit].Active||!G->Props[Jug]->IsVisible()||
                G->FragmentCount()!=0)
            {Fail(TEXT("distant shop did not reset"));return;}
            Go(V,PC,Stand,W.Rotation);
            Advance(TEXT("_return"));
            break;
        case 18:
            Track(Jug);
            if(Wait<.97f)return;
            if(G->Focus!=Jug||G->Props[Jug]->IsAnyRigidBodyAwake()||G->Grabs!=2||G->Throws!=1||G->Drops!=1||G->Pushes!=1)
            {Fail(TEXT("return or action counts"));return;}
            if(!Lab&&Pedestrians.IsValid()&&Pedestrians->HasVisitor()&&
                (Pedestrians->GripPoses<2||Pedestrians->GripMiss>1.||V->CarryView!=0.f))
            {Fail(TEXT("held pose outside reach or still active"));return;}
            Advance(TEXT("Restored"));
            break;
        default:
            if(Wait>.42f)Finish(true,TEXT("Chaos contacts and return passed"));
    }
}

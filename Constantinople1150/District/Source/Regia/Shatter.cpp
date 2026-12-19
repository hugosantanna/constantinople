#include "RegiaProps.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "PhysicsEngine/BodySetup.h"

// Reuse a bounded pool. Fragments collide with the street, shop walls and
// furniture. They never push a visitor or block a sight line. A complete
// object is restored only after the visitor leaves its shop and its debris.
int32 ARegiaProps::FragmentCount() const
{
    int32 Total=0;
    for(const auto& Chip:Chips)if(Chip.Source!=INDEX_NONE)++Total;
    return Total;
}

void ARegiaProps::ClearFragment(int32 Slot)
{
    auto* Body=Fragments[Slot].Get();
    Body->SetSimulatePhysics(false);
    Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Body->SetVisibility(false);
    Chips[Slot].Source=INDEX_NONE;
}

void ARegiaProps::Fracture(const FContact& Contact)
{
    constexpr int32 Budget=36;
    const int32 Id=Contact.Item;
    const auto& Def=Kind(Id);
    const auto Transform=Props[Id]->GetComponentTransform();
    const FVector Centre=Transform.TransformPosition(Def.Centre);
    const FVector N=Contact.Normal.GetSafeNormal(1.e-6,FVector::UpVector);
    const FVector Incoming=State[Id].Previous;
    const FVector Drift=FVector::VectorPlaneProject(Incoming,N).GetClampedToMaxSize(500.)*.28;
    const double Speed=FMath::Clamp(.17*Contact.Speed,54.,188.);
    FRandomStream Random(1150+Id*997);
    for(const auto& Piece:Def.Pieces)
    {
        const int32 Slot=NextSlot;
        NextSlot=(NextSlot+1)%Budget;
        if(Slot==Fragments.Num())
        {
            auto* Chip=NewObject<UStaticMeshComponent>(this,NAME_None,RF_Transient);
            Fragments.Add(Chip);
            Chips.AddDefaulted();
            Chip->SetMobility(EComponentMobility::Movable);
            Chip->SetCanEverAffectNavigation(false);
            Chip->CanCharacterStepUpOn=ECB_No;
            Chip->SetGenerateOverlapEvents(false);
            Chip->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Chip->SetCollisionObjectType(ECC_PhysicsBody);
            Chip->SetCollisionResponseToAllChannels(ECR_Ignore);
            Chip->SetCollisionResponseToChannel(ECC_WorldStatic,ECR_Block);
            Chip->SetCollisionResponseToChannel(ECC_WorldDynamic,ECR_Block);
            Chip->SetCullDistance(3100.f);
            Chip->RegisterComponent();
        }
        if(Chips[Slot].Source!=INDEX_NONE)ClearFragment(Slot);
        Chips[Slot].Source=Id;
        auto* Shard=Fragments[Slot].Get();
        const FVector At=Transform.TransformPosition(Piece.Pivot);
        const FVector Radial=(At-Centre).GetSafeNormal();
        const FVector Tangent=FVector::VectorPlaneProject(Radial,N);
        Shard->SetStaticMesh(Piece.Mesh);
        Shard->SetWorldTransform(FTransform(Transform.GetRotation(),At+N*.55),false,nullptr,ETeleportType::TeleportPhysics);
        Shard->SetVisibility(true);
        Shard->SetCollisionEnabled(ECollisionEnabled::PhysicsOnly);
        Shard->SetMassOverrideInKg(NAME_None,FMath::Max(.001f,Def.Mass*Piece.Fraction));
        Shard->SetUseCCD(true);
        Shard->SetLinearDamping(.34f);
        Shard->SetAngularDamping(1.84f);
        Shard->SetSimulatePhysics(true);
        Chips[Slot].Last=Shard->GetCenterOfMass();
        const FVector Rebound=N*Random.FRandRange(.21f,.75f)+Tangent*Random.FRandRange(.24f,.88f);
        Shard->SetPhysicsLinearVelocity(Drift+Speed*Rebound);
        Shard->SetPhysicsAngularVelocityInRadians(Random.VRand()*Random.FRandRange(5.f,21.f));
    }
    PeakFragments=FMath::Max(PeakFragments,FragmentCount());
}

// Very thin rotating convex bodies can slip through the edge between a
// doorstep and the street after the first bounce. Test an interior point
// across the physics step, leaving all ordinary collisions to Chaos.
void ARegiaProps::CheckSupport()
{
    const FCollisionObjectQueryParams Solids(ECC_WorldStatic);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(PotteryFloor),false,this);
    for(int32 Slot=0;Slot<Chips.Num();++Slot)
    {
        auto& Chip=Chips[Slot];
        auto* Body=Fragments[Slot].Get();
        if(Chip.Source==INDEX_NONE||!Body->IsAnyRigidBodyAwake())continue;
        const FVector At=Body->GetCenterOfMass();
        const FVector Last=Chip.Last;
        Chip.Last=At;
        if(At.Z>=Last.Z)continue;
        FHitResult Ground;
        if(!GetWorld()->LineTraceSingleByObjectType(Ground,Last,At-FVector(0,0,.2),Solids,Query))continue;
        const FVector N=Ground.ImpactNormal;
        if(N.Z<.55)continue;
        const FTransform Pose=Body->GetComponentTransform();
        const FVector Local=Pose.InverseTransformVectorNoScale(N);
        const FVector Contact=Pose.InverseTransformPosition(Ground.ImpactPoint);
        double Lift=0.;
        for(const auto& Cloud:Body->GetStaticMesh()->GetBodySetup()->AggGeom.ConvexElems)
            for(const FVector& P:Cloud.VertexData)
                Lift=FMath::Max(Lift,FVector::DotProduct(Contact-P,Local));
        if(Lift<=0.)continue;
        const FVector Delta=N*(Lift+.05);
        const FVector V=Body->GetPhysicsLinearVelocity();
        const FVector Spin=Body->GetPhysicsAngularVelocityInRadians();
        Body->SetWorldLocation(Pose.GetTranslation()+Delta,false,nullptr,ETeleportType::TeleportPhysics);
        Body->SetPhysicsLinearVelocity(FVector::VectorPlaneProject(V,N)*.46);
        Body->SetPhysicsAngularVelocityInRadians(Spin*.26);
        Chip.Last=At+Delta;
    }
}

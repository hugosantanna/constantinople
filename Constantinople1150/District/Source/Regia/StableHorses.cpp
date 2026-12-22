#include "Passers.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"

// Read the position from the permanent collision hull. Never inherit its
// hidden state. The poseable body is only needed near the imperial stalls.
void APassers::FindStableHorses()
{
    for(int32 I=0;I<Models.Num();++I)
    {
        const auto* Asset=Models[I].Get();
        if(!Asset)continue;
        const FString Label=Asset->GetName();
        const bool bBay=Label.StartsWith(TEXT("P_FH_StallBay_"));
        if(!bBay&&!Label.StartsWith(TEXT("P_FH_StallGrey_")))continue;
        const FName Tag=bBay?TEXT("StallBay"):TEXT("StallGrey");
        const auto& Bones=Asset->GetRefSkeleton();
        if(Bones.GetNum()!=10||Bones.FindBoneIndex(TEXT("Crest"))!=3||
           Bones.FindBoneIndex(TEXT("Brush"))!=9||Rigs[I].Idle.Keys<24)
        {
            UE_LOG(LogTemp,Error,TEXT("REGIA invalid stable rig %s"),*Label);
            continue;
        }
        AStaticMeshActor* Pin=nullptr;
        for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
        {
            if(!It->ActorHasTag(Tag))continue;
            if(Pin)
            {
                Pin=nullptr;
                break;
            }
            Pin=*It;
        }
        if(!Pin)
        {
            UE_LOG(LogTemp,Error,TEXT("REGIA expected one stable anchor for %s"),*Label);
            continue;
        }
        auto& Horse=StableHorses.AddDefaulted_GetRef();
        Horse.Site=Pin->GetActorTransform();
        Horse.Model=I;
        UE_LOG(LogTemp,Display,TEXT("REGIA stable %s bound to %s, %d keys"),
            *Label,*Pin->GetName(),Rigs[I].Idle.Keys);
    }
}

void APassers::TickStableHorses(const FVector& Eye)
{
    for(auto& Horse:StableHorses)
    {
        const double Range=FVector::DistSquared(Eye,Horse.Site.GetLocation());
        auto* Mesh=Horse.Body.Get();
        if(Range>FMath::Square(11500.))
        {
            if(Mesh&&Mesh->IsVisible())Mesh->SetVisibility(false);
            Horse.Next=-1.f;
            continue;
        }
        if(!Mesh)
        {
            if(Range>FMath::Square(10600.))continue;
            Mesh=NewObject<UPoseableMeshComponent>(this);
            Mesh->SetupAttachment(RootComponent);
            Mesh->SetMobility(EComponentMobility::Movable);
            Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Mesh->SetGenerateOverlapEvents(false);
            Mesh->SetCanEverAffectNavigation(false);
            Mesh->SetBoundsScale(1.23f);
            Mesh->SetWorldTransform(Horse.Site);
            Mesh->SetSkinnedAssetAndUpdate(Models[Horse.Model].Get());
            Mesh->RegisterComponent();
            Mesh->SetComponentTickEnabled(false);
            Horse.Body=Mesh;
            UE_LOG(LogTemp,Display,TEXT("REGIA stable horse visible %s"),
                *Models[Horse.Model]->GetName());
        }
        if(!Mesh->IsVisible())Mesh->SetVisibility(true);
        if(Time<Horse.Next)continue;
        const auto& Rig=Rigs[Horse.Model];
        if(Mesh->BoneSpaceTransforms.Num()!=Rig.Joints)continue;
        const float Phase=Time/Rig.Idle.Duration;
        for(int32 J=0;J<Rig.Joints;++J)
            Mesh->BoneSpaceTransforms[J]=FTransform(Rig.Idle.At(Phase,Rig.Joints,J));
        Mesh->RefreshBoneTransforms();
        // Interval changes never restart the motion or synchronise the pair.
        Horse.Next=Time+(Range<FMath::Square(1500.)?.008f:
                         Range<FMath::Square(3700.)?.050f:.16f);
    }
}

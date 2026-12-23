#include "FishPack.h"
#include "RidingMotion.h"
#include "CollisionQueryParams.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "ReferenceSkeleton.h"

namespace RegiaPack
{
static V Vector(const FVector& P) { return {P.X,P.Y,P.Z}; }
static FVector WorldVector(V P) { return FVector(P.X,P.Y,P.Z); }

static bool ValidRig(const FReferenceSkeleton& Bones)
{
    if(Bones.GetNum()!=Points)return false;
    const TCHAR* Keys[]={TEXT("Root"),TEXT("PackWithers"),TEXT("NeckBase"),TEXT("Poll"),
        TEXT("EarL"),TEXT("EarR"),TEXT("LidL"),TEXT("LidR"),TEXT("TailBase"),TEXT("TailEnd"),
        TEXT("Saddle"),TEXT("PackCatch")};
    for(int I=0;I<Points;++I)
    {
        if(I&&Bones.GetParentIndex(I)!=0)return false;
        const FString Name=Bones.GetBoneName(I).ToString();
        if(I<Legs)
        {
            if(!Name.Equals(Keys[I],ESearchCase::IgnoreCase))return false;
        }
        else if(I<Line)
        {
            const TCHAR* Prefixes[]={TEXT("LH"),TEXT("LF"),TEXT("RH"),TEXT("RF")};
            if(Name!=FString::Printf(TEXT("%s%d"),Prefixes[(I-Legs)/5],(I-Legs)%5))return false;
        }
        else if(Name!=FString::Printf(TEXT("Line%02d"),I-Line))return false;
    }
    return true;
}
}

bool FFishPack::Bind(const TArray<TObjectPtr<USkeletalMesh>>& Models,bool bRiding)
{
    if(Body.IsValid())Body->DestroyComponent();
    *this=FFishPack{};
    for(const auto& Model:Models)
    {
        if(!Model||!Model->GetName().StartsWith(bRiding?TEXT("P_FH_RidingDonkey_"):TEXT("P_FH_PackDonkey_")))continue;
        const FReferenceSkeleton& Bones=Model->GetRefSkeleton();
        if(!RegiaPack::ValidRig(Bones))
        {
            UE_LOG(LogTemp,Error,TEXT("REGIA incompatible pack animal skeleton"));
            return false;
        }
        for(int32 I=0;I<RegiaPack::Points;++I)
            Motion.Bind[I]=RegiaPack::Vector(Bones.GetRefBonePose()[I].GetTranslation());
        Asset=Model.Get();
        return true;
    }
    return false;
}

bool FFishPack::BindHorse(USkeletalMesh* Horse)
{
    if(!Horse||!Horse->GetName().StartsWith(TEXT("P_GT_RidingHorse_")))return false;
    const FReferenceSkeleton& Bones=Horse->GetRefSkeleton();
    if(!RegiaPack::ValidRig(Bones))return false;
    if(Body.IsValid())Body->DestroyComponent();
    *this=FFishPack{};
    Asset=Horse;
    Motion.bHorse=true;
    for(int32 I=0;I<RegiaPack::Points;++I)
        Motion.Bind[I]=RegiaPack::Vector(Bones.GetRefBonePose()[I].GetTranslation());
    return true;
}

void FFishPack::Tick(AActor& Owner,const FVector& DriverFeet,float DriverYaw,float DriverScale,
                     const FVector& PackFeet,float PackYaw,bool bLoaded,bool bVisible,
                     float Dt,float RangeCm,const RegiaPack::Riding* Tack)
{
    if(!Asset.IsValid())return;
    UPoseableMeshComponent* Mesh=Body.Get();
    if(!bVisible)
    {
        if(Mesh&&bShowing)Mesh->SetVisibility(false);
        bShowing=false;
        Motion.bReady=false;
        Pending=0.f;
        return;
    }
    const FRotator Facing(0.,PackYaw-90.,0.);
    if(!Mesh)
    {
        Mesh=NewObject<UPoseableMeshComponent>(&Owner);
        Mesh->SetupAttachment(Owner.GetRootComponent());
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCastShadow(true);
        Mesh->SetBoundsScale(1.65f);
        Mesh->SetWorldTransform(FTransform(Facing,PackFeet,FVector::OneVector));
        Mesh->SetSkinnedAssetAndUpdate(Asset.Get());
        Mesh->RegisterComponent();
        Mesh->SetComponentTickEnabled(false);
        Body=Mesh;
        bShowing=false;
        bShadows=true;
        Level=INDEX_NONE;
    }
    Mesh->SetWorldLocationAndRotation(PackFeet,Facing);
    if(!bShowing)Mesh->SetVisibility(true);
    const bool bWantShadow=RangeCm<4000.f;
    if(bShadows!=bWantShadow)
    {
        Mesh->SetCastShadow(bWantShadow);
        bShadows=bWantShadow;
    }
    // Translate every frame, but throttle the four contacts and bone refresh
    // beyond close inspection. Entering view and changing cargo are immediate.
    const int32 Wanted=RangeCm<800.f?0:RangeCm<1600.f?1:RangeCm<3200.f?2:3;
    constexpr float Periods[]={0.f,1.f/30.f,1.f/18.f,1.f/10.f};
    Pending+=FMath::Max(0.f,Dt);
    if(bShowing&&bLoaded==bFull&&Level==Wanted&&Pending+1.e-5f<Periods[Wanted])return;
    bShowing=true;
    bFull=bLoaded;
    if(Level!=Wanted)
    {
        Level=Wanted;
        Mesh->SetForcedLOD(Level+1);
    }
    Mesh->UpdateLODStatus();
    if(Mesh->BoneSpaceTransforms.Num()!=RegiaPack::Points)return;
    Motion.Trot=Tack?Tack->Trot:0.;
    Motion.Canter=Tack?Tack->Canter:0.;
    const FVector Hand=Tack?
        PackFeet+Facing.RotateVector(FVector(29.+Tack->TurnInput*48.,202.,112.)):
        DriverFeet+FRotator(0.,DriverYaw-90.,0.).RotateVector(
        FVector(29.3,4.5,102.1)*DriverScale);
    UWorld* World=Owner.GetWorld();
    const FCollisionObjectQueryParams Static(ECC_WorldStatic);
    const FCollisionQueryParams Trace(SCENE_QUERY_STAT(FishPackGround),false,&Owner);
    auto Ground=[&](RegiaPack::V At)
    {
        const FVector P=RegiaPack::WorldVector(At);
        FHitResult Hit;
        if(World&&World->LineTraceSingleByObjectType(Hit,P+FVector(0,0,38.),P-FVector(0,0,38.),Static,Trace)
           &&Hit.ImpactNormal.Z>.9&&FMath::Abs(Hit.ImpactPoint.Z-P.Z)<28.)
            return RegiaPack::Contact{RegiaPack::Vector(Hit.ImpactPoint),RegiaPack::Vector(Hit.ImpactNormal)};
        return RegiaPack::Contact{At,RegiaPack::Up};
    };
    Motion.Solve({RegiaPack::Vector(PackFeet),FMath::DegreesToRadians(Facing.Yaw)},
                 RegiaPack::Vector(Hand),bLoaded,Pending,Ground);
    if(Tack)Tack->Reins(Motion);
    Pending=0.f;
    for(int32 I=0;I<RegiaPack::Points;++I)
    {
        const auto& J=Motion.Pose[I];
        const auto& Q=J.Rotation;
        Mesh->BoneSpaceTransforms[I]=FTransform(FQuat(Q.Axis.X,Q.Axis.Y,Q.Axis.Z,Q.W),
            RegiaPack::WorldVector(J.P),FVector(J.Scale));
    }
    Mesh->RefreshBoneTransforms();
}

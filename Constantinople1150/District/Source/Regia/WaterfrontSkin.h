#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "WaterfrontSkin.generated.h"

class UChildActorComponent;
class UPoseableMeshComponent;
class USkeletalMeshComponent;

// The visitor's pose remains the source of gameplay sockets, cloth and
// equipment. This optional skin renders a different, named joint hierarchy.
UCLASS(Transient)
class UWaterfrontSkin final : public USceneComponent
{
    GENERATED_BODY()

public:
    static UWaterfrontSkin* Find(const UPoseableMeshComponent& Original);
    static void Fit(UPoseableMeshComponent& Original,float Walking=0.f,bool bFreeHand=false);
    static void Show(UPoseableMeshComponent& Original,bool Visible);
    static bool StudioLighting(UPoseableMeshComponent& Original,double Seconds=0.);
    static void Release(UPoseableMeshComponent& Original);
    void SetPigment(const FLinearColor& Colour);
    void SetOutline(bool Enabled);

private:
    UPROPERTY(Transient) TObjectPtr<UChildActorComponent> Slot;
    UPROPERTY(Transient) TObjectPtr<UPoseableMeshComponent> Driver;
    UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> Model;
    TArray<int32> SourceJoint;
    TArray<FQuat> SourceRefInverse;
    TArray<FQuat> TargetRef;
    TArray<FTransform> Components;
    int32 Neck=INDEX_NONE;
    bool VisibleNow=false;
    bool bHasHem=false;
    int32 RunFrame=-1;
    bool Install(UPoseableMeshComponent& Original,UClass* Asset);
    void Pose(const UPoseableMeshComponent& Original,float Walking,bool bFreeHand);
    void SetBlink(double Seconds);
    void SetShown(bool bShow);
    void RemoveParts();
};

#pragma once
#include "CoreMinimal.h"
#include "FishPackMotion.h"

class AActor;
class UPoseableMeshComponent;
class USkeletalMesh;

// Owned by APassers. Models and the owner's registered components keep
// the UObject references alive. On a city without the route this is inert.
struct FFishPack
{
    bool Bind(const TArray<TObjectPtr<USkeletalMesh>>& Models);
    void Tick(AActor& Owner,const FVector& DriverFeet,float DriverYaw,float DriverScale,
              const FVector& PackFeet,float PackYaw,bool bLoaded,bool bVisible,
              float Dt,float RangeCm=0.f);

private:
    TWeakObjectPtr<USkeletalMesh> Asset;
    TWeakObjectPtr<UPoseableMeshComponent> Body;
    RegiaPack::Motion Motion;
    float Pending=0.f;
    int32 Level=INDEX_NONE;
    bool bShowing=false,bFull=false,bShadows=true;
};

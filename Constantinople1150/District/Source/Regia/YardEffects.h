#pragma once
#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"

class APassers;
class UProceduralMeshComponent;
class UPointLightComponent;
struct FYard;

// Retain the mesh sections across frames and fill the active spans. No
// transient actors, dynamic shadows or collision cooking in the combat loop.
struct FYardEffects
{
    void Update(APassers& Cast,const FYard& Game,float Dt);
    void Release();
    TArray<TWeakObjectPtr<UProceduralMeshComponent>> Parts;
    TArray<TWeakObjectPtr<UPointLightComponent>> Lights;
    FName LastPage;
    int32 AtSite=-1;
};

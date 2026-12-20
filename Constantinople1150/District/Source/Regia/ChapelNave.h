#pragma once

#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"

class AActor;
class UPointLightComponent;
class UProceduralMeshComponent;

// Saint Thekla is an imagined parish church. The encounter owns movement,
// camera limits and the threshold crossing. All dimensions here are cm.
struct FChapelNave
{
    bool Begin(AActor& Owner,const FVector& Centre);
    void Advance(float Seconds,int32 Phase);
    void Release();
    bool Ready() const;

private:
    TWeakObjectPtr<UProceduralMeshComponent> Fabric;
    TArray<TWeakObjectPtr<UPointLightComponent>> Lights;
};

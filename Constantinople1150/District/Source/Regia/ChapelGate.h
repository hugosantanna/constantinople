#pragma once

#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"

class AActor;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class UProceduralMeshComponent;

// The front sill is the encounter anchor. The lane handles the threshold
// and the transfer to the independently staged playable nave.
struct FChapelGate
{
    bool Begin(AActor& Owner,const FVector& Foot);
    void Tick(float Dt,float Dusk,bool Cured);
    void Release();

private:
    TWeakObjectPtr<UProceduralMeshComponent> Fabric;
    TWeakObjectPtr<UMaterialInstanceDynamic> Windows;
    TWeakObjectPtr<UPointLightComponent> Lanterns[2];
    float Clock=0.f,Warmth=0.f;
};

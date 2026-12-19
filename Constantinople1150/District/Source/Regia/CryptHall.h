#pragma once

#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"

class AActor;
class UPointLightComponent;
class UProceduralMeshComponent;

// Saint Thekla in the Upper Lykos Valley. The chapter controller owns
// walking bounds, camera clearance, evidence and transitions. Units are cm.
struct FCryptHall
{
    bool Begin(AActor& Owner,const FVector& Centre);
    void Advance(float Seconds,int32 Phase);
    void Release();
    bool Ready() const;

private:
    enum class EPool : uint8 { Oil, Seal, Bell, Apse, Bounce };
    struct FLamp
    {
        TWeakObjectPtr<UPointLightComponent> Light;
        float Power;
        EPool Pool;
    };
    TWeakObjectPtr<UProceduralMeshComponent> Hall;
    TArray<FLamp> Lamps;
    int32 LastPhase=INDEX_NONE;
    float ChangedAt=0.f;
};

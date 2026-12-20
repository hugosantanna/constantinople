#pragma once
#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"

class AActor;
class UProceduralMeshComponent;

// Optional scenery for the crypt. The chapter owns the interaction radii,
// clock and save state. Centre is the floor origin, in world centimetres.
struct FCryptEvidence
{
    bool Begin(AActor& Owner,const FVector& Centre);
    void Advance(float Seconds,int32 Phase,int32 Rescued);
    void Release();
    static bool Verify(FString& Report);

private:
    // Tags 0..2, seal, bell, then the corresponding three covered biers.
    TWeakObjectPtr<UProceduralMeshComponent> Parts[8];
};

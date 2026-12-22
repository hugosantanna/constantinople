#pragma once
#include "CoreMinimal.h"

namespace DaphneTrail
{
    enum class EStop : uint8 {Stair,Workshop,Winch,Watchers,Rack,Coffer};

    // World floor positions in cm. Target leads to the next bend or
    // landing. Metres measures the remaining walk via the open passages.
    FVector Point(EStop Stop);
    struct FStep
    {
        FVector Target=FVector::ZeroVector;
        int32 Metres=0;
        bool Arrived=false;
        bool Visible=false;
    };
    FStep Guide(const FVector& Feet,EStop Target);

    struct FLine {FVector A,B;};
    struct FPlan
    {
        TArray<FLine> Passages;
        TArray<FLine> Route;
    };
    // Both sets of lines use world cm. Off trail both are cleared.
    // At the destination the map remains available with an empty route.
    bool Plan(const FVector& Feet,EStop Target,FPlan& Out);
    bool Verify(FString& Reason);
}

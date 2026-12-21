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
    bool Verify(FString& Reason);
}

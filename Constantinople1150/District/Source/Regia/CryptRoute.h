#pragma once
#include "CoreMinimal.h"

namespace CryptRoute
{
    struct FStep
    {
        FVector Target=FVector::ZeroVector;
        int32 Metres=0;
        FString Hint;
        bool Nearby=false;
    };

    // Feet, the next steering target and the chest are world floor positions
    // in cm. Hide the guide when outside the surveyed walk (Nearby=false).
    FStep Guide(FVector Feet,bool PT);
    FVector Chest();
    bool Verify(FString& Report);
}

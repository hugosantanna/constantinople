#pragma once

#include "CoreMinimal.h"

class ADistrictMode;

// One live objective for the street, map and compass. Stop indexes the
// existing city map. A book, training menu or church visit has no city pin.
// A spatial target is in world centimetres, above the person or clue.
struct FStoryGoal
{
    FString Title,Action,Hint;
    int32 Stop=INDEX_NONE;
    bool Side=false;
    bool Available=false;
    bool Return=false;
    FVector Target=FVector::ZeroVector;
    bool Spatial=false;
    bool Person=false;
};

namespace StoryGuide
{
    FStoryGoal Resolve(const ADistrictMode& Mode);
}

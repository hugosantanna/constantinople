#pragma once
#include "CoreMinimal.h"

class ADistrictMode;

namespace ShowroomWalk
{
    // One unsaved 30 Hz playback, with sample points every 12 frames.
    constexpr int32 Frames=420;
    void Rehearse(ADistrictMode& Mode);
}

#pragma once

#include "CoreMinimal.h"

class URegiaAcoustics;

namespace DaphneSound
{
    enum class ECue : uint8 { Engage, Lift, Lower, Overload, Balanced, Choose, Retreat, Return };

    // Call once per accepted change. Pass the mechanism or landing in
    // world centimetres and the moving weight (2..7) before Toggle resets
    // the selection. Balanced or Overload replaces the ordinary lever cue.
    void Play(URegiaAcoustics* Sound,const FVector& Position,ECue Cue,int32 Weight=0);
}

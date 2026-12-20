#pragma once
#include "CoreMinimal.h"

class ADistrictMode;
class AVisitor;
class APlayerController;

namespace LoadoutWalk
{
    // TestLoadout runs at 30 Hz. Catalogue frames are shared by steps 6 and 12.
    constexpr int32 Frames=768;
    void Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC);
}

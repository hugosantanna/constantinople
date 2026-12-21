#pragma once
#include "CoreMinimal.h"

class ADistrictMode;
class AVisitor;
class APlayerController;

namespace InterfaceWalk
{
    // TestInterface, 30 Hz after the standard 120-frame warm-up. Every
    // labelled screen lands on both the 6- and 12-frame capture grids.
    constexpr int32 Frames=924;
    bool VerifyFieldControls(FString& Notes);
    void Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC);
    void RunSteps(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC);
}

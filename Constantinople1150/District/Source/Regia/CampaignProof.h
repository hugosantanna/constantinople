#pragma once

#include "CoreMinimal.h"

class ADistrictMode;
class AVisitor;
class APlayerController;

namespace RegiaCampaign
{
    // FilmFrame is the world clock for the whole journey. The port and
    // church audio stems each have their own zero-based sample clock.
    constexpr int32 PortFrames=300;
    constexpr int32 Verdict=1680;
    constexpr int32 ChapterStart=1800;
    constexpr int32 Frames=ChapterStart+3600;
    constexpr int32 HillFrames=1890;

    void Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC);
    void FilmAudio(ADistrictMode& Mode);
}

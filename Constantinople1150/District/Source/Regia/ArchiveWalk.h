#pragma once
#include "CoreMinimal.h"

class ADistrictMode;
class AVisitor;
class APlayerController;

namespace ArchiveWalk
{
    // TestArchive is a presentation check. Its starting records and injury
    // are isolated fixtures. TestCampaign owns continuous play from arrival.
    constexpr int32 Frames=1200;
    void Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC);
}

#pragma once
#include "CoreMinimal.h"

struct FCryptRoom;

namespace CryptThreats
{
    // Preview and live encounter use the same room seed, independent of loot.
    FString Title(const FCryptRoom& Room,bool PT);
    bool Verify(FString& Report);
}

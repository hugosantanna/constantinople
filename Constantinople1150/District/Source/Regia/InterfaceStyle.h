#pragma once
#include "CoreMinimal.h"

namespace RegiaInterface
{
    bool ApplyStyle(const FString& Text);
    // False for the unchanged Regia reference, including explicitly supplied defaults.
    bool Styled();
    bool ReadSamples(const FString& Text,int32 Length,TSet<int32>& Frames);
}

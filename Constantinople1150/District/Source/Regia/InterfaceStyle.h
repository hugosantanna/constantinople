#pragma once
#include "CoreMinimal.h"

namespace RegiaInterface
{
    bool ApplyStyle(const FString& Text);
    bool ReadSamples(const FString& Text,int32 Length,TSet<int32>& Frames);
}

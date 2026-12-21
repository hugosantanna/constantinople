#pragma once
#include "CoreMinimal.h"

namespace RegiaInterface
{
    bool ApplyStyle(const FString& Text);
    // False for the unchanged Regia reference, including explicitly supplied defaults.
    bool Styled();
    // Explicit opt-in. The original wire and other colour studies retain the
    // original layout, including when the same profile launches again.
    bool FolioActive();
    bool RequestedStyle(FString& Wire);
    const TCHAR* FolioStyle();
    bool ReadSamples(const FString& Text,int32 Length,TSet<int32>& Frames);
}

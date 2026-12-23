#pragma once
#include "CoreMinimal.h"

namespace RegiaInterface
{
    bool ApplyStyle(const FString& Text);
    // False for the unchanged Regia reference, including explicitly supplied defaults.
    bool Styled();
    // Polished Iron is the game default. Explicit palette and layout
    // selections are local to this process and share the same saves.
    bool FolioActive();
    bool IronActive();
    // Development study for the Bronze Yard. Other screens use Iron.
    bool WardrobeActive();
    const TCHAR* WardrobeStyle();
    const TCHAR* IronStyle();
    bool IronPolishActive();
    const TCHAR* IronPolishStyle();
    bool RequestedStyle(FString& Wire);
    const TCHAR* FolioStyle();
    bool ReadSamples(const FString& Text,int32 Length,TSet<int32>& Frames);
}

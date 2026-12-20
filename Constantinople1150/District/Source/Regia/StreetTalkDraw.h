#pragma once

#include "CoreMinimal.h"

class AHUD;
class UCanvas;

// Dialogue owns focus and advances the exchange. The view never changes
// the speaker, input mode or quest state, even during a pointer hit test.
struct FStreetTalkView
{
    FString Speaker,Role,Line;
    TArray<FString> Choices;
    int32 Focus=0;
    bool PT=false,Pad=false;
    bool Quest=false;

    void Draw(AHUD& H,UCanvas& C)const;
    // Viewport pixels. Zero-based reply index, or INDEX_NONE off a reply.
    int32 ChoiceAt(float X,float Y,int32 W,int32 H)const;
};

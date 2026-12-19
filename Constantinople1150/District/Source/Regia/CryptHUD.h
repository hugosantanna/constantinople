#pragma once

#include "CoreMinimal.h"

class AHUD;
class UCanvas;
struct FChapterState;

// Read-only view of the chapter. The controller owns the conversation,
// including the distinction between choosing an answer and confirming it.
struct FCryptHUD
{
    bool CanUse=true,Outside=false,Retry=false;

    void Draw(AHUD& HUD,UCanvas& Canvas,const FChapterState& State,bool PT,bool Pad,
              bool Talk,int32 Focus,int32 Kills,int32 Total,const FString& Prompt);

    // Viewport pixels. 0 advances, confirms or retries. 1 and 2 focus a choice.
    // The world prompt belongs to the player's interact action.
    int32 Hit(float X,float Y)const;

private:
    struct FButton
    {
        float X,Y,W,H;
        int32 Id;
    };
    TArray<FButton,TInlineAllocator<3>> Buttons;
};

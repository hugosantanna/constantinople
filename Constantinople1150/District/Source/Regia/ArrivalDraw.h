#pragma once

#include "CoreMinimal.h"

class AHUD;
class UCanvas;
struct FYard;

enum class EArrivalStep : uint8 { Voyage, Question, Choose, Welcome };

// The game owns the voyage and selection. This view reads the live preview
// and records only the button bounds from its most recent draw.
struct FArrivalDraw
{
    static const TArray<FName>& Builds();
    void Draw(AHUD& HUD,UCanvas& Canvas,const FYard& Game,EArrivalStep Stage,int32 Index,
              float SecondsInStage,float MouseX,float MouseY,bool Existing=false);

    // -1 empty, 0..5 identities, 6 continue, 7 back, 8 skip, 9/10 rotate,
    // 11 keep current equipment on a replay. Mouse positions are pixels.
    int32 Hit(float ScreenX,float ScreenY)const;

private:
    struct FButton
    {
        float X,Y,W,H;
        int32 Index;
    };
    TArray<FButton> Buttons;
};

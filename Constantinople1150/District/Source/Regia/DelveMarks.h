#pragma once
#include "CoreMinimal.h"

class AHUD;
class UCanvas;
struct FDelveView;

namespace DelveMarks
{
    // Screen-space base and previous projected position in Canvas design
    // units. A mark can follow a hit without racing after a fast camera.
    struct FHistory
    {
        struct FLane {int32 Serial;float Born,X,Y,Last,AnchorX,AnchorY;bool Edge;};
        TArray<FLane,TInlineAllocator<16>> Lanes;
        FIntPoint Size=FIntPoint::ZeroValue;
        float Clock=-1.f;
        // Only rendered rehearsals set a frame. Keep these observations
        // next to the rig trace, out of interactive play and player saves.
        int32 Frame=INDEX_NONE;
        FString Rows;
    };
    void Draw(AHUD& Hud,UCanvas& C,const FDelveView& V,FHistory& History);
    bool Verify(FString& Report);
}

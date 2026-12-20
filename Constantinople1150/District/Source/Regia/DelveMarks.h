#pragma once
#include "CoreMinimal.h"

class AHUD;
class UCanvas;
struct FDelveView;

namespace DelveMarks
{
    // View-local displacements in Canvas design units. A mark belongs
    // to a single impact and moves with its projected point of contact.
    struct FHistory
    {
        struct FLane {int32 Serial;float Born,X,Y;};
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

#pragma once

#include "YardCollection.h"

class APlayerController;
struct FYard;

// A separate camera and local item index keep the fitted trial and any
// paused match untouched. The proof camera uses the same item instances.
struct FYardShowcase
{
    FYardCollection Collection;
    float Yaw=0.f,Tilt=0.f,Zoom=1.f,LastX=-1.f,LastY=-1.f;
    bool AutoTurn=false;
    int32 Index=0,Hover=INDEX_NONE;
    bool ButtonHeld=false;
    // The offscreen input walk supplies viewport pixels when there is no OS cursor.
    FVector2D WalkPointer{-1.,-1.},LastPointer{-1.,-1.};
    void Start(FName Item);
    bool Tick(FYard& Game,APlayerController& PC,float Dt);
    bool Place(FYard& Game,APlayerController& PC);
    void Record(FYard& Game,APlayerController& PC,int32 Frame,FString& Log);
    void ResetView();
};

#pragma once

#include "CoreMinimal.h"

class UWorld;
struct FCryptMix;

// Updated after the chapter simulation. Cue is an edge, for one Tick.
// Action, Pan and Distance describe the nearest active enemy.
struct FCryptAudioState
{
    int32 Step=1;
    FName Action,Cue;
    float Seconds=0.f,Pan=0.f,Distance=0.f; // Pan -1..1, Distance in cm.
    bool Underground=false,Dialogue=false,Revealed=false;
};

struct FCryptSound
{
    static constexpr int32 Rate=48000;
    bool Tick(UWorld* World,const FCryptAudioState& Scene,bool Enabled=true,
              int32 Frame=INDEX_NONE,int32 Frames=0,const FString& Folder=FString());
    void Release();
    static bool Verify(FString& Report);

private:
    TSharedPtr<FCryptMix> Mix;
};

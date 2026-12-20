#pragma once

#include "CoreMinimal.h"

class UWorld;
enum class EArrivalStep : uint8;
struct FArrivalMix;

// One per arrival. Tick after updating the voyage and the selected identity.
// Film mode accepts a null world and exactly one call per 30 Hz source frame,
// including frames on which no screenshot is requested.
struct FArrivalSound
{
    static constexpr int32 Rate=48000;
    bool Tick(UWorld* World,EArrivalStep Step,float SecondsInStage,int32 Index,bool Enabled=true,
              int32 Frame=INDEX_NONE,int32 Frames=0,const FString& Folder=FString());
    void Release();
    static bool Verify(FString& Report);

private:
    TSharedPtr<FArrivalMix> Mix;
};

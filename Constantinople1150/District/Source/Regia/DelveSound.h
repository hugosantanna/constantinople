#pragma once

#include "CoreMinimal.h"

class UWorld;
struct FYard;
struct FDelveView;
struct FDelveSoundState;

// One per vault run. Update after simulation and camera, before the
// optional Yard audio capture. The adapter owns no second audio device.
struct FDelveSound
{
    void Update(UWorld* World,FYard& Game,const FDelveView& V,float Dt);
    void Release();
    static bool Verify(FString& Report);

private:
    TSharedPtr<FDelveSoundState> State;
};

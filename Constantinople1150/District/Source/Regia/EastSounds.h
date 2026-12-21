#pragma once

#include "CoreMinimal.h"
#include "Templates/Function.h"

class UAudioComponent;
class URegiaAcoustics;

// Local dressing for the First Hill walk. The owner's sound map keeps the
// cooked waves alive. Instances auto-destroy after their tails or fade-out.
struct FEastSounds
{
    int32 Open(TFunctionRef<void(const FString&)> Read);
    int32 Listen(URegiaAcoustics& Audio,const FVector& Metres,float Mix,bool Blocked);
    static void SetGate(URegiaAcoustics& Audio,float Fraction);

private:
    struct FBed
    {
        TWeakObjectPtr<UAudioComponent> Voice;
        float Level=0.f,Retry=0.f;
    };
    TArray<FBed> Beds;
    TArray<float> Due;
    TWeakObjectPtr<UAudioComponent> Accent;
    FName LastCue;
    FRandomStream Dice{1150405};
    FVector LastProbe=FVector::ZeroVector;
    float Gate=0.f,Exposure=1.f,ProbeAfter=0.f,NextAccent=0.f,AccentLevel=0.f;
    bool bInRange=false,bCovered=false;
};

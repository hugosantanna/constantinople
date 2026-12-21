#pragma once
#include "CoreMinimal.h"

struct FYardFighter;

// A short history of the live equipped mesh. Absolute centimetres, combat
// clock. No pose sample influences the hit resolver or the headless player.
struct FDelveTrail
{
    struct FSample
    {
        FVector Tip,Axis;
        float At;
    };
    TArray<FSample,TInlineAllocator<24>> Points;
    FName Weapon;
    bool Heavy=false;
    float Start=-1.f,Life=.108f;

    void Sample(const FYardFighter& H,float Clock,FVector Centre,FVector Root,FVector Tip,int32 Layout=0);
    static bool Verify(FString& Report);
};

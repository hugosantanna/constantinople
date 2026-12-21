#pragma once
#include "CoreMinimal.h"

// Flat room, world centimetres. Radius is the moving body's clearance.
namespace DelveGround
{
    FVector Constrain(FVector Centre,FVector At,float Radius,int32 Layout=0);
    FVector Move(FVector Centre,FVector At,FVector Delta,float Radius,int32 Layout=0);
    bool Clear(FVector Centre,FVector Start,FVector End,float Radius=0.f,int32 Layout=0);

    // Planar segment contacts. First impact in [0,1], or 2 for no hit.
    // For BodyTime pass the combined projectile and target radius.
    float WallTime(FVector Centre,FVector Start,FVector End,float Radius=0.f,int32 Layout=0);
    float BodyTime(FVector Start,FVector End,FVector Body,float Radius);

    // Unit direction toward the constrained goal. Cap the final step to its distance.
    FVector Steer(FVector Centre,FVector Start,FVector Goal,float Radius,int32 Layout=0);
    bool Verify(FString& Report);
}

#pragma once

#include "CoreMinimal.h"

struct FReferenceSkeleton;

// Per visible walker. The rig, paths, step clock and capsule stay authoritative.
struct FStreetMotion
{
    void Bind(const FReferenceSkeleton& Bones,const TArray<FTransform3f>& Idle,float Seed);
    void Pose(TArray<FTransform>& Local,const FTransform& Carrier,float Now,float Heading,
              float Phase,float Walk,float Run,float Weight,float Look=0.f,float Pitch=0.f);
    bool Ready()const{return Bound;}
    void Reset(){Stamp=-1.f;}

private:
    struct FSupport
    {
        FVector2D Spot=FVector2D::ZeroVector;
        float RestZ=0.f;
        bool Planted=false;
    } Sole[2];
    FVector Previous=FVector::ZeroVector;
    float Stamp=-1.f,Facing=0.f,Speed=0.f,Turn=0.f,Drive=0.f,Glance=0.f,Tilt=0.f;
    float Offset=0.f,Accent=0.f;
    bool Bound=false;
};

#pragma once
#include "CoreMinimal.h"

struct FCritterPose;

// Visual history for a single upright creature. Local centimetres are
// converted to the paving only for the duration of a supporting step.
struct FUndeadMotion
{
    struct FPlant
    {
        FVector At=FVector::ZeroVector;
        double Yaw=0.;
        bool Held=false;
    };
    FPlant Boots[2];
    FPlant Starting;
    FVector Root=FVector::ZeroVector,Direction=FVector::ZeroVector;
    double Heading=0.,FetchAt=-1.,LiftAt=0.,Time=0.,Response=0.;
    int32 Lifting=INDEX_NONE;
    bool Repeat=false,Stationary=false;
    // Shorten both the step and its duration while sidestepping. This
    // keeps the support velocity without crossing the two leg chains.
    static double Cycle(double Step,double Strafe){return Step*(1.-.34*Strafe*Strafe);}
    void Begin(FCritterPose& P,FVector At,double Yaw,double Step,double& Gait,bool Cut);
    void Plant(bool Right,double Lift,double Fall,FVector& Ankle,double& Yaw);
};

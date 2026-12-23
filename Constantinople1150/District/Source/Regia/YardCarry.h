#pragma once
#include "CoreMinimal.h"

// Native Wayfarer tracks. Time in seconds, coordinates in centimetres,
// angles in degrees. The two hands share one rigid shaft. A second roll
// controls the trailing palm without twisting the weapon.
namespace YardMotion
{
struct FStroke
{
    double T;
    FVector Grip;
    double Bearing,Pitch,Roll,Swivel,RearRoll,RearSwivel,Yaw,Lean;
    FVector Hips;
};

struct FUpperBody
{
    FStroke Stroke{};
    double Tilt=0.,Pivot=0.,Brace=0.,Shoulder=0.,Spread=0.,Blow=0.;
};

// The withdrawing weapon and torso belong to this particular resident.
// The live shield, target, collision and travel are always independent.
struct FWithdrawal
{
    FUpperBody Last,From;
    FStroke Predicted{};
    FVector Root=FVector::ZeroVector;
    FName Weapon,Kind;
    double Clock=-1.,Facing=0.,Original=0.,Started=0.,Length=0.,Progress=0.;
    double ShortGrip=0.,HaftTravel=0.;
    bool Cutting=false,Pickup=false,TrackingShield=false,Prepared=false,WatchGuard=false;
};
}

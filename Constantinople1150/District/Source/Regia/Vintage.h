#pragma once
#include "CoreMinimal.h"

class ADistrictMode;
class AVisitor;
class AActor;

// A fixed fulcrum, rotating screw, follower, spout and collection vessel.
// Their pivot positions come directly from the five tagged scene actors.
struct FVintner
{
    bool Init(ADistrictMode& Mode);
    void Tick(ADistrictMode& Mode,const AVisitor& Visitor,float Dt);
    bool Action(const ADistrictMode& Mode,const AVisitor& Visitor);
    FString Hint(const ADistrictMode& Mode,const AVisitor& Visitor)const;
    bool CheckCycle();

private:
    enum EPart : uint8 {Screw,Beam,Platen,Flow,Bowl,Parts};
    TWeakObjectPtr<AActor> Mounted[Parts];
    FTransform Rest[Parts];
    double Arm=0.,ShortArm=0.,Thread=0.;
    float Clock=0.f;
    bool bWorking=false,bWaiting=false,bFull=false;
    bool CanReach(const ADistrictMode& Mode,const AVisitor& Visitor)const;
    bool Clear(const AVisitor& Visitor)const;
    void Pose(float Time);
};

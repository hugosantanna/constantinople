#pragma once
#include "CoreMinimal.h"

class AActor;
class ADistrictMode;
class APassers;
class AVisitor;

// A footboard and handwheel share the same gate. The gardener's actual
// position controls the board. There is no separate timer for the route.
struct FEastWater
{
    bool Init(ADistrictMode& Mode);
    void Tick(ADistrictMode& Mode,const AVisitor& Visitor,float Dt);
    bool Action(ADistrictMode& Mode,const AVisitor& Visitor);
    bool Review(ADistrictMode& Mode,const AVisitor& Visitor,int32 Stop);
    FString Hint(const ADistrictMode& Mode,const AVisitor& Visitor)const;

private:
    enum EPart : uint8 {Blade,Spindle,Board,Feed,Branches,Spills,Rills,Glints,Parts};
    TWeakObjectPtr<AActor> Mounted[Parts];
    FTransform Rest[Parts];
    TWeakObjectPtr<APassers> Roster;
    int32 Gardener=INDEX_NONE;
    bool bCalling=false,bReleased=false,bAtBoard=false;
    float Manual=0.f,Opening=0.f,Reach=0.f,Pour=0.f,Wet=0.f,Phase=0.f;
    float BranchLength=0.f,BedLength=0.f;
    bool CanReach(const ADistrictMode& Mode,const AVisitor& Visitor)const;
    bool BoardPressed(APassers* Crowd);
    void Call(ADistrictMode& Mode,bool Open);
    void Pose(bool Turning);
};

#pragma once
#include "CoreMinimal.h"

class ADistrictMode;
class AVisitor;
class APlayerController;
class AHUD;
class UCanvas;
class ULevelStreamingDynamic;
struct FWaypoint;

// The street remains the persistent world. Only the requested interior may
// occupy this slot. Nothing in the street map hard-references a room asset.
struct FHillInterior
{
    enum class EPhase : uint8 { Street,Loading,Inside,Leaving };
    enum class EUse : uint8 { None,Door,Exit,North,South,Carving };
    EPhase Phase=EPhase::Street;
    bool Below()const{return Phase==EPhase::Inside;}
    bool Busy()const{return Phase==EPhase::Loading||Phase==EPhase::Leaving;}
    bool AtDoor(const AVisitor& V)const{return Near(V)==EUse::Door;}
    bool AtExit(const AVisitor& V)const{return Near(V)==EUse::Exit;}
    bool AtCarving(const AVisitor& V)const{return Below()&&Near(V)==EUse::Carving;}
    bool Approach(ADistrictMode& M,AVisitor& V,APlayerController& PC);
    bool Tick(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt);
    bool Use(ADistrictMode& M,AVisitor& V,APlayerController& PC);
    bool Draw(ADistrictMode& M,AHUD& H,UCanvas& Canvas)const;
    bool Review(ADistrictMode& M,AVisitor& V,APlayerController& PC,const FWaypoint& W);
    bool Passed(const FString& Test)const;
    FString Report()const;
private:
    TWeakObjectPtr<ULevelStreamingDynamic> Room;
    struct FMechanism
    {
        TWeakObjectPtr<AActor> Actor;
        FQuat Rest=FQuat::Identity;
        int32 Side=0;
        bool Wheel=false;
    };
    TArray<FMechanism> Parts;
    FVector Threshold=FVector::ZeroVector,Safe=FVector::ZeroVector;
    double Started=0.;
    float Lift[2]={0.f,0.f},Notice=0.f,Slip=0.f,Description=0.f;
    int32 Visits=0,Releases=0,Recoveries=0,Mask=0;
    int8 StreetTorch=-1;
    bool Read=false,Error=false,PreserveReturn=false,CheckClock=false;
    EUse Near(const AVisitor& V)const;
    bool Begin(ADistrictMode& M,AVisitor& V);
    void Release();
    bool Ready(ADistrictMode& M,AVisitor& V,APlayerController& PC);
    bool Leave(ADistrictMode& M,AVisitor& V,APlayerController& PC);
    void Animate(ADistrictMode& M,float Dt);
};

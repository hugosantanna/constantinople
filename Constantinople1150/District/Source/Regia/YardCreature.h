#pragma once
#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"
#include "YardForgeTools.h"
#include "YardUndeadMotion.h"

class APassers;
struct FYardFighter;
class UPointLightComponent;
class UMaterialInstanceDynamic;

// An optional visual contact in the attacker's frame. Never feeds damage
// or range. Negative times approach a raised guard. Positive times release it.
struct FCritterStop
{
    FName Stroke;
    FVector At=FVector::ZeroVector;
    double Age=0.;
    bool Parried=false;

    double Weight()const
    {
        return Stroke.IsNone()?0.:FMath::SmoothStep(-.172,-.016,Age)*(1.-FMath::SmoothStep(.035,.216,Age));
    }
};

// Local horizontal load. Bend the spine about the hips in the line of
// the blow. Foot placement, attack clocks and world motion stay separate.
struct FCritterReaction
{
    float X=0.f,Y=0.f;
    FQuat Bend(const FQuat& Pose,double Degrees)const
    {
        const double Weight=FMath::Sqrt(double(X)*X+double(Y)*Y);
        if(Weight<1.e-6||Degrees==0.)return Pose;
        return FQuat(FVector(-Y/Weight,X/Weight,0.),FMath::DegreesToRadians(Degrees*Weight))*Pose;
    }
    FVector Shift(double Cm)const{return FVector(Cm*X,Cm*Y,0.);}
};

// All authoring in local centimetres. X forward, Y to the fighter's right,
// Z up. Feet at the origin. All rotations use Unreal coordinates.
struct FCritterPose
{
    FName Action="idle",Spell;  // idle, light, heavy, bash, cast, stagger, dodge
    double Time=0.,Dt=0.,Gap=0.,HP=1.; // seconds, target distance cm, health fraction
    double Speed=0.,Move=0.,Stride=0.,Forward=0.,Strafe=0.; // cm/s, 0..1, radians, signed -1..1
    double Progress=0.,Impact=.5; // 0..1 progress, contact fraction of full action
    float Duration=0.f; // live seconds, including speed modifiers
    double Draw=0.; // carry the last pull fraction through a bow release
    float Awaken=0.f; // seconds from a guardian's one nonlethal half-health transition, capped at one
    double Before=0.,After=0.; // Before reaches 1 at contact and stays. After 0 until contact, 1 at finish.
    double Guard=0.,Hit=0.,Down=0.; // smoothed guard 0..1, recent hit decays 1..0, death 0..1
    FCritterStop Stop;
    FCritterReaction Reaction;
    FName Leaving;
    double Carry=0.;
    bool Returning()const{return Stop.Parried&&Action=="stagger";}
    FName SwingKind()const{return Returning()?Stop.Stroke:Leaving.IsNone()?Action:Leaving;}
    double StrokeWeight()const{return Leaving.IsNone()?1.:Carry;}
};

// An outgoing pose survives a change of action for a fraction of a second.
// Only the rig reads it. Hit pause freezes the transition on the same clock.
struct FCritterTransition
{
    FCritterPose Last,From;
    bool Active=false;
    void Step(FCritterPose& P,bool WholeBody,bool Cut);
};

struct FYardCreature
{
    // Local transforms relative to feet, never world space. Stable unique names.
    // Build executes only the first time. The pose updates on every call.
    void Part(FName Name,const FTransform& Local,TFunctionRef<void(YardForge::FBench&)> Build);
    void Socket(FName Name,FVector Local);
    void FrostTint(bool Active);
    void Update(APassers& Cast,FName Which,const FYardFighter& Fighter,double Range,float Dt,TMap<FName,FVector>& Output,
        const FCritterStop& Stop=FCritterStop{},FCritterReaction Reaction={});
    void Release();
    int32 Count() const {return Pieces.Num();}
    const FCritterPose& Outgoing()const{return Transition.From;}
    FUndeadMotion Motion;
private:
    friend struct FYardModelStage;
    FCritterTransition Transition;
    TMap<FName,TWeakObjectPtr<UProceduralMeshComponent>> Pieces;
    TWeakObjectPtr<APassers> Owner;
    TWeakObjectPtr<UPointLightComponent> Fill;
    TMap<TWeakObjectPtr<UMaterialInstanceDynamic>,FLinearColor> WarmGlow;
    bool Iced=false;
    FName Species;
    FTransform Root=FTransform::Identity;
    TMap<FName,FVector>* Markers=nullptr;
    double Walk=0.,Gait=0.,Brace=0.,LastTime=-1.;
};

namespace YardCreatures
{
    void Ferryman(FYardCreature& C,const FCritterPose& P);
    void Sentinel(FYardCreature& C,const FCritterPose& P);
    void Gryphon(FYardCreature& C,const FCritterPose& P);
    void Basilisk(FYardCreature& C,const FCritterPose& P);
    void Archer(FYardCreature& C,const FCritterPose& P);
    void Hound(FYardCreature& C,const FCritterPose& P);
    void Keeper(FYardCreature& C,const FCritterPose& P);
    bool CheckKeeperGuard(FString& Report);
    void Lion(FYardCreature& C,const FCritterPose& P);
}

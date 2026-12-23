#pragma once
#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"
#include "DelveStride.h"
#include "YardCarry.h"

class APassers;
class UPoseableMeshComponent;
class UPointLightComponent;
class UMeshComponent;
class USkeletalMesh;
struct FRegiaRig;
struct FYard;
struct FYardFighter;
struct FYardReturnPose;
struct FYardCreature;

// Local to one body. The authored madder and its brocade remain the
// default, including every visit made without choosing an outfit.
struct FYardMantle
{
    void Fit(UPoseableMeshComponent& Body,FName Torso,FName Weapon);
    void Restore(UPoseableMeshComponent& Body);

private:
    TWeakObjectPtr<class UMaterialInterface> Original;
    TWeakObjectPtr<class UMaterialInstanceDynamic> Cloth;
    int32 Slot=INDEX_NONE;
    FLinearColor Dye=FLinearColor::White;
};

struct FYardPiece
{
    TWeakObjectPtr<UMeshComponent> Mesh;
    FName Id;
    float Draw=-1.f;
};

// Mutable animation filters live apart from render objects. The workbench
// borrows the same meshes and can restore a paused bout without allocating
// a second copy of either resident.
struct FYardMotionHistory
{
    FVector TravelAxis=FVector::ZeroVector;
    float TravelGait=-1.f,TravelCycle=0.f;
    FVector ToeHold[2]{FVector::ZeroVector,FVector::ZeroVector};
    bool Planted[2]{};
    float Gait=0.f,Walk=0.f,Run=0.f,Guard=0.f;
    double PreviousPhase=0.,PreviousTime=-1.,Stride=0.,CheckedGap=0.;
    FVector PreviousFooting=FVector::ZeroVector;
    FName PreviousStrike;
    YardMotion::FWithdrawal Withdrawal;
};

struct FYardFigure : FYardMotionHistory
{
    TWeakObjectPtr<UPoseableMeshComponent> Body;
    TWeakObjectPtr<UPointLightComponent> Fill;
    int32 Costume=INDEX_NONE;
    FYardMantle Mantle;
    bool TightCamera=false;
    float DisplayArm=0.f; // Menu-only shield clearance. Never feeds combat.
    bool VaultPlayer=false;
    FDelveStride Footwork;
    FVector StrikeSeat=FVector::ZeroVector;
    TOptional<FQuat> StrikeGuard;
    TMap<FName,FYardPiece> Pieces;
    TMap<FName,FVector> Sockets;
    FTransform Weapon=FTransform::Identity,Shield=FTransform::Identity;
    FTransform Left=FTransform::Identity,Right=FTransform::Identity;
    double Draw=0.;
    bool Nocked=false;
    double Gap=0.,GuardImpact=-1.,BladeImpact=-1.;
    FName OpposingShield,BindKind,OtherWeapon,OpposingCreature;
    double OpposingGuard=0.;
    bool HasGuard=false,Turned=false,Seek=false;
};

struct FYardArms
{
    void Update(APassers& Cast,const FYard& Game,float Dt,const FVector& StrikeSeat=FVector::ZeroVector,
                TOptional<FQuat> StrikeGuard={},int32 OnlySide=INDEX_NONE);
    void TraceResident(bool Visible);
    void Release();
    FVector Socket(int32 Side,FName Slot) const;
    void CheckLongsword(int32 Side,FString& Report,int32 StrikeFrame=INDEX_NONE) const;
    int32 CreatureParts() const;

private:
    friend struct FStreetKit;
    friend struct FYardModelStage;
    FYardFigure Figures[2];
    TWeakObjectPtr<APassers> Home;
    TSharedPtr<FYardReturnPose> ReturnPose;
    TSharedPtr<FYardCreature> Creature;
    bool Start(APassers& Cast,FYardFigure& Figure,const FYardFighter& Fighter);
    static void Pose(FYardFigure& Figure,const FYardFighter& Fighter,
                     USkeletalMesh& Model,const FRegiaRig& Rig,float Dt);
    static void Dress(APassers& Cast,FYardFigure& Figure,const FYardFighter& Fighter,bool WornOnly=false);
};

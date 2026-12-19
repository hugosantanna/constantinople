#pragma once
#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"

class APassers;
class UPoseableMeshComponent;
class UPointLightComponent;
class UProceduralMeshComponent;
class USkeletalMesh;
struct FRegiaRig;
struct FYard;
struct FYardFighter;

struct FYardPiece
{
    TWeakObjectPtr<UProceduralMeshComponent> Mesh;
    FName Id;
    float Draw=-1.f;
};

struct FYardFigure
{
    TWeakObjectPtr<UPoseableMeshComponent> Body;
    TWeakObjectPtr<UPointLightComponent> Fill;
    int32 Costume=INDEX_NONE;
    TMap<FName,FYardPiece> Pieces;
    TMap<FName,FVector> Sockets;
    FTransform Weapon=FTransform::Identity,Shield=FTransform::Identity;
    FTransform Left=FTransform::Identity,Right=FTransform::Identity;
    float Gait=0.f,Walk=0.f,Run=0.f,Guard=0.f,Wind=0.f;
    double Draw=0.;
    bool Nocked=false;
    double Gap=0.,GuardImpact=-1.,BladeImpact=-1.,CheckedGap=0.;
    FName OpposingShield,BindKind;
    bool HasGuard=false,Turned=false,Seek=false;
    FVector PreviousFooting=FVector::ZeroVector;
    FName PreviousStrike;
    double PreviousPhase=0.,PreviousTime=-1.,Stride=0.;
};

struct FYardArms
{
    void Update(APassers& Cast,const FYard& Game,float Dt);
    void Release();
    FVector Socket(int32 Side,FName Slot) const;

private:
    FYardFigure Figures[2];
    TWeakObjectPtr<APassers> Home;
    bool Start(APassers& Cast,FYardFigure& Figure,const FYardFighter& Fighter);
    static void Pose(FYardFigure& Figure,const FYardFighter& Fighter,
                     USkeletalMesh& Model,const FRegiaRig& Rig,float Dt);
    static void Dress(APassers& Cast,FYardFigure& Figure,const FYardFighter& Fighter);
};

#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Passers.generated.h"

class UPoseableMeshComponent;
class UCapsuleComponent;
class USkeletalMesh;
struct FRegiaTrack
{
    float Duration=0;
    int32 Keys=0;
    TArray<FTransform3f> Frames;
    FTransform3f At(float Phase,int32 Bones,int32 Index) const;
};
struct FRegiaRig
{
    float Stride=0;
    int32 Joints=0,Head=INDEX_NONE,Neck=INDEX_NONE;
    FRegiaTrack Idle,Talk,Walk;
};
struct FNeighbour
{
    TWeakObjectPtr<UPoseableMeshComponent> Body;
    TWeakObjectPtr<UCapsuleComponent> Space;
    FVector Base=FVector::ZeroVector;
    FVector Facing=FVector::ForwardVector;
    FVector Location=FVector::ZeroVector;
    FVector Last=FVector::ZeroVector;
    FVector Offset=FVector::ZeroVector;
    FVector Detour=FVector::ZeroVector;
    TArray<FVector> Course;
    TArray<float> Wait;
    TArray<float> Margins;
    int32 Costume=0,Next=0,Expression=0;
    uint8 WorkStation=0;
    float WorkStart=0.f;
    float Heading=0,Walk=0,Rest=0,WalkAlpha=0,Motion=1.f,Speed=0,Pause=0;
    float NextPose=0,Scale=1.f,Clearance=0,LookYaw=0,LookPitch=0,LookTime=0;
    float Halt=0,Release=0,BlockedTime=0;
    float Until=0,Stuck=0,MaxStuck=0,Progress=0;
    int32 Level=-1,Requested=-1;
    bool bVisible=false,bDay=false,bSolid=false;
};

/** A small ensemble for the streets. Mesh assets and poses are generated
 * in the editor. No external files are required by the running game. */
UCLASS()
class APassers : public AActor
{
    GENERATED_BODY()
public:
    APassers();
    UFUNCTION(BlueprintCallable, Category="Residents")
    int32 CastResidents(const TArray<USkeletalMesh*>& People,const FString& Motions,const FString& Routes);
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    FVector Guide(const FVector& Visitor,const FVector& Input) const;
    bool LandingClear(const FVector& Location,bool Evening) const;
    FString MotionReport() const;
    int32 ClosePasses=0,Stalls=0,Contacts=0,Updates=0,MaxVisible=0;
    float Nearest=1000000.f;
private:
    UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> Models;
    UPROPERTY() TArray<uint8> Animation;
    UPROPERTY() TArray<uint8> Visits;
    TArray<FNeighbour> Neighbours;
    TArray<FRegiaRig> Rigs;
    float Time=0.f,NextCheck=0.f;
    bool Decode();
    void SpawnFigure(FNeighbour& Person);
    void Pose(FNeighbour& Person,float Distance);
    void BodySpace(FNeighbour& Person,const FVector& Visitor,bool Enable);
    void Move(FNeighbour& Person,const FVector& Eye,float Delta);
    bool bStudy=false,bAudit=false;
};

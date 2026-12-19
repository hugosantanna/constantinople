#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Wool.h"
#include "Passers.generated.h"

class UPoseableMeshComponent;
class UPointLightComponent;
class UCapsuleComponent;
class USkeletalMesh;
class AVisitor;
class ADistrictMode;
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
    int32 Drive=INDEX_NONE,Ripeness=INDEX_NONE,Proof=INDEX_NONE,Crust=INDEX_NONE;
    int32 Loaf=INDEX_NONE,Held=INDEX_NONE;
    int32 WoolStart=INDEX_NONE,WoolAnchors[RegiaCloth::Anchors]{};
    FRegiaTrack Idle,Talk,Walk,Offer,Examine,SetDown;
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
    float WorkStart=0.f,InitialHeading=0.f;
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
    bool Counter(FVector& Site,FVector& Forward) const;
    bool Ready() const;
    bool HasVisitor() const {return Rigs.IsValidIndex(Traveller.Costume);}
    float WalkingStride() const;
    double ClearCamera(const FVector& Pivot,const FVector& Target,double MaxReach) const;
    void ShowTraveller(bool Show);
    int32 OvenTrips=0,WindowTrips=0;
    float OvenTravel=0.f;
    bool bVisitorVisible=false;
    float HandoffGap=-1.f;
    int32 ClosePasses=0,Stalls=0,Contacts=0,Updates=0,MaxVisible=0;
    float Nearest=1000000.f;
private:
    UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> Models;
    UPROPERTY() TArray<uint8> Animation;
    UPROPERTY() TArray<uint8> Visits;
    TArray<FNeighbour> Neighbours;
    TArray<FRegiaRig> Rigs;
    FNeighbour Traveller;
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> TravellerBounce;
    float BouncePower=0.f;
    void BounceOnWool(AVisitor* Pawn,ADistrictMode* Mode,float Dt);
    RegiaCloth::Mantle Wool;
    FTransform WoolLast=FTransform::Identity;
    int32 WoolFrames=0;
    float NextRoofTest=0.f,WoolExcursion=0.f;
    bool bWoolOutside=false;
    void Drape(UPoseableMeshComponent* Figure,const FTransform& Carrier,const FRegiaRig& Rig,float Dt,float Run);
    int32 Seller=INDEX_NONE,Buyer=INDEX_NONE;
    float Sale=0.f,Window=0.f,WindowWait=0.f;
    bool bAtWindow=false,bLeaving=false;
    float Time=0.f,NextCheck=0.f;
    void PlayVisitor(AVisitor* Pawn,ADistrictMode* Mode,float Dt);
    void Market(ADistrictMode* Mode,const FVector& Eye,float Dt);
    bool PlaceWorker(FNeighbour& N,const FVector& Eye,float T,bool Trip,bool CheckSpace);
    void Work(FNeighbour& N,ADistrictMode* Mode,const FVector& Eye,float Dt);
    bool Decode();
    void SpawnFigure(FNeighbour& Person);
    void Pose(FNeighbour& Person,float Distance);
    void BodySpace(FNeighbour& Person,const FVector& Visitor,bool Enable);
    void Move(FNeighbour& Person,const FVector& Eye,float Delta);
    bool bStudy=false,bAudit=false;
};

#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HarbourWater.h"
#include "RegiaProps.generated.h"

class ADistrictMode;
class AVisitor;
class UPhysicsHandleComponent;
class UStaticMeshComponent;
class UStaticMesh;

// Cooked once per distinct item. Local distances are centimetres here.
USTRUCT()
struct FPotteryPiece
{
    GENERATED_BODY()
    UPROPERTY() TObjectPtr<UStaticMesh> Mesh;
    UPROPERTY() FVector Pivot=FVector::ZeroVector;
    UPROPERTY() float Fraction=0.f;
};

USTRUCT()
struct FWareType
{
    GENERATED_BODY()
    UPROPERTY() FName Key;
    UPROPERTY() TObjectPtr<UStaticMesh> Mesh;
    UPROPERTY() FName Surface;
    UPROPERTY() FVector Centre=FVector::ZeroVector;
    UPROPERTY() FVector HalfSize=FVector::ZeroVector;
    UPROPERTY() float Mass=1.f;
    UPROPERTY() float BreakSpeed=0.f;
    UPROPERTY() bool Lift=false;
    UPROPERTY() TArray<FPotteryPiece> Pieces;
};

USTRUCT()
struct FWarePlace
{
    GENERATED_BODY()
    UPROPERTY() FName Id;
    UPROPERTY() int32 TypeIndex=INDEX_NONE;
    UPROPERTY() FTransform Home;
};

struct FWareState
{
    double LastContact=-10.,Released=-10.,ArmedAt=0.;
    FVector Previous=FVector::ZeroVector;
    bool Active=false,Broken=false,Separated=true;
    FImmersion Immersion;
};

UCLASS()
class ARegiaProps : public AActor
{
    GENERATED_BODY()
    friend class ADistrictMode;
    friend struct FRide;
public:
    ARegiaProps();
    UFUNCTION(BlueprintCallable,Category="Market")
    bool Stock(const TArray<UStaticMesh*>& Models,const FString& Manifest);

    UFUNCTION(BlueprintCallable,Category="Market")
    bool EquipShore(UStaticMesh* Drop,const TArray<FVector>& Breakers);
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    void Update(ADistrictMode* WorldMode,AVisitor* Visitor,APlayerController* PC,float Dt);
    bool Input(AVisitor* Visitor,APlayerController* PC);
    void Drop();
    // The visual grip follows the simulated component, even when it
    // presses against a wall and cannot reach the requested transform.
    bool Carried(FVector& Center,FVector& HalfSize,FRotator& Rotation) const;
    bool Holding() const {return Held!=INDEX_NONE;}
    bool InReach() const {return bClose;}
    bool HasFocus() const {return Focus!=INDEX_NONE;}
    bool UsingPad() const {return bPad;}
    const FWareType* Subject() const;
    FString Summary() const;
private:
    UPROPERTY() TArray<FWareType> Types;
    UPROPERTY() TArray<FWarePlace> Places;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Props;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UPhysicsHandleComponent> Hand;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Spray;
    UPROPERTY() TArray<FVector> ShoreBreakers;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Fragments;
    struct FChipMotion {int32 Source=INDEX_NONE; FVector Last=FVector::ZeroVector;};
    TArray<FChipMotion> Chips;
    void CheckSupport();
    int32 NextSlot=0,PeakFragments=0;
    TArray<FWareState> State;
    FHarbourWater Harbour;
    TMap<UPrimitiveComponent*,int32> Index;
    TWeakObjectPtr<ADistrictMode> District;
    TWeakObjectPtr<AVisitor> Player;
    struct FContact {int32 Item; FVector Point,Normal; float Speed;};
    TArray<FContact> Contacts;
    int32 Held=INDEX_NONE,Focus=INDEX_NONE;
    int32 Grabs=0,Drops=0,Throws=0,Pushes=0,Smashes=0,Restored=0,Taps=0;
    float Reach=0.f,Strain=0.f,HandYaw=0.f,NextScan=0.f;
    bool bPad=false,bClose=false;
    FRotator Grip=FRotator::ZeroRotator;
    FVector StartHold=FVector::ZeroVector;
    double Now=0.,NoSoundUntil=0.;
    const FWareType& Kind(int32 Id) const {return Types[Places[Id].TypeIndex];}
    void WakeArea(const FVector& Location);
    void SetActive(int32 Id,bool bActive);
    void Aim(AVisitor* Visitor,APlayerController* PC);
    void Follow(AVisitor* Visitor,const FRotator& View,float Dt);
    void Release(FVector Direction);
    bool Use(AVisitor* Visitor,const FRotator& View);
    void Impacts();
    void Fracture(const FContact& Contact);
    void ClearFragment(int32 Slot);
    int32 FragmentCount() const;
    UFUNCTION()
    void Hit(UPrimitiveComponent* Self,AActor* Other,UPrimitiveComponent* Obstacle,
        FVector Impulse,const FHitResult& Contact);
};

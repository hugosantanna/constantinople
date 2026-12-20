#pragma once
#include "CoreMinimal.h"
#include "QuayBasin.h"

class UWorld;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
struct FArrivalVoyage;

// Per-prop immersion survives contact changes until the shop is reset.
struct FImmersion
{
    bool Wet=false,Entered=false,Sunken=false;
    double LastEntry=-10.;
    float WetSeconds=0.f;
    float SurfaceOffsetCm=0.f;
    int32 RidingSamples=0;
    double LowWaterCm=0.,HighWaterCm=0.,AngularSpeed=0.,TravelCm=0.;
    FVector AfloatAt=FVector::ZeroVector;
};

// Metres in the exported model, centimetres at the physics boundary.
// The shared ARegiaProps actor owns the water query and runs it before
// the Chaos step. A settlement without the strait needs no water actors.
class FHarbourWater
{
public:
    void Discover(UWorld* World,UInstancedStaticMeshComponent* Spray,const TArray<FVector>& Breakers);
    void Advance(UWorld* World,const FVector& Listener,float Dt);
    void ArrivalWake(float Elapsed,float Dt);
    void Moor(FArrivalVoyage&& Skiff);
    bool HasPassengerSkiff() const;
    bool Immerse(UStaticMeshComponent* Body,FName Surface,FName Kind,float Mass,float Dt,FImmersion& State);
    bool NearWater(const FVector& At) const;
    double Level(const FVector& P) const;
    FString Report() const;
    bool BoatsReady() const;
    bool FieldReady() const {return Basin.Verified();}
    bool HasSurface() const {return Sea.IsValid();}
    int32 Entries=0,Sunken=0,WakeSignals=0;
private:
    TSharedPtr<FArrivalVoyage> Moored;
    struct FBoat
    {
        TWeakObjectPtr<UStaticMeshComponent> Hull;
        TWeakObjectPtr<UStaticMeshComponent> Lines[2];
        FTransform Home=FTransform::Identity;
        bool Active=false;
        int32 Samples=0,Recoveries=0;
        double Rise=0.,Fall=0.,Tilt=0.,Drift=0.,LineError=0.,PeakSpeed=0.;
    };
    FBoat Boats[4];
    void AdvanceBoat(int32 Index,bool InRange,float Dt);
    void MoveLines(int32 Index,const FTransform& Pose);
    struct FSample
    {
        double Height=0.;
        FVector Flow=FVector::ZeroVector;
    };
    FSample SurfaceAt(const FVector& At) const;
    FQuayBasin Basin;
    TWeakObjectPtr<UMaterialInstanceDynamic> Sea;
    double Seconds=0.;
    bool InBasin=false;
};

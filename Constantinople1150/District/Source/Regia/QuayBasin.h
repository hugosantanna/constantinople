#pragma once
#include "CoreMinimal.h"

class UTexture2D;
class UMaterialInstanceDynamic;
class UInstancedStaticMeshComponent;

// A local free-surface perturbation superimposed on the open strait.
// h and v are vertical metres and metres/second. The UV mapping on the
// sea mesh is centred on the same gate and aligned with the curtain.
class FQuayBasin
{
public:
    void Open(UMaterialInstanceDynamic* Material,UInstancedStaticMeshComponent* Spray,
              const TArray<FVector>& Obstacles,FVector2D Origin,FVector2D Axis);
    using FSurfaceQuery=TFunctionRef<double(const FVector&)>;
    void Advance(bool Nearby,float Dt,FSurfaceQuery HeightAt);
    void Disturb(const FVector2D& UV,double Radius,double Drive,double Aeration);
    void Splash(const FVector2D& UV,const FVector& P,const FVector& Velocity,double Power);
    FVector2D Sample(const FVector2D& UV) const;
    FString Report() const;
    bool Verified() const;

private:
    static constexpr int32 W=400,H=300;
    static constexpr double Step=.2,StartV=22.,Tick=1./60.;
    struct FCell {float Height=0.f,Rate=0.f,Foam=0.f;};
    struct FFace {float W1=0.f,E1=0.f,S1=0.f,N1=0.f,Retention=0.f;};
    TArray<FCell> State,Next;
    TArray<FFace> Faces;
    struct FDrop {FVector Start,Velocity;float Age,Radius;};
    TArray<FDrop> Drops;
    TArray<FTransform> Transforms;
    FRandomStream Dice{115027};
    TWeakObjectPtr<UTexture2D> Texture;
    TWeakObjectPtr<UInstancedStaticMeshComponent> SprayMesh;
    FVector2D Gate=FVector2D::ZeroVector;
    double BasinCos=1.,BasinSin=0.;
    double Bank=0.,Energetic=0.,Peak=0.,PeakTravel=0.,SinceHit=10.;
    FVector2D ImpactCentre=FVector2D::ZeroVector;
    int32 Fluid=0,Solids=0,Steps=0,ClipCount=0,Rendered=0,Thrown=0,Returned=0,Contacts=0;
    bool Active=false;
    void Integrate();
    void Upload();
    void UpdateDrops(float Dt,FSurfaceQuery HeightAt);
    void Reset();
};

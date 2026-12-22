#pragma once
#include "CoreMinimal.h"
#include "ArrivalVoyage.h"
#include "FishPack.h"
#include "RidingMotion.h"

class AVisitor;
class ADistrictMode;
class APlayerController;
class APassers;
class ADistrictHUD;
class UCanvas;
class UCapsuleComponent;
class UPoseableMeshComponent;
struct FReferenceSkeleton;

namespace RegiaRide
{
// Centimetres and travelled arc length. Both the road and the arena are
// unscaled samples of the baked street survey, with no closed spline seam.
struct FRoute
{
    TArray<FVector> Stops;
    TArray<double> Arc;
    double Length() const {return Arc.Last();}
    bool Read(FArchive& Ar);
    FVector At(double S) const;
    double Heading(double S) const;
    double Nearest(FVector P) const;
    double Limit(double S, double TopSpeed=519.) const;
};

struct FData
{
    TArray<int32> Indices;
    TArray<FTransform3f> Keys;
    FRoute Home,Trial;
    FVector Stall=FVector::ZeroVector,Door=FVector::ZeroVector;
    float StallYaw=0.f,Seconds=0.f,Offset=0.f,Mount=0.f;
    int32 Count=0;
    bool bHorse=false;
    bool Decode(TArray<uint8>& Bytes,const FReferenceSkeleton& Rider);
    void Apply(UPoseableMeshComponent& Mesh,int Side,float Age,float Weight) const;
};
}

// An optional layer on the First Hill resident. This never creates a Yard
// profile or advances the archived chapter. The existing pawn remains
// possessed, even while the approach skiff has control of the camera.
struct FRide
{
    bool Begin(ADistrictMode& M,AVisitor& V,APlayerController& PC,bool AtPier,bool AtArena);
    bool Tick(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt);
    bool Camera(FMinimalViewInfo& View) const;
    bool Draw(const ADistrictMode& M,ADistrictHUD& Hud,UCanvas& Canvas) const;
    bool Galata() const {return Data.bHorse;}
    bool ReturnToHorse(ADistrictMode& M,AVisitor& V,APlayerController& PC);
    bool OnBoat()const{return State==EPart::Voyage;}
    bool InSaddle()const{return State==EPart::Up||State==EPart::Ride||State==EPart::Down;}
    bool Driving()const{return State!=EPart::Foot;}
    // Both charts use the mounted road in original city centimetres.
    const RegiaRide::FRoute* WayHome()const{return FirstCrossing&&!Driving()?&Data.Home:nullptr;}
    void Seat(UPoseableMeshComponent& Figure) const;
    FVector Fold(FVector P,int32 Index) const;
    void Pass(const struct FNeighbour& N,const FVector& Dir,float& SideOffset,float& Wanted,float& Priority) const;

private:
    enum class EPart:uint8 {Foot,Voyage,Up,Ride,Down};
    EPart State=EPart::Foot;
    RegiaRide::FData Data;
    const RegiaRide::FRoute& Course() const {return Trial?Data.Trial:Data.Home;}
    FFishPack Animal;
    RegiaPack::Riding Tack;
    FArrivalVoyage Boat;
    FVector Foot=FVector::ZeroVector,Step=FVector::ZeroVector;
    FVector Start=FVector::ZeroVector,Eye=FVector::ZeroVector;
    FRotator ViewAngle=FRotator::ZeroRotator;
    double Yaw=0.,Progress=0.,Speed=0.,CameraYaw=0.,Orbit=0.,Pitch=0.;
    float Age=0.f,SeatKey=0.f,Weight=0.f,Obstruction=0.f,Instruction=0.f;
    float OrbitWait=0.f,Arrival=0.f,FirstYaw=0.f,Wait=0.f;
    float Arm=425.f,LastNote=0.f;
    int32 Side=1;
    bool Trial=false,FromQuay=false,Following=false,Cruise=false,Reining=false;
    bool Complete=false,Ready=false,WasShoulder=false,WasBody=false,UsingPad=false;
    bool FirstCrossing=false,AtBakery=false,SaveBlocked=false;
    float WelcomeHome=0.f;
    bool StopRequested=false,Free=false,Looking=false,CameraReady=false;
    TWeakObjectPtr<AVisitor> Rider;
    TWeakObjectPtr<UCapsuleComponent> Space[2];
    float Approach=0.f;
    int32 Strikes=0;
    struct FCheck;
    TSharedPtr<FCheck> Check;
    bool Test(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt);
    bool PrepareTest(const ADistrictMode& M);
    bool Allowed(const ADistrictMode& M,const AVisitor& V)const;
    bool StepAside(ADistrictMode& M,AVisitor& V,bool Boarding);
    bool Board(ADistrictMode& M,AVisitor& V,APlayerController& PC);
    void Stand(ADistrictMode& M,AVisitor& V,APlayerController& PC);
    void Transition(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt);
    bool SetDown(ADistrictMode& M,AVisitor& V,APlayerController& PC,const FVector& Point,double Facing);
    bool Surface(FVector& Point,double Rise=37.) const;
    bool Advance(FVector Goal,double Angle);
    double Traffic(ADistrictMode& M,double Limit,float Dt);
    void Drive(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt);
    void Look(ADistrictMode& M,APlayerController& PC,float Dt);
    void Update(ADistrictMode& M,AVisitor& V,float Dt);
};

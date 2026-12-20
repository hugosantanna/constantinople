#include "HillInterior.h"
#include "DistrictMode.h"
#include "Acoustics.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Level.h"
#include "Engine/LevelStreamingDynamic.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

namespace Basilica
{
    #include "BasilicaSite.inl"
    constexpr auto Map=TEXT("/Game/OldCity/FH_Basilica");

    FVector Floor(const AVisitor& V)
    {
        return V.GetActorLocation()-FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2.);
    }

    FVector Stand(const AVisitor& V,const FVector& Foot)
    {
        return Foot+FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+3.);
    }

    bool Reach(const FVector& Foot,const FVector& A,double R)
    {
        return FMath::Abs(Foot.Z-A.Z)<46.&&FVector::Dist2D(Foot,A)<R;
    }
}

bool ADistrictMode::BelowHill()const
{
    return RoomVisit&&RoomVisit->Below();
}

FHillInterior::EUse FHillInterior::Near(const AVisitor& V)const
{
    using namespace Basilica;
    const auto Foot=Floor(V);
    if(Phase==EPhase::Street)
        return Reach(Foot,Portal,268.)&&Foot.Y<Portal.Y+7.&&FMath::Abs(Foot.X-Portal.X)<183.?EUse::Door:EUse::None;
    if(Below())
    {
        if(Reach(Foot,Landing,192.))return EUse::Exit;
        if(!(Mask&1)&&Reach(Foot,NorthWheel,217.))return EUse::North;
        if(!(Mask&2)&&Reach(Foot,SouthWheel,217.))return EUse::South;
        if(Reach(Foot,Heads,288.))return EUse::Carving;
    }
    return EUse::None;
}

bool FHillInterior::Approach(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    using namespace Basilica;
    if(Phase!=EPhase::Street)return false;
    if(M.bFlying)
    {
        M.FlyEye=Street+FVector(0.,0.,172.);
        M.FlyFacing=FRotator(6.,90.,0.);
    }
    else
    {
        FVector FloorAt;
        if(!M.FindLanding(&V,Street,M.bNight,FloorAt,56.))return false;
        M.Go(&V,&PC,Stand(V,FloorAt),FRotator(5.,90.,0.));
    }
    M.Intro=0.f;
    M.bSkipMouse=true;
    M.bMap=false;
    return true;
}

bool FHillInterior::Begin(ADistrictMode& M,AVisitor& V)
{
    if(Phase!=EPhase::Street||Room.IsValid()||!V.GetCharacterMovement()->IsMovingOnGround())return false;
    if(!M.FindLanding(&V,Basilica::Floor(V),M.bNight,Threshold,0.))return false;
    bool OK=false;
    Room=ULevelStreamingDynamic::LoadLevelInstance(&M,Basilica::Map,FVector::ZeroVector,FRotator::ZeroRotator,OK);
    if(!OK||!Room.IsValid())
    {
        if(Room.IsValid())Release();
        Error=true;
        Notice=4.f;
        return false;
    }
    Phase=EPhase::Loading;
    Started=FPlatformTime::Seconds();
    V.GetCharacterMovement()->StopMovementImmediately();
    PreserveReturn=M.bGroveReturn;
    CheckClock=M.bNight;
    StreetTorch=M.TorchChoice;
    Error=false;
    Notice=0.f;
    M.Intro=0.f;
    return true;
}

void FHillInterior::Release()
{
    Parts.Reset();
    if(auto* S=Room.Get())
    {
        S->SetShouldBeVisible(false);
        S->SetShouldBeLoaded(false);
        S->SetIsRequestingUnloadAndRemoval(true);
    }
    Started=FPlatformTime::Seconds();
    Phase=EPhase::Leaving;
}

bool FHillInterior::Ready(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    using namespace Basilica;
    auto* L=Room->GetLoadedLevel();
    if(!L)return false;
    uint8 Found=0;
    for(AActor* Actor:L->Actors)
    {
        if(!IsValid(Actor))continue;
        const bool Wheel=Actor->ActorHasTag(TEXT("BasinWheelN"))||Actor->ActorHasTag(TEXT("BasinWheelS"));
        const bool Beam=Actor->ActorHasTag(TEXT("BasinLeafN"))||Actor->ActorHasTag(TEXT("BasinLeafS"));
        if(!Wheel&&!Beam)continue;
        const int32 Side=(Actor->ActorHasTag(TEXT("BasinWheelS"))||Actor->ActorHasTag(TEXT("BasinLeafS")))?1:0;
        Found|=1<<(Side+(Wheel?0:2));
        Parts.Add({Actor,Actor->GetActorQuat(),Side,Wheel});
    }
    FVector Foot;
    if(Found!=15||Parts.Num()!=4||!M.FindLanding(&V,Landing,M.bNight,Foot,0.))return false;
    Phase=EPhase::Inside;
    Visits++;
    for(int32 I=0;I<2;++I)Lift[I]=(Mask&(1<<I))?1.f:0.f;
    Animate(M,0.f);
    M.Go(&V,&PC,Stand(V,Foot),FRotator(-9.,Heading,0.));
    M.bSkipMouse=true;
    M.TorchChoice=1;
    Safe=Foot;
    Notice=4.f;
    M.Acoustics->DiscoverPlace();
    UE_LOG(LogTemp,Display,TEXT("REGIA Basilica visible %d visit %d mask %d"),L->Actors.Num(),Visits,Mask);
    return true;
}

bool FHillInterior::Leave(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    using namespace Basilica;
    FVector Foot;
    // Validate the street before removing the floor under the player.
    if(!M.FindLanding(&V,Threshold,M.bNight,Foot,60.)&&!M.FindLanding(&V,Street,M.bNight,Foot,125.))
    {
        Error=true;
        Notice=3.f;
        return false;
    }
    M.Go(&V,&PC,Stand(V,Foot),FRotator(0.,-90.,0.));
    M.bGroveReturn=PreserveReturn;
    M.TorchChoice=StreetTorch;
    M.bSkipMouse=true;
    M.Intro=0.f;
    Slip=Description=Notice=0.f;
    Error=false;
    Release();
    return true;
}

void FHillInterior::Animate(ADistrictMode& M,float Dt)
{
    for(int32 I=0;I<2;++I)
    {
        if(!(Mask&(1<<I))||Lift[I]>=1.f)continue;
        const int32 Before=int32(Lift[I]*11.f);
        Lift[I]=FMath::Min(1.f,Lift[I]+Dt/2.72f);
        if(int32(Lift[I]*11.f)>Before)
            M.Acoustics->Windlass(Lift[I]<1.f?TEXT("Tap_metal"):TEXT("Tap_wood"),.24f,.546f+.025f*(Before%4));
    }
    for(const auto& Part:Parts)if(auto* A=Part.Actor.Get())
    {
        const double T=FMath::SmoothStep(0.,1.,double(Lift[Part.Side]));
        const double Angle=Part.Wheel?T*540.:(1.-T)*72.;
        const FQuat Pose=Part.Rest*FQuat(FVector::RightVector,-FMath::DegreesToRadians(Angle));
        if(!A->GetActorQuat().Equals(Pose,1.e-7))
            A->SetActorRotation(Pose,ETeleportType::TeleportPhysics);
    }
}

bool FHillInterior::Use(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    if(!V.GetCharacterMovement()->IsMovingOnGround())return false;
    const auto Action=Near(V);
    if(Action==EUse::None)return false;
    if(Action==EUse::Door)return Begin(M,V);
    if(Action==EUse::Exit)return Leave(M,V,PC);
    if(Action==EUse::Carving)
    {
        if(!Read)M.Acoustics->DiscoverPlace();
        Read=true;
        Description=Description>0.f?0.f:11.f;
        return true;
    }
    Mask|=Action==EUse::North?1:2;
    M.Acoustics->Windlass(TEXT("Tap_wood"),.52f,.763f);
    Notice=3.f;
    return true;
}

bool FHillInterior::Tick(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt)
{
    using namespace Basilica;
    Notice=FMath::Max(0.f,Notice-Dt);
    if(!Notice)Error=false;
    Description=FMath::Max(0.f,Description-Dt);
    auto Key=[&](FKey K){return !M.bInspect&&!M.bInBackground&&PC.WasInputKeyJustPressed(K);};
    if(Phase==EPhase::Loading)
    {
        auto* S=Room.Get();
        const bool Back=Key(EKeys::BackSpace)||Key(EKeys::Gamepad_FaceButton_Right);
        const bool Failed=!S||S->GetLevelStreamingState()==ELevelStreamingState::FailedToLoad||
            FPlatformTime::Seconds()-Started>45.;
        if(Back||Failed||(S->IsLevelVisible()&&!Ready(M,V,PC)))
        {
            Release();
            if(!Back)
            {
                Error=true;Notice=4.f;
                UE_LOG(LogTemp,Warning,TEXT("REGIA Basilica entrance unavailable"));
                if(M.bInspect)M.Finish(false,TEXT("Cannot load or stand inside the Basilica Cistern"));
            }
        }
        return true;
    }
    if(Phase==EPhase::Leaving)
    {
        if(!Room.IsValid()||(!Room->IsLevelLoaded()&&!M.GetWorld()->GetStreamingLevels().Contains(Room.Get())))
        {
            Releases++;
            Room.Reset();
            Phase=EPhase::Street;
            UE_LOG(LogTemp,Display,TEXT("REGIA Basilica removed %d"),Releases);
        }
        else if(FPlatformTime::Seconds()-Started>35.)
        {
            if(M.bInspect)M.Finish(false,TEXT("Cistern instance did not unload"));
            // A slow removal must never trap the visitor on the street.
            if(!M.bInspect)return false;
        }
        return Busy();
    }
    if(!Below())return false;
    Animate(M,Dt);
    if(V.GetActorLocation().Z<WalkZ+32.||Slip>0.f)
    {
        if(!Slip)M.Acoustics->Work(TEXT("WaterEntry"),V.GetActorLocation(),.88f);
        Slip+=Dt;
        if(Slip>.41f)
        {
            FVector Foot;
            if(!M.FindLanding(&V,Safe,M.bNight,Foot,48.)&&!M.FindLanding(&V,Landing,M.bNight,Foot,0.))
                return Leave(M,V,PC);
            M.Go(&V,&PC,Stand(V,Foot),PC.GetControlRotation());
            Recoveries++;
            Slip=0.f;
        }
        return true;
    }
    if(V.GetCharacterMovement()->IsMovingOnGround()&&FVector::Dist2D(Floor(V),Safe)>119.)
    {
        // Test the centre and all four sides of the capsule before retaining
        // a footing. A plank edge or a rising leaf is never a recovery point.
        const FVector Foot=Floor(V);
        bool Stable=Foot.Z>WalkZ-7.&&FVector::Dist2D(Foot,Gap)>540.;
        if(Stable)
        {
            for(auto Offset:{FVector(42.,0.,0.),FVector(-42.,0.,0.),FVector(0.,42.,0.),FVector(0.,-42.,0.)})
            {
                FVector Test;
                if(!M.FindLanding(&V,Foot+Offset,M.bNight,Test,0.)){Stable=false;break;}
            }
            if(Stable)Safe=Foot;
        }
    }
    if(M.bInspect||M.bHelp||M.bOptions||M.Study.bOpen)return false;
    if(Key(EKeys::R)||Key(EKeys::Gamepad_Special_Left))
    {
        M.Go(&V,&PC,Stand(V,Landing),FRotator(-9.,Heading,0.));
        Description=0.f;
        return true;
    }
    return false;
}

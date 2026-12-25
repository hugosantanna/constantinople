#include "Passers.h"
#include "DistrictMode.h"
#include "Components/PointLightComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Math/RotationMatrix.h"

// The visitor's flame gives two lights. One light that falls with the square
// of the distance and still reaches the paving of a dark street burns out
// every face at arm's length and outshines the bakers' oven. So the wide
// light, which casts the shadows, stays level close to the flame and eases
// away over the next few metres. The near one keeps the iron, the hand and a
// wall beside them aglow, and ends before the next room.
// Strength is the one dial for the visitor's torch. It scales both.
namespace RegiaTorch
{
    constexpr float Strength=1.f;
    constexpr float Wide=1.2f,WideReach=900.f,WideFall=4.f; // lux at the flame, cm, exponent
    constexpr float Near=1.f,NearReach=160.f;               // candela, cm
}

bool APassers::EquipTorches(UStaticMesh* Model,const TArray<int32>& Walkers)
{
#if WITH_EDITOR
    if(!Model||Walkers.IsEmpty()||!Decode())return false;
    TSet<int32> Unique;
    for(int32 Index:Walkers)
    {
        if(!Neighbours.IsValidIndex(Index)||Unique.Contains(Index))return false;
        const auto& N=Neighbours[Index];
        if(N.bDay||N.bSeated||N.Expression!=0||N.Course.Num()<2||N.Home.Resident())return false;
        Unique.Add(Index);
    }
    Neighbours.Empty();Rigs.Empty();
    TorchMesh=Model;
    Watch=Walkers;
    MarkPackageDirty();
    return true;
#else
    return false;
#endif
}

void APassers::Extinguish(FNeighbour& N)
{
    if(!N.bLit)return;
    if(auto* Brand=N.Brand.Get())Brand->SetVisibility(false);
    if(auto* Flame=N.Firelight.Get())Flame->SetVisibility(false,true);
    N.bLit=false;
}

// Forearm, wrist and grip are solved in the same local centimetres as
// the baked pose. +X is the wearer's left. Hands use the actual lengths
// of the model's upper and lower arm, with no root motion or scaling.
void APassers::CarryTorch(FNeighbour& N,bool Player,float Dt)
{
    auto* Body=N.Body.Get();
    if(!Body||!TorchMesh)return;
    const auto& Bones=Models[N.Costume]->GetRefSkeleton();
    const auto& Ref=Bones.GetRefBonePose();
    auto& Local=Body->BoneSpaceTransforms;
    const int32 Upper=Bones.FindBoneIndex(TEXT("upperarm_l"));
    const int32 Lower=Bones.FindBoneIndex(TEXT("lowerarm_l"));
    const int32 Wrist=Bones.FindBoneIndex(TEXT("hand_l"));
    const int32 Index=Bones.FindBoneIndex(TEXT("index_01_l"));
    const int32 Little=Bones.FindBoneIndex(TEXT("pinky_01_l"));
    const int32 Middle=Bones.FindBoneIndex(TEXT("middle_01_l"));
    const int32 Thumb=Bones.FindBoneIndex(TEXT("thumb_01_l"));
    if(Upper<1||Lower<1||Wrist<1||Index<1||Little<1||Middle<1||Thumb<1||Local.Num()!=Ref.Num())return;
    FTransform Shoulder=FTransform::Identity;
    for(int32 I=Bones.GetParentIndex(Upper);I>=0;I=Bones.GetParentIndex(I))
        Shoulder=Shoulder*Local[I];
    auto* Brand=N.Brand.Get();
    auto* Flame=N.Firelight.Get();
    // At the player's face the flame can be less than half a metre
    // away. A finite radial profile keeps the skin below clipping.
    // Match the ordinary 11.8 cd lamp at 2 and 4 m on the road.
    const bool Fitted=Player&&TravellerLook.bRequested;
    // Without that portrait the visitor carries the two lights described
    // at the top of this file, in place of the 11.8 cd lamp.
    const bool Paired=Player&&!Fitted;
    if(!Brand||!Flame)
    {
        Brand=NewObject<UStaticMeshComponent>(this);
        Brand->SetMobility(EComponentMobility::Movable);
        Brand->SetupAttachment(Body);
        Brand->SetStaticMesh(TorchMesh);
        Brand->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Brand->SetGenerateOverlapEvents(false);
        Brand->SetCanEverAffectNavigation(false);
        Brand->SetCastShadow(false);
        Brand->SetBoundsScale(1.38f);
        Brand->RegisterComponent();
        N.Brand=Brand;
        Flame=NewObject<UPointLightComponent>(this);
        Flame->SetMobility(EComponentMobility::Movable);
        Flame->SetupAttachment(Brand);
        Flame->SetRelativeLocation(FVector(0.,2.7,42.));
        Flame->SetCastShadows(Player);
        if(Fitted)
        {
            Flame->SetUseInverseSquaredFalloff(false);
            Flame->SetIntensityUnits(ELightUnits::Unitless);
            Flame->SetLightFalloffExponent(7.091f);
        }
        else Flame->SetIntensityUnits(ELightUnits::Candelas);
        Flame->SetTemperature(2120.f);
        Flame->SetUseTemperature(true);
        Flame->SetSourceRadius(Paired?4.f:6.3f); // A wider flame leaves grain along the shadows it casts.
        Flame->SetSoftSourceRadius(12.f);
        Flame->SetAttenuationRadius(Paired?RegiaTorch::WideReach:Player?819.f:642.f);
        Flame->SetSpecularScale(.36f);
        Flame->SetVolumetricScatteringIntensity(.21f);
        Flame->SetIndirectLightingIntensity(.47f);
        if(Paired)
        {
            Flame->SetUseInverseSquaredFalloff(false);
            Flame->SetLightFalloffExponent(RegiaTorch::WideFall);
        }
        Flame->RegisterComponent();
        N.Firelight=Flame;
        if(Paired)
        {
            auto* Glow=NewObject<UPointLightComponent>(this);
            Glow->SetMobility(EComponentMobility::Movable);
            Glow->SetupAttachment(Flame);
            Glow->SetCastShadows(false);
            Glow->SetIntensityUnits(ELightUnits::Candelas);
            Glow->SetTemperature(2120.f);
            Glow->SetUseTemperature(true);
            Glow->SetSourceRadius(4.f);
            Glow->SetAttenuationRadius(RegiaTorch::NearReach);
            Glow->SetSpecularScale(0.f);
            Glow->SetVolumetricScatteringIntensity(.6f);
            Glow->SetIndirectLightingIntensity(.47f);
            Glow->RegisterComponent();
        }
    }
    if(!N.bLit)
    {
        Brand->SetVisibility(true);
        Flame->SetVisibility(true,true);
        N.bLit=true;
    }
    const FVector Root=Shoulder.TransformPosition(Local[Upper].GetTranslation());
    const FVector U=Ref[Lower].GetTranslation(),L=Ref[Wrist].GetTranslation();
    const double A=U.Size(),B=L.Size();
    const double Scale=(A+B)/50.;
    const double Phase=N.Walk*2.*PI;
    const double Swing=N.WalkAlpha*FMath::Sin(Phase);
    const double Lift=N.WalkAlpha*FMath::Sin(2.*Phase-.63);
    const double Breath=FMath::Sin(Time*1.947+N.Rest*4.);
    // At the viewing platform the upright flame otherwise covers a whole
    // carved face. Ease the left arm out, retaining its grip and light.
    const double Aside=Player?FMath::SmoothStep(0.f,1.f,TorchAside):0.;
    const FVector Pole=FVector(.036+.026*Swing+.143*Aside,.132+.027*Breath,1.).GetSafeNormal();
    FVector Grip=Root+Scale*FVector((Player?8.9:15.)+1.4*Swing,
        (Player?47.5:36.)-2.2*Swing,(Player?-17.6:-9.)+1.66*Lift+.9*Breath);
    Grip+=FVector(19.2,-21.,-11.5)*(Aside*Scale);
    // Draw the hand in before a wall or a door. The first-person light
    // must stay on this side of masonry, even with the camera pressed in.
    if(Player)
    {
        const FTransform& World=Body->GetComponentTransform();
        const FVector Start=World.TransformPosition(FVector(0.,0.,158.));
        const FVector Tip=World.TransformPosition(Grip+Pole*42.);
        FCollisionQueryParams Query(SCENE_QUERY_STAT(BrandWall),false,this);
        Query.AddIgnoredActor(GetWorld()->GetFirstPlayerController()->GetPawn());
        FHitResult Hit;
        const bool Solid=GetWorld()->SweepSingleByChannel(Hit,Start,Tip,FQuat::Identity,
            ECC_Visibility,FCollisionShape::MakeSphere(6.f),Query);
        const float Room=Solid?FMath::Max(.14f,Hit.Time-.07f):1.f;
        N.WallClearance=FMath::Min(Room,FMath::FInterpTo(N.WallClearance,Room,Dt,7.f));
        Grip.X*=N.WallClearance;Grip.Y*=N.WallClearance;
        Grip.Z-=28.*(1.-N.WallClearance);
    }
    // Fit a palm frame from the index and little knuckles. The index
    // finger and thumb close towards one another at the top of the staff.
    const FVector Met=Ref[Middle].GetTranslation();
    const FVector Across=Ref[Little].GetTranslation()-Ref[Index].GetTranslation();
    const FQuat Rest=FRotationMatrix::MakeFromYZ(Met,FVector::CrossProduct(Across,Met)).ToQuat();
    const FQuat Hold=FRotationMatrix::MakeFromXY(-Pole,FVector(-.096,1.,.15)).ToQuat();
    const FQuat Palm=Hold*Rest.Inverse();
    const FVector Offset=Hold.RotateVector(FVector(0.,8.54,-2.65)*Scale);
    const FVector Delta=Grip-Offset-Root;
    const FVector Dir=Delta.GetSafeNormal();
    const double R=FMath::Clamp(Delta.Size(),FMath::Abs(A-B)+.2,A+B-.34);
    const double Mid=(R*R+A*A-B*B)/(2.*R);
    const FVector Out=FVector::VectorPlaneProject(FVector(.57,-.58,-.94),Dir).GetSafeNormal();
    const FVector Elbow=Root+Dir*Mid+Out*FMath::Sqrt(FMath::Max(0.,A*A-Mid*Mid));
    const FVector End=Root+R*Dir;
    const FVector From=FVector::CrossProduct(U,L);
    const FVector To=FVector::CrossProduct(Elbow-Root,End-Elbow);
    auto Frame=[](FVector D,FVector Normal){return FRotationMatrix::MakeFromXZ(D,Normal).ToQuat();};
    const FQuat Arm=Frame(Elbow-Root,To)*Frame(U,From).Inverse();
    const FQuat Fore=Frame(End-Elbow,To)*Frame(L,From).Inverse();
    Local[Upper].SetRotation((Shoulder.GetRotation().Inverse()*Arm).GetNormalized());
    Local[Lower].SetRotation((Arm.Inverse()*Fore).GetNormalized());
    Local[Wrist].SetRotation((Fore.Inverse()*Palm).GetNormalized());
    const FVector Curl=Rest.GetAxisX(),Oppose=Rest.GetAxisZ();
    for(int32 Bone:{Index,Middle,Little,Bones.FindBoneIndex(TEXT("ring_01_l")),Thumb})
    {
        if(Bone<0||!Local.IsValidIndex(Bone+2))continue;
        const bool Big=Bone==Thumb;
        const double Bend=Bone==Index?.95:Bone==Little?1.07:1.;
        for(int32 J=0;J<3;++J)
        {
            constexpr double Fingers[]={37.,73.,44.},ThumbRoll[]={20.,33.,26.};
            const double Angle=Big?ThumbRoll[J]:Fingers[J]*Bend;
            FQuat Fold(Curl,FMath::DegreesToRadians(-Angle));
            if(Big)Fold*=FQuat(Oppose,FMath::DegreesToRadians(-Angle*.68));
            Local[Bone+J].SetRotation(Fold.GetNormalized());
        }
    }
    const FTransform Solved=Local[Wrist]*Local[Lower]*Local[Upper]*Shoulder;
    const FVector Centre=Solved.TransformPosition(Palm.UnrotateVector(Offset));
    Brand->SetRelativeTransform(FTransform(FQuat::FindBetweenNormals(FVector::UpVector,Pole),Centre));
    const float T=Time+.0031f*N.Location.X+.011f*N.Location.Y;
    const float Bright=1.f+.079f*FMath::Sin(14.21f*T)+.057f*FMath::Sin(5.31f*T)+.031f*FMath::Sin(21.61f*T);
    Flame->SetIntensity((Paired?RegiaTorch::Strength*RegiaTorch::Wide:Fitted?4.53f:8.6f)*Bright);
    for(USceneComponent* Part:Flame->GetAttachChildren())
        if(auto* Glow=Cast<UPointLightComponent>(Part))Glow->SetIntensity(RegiaTorch::Strength*RegiaTorch::Near*Bright);
    if(Player&&bAudit)
    {
        ++TorchFrames;
        TorchMiss=FMath::Max(TorchMiss,FVector::Dist(End+Offset,Centre));
    }
}

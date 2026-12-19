#include "Passers.h"
#include "DistrictMode.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Math/RotationMatrix.h"

// The traveller faces local +Y. The contact frame is the middle of the
// existing loaf inspection, with both wrists flexed and fingers cupped.
// Keep the planted gait and the chest motion, changing only the arm chains.
void APassers::PoseCarry(UPoseableMeshComponent* Figure,const FRegiaRig& Rig,
                         const FTransform& Carrier,AVisitor* Pawn,bool Holding)
{
    if(!Rig.Examine.Keys||Rig.Neck==INDEX_NONE)return;
    auto& Local=Figure->BoneSpaceTransforms;
    const auto& Skeleton=Models[Traveller.Costume]->GetRefSkeleton();
    const auto Palm=Carrier.InverseTransformPosition(CarryCenter);
    const auto Turn=FRotator(0.,CarryFacing.Yaw-Carrier.Rotator().Yaw,0.);
    const FVector Axis=Turn.Vector();
    // Half span of the projected section. Smooth support of an elliptical
    // object avoids the jumps at the corners of an oriented bounding box.
    const double Span=FMath::Clamp(FMath::Sqrt(FMath::Square(Axis.X*CarryExtent.X)+
        FMath::Square(Axis.Y*CarryExtent.Y)),3.3,26.);
    // Contact with the skin of the vessel, measured on the traveller's
    // posed palms, finger pads and thumb. Euler angles below are degrees
    // about the local X, Y and Z axes with the hand on the left.
    struct FHold { double Depth,Width,Height; FVector Palm,Thumb; };
    FHold Fit{9.97,2.22,3.22,{1.9,6.69,15.99},{12.33,7.86,-11.56}};
    if(CarryKind==TEXT("Jug")||CarryKind==TEXT("Amphora_Round"))
        Fit={9.92,2.04,3.2,{1.86,9.29,16.38},{7.,10.,-14.}};
    else if(Span<5.5)
        Fit={11.45,2.45,3.21,{-4.,12.4,18.57},{-2.57,-4.05,-13.28}};
    else if(CarryExtent.Z<.5*Span)
        Fit={10.,1.85,3.17,{2.,26.1,17.},{-10.47,-10.66,-23.5}};
    const double Alpha=FMath::SmoothStep(0.f,1.f,CarryBlend);
    const float Pose=.5f*(1.f-1.f/Rig.Examine.Keys);
    TArray<FTransform,TInlineAllocator<64>> Ref,Live;
    Ref.Reserve(Rig.Head+1);
    Live.Reserve(Rig.Head+1);
    for(int32 J=0;J<=Rig.Head;++J)
    {
        const int32 Parent=Skeleton.GetParentIndex(J);
        const FTransform Reference(Rig.Examine.At(Pose,Rig.Joints,J));
        Ref.Add(Parent<0?Reference:Reference*Ref[Parent]);
        Live.Add(Parent<0?Local[J]:Local[J]*Live[Parent]);
    }
    auto Basis=[](const FVector& Direction,const FVector& Normal)
    {
        return FRotationMatrix::MakeFromXZ(Direction,Normal).ToQuat();
    };
    double Miss=0.;
    for(int32 Side:{1,-1})
    {
        const int32 Upper=Skeleton.FindBoneIndex(Side>0?TEXT("upperarm_l"):TEXT("upperarm_r"));
        const int32 Lower=Skeleton.FindBoneIndex(Side>0?TEXT("lowerarm_l"):TEXT("lowerarm_r"));
        const int32 Hand=Skeleton.FindBoneIndex(Side>0?TEXT("hand_l"):TEXT("hand_r"));
        if(Upper<=0||Lower<=Upper||Hand<=Lower||Hand+15>=Rig.Head||Skeleton.GetParentIndex(Hand)!=Lower||
           Skeleton.GetParentIndex(Lower)!=Upper)return;
        const int32 Clavicle=Skeleton.GetParentIndex(Upper);
        const FVector Start=Live[Upper].GetTranslation();
        auto Curl=[Side](const FVector& E)
        {
            const FVector Rad=E*(UE_DOUBLE_PI/180.);
            return FQuat(FVector::UpVector,Side*Rad.Z)*FQuat(FVector::RightVector,Side*Rad.Y)*
                   FQuat(FVector::ForwardVector,Rad.X);
        };
        const FVector Wrist=Palm+FVector(Side*(Span+Fit.Width),-Fit.Depth,Fit.Height);
        const FVector U=Ref[Lower].GetTranslation()-Ref[Upper].GetTranslation();
        const FVector L=Ref[Hand].GetTranslation()-Ref[Lower].GetTranslation();
        const double A=U.Size(),B=L.Size();
        const FVector D=(Wrist-Start).GetSafeNormal(1.e-6,FVector::RightVector);
        const double Range=FMath::Clamp(FVector::Dist(Wrist,Start),FMath::Abs(A-B)+.2,A+B-.17);
        const double Mid=(Range*Range+A*A-B*B)/(2.*Range);
        const FVector Pole(.78*Side,-.61,-.88);
        const FVector Out=FVector::VectorPlaneProject(Pole,D).GetSafeNormal(1.e-6,FVector::DownVector);
        const FVector Elbow=Start+Mid*D+Out*FMath::Sqrt(FMath::Max(0.,A*A-Mid*Mid));
        const FVector End=Start+Range*D;
        const FVector Source=FVector::CrossProduct(U,L).GetSafeNormal();
        const FVector Target=FVector::CrossProduct(Elbow-Start,End-Elbow).GetSafeNormal();
        const FQuat Arm=Basis(Elbow-Start,Target)*Basis(U,Source).Inverse()*Ref[Upper].GetRotation();
        const FQuat Fore=Basis(End-Elbow,Target)*Basis(L,Source).Inverse()*Ref[Lower].GetRotation();
        const FQuat Grip=Curl(Fit.Palm)*Ref[Hand].GetRotation();
        const int32 Thumb=Skeleton.FindBoneIndex(Side>0?TEXT("thumb_01_l"):TEXT("thumb_01_r"));
        auto Ease=[&](int32 Bone,const FQuat& R)
        {
            Local[Bone].SetRotation(FQuat::Slerp(Local[Bone].GetRotation(),R,Alpha).GetNormalized());
        };
        Ease(Upper,Live[Clavicle].GetRotation().Inverse()*Arm);
        Ease(Lower,Arm.Inverse()*Fore);
        Ease(Hand,Fore.Inverse()*Grip);
        for(int32 J=Hand+1;J<=Hand+15;++J)
        {
            FQuat Reg(Rig.Examine.At(Pose,Rig.Joints,J).GetRotation());
            if(J==Thumb)Reg=Ref[Hand].GetRotation().Inverse()*Curl(Fit.Thumb)*Ref[Hand].GetRotation()*Reg;
            Ease(J,Reg);
        }
        const FTransform Solved=Local[Hand]*Local[Lower]*Local[Upper]*Live[Clavicle];
        Miss=FMath::Max(Miss,FVector::Dist(Wrist,Solved.GetTranslation()));
    }
    if(Holding&&Alpha>.999&&Palm.Y>29.&&Palm.Y<56.&&FMath::Abs(Palm.X)<6.)
    {
        ++GripPoses;
        GripMiss=FMath::Max(GripMiss,Miss);
    }
    // In first person the small inherited scarf is part of the head chain.
    // Hide it with the head to keep it clear of the lens.
    if(!Pawn->bShoulder||Pawn->bFocus||Pawn->Arm<67.f)
        Local[Rig.Neck].SetScale3D(FVector(.0001));
}

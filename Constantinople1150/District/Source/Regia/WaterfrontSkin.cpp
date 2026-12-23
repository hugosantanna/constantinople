#include "WaterfrontSkin.h"
#include "WaterfrontHem.h"
#include "Misc/FileHelper.h"
#include "Components/ChildActorComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GroomComponent.h"
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"
#include "Misc/PackageName.h"

namespace Waterfront
{
    static const FName Fallback(TEXT("WaterfrontFallback"));

    bool Available()
    {
        static const bool Enabled=FApp::CanEverRender()&&!GUsingNullRHI&&
            !FParse::Param(FCommandLine::Get(),TEXT("OriginalTraveller"))&&
            !FParse::Param(FCommandLine::Get(),TEXT("TrialPortrait"))&&
            FPackageName::DoesPackageExist(TEXT("/Game/WaterfrontDev/Resident_1150/BP_Waterfront"));
        return Enabled;
    }

    FName DriverJoint(FName Target)
    {
        // The imported skeleton looks down -Y. Turning it towards +Y
        // exchanges the location of each pair of limbs. The eight hem
        // controls start at the front centre and run round the waist.
        const FString Name=Target.ToString();
        if(Name.EndsWith(TEXT("_l")))return FName(*(Name.LeftChop(2)+TEXT("_r")));
        if(Name.EndsWith(TEXT("_r")))return FName(*(Name.LeftChop(2)+TEXT("_l")));
        if(Name.StartsWith(TEXT("fold_"))&&Name.Len()==6&&Name[5]>='0'&&Name[5]<='7')
        {
            const int32 Index=Name[5]-'0';
            return FName(*FString::Printf(TEXT("fold_%d"),(8-Index)%8));
        }
        return Target;
    }

    // The traveller's compact chains end in eight siblings of the thighs.
    // Other body layouts keep their own authored movement.
    constexpr int32 Hips=1,Shoulder=24,Arm=25,Wrist=27,ArmEnd=43,Left=45,Right=49,FirstFold=57,EndFold=FirstFold+8;

    bool HasHem(const FReferenceSkeleton& Source)
    {
        if(Source.GetNum()<EndFold||Source.GetBoneName(Hips)!="pelvis")return false;
        if(Source.GetBoneName(Shoulder)!="clavicle_r"||Source.GetBoneName(Arm)!="upperarm_r"||
           Source.GetBoneName(Wrist)!="hand_r"||Source.GetParentIndex(Arm)!=Shoulder||
           Source.GetBoneName(ArmEnd)!="neck_01")return false;
        for(int32 J=Arm+1;J<ArmEnd;++J)
            if(Source.GetParentIndex(J)<Arm||Source.GetParentIndex(J)>=J)return false;
        for(int32 J:{Left,Right})
        {
            if(Source.GetBoneName(J)!=(J==Left?"thigh_l":"thigh_r")||
               Source.GetBoneName(J+1)!=(J==Left?"calf_l":"calf_r")||
               Source.GetBoneName(J+2)!=(J==Left?"foot_l":"foot_r")||
               Source.GetParentIndex(J)!=Hips||Source.GetParentIndex(J+1)!=J||
               Source.GetParentIndex(J+2)!=J+1)return false;
        }
        for(int32 J=FirstFold;J<EndFold;++J)
            if(Source.GetParentIndex(J)!=Hips||
               Source.GetBoneName(J)!=FName(*FString::Printf(TEXT("fold_%d"),J-FirstFold)))return false;
        return true;
    }

    void FitHem(const TArray<FTransform>& Local,double Walking,FTransform* Out)
    {
        const auto Leg=[&](int32 J,double Side)
        {
            const FQuat Thigh=Local[J].GetRotation();
            const FVector U=Thigh.RotateVector(Local[J+1].GetTranslation());
            const FVector V=-(Thigh*Local[J+1].GetRotation()).RotateVector(Local[J+2].GetTranslation());
            return WaterfrontHem::Measure(U.X,U.Y,U.Z,V.Y,V.Z,Side);
        };
        const auto L=Leg(Left,1.),R=Leg(Right,-1.);
        const double Blend=WaterfrontHem::Weight(Walking);
        for(int32 I=0;I<8;++I)
        {
            const auto F=WaterfrontHem::Fit(I,L,R);
            const FQuat Q=FQuat(FVector::XAxisVector,F.Pitch)*FQuat(FVector::YAxisVector,F.Tilt);
            Out[I]=Local[FirstFold+I];
            Out[I].SetRotation(FQuat::FastLerp(Out[I].GetRotation(),Q,Blend).GetNormalized());
            Out[I].AddToTranslation(FVector(F.X,F.Y,F.Z)*Blend);
        }
    }

    FQuat GuideHand(const TArray<FTransform>& Base,float Walking)
    {
        const auto& Pelvis=Base[Hips];
        const auto Hand=Pelvis.InverseTransformPosition(Base[Wrist].GetTranslation());
        const auto Guide=WaterfrontHem::ClearPouch(Hand.X,Hand.Y,Walking);
        const FQuat Offset=FQuat(FVector::XAxisVector,Guide.Forward)*FQuat(FVector::YAxisVector,Guide.Out);
        const auto Q=Pelvis.GetRotation();
        return Q*Offset*Q.Inverse();
    }

    // Capture post-footplant local joints for Blender alongside the run's
    // screenshots. No recording or filesystem activity during normal play.
    bool TraceRun()
    {
        FString Route;
        return FParse::Value(FCommandLine::Get(),TEXT("RegiaTest="),Route)&&Route==TEXT("AvatarRun");
    }

    void SavePose(const UPoseableMeshComponent& Original,const FTransform* Folds,
                  const FQuat& Guide,float Walking,int32& Frame)
    {
        if(Frame<0||Frame>=4096)return;
        FString Line;
        Line.Reserve(6500);
        if(!Frame)
        {
            const auto& Rig=Original.GetSkinnedAsset()->GetRefSkeleton();
            Line=TEXT("seconds,walking");
            for(int32 J=0;J<EndFold;++J)Line+=TEXT(",")+Rig.GetBoneName(J).ToString();
            Line+=TEXT("\n");
        }
        Line.Appendf(TEXT("%.6f,%.6f"),double(Original.GetWorld()->GetTimeSeconds()),double(Walking));
        for(int32 J=0;J<EndFold;++J)
        {
            const auto& T=(Folds&&J>=FirstFold)?Folds[J-FirstFold]:Original.BoneSpaceTransforms[J];
            FQuat Q=T.GetRotation();
            if(J==Arm)
            {
                const FQuat Parent=Original.GetComponentSpaceTransforms()[Shoulder].GetRotation();
                Q=Parent.Inverse()*Guide*Parent*Q;
            }
            const auto P=T.GetTranslation();
            Line.Appendf(TEXT(",%.8f %.8f %.8f %.8f %.6f %.6f %.6f"),Q.X,Q.Y,Q.Z,Q.W,P.X,P.Y,P.Z);
        }
        Line+=TEXT("\n");
        const FString File=FPaths::ProjectSavedDir()/TEXT("DistrictReview/AvatarRun/Waterfront.csv");
        if(FFileHelper::SaveStringToFile(Line,*File,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,
            &IFileManager::Get(),Frame?uint32(FILEWRITE_Append):0u))++Frame;
        else Frame=-1;
    }

    TArray<FQuat> RestRotations(const FReferenceSkeleton& Bones)
    {
        TArray<FQuat> Result;
        Result.Reserve(Bones.GetNum());
        for(int32 I=0;I<Bones.GetNum();++I)
        {
            const int32 Parent=Bones.GetParentIndex(I);
            const FQuat Local=Bones.GetRefBonePose()[I].GetRotation();
            Result.Add(Parent==INDEX_NONE?Local:Result[Parent]*Local);
        }
        return Result;
    }
}

UWaterfrontSkin* UWaterfrontSkin::Find(const UPoseableMeshComponent& Original)
{
    for(USceneComponent* Child:Original.GetAttachChildren())
        if(auto* Skin=Cast<UWaterfrontSkin>(Child))return Skin;
    return nullptr;
}

void UWaterfrontSkin::Fit(UPoseableMeshComponent& Original,float Walking,bool bFreeHand)
{
    if(!Waterfront::Available()||Original.ComponentHasTag(Waterfront::Fallback))return;
    auto* Skin=Find(Original);
    if(!Skin)
    {
        auto* Asset=LoadClass<AActor>(nullptr,
            TEXT("/Game/WaterfrontDev/Resident_1150/BP_Waterfront.BP_Waterfront_C"));
        Skin=NewObject<UWaterfrontSkin>(Original.GetOwner());
        Skin->SetupAttachment(&Original);
        Skin->SetMobility(EComponentMobility::Movable);
        Skin->RegisterComponent();
        if(!Asset||!Skin->Install(Original,Asset))
        {
            UE_LOG(LogTemp,Warning,TEXT("REGIA Waterfront failed to fit. Keeping the original visitor."));
            Skin->RemoveParts();
            Original.ComponentTags.AddUnique(Waterfront::Fallback);
            return;
        }
    }
    Skin->Pose(Original,Walking,bFreeHand);
    Skin->SetShown(Original.IsVisible());
}

bool UWaterfrontSkin::Install(UPoseableMeshComponent& Original,UClass* Asset)
{
    Slot=NewObject<UChildActorComponent>(GetOwner());
    Slot->SetupAttachment(this);
    Slot->SetMobility(EComponentMobility::Movable);
    Slot->SetChildActorClass(Asset);
    Slot->RegisterComponent();
    AActor* Person=Slot->GetChildActor();
    if(!Person)return false;
    Person->SetActorHiddenInGame(true);
    Person->SetActorEnableCollision(false);
    Model=Person->FindComponentByClass<USkeletalMeshComponent>();
    TInlineComponentArray<UGroomComponent*> Hair(Person);
    if(!Model||!Model->GetSkeletalMeshAsset()||Hair.Num()!=8)return false;
    const auto& Source=Original.GetSkinnedAsset()->GetRefSkeleton();
    const auto& Target=Model->GetSkeletalMeshAsset()->GetRefSkeleton();
    const auto SourceRef=Waterfront::RestRotations(Source);
    TargetRef=Waterfront::RestRotations(Target);
    Neck=Source.FindBoneIndex(TEXT("neck_01"));
    if(Neck==INDEX_NONE||Target.GetNum()!=65)return false;
    bHasHem=Waterfront::HasHem(Source);
    if(bHasHem&&Waterfront::TraceRun())RunFrame=0;
    Components.SetNum(Target.GetNum());
    int32 Mapped=0;
    for(int32 I=0;I<Target.GetNum();++I)
    {
        const FName Name=Target.GetBoneName(I);
        const int32 Index=Source.FindBoneIndex(Waterfront::DriverJoint(Name));
        if(Index!=INDEX_NONE)++Mapped;
        else if(!Name.ToString().StartsWith(TEXT("fold_"))&&!Name.ToString().StartsWith(TEXT("globe_"))&&
                !Name.ToString().StartsWith(TEXT("lid_")))
        {
            UE_LOG(LogTemp,Warning,TEXT("REGIA Waterfront missing joint %s"),*Name.ToString());
            return false;
        }
        SourceJoint.Add(Index);
        SourceRefInverse.Add(Index==INDEX_NONE?FQuat::Identity:SourceRef[Index].Inverse());
    }
    // Rotate the actor and conjugate its pose by the same half turn.
    // Keep the cheek mark, pouch, hair and tangent basis on the authored side.
    SetRelativeRotation(FRotator(0.,180.,0.));
    Driver=NewObject<UPoseableMeshComponent>(GetOwner());
    Driver->SetupAttachment(this);
    Driver->SetMobility(EComponentMobility::Movable);
    Driver->SetCanEverAffectNavigation(false);
    Driver->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Driver->SetGenerateOverlapEvents(false);
    Driver->SetVisibility(false);
    Driver->SetCastShadow(false);
    Driver->SetSkinnedAssetAndUpdate(Model->GetSkeletalMeshAsset());
    Driver->RegisterComponent();
    Driver->SetComponentTickEnabled(false);
    if(Driver->BoneSpaceTransforms.Num()!=Target.GetNum())return false;
    Model->Stop();
    Model->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Model->SetCanEverAffectNavigation(false);
    Model->SetLightingChannels(true,true,false);
    Model->SetBoundsScale(1.55f);
    Model->SetLeaderPoseComponent(Driver,true);
    for(auto* Groom:Hair)
    {
        Groom->SetCanEverAffectNavigation(false);
        Groom->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Groom->SetLightingChannels(true,true,false);
    }
    // Preserve the animated hand-off prop on the original, longer rig.
    // Only cover the previous outfit once the replacement passed every check.
    for(int32 I=0;I<Original.GetNumMaterials();++I)
    {
        const auto* M=Original.GetMaterial(I);
        const FString Name=M?M->GetName():FString();
        const bool Prop=Name.Contains(TEXT("HeldHotCrust"))||Name.Contains(TEXT("HeldWheaten"));
        for(int32 L=0;L<Original.GetNumLODs();++L)Original.ShowMaterialSection(I,INDEX_NONE,Prop,L);
        UE_LOG(LogTemp,Verbose,TEXT("REGIA Waterfront previous material %s prop=%d"),*Name,int(Prop));
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA Waterfront ready %s joints=%d/%d grooms=%d helmet=off"),
           *Original.GetName(),Mapped,Target.GetNum(),Hair.Num());
    return true;
}

void UWaterfrontSkin::Pose(const UPoseableMeshComponent& Original,float Walking,bool bFreeHand)
{
    const auto& Base=Original.GetComponentSpaceTransforms();
    const auto& Bones=Model->GetSkeletalMeshAsset()->GetRefSkeleton();
    FTransform Folds[8];
    const bool Moving=bHasHem&&Walking>.001f;
    if(Moving)Waterfront::FitHem(Original.BoneSpaceTransforms,Walking,Folds);
    const bool Guiding=bHasHem&&bFreeHand;
    const FQuat Adjustment=Guiding?Waterfront::GuideHand(Base,Walking):FQuat::Identity;
    if(RunFrame>=0)Waterfront::SavePose(Original,Moving?Folds:nullptr,Adjustment,Walking,RunFrame);
    for(int32 I=0;I<SourceJoint.Num();++I)
    {
        const int32 J=SourceJoint[I];
        const int32 Parent=Bones.GetParentIndex(I);
        const FName Name=Bones.GetBoneName(I);
        // Keep the eye centres fitted to the new orbital rims, regardless
        // of the source visitor's interocular distance.
        if(J==INDEX_NONE||Name=="globe_l"||Name=="globe_r"||Name=="lid_l"||Name=="lid_r")
        {
            Driver->BoneSpaceTransforms[I]=Bones.GetRefBonePose()[I];
            Components[I]=Driver->BoneSpaceTransforms[I]*Components[Parent];
            continue;
        }
        FTransform Bone=Base[J];
        if(Moving&&J>=Waterfront::FirstFold&&J<Waterfront::EndFold)
            Bone=Folds[J-Waterfront::FirstFold]*Base[Waterfront::Hips];
        if(Guiding&&J>=Waterfront::Arm&&J<Waterfront::ArmEnd)
        {
            const FVector Pivot=Base[Waterfront::Arm].GetTranslation();
            Bone.SetTranslation(Pivot+Adjustment.RotateVector(Bone.GetTranslation()-Pivot));
            Bone.SetRotation(Adjustment*Bone.GetRotation());
        }
        const auto Delta=Bone.GetRotation()*SourceRefInverse[I];
        const FQuat Rotation(-Delta.X,-Delta.Y,Delta.Z,Delta.W);
        const FVector P=Bone.GetTranslation();
        Components[I]=FTransform(Rotation*TargetRef[I],FVector(-P.X,-P.Y,P.Z),Bone.GetScale3D());
        Driver->BoneSpaceTransforms[I]=Parent==INDEX_NONE?Components[I]:
            Components[I].GetRelativeTransform(Components[Parent]);
    }
    Driver->RefreshBoneTransforms();
    SetBlink(GetWorld()->GetTimeSeconds());
    const bool Face=Base[Neck].GetScale3D().Z>.5;
    TInlineComponentArray<UGroomComponent*> Hair(Slot->GetChildActor());
    for(auto* Groom:Hair)if(Groom->IsVisible()!=Face)Groom->SetVisibility(Face);
}

void UWaterfrontSkin::SetBlink(double Seconds)
{
    const double T=FMath::Fmod(Seconds,5.8);
    const double Start=T>3.?4.767:1.567;
    const float Blink=FMath::SmoothStep(-.102f,0.f,float(T-Start))*
        (1.f-FMath::SmoothStep(.017f,.167f,float(T-Start)));
    Model->SetMorphTarget(TEXT("Blink_L"),Blink);
    Model->SetMorphTarget(TEXT("Blink_R"),Blink);
}

void UWaterfrontSkin::SetShown(bool bShow)
{
    if(bShow==VisibleNow)return;
    if(auto* Person=Slot->GetChildActor())Person->SetActorHiddenInGame(!bShow);
    VisibleNow=bShow;
}

void UWaterfrontSkin::SetPigment(const FLinearColor& Colour)
{
    if(Model)Model->SetVectorParameterValueOnMaterials(TEXT("Pigment"),FVector(Colour.R,Colour.G,Colour.B));
}

void UWaterfrontSkin::SetOutline(bool Enabled)
{
    if(Model)Model->SetRenderCustomDepth(Enabled);
}

void UWaterfrontSkin::Show(UPoseableMeshComponent& Original,bool Visible)
{
    if(auto* Skin=Find(Original))Skin->SetShown(Visible);
}

bool UWaterfrontSkin::StudioLighting(UPoseableMeshComponent& Original,double Seconds)
{
    Original.SetLightingChannels(false,true,false);
    if(auto* Skin=Find(Original))
    {
        // Scrubbing to a frame must always produce the same eyelid pose.
        Skin->SetBlink(Seconds);
        Skin->Model->SetLightingChannels(false,true,false);
        TInlineComponentArray<UGroomComponent*> Hair(Skin->Slot->GetChildActor());
        for(auto* Groom:Hair)Groom->SetLightingChannels(false,true,false);
        return true;
    }
    return false;
}

void UWaterfrontSkin::RemoveParts()
{
    if(Slot)Slot->DestroyComponent();
    if(Driver)Driver->DestroyComponent();
    DestroyComponent();
}

void UWaterfrontSkin::Release(UPoseableMeshComponent& Original)
{
    if(auto* Skin=Find(Original))Skin->RemoveParts();
}

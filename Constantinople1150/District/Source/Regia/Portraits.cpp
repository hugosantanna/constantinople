#include "Passers.h"
#include "Animation/AnimSequence.h"
#include "Components/ChildActorComponent.h"
#include "Components/LODSyncComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DistrictMode.h"
#include "Engine/AssetManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/StreamableManager.h"
#include "GroomComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/App.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"

namespace
{
#if WITH_EDITOR
// Development players can share an already assembled local portrait
// library. Mount only the two optional subtrees in the -game process.
// Neither the editor import nor a cook sees these directories.
void TravellerLibrary(const FConfigFile& Local)
{
    FString Library;
    if(!Local.GetString(TEXT("District.Portraits"),TEXT("Library"),Library)||Library.IsEmpty()||
       FPaths::IsRelative(Library))return;
    FPaths::NormalizeDirectoryName(Library);
    for(const TCHAR* Folder:{TEXT("MetaHumans"),TEXT("Bakehouse")})
    {
        const FString Root=FString(TEXT("/Game/"))+Folder+TEXT("/");
        const FString Path=Library/Folder;
        if(FPaths::DirectoryExists(FPaths::ProjectContentDir()/Folder)||
           FPackageName::MountPointExists(Root)||!FPaths::DirectoryExists(Path))continue;
        FPackageName::RegisterMountPoint(Root,Path+TEXT("/"));
    }
}
#endif

FSoftObjectPath LocalAsset(const FString& Package,bool Class=false)
{
    if(!Package.StartsWith(TEXT("/Game/"))||!FPackageName::IsValidLongPackageName(Package)||
        !FPackageName::DoesPackageExist(Package))return {};
    return FSoftObjectPath(Package+TEXT(".")+FPackageName::GetShortName(Package)+(Class?TEXT("_C"):TEXT("")));
}

// The three head sections are independent of the hands in every LOD.
bool CoverOriginal(UPoseableMeshComponent* Body,bool Cover,bool ValidateOnly=false)
{
    // Skin for the wrists is a separate section in every LOD. Never
    // shrink a joint shared by the neck and the tunic.
    TArray<int32,TInlineAllocator<3>> Parts;
    bool Head=false;
    for(int32 I=0;I<Body->GetNumMaterials();++I)
    {
        const auto* Material=Body->GetMaterial(I);
        if(!Material)continue;
        const FString Name=Material->GetName();
        const bool Face=Name.StartsWith(TEXT("MI_PortraitHead_"));
        Head|=Face;
        if(Face||Name==TEXT("MI_Lock")||Name==TEXT("MI_Iris"))Parts.Add(I);
    }
    if(!Head||Parts.Num()!=3)return false;
    if(ValidateOnly)return true;
    for(int32 L=0;L<Body->GetNumLODs();++L)
        for(int32 M:Parts)Body->ShowMaterialSection(M,INDEX_NONE,!Cover,L);
    return true;
}

void WearFrames(AActor* Actor,USkeletalMeshComponent* Face,const FRegiaPortrait& Set)
{
    if(Set.Frames.Num()!=3)return;
    for(const auto& Item:Set.Frames)
        if(!Cast<UStaticMesh>(Item.ResolveObject()))return;
    for(int32 I=0;I<Set.Frames.Num();++I)
    {
        auto* Lens=NewObject<UStaticMeshComponent>(Actor);
        Actor->AddInstanceComponent(Lens);
        Lens->SetStaticMesh(CastChecked<UStaticMesh>(Set.Frames[I].ResolveObject()));
        Lens->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Lens->SetCanEverAffectNavigation(false);
        Lens->SetGenerateOverlapEvents(false);
        Lens->SetCastShadow(I!=2);
        Lens->SetMobility(EComponentMobility::Movable);
        // One set was fitted to the neutral face, the other was made
        // in the space of the head socket.
        if(Set.bSeller)
        {
            Lens->SetupAttachment(Face);
            Lens->SetRelativeLocation(FVector(.035,11.45,175.96));
            Lens->SetRelativeScale3D(FVector(.965,1.,.952));
        }
        else Lens->SetupAttachment(Face,TEXT("head"));
        Lens->RegisterComponent();
    }
}
}

void FRegiaPortrait::Prepare(bool AtCounter,bool Synchronous,bool Player)
{
    bSeller=AtCounter;
    bTraveller=Player;
    bSynchronous=Synchronous;
    const FString Key=Player?TEXT("Traveller"):AtCounter?TEXT("Seller"):TEXT("ClothBuyer");
    FConfigFile Local;
#if WITH_EDITOR
    if(Player&&!IsRunningCommandlet()&&FParse::Param(FCommandLine::Get(),TEXT("game")))
    {
        // The development launch may use an isolated save profile.
        const FString Path=FPaths::ProjectDir()/TEXT("Saved/TrialPortrait.ini");
        if(FPaths::FileExists(Path))
        {
            Local.Read(Path);
            TravellerLibrary(Local);
        }
    }
#endif
    const auto Setting=[&Key,&Local](const TCHAR* Suffix)
    {
        FString Value;
        if(!Local.GetString(TEXT("District.Portraits"),*(Key+Suffix),Value))
            GConfig->GetString(TEXT("District.Portraits"),*(Key+Suffix),Value,GGameIni);
        return Value;
    };
    Blueprint=LocalAsset(Setting(TEXT("Class")),true);
    if(Blueprint.IsNull())return;

    FString Folder=Player?Setting(TEXT("Finishes")):FString();
    if(Folder.IsEmpty())Folder=TEXT("/Game/Bakehouse/Finishes/")+Key;
    const FString Look=Folder+TEXT("/MI_Face_Skin_Baked_LOD");
    for(const TCHAR* L:{TEXT("0"),TEXT("1"),TEXT("2"),TEXT("3"),TEXT("4"),TEXT("5to7")})
    {
        const auto Mat=LocalAsset(Look+L+TEXT("_VT"));
        if(!Mat.IsNull())Finishes.Add(Mat);
    }
    const FString Stem=Player?FString():Setting(TEXT("Frames"));
    if(!Stem.IsEmpty())for(const TCHAR* Name:{TEXT("Acetate"),TEXT("Hardware"),TEXT("Optical")})
    {
        const auto Item=LocalAsset(Stem+Name);
        if(!Item.IsNull())Frames.Add(Item);
    }
    Expression=LocalAsset(Setting(TEXT("Motion")));
}

// Start on the approaches to the shop or the orchard. Keep completed
// requests available for repeat visits. A walk confined to the church
// should never bring in either wardrobe or its facial textures.
void FRegiaPortrait::Request()
{
    if(Blueprint.IsNull()||Finishes.IsEmpty()||bRequested)return;
    bRequested=true;
    TArray<FSoftObjectPath> Assets{Blueprint};
    Assets.Append(Finishes);
    Assets.Append(Frames);
    if(!Expression.IsNull())Assets.Add(Expression);
    auto& Stream=UAssetManager::GetStreamableManager();
    if(bSynchronous)Loading=Stream.RequestSyncLoad(Assets);
    else Loading=Stream.RequestAsyncLoad(Assets);
    UE_LOG(LogTemp,Display,TEXT("REGIA portrait request %s assets=%d synchronous=%d"),
        Label(),Assets.Num(),int(bSynchronous));
}

bool FRegiaPortrait::Ready()const
{
    return Loading.IsValid()&&Loading->HasLoadCompleted()&&!Loading->WasCanceled();
}

void APassers::PreparePortraits()
{
    if(!FApp::CanEverRender()||GetNetMode()==NM_DedicatedServer||
        FParse::Param(FCommandLine::Get(),TEXT("nullrhi"))||
        FParse::Param(FCommandLine::Get(),TEXT("SimpleCrowd")))return;
    const bool Inspection=FParse::Param(FCommandLine::Get(),TEXT("StudyPeople"))||
        FCString::Stristr(FCommandLine::Get(),TEXT("RegiaTest="))!=nullptr;
    // Optional asynchronous path for the same deterministic test inputs.
    const bool Sync=Inspection&&!FParse::Param(FCommandLine::Get(),TEXT("StreamPortraits"));
    if(Inspection&&FParse::Value(FCommandLine::Get(),TEXT("PortraitDelayFrames="),PortraitDelayFrames))
        PortraitDelayFrames=FMath::Clamp(PortraitDelayFrames,0,600);
    CounterLook.Prepare(true,Sync);
    LaneLook.Prepare(false,Sync);
    if(FParse::Param(FCommandLine::Get(),TEXT("TrialPortrait")))
    {
        if(TrialCostume&&HasVisitor())
        {
            TravellerLook.Prepare(false,Sync,true);
            TravellerLook.Request();
        }
        if(!TravellerLook.bRequested)
            UE_LOG(LogTemp,Warning,TEXT("REGIA traveller using standard costume, coat=%d face=%d finishes=%d"),
                int(TrialCostume!=nullptr),int(!TravellerLook.Blueprint.IsNull()),TravellerLook.Finishes.Num());
    }
}

void APassers::DressPortrait(FNeighbour& N,const FRegiaPortrait& Set)
{
    auto* Body=N.Body.Get();
    if(!Body||N.bPortraitFailed||!Set.Ready())return;
    N.bPortraitFailed=true;
    auto* Class=Cast<UClass>(Set.Blueprint.ResolveObject());
    if(!Class||!Class->IsChildOf(AActor::StaticClass())||Rigs[N.Costume].Head==INDEX_NONE)
    {
        UE_LOG(LogTemp,Warning,TEXT("REGIA costume fallback, class=%d head=%d"),int(Class!=nullptr),Rigs[N.Costume].Head);
        return;
    }
    auto* Slot=NewObject<UChildActorComponent>(this);
    Slot->SetupAttachment(RootComponent);
    Slot->SetMobility(EComponentMobility::Movable);
    Slot->SetWorldLocation(N.Location);
    Slot->SetChildActorClass(Class);
    Slot->RegisterComponent();
    auto* Actor=Slot->GetChildActor();
    const auto Discard=[Slot](const TCHAR* Reason)
    {
        UE_LOG(LogTemp,Warning,TEXT("REGIA costume fallback, missing %s"),Reason);
        Slot->DestroyComponent();
    };
    if(!Actor){Discard(TEXT("actor"));return;}
    Actor->SetActorEnableCollision(false);
    // Completion of a package request is earlier than PSO readiness on a
    // cold driver cache. Stage the whole actor, including any spectacles.
    Actor->SetActorHiddenInGame(true);
    USkeletalMeshComponent* Face=nullptr;
    TInlineComponentArray<USkeletalMeshComponent*> Meshes(Actor);
    for(auto* Part:Meshes)
    {
        Part->SetCanEverAffectNavigation(false);
        auto* Mesh=Part->GetSkeletalMeshAsset();
        if(Mesh&&Mesh->GetName().EndsWith(TEXT("_FaceMesh")))Face=Part;
        else
        {
            Part->SetVisibility(false,false);
            Part->SetCastShadow(false);
            Part->SetComponentTickEnabled(false);
        }
    }
    if(!Face){Discard(TEXT("face component"));return;}
    const auto* Mesh=Face->GetSkeletalMeshAsset();
    const auto& Ref=Mesh->GetRefSkeleton();
    int32 Bone=Ref.FindBoneIndex(TEXT("head"));
    if(Bone==INDEX_NONE){Discard(TEXT("head bone"));return;}
    FTransform Bind=FTransform::Identity;
    for(;Bone!=INDEX_NONE;Bone=Ref.GetParentIndex(Bone))Bind*=Ref.GetRefBonePose()[Bone];
    const auto& Faces=Mesh->GetMaterials();
    int32 Matched=0,Required=0;
    for(int32 I=0;I<Faces.Num();++I)
    {
        UMaterialInterface* Base=Faces[I].MaterialInterface;
        if(!Base||!Base->GetName().StartsWith(TEXT("MI_Face_Skin_Baked_")))continue;
        ++Required;
        for(const auto& Path:Set.Finishes)
        {
            if(Path.GetAssetName()!=Base->GetName())continue;
            auto* Finish=Cast<UMaterialInterface>(Path.ResolveObject());
            if(Finish)
            {
                if(auto* Skin=Face->CreateDynamicMaterialInstance(I,Finish))
                {
                    if(Set.bTraveller)
                    {
                        // A small linear lift preserves the original colour
                        // map, scattering, stubble, normals and fine detail.
                        const FName Tint(TEXT("Basecolor Global Multiply Post-Bake"));
                        const auto Pigment=Skin->K2_GetVectorParameterValue(Tint);
                        if(Pigment.R>0.f&&Pigment.G>0.f&&Pigment.B>0.f)
                            Skin->SetVectorParameterValue(Tint,Pigment*FLinearColor(1.10f,1.15f,1.14f,1.f));
                    }
                    N.Collars.Add(Skin);
                    ++Matched;
                }
            }
            break;
        }
    }
    // The stock face reaches down to the shoulders. Only use it after
    // its local neckline material and the split costume are both ready.
    if(Matched!=Required||Matched==0||!CoverOriginal(Body,false,true))
    {
        UE_LOG(LogTemp,Warning,TEXT("REGIA costume fallback, fitted finishes %d/%d"),Matched,Required);
        N.Collars.Reset();
        Slot->DestroyComponent();
        return;
    }
    if(auto* Performance=Cast<UAnimSequence>(Set.Expression.ResolveObject()))
    {
        Face->SetAnimationMode(EAnimationMode::AnimationSingleNode);
        Face->PlayAnimation(Performance,false);
        Face->SetPlayRate(0.f);
        N.bExpression=true;
    }
    Face->SetCastShadow(true);
    if(Set.bTraveller)Face->SetLightingChannels(true,true,false);
    Face->SetBoundsScale(1.48f);
    Face->AddTickPrerequisiteActor(this);
    WearFrames(Actor,Face,Set);
    if(Set.bSeller)
    {
        TInlineComponentArray<UGroomComponent*> Hair(Actor);
        for(auto* Groom:Hair)
        {
            const FString Name=Groom->GetName();
            const bool Beard=Name==TEXT("Beard");
            const bool Lip=Name==TEXT("Mustache");
            if(!Beard&&!Lip&&Name!=TEXT("Eyebrows"))continue;
            if(Beard||Lip)
            {
                Groom->SetHairLengthScaleEnable(true);
                Groom->SetHairLengthScale(Beard?.368f:.802f);
            }
            for(auto& Group:Groom->GroomGroupsDesc)
            {
                Group.HairShadowDensity_Override=true;
                Group.HairShadowDensity=Beard?1.01f:1.24f;
            }
            Groom->SetHairWidth(Beard?.0184f:Lip?.0126f:.030f);
            Groom->SetScalarParameterValueOnMaterials(TEXT("hairMelanin"),Beard?.908f:.99f);
            Groom->SetScalarParameterValueOnMaterials(TEXT("hairRedness"),.034f);
            Groom->SetScalarParameterValueOnMaterials(TEXT("MelaninVariationFine"),.13f);
            Groom->SetScalarParameterValueOnMaterials(TEXT("MelaninVariationRough"),.051f);
            Groom->SetScalarParameterValueOnMaterials(TEXT("RootFade"),Beard?.151f:.105f);
            Groom->SetScalarParameterValueOnMaterials(TEXT("OpacityNear"),Beard?1.4f:1.74f);
            Groom->SetScalarParameterValueOnMaterials(TEXT("OpacityFar"),Beard?1.22f:1.4f);
        }
    }
    const FVector Pivot=Face->GetComponentTransform().GetRelativeTransform(Actor->GetActorTransform()).TransformPosition(Bind.GetLocation());
    const double Size=Set.bSeller?.973:Set.bTraveller?.961:.941;
    const FVector Fit=Set.bSeller?FVector(0.,-.44,-1.43):FVector(0.,-.43,-1.31);
    N.PortraitOffset=FTransform(FQuat::Identity,Fit-Pivot*Size,FVector(Size));
    // Request the pipelines for the final dynamic skin and the grooms.
    // The fallback remains animated until the new set can render together.
    TInlineComponentArray<UPrimitiveComponent*> Parts(Actor);
    for(auto* Part:Parts)
    {
        if(!Part->IsVisible())continue;
        Part->PrecachePSOs();
        Part->CheckPSOPrecachingAndBoostPriority();
    }
    N.PreviewWait=PortraitDelayFrames;
    N.Portrait=Slot;
    N.Face=Face;
    N.bPortraitFailed=false;
    N.NextPose=-1.f;
    N.PortraitLevel=INDEX_NONE;
    UE_LOG(LogTemp,Display,TEXT("REGIA portrait %s fitted finishes=%d frames=%d moving=%d"),
        Set.Label(),Matched,Set.Frames.Num(),int(N.bExpression));
}

void APassers::RemovePortrait(FNeighbour& N)
{
    if(N.bPortraitVisible&&N.Body.IsValid())CoverOriginal(N.Body.Get(),false);
    if(auto* Slot=N.Portrait.Get())Slot->DestroyComponent();
    N.Portrait.Reset();
    N.Face.Reset();
    N.Collars.Reset();
    N.bExpression=false;
    N.bPortraitVisible=false;
    N.NextPose=-1.f;
}

void APassers::PortraitRange(FNeighbour& N,bool Visible,float Range,float Distance)
{
    const float Size=FMath::Min(Range,Distance);
    auto& Set=&N==&Traveller?TravellerLook:N.WorkStation==3?CounterLook:LaneLook;
    if(Visible&&(Range<3700.f||Size<1560.f))Set.Request();
    auto* Slot=N.Portrait.Get();
    if((Slot&&(!Slot->GetChildActor()||!N.Face.IsValid()))||(!Slot&&N.bPortraitVisible))
    {
        RemovePortrait(N);
        Slot=nullptr;
    }
    if(!Visible||Size>1370.f)
    {
        if(Slot)RemovePortrait(N);
        return;
    }
    if(!Slot&&Size<1100.f)DressPortrait(N,Set);
    Slot=N.Portrait.Get();
    if(!Slot||!Slot->GetChildActor())return;
    const int32 Target=Set.bTraveller?(Size<410.f?0:Size<655.f?1:Size<900.f?2:3):
        (Size<235.f?0:Size<418.f?1:Size<680.f?2:3);
    if(Target!=N.PortraitLevel)
    {
        if(auto* Sync=Slot->GetChildActor()->FindComponentByClass<ULODSyncComponent>())
        {
            Sync->ForcedLOD=Target;
            Sync->UpdateLOD();
        }
        N.PortraitLevel=Target;
    }
    auto* Actor=Slot->GetChildActor();
    auto* Face=N.Face.Get();
    if(N.bPortraitVisible)
    {
        // Check after the deferred render-state update. Recover even if
        // the component lost its proxy after a graphics settings change.
        if(Face->GetSceneProxy()||Face->IsRenderStateDirty())return;
        ++MissingPoses;
        RemovePortrait(N);
        return;
    }
    if(N.PreviewWait>0)
    {
        --N.PreviewWait;
        ++WaitingPoses;
        return;
    }
    TInlineComponentArray<UPrimitiveComponent*> Parts(Actor);
    for(auto* Part:Parts)
    {
        if(Part->IsVisible()&&Part->IsPSOPrecaching())
        {
            ++WaitingPoses;
            return;
        }
    }
    auto* Body=N.Body.Get();
    if(!Face->IsRegistered()||!Face->IsVisible()||!Body||!CoverOriginal(Body,true))
    {
        RemovePortrait(N);
        N.bPortraitFailed=true;
        return;
    }
    Actor->SetActorHiddenInGame(false);
    N.bPortraitVisible=true;
    N.NextPose=-1.f;
    if(Set.bTraveller)
    {
        TInlineComponentArray<UGroomComponent*> Grooms(Actor);
        UE_LOG(LogTemp,Display,TEXT("REGIA portrait traveller visible lod=%d grooms=%d finishes=%d moving=%d"),
            N.PortraitLevel,Grooms.Num(),N.Collars.Num(),int(N.bExpression));
    }
    else if(Set.bSeller)++CounterShows;
    else ++LaneShows;
}

void APassers::PosePortrait(FNeighbour& N)
{
    auto* Slot=N.Portrait.Get();
    if(!Slot)return;
    auto Anchor=N.Body->GetSocketTransform(TEXT("head"));
    Anchor.SetScale3D(FVector(N.Scale));
    Slot->SetWorldTransform(N.PortraitOffset*Anchor);
    auto* Face=N.Face.Get();
    if(!Face)return;
    // Meet the shoulder yoke even during the deep reach into the basket.
    // The cheek follows the head. The lower edge of the neck follows
    // the tunic, which uses spine_03 weights, not the head rotation.
    const auto& Frame=Face->GetComponentTransform();
    const auto Spine=N.Body->GetSocketTransform(TEXT("spine_03"));
    const auto Hinge=N.Body->GetSocketLocation(TEXT("neck_01"));
    const auto Seam=Hinge+Spine.TransformVector(FVector(0.,1.16,0.));
    const auto Colour=[](const FVector& V){return FLinearColor(float(V.X),float(V.Y),float(V.Z),0.f);};
    for(const auto& Ref:N.Collars)
    {
        auto* Skin=Ref.Get();
        if(!Skin)continue;
        Skin->SetVectorParameterValue(TEXT("FaceOrigin"),Colour(Frame.GetLocation()));
        Skin->SetVectorParameterValue(TEXT("FaceX"),Colour(Frame.GetScaledAxis(EAxis::X)));
        Skin->SetVectorParameterValue(TEXT("FaceY"),Colour(Frame.GetScaledAxis(EAxis::Y)));
        Skin->SetVectorParameterValue(TEXT("FaceZ"),Colour(Frame.GetScaledAxis(EAxis::Z)));
        Skin->SetVectorParameterValue(TEXT("Seam"),Colour(Seam));
        Skin->SetVectorParameterValue(TEXT("ClothX"),Colour(Spine.GetScaledAxis(EAxis::X)));
        Skin->SetVectorParameterValue(TEXT("ClothY"),Colour(Spine.GetScaledAxis(EAxis::Y)));
        Skin->SetVectorParameterValue(TEXT("ClothZ"),Colour(Spine.GetScaledAxis(EAxis::Z)));
    }
    if(!N.bExpression)return;
    const bool AtCounter=N.WorkStation==3;
    const float T=N.Rest*10.8f;
    float Key=0.f;
    if(&N==&Traveller)
    {
        // The quiet end of the fitted clip has a small glance and blink.
        // Leave the speaking performance with the person at the stall.
        const float Cycle=FMath::Fmod(Time+.6f*FMath::Sin(Time*.39f),3.97f);
        Key=4.84f+FMath::Min(Cycle,2.33f);
    }
    else if(AtCounter)
    {
        // Smile on first contact, glance down during the transfer, then
        // settle while counting the coin. The smaller smile is the thanks.
        if(N.WelcomeTime<3.25f)Key=N.WelcomeTime;
        else if(N.WalkAlpha>.37f)Key=6.35f-.835f*FMath::Cos(2.f*PI*Time*.245f);
        else if(T<1.f)Key=3.f+.58f*T;
        else if(T<2.64f)Key=3.58f+.36f*(T-1.f);
        else if(T<5.6f)Key=4.17f+.68f*(T-2.64f);
        else if(T<6.f)Key=6.18f+2.55f*(T-5.6f);
        else Key=FMath::Min((T-6.f)*1.06f,3.f);
    }
    // A modal conversation renews Speaking every tick. Play the welcome
    // once, then use the idle tail for as long as the visitor stays.
    else if(N.Listening.Rise>0.f)
    {
        const float Age=N.Listening.Age;
        Key=Age<=4.6f?Age:4.6f+FMath::Fmod(Age-4.6f,2.6f);
    }
    else Key=4.6f+2.6f*FMath::Frac(Time*.365f);
    Face->SetPosition(Key,false);
}

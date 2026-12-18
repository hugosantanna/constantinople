#include "CityFabric.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInterface.h"
#if WITH_EDITOR
#include "Animation/Skeleton.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "BoneWeights.h"
#include "Engine/SkinnedAssetCommon.h"
#include "MeshDescription.h"
#include "ReferenceSkeleton.h"
#include "SkeletalMeshAttributes.h"
#include "StaticToSkeletalMeshConverter.h"
#include "AssetCompilingManager.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"
#include "UObject/Package.h"
#endif

USkeletalMesh* UCityFabric::ImportResident(const FString& Name,const FString& File,const TArray<UMaterialInterface*>& Finishes)
{
#if WITH_EDITOR
    using namespace UE::AnimationCore;
    if(Name.IsEmpty() || Finishes.IsEmpty())return nullptr;
    for(TCHAR C:Name)if(!FChar::IsAlnum(C)&&C!='_')return nullptr;
    for(UMaterialInterface* M:Finishes)if(!M)return nullptr;
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*File))return nullptr;
    FMemoryReader Read(Bytes);
    int32 Magic=0,Bones=0,Sections=0,Levels=0;
    Read<<Magic<<Bones<<Sections<<Levels;
    if(Magic!=115071 || Bones<1 || Bones>255 || Sections!=Finishes.Num() || Levels<1 || Levels>4)return nullptr;
    const FString Path=TEXT("/Game/People/");
    UPackage* Package=CreatePackage(*(Path+Name));
    Package->FullyLoad();
    if(auto* Existing=FindObject<USkeletalMesh>(Package,*Name))return Existing;
    const FString RigName=Name+TEXT("_Rig");
    UPackage* JointPackage=CreatePackage(*(Path+RigName));
    JointPackage->FullyLoad();
    if(FindObject<USkeleton>(JointPackage,*RigName))return nullptr;
    const EObjectFlags Flags=RF_Public|RF_Standalone|RF_Transactional;
    auto* Mesh=NewObject<USkeletalMesh>(Package,*Name,Flags);
    auto* Rig=NewObject<USkeleton>(JointPackage,*RigName,Flags);
    {
        FReferenceSkeletonModifier Mod(Rig);
        for(int32 I=0;I<Bones;++I)
        {
            ANSICHAR Label[33]={};
            int32 Parent;
            FVector3f P;
            Read.Serialize(Label,32);
            Read<<Parent;
            Read.Serialize(&P,sizeof P);
            if(Read.IsError() || Label[0]==0 || Parent>=I || Parent< (I>0?0:-1) || P.ContainsNaN())return nullptr;
            const FString Text=ANSI_TO_TCHAR(Label);
            Mod.Add(FMeshBoneInfo(FName(*Text),Text,Parent),FTransform(FVector(P)));
        }
    }
    TArray<FSkeletalMaterial> Materials;
    for(int32 I=0;I<Sections;++I)
    {
        FSkeletalMaterial& Material=Materials.AddDefaulted_GetRef();
        Material.MaterialInterface=Finishes[I];
        Material.MaterialSlotName=Material.ImportedMaterialSlotName=FName(*FString::Printf(TEXT("Garment_%02d"),I));
    }
    struct FCorner
    {
        FVector3f P,N;
        FVector2f UV,Detail;
        uint8 R,G,B,A;
        uint8 Joint[8],Weight[8];
    };
    static_assert(sizeof(FCorner)==60);
    TArray<FMeshDescription> Data;
    Data.SetNum(Levels);
    TArray<const FMeshDescription*> Views;
    for(int32 Level=0;Level<Levels;++Level)
    {
        int32 Vertices=0,Triangles=0;
        Read<<Vertices<<Triangles;
        if(Vertices<3 || Triangles<1 || Read.Tell()+60LL*Vertices+16LL*Triangles>Read.TotalSize())return nullptr;
        FMeshDescription& Desc=Data[Level];
        FSkeletalMeshAttributes Attr(Desc);
        Attr.Register();
        auto UVs=Attr.GetVertexInstanceUVs();
        // The second coordinate pair follows the face through animation.
        // Ordinary clothing continues to use the primary cloth atlas.
        const bool Portrait=Finishes.ContainsByPredicate([](const UMaterialInterface* M)
        { return M->GetName().EndsWith(TEXT("_Near")); });
        UVs.SetNumChannels(Portrait?2:1);
        auto Colours=Attr.GetVertexInstanceColors();
        auto Normals=Attr.GetVertexInstanceNormals();
        auto XYZ=Attr.GetVertexPositions();
        auto Slots=Attr.GetPolygonGroupMaterialSlotNames();
        auto Skin=Attr.GetVertexSkinWeights();
        auto BoneNames=Attr.GetBoneNames();
        auto Parents=Attr.GetBoneParentIndices();
        auto Rest=Attr.GetBonePoses();
        const auto& Ref=Rig->GetReferenceSkeleton();
        for(int32 I=0;I<Bones;++I)
        {
            FBoneID Bone=Attr.CreateBone();
            BoneNames.Set(Bone,Ref.GetRawRefBoneInfo()[I].Name);
            Parents.Set(Bone,Ref.GetRawRefBoneInfo()[I].ParentIndex);
            Rest.Set(Bone,Ref.GetRawRefBonePose()[I]);
        }
        Desc.ReserveNewVertices(Vertices);
        Desc.ReserveNewVertexInstances(Vertices);
        Desc.ReserveNewTriangles(Triangles);
        Desc.ReserveNewPolygons(Triangles);
        Desc.ReserveNewEdges(Triangles*2);
        TArray<FPolygonGroupID> Groups;
        for(const auto& Material:Materials)
        {
            auto Id=Desc.CreatePolygonGroup();
            Slots[Id]=Material.ImportedMaterialSlotName;
            Groups.Add(Id);
        }
        TArray<FVertexInstanceID> Corners;
        Corners.Reserve(Vertices);
        TArray<FBoneWeight,TInlineAllocator<8>> Weights;
        for(int32 I=0;I<Vertices;++I)
        {
            FCorner V;
            Read.Serialize(&V,sizeof V);
            const auto Vertex=Desc.CreateVertex();
            XYZ[Vertex]=V.P*100.f;
            Weights.Reset();
            for(int32 J=0;J<8;++J)if(V.Weight[J]>0)
            {
                if(V.Joint[J]>=Bones)return nullptr;
                Weights.Emplace(V.Joint[J],V.Weight[J]);
            }
            if(Weights.IsEmpty())return nullptr;
            Skin.Set(Vertex,FBoneWeights::Create(MakeArrayView(Weights)));
            const auto Id=Desc.CreateVertexInstance(Vertex);
            Normals[Id]=V.N.GetSafeNormal();
            Colours[Id]=FVector4f(V.R,V.G,V.B,V.A)/255.f;
            UVs.Set(Id,0,V.UV);
            if(Portrait)UVs.Set(Id,1,V.Detail);
            Corners.Add(Id);
        }
        for(int32 I=0;I<Triangles;++I)
        {
            int32 A,B,C,M;
            Read<<A<<B<<C<<M;
            if(!Corners.IsValidIndex(A)||!Corners.IsValidIndex(B)||!Corners.IsValidIndex(C)||!Groups.IsValidIndex(M))return nullptr;
            if(A==B || B==C || C==A)continue;
            FVertexInstanceID Face[3]={Corners[A],Corners[B],Corners[C]};
            Desc.CreateTriangle(Groups[M],MakeArrayView(Face));
        }
        Views.Add(&Desc);
    }
    if(Read.IsError() || !Read.AtEnd())return nullptr;
    Mesh->SetHasVertexColors(true);
    FStaticToSkeletalMeshConverter::FInitializationParams Options;
    Options.Materials=Materials;
    Options.bRecomputeNormals=false;
    Options.bRecomputeTangents=true;
    if(!FStaticToSkeletalMeshConverter::InitializeSkeletalMeshFromMeshDescriptions(Mesh,Views,Rig->GetReferenceSkeleton(),Options))return nullptr;
    FAssetCompilingManager::Get().FinishAllCompilation();
    Mesh->SetSkeleton(Rig);
    Rig->SetPreviewMesh(Mesh);
    Rig->RecreateBoneTree(Mesh);
    const float Thresholds[4]={1.f,.265f,.102f,.051f};
    for(int32 I=0;I<Levels;++I)
    {
        auto* Info=Mesh->GetLODInfo(I);
        if(!Info)return nullptr;
        Info->ScreenSize.Default=Thresholds[I];
        Info->LODHysteresis=Thresholds[I]*.077f;
    }
    Mesh->SetHasVertexColors(true);
    Mesh->PostEditChange();
    FAssetRegistryModule::AssetCreated(Mesh);
    FAssetRegistryModule::AssetCreated(Rig);
    Mesh->MarkPackageDirty();
    Rig->MarkPackageDirty();
    UE_LOG(LogTemp,Display,TEXT("REGIA resident %s bones=%d levels=%d materials=%d"),*Name,Bones,Levels,Sections);
    return Mesh;
#else
    return nullptr;
#endif
}

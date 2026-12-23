#include "CityFabric.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#if WITH_EDITOR
#include "AssetRegistry/AssetRegistryModule.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/ConvexElem.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshCompiler.h"
#include "AssetCompilingManager.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"
#include "UObject/Package.h"
#endif

UStaticMesh* UCityFabric::ImportPiece(const FString& Name,const FString& File,const TArray<UMaterialInterface*>& Finishes,
    bool bNanite,bool bCollision,bool bDistanceField,const TArray<FVector>& HullPoints,const TArray<int32>& HullSizes,int32 ResidentKB)
{
#if WITH_EDITOR
    if(Name.IsEmpty() || !Finishes.Num() || ResidentKB<0 || ResidentKB>4096)return nullptr;
    for(TCHAR C:Name)if(!FChar::IsAlnum(C) && C!='_')return nullptr;
    for(UMaterialInterface* M:Finishes) if(!M)return nullptr;
    // Keep separate legs, cart body and handles hollow between their hulls.
    // Unlike architectural collision, no triangle mesh simulates as a rigid body.
    int32 Offset=0;
    TArray<FKConvexElem> Convex;
    if(HullSizes.Num()>8 || (!HullSizes.IsEmpty() && (bCollision || bNanite)))return nullptr;
    for(const int32 CountInPart : HullSizes)
    {
        if(CountInPart<4 || CountInPart>64 || Offset+CountInPart>HullPoints.Num())return nullptr;
        FKConvexElem& Part=Convex.AddDefaulted_GetRef();
        Part.VertexData.Reserve(CountInPart);
        for(int32 J=0; J<CountInPart; ++J)
        {
            const FVector Point=HullPoints[Offset++];
            if(Point.ContainsNaN())return nullptr;
            Part.VertexData.Add(Point*100.);
        }
        Part.UpdateElemBox();
    }
    if(Offset!=HullPoints.Num())return nullptr;
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*File))return nullptr;
    FMemoryReader Read(Bytes);
    int32 Magic=0,Count=0,Faces=0,SectionCount=0;
    Read<<Magic<<Count<<Faces<<SectionCount;
    if(Magic!=115023 || Count<3 || Faces<1 || SectionCount!=Finishes.Num() ||
        int64(16)+int64(Count)*44+int64(Faces)*16!=Bytes.Num())
    {
        UE_LOG(LogTemp,Error,TEXT("REGIA invalid mesh %s bytes=%d v=%d f=%d sections=%d"),*Name,Bytes.Num(),Count,Faces,SectionCount);
        return nullptr;
    }
    struct FEntry { FVector3f P; FVector3f N; FVector2f UV; FVector2f Meters; uint8 R,G,B,A; };
    static_assert(sizeof(FEntry)==44);
    TArray<FEntry> Entries;
    Entries.SetNumUninitialized(Count);
    Read.Serialize(Entries.GetData(),int64(Count)*44);
    FMeshDescription Desc;
    FStaticMeshAttributes Attr(Desc);
    Attr.Register();
    auto UVs=Attr.GetVertexInstanceUVs();
    UVs.SetNumChannels(2);
    auto Colors=Attr.GetVertexInstanceColors();
    auto Positions=Attr.GetVertexPositions();
    auto Normals=Attr.GetVertexInstanceNormals();
    auto Tangents=Attr.GetVertexInstanceTangents();
    auto Signs=Attr.GetVertexInstanceBinormalSigns();
    TArray<FVector3f> UDir,VDir;
    UDir.SetNumZeroed(Count);
    VDir.SetNumZeroed(Count);
    auto Slots=Attr.GetPolygonGroupMaterialSlotNames();
    Desc.ReserveNewVertices(Count);
    Desc.ReserveNewVertexInstances(Count);
    Desc.ReserveNewTriangles(Faces);
    Desc.ReserveNewPolygons(Faces);
    Desc.ReserveNewEdges(Faces*2);
    TArray<FPolygonGroupID> Groups;
    TArray<FStaticMaterial> Materials;
    for(int32 I=0;I<SectionCount;I++)
    {
        const FName Slot(*FString::Printf(TEXT("Finish_%02d"),I));
        FPolygonGroupID ID=Desc.CreatePolygonGroup();
        Slots[ID]=Slot;
        Groups.Add(ID);
        Materials.Emplace(Finishes[I],Slot,Slot);
    }
    TArray<FVertexInstanceID> Corners;
    Corners.Reserve(Count);
    for(const FEntry& V:Entries)
    {
        const FVertexID Id=Desc.CreateVertex();
        Positions[Id]=V.P*100.f;
        const FVertexInstanceID Inst=Desc.CreateVertexInstance(Id);
        Normals[Inst]=V.N.GetSafeNormal();
        Colors[Inst]=FVector4f(V.R,V.G,V.B,V.A)/255.f;
        UVs.Set(Inst,0,V.UV);
        UVs.Set(Inst,1,V.Meters);
        Corners.Add(Inst);
    }
    for(int32 I=0;I<Faces;I++)
    {
        int32 A,B,C,Section;
        Read<<A<<B<<C<<Section;
        if(!Corners.IsValidIndex(A)||!Corners.IsValidIndex(B)||!Corners.IsValidIndex(C)||!Groups.IsValidIndex(Section))return nullptr;
        if(A==B || A==C || B==C)continue;
        const auto& P=Entries[A];
        const FVector3f X=Entries[B].P-P.P,Y=Entries[C].P-P.P;
        const FVector2f U=Entries[B].UV-P.UV,V=Entries[C].UV-P.UV;
        const float D=U.X*V.Y-U.Y*V.X;
        // Use the sign of the Jacobian. Dividing by the determinant on
        // a tiny inlay can amplify rounding error at the far ends of town.
        if(FMath::Abs(D)>1.e-17f)
        {
            const float Sign=D<0.f?-1.f:1.f;
            const FVector3f T=(X*V.Y-Y*U.Y).GetSafeNormal(1.e-28f)*Sign;
            const FVector3f R=(Y*U.X-X*V.X).GetSafeNormal(1.e-28f)*Sign;
            for(int32 K:{A,B,C}){UDir[K]+=T;VDir[K]+=R;}
        }
        FVertexInstanceID Face[3]={Corners[A],Corners[B],Corners[C]};
        Desc.CreateTriangle(Groups[Section],MakeArrayView(Face));
    }
    int32 NoAxis=0;
    for(int32 I=0;I<Count;++I)
    {
        const auto Inst=Corners[I];
        FVector3f N=Normals[Inst];
        if(N.IsNearlyZero())Normals[Inst]=N=FVector3f::UpVector;
        FVector3f T=UDir[I]-N*(N|UDir[I]);
        if(!T.Normalize(1.e-12f))
        {
            ++NoAxis;
            T=VDir[I]^N;
            if(!T.Normalize(1.e-12f))
                T=((FMath::Abs(N.Z)<.95f?FVector3f::UpVector:FVector3f::ForwardVector)^N).GetSafeNormal();
        }
        Tangents[Inst]=T;
        Signs[Inst]=((N^T)|VDir[I])<0.f?-1.f:1.f;
    }
    if(NoAxis)UE_LOG(LogTemp,Display,TEXT("REGIA %s UV pole fallback %d of %d corners"),*Name,NoAxis,Count);
    const FString PackName=TEXT("/Game/Architecture/")+Name;
    UPackage* Package=CreatePackage(*PackName);
    Package->FullyLoad();
    UStaticMesh* Mesh=FindObject<UStaticMesh>(Package,*Name);
    if(!Mesh)
    {
        Mesh=NewObject<UStaticMesh>(Package,*Name,RF_Public|RF_Standalone|RF_Transactional);
        FAssetRegistryModule::AssetCreated(Mesh);
    }
    else
    {
        FStaticMeshCompilingManager::Get().FinishCompilation({Mesh});
        Mesh->PreEditChange(nullptr);
    }
    Mesh->SetStaticMaterials(Materials);
    if(!Mesh->GetNumSourceModels())Mesh->AddSourceModel();
    FStaticMeshSourceModel& Model=Mesh->GetSourceModel(0);
    auto& Options=Model.BuildSettings;
    Options.bRecomputeNormals=false;
    Options.bRecomputeTangents=false;
    Options.bUseMikkTSpace=false;
    Options.bRemoveDegenerates=true;
    Options.bGenerateLightmapUVs=false;
    Options.bUseFullPrecisionUVs=true;
    Options.bUseHighPrecisionTangentBasis=true;
    Options.DistanceFieldResolutionScale=bDistanceField?1.0f:0.0f;
    auto& Nanite=Mesh->GetNaniteSettings();
    Nanite.bEnabled=bNanite;
    Nanite.TargetMinimumResidencyInKB=bNanite?static_cast<uint32>(ResidentKB):0u;
    Nanite.bExplicitTangents=false;
    Nanite.FallbackTarget=ENaniteFallbackTarget::PercentTriangles;
    Nanite.FallbackPercentTriangles=1.f;
    Nanite.FallbackRelativeError=0.f;
    Mesh->SetLightMapCoordinateIndex(0);
    Mesh->SetLightingGuid();
    Mesh->CreateMeshDescription(0,MoveTemp(Desc));
    Mesh->CommitMeshDescription(0);
    if(!Mesh->GetBodySetup())Mesh->CreateBodySetup();
    auto* Body=Mesh->GetBodySetup();
    Body->CollisionTraceFlag=bCollision?CTF_UseComplexAsSimple:CTF_UseSimpleAsComplex;
    Body->AggGeom.ConvexElems=MoveTemp(Convex);
    Body->bDoubleSidedGeometry=HullSizes.IsEmpty();
    Body->InvalidatePhysicsData();
    Mesh->Build(true);
    Mesh->MarkPackageDirty();
    UE_LOG(LogTemp,Display,TEXT("REGIA piece %s faces=%d nanite=%d collision=%d"),*Name,Faces,bNanite,bCollision);
    return Mesh;
#else
    return nullptr;
#endif
}
void UCityFabric::FinishConstruction()
{
#if WITH_EDITOR
    FAssetCompilingManager::Get().FinishAllCompilation();
#endif
}

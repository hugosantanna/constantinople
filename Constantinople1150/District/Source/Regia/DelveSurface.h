#pragma once
#include "CoreMinimal.h"

struct FDelveView;
class UMaterialInterface;
class UProceduralMeshComponent;

// Both gutter surfaces share one section of the existing FX mesh.
// Only the vault clock advances them, so pause and review stay deterministic.
struct FDelveSurface
{
    void Create(UProceduralMeshComponent& Mesh,int32 Section,UMaterialInterface* Glass);
    void Draw(UProceduralMeshComponent& Mesh,int32 Section,const FDelveView& V);
    static bool Verify(FString& Report);
private:
    void Grid(TArray<int32>& Faces);
    void Flow(const FDelveView& V);
    float Previous=-1.f;
    TArray<FVector> Points,Normals;
    TArray<FColor> Colours;
};

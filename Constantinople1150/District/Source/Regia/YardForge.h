#pragma once
#include "CoreMinimal.h"

class UProceduralMeshComponent;

namespace YardForge
{
    // Actor coordinates. Centimetres, +Z up the shaft, +Y towards the
    // cutting edge, firing line or shield boss. Missiles fly along +Z.
    void Build(UProceduralMeshComponent& Mesh,FName Id);
    double Length(FName Id);
    bool Bow(FName Id);
    bool TwoHands(FName Id);
    bool Launcher(FName Id);
    FVector Nock(FName Id,double Draw);
    FTransform CaseMount(bool Slung=false);
    // Only the spring and string section changes once gear is equipped.
    void Draw(UProceduralMeshComponent& Mesh,FName Id,double Amount);
}

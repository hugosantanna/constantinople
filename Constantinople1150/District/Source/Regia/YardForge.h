#pragma once
#include "CoreMinimal.h"

class UProceduralMeshComponent;
class UMeshComponent;
class AActor;

namespace YardForge
{
    // Actor coordinates. Centimetres, +Z up the shaft, +Y towards the
    // cutting edge, firing line or shield boss. Missiles fly along +Z.
    void Build(UProceduralMeshComponent& Mesh,FName Id);
    // Call only when changing gear. A newly allocated part is returned
    // unregistered so the wearer and the turntable can light it separately.
    UMeshComponent* Equip(AActor& Owner,UMeshComponent* Previous,FName Id);
    constexpr double TwoHandSpacing=25.5;
    double Length(FName Id);
    bool Bow(FName Id);
    bool TwoHands(FName Id);
    bool Launcher(FName Id);
    FVector Nock(FName Id,double Draw);
    FTransform CaseMount(bool Slung=false);
    // Only the spring and string section changes once gear is equipped.
    void Draw(UProceduralMeshComponent& Mesh,FName Id,double Amount);
}

#include "Rows.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"

ARegiaRow::ARegiaRow()
{
    Geometry=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("RepeatedStone"));
    SetRootComponent(Geometry);
    Geometry->SetMobility(EComponentMobility::Static);
    Geometry->SetCanEverAffectNavigation(false);
}
int32 ARegiaRow::Arrange(UStaticMesh* Piece,const TArray<FTransform>& Places,float MaximumDistance,bool bBlock,bool bShadow,bool bProxy)
{
    if(!Piece)return 0;
    Geometry->Modify();
    Geometry->ClearInstances();
    Geometry->SetStaticMesh(Piece);
    Geometry->SetCollisionProfileName(bBlock?TEXT("BlockAll"):TEXT("NoCollision"));
    SetActorEnableCollision(bBlock);
    Geometry->SetCastShadow(bShadow);
    if(bProxy)
    {
        SetActorHiddenInGame(true);
        Geometry->SetVisibility(false);
    }
    if(MaximumDistance>0.f)Geometry->SetCullDistances(0,FMath::RoundToInt(MaximumDistance));
    Geometry->AddInstances(Places,false,true,false);
    return Geometry->GetInstanceCount();
}

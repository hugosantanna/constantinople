#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Rows.generated.h"

class UInstancedStaticMeshComponent;
class UStaticMesh;

/** Repeated building parts share one native instance buffer and culling policy. */
UCLASS()
class ARegiaRow : public AActor
{
    GENERATED_BODY()
public:
    ARegiaRow();
    UPROPERTY(VisibleAnywhere) TObjectPtr<UInstancedStaticMeshComponent> Geometry;
    UFUNCTION(BlueprintCallable, Category="Architecture")
    int32 Arrange(UStaticMesh* Piece,const TArray<FTransform>& Places,float MaximumDistance,bool bBlock,bool bShadow,bool bProxy);
};

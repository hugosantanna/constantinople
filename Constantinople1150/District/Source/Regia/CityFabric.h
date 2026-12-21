#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "CityFabric.generated.h"

class UStaticMesh;
class UMaterialInterface;
class USkeletalMesh;

/** Offline static mesh constructor. Shipping builds only read cooked assets. */
UCLASS()
class UCityFabric : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Architecture")
    static UStaticMesh* ImportPiece(const FString& Name,const FString& File,
        const TArray<UMaterialInterface*>& Finishes,bool bNanite,bool bCollision,bool bDistanceField,
        const TArray<FVector>& HullPoints,const TArray<int32>& HullSizes,int32 ResidentKB=0);

    UFUNCTION(BlueprintCallable, Category="Architecture")
    static void FinishConstruction();

    UFUNCTION(BlueprintCallable, Category="Residents")
    static USkeletalMesh* ImportResident(const FString& Name,const FString& File,const TArray<UMaterialInterface*>& Finishes);
};

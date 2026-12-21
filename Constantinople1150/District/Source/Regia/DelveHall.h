#pragma once

#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"

class AActor;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class UProceduralMeshComponent;
struct FCryptRoom;

// The expedition owns the pawns, movement bounds and interactions. The hall
// supplies only a cutaway, in local centimetres, facing the rising stair.
struct FDelveHall
{
    bool Begin(AActor& Owner,const FVector& Centre,const FCryptRoom* Room=nullptr);
    void Update(float Time,bool Choice,bool Boss,bool Won);
    void Release();
    bool Ready() const;

private:
    TWeakObjectPtr<UProceduralMeshComponent> Hall;
    TWeakObjectPtr<UMaterialInstanceDynamic> Daylight;
    TArray<TWeakObjectPtr<UPointLightComponent>> Lights;
    int32 Theme=INDEX_NONE;
    int32 LastState=INDEX_NONE;
};

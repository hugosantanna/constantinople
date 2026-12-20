#pragma once
#include "CoreMinimal.h"

class APassers;
struct FDelveView;
struct FDelveBatch;

// Hold the last drawn joints for each creature, independent of the
// distance to the camera. Never attach an effect to the nearest enemy.
struct FDelveJoints
{
    FVector Chest=FVector::ZeroVector,Head=FVector::ZeroVector;
    FVector Left=FVector::ZeroVector,Right=FVector::ZeroVector;
    FVector Handle=FVector::ZeroVector,Tip=FVector::ZeroVector;
    bool Held=false;
};

// One retained mesh and two short range lights owned by the cast.
// The view is borrowed for this draw only. Release on leaving the descent.
struct FDelveFX
{
    void Update(APassers& Cast,const FDelveView& V,TConstArrayView<FDelveJoints> Joints);
    void Release();
private:
    TSharedPtr<FDelveBatch> Batch;
};

#pragma once
#include "CoreMinimal.h"

class APassers;
struct FDelveView;
struct FDelveBatch;

// One retained mesh and two short range lights owned by the cast.
// The view is borrowed for this draw only. Release on leaving the descent.
struct FDelveFX
{
    void Update(APassers& Cast,const FDelveView& V,float Dt);
    void Release();
private:
    TSharedPtr<FDelveBatch> Batch;
};

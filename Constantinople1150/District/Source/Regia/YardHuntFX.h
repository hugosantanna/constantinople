#pragma once
#include "CoreMinimal.h"

struct FYard;

// Borrow the combat renderer's existing short strokes and light slots.
// All positions are in world centimetres. The callbacks are synchronous.
namespace YardHuntFX
{
    using FStroke=TFunctionRef<void(FName,FVector,FVector,double)>;
    using FLight=TFunctionRef<void(int32,FName,FVector,float)>;
    void Draw(const FYard& Game,FStroke Stroke,FLight Light);
}

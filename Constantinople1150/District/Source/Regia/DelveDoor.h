#pragma once
#include "CoreMinimal.h"

class AVisitor;
class ADistrictMode;
class APlayerController;
class AHUD;
class UCanvas;

// The optional doorway belongs to the Vines Lane resident. The case, city
// surveys and historical walks never inherit the prompt or its input.
struct FDelveDoor
{
    static bool Here(const ADistrictMode& M,const AVisitor& V);
    static void Guide(const ADistrictMode& M,const AVisitor& V,AHUD& Owner,UCanvas& Canvas);
    static void Rehearse(ADistrictMode& M,AVisitor& V,APlayerController& PC);
};

#pragma once

#include "CoreMinimal.h"

class AHUD;
class UCanvas;
struct FDelveView;

namespace DelveHUD
{
    void Draw(AHUD& Hud,UCanvas& C,const FDelveView& V);
    FName Pick(const FDelveView& V,int32 Width,int32 Height,float X,float Y);
}

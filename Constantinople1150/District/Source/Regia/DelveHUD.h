#pragma once

#include "CoreMinimal.h"

class AHUD;
class UCanvas;
struct FDelveView;
namespace RegiaYardUI { struct FPaint; }

namespace DelveHUD
{
    void Draw(AHUD& Hud,UCanvas& C,const FDelveView& V);
    void StationSign(RegiaYardUI::FPaint& P,int32 Station,float X,float Y,float Size);
    void Door(AHUD& Hud,UCanvas& C,bool Portuguese,bool Home,int32 Metres,bool Ready);
    FName Pick(const FDelveView& V,int32 Width,int32 Height,float X,float Y);
}

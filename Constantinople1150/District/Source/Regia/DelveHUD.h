#pragma once

#include "CoreMinimal.h"

class AHUD;
class UCanvas;
struct FDelveView;
namespace RegiaYardUI { struct FPaint; }

namespace DelveHUD
{
    // The satchel gains a fourth row after a guardian drops a weapon.
    // Reserve its height in both the screen panels and world-space labels.
    constexpr float WeaponRow=32.f,NoticeStep=44.f;
    constexpr float RouteHeight(bool Narrow){return Narrow?178.f:148.f;}
    constexpr float HeadingTop(bool Compact,bool Narrow,float Extra)
    {
        return Narrow?(Compact?96.f:119.f)+Extra:Compact?17.f:18.f;
    }
    constexpr float NoticeTop(bool Compact,bool Narrow,float Extra)
    {
        return (Compact?(Narrow?154.f:97.f):Narrow?209.f:119.f)+Extra;
    }

    void Draw(AHUD& Hud,UCanvas& C,const FDelveView& V);
    void StationSign(RegiaYardUI::FPaint& P,int32 Station,float X,float Y,float Size);
    void Door(AHUD& Hud,UCanvas& C,bool Portuguese,bool Home,int32 Metres,bool Ready);
    bool VerifyIronRail(const FDelveView& Fight,FString& Report);
    FName Pick(const FDelveView& V,int32 Width,int32 Height,float X,float Y);
}

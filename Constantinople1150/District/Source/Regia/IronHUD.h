#pragma once

#include "YardMenuPaint.h"

namespace RegiaYardUI::IronHUD
{
    // Current, maximum, optional recent HP loss as a fraction of the maximum.
    void Basin(FPaint& P,float X,float Y,float Diameter,float Value,float Cap,bool Mana,
        const TCHAR* Caption,float Loss=0.f);
    FTint Stamina(FPaint& P,float X,float Y,float Width,float Value,float Cap);
}

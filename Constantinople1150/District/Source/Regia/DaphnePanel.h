#pragma once

#include "DaphneBoard.h"

class AHUD;
class UCanvas;
namespace DaphneWinch { struct FState; }

namespace DaphnePanel
{
    int32 Pick(const DaphneWinch::FState& State,int32 SX,int32 SY,float PX,float PY);

    // Room is the authored palace room number returned by FState::Route.
    const TCHAR* RouteName(int32 Room,bool Portuguese);
    const TCHAR* Landmark(const DaphneWinch::FState& State,int32 Index,bool Portuguese);
    void Draw(AHUD& Hud,UCanvas& Canvas,const DaphneWinch::FState& State,bool Portuguese,bool Pad,int32 Hover=INDEX_NONE);
}

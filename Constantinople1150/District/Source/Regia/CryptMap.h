#pragma once

class AHUD;
class UCanvas;
struct FDelveView;

namespace CryptMap
{
    // The controller pauses the expedition and owns the return to play.
    void Draw(AHUD& Hud,UCanvas& Canvas,const FDelveView& View);
}

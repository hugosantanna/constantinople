#pragma once

class AHUD;
class UCanvas;
struct FYard;

struct FYardHUD
{
    static void Draw(AHUD& HUD,UCanvas& Canvas,const FYard& Game);
};

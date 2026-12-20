#pragma once

#include "CoreMinimal.h"

class AHUD;
class UCanvas;
struct FYard;
struct FYardCollection;

struct FCollectionDisplay
{
    static void Draw(AHUD& HUD,UCanvas& Canvas,const FYard& Game,
                     const FYardCollection& Collection,int32 Index,bool AutoTurn);
};

#pragma once

#include "CoreMinimal.h"

class ADistrictMode;
class AHUD;
class UCanvas;
struct FChapterRun;

namespace ChapterMap
{
    // Chapter-relative centimetres. The movement bounds, interaction probes
    // and drawing use the same locations, including on a return for names.
    inline const FVector Tags[]={FVector(-540,-416,0),FVector(0,420,0),FVector(525,-412,0)};
    inline const FVector Seal(-350,0,0),Bell(630,120,0),Gate(1700,0,0);
    inline constexpr double RoadStart=-2150.,RoadEnd=1590.,RoadHalf=335.;
    inline constexpr double West=-745.,East=775.,Half=490.;

    // Returns a local destination. Tag is INDEX_NONE for a main objective.
    bool Target(const FChapterRun& Run,const FVector& Local,FVector& To,int32& Tag);
    void Draw(AHUD& H,UCanvas& C,const ADistrictMode& Mode);
}

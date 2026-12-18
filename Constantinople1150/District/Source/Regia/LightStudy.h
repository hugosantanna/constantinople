#pragma once
#include "CoreMinimal.h"

// Day and evening store separate settings. All distances use Unreal cm.
struct FLightStudy
{
    enum EField : int32
    {
        Elevation,Azimuth,Energy,Heat,Width,Sky,Bounce,
        Haze,Beams,Air,Windows,Shop,Flame,SkyCool,
        Bias,Highlights,Shadows,Chroma,Bloom,Contrast,Edge,
        Arm,Across,Height,Drift,CameraTilt,RunWide,PitchLag,
        Count
    };
    static constexpr int32 Rows=7,Pages=Count/Rows;
    static_assert(Count==Pages*Rows);
    struct FSet {float Field[Count]={};};
    struct FPair { FSet Both[2]; };
    FPair Work,Snapshot;
    int32 Page=0,Row=0,Bank=1,Grab=INDEX_NONE;
    int32 Feedback=0;
    float Seconds=0.f,Repeat=0.f;
    bool bOpen=false,bCompare=false,bPending=true;
    FLightStudy();
    float Read(EField Which,bool Dusk)const{return (bCompare?Snapshot:Work).Both[int32(Dusk)].Field[Which];}
    void Preset(int32 Index);
    bool Store(const FString& File) const;
    bool Restore(const FString& File);
};

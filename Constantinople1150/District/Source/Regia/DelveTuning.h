#pragma once
#include "CoreMinimal.h"

class AHUD;
class UCanvas;
struct FDelveView;

// Session-only controls. Every change applies at the next new action,
// preserving timing and already telegraphed danger on screen.
struct FDelveTuning
{
    enum : int32 { Count=12,Reset=Count,Done };
    struct FCell {int32 Row=INDEX_NONE,Side=0;};
    bool Open=false,Expedition=false;
    static constexpr int32 FirstDisplay=5;
    int32 Focus=0,Speed=100,Power=100,Force=100,Wind=100,Aim=100,Stop=100,Shake=100,Digits=2;
    int32 Compact=1,TrackAction=1,Outline=80,Trails=2;
    // The two diagonals keep adaptive framing on a fixed bearing.
    float Bearing()const{return TrackAction==2?22.f:TrackAction==3?-22.f:0.f;}
    FCell Hover;
    void Change(int32 Row,int32 Direction,int32 Selected,bool Restore);
    FCell Pick(int32 Width,int32 Height,float X,float Y);
    void Draw(AHUD& Hud,UCanvas& Canvas,const FDelveView& V)const;
};

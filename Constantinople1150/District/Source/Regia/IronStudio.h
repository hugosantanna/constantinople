#pragma once
#include "YardStudio.h"

// One canvas for the stage aperture, controller focus, pointer and paint.
// All coordinates are in design units except Pick() and Unit(), which take
// viewport pixels so a resize while dragging cannot use stale widget bounds.
namespace IronStudio
{
enum EAction : int32
{
    BankA=FYardReview::Count,BankB,Less,Value,More,Reset,Save,Load,Back,
    Timeline,Beginning,Previous,Play,Next,Contact,ActionCount
};

struct FBox
{
    float X=0,Y=0,W=0,H=0;
    float CX()const{return X+W*.5f;}
    float CY()const{return Y+H*.5f;}
    bool Contains(float PX,float PY)const{return PX>=X&&PX<X+W&&PY>=Y&&PY<Y+H;}
};

struct FLayout
{
    float K,W,H,Pitch,Dock,Wide;
    explicit FLayout(float SX,float SY):
        K(FMath::Min(SX/1080.f,SY/924.f)),W(K>0?SX/K:1080.f),H(K>0?SY/K:924.f),
        Pitch(31.f+FMath::Min(16.f,(H-924.f)/float(FYardReview::Count))),
        Dock(H-176.f),Wide(FMath::Min(W-426.f,1220.f)){}
    FBox Rail()const{return {14,14,382,H-28};}
    FBox Stage()const{return {412,89,W-426,Dock-98};}
    FBox Header()const{return {Stage().CX()-.5f*Wide,14,Wide,66};}
    FBox Transport()const{return {Header().X,Dock,Wide,162};}
    float EndRows()const{return 188+float(FYardReview::Count)*Pitch;}
    float Ticks(int32 Id)const{return Id==Value?9.f:10.f;}
    FBox Box(int32 Id)const
    {
        if(Id<0||Id>=ActionCount)return {};
        if(Id<FYardReview::Count)
        {
            const int32 Section=Id<FYardReview::Damage?1:Id<FYardReview::Tempo?2:3;
            return {23,113+25*Section+Pitch*Id,364,Pitch-1};
        }
        if(Id<=BankB)return {282.f+51*(Id-BankA),28,46,37};
        if(Id<=More)
        {
            const float Y=EndRows()+42;
            if(Id==Value)return {74,Y,262,39};
            return {Id==Less?28.f:340.f,Y,42,39};
        }
        if(Id<=Load)return {28.f+120*(Id-Reset),H-103,114,42};
        if(Id==Back)return {Header().X+Wide-118,25,106,44};
        const FBox B=Transport();
        if(Id==Timeline)return {B.X+9,Dock+42,Wide-18,34};
        // The same cell always starts, steps or pauses, regardless of whether
        // the caption describes a keyboard, a gamepad or a Portuguese action.
        const float Step=(Wide-24)/10;
        const int32 Start[]={0,2,3,6,7},Length[]={2,1,3,1,3};
        return {B.X+15+Step*Start[Id-Beginning],Dock+82,Step*Length[Id-Beginning]-6,42};
    }
    int32 Pick(float PX,float PY)const
    {
        if(K>0)for(int32 Id=0;Id<ActionCount;++Id)
            if(Box(Id).Contains(PX/K,PY/K))return Id;
        return INDEX_NONE;
    }
    float Position(int32 Id,float Fraction)const
    {
        const FBox B=Box(Id);
        return B.X+Ticks(Id)+(B.W-2*Ticks(Id))*Fraction;
    }
    float Unit(int32 Id,float PX)const
    {
        if(K<=0)return 0;
        const float Left=Position(Id,0);
        return FMath::Clamp((PX/K-Left)/(Position(Id,1)-Left),0.f,1.f);
    }
};
}

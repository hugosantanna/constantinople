#pragma once

#include "CoreMinimal.h"

namespace FolioBout
{
// Direct keys retain their original actions. The six rows are also one
// ordered focus list for the d-pad and keyboard.
enum EChoice : int32 {Return,Again,Gear,Talents,Language,City,Count};

struct FLayout
{
    const float Unit,W,H,X,Y;
    FLayout(int32 SX,int32 SY):Unit(FMath::Min(SX/1072.f,SY/728.f)),
        W(Unit>0?SX/Unit:0),H(Unit>0?SY/Unit:0),X(W*.5f-490),Y(H*.5f-310){}
    float Start()const{return X+643;}
    float Top(int32 I)const{return Y+116+I*70;}
    static constexpr float Width=304.f;
    static constexpr float Height=58.f;
    int32 Pick(float PX,float PY)const
    {
        if(Unit<=0||!(PX>=Start()*Unit&&PX<(Start()+Width)*Unit))return INDEX_NONE;
        for(int32 I=0;I<Count;++I)
            if(PY>=Top(I)*Unit&&PY<(Top(I)+Height)*Unit)return I;
        return INDEX_NONE;
    }
};

struct FFocus
{
    int32 Choice=INDEX_NONE,Hover=INDEX_NONE;
    FVector2D Pointer{-1.,-1.},Probe{-1.,-1.};
    int32 Current(bool Pause)const
    {
        if(Choice!=INDEX_NONE)return Choice;
        if(Hover!=INDEX_NONE)return Hover;
        return Pause?Return:Again;
    }
    void Reset(){Choice=Hover=INDEX_NONE;Pointer=Probe=FVector2D(-1.,-1.);}
};
}

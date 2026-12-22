#pragma once
#include "CoreMinimal.h"

namespace RegiaGuide::Skyline
{
    enum EControl : int32 { Earlier, Later, Tower, Hour, Language, Close, Lever, Count };
    struct FBox
    {
        float X,Y,W,H;
        bool Contains(float U,float V)const{return U>=X&&U<X+W&&V>=Y&&V<Y+H;}
    };
    struct FLayout
    {
        // Preserve a broad strip of visible shoreline above the windlass.
        const float K,W,H;
        FLayout(float Width,float Height):K(FMath::Min(Width/1132.f,Height/870.f)),
            W(K>0?Width/K:0),H(K>0?Height/K:0){}
        FBox Box(int32 Id)const
        {
            if(Id==Lever)return {W*.5f-207,H-163,414,62};
            static constexpr float Starts[]={0,68,136,455,613,797};
            static constexpr float Widths[]={60,60,311,150,176,241};
            return {W*.5f-519+Starts[Id],H-85,Widths[Id],54};
        }
        int32 Pick(float PX,float PY,bool Ready)const
        {
            if(!(K>0))return INDEX_NONE;
            for(int32 I=0;I<(Ready?Count:Lever);++I)
                if(Box(I).Contains(PX/K,PY/K))return I;
            return INDEX_NONE;
        }
    };
}

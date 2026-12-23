#pragma once

#include "CoreMinimal.h"

// The turntable needs the full diagonal of its stage. Keep controls on
// the rails so a long spear cannot cover them when it turns.
namespace FolioTurntable
{
enum EControl : int32 {Previous,Next,Detail,Spin,Reset,Language,Back,Count};

struct FRegion
{
    float X,Y,W,H;
    float CX()const{return X+.5f*W;}
    float CY()const{return Y+.5f*H;}
    bool Contains(float A,float B)const{return A>=X&&B>=Y&&A<X+W&&B<Y+H;}
};

struct FLayout
{
    const float Unit,W,H,Left,Right,Span,Nav;
    const bool Tall;
    FLayout(int32 SX,int32 SY):
        Unit(FMath::Min(SY/900.f,SX/1140.f)),W(Unit>0?SX/Unit:0),H(Unit>0?SY/Unit:0),
        Left(FMath::Max(32.f,W*.5f-918.f)),Right(W-Left),Span(Right-Left),
        Nav(H>=1080?Right-160.f:W*.5f),Tall(H>=1080)
    {}
    float Rail()const{return FMath::Min(963.f,Span*.689f);}
    float Heading()const{return Tall?144.f:101.f;}
    float Footer()const{return Tall?141.f:117.f;}
    FRegion Region(int32 Key)const
    {
        if(Key==Previous||Key==Next)
        {
            const float Offset=FMath::Min(144.f,Span*.087f);
            return {Nav+(Key==Previous?-Offset:Offset)-25.f,Tall?13.f:23.f,50.f,56.f};
        }
        if(Key>=Detail&&Key<=Back)
        {
            const float Step=Rail()/5.f;
            return {Right-Rail()+Step*(Key-Detail)+4,H-(Tall?81.f:63.f),Step-8.f,Tall?60.f:48.f};
        }
        return {0,0,0,0};
    }
    int32 Pick(float PX,float PY)const
    {
        if(Unit<=0||PX<0||PY<0)return INDEX_NONE;
        for(int32 I=0;I<Count;++I)
            if(Region(I).Contains(PX/Unit,PY/Unit))return I;
        return INDEX_NONE;
    }
};
}

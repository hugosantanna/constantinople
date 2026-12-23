#pragma once

#include "CoreMinimal.h"
#include "DaphneWinch.h"

namespace DaphnePanel
{
enum : int32 { Previous=3,Next,Primary,Back,Language };

struct FBox
{
    float X,Y,W,H,Corner;
    float CX()const{return X+.5f*W;}
    float CY()const{return Y+.5f*H;}
    bool Contains(float U,float V,float Corners)const
    {
        const float A=U-X,B=V-Y;
        return A>=0&&B>=0&&A<W&&B<H&&FMath::Min(A,W-A)+FMath::Min(B,H-B)>=
            FMath::Min(Corner*Corners,FMath::Min(W,H)*.5f);
    }
};

// Reconstruct on both draw and input. There is no stale list of rectangles
// after resizing, balancing the drum, changing language or moving a weight.
struct FBoard
{
    const float K,W,OX,OY,Corners;
    FBoard(int32 SX,int32 SY,float Scale):
        K(FMath::Min(SX/760.f,SY/744.f)),W(K>0?FMath::Min(SX/K,1032.f):0),
        OX((SX-W*K)*.5f),OY((SY-744*K)*.5f),Corners(Scale){}
    FBox Lever(int32 I)const
    {
        const float Span=(W-124)/3;
        return {48+I*(Span+14),477,Span,80,9};
    }
    FBox Weight(const DaphneWinch::FState& S,int32 I)const
    {
        return {Lever(I).CX()-43,S.Raised(I)?293.f:372.f,86,74,13};
    }
    FBox Route(int32 I)const
    {
        const float Span=(W-116)*.5f;
        return {48+I*(Span+20),184,Span,388,12};
    }
    float Step()const{return (W-80)*.25f;}
    float KeyX(int32 I)const{return 40+(I+.5f)*Step();}
    FBox Key(int32 Action)const
    {
        if(Action==Previous||Action==Next)return {KeyX(0)-79+34*(Action-Previous),668,28,30,4};
        return {KeyX(Action-Primary+1)-Step()*.5f+5,661,Step()-10,44,6};
    }
    int32 Hit(const DaphneWinch::FState& S,float PX,float PY)const
    {
        if(K<=0||!(PX>=OX&&PY>=OY&&PX<OX+W*K&&PY<OY+744*K))return INDEX_NONE;
        const float X=(PX-OX)/K,Y=(PY-OY)/K;
        if(S.Solved())
        {
            for(int32 I=0;I<2;++I)if(Route(I).Contains(X,Y,Corners))return I;
        }
        else for(int32 I=0;I<3;++I)
            if(Lever(I).Contains(X,Y,Corners)||Weight(S,I).Contains(X,Y,Corners))return I;
        for(int32 I=Previous;I<=Language;++I)if(Key(I).Contains(X,Y,Corners))return I;
        return INDEX_NONE;
    }
};
}

#pragma once
#include "CoreMinimal.h"

// One set of display dimensions for pointer mapping, painting and the
// playable actor's camera. Narrow windows use the space below the actor.
namespace Wardrobe
{
struct FLayout
{
    bool Stacked;
    float Scale,Width,Height;
    FLayout(float X,float Y)
    {
        Stacked=X<Y*1.21f;
        Scale=Stacked?FMath::Min(X/950.f,Y/1060.f):FMath::Min(X/1240.f,Y/900.f);
        Width=FMath::Min(Stacked?1220.f:1860.f,X/Scale);
        Height=Stacked?FMath::Min(1260.f,Y/Scale):900.f;
    }
    float LeftWidth()const{return Stacked?Width*.36f:FMath::Clamp(Width*.244f,300.f,410.f);}
    float Margin()const{return Width*(Stacked?.039f:.044f);}
    float Foot()const{return Height-157.f;}
    float Divider()const{return Stacked?Foot()-326.f:Foot();}
    float StageX()const{return Stacked?.5f*(Width+Margin()+LeftWidth()):.5f*Width;}
    float StageY()const{return Stacked?.5f*(Divider()+74.f):420.f;}
};
}

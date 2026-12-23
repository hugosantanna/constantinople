#pragma once
#include "Folio.h"

// The pause page, city panel and combat controls use the same focus marks.
// Each owner supplies the rectangles from its own live hit layout.
namespace RegiaYardUI::IronSettings
{
struct FRect
{
    float X,Y,W,H;
    float CX()const{return X+.5f*W;}
    float CY()const{return Y+.5f*H;}
    bool Has(float U,float V)const{return U>=X&&U<X+W&&V>=Y&&V<Y+H;}
};

inline void Tab(FPaint& P,const FRect& B,const FString& Name,bool Selected,bool Over)
{
    P.Rect(B.X,B.Y,B.W,B.H,Selected?Mix(Slate,Folio::Wax,.16f):Over?Mix(Slate,Edge,.22f):Slate);
    P.Rect(B.X,B.Y+B.H-(Selected?3.f:1.f),B.W,Selected?3.f:1.f,Selected?Folio::Wax:Edge);
    if(Over)Folio::Border(P,B.X,B.Y,B.W,B.H,Mist);
    P.Mid(Name,B.CX(),B.CY()-1,21,Selected||Over?Light:Mist,B.W-16);
}

inline void Step(FPaint& P,const FRect& B,int32 Direction,bool Active,bool Hot,bool Enabled)
{
    const auto C=Enabled?(Hot||Active?Light:Mist):Smoke;
    P.Rect(B.X,B.Y,B.W,B.H,Hot&&Enabled?Folio::Wax:Fade(Ink,.67f));
    if(Hot||Active)Folio::Border(P,B.X,B.Y,B.W,B.H,Hot&&Enabled?Ivory:Edge);
    const float X=B.CX(),Y=B.CY(),D=Direction*3.5f;
    // A bar at either limit distinguishes disabled directions without colour.
    if(!Enabled)P.Rect(X-5,Y-1,10,2,C);
    else
    {
        P.Line(X-D,Y-7,X+D,Y,C,2.4f);
        P.Line(X+D,Y,X-D,Y+7,C,2.4f);
    }
}

// Ends describe the actual response range, with extra room in the target
// for the thumb at either limit. Both d-pad and mouse use the same stops.
inline void Track(FPaint& P,const FRect& B,float Pad,float At,float Default,bool Active,bool Hot)
{
    const float Start=B.X+Pad,Length=B.W-2*Pad,Y=B.CY();
    const float Stop=Length*FMath::Clamp(At,0.f,1.f);
    const float Reset=Start+Length*FMath::Clamp(Default,0.f,1.f);
    P.Rect(B.X,B.Y,B.W,B.H,Fade(Ink,.71f));
    if(Hot)Folio::Border(P,B.X,B.Y,B.W,B.H,Mist);
    P.Rect(Start,Y-2,Length,4,Edge);
    P.Rect(Start,Y-2,Stop,4,Active?Gold:Mist);
    P.Rect(Reset-1,Y-7,2,14,Smoke);
    P.Rect(Start+Stop-5,Y-9,10,18,Active?Light:Mist);
    P.Rect(Start+Stop-2,Y-6,4,12,Active?Folio::Wax:Slate);
}
}

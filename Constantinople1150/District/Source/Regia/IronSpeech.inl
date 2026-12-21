#pragma once
#include "Folio.h"

// Street, quay and crypt speech use the same reading distance. The live
// speaker stays above the dialogue. Only a reply or a deliberate action
// receives a solid focus treatment. A key legend is not a second button.
namespace RegiaYardUI::IronSpeech
{
inline void Dialogue(FPaint& P,float X,float Y,float W,float H)
{
    P.Gradient(X,Y-30,W,30,Fade(Ink,0),Fade(Ink,.33f));
    Folio::Stone(P,X,Y,W,H,.94f);
    P.Rect(X,Y,W,1,Fade(Mist,.25f));
    P.Gradient(X+24,Y,FMath::Min(W*.4f,245.f),1.4f,Fade(Gold,.8f),Fade(Gold,0),true);
}

inline void Voice(FPaint& P,const FString& Speaker,const FString& Role,float X,float Y,float W)
{
    const float Room=Role.IsEmpty()?W:W-FMath::Min(P.Measure(Role,20),W*.39f)-18;
    const float Name=FMath::Min(P.Measure(Speaker,32),Room);
    P.Label(Speaker,X,Y,32,Gold,Room);
    if(!Role.IsEmpty())P.Label(Role,X+Name+18,Y+3,20,Mist,W-Name-18);
}

inline void Next(FPaint& P,float X,float Y,FTint Tint)
{
    P.Line(X-4,Y-6,X+2,Y,Tint,2);
    P.Line(X+2,Y,X-4,Y+6,Tint,2);
}

// No opaque box around a quest. Keep a quiet field under the entire
// measured line, then let the street show through on the open sides.
inline void Tracker(FPaint& P,float X,float Y,float W,float H)
{
    const float Top=FMath::Max(0.f,Y-11.f),Bottom=Y+H+11;
    const auto Body=Fade(Ink,.85f),Clear=Fade(Ink,0);
    P.Rect(0,Top,X+W,Bottom-Top,Body);
    P.Gradient(X+W,Top,42,Bottom-Top,Body,Clear,true);
    P.Gradient(0,Top-18,X+W,18,Clear,Body);
    P.Gradient(0,Bottom,X+W,18,Body,Clear);
    P.Quad({X+W,Top-18},{X+W+42,Top-18},{X+W+42,Top},{X+W,Top},Clear,Clear,Clear,Body);
    P.Quad({X+W,Bottom},{X+W+42,Bottom},{X+W+42,Bottom+18},{X+W,Bottom+18},Body,Clear,Clear,Clear);
}
}

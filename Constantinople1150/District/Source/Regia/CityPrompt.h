#pragma once
#include "Folio.h"

// One set of action labels for the street, counter, cistern and journey.
// These are key hints for live play. They never request pointer capture.
namespace RegiaStreetUI
{
    using namespace RegiaYardUI;

    inline void Badge(FPaint& P,const FString& Key,float X,float MidY,float W,float Size,float Alpha=1.f)
    {
        const float H=Size*1.54f,Y=MidY-H*.5f;
        P.Gradient(X,Y,W,H,Fade(Pigment(0x3e3d3d),Alpha),Fade(Slate,Alpha));
        Folio::Border(P,X,Y,W,H,Fade(Mist,.44f*Alpha));
        P.Mid(Key,X+.5f*W,MidY,Size,Fade(Light,Alpha),W-9);
    }

    // Feather the edges only. Text needs a consistent floor against
    // both marble in the noon sun and the same street by torchlight.
    inline void Strip(FPaint& P,float X,float Y,float W,float H,float Alpha=1.f)
    {
        const FTint Solid=Fade(Ink,.92f*Alpha),Clear=Fade(Ink,0);
        const float Side=FMath::Min(W*.2f,44.f);
        P.Gradient(X-Side,Y,Side,H,Clear,Solid,true);
        P.Rect(X,Y,W,H,Solid);
        P.Gradient(X+W,Y,Side,H,Solid,Clear,true);
        P.Rule(X,Y,W,Fade(Mist,.38f*Alpha));
    }

    struct FHint
    {
        FString Key,Action;
        FTint Colour=Ivory;
    };

    inline void Prompt(AHUD& Hud,UCanvas& Canvas,const FHint& A,const FHint& B={},const FHint& C={},
                       const FString& Above=FString(),float Raise=0.f)
    {
        const float K=FMath::Min(Canvas.SizeY/900.f,Canvas.SizeX/1060.f);
        if(K<=0||!GEngine||!GEngine->GetMediumFont())return;
        FPaint P(Hud,Canvas,K,Canvas.SizeX*.5f,float(Canvas.SizeY));
        P.UseGuideType();
        P.FineLines=true;
        const FHint* const Parts[]={&A,&B,&C};
        // Fit all three prompts as a group. This keeps the Portuguese
        // right-stick caption aligned when it is wider than its key.
        constexpr float Limit=913.f,Gap=36.f;
        const float Width=(B.Action.IsEmpty()?Limit:C.Action.IsEmpty()?472.f:370.f);
        float Natural=0.f;
        for(const FHint* Part:Parts)if(!Part->Action.IsEmpty())
        {
            if(Natural>0)Natural+=Gap;
            if(!Part->Key.IsEmpty())Natural+=FMath::Clamp(P.Measure(Part->Key,20)+22,36.f,194.f)+13;
            Natural+=FMath::Min(P.Measure(Part->Action,24),Width);
        }
        const float Fit=FMath::Min(1.f,Limit/FMath::Max(Natural,1.f));
        const float Row=Natural*Fit;
        const float W=FMath::Max(Row,FMath::Min(Limit,P.Measure(Above,20)))+48;
        const float Y=-87.f-Raise;
        const float Extra=Above.IsEmpty()?0.f:31.f;
        Strip(P,-W*.5f,Y-31-Extra,W,62+Extra);
        if(Extra)P.Mid(Above,0,Y-32,20,Gold,W-22);
        float X=-.5f*Row;
        for(const FHint* Part:Parts)if(!Part->Action.IsEmpty())
        {
            if(X>-.5f*Row)
            {
                P.Rect(X+.5f*Gap*Fit,Y-12,1,24,Edge);
                X+=Gap*Fit;
            }
            if(!Part->Key.IsEmpty())
            {
                const float Span=FMath::Clamp(P.Measure(Part->Key,20)+22,36.f,194.f)*Fit;
                Badge(P,Part->Key,X,Y,Span,20*Fit);
                X+=Span+13*Fit;
            }
            const float Span=FMath::Min(P.Measure(Part->Action,24),Width)*Fit;
            P.Label(Part->Action,X,Y,24*Fit,Part->Colour,Span);
            X+=Span;
        }
        P.Flush();
    }
}

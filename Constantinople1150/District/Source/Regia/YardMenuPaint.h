#pragma once

#include "CoreMinimal.h"
#include "InterfaceStyle.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "GameFramework/HUD.h"
#include "GlobalRenderResources.h"

#ifndef REGIA_YARD_FONTS
#define REGIA_YARD_FONTS 0
#endif
#if REGIA_YARD_FONTS
#include "YardMenuType.h"
#endif

// A single batch of untextured, translucent geometry behind the text. Keeping
// these marks in canvas space avoids a cooked UI asset dependency and permits
// different aspect ratios, localized labels and a live scene behind the glass.
namespace RegiaYardUI
{
using FTint=FLinearColor;
using FPoint=FVector2D;

static inline FTint Pigment(uint32 Hex,float Alpha=1.f)
{
    FTint C=FLinearColor::FromSRGBColor(FColor(uint8(Hex>>16),uint8(Hex>>8),uint8(Hex)));
    C.A=Alpha;
    return C;
}
static inline FTint Fade(FTint C,float Alpha){C.A*=Alpha;return C;}
static inline FTint Mix(FTint A,FTint B,float T){return A*(1-T)+B*T;}

// Native defaults. A complete, validated preview style may be applied at
// startup. Pre-rendered guide sheets and the harbour miniature keep their pigments.
inline FTint Ivory=Pigment(0xfff4dd);
inline FTint Gold=Pigment(0xf2cd8e);
inline FTint Honey=Pigment(0xe6b064);
inline FTint Brass=Pigment(0xa98049);
inline FTint Ink=Pigment(0x091517);
inline FTint Slate=Pigment(0x172d30);
inline FTint Mist=Pigment(0xb9caca);
inline FTint Smoke=Pigment(0x899e9b);
inline FTint Edge=Pigment(0x927547,.6f);
inline FTint Light=Pigment(0xffedbc);
inline FTint Up=Pigment(0x87e5b8);
inline FTint Down=Pigment(0xf59c83);
inline FTint Azure=Pigment(0x88ceff);
inline FTint Rose=Pigment(0xe67458);
inline float CornerScale=1.f,StrokeScale=1.f;
inline bool Ornament=true;

// Resolve per painter, after the game has validated any launch-time style.
// The original illustrations and the fixed combat resource cues stay local.
static inline FTint PanelTint(uint32 Native,FTint Variant)
{
    return RegiaInterface::Styled()?Variant:Pigment(Native);
}

struct FPaint
{
    struct FLabel
    {
        FString S;
        FTint C;
        float X,Y,Size;
#if REGIA_YARD_FONTS
        float Fit=1;
        bool Heading=false;
#endif
    };

    AHUD& Hud;
    UCanvas& Surface;
    UFont* Font;
    const float Scale,Left,Top;
    float LineHeight=16;
    bool FineLines=false,QuietMarks=false;
    FCanvasTriangleItem Triangles;
    TArray<FLabel> Labels;
#if REGIA_YARD_FONTS
    const FGuideType* Type=nullptr;
#endif
    void UseGuideType(bool Yard=RegiaInterface::IronPolishActive())
    {
        QuietMarks=Yard&&RegiaInterface::WardrobeActive();
#if REGIA_YARD_FONTS
        if(!Type)Type=FGuideType::Get(Yard,QuietMarks);
#endif
    }

    FPaint(AHUD& InHud,UCanvas& InSurface,float S,float X,float Y):
        Hud(InHud),Surface(InSurface),Font(GEngine->GetMediumFont()),Scale(S),Left(X),Top(Y),
        Triangles(FCanvasUVTri{},GWhiteTexture)
    {
        Triangles.BlendMode=SE_BLEND_Translucent;
        Triangles.TriangleList.Reset(4200);
        Labels.Reserve(110);
        float Width=0;
        Hud.GetTextSize(TEXT("Ag"),Width,LineHeight,Font,1);
        LineHeight=FMath::Max(LineHeight,1.f);
    }
    void FlushGeometry()
    {
        if(!Triangles.TriangleList.IsEmpty())Surface.DrawItem(Triangles);
        Triangles.TriangleList.Reset();
    }
    void Flush()
    {
        FlushGeometry();
        for(const auto& L:Labels)
        {
#if REGIA_YARD_FONTS
            if(Type){Type->Draw(Surface,L.S,L.C,L.X,L.Y,L.Size,L.Heading,L.Fit);continue;}
#endif
            Hud.DrawText(L.S,L.C,L.X,L.Y,Font,L.Size);
        }
        Labels.Reset();
    }
    FPoint Screen(FPoint P)const{return FPoint(Left+P.X*Scale,Top+P.Y*Scale);}
    void Triangle(FPoint A,FPoint B,FPoint C,FTint CA,FTint CB,FTint CC)
    {
        auto& T=Triangles.TriangleList.AddDefaulted_GetRef();
        T.V0_Pos=Screen(A);T.V1_Pos=Screen(B);T.V2_Pos=Screen(C);
        T.V0_Color=CA;T.V1_Color=CB;T.V2_Color=CC;
    }
    void Tri(FPoint A,FPoint B,FPoint C,FTint Color){Triangle(A,B,C,Color,Color,Color);}
    void Quad(FPoint A,FPoint B,FPoint C,FPoint D,FTint CA,FTint CB,FTint CC,FTint CD)
    {
        Triangle(A,B,C,CA,CB,CC);
        Triangle(A,C,D,CA,CC,CD);
    }
    void Gradient(float X,float Y,float W,float H,FTint A,FTint B,bool Horizontal=false)
    {
        if(W<=0||H<=0)return;
        Quad({X,Y},{X+W,Y},{X+W,Y+H},{X,Y+H},A,Horizontal?B:A,B,Horizontal?A:B);
    }
    void Rect(float X,float Y,float W,float H,FTint C){Gradient(X,Y,W,H,C,C);}
    void Line(float X,float Y,float U,float V,FTint C,float Thickness=1.f)
    {
        const FPoint Normal=FPoint(Y-V,U-X).GetSafeNormal();
        const float Radius=.5f*FMath::Max(Thickness,.85f/Scale);
        const FPoint A(X,Y),B(U,V);
        if(!FineLines)
        {
            const FPoint D=Normal*Radius;
            Quad(A-D,B-D,B+D,A+D,C,C,C,C);
            return;
        }
        // Canvas triangles have no edge AA. Exchange one physical pixel
        // across the two edges for a coverage ramp, including diagonal rules.
        const float Feather=.5f/Scale;
        const FPoint Outside=Normal*(Radius+Feather);
        const FPoint Inside=Normal*FMath::Max(0.f,Radius-Feather);
        const FTint Peak=Fade(C,FMath::Min(1.f,2*Radius*Scale)),Clear=Fade(C,0);
        Quad(A-Outside,B-Outside,B-Inside,A-Inside,Clear,Clear,Peak,Peak);
        if(Radius>Feather)Quad(A-Inside,B-Inside,B+Inside,A+Inside,C,C,C,C);
        Quad(A+Inside,B+Inside,B+Outside,A+Outside,Peak,Peak,Clear,Clear);
    }
    void Cut(float X,float Y,float W,float H,FTint A,FTint B,float R=7)
    {
        R=FMath::Min(R*CornerScale,FMath::Min(W,H)*.5f);
        if(H<=0||W<=0)return;
        const auto C=Mix(A,B,R/H),D=Mix(A,B,1-R/H);
        Quad({X+R,Y},{X+W-R,Y},{X+W,Y+R},{X,Y+R},A,A,C,C);
        Gradient(X,Y+R,W,H-2*R,C,D);
        Quad({X,Y+H-R},{X+W,Y+H-R},{X+W-R,Y+H},{X+R,Y+H},D,D,B,B);
    }
    void Plate(float X,float Y,float W,float H,FTint Border,FTint Body,float Corner=7,float Stroke=1.2f)
    {
        Stroke*=StrokeScale;
        Cut(X,Y,W,H,Border,Border,Corner);
        Cut(X+Stroke,Y+Stroke,W-2*Stroke,H-2*Stroke,Mix(Body,Slate,.25f),Body,FMath::Max(0.f,Corner-.55f*Stroke));
    }
    void Diamond(float X,float Y,float R,FTint C,float K=1)
    {
        Quad({X,Y-R*K},{X+R,Y},{X,Y+R*K},{X-R,Y},C,C,C,C);
    }
    void Star(float X,float Y,float R,FTint Color)
    {
        Diamond(X,Y,R*.29f,Color,3.55f);
        Tri({X-R,Y},{X+R,Y},{X,Y-.28f*R},Color);
        Tri({X-R,Y},{X+R,Y},{X,Y+.28f*R},Color);
        for(const int32 I:{-1,1})for(const int32 J:{-1,1})
            Tri({X+I*R*.68f,Y+J*R*.68f},{X+I*R*.27f,Y},{X,Y+J*R*.27f},Color);
        Diamond(X,Y,R*.23f,Ink);
    }
    void Disk(float X,float Y,float R,FTint Middle,FTint Outer,int32 Sides=22,float Aspect=1)
    {
        FPoint A(X+R,Y);
        for(int32 I=1;I<=Sides;++I)
        {
            const float Angle=I*(2.f*PI/Sides);
            const FPoint B(X+R*FMath::Cos(Angle),Y+Aspect*R*FMath::Sin(Angle));
            Triangle({X,Y},A,B,Middle,Outer,Outer);
            A=B;
        }
    }
    void Arc(float X,float Y,float R,float Start,float End,FTint C,float T=1.3f,int32 Steps=24)
    {
        const float A=FMath::DegreesToRadians(Start);
        float U=X+R*FMath::Cos(A),V=Y+R*FMath::Sin(A);
        for(int32 I=1;I<=Steps;++I)
        {
            const float Angle=FMath::DegreesToRadians(Start+(End-Start)*I/Steps);
            const float M=X+R*FMath::Cos(Angle),N=Y+R*FMath::Sin(Angle);
            Line(U,V,M,N,C,T);
            U=M;V=N;
        }
    }
    void Rule(float X,float Y,float W,FTint C=Edge)
    {
        const float H=FMath::Max(1.f,1.f/Scale);
        Gradient(X,Y,W*.5f,H,Fade(C,0),C,true);
        Gradient(X+.5f*W,Y,W*.5f,H,C,Fade(C,0),true);
    }
    void FlowerRule(float X,float Y,float W)
    {
        Rule(X,Y,W,Brass);
        if(!Ornament)return;
        Diamond(X+W*.5f,Y,9,Ink);
        Star(X+W*.5f,Y,8,Gold);
        Diamond(X+W*.5f-14,Y,2,Brass);
        Diamond(X+W*.5f+14,Y,2,Brass);
    }

    float Measure(const FString& S,float Size)const
    {
#if REGIA_YARD_FONTS
        if(Type)
        {
            const auto Face=Type->SizeAt(S,Size,Scale);
            return float(Type->Extent(S,Face.Points,Face.Strong).X)/Scale;
        }
#endif
        float W=0,H=0;
        Hud.GetTextSize(S,W,H,Font,1);
        return W*Size/LineHeight;
    }
    // X is the anchor. Y is the optical centre of the text line.
    void Label(const FString& S,float X,float Y,float Size,FTint C,float Max=0,float Align=0)
    {
        if(S.IsEmpty())return;
#if REGIA_YARD_FONTS
        if(Type)
        {
            const auto Face=Type->SizeAt(S,Size,Scale);
            const auto Dim=Type->Extent(S,Face.Points,Face.Strong);
            const float Fit=Max>0&&Dim.X>Max*Scale?(Max*Scale/float(Dim.X)):1.f;
            Labels.Add(FLabel{S,C,FMath::RoundToFloat(Left+X*Scale-float(Dim.X)*Align*Fit),
                FMath::RoundToFloat(Top+Y*Scale-.5f*float(Dim.Y)*Fit),Face.Points,Fit,Face.Strong});
            return;
        }
#endif
        float W=Measure(S,Size);
        if(Max>0&&W>Max){Size*=Max/W;W=Max;}
        Labels.Add(FLabel{S,C,FMath::RoundToFloat(Left+(X-W*Align)*Scale),
            FMath::RoundToFloat(Top+(Y-Size*.5f)*Scale),Size*Scale/LineHeight});
    }
    void Mid(const FString& S,float X,float Y,float Size,FTint C,float Max=0){Label(S,X,Y,Size,C,Max,.5f);}
    void End(const FString& S,float X,float Y,float Size,FTint C,float Max=0){Label(S,X,Y,Size,C,Max,1);}
    void Paragraph(const FString& S,float X,float Y,float W,float Size,FTint C,int32 Rows=3,bool Center=false)
    {
        TArray<FString> Words;
        S.ParseIntoArrayWS(Words);
        FString Row;
        for(const auto& Word:Words)
        {
            FString Candidate=Row.IsEmpty()?Word:Row+TEXT(" ")+Word;
            if(Rows>1&&!Row.IsEmpty()&&Measure(Candidate,Size)>W)
            {
                Label(Row,X,Y,Size,C,W,Center?.5f:0.f);
                Row=Word;
                Y+=Size+3;
                --Rows;
            }
            else Row=MoveTemp(Candidate);
        }
        Label(Row,X,Y,Size,C,W,Center?.5f:0.f);
    }
};
}

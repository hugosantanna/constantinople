#pragma once

#include "CoreMinimal.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/SlateFontInfo.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"

namespace RegiaYardUI
{
// These are the unmodified variable fonts used by the walking guide. Their
// individual OFL notices travel with the files. No generated font asset, OS
// lookup or online fetch is needed. A minimal build uses the engine font.
struct FGuideType
{
    struct FRun final : FCanvasTextItem
    {
        // UE 5.9 checks UFont::FontCacheType even with an explicit Slate face.
        // Keep a valid runtime font as the cache owner. The same SlateFontInfo
        // then supplies both the Slate measurement service and the glyph draw.
        FRun(const FVector2D& Origin,const FString& String,const FSlateFontInfo& Face,FLinearColor Tint):
            FCanvasTextItem(Origin,FText::FromString(String),GEngine->GetMediumFont(),Tint)
        {
            SlateFontInfo=Face;
        }
        FVector2D Extent()const{return GetTextSize(1.f);}
    };

    TSharedPtr<const FCompositeFont> Title,Body,Figures;
    static TSharedPtr<const FCompositeFont> Open(const TCHAR* File,int32 NamedInstance)
    {
        const FString Path=FPaths::Combine(FPaths::ProjectDir(),TEXT("Art/Reference/Fonts"),File);
        if(!FPaths::FileExists(Path))return nullptr;
        const auto Face=MakeShared<FCompositeFont>(FName("Regular"),Path,EFontHinting::AutoLight,EFontLoadingPolicy::Stream);
        // The FreeType stream reads the named instance from bits 16..30 of
        // the face index. Instance zero would give Extra Light and Light.
        Face->DefaultTypeface.Fonts[0].Font.SetSubFaceIndex(NamedInstance<<16);
        return Face;
    }
    explicit FGuideType(bool Yard=false)
    {
        if(FParse::Param(FCommandLine::Get(),TEXT("YardSystemFont")))return;
        if(Yard)
        {
            Title=Open(TEXT("SourceSerif4/SourceSerif4[opsz,wght].ttf"),4); // Medium
            Figures=Open(TEXT("SourceSans3/SourceSans3[wght].ttf"),5);       // SemiBold, tabular
        }
        else Title=Open(TEXT("CormorantGaramond/CormorantGaramond[wght].ttf"),4); // SemiBold
        Body=Open(TEXT("SourceSans3/SourceSans3[wght].ttf"),4);              // Medium
    }
    static const FGuideType* Get(bool Yard)
    {
        if(!IsInGameThread()||!GEngine)return nullptr;
        const UFont* CacheOwner=GEngine->GetMediumFont();
        if(!CacheOwner||CacheOwner->FontCacheType!=EFontCacheType::Runtime)return nullptr;
        if(Yard)
        {
            static const FGuideType Iron(true);
            if(Iron.Title&&Iron.Body&&Iron.Figures)return &Iron;
        }
        static const FGuideType Faces;
        return Faces.Title.IsValid()&&Faces.Body.IsValid()?&Faces:nullptr;
    }
    // Keep a small number of raster sizes in Slate's glyph cache. Font sizes
    // are points at 96 dpi. The baseline sizes are expressed in canvas units.
    // Large prices, item bonuses and round scores use the same lining
    // figures as the comparison columns. Never send them to a title face.
    bool IsFigure(const FString& S)const
    {
        if(!Figures||S.IsEmpty())return false;
        const int32 Start=(S[0]=='+'||S[0]=='-'||S[0]=='x')?1:0;
        return Start<S.Len()&&FChar::IsDigit(S[Start]);
    }
    bool IsHeading(const FString& S,float Size)const{return Size>=29&&!IsFigure(S);}
    float Points(float Pixels,bool Heading)const
    {
        const float Em=FMath::RoundToFloat(Pixels*(Figures?(Heading?.96f:.95f):(Heading?1.16f:.92f)));
        return .75f*FMath::Clamp(Em,10.f,96.f);
    }
    FSlateFontInfo Info(const FString& S,float PointsSize,bool Heading)const
    {
        return FSlateFontInfo(Heading?Title:IsFigure(S)?Figures:Body,PointsSize);
    }
    FVector2D Extent(const FString& S,float PointsSize,bool Heading)const
    {
        return FRun(FVector2D::ZeroVector,S,Info(S,PointsSize,Heading),FLinearColor::White).Extent();
    }
    void Draw(UCanvas& Canvas,const FString& S,FLinearColor C,float X,float Y,float PointsSize,bool Heading,float Fit)const
    {
        FRun Text({X,Y},S,Info(S,PointsSize,Heading),C);
        Text.Scale=FVector2D(Fit,Fit);
        Canvas.DrawItem(Text);
    }
};
}

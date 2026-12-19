#pragma once

#include "CoreMinimal.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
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
    struct FRun final : FCanvasTextStringViewItem
    {
        using FCanvasTextStringViewItem::FCanvasTextStringViewItem;
        FVector2D Extent()const{return GetTextSize(1.f);}
    };

    TSharedPtr<const FCompositeFont> Title,Body;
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
    FGuideType()
    {
        if(FParse::Param(FCommandLine::Get(),TEXT("YardSystemFont")))return;
        Title=Open(TEXT("CormorantGaramond/CormorantGaramond[wght].ttf"),4); // SemiBold
        Body=Open(TEXT("SourceSans3/SourceSans3[wght].ttf"),4);              // Medium
    }
    static const FGuideType* Get()
    {
        static const FGuideType Faces;
        return Faces.Title.IsValid()&&Faces.Body.IsValid()?&Faces:nullptr;
    }
    // Keep a small number of raster sizes in Slate's glyph cache. Font sizes
    // are points at 96 dpi. The baseline sizes are expressed in canvas units.
    float Points(float Pixels,bool Heading)const
    {
        const float Em=FMath::RoundToFloat(Pixels*(Heading?1.16f:.92f));
        return .75f*FMath::Clamp(Em,10.f,96.f);
    }
    FSlateFontInfo Info(float PointsSize,bool Heading)const
    {
        return FSlateFontInfo(Heading?Title:Body,PointsSize);
    }
    FVector2D Extent(const FString& S,float PointsSize,bool Heading)const
    {
        return FRun(FVector2D::ZeroVector,FStringView(S),Info(PointsSize,Heading),FLinearColor::White).Extent();
    }
    void Draw(UCanvas& Canvas,const FString& S,FLinearColor C,float X,float Y,float PointsSize,bool Heading,float Fit)const
    {
        FRun Text({X,Y},FStringView(S),Info(PointsSize,Heading),C);
        Text.Scale=FVector2D(Fit,Fit);
        Canvas.DrawItem(Text);
    }
};
}

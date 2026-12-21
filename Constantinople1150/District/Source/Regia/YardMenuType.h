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
// These are the unmodified variable fonts used by the guide and yard. Their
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

    TSharedPtr<const FCompositeFont> Title,Body;
    float TitleScale=1.16f,BodyScale=.92f;
    static TSharedPtr<const FCompositeFont> Open(const TCHAR* File,int32 NamedInstance)
    {
        const FString Path=FPaths::Combine(FPaths::ProjectDir(),TEXT("Art/Reference/Fonts"),File);
        if(!FPaths::FileExists(Path))return nullptr;
        const auto Face=MakeShared<FCompositeFont>(FName("Regular"),Path,EFontHinting::AutoLight,EFontLoadingPolicy::Stream);
        // The FreeType stream reads the named instance from bits 16..30 of
        // the face index. Instance zero can give a very light default.
        Face->DefaultTypeface.Fonts[0].Font.SetSubFaceIndex(NamedInstance<<16);
        return Face;
    }
    explicit FGuideType(bool Wardrobe=false)
    {
        if(FParse::Param(FCommandLine::Get(),TEXT("YardSystemFont")))return;
        if(Wardrobe)
        {
            // Commissioner has a taller cap height than the guide heading.
            // Leave its flare, volume and slant axes at their neutral values.
            const auto* Face=TEXT("Commissioner/Commissioner[FLAR,VOLM,slnt,wght].ttf");
            Title=Open(Face,5); // Medium
            Body=Open(Face,4);  // Regular
            TitleScale=.78f;BodyScale=.88f;
            return;
        }
        Title=Open(TEXT("CormorantGaramond/CormorantGaramond[wght].ttf"),4); // SemiBold
        Body=Open(TEXT("SourceSans3/SourceSans3[wght].ttf"),4);              // Medium
    }
    static const FGuideType* Get(bool Wardrobe=false)
    {
        if(!IsInGameThread()||!GEngine)return nullptr;
        const UFont* CacheOwner=GEngine->GetMediumFont();
        if(!CacheOwner||CacheOwner->FontCacheType!=EFontCacheType::Runtime)return nullptr;
        if(Wardrobe)
        {
            static const FGuideType Study(true);
            if(Study.Title.IsValid()&&Study.Body.IsValid())return &Study;
        }
        static const FGuideType Faces;
        return Faces.Title.IsValid()&&Faces.Body.IsValid()?&Faces:nullptr;
    }
    // Keep a small number of raster sizes in Slate's glyph cache. Font sizes
    // are points at 96 dpi. The baseline sizes are expressed in canvas units.
    float Points(float Pixels,bool Heading)const
    {
        const float Em=FMath::RoundToFloat(Pixels*(Heading?TitleScale:BodyScale));
        return .75f*FMath::Clamp(Em,10.f,96.f);
    }
    FSlateFontInfo Info(float PointsSize,bool Heading)const
    {
        return FSlateFontInfo(Heading?Title:Body,PointsSize);
    }
    FVector2D Extent(const FString& S,float PointsSize,bool Heading)const
    {
        return FRun(FVector2D::ZeroVector,S,Info(PointsSize,Heading),FLinearColor::White).Extent();
    }
    void Draw(UCanvas& Canvas,const FString& S,FLinearColor C,float X,float Y,float PointsSize,bool Heading,float Fit)const
    {
        FRun Text({X,Y},S,Info(PointsSize,Heading),C);
        Text.Scale=FVector2D(Fit,Fit);
        Canvas.DrawItem(Text);
    }
};
}

#include "InterfaceStyle.h"
#include "Misc/CommandLine.h"
#include "Folio.h"

namespace RegiaInterface
{
static bool bAlternative=false;
static bool bFolio=false;
static bool bIron=false;
static bool bIronPolish=false;
static bool bWardrobe=false;

const TCHAR* WardrobeStyle()
{
    return TEXT("eeede7e6e6dfcac8c093938b131311252522c9c7c0a6a59f62625cffffffb7d6b3db987ea8c7d4ce7f6c006400");
}
bool WardrobeActive(){return bWardrobe;}

const TCHAR* IronStyle()
{
    return TEXT("e9e3d6d5bb91b097708172630b0b0e1e1e22c4c0b7a6a39c65605afff3df89d5a2ff998d95c3ebd77569056400");
}
bool IronActive(){return bIron;}
bool IronPolishActive(){return bIronPolish;}
const TCHAR* IronPolishStyle()
{
    return TEXT("edeae1dfbd80bac4c6727b7d0c101320262ac9cccaaab2b4525e62fff6df98d6b3ff9f899cc6e8dc806f056400");
}

const TCHAR* FolioStyle()
{
    // Checked against Interface/Variants/folio/style.json by folio_test.py.
    return TEXT("fff4daefc477da9952ad824c0b10201b2841d1daeaa8b5cc9f8053fff0bc85e2c2ffab8e99d6ffed77571e6400");
}
bool FolioActive(){return bFolio;}
bool RequestedStyle(FString& Wire)
{
    if(FParse::Value(FCommandLine::Get(),TEXT("RegiaStyle="),Wire))return true;
    if(FParse::Param(FCommandLine::Get(),TEXT("RegiaIronPolish")))
    {
        Wire=IronPolishStyle();
        return true;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("RegiaWardrobe")))
    {
        Wire=WardrobeStyle();
        return true;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("RegiaIron")))
    {
        Wire=IronStyle();
        return true;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("RegiaFolio")))
    {
        Wire=FolioStyle();
        return true;
    }
    // Resolve the default here so packaged games, city visits, controller
    // shortcuts and the editor use the same UI without changing a save.
    if(FParse::Param(FCommandLine::Get(),TEXT("RegiaClassic")))return false;
    Wire=IronPolishStyle();
    return true;
}

bool Styled()
{
    return bAlternative;
}

// Wire format v1 is 14 sRGB triples, two percentages and a flag. Fixed
// widths keep review commands shell-safe and independent of locale/files.
bool ApplyStyle(const FString& Text)
{
    using namespace RegiaYardUI;
    FTint* const Targets[]={&Ivory,&Gold,&Honey,&Brass,&Ink,&Slate,&Mist,&Smoke,&Edge,&Light,&Up,&Down,&Azure,&Rose};
    constexpr int32 Count=UE_ARRAY_COUNT(Targets);
    constexpr int32 End=Count*6;
    if(Text.Len()!=End+6)return false;
    for(TCHAR Char:Text)if(!FChar::IsHexDigit(Char))return false;
    auto Byte=[&](int32 At){return FParse::HexDigit(Text[At])*16+FParse::HexDigit(Text[At+1]);};
    const int32 Corner=Byte(End),Stroke=Byte(End+2),Flower=Byte(End+4);
    if(Corner>175||Stroke<65||Stroke>180||Flower>1)return false;
    // The first valid request sees the original native colours. Keep that
    // reference across level reloads, including a return to the default wire.
    static const TArray<FTint> Native=[&]()
    {
        TArray<FTint> Original;
        for(const FTint* Colour:Targets)Original.Add(*Colour);
        return Original;
    }();
    bAlternative=Corner!=100||Stroke!=100||Flower!=1;
    for(int32 I=0;I<Count;++I)
    {
        const int32 At=I*6;
        const uint32 RGB=(Byte(At)<<16)|(Byte(At+2)<<8)|Byte(At+4);
        *Targets[I]=Pigment(RGB,Targets[I]->A);
        if(*Targets[I]!=Native[I])bAlternative=true;
    }
    // Designers can vary the inks without exchanging the whole layout.
    bWardrobe=Text.Equals(WardrobeStyle(),ESearchCase::IgnoreCase);
    bIronPolish=Text.Equals(IronPolishStyle(),ESearchCase::IgnoreCase);
    bIron=bIronPolish||bWardrobe||Text.Equals(IronStyle(),ESearchCase::IgnoreCase)||
        FParse::Param(FCommandLine::Get(),TEXT("RegiaIron"));
    Folio::SelectMaterial(bIron);
    bFolio=bIron||Text.Equals(FolioStyle(),ESearchCase::IgnoreCase)||
        FParse::Param(FCommandLine::Get(),TEXT("RegiaFolio"));
    CornerScale=Corner*.01f;
    StrokeScale=Stroke*.01f;
    Ornament=Flower!=0;
    return true;
}

bool ReadSamples(const FString& Text,int32 Length,TSet<int32>& Frames)
{
    if(Text.IsEmpty()||Text.Len()>1536)return false;
    TArray<FString> Parts;
    Text.ParseIntoArray(Parts,TEXT("_"),false);
    if(Parts.IsEmpty()||Parts.Num()>256)return false;
    TSet<int32> Chosen;
    int32 Last=-1;
    for(const FString& Part:Parts)
    {
        int32 Frame=0;
        if(Part.IsEmpty()||Part.Len()>4)return false;
        for(TCHAR Char:Part)
        {
            if(Char<TEXT('0')||Char>TEXT('9'))return false;
            Frame=Frame*10+(Char-TEXT('0'));
        }
        if(Frame<=Last||Frame>=Length)return false;
        Chosen.Add(Frame);
        Last=Frame;
    }
    Frames=MoveTemp(Chosen);
    return true;
}
}

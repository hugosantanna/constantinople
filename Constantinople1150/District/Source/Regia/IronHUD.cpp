#include "IronHUD.h"
#include "Engine/Texture2D.h"
#include "UObject/StrongObjectPtr.h"

namespace RegiaYardUI::IronHUD
{
namespace
{
// A single shallow, chased rim. The upper and lower halves pick up opposite
// highlights. All three layers are sampled from the same coordinate system.
constexpr int32 Side=224;
constexpr float Glass=.878f;

float Shine(float X,float Y,float CX,float CY,float Width,float Height)
{
    return FMath::Exp(-FMath::Square((X-CX)/Width)-FMath::Square((Y-CY)/Height));
}

UTexture2D* Disc(int32 Layer)
{
    static TStrongObjectPtr<UTexture2D> Images[3];
    auto& Image=Images[Layer];
    if(Image.IsValid())return Image.Get();
    TArray64<uint8> Data;
    Data.SetNumZeroed(4*Side*Side);
    FRandomStream Stream(2781);
    for(int32 J=0;J<Side;++J)for(int32 I=0;I<Side;++I)
    {
        const float X=2*(I+.5f)/Side-1,Y=2*(J+.5f)/Side-1;
        const float R=FMath::Sqrt(X*X+Y*Y);
        const float Grain=Stream.FRandRange(-1,1);
        if(R>1.f||(Layer&&R>=Glass))continue;
        auto C=Pigment(0x070708);
        if(R<Glass)
        {
            const float Z=FMath::Sqrt(FMath::Max(0.f,Glass*Glass-R*R));
            const float V=FMath::Clamp(Z*1.23f+.075f*Grain,0.f,1.f);
            const float W=FMath::Sin(11.f*X+7.f*Y+3.f*FMath::Cos(6*Y-X));
            const float Cloud=W*.42f+.40f*FMath::Sin(13.f*Y+W*3+9*X)+.18f*FMath::Cos(24*X-9*Y+W);
            const auto Body=Pigment(Layer==2?0x175bd1:Layer==1?0xc51414:0x242224);
            const auto EdgeColour=Pigment(Layer==2?0x071536:Layer==1?0x2b0103:0x090809);
            C=Mix(EdgeColour,Body,FMath::Square(V)*(.72f+.2f*Cloud));
            const float Fires=Shine(X,Y,-.36f,.47f,.42f,.30f)*(.69f+.28f*Cloud);
            C+=Pigment(Layer==2?0x268aed:Layer==1?0xf43518:0x151516)*Fires;
            const float Sky=Shine(X,Y,-.31f,-.54f,.34f,.14f)+.56f*Shine(X,Y,.60f,.35f,.09f,.24f);
            C+=Pigment(0xe2d9c7)*(.24f*Sky+.033f*FMath::Max(0.f,-Y-.25f));
            C+=Pigment(0xffeee1)*(.55f*Shine(X,Y,-.47f,-.55f,.1f,.051f));
        }
        else if(R>.893f&&R<.988f)
        {
            const float Angle=FMath::Atan2(Y,X);
            const float S=FMath::Cos(Angle+2.06f);
            const float Lightness=.54f+.42f*(R>.95f?S:-S);
            const float Ridge=FMath::Abs(R-.95f)<.011f?1.f:R>.976f?.78f:R<.908f?.47f:.17f;
            const float Score=FMath::Cos(Angle*36)>.972f&&R>.932f?.28f:1.f;
            C=Pigment(0xc6ad8b)*FMath::Max(.018f,(Ridge+.074f*Grain)*Lightness*Score);
        }
        C.A=FMath::Min(1.f,(1-R)*Side*.5f);
        const auto Colour=C.ToFColorSRGB();
        const int32 Index=4*(J*Side+I);
        Data[Index]=Colour.B;Data[Index+1]=Colour.G;Data[Index+2]=Colour.R;Data[Index+3]=Colour.A;
    }
    Image.Reset(UTexture2D::CreateTransient(Side,Side,PF_B8G8R8A8,NAME_None,Data));
    if(auto* T=Image.Get())
    {
        T->Filter=TF_Bilinear;
        T->AddressX=TA_Clamp;T->AddressY=TA_Clamp;
        T->UpdateResource();
    }
    return Image.Get();
}

FString ValueText(float Value)
{
    return FString::FromInt(FMath::Max(0,FMath::CeilToInt(Value)));
}
}

void Basin(FPaint& P,float X,float Y,float Diameter,float Value,float Cap,bool Mana,const TCHAR* Caption,float Loss)
{
    const float Radius=.5f*Diameter;
    const float Fill=FMath::Clamp(Value/FMath::Max(1.f,Cap),0.f,1.f);
    const auto Hue=Mana?Pigment(0x79b7ff):Pigment(0xf3624f);
    const bool Low=!Mana&&Fill<.22f;
    P.Disk(X,Y,Radius*1.22f,Low?Fade(Hue,.98f):Ink,Fade(Ink,0),36);
    const float U=P.Left+(X-Radius)*P.Scale,V=P.Top+(Y-Radius)*P.Scale,D=Diameter*P.Scale;
    UTexture2D* Base=Disc(0);
    UTexture2D* Liquid=Disc(Mana?2:1);
    if(Base&&Liquid&&Base->GetResource()&&Liquid->GetResource())
    {
        P.FlushGeometry();
        P.Hud.DrawTexture(Base,U,V,D,D,0,0,1,1);
        const auto Pour=[&](float Fraction,FTint C)
        {
            if(Fraction<=0.f)return;
            const float T=.5f+Glass*(.5f-Fraction);
            P.Hud.DrawTexture(Liquid,U,V+T*D,D,(1-T)*D,0,T,1,1-T,C);
        };
        if(Loss>0.f)Pour(FMath::Min(1.f,Fill+Loss),FTint(1.f,.85f,.52f,.5f));
        Pour(Fill,FTint::White);
        if(Fill>0&&Fill<1.f)
        {
            const float Level=(1-2*Fill);
            const float Half=Radius*Glass*FMath::Sqrt(FMath::Max(0.f,1-Level*Level));
            P.Rect(X-Half,Y+Level*Radius*Glass,2*Half,1.5f,Fade(Hue,.84f));
        }
    }
    else P.Disk(X,Y,Radius,Mix(Ink,Hue,Fill),Ink,32);
    if(Low)P.Arc(X,Y,Radius+1.5f,0,360,Hue,1.5f,44);
    const float Text=FMath::Clamp(.262f*Diameter,20.f,27.f);
    const FString Amount=ValueText(Value);
    P.Disk(X,Y,Radius*.77f,Fade(Ink,.66f),Fade(Ink,0),22,.61f);
    P.Mid(Amount,X+1,Y+1,Text,Ink,Diameter*.72f);
    P.Mid(Amount,X,Y,Text,FTint::White,Diameter*.72f);
    if(*Caption)
    {
        P.Mid(Caption,X+1,Y+Radius+12,16.5f,Ink,Diameter+18);
        P.Mid(Caption,X,Y+Radius+11,16.5f,Mist,Diameter+18);
    }
}

FTint Stamina(FPaint& P,float X,float Y,float Width,float Value,float Cap)
{
    const float Fraction=FMath::Clamp(Value/FMath::Max(1.f,Cap),0.f,1.f);
    const auto Hue=Fraction<.17f?Pigment(0xe5ae71):Pigment(0x81c09c);
    P.Rect(X-1,Y-1,Width+2,7,Fade(Ink,.92f));
    P.Rect(X,Y,Width,5,Slate);
    if(Fraction>0)P.Gradient(X,Y,Width*Fraction,5,Hue,Mix(Hue,Ink,.69f));
    P.Rect(X+Width*Fraction-1,Y,2,5,Light);
    return Hue;
}
}

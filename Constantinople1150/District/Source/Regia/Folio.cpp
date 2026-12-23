#include "Folio.h"
#include "Engine/Texture2D.h"
#include "ImageCore.h"
#include "ImageUtils.h"
#include "Misc/Paths.h"
#include "UObject/StrongObjectPtr.h"

namespace RegiaYardUI::Folio
{
namespace
{
using FTextureHandle=TStrongObjectPtr<UTexture2D>;

// Lazy, bounded game-thread cache shared across map changes. This also works
// in the editor and from the installed package without an asset registry scan.
UTexture2D* Illustration(EPlate Id,float Diameter=0.f)
{
    static constexpr const TCHAR* Names[]={
        TEXT("Marmara"),TEXT("Guard"),TEXT("Catacomb"),TEXT("Bell"),TEXT("Knot"),TEXT("Names"),
        TEXT("Trades"),TEXT("Steel"),TEXT("Bows"),TEXT("Crests"),TEXT("Coats"),TEXT("Strides"),TEXT("Seals"),TEXT("Invocations"),TEXT("Stores"),TEXT("Mastery"),TEXT("Zephyr"),TEXT("Mysteries"),TEXT("Satchel"),TEXT("Ways"),TEXT("Quarry"),TEXT("Triumph")
    };
    static_assert(UE_ARRAY_COUNT(Names)==int32(EPlate::Count));
    struct FPage { FTextureHandle Image,Small,Medium; bool Tried=false; };
    static FPage Pages[UE_ARRAY_COUNT(Names)];
    const int32 I=int32(Id);
    if(I>=int32(EPlate::Count))return nullptr;
    auto& Page=Pages[I];
    if(!Page.Tried)
    {
        Page.Tried=true;
        const FString File=FPaths::ProjectDir()/TEXT("Art/Folio")/(FString(Names[I])+TEXT(".png"));
        FImage Image;
        if(!FImageUtils::LoadImage(*File,Image)||Image.SizeX<1||Image.SizeY<1||Image.NumSlices!=1)
        {
            UE_LOG(LogTemp,Warning,TEXT("Missing Regia folio illustration %s"),Names[I]);
            return nullptr;
        }
        // Filter fine hatchwork down in linear light before it reaches the
        // canvas. The largest displayed pages are about 720 pixels across.
        const float Factor=FMath::Min(1.f,960.f/FMath::Max(Image.SizeX,Image.SizeY));
        FImageCore::ResizeImageInPlace(Image,FMath::Max(1,FMath::RoundToInt(Factor*Image.SizeX)),
            FMath::Max(1,FMath::RoundToInt(Factor*Image.SizeY)),ERawImageFormat::BGRA8,EGammaSpace::sRGB);
        const auto Make=[&](FTextureHandle& Destination)
        {
            Destination.Reset(UTexture2D::CreateTransientFromImage(&Image));
            if(UTexture2D* Sheet=Destination.Get())
            {
                Sheet->Filter=TF_Bilinear;
                Sheet->AddressX=TA_Clamp;
                Sheet->AddressY=TA_Clamp;
                Sheet->UpdateResource();
            }
        };
        Make(Page.Image);
        if(I>=int32(EPlate::Trades))
        {
            // Canvas uses a single bilinear sample. Pre-filter the painted
            // hatch marks to the size of a badge, a socket and a list icon.
            FImageCore::ResizeImageInPlace(Image,384,256,ERawImageFormat::BGRA8,EGammaSpace::sRGB);
            Make(Page.Medium);
            FImageCore::ResizeImageInPlace(Image,162,108,ERawImageFormat::BGRA8,EGammaSpace::sRGB);
            Make(Page.Small);
        }
    }
    if(Diameter>0.f&&Diameter<55.f&&Page.Small.IsValid())return Page.Small.Get();
    if(Diameter>0.f&&Diameter<134.f&&Page.Medium.IsValid())return Page.Medium.Get();
    return Page.Image.Get();
}

// A small repeatable sheet of pigment variation. It is drawn at screen scale,
// independently of the printed text. No file I/O, global RNG or time dependence.
UTexture2D* Tooth()
{
    static FTextureHandle T;
    if(!T.IsValid())
    {
        constexpr int32 Side=256;
        TArray64<uint8> Pixels;
        Pixels.SetNumUninitialized(4*Side*Side);
        FRandomStream R(1150);
        for(int32 Y=0;Y<Side;++Y)
        {
            float Streak=0.f;
            for(int32 X=0;X<Side;++X)
            {
                Streak=.85f*Streak+.15f*R.FRandRange(-1.f,1.f);
                const uint8 V=uint8(202+R.RandRange(-29,29)+20*Streak);
                const int32 Offset=4*(Y*Side+X);
                Pixels[Offset]=V-6;Pixels[Offset+1]=V-3;Pixels[Offset+2]=V;Pixels[Offset+3]=255;
            }
        }
        T.Reset(UTexture2D::CreateTransient(Side,Side,PF_B8G8R8A8,NAME_None,Pixels));
        if(T.IsValid())T->UpdateResource();
    }
    return T.Get();
}
void Grain(FPaint& P,float X,float Y,float W,float H,bool Pale)
{
    UTexture2D* T=Tooth();
    if(!T||!T->GetResource())return;
    P.FlushGeometry();
    const FTint Tint=Polished()?FTint(.09f,.105f,.12f,.14f):Iron()?FTint(.075f,.071f,.068f,.10f):
        Pale?FTint(1,1,1,.13f):FTint(.04f,.07f,.17f,.19f);
    P.Hud.DrawTexture(T,P.Left+X*P.Scale,P.Top+Y*P.Scale,W*P.Scale,H*P.Scale,0,0,
        W*P.Scale/284.f,H*P.Scale/284.f,Tint);
}
}

void Lip(FPaint& P,float X,float Y,float W,float H,bool Inset,float Strength)
{
    if(W<4||H<4)return;
    const auto Dark=Pigment(0x030506,.91f*Strength);
    const auto Glint=Fade(Foil,.34f*Strength);
    const auto Upper=Inset?Dark:Glint,Lower=Inset?Glint:Dark;
    P.Gradient(X,Y,W,1,Upper,Fade(Upper,.42f),true);
    P.Gradient(X,Y+1,1,H-2,Fade(Upper,.76f),Fade(Upper,.26f));
    P.Gradient(X+1,Y+H-1,W-1,1,Fade(Lower,.48f),Lower,true);
    P.Gradient(X+W-1,Y+1,1,H-2,Fade(Lower,.25f),Fade(Lower,.77f));
}

void Well(FPaint& P,float X,float Y,float W,float H,FTint Tone,bool Picked,bool Hover)
{
    const auto Floor=Picked?Pigment(0x36434a):Hover?Pigment(0x283239):Tone;
    P.Gradient(X,Y,W,H,Mix(Floor,Ink,.56f),Floor);
    P.Gradient(X+1,Y+1,W-2,6,Fade(Ink,.62f),Fade(Ink,0.f));
    Lip(P,X,Y,W,H,true,.75f);
    if(Picked)
    {
        Border(P,X,Y,W,H,Light,2.f);
        // The solid foot identifies the chosen object when the input
        // focus moves to a different control or the mouse leaves the cell.
        P.Rect(X+2,Y+H-5,W-4,3,Light);
    }
    else if(Hover)Border(P,X,Y,W,H,Foil,1.6f);
}

void Stone(FPaint& P,float X,float Y,float W,float H,float Alpha,bool Raised)
{
    if(W<=0||H<=0||Alpha<=0)return;
    if(Polished())
    {
        P.Gradient(X,Y,W,H,Pigment(Raised?0x20262a:0x191f22,Alpha),
            Pigment(Raised?0x0e1215:0x0b0e11,Alpha));
        P.Gradient(X,Y,W,H,Fade(Foil,.021f*Alpha),Fade(Foil,0.f),true);
        Grain(P,X,Y,W,H,false);
        Lip(P,X,Y,W,H,false,Alpha);
        return;
    }
    P.Gradient(X,Y,W,H,Pigment(Raised?0x252526:0x171719,Alpha),
        Pigment(Raised?0x121214:0x09090b,Alpha));
    Grain(P,X,Y,W,H,false);
}

bool Print(FPaint& P,EPlate Subject,float X,float Y,float W,float H,float U,float V,float Opacity)
{
    if(Iron()||W<=0||H<=0||Opacity<=0)return false;
    UTexture2D* T=Illustration(Subject);
    if(!T||!T->GetResource())return false;
    const float Fit=W*T->GetSizeY()/(H*T->GetSizeX());
    const float DU=FMath::Min(Fit,1.f),DV=FMath::Min(1.f/Fit,1.f);
    const float U0=FMath::Clamp(U-DU*.5f,0.f,1.f-DU);
    const float V0=FMath::Clamp(V-DV*.5f,0.f,1.f-DV);
    P.FlushGeometry();
    P.Hud.DrawTexture(T,P.Left+X*P.Scale,P.Top+Y*P.Scale,W*P.Scale,H*P.Scale,U0,V0,DU,DV,
        FTint(1,1,1,Opacity));
    return true;
}

// The centre and sampling radius are measured on the individual plates.
// Clip each to its own circle in UV space so a wax seal can sit on paper,
// on indigo or over the live fighter without drawing a square behind it.
bool Roundel(FPaint& P,FName Subject,float X,float Y,float Diameter)
{
    if(Iron())return Exhibit(P,Subject,X,Y,Diameter);
    if(!On()||Subject.IsNone()||Diameter*P.Scale<21.f)return false;
    struct FPrint
    {
        FName Id;
        EPlate Plate;
        int32 U,V,Radius;
    };
    static const FPrint Figures[]={
        {"warden",EPlate::Trades,254,254,228},
        {"breaker",EPlate::Trades,766,254,230},
        {"scout",EPlate::Trades,1279,254,230},
        {"lancer",EPlate::Trades,254,758,230},
        {"sage",EPlate::Trades,766,758,231},
        {"duelist",EPlate::Trades,1279,758,230},
        {"sword",EPlate::Steel,254,255,238},
        {"axe",EPlate::Steel,766,255,238},
        {"longsword",EPlate::Steel,1278,255,238},
        {"mace",EPlate::Steel,254,762,238},
        {"staff",EPlate::Steel,766,762,238},
        {"spear",EPlate::Steel,1278,762,238},
        {"bow",EPlate::Bows,269,247,234},
        {"longbow",EPlate::Bows,765,247,232},
        {"crossbow",EPlate::Bows,1261,247,234},
        {"emberblade",EPlate::Bows,268,739,236},
        {"froststaff",EPlate::Bows,765,739,235},
        {"swordkite",EPlate::Bows,1259,739,237},
        {"buckler",EPlate::Crests,254,255,238},
        {"roundshield",EPlate::Crests,766,255,238},
        {"kite",EPlate::Crests,1278,255,238},
        {"hood",EPlate::Crests,254,762,238},
        {"helm",EPlate::Crests,766,762,238},
        {"ridge",EPlate::Crests,1278,762,238},
        {"linen",EPlate::Coats,254,255,238},
        {"leather",EPlate::Coats,766,255,238},
        {"mail",EPlate::Coats,1278,255,238},
        {"lamellar",EPlate::Coats,254,762,238},
        {"robe",EPlate::Coats,766,762,238},
        {"wraps",EPlate::Coats,1278,762,238},
        {"hose",EPlate::Strides,254,255,238},
        {"chausses",EPlate::Strides,766,255,238},
        {"scales",EPlate::Strides,1278,255,238},
        {"sandals",EPlate::Strides,254,762,238},
        {"boots",EPlate::Strides,766,762,238},
        {"greaves",EPlate::Strides,1278,762,238},
        {"sun",EPlate::Seals,258,248,234},
        {"wave",EPlate::Seals,763,248,235},
        {"owl",EPlate::Seals,1274,248,235},
        {"balance",EPlate::Seals,255,742,237},
        {"knot",EPlate::Seals,761,742,239},
        {"fare",EPlate::Seals,1270,742,239},
        {"spark",EPlate::Invocations,262,249,228},
        {"frost",EPlate::Invocations,766,249,227},
        {"mend",EPlate::Invocations,1266,249,229},
        {"ward",EPlate::Invocations,263,749,229},
        {"storm",EPlate::Invocations,764,749,231},
        {"flame",EPlate::Invocations,1266,749,232},
        {"bracers",EPlate::Stores,259,253,235},
        {"gloves",EPlate::Stores,764,253,235},
        {"ingot",EPlate::Stores,1270,253,235},
        {"silver",EPlate::Stores,258,755,234},
        {"amber",EPlate::Stores,763,755,234},
        {"trophy",EPlate::Stores,1269,755,234},
        {"iron",EPlate::Mastery,254,255,238},
        {"wall",EPlate::Mastery,766,255,238},
        {"wedge",EPlate::Mastery,1278,255,238},
        {"riposte",EPlate::Mastery,254,762,238},
        {"sunder",EPlate::Mastery,766,762,238},
        {"steel",EPlate::Mastery,1278,762,238},
        {"step",EPlate::Zephyr,254,255,238},
        {"fletch",EPlate::Zephyr,766,255,238},
        {"breath",EPlate::Zephyr,1278,255,238},
        {"needle",EPlate::Zephyr,254,762,238},
        {"slip",EPlate::Zephyr,766,762,238},
        {"wind",EPlate::Zephyr,1278,762,238},
        {"ink",EPlate::Mysteries,254,255,238},
        {"focus",EPlate::Mysteries,766,255,238},
        {"shell",EPlate::Mysteries,1278,255,238},
        {"echo",EPlate::Mysteries,254,762,238},
        {"refuge",EPlate::Mysteries,766,762,238},
        {"veil",EPlate::Mysteries,1278,762,238},
        {"red",EPlate::Satchel,254,255,238},
        {"blue",EPlate::Satchel,766,255,238},
        {"green",EPlate::Satchel,1278,255,238},
        {"arrow",EPlate::Satchel,254,762,238},
        {"bolt",EPlate::Satchel,766,762,238},
        {"bowcase",EPlate::Satchel,1278,762,238},
        {"boltcase",EPlate::Ways,254,255,238},
        {"bell",EPlate::Ways,766,255,238},
        {"house",EPlate::Ways,1278,255,238},
        {"gate",EPlate::Ways,254,762,238},
        {"lamp",EPlate::Ways,766,762,238},
        {"mount",EPlate::Ways,1278,762,238},
        {"ferryman",EPlate::Quarry,254,255,238},
        {"sentinel",EPlate::Quarry,766,255,238},
        {"gryphon",EPlate::Quarry,1278,255,238},
        {"basilisk",EPlate::Quarry,254,762,238},
        {"archer",EPlate::Quarry,766,762,238},
        {"hound",EPlate::Quarry,1278,762,238},
        {"keeper",EPlate::Triumph,254,255,238},
        {"lion",EPlate::Triumph,766,255,238},
        {"yard",EPlate::Triumph,1278,255,238},
        {"victory",EPlate::Triumph,254,762,238},
        {"defeat",EPlate::Triumph,766,762,238},
        {"dummy",EPlate::Triumph,1278,762,238},
    };
    const FPrint* Mark=nullptr;
    for(const auto& Figure:Figures)
        if(Figure.Id==Subject){Mark=&Figure;break;}
    if(!Mark)return false;
    UTexture2D* Image=Illustration(Mark->Plate,Diameter*P.Scale);
    if(!Image||!Image->GetResource())return false;
    P.FlushGeometry();
    const int32 N=Diameter>85.f?48:28;
    const FPoint Origin(X,Y),Centre(Mark->U/1536.,Mark->V/1024.);
    const FPoint Radii(Mark->Radius/1536.,Mark->Radius/1024.);
    FCanvasTriangleItem Face(FCanvasUVTri{},Image->GetResource());
    Face.TriangleList.Reset(N);
    Face.BlendMode=SE_BLEND_Translucent;
    FPoint A(1.,0.);
    for(int32 I=1;I<=N;++I)
    {
        const float Angle=2.f*PI*I/N;
        const FPoint B(FMath::Cos(Angle),FMath::Sin(Angle));
        auto& T=Face.TriangleList.AddDefaulted_GetRef();
        T.V0_Pos=P.Screen(Origin);
        T.V1_Pos=P.Screen(Origin+A*(.5*Diameter));
        T.V2_Pos=P.Screen(Origin+B*(.5*Diameter));
        T.V0_UV=Centre;
        T.V1_UV=Centre+A*Radii;
        T.V2_UV=Centre+B*Radii;
        T.V0_Color=T.V1_Color=T.V2_Color=FTint::White;
        A=B;
    }
    P.Surface.DrawItem(Face);
    P.Arc(X,Y,Diameter*.5f,0,360,Fade(Foil,.85f),1.1f,N);
    return true;
}

void Shade(FPaint& P,float Opacity)
{
    P.Rect(-P.Left/P.Scale,-P.Top/P.Scale,P.Surface.SizeX/P.Scale,P.Surface.SizeY/P.Scale,
        Pigment(Iron()?0x050506:0x050919,Opacity));
}
void Border(FPaint& P,float X,float Y,float W,float H,FTint C,float Thickness)
{
    const float D=FMath::Max(Thickness,.9f/P.Scale);
    P.Rect(X,Y,W,D,C);P.Rect(X,Y+H-D,W,D,C);
    P.Rect(X,Y+D,D,H-2*D,C);P.Rect(X+W-D,Y+D,D,H-2*D,C);
}

void Band(FPaint& P,float X,float Y,float W,FTint C,float Scale)
{
    if(Iron()){P.Rect(X,Y,W,1,Fade(C,.28f));return;}
    const int32 N=FMath::Clamp(FMath::FloorToInt(W/(19.f*Scale)),1,88);
    const float D=W/N,R=D*.22f;
    P.Rect(X,Y-R*1.55f,W,1,Fade(C,.75f));P.Rect(X,Y+R*1.55f,W,1,Fade(C,.75f));
    for(int32 I=0;I<N;++I)
    {
        const float U=X+(I+.5f)*D;
        P.Diamond(U,Y,R,(I%4==1)?Wax:C);
        P.Diamond(U,Y,R*.46f,Indigo);
        P.Diamond(U-.36f*D,Y,R*.34f,C);
        P.Diamond(U+.36f*D,Y,R*.34f,C);
    }
}
void Seal(FPaint& P,float X,float Y,float R,bool Pressed)
{
    if(Iron())return;
    const auto Outer=Pressed?Pigment(0x661a18):Indigo;
    const auto Inner=Pressed?Wax:Lapis;
    P.Disk(X,Y+R*.09f,R*1.09f,Fade(Ink,.6f),Fade(Ink,0),36);
    for(int32 I=0;I<24;++I)
    {
        const float A=I*PI/12.f;
        P.Disk(X+.89f*R*FMath::Cos(A),Y+.89f*R*FMath::Sin(A),R*(.13f+.027f*FMath::Sin(3*A)),
            Inner,Outer,9);
    }
    P.Disk(X,Y,R*.94f,Inner,Outer,40);
    P.Arc(X,Y,R*.84f,0,360,Foil,1.3f,36);
    P.Arc(X,Y,R*.73f,0,360,Fade(Gold,.6f),.9f,36);
    // Three gates over the Bosporus, the middle one beneath the great dome.
    const float D=FMath::Max(1.15f,R*.067f);
    P.Arc(X,Y-.02f*R,R*.35f,180,360,Light,D,14);
    P.Line(X-.54f*R,Y,X+.54f*R,Y,Light,D);
    P.Line(X-.54f*R,Y+R*.32f,X+.54f*R,Y+R*.32f,Foil,D);
    for(int32 I=-1;I<=1;++I)
        P.Arc(X+I*R*.326f,Y+.27f*R,R*.122f,180,360,Light,D*.86f,7);
    P.Diamond(X,Y-R*.49f,R*.074f,Light,1.55f);
    P.Diamond(X,Y+R*.49f,R*.085f,Gold);
}

void Leaf(FPaint& P,float X,float Y,float W,float H,bool Bound)
{
    if(Iron())
    {
        Stone(P,X,Y,W,H,1.f,true);
        if(Bound)P.Rect(X,Y,1,H,Ruling);
        return;
    }
    P.Rect(X+3,Y+3,W,H,Fade(Ink,.5f));
    P.Gradient(X,Y,W,H,Pigment(0xfff2d5),Pigment(0xe9d1a6));
    Grain(P,X,Y,W,H,true);
    P.Gradient(X,Y,FMath::Min(29.f,W*.18f),H,Fade(Sepia,Bound?.29f:.11f),Fade(Sepia,0),true);
    P.Gradient(X+W-11,Y,11,H,Fade(Sepia,0),Fade(Sepia,.1f),true);
    P.Rect(X+W-4,Y,1,H,Fade(Sepia,.34f));
    P.Rect(X+W-2,Y,1,H,Fade(Paper,.8f));
    if(Bound)
    {
        P.Rect(X-3,Y,3,H,Fade(Ink,.7f));
        P.Rect(X+9,Y,1,H,Fade(Sepia,.22f));
        for(float T:{.09f,.125f,.46f,.495f,.875f,.91f})
        {
            P.Disk(X+9,Y+H*T,2.5f,Script,Sepia,8);
            P.Line(X-8,Y+H*T+2,X+9,Y+H*T,Brass,2.6f);
            P.Line(X-8,Y+H*T+1,X+8,Y+H*T-1,Light,1.f);
        }
    }
}
void Book(FPaint& P,float X,float Y,float W,float H,float Seam)
{
    P.FineLines=true;
    P.UseGuideType();
    if(Iron())
    {
        P.Rect(X+3,Y+5,W,H,Fade(Ink,.5f));
        Stone(P,X,Y,W,H);
        if(Seam>X+20&&Seam<X+W-20)Leaf(P,Seam,Y,X+W-Seam,H);
        P.Rect(X,Y,W,1,Fade(Foil,.45f));
        P.Rect(X,Y+H-1,W,1,Ruling);
        return;
    }
    for(int32 I=4;I>0;--I)P.Rect(X-3*I,Y-I,W+6*I,H+5*I,Fade(Ink,.16f));
    P.Gradient(X,Y,W,H,Pigment(0x1c2a47),Pigment(0x090d1d));
    Grain(P,X,Y,W,H,false);
    Border(P,X,Y,W,H,Brass,1.6f);
    Border(P,X+5,Y+5,W-10,H-10,Fade(Brass,.5f));
    for(float A:{X+6,X+W-6})for(float B:{Y+6,Y+H-6})P.Diamond(A,B,4,Gold);
    if(Seam>X+20&&Seam<X+W-20)Leaf(P,Seam,Y+8,X+W-Seam-9,H-16);
}
void Bookmark(FPaint& P,float X,float Y,float W,float H,FTint C)
{
    if(Iron())return;
    P.Rect(X,Y,W,H*.8f,C);
    P.Tri({X,Y+H*.8f},{X+W*.5f,Y+H*.8f},{X,Y+H},C);
    P.Tri({X+W,Y+H*.8f},{X+W,Y+H},{X+W*.5f,Y+H*.8f},C);
    P.Rect(X+3,Y,1,H*.84f,Fade(Gold,.7f));
    P.Rect(X+W-4,Y,1,H*.84f,Fade(Gold,.7f));
}
void Pointer(FPaint& P,float X,float Y,FTint C,float R)
{
    if(Iron()){P.Line(X-R,Y-R,X,Y,C,2);P.Line(X,Y,X-R,Y+R,C,2);return;}
    P.Tri({X-R,Y-R},{X+R,Y},{X-R,Y+R},C);
    P.Diamond(X-R*1.7f,Y,R*.5f,C);
}
FTint Row(FPaint& P,float X,float Y,float W,float H,bool Selected,bool Hover,bool Pale)
{
    if(Polished())
    {
        if(Selected||Hover)
        {
            P.Gradient(X,Y,W,H,Fade(Foil,Selected?.17f:.09f),Fade(Foil,.021f),true);
            if(Selected)P.Rect(X,Y,3,H,Light);
            if(Hover)Border(P,X,Y,W,H,Fade(Foil,.77f),1.4f);
        }
        P.Rect(X,Y+H-1,W,1,Fade(Smoke,.14f));
        return Selected||Hover?Light:Mist;
    }
    if(Iron())
    {
        if(Selected||Hover)
        {
            P.Gradient(X,Y,W,H,Selected?Pigment(0x55231f):Pigment(0x393737),
                Selected?Pigment(0x281819):Pigment(0x202022),true);
            P.Rect(X,Y,3,H,Selected?Pigment(0xe04b3d):Foil);
            if(Hover)Border(P,X,Y,W,H,Fade(Foil,.75f));
        }
        P.Rect(X,Y+H-1,W,1,Fade(Smoke,.16f));
        return Selected||Hover?Light:Ivory;
    }
    const FTint C=Pale?Rubric:Gold;
    if(Selected||Hover)
    {
        if(Pale)
            P.Gradient(X,Y,W,H,Fade(Rubric,Selected?.22f:.13f),Fade(Rubric,Selected?.1f:.055f),true);
        else
            P.Gradient(X,Y,W,H,Selected?Pigment(0x394f77):Lapis,Selected?Pigment(0x253a62):Indigo,true);
        P.Rect(X,Y,Selected?5:2,H,Selected?Wax:C);
        if(Hover)Border(P,X,Y,W,H,Fade(C,.9f));
    }
    P.Rect(X,Y+H-1,W,1,Pale?Ruling:Fade(Brass,.33f));
    return Selected?C:Pale?Script:Ivory;
}
FTint Button(FPaint& P,float X,float Y,float W,float H,bool Hot,bool Enabled,bool Primary,bool Pale)
{
    if(Polished())
    {
        const bool Lit=Hot&&Enabled,Commit=Enabled&&Primary;
        const auto Top=Pigment(Commit?(Lit?0xad432f:0x953726):Lit?0x3c494f:0x293136);
        const auto Bottom=Pigment(Commit?(Lit?0x842c1f:0x70271e):Lit?0x242d32:0x191f22);
        P.Gradient(X,Y,W,H,Fade(Top,Enabled?1.f:.36f),Fade(Bottom,Enabled?1.f:.52f));
        Lip(P,X,Y,W,H,false,Enabled?1.f:.4f);
        if(Lit)Border(P,X,Y,W,H,Light,1.8f);
        else if(Commit)P.Rect(X+1,Y+1,W-2,1,Pigment(0xed9c79,.52f));
        return !Enabled?Smoke:Lit||Commit?Light:Ivory;
    }
    if(Iron())
    {
        const bool Lit=Hot&&Enabled,Red=Enabled&&Primary;
        const auto Top=Pigment(Red?(Lit?0xa02f2a:0x77241f):Lit?0x46413b:0x242426);
        const auto Bottom=Pigment(Red?(Lit?0x731914:0x461211):Lit?0x242121:0x121214);
        P.Gradient(X,Y,W,H,Fade(Top,Enabled?1.f:.6f),Bottom);
        Border(P,X,Y,W,H,Lit?Gold:Red?Pigment(0xb05442):Fade(Smoke,Enabled?.46f:.21f),
            Lit?1.6f:1.f);
        if(Lit)P.Rect(X+1,Y+1,W-2,1,Fade(Light,.45f));
        return !Enabled?Smoke:Lit||Red?Light:Ivory;
    }
    if(!Enabled)
    {
        P.Rect(X,Y,W,H,Pale?Fade(Sepia,.13f):Fade(Ink,.55f));
        Border(P,X,Y,W,H,Pale?Ruling:Fade(Brass,.48f));
        return Pale?Sepia:Smoke;
    }
    if(Primary)
    {
        P.Gradient(X,Y,W,H,Hot?Pigment(0xb33c22):Pigment(0xa73025),Hot?Rubric:Pigment(0x77201c));
        Border(P,X,Y,W,H,Hot?Light:Foil,Hot?2.f:1.f);
        Border(P,X+4,Y+4,W-8,H-8,Fade(Gold,Hot?.85f:.45f));
        return Ivory;
    }
    P.Rect(X,Y,W,H,Hot?(Pale?Indigo:Paper):(Pale?Fade(Sepia,.08f):Fade(Lapis,.42f)));
    Border(P,X,Y,W,H,Hot?Gold:(Pale?Sepia:Brass),Hot?2.f:1.f);
    return Hot?(Pale?Ivory:Script):(Pale?Script:Ivory);
}

void TextBlock(FPaint& P,const FString& S,float X,float Y,float W,float H,float Size,FTint Colour,
    float Align,bool VCenter)
{
    if(S.IsEmpty()||W<=0||H<=0)return;
    TArray<FString> Words,Lines;
    S.ParseIntoArrayWS(Words);
    const float Min=FMath::Min(Size,16.f);
    for(;;)
    {
        Lines.Reset();
        FString Line;
        for(const FString& Word:Words)
        {
            FString Next=Line.IsEmpty()?Word:Line+TEXT(" ")+Word;
            if(!Line.IsEmpty()&&P.Measure(Next,Size)>W)
            {
                Lines.Add(MoveTemp(Line));Line=Word;
            }
            else Line=MoveTemp(Next);
        }
        if(!Line.IsEmpty())Lines.Add(MoveTemp(Line));
        if((Size+3)*Lines.Num()-3<=H||Size<=Min)break;
        Size=FMath::Max(Min,Size-1);
    }
    const float Step=FMath::Min(Iron()&&Size>=29.f?Size*1.35f:Size+3,H/FMath::Max(1,Lines.Num()));
    const float Y0=Y+(VCenter?(H-(Lines.Num()-1)*Step)*.5f:Step*.5f);
    for(int32 I=0;I<Lines.Num();++I)P.Label(Lines[I],X+Align*W,Y0+I*Step,FMath::Min(Size,Step),Colour,W,Align);
}
}

#pragma once
#include "YardMenuPaint.h"

// Shared print and drawing primitives. All distances are local to the caller's
// canvas. Interactive rectangles live with the feature that owns its controls.
namespace RegiaYardUI::Folio
{
inline bool On(){return RegiaInterface::FolioActive();}

inline FTint Paper=Pigment(0xf5e5c3);
inline FTint Script=Pigment(0x201d2b);
inline FTint Sepia=Pigment(0x60462f);
inline FTint Rubric=Pigment(0x902d20);
inline FTint Wax=Pigment(0xb43728);
inline FTint Verdigris=Pigment(0x15594c);
inline FTint Indigo=Pigment(0x121a32);
inline FTint Lapis=Pigment(0x243b64);
inline FTint Foil=Pigment(0xe7b968);
inline FTint Ruling=Pigment(0x78532d,.42f);

inline bool Iron(){return RegiaInterface::IronActive();}
inline bool Polished(){return RegiaInterface::IronPolishActive();}
inline void SelectMaterial(bool Dark)
{
    Paper=Dark?Pigment(0x171719):Pigment(0xf5e5c3);
    Script=Dark?Pigment(0xede6da):Pigment(0x201d2b);
    Sepia=Dark?Pigment(0xbab5ae):Pigment(0x60462f);
    Rubric=Dark?Pigment(0xe6bd8d):Pigment(0x902d20);
    Wax=Dark?Pigment(0xb83733):Pigment(0xb43728);
    Verdigris=Dark?Pigment(0x9cd6b1):Pigment(0x15594c);
    Indigo=Dark?Pigment(0x0e0e10):Pigment(0x121a32);
    Lapis=Dark?Pigment(0x252527):Pigment(0x243b64);
    Foil=Dark?Pigment(0xbda78c):Pigment(0xe7b968);
    Ruling=Dark?Pigment(0xa79d8f,.30f):Pigment(0x78532d,.42f);
    if(Polished())
    {
        Paper=Slate;Script=Ivory;Sepia=Mist;Rubric=Light;
        Wax=Pigment(0xb84b37);Verdigris=Up;Indigo=Ink;
        Lapis=Pigment(0x2d373d);Foil=Pigment(0xd0d7d5);
        Ruling=Fade(Foil,.22f);
    }
}
// Worn slate with a shallow falloff. Reused by the HUD and larger menus.
// Coordinates in the caller's own UI space, with no automatic edge treatment.
void Stone(FPaint& P,float X,float Y,float W,float H,float Alpha=1.f,bool Raised=false);
// The top left faces the courtyard. A cut recess catches light on its
// opposite lip. These are decoration inside the caller's exact hit target.
void Lip(FPaint& P,float X,float Y,float W,float H,bool Inset=false,float Strength=1.f);
void Well(FPaint& P,float X,float Y,float W,float H,FTint Tone,bool Picked,bool Hover);

enum class EPlate : uint8 { Marmara, Guard, Catacomb, Bell, Knot, Names, Trades, Steel, Bows, Crests, Coats, Strides, Seals, Invocations, Stores, Mastery, Zephyr, Mysteries, Satchel, Ways, Quarry, Triumph, Count };
// Use a focal point in the original image. Crop to fit without ever stretching.
// Missing optional art may lose a picture, never its caption or controls.
bool Print(FPaint& P,EPlate Subject,float X,float Y,float W,float H,float U=.5f,float V=.5f,float Opacity=1.f);
// Draw one original illuminated emblem. False requests the native vector fallback.
bool Roundel(FPaint& P,FName Subject,float X,float Y,float Diameter);
bool Exhibit(FPaint& P,FName Subject,float X,float Y,float Diameter);
void Shade(FPaint& P,float Opacity=.52f);
void Border(FPaint& P,float X,float Y,float W,float H,FTint C,float Thickness=1.f);
void Band(FPaint& P,float X,float Y,float W,FTint C,float Scale=1.f);
void Seal(FPaint& P,float X,float Y,float R,bool Pressed=true);
void Leaf(FPaint& P,float X,float Y,float W,float H,bool Bound=true);
void Book(FPaint& P,float X,float Y,float W,float H,float Seam=-1.f);
void Bookmark(FPaint& P,float X,float Y,float W,float H,FTint C);
void Pointer(FPaint& P,float X,float Y,FTint C,float R=6.f);
FTint Row(FPaint& P,float X,float Y,float W,float H,bool Selected,bool Hover,bool Pale=false);
FTint Button(FPaint& P,float X,float Y,float W,float H,bool Hot,bool Enabled=true,bool Primary=false,bool Pale=false);
void TextBlock(FPaint& P,const FString& S,float X,float Y,float W,float H,float Size,FTint Colour,
    float Align=0.f,bool VCenter=true);
}

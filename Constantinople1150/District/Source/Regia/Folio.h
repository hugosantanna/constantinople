#pragma once
#include "YardMenuPaint.h"

// Shared print and drawing primitives. All distances are local to the caller's
// canvas. Interactive rectangles live with the feature that owns its controls.
namespace RegiaYardUI::Folio
{
inline bool On(){return RegiaInterface::FolioActive();}

inline const FTint Paper=Pigment(0xf5e5c3);
inline const FTint Script=Pigment(0x201d2b);
inline const FTint Sepia=Pigment(0x60462f);
inline const FTint Rubric=Pigment(0x902d20);
inline const FTint Wax=Pigment(0xb43728);
inline const FTint Verdigris=Pigment(0x15594c);
inline const FTint Indigo=Pigment(0x121a32);
inline const FTint Lapis=Pigment(0x243b64);
inline const FTint Foil=Pigment(0xe7b968);
inline const FTint Ruling=Pigment(0x78532d,.42f);

enum class EPlate : uint8 { Marmara, Guard, Catacomb, Bell, Knot, Names, Trades, Steel, Bows, Crests, Coats, Strides, Seals, Invocations, Stores, Mastery, Zephyr, Mysteries, Satchel, Ways, Quarry, Triumph, Count };
// Use a focal point in the original image. Crop to fit without ever stretching.
// Missing optional art may lose a picture, never its caption or controls.
bool Print(FPaint& P,EPlate Subject,float X,float Y,float W,float H,float U=.5f,float V=.5f,float Opacity=1.f);
// Draw one original illuminated emblem. False requests the native vector fallback.
bool Roundel(FPaint& P,FName Subject,float X,float Y,float Diameter);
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

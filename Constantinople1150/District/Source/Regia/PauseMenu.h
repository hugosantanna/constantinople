#pragma once
#include "CoreMinimal.h"

class ADistrictMode;
class AVisitor;
class APlayerController;
class AHUD;
class UCanvas;

// Drawing and pointer selection share a single viewport-derived layout.
struct FRegiaPauseView
{
    int32 Page=0,Row=0,Mouse=100,Stick=100,Volume=100,Lens=90;
    bool PT=false,Pad=false,Invert=false,CanLeave=false,Chapter=false,SaveError=false;
    bool FirstHill=false,Cistern=false,Expedition=false,Banked=false,HasChest=false,Palace=false;
    bool ChestUnavailable=false,Pending=false,Saved=false;
    // The city can still be explored when another instance owns the save.
    void SetChest(bool Resident,bool Available)
    {
        HasChest=Resident&&Available;
        ChestUnavailable=Resident&&!Available;
    }
    // The launch page reuses the pause controls. These are read-only
    // snapshots, never a second resident or a save slot.
    bool Opening=false;
    int32 HomeWeapon=0,HomeRank=0,BestFloor=0,Returns=0;
    FString Scene;
    bool MilionWalk=false;
    void Draw(AHUD& Hud,UCanvas& Canvas)const;
    FVector2D ButtonPoint(int32 Width,int32 Height,int32 Index)const;
    int32 Hit(int32 Width,int32 Height,float X,float Y,float& Fraction)const;
    float FractionForDrag(int32 Width,int32 Height,float X,int32 Index)const;
    static bool VerifyTargets(FString& Notes);
};

struct FRegiaPause
{
    FRegiaPauseView View;
    bool Open=false,StartAtHome=false;
    int32 WalkButton=INDEX_NONE;
    void RehearseOpening(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC);

    bool Handle(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC);
    static bool Verify(FString& Notes);
    void Rehearse(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC);

private:
    bool PreviousCursor=false,PausedWorld=false,Dirty=false,Dragging=false;
    bool AwaitRelease=false;
    int32 DragRow=0;
    FVector2D LastMouse=FVector2D(-1.,-1.);
    float StartTime=0.f;
    FVector2D ProbeOrigin{},ProbeMotion{};
    void Pull(const ADistrictMode& Mode);
    void Commit(ADistrictMode& Mode);
    void Change(ADistrictMode& Mode,AVisitor& Visitor,int32 Delta,float Fraction);
    void Close(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC,bool Leave=false);
    void Navigate(int32 Move);
};

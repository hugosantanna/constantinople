#pragma once
#include "DaphneTrail.h"
#include "DaphneWinch.h"

class ADistrictMode;
class AVisitor;
class AHUD;
class UCanvas;
class APlayerController;

// City-side progress is reversible. The saved trip starts only when the
// resident accepts the encounter at the chosen physical landmark.
struct FDaphneVisit
{
    using EStop=DaphneTrail::EStop;
    enum class EStage:uint8 { Idle,Workshop,Winch,Route,Landing };
    EStage Stage=EStage::Idle;
    DaphneWinch::FState Winch;
    bool Open=false,Pad=false;
    FVector2D LastPointer{-1.,-1.};
    // Coordinates only. Isolated TestExpedition still sends button events
    // through the player controller, without moving the desktop cursor.
    FVector2D WalkPointer{-1.,-1.};
    int32 Hover=INDEX_NONE;

    EStop Destination()const;
    static bool Free(const ADistrictMode& M);
    bool AtDoor(const AVisitor& V)const;
    bool Travel(ADistrictMode& M,AVisitor& V,APlayerController& PC,EStop Place);
    bool Handle(ADistrictMode& M,AVisitor& V,APlayerController& PC,int32 Serial);
    bool Guide(const FVector& Feet,bool PT,FVector& Target,int32& Metres,bool& Ready,
        FString& Name,FString& Hint)const;
    void Draw(AHUD& Hud,UCanvas& Canvas,bool PT)const;
};

#pragma once
#include "CoreMinimal.h"

class AHUD;
class APlayerController;
class UCanvas;
struct FCryptProfile;

enum class ECryptChestCommand : uint8 { None, Close, Equip, Improve };

// The street owns the input mode, transactions and notices. Inspecting a
// locked weapon here always leaves the equipped weapon and the stock intact.
struct FCryptChest
{
    bool Open=false,Pad=false;
    int32 Selected=0;
    uint32 NewWeapons=0; // most recent successful return in this session

    static bool VerifyLayout(FString& Report);
    void Show(const FCryptProfile& Home);
    void Close();
    ECryptChestCommand Tick(APlayerController& PC,const FCryptProfile& Home,bool PT);
    void Draw(AHUD& Hud,UCanvas& Canvas,const FCryptProfile& Home,bool PT,const FString& Notice);

private:
    FVector2D LastMouse{-1.,-1.};
    int32 Hover=INDEX_NONE;
};

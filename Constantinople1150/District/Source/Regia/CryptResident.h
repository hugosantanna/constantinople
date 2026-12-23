#pragma once
#include "CryptRun.h"
#include "CryptChest.h"

class ADistrictMode;
class AVisitor;

// Only the First Hill expedition entry point constructs a resident. The
// training ground, map tours and archived story retain their own profiles.
struct FCryptResident
{
    TSharedPtr<FCryptRun> Run;
    FCryptChest Chest;
    TSharedPtr<struct FDaphneVisit> Palace;
    FCryptResident();
    bool Depart(bool FromPalace=false);
    bool PalaceDoor(const ADistrictMode& M,const AVisitor& V)const;
    bool MenuOpen()const;
    void Return(ADistrictMode& M,AVisitor& V,APlayerController& PC);
    bool Handle(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt);
    void Draw(AHUD& Hud,UCanvas& Canvas,bool PT);
    void Guide(AHUD& Hud,UCanvas& Canvas,const AVisitor& V,bool PT,bool Home,bool Ready);
    static bool AtHome(const AVisitor& V);
    static bool Film(FName Name){return Name=="TestExpedition"||Name=="TestExpeditionLoad"||Name=="TestOpening";}
    void Rehearse(ADistrictMode& M,AVisitor& V,APlayerController& PC);

private:
    TSharedPtr<class IFileHandle> Session;
    enum class EMessage : uint8 { None,Restored,Unavailable,Busy,WriteFailure,Lost,Secured,Equipped,Improved };
    EMessage Message=EMessage::None;
    float Remaining=0;
    void Tell(EMessage Kind);
    FString Notice(bool PT)const;
    struct FPalaceReplay;
    TSharedPtr<FPalaceReplay> PalaceReplay;
    void WalkPalace(ADistrictMode& M,AVisitor& V,APlayerController& PC,int32 Seed);
    struct FReplay;
    TSharedPtr<FReplay> Replay;
};

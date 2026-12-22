#pragma once

#include "CoreMinimal.h"
#include "FolioBout.h"

class AHUD;
class APlayerController;
class UCanvas;
struct FYard;
struct FYardProfile;
namespace RegiaYardUI
{
    struct FPanel;
    // The adjacent mode controls have a stable logical order even before
    // the canvas has painted its first set of pointer hit regions.
    inline TConstArrayView<FName> TrainingModes()
    {
        static const FName Items[]={"duel","drill","dummy"};
        return MakeArrayView(Items);
    }
}

// Menu state belongs to the visitor, never to an inventory item. Only FYard::Change
// commits a selection. The actor and the figures share the same trial profile.
struct FYardMenu
{
    void Draw(AHUD& HUD,UCanvas& Surface,FYard& Game);
    bool Input(APlayerController& PC,FYard& Game,float Dt);
    void Reset();
    FolioBout::FFocus Bout;
    FVector2D WalkPointer{-1.,-1.};
    void InspectCamera(const FYard& Game,float Dt,FVector& Target,float& Height,float& Azimuth);
    FName PreviewPart(const FYard& Game)const;
    bool FocusedPiece()const{return Inspecting&&CloseBlend>.9f;}
    static bool Verify(FString& Report);
    void StageShot(FYard& Game,FName Shot,int32 Frame);
    static void TestPad(APlayerController& PC,const FYard* Game,int32 Frame,FString& Report);

private:
    friend struct RegiaYardUI::FPanel;
    friend struct FLoadoutProbe;
    friend struct FShowroomProbe;
    struct FTarget
    {
        FName Op,Id;
        int32 Index=0;
        bool operator==(const FTarget& B)const{return Op==B.Op&&Id==B.Id&&Index==B.Index;}
    };
    struct FHit
    {
        float X,Y,W,H;
        FTarget Target;
        bool Contains(float U,float V)const{return U>=X&&V>=Y&&U<X+W&&V<Y+H;}
    };
    FName Tab,Selected,Filter,Socket;
    static constexpr int32 Columns=4,Rows=4;
    int32 First=0,PageRows=7,SpellSlot=0;
    bool Grid()const;
    bool NeedsHand(const FYard& Game)const;
    void ReturnToShield(FYard& Game);
    bool HasStock(const FYard& Game)const;
    // A fitting is a trial. Only Change writes to the visitor or purse.
    bool Fitting()const;
    static TConstArrayView<FName> Fittings();
    void FitSlot(FYard& Game,FName Part,FName Prefer=NAME_None);
    void BrowseFittings(FYard& Game,int32 DX,int32 DY);
    bool FitAction(FYard& Game,FTarget T);
    bool CheckFittings(FYard& Game,FString& Report);
    bool ShowFigures=false,ShowClasses=false;
    FName LastPurchase,BeforeShop;
    float TradePause=0.f;
    int32 LastStart()const;
    bool MatchSocket(const FYard& Game);
    bool Market=false,Keyboard=false,Controller=false,Dragging=false,Restored=false;
    float PointerX=-1,PointerY=-1,Scale=1,OffsetX=0,OffsetY=0;
    float MouseX=-1,MouseY=-1,Repeat=0,ConfirmTime=0;
    FTarget Focus,Confirm;
    // Transient navigation and pointer state. No pending equip is saved.
    FName ReturnShield,Purchase;
    float CommitClickTime=0,CommitClickX=0,CommitClickY=0;
    FName LastClick;
    float DoubleClick=0;
    bool Inspecting=false;
    float CloseBlend=0,CloseSize=0,CloseAngle=0;
    FVector ClosePivot=FVector::ZeroVector;
    TArray<FHit> Hits;
    TArray<FName> Entries;
    FHit Stage{},List{};

    void Select(FYard& Game,FName Id);
    void Refresh(FYard& Game,FName Prefer=NAME_None);
    void Switch(FYard& Game,FName NewTab);
    void Activate(FYard& Game,FTarget Target);
    void Navigate(FYard& Game,int32 DX,int32 DY);
    FTarget Command(const FYard& Game)const;
    FTarget Hover()const;
    bool Execute(FYard& Game,FTarget Target);
    bool ChoosingRefund()const;
    bool Project(const FYard& Game,FYardProfile& Out)const;
};

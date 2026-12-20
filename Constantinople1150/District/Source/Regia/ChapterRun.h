#pragma once
#include "CoreMinimal.h"
#include "ChapterLedger.h"
#include "ChapterState.h"
#include "CryptHUD.h"
#include "CryptSound.h"
#include "Yard.h"

class ADistrictMode;
class AVisitor;
class UCanvas;
class AHUD;
class APassers;
class APlayerController;
struct FChapelNave;
struct FCryptHall;
struct FCryptEvidence;
struct FYardCreature;
struct FChapelGate;
struct FValleyHomes;
struct FCryptProcession;

// A second stage on the live district map. The visitor stays safely in the
// street, so leaving by any path can restore the exact view and control mode.
struct FChapterRun
{
    FChapterState State;
    FChapterLedger Book;
    FCryptHUD HUD;
    FCryptSound Sound;
    TSharedPtr<FChapelNave> Nave;
    TSharedPtr<FCryptHall> Crypt;
    TSharedPtr<FCryptEvidence> Evidence;
    TSharedPtr<FChapelGate> Gate;
    TSharedPtr<FValleyHomes> Homes;
    TSharedPtr<FCryptProcession> ValleyHorde;
    bool Outside=false,AtGate=false,AtGoal=false;
    float Shift=0.f;
    TSharedPtr<FYardCreature> Procession[6];
    FVector Fallen[6]{};
    float FallenYaw[6]{};
    FVector Centre=FVector(0,0,-27600);
    FVector LastStep=FVector::ZeroVector;
    float Seconds=0,Beat=0,NoticeTime=0,FreeYaw=0,FreePitch=0;
    int32 Kills=0,Total=0,Focus=1,NearTag=-1;
    bool Active=false,Talk=false,Pad=false,Preview=false,AutoStart=false;
    bool Fighting=false,Failed=false,Under=false;
    bool SideVisit=false;
    FString Prompt,Notice;
    FVector WalkTarget=FVector::ZeroVector;
    bool HasTarget=false,OptionalTarget=false,CanGreet=false;
    int32 TargetTag=INDEX_NONE;
    FName Cue;
    int32 Tested=0,Turns=0,ReplayStep=0;
    int32 MapCheckFrame=INDEX_NONE;

    void Init(ADistrictMode& Mode);
    bool Tick(ADistrictMode& Mode,AVisitor& V,APlayerController& PC,float Dt,bool Available);
    bool Draw(ADistrictMode& Mode,AHUD& H,UCanvas& C);
    void Pose(APassers& Cast,const FYard& Game,float Dt);
    static bool VerifyCombat(FString& Report);
    void Rehearse(ADistrictMode& Mode,APlayerController& PC);
    void FilmAudio(ADistrictMode& Mode);

private:
    friend struct FRegiaPause;
    bool Enter(ADistrictMode& Mode,AVisitor& V,APlayerController& PC,bool SideOnly);
    void Return(ADistrictMode& Mode,AVisitor& V,APlayerController& PC);
    void Scene(ADistrictMode& Mode,APlayerController& PC);
    void Speak(ADistrictMode& Mode,APlayerController& PC);
    void Battle(FYard& Game,bool First);
    void AdvanceCombat(FYard& Game,float Dt);
    void FightTick(ADistrictMode& Mode,APlayerController& PC,float Dt);
    void WalkTick(ADistrictMode& Mode,APlayerController& PC,float Dt);
    void Aim(FYard& Game,float Dt,bool Snap);
    void LookAround(ADistrictMode& Mode,APlayerController& PC,float Dt);
    void HideDead();
    TWeakObjectPtr<APassers> ValleyOwner;
    float ExteriorTime=0.f;
    bool OpenValley(APassers& Crowd);
    void ValleyView(ADistrictMode& Mode,const FVector& Eye,float Dt);
    void Approach(ADistrictMode& Mode,APlayerController& PC);
    void ValleyTick(ADistrictMode& Mode,APlayerController& PC,float Dt);
    void CloseValley();
    void Announce(const FString& Text);
    void SoundTick(ADistrictMode& Mode);
};

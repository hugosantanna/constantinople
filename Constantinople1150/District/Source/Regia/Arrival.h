#pragma once

#include "CoreMinimal.h"
#include "ArrivalDraw.h"
#include "ArrivalScribe.h"
#include "ArrivalSound.h"
#include "ArrivalVoyage.h"
#include "Yard.h"

class FHarbourWater;

// The game mode owns the admission until the passenger is safely ashore.
// The character sheet uses the same preview, pose and rules as the yard.
// Browsing and backing out never touch the saved visitor.
struct FArrival
{
    FArrivalVoyage Voyage;
    FArrivalScribe Scribe;
    FArrivalSound Sound;
    FArrivalDraw Register;
    FYardProfile Original;
    EArrivalStep Step=EArrivalStep::Voyage;
    int32 Index=0;
    float Aspect=16.f/9.f;
    float Age=0.f,Seconds=0.f,Yaw=0.f,PointerX=-1.f,PointerY=-1.f;
    bool Started=false,Existing=false,Complete=false,Committed=false,Keep=false;
    bool Film=false,ArrivedBySkip=false,BoatReady=false,ShoreReady=false;
    bool Begin(FYard& Game,APassers& Cast,APlayerController& PC);
    void Choose(FYard& Game,int32 Which);
    void Confirm(FYard& Game,bool KeepGear);
    bool Update(FYard& Game,APlayerController& PC,float Dt);
    void Aim(FYard& Game,float Dt,const FHarbourWater* Water);
    void Pose(APassers& Cast,FYard& Game,float Dt);
    void Draw(AHUD& HUD,UCanvas& Surface,const FYard& Game);
    void Release();
};

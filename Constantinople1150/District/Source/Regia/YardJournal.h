#pragma once
#include "CoreMinimal.h"

class AActor;
class AHUD;
class UProceduralMeshComponent;
class UCanvas;
class APlayerController;
struct FYard;

// Optional fiction. The objective observes actions that have already passed
// their own gameplay checks, never adding a second trade or greeting system.
struct FYardJournal
{
    int32 Stage=0,Path=0,Focus=0;
    bool Pad=false,Open=false;
    float Flash=0;
    FString Title,Chapter,Voice,Line,Body,Goal,Hint;
    TArray<FString> Choices,Details,Marks;
    int32 ChoiceAt(float PointerX,float PointerY,int32 PixelsX,int32 PixelsY)const;
    void Draw(AHUD& Hud,UCanvas& Canvas,bool PT)const;
    void Toast(AHUD& Hud,UCanvas& Canvas,bool PT)const;
    void Welcome(AHUD& Hud,UCanvas& Canvas,bool PT,float Remaining)const;

    // Taken from the yard profile when it is read or when the visitor lands.
    // Deliberately absent from the journal file and every progression check.
    FName Calling;
    FString FirstThought(bool PT)const;
    FName Witness,Meeting,Method;
    bool Confirm=false,Writable=true;
    FString File;
    void Init(const FString& Filename,bool PT);
    void Compose(bool PT);
    void Next(bool PT);
    void Choose(bool PT);
    bool Handle(APlayerController& PC,bool& PT,bool Available,bool LocalCase=false);
    void Hear(const FString& Name,bool PT);
    void Receipt(int32 Orders,bool PT);
    void Practice(const FYard& Yard);
    FName Reward()const;
    TWeakObjectPtr<UProceduralMeshComponent> Trace;
    void Place(AActor& Street);
    static bool VerifyTrace(FString& Report);
    void Store();
    static bool Verify(FString& Report,const FString& Directory);
};

#pragma once

#include "CoreMinimal.h"
#include "StreetTalkDraw.h"

class APlayerController;
struct FYardJournal;

// The journal and baker still own the only persistent records. A topic lasts
// just for this exchange, including when the visitor changes the language.
struct FStreetTalk
{
    enum class EReply : uint8
    {
        Welcome, TakeNote, Thread, Witness, Sacks, Stranger, Family, Sea, Story,
        Strap, Trial, Seal, Neighbours, Aftermath, Cart, Journal, Bread, Leave
    };
    enum class EResult : uint8 { Listening, Leave, Journal, Bread };

    FName Who;
    FStreetTalkView View;
    int32 Coins=0,Ending=0;
    bool Carrying=false;
    EReply Topic=EReply::Welcome;
    TArray<EReply> Replies;

    static bool Knows(FName Speaker);
    void Compose(const FYardJournal& Journal,bool PT);
    EResult Choose(FYardJournal& Journal,int32 Index);
    EResult Handle(APlayerController& PC,FYardJournal& Journal,bool& PT);
    static bool Verify(FString& Report);
private:
    FVector2D Pointer=FVector2D(-1.,-1.);
};

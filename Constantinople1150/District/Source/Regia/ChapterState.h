#pragma once
#include "CoreMinimal.h"

struct FYardJournal;

// The Blue Knot owns the bakery dispute and its reward. This file records
// the subsequent chapter only. An empty filename keeps previews in memory.
struct FChapterState
{
    int32 Step=0,Choice=0,Path=0;
    int32 Rescued=0; // One bit per recovered burial tag.
    bool TracksSide=false,SideDone=false;
    bool Writable=true,Recovered=false;
    FString File;

    void Init(const FString& Filename,const FYardJournal& Journal);
    void Sync(const FYardJournal& Journal);
    bool Advance(int32 ExpectedStep,int32 Pick=0);
    bool Rescue(int32 Id);
    void TrackSide(bool Enabled);
    static bool Verify(FString& Report,const FString& Directory);

private:
    FString LastSaved;
    void Store();
};

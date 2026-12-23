#pragma once

#include "CoreMinimal.h"

struct FNeighbour;
struct FRegiaRig;

namespace StreetLife
{
    bool CheckEastDuties();

    // Unnamed neighbours use a role. Household names belong to the route.
    FString Name(const FNeighbour& N,const FRegiaRig& Rig,bool PT,bool FirstHill=false);

    // Visit counts earlier greetings of this person, independently of
    // household stops. Repainting or switching languages consumes no line.
    FString Reply(const FNeighbour& N,const FRegiaRig& Rig,int32 Index,int32 Visit,
        bool PT,bool Evening,int32 Stage,int32 Path,int32 Ending,bool FirstHill=false);
}

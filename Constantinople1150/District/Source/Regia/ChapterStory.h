#pragma once
#include "CoreMinimal.h"

// Chapter I is original fiction. Step and Choice come from FChapterState.
// Path retains the Blue Knot verdict (1 for Leon, 2 for Anna).
namespace ChapterStory
{
    FString Heading(bool PT);
    FString Title(int32 Step,bool PT);
    FString Objective(int32 Step,bool PT);
    FString Voice(int32 Step,bool PT);
    FString Line(int32 Step,int32 Path,int32 Choice,bool PT);
    FString Action(int32 Step,bool PT);

    // The token can be redeemed (1) or surrendered as evidence (2).
    FString Ending(int32 Choice,bool PT);
    FString Consequence(int32 Choice,bool PT);

    FString SideTitle(bool PT);
    FString SideGoal(int32 Mask,bool PT);
    FString NameTag(int32 Id,bool PT);
}

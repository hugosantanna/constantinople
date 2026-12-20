#pragma once

#include "CoreMinimal.h"

class AHUD;
class APlayerController;
class UCanvas;
struct FChapterState;
struct FYardJournal;

// A reader for three independent records. The owner handles transitions,
// cursor capture, translation changes and all persistent progress.
struct FChapterLedger
{
    bool Open=false,Pad=false;
    int32 Focus=0; // Chapter, optional errand, Blue Knot.

    void Show(bool UsingPad,const FChapterState& Chapter);
    void Draw(AHUD& Hud,UCanvas& Canvas,bool PT,const FChapterState& Chapter,const FYardJournal& Journal);

    // 0 consumed, 1 return, 2 Blue Knot, 3 enter/resume chapter,
    // 4 toggle optional tracking, 5 begin/resume the optional errand.
    int32 Handle(APlayerController& PC,const FChapterState& Chapter,const FYardJournal& Journal);

private:
    int32 Hover=INDEX_NONE;
};

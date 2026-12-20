#pragma once

class AHUD;
class UCanvas;
struct FStoryGoal;
namespace RegiaYardUI { struct FPaint; }

namespace StoryHUD
{
// Shared with the street map. X and Y specify the centre in paint units.
void Seal(RegiaYardUI::FPaint& P,const FStoryGoal& Goal,float X,float Y,float Size);

// The church and crypt already have a tracker in CryptHUD.
void Draw(AHUD& H,UCanvas& C,const FStoryGoal& Goal,bool PT,bool MarkerOnly=false);
}

#pragma once
#include "Yard.h"

namespace Wardrobe
{
    // The same four groups drive the shelf, its clickable headings and
    // the controller shortcut. Keep catalogue order inside each group.
    enum EFamily : int32 {OneHand,TwoHands,Ranged,Arcane,FamilyCount};
    inline EFamily Family(const FYardItem& D)
    {
        if(D.Family=="arcane")return Arcane;
        if(D.Family=="bow")return Ranged;
        return D.Hands==2?TwoHands:OneHand;
    }
}

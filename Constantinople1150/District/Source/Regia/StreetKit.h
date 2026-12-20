#pragma once

#include "Yard.h"
#include "YardArms.h"

// The existing pedestrian owns the wool simulation, face, body and hands.
// Only the removable pieces belong to this cache. Never release the body.
struct FStreetKit
{
    void Fit(APassers& Cast,UPoseableMeshComponent& Body,const TMap<FName,FName>& Gear,float Arm);
    void Hide();
    void Release();
    int32 Visible()const;

private:
    FYardFigure Figure;
    FYardFighter Outfit;
    bool Fitted=false;
};

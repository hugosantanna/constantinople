#pragma once

#include "Yard.h"

// One stamina rule for the simulation and the five combat prompts.
// Recovery, range, interrupts and buffered input still belong to Act.
namespace YardEffort
{
inline float Cost(const FYardFighter& Fighter,FName Key)
{
    if(Key=="dodge")return Fighter.Has("slip")?17.f:25.f;
    if(Key=="bash")return 18.f;
    return Fighter.Stats.Cost*(Key=="heavy"?1.62f:1.f);
}
inline bool Enough(const FYardFighter& Fighter,float Cost)
{
    return Fighter.Stamina+.001f>=Cost;
}
inline bool CanRaiseGuard(const FYardFighter& Fighter)
{
    return Fighter.Stamina>3.f;
}
}

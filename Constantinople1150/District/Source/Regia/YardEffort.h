#pragma once

#include "Yard.h"

// The HUD reads the same thresholds as the simulation. Timing, contact
// and the short input buffer are still handled by Act.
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
inline bool Recovering(const FYardFighter& Fighter)
{
    return Fighter.Action.Kind=="break"||Fighter.Action.Kind=="stagger";
}
inline bool Full(const FYardFighter& Fighter,FName Key)
{
    if(Key=="red"||Key=="mend")return Fighter.HP>=Fighter.Stats.HP;
    if(Key=="blue")return Fighter.Mana>=Fighter.Stats.Mana;
    return Key=="green"&&Fighter.Stamina>=Fighter.Stats.Stamina;
}
}

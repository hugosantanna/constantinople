#pragma once
#include "CoreMinimal.h"

// Foot placement in the vault follows the movement accepted by the room.
// The same rig can also rehearse independent duels without this signal.
struct FDelveStride
{
    enum : int32 { Open, Reverse, Finish, Heavy, Evade };
    int32 Beat=INDEX_NONE;
    float Travel=0,Remaining=0;
    static constexpr float EvadeTime=.34f;
    static constexpr float EvadeBase=392.f;
    static constexpr float EvadeBurst=514.f;

    static float EvadeSpeed(float Progress)
    {
        return EvadeBase+EvadeBurst*FMath::Sin(PI*Progress);
    }
    static float EvadeLeft(float Progress)
    {
        return EvadeTime*(EvadeBase*(1.f-Progress)+EvadeBurst*(1.f+FMath::Cos(PI*Progress))/PI);
    }
    void Begin(int32 Count)
    {
        Beat=Count;
        Travel=Remaining=0;
    }
    // Measure only the stroke's forward contribution. A held move is still
    // a walk. The pier, a plant command or an iced foe can stop the lunge.
    void Land(double Moved,float Command,float Left)
    {
        Travel+=FMath::Clamp(float(Moved),0.f,Command);
        Remaining=FMath::Max(0.f,Left);
        if(Moved<Command*.45f&&Command>.5f)Remaining=0;
    }
};

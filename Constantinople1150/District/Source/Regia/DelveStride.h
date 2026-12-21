#pragma once
#include "CoreMinimal.h"

// Facing of the rendered actor. Targeting, collision and damage keep
// using the fighter's committed heading. Advance on the simulation clock
// so a parry pause freezes the turn, including the recovering heel.
struct FDelveTurn
{
    float Facing=0.f,Waist=0.f,Heel[2]{},Lift[2]{};
    float Step=0.f;
    int32 Air=INDEX_NONE;

    // A new attack can arrive while the resident is facing away from
    // its target. Spend the available wind-up on the turn. Distribute
    // it over the remaining ticks and meet the heading before contact.
    void Track(float Goal,float Left,float Dt,bool Planted)
    {
        if(Dt<=0.f)return;
        const float Delta=FMath::FindDeltaAngleDegrees(Facing,Goal);
        const float Free=FMath::Clamp(Delta,-720.f*Dt,720.f*Dt);
        const float Turn=Left>0.f?Delta*FMath::Min(1.f,1.12f*Dt/Left):Free;
        Facing=FRotator::NormalizeAxis(Facing+Turn);
        if(!Planted)
        {
            Air=INDEX_NONE;
            Waist=Step=Heel[0]=Heel[1]=Lift[0]=Lift[1]=0.f;
            return;
        }
        Waist=FMath::Clamp((Waist-Turn)*FMath::Max(0.f,1.f-22.f*Dt),-19.f,19.f);
        // Keep one heel down during a redirect. Use the foot with the
        // larger error on the next step, even when the turn reverses.
        for(float& Offset:Heel)Offset=FMath::Clamp(Offset-Turn,-30.f,30.f);
        if(Air==INDEX_NONE)
        {
            const float L=FMath::Abs(Heel[0]),R=FMath::Abs(Heel[1]);
            if(FMath::Max(L,R)>9.f)
            {
                Air=FMath::Abs(L-R)<.1f?(Turn>=0.f?1:0):(L>R?0:1);
                Step=0.f;
            }
            else if(FMath::Abs(Turn)<.25f)
                for(float& Offset:Heel)Offset*=FMath::Max(0.f,1.f-11.f*Dt);
        }
        if(Air!=INDEX_NONE)
        {
            Step=FMath::Min(1.f,Step+Dt/.092f);
            const float U=FMath::SmoothStep(.01f,.85f,Step);
            const float Lead=FMath::Clamp(Turn*(.021f/Dt),-15.f,15.f);
            Heel[Air]=FMath::Lerp(Heel[Air],Lead,U);
            Lift[Air]=5.2f*FMath::Square(FMath::Sin(PI*Step));
            if(Step>=1.f){Lift[Air]=0.f;Air=INDEX_NONE;}
        }
    }
};

// Foot placement in the vault follows the movement accepted by the room.
// The same rig can also rehearse independent duels without this signal.
struct FDelveStride
{
    enum : int32 { Open, Reverse, Finish, Heavy, Evade };
    int32 Beat=INDEX_NONE;
    FDelveTurn Turn;
    // During recovery a held follow-up can prepare its starting guard.
    // Let the player release or change the order until the next attack.
    int32 Prepare=INDEX_NONE;
    float Blend=0.f;
    int32 Contacts=0;
    int32 LeadPulse=INDEX_NONE;
    bool Deflected=false;
    float Travel=0,Remaining=0;
    // When the resident evades out of stagger, the shoulders are still
    // recoiling even as the feet start their next push.
    float Recoil=-1.f;
    // The push and landing spend less ground than the shoulder and back.
    // Integrate the path by endpoints. The last partial tick then spends
    // just the last centimetre, even on a free roll straight down an aisle.
    static constexpr float EvadeTime=.58f;
    static constexpr float EvadeDistance=255.f;
    static constexpr float Protection=.335f;
    static float EvadeLeft(float Progress)
    {
        if(Progress>=1.f)return 0.f;
        if(Progress<=0.f)return EvadeDistance;
        return EvadeDistance*(1.f-Progress+.72f*FMath::Sin(2.f*PI*Progress)/(2.f*PI));
    }
    void Begin(int32 Count,float Falling=-1.f)
    {
        if(Count!=Prepare||Count==INDEX_NONE)Blend=0.f;
        Prepare=INDEX_NONE;
        Contacts=0;
        LeadPulse=INDEX_NONE;
        Deflected=false;
        Beat=Count;
        Travel=Remaining=0;
        Recoil=Count==Evade?Falling:-1.f;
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

#pragma once
#include "CryptLayout.h"
#include "CryptLoot.h"

// The map may be opened before a clear. Signs appear only after one.
// Both read a copy of the satchel and the exact room used by the door.
struct FCryptChoice
{
    FCryptRoom Room;
    FCryptLoot Reward;
    int32 Weapon=INDEX_NONE;

    static FCryptRoom Beyond(uint32 Serial,const FCryptRoom& Here,bool Treasure)
    {
        return CryptLayout::Make(Serial,Here.Depth+int32(Here.Boss),
            Here.Boss?0:Here.Index+1,Treasure?1:0);
    }

    static FCryptChoice Preview(FCryptSatchel Bag,const FCryptRoom& Here,bool Cleared,bool Treasure)
    {
        FCryptChoice Choice;
        Choice.Room=Beyond(uint32(Bag.Serial),Here,Treasure);
        if(!Cleared&&!CryptLoot::Collect(Bag,Here.Seed,Here.Depth,Here.Index,Here.Boss,Here.Treasure))
            return Choice;
        const auto& Next=Choice.Room;
        if(CryptLoot::Collect(Bag,Next.Seed,Next.Depth,Next.Index,Next.Boss,Next.Treasure,&Choice.Reward))
            Choice.Weapon=Bag.LastWeapon;
        return Choice;
    }

    static float OnEntry(float HP,float Maximum,bool Treasure)
    {
        return FMath::Min(Maximum,HP+(Treasure?0.f:.15f*Maximum));
    }

    static int32 ShownGain(float Before,float After)
    {
        // The HUD rounds health upward. Subtract the two displayed values
        // so both forecasts and the green pulse agree, even at the cap.
        return FMath::CeilToInt(After)-FMath::CeilToInt(Before);
    }

    static FString Rest(float HP,float Maximum,bool PT)
    {
        const float Rested=OnEntry(HP,Maximum,false);
        const int32 Gain=ShownGain(HP,Rested);
        if(Gain<=0)return PT?TEXT("Vida cheia"):TEXT("Full health");
        return FString::Printf(TEXT("+%d %s  ·  %d / %d"),Gain,PT?TEXT("de vida"):TEXT("health"),
            FMath::CeilToInt(Rested),FMath::CeilToInt(Maximum));
    }
};

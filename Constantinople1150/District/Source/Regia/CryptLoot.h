#pragma once
#include "CoreMinimal.h"

// The resident owns these finds separately from Bronze Yard and the old case.
// Boss bells stay on display. Only the other three materials can be spent.
struct FCryptLoot
{
    int32 Iron=0,Silver=0,Amber=0,Trophies=0;
    bool operator==(const FCryptLoot&)const=default;
    bool Empty()const{return *this==FCryptLoot{};}
};

// The whole persistent economy. The store owns Revision. Keep the rank order
// stable within a save version. Zero means locked, one is a plain weapon.
struct FCryptProfile
{
    static constexpr int32 Version=1,WeaponCount=11,MaxRank=4;
    uint64 Revision=0;
    int32 Serial=0,LastDeposit=0,Returns=0,BestFloor=0;
    FCryptLoot Chest,Receipt;
    int32 Ranks[WeaponCount]={1,1}; // sword and shield, longsword
    int32 Equipped=0;
    bool operator==(const FCryptProfile&)const=default;
};

// Ephemeral. Death or leaving the game discards the entire satchel.
struct FCryptSatchel
{
    FCryptLoot Carried;
    int32 Serial=0,Deepest=0,LastSlot=INDEX_NONE;
    // Rack bits fixed at departure, then discoveries carried at risk.
    uint32 LockedMask=0,FoundMask=0;
    // Replay keys only select rooms. A fresh serial still owns every visit
    // and is the only deposit authority. Neither field enters the save.
    uint32 PalaceSeed=0;
    bool TreasureEntry=false;
    uint32 LayoutSeed()const
    {
        return PalaceSeed?(PalaceSeed^(TreasureEntry?0xda771b29u:0x6a7130a8u)):uint32(Serial);
    }
    int32 LastWeapon=INDEX_NONE; // only the most recently cleared room
    bool operator==(const FCryptSatchel&)const=default;
};

namespace CryptLoot
{
    bool Valid(const FCryptProfile& Home);
    // Save this new serial before entering. Only a successful deposit consumes
    // the satchel. For a failed save, retain the pre-deposit copies for retry.
    bool Depart(FCryptProfile& Home,FCryptSatchel& Bag);
    // One claim per cleared room in order. Seed is the room seed. Floor starts
    // at one and Slot at zero. A boss room can also contain treasure.
    bool Collect(FCryptSatchel& Bag,uint32 Seed,int32 Floor,int32 Slot,bool Boss,
        bool Treasure=false,FCryptLoot* Found=nullptr);
    bool Deposit(FCryptProfile& Home,FCryptSatchel& Bag);
    int32 DropCount(const FCryptSatchel& Bag);
    bool FoundWeapon(const FCryptSatchel& Bag,int32 Index);
    FString WeaponSummary(const FCryptSatchel& Bag,bool PT);

    FName Weapon(int32 Index);
    bool Equip(FCryptProfile& Home,int32 Index);
    FCryptLoot Cost(const FCryptProfile& Home,int32 Index);
    // An enchanted weapon already owned on an older save remains usable.
    // The bell authorizes a new unlock and is never spent.
    bool NeedsBell(const FCryptProfile& Home,int32 Index);
    bool CanImprove(const FCryptProfile& Home,int32 Index);
    bool Improve(FCryptProfile& Home,int32 Index);
    // Multipliers for outgoing damage, stamina spent blocking and recovery
    // after a missed heavy swing. Never alter the practice kit.
    float Power(const FCryptProfile& Home);
    float GuardCost(const FCryptProfile& Home);
    float Recovery(const FCryptProfile& Home);

    FString Label(int32 Index,bool PT);
    FString Style(int32 Index,bool PT);
    FString Summary(const FCryptLoot& Goods,bool PT);
    FString Benefit(const FCryptProfile& Home,int32 Index,bool PT);
    bool Verify(FString& Report);
}

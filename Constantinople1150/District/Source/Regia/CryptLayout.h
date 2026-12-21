#pragma once
#include "CoreMinimal.h"

enum class ECryptGuardian : uint8 { Keeper, Ferryman, Sentinel, None };

// A room is addressed by the run seed, one-based depth, zero-based index
// and the door taken to get here. Seed below belongs to this encounter.
struct FCryptRoom
{
    int32 Depth=1,Index=0,Count=2,Layout=0,Theme=0;
    uint32 Seed=0;
    bool Boss=false,Treasure=false;
    ECryptGuardian Guardian=ECryptGuardian::None;
};

namespace CryptLayout
{
    // Version 2 changes only the guardian order after the first three floors.
    constexpr int32 Version=2,LayoutCount=12,MaxPillars=4;
    constexpr double PillarRadius=85.;

    // Both routes rejoin at the next choice. The last room holds the boss.
    FCryptRoom Make(uint32 Seed,int32 Depth,int32 Index,int32 Route=0);

    // Room-local centimetres. Layout 0 is the fixed practice hall.
    FVector Arrival();
    FVector Station(int32 Near);
    TArray<FVector> Pillars(int32 Layout);
    // Same coordinates without allocating on every movement or sight test.
    TConstArrayView<FVector> Columns(int32 Layout);
    bool Verify(FString& Report);
}

#pragma once

// Independent expectations for the native First Hill inspection routes.
// Tools/hinged_doors_check.py --scene compares this inventory with the bake.
// The bakery and St George each have two leaves on a single entrance.
namespace FirstHillFrontages
{
    constexpr int AbbeyHomes=9;
    constexpr int MonasteryCells=6;
    constexpr int QuayRooms=8;
    constexpr int EastRooms=19;
    constexpr int TackRooms=1;
    constexpr int QuayCounters=8;
    constexpr int EastCounters=11;
    constexpr int BoukoleonCounters=1;
    constexpr int KitchenCounters=1;

    constexpr int StreetDoors=QuayRooms+EastRooms;
    constexpr int Entrances=2+AbbeyHomes+MonasteryCells+StreetDoors+TackRooms;
    constexpr int Counters=QuayCounters+EastCounters+BoukoleonCounters+KitchenCounters;
}

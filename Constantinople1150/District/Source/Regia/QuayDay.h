#pragma once
#include "CityWeek.h"

// Kept in sync with city_cast.py. The visit byte on disk is still the
// existing role followed by the daylight, speech and seat flags.
enum class EStreetRole : unsigned char
{
    Standard, Home, Lane, Vault, Drill, Hoist, Elder, Tutor, Listener, Worker,
    Driver, Vigil, Fruit, Catch, Wine, Net
};

namespace RegiaShifts
{
    constexpr bool OnDuty(EStreetRole Role,const RegiaWeek::FWeek& Week)
    {
        switch(Role)
        {
            case EStreetRole::Driver: return Week.FreshCatch();
            case EStreetRole::Fruit: return Week.Gathering();
            case EStreetRole::Catch:
            case EStreetRole::Net: return Week.ShoreCrew();
            case EStreetRole::Wine: return Week.WineBoat();
            default: return true;
        }
    }

    struct FPosition
    {
        double Along;
        bool Loaded;
        bool Moving;
    };

    // Daily deliveries always start at the same source. Travelling time is
    // proportional to real path length. No hidden return teleport at the pier.
    // The short boat-to-stall job makes several journeys in the same day.
    inline FPosition Delivery(double Seconds,double Out,double Length,double Loading,double Unloading)
    {
        const int Journeys=Length>=20000.?1:int(RegiaSky::Day/(Length/119.+Loading+Unloading));
        const double Span=RegiaSky::Day/(Journeys>0?Journeys:1);
        if(Seconds>=RegiaSky::Day)return {Length,false,false};
        const double Phase=Seconds>0.?std::fmod(Seconds,Span):0.;
        const double Speed=Length/(Span-Loading-Unloading);
        const double Arrival=Loading+Out/Speed;
        if(Phase<=Loading)return {0.,Phase>=Loading*.48,false};
        if(Phase<Arrival)return {(Phase-Loading)*Speed,true,true};
        if(Phase<=Arrival+Unloading)return {Out,Phase<Arrival+Unloading*.43,false};
        return {Out+(Phase-Arrival-Unloading)*Speed,false,true};
    }
}

#pragma once

#include "SkyOrbit.h"

// Street schedules use the sky's dawn as the start of their work day.
// Weekday keys are stable for bookmarks and the optional -Weekday=0..6.
// This illustrative harvest week is not tied to a specific Julian date.
namespace RegiaWeek
{
    enum EDay : int { Sunday, Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Count };

    struct FWeek
    {
        int Day=Monday;
        int LunarDay=0;
        constexpr bool Restore(int Value)
        {
            if(Value<0||Value>=Count)return false;
            Day=Value;
            return true;
        }
        constexpr bool RestoreMoon(int Value)
        {
            if(Value<0||Value>=RegiaSky::LunarDays)return false;
            LunarDay=Value;
            return true;
        }
        constexpr void Advance(int Days=1)
        {
            Day=(Day+(Days%Count)+Count)%Count;
            constexpr int N=RegiaSky::LunarDays;
            LunarDay=(LunarDay+(Days%N)+N)%N;
        }
        RegiaSky::FFrame At(double Seconds)const
        {
            return RegiaSky::Sample(RegiaSky::Wrap(Seconds),LunarDay);
        }
        // Called on forward elapsed time only. Reframing a camera or
        // restoring a saved light state must not advance the fishermen.
        bool CrossDawn(double Seconds)
        {
            if(Seconds<RegiaSky::Period||!std::isfinite(Seconds))return false;
            constexpr int Span=Count*RegiaSky::LunarDays;
            Advance(int(std::fmod(std::floor(Seconds/RegiaSky::Period),double(Span))));
            return true;
        }

        // The two gold marks are a player aid. Saturday is a working day.
        constexpr bool Weekend()const {return Day==Saturday||Day==Sunday;}
        constexpr bool ShoreCrew()const {return Day!=Sunday;}
        constexpr bool FreshCatch()const {return Day==Monday||Day==Wednesday||Day==Friday||Day==Saturday;}
        constexpr bool Gathering()const {return Day==Monday||Day==Tuesday||Day==Thursday||Day==Friday;}
        constexpr bool WineBoat()const {return Day==Wednesday||Day==Saturday;}
    };
}

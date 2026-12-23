#pragma once

#include <cmath>

// The Sun keeps the established light-desk day. The Moon has its own
// calendar, with an eclipse sightline from 8 September 1150 (Julian).
// The repeating season is a game convention. See Docs/LunarSky.md.
namespace RegiaSky
{
    inline constexpr double Day=720.,Evening=300.,Late=180.,Period=Day+Evening+Late;
    inline constexpr double Morning=121.77,AfterSunset=752.,AfterMidnight=1062.;
    inline constexpr double Degrees=3.14159265358979323846/180.;
    inline constexpr double Latitude=41.008*Degrees,East=-33.5;
    inline constexpr int Rates[]={1,6,30};
    inline constexpr double Month=29.5;
    inline constexpr int EclipseDay=2,EclipseInterval=177,LunarDays=2*EclipseInterval;
    inline constexpr double Greatest=786.,EclipseDuration=346.9*Period/1440.;
    static_assert(12.*Month==LunarDays);

    inline double Wrap(double Seconds)
    {
        double T=std::fmod(Seconds,Period);
        return T<0.?T+Period:T;
    }

    inline double Ease(double A,double B,double X)
    {
        const double Fraction=(X-A)/(B-A);
        if(Fraction<=0.)return 0.;
        if(Fraction>=1.)return 1.;
        return Fraction*Fraction*(3.-2.*Fraction);
    }

    struct FDisk
    {
        double Altitude=0.,Yaw=0.;
    };

    inline FDisk Disk(double Hour,double Declination)
    {
        const double C=std::cos(Declination),S=std::sin(Declination);
        const double P=std::cos(Latitude),Q=std::sin(Latitude);
        const double Meridian=C*std::cos(Hour);
        const double X=-C*std::sin(Hour),Y=Q*Meridian-P*S,Z=Q*S+P*Meridian;
        return {std::asin(Z)/Degrees,East+std::atan2(Y,X)/Degrees};
    }

    struct FFrame
    {
        double Seconds=0.,HourAngle=0.;
        FDisk Sun,Moon;
        float Dusk=0.f,Twilight=0.f,Stars=0.f,SunGain=0.f,MoonGain=0.f;
        float Phase=0.f,Illuminated=0.f,MoonDim=1.f,Eclipse=0.f;
        bool Dark=false,Quiet=false;

        // The phase starts at conjunction. A full Moon has Phase=.5.
        int PhaseIndex()const {return int(Phase*8.f+.5f)%8;}
        bool Totality()const {return Eclipse>=1.353f&&Eclipse<=1.647f;}

        // Stars is the bounded twilight visibility used by the city lights.
        // Only the sky material gets the extra contrast. Let detail return
        // as the Moon sets or enters shadow, and ease it in after sunset.
        float StarRadiance()const
        {
            const float Moonlight=MoonGain*MoonDim;
            return Stars*(1.f+Stars*(1.45f-.90f*Moonlight));
        }
    };

    inline void LunarOrbit(FFrame& F,double DaysFromTotality)
    {
        // Freeze the stellar epoch with the rest of the harvest sky. JPL
        // Horizons gives these apparent geocentric longitude, latitude and
        // solar right ascension at greatest eclipse. Thirteen node passages
        // per six months keep opposite crossings continuous at year-end.
        constexpr double Ecliptic=23.55*Degrees,SunRA=172.64522*Degrees;
        const double Months=DaysFromTotality/Month;
        const double Orbit=360.*Degrees*Months;
        const double Longitude=352.0063264*Degrees+Orbit;
        const double Beta=(.0406+5.145*std::sin(Orbit*13./12.))*Degrees;
        const double X=std::cos(Longitude)*std::cos(Beta);
        const double Y=std::sin(Longitude)*std::cos(Beta);
        const double Z=std::sin(Beta);
        const double Declination=std::asin(Y*std::sin(Ecliptic)+Z*std::cos(Ecliptic));
        const double RA=std::atan2(Y*std::cos(Ecliptic)-Z*std::sin(Ecliptic),X);
        F.Moon=Disk(F.HourAngle+SunRA-RA,Declination);
        // Local parallax moves the limb by up to about a degree near the water.
        const double Alt=F.Moon.Altitude*Degrees;
        F.Moon.Altitude=std::atan2(std::sin(Alt)-std::sin(.957*Degrees),std::cos(Alt))/Degrees;

        // Use the same apparent separation as the material's terminator.
        // A power curve makes a quarter disc cast much less light than half
        // the peak. The local oil lights keep their own schedules.
        F.Phase=float(Months+.5-std::floor(Months+.5));
        const double A=F.Moon.Altitude*Degrees,B=F.Sun.Altitude*Degrees;
        const double Dot=std::sin(A)*std::sin(B)+std::cos(A)*std::cos(B)*
                         std::cos((F.Moon.Yaw-F.Sun.Yaw)*Degrees);
        const double Lit=.5-.5*Dot;
        F.Illuminated=float(Lit<0.?0.:Lit>1.?1.:Lit);
        const float L=F.Illuminated;
        F.MoonDim=L>=.994f?1.f:(L<.006f?0.f:(L-.006f)/.988f);
        F.MoonDim=F.MoonDim*F.MoonDim*F.MoonDim;

        // Zero means no event. From first to last penumbral contact pass
        // 1..2 to the shader. Keep the light continuous at every contact.
        const double T=std::remainder(DaysFromTotality,double(EclipseInterval))*Period/EclipseDuration;
        if(std::abs(T)<=.5)
        {
            F.Eclipse=float(1.5+T);
            const double In=.5-std::abs(T);
            F.MoonDim*=float(1.-.14*Ease(0.,.178,In)-.815*Ease(.178,.353,In));
        }
    }

    // Standalone samples can cross dawn. The live calendar passes the
    // within-day clock once it has itself counted the elapsed dawns.
    inline FFrame Sample(double Seconds,int LunarDay=0)
    {
        FFrame F;
        F.Seconds=Wrap(Seconds);
        F.Dark=F.Seconds>=Day;
        F.Quiet=F.Seconds>=Day+Evening;
        // Slow the daytime arc gently, retaining a continuous velocity
        // when lanterns change and at the end of the twenty-minute loop.
        const double Angle=(F.Seconds-Day*.5)*(360.*Degrees/Period);
        F.HourAngle=Angle-.08*std::sin(Angle);
        // The first walking view matches the light desk's morning setting
        // (23 degrees above the horizon, rays heading to 155 degrees).
        F.Sun=Disk(F.HourAngle,8.84205*Degrees);
        LunarOrbit(F,LunarDay-EclipseDay+(Seconds-Greatest)/Period);
        const double H=F.Sun.Altitude;
        F.Dusk=float(1.-Ease(-7.,7.,H));
        F.Twilight=float(Ease(-9.,-1.,H)*(1.-Ease(-1.,11.,H)));
        F.Stars=float(1.-Ease(-11.,-3.,H));
        // SkyAtmosphere handles transmission on the low part of the arc.
        F.SunGain=float(Ease(-10.,-1.,H)*(.72+.28*Ease(-1.,21.,H)));
        F.MoonGain=float((1.-Ease(-5.,4.,H))*Ease(-1.,7.,F.Moon.Altitude));
        return F;
    }
}

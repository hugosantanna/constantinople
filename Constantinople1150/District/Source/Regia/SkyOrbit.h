#pragma once

#include <cmath>

// One illustrative day above the city's east-south grid. The orbit is
// expressed in play seconds so the existing households keep their hours.
// Absolute dates and the particular moon phase are artistic choices.
namespace RegiaSky
{
    inline constexpr double Day=720.,Evening=300.,Late=180.,Period=Day+Evening+Late;
    inline constexpr double Morning=121.77,AfterSunset=752.,AfterMidnight=1062.;
    inline constexpr double Degrees=3.14159265358979323846/180.;
    inline constexpr double Latitude=41.008*Degrees,East=-33.5;
    inline constexpr int Rates[]={1,6,30};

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
        bool Dark=false,Quiet=false;
    };

    inline FFrame Sample(double Seconds)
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
        F.Moon=Disk(F.HourAngle-170.*Degrees,-5.*Degrees);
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

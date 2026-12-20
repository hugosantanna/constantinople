#include "DistrictMode.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

// Exercise both the continuous orbit and the installed light components.
// SkyCycle records the sampled values alongside the fixed-camera pictures.
bool ADistrictMode::CheckSky()
{
    auto& Sky=Celestial;
    if(!Sky.Ready()||!Sky.bActive||Route.IsEmpty())return false;
    auto Check=[&](bool OK,const TCHAR* Where)
    {
        if(OK)++Sky.Checks;
        else UE_LOG(LogTemp,Error,TEXT("REGIA sky check failed at %s"),Where);
        return OK;
    };
    const int32 Initial=Sky.Week.Day;
    const auto Start=RegiaSky::Sample(RegiaSky::Morning);
    if(!Check(FMath::Abs(Start.Sun.Altitude-23.)<.03&&FMath::Abs(Start.Sun.Yaw+25.)<.03,TEXT("morning match")))return false;
    auto LastFrame=RegiaSky::Sample(0.);
    for(int32 I=1;I<=24000;++I)
    {
        auto F=RegiaSky::Sample(I*.05);
        auto SmallStep=[](const RegiaSky::FDisk& A,const RegiaSky::FDisk& B)
        {
            return FMath::Abs(A.Altitude-B.Altitude)<.019&&
                FMath::Abs(FMath::FindDeltaAngleDegrees(A.Yaw,B.Yaw))<.04;
        };
        if(!Check(SmallStep(LastFrame.Sun,F.Sun)&&SmallStep(LastFrame.Moon,F.Moon)&&
            FMath::Abs(F.Dusk-LastFrame.Dusk)<.003f&&FMath::Abs(F.SunGain-LastFrame.SunGain)<.003f&&
            FMath::Abs(F.MoonGain-LastFrame.MoonGain)<.003f&&FMath::Abs(F.Stars-LastFrame.Stars)<.004f,
            TEXT("orbital continuity")))return false;
        LastFrame=F;
    }
    SetStreetHour(false,false);
    ChangeHour(true);
    AdvanceHour(20.f);
    if(!Check(bHoldTime&&Sky.Frame.Seconds==RegiaSky::Morning,TEXT("hold")))return false;
    ChangeHour(true);
    ChangeSkySpeed();
    AdvanceHour(1.f);
    if(!Check(Sky.Speed()==6&&FMath::Abs(Sky.Frame.Seconds-RegiaSky::Morning-6.)<.001,TEXT("time lapse")))return false;
    ChangeSkySpeed();
    ChangeSkySpeed();
    ChangeHour(false);
    if(!Check(bNight&&!bLateNight&&WantsTorch()&&Sky.Speed()==1,TEXT("evening key")))return false;
    ChangeHour(false);
    if(!Check(bNight&&bLateNight&&WantsTorch(),TEXT("late key")))return false;
    ChangeHour(false);
    if(!Check(!bNight&&!bLateNight&&!WantsTorch(),TEXT("morning key")))return false;
    if(!Check(Sky.Week.Day==(Initial+1)%RegiaWeek::Count,TEXT("morning key changes day once")))return false;
    for(double Boundary:{RegiaSky::Day,RegiaSky::Day+RegiaSky::Evening,RegiaSky::Period})
    {
        SeekSky(Boundary-.04);
        const auto Before=Sky.Frame;
        const float PreviousEnergy=Sky.Solar->Intensity,PreviousMoon=Sky.Lunar->Intensity;
        AdvanceHour(.08f);
        if(!Check((bNight!=Before.Dark||bLateNight!=Before.Quiet)&&WantsTorch()==bNight&&
            FMath::Abs(SkyDusk-Before.Dusk)<.005f&&FMath::Abs(Sky.Solar->Intensity-PreviousEnergy)<.09f&&
            FMath::Abs(Sky.Lunar->Intensity-PreviousMoon)<.01f,TEXT("street boundary")))return false;
    }
    if(!Check(Sky.Week.Day==(Initial+2)%RegiaWeek::Count,TEXT("real dawn and camera seeks")))return false;
    SeekSky(RegiaSky::Period-.1);
    ChangeHour(true);AdvanceHour(12.f);
    if(!Check(Sky.Week.Day==(Initial+2)%RegiaWeek::Count,TEXT("held dawn")))return false;
    ChangeHour(true);
    ChangeSkySpeed();ChangeSkySpeed();
    AdvanceHour(200.f); // five full days at 30x
    if(!Check(Sky.Week.Day==Initial&&Sky.Frame.Quiet,TEXT("time lapse week rollover")))return false;
    ChangeSkySpeed();
    SeekSky(692.);
    Study.bOpen=true;
    SkyDesk();
    if(!Check(!Sky.bActive&&!Sky.Dome->IsVisible()&&!Sky.Lunar->IsVisible(),TEXT("light desk")))return false;
    Study.bOpen=false;
    SkyDesk();
    if(!Check(Sky.bActive&&Sky.Dome->IsVisible()&&Sky.Frame.Seconds==692.,TEXT("leave desk")))return false;
    HourNotice=0.f;
    Sky.Log=TEXT("view,seconds,sunAltitude,sunYaw,sunLux,moonAltitude,moonYaw,moonLux,dusk,twilight,stars,night,late\n");
    return true;
}

bool ADistrictMode::CaptureSky(const FWaypoint& Point)
{
    auto& Sky=Celestial;
    const FString Digits=Point.Label.Right(4);
    if(!Digits.IsNumeric()||!Sky.bActive||!Sky.Ready())return false;
    if(Test==TEXT("SkyFilm"))
    {
        if(FCString::Atoi(*Digits)!=Sky.Shots)return false;
    }
    else
    {
        const int32 Seconds=FCString::Atoi(*Digits);
        if(Seconds<0||Seconds>=RegiaSky::Period)return false;
        SeekSky(Seconds);
        if(bNight!=Point.Dusk||bLateNight!=Point.Late)return false;
    }
    const auto& F=Sky.Frame;
    if(WantsTorch()!=bNight||F.Dark!=bNight||F.Quiet!=bLateNight)return false;
    if(Sky.Lunar->GetAtmosphereSunLightIndex()!=1||Sky.Solar->GetAtmosphereSunLightIndex()!=0)return false;
    auto Aligned=[](const RegiaSky::FDisk& Body,const UDirectionalLightComponent* Lamp)
    {
        return FVector::DotProduct(-Lamp->GetForwardVector(),FRotator(Body.Altitude,Body.Yaw,0.).Vector())>.999999;
    };
    if((F.SunGain>0.f&&!Aligned(F.Sun,Sky.Solar.Get()))||(F.MoonGain>0.f&&!Aligned(F.Moon,Sky.Lunar.Get())))return false;
    const auto Flags=Sky.Material->K2_GetVectorParameterValue(TEXT("EveningLight"));
    if(!FMath::IsNearlyEqual(Flags.B,F.Stars)||!FMath::IsNearlyEqual(Flags.G,F.Dusk))return false;
    Sky.Log+=FString::Printf(TEXT("%s,%.3f,%.5f,%.5f,%.6f,%.5f,%.5f,%.6f,%.6f,%.6f,%.6f,%d,%d\n"),
        *Point.Label,F.Seconds,F.Sun.Altitude,F.Sun.Yaw,Sky.Solar->Intensity,
        F.Moon.Altitude,F.Moon.Yaw,Sky.Lunar->Intensity,F.Dusk,F.Twilight,F.Stars,int32(bNight),int32(bLateNight));
    ++Sky.Shots;
    return true;
}

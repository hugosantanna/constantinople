#include "DistrictMode.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"

// Validate the rendered material's alpha channels as well as the light
// component. A shader wired to RGB alone still passes an orbit-only test.
static bool MatchesLunarFrame(const FLivingSky& Sky,float FullStrength)
{
    const auto& F=Sky.Frame;
    const auto Light=Sky.Material->K2_GetVectorParameterValue(TEXT("EveningLight"));
    const auto Turn=Sky.Material->K2_GetVectorParameterValue(TEXT("CelestialTurn"));
    return FMath::IsNearlyEqual(Light.B,F.StarRadiance(),1.e-5f)&&FMath::IsNearlyEqual(Light.G,F.Dusk,1.e-5f)&&
        FMath::IsNearlyEqual(Light.A,F.MoonDim,1.e-5f)&&FMath::IsNearlyEqual(Turn.A,F.Eclipse,1.e-5f)&&
        FMath::IsNearlyEqual(Sky.Lunar->Intensity,FullStrength*F.MoonGain*F.MoonDim,1.e-5f);
}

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
    const int32 InitialMoon=Sky.Week.LunarDay;
    const auto* MoonTex=Cast<UTexture2D>(Sky.Material->K2_GetTextureParameterValue(TEXT("LunarSurface")));
    if(!Check(MoonTex&&MoonTex->GetSizeX()==4096&&MoonTex->GetSizeY()==4096&&MoonTex->GetNumMips()==13,
              TEXT("bound 4096 lunar surface and full mip chain")))return false;
    UE_LOG(LogTemp,Display,TEXT("REGIA lunar map %d x %d, %d mips, %d allowed"),
           MoonTex->GetSizeX(),MoonTex->GetSizeY(),MoonTex->GetNumMips(),MoonTex->GetNumMipsAllowed(true));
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
    // Sample the actual component at matching evening light levels. Restore
    // the requested lunar date before testing the player's clock controls.
    const float FullStrength=Study.Read(FLightStudy::Energy,true);
    auto LunarView=[&](int32 Date,double TimeInDay)
    {
        if(!Sky.Week.RestoreMoon(Date))return false;
        SeekSky(TimeInDay);
        return MatchesLunarFrame(Sky,FullStrength);
    };
    if(!Check(LunarView(61,786.)&&Sky.Frame.PhaseIndex()==4&&Sky.Lunar->Intensity>.98f*FullStrength&&
              Sky.Lunar->ForwardShadingPriority>Sky.Solar->ForwardShadingPriority,
              TEXT("full moon over the water")))return false;
    const float BrightFill=Sky.Fill->Intensity;
    const float FullMoonStars=Sky.Frame.StarRadiance();
    if(!Check(FullMoonStars>1.f,TEXT("constellations still visible in moonlight")))return false;
    if(!Check(LunarView(9,1140.)&&Sky.Frame.PhaseIndex()==6&&Sky.Lunar->Intensity>.06f*FullStrength&&
              Sky.Lunar->Intensity<.19f*FullStrength,TEXT("quarter moon before dawn")))return false;
    if(!Check(LunarView(17,820.)&&Sky.Frame.PhaseIndex()==0&&Sky.Lunar->Intensity==0.f&&
              Sky.Fill->Intensity>.81f*BrightFill&&Sky.Fill->Intensity<.83f*BrightFill,
              TEXT("new moon below the horizon")))return false;
    const float DarkSkyStars=Sky.Frame.StarRadiance();
    if(!Check(DarkSkyStars>FullMoonStars,TEXT("more starlight without moonlight")))return false;
    if(!Check(LunarView(2,724.)&&Sky.Frame.Eclipse>1.178f&&!Sky.Frame.Totality()&&Sky.Frame.MoonDim>.15f,
              TEXT("eclipse ingress")))return false;
    if(!Check(LunarView(2,786.)&&Sky.Frame.Totality()&&FMath::Abs(Sky.Frame.Moon.Altitude-21.888)<.04&&
              FMath::Abs(Sky.Frame.Moon.Yaw+7.145)<.04&&Sky.Lunar->Intensity<.05f*FullStrength&&
              Sky.Fill->Intensity>.81f*BrightFill&&Sky.Fill->Intensity<.84f*BrightFill,
              TEXT("1150 eclipse direction and light")))return false;
    if(!Check(Sky.Frame.StarRadiance()>FullMoonStars&&Sky.Frame.StarRadiance()<DarkSkyStars,
              TEXT("starlight during totality")))return false;
    if(!Check(LunarView(2,852.)&&Sky.Frame.Eclipse<1.822f&&!Sky.Frame.Totality()&&Sky.Frame.MoonDim>.15f,
              TEXT("eclipse egress")))return false;
    if(!Check(LunarView(2,990.)&&Sky.Frame.Eclipse==0.f&&Sky.Frame.MoonDim>.98f,
              TEXT("moonlight restored")))return false;
    Sky.Week.RestoreMoon(InitialMoon);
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
    if(!Check(Sky.Week.Day==Initial&&Sky.Frame.Quiet&&Sky.Week.LunarDay==(InitialMoon+7)%RegiaSky::LunarDays,
              TEXT("time lapse week rollover")))return false;
    Sky.Week.RestoreMoon(InitialMoon);
    ChangeSkySpeed();
    SeekSky(692.);
    Study.bOpen=true;
    SkyDesk();
    if(!Check(!Sky.bActive&&!Sky.Dome->IsVisible()&&!Sky.Lunar->IsVisible(),TEXT("light desk")))return false;
    Study.bOpen=false;
    SkyDesk();
    if(!Check(Sky.bActive&&Sky.Dome->IsVisible()&&Sky.Frame.Seconds==692.,TEXT("leave desk")))return false;
    HourNotice=0.f;
    Sky.Log=TEXT("view,seconds,sunAltitude,sunYaw,sunLux,moonAltitude,moonYaw,moonLux,dusk,twilight,stars,night,late,lunarDay,illuminated,moonDim,eclipse,moonGain,skyFill,starRadiance\n");
    return true;
}

bool ADistrictMode::CaptureSky(const FWaypoint& Point)
{
    auto& Sky=Celestial;
    const FString Digits=Point.Label.Right(4);
    if(!Digits.IsNumeric()||!Sky.bActive||!Sky.Ready())return false;
    if(Test==TEXT("SkyFilm")||Test==TEXT("SkyReel"))
    {
        if(FCString::Atoi(*Digits)!=Sky.Shots)return false;
        if(Test==TEXT("SkyReel")&&(bNight!=Point.Dusk||bLateNight!=Point.Late||
           FMath::Abs(Sky.Frame.Seconds-Point.Pause)>.001))return false;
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
    if(!MatchesLunarFrame(Sky,Study.Read(FLightStudy::Energy,true)))return false;
    Sky.Log+=FString::Printf(TEXT("%s,%.3f,%.5f,%.5f,%.6f,%.5f,%.5f,%.6f,%.6f,%.6f,%.6f,%d,%d,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f\n"),
        *Point.Label,F.Seconds,F.Sun.Altitude,F.Sun.Yaw,Sky.Solar->Intensity,
        F.Moon.Altitude,F.Moon.Yaw,Sky.Lunar->Intensity,F.Dusk,F.Twilight,F.Stars,int32(bNight),int32(bLateNight),
        Sky.Week.LunarDay,F.Illuminated,F.MoonDim,F.Eclipse,F.MoonGain,Sky.Fill->Intensity,Flags.B);
    ++Sky.Shots;
    return true;
}

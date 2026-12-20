#include "DistrictMode.h"
#include "Components/LightComponent.h"
#include "Engine/PointLight.h"

// Durations are play seconds, not claims about life in medieval homes.
// Deterministic review routes explicitly choose their hour at each stop.
namespace
{
    constexpr float DaySeconds=RegiaSky::Day,EveningSeconds=RegiaSky::Evening,LateSeconds=RegiaSky::Late;
    constexpr float TwilightSeconds=18.f;
    constexpr float LowWick=.19f;
}

float ADistrictMode::LampScale(ELampUse Use)const
{
    switch(Use)
    {
        case ELampUse::Oil:    return 1.f; // Permanent church and civic fittings.
        case ELampUse::Vesper: return bNight?1.f:0.f;
        case ELampUse::House:  return bNight&&!bLateNight?1.f:0.f;
        case ELampUse::Door:   return bLateNight?LowWick:bNight?1.f:0.f;
    }
    return 0.f;
}

float ADistrictMode::LightValue(FLightStudy::EField Key)const
{
    using S=FLightStudy;
    if(Key>=S::Arm)return Study.Read(Key,bNight);
    if(SkyDusk<=0.f||SkyDusk>=1.f)return Study.Read(Key,SkyDusk>=1.f);
    const float A=Study.Read(Key,false),B=Study.Read(Key,true);
    if(Key==S::Azimuth)return A+FMath::FindDeltaAngleDegrees(A,B)*SkyDusk;
    if((Key==S::Energy||Key==S::Sky)&&A>0.f&&B>0.f)
        return A*FMath::Pow(B/A,SkyDusk);
    return FMath::Lerp(A,B,SkyDusk);
}

void ADistrictMode::RefreshStreetLighting()
{
    for(int32 I=0;I<Lamps.Num();++I)
        if(auto* L=Lamps[I].Get())
            L->GetLightComponent()->SetIntensity(LampOutputs[I]*LightValue(FLightStudy::Flame)*LampScale(LampUses[I]));
    for(int32 I=0;I<WindowLights.Num();++I)
        if(auto* L=WindowLights[I].Get())
        {
            // Doorway bounce stands in for sunlight entering the house.
            const float Gain=ShopLights[I]==2&&bNight?0.f:LightValue(ShopLights[I]?FLightStudy::Shop:FLightStudy::Windows);
            L->GetLightComponent()->SetIntensity(DaylightOutputs[I]*Gain);
        }
    SetDaylight(bNight);
    NextLightUpdate=0.f;
}

void ADistrictMode::SetStreetActivity(bool Evening,bool Late)
{
    if(bNight!=Evening)TorchChoice=-1;
    bNight=Evening;
    bLateNight=Evening&&Late;
    for(const auto& Wick:Wicks)
        if(auto* A=Wick.Get())A->SetActorHiddenInGame(!bNight);
    for(const auto& Wick:DoorWicks)
        if(auto* A=Wick.Get())A->SetActorHiddenInGame(!bNight);
    for(const auto& Glow:HouseGlows)
        if(auto* A=Glow.Get())A->SetActorHiddenInGame(!bNight||bLateNight);
}

void ADistrictMode::SetStreetHour(bool Evening,bool Late)
{
    if(Celestial.bActive)
    {
        SeekSky(Evening?(Late?RegiaSky::AfterMidnight:RegiaSky::AfterSunset):RegiaSky::Morning);
        return;
    }
    SetStreetActivity(Evening,Late);
    SkyDusk=bNight?1.f:0.f;
    HourSeconds=0.f;
    RefreshStreetLighting();
}

void ADistrictMode::SetLight(bool Evening)
{
    // The lighting desk edits the two sky presets. Its re-application of
    // a setting during the late hours must never turn the rooms back on.
    SetStreetHour(Evening,Evening&&bLateNight);
}

void ADistrictMode::ChangeHour(bool Hold)
{
    if(Hold)bHoldTime=!bHoldTime;
    else
    {
        if(bLateNight)Celestial.Week.Advance();
        SetStreetHour(!bLateNight,bNight&&!bLateNight);
    }
    HourNotice=2.f;
}

void ADistrictMode::AdvanceHour(float Delta)
{
    if(bHoldTime)return;
    if(Celestial.bActive)
    {
        // A fraction of a pixel of solar motion at a normal walking lens.
        // Avoid dirtying distant shadow pages on every rendered frame.
        Celestial.Pending+=double(Delta)*Celestial.Speed();
        if(Celestial.Pending>=1./15.)
            SeekSky(Celestial.Frame.Seconds+Celestial.Pending,false);
        return;
    }
    // Fixed lighting and headless runs advance the same calendar.
    const double Elapsed=double(HourSeconds)+double(Delta)+(bLateNight?DaySeconds+EveningSeconds:bNight?DaySeconds:0.f);
    const bool Dawn=Celestial.Week.CrossDawn(Elapsed);
    if(Dawn&&!bInspect)HourNotice=4.f;
    const auto Phase=RegiaSky::Sample(Elapsed);
    if(Dawn||Phase.Dark!=bNight||Phase.Quiet!=bLateNight)
        SetStreetHour(Phase.Dark,Phase.Quiet);
    HourSeconds=float(Phase.Seconds-(bLateNight?DaySeconds+EveningSeconds:bNight?DaySeconds:0.f));
    const float Duration=bLateNight?LateSeconds:bNight?EveningSeconds:DaySeconds;
    if(bNight&&!bLateNight)return;
    const float Remaining=Duration-HourSeconds;
    if(Remaining>=TwilightSeconds)return;
    const float T=FMath::SmoothStep(0.f,TwilightSeconds,Remaining);
    const float Alpha=bLateNight?T:1.f-T;
    if(FMath::Abs(Alpha-SkyDusk)<.008f)return;
    SkyDusk=Alpha;
    RefreshStreetLighting();
}

bool ADistrictMode::CheckStreetClock()
{
    int32 Doors=0,Homes=0;
    for(const auto Use:LampUses)
    {
        if(Use==ELampUse::House)++Homes;
        if(Use==ELampUse::Door)++Doors;
    }
    if(!Homes||!Doors||Doors!=DoorWicks.Num()||HouseGlows.IsEmpty())return false;
    auto Check=[&](bool Dark,bool Late,float Room,float Door)
    {
        if(bNight!=Dark||bLateNight!=Late)return false;
        for(int32 I=0;I<Lamps.Num();++I)
        {
            if(LampUses[I]!=ELampUse::Door&&LampUses[I]!=ELampUse::House)continue;
            auto* L=Lamps[I].Get();
            const float K=LampUses[I]==ELampUse::Door?Door:Room;
            if(!L||!FMath::IsNearlyEqual(L->GetLightComponent()->Intensity,
                LampOutputs[I]*LightValue(FLightStudy::Flame)*K,.001f))return false;
        }
        for(const auto& T:HouseGlows)if(!T.IsValid()||T->IsHidden()!=(Room==0.f))return false;
        for(const auto& T:DoorWicks)if(!T.IsValid()||T->IsHidden()!=(Door==0.f))return false;
        return true;
    };
    const int32 Initial=Celestial.Week.Day;
    SetStreetHour(false,false);
    if(!Check(false,false,0.f,0.f))return false;
    AdvanceHour(DaySeconds-TwilightSeconds*.5f);
    if(!FMath::IsNearlyEqual(SkyDusk,.5f))return false;
    AdvanceHour(TwilightSeconds*.5f);
    if(!Check(true,false,1.f,1.f))return false;
    AdvanceHour(EveningSeconds);
    if(!Check(true,true,0.f,LowWick))return false;
    AdvanceHour(LateSeconds);
    if(!Check(false,false,0.f,0.f))return false;
    if(Celestial.Week.Day!=(Initial+1)%RegiaWeek::Count)return false;
    for(int32 I=1;I<RegiaWeek::Count;++I)
    {
        ChangeHour(false);ChangeHour(false);ChangeHour(false);
        if(Celestial.Week.Day!=(Initial+I+1)%RegiaWeek::Count||bNight||bLateNight)return false;
    }
    HourNotice=0.f;
    UE_LOG(LogTemp,Display,TEXT("REGIA seven mornings, weekday %s"),Celestial.Weekday());
    UE_LOG(LogTemp,Display,TEXT("REGIA clock day, dusk, late night and dawn passed. Homes=%d thresholds=%d glow actors=%d"),
           Homes,Doors,HouseGlows.Num());
    return true;
}

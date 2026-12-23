#include "LivingSky.h"
#include "DistrictMode.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

bool FLivingSky::Ready()const
{
    return Dome.IsValid()&&Material.IsValid()&&Solar.IsValid()&&Lunar.IsValid()&&Fill.IsValid()&&Mist.IsValid();
}

bool FLivingSky::Open(UWorld* World)
{
    for(TActorIterator<AStaticMeshActor> It(World);It;++It)
        if(It->ActorHasTag(TEXT("CelestialVault"))){Dome=It->GetStaticMeshComponent();break;}
    for(TActorIterator<ADirectionalLight> It(World);It;++It)
    {
        auto* Component=Cast<UDirectionalLightComponent>(It->GetLightComponent());
        if(Component&&Component->GetAtmosphereSunLightIndex()==0){Solar=Component;break;}
    }
    for(TActorIterator<ASkyLight> It(World);It;++It){Fill=It->GetLightComponent();break;}
    for(TActorIterator<AExponentialHeightFog> It(World);It;++It){Mist=It->GetComponent();break;}
    if(!Dome.IsValid()||!Solar.IsValid()||!Fill.IsValid()||!Mist.IsValid())return false;
    Material=Dome->CreateDynamicMaterialInstance(0);
    if(!Material.IsValid())return false;

    // Keep the moon off the original directional light's atmosphere slot.
    // The legacy controls enumerate light actors and see only their sun.
    auto* Owner=Dome->GetOwner();
    auto* Moon=NewObject<UDirectionalLightComponent>(Owner,TEXT("Moonlight"));
    Moon->SetMobility(EComponentMobility::Movable);
    Moon->SetVisibility(false);
    Moon->SetAtmosphereSunLight(true);
    Moon->SetAtmosphereSunLightIndex(1);
    Moon->SetAtmosphereSunDiskColorScale(FLinearColor::Black);
    // Give transparent glass and water a single preferred light during
    // the short overlap in twilight. The engine clamps priority to >=0.
    Solar->SetForwardShadingPriority(1);
    Moon->SetForwardShadingPriority(0);
    Moon->SetUseTemperature(true);
    Moon->SetLightColor(FLinearColor(.52f,.71f,1.f),false);
    Moon->SetIntensity(0.f);
    Owner->AddInstanceComponent(Moon);
    Moon->RegisterComponent();
    Lunar=Moon;
    Show(true);
    return Ready();
}

void FLivingSky::Show(bool Visible)
{
    bActive=Visible&&Ready();
    if(Dome.IsValid())
    {
        Dome->GetOwner()->SetActorHiddenInGame(!bActive);
        Dome->SetVisibility(bActive);
    }
    if(!bActive&&Lunar.IsValid())
    {
        Lunar->SetVisibility(false);
        Lunar->SetForwardShadingPriority(0);
    }
    if(Mist.IsValid())
    {
        // The district fog actor sits at -3 m. Place a thin second layer
        // at the harbour datum (-34.2 m) and leave the immediate street
        // clear. Restore the original desk defaults on leaving the cycle.
        Mist->SetStartDistance(bActive?2200.f:0.f);
        Mist->SetFogMaxOpacity(bActive?.982f:.77f);
        Mist->SetSecondFogHeightOffset(bActive?-3120.f:0.f);
        Mist->SetSecondFogHeightFalloff(bActive?.355f:.2f);
        if(!bActive)Mist->SetSecondFogDensity(0.f);
    }
}

const TCHAR* FLivingSky::Weekday(int Ahead)const
{
    static const TCHAR* const Names[]={TEXT("Kyriakí"),TEXT("Deftéra"),TEXT("Tríti"),TEXT("Tetárti"),
                                       TEXT("Pémpti"),TEXT("Paraskeví"),TEXT("Sávvaton")};
    static_assert(UE_ARRAY_COUNT(Names)==RegiaWeek::Count);
    auto Date=Week;
    Date.Advance(Ahead);
    return Names[Date.Day];
}

const TCHAR* FLivingSky::DayMark(int MondayFirst)const
{
    static const TCHAR* const Marks[]={TEXT("De"),TEXT("Tr"),TEXT("Te"),TEXT("Pe"),TEXT("Pa"),TEXT("Sa"),TEXT("Ky")};
    static_assert(UE_ARRAY_COUNT(Marks)==RegiaWeek::Count);
    return Marks[MondayFirst];
}

const TCHAR* FLivingSky::GreekDay()const
{
    static const TCHAR* const Names[]={TEXT("Κυριακή"),TEXT("Δευτέρα"),TEXT("Τρίτη"),TEXT("Τετάρτη"),
                                       TEXT("Πέμπτη"),TEXT("Παρασκευή"),TEXT("Σάββατον")};
    static_assert(UE_ARRAY_COUNT(Names)==RegiaWeek::Count);
    return Names[Week.Day];
}

const TCHAR* FLivingSky::WorkToday(bool PT)const
{
    if(!Week.ShoreCrew())return PT?TEXT("Descanso no cais"):TEXT("Rest day on the quay");
    if(Week.WineBoat())return PT?TEXT("Peixe e vinho no cais"):TEXT("Catch and wine at the quay");
    if(Week.FreshCatch())return PT?TEXT("Pesca e vindima"):TEXT("Fish and grape harvest");
    return PT?TEXT("Vindima em São Jorge"):TEXT("Harvest at St George");
}

FString FLivingSky::Caption(bool PT,bool Hold)const
{
    const double T=Frame.Seconds;
    FString Phase;
    if(T<46.||T>=1180.)Phase=PT?TEXT("Amanhecer"):TEXT("Dawn");
    else if(T<322.)Phase=PT?TEXT("Manhã"):TEXT("Morning");
    else if(T<398.)Phase=PT?TEXT("Meio-dia"):TEXT("Midday");
    else if(T<664.)Phase=PT?TEXT("Tarde"):TEXT("Afternoon");
    else if(T<711.)Phase=PT?TEXT("Pôr do sol"):TEXT("Sunset");
    else if(T<755.)Phase=PT?TEXT("Anoitecer"):TEXT("Dusk");
    else if(T<1020.)Phase=PT?TEXT("Noite"):TEXT("Evening");
    else Phase=PT?TEXT("Madrugada"):TEXT("Late night");
    // Share the temporary time notice and flight readout. Keep the active
    // phase visible even during the day when the Moon can be below the sea.
    static const TCHAR* const EN[]={TEXT("New moon"),TEXT("Waxing crescent"),TEXT("First quarter"),
        TEXT("Waxing gibbous"),TEXT("Full moon"),TEXT("Waning gibbous"),TEXT("Last quarter"),TEXT("Waning crescent")};
    static const TCHAR* const BR[]={TEXT("Lua nova"),TEXT("Lua crescente"),TEXT("Quarto crescente"),
        TEXT("Gibosa crescente"),TEXT("Lua cheia"),TEXT("Gibosa minguante"),TEXT("Quarto minguante"),TEXT("Lua minguante")};
    const TCHAR* Moon=(PT?BR:EN)[Frame.PhaseIndex()];
    if(Frame.Eclipse>0.f&&Frame.Moon.Altitude>0.)
        Moon=Frame.Totality()?(PT?TEXT("Eclipse lunar total"):TEXT("Total lunar eclipse")):
                               (PT?TEXT("Eclipse lunar"):TEXT("Lunar eclipse"));
    const TCHAR* State=Hold?(PT?TEXT("Tempo pausado"):TEXT("Time paused")):(PT?TEXT("Ciclo ativo"):TEXT("Day and night cycle"));
    return FString::Printf(TEXT("%s  ·  %s  ·  %s  ·  U %dx"),*Phase,Moon,State,Speed());
}

void ADistrictMode::StartSky()
{
    int32 Day;
    if(FParse::Value(FCommandLine::Get(),TEXT("Weekday="),Day))Celestial.Week.Restore(Day);
    if(Test==TEXT("SkyEclipse"))Celestial.Week.RestoreMoon(RegiaSky::EclipseDay);
    if(FParse::Value(FCommandLine::Get(),TEXT("LunarDay="),Day))Celestial.Week.RestoreMoon(Day);
    if(bFilm)return; // The chapter's frame-locked lighting has its own clock.
    // Historical comparison routes retain their fixed lighting. Test the
    // grove under the same sun and moon as the playable district.
    double FilmAt=0.;
    const bool LiveFilm=bInspect&&(Test==TEXT("WalkFilm")||Test==TEXT("StreetFilm")||Test==TEXT("QuayFilm"))&&
        FParse::Value(FCommandLine::Get(),TEXT("SkySeconds="),FilmAt)&&FilmAt>=0.&&FilmAt<RegiaSky::Period;
    const bool DynamicReview=LiveFilm||Test==TEXT("SkyCycle")||Test==TEXT("SkyEclipse")||
        Test==TEXT("SkyFilm")||Test==TEXT("SkyReel")||IsGroveReview();
    if(bInspect?!DynamicReview:FParse::Param(FCommandLine::Get(),TEXT("FixedSky")))return;
    int32 Preset;
    if(!bInspect&&FParse::Value(FCommandLine::Get(),TEXT("LightStudy="),Preset))return;
    if(!Celestial.Open(GetWorld()))
    {
        UE_LOG(LogTemp,Warning,TEXT("REGIA sky rig incomplete, retaining the original lighting"));
        return;
    }
    double Initial=LiveFilm?FilmAt:RegiaSky::Morning;
    if(!bInspect)
    {
        double Saved=0.;
        if(FParse::Value(FCommandLine::Get(),TEXT("SkySeconds="),Saved)&&Saved>=0.&&Saved<RegiaSky::Period)
            Initial=Saved;
        bHoldTime=FParse::Param(FCommandLine::Get(),TEXT("HoldSky"));
    }
    SeekSky(Initial);
    UE_LOG(LogTemp,Display,TEXT("REGIA living sky enabled, %.0f seconds per cycle, opening %.4f, held %d, lunar day %d"),
           RegiaSky::Period,Initial,int32(bHoldTime),Celestial.Week.LunarDay);
}

void ADistrictMode::ChangeSkySpeed()
{
    if(!Celestial.bActive)return;
    Celestial.SpeedIndex=(Celestial.SpeedIndex+1)%UE_ARRAY_COUNT(RegiaSky::Rates);
    HourNotice=2.8f;
}

void ADistrictMode::SkyDesk()
{
    if(!Celestial.Ready())return;
    Celestial.Show(!Study.bOpen);
    if(Celestial.bActive&&bNight==Celestial.Frame.Dark&&bLateNight==Celestial.Frame.Quiet)
        SeekSky(Celestial.Frame.Seconds);
    else SetLight(bNight);
}

void ADistrictMode::SeekSky(double Seconds,bool Jump)
{
    if(!Celestial.bActive)return;
    if(!Jump&&Celestial.Week.CrossDawn(Seconds)&&!bInspect)HourNotice=4.f;
    Celestial.Frame=Celestial.Week.At(Seconds);
    Celestial.Pending=0.;
    const auto& F=Celestial.Frame;
    const bool Change=Jump||F.Dark!=bNight||F.Quiet!=bLateNight;
    if(Change)SetStreetActivity(F.Dark,F.Quiet);
    SkyDusk=F.Dusk;
    HourSeconds=float(F.Seconds-(F.Quiet?RegiaSky::Day+RegiaSky::Evening:F.Dark?RegiaSky::Day:0.));
    // Update hundreds of local lights only when their targets change.
    // The nearby flame animation continues at its usual rate.
    if(Change||FMath::Abs(Celestial.LastWickUpdate-double(SkyDusk))>.005||
       ((SkyDusk==0.f||SkyDusk==1.f)&&Celestial.LastWickUpdate!=SkyDusk))
    {
        Celestial.LastWickUpdate=SkyDusk;
        RefreshStreetLighting();
    }
    else IlluminateSky();
}

void ADistrictMode::IlluminateSky()
{
    if(!Celestial.Ready())return;
    using S=FLightStudy;
    const auto& F=Celestial.Frame;
    auto* Sun=Celestial.Solar.Get();
    auto* Moon=Celestial.Lunar.Get();
    const FRotator SolarRay(-F.Sun.Altitude,F.Sun.Yaw+180.,0.);
    const FRotator LunarRay(-F.Moon.Altitude,F.Moon.Yaw+180.,0.);
    const float Noon=float(RegiaSky::Ease(23.,58.,F.Sun.Altitude));
    const float Gold=float(1.-RegiaSky::Ease(0.,23.,F.Sun.Altitude));
    const float SourceAngle=Study.Read(S::Width,false)*(1.f+.1f*Gold-.19f*Noon);
    if(F.SunGain>0.f)
    {
        Sun->SetWorldRotation(SolarRay);
        Sun->SetLightSourceAngle(SourceAngle);
        Sun->SetTemperature(FMath::Clamp(Study.Read(S::Heat,false)+465.f*Noon-675.f*Gold,3100.f,13000.f));
        Sun->SetLightColor(FLinearColor::White,false);
        Sun->SetIndirectLightingIntensity(Study.Read(S::Bounce,false));
        Sun->SetVolumetricScatteringIntensity(Study.Read(S::Beams,false)*(1.f+.43f*Gold));
    }
    Sun->SetIntensity(Study.Read(S::Energy,false)*F.SunGain);
    if(F.MoonGain>0.f)
    {
        Moon->SetWorldRotation(LunarRay);
        Moon->SetLightSourceAngle(Study.Read(S::Width,true));
        Moon->SetTemperature(Study.Read(S::Heat,true));
        Moon->SetVolumetricScatteringIntensity(Study.Read(S::Beams,true));
        Moon->SetIndirectLightingIntensity(Study.Read(S::Bounce,true));
    }
    Moon->SetIntensity(Study.Read(S::Energy,true)*F.MoonGain*F.MoonDim);
    Moon->SetVisibility(F.MoonGain>0.f);
    // Glass and water can use one forward light. Leave twilight to the
    // sun, then let the moon take over when the sun no longer contributes.
    Moon->SetForwardShadingPriority(F.SunGain<=0.f&&F.MoonGain>0.f?2:0);

    auto* SkyLight=Celestial.Fill.Get();
    const auto Tint=FMath::Lerp(FLinearColor(1.f,.92f,.82f),FLinearColor(.63f,.805f,1.f),LightValue(S::SkyCool));
    SkyLight->SetLightColor(Tint);
    const float NightFill=1.f-.18f*F.Stars*(1.f-F.MoonGain*F.MoonDim);
    SkyLight->SetIntensity(LightValue(S::Sky)*NightFill);
    auto* Fog=Celestial.Mist.Get();
    // A short apricot afterglow over the water, fading earlier than the
    // last clouds. The church's fixed lamps retain the existing grades.
    const float Haze=float(RegiaSky::Ease(-6.,14.,F.Sun.Altitude));
    const auto DayAir=FMath::Lerp(FLinearColor(.202f,.284f,.353f),FLinearColor(.237f,.335f,.416f),Noon);
    const auto Air=FMath::Lerp(FLinearColor(.0013f,.0022f,.0057f),DayAir,Haze);
    const auto Apricot=FLinearColor(.037f+.064f*Haze,.013f+.021f*Haze,.004f,0.f);
    Fog->SetFogInscatteringColor(Air+Apricot*F.Twilight);
    const float Density=LightValue(S::Haze)*.001f;
    Fog->SetFogDensity(Density*(1.f+.15f*F.Twilight));
    Fog->SetSecondFogDensity(Density*(.58f+.111f*Gold+.08f*F.Twilight));
    Fog->SetVolumetricFogExtinctionScale(LightValue(S::Air));
    auto* Surface=Celestial.Material.Get();
    const auto Direction=[](const FRotator& Ray)
    {
        const FVector D=-Ray.Vector();
        return FLinearColor(float(D.X),float(D.Y),float(D.Z));
    };
    // Only the atmosphere's apparent solar diameter changes. Preserve the
    // original light desk and daytime shadow softness on the buildings.
    auto SolarDirection=Direction(SolarRay);
    SolarDirection.A=SourceAngle*1.28f;
    Surface->SetVectorParameterValue(TEXT("SolarDisc"),SolarDirection);
    // A waning moon can still be visible when its directional light is off.
    Surface->SetVectorParameterValue(TEXT("LunarDisc"),Direction(LunarRay));
    Surface->SetVectorParameterValue(TEXT("EveningLight"),FLinearColor(F.Twilight,F.Dusk,F.StarRadiance(),F.MoonDim));
    Surface->SetVectorParameterValue(TEXT("CelestialTurn"),FLinearColor(
        float(std::sin(F.HourAngle)),float(std::cos(F.HourAngle)),float(F.Seconds/RegiaSky::Period),F.Eclipse));
    Study.bPending=true;
}

#include "EastSounds.h"
#include "Acoustics.h"
#include "DistrictMode.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"

namespace RegiaEastAudio
{
    constexpr const TCHAR* Names[]={
        TEXT("LoopEastRill"),TEXT("LoopEastFall"),TEXT("LoopEastLap"),
        TEXT("EastDrop"),TEXT("EastDrip"),TEXT("EastFinch"),TEXT("EastThrush"),
        TEXT("EastChirp"),TEXT("EastTrill"),TEXT("EastGullA"),TEXT("EastGullB"),
        TEXT("EastTow"),TEXT("EastFender"),TEXT("EastRigging"),TEXT("EastSpall"),
        TEXT("EastSluice"),TEXT("EastLatch")
    };

    // All positions are world metres. The quay follows marmara_site.world,
    // including the fixed launch at local (-46,11.25) and the two leads.
    struct FWaterPoint
    {
        FVector P;
        const TCHAR* Cue;
        float Radius,Gain,Pitch;
        bool bSluice=false;
    };
    const FWaterPoint WaterPoints[]={
        {{65.,405.,-4.15},TEXT("LoopEastRill"),19.f,.244f,1.014f},
        {{65.,484.,-8.},TEXT("LoopEastFall"),20.f,.209f,.951f},
        {{148.146,520.483,-14.28},TEXT("LoopEastRill"),14.f,.164f,1.041f},
        {{153.666,528.822,-14.28},TEXT("LoopEastFall"),13.f,.136f,.989f},
        {{176.50,386.53,-12.84},TEXT("LoopEastFall"),14.f,.238f,1.053f,true},
        {{59.,754.,-33.96},TEXT("LoopEastLap"),23.f,.219f,.934f},
        {{38.2,766.1,-33.96},TEXT("LoopEastLap"),18.f,.165f,1.046f},
        {{18.92,779.49,-33.96},TEXT("LoopEastLap"),18.f,.184f,.887f},
        {{1.22,788.92,-33.96},TEXT("LoopEastLap"),19.f,.158f,1.017f},
        {{79.3,739.8,-33.96},TEXT("LoopEastLap"),20.f,.187f,1.083f},
        {{104.6,723.7,-33.96},TEXT("LoopEastLap"),19.f,.146f,.984f}
    };

    enum class EPlace : uint8 { Lip, OldCourt, Orchard, Grass, Mooring, Seabirds };
    struct FCallPoint
    {
        FVector P;
        EPlace Place;
        float Radius,Spread,Gain,MinDelay,MaxDelay;
    };
    const FCallPoint Calls[]={
        {{65.,405.,-4.15},EPlace::Lip,13.f,1.18f,.133f,8.f,21.f},
        {{65.,484.,-8.},EPlace::Lip,13.f,1.42f,.113f,10.f,26.f},
        {{-10.,348.,-.8},EPlace::OldCourt,19.f,3.8f,.103f,12.f,32.f},
        {{149.,390.,-9.81},EPlace::Orchard,23.f,4.2f,.118f,14.f,34.f},
        {{149.,390.,-13.21},EPlace::Grass,18.f,4.3f,.068f,7.f,16.f},
        {{71.,402.,-3.69},EPlace::Grass,18.f,3.5f,.058f,8.f,21.f},
        {{61.,480.,-7.63},EPlace::Grass,18.f,2.7f,.062f,7.f,18.f},
        // Wells and fruit courts in east_households_plan, lots 100..105.
        // No running stream in the residential wells, just a wet stone lip.
        {{341.63,435.22,-30.2},EPlace::Lip,10.f,.47f,.078f,17.f,38.f},
        {{376.36,307.01,-28.12},EPlace::Orchard,21.f,3.2f,.092f,19.f,42.f},
        {{216.10,599.91,-30.26},EPlace::Grass,16.f,3.1f,.056f,9.f,24.f},
        {{194.32,640.61,-30.4},EPlace::Lip,11.f,.59f,.081f,20.f,39.f},
        {{326.73,497.95,-27.87},EPlace::Orchard,22.f,3.1f,.105f,17.f,39.f},
        {{326.73,497.95,-30.65},EPlace::Grass,17.f,3.8f,.054f,8.f,21.f},
        {{275.68,490.70,-25.56},EPlace::Orchard,21.f,3.3f,.084f,18.f,37.f},
        {{275.68,490.70,-28.11},EPlace::Grass,18.f,2.9f,.06f,9.f,18.f},
        {{12.42,780.46,-32.51},EPlace::Mooring,21.f,.43f,.134f,9.f,29.f},
        {{18.92,779.49,-32.97},EPlace::Mooring,20.f,.68f,.147f,10.f,26.f},
        {{24.86,818.59,-33.52},EPlace::Mooring,21.f,.82f,.105f,14.f,37.f},
        {{61.,763.,-24.51},EPlace::Seabirds,44.f,7.9f,.097f,23.f,53.f},
        {{11.,799.,-26.2},EPlace::Seabirds,43.f,8.5f,.091f,25.f,57.f}
    };

    bool InEarshot(const FVector& P)
    {
        for(const auto& Point:WaterPoints)
            if(FVector::DistSquared(P,Point.P)<FMath::Square(Point.Radius+2.f))return true;
        for(const auto& Point:Calls)
            if(FVector::DistSquared(P,Point.P)<FMath::Square(Point.Radius+1.f))return true;
        return false;
    }

    // Check the listener's shelter, not every source. The first open ray
    // exits early, so most outdoor moves cost just one short static query.
    bool Covered(const UWorld* World,const FVector& P)
    {
        if(!World)return false;
        const FVector Ear=P*100.+FVector(0.,0.,36.);
        const FCollisionQueryParams Query(SCENE_QUERY_STAT(EastShelter),false);
        FHitResult Hit;
        for(const FVector& Delta:{FVector(0.,0.,815.),FVector(-245.,-116.,691.),FVector(245.,116.,691.)})
        {
            if(!World->LineTraceSingleByObjectType(Hit,Ear,Ear+Delta,
                FCollisionObjectQueryParams(ECC_WorldStatic),Query))return false;
        }
        return true;
    }
}

int32 FEastSounds::Open(TFunctionRef<void(const FString&)> Read)
{
    using namespace RegiaEastAudio;
    for(const auto* Key:Names)Read(FString(Key));
    Beds.SetNum(UE_ARRAY_COUNT(WaterPoints));
    Due.Init(0.f,UE_ARRAY_COUNT(Calls));
    return int32(UE_ARRAY_COUNT(Names));
}

void FEastSounds::SetGate(URegiaAcoustics& Audio,float Fraction)
{
    Audio.East.Gate=FMath::Clamp(Fraction,0.f,1.f);
}

int32 FEastSounds::Listen(URegiaAcoustics& Audio,const FVector& P,float Mix,bool Blocked)
{
    using namespace RegiaEastAudio;
    // Avoid bookkeeping in other quarters. Never accumulate overdue calls
    // off-map or allow outdoor sounds to carry into either underground walk.
    if(Blocked||P.X< -48.||P.X>406.||P.Y<278.||P.Y>851.||P.Z< -48.||P.Z>25.||!InEarshot(P))
    {
        if(bInRange)
        {
            for(auto& Bed:Beds)
            {
                if(auto* Voice=Bed.Voice.Get())Voice->FadeOut(.19f,0.f);
                Bed=FBed{};
            }
            for(float& T:Due)T=0.f;
            if(auto* Voice=Accent.Get())Voice->FadeOut(.13f,0.f);
            Accent.Reset();
            bInRange=false;
        }
        return 0;
    }

    const float Now=Audio.Time;
    const double MovedSquared=FVector::DistSquared(LastProbe,P);
    if(!bInRange||MovedSquared>196.||(Now>=ProbeAfter&&MovedSquared>1.44))
    {
        LastProbe=P;
        ProbeAfter=Now+.62f;
        bCovered=Covered(Audio.Mode->GetWorld(),P);
    }
    const float OutdoorTarget=(1.f-Audio.Interior)*(bCovered?.048f:1.f);
    Exposure=bInRange?FMath::FInterpTo(Exposure,OutdoorTarget,Mix,4.4f):OutdoorTarget;
    bInRange=true;

    int32 Active=0;
    for(int32 I=0;I<Beds.Num();++I)
    {
        auto& Bed=Beds[I];
        const auto& Point=WaterPoints[I];
        auto* Voice=Bed.Voice.Get();
        const float Distance=float(FVector::Dist(P,Point.P));
        const float Flow=Point.bSluice?Gate:1.f;
        if(Distance>Point.Radius+1.9f||Flow<.003f)
        {
            if(Voice)Voice->FadeOut(.43f,0.f);
            Bed=FBed{};
            continue;
        }
        if(!Voice&&Distance<Point.Radius&&Now>=Bed.Retry)
        {
            Bed.Retry=Now+1.4f;
            Bed.Level=0.f;
            if(auto* Wave=Audio.Wave(FName(Point.Cue)))
            {
                Voice=UGameplayStatics::SpawnSoundAtLocation(Audio.Mode.Get(),Wave,
                    Point.P*100.,FRotator::ZeroRotator,.0001f,Point.Pitch,
                    Dice.FRandRange(.1f,FMath::Max(.2f,Wave->Duration-.53f)),
                    Point.bSluice?Audio.Lane.Get():Audio.Court.Get());
                Bed.Voice=Voice;
            }
        }
        if(!Voice)continue;
        const float Edge=1.f-FMath::SmoothStep(Point.Radius*.74f,Point.Radius,Distance);
        Bed.Level=FMath::FInterpTo(Bed.Level,Point.Gain*Exposure*Flow*Edge,Mix,3.4f);
        Voice->SetVolumeMultiplier(FMath::Max(.0001f,Bed.Level));
        ++Active;
    }

    // A single short foreground phrase at a time. Each acoustic site gets
    // its own irregular clock and a fresh entry delay after a long absence.
    if(auto* Voice=Accent.Get())
    {
        if(Voice->IsPlaying())Voice->SetVolumeMultiplier(AccentLevel*Exposure);
        else Accent.Reset();
    }
    const float Dusk=FMath::Max(1.f-Audio.Day,Audio.Mode->SkyDusk);
    const bool Late=Audio.Mode->bLateNight;
    for(int32 I=0;I<Due.Num();++I)
    {
        const auto& Point=Calls[I];
        float& T=Due[I];
        float TimeGain=1.f;
        switch(Point.Place)
        {
            case EPlace::Seabirds:
            case EPlace::Orchard: TimeGain=1.f-FMath::SmoothStep(.08f,.62f,Dusk);break;
            case EPlace::Grass: TimeGain=FMath::SmoothStep(.37f,.83f,Dusk)*(Late?.63f:1.f);break;
            case EPlace::Mooring: TimeGain=Late?.58f:1.f;break;
            default: break;
        }
        if(TimeGain<.15f||Exposure<.21f||FVector::DistSquared(P,Point.P)>FMath::Square(Point.Radius))
        {
            T=0.f;
            continue;
        }
        if(T==0.f)T=Now+Dice.FRandRange(1.85f,6.8f);
        if(Now<T||Now<NextAccent||Accent.IsValid())continue;

        FName Key;
        auto Pair=[&](FName First,FName Second)
        {
            if(LastCue==First)return Second;
            if(LastCue==Second)return First;
            return Dice.FRand()>.5f?First:Second;
        };
        switch(Point.Place)
        {
            case EPlace::Lip: Key=Pair(TEXT("EastDrop"),TEXT("EastDrip"));break;
            case EPlace::OldCourt: Key=Pair(TEXT("EastSpall"),TEXT("EastDrip"));break;
            case EPlace::Orchard: Key=Pair(TEXT("EastFinch"),TEXT("EastThrush"));break;
            case EPlace::Grass: Key=Pair(TEXT("EastChirp"),TEXT("EastTrill"));break;
            case EPlace::Seabirds: Key=Pair(TEXT("EastGullA"),TEXT("EastGullB"));break;
            case EPlace::Mooring:
                Key=LastCue!=TEXT("EastTow")&&Dice.FRand()<.4f?
                    FName(TEXT("EastTow")):Pair(TEXT("EastFender"),TEXT("EastRigging"));
                break;
        }
        T=Now+Dice.FRandRange(Point.MinDelay,Point.MaxDelay);
        if(auto* Wave=Audio.Wave(Key))
        {
            const float Angle=Dice.FRandRange(0.f,2.f*PI);
            const FVector Source=Point.P+FVector(FMath::Cos(Angle),FMath::Sin(Angle),0.)*
                Dice.FRandRange(.35f*Point.Spread,Point.Spread);
            AccentLevel=Point.Gain*Dice.FRandRange(.79f,1.08f)*TimeGain;
            auto* Curve=Point.Place==EPlace::Seabirds?Audio.Skyline.Get():Audio.Court.Get();
            Accent=UGameplayStatics::SpawnSoundAtLocation(Audio.Mode.Get(),Wave,Source*100.,
                FRotator::ZeroRotator,AccentLevel*Exposure,Dice.FRandRange(.914f,1.083f),0.f,Curve);
            if(Accent.IsValid())
            {
                LastCue=Key;
                ++Audio.Events;
                NextAccent=Now+Wave->Duration+Dice.FRandRange(3.1f,7.2f);
            }
        }
    }
    return Active;
}

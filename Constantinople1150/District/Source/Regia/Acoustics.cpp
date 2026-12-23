#include "Acoustics.h"
#include "DistrictMode.h"
#include "Engine/World.h"
#include "AudioDevice.h"
#include "Audio.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundWave.h"
#include "Sound/SoundAttenuation.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
    const TCHAR* StepsByStone[]={TEXT("Road"),TEXT("StepStone"),TEXT("Nave"),TEXT("WoodStep")};
    struct FApolloSound
    {
        const TCHAR* Key;
        bool bChord;
    };
    constexpr FApolloSound ApolloSounds[]={
        {TEXT("ApolloLow"),false},{TEXT("ApolloMid"),false},
        {TEXT("ApolloHigh"),false},{TEXT("ApolloChord"),true}
    };
    float InBox(const FVector& P,double X1,double X2,double Y1,double Y2,float Blur)
    {
        const float D=FMath::Min(FMath::Min(float(P.X)-X1,X2-float(P.X)),FMath::Min(float(P.Y)-Y1,Y2-float(P.Y)));
        return FMath::SmoothStep(-Blur,Blur,D);
    }
    FVector OnStreet(const FVector& P)
    {
        return (P-FVector(-128,116,-.46)).RotateAngleAxis(16.15,FVector::UpVector);
    }
    // Metres, same frame as Tools/shore_plan.py. U follows the curtain,
    // V points out to sea, Z is relative to the church floor.
    const FVector ManganaGate(424.87,-398.90,0.);
    constexpr double ManganaYaw=-102.8;
    FVector AtQuay(double U,double V,double Z)
    {
        return ManganaGate+FVector(U,V,Z).RotateAngleAxis(ManganaYaw,FVector::UpVector);
    }
    FVector ShoreFrame(const FVector& P)
    {
        return (P-ManganaGate).RotateAngleAxis(-ManganaYaw,FVector::UpVector);
    }
    FVector InCity(double X,double Y,double Z)
    {
        return FVector(-128,116,-.46)+FVector(X,Y,Z).RotateAngleAxis(-16.15,FVector::UpVector);
    }
}

USoundWave* URegiaAcoustics::Wave(const FName& Key) const
{
    if(const auto* Sound=Sounds.Find(Key))return Sound->Get();
    return nullptr;
}

bool URegiaAcoustics::HasTempleCues() const
{
    for(const auto& Note:ApolloSounds)
        if(!Wave(FName(Note.Key)))return false;
    return true;
}

USoundAttenuation* URegiaAcoustics::Attenuate(float Inner,float Falloff)
{
    auto* Curve=NewObject<USoundAttenuation>(this);
    auto& A=Curve->Attenuation;
    A.bAttenuate=true;
    A.bSpatialize=true;
    A.AttenuationShapeExtents=FVector(Inner,0.,0.);
    A.FalloffDistance=Falloff;
    A.bAttenuateWithLPF=true;
    A.LPFRadiusMin=Inner*1.36f;
    A.LPFRadiusMax=Falloff;
    A.LPFFrequencyAtMin=15400.f;
    A.LPFFrequencyAtMax=1707.f;
    A.bEnableOcclusion=false;
    return Curve;
}
void URegiaAcoustics::Place(FName Name,FVector Metres,float Range,float Gain,bool DayOnly,bool Loop,float Delay,float Pitch)
{
    auto& Site=Sources.AddDefaulted_GetRef();
    Site.Name=Name;Site.Location=Metres*100.;
    Site.Range=Range*100.f;Site.BaseGain=Gain;Site.bDay=DayOnly;Site.bRepeat=Loop;Site.Next=Delay;Site.Pitch=Pitch;
}
void URegiaAcoustics::Open(ADistrictMode* Owner,bool Test,bool Capture)
{
    Mode=Owner;
    if(!Mode)return;
    auto Read=[&](const FString& Key)
    {
        const FString Path=FString::Printf(TEXT("/Game/Soundscapes/%s.%s"),*Key,*Key);
        auto* Asset=LoadObject<USoundWave>(nullptr,*Path);
        if(!Asset)return;
        if(Key.StartsWith(TEXT("Loop")))Asset->bLooping=true;
        Sounds.Add(FName(*Key),Asset);
    };
    for(auto* KindName:StepsByStone)for(int32 I=0;I<8;++I)Read(FString::Printf(TEXT("%s%d"),KindName,I));
    for(int32 I=0;I<4;++I)Read(FString::Printf(TEXT("OtherStep%d"),I));
    for(int32 I=0;I<5;++I)Read(FString::Printf(TEXT("Call%d"),I));
    for(const auto* Name:{TEXT("Timber"),TEXT("Shuttle"),TEXT("Clink"),TEXT("Chisel"),
         TEXT("LoopCourt"),TEXT("LoopSpout"),TEXT("LoopBosphorus"),TEXT("LoopIslands"),
         TEXT("LoopVoices0"),TEXT("LoopVoices1"),TEXT("LoopBreeze"),TEXT("LoopStill"),TEXT("LoopEvening")})Read(Name);
    for(const auto* Name:{TEXT("LoopOven"),TEXT("LoopPortico"),TEXT("LoopLoaves"),TEXT("Knead0"),TEXT("Knead1"),TEXT("Peel0"),TEXT("Peel1"),TEXT("SmallChange"),TEXT("Crust")})Read(Name);
    for(const auto* Name:{TEXT("Tap_wood"),TEXT("Tap_clay"),TEXT("Tap_metal"),TEXT("Tap_wicker"),
         TEXT("Tap_cloth"),TEXT("Tap_food"),TEXT("ClayBreak"),TEXT("WaterEntry"),TEXT("Discovery")})Read(Name);
    for(int32 I=0;I<26;++I)
    {
        Read(FString::Printf(TEXT("AgoraEn%02d"),I));
        Read(FString::Printf(TEXT("AgoraPt%02d"),I));
    }
    for(const auto* Name:{TEXT("GroveLatch"),TEXT("GroveTread"),TEXT("GroveStaves"),
         TEXT("LoopGroveVault"),TEXT("LoopGroveWind")})Read(Name);
    int32 Expected=129;
    if(Owner->IsFirstHill())
    {
        for(const auto& Note:ApolloSounds)Read(Note.Key);
        Expected+=int32(UE_ARRAY_COUNT(ApolloSounds));
        Expected+=East.Open(Read);
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA sound library=%d expected=%d"),Sounds.Num(),Expected);
    bActive=(!Test||Capture)&&Mode->GetWorld()->GetAudioDeviceRaw()!=nullptr;
    bRecord=Capture&&bActive;
    if(!bActive)return;
    if(bRecord)Mode->GetWorld()->GetAudioDeviceRaw()->StartRecording(nullptr,60.f);
    Near=Attenuate(79.f,493.f);
    Lane=Attenuate(137.f,1410.f);
    Court=Attenuate(272.f,2530.f);
    Skyline=Attenuate(781.f,5570.f);
    for(auto* Name:{TEXT("LoopBreeze"),TEXT("LoopStill"),TEXT("LoopEvening"),TEXT("LoopBosphorus")})
    {
        auto* S=Wave(Name);
        auto* A=S?UGameplayStatics::SpawnSound2D(Mode,S,.00015f,1.f,0.f,nullptr,false,false):nullptr;
        Beds.Add(A);
    }
    Place(TEXT("LoopCourt"),FVector(-75.595,0.,1.033),23,.38f,false,true);
    const FVector Water[]={
        #include "Spouts.inl"
    };
    for(const auto& Basin:Water)
        Place(TEXT("LoopSpout"),Basin*.01,13,.304f,false,true,0.f,Dice.FRandRange(.912f,1.079f));
    Place(TEXT("LoopGroveVault"),FVector(224.,-99.,-17.54),31.f,.43f,false,true);
    if(Owner->IsFirstHill())
    {
        // The upper end is recognisable in the dark by the water spout.
        // Work and conversation follow daylight. Keep a listener in the
        // gateway out of earshot of the trades on the second incline.
        Place(TEXT("LoopSpout"),FVector(-46.,222.,.98),16.f,.263f,false,true,0.f,.94f);
        Place(TEXT("LoopVoices0"),FVector(-41.,211.18,1.17),17.f,.161f,true,true,0.f,1.03f);
        Place(TEXT("LoopVoices1"),FVector(-69.,215.31,1.17),15.f,.132f,true,true,0.f,.93f);
        // The water hall and the sanctuary share ground coordinates with
        // working courts. None of these loops may bleed into the gardens.
        for(const FVector& Centre:{FVector(-66.,320.,-8.37),FVector(-27.,338.,-8.13),FVector(15.,314.,-16.41)})
        {
            Place(TEXT("LoopGroveVault"),Centre,26.f,.207f,false,true,0.f,.82f);
            Sources.Last().bDaphne=true;
        }
        Place(TEXT("LoopSpout"),FVector(-29.452,327.48,-9.4),12.f,.143f,false,true,0.f,.71f);
        Sources.Last().bDaphne=true;
        Place(TEXT("LoopSpout"),FVector(344.885,-358.308,-24.690),12.f,.203f,false,true,0.f,1.075f);
        Place(TEXT("LoopVoices1"),FVector(390.2,-367.5,-26.7),16.f,.128f,true,true,0.f,.954f);
        Place(TEXT("Clink"),FVector(390.2,-367.5,-26.7),11.f,.108f,true,false,2.37f,1.056f);
        Place(TEXT("LoopVoices0"),FVector(335.82,-377.8,-22.38),15.f,.125f,true,true,0.f,1.044f);
        Place(TEXT("Shuttle"),FVector(337.6,-374.18,-23.19),13.f,.123f,true,false,5.13f,.914f);
        Place(TEXT("Clink"),FVector(327.59,-366.92,-21.73),10.f,.09f,true,false,6.031f,.86f);
        // Reuse local recordings with a slower decay. Suppress them in the
        // street mix even where the listener is directly above the water.
        for(auto Basin:{FVector(-132.,85.,-16.),FVector(-160.,78.,-16.),
                        FVector(-150.,106.,-16.),FVector(-189.,99.,-16.),FVector(-216.,84.,-16.)})
        {
            Place(TEXT("LoopGroveVault"),Basin,32.f,.31f,false,true,0.f,.788f);
            Sources.Last().bBasin=true;
            Place(TEXT("LoopSpout"),Basin,16.f,.143f,false,true,0.f,.71f);
            Sources.Last().bBasin=true;
        }
    }
    for(auto Location:{FVector(212.,-198.,-8.),FVector(238.,-157.,-8.),FVector(220.,-127.,-8.)})
        Place(TEXT("LoopGroveWind"),Location,35.f,.27f,false,true,0.f,.93f+.002f*float(Location.X-200.));
    Place(TEXT("LoopIslands"),FVector(82.31,-9.1,9.2),52,.167f,true,true);
    int32 Voice=0;
    for(FVector Centre:{FVector(-218.7,142.,1.),FVector(-202.5,135.,1.),FVector(-185.,134.,1.),
        FVector(-168.,124.38,1.),FVector(-151.,119.3,1.),FVector(-130.5,113.8,1.),FVector(-113.,119.,1.),
        FVector(-81.,115.,1.),FVector(-51.,111.,1.),FVector(-63.,155.,1.),FVector(-117.,33.,1.),FVector(25.,115.,1.)})
    {
        Place(Voice%2?TEXT("LoopVoices0"):TEXT("LoopVoices1"),Centre,27.,Voice<7?.2f:.126f,true,true,0.f,Dice.FRandRange(.924f,1.034f));
        ++Voice;
    }
    for(FVector Tree:{FVector(-195.,100.,5.),FVector(-177.,150.,6.),FVector(-124.,61.,7.),
        FVector(-129.,23.,5.),FVector(-90.,-40.,5.),FVector(-93.,-18.,6.),FVector(-68.,44.,7.),
        FVector(-58.,57.,6.),FVector(-15.,49.,6.),FVector(25.,51.,4.),FVector(-32.,-59.,6.),
        FVector(42.,-48.,7.),FVector(24.,-63.,4.),FVector(57.,15.,4.),FVector(54.,-24.,7.),
        FVector(32.,79.,5.),FVector(-27.,162.,5.),FVector(-131.,89.,5.)})
        Place(TEXT("Call"),Tree,25.f,.113f,true,false,Dice.FRandRange(1.3f,10.4f));
    Place(TEXT("LoopOven"),InCity(-17.23,15.88,1.246),9.f,.32f,false,true);
    // Two quiet companions of the fire: the Mese as it comes in through the
    // open front, by day, and loaves cooling on the rack at the left wall.
    // The last number in each line is the volume. Zero silences it.
    Place(TEXT("LoopPortico"),InCity(-15.53,9.27,2.16),6.f,.045f,true,true);
    Place(TEXT("LoopLoaves"),InCity(-11.91,15.68,1.06),6.f,.11f,false,true);
    Place(TEXT("Clink"),InCity(-28.,-11.,1.),13.f,.148f,true,false,4.9f);
    Place(TEXT("Shuttle"),InCity(-54.8,-44.1,4.1),11.f,.142f,true,false,2.3f,.951f);
    Place(TEXT("Shuttle"),FVector(-43.1,171.4,1.3),13.f,.121f,true,false,3.81f,1.05f);
    Place(TEXT("Chisel"),FVector(-109.1,33.6,1.),19.f,.171f,true,false,2.12f);
    Place(TEXT("Timber"),FVector(-49.,-3.6,8.1),58.f,.176f,false,false,37.71f);
    Place(TEXT("LoopVoices0"),FVector(90.81,-141.17,3.5),18.f,.152f,true,true);
    Place(TEXT("LoopVoices1"),FVector(43.21,-182.51,3.3),14.f,.123f,true,true);
    Place(TEXT("Shuttle"),FVector(199.6,-304.6,-8.),16.f,.136f,true,false,4.27f);
    Place(TEXT("Call"),FVector(256.8,-307.2,-12.1),28.f,.127f,true,false,6.55f);
    Place(TEXT("LoopVoices1"),AtQuay(-14.2,16.6,-31.7),23.f,.188f,true,true);
    Place(TEXT("LoopVoices0"),AtQuay(17.4,-8.6,-29.7),21.f,.158f,true,true,0.f,.953f);
    Place(TEXT("LoopIslands"),AtQuay(16.,46.,-30.8),43.f,.227f,true,true,0.f,1.021f);
    Place(TEXT("Clink"),AtQuay(-6.,55.,-32.),15.f,.127f,true,false,4.4f,.919f);
    Place(TEXT("Timber"),AtQuay(-15.7,-9.1,-30.),28.f,.102f,true,false,8.1f,.88f);
}
int32 URegiaAcoustics::Classify(const FVector& P)
{
    const FVector R=OnStreet(P);
    // Two different sounding storeys in the same house. The listener is
    // at the centre of the capsule, 90 cm above the supporting surface.
    if(R.Z>3.3&&InBox(R,-62.7,-44.3,-48.4,-39.5,.17f)>.48f)return 3;
    if(InBox(R,-59.82,-52.67,35.18,43.79,.11f)>.51f&&
        (R.Z>3.19||InBox(R,-58.27,-54.27,41.76,43.26,.11f)>.5f))return 3;
    if(P.X>437.&&P.Y< -350.&&ShoreFrame(P).Y>29.5)return 3;
    if(Vault>.48f)return 2;
    if(Interior>.41f)return 1;
    if(InBox(P,-94,-55,-29,29,.42f)>.41f&&(FMath::Abs(P.Y)>22.||P.X<-91.))return 1;
    if(P.Z>2.5&&P.X>60.)return 1;
    return 0;
}
void URegiaAcoustics::Listen(const FVector& Listener,float Dt,bool Night)
{
    if(!bActive)return;
    Time+=Dt;
    if(Time<NextMix&&FVector::DistSquared(Listener,LastEye)<FMath::Square(75.))return;
    const float Mix=FMath::Clamp(Time-NextMix+.0625f,.008f,.123f);
    NextMix=Time+.0625f;
    LastEye=Listener;
    const FVector P=Listener*.01;
    const FVector R=OnStreet(P);
    Day=FMath::FInterpConstantTo(Day,Night?0.f:1.f,Mix,.681f);
    Vault=FMath::Max(InBox(P,-38.35,38.1,-34.2,34.2,1.83f),InBox(P,37.,44.,-7.,7.,1.7f));
    Interior=FMath::Max(Vault,InBox(P,-55.5,-37.,-34.,34.,2.16f));
    for(auto B:{InBox(P,-38.,-19.,43.,59.,1.3f),InBox(P,-17.,-8.,42.,59.,1.1f),
        InBox(P,38.,58.,123.,147.,1.6f),InBox(P,30.,64.,78.,108.,1.7f),InBox(P,-67.,-26.,158.,175.,1.7f),
        InBox(R,-62.,-44.,-48.,-42.,1.22f),InBox(R,-59.82,-52.67,36.86,43.79,1.071f)})
        Interior=FMath::Max(Interior,B);
    const float Underground=InBox(P,211.,237.,-123.,-85.,2.f)*
        FMath::SmoothStep(12.4f,16.f,float(-P.Z));
    Interior=FMath::Max(Interior,Underground);
    const float Daphne=Mode->IsFirstHill()?InBox(P,-84.,41.,301.,372.,1.6f)*
        FMath::SmoothStep(1.5f,5.2f,float(-P.Z)):0.f;
    Interior=FMath::Max(Interior,Daphne);
    const float Y=FMath::Abs(R.Y);
    if(Y>7.7&&Y<20.)
        Interior=FMath::Max(Interior,FMath::Max(InBox(R,-88.,-57.6,-20.,20.,1.34f),InBox(R,-52.,-22.,-20.,20.,1.34f))*FMath::SmoothStep(7.9f,10.88f,Y));
    Interior=FMath::Max(Interior,InBox(R,-21.97,-11.06,9.47,18.1,1.17f));
    const bool Reservoir=Mode->BelowHill();
    if(Reservoir)Interior=1.f;
    Kind=Reservoir?(P.Z< -15.45?3:1):Classify(P);
    const float Open=1.f-Interior;
    const float Outlook=FMath::SmoothStep(54.f,79.f,float(P.X))*FMath::SmoothStep(1.5f,6.1f,float(P.Z));
    const FVector Shore=ShoreFrame(P);
    const float Coast=FMath::SmoothStep(-56.f,29.f,float(Shore.Y))*
        (1.f-FMath::SmoothStep(46.f,89.f,float(FMath::Abs(Shore.X))));
    const float Sea=FMath::Max(Outlook,Coast*(.53f+.97f*FMath::SmoothStep(-1.6f,6.f,float(Shore.Y))));
    const float Gains[]={.148f*Open*Day,.098f*Interior,.121f*Open*(1.f-Day),Sea*.314f};
    for(int32 J=0;J<Beds.Num();++J)
    {
        Level[J]=FMath::FInterpTo(Level[J],Gains[J],Mix,2.1f);
        if(IsValid(Beds[J]))Beds[J]->SetVolumeMultiplier(FMath::Max(.0001f,Level[J]));
    }
    int32 Active=0;
    if(Mode->IsFirstHill())Active+=East.Listen(*this,P,Mix,Reservoir||Daphne>.12f);
    for(auto& Site:Sources)
    {
        const float D=FVector::Dist(Listener,Site.Location);
        const bool Voices=Site.Name==TEXT("LoopVoices0")||Site.Name==TEXT("LoopVoices1");
        const bool Daylight=Site.bBasin==Reservoir&&(!Site.bDay||Day>.036f)&&(!Site.bDaphne||Daphne>.002f);
        // The bakery's own loops carry only a few steps. No wall stands
        // between them and a listener in the shop.
        const bool Shop=Site.Name==TEXT("LoopOven")||Site.Name==TEXT("LoopPortico")||Site.Name==TEXT("LoopLoaves");
        const float Enclosure=(Shop||Site.Name==TEXT("Shuttle")||Site.Name==TEXT("Clink"))?1.f:1.f-Interior*(Voices?.87f:.76f);
        const float Shelter=Site.bDaphne?Daphne:Site.Name==TEXT("LoopGroveVault")?Underground:
            Site.Name==TEXT("LoopGroveWind")?(.5f+.5f*(1.f-Day))*(1.f-Underground):Enclosure;
        const float Volume=Site.BaseGain*(Site.bBasin?1.f:Shelter)*(Site.bDay?Day:1.f);
        // Register a source only within earshot. The outer margin allows
        // distance attenuation to run out before a source is released.
        auto* Curve=Shop?Near.Get():Site.Range>3000.f?Skyline.Get():Site.Range>1700.f?Court.Get():Lane.Get();
        if(Site.bRepeat)
        {
            auto* A=Site.Voice.Get();
            if(A&&(!Daylight||D>Site.Range+671.f))
            {
                A->FadeOut(.527f,0.f);Site.Voice.Reset();continue;
            }
            if(!Daylight)continue;
            if(!A&&D<Site.Range)
            {
                if(auto* S=Wave(Site.Name))
                {
                    A=UGameplayStatics::SpawnSoundAtLocation(Mode,S,Site.Location,FRotator::ZeroRotator,.0001f,
                        Site.Pitch,Dice.FRandRange(.13f,FMath::Max(.31f,S->Duration-.61f)),Curve);
                    Site.Voice=A;
                }
            }
            if(A)
            {
                A->SetVolumeMultiplier(Volume);
                ++Active;
            }
        }
        else if(Time>=Site.Next&&D<Site.Range&&Daylight)
        {
            const bool Birds=Site.Name==TEXT("Call");
            const bool Board=Site.Name==TEXT("Timber");
            FName Key=Birds?FName(*FString::Printf(TEXT("Call%d"),Dice.RandRange(0,4))):Site.Name;
            Site.Next=Time+(Birds?Dice.FRandRange(5.7f,24.f):Board?Dice.FRandRange(114.f,236.f):Dice.FRandRange(4.6f,14.1f));
            if(auto* S=Wave(Key))
            {
                UGameplayStatics::PlaySoundAtLocation(Mode,S,Site.Location,Volume,Site.Pitch*Dice.FRandRange(.889f,1.106f),0.f,Curve);
                ++Events;
            }
        }
    }
    Peak=FMath::Max(Peak,Active);
}
void URegiaAcoustics::Hoof(const FVector& P,int32 Leg,float Trot,int32 Count)
{
    if(!bActive)return;
    // Small hard attack over the local surface recording. Keep wood on
    // the landing stage, and break up the repeated diagonal pairs at speed.
    const bool Front=(Leg&1)!=0;
    const float Gain=(Front?.137f:.109f)*(.89f+.32f*Trot);
    const float Pitch=Dice.FRandRange(.896f,1.039f)*(Front?1.11f:.93f);
    const auto* Material=StepsByStone[Kind];
    const FName Surface(*FString::Printf(TEXT("%s%d"),Material,(Count*3+Leg)%8));
    if(auto* Sole=Wave(Surface))
        UGameplayStatics::PlaySoundAtLocation(Mode,Sole,P,Gain*.54f,Pitch*1.28f,0.f,Near);
    if(auto* Rim=Wave(Kind==3?TEXT("Tap_wood"):TEXT("Tap_clay")))
        UGameplayStatics::PlaySoundAtLocation(Mode,Rim,P,Gain,Pitch*(Kind==3?1.23f:.76f),0.f,Near);
}

void URegiaAcoustics::Foot(const FVector& Location,float Speed,int32 Step)
{
    if(!bActive)return;
    const int32 K=Kind;
    int32 Variant=Dice.RandRange(0,7);
    // Preserve the natural heel and toe pair. Avoid hearing the same
    // recording twice in three contacts on any given surface.
    while(Variant==LastSole[K]||Variant==OlderSole[K])Variant=(Variant+1)%8;
    OlderSole[K]=LastSole[K];LastSole[K]=Variant;
    const FName Key(*FString::Printf(TEXT("%s%d"),StepsByStone[K],Variant));
    if(auto* S=Wave(Key))
    {
        ++Footprints[K];
        const float Pace=FMath::Clamp((Speed-80.f)/387.f,0.f,1.f);
        const float Gain=(K==3?.109f:K==2?.134f:.129f)*(.695f+.44f*Pace);
        const float Weight=Dice.FRandRange(.91f,1.048f)*((Step%2)?.963f:1.f);
        UGameplayStatics::PlaySound2D(Mode,S,Gain*Weight,Dice.FRandRange(.952f,1.033f)+Pace*.038f);
    }
}
UAudioComponent* URegiaAcoustics::Say(FName Cue,const FVector& Location)
{
    if(!bActive)return nullptr;
    if(auto* Sound=Wave(Cue))
        return UGameplayStatics::SpawnSoundAtLocation(Mode,Sound,Location,FRotator::ZeroRotator,.96f,1.f,0.f,Lane.Get());
    return nullptr;
}

void URegiaAcoustics::Work(FName Cue,const FVector& Location,float Volume)
{
    if(!bActive)return;
    // A throw clears the rail and lands beyond the close handling radius.
    // Keep dry contacts local and let a water entry carry across a berth.
    const bool Entry=Cue==TEXT("WaterEntry");
    const bool Far=Entry||Cue==TEXT("GroveLatch")||Cue==TEXT("GroveStaves");
    const double Range=FVector::Dist(Location,LastEye);
    if(Range>(Far?1547.:582.))return;
    if(auto* S=Wave(Cue))
    {
        const float Pitch=Dice.FRandRange(.945f,1.048f);
        UGameplayStatics::PlaySoundAtLocation(Mode,S,Location,Volume,Pitch,0.f,Far?Lane.Get():Near.Get());
        if(Entry)
        {
            ++SplashCount;
            if(bRecord)SplashAudit+=FString::Printf(TEXT("splash.%d=%.5f,%.5f,%.1f\n"),SplashCount,Time,Pitch,Range);
        }
        ++Events;
    }
}
void URegiaAcoustics::Temple(FName Cue,const FVector& Location,float Volume)
{
    if(!bActive||!Mode||!Mode->IsFirstHill()||!FMath::IsFinite(Volume)||Volume<=0.f)return;
    // Preserve the intervals and the 1.240 s gate beat in ApolloChord.
    // A bowl sounds at the player's hand. The lyre carries across the vault.
    for(const auto& Note:ApolloSounds)
    {
        if(Cue!=FName(Note.Key))continue;
        if(auto* Sound=Wave(Cue))
        {
            auto* Curve=Note.bChord?Skyline.Get():Lane.Get();
            UGameplayStatics::PlaySoundAtLocation(Mode,Sound,Location,Volume,1.f,0.f,Curve);
            ++Events;
        }
        return;
    }
}
void URegiaAcoustics::DiscoverPlace()
{
    if(!bActive)return;
    if(auto* Tone=Wave(TEXT("Discovery")))
    {
        UGameplayStatics::PlaySound2D(Mode,Tone,.417f);
        ++DiscoveryCount;
        if(bRecord)SplashAudit+=FString::Printf(TEXT("chime.%d=%.5f\n"),DiscoveryCount,Time);
    }
}
void URegiaAcoustics::Other(const FVector& Location,int32 Index)
{
    if(!bActive||AllowOther>Time||FVector::DistSquared(Location,LastEye)>FMath::Square(537.))return;
    const FName Key(*FString::Printf(TEXT("OtherStep%d"),Index%4));
    if(auto* S=Wave(Key))
    {
        UGameplayStatics::PlaySoundAtLocation(Mode,S,Location,.116f,Dice.FRandRange(.875f,1.09f),0,Near);
        AllowOther=Time+.105f;
        ++Nearby;
    }
}
void URegiaAcoustics::Close(const FString& Folder)
{
    if(!bRecord)return;
    bRecord=false;
    auto* Device=Mode->GetWorld()->GetAudioDeviceRaw();
    if(!Device)return;
    float Channels=0,Rate=0,Ceiling=0;
    const auto& Data=Device->StopRecording(nullptr,Channels,Rate);
    if(Data.IsEmpty()||Channels<1.f||Rate<8000.f)return;
    TArray<int16> PCM;PCM.Reserve(Data.Num());
    for(float Raw:Data)
    {
        Ceiling=FMath::Max(Ceiling,FMath::Abs(Raw));
        PCM.Add(int16(FMath::RoundToInt(FMath::Clamp(Raw,-1.f,1.f)*32766.f)));
    }
    TArray<uint8> WaveFile;
    SerializeWaveFile(WaveFile,reinterpret_cast<const uint8*>(PCM.GetData()),PCM.Num()*sizeof(int16),int32(Channels),int32(Rate));
    FFileHelper::SaveArrayToFile(WaveFile,*(Folder/TEXT("Room.wav")));
    UE_LOG(LogTemp,Display,TEXT("REGIA mix recorded %.2f sec %.0f channels %.0f Hz peak %.5f"),Data.Num()/Rate/Channels,Channels,Rate,Ceiling);
}
FString URegiaAcoustics::Report() const
{
    return FString::Printf(TEXT("mixed=%d\nroad=%d\nstone=%d\nnave=%d\nwood=%d\npeakEmitters=%d\notherFeet=%d\nsignals=%d\n"),
        int32(bActive),Footprints[0],Footprints[1],Footprints[2],Footprints[3],Peak,Nearby,Events)+
        FString::Printf(TEXT("heardEntries=%d\nplaceChimes=%d\n"),SplashCount,DiscoveryCount)+SplashAudit;
}

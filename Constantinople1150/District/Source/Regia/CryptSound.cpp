#include "CryptSound.h"
#include "CryptVoices.h"
#if __has_include("CryptMusic.h")
#include "CryptMusic.h"
#endif
#include "Audio.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundWaveProcedural.h"


// One continuous sound field through the nave, stairs and burial aisle.
// Its clock runs in samples. A long pause on a line never repeats a loop
// boundary or replaces an existing voice with a new component.
namespace RegiaCryptSound
{
constexpr int32 Rate=FCryptSound::Rate;
constexpr int32 PerFrame=Rate/30;
constexpr float Tau=6.28318530718f;

static int32 At(float T){return FMath::RoundToInt(T*Rate);}
static float Ease(float T)
{
    T=FMath::Clamp(T,0.f,1.f);
    return T*T*(3.f-2.f*T);
}

struct FSeed
{
    uint32 Bits;
    float Unit()
    {
        Bits^=Bits<<13;
        Bits^=Bits>>17;
        Bits^=Bits<<5;
        return (Bits>>8)*(1.f/16777216.f);
    }
    float Noise(){return Unit()*2.f-1.f;}
    float Range(float A,float B){return A+(B-A)*Unit();}
};

struct FPair
{
    float L=0.f,R=0.f;
    void Add(FPair Gains,float X){L+=Gains.L*X;R+=Gains.R*X;}
    static FPair Pan(float P,float Gain)
    {
        P=FMath::Clamp(P,-.96f,.96f);
        return {Gain*FMath::Sqrt(1.f-P),Gain*FMath::Sqrt(1.f+P)};
    }
};

// Two one-pole filters, sharing a noise source. Compensate the passband
// width so gain remains meaningful when the material changes.
struct FBand
{
    float A,B,Norm;
    float Low=0.f,High=0.f,Filtered=0.f;
    FBand(float Bottom,float Top)
    {
        A=1.f-FMath::Exp(-Tau*Bottom/Rate);
        B=1.f-FMath::Exp(-Tau*Top/Rate);
        Norm=FMath::Sqrt(3.f/(A/(2.f-A)+B/(2.f-B)-2.f*A*B/(A+B-A*B)));
    }
    float Next(float X)
    {
        Low+=A*(X-Low);
        High+=B*(X-High);
        Filtered+=B*(High-Low-Filtered);
        return Norm*(1.13f*Filtered+.17f*(High-Low));
    }
};

// The floor and side walls arrive separately. A four-path network
// carries the remaining energy, with a shorter high-frequency decay
// below the stairs. Keep the delay lengths fixed while passing through
// the door so a held note never bends in pitch.
struct FStone
{
    int32 Head=0;
    FPair Walls[2048]{};
    float Paths[4][4096]{},Damped[4]{};
    float Diffusers[4][1024]{};

    float Spread(float X,int32 Path,int32 Delay,float Coefficient)
    {
        auto* Line=Diffusers[Path];
        const float Y=Line[(Head-Delay)&1023]-Coefficient*X;
        Line[Head&1023]=X+Coefficient*Y;
        return Y;
    }

    FPair Pass(FPair Dry,float Depth)
    {
        const FPair A=Walls[(Head-316)&2047],B=Walls[(Head-487)&2047];
        const FPair C=Walls[(Head-1021)&2047],D=Walls[(Head-1357)&2047];
        Walls[Head&2047]=Dry;
        const FPair First={.19f*A.R-.13f*C.L+.091f*D.R,.18f*B.L-.12f*D.R+.096f*C.L};
        const float X=Dry.L+First.L,Y=Dry.R+First.R;
        constexpr int32 Lengths[4]={1487,2089,2591,3089};
        const float Cut=.41f-.114f*Depth;
        for(int32 I=0;I<4;++I)Damped[I]+=Cut*(Paths[I][(Head-Lengths[I])&4095]-Damped[I]);
        const float U=Damped[0]+Damped[1],V=Damped[0]-Damped[1];
        const float W=Damped[2]+Damped[3],Z=Damped[2]-Damped[3];
        const float Gain=.428f-.049f*Depth;
        Paths[0][Head]=.61f*X+Gain*(U+W);
        Paths[1][Head]=.61f*Y+Gain*(V+Z);
        Paths[2][Head]=-.41f*X+Gain*(U-W);
        Paths[3][Head]=.42f*Y+Gain*(V-Z);
        const float L=Spread(Spread(V+.58f*W,0,283,.61f),1,683,.47f);
        const float R=Spread(Spread(Z-.54f*U,2,353,.62f),3,757,.49f);
        Head=(Head+1)&4095;
        const float Wet=.283f+.016f*Depth;
        return {X+Wet*L,Y+Wet*R};
    }
};

// Bronze over stone. A crack separates nearby modes and chokes the
// upper rim first. The larger, distant bell shares the D of the score.
struct FBell
{
    struct FMode
    {
        float X=0.f,Y=0.f,Co=0.f,Si=0.f;
        FPair Gains;
    };
    static constexpr int32 Count=20;
    FMode Modes[Count]{};
    int32 Age=0,End=0;

    void Strike(bool NearBell,float Volume,float Pan)
    {
        constexpr float Frequencies[]={146.51f,149.83f,293.66f,299.01f,349.67f,439.39f,585.66f,
            595.81f,881.03f,886.91f,1114.37f,1288.54f,1721.68f,1748.87f,2362.73f,2373.65f,2684.36f,3157.84f,3713.7f,4721.81f};
        constexpr float Lives[]={1.138f,.859f,.971f,.563f,.613f,.392f,.851f,.51f,.561f,.433f,
            .371f,.248f,.291f,.232f,.229f,.187f,.142f,.116f,.081f,.049f};
        constexpr float Strength[]={.019f,-.013f,.036f,-.017f,.017f,.015f,.043f,-.017f,.025f,-.013f,
            .023f,-.017f,.021f,-.011f,.016f,-.011f,.014f,-.011f,.008f,-.007f};
        static_assert(Count==UE_ARRAY_COUNT(Frequencies)&&Count==UE_ARRAY_COUNT(Lives)&&Count==UE_ARRAY_COUNT(Strength));
        for(int32 I=0;I<Count;++I)
        {
            auto& M=Modes[I];
            const float Tone=Frequencies[I]*(NearBell?1.f:.501f);
            const float Decay=FMath::Exp(-1.f/(Rate*Lives[I]*(NearBell?1.f:1.67f)));
            const float Attenuation=NearBell?1.f:1.f/(1.f+.107f*I);
            M.X=Strength[I]*Volume*Attenuation;
            M.Y=0.f;
            M.Co=FMath::Cos(Tau*Tone/Rate)*Decay;
            M.Si=FMath::Sin(Tau*Tone/Rate)*Decay;
            M.Gains=FPair::Pan(Pan+((I&1)?.063f:-.063f),1.f);
        }
        Age=NearBell?-At(.031f):0;
        End=At(NearBell?5.7f:8.3f);
    }
    void Next(FPair& Out)
    {
        if(Age>=End)return;
        if(Age<0){++Age;return;}
        const float Rise=Ease(Age*.0125f);
        const float Level=Rise*Ease((End-Age)*.0005f);
        for(auto& M:Modes)
        {
            Out.Add(M.Gains,M.Y*Level);
            const float NX=M.X*M.Co-M.Y*M.Si;
            M.Y=M.Y*M.Co+M.X*M.Si;
            M.X=NX;
        }
        ++Age;
    }
};

struct FChapter
{
    static constexpr int32 Size=65536;
    static constexpr int32 Mask=Size-1;
    TArray<FPair> Field;
    int32 Head=0,LastStep=0,TagCount=0,Contacts=0;
    int64 Clock=0,NextDrip=At(.71f),NextLight=At(.41f),NextToll=At(1.51f);
    int64 LastContact=-Rate;
    float Depth=0.f,Door=0.f,Hush=0.f,Pressure=0.f,Draft=0.f,DraftTarget=0.f;
    bool Started=false,Under=false,Dialogue=false,Revealed=false;
    FName LastCue;
    FBand AirL{67,618},AirR{73,661},Vault{29,133},Wick{893,4317},Dust{273,2517};
    FSeed Weather{554011u},Rain{79081u},Oil{11507u},Hand{4731u};
    FStone Stone;
    FBell Chapel,Horizon;
    FPair Bass,Top;
    FString* Events=nullptr;
    FCryptVoices Voices;
#if __has_include("CryptMusic.h")
    FCryptMusic Music;
#endif

    FChapter(){Field.SetNumZeroed(Size);}
    FPair& Slot(int32 Offset){return Field[(Head+Offset)&Mask];}
    void Mark(const TCHAR* Name,int32 Variant=0) const
    {
        if(Events)Events->Appendf(TEXT("%d\t%d\t%s\t%d\n"),int32(Clock/PerFrame),int32(Clock),Name,Variant);
    }

    // A freely decaying mode with a rounded attack. Iterating a complex
    // phasor avoids evaluating trigonometric functions in the sample loop.
    void Mode(int32 Offset,float Freq,float Life,float Gain,float Pan,float Rise=.0015f)
    {
        const int32 N=FMath::Min(Size-Offset,At(Life*6.f));
        if(N<3)return;
        const float D=FMath::Exp(-1.f/(Life*Rate)),W=Tau*Freq/Rate;
        const float Real=D*FMath::Cos(W),Imag=D*FMath::Sin(W);
        const float Attack=1.f/(Rate*Rise);
        const FPair G=FPair::Pan(Pan,Gain);
        float X=1.f,Y=0.f;
        for(int32 J=0;J<N;++J)
        {
            const float V=Y*Ease(J*Attack)*FMath::Min(1.f,(N-1-J)*.004f);
            Slot(Offset+J).Add(G,V);
            const float NewX=X*Real-Y*Imag;
            Y=X*Imag+Y*Real;
            X=NewX;
        }
    }

    void Rustle(FSeed& Rand,int32 Offset,float Span,float Rise,float Low,float High,float Gain,float Pan)
    {
        FBand Tone(Low,High);
        const FPair G=FPair::Pan(Pan,Gain);
        const int32 N=FMath::Min(Size-Offset,At(Span));
        const float In=1.f/(Rate*Rise),Out=1.f/FMath::Max(1.f,N-Rate*Rise);
        for(int32 J=0;J<N;++J)
        {
            const float Env=Ease(FMath::Min(J*In,(N-J-1)*Out));
            Slot(Offset+J).Add(G,Tone.Next(Rand.Noise())*Env);
        }
    }

    // Bubble resonance rises as a splash closes. Start with large,
    // underwater pockets and thin out to smaller, brighter drops.
    void Droplet(FSeed& Rand,int32 Offset,float Hz,float Gain,float Pan)
    {
        const float Span=Rand.Range(.019f,.054f)*FMath::Clamp(750.f/Hz,.23f,1.37f);
        const int32 N=At(Span);
        const FPair G=FPair::Pan(Pan,Gain);
        const float Fall=FMath::Exp(-5.5f/N);
        const float W=Tau*Hz/Rate;
        const float Climb=W*Rand.Range(.08f,.32f)/N;
        float X=1.f,Y=0.f,Real=FMath::Cos(W)*Fall,Imag=FMath::Sin(W)*Fall;
        for(int32 J=0;J<N;++J)
        {
            Slot(Offset+J).Add(G,Y*FMath::Min(1.f,J*.065f));
            const float NewX=X*Real-Y*Imag;
            Y=X*Imag+Y*Real;
            X=NewX;
            Real-=Imag*Climb;
            Imag+=Real*Climb;
        }
    }

    // Small, irregular events belong to the room, independent of action
    // variation. An extra boot scrape cannot move the next drip.
    void Drip()
    {
        const float Pan=Rain.Range(-.88f,.88f);
        const float Hz=Rain.Range(531.f,2170.f);
        const float Level=(.09f+.91f*Depth)*Rain.Range(.51f,1.23f);
        const bool Puddle=Rain.Unit()<.67f;
        Rustle(Rain,0,.017f,.0011f,930,6140,(Puddle?.012f:.021f)*Level,Pan);
        Mode(0,Hz*.41f,.019f,.015f*Level,Pan);
        if(Puddle)Droplet(Rain,At(.003f),Hz,.054f*Level,Pan);
        else Rustle(Rain,At(.009f),.092f,.014f,462,3391,.0063f*Level,Pan);
        for(int32 K=0;K<4;++K)
        {
            const int32 Delay=At(.009f+.017f*K+Rain.Range(0,.017f));
            const float Tone=Hz*Rain.Range(1.16f,2.47f);
            Droplet(Rain,Delay,Tone,.013f*Level/(1.f+.61f*K),Pan);
        }
        const float Follow=Rain.Range(.093f,.26f);
        if(Puddle&&Rain.Unit()<.37f)Droplet(Rain,At(Follow),Hz*1.3f,.026f*Level,Pan*.97f);
        NextDrip=Clock+At(Rain.Range(.51f,2.91f)*(2.57f-1.57f*Depth));
    }

    void Lamp()
    {
        const float Pan=Oil.Unit()>.53f?-.53f:.71f;
        const float Scale=Oil.Range(.29f,1.13f);
        const float Tone=Oil.Range(1352,2510);
        Rustle(Oil,0,.011f,.0007f,772,6930,.0081f*Scale,Pan);
        if(Oil.Unit()<.37f)
        {
            Mode(0,Tone,.019f,.0083f*Scale,Pan,.00032f);
            Mode(8,Tone*1.72f,.009f,-.0053f*Scale,Pan);
        }
        else
        {
            Rustle(Oil,At(.033f),.024f,.001f,970,8201,.0064f*Scale,Pan);
            Rustle(Oil,At(.053f),.119f,.013f,1700,5971,.0016f*Scale,Pan);
        }
        NextLight=Clock+At(Oil.Range(.39f,2.47f));
    }

    void Timber(float Delay,float H,float Level,float Pan)
    {
        const int32 O=At(Delay);
        Rustle(Hand,O,.043f,.001f,217,2688,.021f*Level,Pan);
        Rustle(Hand,O,.014f,.001f,617,5171,.016f*Level,Pan);
        Mode(O,H,.031f,.057f*Level,Pan,.0008f);
        Mode(O+11,H*1.687f,.021f,-.041f*Level,Pan);
        Mode(O,H*2.798f,.017f,.034f*Level,Pan);
        Mode(O+7,H*4.622f,.01f,-.027f*Level,Pan);
    }

    void Flax(float Delay,float Length,float Level,float Pan)
    {
        Rustle(Hand,At(Delay),Length,.031f,114,1521,.012f*Level,Pan);
        for(int32 J=0;J<13;++J)
        {
            const float U=(J+Hand.Unit()*.83f)/13.f;
            const float Strength=Level*FMath::Sin(3.14f*U)*Hand.Range(.31f,1.21f);
            const float Width=Hand.Range(.011f,.048f);
            Rustle(Hand,At(Delay+Length*U),Width,.0021f,433,3121,.019f*Strength,Pan+.16f*U);
        }
    }

    void TouchTag()
    {
        // Pale wooden tally, brass eyelet, blue flax. The three tablets
        // lie at different depths in the bundle and knock at different pitches.
        const int32 No=TagCount++%3;
        const float Pan=(No-1)*.22f,Hz=283.f+No*63.f;
        Timber(.006f,Hz,.67f,Pan);
        Flax(.024f,.196f,.73f,Pan-.17f);
        Timber(.173f,Hz*.95f,.93f,Pan+.067f);
        Mode(At(.181f),2066.f+No*113.f,.043f,.023f,Pan);
        Mode(At(.183f),3791.f+No*211.f,.028f,-.017f,Pan);
        Mode(At(.184f),2137.f+No*119.f,.031f,-.019f,Pan);
        Mode(At(.193f),3157.f+No*83.f,.019f,.013f,Pan);
        Rustle(Hand,At(.179f),.012f,.0007f,671,6610,.021f,Pan);
        Timber(.233f,Hz*1.18f,.36f,Pan+.081f);
        Mark(TEXT("tag"),No+1);
    }

    void Seal()
    {
        // The packet is already broken. A cord drags across its surface
        // and two dry wax halves knock together, followed by loose crumbs.
        Flax(.004f,.249f,1.31f,-.21f);
        Rustle(Hand,At(.039f),.167f,.041f,990,3540,.017f,-.049f);
        Timber(.103f,481,.58f,.147f);
        Timber(.207f,677,.69f,.088f);
        Rustle(Hand,At(.238f),.213f,.049f,360,3020,.012f,.119f);
        for(int32 J=0;J<14;++J)
        {
            const float T=FMath::Square(Hand.Unit());
            const int32 O=At(.197f+.29f*T);
            const float Pan=Hand.Range(-.34f,.41f);
            const float Pitch=Hand.Range(987,2411);
            Mode(O,Pitch,.0047f,.021f*(1.f-T),Pan,.00039f);
            Rustle(Hand,O,.013f,.0004f,1150,6823,.012f*(1.f-T),Pan);
        }
        Mark(TEXT("seal"));
    }

    void Bell()
    {
        // Iron pear against the split lip of a small bronze bell.
        Flax(0,.12f,.36f,.17f);
        Mode(0,711,.011f,.039f,.17f);
        Rustle(Hand,At(.031f),.027f,.0013f,426,7720,.027f,.12f);
        Mode(At(.031f),2011,.028f,.056f,.13f,.0005f);
        Mode(At(.034f),3203,.017f,-.047f,.12f);
        Rustle(Hand,At(.123f),.029f,.001f,611,5520,.014f,.076f);
        Mode(At(.123f),1115,.059f,-.031f,.081f);
        Mode(At(.152f),1722,.072f,.019f,.121f);
        Mode(At(.192f),2381,.046f,-.017f,.17f);
        Chapel.Strike(true,1.06f,.12f);
        NextToll=Clock+At(18.f);
        Mark(TEXT("bell"));
    }

    void Foot(float Pan,float Gain)
    {
        const float Tune=Hand.Range(.86f,1.14f);
        Rustle(Hand,0,.074f,.036f,138,1306,.017f*Gain,Pan);
        Rustle(Hand,At(.059f),.139f,.006f,57,421,.032f*Gain,Pan);
        Mode(At(.06f),106.f*Tune,.041f,.059f*Gain,Pan);
        Mode(At(.062f),267.f*Tune,.019f,-.031f*Gain,Pan);
        Rustle(Hand,At(.106f),.116f,.014f,668,3701,.009f*Gain,Pan);
    }

    void Reveal()
    {
        Rustle(Hand,0,.54f,.171f,37,221,.019f,0);
        Rustle(Hand,At(.081f),.67f,.14f,236,1133,.008f,-.24f);
        for(int32 I=0;I<9;++I)
        {
            const float Start=Hand.Range(.13f,.57f);
            const float Tone=Hand.Range(388,1281);
            const float Pan=Hand.Range(.16f,.63f);
            Timber(Start,Tone,.21f,Pan);
        }
    }

    void Contact(FName Cue)
    {
        if(Cue=="tag")TouchTag();
        else if(Cue=="seal")Seal();
        else if(Cue=="bell")Bell();
        else if(Cue=="step")
        {
            Foot(Contacts&1?.13f:-.13f,.87f);
            Mark(TEXT("step"),Contacts&1);
            ++Contacts;
        }
        else if(Cue=="resolve")
        {
            Flax(.002f,.39f,.91f,-.21f);
            Timber(.149f,361,.67f,.061f);
            Timber(.246f,457,.49f,.081f);
            Mark(TEXT("resolve"));
        }
        else if(Cue=="win")
        {
            // A last, sympathetic movement of the suspension ring.
            Mode(0,586.81f,.179f,.023f,.09f);
            Mode(131,879.64f,.121f,.017f,.126f);
            Flax(.039f,.37f,.51f,-.107f);
            Mark(TEXT("win"));
        }
        else if(Cue=="loss")
        {
            Foot(-.18f,.93f);
            Rustle(Hand,At(.123f),.34f,.044f,65,498,.039f,.12f);
            Timber(.164f,152,.71f,.15f);
            Mark(TEXT("loss"));
        }
        else return;
        LastContact=Clock;
    }

    void Update(const FCryptAudioState& Scene)
    {
        if(!Started||LastStep!=Scene.Step)Mark(TEXT("chapter"),Scene.Step);
        if(!Started||Under!=Scene.Underground)Mark(TEXT("space"),Scene.Underground?1:0);
        if(!Started||Dialogue!=Scene.Dialogue)Mark(TEXT("speech"),Scene.Dialogue?1:0);
        if(!Started||Revealed!=Scene.Revealed)Mark(TEXT("reveal"),Scene.Revealed?1:0);
        if(Started&&Scene.Revealed&&!Revealed)Reveal();
        LastStep=Scene.Step;
        DraftTarget=.21f*FMath::Sin(Scene.Seconds*.49f)+.12f*FMath::Sin(Scene.Seconds*1.17f);
        Under=Scene.Underground;
        Revealed=Scene.Revealed;
        Dialogue=Scene.Dialogue;
        if(!Started)
        {
            Depth=Under?1.f:0.f;
            Door=Revealed?1.f:0.f;
            Hush=Dialogue?1.f:0.f;
            Draft=DraftTarget;
            Started=true;
        }
        // Keep edges even on live frames where the audio FIFO is full.
        // The score, breath and room all share this exact control point.
        if(!Scene.Cue.IsNone()&&Scene.Cue!=LastCue&&
           (Scene.Cue!="step"||Clock-LastContact>At(.123f)))Contact(Scene.Cue);
        LastCue=Scene.Cue;
        Voices.Update(Scene);
#if __has_include("CryptMusic.h")
        Music.Update(Scene);
#endif
    }

    FPair Room()
    {
        if(Clock>=NextDrip)Drip();
        if(Clock>=NextLight)Lamp();
        if(Clock>=NextToll)
        {
            Mark(TEXT("distant"));
            Horizon.Strike(false,.33f-.19f*Depth,-.52f);
            NextToll=Clock+At(Rain.Range(16.f,31.f));
        }
        FPair Dry=Slot(0);
        Slot(0)={};
        Head=(Head+1)&Mask;
        Chapel.Next(Dry);
        Horizon.Next(Dry);
        Depth+=.000083f*((Under?1.f:0.f)-Depth);
        Door+=.000041f*((Revealed?1.f:0.f)-Door);
        Hush+=(Dialogue?.00076f:.000093f)*((Dialogue?1.f:0.f)-Hush);
        Pressure+=.000073f*(Weather.Noise()-Pressure);
        Draft+=.00011f*(DraftTarget-Draft);
        const float Air=(.0051f-.0022f*Depth+.0018f*Door)*(1.f+Pressure*17.f+Draft);
        const float StoneAir=Vault.Next(Weather.Noise())*(.0034f+.0016f*Depth-.0014f*Door);
        const float Cloth=Dust.Next(Weather.Noise())*(.0016f+.0007f*Door);
        const float Flame=Wick.Next(Weather.Noise())*(.00041f+FMath::Abs(Pressure)*.053f);
        Dry.L+=StoneAir+Air*AirL.Next(Weather.Noise())+Cloth+.43f*Flame;
        Dry.R+=StoneAir+Air*AirR.Next(Weather.Noise())+.79f*Cloth+Flame;
        Voices.Render(Dry.L,Dry.R);
        return Stone.Pass(Dry,Depth);
    }

    static int16 Sample(float Value,float& DC,float& Smooth)
    {
        DC+=.0031f*(Value-DC);
        Smooth+=.72f*(Value-DC-Smooth);
        return int16(FMath::RoundToInt(31950.f*Smooth/FMath::Sqrt(1.f+Smooth*Smooth)));
    }
    void Render(int32 Count,int16* PCM)
    {
        for(int32 I=0;I<Count;++I,++Clock)
        {
            const FPair Dry=Room();
            FPair Strings;
#if __has_include("CryptMusic.h")
            Music.Render(Strings.L,Strings.R);
#endif
            const float In=Clock>=960?1.f:Ease(float(Clock)/960.f);
            const float RoomGain=In*(1.f-.56f*Hush);
            const float MusicGain=In*(.91f-.59f*Hush);
            PCM[2*I]=Sample(Dry.L*RoomGain+Strings.L*MusicGain,Bass.L,Top.L);
            PCM[2*I+1]=Sample(Dry.R*RoomGain+Strings.R*MusicGain,Bass.R,Top.R);
        }
    }
};
}

struct FCryptMix : RegiaCryptSound::FChapter
{
    TWeakObjectPtr<UAudioComponent> Component;
    TWeakObjectPtr<USoundWaveProcedural> Stream;
    TArray<int16> Samples;
    FString List;
    int32 Expected=0,NextFrame=0;
    bool Audible=false;

    ~FCryptMix()
    {
        if(auto* A=Component.Get())A->FadeOut(.056f,0.f);
    }

    bool Capture(const FCryptAudioState& Scene,bool Enabled,int32 Frame,int32 Frames,const FString& Folder)
    {
        using namespace RegiaCryptSound;
        if(Frame!=NextFrame||Frame>=Frames||Frames>7200||Folder.IsEmpty())return false;
        if(Frame==0)
        {
            Expected=Frames;
            Samples.SetNumZeroed(2*PerFrame*Frames);
            List=TEXT("frame\tsample\tcue\tvariant\n");
            Events=&List;
        }
        if(Frames!=Expected)return false;
        Update(Scene);
        int16* Block=Samples.GetData()+2*Frame*PerFrame;
        Render(PerFrame,Block);
        if(!Enabled)FMemory::Memzero(Block,2*PerFrame*sizeof(int16));
        if(Frame>0&&Enabled!=Audible)
        {
            // Ramp inside the audible block only. Samples requested
            // silent stay zero, including the first and last pair.
            for(int32 J=0;J<288;++J)
            {
                const float Gain=Ease(float(J)/288.f);
                int16* Pair=Block+(Enabled?2*J:-2*(J+1));
                for(int32 I=0;I<2;++I)Pair[I]=int16(FMath::RoundToInt(Pair[I]*Gain));
            }
        }
        Audible=Enabled;
        if(++NextFrame<Frames)return true;
        const int32 Total=Frames*PerFrame;
        const int32 FadeTime=FMath::Min(Total,At(.043f));
        for(int32 I=0;I<FadeTime;++I)
        {
            const float Fade=Ease(float(I)/FadeTime);
            for(int32 Side=0;Side<2;++Side)
            {
                auto& V=Samples[2*(Total-I-1)+Side];
                V=int16(FMath::RoundToInt(V*Fade));
            }
        }
        TArray<uint8> Bytes;
        SerializeWaveFile(Bytes,reinterpret_cast<const uint8*>(Samples.GetData()),Samples.Num()*int32(sizeof(int16)),2,Rate);
        return FFileHelper::SaveArrayToFile(Bytes,*(Folder/TEXT("Crypt.wav")))&&
            FFileHelper::SaveStringToFile(List,*(Folder/TEXT("Crypt.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    }

    void Play(UWorld* World,const FCryptAudioState& Scene)
    {
        using namespace RegiaCryptSound;
        auto* Wave=Stream.Get();
        const auto* Voice=Component.Get();
        const bool Begin=!Wave||!Voice||!Voice->IsPlaying();
        if(Begin)
        {
            Wave=NewObject<USoundWaveProcedural>(World);
            Wave->NumChannels=2;
            Wave->SetSampleRate(Rate);
            Wave->Duration=INDEFINITELY_LOOPING_DURATION;
            Wave->bLooping=false;
            Stream=Wave;
        }
        Update(Scene);
        const int32 Queued=Wave->GetAvailableAudioByteCount()/(2*int32(sizeof(int16)));
        const int32 Count=Rate/12-Queued;
        if(Count>0)
        {
            Samples.SetNumUninitialized(2*Count);
            Render(Count,Samples.GetData());
            Wave->QueueAudio(reinterpret_cast<const uint8*>(Samples.GetData()),Samples.Num()*int32(sizeof(int16)));
        }
        if(Begin)Component=UGameplayStatics::SpawnSound2D(World,Wave,1.f);
    }
};

bool FCryptSound::Tick(UWorld* World,const FCryptAudioState& Scene,bool Enabled,
                       int32 Frame,int32 Frames,const FString& Folder)
{
    if(Frames>0&&Frame<0)return true;
    if(Frames<0||!FMath::IsFinite(Scene.Seconds)||!FMath::IsFinite(Scene.Distance)||!FMath::IsFinite(Scene.Pan))return false;
    if(Frames>0)
    {
        // Capture is a separate bus. Do not double it in the live Room.wav.
        if(Mix&&Mix->Expected==0)Release();
        if(!Mix)Mix=MakeShared<FCryptMix>();
        const bool OK=Mix->Capture(Scene,Enabled,Frame,Frames,Folder);
        if(!OK||Frame+1==Frames)Release();
        return OK;
    }
    if(!Enabled||!World||!World->GetAudioDeviceRaw())
    {
        Release();
        return true;
    }
    if(Mix&&Mix->Expected>0)Release();
    if(!Mix)Mix=MakeShared<FCryptMix>();
    Mix->Play(World,Scene);
    return true;
}

void FCryptSound::Release()
{
    Mix.Reset();
}

bool FCryptSound::Verify(FString& Report)
{
    using namespace RegiaCryptSound;
    auto A=MakeShared<FChapter>();
    auto B=MakeShared<FChapter>();
    TArray<int16> First,Other;
    First.SetNumZeroed(2*PerFrame);
    Other.SetNumZeroed(2*PerFrame);
    bool Stereo=false,Same=true;
    int32 Peak=0;
    for(int32 J=0;J<96;++J)
    {
        FCryptAudioState S;
        S.Step=1+J/12;S.Seconds=J/30.f;
        S.Underground=J>=24;S.Revealed=J>=51;S.Dialogue=J<10;
        S.Action=J==13?"light":J==62?"heavy":"idle";
        if(J==24)S.Cue="seal";
        if(J==30)S.Cue="tag";
        if(J==51)S.Cue="bell";
        if(J==80)S.Cue="resolve";
        A->Update(S);B->Update(S);
        A->Render(PerFrame,First.GetData());
        B->Render(519,Other.GetData());B->Render(PerFrame-519,Other.GetData()+1038);
        for(int32 K=0;K<2*PerFrame;++K)
        {
            Peak=FMath::Max(Peak,FMath::Abs(int32(First[K])));
            Stereo|=First[K]!=First[K^1];
            Same&=First[K]==Other[K];
        }
    }
    Report.Appendf(TEXT("Crypt audio peak=%d stereo=%d repeat=%d tags=%d\n"),Peak,int32(Stereo),int32(Same),A->TagCount);
    return Same&&Stereo&&Peak>420&&Peak<32000&&A->TagCount==1;
}

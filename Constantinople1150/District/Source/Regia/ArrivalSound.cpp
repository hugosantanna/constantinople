#include "ArrivalSound.h"
#include "ArrivalDraw.h"
#include "Audio.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundWaveProcedural.h"

// A passenger's close perspective. The district keeps its own birds,
// Bosporus wind, sea and people. These near-field sounds have no samples,
// asset dependencies or microphone input. The boat's timing marks use
// seconds from the beginning of the voyage.
namespace RegiaArrivalSound
{
constexpr int32 Rate=FArrivalSound::Rate;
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

enum class ECue : uint8 { Catch,Release,Foot,Cast,Check };
struct FBeat
{
    float Seconds;
    ECue Kind;
    int32 No;
};

// Six off-camera pulls. The final pair ease off, then the passenger rises
// and steps towards the stem. Check is tension coming onto the line.
constexpr FBeat Passage[]={
    {.58f,ECue::Catch,0},{1.37f,ECue::Release,0},
    {2.58f,ECue::Catch,1},{3.37f,ECue::Release,1},
    {4.58f,ECue::Catch,2},{5.37f,ECue::Release,2},
    {6.58f,ECue::Catch,3},{7.37f,ECue::Release,3},
    {8.58f,ECue::Catch,4},{9.37f,ECue::Release,4},
    {10.58f,ECue::Catch,5},{11.37f,ECue::Release,5},
    {13.43f,ECue::Foot,0},{14.95f,ECue::Foot,1},
    {16.30f,ECue::Cast,0},{17.18f,ECue::Check,0}
};

// A fixed ring holds the sum of short, decaying voices. It never grows
// with time spent at the quay. Device playback and film use the same mix.
struct FScore
{
    static constexpr int32 Size=1<<17;
    static constexpr int32 Mask=Size-1;
    TArray<FPair> Field;
    int64 Clock=0,VoyageStart=0,NextLap=0,NextWork=0;
    int64 LastNote=-Rate,LastStamp=-Rate;
    EArrivalStep Previous=EArrivalStep::Voyage;
    int32 Head=0,Beat=0,Choice=INDEX_NONE,Strokes=0,Releases=0,Lines=0,Notes=0;
    int32 Lap=0,Work=0;
    float Travel=1.f,Bed=1.f;
    bool Started=false;
    FBand WaterL{43.f,407.f},WaterR{51.f,449.f},Air{336.f,2100.f};
    FSeed Weather{27471u},Shore{79189u},Wake{381117u},Spray{6381u},Hand{1150u};
    FPair Bass,Smooth;
    FString* Events=nullptr;

    FScore(){Field.SetNumZeroed(Size);}
    FPair& Slot(int32 Offset){return Field[(Head+Offset)&Mask];}
    void Mark(int32 Offset,const TCHAR* Tag,int32 Variant=0) const
    {
        if(!Events)return;
        const int32 Sample=int32(Clock+Offset);
        Events->Appendf(TEXT("%d\t%d\t%s\t%d\n"),Sample/PerFrame,Sample,Tag,Variant);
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

    void Swirl(FSeed& Rand,int32 Offset,float Gain,float Pan)
    {
        const float Pitch=Rand.Range(153.f,316.f);
        for(int32 K=0;K<5;++K)
        {
            const float Frequency=Pitch*Rand.Range(.79f,1.32f);
            const float Start=Rand.Range(.007f,.069f);
            Droplet(Rand,Offset+At(Start),Frequency,Gain*.049f,Pan);
        }
        Rustle(Rand,Offset,.174f,.022f,76.f,281.f,.019f*Gain,Pan);
    }

    void Water(FSeed& Rand,int32 Offset,float Scale,float Pan,bool Lifting)
    {
        const float Weight=Rand.Range(.89f,1.16f)*Scale;
        const float Duration=Rand.Range(.88f,1.12f);
        const float Low=Rand.Range(95.f,146.f);
        Rustle(Rand,Offset,Duration*(Lifting?.17f:.25f),.024f,Low,427.f,.043f*Weight,Pan);
        Rustle(Rand,Offset+At(.012f),Duration*.32f,.029f,302.f,1771.f,.027f*Weight,Pan);
        Rustle(Rand,Offset+At(.027f),Duration*.35f,.083f,1444.f,4541.f,.010f*Weight,.66f*Pan);
        Rustle(Rand,Offset+At(.046f),Duration*.74f,.241f,Low,733.f,.022f*Weight,.51f*Pan);
        if(!Lifting)Swirl(Rand,Offset,Weight,Pan);
        Swirl(Rand,Offset+At(Lifting?.104f:.26f),(Lifting?.42f:.84f)*Weight,Pan*.62f);

        // Air catches in pockets, with little pauses between clusters.
        // Larger bubbles make the low glug. Spray is sparse and wide.
        for(int32 Group=0;Group<10;++Group)
        {
            const float U=Group/9.f;
            const float Start=.004f+Duration*(Lifting?U*.52f:U*U*.42f);
            const float Pitch=Rand.Range(Lifting?552.f:248.f,Lifting?1622.f:1102.f)*(1.f+.66f*U);
            const float Side=Pan*(1.f-.32f*U)+.27f*Rand.Noise();
            const float Strength=Weight*(1.f-.45f*U)*Rand.Range(.77f,1.16f);
            const int32 Count=(Lifting?14:17)-Group;
            for(int32 K=0;K<Count;++K)
            {
                const float Time=Start+Rand.Unit()*(.052f+U*.079f);
                const float Freq=Pitch+4880.f*FMath::Square(Rand.Unit());
                const float Volume=Rand.Range(.041f,.108f)*FMath::Min(1.f,1780.f/Freq);
                const float Where=Side+.164f*Rand.Noise();
                Droplet(Rand,Offset+At(Time),Freq,Strength*Volume,Where);
            }
        }
        if(Lifting)
        {
            for(float T:{.194f,.329f,.492f,.711f,.84f})
            {
                const float AtDrop=T+Rand.Range(-.051f,.046f);
                const float Freq=Rand.Range(814.f,2350.f);
                Droplet(Rand,Offset+At(AtDrop),Freq,.081f*Scale,Pan*.89f);
            }
        }
    }

    // An unbroken ripple reaches the planking at a shallow angle. Its
    // crest swells gradually, unlike the short impact of the blade.
    void Ripple(int32 Offset,bool Aboard)
    {
        const float Pan=Lap%2?Wake.Range(.47f,.94f):Wake.Range(-.95f,-.49f);
        const float Strength=Wake.Range(.46f,1.19f)*(Aboard?1.f:.61f);
        const float Span=Wake.Range(.69f,1.45f);
        const float Break=Span*Wake.Range(.23f,.47f);
        Rustle(Wake,Offset,Span,Break,73.f,509.f,.016f*Strength,Pan);
        Rustle(Wake,Offset+At(Break*.33f),.87f*Span,.82f*Break,240.f,1781.f,.009f*Strength,Pan*.82f);
        if(Lap%3==2)Swirl(Wake,Offset+At(Break*.77f),Strength*.34f,Pan);
        const int32 Drops=10+int32(Wake.Unit()*27.f);
        for(int32 I=0;I<Drops;++I)
        {
            const float Start=Break*(.67f+1.64f*Wake.Unit());
            const float Hz=Wake.Range(286.f,2588.f);
            const float Weight=Wake.Range(.013f,.047f)*FMath::Min(1.f,1240.f/Hz);
            Droplet(Wake,Offset+At(Start),Hz,Weight*Strength,Pan);
        }
        if(Lap%4==3)
        {
            Mode(Offset+At(Break),179.f,.096f,.012f*Strength,Pan);
            Mode(Offset+At(Break),247.f,.049f,.011f*Strength,Pan);
        }
        ++Lap;
    }

    void Board(FSeed& Rand,int32 Offset,float Pitch,float Gain,float Pan)
    {
        Rustle(Rand,Offset,.023f,.0012f,492.f,2590.f,.023f*Gain,Pan);
        Rustle(Rand,Offset,.052f,.006f,78.f,427.f,.022f*Gain,Pan);
        Mode(Offset,Pitch*113.f,.074f,.067f*Gain,Pan);
        Mode(Offset,Pitch*196.f,.051f,.069f*Gain,Pan);
        Mode(Offset,Pitch*341.f,.043f,.071f*Gain,Pan);
        Mode(Offset,Pitch*611.f,.026f,.041f*Gain,Pan);
        Mode(Offset,Pitch*1443.f,.014f,.019f*Gain,Pan);
    }

    // Fibre catches and releases under strain. Irregular slip intervals
    // and a moving wood resonance keep the rowlock from becoming a beep.
    void Strain(FSeed& Rand,int32 Offset,float Length,float Gain,float Pan)
    {
        Rustle(Rand,Offset,Length,.047f,247.f,1643.f,.014f*Gain,Pan);
        for(float T=.013f;T<Length;)
        {
            const float U=T/Length;
            const float Load=4.f*U*(1.f-U);
            const float Pitch=Rand.Range(.96f,1.04f)*(.75f+.33f*Load+.14f*U);
            const int32 Start=Offset+At(T);
            const float Volume=Rand.Range(.21f,1.f)*Gain*Load;
            Mode(Start,Pitch*366.f,.015f,.036f*Volume,Pan,.0006f);
            Mode(Start,Pitch*748.f,.009f,.021f*Volume,Pan,.0005f);
            Mode(Start,Pitch*1553.f,.007f,.015f*Volume,Pan,.0004f);
            Rustle(Rand,Start,.021f,.001f,410.f,3500.f,.011f*Volume,Pan);
            T+=Rand.Range(.009f,.026f)*(1.4f-.66f*Load);
        }
    }

    void Cleat(FSeed& Rand,int32 Offset,float Span,float Gain,float Pan)
    {
        // Short slips across a post under increasing load. The line
        // unwinds slightly as it catches, exciting the hull each time.
        const FPair G=FPair::Pan(Pan,Gain);
        const int32 N=At(Span);
        const float Pitch=Rand.Range(192.f,248.f);
        FBand Rasp(214.f,1021.f);
        float Phase=0.f,PitchJitter=0.f,Shape=1.f,Roll=0.f,Airborne=0.f;
        for(int32 J=0;J<N;++J)
        {
            const float U=J/float(N);
            const float Bend=4.f*U*(1.f-U);
            Phase+=Pitch*(1.f-.37f*U+.49f*Bend+PitchJitter)/Rate;
            if(Phase>=1.f)
            {
                Phase-=1.f;
                PitchJitter=Rand.Range(-.067f,.071f);
                Shape=Rand.Range(.29f,1.f);
            }
            Roll+=.041f*((Phase-.5f)*Shape-Roll);
            Airborne+=.0015f*(Rand.Noise()-Airborne);
            const float Slips=Rasp.Next(Phase<.044f?Shape:0.f);
            Slot(Offset+J).Add(G,Bend*(.172f*Roll+.014f*Slips)*(1.f+9.f*Airborne));
        }
    }

    void Pull(int32 Offset,float Weight,float Pan)
    {
        // The far blade catches a little later. A bow wave gathers along
        // the hull until the rower lifts. Its tail helps locate the oar
        // even with the camera still looking at the city.
        Water(Spray,Offset,Weight*.91f,Pan,false);
        const int32 Far=Offset+At(Spray.Range(.019f,.061f));
        Rustle(Spray,Far,.311f,.046f,274.f,1837.f,.022f*Weight,-Pan);
        Swirl(Spray,Far,Weight*.74f,-Pan);
        Board(Spray,Offset+At(.027f),1.34f,Weight*.39f,Pan*.83f);
        Strain(Spray,Offset+At(.087f),.31f,Weight*.82f,Pan*.93f);
        Cleat(Spray,Offset+At(.116f),.277f,.49f*Weight,Pan*.61f);
        Rustle(Spray,Offset+At(.115f),.687f,.226f,77.f,354.f,.031f*Weight,Pan*.17f);
        Rustle(Spray,Offset+At(.167f),.673f,.359f,167.f,1268.f,.021f*Weight,Pan*.73f);
        for(int32 J=0;J<7;++J)
        {
            const float T=.219f+J*.074f+Spray.Range(-.038f,.022f);
            const float Side=Pan*(1.f-J*.18f);
            const float V=Spray.Range(.32f,.68f)*Weight;
            Rustle(Spray,Offset+At(T),.148f,.037f,196.f,2217.f,.022f*V,Side);
            const float Hz=Spray.Range(410.f,1870.f);
            Droplet(Spray,Offset+At(T),Hz,.06f*V,Side);
        }
    }

    void Line(int32 Offset,float Gain)
    {
        Board(Spray,Offset,.81f,Gain*.93f,.19f);
        Board(Spray,Offset+At(.103f),1.051f,Gain*.33f,.32f);
        Rustle(Spray,Offset,.43f,.057f,63.f,318.f,.031f*Gain,.24f);
        Strain(Spray,Offset+At(.033f),.47f,.95f*Gain,.44f);
        Water(Spray,Offset+At(.084f),Gain*.41f,-.43f,false);
        Cleat(Spray,Offset+At(.054f),.37f,Gain*.81f,.38f);
        Cleat(Spray,Offset+At(.57f),.214f,.41f*Gain,.5f);
        ++Lines;
    }

    void Contact(const FBeat& Event,int32 Offset)
    {
        const int32 I=Event.No;
        const float Weight=(I==5?.54f:I==4?.82f:1.f)*Spray.Range(.91f,1.13f);
        const float Pan=(I%2?.57f:-.64f)+.096f*Spray.Noise();
        switch(Event.Kind)
        {
        case ECue::Catch:
            Mark(Offset,TEXT("catch"),I);
            ++Strokes;
            Pull(Offset,Weight,Pan);
            break;
        case ECue::Release:
            Mark(Offset,TEXT("lift"),I);
            ++Releases;
            Water(Spray,Offset,Weight*.84f,Pan*.58f,true);
            Board(Spray,Offset+At(.067f),1.51f,.29f*Weight,Pan*.91f);
            if(I==5)
            {
                Rustle(Spray,Offset+At(.29f),.77f,.31f,284.f,1420.f,.014f,-.15f);
                Strain(Spray,Offset+At(.39f),.29f,.46f,.17f);
            }
            break;
        case ECue::Foot:
            Mark(Offset,TEXT("step"),I);
            Board(Spray,Offset,I?.89f:.98f,I?.66f:.82f,Pan*.27f);
            Board(Spray,Offset+At(.082f),1.19f,.24f,Pan*.18f);
            Rustle(Spray,Offset+At(.053f),.19f,.035f,357.f,1727.f,.011f,Pan*.31f);
            break;
        case ECue::Cast:
            Mark(Offset,TEXT("throw"));
            Rustle(Spray,Offset,.321f,.132f,132.f,1481.f,.029f,.4f);
            Board(Spray,Offset+At(.133f),1.53f,.42f,.57f);
            Strain(Spray,Offset+At(.224f),.39f,.66f,.5f);
            break;
        case ECue::Check:
            Mark(Offset,TEXT("check"));
            Line(Offset,1.f);
            break;
        }
    }

    // Advance sustained notes a block at a time. Rendering a whole course
    // on the button press would load every partial onto that single frame.
    struct FCourse
    {
        struct FPartial
        {
            float X,Y,Real,Imag;
        };
        FPartial Harmonics[12]{};
        FPair Gain;
        int32 Wait=0,Age=0;
        bool Playing=false;
    };
    FCourse Courses[8]{};
    int32 NextCourse=0;

    void Pluck(int32 Offset,float Hz,float Gain,float Pan)
    {
        Rustle(Hand,Offset,.044f,.002f,1260.f,5590.f,Gain*.016f,Pan);
        Mode(Offset,163.f,.047f,.031f*Gain,Pan,.002f);
        Mode(Offset,338.f,.036f,.026f*Gain,Pan,.002f);
        Mode(Offset,734.f,.031f,.019f*Gain,Pan,.001f);
        auto& String=Courses[NextCourse++%UE_ARRAY_COUNT(Courses)];
        String.Wait=Offset;String.Age=0;String.Playing=true;
        String.Gain=FPair::Pan(Pan,Gain);
        // The pluck point favours some modes and damps others. A slightly
        // sharp second course answers at the first three harmonics.
        for(int32 J=0;J<12;++J)
        {
            const int32 H=J<9?J+1:J-8;
            const float Pitch=Hz*H*(1.f+.00008f*H*H)*(J<9?1.f:1.0043f);
            const float Strength=(J<9?.166f:.042f)*FMath::Sin(.651f*H)/H;
            const float Life=.53f/(1.f+.104f*(H*H-1));
            const float W=Tau*Pitch/Rate,D=FMath::Exp(-1.f/(Life*Rate));
            String.Harmonics[J]={Strength,0.f,D*FMath::Cos(W),D*FMath::Sin(W)};
        }
    }

    void Strings(int32 Count)
    {
        for(auto& C:Courses)
        {
            if(!C.Playing)continue;
            const int32 Delay=FMath::Min(C.Wait,Count);
            C.Wait-=Delay;
            const int32 End=At(2.36f);
            for(int32 I=Delay;I<Count;++I)
            {
                float Total=0.f;
                for(auto& P:C.Harmonics)
                {
                    Total+=P.Y;
                    const float X=P.X*P.Real-P.Y*P.Imag;
                    P.Y=P.X*P.Imag+P.Y*P.Real;
                    P.X=X;
                }
                const float Fade=Ease(C.Age/129.f)*Ease((End-C.Age)/1370.f);
                Slot(I).Add(C.Gain,Total*Fade);
                if(++C.Age>=End){C.Playing=false;break;}
            }
        }
    }

    void Pick(int32 Index)
    {
        // The voices follow Warden, Breaker, Scout, Lancer, Sage, Duelist.
        // Scrolling rapidly makes a quiet click instead of stacking notes.
        constexpr float Hz[]={146.83f,110.f,220.f,164.81f,293.66f,196.f};
        const float Pan=(Index-2.5f)*.098f;
        Board(Hand,0,2.21f,.19f,Pan);
        Mark(0,TEXT("choice"),Index);
        if(Clock-LastNote>At(.158f))
        {
            for(auto& C:Courses)if(C.Playing)C.Age=FMath::Max(C.Age,At(2.329f));
            Pluck(At(.012f),Hz[Index],.82f,Pan);
            if(Index==0||Index==1)Mode(At(.041f),Index==0?713.f:427.f,.046f,.017f,Pan);
            if(Index==2||Index==3)Rustle(Hand,At(.015f),.105f,.017f,1170.f,4329.f,.008f,Pan);
            if(Index==4||Index==5)Mode(At(.031f),Index==4?1289.f:1697.f,.109f,.019f,Pan);
            ++Notes;LastNote=Clock;
        }
    }

    void Clerk(bool Signed)
    {
        Mark(0,Signed?TEXT("seal"):TEXT("tablet"));
        if(!Signed&&Clock-LastStamp<At(.18f))return;
        LastStamp=Clock;
        // The open tablet tilts and its tethered stamp touches the wood as
        // the clerk lifts his free hand. No scratch from a stowed stylus.
        Rustle(Hand,At(.054f),.473f,.149f,230.f,1093.f,.011f,-.11f);
        Rustle(Hand,At(.16f),.37f,.123f,940.f,2891.f,.005f,.15f);
        const int32 T=At(Signed?.06f:.326f);
        Board(Hand,T,1.92f,Signed?.61f:.41f,.19f);
        Mode(T,1186.f,.097f,.031f,.21f);
        Mode(T,2142.f,.058f,.024f,.22f);
        Mode(T,3208.f,.039f,.014f,.19f);
        Board(Hand,T+At(.094f),2.11f,.15f,.15f);
        Mode(T+At(.095f),1181.f,.067f,.013f,.19f);
        if(Signed)
        {
            Pluck(At(.158f),146.83f,.73f,-.17f);
            Pluck(At(.297f),220.f,.68f,.26f);
            Pluck(At(.592f),293.66f,.72f,.06f);
        }
    }

    void ShoreWork(int32 Offset,bool Aboard)
    {
        const float Pan=Shore.Range(-.73f,.84f);
        const float Level=Aboard?.31f:.52f;
        if(Work%3==0)
        {
            // A pair of distant carpenter's blows, unevenly spaced.
            const float H=Shore.Range(.89f,1.42f);
            Board(Shore,Offset,H,.54f*Level,Pan);
            Board(Shore,Offset+At(.38f),H*.923f,.41f*Level,Pan);
        }
        else if(Work%3==1)
        {
            // The sound of wrapped merchandise sliding off a plank.
            Rustle(Shore,Offset,.59f,.251f,102.f,759.f,.019f*Level,Pan);
            Rustle(Shore,Offset,.44f,.162f,745.f,2146.f,.009f*Level,Pan);
            Board(Shore,Offset+At(.423f),.72f,.47f*Level,Pan);
        }
        else
        {
            // Three unevenly ringing iron links by the edge of the pier.
            for(int32 I=0;I<3;++I)
            {
                const float Pitch=Shore.Range(.985f,1.026f);
                const int32 T=Offset+At(I*Shore.Range(.097f,.117f));
                const float V=Level*(1.f-I*.27f);
                Mode(T,712.f*Pitch,.118f,.029f*V,Pan);
                Mode(T,1581.f*Pitch,.086f,.045f*V,Pan);
                Mode(T,2541.f*Pitch,.059f,.032f*V,Pan);
                Rustle(Shore,T,.062f,.003f,1452.f,4487.f,.013f*V,Pan);
            }
        }
        ++Work;
    }

    void Schedule(EArrivalStep Stage,float Seconds,int32 Index,int32 Count)
    {
        if(!Started)
        {
            Started=true;
            NextWork=At(2.18f);
            NextLap=At(.1f);
            // Joining a running shot must not replay previous blade entries.
            const int32 Seek=At(FMath::Clamp(Seconds,0.f,18.f));
            if(Stage==EArrivalStep::Voyage&&Seek>PerFrame+1)
            {
                VoyageStart=-Seek;
                while(Beat<int32(UE_ARRAY_COUNT(Passage))&&At(Passage[Beat].Seconds)<Seek)++Beat;
            }
            if(Stage==EArrivalStep::Question||Stage==EArrivalStep::Welcome)Clerk(Stage==EArrivalStep::Welcome);
            Previous=Stage;
        }
        if(Stage!=Previous)
        {
            if(Previous==EArrivalStep::Voyage&&Lines==0)
            {
                // Skip at any point, including halfway through an oar beat.
                // Clear scheduled foam and leave a short natural release.
                for(int32 J=0;J<Size;++J)
                {
                    const float Fade=J<At(.064f)?1.f-Ease(J/float(At(.064f))):0.f;
                    FPair& P=Slot(J);
                    P.L*=Fade;P.R*=Fade;
                }
                Mark(0,TEXT("skip"));
                Line(0,.63f);
            }
            if(Stage==EArrivalStep::Question)Clerk(false);
            if(Stage==EArrivalStep::Welcome)Clerk(true);
            Previous=Stage;
            Choice=INDEX_NONE;
        }
        const bool Aboard=Stage==EArrivalStep::Voyage;
        if(Stage==EArrivalStep::Choose&&Index!=Choice&&Index>=0&&Index<6)
        {
            Choice=Index;
            Pick(Index);
        }
        if(Aboard)
        {
            // Use the animation clock to catch up after a slow device frame.
            // Small timing differences should never move an individual beat.
            const int64 Requested=At(FMath::Clamp(Seconds,0.f,18.f));
            if(FMath::Abs((Clock-VoyageStart)-Requested)>At(.182f))
            {
                VoyageStart=Clock-Requested;
                while(Beat<int32(UE_ARRAY_COUNT(Passage))&&
                    At(Passage[Beat].Seconds)+At(.072f)<Requested)++Beat;
            }
            while(Beat<int32(UE_ARRAY_COUNT(Passage)))
            {
                const FBeat& Event=Passage[Beat];
                const int32 Offset=int32(VoyageStart+At(Event.Seconds)-Clock);
                if(Offset>=Count)break;
                Contact(Event,FMath::Max(0,Offset));
                ++Beat;
            }
        }
        if(NextLap<Clock+Count)
        {
            Ripple(int32(NextLap-Clock),Aboard);
            NextLap+=At(Wake.Range(.49f,1.11f));
        }

        if(NextWork<Clock+Count)
        {
            ShoreWork(int32(NextWork-Clock),Aboard);
            NextWork+=At(Shore.Range(1.7f,4.1f));
        }
    }

    // Dark, unequal reflections from the opposite gunwale and the quay
    // wall. The direct sound remains clear in a mono fold-down.
    FPair Reflection;
    FPair Taps[4096]{};

    void Render(EArrivalStep Stage,float Seconds,int32 Index,int32 Count,int16* PCM)
    {
        Schedule(Stage,Seconds,Index,Count);
        Strings(Count);
        const bool Aboard=Stage==EArrivalStep::Voyage;
        const float Target=Aboard?1.f:Stage==EArrivalStep::Choose?.61f:.72f;
        const float Speed=Aboard?1.f-Ease((Seconds-7.f)/10.4f):0.f;
        for(int32 J=0;J<Count;++J)
        {
            const int32 K=Head&4095;
            FPair Dry=Field[Head];
            Field[Head]=FPair{};
            Travel+=.00013f*(Speed-Travel);
            Bed+=.00016f*(Target-Bed);
            const float Surf=Bed*(.0071f+Travel*.0081f);
            const float Breeze=Bed*Air.Next(Weather.Noise())*.0026f;
            Dry.L+=WaterL.Next(Weather.Noise())*Surf+Breeze;
            Dry.R+=WaterR.Next(Weather.Noise())*Surf+Breeze;
            const float EarlyL=Dry.L+.093f*Taps[(K-1931)&4095].R+.041f*Taps[(K-3569)&4095].L;
            const float EarlyR=Dry.R+.103f*Taps[(K-1583)&4095].L+.046f*Taps[(K-3151)&4095].R;
            Reflection.L+=.39f*(Dry.L-Reflection.L);
            Reflection.R+=.39f*(Dry.R-Reflection.R);
            Taps[K]=Reflection;
            Bass.L+=.00431f*(EarlyL-Bass.L);
            Bass.R+=.00431f*(EarlyR-Bass.R);
            Smooth.L+=.48f*(EarlyL-Bass.L-Smooth.L);
            Smooth.R+=.48f*(EarlyR-Bass.R-Smooth.R);
            const auto Sample=[](float X)
            {
                return int16(FMath::RoundToInt(32000.f*X/FMath::Sqrt(1.f+1.34f*X*X)));
            };
            const float In=Clock+J>=640?1.f:Ease(float(Clock+J)/640.f);
            PCM[2*J]=Sample(In*Smooth.L);
            PCM[2*J+1]=Sample(In*Smooth.R);
            Head=(Head+1)&Mask;
        }
        Clock+=Count;
    }
};
}

struct FArrivalMix : RegiaArrivalSound::FScore
{
    TWeakObjectPtr<UAudioComponent> Component;
    TWeakObjectPtr<USoundWaveProcedural> Stream;
    TArray<int16> Samples;
    FString List;
    int32 Expected=0,NextFrame=0;

    ~FArrivalMix()
    {
        if(auto* A=Component.Get())A->FadeOut(.042f,0.f);
    }

    bool Capture(EArrivalStep Step,float Seconds,int32 Index,bool Enabled,int32 Frame,int32 Frames,const FString& Folder)
    {
        using namespace RegiaArrivalSound;
        if(Frame!=NextFrame||Frame>=Frames||Frames>3600||Folder.IsEmpty())return false;
        if(Frame==0)
        {
            Expected=Frames;
            Samples.SetNumZeroed(2*PerFrame*Frames);
            List=TEXT("frame\tsample\tcue\tvariant\n");
            Events=&List;
        }
        if(Frames!=Expected)return false;
        int16* Block=Samples.GetData()+2*Frame*PerFrame;
        Render(Step,Seconds,Index,PerFrame,Block);
        if(!Enabled)FMemory::Memzero(Block,2*PerFrame*sizeof(int16));
        ++NextFrame;
        if(NextFrame<Frames)return true;
        const int32 Total=Frames*PerFrame;
        for(int32 I=0;I<At(.026f);++I)
        {
            const float Fade=Ease(I/float(At(.026f)));
            for(int32 Side=0;Side<2;++Side)
            {
                auto& V=Samples[2*(Total-I-1)+Side];
                V=int16(FMath::RoundToInt(V*Fade));
            }
        }
        TArray<uint8> Bytes;
        SerializeWaveFile(Bytes,reinterpret_cast<const uint8*>(Samples.GetData()),Samples.Num()*int32(sizeof(int16)),2,Rate);
        return FFileHelper::SaveArrayToFile(Bytes,*(Folder/TEXT("Arrival.wav")))&&
            FFileHelper::SaveStringToFile(List,*(Folder/TEXT("Arrival.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    }

    void Play(UWorld* World,EArrivalStep Step,float Seconds,int32 Index)
    {
        using namespace RegiaArrivalSound;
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
        // Keep under a tenth of a second in the engine FIFO. One component
        // covers the whole sequence, even if the visitor browses for hours.
        const int32 Queued=Wave->GetAvailableAudioByteCount()/(2*int32(sizeof(int16)));
        const int32 Count=Rate/12-Queued;
        if(Count>0)
        {
            Samples.SetNumUninitialized(2*Count);
            Render(Step,Seconds,Index,Count,Samples.GetData());
            Wave->QueueAudio(reinterpret_cast<const uint8*>(Samples.GetData()),Samples.Num()*int32(sizeof(int16)));
        }
        if(Begin)Component=UGameplayStatics::SpawnSound2D(World,Wave,.91f);
    }
};

bool FArrivalSound::Tick(UWorld* World,EArrivalStep Step,float SecondsInStage,int32 Index,bool Enabled,
                         int32 Frame,int32 Frames,const FString& Folder)
{
    if(Frames>0&&Frame<0)return true;
    if(!FMath::IsFinite(SecondsInStage)||Frames<0)return false;
    if(Frames>0)
    {
        if(!Mix)Mix=MakeShared<FArrivalMix>();
        const bool OK=Mix->Capture(Step,SecondsInStage,Index,Enabled,Frame,Frames,Folder);
        if(!OK||Frame+1==Frames)Release();
        return OK;
    }
    if(!Enabled||!World||!World->GetAudioDeviceRaw())
    {
        Release();
        return true;
    }
    if(!Mix)Mix=MakeShared<FArrivalMix>();
    Mix->Play(World,Step,SecondsInStage,Index);
    return true;
}

void FArrivalSound::Release()
{
    Mix.Reset();
}

// Exercise the same generator in a device-free check. An interrupted
// passage must never finish its remaining strokes behind the dialogue.
bool FArrivalSound::Verify(FString& Report)
{
    using namespace RegiaArrivalSound;
    auto A=MakeShared<FScore>();
    auto B=MakeShared<FScore>();
    TArray<int16> First,Second;
    First.SetNumZeroed(PerFrame*2);Second.SetNumZeroed(PerFrame*2);
    int32 Peak=0;
    int64 Energy=0;
    bool OK=true;
    for(int32 I=0;I<660;++I)
    {
        const auto Step=I<540?EArrivalStep::Voyage:I<570?EArrivalStep::Question:
            I<630?EArrivalStep::Choose:EArrivalStep::Welcome;
        const int32 Base=I<540?0:I<570?540:I<630?570:630;
        const int32 Choice=I<570?0:I<630?(I-570)/10:5;
        const float Seconds=(I-Base)/30.f;
        A->Render(Step,Seconds,Choice,PerFrame,First.GetData());
        B->Render(Step,Seconds,Choice,PerFrame,Second.GetData());
        for(int32 J=0;J<First.Num();++J)
        {
            if(First[J]!=Second[J])OK=false;
            const int32 Value=First[J];
            Peak=FMath::Max(Peak,FMath::Abs(Value));
            Energy+=int64(Value)*Value;
        }
    }
    OK=OK&&A->Strokes==6&&A->Releases==6&&A->Lines==1&&A->Notes==6&&
        Peak>2400&&Peak<30000&&Energy>int64(First.Num())*660*120*120;
    auto Cut=MakeShared<FScore>();
    for(int32 I=0;I<180;++I)
        Cut->Render(I<23?EArrivalStep::Voyage:EArrivalStep::Question,
            (I<23?I:I-23)/30.f,0,PerFrame,First.GetData());
    OK=OK&&Cut->Strokes==1&&Cut->Releases==0&&Cut->Lines==1;
    Report.Appendf(TEXT("%s arrival sound strokes=%d lifts=%d lines=%d notes=%d skip=%d peak=%d\n"),
        OK?TEXT("PASS"):TEXT("FAILED"),A->Strokes,A->Releases,A->Lines,A->Notes,Cut->Strokes,Peak);
    return OK;
}

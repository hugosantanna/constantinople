#pragma once

#include "CryptSound.h"

// Dry burial attendant, before the room reflections and dialogue duck in
// CryptSound. One throat at a time, with a short release when interrupted.
struct FCryptVoices
{
private:
    static constexpr int32 Rate=FCryptSound::Rate;
    static constexpr int32 ReleaseTime=Rate/14;
    enum class EGesture : uint8 { Stir,Breathe,Light,Heavy,Bash,Hit,Stagger,Fall };

    struct FNoise
    {
        uint32 Bits=0x1765115bu;
        float Signed()
        {
            Bits^=Bits<<13;
            Bits^=Bits>>17;
            Bits^=Bits<<5;
            return float(Bits>>8)*(1.f/8388608.f)-1.f;
        }
    };

    // Damped bandpass. The jaw opens and closes at control rate while
    // pressure and velocity are continuous across changes of resonance.
    struct FBand
    {
        float Step=0.f,Damping=0.f,Low=0.f,Band=0.f;
        void Set(float Hz,float Width)
        {
            Step=6.2831853f*Hz/Rate;
            Damping=Width/Hz;
        }
        float Next(float X)
        {
            Low+=Step*Band;
            Band+=Step*(X-Low-Damping*Band);
            return Band*Damping;
        }
    };

    static float Arch(float T,float Begin,float Peak,float End)
    {
        if(T<=Begin||T>=End)return 0.f;
        const float X=T<Peak?(T-Begin)/(Peak-Begin):(End-T)/(End-Peak);
        return X*X*(3.f-2.f*X);
    }

    struct FVoice
    {
        FNoise Rand;
        FBand Chest,Throat,Mouth,Teeth,Weave,Hem,Iron,Brass;
        EGesture Kind=EGesture::Breathe;
        int32 Age=0,Length=0;
        float Pitch=0.f,Size=1.f,Level=0.f,Left=0.f,Right=0.f;
        float AimL=0.f,AimR=0.f,AirCut=.5f,Muffled=0.f;
        float Phase=1.f,Speed=0.f,Width=0.f,Weight=0.f,Alternate=1.f;
        float CatchAt=0.f,KeyAt=0.f,KeyLevel=0.f,KeyGap=0.f,Effort=0.f;
        float Air=0.f,Voicing=0.f,Cloth=0.f,Contour=1.f,Grain=0.f;
        float Flow=0.f,Pressure=0.f;
        bool Keeper=false;

        void Position(float Pan,float Distance)
        {
            const float Offset=.86f*FMath::Clamp(Pan,-1.f,1.f);
            const float Gain=1.f/(1.f+.0024f*FMath::Max(0.f,Distance-135.f));
            AimL=Gain*FMath::Sqrt(1.f-Offset);
            AimR=Gain*FMath::Sqrt(1.f+Offset);
            AirCut=.10f+.46f*Gain;
        }

        void Start(EGesture InKind,int32 Chapter,float Pan,float Distance,uint32 Seed)
        {
            *this=FVoice{};
            Rand.Bits=Seed;
            Kind=InKind;
            Keeper=Chapter==6;
            const bool Far=Kind==EGesture::Stir;
            Position(Far?.75f*Rand.Signed():Pan,Far?720.f:Distance);
            Left=AimL;
            Right=AimR;
            Size=(Keeper?.81f:Chapter==4?1.09f:1.f)*(1.f+.056f*Rand.Signed());
            Pitch=(Keeper?67.f:Chapter==4?106.f:88.f)*(1.f+.19f*Rand.Signed());
            CatchAt=.46f+.11f*Rand.Signed();
            KeyAt=(Kind==EGesture::Fall?.56f:.31f)+.085f*Rand.Signed();
            KeyGap=.043f+.018f*Rand.Signed();
            KeyLevel=(Kind==EGesture::Breathe?.14f:1.25f)*(1.f+.46f*Rand.Signed());
            Effort=Rand.Signed();
            Chest.Set(196.f*Size,126.f);
            Teeth.Set(2520.f*Size,910.f);
            Weave.Set(3230.f+470.f*Rand.Signed(),2400.f);
            Hem.Set(764.f+120.f*Rand.Signed(),635.f);
            Iron.Set(1830.f+64.f*Rand.Signed(),23.f);
            Brass.Set(2920.f+110.f*Rand.Signed(),39.f);
            float Span=0.f;
            switch(Kind)
            {
            case EGesture::Stir:    Span=1.59f; Level=.34f; break;
            case EGesture::Breathe: Span=1.47f; Level=.23f; break;
            case EGesture::Light:   Span=.54f;  Level=.45f; break;
            case EGesture::Heavy:   Span=.83f;  Level=.49f; break;
            case EGesture::Bash:    Span=.37f;  Level=.49f; break;
            case EGesture::Hit:     Span=.28f;  Level=.38f; break;
            case EGesture::Stagger: Span=.47f;  Level=.43f; break;
            case EGesture::Fall:    Span=1.41f; Level=.48f; break;
            }
            Length=int32(Rate*Span*(1.f+.16f*Rand.Signed())*(Keeper?1.13f:1.f));
        }

        // Each gesture shifts between breath, irregular closure and loose
        // cloth. The keeper catches his breath twice on a long effort.
        void Shape(float T)
        {
            const float Break=Arch(T,CatchAt-.10f,CatchAt,CatchAt+.07f);
            const float After=Arch(T,CatchAt,CatchAt+.155f,.96f);
            const float Lift=Arch(T,0.f,.145f+.05f*Effort,.43f);
            const float EffortPeak=.35f+.12f*Effort;
            float Jaw=0.f;
            switch(Kind)
            {
            case EGesture::Stir:
                Air=(.35f+.18f*Effort)*Arch(T,.34f,.62f,.99f);
                Voicing=(.21f+.16f*Effort)*After;
                Cloth=.92f*Lift+(.63f-.46f*Effort)*Arch(T,.22f,EffortPeak,.61f)+.21f*After;
                Jaw=.34f;
                Contour=.89f-.18f*T;
                break;
            case EGesture::Breathe:
                Air=(.58f-.15f*Effort)*Lift+.91f*After;
                Voicing=(.19f+.11f*Effort)*After;
                Cloth=.29f*(Lift+.72f*Arch(T,.26f,.39f,.68f));
                Jaw=.43f+.19f*After;
                Contour=.99f-.24f*T;
                break;
            case EGesture::Fall:
                Voicing=.94f*Arch(T,.024f,.14f,.43f)+.38f*Arch(T,.19f,EffortPeak,.57f)+.22f*After;
                Air=.56f*Lift+.32f*Break+.93f*Arch(T,.14f,.39f,1.f);
                Cloth=.28f*Lift+.91f*Arch(T,.38f,KeyAt,.88f);
                Jaw=.83f-.51f*T;
                Contour=1.36f-.93f*T;
                break;
            case EGesture::Stagger:
                Voicing=(.65f-.36f*Effort)*Arch(T,.051f,.17f,.48f)+(.37f+.29f*Effort)*After;
                Air=.94f*Lift+.67f*After;
                Cloth=.49f*Lift+.31f*After;
                Jaw=.78f-.39f*T;
                Contour=1.47f-.89f*T;
                break;
            case EGesture::Hit:
                Voicing=(.49f+.31f*Effort)*Arch(T,.06f,.23f,.44f);
                Air=.97f*Arch(T,.015f,.20f,.88f);
                Cloth=.83f*Lift+.19f*After;
                Jaw=.44f;
                Contour=1.4f-.51f*T;
                break;
            case EGesture::Heavy:
                Voicing=(.42f-.32f*Effort)*Lift+(.74f+.23f*Effort)*Arch(T,.19f,EffortPeak,.75f)*(1.f-(Keeper?.89f:.38f)*Break);
                Air=(.73f-.24f*Effort)*Lift+.79f*Arch(T,.18f,EffortPeak,.97f)+.28f*After;
                Cloth=.44f*Lift+.58f*After;
                Jaw=.56f+.18f*Arch(T,.06f,EffortPeak,.91f);
                Contour=.92f+.18f*Arch(T,.17f,EffortPeak,.72f)+.31f*Effort*T;
                break;
            case EGesture::Light:
                Voicing=(.43f-.25f*Effort)*Lift+(.33f+.29f*Effort)*Arch(T,.15f,EffortPeak,.62f);
                Air=.76f*Lift+.82f*Arch(T,.11f,EffortPeak,.97f);
                Cloth=.61f*Lift+.35f*After;
                Jaw=.68f-.18f*T;
                Contour=1.22f-.37f*T;
                break;
            case EGesture::Bash:
                Voicing=.76f*Arch(T,.06f,.23f,.69f);
                Air=.66f*Lift+.45f*After;
                Cloth=.87f*Lift+.54f*After;
                Jaw=.28f+.17f*Lift;
                Contour=1.13f-.47f*T;
                break;
            }
            Pressure+=.073f*(Rand.Signed()-Pressure);
            Air*=1.f+.83f*Pressure;
            Voicing*=1.f+Pressure;
            Jaw+=.085f*Effort+.14f*Pressure;
            Throat.Set((328.f+325.f*Jaw+12.f*Rand.Signed())*Size,118.f+73.f*Jaw);
            Mouth.Set((938.f+359.f*Jaw+21.f*Rand.Signed())*Size,230.f);
        }

        // Unequal lengths and alternate weak closures produce a creak.
        // The rounded positive and negative flow lobes have equal area.
        float Fold()
        {
            if(Phase>=1.f)
            {
                Phase-=1.f;
                Alternate=-Alternate;
                Speed=Pitch*Contour*(1.f+.27f*Rand.Signed()+.08f*Alternate)/Rate;
                Width=.19f+.096f*Rand.Signed();
                Weight=(.8f+.13f*Alternate+.28f*Rand.Signed())*(Rand.Signed()<-.64f?.21f:1.f);
            }
            const float X=Phase/Width;
            Phase+=Speed;
            if(X>=1.f)return 0.f;
            const float U=X<.7f?X/.7f:(1.f-X)/.3f;
            return Weight*U*(1.f-U)*(X<.7f?3.f:-7.f);
        }

        float Next()
        {
            const float T=float(Age)/Length;
            if((Age&63)==0)Shape(T);
            const float Wind=Rand.Signed(),Fibre=Rand.Signed();
            Grain+=.011f*(Rand.Signed()-Grain);
            const float Pulse=Fold();
            Flow+=.16f*(Wind-Flow);
            const float Drive=.67f*Voicing*Pulse+Air*(.37f*Wind+.84f*Flow)*(.62f+1.04f*FMath::Abs(Pulse));
            const float Rasp=.48f*Chest.Next(Drive)+1.25f*Throat.Next(Drive)
                            +1.06f*Mouth.Next(Drive)+.48f*Teeth.Next(Drive);
            const float Rustle=Cloth*(.46f+3.7f*FMath::Abs(Grain))
                              *(.47f*Hem.Next(Fibre)+.18f*Weave.Next(Fibre));

            // Two short contacts as the ring of keys returns against the belt.
            const float K=float(Age)/Rate-KeyAt*Length/Rate;
            const float Tap=Arch(K,0.f,.00007f,.00032f)+.64f*Arch(K-KeyGap,0.f,.00004f,.00031f);
            const float Knock=Tap*(2.05f+1.5f*Wind);
            const float Keys=KeyLevel*(Iron.Next(Knock)+.73f*Brass.Next(Knock));
            Muffled+=AirCut*(Rasp+Rustle+Keys-Muffled);
            Left+=.0015f*(AimL-Left);
            Right+=.0015f*(AimR-Right);
            ++Age;
            return Level*Muffled*FMath::Min(1.f,(Length-Age)/672.f);
        }
    };

    FVoice Voice,Release;
    FNoise Timing;
    FName Previous;
    int32 Step=0,Wait=0,FadeSamples=0;

    void Fade()
    {
        if(Voice.Age>=Voice.Length)return;
        Release=Voice;
        FadeSamples=ReleaseTime;
        Voice.Length=0;
    }

    void Begin(EGesture Kind,const FCryptAudioState& Scene)
    {
        Fade();
        Timing.Signed();
        Voice.Start(Kind,Scene.Step,Scene.Pan,Scene.Distance,Timing.Bits);
        Wait=int32(Rate*(Kind==EGesture::Stir?7.6f+2.8f*Timing.Signed():2.24f+.66f*Timing.Signed()));
    }

public:
    void Update(const FCryptAudioState& Scene)
    {
        const bool Changed=Step!=Scene.Step;
        const bool Edge=Changed||Scene.Action!=Previous;
        Previous=Scene.Action;
        Step=Scene.Step;
        const bool Battle=Step==2||Step==4||Step==6;
        if(Changed)
        {
            if(Voice.Kind!=EGesture::Fall)Fade();
            Wait=int32(Rate*(Battle?.34f:1.74f+.54f*Timing.Signed()));
        }
        if(Scene.Dialogue)
        {
            if(Voice.Kind==EGesture::Stir||Voice.Kind==EGesture::Breathe)Fade();
            Wait=FMath::Max(Wait,Rate/2);
        }
        if(Battle)
        {
            if(Edge)
            {
                if(Previous=="light")Begin(EGesture::Light,Scene);
                else if(Previous=="heavy")Begin(EGesture::Heavy,Scene);
                else if(Previous=="bash")Begin(EGesture::Bash,Scene);
                else if(Previous=="hit")Begin(EGesture::Hit,Scene);
                else if(Previous=="stagger")Begin(EGesture::Stagger,Scene);
                else if(Previous=="down")Begin(EGesture::Fall,Scene);
            }
            if(!Wait&&!Scene.Dialogue&&(Previous=="idle"||Previous=="move"||Previous=="block"))
                Begin(EGesture::Breathe,Scene);
            if(Voice.Kind!=EGesture::Fall)Voice.Position(Scene.Pan,Scene.Distance);
        }
        else if(!Wait&&!Scene.Dialogue&&(Step==1||Step==3||Step==5))
            Begin(EGesture::Stir,Scene);
    }

    void Render(float& InOutLeft,float& InOutRight)
    {
        if(Wait>0)--Wait;
        if(Voice.Age>=Voice.Length&&FadeSamples==0)return;
        const float A=Voice.Age<Voice.Length?Voice.Next():0.f;
        const float B=FadeSamples>0&&Release.Age<Release.Length?Release.Next()*(float(FadeSamples)/ReleaseTime):0.f;
        if(FadeSamples>0)--FadeSamples;
        const float L=A*Voice.Left+B*Release.Left,R=A*Voice.Right+B*Release.Right;
        const float Peak=FMath::Max(FMath::Abs(L),FMath::Abs(R));
        const float Excess=FMath::Max(0.f,Peak-.18f);
        const float Gain=Excess>0.f?(.18f+.095f*Excess/(.095f+Excess))/Peak:1.f;
        InOutLeft+=L*Gain;
        InOutRight+=R*Gain;
    }
};

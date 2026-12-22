#include "YardAudio.h"
#include "Yard.h"
#include "Audio.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundWaveProcedural.h"

// Original synthesis for the optional combat yard. Contact always comes
// from a live game event. A wind-up never guesses whether a strike lands.
namespace RegiaYardSound
{
constexpr int32 Rate=FYardAudio::Rate;
constexpr float Tau=6.28318530718f;

static float Ease(float T)
{
    T=FMath::Clamp(T,0.f,1.f);
    return T*T*(3.f-2.f*T);
}

enum class EFamily : uint8 { Edge,Axe,Mace,Shaft,Spear,Bow };
enum class EVoice : uint8 { Person,Ferryman,Sentinel,Gryphon,Basilisk,Archer,Hound,Keeper,Lion };

static EVoice VoiceOf(FName Id)
{
    if(!Id.IsNone())
    {
        if(Id=="ferryman")return EVoice::Ferryman;
        if(Id=="sentinel")return EVoice::Sentinel;
        if(Id=="gryphon")return EVoice::Gryphon;
        if(Id=="basilisk")return EVoice::Basilisk;
        if(Id=="archer")return EVoice::Archer;
        if(Id=="hound")return EVoice::Hound;
        if(Id=="keeper")return EVoice::Keeper;
        if(Id=="lion")return EVoice::Lion;
    }
    return EVoice::Person;
}

// An arrow may arrive after the next nock. Its old action is carried by
// the shot, even when the shooter is already moving or casting again.
static bool InFlight(const FYardEvent& E)
{
    return (E.Creature=="archer"&&(E.Action=="light"||E.Action=="heavy"||E.Action=="cast"))||
        ((E.Creature=="hound"||E.Creature=="lion")&&E.Action=="cast");
}

static float Recovery(const FYardEvent& E)
{
    const float Time=E.Duration-E.Contact;
    return FMath::IsFinite(Time)?FMath::Clamp(Time,.12f,1.2f):.4f;
}

struct FStock
{
    EFamily Shape;
    float Weight,Speed,Pitch,Ring;
};

// The note, damping and grip are designed by ear. Metal returns a pair
// of closely spaced modes. Wood has fewer high partials and dies sooner.
static FStock Instrument(FName Id)
{
    if(Id=="axe")        return {EFamily::Axe,1.18f,.83f,693,.045f};
    if(Id=="mace")       return {EFamily::Mace,1.33f,.70f,288,.055f};
    if(Id=="longsword")  return {EFamily::Edge,1.29f,.78f,351,.142f};
    if(Id=="staff")      return {EFamily::Shaft,.95f,.90f,219,.051f};
    if(Id=="spear")      return {EFamily::Spear,1.11f,1.21f,191,.068f};
    if(Id=="bow")        return {EFamily::Bow,.82f,1.08f,171,.085f};
    if(Id=="longbow")    return {EFamily::Bow,1.08f,.92f,120,.133f};
    if(Id=="crossbow")   return {EFamily::Bow,1.19f,1.24f,236,.049f};
    if(Id=="emberblade") return {EFamily::Edge,.98f,1.14f,589,.112f};
    if(Id=="froststaff") return {EFamily::Shaft,1.16f,.84f,198,.061f};
    return {EFamily::Edge,1.f,1.f,514,.095f};
}

// The item being fitted is independent of the weapon in hand. For
// example, trying on a ring shirt while holding a bow moves links, not
// the bowstring. Hz is the most audible mode, Mass shapes the gesture.
enum class EFitting : uint8
{
    Blade,Haft,Pole,Bow,Shield,Cloth,Helm,Hide,Mail,Scales,Seal,Flask,Shaft,Case
};
struct FFitting
{
    FName Id;
    EFitting Form;
    float Hz,Mass;
};
static const FFitting* Fitting(FName Id)
{
    if(Id.IsNone())return nullptr;
    using F=EFitting;
    static const FFitting Pieces[]={
        {"sword",F::Blade,514,1.f},{"longsword",F::Blade,351,1.27f},{"emberblade",F::Blade,589,.98f},
        {"axe",F::Haft,693,1.18f},{"mace",F::Haft,288,1.33f},
        {"staff",F::Pole,219,.95f},{"spear",F::Pole,191,1.13f},{"froststaff",F::Pole,198,1.16f},
        {"bow",F::Bow,171,.82f},{"longbow",F::Bow,120,1.08f},{"crossbow",F::Bow,236,1.19f},
        {"buckler",F::Shield,681,.73f},{"roundshield",F::Shield,184,1.f},{"kite",F::Shield,129,1.23f},
        {"hood",F::Cloth,801,.82f},{"linen",F::Cloth,1227,1.14f},{"robe",F::Cloth,1640,1.3f},
        {"wraps",F::Cloth,1875,.61f},{"hose",F::Cloth,655,1.07f},
        {"helm",F::Helm,493,.94f},{"ridge",F::Helm,344,1.21f},
        {"leather",F::Hide,428,1.28f},{"bracers",F::Hide,913,.83f},
        {"sandals",F::Hide,1107,.65f},{"boots",F::Hide,503,1.07f},
        {"mail",F::Mail,2140,1.41f},{"gloves",F::Mail,3470,.68f},{"chausses",F::Mail,2550,1.12f},
        {"lamellar",F::Scales,864,1.52f},{"scales",F::Scales,1322,1.13f},{"greaves",F::Scales,592,.94f},
        {"sun",F::Seal,1568,.98f},{"wave",F::Seal,1175,1.04f},{"owl",F::Seal,1318,.94f},
        {"balance",F::Seal,987,1.16f},{"knot",F::Seal,1396,.86f},{"fare",F::Seal,1186,1.12f},
        {"red",F::Flask,685,1.12f},{"blue",F::Flask,1090,.95f},{"green",F::Flask,829,1.f},
        {"arrow",F::Shaft,574,.74f},{"bolt",F::Shaft,927,.93f},
        {"bowcase",F::Case,413,1.11f},{"boltcase",F::Case,793,.89f}
    };
    for(const auto& Piece:Pieces)if(Piece.Id==Id)return &Piece;
    return nullptr;
}

struct FCue
{
    float Duration,Peak;
    int32 Priority;
};

// The vault tags only a committed melee gesture. Reuse the regular
// recording and interruptible wind voices without changing duel cues.
static bool VaultBeat(FName Key)
{
    return !Key.IsNone()&&(Key=="vault_open"||Key=="vault_reverse"||
        Key=="vault_finish"||Key=="vault_heavy"||Key=="vault_guard"||Key=="vault_haft");
}

constexpr float VaultOverlap=.072f;
constexpr float RollTail=.121f;

static float VaultRelease(const FYardEvent& E)
{
    const float Set=E.Weapon=="spear"?.24f:E.Action=="heavy"?.436f:
        E.Resource=="vault_finish"?.407f:.373f;
    return FMath::Clamp(Recovery(E)*Set,.079f,.273f);
}

static FCue Cue(const FYardEvent& E)
{
    const auto K=E.Kind;
    const float Contact=E.Contact>0.f?E.Contact:E.Duration;
    if(K=="wind"&&VaultBeat(E.Resource))
        return {FMath::Clamp(Contact,.04f,.86f)+VaultOverlap,E.Action=="heavy"?.119f:.091f,3};
    if(K=="dodge"&&E.Resource=="vault_roll")
        return {FMath::Clamp(Contact,.04f,.92f)+RollTail,.151f,3};
    if(K=="swing"&&VaultBeat(E.Resource))return {VaultRelease(E)+.125f,.113f,3};
    if(K=="wind"||K=="charge"||K=="reload")
    {
        const float Span=K=="charge"&&E.Action=="draw"?(E.Weapon=="longbow"?1.13f:.76f):
            K=="reload"?E.Duration:Contact;
        const float Fallback=K=="wind"?(E.Action=="heavy"?.61f:.31f):.82f;
        return {FMath::Clamp(Span>0.f?Span:Fallback,.075f,3.5f),K=="reload"?.129f:.123f,3};
    }
    if(K=="awaken"&&(E.Creature=="keeper"||E.Creature=="lion"))return {1.04f,.139f,2};
    if(K=="swing"&&E.Creature=="lion")
        return {Recovery(E)*(E.Action=="heavy"?.29f:.56f)+.15f,.108f,3};
    if(K=="swing") return {.18f,.108f,3};
    if(K=="fire") return {.48f,.238f,4};
    if(K=="impact") return {E.Spell.IsNone()?.46f:.69f,E.Critical?.319f:.28f,6};
    if(K=="block") return {.59f,.269f,6};
    if(K=="parry") return {.78f,.301f,7};
    if(K=="break") return {.61f,.317f,7};
    if(K=="miss") return {.31f,.121f,3};
    if(K=="dodge") return {.38f,.146f,3};
    if(K=="step") return {.21f,.092f,1};
    if(K=="cast") return {E.Spell=="storm"?1.41f:1.06f,.213f,4};
    if(K=="rill") return {1.12f,.128f,2};
    if(K=="ice") return {.49f,.139f,3};
    if(K=="shatter") return {.65f,.192f,4};
    if(K=="thaw") return {.38f,.109f,2};
    if(K=="heal") return {1.07f,.156f,4};
    if(K=="drink") return {.61f,.157f,3};
    if(K=="out") return {.41f,.126f,4};
    if(K=="down") return {VoiceOf(E.Creature)==EVoice::Person?.82f:1.54f,.235f,6};
    if(K=="start") return {.94f,.197f,5};
    if(K=="win") return {1.98f,.235f,9};
    if(K=="lose") return {1.48f,.213f,9};
    if(K=="crypt_pack")return {.47f,.085f,1};
    if(K=="crypt_bank")return {.63f,.124f,4};
    if(K=="crypt_bell")return {.73f,.092f,2};
    if(K=="crypt_coffer")return {.39f,.101f,2};
    if(K=="fitting")return Fitting(E.Resource)?FCue{.356f,.079f,1}:FCue{};
    if(K=="equip") return {.55f,.154f,2};
    if(K=="learn") return {.92f,.128f,3};
    if(K=="select") return {.114f,.068f,1};
    if(K=="breath") return {.71f,.065f,1};
    if(K=="pulse") return {.395f,.078f,1};
    if(K=="low") return {.47f,.074f,1};
    return {0,0,0};
}

// Interleaved, independent stereo voices. Every noise source is seeded
// from the event, so replay does not consume a simulation random number.
class FTake
{
    const FYardEvent& E;
    FCue C;
    FStock Stock;
    EVoice ActorVoice,TargetVoice;
    uint32 State;
    float Pan,Side,Far;
    bool Heavy;
    int32 Skip=0;
    TArray<float> Left,Right;

    float Noise()
    {
        State^=State<<13;
        State^=State>>17;
        State^=State<<5;
        return float(State>>8)*(1.f/8388608.f)-1.f;
    }
    float Rand() {return .5f+.5f*Noise();}
    float Vary(float Depth=.07f) {return 1.f+Depth*Noise();}
    static int32 Frame(float Seconds) {return FMath::Max(0,FMath::RoundToInt(Seconds*Rate));}
    static float RightGain(float P) {return FMath::Sqrt(FMath::Clamp(.5f+.5f*P,.01f,.99f));}

    void Ring(float At,float Hz,float Strength,float Decay,float P,float Attack=.00074f)
    {
        if(Hz<=0.f||Hz>Rate*.43f)return;
        const int32 First=Frame(At),Count=FMath::Min(Left.Num()-First,Frame(Decay*7.f));
        const float Damp=FMath::Exp(-1.f/(Decay*Rate));
        const float Co=Damp*FMath::Cos(Tau*Hz/Rate),Si=Damp*FMath::Sin(Tau*Hz/Rate);
        const float L=RightGain(-P),R=RightGain(P),Rise=1.f/FMath::Max(1.f,Attack*Rate);
        float X=0.f,Y=Strength;
        for(int32 I=0;I<Count;++I)
        {
            const float A=Ease(I*Rise)*X;
            Left[First+I]+=L*A;
            Right[First+I]+=R*A;
            const float Next=X*Co+Y*Si;
            Y=Y*Co-X*Si;
            X=Next;
        }
    }

    // Excite a moving band of air or a short pitched glide. Pan varies
    // smoothly along the swing. Keep the filter below its stability limit.
    void Arc(float At,float Span,float Hz0,float Hz1,float Level,float From,float To,
             float Crest=.12f,bool Air=true)
    {
        const int32 First=Frame(At),N=FMath::Max(1,Frame(Span)),Count=FMath::Min(Left.Num()-First,N);
        const float Step=1.f/N,A=1.f/Crest,B=1.f/(1.f-Crest);
        float Low=0.f,Band=Air?0.f:1.f;
        for(int32 I=0;I<Count;++I)
        {
            const float T=I*Step,Freq=FMath::Min(.88f,FMath::Lerp(Hz0,Hz1,T)*(Tau/Rate));
            Low+=Freq*Band;
            Band+=Freq*(Air?Noise()-Low-.808f*Band:-Low);
            const float Sample=Level*Ease(FMath::Min(A*T,B*(1.f-T)))*(Air?Band:Low);
            const float U=Ease(T);
            const float P=From+(To-From)*U;
            Left[First+I]+=RightGain(-P)*Sample;
            Right[First+I]+=RightGain(P)*Sample;
        }
    }

    void Rub(float At,float Span,float Low,float High,float Amount,float P,float Crest=.15f)
    {
        const int32 First=Frame(At),N=FMath::Max(1,Frame(Span)),Count=FMath::Min(Left.Num()-First,N);
        const float Fast=1.f-FMath::Exp(-Tau*High/Rate),Slow=1.f-FMath::Exp(-Tau*Low/Rate);
        const float L=RightGain(-P),R=RightGain(P),Rise=1.f/Crest,Fall=1.f/(1.f-Crest);
        float X=0.f,Y=0.f,Z=0.f;
        for(int32 I=0;I<Count;++I)
        {
            X+=Fast*(Noise()-X);
            Y+=Slow*(X-Y);
            Z+=Fast*(X-Y-Z);
            const float T=float(I)/N,Sample=Z*Amount*Ease(FMath::Min(T*Rise,(1.f-T)*Fall));
            Left[First+I]+=L*Sample;
            Right[First+I]+=R*Sample;
        }
    }

    void Scatter(float At,float Span,float P,float Amount,int32 Count,float Bright=1.f)
    {
        for(int32 I=0;I<Count;++I)
        {
            const float Delay=FMath::Square(Rand()),Place=P+.17f*Noise();
            const float Gain=Amount*(1.f-.68f*Delay)*Vary(.33f);
            const float Start=At+Span*Delay;
            Rub(Start,.009f+.011f*Rand(),1210.f,6970.f*Bright,.23f*Gain,Place,.052f);
            Ring(Start,(1730.f+3260.f*Rand())*Bright,.071f*Gain,.0064f,Place,.0002f);
        }
    }

    void Click(float At,float P,float Amount)
    {
        Rub(At,.017f,710,7680,.31f*Amount,P,.042f);
        Ring(At,2290*Vary(),.072f*Amount,.007f,P,.00031f);
    }

    void Weight(float At,float P,float Mass,float Amount)
    {
        const float Pitch=Vary()/FMath::Sqrt(Mass);
        Arc(At,.106f,137*Pitch,45*Pitch,.23f*Amount,P,P,.043f,false);
        Ring(At,194*Pitch,-.136f*Amount,.032f,P,.0017f);
        Ring(At+.001f,307*Pitch,.085f*Amount,.019f,P,.002f);
        Rub(At,.082f,78,857/Mass,.64f*Amount,P,.043f);
        Rub(At+.002f,.035f,390,3350,.235f*Amount,P,.052f);
    }

    void Crystals(float At,float P,float Length,float Gain,int32 Count)
    {
        for(int32 I=0;I<Count;++I)
        {
            const float Delay=Rand(),Beat=At+Length*Delay,Place=P+.26f*Noise();
            const float Note=(1200+2820*Rand())*Vary();
            Ring(Beat,Note,.103f*Gain*(1.f-.53f*Delay),.064f*Vary(.5f),Place);
            Ring(Beat,Note*1.517f,.039f*Gain,.031f,Place);
            Rub(Beat,.016f,1730,7000,.115f*Gain,Place,.04f);
        }
    }

    void Resonance(float At,float P,float Amount,float Damping)
    {
        if(ActorVoice==EVoice::Keeper)
        {
            if(E.Action=="bash")
            {
                Lamp(At,P,5.f*Amount);
                Ring(At,526*Vary(),Amount,.035f,P);
                return;
            }
            Toll(At,P,1.54f*Amount,.187f+.091f*Damping);
            Toll(At+.08f,P+.083f,.63f*Amount,.133f);
            Toll(At+.21f,P+.12f,.38f*Amount,.098f);
            return;
        }
        if(ActorVoice==EVoice::Lion)
        {
            if(Heavy)Stone(At+.08f*Recovery(E),P+.119f,6.5f*Amount);
            else for(int32 I=0;I<3;++I)
            {
                const float Start=At+I*.013f,Place=P+Side*I*.052f;
                Click(Start,Place,3.7f*Amount);
                Ring(Start,1027.f*Vary(),.59f*Amount,.01f,Place);
            }
            Rub(At,.116f,236,3560,2.63f*Amount,P,.06f);
            return;
        }
        if(ActorVoice==EVoice::Hound)
        {
            // Teeth scrape the surface. The axe is only a damage profile.
            Rub(At,.051f,382,2736,2.21f*Amount,P,.067f);
            Ring(At,561.f*Vary(),.73f*Amount,.012f,P);
            Ring(At+.009f,1353.f*Vary(),-.58f*Amount,.008f,P);
            return;
        }
        if(ActorVoice==EVoice::Archer&&E.Action=="bash")
        {
            Ring(At,291.f*Vary(),Amount,.023f,P);
            Lamp(At+.007f,P,Amount*2.8f);
            return;
        }
        if(ActorVoice==EVoice::Gryphon||ActorVoice==EVoice::Basilisk)
        {
            // Talons scrape in sequence. A pair of fangs snaps shut.
            const bool Claws=ActorVoice==EVoice::Gryphon;
            for(int32 I=0;I<(Claws?3:2);++I)
            {
                const float Start=At+I*(Claws?.012f:.004f);
                Click(Start,P+.061f*I,1.94f*Amount);
                Ring(Start,Claws?686.f:1043.f,Amount,.009f,P);
            }
            Rub(At,Claws?.113f:.056f,427,4210,1.67f*Amount,P,.089f);
            return;
        }
        static constexpr float Ratios[][6]={
            {1,1.017f,2.572f,4.781f,7.463f,10.21f},
            {1,1.371f,2.648f,3.96f,5.17f,8.12f},
            {1,2.37f,2.93f,4.16f,5.72f,9.3f},
            {1,2.763f,5.39f,8.82f,13.05f,17.86f}
        };
        static constexpr float Amplitudes[]={.64f,-.39f,.87f,.53f,-.42f,.23f};
        const int32 Row=FMath::Min(3,int32(Stock.Shape));
        const float Note=Stock.Pitch*Vary(.013f);
        for(int32 I=0;I<6;++I)
        {
            const float Decay=Stock.Ring*Damping*Vary()/(1.f+.11f*I);
            Ring(At,Note*Ratios[Row][I],Amplitudes[I]*Amount*Vary(.21f),Decay,P,.00045f);
        }
        if(Stock.Shape==EFamily::Spear)Ring(At,3130,.32f*Amount,.018f*Damping,P);
        if(Stock.Shape==EFamily::Axe||Stock.Shape==EFamily::Mace)
            Ring(At+.013f,Stock.Shape==EFamily::Axe?239.f:276.f,.45f*Amount,.029f,P);
        if(E.Weapon=="emberblade")Scatter(At+.008f,.21f,P,Amount*2.5f,8);
        if(E.Weapon=="froststaff")Crystals(At+.01f,P,.18f,1.87f*Amount,4);
    }

    void Leather(float At,float Span,float P,float Amount)
    {
        Rub(At,Span,210,1850,.152f*Amount,P,.22f);
        Rub(At+.16f*Span,.73f*Span,710,4200,.079f*Amount,P-.08f*Side,.3f);
        Arc(At+.07f*Span,.51f*Span,560,179,.097f*Amount,P,P+.09f*Side,.24f);
    }

    void Breath(float At,float Span,float P,int32 Actor,float Amount,bool Effort=false)
    {
        const float Chest=Vary(.079f)*(Actor?107.f:126.f);
        Arc(At,Span,7.4f*Chest,4.91f*Chest,.34f*Amount,P+.018f,P,.19f);
        Arc(At,Span*.63f,11.66f*Chest,8.94f*Chest,.109f*Amount,P,P+.018f,.26f);
        Rub(At,Span,390,3250,.066f*Amount,P,.24f);
        if(!Effort)
        {
            Arc(At+Span*.62f,Span*.34f,520,914,.081f*Amount,P,P,.57f);
            return;
        }
        // A short irregular voiced onset below the aspirated sound.
        // No recorded or imitated voices and no spoken words.
        for(float Age=0.f;Age<Span*.46f;)
        {
            const float T=Age/Span;
            const float Gain=Amount*.05f*Ease(T/.05f)*Ease((.46f-T)/.32f);
            const float Hz=Chest*(1.21f-.44f*T)*Vary(.041f);
            Ring(At+Age,Hz,Gain*1.35f,.007f,P);
            Ring(At+Age,503*Vary(),Gain,.0038f,P);
            Ring(At+Age,987*Vary(),Gain*.45f,.0032f,P);
            Age+=1.f/Hz;
        }
    }

    void Sole(float At,float P,float Amount)
    {
        const float Pitch=Vary(.095f);
        const bool Stone=E.Material=="stone"||E.Resource=="vault_roll";
        Ring(At,115*Pitch,.134f*Amount,.027f,P,.0028f);
        Ring(At+.009f,263*Pitch,-.061f*Amount,.019f,P,.0023f);
        Rub(At,.078f,108,Stone?1480:1000,.47f*Amount,P,.05f);
        Rub(At+.018f,.09f,392,Stone?3870:2610,.126f*Amount,P,.16f);
        if(Stone)Ring(At,1690*Pitch,.037f*Amount,.0084f,P,.00068f);
        Scatter(At+.014f,.066f,P,Amount*(Stone?.24f:.17f),4,Stone?1.f:.71f);
    }

    void Lift()
    {
        const float T=C.Duration,From=Pan-Side*.13f;
        const float Speed=Stock.Speed*Vary()*(Heavy?.81f:1.f);
        Leather(.002f,FMath::Min(.27f,T*.65f),From,Heavy?.83f:.61f);
        if(Heavy||Stock.Weight>1.2f)
        {
            Sole(T*.57f,From,.48f);
            Breath(.008f,FMath::Min(.34f,T*.69f),Pan,E.Actor,.37f);
        }
        if(Stock.Shape==EFamily::Edge||Stock.Shape==EFamily::Axe||E.Action=="bash")
        {
            Resonance(.006f,From,.037f,.31f);
            Scatter(.009f,FMath::Min(T/4,.067f),From,.18f,4);
        }
        const float Travel=FMath::Min(T*.79f,(Heavy?.276f:.202f)/Speed);
        const bool Thrust=Stock.Shape==EFamily::Spear;
        const float Centre=Thrust?1420.f:E.Action=="bash"?351.f:764*Speed;
        const float Start=T-Travel,Across=Pan+Side*(Thrust?.046f:.246f);
        Arc(Start,Travel,Centre*.26f,Centre,.45f*Stock.Weight,Across,Pan,.875f);
        Arc(Start+.33f*Travel,.67f*Travel,Centre*.92f,Centre*2.4f,Thrust?.207f:.117f,Across,Pan,.86f);
        if(E.Weapon=="emberblade")Scatter(Start+.006f,Travel,Pan,.275f,5);
        if(E.Weapon=="froststaff")Crystals(Start,Pan,Travel,.18f,3);
    }

    void Sweep()
    {
        const bool Miss=E.Kind=="miss",Point=Stock.Shape==EFamily::Spear,Arrow=IsArrow();
        if(ActorVoice==EVoice::Keeper)
        {
            const float End=Pan-Side*.235f;
            if(Miss&&E.Spell=="storm")
            {
                Weight(.011f,Pan,1.71f,.73f);
                Scatter(.017f,.231f,Pan,.89f,14);
            }
            else if(Miss)Arc(.002f,.268f,1442,135,.54f,Pan,End,.091f);
            else if(E.Action=="bash")Lamp(.013f,End,.61f);
            else
            {
                Arc(.001f,.154f,615,173,.67f,Pan,End,.077f);
                Links(.012f,.107f,Pan,End,.76f);
            }
            return;
        }
        if(ActorVoice==EVoice::Lion)
        {
            const float End=Pan-Side*(Heavy?.09f:.219f);
            if(Miss)
            {
                if(!E.Spell.IsNone())Crystals(.012f,Pan,.18f,.67f,9);
                Arc(.003f,.244f,E.Spell.IsNone()?934.f:2370.f,279,.54f,Pan,End,.13f);
                return;
            }
            Arc(.002f,.158f,Heavy?413.f:1002.f,144,.83f,Pan,End,.084f);
            // The paws return to the paving even when the target evades.
            Stone(C.Duration-.15f,End,Heavy?1.f:.67f);
            return;
        }
        if(Miss&&InFlight(E)&&!E.Spell.IsNone())
        {
            // An evaded Spark or Firebrand passes the listener in flight.
            const bool Hot=E.Spell=="flame";
            Arc(.001f,.235f,Hot?711.f:3140.f,Hot?135.f:836.f,.41f,Pan,Pan-Side*.25f,.21f);
            Scatter(.007f,.17f,Pan,.34f,9,Hot?.52f:1.05f);
            return;
        }
        if(ActorVoice==EVoice::Hound)
        {
            if(Miss)Arc(.004f,.23f,840,246,.64f,Pan,Pan-Side*.16f,.13f);
            else
            {
                // Both a clean bite and a miss receive one jaw closure.
                const float Close=Heavy?.108f:.082f;
                Click(Close,Pan,1.f);
                Click(Close+.008f,Pan-.044f,.69f);
                Ring(Close+.004f,474*Vary(),.15f,.016f,Pan);
                Rub(.003f,.126f,177,2705,.29f,Pan,.077f);
                if(Heavy)Tiles(.126f,Pan,.72f);
            }
            return;
        }
        const float To=Pan-Side*(Point?.077f:Arrow?.46f:.23f);
        const float Pitch=(Arrow?3220.f:Point?2050.f:960*Stock.Speed)*Vary();
        const float Span=Miss?(Heavy?.235f:.187f):.126f;
        Arc(.001f,Span,Pitch,Pitch*.24f,.4f,Pan,To,.095f);
        Arc(.002f,Span*.77f,Pitch*.42f,Pitch*.088f,.39f*Stock.Weight,Pan,To,.13f);
        if(Miss&&!Arrow)
        {
            if(ActorVoice==EVoice::Gryphon)Feathers(Span*.46f,.18f,To,.87f);
            else if(ActorVoice==EVoice::Basilisk)Hiss(Span*.46f,.18f,To,.76f,true);
            else Leather(Span*.46f,.18f,To,.83f);
        }
        if(Arrow)Arc(.002f,Span*.81f,2600,1040,.048f,Pan,To,.16f,false);
    }

    bool IsArrow() const
    {
        return Stock.Shape==EFamily::Bow&&!(ActorVoice==EVoice::Archer&&E.Action=="bash");
    }

    // A glove or nut scrapes the string. Recirculate that same short
    // disturbance, darkening and damping it each time it returns.
    void BowCord(float At,float Hz,float Gain)
    {
        float Line[320]={};
        const int32 Period=FMath::Clamp(Frame(1.f/Hz),48,319);
        const int32 First=Frame(At),N=FMath::Min(Frame(.134f),Left.Num()-First);
        const float L=RightGain(-Pan),R=RightGain(Pan);
        float Grain=0.f,Body=0.f,Return=0.f;
        int32 Cursor=0;
        for(int32 I=0;I<N;++I)
        {
            const float Drive=I<Period?Noise():0.f;
            Grain+=.53f*(Drive-Grain);
            Body+=.065f*(Grain-Body);
            Return+=.75f*(Line[Cursor]-Return);
            const float A=Grain-Body+.805f*Return;
            Line[Cursor]=A;
            if(++Cursor==Period)Cursor=0;
            const float Y=Gain*A*Ease(I*.047f)*Ease((N-I)*.0024f);
            Left[First+I]+=L*Y;
            Right[First+I]+=R*Y;
        }
    }

    // Short, uneven modes from a bending limb or the stock against a
    // palm. Each dies in a few cycles, before the feather noise settles.
    void BowWood(float At,float P,float Hz,float Gain)
    {
        const float H=Hz*Vary(.051f);
        Ring(At,H,.153f*Gain,.0192f,P,.0023f);
        Ring(At+.0008f,H*1.762f,-.114f*Gain,.0119f,P+.073f);
        Ring(At+.0003f,H*3.134f,.079f*Gain,.0071f,P-.041f);
        Rub(At,.029f,142,1860,.27f*Gain,P,.08f);
        Rub(At,.071f,59,621,.53f*Gain,P,.12f);
    }

    void LooseArrow()
    {
        const bool Cross=E.Weapon=="crossbow",Long=E.Weapon=="longbow";
        const bool Fan=E.Resource=="volley",Through=E.Resource=="piercing";
        const float H=Cross?248.f:Long?147.f:196.f;
        const float Travel=(Cross?.0093f:Long?.0183f:.0137f)*Vary(.11f);
        // Cord slipping off the glove, then string and limbs taking the
        // load back. The stock release starts on a short metal catch.
        Rub(.0007f,.008f,1340,7900,Cross?.34f:.173f,Pan,.16f);
        Rub(.002f,Travel+.011f,531,3550,.215f,Pan-.07f,.26f);
        if(Cross)Ring(.0017f,1837*Vary(),.103f,.0048f,Pan);
        else for(int32 I=0;I<3;++I)
        {
            const float Slip=.001f+Travel*(I+.31f*Rand())/3.f;
            Rub(Slip,.0049f,1010,5740,.176f,Pan+.05f*Noise(),.08f);
        }
        BowCord(Travel*.63f,Stock.Pitch*Vary(.044f),Cross?.23f:.33f);
        BowWood(Travel,Pan,H,Long?1.17f:1.06f);
        BowWood(Travel+(Cross?.013f:.009f)*Vary(),Pan+.071f,H*1.31f,.58f);
        Rub(Travel-.002f,.009f,1450,6580,.199f,Pan,.069f);
        // The grip and the waist of the stave answer at different rates.
        // A broad, damped pulse gives the hand some weight without a note.
        Ring(Travel+.003f,(Long?104.f:Cross?133.f:118.f)*Vary(),.098f,.021f,Pan,.005f);
        Rub(Travel+.005f,Long?.116f:.088f,43,335,.792f,Pan,.166f);
        Arc(Travel,.089f,301,126,.293f,Pan,Pan-.056f,.096f);
        if(Cross)
        {
            // Rail scrape, short bolt wake and the lock falling back.
            Rub(.005f,.048f,650,4080,.21f,Pan,.18f);
            Arc(.011f,.091f,3430,817,.17f,Pan,Pan+.12f,.19f);
            const bool Breach=E.Resource=="breach";
            const float Lock=(Breach?.059f:.028f)*Vary();
            BowWood(Lock,Pan-.11f,Breach?217.f:353.f,Breach?.97f:.43f);
            Rub(Lock,.008f,738,7750,Breach?.44f:.21f,Pan,.05f);
            Ring(Lock,1343*Vary(),.088f,.0067f,Pan);
            if(Breach)
            {
                Rub(Lock+.047f,.014f,750,5800,.28f,Pan+.084f,.043f);
                Ring(Lock+.047f,902*Vary(),.105f,.009f,Pan+.084f);
            }
            return;
        }
        // One string even in a five-arrow fan. Each short wake spreads
        // out from the same nock, with the outer feathers audible last.
        if(Fan)
        {
            Arc(Travel,.089f,2920,1020,.163f,Pan,Pan,.15f);
            for(int32 I=0;I<4;++I)
            {
                const float Flank=(I%2?1.f:-1.f)*(I<2?.52f:.91f);
                const float At=(I<2?.032f:.101f)+(I%2)*.024f+.004f*Noise();
                const float Span=.079f*Vary();
                Arc(At,Span,(2840-I*219)*Vary(),623,
                    .165f,Pan+.77f*Flank,Pan+Flank,.19f);
                Rub(At+.003f,.063f,1230,4760,.092f,Pan+Flank,.126f);
            }
            return;
        }
        const float Span=Through?.272f:Long?.177f:.141f;
        Arc(Travel,Span,Long?2150:2910,Long?406:883,.17f,Pan,Pan+.11f,Through?.24f:.13f);
        Rub(Travel+.004f,Span*.85f,889,4930,.094f,Pan-.105f,.19f);
        if(Long)
        {
            Rub(.016f,Span,78,481,Through?.467f:.265f,Pan,.19f);
            Arc(.026f,Span,1180,261,Through?.171f:.098f,Pan,Pan-.14f,.29f);
        }
    }

    void Bow()
    {
        const bool Cross=E.Weapon=="crossbow";
        const float T=C.Duration;
        if(E.Kind!="fire")
        {
            // Several tiny slips under the fingertips as tension builds.
            Leather(.002f,.89f*T,Pan,.7f);
            Arc(T*.056f,T*.83f,Stock.Pitch*1.24f,Stock.Pitch*3.2f,.13f,Pan,Pan+.08f,.52f);
            const int32 N=Cross?7:5;
            for(int32 I=0;I<N;++I)
            {
                const float At=T*(.084f+.71f*I/N)*Vary(.042f);
                Ring(At,Stock.Pitch*(1.8f+I*.28f),Cross?.088f:.036f,.014f,Pan);
                Rub(At,.047f,351,Cross?4261:1930,Cross?.172f:.09f,Pan);
                if(Cross)Click(At,Pan,.42f);
            }
            if(E.Kind=="reload")
            {
                Click(T*.897f,Pan,.81f);
                Ring(T*.895f,398,.117f,.019f,Pan);
            }
            return;
        }
        if(E.Actor==0&&Stock.Shape==EFamily::Bow){LooseArrow();return;}
        Click(.002f,Pan,Cross?1.f:.65f);
        if(Cross)
        {
            Ring(.004f,1347,.114f,.028f,Pan);
            Rub(.007f,.092f,581,4527,.327f,Pan,.037f);
        }
        Weight(.002f,Pan,Stock.Weight,Cross?.71f:.43f);
        const float Hz=Stock.Pitch*Vary(.035f);
        for(int32 I=1;I<=8;++I)
        {
            const float Note=Hz*I*(1.f+.0017f*I*I);
            Ring(.003f,Note,(I%2?.167f:-.079f)/FMath::Sqrt(float(I)),Stock.Ring/(.8f+I*.16f),Pan,.00043f);
        }
        Arc(.003f,.129f,Hz*1.76f,Hz*.89f,.093f,Pan,Pan-.09f,.033f,false);
        Arc(.006f,.161f,3470,1240,.208f,Pan,Pan+.13f,.14f);
        Rub(.019f,.146f,852,3340,.099f,Pan,.21f);
    }

    void Chime(float At,float Hz,float Decay,float P,float Force)
    {
        Ring(At,Hz,.132f*Force,Decay,P,.0027f);
        Ring(At,Hz*1.007f,-.048f*Force,Decay*.8f,P+.13f,.004f);
        Ring(At,Hz*2.07f,.061f*Force,Decay*.56f,P-.075f,.0018f);
        Ring(At,Hz*3.16f,-.028f*Force,Decay*.23f,P,.0013f);
    }

    void Magic(bool Contact=false)
    {
        const auto Spell=E.Spell;
        const bool Mend=E.Kind=="heal"||Spell=="mend",Ward=Spell=="ward";
        const bool Ice=Spell=="frost",Storm=Spell=="storm",Flame=Spell=="flame";
        const float Hz=Mend?261.63f:Ward?329.63f:Ice?934.f:Storm?83.f:Flame?167.f:711.f;
        const float T=C.Duration;
        if(E.Kind=="charge"||E.Kind=="wind")
        {
            const float Lo=Hz*(Storm||Flame?.96f:.5f);
            Arc(0,T,Lo,Hz,.112f,Pan-.19f,Pan,.86f,false);
            Arc(0,T,Lo*2.02f,Hz*2.03f,.043f,Pan+.19f,Pan,.82f,false);
            Arc(0,T,210,Ice?3160.f:Flame?618.f:1410.f,.21f,Pan,Pan-.16f,.92f);
            if(Ice)Crystals(.06f*T,Pan,.92f*T,.41f,7);
            if(Storm||Flame)Scatter(.13f*T,.74f*T,Pan,.31f,11,Flame?.46f:1.12f);
            return;
        }
        const float Gain=Contact?.77f:1.f;
        if(Ward||Mend)
        {
            Chime(.004f,Hz,Ward?.214f:.28f,Pan-.085f,Gain);
            Chime(.104f,Hz*1.5f,.224f,Pan+.094f,.83f*Gain);
            Chime(Ward?.193f:.268f,Hz*(Ward?2.f:2.5f),.201f,Pan,.61f*Gain);
            Arc(.006f,T*.78f,255,1170,.083f,Pan-.2f,Pan+.2f,.41f);
            if(Ward)Ring(0,161,.109f,.133f,Pan,.034f);
            return;
        }
        if(Ice)
        {
            Rub(.002f,.081f,419,5960,.32f,Pan,.045f);
            Crystals(.008f,Pan,T*.61f,1.03f,17);
            Ring(.022f,Hz,.087f,.16f,Pan);
            Arc(.012f,T*.71f,2580,445,.116f,Pan+.23f,Pan-.17f,.21f);
            return;
        }
        if(Storm||Flame)
        {
            const float Direction=Side*.22f;
            if(Storm)
            {
                Click(.002f,Pan,1.36f);
                Rub(.004f,.159f,174,5910,.395f*Gain,Pan,.039f);
                for(int32 I=0;I<5;++I)
                {
                    const float At=I*.114f*Vary(.25f),Power=(1.f-I*.17f)*Gain;
                    Weight(At+.014f,Pan+Noise()*.18f,1.68f,Power);
                    Ring(At+.031f,65*Vary(.24f),.152f*Power,.214f,Pan+Noise()*.24f,.02f);
                }
            }
            Arc(.001f,.87f*T,382,91,.387f*Gain,Pan-Direction,Pan+Direction,.132f);
            Rub(.021f,.62f*T,188,Flame?2540:1360,.219f,Pan,.149f);
            Scatter(.012f,T*.8f,Pan,.59f,Flame?29:11,Flame?.76f:1.f);
            return;
        }
        // A tight arc followed by smaller discharges, distinct from thunder.
        for(int32 I=0;I<5;++I)
        {
            const float At=I*.047f*Vary(.212f),P=Pan+.21f*Noise();
            const float Power=(1.f-.148f*I)*Gain;
            Click(At,P,.78f*Power);
            Arc(At,.092f,3690,711*Vary(),.21f*Power,P,Pan,.081f,true);
            Arc(At,.074f,2071,335,.077f*Power,P,Pan,.117f,false);
        }
        Ring(.005f,Hz,.091f,.081f,Pan);
        Scatter(.021f,.27f,Pan,.48f,9);
    }

    // Original, fictional voices. The creatures borrow weapons for damage
    // rules only. A claw and a fang do not ring like an axe and a spear.
    void Bubbles(float At,float Span,float P,float Gain,int32 Count)
    {
        // Small air pockets shrink and rise in pitch as they escape.
        for(int32 I=0;I<Count;++I)
        {
            const float Hz=267.f+1082.f*Rand(),Start=At+Span*Rand()*.8f;
            const float Amount=Gain*Vary(.39f);
            Arc(Start,.033f*Vary(.36f),Hz,1.47f*Hz,.085f*Amount,P,P+.083f,.165f,false);
            Rub(Start,.041f,413,3381,.151f*Amount,P,.106f);
        }
    }

    void Drown(float At,float Span,float P,float Gain,bool Falling)
    {
        // Irregular, pulsed air through two cavities. Open the throat on
        // the way up and let the low note break apart as the body sinks.
        const float Pitch=Vary(.11f)*(Falling?95.f:78.f);
        for(float Age=0.f;Age<Span;)
        {
            const float T=Age/Span;
            const float Hz=Pitch*(Falling?1.03f-.51f*T:.78f+.57f*T)*Vary(.085f);
            const float Amp=Gain*Ease(T/.16f)*Ease((1.f-T)/.37f)*Vary(.47f);
            Ring(At+Age,Hz*1.06f,.084f*Amp,.011f,P,.002f);
            Ring(At+Age,(Falling?591.f-296.f*T:283.f+261.f*T)*Vary(.041f),.157f*Amp,.0056f,P);
            Ring(At+Age,1219.f*Vary(),-.097f*Amp,.0036f,P);
            Age+=1.f/Hz;
        }
        Rub(At,Span,143,1670,.183f*Gain,P,.29f);
        Arc(At,Span,1140,492,.231f*Gain,P,P-.061f,.32f);
        Bubbles(At,Span,P,.88f*Gain,13);
    }

    void Harness(float At,float P,float Gain,bool Iron)
    {
        // A loose cluster of brass fares, or a plate caught on its rivet.
        for(int32 I=0;I<(Iron?3:5);++I)
        {
            const float Start=At+I*(Iron?.029f:.023f)*Vary(.19f);
            const float Hz=(Iron?932.f:2293.f)*Vary(.35f);
            const float G=Gain*Vary(.35f)/(1.f+.36f*I);
            Ring(Start,Hz,.164f*G,Iron?.041f:.033f,P);
            Ring(Start,Hz*2.42f,-.094f*G,.017f,P+.044f);
            Rub(Start,.032f,733,5880,.34f*G,P,.047f);
        }
    }

    void Shell(float At,float P,float Gain,float Decay)
    {
        // A heavy empty cuirass has a conspicuous pair of beating modes.
        const float Hz=Vary(.018f)*183.f;
        Ring(At,Hz,.137f*Gain,Decay,P);
        Ring(At,1.042f*Hz,-.082f*Gain,.84f*Decay,P-.054f);
        Ring(At,2.38f*Hz,.123f*Gain,.81f*Decay,P+.032f);
        Ring(At,4.13f*Hz,.092f*Gain,.49f*Decay,P);
        Ring(At,5.38f*Hz,-.083f*Gain,.41f*Decay,P+.015f);
        Ring(At+.001f,9.41f*Hz,.072f*Gain,.32f*Decay,P-.055f);
        Ring(At+.002f,14.7f*Hz,-.066f*Gain,.16f*Decay,P);
        Rub(At,.113f,113,2583,.37f*Gain,P,.052f);
        Harness(At+.012f,P,.86f*Gain,true);
        Scatter(At+.033f,.11f,P,.37f*Gain,7,.82f);
    }

    void Cry(float At,float Span,float P,float Gain,bool Falling)
    {
        // Two calls share a pitch contour. A brief break between them
        // and a ragged subharmonic keep the voice distinct from a spell.
        const float Pitch=Vary(.12f)*(Falling?943.f:Heavy?1071.f:1361.f);
        const float Crest=Falling?.073f:.124f;
        const float Start=Pitch*(Falling?.93f:.76f),End=Pitch*(Falling?.36f:.64f);
        Arc(At,Span,Pitch*1.47f,Pitch*.62f,.273f*Gain,P,P-.09f,.24f);
        Rub(At,Span,641,4471,.144f*Gain,P,.19f);
        for(float Age=0.f;Age<Span;)
        {
            const float T=Age/Span;
            const float Hz=T<Crest?FMath::Lerp(Start,Pitch,Ease(T/Crest)):
                FMath::Lerp(Pitch,End,Ease((T-Crest)/(1.f-Crest)));
            const float Flutter=1.f+.063f*FMath::Sin(Age*107.f)+.022f*FMath::Sin(Age*261.f);
            const float Break=1.f-.94f*Ease(1.f-FMath::Abs(T-.38f)/.106f);
            const float Amp=Gain*Ease(T/.094f)*Ease((1.f-T)/.47f)*Break*Vary(.34f);
            Ring(At+Age,Hz*Flutter,.123f*Amp,.0017f,P,.00023f);
            Ring(At+Age,2.07f*Hz*Flutter,-.112f*Amp,.0011f,P,.00018f);
            Ring(At+Age,3.81f*Hz,.068f*Amp,.0007f,P,.000093f);
            Age+=Vary(.13f)/(Hz*Flutter);
        }
        Arc(At+.19f*Span,.76f*Span,Pitch*.49f,End*.43f,.316f*Gain,P,P,.38f);
    }

    void Feathers(float At,float Span,float P,float Gain)
    {
        for(float Sideways:{-1.f,1.f})
        {
            const float Edge=P+.31f*Sideways;
            Arc(At,Span,433,99,.79f*Gain,Edge,P,.55f);
            Rub(At,Span,82,775,.46f*Gain,Edge,.43f);
            for(int32 I=0;I<6;++I)
                Rub(At+Span*(.12f+.077f*I)*Vary(),Span*.24f,493,3218,.128f*Gain,Edge,.31f);
        }
    }

    void Scales(float At,float Span,float P,float Gain)
    {
        Rub(At,Span,382,4230,.092f*Gain,P,.42f);
        for(float Age=0;Age<Span*.92f;)
        {
            const float T=Age/Span,Place=P+.29f*(T-.5f)*Side;
            const float Amount=Gain*(1.f-T*.61f)*Vary(.29f);
            Rub(At+Age,.017f,1215,7840,.317f*Amount,Place,.085f);
            Ring(At+Age,1317.f*Vary(.31f),.141f*Amount,.006f,Place);
            Age+=(.055f-.039f*T)*Vary(.18f);
        }
    }

    void Hiss(float At,float Span,float P,float Gain,bool Falling)
    {
        Arc(At,Span,Falling?3370.f:1460.f,Falling?792.f:3510.f,.197f*Gain,P,P+.053f,Falling?.14f:.67f);
        Arc(At,Span,Falling?682.f:271.f,Falling?159.f:752.f,.51f*Gain,P,P,.31f);
        Rub(At,Span,2170,9290,.131f*Gain,P,.39f);
    }

    // The surviving half of the brass mask whistles as air passes the
    // scorched vents. The small lamp answers with a pair of close modes.
    void Mask(float At,float Span,float P,float Gain,bool Falling)
    {
        const float Note=Vary(.046f)*(Falling?1060.f:695.f);
        const float End=Note*(Falling?.42f:1.52f);
        Arc(At,Span,Note,End,.38f*Gain,P,P+.045f,Falling?.13f:.64f);
        Arc(At,Span,Note*2.64f,End*2.25f,.17f*Gain,P+.064f,P,.35f);
        Arc(At,Span,Note*.71f,End*.79f,.013f*Gain,P,P,.46f,false);
        Arc(At,Span,481,289,.25f*Gain,P,P,.28f);
        Rub(At,Span,769,5276,.105f*Gain,P,.33f);
        Scatter(At,.8f*Span,P,.23f*Gain,6,.74f);
    }

    void Lamp(float At,float P,float Gain)
    {
        const float Hz=1304.f*Vary(.026f);
        Ring(At,Hz,.094f*Gain,.081f,P);
        Ring(At,Hz*1.022f,-.059f*Gain,.056f,P);
        Ring(At,Hz*2.27f,.046f*Gain,.028f,P);
        Ring(At,Hz*3.56f,.031f*Gain,.018f,P);
        Ring(At+.023f,Hz*.66f,.066f*Gain,.024f,P+.06f);
        Rub(At,.039f,571,4530,.34f*Gain,P,.055f);
        Scatter(At+.022f,.071f,P,.22f*Gain,4,.78f);
    }

    void Quiver(float At,float Span,float P,float Gain)
    {
        // Shafts knock against each other, then the feathers part.
        for(int32 I=0;I<5;++I)
        {
            const float Tap=At+Span*(.04f+.13f*I)*Vary(.086f);
            const float Level=Gain*(1.f-.13f*I);
            Ring(Tap,736.f*Vary(.26f),.096f*Level,.011f,P);
            Ring(Tap,214.f*Vary(.28f),-.067f*Level,.015f,P);
            Rub(Tap,.036f,312,3294,.18f*Level,P,.08f);
        }
        Arc(At+.18f*Span,.79f*Span,986,3572,.15f*Gain,P,P+Side*.1f,.67f);
    }

    void ArcherBow()
    {
        const float T=C.Duration;
        if(E.Kind=="reload")
        {
            Quiver(.002f,.62f*T,Pan+.09f*Side,.94f);
            Leather(.06f*T,.81f*T,Pan,1.f);
            Click(.85f*T,Pan,.74f);
            Ring(.85f*T,Stock.Pitch*2.f,.112f,.024f,Pan);
        }
        else if(E.Kind=="wind")
        {
            // A partial draw may give only 90 ms of release warning.
            Lamp(.001f,Pan,.46f);
            Arc(.001f,.96f*T,252,526,.29f,Pan,Pan+.07f,.71f);
            Ring(.003f,371*Vary(),.065f,.026f,Pan);
            Mask(.002f,.92f*T,Pan,.64f,false);
        }
        else if(E.Kind=="charge")
        {
            Bow();
            Lamp(.003f,Pan,.68f);
            Mask(.05f*T,.91f*T,Pan,.47f,false);
            // Stick-slip in the grip slows to a stop as the string settles.
            for(float U=.18f;U<.89f;U+=(.013f+.064f*U*U)*Vary(.45f))
            {
                const float Note=Vary(.12f)*(182.f+213.f*U);
                const float Gain=Ease((.90f-U)*5.f)*Vary(.38f);
                Ring(U*T,Note,.088f*Gain,.012f,Pan);
                Ring(U*T,Note*3.17f,.056f*Gain,.006f,Pan);
                Rub(U*T,.028f,413,2290,.14f*Gain,Pan,.069f);
            }
        }
        else
        {
            Bow();
            // Thumb ring releases the string. The whistle dies with the
            // shaft in flight, without implying an impact at the far end.
            Lamp(.002f,Pan,.91f);
            Arc(.012f,.195f,1530,947,.033f,Pan,Pan-Side*.13f,.19f,false);
            Arc(.011f,.191f,2856,915,.52f,Pan,Pan-Side*.11f,.16f);
            Rub(.003f,.063f,419,3460,.47f,Pan,.09f);
        }
    }

    // Short, irregular pulses excite throat and muzzle. The double pulse
    // on alternate breaths gives the large hound a gravelly lower register.
    void Bark(float At,float Span,float P,float Gain,bool Hurt)
    {
        const float Pitch=Vary(.112f)*(Hurt?360.f:Heavy?176.f:223.f);
        bool Odd=false;
        for(float Age=0.f;Age<Span;)
        {
            const float T=Age/Span;
            const float Open=.51f+.57f*Ease(T/.098f)-.66f*Ease((T-.099f)/.62f);
            const float Hz=Pitch*Open*Vary(.12f);
            const float Rasp=.73f+.27f*FMath::Sin(127.f*Age);
            const float Amp=Gain*Ease(T/.046f)*Ease((1.f-T)/.63f)*Vary(.29f)*Rasp;
            const float Jaw=(398.f+333.f*Open)*Vary(.11f);
            Ring(At+Age,Hz,.126f*Amp,.009f,P,.0013f);
            Ring(At+Age,Jaw,.192f*Amp,.0047f,P,.00048f);
            Ring(At+Age,905.f+711.f*Open,-.128f*Amp,.0033f,P,.00032f);
            Ring(At+Age,2614.f*Vary(.19f),.081f*Amp,.0019f,P,.00023f);
            Rub(At+Age,.015f,419,3204,.18f*Amp,P,.17f);
            if(Odd)Ring(At+Age+.002f,298.f*Vary(.23f),.187f*Amp,.007f,P);
            Odd=!Odd;
            Age+=1.f/Hz;
        }
        Arc(At,Span,434,169,.42f*Gain,P,P+.061f,.29f);
        Arc(At,.36f*Span,1388,485,.27f*Gain,P,P,.16f);
        Rub(At,.88f*Span,201,1924,.204f*Gain,P,.17f);
    }

    void Snarl(float At,float Span,float P,float Gain)
    {
        // Pressure builds behind the teeth as the front paws tuck.
        for(float Age=0.f;Age<Span;)
        {
            const float T=Age/Span,Pitch=Vary(.081f)*(78.f+54.f*T);
            const float Level=Gain*Ease(T/.23f)*Ease((1.f-T)/.26f)*Vary(.4f);
            Ring(At+Age,Pitch,.124f*Level,.013f,P,.003f);
            Ring(At+Age,251.f*Vary(.19f),.151f*Level,.008f,P);
            Ring(At+Age,478.f*Vary(.18f),-.108f*Level,.0048f,P);
            Rub(At+Age,.021f,336,2214,.21f*Level,P,.34f);
            Age+=1.f/Pitch;
        }
        Arc(At,Span,286,147,.42f*Gain,P,P,.57f);
    }

    void Tiles(float At,float P,float Gain)
    {
        // The split terracotta shoulder plates are damped by fur.
        for(int32 I=0;I<3;++I)
        {
            const float Tap=At+I*.028f*Vary(.18f);
            const float Hz=574.f*Vary(.23f),G=Gain/(1.f+.55f*I);
            Ring(Tap,Hz,.173f*G,.019f,P);
            Ring(Tap,Hz*2.48f,.112f*G,.013f,P+.037f);
            Ring(Tap,Hz*4.16f,-.084f*G,.011f,P-.053f);
            Rub(Tap,.027f,231,3216,.29f*G,P,.066f);
        }
        // The loose ring on the collar swings on behind the tiles.
        Ring(At+.067f,969.f*Vary(.017f),.049f*Gain,.047f,P);
        Ring(At+.068f,2215.f*Vary(.018f),-.034f*Gain,.033f,P);
    }

    void Pads(float At,float P,float Gain)
    {
        for(float S:{-1.f,1.f})
        {
            const float Tap=At+(S>0?.079f*Vary(.17f):0.f),Place=P+S*.082f;
            Weight(Tap,Place,1.23f,Gain*(S>0?.42f:.63f));
            Click(Tap+.009f,Place,.36f*Gain);
            Click(Tap+.023f,Place,.23f*Gain);
        }
        Tiles(At+.024f,P,.51f*Gain);
    }

    // The Last Crossing. The bell's hum and prime are an octave apart.
    // Split the tierce and nominal across the lip so they beat as it turns.
    void Toll(float At,float P,float Gain,float Decay)
    {
        constexpr float Mode[]={155.4f,311.f,372.f,375.2f,467.4f,626.f,631.3f,837.f,1283.f,1936.f,2841.f,4031.f};
        constexpr float Level[]={.38f,.53f,.41f,.29f,-.38f,.58f,-.41f,.36f,.48f,-.32f,.23f,.12f};
        const float Pitch=Vary(.002f);
        for(int32 I=0;I<12;++I)
        {
            const float Place=P+(I%2?.086f:-.086f);
            const float Damping=Decay/(1.f+FMath::Square(Mode[I]/1821.f));
            const float Start=At+.00021f*(I%3);
            Ring(Start,Pitch*Mode[I],Level[I]*Gain*Vary(.12f),Damping,Place,.00043f);
        }
        Click(At,P,2.83f*Gain);
        Rub(At,.031f,373,3390,1.84f*Gain,P,.061f);
    }

    void Links(float At,float Span,float From,float To,float Gain)
    {
        // Successive links take up the slack, then pull taut together.
        constexpr float Offset[]={0.f,.103f,.319f,.633f,.853f,.988f};
        for(int32 I=0;I<6;++I)
        {
            const float T=Offset[I],P=FMath::Lerp(From,To,T);
            const float Start=At+Span*T,Amp=(.76f+.22f*T)*Gain*Vary(.18f);
            const float Hz=1493.f*Vary(.26f);
            Ring(Start,Hz,.088f*Amp,.03f,P);
            Ring(Start,Hz*2.27f,-.11f*Amp,.024f,P);
            Ring(Start+.005f,Hz*3.391f,.081f*Amp,.013f,P+.038f);
            Rub(Start,.029f,1150,5700,.31f*Amp,P,.084f);
        }
    }

    void Vigil(float At,float Span,float P,float Gain,bool Falling)
    {
        // Air escapes under the veil. Vowel resonances close as his voice
        // thins and the bell takes over the same note.
        const float Pitch=Vary(.025f)*155.5f;
        for(float Age=0.f;Age<Span;)
        {
            const float T=Age/Span,Open=Falling?1.f-Ease(T):Ease(T*1.83f);
            const float Tremor=FMath::Sin(Tau*5.17f*Age);
            const float Hz=Pitch*((Falling?.84f:.963f)+(Falling?.18f:.043f)*Open+.018f*Tremor)*Vary(.031f);
            const float Amp=Gain*Ease(T/(Falling?.053f:.186f))*Ease((1.f-T)/.42f)*Vary(.29f)*(1.f+.165f*Tremor);
            Ring(At+Age,Hz,.028f*Amp,.0073f,P,.0013f);
            Ring(At+Age,374.f+74.f*Open,.048f*Amp,.0051f,P);
            Ring(At+Age,1121.f-146.f*Open,-.028f*Amp,.0039f,P+.063f);
            Age+=1.f/Hz;
        }
        Arc(At,Span,736,491,.27f*Gain,P,P-.077f,.32f);
        Rub(At,Span,446,3280,.212f*Gain,P+.074f,.24f);
        Ring(At,313.f*Vary(.005f),.062f*Gain,.38f*Span,P-.112f,.13f*Span);
    }

    void Stone(float At,float P,float Gain)
    {
        Weight(At,P,1.97f,Gain);
        Ring(At,314.f*Vary(),.12f*Gain,.025f,P);
        Ring(At,943.f*Vary(),-.074f*Gain,.014f,P);
        Rub(At+.009f,.099f,176,1891,.42f*Gain,P,.053f);
        Scatter(At+.012f,.091f,P,.48f*Gain,8,.61f);
    }

    void Mane(float At,float Span,float P,float Spread,float Gain)
    {
        // Plates slide over one another in paired fans. The nearer row
        // opens first and the two rows lock a few milliseconds apart.
        for(int32 I=0;I<7;++I)
        {
            const float T=I/7.f,Start=At+Ease(T)*Span,Offset=Spread*(.19f+.81f*T);
            const float Hz=531.f*Vary(.221f),Amp=Gain*Vary(.29f);
            Ring(Start,Hz,.076f*Amp,.024f,P-Offset);
            Ring(Start+.009f,2.31f*Hz,-.062f*Amp,.038f,P+Offset);
            Rub(Start,.051f,316,2103,.36f*Amp,P-Offset,.137f);
            Click(Start+.012f,P+Offset,.62f*Amp);
        }
    }

    void Roar(float At,float Span,float P,float Gain,bool Falling)
    {
        // Alternate strong and weak pressure pulses for a rough, low
        // subharmonic. The widening jaw changes the resonant chambers.
        const float Pitch=Vary(.086f)*79.f;
        bool Strong=true;
        for(float Age=0.f;Age<Span;)
        {
            const float T=Age/Span,Open=Ease(T/.23f)*Ease((1.f-T)/.68f);
            const float Hz=Pitch*(Falling?1.1f-.44f*T:.84f+.47f*Open)*Vary(.137f);
            const float Amp=Gain*Ease(T/.093f)*Ease((1.f-T)/.43f)*Vary(.27f)*(Strong?1.f:.48f);
            Ring(At+Age,73.f+31.f*Open,.261f*Amp,.019f,P,.0014f);
            Ring(At+Age,(187.f+167.f*Open)*Vary(.035f),.266f*Amp,.0089f,P);
            Ring(At+Age,(487.f+221.f*Open)*Vary(),-.226f*Amp,.0063f,P-.036f);
            Rub(At+Age,.011f,276,1983,.36f*Amp,P+.035f,.21f);
            Age+=(Strong?1.14f:.86f)/Hz;
            Strong=!Strong;
        }
        Arc(At,Span,637,196,.41f*Gain,P-.097f,P+.085f,.28f);
    }

    void Awaken()
    {
        // Leave the hit transient clear. A single event marks the crossing,
        // independent of which attack or spell the creature was preparing.
        if(ActorVoice==EVoice::Keeper)
        {
            Vigil(.048f,.897f,Pan,1.f,false);
            for(int32 I=0;I<6;++I)
            {
                const float At=.091f+.057f*I,Place=Pan+(I%2?1.f:-1.f)*(.09f+.052f*I);
                Click(At,Place,.47f);
                Ring(At,622.f*(I+2)*Vary(.002f),.044f,.114f,Place,.007f);
            }
            Toll(.421f,Pan,.123f,.217f);
        }
        else
        {
            Roar(.036f,.892f,Pan,.93f,false);
            Mane(.073f,.368f,Pan,.327f,1.17f);
            Crystals(.393f,Pan,.25f,.58f,9);
            Ring(.452f,116.6f,.166f,.17f,Pan,.008f);
        }
    }

    void Footfall()
    {
        const float P=Pan+.067f*Noise();
        if(ActorVoice==EVoice::Keeper)
        {
            Sole(.003f,P,1.06f);
            Links(.059f,.097f,P,P+Side*.12f,.47f);
            Rub(.006f,.173f,223,1410,.18f,P,.37f);
            return;
        }
        if(ActorVoice==EVoice::Lion)
        {
            Stone(.002f,P,.93f);
            Stone(.093f,P+.143f,.48f);
            Ring(.038f,579*Vary(),.058f,.036f,P-.071f);
            return;
        }
        if(ActorVoice==EVoice::Hound){Pads(.002f,P,1.f);return;}
        if(ActorVoice==EVoice::Archer)
        {
            Sole(.003f,P,.87f);
            Quiver(.03f,.127f,P-.091f,.72f);
            Lamp(.051f,P,.48f);
            return;
        }
        if(ActorVoice==EVoice::Basilisk)
        {
            Scales(.003f,.196f,P,1.f);
            return;
        }
        if(ActorVoice==EVoice::Gryphon)
        {
            Sole(.002f,P,.73f);
            for(int32 I=0;I<3;++I)Click(.029f+.014f*I*Vary(),P-.084f,.42f);
            Feathers(.017f,.18f,P,.36f);
            return;
        }
        Sole(.004f,P,1.f);
        if(ActorVoice==EVoice::Sentinel)Shell(.018f,P,.74f,.059f);
        else
        {
            Rub(.009f,.14f,161,2100,.26f,P,.19f);
            Bubbles(.011f,.17f,P,.8f,6);
            Harness(.048f,P,.43f,false);
        }
    }

    void Telegraph()
    {
        const float T=C.Duration;
        const bool Spell=E.Kind=="charge"||!E.Spell.IsNone();
        if(Spell&&ActorVoice!=EVoice::Lion)Magic();
        if(ActorVoice==EVoice::Keeper)
        {
            const bool Bash=E.Action=="bash";
            const float Hand=Pan+Side*(Bash?-.196f:.211f);
            if(Spell||Bash)Lamp(.003f,Pan-Side*.124f,.89f);
            if(!Bash)
            {
                Links(.012f*T,.48f*T,Pan,Hand,1.22f);
                Vigil(.026f*T,.91f*T,Pan,Spell?1.19f:Heavy?1.17f:.62f,false);
                Ring(.5f*T,474*Vary(),.076f,.041f,Hand);
                if(Heavy)Ring(.086f*T,155.4f,.117f,.31f*T,Hand,.039f);
            }
            if(!Spell)
            {
                Arc(.46f*T,.54f*T,149,Bash?442.f:788.f,.55f,Hand,Pan,.743f);
                Arc(.69f*T,.31f*T,489,1863,.17f,Hand,Pan,.56f);
            }
            return;
        }
        if(ActorVoice==EVoice::Lion)
        {
            Ring(.004f,332*Vary(),.153f,.036f,Pan);
            Rub(.001f,.407f*T,93,1109,.47f,Pan,.28f);
            if(Spell)
            {
                // Cold air makes the gems chatter as the jaw opens.
                Crystals(.023f*T,Pan,.74f*T,.59f,9);
                Rub(.09f*T,.81f*T,1130,4890,.183f,Pan-.064f,.43f);
                Mane(.36f*T,.59f*T,Pan,.244f,.83f);
                Arc(.25f*T,.62f*T,181,746,.42f,Pan,Pan+.083f,.72f);
                Roar(.818f*T,.182f*T,Pan,1.f,false);
            }
            else
            {
                Mane(.011f*T,.35f*T,Pan,.163f,.74f);
                if(Heavy)Roar(.36f*T,.48f*T,Pan,1.f,false);
                Arc(.487f*T,.513f*T,168,Heavy?509.f:1128.f,.98f,Pan+Side*.237f,Pan,.78f);
            }
            return;
        }
        if(ActorVoice==EVoice::Archer)
        {
            Lamp(.002f,Pan,Spell?1.f:.72f);
            Mask(.012f,.89f*T,Pan,Spell?.92f:.67f,false);
            if(!Spell)Leather(.004f,.63f*T,Pan,.78f);
        }
        else if(ActorVoice==EVoice::Hound)
        {
            Tiles(.002f,Pan,.78f);
            if(Spell)
            {
                // Vents inhale before the fire leaves the open jaw.
                Arc(.001f,.97f*T,126,718,.52f,Pan-.15f,Pan,.8f);
                Arc(.068f*T,.84f*T,711,2579,.22f,Pan+.14f,Pan,.83f);
                Scatter(.11f*T,.73f*T,Pan,.54f,17,.56f);
                Snarl(.03f*T,.77f*T,Pan,.37f);
            }
            else if(Heavy)
            {
                Snarl(.003f,.62f*T,Pan,1.13f);
                Bark(.546f*T,.424f*T,Pan,1.24f,false);
            }
            else Bark(.136f*T,.8f*T,Pan,1.17f,false);
        }
        else if(ActorVoice==EVoice::Ferryman)
        {
            Harness(.003f,Pan,Heavy?.96f:.65f,false);
            Drown(.012f,.83f*T,Pan,Spell?.69f:Heavy?1.05f:.79f,false);
            if(Heavy)Harness(.46f*T,Pan-.09f,.86f,false);
        }
        else if(ActorVoice==EVoice::Sentinel)
        {
            const bool Bash=E.Action=="bash";
            Shell(.002f,Pan,Bash?1.35f:.93f,.26f*T);
            Rub(T*.11f,T*.73f,112,1631,.17f,Pan,.63f);
            if(Heavy||Bash)Shell(.39f*T,Pan+.043f,.81f,.19f*T);
            if(!Bash)Harness(.64f*T,Pan,.66f,true);
        }
        else if(ActorVoice==EVoice::Gryphon)
        {
            Cry(.003f,.68f*T,Pan,Spell?.72f:.93f,false);
            Feathers(.16f*T,T*.53f,Pan,.79f);
            if(Heavy||Spell)Feathers(.55f*T,T*.45f,Pan,1.36f);
        }
        else
        {
            Scales(.002f,.69f*T,Pan,Heavy?1.22f:.94f);
            Hiss(.045f*T,.94f*T,Pan,Spell?.63f:.87f,false);
            if(Heavy)Scales(.48f*T,.38f*T,Pan-.127f,1.f);
        }
        // Stop at the authored contact time. The actual outcome owns
        // clangs and blows, including projectiles that have yet to arrive.
        if(!Spell)
        {
            const float Travel=FMath::Min(T*.61f,Heavy?.296f:.183f);
            const float Hz=Stock.Speed*Vary()*960.f;
            Arc(T-Travel,Travel,176.f,Hz,.61f*Stock.Weight,Pan+Side*.16f,Pan,.83f);
            Arc(T-Travel,Travel,613.f,Hz*2.1f,.15f,Pan+Side*.11f,Pan,.87f);
        }
    }

    void Wound(float At,float Span,float P,float Gain,bool DampShell=false)
    {
        if(TargetVoice==EVoice::Keeper)
        {
            Links(At,.37f*Span,P,P+Side*.087f,.67f*Gain);
            Vigil(At,Span,P,1.19f*Gain,true);
        }
        else if(TargetVoice==EVoice::Lion)
        {
            Mane(At,.61f*Span,P,.151f,.64f*Gain);
            Roar(At,Span,P,.81f*Gain,true);
        }
        else if(TargetVoice==EVoice::Sentinel)
            Shell(At,P,1.54f*Gain,DampShell?(Heavy?.069f:.086f):.164f);
        else if(TargetVoice==EVoice::Ferryman)Drown(At,Span,P,Gain,true);
        else if(TargetVoice==EVoice::Gryphon)Cry(At,Span,P,.78f*Gain,true);
        else if(TargetVoice==EVoice::Archer)
        {
            Lamp(At,P,.88f*Gain);
            Mask(At,Span,P,Gain,true);
        }
        else if(TargetVoice==EVoice::Hound)
        {
            Tiles(At,P,1.22f*Gain);
            Bark(At,Span,P,Gain,true);
        }
        else Hiss(At,Span,P,.91f*Gain,true);
    }

    void Collapse()
    {
        // The kneel and the final impact follow the down pose, which
        // settles over 1.54 s. Leave room for the result signal.
        const float T=C.Duration;
        if(ActorVoice==EVoice::Keeper)
        {
            Vigil(.002f,.856f,Pan,1.34f,true);
            Links(.321f,.268f,Pan,Pan+.137f,.88f);
            Weight(.61f,Pan,1.66f,.83f);
            Lamp(.647f,Pan-.16f,.71f);
            Arc(.614f,.347f,872,283,.27f,Pan,Pan+.169f,.16f);
            Toll(.89f,Pan+.176f,.18f,.159f);
            Links(.908f,.171f,Pan,Pan+.168f,.72f);
            Toll(1.18f,Pan+.201f,.072f,.074f);
            return;
        }
        if(ActorVoice==EVoice::Lion)
        {
            Roar(.004f,.82f,Pan,.96f,true);
            Mane(.237f,.491f,Pan,.213f,.82f);
            Stone(.543f,Pan,1.07f);
            // The locked knees drag left until the shoulder takes the load.
            Arc(.561f,.423f,473,147,.58f,Pan,Pan-.148f,.61f);
            Rub(.593f,.341f,436,2169,.28f,Pan-.093f,.67f);
            Stone(.923f,Pan-.148f,1.53f);
            Mane(.935f,.271f,Pan-.148f,.182f,.94f);
            Stone(1.123f,Pan+.267f,.46f);
            Ring(1.133f,631.f*Vary(),.071f,.082f,Pan+.27f);
            return;
        }
        if(ActorVoice==EVoice::Sentinel)
        {
            Harness(.004f,Pan,.94f,true);
            Shell(.39f*T,Pan,1.14f,.19f);
            Shell(.604f*T,Pan-.14f,1.54f,.26f);
            Harness(.77f*T,Pan+.13f,.77f,true);
        }
        else if(ActorVoice==EVoice::Ferryman)
        {
            Drown(.004f,.57f*T,Pan,1.24f,true);
            Resonance(.61f*T,Pan-.143f,.19f,1.32f);
            Harness(.69f*T,Pan+.092f,1.26f,false);
        }
        else if(ActorVoice==EVoice::Gryphon)
        {
            Cry(.005f,.53f*T,Pan,.98f,true);
            Feathers(.19f*T,.43f*T,Pan,1.14f);
            Feathers(.56f*T,.37f*T,Pan,.73f);
        }
        else if(ActorVoice==EVoice::Archer)
        {
            Mask(.004f,.61f*T,Pan,1.14f,true);
            Quiver(.404f*T,.47f*T,Pan-.094f,1.17f);
            Lamp(.619f*T,Pan+.087f,1.22f);
            Lamp(.762f*T,Pan+.121f,.47f);
        }
        else if(ActorVoice==EVoice::Hound)
        {
            Bark(.003f,.43f*T,Pan,.96f,true);
            Arc(.16f*T,.71f*T,571,108,.57f,Pan,Pan+.082f,.31f);
            Tiles(.399f*T,Pan,.9f);
            Tiles(.616f*T,Pan+.09f,1.16f);
            Scatter(.619f*T,.31f*T,Pan,.41f,14,.72f);
        }
        else
        {
            Hiss(.005f,.72f*T,Pan,1.14f,true);
            Scales(.39f*T,.52f*T,Pan,1.f);
        }
        Weight(.402f*T,Pan,1.28f,.83f);
        Weight(.618f*T,Pan+.059f,1.81f,1.12f);
    }

    // Load the hilt near the shoulder. Sleeve and forearm move first,
    // followed by the tip. All landmarks use the accepted draw clock.
    void VaultDraw()
    {
        const bool Point=Stock.Shape==EFamily::Spear,Edge=Stock.Shape==EFamily::Edge;
        const bool Reverse=E.Resource=="vault_reverse",End=E.Resource=="vault_finish";
        const bool Pole=Stock.Shape==EFamily::Shaft,Mace=Stock.Shape==EFamily::Mace;
        const bool Drop=Heavy||End;
        const float Span=C.Duration-VaultOverlap,Dir=Reverse?-1.f:1.f;
        const float Reach=Point?.087f:Drop?.49f:.58f;
        const float From=Pan+Dir*Reach,To=Pan-Dir*Reach*.32f;
        const float At=Span*(Point?.23f:Drop?.278f:.161f);
        const float Air=Span-At+FMath::Min(.048f,Span*.19f);
        const float Crest=(Span*(Point?.854f:Heavy?.856f:Reverse?.942f:.808f)-At)/Air;
        const float Speed=Stock.Speed*Vary(.088f)*(Heavy?.81f:End?1.1f:Reverse?1.06f:1.f);
        const float Lift=FMath::Min(.194f,Span*.59f);
        Leather(.001f,Lift,From,Point||Pole?1.83f:1.46f);
        if(Edge)Ring(.071f*Span,Stock.Pitch*1.86f*Vary(),.036f,.019f,From,.004f);
        else Ring(.146f*Span,Stock.Pitch*.66f*Vary(),.067f,.014f,From,.0024f);
        for(int32 I=0;I<5;++I)
        {
            const float T=(.041f+.066f*I+.027f*Noise())*Span;
            Rub(T,.019f*Vary(.41f),372,1360*Vary(.27f),.22f*Vary(.41f),From,.19f);
        }
        if(Drop)
        {
            Rub(.012f,Span*.62f,108,835,.317f,From,.34f);
            Arc(.01f,Span*.41f,268,637,.324f,Pan,From,.63f);
        }

        // Pressure crosses the body just ahead of the rising edge. A spear
        // drives forward while the broad head of a mace pulls a low wake.
        Arc(At*.52f,Air+At*.48f,298*Speed,108*Speed,Point?.78f:1.45f,From,To,Crest);
        Rub(At*.64f,Air+At*.36f,52,337*Speed,Point?.92f:1.66f,Pan,Crest*.95f);
        Arc(At,Air,608*Speed,163*Speed,Point?.39f:.68f,From,To,Crest);
        if(Edge)
        {
            Arc(At,Air,1830*Speed,697*Speed,.229f,From,To,Crest);
            Arc(At,Air,882*Speed,3681*Speed,End?.186f:.149f,From,To,Crest+.046f);
            Rub(At+Air*.35f,Air*.65f,1189,6360,.109f,To,.43f);
            if(E.Weapon=="longsword")Arc(At,Air,357,83,1.23f,From,To,Crest*.85f);
        }
        else if(Point||Pole)
        {
            const float Grip=At+Air*Crest*.38f;
            Arc(Grip,Span-Grip,Point?3270:1400,592,Point?.23f:.29f,From,To,.43f);
            Rub(Grip,.76f*Air,374,1867,.283f,To,.339f);
            if(Pole)Arc(At+Air*.17f,Air*.83f,862,266,.535f,From,To,.58f);
        }
        else
        {
            Arc(At,Air,388*Speed,106*Speed,Mace?2.03f:1.63f,From,To,Crest*.88f);
            Arc(At,Air,1250,346,Mace?.192f:.346f,From,To,Crest);
            if(!Mace)Rub(At+Air*.25f,Air*.73f,512,2490,.19f,To,.51f);
        }
        // Carry the low-speed cloth and a little of the wake into the
        // actual contact tick. The bus releases this sound on interruption.
        Arc(At+Air*.34f,Air*.66f+.04f,708*Speed,247,.28f,Pan,To,.36f);
        Leather(At+Air*.32f,Air*.62f,To,.846f);
        if(End)C.Peak*=1.119f;
        else if(Reverse)C.Peak*=Point?.94f:.84f;
    }

    // A diagonal roll across stone. Keep the heel, shoulder, cloth and
    // receiving sole in the same voice through the change of support.
    void VaultRoll()
    {
        const float T=C.Duration-RollTail;
        const bool Mail=E.Material=="mail",Plate=E.Material=="plate";
        const bool Bow=Stock.Shape==EFamily::Bow,Shield=!E.Shield.IsNone();
        const float Load=(Plate?1.21f:Mail?1.08f:.92f)*FMath::Sqrt(Stock.Weight);
        const float Pitch=Vary(.085f)/FMath::Sqrt(Load);
        const float From=-Pan*.76f,Across=.079f-.23f*Pan,To=Pan*.77f;
        const float Shoulder=.35f*T,Back=.49f*T,Hip=.63f*T,Foot=.75f*T;
        Leather(.003f,.227f*T,From,1.04f);
        Rub(.034f*T,.245f*T,99,627,E.Type=="recover"?.31f:.197f,From,.58f);
        Sole(.153f*T,From,.69f);
        Rub(.166f*T,T*.139f,323,1910,.225f,From,.49f);
        Arc(.203f*T,.312f*T,865,216,.341f,From,Across,.369f);
        Rub(.296f*T,.036f,335,2800,.241f,Across,.197f);

        Ring(Shoulder,81.f*Pitch,.254f,.027f,Across,.004f);
        Ring(Shoulder+.006f,157.f*Pitch,-.108f,.023f,Across,.004f);
        Rub(Shoulder,.113f,58,434,1.15f*Load,Across,.079f);
        Rub(Shoulder,.041f,201,1460,.285f,Across,.132f);
        Leather(Shoulder-.015f,.34f*T,Across,1.36f);
        // Coarse folds scrape in succession as the back crosses. A case
        // or a board knocks softly against the strap on the far hip.
        Arc(Shoulder+.035f,.241f*T,1374.f,511.f,.148f,Across,To,.43f);
        Rub(Back-.052f,.16f,62,286,.413f*Load,Pan*.08f,.41f);
        for(int32 I=0;I<10;++I)
        {
            const float U=(I+.82f*Rand())*.1f,At=Shoulder+(Hip-Shoulder)*U;
            const float P=Across*(1.f-U)+To*U;
            Rub(At,.027f*Vary(.43f),357,1790*Vary(.237f),.213f*Vary(.38f),P,.158f);
            if((Mail||Plate)&&I%2==1)
            {
                Ring(At,(Mail?2108.f:779.f)*Vary(.21f),.066f,.013f,P,.0011f);
                Ring(At+.002f,(Mail?3971.f:1521.f)*Vary(.18f),.039f,.011f,P);
            }
        }
        if(Shield||Bow)
        {
            Ring(Hip-.022f,(Bow?491.f:244.f)*Vary(),.107f,.014f,To);
            Ring(Hip-.019f,(Bow?997.f:521.f)*Vary(),-.072f,.009f,To);
            Rub(Hip-.018f,.039f,175,1330,.427f,To,.19f);
            if(Bow)Scatter(Hip-.009f,.051f,To,.429f,6,.52f);
        }
        Rub(Hip,.087f,71,448,.59f*Load,To,.096f);
        Sole(Foot,To,1.02f);
        Ring(.84f*T,161*Pitch,-.091f,.021f,To,.004f);
        Rub(.817f*T,.103f,63,463,.69f,To,.128f);
        Leather(.862f*T,.118f,To,1.06f);
        VaultRoom();
    }

    // Carry the stopped weapon into the arm. The edge has already struck
    // before the load reaches the body. Leave room for the target voice.
    void VaultBrace()
    {
        const bool End=E.Resource=="vault_finish",Point=Stock.Shape==EFamily::Spear;
        const float Lift=VaultRelease(E),Scale=FMath::Sqrt(Stock.Weight);
        const float Mass=(Heavy?1.29f:End?1.128f:.96f)*(Point?.81f:Scale);
        const bool Reverse=E.Resource=="vault_reverse";
        const float At=(Heavy?.014f:.009f)*Scale;
        const float Sideways=(Point?.065f:.347f)*(Reverse?1.f:-1.f);
        const float Away=Pan*.67f+Sideways;
        const float Hz=(Heavy?82.f:103.f)*Vary(.097f)/Scale;
        Ring(At,Hz,.262f*Mass,.027f*Scale,Pan,.007f);
        Ring(At+.009f,Hz*1.376f,-.143f*Mass,.021f,Away,.004f);
        Rub(At,.173f*Scale,47,228,1.296f*Mass,Pan,.229f);
        Arc(.008f,Lift+.051f,347,113,.668f*Mass,Pan,Away,.229f);
        if(Reverse&&!Point)
        {
            Arc(.005f,Lift,892,266,.53f,Pan,Away,.36f);
            Rub(.013f,.93f*Lift,153,1480,.273f,Away,.327f);
        }
        Leather(.32f*Lift,Lift*.862f,Away,1.13f*Mass);
    }

    // A single release after the catch. An unopposed swing carries on
    // further, without a knock, a victim or a false confirmation cue.
    void VaultReturn(bool Free)
    {
        const bool Point=Stock.Shape==EFamily::Spear;
        const float Dir=E.Resource=="vault_reverse"?-1.f:1.f;
        const float Start=Free?0.f:Heavy?.023f:.014f;
        const bool Player=E.Actor==0;
        const float Span=(Player?VaultRelease(E)+.043f:Heavy?.202f:.151f)*Vary(.119f);
        const float Pull=(Point?.09f:Free?.52f:Player?.346f:.26f)*Dir;
        const float From=Pan*.65f,To=From-Pull;
        Arc(Start,Span,706,172,Free?.721f:.389f,From,To,Free?.19f:.29f);
        Rub(Start,.86f*Span,57,521,Free?.84f:.536f,To,.27f);
        Leather(Start+Span*.43f,Span*.72f,To,Free?1.21f:1.08f);
        if(!Free&&E.Kind=="impact")
        {
            const float Lift=Start+Span*.44f;
            if(Stock.Shape==EFamily::Edge)
            {
                Arc(Lift,.103f,2139,1360,.139f,From,To,.278f);
                Ring(Lift,Stock.Pitch*2.88f*Vary(),.043f,.051f,To,.009f);
            }
            else if(Stock.Shape==EFamily::Axe||Stock.Shape==EFamily::Mace)
            {
                Rub(Lift,.091f,99,734,.624f,To,.11f);
                Ring(Lift,193*Vary(.24f),.104f,.023f,To,.0021f);
            }
        }
        if(Free)C.Peak*=.61f;
    }

    // Cloth takes the load after the initial edge. A short low impulse
    // and a rougher reflection mark the hand reaching full extension.
    void VaultLoad(bool Metal)
    {
        const bool Finish=E.Resource=="vault_finish";
        const float Scale=FMath::Sqrt(Stock.Weight)*(Heavy?1.19f:1.f);
        const float Main=(Heavy?.014f:.007f)*Vary(.16f);
        const float Mass=(Heavy?1.24f:Finish?1.13f:.92f)*Vary(.064f);
        const float Hz=Vary(.135f)*(Metal?117.f:91.f)/Scale;
        Ring(Main,Hz,.217f*Mass,.029f*Scale,Pan,.0051f);
        Ring(Main+.004f,Hz*1.47f,-.132f*Mass,.016f*Scale,Pan,.0031f);
        Rub(Main,.146f*Scale,47,371,.872f*Mass,Pan,.156f);
        Rub(.002f,.038f,239,Metal?3720:1840,.251f*Mass,Pan,.092f);
        if(E.Kind=="impact")
        {
            const float Contact=Main+.009f*Vary(.36f);
            if(Stock.Shape==EFamily::Edge)
            {
                const float Rake=(Heavy?.11f:.061f)*Vary(.213f);
                const float Tip=Pan+(E.Resource=="vault_reverse"?.235f:-.235f);
                Arc(.002f,Rake,Metal?3503:2920,803,.213f,Pan,Tip,.16f);
                Rub(Contact,Rake,643,Metal?6582:3320,.174f,Tip,.23f);
                if(!Metal)Scatter(Contact,Rake*.86f,Tip,.653f,6,.466f);
                if(E.Weapon=="longsword")
                {
                    Ring(.006f,292*Vary(),.147f,.019f,Pan);
                    Rub(.017f,.079f,92,757,.451f,Tip,.114f);
                }
            }
            else if(Stock.Shape==EFamily::Axe)
            {
                Rub(.004f,.042f,334,1920,.403f,Pan,.11f);
                Scatter(Contact,.043f,Pan,.637f,7,.49f);
            }
            else if(Stock.Shape==EFamily::Spear)
            {
                Rub(.002f,.019f,1458,9750,.491f,Pan,.11f);
                Rub(Contact,.087f,350,1982,.332f,Pan,.159f);
                Rub(Contact+.067f,.065f,909,5643,.178f,Pan,.19f);
            }
            else if(Stock.Shape==EFamily::Mace)
            {
                Ring(.006f,76*Vary(),.304f,.028f,Pan,.0031f);
                Rub(.006f,.077f,92,574,.933f,Pan,.147f);
            }
            else
            {
                Ring(.003f,449*Vary(),.209f,.02f,Pan);
                Ring(.005f,1197*Vary(),.147f,.014f,Pan);
                Scatter(Contact,.042f,Pan,.772f,6,.408f);
            }
        }
        if(E.Critical)
        {
            Rub(.007f,.034f,1380,7510,.371f,Pan,.11f);
            Scatter(.018f,.084f,Pan,.826f,7,1.08f);
            Ring(.016f,2103*Vary(),.089f,.041f,Pan);
        }
        if(!E.Spell.IsNone())
        {
            if(E.Spell=="frost")
            {
                Crystals(.021f,Pan,.109f,.658f,5);
                Scatter(.012f,.097f,Pan,.697f,8,1.16f);
            }
            else
            {
                Scatter(.016f,.146f,Pan,1.024f,15,.83f);
                Rub(.021f,.193f,219,1410,.378f,Pan,.149f);
            }
        }
    }

    // Four unequal paths between the stone piers. An orthogonal
    // reflection mixes them on each return, with more loss in the
    // longer paths and in the top end. The tail stays in this voice.
    void VaultRoom()
    {
        constexpr int32 A=631,B=821,D=997,J=1249;
        TArray<float> Storage;
        Storage.SetNumZeroed(A+B+D+J);
        float* Path=Storage.GetData();
        const bool Bell=ActorVoice==EVoice::Keeper||TargetVoice==EVoice::Keeper;
        const float Gain=Bell?.182f:.237f;
        const bool Iron=Heavy&&E.Actor==0&&E.Kind=="impact"&&(E.Material=="plate"||E.Material=="mail");
        float WarmL=0.f,WarmR=0.f,LowL=0.f,LowR=0.f;
        const float RateIn=1.f/Frame((Heavy?.017f:.011f)*Vary(.164f));
        const float RateOut=1.f/Frame(Heavy?.157f:.119f);
        float W=0.f,X=0.f,Y=0.f,Z=0.f;
        int32 I0=0,I1=A,I2=A+B,I3=A+B+D;
        for(int32 I=0;I<Left.Num();++I)
        {
            // Hard treble reaches the listener first. Pressure builds
            // more slowly as load transfers into the arm and clothing.
            WarmL+=.268f*(Left[I]-WarmL);WarmR+=.268f*(Right[I]-WarmR);
            const float Onset=1.f-Ease(I*RateIn);
            const float Pressure=(Iron?.367f:.29f)*Onset;
            const float Lift=.927f+.164f*Ease(I*RateOut)+(Iron?.126f*Onset:0.f);
            Left[I]=Lift*(Left[I]-Pressure*WarmL);
            Right[I]=Lift*(Right[I]-Pressure*WarmR);
            // Keep very low movement out of the reflected field.
            LowL+=.021f*(Left[I]-LowL);LowR+=.021f*(Right[I]-LowR);
            const float P=Left[I]-LowL,Q=Right[I]-LowR;
            W+=.546f*(Path[I0]-W);X+=.514f*(Path[I1]-X);
            Y+=.507f*(Path[I2]-Y);Z+=.493f*(Path[I3]-Z);
            const float Sum=.5f*(W+X+Y+Z);
            Path[I0]=P+.855f*(Sum-W);
            Path[I1]=Q+.819f*(Sum-X);
            Path[I2]=-.91f*Q+.779f*(Sum-Y);
            Path[I3]=.87f*P+.734f*(Sum-Z);
            Left[I]+=Gain*(.26f*W+.83f*X-.57f*Y+.34f*Z);
            Right[I]+=Gain*(.77f*W-.32f*X+.43f*Y+.64f*Z);
            if(++I0==A)I0=0;
            if(++I1==A+B)I1=A;
            if(++I2==A+B+D)I2=A+B;
            if(++I3==A+B+D+J)I3=A+B+D;
        }
    }

    // Iron boss, boards and the hand behind them stop the weapon in
    // sequence. Reserve the two bright partials for an actual parry.
    void VaultGuard()
    {
        const bool Metal=E.Shield=="buckler",Kite=E.Shield=="kite";
        const bool Bare=E.Shield.IsNone(),Clear=E.Kind=="parry";
        const bool Haft=E.Resource=="vault_haft";
        const float Base=(Metal?272.f:Kite?122.f:Haft?369.f:Bare?491.f:191.f)*Vary(.057f);
        const float Pitch=(Metal?963.f:Kite?466.f:Haft?789.f:Bare?1334.f:704.f)*Vary(.068f);
        const float Away=Pan*.73f+Side*.23f;
        C.Peak*=Metal?.746f:Kite?.772f:.819f;
        VaultLoad(true);
        if(ActorVoice==EVoice::Keeper)
        {
            Toll(.004f,Pan,.181f,Clear?.236f:.183f);
            Links(.021f,.136f,Pan,Away,.617f);
        }
        if(ActorVoice==EVoice::Hound)
        {
            Tiles(.009f,Pan,.636f);
            Rub(.004f,.067f,243,2240,.517f,Pan,.071f);
        }
        if(ActorVoice==EVoice::Sentinel)Shell(.009f,Away,.47f,.041f);
        if(ActorVoice==EVoice::Ferryman)Leather(.013f,.089f,Away,1.42f);
        Rub(.001f,.015f,715,Haft?4300:8370,Metal||Bare?.437f:.298f,Pan,.073f);
        Ring(.002f,Base,Kite?.312f:.247f,Metal?.032f:.024f,Pan);
        Ring(.002f,Base*1.71f,-.159f,.016f,Pan);
        Ring(.002f,Pitch,Metal?.239f:.162f,Metal?.081f:.027f,Pan);
        Ring(.003f,Pitch*1.036f,-.096f,Metal?.062f:.022f,Away);
        Ring(.003f,Pitch*2.33f,.128f,.024f,Pan);
        if(Metal)
        {
            // A light cup of iron rings at the rim and chokes in the hand.
            Ring(.005f,Pitch*1.59f,.15f,.049f,Away);
            Scatter(.007f,.047f,Pan,.431f,5,1.08f);
        }
        else if(Bare)
        {
            // The crossing of two edges slides. A wooden haft catches
            // with a second, lower knock and is drawn straight back.
            if(Haft)
            {
                Ring(.017f,223*Vary(),.28f,.019f,Away);
                Rub(.015f,.071f,154,1534,.586f,Away,.064f);
                Scatter(.018f,.044f,Pan,.62f,5,.44f);
            }
            else Arc(.002f,.127f,3620,907,.302f,Pan,Away,.259f);
        }
        else
        {
            Rub(.009f,.051f,180,Kite?1036:1671,.72f,Pan,.065f);
            Scatter(.01f,.057f,Pan,.731f,6,Kite?.433f:.59f);
            // Larger boards answer through their straps. The small round
            // shield returns more of the blow through its metal boss.
            if(Kite)Leather(.038f,.134f,Away,1.89f);
            else Ring(.013f,Pitch*1.21f,.141f,.042f,Away);
        }
        if(Clear)
        {
            Arc(.007f,.113f,1460,3902,.241f,Pan,Away,.37f);
            Ring(.012f,1803,.116f,.109f,Away);
            Ring(.015f,2701,.087f,.083f,Pan);
            Scatter(.012f,.097f,Away,.64f,8);
        }
        else if(E.Kind=="break")
        {
            Scatter(.014f,.141f,Away,1.12f,15,Metal?.97f:.685f);
            Rub(.071f,.107f,85,1840,.674f,Away,.063f);
            Ring(.075f,115*Vary(),.264f,.024f,Away);
            if(TargetVoice!=EVoice::Person)Wound(.097f,.313f,Away,.78f,true);
            else Breath(.09f,.273f,Away,E.Target,.47f,true);
        }
        else Arc(.012f,.075f,1895,529,Kite||Haft?.141f:.237f,Pan,Away,.18f);
        Leather(.017f,.087f,Away,1.3f);
        VaultReturn(false);
    }

    // Player melee contacts. A single voice carries the first edge,
    // resistance and short wall returns. Strike still owns the victim.
    void HandStrike(bool Plate,bool Hard)
    {
        const bool Edge=Stock.Shape==EFamily::Edge,Point=Stock.Shape==EFamily::Spear;
        const bool Chop=Stock.Shape==EFamily::Axe,Blunt=Stock.Shape==EFamily::Mace;
        const float Load=FMath::Sqrt(Stock.Weight)*(Heavy?1.23f:1.f);
        const float Stop=(Heavy?.0132f:.0048f)*Vary(.18f);
        const float Back=Pan+(Chop?-.123f:.102f);
        const float Body=(Blunt?98.f:Point?194.f:Chop?142.f:170.f)*Vary(.092f)/Load;
        const bool Hide=E.Material=="leather";
        C.Peak*=.872f;
        // Pressure against padding. The heavier weapon stays in contact
        // longer while the first iron tick remains at the hit marker.
        Rub(.0012f,.007f,853,Hard?8730:4410,Hard?.442f:.185f,Pan,.095f);
        Rub(.002f,.024f,255,Blunt?1100:2450,.396f,Pan,.069f);
        Ring(Stop,Body,.184f,.018f*Load,Pan,.0026f);
        Ring(Stop+.001f,Body*1.83f,-.117f,.009f*Load,Back);
        Rub(Stop,.051f*Load,64,731/Load,.797f,Pan,.065f);
        Rub(Stop+.002f,.095f*Load,36,284,.889f,Back,.12f);

        if(Edge)
        {
            // A glancing edge scrapes sideways and lifts off the surface.
            const float Hz=Stock.Pitch*Vary(.062f);
            const float Span=(Heavy?.136f:.073f)*Vary(.13f);
            const float Lift=Pan-(Heavy?.33f:.21f);
            Arc(.001f,Span,Hard?3230:2050,781,.178f,Pan,Lift,.112f);
            Rub(.003f,Span,769,Hard?5890:3910,.159f,Back,.24f);
            for(int32 I=0;I<5;++I)
            {
                constexpr float Mode[]={1.22f,1.286f,2.76f,4.91f,7.12f};
                const float Amp=(Hard?.106f:.052f)*Vary(.23f)/(1.f+.15f*I);
                Ring(.0025f,Hz*Mode[I],I%2?-Amp:Amp,(Hard?.052f:.019f)/(1.f+.18f*I),Pan);
            }
            if(Hard)Arc(.021f,Span,1289,3990,.137f,Pan,Lift,.57f);
        }
        else if(Point)
        {
            // A pin of iron, the shaft flex and cloth sliding back.
            Rub(.001f,.017f,1810,7310,.439f,Pan,.092f);
            Ring(.002f,1633*Vary(),Hard?.123f:.061f,.015f,Pan);
            Ring(.008f,389*Vary(),-.112f,.023f,Back);
            const float Pull=(Heavy?.124f:.073f)*Vary(.14f);
            Arc(Pull,.072f,841,2470,.138f,Back,Pan-.11f,.34f);
            Leather(Pull,.081f,Back,1.29f);
        }
        else if(Chop)
        {
            // A wedge bites, arrests and pulls the haft after it.
            Rub(.002f,.032f,1130,4690,.323f,Pan,.11f);
            Ring(.003f,768*Vary(),.137f,Hard?.03f:.013f,Pan);
            const float Halt=Stop+(Heavy?.038f:.017f)*Vary();
            Ring(Halt,323*Vary(),.134f,.014f,Back);
            Rub(Halt,.042f,117,2950,.531f,Back,.036f);
            Scatter(Halt,.051f,Back,.777f,Heavy?7:4,.51f);
        }
        else if(Stock.Shape==EFamily::Shaft)
        {
            // A wrapped shaft flexes against its lower grip.
            Ring(.002f,391*Vary(),.198f,.015f,Pan);
            Ring(.004f,825*Vary(),-.164f,.013f,Pan);
            Rub(.002f,.039f,459,2230,.411f,Pan,.059f);
            Leather(Stop+.017f,.094f,Back,1.61f);
        }
        else
        {
            // The mace first compresses the coat and then seats the head.
            Ring(.004f,361*Vary(),.163f,.024f,Pan);
            Ring(.004f,1284*Vary(),-.103f,.017f,Pan);
            Rub(.002f,.047f,73,1981,.486f,Pan,.05f);
            Rub(Stop+.016f,.098f*Load,38,475,.894f,Back,.113f);
            Ring(Stop+.012f,117*Vary(),.127f,.018f,Back);
            if(Heavy)Ring(.027f,678*Vary(),Hard?.123f:.048f,.022f,Back);
        }

        if(Hard)
        {
            // Stiff plates answer together. Loose links take up the slack.
            Ring(.003f,(Plate?483:1131)*Vary(.114f),.141f,Plate?.039f:.012f,Pan);
            Ring(.005f,(Plate?1395:2120)*Vary(.131f),-.112f,.015f,Back);
        }
        else
        {
            Ring(Stop+.004f,486*Vary(.16f),.103f,.006f,Back);
            Leather(Stop,Hide?.11f:.089f,Back,Hide?.93f:.64f);
        }
        // The teeth of an edge catch rings or seams in quick succession.
        // On a softer target, hear a duller fracture beneath the cloth.
        const int32 N=(Hard?(Plate?6:10):4)+(Heavy?2:0);
        const float Span=(Hard?(Plate?.063f:.139f):Hide?.086f:.048f)*Load;
        for(int32 I=0;I<N;++I)
        {
            const float T=(I+.42f*Rand())/N;
            const float At=Stop+Span*T*T,P=Back-.243f*T;
            const float Hz=(Hard?(Plate?1760.f:2670.f):Hide?804.f:593.f)*Vary(.38f);
            const float Gain=Vary(.29f)*(1.f-.62f*T)*(Hard?.92f:Hide?.77f:.66f);
            Ring(At,Hz,.094f*Gain,Hard?.021f:.0038f,P,.00024f);
            Rub(At,.009f*Vary(.33f),Hz*.38f,Hz*2.93f,.25f*Gain,P,.069f);
        }
        if(Heavy)Rub(.028f,.125f,81,723,.418f,Pan,.126f);

        if(VaultBeat(E.Resource))return; // VaultRoom also carries the release and victim.
        const int32 A=Frame(.0263f),B=Frame(.0377f),End=FMath::Min(Frame(.31f),Left.Num());
        float L=0.f,R=0.f;
        for(int32 I=A;I<End;++I)
        {
            L+=.38f*(Right[I-A]+(I>=B?.46f*Left[I-B]:0.f)-L);
            R+=.41f*((I>=B?Left[I-B]:0.f)-.41f*Right[I-A]-R);
            Left[I]+=.191f*L;
            Right[I]+=.196f*R;
        }
    }

    void VaultImpact()
    {
        const bool Plate=E.Material=="plate",Metal=Plate||E.Material=="mail";
        HandStrike(Plate,Metal);
        C.Peak*=.947f;
        VaultLoad(Metal);
        VaultReturn(false);
        const float Time=(Heavy?.046f:.031f)*Vary(.32f);
        const float Span=(Heavy?.296f:.203f)*Vary(.17f);
        if(TargetVoice!=EVoice::Person)Wound(Time,Span,Pan,Heavy?.91f:.68f,true);
        else Breath(Time,Span,Pan,E.Target,Metal?.29f:.49f,true);
        // Friction drops to separate contacts as the edge comes
        // free. The last small movements belong to the victim.
        const float Slip=(Heavy?.168f:.117f)*Vary(.19f);
        for(int32 I=0;I<6;++I)
        {
            const float T=(I+.83f*Rand())/6.f;
            const float Place=Pan+.216f*Noise();
            const float At=.053f+Slip*T;
            const float Hz=(Metal?1721.f:514.f)*Vary(.43f);
            const float Dust=(1.f-.68f*T)*Vary(.317f);
            Rub(At,.027f*Vary(.42f),Hz*.47f,Hz*2.46f,.161f*Dust,Place,.12f);
            Ring(At,Hz,.046f*Dust,Metal?.031f:.007f,Place,.0015f);
        }
        VaultBrace();
        VaultRoom();
    }

    void Strike()
    {
        const bool Arrow=IsArrow();
        const bool Plate=E.Material=="plate",Hard=Plate||E.Material=="mail";
        const bool Ground=E.Material=="stone"||E.Material=="wood";
        const float Mass=(Heavy||E.Critical)?Stock.Weight*1.28f:Stock.Weight;
        const bool Hand=E.Actor==0&&E.Creature.IsNone()&&E.Spell.IsNone()&&!Ground&&
            (E.Action=="light"||E.Action=="heavy")&&
            (E.Weapon=="sword"||E.Weapon=="longsword"||E.Weapon=="axe"||E.Weapon=="spear"||E.Weapon=="mace");
        if(Hand)HandStrike(Plate,Hard);
        else Weight(.002f,Pan,Mass,Arrow?.7f:1.f);
        if(Hard&&!Hand)
        {
            const float Note=Vary(.037f)*(Plate?412.f:792.f);
            constexpr float Ratios[]={1.f,1.39f,2.71f,3.89f,5.46f,8.4f};
            for(int32 I=0;I<(Plate?6:4);++I)
                Ring(.003f,Note*Ratios[I],.128f*Vary(.27f)/(1+I*.14f),
                    (Plate?.064f:.026f)/(1+I*.12f),Pan,.00044f);
            Scatter(.007f,Plate?.072f:.172f,Pan,Plate?.49f:.73f,Plate?8:19);
        }
        if(Ground)
        {
            Scatter(.008f,.175f,Pan,.76f,11,E.Material=="stone"?1.13f:.48f);
            Ring(.002f,E.Material=="stone"?1068.f:346.f,.196f,.03f,Pan);
        }
        else if(TargetVoice!=EVoice::Person)
            Wound(.017f,Heavy||E.Critical?.38f:.241f,Pan,Heavy?.98f:.76f,Hand);
        else
        {
            Breath(.026f,E.Critical||Heavy?.34f:.22f,Pan,E.Target,Hard?.33f:.53f,true);
            Leather(.008f,.125f,Pan,E.Material=="cloth"?1.43f:.72f);
        }
        if(!E.Spell.IsNone())Magic(true);
        else if(Arrow)
        {
            // The lodged shaft flexes after the point has come to rest.
            Click(.002f,Pan,.9f);
            Ring(.005f,658*Vary(),.171f,.034f,Pan);
            Arc(.006f,.194f,239,170,.087f,Pan,Pan+.05f,.061f,false);
            Rub(.005f,.034f,1260,6100,.278f,Pan);
        }
        else if(!Hand)
        {
            Resonance(.003f,Pan,Hard||Ground?.137f:.076f,Hard||Ground?.84f:.28f);
            if(Stock.Shape==EFamily::Edge||Stock.Shape==EFamily::Spear||Stock.Shape==EFamily::Axe)
            {
                Click(.002f,Pan,.73f);
                Rub(.004f,Stock.Shape==EFamily::Edge?.097f:.059f,490,5800,.28f,Pan-.07f,.044f);
            }
            else Ring(.006f,123*Vary(),.162f,.039f,Pan);
        }
        if(E.Critical)
        {
            Ring(.022f,1398,.097f,.077f,Pan-.128f);
            Ring(.03f,2095,.083f,.063f,Pan+.128f);
            Scatter(.021f,.079f,Pan,.71f,5);
        }
    }

    void Shield(bool Clear)
    {
        const bool Metal=E.Shield=="buckler",Kite=E.Shield=="kite";
        const float Pitch=Vary(.042f),Base=Pitch*(Metal?243.f:Kite?114.f:162.f);
        const float Rim=Pitch*(Metal?936.f:Kite?426.f:581.f);
        const float Q=Clear||Metal?1.35f:.75f;
        const float Decay=Metal?.109f:Kite?.063f:.075f;
        Weight(.002f,Pan,Metal?.82f:Kite?1.2f:1.f,Metal?.51f:.89f);
        constexpr float Wood[]={1,1.54f,2.16f,3.14f},Iron[]={1,1.016f,2.462f,4.13f};
        constexpr float Tap[]={.19f,-.12f,.084f,.058f},Ting[]={.145f,-.057f,.126f,.068f};
        for(int32 I=0;I<4;++I)
        {
            Ring(.002f,Base*Wood[I],Tap[I],.058f/FMath::Sqrt(Wood[I]),Pan,.00087f);
            Ring(.002f,Rim*Iron[I],Ting[I]*Q,Decay*Q/FMath::Sqrt(Iron[I]),Pan,.00039f);
        }
        Scatter(.016f,.103f,Pan,Metal?.42f:.31f,7,Metal?1.f:.68f);
        Leather(.014f,.117f,Pan,.93f);
    }

    void Guard()
    {
        const bool Clear=E.Kind=="parry",Crack=E.Kind=="break";
        const float Other=Pan-Side*.105f;
        Click(.002f,Pan,1.03f);
        if(TargetVoice==EVoice::Keeper)
        {
            Lamp(.003f,Pan,1.48f);
            Weight(.005f,Pan,1.12f,.76f);
        }
        else if(TargetVoice==EVoice::Lion)
        {
            Stone(.003f,Pan,.74f);
            Mane(.015f,.139f,Pan,.172f,.93f);
        }
        else if(!E.Shield.IsNone())Shield(Clear);
        else
        {
            if(ActorVoice!=EVoice::Keeper&&ActorVoice!=EVoice::Lion)
                Resonance(.002f,Pan,.195f,Clear?1.45f:.82f);
            Weight(.002f,Pan,Stock.Weight,.59f);
        }
        if(!E.Spell.IsNone())Magic(true);
        else if(IsArrow())
        {
            Arc(.014f,.179f,1219,536,.109f,Pan,Other,.08f,false);
            Ring(.007f,382,.21f,.056f,Pan);
        }
        else Resonance(.003f,Other,.157f,Clear?1.41f:.78f);
        if(Clear)
        {
            // The blade slides out of line. Only a successful parry
            // receives this pair of high ringing notes.
            Arc(.014f,.114f,1320,2910,.212f,Pan,Pan+Side*.32f,.29f);
            Ring(.012f,1803,.113f,.142f,Other);
            Ring(.015f,2701,.082f,.109f,Pan+Side*.157f);
            Scatter(.008f,.157f,Other,.54f,9);
        }
        else if(Crack)
        {
            Rub(.012f,.108f,319,5580,.342f,Pan,.044f);
            Scatter(.019f,.143f,Pan,.838f,17,.78f);
            Arc(.035f,.196f,368,93,.147f,Pan,Other,.12f,false);
            Weight(.081f,Other,1.4f,.8f);
            if(TargetVoice!=EVoice::Person)Wound(.117f,.336f,Other,.88f);
            else Breath(.117f,.336f,Other,E.Target,.53f,true);
        }
        else Rub(.013f,.094f,537,3130,.153f,Other);
    }

    // The same two low drum strokes open and close a lesson. A small
    // lifted bronze answer is reserved for the winning side.
    void Signal()
    {
        const bool Win=E.Kind=="win",Loss=E.Kind=="lose";
        const float Hz=Loss?137.5f:220.f;
        for(int32 I=0;I<2;++I)
        {
            const float At=.008f+I*(Loss?.326f:.149f),P=I?.118f:-.118f;
            Weight(At,P,1.16f,.87f);
            Ring(At,Hz*.5f,.224f,.157f,P,.0038f);
            Ring(At,Hz*.829f,.094f,.093f,P,.0031f);
            Scatter(At+.009f,.079f,P,.26f,5);
        }
        if(Win)
        {
            Chime(.21f,Hz*1.5f,.31f,-.18f,1.13f);
            Chime(.385f,Hz*2.f,.36f,.18f,1.02f);
            Chime(.704f,Hz*3.f,.39f,.03f,.97f);
            Chime(.71f,Hz,.48f,-.05f,.96f);
            // Several people at different distances clapping irregularly.
            for(int32 I=0;I<26;++I)
            {
                const float At=.32f+1.36f*Rand(),P=.82f*Noise(),Gain=.21f*Vary(.48f);
                Rub(At,.049f,384,3640,Gain,P,.049f);
                Rub(At+.012f,.073f,527,4810,.68f*Gain,P,.071f);
                Ring(At,901*Vary(.34f),.31f*Gain,.012f,P);
            }
        }
        else if(Loss)
        {
            Chime(.08f,Hz*2.f,.28f,.13f,.89f);
            Chime(.373f,Hz*1.5f,.33f,-.13f,.8f);
            Breath(.242f,.86f,0,0,.44f);
        }
        else Chime(.198f,Hz*2.f,.179f,0,.81f);
    }

    void FittingGesture(const FFitting& Piece,bool Preview)
    {
        const auto Id=Piece.Id;
        const float H=Piece.Hz*Vary(.017f),M=Piece.Mass;
        const float Span=(Preview?.14f:.226f)*M*Vary(.041f);
        const float Catch=.021f+Span*.74f;
        const float Edge=Preview?.69f:1.f;
        const float P=.051f*Noise();

        // A fold moving under a hand has small pockets of tension and
        // release. Soft wool has a lower, less distinct edge than linen.
        auto Fold=[&](float At,float Length,float Place,float Hz,float Amount)
        {
            const float Tilt=.18f*Noise(),Turns=7.8f*Vary(.46f);
            Arc(At,Length,Hz*.46f,Hz*.14f,.21f*Amount,Place-Tilt,Place+Tilt,.35f);
            Rub(At,Length,73,Hz*.71f,.31f*Amount,Place,.27f);
            for(int32 J=0;J<17;++J)
            {
                const float T=(J+.81f*Rand())/17.f;
                const float Tension=FMath::Sin(T*3.14f)*(.14f+.86f*FMath::Square(FMath::Sin(T*Turns)));
                const float Gain=Tension*.39f*Amount*Vary(.62f);
                const float Center=Hz*Vary(.43f);
                const float Target=Place+Tilt*(T*2.f-1.f)+.069f*Noise();
                const float Width=Length*(.097f+.26f*Rand());
                if(J%3)Rub(At+Length*T,Width,Center*.26f,Center*1.53f,Gain,Target,.32f);
                else Arc(At+Length*T,Width,Center*.63f,Center*1.21f,Gain*.67f,Target,Target,.24f);
            }
        };
        // A strap catches repeatedly as the pull slows. Staggering
        // those contacts avoids a single rising pitch on every item.
        auto Strap=[&](float At,float Length,float Place,float Hz,float Amount)
        {
            Fold(At,Length,Place,Hz*1.23f,.63f*Amount);
            const float Pitch=FMath::Clamp(Hz,349.f,790.f);
            for(int32 J=0;J<18;++J)
            {
                const float T=J/18.f;
                const float Beat=At+Length*(.17f+.58f*T*T+.014f*Rand());
                const float Grow=Amount*FMath::Sin(3.14f*T)*Vary(.6f);
                const float Freq=Pitch*(1.2f-T*.47f)*Vary(.26f);
                Ring(Beat,Freq,.064f*Grow,.0061f,Place,.001f);
                Ring(Beat,Freq*1.832f,-.027f*Grow,.0037f,Place,.0008f);
                Rub(Beat,.012f,327,2050,.24f*Grow,Place,.12f);
            }
        };
        // The yielding backing damps a fitting much faster than a
        // weapon strike. The upper modes die first after the impulse.
        auto Metal=[&](float At,float Place,float Hz,float Amount,float Decay=.032f)
        {
            static constexpr float Modes[]={.617f,1.f,1.047f,1.447f,1.743f,2.106f,2.41f,3.225f,4.61f,5.206f};
            static constexpr float Gains[]={.34f,.72f,-.46f,.31f,-.86f,.44f,-.66f,.53f,.39f,-.23f};
            Rub(At,.017f,775,7910,.31f*Amount,Place,.048f);
            Rub(At,.043f,216,2380,.19f*Amount,Place,.095f);
            for(int32 J=0;J<10;++J)
            {
                const float Start=At+.0012f*Rand();
                const float Tone=Hz*Modes[J]*Vary(.013f);
                const float Strength=.104f*Amount*Gains[J]*Vary(.21f);
                const float Life=Decay*Vary(.21f)/(1.f+.146f*Modes[J]);
                Ring(Start,Tone,Strength,Life,Place,.00023f);
            }
        };
        auto Timber=[&](float At,float Place,float Hz,float Amount)
        {
            Rub(At,.065f,102,1431,.66f*Amount,Place,.051f);
            Rub(At,.012f,751,5113,.33f*Amount,Place,.09f);
            Ring(At,Hz,.126f*Amount,.031f,Place);
            Ring(At+.001f,Hz*1.668f,-.085f*Amount,.017f,Place);
            Ring(At,Hz*2.53f,.126f*Amount,.014f,Place);
            Ring(At+.001f,Hz*4.17f,-.076f*Amount,.008f,Place);
        };
        auto Buckle=[&](float At,float Place,float Amount)
        {
            Metal(At,Place,1549*Vary(.21f),Amount,.017f);
            Metal(At+.024f*Vary(.42f),Place,1957,.61f*Amount,.028f);
            Scatter(At+.031f,.052f,Place,.24f*Amount,6,.86f);
        };
        using F=EFitting;
        switch(Piece.Form)
        {
        case F::Blade:
            // Thumb at the guard, short slide, then the sheath catches.
            Buckle(.003f,P+.117f,.67f);
            Strap(.022f,Span*.79f,P-.1f,590,.61f);
            Arc(.027f,Span*.89f,3340,847,.091f,P+.141f,P-.203f,.49f);
            for(int32 J=0;J<14;++J)
            {
                const float T=J/14.f;
                const float Start=.029f+T*Span*.72f;
                const float Tone=H*(2.58f+2.11f*T)*Vary(.021f);
                Ring(Start,Tone,.039f*Vary(.49f),.024f,P-.21f*T);
            }
            Metal(Catch,P-.18f,H,.84f,.091f*M);
            Metal(Catch+.031f,P-.139f,H*2.56f,.61f*Edge,.073f);
            Weight(Catch+.006f,P-.13f,M,.29f);
            if(Id=="emberblade")
            {
                Scatter(Catch+.04f,.171f,P-.13f,.69f,13,.69f);
                Rub(.024f,Span+.164f,74,590,.79f,P-.14f,.51f);
            }
            break;
        case F::Haft:
            Timber(Id=="mace"?.007f:.047f,P+.13f,293.f/M,.71f);
            Strap(.012f,Span*.84f,P-.14f,623,1.21f);
            Weight(Catch,P-.14f,M,.38f);
            Metal(Catch+.002f,P-.17f,H,1.f,.057f);
            if(Id=="mace")
            {
                Metal(Catch+.055f,P-.16f,H*1.92f,.77f);
                Metal(Catch+.093f,P-.16f,H*2.74f,.31f);
            }
            else Buckle(Catch+.028f,P-.073f,.69f);
            break;
        case F::Pole:
            Timber(.007f,P+.19f,H,.79f);
            Fold(.012f,Span,P,799,.83f);
            Arc(.022f,Span,1370,339,.063f,P+.22f,P-.177f,.47f);
            Timber(Catch,P-.16f,H*1.04f,1.f);
            Timber(Catch+.053f,P-.14f,H,.38f);
            if(Id=="spear")Metal(Catch+.023f,P-.22f,936.f,.67f,.087f);
            if(Id=="froststaff")
            {
                Crystals(Catch,P-.09f,.149f,.65f,7);
                Chime(Catch+.039f,933.f,.117f,P-.206f,.52f);
            }
            break;
        case F::Bow:
        {
            const bool Cross=Id=="crossbow";
            Strap(.004f,Span,P-.15f,823,.81f);
            Timber(.036f,P+.137f,H*1.89f,.47f);
            if(Cross)
            {
                Buckle(.067f,P-.094f,.73f);
                Buckle(.135f,P-.09f,.57f);
                Timber(Catch,P-.14f,H,.88f);
            }
            else Arc(.016f,Span,607,1129,.091f,P-.14f,P+.19f,.41f);
            // A finger checks the string. The crossbow prod is stiffer.
            Rub(Catch,.036f,612,3940,.327f,P+.11f,.072f);
            for(int32 J=1;J<=8;++J)
            {
                const float Strength=.148f*FMath::Sin(.71f*J)/FMath::Sqrt(float(J));
                Ring(Catch,H*J*(1.f+.00081f*J*J),Strength,(Cross?.042f:.113f*M)/FMath::Sqrt(float(J)),P+.13f,.00073f);
            }
            break;
        }
        case F::Shield:
        {
            const bool Buckler=Id=="buckler",Kite=Id=="kite";
            Strap(.004f,Span,P+.14f,427,1.19f);
            if(!Buckler)
            {
                Timber(.023f,P+.17f,H,.63f);
                Timber(Catch,P+.19f,H,1.f);
                Timber(Catch+.074f,P+.09f,H*1.23f,Kite?.67f:.31f);
                if(Kite)Weight(Catch+.071f,P+.051f,M,.41f);
            }
            Metal(Catch+.003f,P+.21f,Buckler?H:721.f/M,Buckler?1.f:.62f,Buckler?.084f:.034f);
            Buckle(Catch+.046f,P+.121f,Edge*.56f);
            break;
        }
        case F::Cloth:
            Fold(.002f,Span,P-.092f,H,1.f);
            Fold(Catch,.61f*Span,P+.138f,H*1.22f,.69f);
            if(Id=="hood")Arc(.031f,Span*1.23f,513,175,.29f,P-.31f,P+.31f,.57f);
            if(Id=="wraps")Fold(Catch+.077f,.67f*Span,P-.16f,H,.84f);
            if(Id=="robe")Arc(Catch,.146f,1697,571,.193f,P+.17f,P-.139f,.41f);
            if(Id=="hose")Fold(.063f,.43f*Span,P+.123f,H*1.83f,.91f);
            break;
        case F::Helm:
            Metal(.008f,P-.14f,H,.78f,.071f);
            Fold(.012f,Span,P,695,1.16f);
            Weight(Catch,P,.93f,.27f);
            Metal(Catch,P+.07f,H,.76f,.036f);
            if(Id=="ridge")Scatter(Catch,.097f,P,.61f,12,.62f);
            Buckle(Catch+.054f,P+.063f,.58f*Edge);
            break;
        case F::Hide:
        {
            const bool Boots=Id=="boots";
            Strap(.004f,Span,P-.14f,H,1.13f);
            if(Boots)Weight(Catch,P-.14f,1.f,.47f);
            else Buckle(Catch,P-.11f,.57f);
            if(Id!="leather")
            {
                Strap(Catch,.68f*Span,P+.17f,H,.88f);
                if(Boots)Weight(Catch+.093f,P+.16f,.94f,.53f*Edge);
                else Buckle(Catch+.087f,P+.14f,.41f*Edge);
            }
            else Fold(Catch,.52f*Span,P+.041f,570,.79f);
            break;
        }
        case F::Mail:
        case F::Scales:
        {
            // Loose links run in falling groups, laced plates in rows.
            const bool Links=Piece.Form==F::Mail;
            const int32 Count=Links?int32(M*38):Id=="greaves"?5:int32(M*11);
            Fold(.006f,Span,P,648,.97f);
            for(int32 J=0;J<Count;++J)
            {
                const float T=(J+.87f*Rand())/Count;
                const float Start=.006f+Span*T;
                const float Position=P-.19f+.38f*T+.096f*Noise();
                const float Tone=H*Vary(Links?.36f:.21f);
                const float V=(.13f+.87f*FMath::Square(FMath::Sin(T*10.4f)))*Vary(.47f);
                if(Links)
                {
                    Ring(Start,Tone,.092f*V,.0163f,Position,.00029f);
                    Ring(Start+.0004f,Tone*1.79f,-.061f*V,.0079f,Position,.00037f);
                    Ring(Start+.0051f,Tone*1.037f,.041f*V,.0119f,Position,.00023f);
                    Rub(Start,.014f,681,6614,.24f*V,Position,.072f);
                }
                else Metal(Start,Position,Tone,.61f*V,.029f);
            }
            if(Id=="greaves")Buckle(Catch+.081f,P+.197f,.63f);
            else if(Links)Scatter(Catch,.159f,P,.35f,19,.83f);
            else Weight(Catch,P,M,.47f*Edge);
            break;
        }
        case F::Seal:
            // The Fare seal shares the shore clerk's 1186 Hz stamp.
            Fold(.004f,Span,P,1291,.39f);
            Scatter(.011f,Span*.69f,P,Id=="knot"?.13f:.31f,13,1.13f);
            Metal(Id=="owl"?.017f:.064f,P-.074f,H,.48f,.021f);
            Metal(Catch,P,H,.79f,Id=="sun"?.089f:.051f);
            Metal(Catch+.019f*Vary(.41f),P+.089f,H*1.083f,.41f);
            if(Id=="balance")Metal(Catch+.091f,P-.117f,H*1.48f,.71f,.047f);
            if(Id=="wave")Metal(Catch+.043f,P-.154f,H*.75f,.59f,.073f);
            if(Id=="fare")
            {
                Metal(Catch+.041f,P+.11f,2142.f,.53f,.041f);
                Timber(Catch+.093f,P+.06f,537,.39f);
            }
            if(Id=="knot")Fold(Catch+.027f,.103f,P,1630,.81f);
            break;
        case F::Flask:
            Strap(.003f,Span,P,709,.72f);
            Timber(.014f,P-.091f,H*.73f,.39f);
            Metal(.016f,P-.091f,H,.44f,.029f);
            for(int32 J=0;J<45;++J)
            {
                const float T=(J+.71f*Rand())/45.f;
                const float Start=.022f+Span*1.17f*T;
                const float Tone=H*(.27f+1.61f*FMath::Square(Rand()));
                const float Position=P+.17f*FMath::Sin(T*7.3f);
                const float Swell=.31f+.69f*FMath::Square(FMath::Sin(T*8.6f));
                Arc(Start,.017f*Vary(.49f),Tone,Tone*1.17f,.058f*Swell,Position,Position,.14f,false);
                Rub(Start,.023f,221,929,.31f*Swell,Position,.26f);
            }
            Metal(Catch+.047f,P+.126f,H,.65f,.047f);
            break;
        case F::Shaft:
        case F::Case:
        {
            const bool Case=Piece.Form==F::Case;
            const int32 Count=Case?(Id=="bowcase"?9:6):2;
            if(Case)Strap(.006f,Span,P+.13f,587,1.07f);
            for(int32 J=0;J<Count;++J)
            {
                const float T=.017f+Span*(J+.81f*Rand())/Count;
                const float Place=P+.19f*Noise(),Pitch=H*Vary(.17f);
                Timber(T,Place,Pitch,Case?.46f:.67f);
                Ring(T+.007f,Pitch*3.1f,.04f,.023f,Place);
            }
            Fold(.017f,Span,P-.19f,2731,.44f);
            if(Case)Buckle(Catch+.047f,P+.121f,.39f);
            break;
        }
        }
    }

    // One gesture per expedition receipt, regardless of the number of
    // finds. The small hand bell is deliberately unlike the Keeper's toll.
    void CryptGoods()
    {
        const float Pitch=Vary(.043f);
        if(E.Kind=="crypt_bell")
        {
            Leather(.002f,.153f,-.11f,.76f);
            Rub(.042f,.039f,325,3460,.17f,.08f,.064f);
            Ring(.042f,264*Pitch,.092f,.028f,.06f);
            Ring(.043f,519*Pitch,.096f,.122f,.03f,.0021f);
            Ring(.043f,526*Pitch,.057f,.094f,-.21f,.0027f);
            Ring(.043f,1147*Pitch,.087f,.115f,.13f);
            Ring(.043f,1591*Pitch,-.073f,.071f,-.06f);
            Ring(.043f,2643*Pitch,.037f,.029f,.16f);
            return;
        }
        if(E.Kind=="crypt_pack")
        {
            // A soft fold catches the first piece. A few loose edges
            // touch, then the last bead or the heavier trophy settles.
            Leather(.002f,.369f,-.08f,1.08f);
            Rub(.048f,.086f,157,1268,.34f,-.13f,.09f);
            Ring(.049f,326*Pitch,.097f,.023f,-.12f);
            Scatter(.059f,.171f,.01f,.45f,9,.73f);
            for(int32 I=0;I<2;++I)
            {
                const float At=.073f+I*.074f*Vary(.29f),P=I?.17f:-.16f;
                const float Edge=(I?1911.f:1518.f)*Vary();
                Click(At,P,.37f);
                Ring(At,Edge,.083f,.044f,P);
                Ring(At,Edge*1.83f,-.047f,.029f,P-.11f);
                Ring(At+.026f,Edge*.99f,.021f,.021f,P+.06f);
            }
            if(!E.Resource.IsNone())
            {
                const bool HeavyFind=E.Resource=="trophy";
                Rub(.228f,.047f,233,2590,.22f,.09f,.049f);
                Ring(.228f,(HeavyFind?387:782)*Pitch,.086f,.019f,.08f);
                Ring(.228f,(HeavyFind?957:1823)*Pitch,.045f,HeavyFind?.041f:.01f,-.09f);
            }
            return;
        }

        // At the coffer, withdraw a bolt and lift the wooden lid. At
        // the stairs, set down the bag before the lock slides home.
        const bool Bank=E.Kind=="crypt_bank";
        const float Wood=Bank?.072f:.153f,Lock=Bank?.319f:.014f;
        if(Bank)
        {
            Leather(.002f,.312f,.04f,1.75f);
            Scatter(.085f,.106f,-.07f,.64f,7,.71f);
        }
        Rub(Wood,.139f,103,1170,.59f,.06f,.083f);
        Ring(Wood,173*Pitch,.159f,.042f,.02f,.0019f);
        Ring(Wood,389*Pitch,-.123f,.029f,-.14f);
        Ring(Wood,694*Pitch,.093f,.022f,.11f);
        Ring(Wood+.034f,317*Pitch,.062f,.038f,-.12f,.004f);
        Rub(Wood+.043f,.082f,183,2350,.172f,-.03f,.065f);
        const float Slide=Bank?.173f:.024f;
        Arc(Slide,.148f,784,368,.25f,Bank?-.18f:.11f,Bank?.09f:-.12f,Bank?.81f:.26f);
        Rub(Slide,.144f,750,3665,.13f,-.06f,Bank?.8f:.21f);
        Click(Lock,.14f,.65f);
        Ring(Lock,645*Pitch,.119f,.024f,.1f);
        Ring(Lock,1467*Pitch,.092f,.041f,-.07f);
        Click(Lock+.052f*Vary(.22f),.08f,.43f);
    }

    void Action()
    {
        const auto K=E.Kind;
        if(K=="crypt_pack"||K=="crypt_bank"||K=="crypt_bell"||K=="crypt_coffer"){CryptGoods();return;}
        if(K=="dodge"&&E.Resource=="vault_roll"){VaultRoll();return;}
        if(VaultBeat(E.Resource))
        {
            if(K=="wind"){VaultDraw();return;}
            if(K=="swing"){VaultReturn(true);return;}
            if(K=="block"||K=="parry"||K=="break"){VaultGuard();VaultRoom();return;}
            if(K=="impact"){VaultImpact();return;}
        }
        if(K=="ice")
        {
            // A rapid cold intake, then a cluster of fine cracks. Give
            // the initial staff or projectile contact its own transient.
            Rub(.002f,.29f,720.f,4260.f,.54f,Pan,.54f);
            Arc(.008f,.176f,712.f,1680.f,.38f,Pan,Pan,.04f);
            Crystals(.081f,Pan,.334f,.53f,5);
            return;
        }
        if(K=="shatter"||K=="thaw")
        {
            const bool Blow=K=="shatter";
            if(Blow)Arc(.002f,.166f,528.f,108.f,.85f,Pan,Pan,.19f);
            Scatter(.004f,Blow?.136f:.08f,Pan,Blow?1.13f:.63f,Blow?33:14,1.13f);
            Crystals(.018f,Pan,Blow?.48f:.229f,Blow?.94f:.54f,Blow?8:5);
            for(int32 J=0;J<(Blow?6:3);++J)
            {
                const float At=.102f+.062f*J+.019f*Rand();
                const float P=Pan*.72f+Noise()*.26f;
                Arc(At,.086f,2210.f+620.f*Noise(),802.f,.21f/(1.f+.34f*J),P,P,.14f);
            }
            return;
        }
        if(K=="rill")
        {
            // Water travelling over the stone bed, interrupted by short
            // discharges. Decay into small bubbles before the light is gone.
            Arc(.002f,.84f,742.f,231.f,.32f,Pan,Pan*.47f,.14f);
            Rub(.032f,.91f,509.f,2831.f,.28f,Pan,.19f);
            for(int32 J=0;J<8;++J)
            {
                const float At=.045f+.103f*J+.035f*Rand();
                const float P=Pan*.77f+.19f*Noise();
                const float Weighting=1.f-.084f*J;
                Scatter(At,.086f,P,.83f*Weighting,9,.91f);
                Arc(At,.047f,2730.f,611.f,.24f*Weighting,P,P+.04f,.08f);
            }
            Bubbles(.044f,.92f,Pan,.87f,24);
            return;
        }
        if(K=="equip"||K=="fitting")
        {
            if(const auto* Item=Fitting(E.Resource))
            {
                FittingGesture(*Item,K=="fitting");
                return;
            }
        }
        if(ActorVoice!=EVoice::Person)
        {
            if(K=="awaken"){Awaken();return;}
            if(K=="cast"&&ActorVoice==EVoice::Keeper)
            {
                // The target owns the thunder. Only the bell travels with
                // the caster when the storm strikes a distant point.
                Toll(.002f,Pan,.19f,.354f);
                Toll(.082f,Pan+.096f,.063f,.119f);
                Toll(.212f,Pan+.176f,.035f,.073f);
                Arc(.023f,.675f,1480,404,.27f,Pan,Pan-.21f,.18f);
                return;
            }
            if(K=="cast"&&ActorVoice==EVoice::Lion)
            {
                Roar(.001f,.814f,Pan,1.1f,false);
                Mane(.28f*Recovery(E),.49f*Recovery(E),Pan,.184f,.76f);
                Arc(.009f,.897f,851,2317,.28f,Pan-.166f,Pan+.195f,.195f);
                Rub(.214f,.733f,838,4274,.294f,Pan,.37f);
                Crystals(.056f,Pan,.548f,.62f,16);
                return;
            }
            if(K=="dodge"&&(ActorVoice==EVoice::Keeper||ActorVoice==EVoice::Lion))
            {
                const float To=Pan+Side*.259f;
                Footfall();
                Arc(.003f,.271f,716,235,.52f,Pan,To,.413f);
                if(ActorVoice==EVoice::Lion)Stone(.237f,To,.82f);
                else Links(.133f,.179f,Pan,To,.88f);
                return;
            }
            if(ActorVoice==EVoice::Archer&&IsArrow()&&E.Spell.IsNone()&&
               (K=="wind"||K=="charge"||K=="fire"||K=="reload")){ArcherBow();return;}
            if((ActorVoice==EVoice::Hound||ActorVoice==EVoice::Archer)&&K=="cast")
            {
                Magic();
                if(ActorVoice==EVoice::Hound)
                {
                    Bark(.003f,.299f,Pan,.61f,false);
                    Arc(.005f,.58f,611,137,.55f,Pan,Pan-Side*.14f,.121f);
                }
                else Lamp(.029f,Pan,.9f);
                return;
            }
            if(K=="wind"||K=="charge"){Telegraph();return;}
            if(K=="step"){Footfall();return;}
            if(K=="down"){Collapse();return;}
        }
        if(K=="start"||K=="win"||K=="lose")Signal();
        else if(K=="fire"||K=="reload"||(K=="charge"&&Stock.Shape==EFamily::Bow&&E.Spell.IsNone()))Bow();
        else if(K=="wind"&&Stock.Shape==EFamily::Bow&&E.Action!="bash")
        {
            // Final tension on release, without replaying the full draw.
            Arc(.001f,C.Duration,Stock.Pitch*2.f,Stock.Pitch*3.6f,.13f,Pan,Pan+.04f,.72f);
            Leather(.001f,C.Duration,Pan,.37f);
        }
        else if(K=="cast"||K=="charge"||K=="heal"||(K=="wind"&&!E.Spell.IsNone()))Magic();
        else if(K=="wind")Lift();
        else if(K=="swing"||K=="miss")Sweep();
        else if(K=="impact")Strike();
        else if(K=="block"||K=="parry"||K=="break")Guard();
        else if(K=="step")Sole(.004f,Pan+.064f*Noise(),1.f);
        else if(K=="dodge")
        {
            const float To=Pan+.27f*Side;
            if(ActorVoice==EVoice::Hound)Pads(.004f,Pan,.81f);
            else Sole(.004f,Pan,.89f);
            Arc(.012f,.247f,694,206,.33f,Pan,To,.46f);
            if(ActorVoice==EVoice::Hound){Pads(.213f,To,.94f);return;}
            Leather(.029f,.277f,Pan,.93f);
            Sole(.254f,To,.81f);
            if(ActorVoice==EVoice::Archer)Quiver(.034f,.28f,Pan,.84f);
        }
        else if(K=="down")
        {
            Leather(.006f,.274f,Pan,1.32f);
            Breath(.018f,.37f,Pan,E.Actor,.48f,true);
            Weight(.152f,Pan,1.55f,1.1f);
            Resonance(.194f,Pan-.15f,.108f,.95f);
            Scatter(.188f,.218f,Pan,.55f,11);
            Weight(.331f,Pan+.167f,1.27f,.48f);
        }
        else if(K=="breath")Breath(.006f,.663f,Pan,E.Actor,.98f);
        else if(K=="pulse")
        {
            // Two soft, uneven beats with enough energy around 150 Hz
            // to read quietly on headphones without sub-bass.
            Weight(.014f,0,1.42f,.34f);
            Ring(.015f,68,.25f,.052f,-.079f,.009f);
            Ring(.169f,87,.179f,.042f,.071f,.008f);
            Ring(.17f,154,.058f,.031f,.071f,.008f);
        }
        else if(K=="drink")
        {
            const float Hz=E.Resource=="blue"?1090.f:E.Resource=="green"?829.f:685.f;
            Click(.002f,Pan,.57f);
            Ring(.002f,Hz,.113f,.054f,Pan);
            for(int32 I=0;I<4;++I)
            {
                const float At=.047f+.094f*I*Vary(),Pitch=(313+I*37)*Vary();
                Arc(At,.081f,Pitch,Pitch*1.71f,.083f,Pan,Pan,.35f,false);
                Rub(At,.073f,241,1860,.097f,Pan,.18f);
            }
            Leather(.364f,.177f,Pan,.47f);
        }
        else if(K=="out"||K=="low")
        {
            if(E.Resource=="stamina")Breath(.004f,.346f,0,0,.8f,true);
            else if(E.Resource=="mana"||K=="low")
            {
                Chime(.004f,523.25f,.042f,-.092f,.86f);
                Chime(.112f,349.23f,.081f,.092f,.89f);
                Arc(.003f,.32f,1750,339,.071f,.08f,-.09f);
            }
            else
            {
                Click(.003f,Pan,.93f);
                Ring(.005f,286,.13f,.026f,Pan);
                Click(.12f,Pan,.74f);
                Ring(.121f,241,.099f,.018f,Pan);
            }
        }
        else if(K=="learn")
        {
            Chime(.005f,329.63f,.157f,-.142f,1.1f);
            Chime(.104f,494.f,.157f,.142f,1.f);
            Chime(.226f,659.26f,.193f,0,.92f);
        }
        else if(K=="equip")
        {
            Leather(0,.33f,Pan,1.12f);
            Arc(.009f,.217f,1510,3281,.124f,Pan-.15f,Pan+.15f,.56f);
            Resonance(.173f,Pan,.163f,.88f);
            Click(.192f,Pan,.92f);
        }
        else if(K=="select")
        {
            Click(.004f,Pan,.94f);
            Ring(.004f,701,.143f,.021f,Pan);
        }
    }

    void Mix(TArray<int16>& PCM)
    {
        // The two short asymmetric returns are fed only by the dry signal.
        // A softer second pair carries sharp contacts across the open square.
        const int32 A=Frame(.0137f),B=Frame(.0219f),D=Frame(.0471f),J=Frame(.0796f);
        const float Room=FMath::Min(.21f,.117f+.011f*Far);
        const int32 N=Left.Num();
        for(int32 I=N-1;I>=A;--I)
        {
            const float L=Right[I-A]-(I>=B?.41f*Left[I-B]:0.f)+(I>=D?.36f*Right[I-D]:0.f);
            const float R=.86f*Left[I-A]+(I>=B?.48f*Right[I-B]:0.f)+(I>=J?.29f*Left[I-J]:0.f);
            Left[I]+=L*Room;
            Right[I]+=R*Room;
        }
        const bool Hurt=E.Kind=="impact"||E.Kind=="break";
        const EVoice Vocal=Hurt?TargetVoice:ActorVoice;
        const bool Crossing=Vocal==EVoice::Keeper||Vocal==EVoice::Lion;
        const bool LongTail=(Crossing||ActorVoice==EVoice::Keeper||ActorVoice==EVoice::Lion)&&
            (Hurt||E.Kind=="wind"||E.Kind=="charge"||E.Kind=="cast"||E.Kind=="down"||
             E.Kind=="awaken"||E.Kind=="block"||E.Kind=="parry");
        const bool Fitted=E.Kind=="fitting"||(E.Kind=="equip"&&Fitting(E.Resource));
        if(LongTail||Fitted)
        {
            // Diffuse the bell and stone chambers through two staggered,
            // damped returns without moving their first arrivals.
            const int32 Short=Frame(.0293f),Long=Frame(.0457f);
            float WarmL=0.f,WarmR=0.f;
            for(int32 I=Short;I<N;++I)
            {
                const float First=Left[I-Short],Second=I<Long?0.f:Right[I-Long];
                WarmL+=.43f*(First+.51f*Second-WarmL);
                WarmR+=.41f*(Second-.49f*First-WarmR);
                Left[I]+=.241f*WarmL;
                Right[I]+=.243f*WarmR;
            }
        }
        const float Cutoff=Fitted?6900.f:13800.f/(1.f+Far*.171f);
        const float Coeff=1.f-FMath::Exp(-Tau*Cutoff/Rate);
        const float Rise=1.f/(.0018f*Rate),Fall=1.f/(((LongTail||Fitted)?.048f:.016f)*Rate);
        // Remove the subsonic offset of the pulse-driven vocals only.
        const bool Pulses=Vocal==EVoice::Ferryman||Vocal==EVoice::Gryphon||Vocal==EVoice::Hound||Crossing;
        const float Bass=Pulses&&(Hurt||E.Kind=="wind"||E.Kind=="charge"||E.Kind=="down"||
            (Vocal==EVoice::Hound&&E.Kind=="cast")||(Crossing&&(E.Kind=="cast"||E.Kind=="awaken")))?
            1.f-FMath::Exp(-Tau*29.f/Rate):0.f;
        float L=0.f,R=0.f,Peak=.0001f,LowL=0.f,LowR=0.f;
        for(int32 I=0;I<N;++I)
        {
            L+=Coeff*(Left[I]-L);
            R+=Coeff*(Right[I]-R);
            const float Fade=Ease(FMath::Min(I*Rise,(N-I-1)*Fall));
            LowL+=Bass*(L-LowL);
            LowR+=Bass*(R-LowR);
            Left[I]=(L-LowL)*Fade;
            Right[I]=(R-LowR)*Fade;
            Peak=FMath::Max(Peak,FMath::Max(FMath::Abs(Left[I]),FMath::Abs(Right[I])));
        }
        if(E.Kind=="down"&&E.Resource=="vault_hound_fall")
        {
            // The hit already voiced this hound. Ease the overlapping cry
            // after measuring peak, restoring the original level before
            // the first tiles strike the floor at 0.399 of the fall.
            const int32 Hold=Frame(.224f),RiseTime=Frame(.354f);
            const int32 End=FMath::Min(N,Hold+RiseTime);
            for(int32 I=0;I<End;++I)
            {
                const float Level=.26f+.74f*Ease(float(I-Hold)/RiseTime);
                Left[I]*=Level;Right[I]*=Level;
            }
        }
        const float Gain=1.f/(1.f+Far*((E.Kind=="wind"||E.Kind=="charge")?.076f:.117f));
        const float Force=E.Kind=="impact"?.86f+FMath::Clamp(E.Damage*.005f,0.f,.21f):Heavy?1.096f:1.f;
        const float Output=32766.f*Gain*Force*C.Peak/FMath::Max(.064f,Peak);
        PCM.SetNumUninitialized((N-Skip)*2);
        for(int32 I=Skip;I<N;++I)
        {
            const int32 Sample=I-Skip;
            const float Scale=Skip&&Sample<64?Output*Ease(Sample/64.f):Output;
            PCM[2*Sample]=int16(FMath::RoundToInt(Left[I]*Scale));
            PCM[2*Sample+1]=int16(FMath::RoundToInt(Right[I]*Scale));
        }
    }

public:
    FTake(const FYardEvent& Event,const FCue& Shape,uint32 Variation)
        :E(Event),C(Shape),Stock(Instrument(E.Weapon)),
         ActorVoice(VoiceOf(E.Creature)),TargetVoice(VoiceOf(E.VictimCreature))
    {
        State=(uint32(E.Seed)^((Variation+1u)*0x9e3779b9u)^(E.Actor?0x5faa47u:0xcb770u))|1u;
        const auto K=E.Kind;
        const bool Local=K=="start"||K=="win"||K=="lose"||K=="learn"||K=="select"||K=="out"||K=="low"||
            K=="fitting"||(K=="equip"&&Fitting(E.Resource));
        Pan=Local?0.f:FMath::Clamp(E.Pan,-1.f,1.f)*.847f;
        Side=E.Actor?-1.f:1.f;
        Far=Local?0.f:FMath::Clamp(E.Distance*.01f-1.2f,0.f,70.f);
        Heavy=E.Action=="heavy"&&K!="awaken";
        // A solved pose can already be partway through a draw or roll.
        // Keep the physical gesture at its original speed, then skip its
        // elapsed samples, including time spent waiting on a busy frame.
        const bool Follow=(K=="wind"&&VaultBeat(E.Resource))||(K=="dodge"&&E.Resource=="vault_roll");
        if(Follow&&FMath::IsFinite(E.Duration-E.Contact))
            Skip=Frame(FMath::Clamp(E.Duration-E.Contact,0.f,.29f));
        Left.SetNumZeroed(Frame(C.Duration)+Skip);
        C.Duration+=float(Skip)/Rate;
        Right.SetNumZeroed(Left.Num());
    }
    void Perform(TArray<int16>& Samples) {Action();Mix(Samples);}
};
}

bool FYardAudio::Render(const FYardEvent& Event,uint32 Variation,TArray<int16>& Samples)
{
    const auto Shape=RegiaYardSound::Cue(Event);
    Samples.Reset();
    if(Shape.Priority==0||!FMath::IsFinite(Shape.Duration)||!FMath::IsFinite(Event.Distance)||
       !FMath::IsFinite(Event.Pan)||!FMath::IsFinite(Event.Damage))return false;
    RegiaYardSound::FTake(Event,Shape,Variation).Perform(Samples);
    return !Samples.IsEmpty();
}

// A preview is an audio-only gesture. It does not touch the event list,
// match clock, saves, recorded shots or the variation sequence for combat.
void FYardAudio::TryOn(const FYard& Game,FName Item,bool Gallery,float ClickWindow)
{
    if(!Gallery)
    {
        const auto* Piece=Game.Items.Find(Item);
        if(!Piece||Game.Profile.Gear.FindRef(Piece->Slot)==Item||
           Game.Fighters[0].Gear.FindRef(Piece->Slot)!=Item)Item=NAME_None;
    }
    const bool Changed=Item!=OnView||Gallery!=InGallery;
    if(!Changed&&ListenAt<0.f)return;
    const bool Returning=InGallery&&!Gallery;
    InGallery=Gallery;
    OnView=Item;
    auto* World=Game.Stage.Get();
    const float Now=Game.Sequence;
    if(Item.IsNone()||Returning||!Game.Sound||Game.TestOnly||Game.Playback||bRecording||
        Game.ReturnRequested||Game.Page!="menu"||Game.Tab!="gear"||!World||!World->GetAudioDeviceRaw())
    {
        ListenAt=-1.f;
        return;
    }
    if(Changed)
    {
        // Let a rolling wheel, a held direction or the second click of a
        // double-click settle. Only the final fitted piece gets a voice.
        const float Dwell=Gallery?.134f:FMath::Max(.171f,ClickWindow);
        ListenAt=FMath::Max(Now+Dwell,QuietUntil);
        return;
    }
    if(ListenAt<0.f||Now<ListenAt)return;
    const float Late=Now-ListenAt;
    ListenAt=-1.f;
    if(Late>.28f)return;
    FYardEvent E;
    E.Kind="fitting";E.Resource=Item;
    Play(World,E);
    QuietUntil=Now+.32f;
}

void FYardAudio::Release()
{
    for(auto& Sound:Playing)
        if(auto* A=Sound.Component.Get())A->Stop();
    Playing.Reset();
    Pending.Reset();
    Serial=FittingSerial=0;
    ListenAt=-1.f;QuietUntil=0.f;
    Pulse=Air=Reserve=0.f;
    bLowMana=false;
}

void FYardAudio::InterruptWind(int32 Actor)
{
    // The original wind-up can already be playing when a group is
    // staggered. Stop all interrupted voices even if just one impact
    // wins the mix, preserving any arrow that has already been fired.
    // A stagger can also interrupt a vault roll before the landing foot.
    for(int32 I=Playing.Num()-1;I>=0;--I)
    {
        const auto& S=Playing[I];
        if(S.Actor!=Actor||(S.Kind!="wind"&&S.Kind!="vault_roll"))continue;
        if(auto* A=S.Component.Get())A->FadeOut(.012f,0.f);
        Playing.RemoveAtSwap(I,1,EAllowShrinking::No);
    }
    for(auto& S:Pending)
        if(S.Actor==Actor&&(S.Kind=="wind"||S.Kind=="vault_roll"))S.Fade=Rate*12/1000;
}

void FYardAudio::Play(UWorld* World,const FYardEvent& Event)
{
    const auto Kind=Event.Kind;
    const auto Voice=Kind=="dodge"&&Event.Resource=="vault_roll"?Event.Resource:Kind;
    if(Kind=="pause"){Release();return;}
    if(Kind=="equip"||Kind=="start")ListenAt=-1.f;
    const bool Live=!bCaptureOnly&&World&&World->GetAudioDeviceRaw();
    if(!Live&&!bRecording)return;
    const auto Shape=RegiaYardSound::Cue(Event);
    if(!Shape.Priority)return;
    const bool Begin=Kind=="wind"||Kind=="charge"||Kind=="reload";
    const bool Contact=Kind=="impact"||Kind=="parry"||Kind=="block"||Kind=="break";
    const bool End=((Contact||Kind=="miss")&&!RegiaYardSound::InFlight(Event))||
        Kind=="cast"||Kind=="heal"||Kind=="fire"||Kind=="swing"||Kind=="dodge";
    const auto Cancel=[&](FName Preparation,int32 Actor)
    {
        if(Preparation=="fitting")return true;
        const bool Prep=Preparation=="wind"||Preparation=="charge"||Preparation=="reload";
        return Prep&&(((Begin||End||(Kind=="down"&&!Event.Creature.IsNone()))&&Actor==Event.Actor)||
            ((Kind=="break"||Kind=="parry"||Kind=="down")&&Actor==Event.Target));
    };
    int32 Cheapest=INDEX_NONE;
    float Lowest=1.e9f;
    for(int32 I=Playing.Num()-1;I>=0;--I)
    {
        const auto& S=Playing[I];
        auto* A=S.Component.Get();
        const bool Stopped=Cancel(S.Kind,S.Actor);
        if(!A||!A->IsPlaying()||Stopped)
        {
            if(A&&Stopped)A->FadeOut(.012f,0.f);
            Playing.RemoveAtSwap(I,1,EAllowShrinking::No);
        }
    }
    // Limit overlap independently of the city's sound beds. In a noisy
    // frame prefer a good parry to a footstep or a fading metal tail.
    if(Playing.Num()>=10)
    {
        for(int32 I=0;I<Playing.Num();++I)
        {
            // The half-health flourish may replace a step, never the tail
            // of an attack, a block or an outstanding preparation.
            if(Kind=="awaken"&&Playing[I].Priority>=3)continue;
            const float Value=Playing[I].Priority*FMath::Min(1.f,Playing[I].Remaining/.16f);
            if(Value<Lowest){Cheapest=I;Lowest=Value;}
        }
        if(Cheapest==INDEX_NONE||Lowest>Shape.Priority)return;
        if(auto* A=Playing[Cheapest].Component.Get())A->FadeOut(.009f,0.f);
        Playing.RemoveAtSwap(Cheapest,1,EAllowShrinking::No);
    }
    TArray<int16> PCM;
    const uint32 Variant=(Kind=="fitting"||Kind=="crypt_pack")?FittingSerial++:Serial++;
    if(!Render(Event,Variant,PCM))return;
    if(bRecording)
    {
        for(auto& S:Pending)if(Cancel(S.Kind,S.Actor))S.Fade=Rate*12/1000;
        if(Pending.Num()>=10)
        {
            int32 Cut=0;
            for(int32 I=1;I<Pending.Num();++I)if(Pending[I].Priority<Pending[Cut].Priority)Cut=I;
            if(Shape.Priority>=Pending[Cut].Priority)Pending.RemoveAtSwap(Cut,1,EAllowShrinking::No);
        }
        if(Pending.Num()<10)
        {
            const float Gain=1.f/(1.f+.06f*Pending.Num());
            auto& S=Pending.AddDefaulted_GetRef();
            S.Gain=Gain;S.Kind=Voice;S.Actor=Event.Actor;S.Priority=Shape.Priority;
            if(Live)S.PCM=PCM;else S.PCM=MoveTemp(PCM);
            FilmEvents.Appendf(TEXT("%d\t%s\t%d\t%s\t%s\t%d\n"),FilmFrame,*Kind.ToString(),S.Actor,
                *Event.Weapon.ToString(),*Event.Spell.ToString(),S.PCM.Num()/2);
        }
    }
    if(!Live)return;
    auto* Wave=NewObject<USoundWaveProcedural>(World);
    Wave->NumChannels=2;
    Wave->SetSampleRate(Rate);
    Wave->Duration=Shape.Duration;
    Wave->bLooping=false;
    Wave->QueueAudio(reinterpret_cast<const uint8*>(PCM.GetData()),PCM.Num()*int32(sizeof(int16)));
    const float Level=1.f/(1.f+.06f*Playing.Num());
    if(auto* A=UGameplayStatics::SpawnSound2D(World,Wave,Level))
    {
        // A procedural wave can pad an empty queue with silence forever.
        // Stop in the audio mixer even if the caller has left the arena.
        A->StopDelayed(Shape.Duration+.078f);
        auto& Sound=Playing.AddDefaulted_GetRef();
        Sound.Component=A;
        Sound.Kind=Voice;
        Sound.Actor=Event.Actor;
        Sound.Priority=Shape.Priority;
        Sound.Remaining=Shape.Duration+.16f;
    }
}

void FYardAudio::Update(UWorld* World,const FYard& Game,float Dt)
{
    if((!bRecording&&(bCaptureOnly||!World||!World->GetAudioDeviceRaw()))||!Game.Sound||!Game.Active()||Game.Page=="pause")
    {
        Release();
        return;
    }
    for(int32 I=Playing.Num()-1;I>=0;--I)
    {
        auto& Sound=Playing[I];
        auto* A=Sound.Component.Get();
        Sound.Remaining-=Dt;
        if(!A||!A->IsPlaying()||Sound.Remaining<=0.f)
        {
            if(A&&Sound.Remaining<=0.f)A->Stop();
            Playing.RemoveAtSwap(I,1,EAllowShrinking::No);
        }
    }
    if(Game.Page!="arena"||Game.Phase!="fight")
    {
        Pulse=Air=Reserve=0.f;
        bLowMana=false;
        return;
    }
    const auto& P=Game.Fighters[0];
    if(P.HP<=0.f)return;
    const float Life=P.HP/FMath::Max(1.f,P.Stats.HP);
    const float Stamina=P.Stamina/FMath::Max(1.f,P.Stats.Stamina);
    const float Mana=P.Mana/FMath::Max(1.f,P.Stats.Mana);
    FYardEvent E;
    if(Life>.29f)Pulse=0.f;
    else if((Pulse-=Dt)<=0.f)
    {
        E.Kind="pulse";
        Play(World,E);
        Pulse=.59f+.94f*Life;
    }
    if(Stamina>.33f&&Life>.29f)Air=.18f;
    else if((Air-=Dt)<=0.f)
    {
        E.Kind="breath";
        Play(World,E);
        Air=1.14f+.87f*Stamina;
    }
    // A single descending pair per depletion, with hysteresis. Repeated
    // button presses cannot turn a warning into a continuous alarm.
    Reserve=FMath::Max(0.f,Reserve-Dt);
    if(Mana>.33f)bLowMana=false;
    if(!bLowMana&&Mana<.15f&&P.Stats.Mana>0.f&&Reserve<=0.f)
    {
        E.Kind="low";
        Play(World,E);
        bLowMana=true;
        Reserve=4.8f;
    }
}

// Optional deterministic render for a native 30 Hz review, including
// -nosound runs. Sound from other apps and input devices is never accessed.
// Calculate each boundary from the absolute frame. At 32 kHz adjacent
// frames contain 1066 or 1067 samples per channel, with no accumulated drift.
void FYardAudio::Capture(int32 Frame,int32 Frames,const FString& Folder)
{
    if(Frames<=0||Frames>3600||Frame>=Frames||Folder.IsEmpty())return;
    const auto At=[](int32 F) {return FMath::RoundToInt(double(F)*FYardAudio::Rate/30.);};
    if(!bRecording)
    {
        bRecording=true;
        Film.Reset();
        Film.SetNumZeroed(2*At(Frames));
        FilmEvents=TEXT("frame\tkind\tactor\tweapon\tspell\tframes\n");
    }
    FilmFrame=Frame+1;
    const int32 First=At(Frame),Last=At(Frame+1);
    if(Film.Num()!=2*At(Frames))return;
    for(int32 I=Pending.Num()-1;I>=0;--I)
    {
        auto& S=Pending[I];
        const int32 Span=FMath::Min(Last-First,(S.PCM.Num()-S.Offset)/2);
        if(Frame<0)S.Offset+=Span*2;
        else for(int32 J=0;J<Span;++J)
        {
            const float Level=S.Gain*(S.Fade?FMath::Max(0.f,1.f-float(J)/S.Fade):1.f);
            Film[2*(J+First)]+=Level*S.PCM[S.Offset++];
            Film[2*(J+First)+1]+=Level*S.PCM[S.Offset++];
        }
        if(S.Fade||S.Offset>=S.PCM.Num())Pending.RemoveAtSwap(I,1,EAllowShrinking::No);
    }
    if(Frame+1!=Frames)return;
    bRecording=false;
    float Top=0.f;
    for(float V:Film)Top=FMath::Max(Top,FMath::Abs(V));
    const float Gain=FMath::Min(1.f,30300.f/FMath::Max(1.f,Top));
    TArray<int16> Out;
    Out.Reserve(Film.Num());
    const int32 Count=Film.Num()/2;
    for(int32 I=0;I<Count;++I)
    {
        const float Tail=RegiaYardSound::Ease((Count-I-1)/(.022f*Rate));
        Out.Add(int16(FMath::RoundToInt(Film[2*I]*Gain*Tail)));
        Out.Add(int16(FMath::RoundToInt(Film[2*I+1]*Gain*Tail)));
    }
    TArray<uint8> File;
    SerializeWaveFile(File,reinterpret_cast<const uint8*>(Out.GetData()),Out.Num()*int32(sizeof(int16)),2,Rate);
    const bool Wave=FFileHelper::SaveArrayToFile(File,*(Folder/TEXT("Yard.wav")));
    const bool Track=FFileHelper::SaveStringToFile(FilmEvents,*(Folder/TEXT("Yard.tsv")),
        FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    UE_LOG(LogTemp,Display,TEXT("REGIA yard mix saved=%d timings=%d samples=%d peak=%.5f"),
        int32(Wave),int32(Track),Count,Top/32768.f);
    Film.Empty();
    Pending.Empty();
    FilmEvents.Empty();
}

// The headless review uses the actual generator with no audio device.
// Compare properties and repeatability within this build. Libm and vector
// instructions can legitimately differ by a few samples on another machine.
bool FYardAudio::Verify(FString& Report)
{
    int32 Cases=0,Highest=0;
    FYardEvent E;
    E.Seed=1150;
    E.Weapon="sword";
    E.Material="mail";
    E.Damage=23.f;
    E.Action="heavy";
    E.Contact=.593f;
    E.Duration=.97f;
    TArray<int16> A,B;
    const auto Bad=[&](const TCHAR* Reason)
    {
        Report+=FString::Printf(TEXT("Yard audio failed %s at %s/%s/%s/%s\n"),Reason,
            *E.Kind.ToString(),*E.Weapon.ToString(),*E.Spell.ToString(),*E.Material.ToString());
        return false;
    };
    const auto Sample=[&](FName Kind)
    {
        ++Cases;
        E.Kind=Kind;
        if(!Render(E,27,A)||A.Num()<2||A.Num()>Rate*8||A.Num()%2)return Bad(TEXT("shape"));
        if(A[0]||A[1]||A.Last()||A.Last(1))return Bad(TEXT("edge"));
        if(!Render(E,27,B)||A!=B)return Bad(TEXT("repeat"));
        int32 Peak=0;
        for(int16 X:A)Peak=FMath::Max(Peak,FMath::Abs(int32(X)));
        if(Peak<8||Peak>=16384)return Bad(TEXT("headroom"));
        Highest=FMath::Max(Highest,Peak);
        return true;
    };

    const FName Weapons[]={"sword","axe","longsword","mace","staff","spear",
        "bow","longbow","crossbow","emberblade","froststaff"};
    TArray<int16> Previous;
    for(const FName Weapon:Weapons)
    {
        E.Weapon=Weapon;
        const bool Bow=Weapon=="bow"||Weapon=="longbow"||Weapon=="crossbow";
        if(!Sample("wind")||A.Num()!=2*FMath::RoundToInt(Rate*E.Contact))return Bad(TEXT("wind"));
        if(!Sample(Bow?"fire":"swing")||!Sample("miss")||!Sample("impact"))return false;
        if(Previous==A)return Bad(TEXT("weapon colour"));
        Previous=A;
        if(Bow&&!Sample("reload"))return false;
    }
    E.Weapon="staff";E.Action="cast";
    const FName Spells[]={"mend","ward","spark","frost","flame","storm"};
    for(const FName Spell:Spells)
    {
        E.Spell=Spell;
        if(!Sample("charge")||!Sample(Spell=="mend"?"heal":"cast"))return false;
        if(Spell!="mend"&&Spell!="ward"&&!Sample("impact"))return false;
    }
    E.Spell=NAME_None;E.Weapon="sword";E.Action="light";
    const FName Faces[]={"cloth","mail","plate","flesh","wood","stone"};
    for(const FName Face:Faces)
    {
        E.Material=Face;
        if(!Sample("impact"))return false;
    }
    const FName Shields[]={"buckler","kite","roundshield",NAME_None};
    for(const FName Shield:Shields)
    {
        E.Shield=Shield;
        if(!Sample("parry")||!Sample("block")||!Sample("break"))return false;
    }
    const FName Cues[]={"equip","learn","select","pulse","breath","low","out","drink",
        "dodge","down","start","lose","win"};
    for(const FName Kind:Cues)if(!Sample(Kind))return false;
    const auto Power=[](const TArray<int16>& PCM,int32 Channel)
    {
        double Total=0;
        for(int32 I=Channel;I<PCM.Num();I+=2)Total+=double(PCM[I])*PCM[I];
        return Total;
    };
    E.Pan=-.85f;
    if(!Sample("step")||Power(A,0)<Power(A,1)*1.5)return Bad(TEXT("left"));
    E.Pan=.85f;
    if(!Sample("step")||Power(A,1)<Power(A,0)*1.5)return Bad(TEXT("right"));
    const double NearPower=Power(A,1);
    if(!Render(E,28,B)||B==A)return Bad(TEXT("variation"));
    E.Distance=1100.f;
    if(!Sample("step")||Power(A,1)>=NearPower*.6)return Bad(TEXT("distance"));
    E.Kind=NAME_None;
    if(Render(E,0,A)||!A.IsEmpty())return Bad(TEXT("unknown cue"));
    Report+=FString::Printf(TEXT("Yard audio cases=%d peak=%d stereo=1 repeat=1\n"),Cases,Highest);
    const int32 Original=Cases;
    // Hold the gear, spell, seed and position constant so differences
    // here must come from the body, not the borrowed weapon profile.
    const FName Roster[]={NAME_None,"ferryman","sentinel","gryphon","basilisk","archer","hound","keeper","lion"};
    const FName Sounds[]={"step","wind","charge","impact","break","down"};
    TArray<TArray<int16>> Takes;
    for(const FName Sound:Sounds)
    {
        Takes.Reset();
        for(const FName Id:Roster)
        {
            E=FYardEvent{};
            const bool Hurt=Sound=="impact"||Sound=="break";
            if(Hurt)E.VictimCreature=Id;
            else {E.Creature=Id;E.Actor=1;E.Target=0;}
            E.Weapon="spear";E.Action="heavy";E.Damage=29.f;
            E.Contact=.714f;E.Duration=1.24f;E.Pan=-.76f;E.Distance=361.f;E.Seed=1150;
            if(Sound=="step"){E.Action="move";E.Material="stone";}
            if(Sound=="charge"){E.Action="cast";E.Spell="flame";E.Contact=.472f;}
            if(Sound=="down"){E.Action="down";E.Duration=1.54f;}
            if(!Sample(Sound))return false;
            if(Power(A,0)<=Power(A,1))return Bad(TEXT("creature bearing"));
            if((Sound=="wind"||Sound=="charge")&&A.Num()!=2*FMath::RoundToInt(Rate*E.Contact))
                return Bad(TEXT("creature preparation"));
            for(const auto& Other:Takes)if(A==Other)return Bad(TEXT("repeated creature sound"));
            if(!Render(E,28,B)||B==A)return Bad(TEXT("creature variation"));
            Takes.Add(A);
        }
    }
    // Exercise the real held shot, release, nock and close shove. The
    // draw cue ends at full tension, even when the hold continues.
    E=FYardEvent{};
    E.Actor=1;E.Target=0;E.Pan=.81f;E.Distance=509.f;E.Seed=1150;
    const auto Match=[&](FName Id,FName Sound,FName Action,float Length,float Contact=0.f)
    {
        E.Creature=Id;E.Action=Action;E.Duration=Length;E.Contact=Contact;
        if(!Sample(Sound)||Power(A,1)<=Power(A,0))return Bad(TEXT("hunt pan"));
        if(Sound=="charge"||Sound=="wind"||Sound=="reload")
        {
            const float Span=Action=="draw"?.76f:Sound=="reload"?Length:Contact;
            if(A.Num()!=2*FMath::RoundToInt(Rate*Span))return Bad(TEXT("hunt action timing"));
        }
        if(!Render(E,28,B)||B==A)return Bad(TEXT("hunt variation"));
        FYardEvent Human=E;
        Human.Creature=NAME_None;
        if(!Render(Human,27,B)||B==A)return Bad(TEXT("borrowed weapon sound"));
        return true;
    };
    E.Weapon="bow";
    if(!Match("archer","charge","draw",2.5f)||!Match("archer","wind","heavy",.46f,.09f)||
        !Match("archer","fire","heavy",.46f,.09f)||!RegiaYardSound::InFlight(E)||
        !Match("archer","reload","reload",.39f)||!Match("archer","wind","bash",.63f,.225f)||
        !Match("archer","impact","bash",.63f,.225f)||RegiaYardSound::InFlight(E))return Bad(TEXT("archer"));
    E.Spell="spark";
    if(!Match("archer","charge","cast",.54f,.54f*.59f)||!Match("archer","cast","cast",.54f))return false;
    E.Spell=NAME_None;E.Weapon="axe";
    if(!Match("hound","swing","light",.82f)||!Match("hound","miss","light",.82f)||
        !Match("hound","impact","heavy",1.17f)||RegiaYardSound::InFlight(E))return Bad(TEXT("bite"));
    E.Spell="flame";
    if(!Match("hound","cast","cast",.8f)||!RegiaYardSound::InFlight(E))return Bad(TEXT("kiln breath"));
    Previous.Reset();
    for(const FName Id:Roster)
    {
        E=FYardEvent{};
        E.Creature=Id;E.Actor=1;E.Target=0;E.Pan=.81f;E.Distance=263.f;E.Seed=1150;
        const bool Keeper=Id=="keeper";
        if(!Keeper&&Id!="lion")
        {
            E.Kind="awaken";
            if(Render(E,27,A)||!A.IsEmpty())return Bad(TEXT("unexpected awakening"));
            continue;
        }
        if(!Sample("awaken")||A.Num()!=2*FMath::RoundToInt(Rate*1.04f)||A==Previous||
            Power(A,1)<=Power(A,0)||!Render(E,28,B)||B==A)return Bad(TEXT("awakening"));
        Previous=A;
        E.Action="heavy";E.Weapon="mace";E.Shield="kite";
        if(!Render(E,27,B)||B!=A)return Bad(TEXT("awakening during attack"));
        const float Light=1.f/(Keeper?.92f:1.04f),Heavy=1.46f*Light;
        if(!Match(Id,"wind","light",Light,.425f*Light)||!Match(Id,"swing","light",Light,.425f*Light)||
            !Match(Id,"swing","heavy",Heavy,.575f*Heavy)||!Match(Id,"impact","heavy",Heavy,.575f*Heavy)||
            !Match(Id,"miss","heavy",Heavy,.575f*Heavy)||!Match(Id,"block","heavy",Heavy,.575f*Heavy)||
            RegiaYardSound::InFlight(E)||!Match(Id,"parry","light",Light,.425f*Light)||
            !Match(Id,"dodge","dodge",.51f))return Bad(TEXT("crossing melee"));
        if(Keeper&&(!Match(Id,"wind","bash",.63f,.225f)||!Match(Id,"impact","bash",.63f,.225f)))
            return Bad(TEXT("lamp bash"));
        E.Spell=Keeper?"storm":"frost";
        const float Duration=Keeper?1.47f:.8f,Contact=Duration*(Keeper?.76f:.59f);
        if(!Match(Id,"charge","cast",Duration,Contact)||!Match(Id,"cast","cast",Duration,Contact)||
            !Match(Id,"miss","cast",Duration,Contact)||RegiaYardSound::InFlight(E)==Keeper)
            return Bad(TEXT("crossing spell"));
        E=FYardEvent{};
        E.Weapon="sword";E.Action="light";E.VictimCreature=Id;
        if(!Sample("block"))return false;
        E.VictimCreature=NAME_None;
        if(!Render(E,27,B)||B==A)return Bad(TEXT("crossing defence"));
    }
    Report+=FString::Printf(TEXT("Hunt audio cases=%d distinct=1 timing=1\n"),Cases-Original);
    return true;
}

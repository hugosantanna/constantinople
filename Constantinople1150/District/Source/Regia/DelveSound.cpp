#include "DelveSound.h"
#include "DelveView.h"
#include "Yard.h"
#include "YardAudio.h"

// The vault produces contacts per target. The sound of a swing belongs
// to the stroke: one leading material and one body fall can carry an
// entire sweep. A blow received by the player has a separate priority.
namespace RegiaDelveSound
{
enum EVoice : uint8
{
    Incoming,Outgoing,Warning,BowShot,Spell,Motion,Evasion,Floor,Fall,Drink,Iron,Bell,End,Current,Ice,Preparation,Count
};

struct FSlot
{
    FYardEvent Event;
    float Ready=0.f,Due=0.f,Until=0.f;
    int32 Priority=0;
};

static bool Bow(FName Id)
{
    return Id=="bow"||Id=="longbow"||Id=="crossbow";
}

static FName Magic(FName Id)
{
    if(Id=="fire")return "flame";
    if(Id=="shock")return "spark";
    if(Id=="spark"||Id=="flame"||Id=="frost"||Id=="storm"||Id=="ward"||Id=="mend")return Id;
    return NAME_None;
}

// Keep the last material and weapon for a just-removed body. Never retain
// the pointer from FDelveEnemy across a view update, or substitute the
// nearest live foe for a different ID that died earlier in the sweep.
struct FBody
{
    int32 Id=INDEX_NONE;
    FName Creature,Weapon,Shield,Material,Action;
    FVector Feet=FVector::ZeroVector;
    bool Boss=false;

    void Read(const FYard& Game,const FYardFighter& F,int32 Key,bool Leader)
    {
        Id=Key;Boss=Leader;
        Creature=F.Creature;Weapon=F.Weapon();Shield=F.Shield();Feet=F.Feet;
        Action=F.Action.Kind;
        const auto* Item=Game.Items.Find(F.Gear.FindRef("torso"));
        if(Item)Material=Item->Type;
        else if(Creature=="sentinel")Material="plate";
        else if(Creature=="keeper")Material="mail";
        else Material=NAME_None;
    }
};

struct FBatch
{
    static constexpr int32 Limit=3;
    FYardEvent Events[Limit];
    TArray<int32,TInlineAllocator<8>> Interrupted;
    int32 Num=0;
};

struct FDirector
{
    FBody Hero,Bodies[8],Retired[8];
    FSlot Slots[Count];
    FName LastMagic;
    FName Stroke;
    int32 Beat=INDEX_NONE;
    float Draw=-1.f,StrokeAt=-1.f;
    int32 Seen=INDEX_NONE;
    EDelvePhase Phase=EDelvePhase::Ready;
    float Previous=-1.f,Time=0.f,Credit=3.f,Transient=0.f,LastCast=-5.f;
    FVector Right=FVector::RightVector;

    const FBody* Body(int32 Id) const
    {
        if(Id==0)return &Hero;
        if(Id>0)for(const auto& B:Bodies)if(B.Id==Id)return &B;
        if(Id>0)for(const auto& B:Retired)if(B.Id==Id)return &B;
        return nullptr;
    }

    void Read(const FYard& Game,const FDelveView& V)
    {
        Hero.Read(Game,Game.Fighters[0],0,false);
        Right=Game.View.Quaternion().GetRightVector().GetSafeNormal2D();
        // Positive stable IDs also distinguish simultaneous preparations
        // in FYardAudio's cancellation rules.
        for(int32 I=0;I<8;++I)
        {
            Retired[I]=Bodies[I];
            Bodies[I].Id=INDEX_NONE;
        }
        int32 N=0;
        for(const auto& Target:V.Enemies)
        {
            if(N==8)break;
            if(!Target.Body||Target.Id<=0)continue;
            Bodies[N++].Read(Game,*Target.Body,Target.Id,Target.Boss);
        }
    }

    FYardEvent Describe(const FDelvePulse& P) const
    {
        FYardEvent E;
        const FBody* A=Body(P.Actor);
        const FBody* B=Body(P.Target);
        E.Actor=P.Actor;E.Target=P.Target;E.Seed=P.Serial;E.Clock=P.Time;
        E.Type=P.Type;
        E.Damage=FMath::Max(0.f,P.Amount);
        if(A)
        {
            E.Weapon=A->Weapon;E.Creature=A->Creature;
            E.Action=A->Action=="heavy"||A->Action=="bash"?A->Action:FName("light");
        }
        if(E.Weapon.IsNone())E.Weapon=P.Type=="crush"||P.Type=="slam"?"mace":
            P.Type=="pierce"?"spear":P.Type=="arrow"?"bow":"sword";
        if(B)
        {
            E.VictimCreature=B->Creature;
            E.Material=B->Material;
            E.Shield=B->Shield;
        }

        // The overhead lens can be several metres above the action.
        // Measure the ground plane from the hero, using camera right for
        // the stereo image. Incoming hits retain the attacker's bearing.
        E.At=P.At;
        const bool OnHero=P.Target==0&&P.Actor>0&&P.Kind!="landing";
        FVector D=((OnHero&&A)?A->Feet:P.At)-Hero.Feet;
        if(D.ContainsNaN())D=FVector::ZeroVector;
        if(D.IsNearlyZero()&&!P.Direction.ContainsNaN())
            D=P.Direction.GetSafeNormal2D()*(OnHero?-105.:24.);
        const float Range=float(D.Size2D());
        E.Pan=FMath::Clamp(float(FVector::DotProduct(D,Right))/FMath::Max(110.f,Range),-.93f,.93f);
        E.Distance=FMath::Min(870.f,Range*.71f);
        return E;
    }

    void Queue(EVoice Voice,const FYardEvent& E,int32 Priority,float Delay=0.f,float Life=.096f)
    {
        auto& S=Slots[Voice];
        if(Time<S.Ready&&!(E.Kind=="parry"&&S.Event.Kind!="parry"))return;
        if(S.Priority&&S.Until>=Time&&(Priority<S.Priority||
           (Priority==S.Priority&&E.Damage<=S.Event.Damage)))return;
        S.Event=E;S.Priority=Priority;S.Due=Time+Delay;S.Until=Time+Life;
    }

    void StopTell(int32 Id)
    {
        if(Slots[Warning].Event.Actor==Id)Slots[Warning].Priority=0;
    }

    FName Rhythm(bool Heavy)const
    {
        if(Heavy)return "vault_heavy";
        if(Beat==FDelveStride::Reverse)return "vault_reverse";
        return Beat==FDelveStride::Finish?"vault_finish":"vault_open";
    }

    // Follow the accepted pose, never the button. A frozen clock can show
    // the same pose on many audio ticks. Consume starts even while muted.
    void Gesture(const FYardFighter& H,const FDelveView& V,bool Audible,FBatch& Out)
    {
        const auto& A=H.Action;
        Beat=V.Footwork.Beat;
        const bool Heavy=A.Kind=="heavy";
        const bool Ahead=V.Phase==EDelvePhase::Fight&&H.HP>0.f&&!A.Fired&&
            (Heavy||A.Kind=="light")&&!Bow(H.Weapon())&&
            FMath::IsFinite(A.Contact)&&A.Elapsed>=0.f&&A.Elapsed<A.Contact;
        const bool Start=Ahead&&(Draw<0.f||A.Elapsed<Draw);
        if(!Ahead||Start)
        {
            if(Audible&&Draw>=0.f)Out.Interrupted.AddUnique(0);
            Slots[Preparation].Priority=0;
        }
        Draw=Ahead?A.Elapsed:-1.f;
        if(!Audible||!Start||A.Contact-A.Elapsed<.04f)return;
        FYardEvent E;
        E.Kind="wind";E.Actor=0;E.Target=0;E.Weapon=Hero.Weapon;E.Action=A.Kind;
        E.Resource=Rhythm(Heavy);
        // For a preparation, Duration is the whole draw and Contact is
        // what remains. The mixer can enter midway through that gesture.
        E.Seed=Seen;E.Clock=V.Clock;E.Contact=A.Contact-A.Elapsed;E.Duration=A.Contact;
        if(!A.Heading.ContainsNaN())E.Pan=.24f*float(FVector::DotProduct(A.Heading,Right));
        Queue(Preparation,E,62,0.f,.049f);
    }

    // The room keeps its visual pulses after the door opens. Require the
    // transition as well as the receipt so a rebuilt stage cannot re-award
    // a bag, or announce a bank when a write failed. A new hall starts on
    // a fresh clock and director. Never occupy the Keeper's bell slot.
    void Expedition(const FDelvePulse& P,const FDelveView& V,float Dt)
    {
        if(V.Help||V.SaveFailed)return;
        FYardEvent E;
        E.Target=0;E.Seed=P.Serial;E.Clock=P.Time;
        if(P.Kind=="iron")
        {
            if(Phase!=EDelvePhase::Fight||V.Phase!=EDelvePhase::Offer||V.Found.Iron<=0)return;
            E.Kind="crypt_pack";
            if(V.Found.Trophies>0)E.Resource="trophy";
            else if(V.Found.Amber>0)E.Resource="amber";
            // The final guardian's shell, bell or stone hits at 0.61,
            // 0.9 and 1.18 s. Settle its trophy after the last of these.
            const float Delay=V.Found.Trophies>0&&Slots[Fall].Priority?1.28f:.24f;
            Slots[Iron]=FSlot{}; // A fast clear can beat the entry cooldown.
            Queue(Iron,E,29,Delay,Delay+.3f);
        }
        else if(P.Kind=="escape")
        {
            if(Phase!=EDelvePhase::Offer||V.Phase!=EDelvePhase::Won)return;
            E.Kind="crypt_bank";
            Queue(End,E,109,0.f,.32f);
        }
        else if(Phase==EDelvePhase::Ready&&V.Phase==EDelvePhase::Fight&&
            P.Time==0.f&&V.Clock<=Dt+.001f&&(V.Room.Index>0||V.Room.Depth>1))
        {
            E.Kind=V.Room.Treasure?"crypt_coffer":"crypt_bell";
            Queue(Iron,E,47,0.f,.09f);
        }
    }

    void Handle(const FDelvePulse& P,float Age,const FYardAction& Pose)
    {
        const auto K=P.Kind,T=P.Type;
        auto E=Describe(P);
        if(K=="tell")
        {
            if(P.Actor<=0)return;
            E.Kind="wind";
            const bool Bell=T=="storm"||T=="echo";
            E.Action=Bell?"cast":T=="slam"||T=="lunge"?"heavy":"light";
            if(T=="arrow"&&!Bow(E.Weapon))E.Weapon="bow";
            if(Bell)E.Spell="storm";
            const float Span=P.Amount>0.f?P.Amount:T=="slam"?.62f:Bell?.83f:.36f;
            if(Span-Age<.075f)return;
            E.Contact=FMath::Min(2.4f,Span-Age);
            E.Duration=E.Contact+.31f;
            E.Damage=0;
            const auto* A=Body(P.Actor);
            const int32 Rank=(A&&A->Boss?91:72)+(Bell?4:T=="slam"?2:0)-int32(E.Distance*.013f);
            Queue(Warning,E,Rank,0.f,.055f);
            return;
        }

        // Match the bus's cancellation of wind-ups that already started.
        // Guard, parry and evade keep the attacker in Actor. An arrow can
        // arrive during its archer's *next* draw, which should keep playing.
        const bool Contact=K=="hit"||K=="crit"||K=="guard"||K=="parry"||K=="break";
        if(K=="swing"||K=="shot"||K=="cast"||K=="landing"||
           ((Contact||K=="evade")&&E.Creature!="archer"))StopTell(P.Actor);
        if(K=="kill"||K=="break"||K=="stagger"||K=="ice")StopTell(P.Target);
        if(K=="stagger")return; // let the underlying hit play in its own material
        if(K=="ice"||K=="shatter"||K=="thaw")
        {
            E.Kind=K;E.Spell="frost";E.Damage=0;
            Queue(Ice,E,K=="shatter"?74:K=="ice"?54:30,K=="ice"?.043f:.014f,.148f);
            return;
        }
        if(K=="kill")
        {
            E.Kind="down";E.Actor=P.Target;E.Target=P.Actor;
            E.Creature=E.VictimCreature;E.VictimCreature=NAME_None;
            const auto* Dead=Body(P.Target);
            if(Dead)E.Weapon=Dead->Weapon;
            // Let the contact speak first. In a pack the largest shell
            // carries the fall without a separate scream for each kill.
            Queue(Fall,E,P.Target==0?111:Dead&&Dead->Boss?90:61,.045f,.235f);
            return;
        }
        if(Contact)
        {
            // A lethal cut has a kill in place of the separate break
            // event. Let its first impact own the board crack. On a
            // surviving target both requests share one outgoing slot.
            const bool Through=P.BrokeGuard&&P.Actor==0&&P.Time==StrokeAt&&!Stroke.IsNone();
            const bool Defence=Through||K=="guard"||K=="parry"||K=="break";
            E.Kind=Through?"break":K=="guard"?"block":Defence?K:FName("impact");
            E.Critical=K=="crit";
            // A cleave has one body and one recovery, even if it sweeps
            // through several opponents. Misses keep the empty air stroke.
            if(P.Actor==0&&P.Target>0&&P.Time==StrokeAt&&!Stroke.IsNone())
            {
                E.Resource=Stroke;
                E.Action=Stroke=="vault_heavy"?"heavy":"light";
                E.Duration=Pose.Duration;E.Contact=Pose.Contact;
            }
            else if(Defence&&P.Actor>0&&P.Target==0&&!Bow(E.Weapon)&&!Bow(Hero.Weapon)&&
                    (T=="cut"||T=="crush"||T=="pierce"))
            {
                const bool Wood=Hero.Weapon=="spear"||Hero.Weapon=="staff"||Hero.Weapon=="froststaff";
                E.Resource=Wood&&E.Shield.IsNone()?"vault_haft":"vault_guard";
                if(P.InterruptedStroke=="heavy")E.Action="heavy";
            }
            auto& Air=Slots[Motion];
            if(!E.Resource.IsNone()&&Air.Event.Actor==P.Actor&&Air.Event.Clock==P.Time)
                Air.Priority=0;
            if(!Defence)
            {
                E.Spell=Magic(T);
                if(T=="shock"&&(E.Creature=="keeper"||
                   (LastMagic=="storm"&&P.Actor==0&&Time-LastCast<1.27f)))E.Spell="storm";
            }
            const int32 Rank=K=="parry"?112:E.Kind=="break"?108:E.Critical?97:K=="guard"?89:84;
            Queue(P.Target==0?Incoming:Outgoing,E,Rank+(P.Target==0?8:0));
            return;
        }
        if(K=="current")
        {
            // One receding crackle after the main transient, even when
            // both banks conduct. Keep the incoming warning above it.
            E.Kind="rill";E.Spell="spark";E.Damage=0;
            Queue(Current,E,37,.064f,.29f);
            return;
        }
        if(K=="landing")
        {
            E.Kind="impact";E.Material="stone";E.VictimCreature=NAME_None;
            E.Spell=T=="shock"||T=="echo"?FName("storm"):Magic(T);
            E.Action="heavy";E.Distance+=183.f;
            Queue(Floor,E,68,0.f,.081f);
            return;
        }
        if(K=="swing")
        {
            E.Kind="swing";
            if(P.Actor==0&&!Bow(E.Weapon))
            {
                StrokeAt=P.Time;
                Stroke=Rhythm(P.Amount>=2.f);
                E.Resource=Stroke;E.Action=P.Amount>=2.f?"heavy":"light";
                E.Duration=Pose.Duration;E.Contact=Pose.Contact;
            }
            Queue(Motion,E,P.Actor==0?64:49,0.f,.059f);
            return;
        }
        if(K=="dodge"||K=="evade")
        {
            E.Kind=K=="dodge"?"dodge":"miss";
            E.Spell=Magic(T);
            if(K=="dodge"&&P.Actor==0)
            {
                E.Resource="vault_roll";E.Action="dodge";
                const bool Rolling=Pose.Kind=="dodge"&&Pose.Duration>0.f;
                E.Duration=Rolling?Pose.Duration:FDelveStride::EvadeTime;
                E.Contact=E.Duration-(Rolling?Pose.Elapsed:Age);
                if(!P.Direction.ContainsNaN())
                    E.Pan=.61f*float(FVector::DotProduct(P.Direction.GetSafeNormal2D(),Right));
            }
            else if(K=="dodge")E.Material="stone";
            Queue(Evasion,E,K=="dodge"?82:75,0.f,.075f);
            return;
        }
        if(K=="heal"&&T=="red")
        {
            E.Kind="drink";E.Resource="red";
            Queue(Drink,E,68,0.f,.23f);
            return;
        }
        if(K=="shot"&&Bow(T))
        {
            E.Kind="fire";E.Weapon=T;
            if(P.Actor==0)
            {
                // A hit or reload can replace the firing pose before this tick.
                // All five fan pulses share one string and one BowShot slot.
                E.Resource=P.ShotKind;
                E.Action=P.ShotKind.IsNone()?"light":"heavy";
            }
            Queue(BowShot,E,P.Actor==0?79:73,0.f,.076f);
            return;
        }
        if(K=="flare")
        {
            // One bloom just behind the sword impact. Secondary bodies
            // contribute their ordinary quieter contacts to the same mix.
            E.Kind="cast";E.Spell="flame";E.Action="cast";E.Damage=0.f;
            Queue(Spell,E,71,.047f,.16f);
            return;
        }
        if(K=="cast"||K=="shot"||K=="heal")
        {
            E.Spell=Magic(T);
            if(E.Spell.IsNone())return;
            if(P.Actor==0){LastCast=Time;LastMagic=E.Spell;}
            E.Kind=T=="mend"?"heal":"cast";E.Action="cast";
            // A spell and its projectile, or a mend and its health pulse,
            // describe a single release even across two presentation ticks.
            Queue(Spell,E,P.Actor==0?83:70);
            return;
        }
        if(K=="ring")
        {
            // Use the Keeper's bronze toll at the entrance to the last room.
            E.Kind="cast";E.Creature="keeper";E.Action="ring";
            E.Distance=0.f;E.Pan*=.41f;
            Queue(Bell,E,114,0.f,.26f);
        }
        else if(K=="iron")
        {
            // A handful of loose mail links, on the quieter preview bus.
            E.Kind="fitting";E.Resource="gloves";
            Queue(Iron,E,29,.072f,.27f);
        }
        else if(K=="escape")Finish(true,P.Serial);
    }

    void Finish(bool Success,int32 Seed)
    {
        FYardEvent E;
        // A short ascending fifth at the exit. There is no yard crowd
        // beneath the vault. A fall ends lower, after the body reaches stone.
        E.Kind=Success?"learn":"lose";E.Seed=Seed;
        E.Clock=Previous;
        Queue(End,E,109,Success?0.f:.218f,.51f);
    }

    void Dispatch(FBatch& Batch)
    {
        // Independent cooldowns let a perfect parry cut through ordinary
        // hits. Share one transient window across the two sides so even
        // simultaneous blows resolve as two impacts, never a clipped pair.
        constexpr float Interval[]={.079f,.071f,.122f,.083f,.138f,.107f,.119f,.152f,.21f,.39f,.264f,.86f,1.22f,.36f,.139f,.075f};
        static_assert(UE_ARRAY_COUNT(Interval)==Count);
        for(int32 I=0;I<Count;++I)
            if(Slots[I].Until<Time)Slots[I].Priority=0;
        auto& Slam=Slots[Floor];
        if(Slam.Priority)
        {
            for(int32 I=Incoming;I<=Outgoing;++I)
            {
                const auto& S=Slots[I];
                if((S.Priority||S.Ready>Time)&&S.Event.Actor==Slam.Event.Actor&&
                    FMath::Abs(S.Event.Clock-Slam.Event.Clock)<.069f)Slam.Priority=0;
            }
        }
        while(Batch.Num<FBatch::Limit)
        {
            int32 Best=INDEX_NONE;
            for(int32 J=0;J<Count;++J)
            {
                const auto& S=Slots[J];
                if(!S.Priority||Time<S.Due)continue;
                if((J==Incoming||J==Outgoing||J==Floor)&&Time<Transient)continue;
                if(Credit<1.f&&(S.Priority<106||Credit<0.f))continue;
                if(Best==INDEX_NONE||S.Priority>Slots[Best].Priority)Best=J;
            }
            if(Best==INDEX_NONE)break;
            auto& S=Slots[Best];
            S.Priority=0;
            if(Best==Warning||Best==Preparation||S.Event.Resource=="vault_roll")
            {
                S.Event.Contact-=Time-S.Due;
                if(S.Event.Contact<(Best==Warning?.075f:.04f))continue;
                if(Best==Warning)S.Event.Duration=S.Event.Contact+.31f;
            }
            if(Best==Incoming||Best==Outgoing||Best==Floor)Transient=Time+.029f;
            // A cleave can select different bodies for the audible hit
            // and the fall. Only the same hound on this stroke overlaps.
            auto& Drop=Slots[Fall];
            if(Best==Outgoing&&S.Event.Kind=="impact"&&!S.Event.Resource.IsNone()&&
               S.Event.VictimCreature=="hound"&&Drop.Priority&&
               Drop.Event.Actor==S.Event.Target&&Drop.Event.Clock==S.Event.Clock)
                Drop.Event.Resource="vault_hound_fall";
            S.Ready=Time+Interval[Best];Credit-=1.f;
            Batch.Events[Batch.Num++]=S.Event;
        }
    }

    FBatch Step(const FYard& Game,const FDelveView& V,float Dt)
    {
        FBatch Result;
        if(!FMath::IsFinite(V.Clock))return Result;
        if(Previous>=0.f&&V.Clock<Previous-.001f)*this=FDirector{};
        const bool Combat=V.Phase==EDelvePhase::Fight;
        // On the expedition offer use presentation time alone. Taking
        // the larger of it and each quantized simulation step would play
        // the bag early above 120 Hz, on top of the last hit.
        const bool Offer=V.Expedition&&V.Phase==EDelvePhase::Offer;
        const float Elapsed=Previous<0.f?0.f:Offer?Dt:FMath::Max(V.Clock-Previous,Combat?0.f:Dt);
        Time+=Elapsed;
        Previous=V.Clock;
        Credit=FMath::Min(3.f,Credit+Elapsed*13.f);
        const bool Audible=Game.Sound&&Game.Active()&&Game.Page!="pause";
        if(Audible)Read(Game,V);
        Gesture(Game.Fighters[0],V,Audible,Result);
        Stroke=NAME_None;
        for(const auto& P:V.Pulses)
        {
            if(P.Serial<=Seen)continue;
            if(!FMath::IsFinite(P.Time)){Seen=P.Serial;continue;}
            if(P.Time>V.Clock+.001f)break;
            Seen=P.Serial;
            if(!Audible||!FMath::IsFinite(P.Amount)||P.At.ContainsNaN())continue;
            const float Age=FMath::Max(0.f,V.Clock-P.Time);
            if(Age<=.181f)
            {
                if(P.Kind=="flare"||P.Kind=="arc"||P.Kind=="landing")Stroke=NAME_None;
                if(P.Kind=="kill"||P.Kind=="break"||P.Kind=="stagger"||P.Kind=="ice")
                    Result.Interrupted.AddUnique(P.Target);
                if(V.Expedition&&P.Actor==0&&(P.Kind=="iron"||P.Kind=="escape"||P.Kind=="ring"))
                    Expedition(P,V,Dt);
                else Handle(P,Age,Game.Fighters[0].Action);
            }
        }
        if(!Audible)
        {
            // Consume the serials while muted. No catch-up chorus when the
            // player enables sound or returns from the pause menu.
            for(auto& S:Slots)S=FSlot{};
            Credit=3.f;Transient=Time;LastMagic=NAME_None;LastCast=-5.f;
            Phase=V.Phase;
            return Result;
        }
        if(!Combat)Slots[Warning].Priority=0;
        if(V.Expedition&&Slots[Iron].Priority&&(V.Help||V.Phase!=EDelvePhase::Offer)&&
            Slots[Iron].Event.Kind=="crypt_pack")
            Slots[Iron].Priority=0;
        if(V.Phase!=Phase)
        {
            if(V.Phase==EDelvePhase::Won&&!V.Expedition)Finish(true,Seen);
            if(V.Phase==EDelvePhase::Fallen)Finish(false,Seen);
        }
        Phase=V.Phase;
        Dispatch(Result);
        return Result;
    }
};
}

struct FDelveSoundState : RegiaDelveSound::FDirector
{
    TWeakPtr<FYardAudio> Bus;
};

void FDelveSound::Update(UWorld* World,FYard& Game,const FDelveView& V,float Dt)
{
    if(!Game.Audio||!FMath::IsFinite(Dt)||!FMath::IsFinite(V.Clock))return;
    if(State&&State->Bus.Pin().Get()!=Game.Audio.Get())Release();
    if(!State)
    {
        State=MakeShared<FDelveSoundState>();
        State->Bus=Game.Audio;
    }
    if(V.Clock<State->Previous-.001f)Game.Audio->Release();
    const float Delta=FMath::Clamp(Dt,0.f,.25f);
    const auto Batch=State->Step(Game,V,Delta);
    for(int32 Actor:Batch.Interrupted)Game.Audio->InterruptWind(Actor);
    for(int32 I=0;I<Batch.Num;++I)Game.Audio->Play(World,Batch.Events[I]);
    // The regular yard bus owns the heartbeat, stamina, low mana, device
    // volume, voice limits, warm-up and native recording. Submit each event
    // there once without adding it to the combat simulation's event list.
    Game.Audio->Update(World,Game,Delta);
}

void FDelveSound::Release()
{
    if(State)
    {
        if(auto Bus=State->Bus.Pin())Bus->Release();
        State.Reset();
    }
}

// Run the production selector and dry native renderer without a world,
// committing a hit or requesting a sound device.
bool FDelveSound::Verify(FString& Report)
{
    using namespace RegiaDelveSound;
    FYard Game;
    Game.Page="arena";Game.Phase="fight";
    auto& Hero=Game.Fighters[0];
    Hero.Gear.Add("weapon","axe");
    Hero.Gear.Add("shield","buckler");
    Hero.Gear.Add("torso","mail");
    Game.Items.Add("mail").Type="mail";
    Game.Items.Add("lamellar").Type="plate";
    FDelveView V;
    V.Game=&Game;V.Phase=EDelvePhase::Fight;
    FYardFighter Foes[8];
    for(int32 I=0;I<8;++I)
    {
        Foes[I].Creature=I==7?"keeper":"sentinel";
        Foes[I].Gear.Add("weapon","mace");
        Foes[I].Gear.Add("torso","lamellar");
        Foes[I].Feet=FVector(120,I==7?167:-163,0);
        auto& Target=V.Enemies.AddDefaulted_GetRef();
        Target.Id=21+I;Target.Body=&Foes[I];Target.Boss=I==7;
    }
    int32 Serial=0,Checks=0,Peak=0;
    auto Add=[&](FName Kind,FName Type,int32 From,int32 To,float Amount=0.f)
    {
        auto& P=V.Pulses.AddDefaulted_GetRef();
        P.Kind=Kind;P.Type=Type;P.Actor=From;P.Target=To;
        P.At=To>=21&&To<=28?Foes[To-21].Feet:Hero.Feet;
        P.Serial=Serial++;P.Time=V.Clock;P.Amount=Amount;
    };
    bool OK=true;
    auto Check=[&](bool Condition)
    {
        ++Checks;
        if(!Condition){OK=false;Report.Appendf(TEXT("FAILED Vault audio check %d\n"),Checks);}
    };
    FDirector Logic;
    auto Next=[&](float Advance)
    {
        V.Clock+=Advance;
        return Logic.Step(Game,V,Advance);
    };
    auto Dry=[&](const FYardEvent& E)
    {
        TArray<int16> PCM;
        if(!FYardAudio::Render(E,3,PCM))return false;
        bool Stereo=false;
        int32 Max=0;
        for(int32 I=0;I+1<PCM.Num();I+=2)
        {
            Stereo|=PCM[I]!=PCM[I+1];
            Max=FMath::Max(Max,FMath::Max(FMath::Abs(int32(PCM[I])),FMath::Abs(int32(PCM[I+1]))));
        }
        Peak=FMath::Max(Peak,Max);
        return Max>480&&Max<13000&&Stereo;
    };
    // Eight bodies struck, eight falls. The critical contact and the
    // keeper's fall survive with distinct placement and stable IDs.
    for(int32 I=0;I<8;++I)
    {
        Add(I==6?"crit":"hit","cut",0,21+I,18.f+I);
        Add("kill","cut",0,21+I);
    }
    auto Out=Next(0.f);
    const auto& Hit=Out.Events[0];
    Check(Out.Num==1&&Hit.Kind=="impact"&&Hit.Target==27&&Hit.Material=="plate"&&Hit.Critical);
    Check(Hit.Pan<0.f&&Hit.Weapon=="axe"&&Dry(Hit));
    Check(Next(.02f).Num==0);
    Out=Next(.04f);
    Check(Out.Num==1&&Out.Events[0].Actor==28&&Out.Events[0].Kind=="down"&&
        Out.Events[0].Creature=="keeper"&&Out.Events[0].Pan>0.f&&Dry(Out.Events[0]));
    Check(Next(.33f).Num==0);

    Add("tell","cut",21,0,.31f);
    Add("tell","storm",28,0,.83f);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Actor==28&&Out.Events[0].Kind=="wind"&&
          Out.Events[0].Spell=="storm"&&FMath::Abs(Out.Events[0].Contact-.82f)<.0001f&&Dry(Out.Events[0]));
    Add("hit","cut",21,0,9);
    Add("guard","crush",22,0,11);
    Add("parry","crush",28,0);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Kind=="parry"&&Out.Events[0].Shield=="buckler"&&
        Out.Events[0].Material=="mail"&&Dry(Out.Events[0]));

    Next(.33f);Add("tell","echo",28,0,1.01f);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Actor==28&&Out.Events[0].Kind=="wind"&&
          Out.Events[0].Spell=="storm"&&FMath::Abs(Out.Events[0].Contact-1.f)<.0001f&&Dry(Out.Events[0]));
    // A contact can supersede its own pending tell within a single update.
    auto Respond=[&](FName Kind,FName Expected)
    {
        Next(.4f);Add("tell","cut",22,0,.42f);Add(Kind,"cut",22,0);
        const auto Batch=Next(.01f);
        Check(Batch.Num==1&&Batch.Events[0].Kind==Expected&&
              Batch.Events[0].Actor==22&&Batch.Events[0].Target==0);
    };
    Respond("guard","block");
    Respond("parry","parry");
    Respond("evade","miss");
    Next(.4f);Add("tell","slam",28,0,.6f);Add("parry","crush",22,0);
    Out=Next(.01f);
    Check(Out.Num==2&&Out.Events[0].Kind=="parry"&&Out.Events[0].Actor==22&&
          Out.Events[1].Kind=="wind"&&Out.Events[1].Actor==28);

    auto One=[&](FName Kind,FName Type,FName Expected)
    {
        Next(.4f);Add(Kind,Type,0,21);
        const auto Batch=Next(.01f);
        Check(Batch.Num==1&&Batch.Events[0].Kind==Expected&&Dry(Batch.Events[0]));
    };
    One("shot","crossbow","fire");
    auto Loose=[&](FName Weapon,FName Kind,int32 Arrows)
    {
        Next(.45f);
        Hero.Action.Kind=Kind.IsNone()?"heavy":"stagger";
        for(int32 I=0;I<Arrows;++I)
        {
            Add("shot",Weapon,0,21,31.f);
            V.Pulses.Last().ShotKind=Kind;
        }
        const auto Batch=Next(.01f);
        const auto& Shot=Batch.Events[0];
        Check(Batch.Num==1&&Shot.Kind=="fire"&&Shot.Weapon==Weapon&&Shot.Resource==Kind&&
              Shot.Action==(Kind.IsNone()?"light":"heavy")&&Dry(Shot)&&Next(.11f).Num==0);
        if(!Kind.IsNone())
        {
            // Identical seed, pose and gain. The technique must change the sound.
            auto Plain=Shot;Plain.Resource=NAME_None;
            TArray<int16> A,B;
            Check(FYardAudio::Render(Shot,3,A)&&FYardAudio::Render(Plain,3,B)&&
                  A.Num()==B.Num()&&A!=B);
        }
    };
    Loose("bow","volley",5);
    Loose("longbow","piercing",1);
    Loose("crossbow","breach",1);
    Loose("bow",NAME_None,1);
    Hero.Action.Kind=NAME_None;
    One("heal","red","drink");
    One("cast","ward","cast");
    One("ring",NAME_None,"cast");
    One("landing","shock","impact");
    Next(.4f);Add("current","shock",0,0,1.3f);Add("current","shock",0,0,1.3f);
    Check(Next(.012f).Num==0);
    Out=Next(.08f);
    Check(Out.Num==1&&Out.Events[0].Kind=="rill"&&Dry(Out.Events[0])&&Next(.08f).Num==0);
    Next(.4f);
    Hero.Action.Kind="dodge";Hero.Action.Duration=FDelveStride::EvadeTime;Hero.Action.Elapsed=.026f;
    Add("dodge","recover",0,0);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Kind=="dodge"&&Out.Events[0].Resource=="vault_roll"&&
          Out.Events[0].Material=="mail"&&Out.Events[0].Shield=="buckler"&&
          FMath::Abs(Out.Events[0].Contact-(Hero.Action.Duration-.026f))<.0001f&&
          Dry(Out.Events[0])&&Next(0.f).Num==0);
    Hero.Action=FYardAction{};
    Next(.4f);Add("tell","cut",21,0,.42f);Add("hit","shock",0,21,21);Add("stagger","shock",0,21);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Kind=="impact"&&Out.Events[0].Spell=="spark"&&
        Out.Interrupted.Num()==1&&Out.Interrupted[0]==21);
    Next(.41f);Add("tell","cut",22,0,.42f);Add("ice","frost",0,22);
    Out=Next(.008f);
    Check(Out.Num==0&&Out.Interrupted.Num()==1&&Out.Interrupted[0]==22);
    Out=Next(.052f);
    Check(Out.Num==1&&Out.Events[0].Kind=="ice"&&Dry(Out.Events[0]));
    Next(.45f);Add("shatter","frost",0,21);Add("thaw","frost",0,22);
    Next(.007f);Out=Next(.027f);
    Check(Out.Num==1&&Out.Events[0].Kind=="shatter"&&Dry(Out.Events[0]));
    Next(.49f);Add("thaw","frost",0,21);
    Next(.007f);Out=Next(.027f);
    Check(Out.Num==1&&Out.Events[0].Kind=="thaw"&&Dry(Out.Events[0]));
    Next(.35f);Add("cast","flame",0,21);Add("shot","flame",0,21);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Kind=="cast"&&Out.Events[0].Spell=="flame");
    Next(.35f);Add("flare","fire",0,21);Add("cinder","fire",0,22);Add("cinder","fire",0,23);
    Out=Next(.01f);Check(Out.Num==0);
    Out=Next(.05f);
    Check(Out.Num==1&&Out.Events[0].Kind=="cast"&&Out.Events[0].Spell=="flame"&&Dry(Out.Events[0]));
    Next(.35f);Add("cast","mend",0,0);Add("heal","mend",0,0);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Kind=="heal");

    // Replay a held pose, a full cleave, a cancelled counter and a
    // clean miss. A parried attacker can already be in stagger.
    Next(.41f);
    Hero.HP=100.f;
    auto& Pose=Hero.Action;
    Pose.Kind="light";Pose.Contact=.145f;Pose.Duration=.38f;Pose.Elapsed=.017f;
    V.Footwork.Beat=FDelveStride::Reverse;
    Out=Next(.017f);
    Check(Out.Num==1&&Out.Events[0].Kind=="wind"&&Out.Events[0].Resource=="vault_reverse"&&
        FMath::Abs(Out.Events[0].Contact-.128f)<.0001f&&Dry(Out.Events[0]));
    Check(Next(0.f).Num==0&&Next(0.f).Num==0);
    Pose.Elapsed=.15f;Pose.Fired=true;
    Add("swing","cut",0,0,1);
    for(int32 I=0;I<8;++I)Add("hit","cut",0,21+I,26.f-I);
    Out=Next(.134f);
    Check(Out.Num==1&&Out.Events[0].Kind=="impact"&&Out.Events[0].Resource=="vault_reverse"&&
          Dry(Out.Events[0])&&Next(0.f).Num==0);
    Next(.4f);
    Pose.Kind="heavy";Pose.Contact=.28f;Pose.Elapsed=.011f;Pose.Fired=false;
    V.Footwork.Beat=FDelveStride::Heavy;
    Out=Next(.011f);
    Check(Out.Num==1&&Out.Events[0].Resource=="vault_heavy"&&Dry(Out.Events[0]));
    Pose.Kind="stagger";
    Out=Next(.018f);
    Check(Out.Num==0&&Out.Interrupted.Contains(0));
    Next(.44f);
    Add("swing","cut",0,0,2);
    Out=Next(.012f);
    Check(Out.Num==1&&Out.Events[0].Kind=="swing"&&Out.Events[0].Action=="heavy"&&Dry(Out.Events[0]));
    Next(.4f);Add("swing","crush",23,0,2);Add("parry","crush",23,0);
    V.Pulses.Last().InterruptedStroke="heavy";
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Kind=="parry"&&Out.Events[0].Resource=="vault_guard"&&
        Out.Events[0].Action=="heavy"&&Dry(Out.Events[0]));
    Pose=FYardAction{};V.Footwork.Beat=INDEX_NONE;
    Hero.Gear.Add("weapon","staff");Hero.Gear.Add("shield",NAME_None);
    Next(.4f);Add("guard","cut",23,0,5.f);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Resource=="vault_haft"&&Dry(Out.Events[0]));
    Hero.Gear.Add("weapon","longbow");
    Next(.4f);Add("guard","cut",23,0,5.f);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Resource.IsNone());
    Hero.Gear.Add("weapon","axe");Hero.Gear.Add("shield","buckler");
    Foes[0].Creature=Foes[1].Creature="hound";
    for(int32 Victim:{21,22})
    {
        Next(.41f);Add("swing","cut",0,0,2);
        Add("hit","cut",0,21,30);Add("kill","cut",0,21,30);
        if(Victim==22)Add("crit","cut",0,22,49);
        Out=Next(.01f);
        Check(Out.Num==1&&Out.Events[0].Kind=="impact"&&Out.Events[0].Target==Victim);
        Out=Next(.06f);
        const auto& Drop=Out.Events[0];
        Check(Out.Num==1&&Drop.Kind=="down"&&Drop.Actor==21&&
            (Drop.Resource=="vault_hound_fall")==(Victim==21)&&Dry(Drop));
    }
    Foes[2].Gear.Add("shield","roundshield");
    V.Footwork.Beat=FDelveStride::Finish;
    for(bool Lethal:{false,true})
    {
        Next(.41f);Add("swing","cut",0,0,1);
        Add("crit","cut",0,23,7);
        V.Pulses.Last().BrokeGuard=true;
        Add(Lethal?"kill":"break","cut",0,23,Lethal?7.f:0.f);
        Out=Next(.01f);
        const auto& Crack=Out.Events[0];
        Check(Out.Num==1&&Crack.Kind=="break"&&Crack.Target==23&&Crack.Shield=="roundshield"&&
              Crack.Damage==7.f&&Crack.Resource=="vault_finish"&&Dry(Crack));
        Out=Next(.06f);
        Check(Lethal?(Out.Num==1&&Out.Events[0].Kind=="down"&&Out.Events[0].Actor==23):Out.Num==0);
    }
    Next(.35f);
    Game.Sound=false;
    Add("hit","pierce",21,0,40.f);
    Check(Next(.01f).Num==0);
    Game.Sound=true;Check(Next(.01f).Num==0);
    Add("iron",NAME_None,0,0);
    Check(Next(.01f).Num==0);
    V.Phase=EDelvePhase::Offer;
    Out=Logic.Step(Game,V,.083f);
    Check(Out.Num==1&&Out.Events[0].Kind=="fitting"&&Dry(Out.Events[0]));
    V.Phase=EDelvePhase::Won;
    Add("escape",NAME_None,0,0);
    Out=Next(.01f);
    Check(Out.Num==1&&Out.Events[0].Kind=="learn"&&Next(.44f).Num==0);

    // Expedition receipts are one-shot, even with retained pulses. The
    // entrance bell does not reserve the enemy's warning or attack slot.
    V.Expedition=true;
    auto Hall=[&](bool Treasure)
    {
        Logic=FDirector{};V.Pulses.Reset();V.Clock=0.f;V.Phase=EDelvePhase::Fight;
        V.Room.Index=1;V.Room.Treasure=Treasure;
        Add("ring",NAME_None,0,0);
        if(!Treasure)Add("heal","rest",0,0,16.f);
        return Next(.016f);
    };
    for(bool Treasure:{false,true})
    {
        Out=Hall(Treasure);
        Check(Out.Num==1&&Out.Events[0].Kind==(Treasure?"crypt_coffer":"crypt_bell")&&Dry(Out.Events[0]));
        Check(Next(0.f).Num==0&&Next(.02f).Num==0&&FDirector{}.Step(Game,V,.02f).Num==0);
        Add("ring",NAME_None,28,0);
        Out=Next(.01f);
        Check(Out.Num==1&&Out.Events[0].Kind=="cast"&&Out.Events[0].Creature=="keeper");
        Next(.42f);
        V.Found.Iron=2;V.Found.Amber=1;V.Found.Trophies=Treasure?0:1;
        V.Phase=EDelvePhase::Offer;Add("iron",NAME_None,0,0,2.f);
        Check(Next(.01f).Num==0&&Next(.21f).Num==0);
        Out=Next(.045f);
        const auto& Bag=Out.Events[0];
        Check(Out.Num==1&&Bag.Kind=="crypt_pack"&&Bag.Resource==(Treasure?"amber":"trophy")&&Dry(Bag));
        Check(Next(.4f).Num==0&&FDirector{}.Step(Game,V,.01f).Num==0);
        V.SaveFailed=true;Check(Next(.01f).Num==0);
        V.SaveFailed=false;V.Phase=EDelvePhase::Won;Add("escape",NAME_None,0,0);
        Out=Next(.01f);
        Check(Out.Num==1&&Out.Events[0].Kind=="crypt_bank"&&Dry(Out.Events[0]));
        Check(Next(.01f).Num==0&&FDirector{}.Step(Game,V,.01f).Num==0);
    }
    // With a live guardian fall, the trophy follows the last shell
    // impact. Let the original visual pulse expire before that cue.
    Hall(false);Next(.36f);
    V.Found.Trophies=1;V.Phase=EDelvePhase::Offer;
    Add("kill","cut",0,28);Add("iron",NAME_None,0,0,2.f);
    Check(Next(.01f).Num==0);
    Out=Next(.09f);Check(Out.Num==1&&Out.Events[0].Kind=="down");
    V.Pulses.Reset();
    for(int32 I=0;I<5;++I)Check(Next(.23f).Num==0);
    Out=Next(.06f);Check(Out.Num==1&&Out.Events[0].Kind=="crypt_pack");
    Game.Page="pause";Check(Hall(false).Num==0);
    Game.Page="arena";Check(Next(.01f).Num==0);
    V.Phase=EDelvePhase::Offer;Add("iron",NAME_None,0,0,2.f);
    Check(Next(.01f).Num==0);
    V.Help=true;Check(Next(.28f).Num==0);
    V.Help=false;Check(Next(.01f).Num==0);
    Game.Sound=false;V.Phase=EDelvePhase::Won;Add("escape",NAME_None,0,0);
    Check(Next(.01f).Num==0);
    Game.Sound=true;Check(Next(.01f).Num==0);
    Check(Game.Events.IsEmpty()&&Game.Sound&&Game.Serial==0);
    Report.Appendf(TEXT("Vault audio checks=%d peak=%d passed=%d\n"),Checks,Peak,int32(OK));
    return OK;
}

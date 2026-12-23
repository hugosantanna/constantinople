#include "Delve.h"
#include "DelveGround.h"

bool FDelve::Ranged(FName Weapon)
{
    return Weapon=="bow"||Weapon=="longbow"||Weapon=="crossbow";
}

void FDelve::Action(FYardFighter& F,FName Kind,float Duration,float Contact,FVector Heading)
{
    F.Action=FYardAction{};
    auto& A=F.Action;
    A.Kind=Kind;A.Duration=Duration;A.Contact=Contact;A.Heading=Heading;
    F.Guarding=false;F.GuardTime=0;
    F.Yaw=Heading.Rotation().Yaw;
}

bool FDelve::Advance(FYardFighter& F,float Dt)
{
    auto& A=F.Action;
    if(A.Duration<=0)return false;
    A.Elapsed=FMath::Min(A.Duration,A.Elapsed+Dt);
    A.Progress=A.Elapsed/A.Duration;
    if(!A.Fired&&A.Contact>0&&A.Elapsed>=A.Contact)
    {
        A.Fired=true;
        return true;
    }
    if(A.Progress>=1&&A.Kind!="down")
    {
        if(A.Kind=="reload")F.Reload=false;
        A=FYardAction{};
    }
    return false;
}

float FDelve::AttackTime(bool Heavy,bool Fast) const
{
    const auto& H=G.Fighters[0];
    const FName Tool=H.Weapon();
    const float Base=Tool=="crossbow"?(Heavy?.50f:.305f):
        FMath::Clamp((Heavy?.808f:.535f)/H.Stats.Speed,.29f,.96f);
    // Spend more time on the load and the finish than a quick parry answer.
    // Keep the contact fractions, the ranged release clock and the shared
    // speed control in step with the pose and the elemental follow-up cues.
    const bool Weight=Tool=="longsword"||Tool=="axe"||Tool=="mace";
    const float Span=Ranged(Tool)?1.f:Fast?1.065f:Heavy?1.17f:Weight?1.15f:1.12f;
    return Base*Span*(100.f/Tune.Speed)*(Fast?.79f:1.f);
}

namespace
{
    constexpr float HeavyContact=.51f;
    constexpr float FollowThrough=.083f;
}

float FDelve::GuardWindow() const
{
    const FName Shield=G.Fighters[0].Shield();
    return Shield=="buckler"?.215f:Shield.IsNone()?.122f:.174f;
}

bool FDelve::Recovering(const FYardAction& A,float Later)
{
    return A.Fired&&A.Elapsed+Later>=A.Contact+.042f&&A.Kind!="stagger";
}

bool FDelve::CanShatter(const FDelveFoe& E) const
{
    return E.Info.Frozen>0&&CanLink(E,E.Info.Frozen);
}

bool FDelve::CanFlare(const FDelveFoe& E) const
{
    if(E.Info.Frozen>0||G.Fighters[0].Weapon()!="emberblade")return false;
    // One last ember can burn out before the blade arrives. Price
    // the cue against the last actual tick, not the invisible tail.
    const int32 Ticks=E.Heat();
    return Ticks>0&&CanLink(E,E.Burn+(Ticks-1)*FDelveFoe::TickSpan);
}

bool FDelve::CanLink(const FDelveFoe& E,float Left) const
{
    if(E.Body.HP<=0||V.Phase!=EDelvePhase::Fight)return false;
    const auto& H=G.Fighters[0];
    const auto& A=H.Action;
    if(H.HP<=0||Keys.Block||Ranged(H.Weapon())||H.Stamina<H.Stats.Cost*1.2f)return false;
    if(A.Kind!="idle"&&!(A.Fired&&(A.Kind=="light"||A.Kind=="cast")))return false;
    // Leave a short, visible follow-through on the original hit. Conservatively
    // price the wind-up at normal speed if a counter may expire before launch.
    const float Wait=A.Kind=="idle"?0.f:FMath::Max(0.f,A.Contact+FollowThrough-A.Elapsed);
    const float Wind=AttackTime(true,H.CounterTime>Wait+2*FixedStep)*HeavyContact;
    const float Reach=H.Stats.Reach+(H.Weapon()=="spear"?102.f:19.f);
    return Left>Wait+Wind+2*FixedStep&&
        FVector::Dist2D(H.Feet,E.Body.Feet)<=Reach+E.Info.Radius&&
        DelveGround::Clear(V.Centre,H.Feet,E.Body.Feet,3,V.Room.Layout);
}

float FDelve::EvadeCost() const
{
    return G.Fighters[0].Has("slip")?12.f:17.f;
}

bool FDelve::Request(FName Kind)
{
    auto& H=G.Fighters[0];
    const FName Id=H.Weapon();
    const bool Shot=Ranged(Id),Heavy=Kind=="heavy";
    const auto& S=H.Stats;
    if(Kind=="dodge")
    {
        if(V.Evade>0)return false;
        const float Cost=EvadeCost();
        if(H.Stamina<Cost)
        {
            Hint(TEXT("Recover stamina"),TEXT("Recupere o vigor"),.63f);
            return false;
        }
        const FVector Heading=Queue=="dodge"&&!DodgeDirection.IsNearlyZero()?DodgeDirection:
            Keys.Move.IsNearlyZero()?V.Aim:Keys.Move.GetSafeNormal2D();
        const bool Rising=H.Action.Kind=="stagger";
        const float Recoil=Rising?H.Action.Progress:-1.f;
        H.Stamina-=Cost;H.LastEffort=G.Clock;H.Invulnerable=FDelveStride::Protection;
        H.Impulse=FVector::ZeroVector;H.GuardDelay=.15f;
        Action(H,"dodge",FDelveStride::EvadeTime,0,Heading);
        V.Footwork.Begin(FDelveStride::Evade,Recoil);
        V.Evade=V.EvadeMax;
        Pulse("dodge",Rising?FName("recover"):NAME_None,0,0,H.Feet,0,Heading,FDelveStride::EvadeDistance);
        V.Roll.Serial=Serial;
        V.Roll.Count=0;
    }
    else if(Kind=="red")
    {
        if(V.Flask>0||V.Flasks<=0||H.HP>=S.HP)
        {
            if(V.Flasks<=0)Hint(TEXT("No draughts left"),TEXT("Sem poções"));
            else if(H.HP>=S.HP)Hint(TEXT("At full health"),TEXT("Vida cheia"),.68f);
            return false;
        }
        Action(H,"drink",.47f,.245f,H.Facing());
    }
    else if(const auto* Art=G.Spells.Find(Kind))
    {
        if(H.Effects.FindRef("silence")>0)
        {
            Hint(TEXT("Silenced by the bell"),TEXT("O sino silenciou você"),.7f);
            return false;
        }
        if(H.Cooldowns.FindRef(Kind)>0)return false;
        if(Kind=="mend"&&H.HP>=S.HP)
        {
            Hint(TEXT("At full health"),TEXT("Vida cheia"),.68f);
            return false;
        }
        if(H.Mana<Art->Cost)
        {
            Hint(TEXT("Recover mana"),TEXT("Recupere a mana"),.7f);
            return false;
        }
        const bool Fast=Kind=="spark"||Kind=="ward";
        const bool Long=Kind=="storm"||Kind=="mend";
        Action(H,"cast",Fast?.31f:Long?.62f:.435f,Fast?.138f:Long?.365f:.228f,V.Aim);
        H.Action.Spell=Kind;
        H.Action.Target=DelveGround::Constrain(V.Centre,H.Feet+(FocusPoint-H.Feet).GetClampedToMaxSize(930),5,V.Room.Layout);
    }
    else if(Kind=="light"||Heavy)
    {
        if(H.Reload)return false;
        const float Cost=Heavy?S.Cost*1.2f:0.f;
        if(H.Stamina<Cost)
        {
            Hint(TEXT("Recover stamina"),TEXT("Recupere o vigor"),.68f);
            return false;
        }
        if(Heavy){H.Stamina-=Cost;H.LastEffort=G.Clock;}
        Counter=H.CounterTime>0;
        Finisher=!Heavy&&FDelveSequence::Steps(H)==2;
        H.CounterTime=0;
        // The crossbow pays most of its cycle after release. Other ranged
        // weapons draw while strafing. A light attack never costs stamina.
        const bool Cross=Id=="crossbow";
        const float Duration=AttackTime(Heavy,Counter);
        const float ContactTime=Cross?(Heavy?.237f:.092f):Duration*(Heavy?HeavyContact:Shot?.48f:.384f);
        Action(H,Kind,Duration,ContactTime,V.Aim);
        Drawing=Shot&&Heavy&&Keys.HeavyHeld;ReleaseDraw=false;
        PoseTarget=Shot?INDEX_NONE:V.Focus;
        V.Footwork.Begin(Shot?INDEX_NONE:Heavy?int32(FDelveStride::Heavy):Finisher?int32(FDelveStride::Finish):H.Chain);
        H.Action.Power=Tune.Power*.01f*(Heavy?1.73f:1.f)*(Counter?H.Has("riposte")?1.86f:1.53f:Finisher?1.51f:1.f);
        H.Action.Target=FocusPoint;
        H.Draw=0;
    }
    else return false;
    return true;
}

void FDelve::Player(float Dt)
{
    auto& H=G.Fighters[0];
    const auto& S=H.Stats;
    auto& A=H.Action;
    auto Cool=[Dt](float& X){X=FMath::Max(0.f,X-Dt);};
    Cool(H.Invulnerable);Cool(H.Combo);Cool(H.CounterTime);Cool(H.GuardDelay);
    Cool(V.Flask);Cool(V.Evade);Cool(StunGate);
    for(auto& Pair:H.Cooldowns)Cool(Pair.Value);
    for(auto& Pair:H.Effects)Cool(Pair.Value);
    if(H.Combo<=0)H.Chain=0;
    H.Poise=FMath::Max(0.f,H.Poise-16.f*Dt);
    if(G.Clock-H.LastEffort>.38f)
        H.Stamina=FMath::Min(S.Stamina,H.Stamina+Dt*S.StaminaRegen*(H.Guarding?.46f:1.26f));
    if(G.Clock-H.LastSpell>.85f)H.Mana=FMath::Min(S.Mana,H.Mana+Dt*S.ManaRegen);
    if(G.Clock-H.LastHurt>5.5f&&V.Phase==EDelvePhase::Fight)
        H.HP=FMath::Min(S.HP,H.HP+Dt*S.HPRegen*.57f);

    const bool Shot=Ranged(H.Weapon());
    // A quick tap still uses the normal contact clock. A held draw can
    // track and strafe, but cannot bank a free stamina refill. Lowering
    // the bow to defend has priority over releasing on the same frame.
    if(A.Kind!="heavy"||!Shot||A.Fired)Drawing=false;
    if(Drawing&&ReleaseDraw&&!Keys.Block)
    {
        // An unaffordable dodge cannot hold the string beyond release.
        Drawing=Queue=="dodge"&&Buffer>Dt&&V.Evade<=0&&H.Stamina>=EvadeCost();
    }
    const bool Drawn=Drawing&&A.Elapsed+Dt>=A.Contact;
    if(Drawing)H.LastEffort=G.Clock;
    if(Drawn)
    {
        A.Elapsed=A.Contact-.5f*Dt;
        A.Progress=A.Elapsed/A.Duration;
    }
    else if(Advance(H,Dt))Contact();
    auto* Target=Find(Chase);
    // Only a deliberate heavy can link out of a light or a cast. Use the
    // same line of sight, contact clock and range as the highlighted prompt.
    const auto* Marked=Queue=="heavy"?Find(V.Focus):nullptr;
    const bool Link=Marked&&(CanShatter(*Marked)||CanFlare(*Marked));
    bool Chasing=false;
    if(Follow&&Target&&!Link)
    {
        V.Destination=Target->Body.Feet;
        const float Gap=FVector::Dist2D(H.Feet,V.Destination);
        const float Tip=H.Weapon()=="spear"&&Queue=="heavy"?94.f:0.f;
        Chasing=Gap>(Shot?FMath::Min(940.f,S.Reach):S.Reach*.85f+Target->Info.Radius*.5f+Tip)
            ||!DelveGround::Clear(V.Centre,H.Feet,V.Destination,Shot?10.f:2.f,V.Room.Layout);
    }
    if(!Queue.IsNone()&&!Chasing)
    {
        Cool(Buffer);
        if(Buffer<=0)
        {
            Queue=NAME_None;
            if(!Repeat){Follow=false;Chase=INDEX_NONE;}
        }
    }
    // Defend on contact, or roll through most recovery frames. The part of
    // a swing before the hit still commits the player to the direction.
    const bool Recovery=Recovering(A);
    // The first part of a recoil always plays. One directional dodge
    // can then carry the resident out of the next swing. Keep the same
    // stamina price, cooldown and invulnerability as a standing roll.
    const bool Rise=A.Kind=="stagger"&&A.Elapsed+1.e-6f>=RecoveryStart;
    const bool Dodge=Queue=="dodge"&&(Rise||Recovery||Drawing||A.Kind=="idle"||A.Kind=="reload"||
        (A.Kind=="hit"&&A.Progress>.42f));
    const bool Rolling=Dodge&&Request("dodge");
    if(Rolling){Queue=NAME_None;DodgeDirection=FVector::ZeroVector;Follow=false;Chase=INDEX_NONE;}
    if(Keys.Block&&(Recovery||Drawing||A.Kind=="reload")&&!Rolling)A=FYardAction{};
    if(Drawing&&A.Kind!="heavy"){Drawing=false;H.Draw=0;}
    if(Link&&A.Fired&&A.Elapsed>=A.Contact+FollowThrough)A=FYardAction{};
    if(A.Kind=="idle")
    {
        if(H.Reload&&!Keys.Block&&Queue!="red"&&!G.Spells.Contains(Queue))
        {
            Action(H,"reload",63.5f/Tune.Speed,0,H.Facing());
        }
        else if(Keys.Block)
        {
            // Guard still owns this input during its lockout. A held
            // attack may resume only after the player lowers the guard.
            if(H.GuardDelay>0){H.Guarding=false;H.GuardTime=0;}
            else
            {
                if(!H.Guarding)
                {
                    H.GuardTime=0;
                    H.GuardWindow=GuardWindow();
                }
                H.Guarding=true;H.GuardTime+=Dt;
            }
        }
        else
        {
            if(H.Guarding)H.GuardDelay=.155f;
            H.Guarding=false;H.GuardTime=0;
            const FName Wanted=!Queue.IsNone()?Queue:Repeat&&Keys.Hold?FName("light"):NAME_None;
            if(!Wanted.IsNone()&&!Chasing&&Request(Wanted))
            {
                Queue=NAME_None;
                if(!Keys.Hold||!Repeat){Repeat=Follow=false;Chase=INDEX_NONE;}
            }
        }
    }
    if(A.Kind=="idle"||A.Kind=="reload")
    {
        const FVector Face=V.Phase==EDelvePhase::Offer&&!Keys.Move.IsNearlyZero()?Keys.Move:
            Ground&&!Keys.Block?V.Destination-H.Feet:V.Aim;
        if(!Face.IsNearlyZero())
            H.Yaw=FMath::FixedTurn(H.Yaw,float(Face.Rotation().Yaw),Dt*(Keys.Block?1510.f:1120.f));
    }
    else if(!A.Fired&&(A.Kind=="light"||A.Kind=="heavy"||A.Kind=="cast"))
    {
        // A narrow early correction makes moving bodies hittable without
        // letting an attack teleport to a target behind the player.
        if(Drawing||(A.Elapsed<A.Contact*.84f&&FVector::DotProduct(V.Aim,A.Heading)>.84))
        {
            H.Yaw=FMath::FixedTurn(H.Yaw,float(V.Aim.Rotation().Yaw),Dt*(Drawing?510.f:284.f));
            A.Heading=H.Facing();
            if(!Shot&&A.Kind!="cast")PoseTarget=V.Focus;
        }
        if(Shot&&A.Kind!="cast")H.Draw=Drawn?1.f:FMath::Clamp(A.Elapsed/A.Contact,0.f,1.f);
    }

    FVector Direction=Keys.Move;
    V.Moving=Ground||Chasing;
    if(V.Moving)
    {
        const double Distance=FVector::Dist2D(H.Feet,V.Destination);
        if(Distance<4)Ground=V.Moving=false;
        else Direction=DelveGround::Steer(V.Centre,H.Feet,V.Destination,HeroSize,V.Room.Layout);
    }
    const float Speed=H.Guarding?.57f:A.Kind=="reload"?.78f:A.Kind=="drink"?.51f:
        A.Kind=="stagger"?.07f:A.Kind=="hit"?.44f:A.Kind=="cast"?.64f:
        A.Kind=="idle"?1.f:Shot?.74f:Recovery?.91f:.48f;
    // Ease combat foot speed without slowing aim, cameras or city travel.
    const float Pace=V.Phase==EDelvePhase::Fight?1.37f:1.46f;
    FVector Velocity=Direction*S.Move*Pace*Speed;
    if(V.Moving)Velocity=Velocity.GetClampedToMaxSize(FVector::Dist2D(H.Feet,V.Destination)/Dt);
    WalkAdvance=StepAdvance=StepLeft=0;
    if(A.Kind=="dodge")
    {
        StepLeft=FDelveStride::EvadeLeft(A.Progress+Dt/A.Duration);
        StepAdvance=FDelveStride::EvadeLeft(A.Progress)-StepLeft;
        Velocity=A.Heading*(StepAdvance/Dt);
    }
    else if(!Shot&&!Keys.Plant&&(A.Kind=="light"||A.Kind=="heavy")&&!A.Fired)
    {
        const float Lunge=A.Kind=="heavy"?49.f:29.f;
        const float Push=Lunge/A.Contact*1.57f*FMath::Sin(PI*A.Elapsed/A.Contact);
        WalkAdvance=FVector::DotProduct(Velocity+H.Impulse,A.Heading)*Dt;
        StepAdvance=Push*Dt;
        StepLeft=.5f*Lunge*(1.f+FMath::Cos(PI*A.Elapsed/A.Contact));
        Velocity+=A.Heading*Push;
    }
    const FVector StepFrom=H.Feet;
    Move(H,Velocity,HeroSize,Dt);
    if(A.Kind=="dodge"&&A.Duration>0.f)V.Roll.Track(StepFrom,H.Feet,A.Progress,Dt/A.Duration);
}

#include "Delve.h"
#include "DelveGround.h"

namespace
{
    // A running attack must cover all distance beyond the planted
    // forepaws, mace or pole on the floor. Its tip cannot track a dodge.
    float PlantedReach(const FYardFighter& F)
    {
        return F.Creature=="hound"?152.f:F.Creature=="sentinel"?F.Stats.Reach:185.f;
    }

    bool RingsBell(const FDelveView& V,const FDelveFoe& E)
    {
        return E.Info.Boss&&(!V.Expedition||E.Body.Creature=="keeper");
    }

    constexpr float ShaftSpeed=885.f;
    // Preview and resolution must price the same wind-up, including
    // staggered warnings from a second attacker across the room.
    constexpr float WindScale=.0108f;
    bool FacesImpact(FVector Facing,FVector Incoming)
    {
        return FVector::DotProduct(Facing,-Incoming)>.18;
    }
    float ToContact(const FYardFighter& F,FName Kind,int32 Wind)
    {
        const float Base=Kind=="storm"?1.07f:Kind=="arrow"?.82f:Kind=="lunge"?(F.Creature=="sentinel"?.87f:.66f):
            Kind=="slam"?.83f:F.Creature=="hound"?.43f:.51f;
        return Base*(F.AwakenedAt>=0?.87f:1.f)*(F.Effects.FindRef("frost")>0?1.24f:1.f)*Wind*WindScale;
    }

    // Time of a possible hit on a stationary resident. The player can
    // still step into another lane or bring the contact forward by moving.
    float FlightTo(FVector Centre,FVector From,FVector Heading,float Range,float Speed,float Radius,FVector Feet,int32 Layout)
    {
        if(Speed<=0||!FDelve::Incoming(Centre,From,Heading,Range,Radius,Feet,Layout))return MAX_flt;
        const auto End=From+Heading.GetSafeNormal2D()*Range;
        return DelveGround::BodyTime(From,End,Feet,FDelve::HeroSize+Radius)*Range/Speed;
    }
}

// Test the same footprint at warning and at release. A column can shield a
// body even when the whole character falls within the radial danger band.
bool FDelve::InField(FVector Centre,const FDelveEnemy& Field,FVector Feet,int32 Layout)
{
    const double Gap=FVector::Dist2D(Field.Target,Feet);
    return Gap+HeroSize>=Field.Inner&&Gap<=Field.Reach+HeroSize&&
        DelveGround::Clear(Centre,Field.Target,Feet,2,Layout);
}

void FDelve::Warn(FDelveFoe& E,FName Kind)
{
    auto& F=E.Body;
    auto& W=E.Info;
    const auto& H=G.Fighters[0];
    const bool Bow=Kind=="arrow",Storm=Kind=="storm",Lunge=Kind=="lunge",Slam=Kind=="slam";
    const bool Dog=F.Creature=="hound",Awake=F.AwakenedAt>=0;
    W.Threat=Kind;W.Warning=0;W.Inner=0;
    if(Kind=="echo")
    {
        // W.Target is the original impact, even if the Keeper is pushed or
        // the resident darts behind her. Keep the attack pattern unchanged.
        W.Inner=208;W.Reach=469;W.HalfAngle=180;
        const float Contact=1.01f*(F.Effects.FindRef("frost")>0?1.24f:1.f)*Tune.Wind*WindScale;
        Action(F,"cast",Contact+.39f,Contact,W.Aim);
        F.Action.Spell="storm";F.Action.Power=Tune.Force*.01f;F.Action.Target=W.Target;
        Pulse("tell",Kind,W.Id,0,W.Target,Contact,W.Aim,W.Reach,W.HalfAngle,W.Inner);
        return;
    }
    W.Target=H.Feet;
    W.Aim=(H.Feet-F.Feet).GetSafeNormal2D();
    if(W.Aim.IsNearlyZero())W.Aim=F.Facing();
    W.Reach=Storm?(Awake?224:188):Bow?ArcherRange:Lunge?(Dog?278:335):
        F.Stats.Reach+(Slam?37.f:0.f);
    if(Lunge)
    {
        const bool Rush=V.Expedition&&W.Boss&&F.Creature=="sentinel";
        if(Rush)
        {
            W.Reach=452.f;
            Hint(TEXT("Shield rush  ·  Step to one side"),TEXT("Investida com escudo  ·  Saia da frente"),.96f);
        }
        const float Planted=PlantedReach(F);
        const float Gap=FVector::Dist2D(F.Feet,H.Feet);
        // Leave room for the forepaws or forward grip. Commit to the line
        // now. A retreat after this point cannot increase the run-up.
        const float Travel=FMath::Clamp(Gap-(Dog?141.f:Rush?135.f:170.f),0.f,W.Reach-Planted);
        const float Limit=DelveGround::WallTime(V.Centre,F.Feet,F.Feet+W.Aim*Travel,W.Radius,V.Room.Layout);
        E.RunUp=Travel*FMath::Clamp(Limit,0.f,1.f);
        W.Reach=Planted+E.RunUp;
        E.LungeEnd=F.Feet+W.Aim*W.Reach;
    }
    W.HalfAngle=Storm?180:Bow?0:Lunge?17:Slam?(W.Boss?116:80):Dog?46:58;
    const float Contact=ToContact(F,Kind,Tune.Wind);
    Action(F,Storm?"cast":Slam||Lunge?"heavy":"light",Contact+(Slam?.495f:.34f),Contact,W.Aim);
    if(Storm)F.Action.Spell="storm";
    F.Action.Power=Tune.Force*.01f;
    F.Action.Target=W.Target;
    F.GuardTime=F.Draw=0;
    Pulse("tell",Kind,W.Id,0,F.Feet,Contact,W.Aim,W.Reach,W.HalfAngle);
    ++E.Pattern;
}

void FDelve::LungeStep(FDelveFoe& E,float Dt)
{
    auto& F=E.Body;
    auto& W=E.Info;
    const bool Dog=F.Creature=="hound";
    const auto& A=F.Action;
    // The heavier two-step rush launches earlier than the shorter pounce.
    // Leave time to plant the forward leg before the mace lands.
    // Integrate by endpoints so the distance is independent of warning time.
    auto Travel=[&](float Elapsed)
    {
        const float StartFraction=F.Creature=="sentinel"?.29f:.48f;
        const float T=FMath::Clamp((Elapsed/A.Contact-StartFraction)/(.96f-StartFraction),0.f,1.f);
        return E.RunUp*T*T*(3.f-2.f*T);
    };
    const float Covered=Travel(A.Elapsed+Dt);
    const float Ahead=FVector::DotProduct(G.Fighters[0].Feet-F.Feet,W.Aim);
    const float Allow=FMath::Max(0.f,Ahead-(Dog?115.f:103.f));
    const float AdvanceCm=FMath::Clamp(Covered-Travel(A.Elapsed),0.f,Allow);
    Move(F,W.Aim*(AdvanceCm/Dt),W.Radius,Dt);
    // Stop the tip at the advertised front. If stone or a body prevented
    // the wind-up, do not stretch the weapon to make up the lost distance.
    const float Front=FVector::DotProduct(E.LungeEnd-F.Feet,W.Aim);
    W.Reach=FMath::Clamp(Front,0.f,PlantedReach(F)+(E.RunUp-Covered));
}

void FDelve::Resolve(FDelveFoe& E)
{
    auto& F=E.Body;
    auto& W=E.Info;
    const auto Kind=W.Threat;
    const auto& H=G.Fighters[0];
    const bool Boss=W.Boss,Storm=Kind=="storm",Slam=Kind=="slam",Lunge=Kind=="lunge";
    W.Threat=NAME_None;
    E.Recovery=(Boss?F.AwakenedAt>=0?.63f:.89f:Kind=="arrow"?2.32f:
        F.Creature=="hound"?1.17f:1.41f)+.062f*((E.Pattern+W.Id)%4);
    // Leave a punishable pause after each pair. The next stroke still
    // needs a full tell, sight, range and an unstaggered attacker.
    if(V.Expedition&&Boss)
    {
        const bool Awake=F.AwakenedAt>=0;
        if(F.Creature=="ferryman")E.Recovery=Lunge&&Awake?.45f:1.24f;
        if(F.Creature=="sentinel")E.Recovery=Awake&&!Slam&&!Lunge?.41f:1.51f;
    }
    if(Kind=="arrow")
    {
        Launch(W.Id,"bow",NAME_None,F.Feet+FVector(0,0,108),W.Aim,ShaftSpeed,F.Stats.Damage*F.Action.Power,ArrowSize);
        return;
    }
    if(Storm||Kind=="echo")
    {
        Pulse("landing",Storm?"shock":"echo",W.Id,0,W.Target,0,W.Aim,W.Reach,W.HalfAngle,W.Inner);
        if(InField(V.Centre,W,H.Feet,V.Room.Layout))
            Hurt(E,"shock",F.Stats.Damage*F.Action.Power*(Storm?1.13f:.92f),true,true,
                (H.Feet-W.Target).GetSafeNormal2D(),Kind);
        if(Storm&&RingsBell(V,E)&&F.AwakenedAt>=0&&H.HP>0)E.EchoDelay=.16f;
        return;
    }
    const FName Type=F.Creature=="ferryman"?FName("pierce"):
        F.Creature=="hound"?FName("cut"):FName("crush");
    // Test the very same sector as the warning, from the feet at contact.
    const FVector From=F.Feet;
    const bool Land=InArc(From,W.Aim,H.Feet,HeroSize,W.Reach,W.HalfAngle)&&
        DelveGround::Clear(V.Centre,From,H.Feet,3,V.Room.Layout);
    Pulse("swing",Type,W.Id,0,From,Slam?2:1,W.Aim,W.Reach,W.HalfAngle);
    if(Slam)
    {
        const FVector At=DelveGround::Move(V.Centre,From,W.Aim*(W.Reach*.63f),4,V.Room.Layout);
        W.Target=At;
        Pulse("landing",Type,W.Id,0,At,0,W.Aim,97);
    }
    if(Land)Hurt(E,Type,F.Stats.Damage*F.Action.Power*(Slam?1.45f:Lunge?1.22f:1.f),Slam||Lunge,
        false,FVector::ZeroVector,Kind);
    if(Slam&&RingsBell(V,E)&&F.AwakenedAt>=0&&F.Action.Kind!="stagger"&&H.HP>0)
    {
        E.EchoDelay=.16f;
    }
}

void FDelve::Brain(FDelveFoe& E,float Dt)
{
    auto& F=E.Body;
    auto& W=E.Info;
    const auto& H=G.Fighters[0];
    for(auto& Pair:F.Effects)Pair.Value=FMath::Max(0.f,Pair.Value-Dt);
    if(F.Effects.FindRef("burn")>0&&(E.Burn-=Dt)<=0)
    {
        E.Burn=FDelveFoe::TickSpan;
        Hit(E,"fire",FDelveFoe::TickHeat,1,0,F.Facing(),false,EHit::Burn);
        if(F.HP<=0)return;
    }
    E.Recovery=FMath::Max(0.f,E.Recovery-Dt);
    E.Flinch=FMath::Max(0.f,E.Flinch-Dt);
    E.FrostGate=FMath::Max(0.f,E.FrostGate-Dt);
    if(W.Frozen>0)
    {
        // Do not grant an extra step to a sub-microsecond float residue.
        if(W.Frozen<=Dt+1.e-5f)Thaw(E,false);
        else W.Frozen-=Dt;
        return;
    }
    if(G.Clock-F.LastHurt>1.2f)F.Poise=FMath::Max(0.f,F.Poise-Dt*23);
    const bool Bell=RingsBell(V,E);
    const bool Hook=V.Expedition&&W.Boss&&F.Creature=="ferryman";
    const bool Bulwark=V.Expedition&&W.Boss&&F.Creature=="sentinel";
    if(W.Boss&&F.AwakenedAt<0&&F.HP<=F.Stats.HP*.5f)
    {
        F.AwakenedAt=G.Clock;
        F.Stats.Move*=1.21f;F.Stats.Damage*=1.14f;F.Stats.Armor*=.72f;
        E.Pattern=Bulwark?0:1;
        if(Bell)
        {
            Pulse("ring",NAME_None,W.Id,0,F.Feet,0,F.Facing(),330);
            Hint(TEXT("The cracked bell rings twice"),TEXT("O sino rachado toca duas vezes"),1.54f);
        }
        else if(Bulwark)
        {
            F.Guarding=false;F.GuardTime=0;
            Hint(TEXT("Shield down. Watch for two blows"),TEXT("Escudo baixo. Cuidado com o golpe duplo"),1.86f);
        }
        else if(Hook)
            Hint(TEXT("Sidestep the hook and the next blow"),TEXT("Desvie do gancho e do próximo golpe"),1.86f);
    }
    const bool Bow=F.Creature=="archer",Dog=F.Creature=="hound",Shield=F.Creature=="sentinel";
    if(E.EchoDelay>0)
    {
        // Leave a few frames of follow-through. Stagger during that time
        // cancels the second toll just like a break during the visible cast.
        if(F.Action.Kind=="stagger")E.EchoDelay=0;
        else if((E.EchoDelay-=Dt)<=0)Warn(E,"echo");
    }
    if(W.Threat=="lunge")
    {
        LungeStep(E,Dt);
        if(Advance(F,Dt))Resolve(E);
        else W.Warning=FMath::Clamp(F.Action.Elapsed/F.Action.Contact,0.f,1.f);
        return;
    }
    if(Advance(F,Dt))Resolve(E);
    if(F.Action.Kind!="idle")
    {
        if(!W.Threat.IsNone())
        {
            W.Warning=FMath::Clamp(F.Action.Elapsed/F.Action.Contact,0.f,1.f);
            if(Bow)F.Draw=W.Warning;
        }
        Move(F,FVector::ZeroVector,W.Radius,Dt);
        return;
    }

    const FVector Toward=(H.Feet-F.Feet).GetSafeNormal2D();
    const float Gap=FVector::Dist2D(H.Feet,F.Feet);
    F.Yaw=FMath::FixedTurn(F.Yaw,float(Toward.Rotation().Yaw),Dt*(Dog?545.f:380.f));
    const bool Sight=DelveGround::Clear(V.Centre,F.Feet,H.Feet,Bow?10:4,V.Room.Layout);
    const bool CanCast=Bell&&(E.Pattern%3==0||Gap>567);
    // A hook ends about 170 cm away. At that distance the Ferryman
    // follows with a close strike instead of another stationary lunge.
    // The Sentinel used to chase a backpedalling archer forever. The rush
    // commits to the line shown on the floor and leaves him open if it misses.
    const bool Rush=Bulwark&&Gap>245&&Gap<438;
    const bool Thrust=Rush||((Dog||F.Creature=="ferryman")&&Gap>(Hook?208:165)&&Gap<(Dog?264:318));
    // An archer at a side entrance can be inside the Yard's 1450 cm bow
    // reach but beyond its 1030 cm firing distance here. Keep closing.
    const bool Close=!(V.Expedition&&Bow)&&Gap<F.Stats.Reach*(Dog?.80f:.89f);
    // Limit overlapping committed attacks. Other enemies can still flank
    // while the player reads the next danger. Never stack two arrow warnings.
    bool Turn=true;
    if(Sight&&E.Recovery<=0&&(Bow?Gap<1030:Close||CanCast||Thrust))
    {
        const FName Next=Bow?"arrow":CanCast?"storm":Thrust?"lunge":
            Bulwark&&F.AwakenedAt>=0&&E.Pattern%2==0?"cut":
            !Dog&&(E.Pattern%2==1||Shield)?"slam":"cut";
        const float Arrival=ToContact(F,Next,Tune.Wind)+
            (Bow?FMath::Max(0.f,Gap-HeroSize-ArrowSize)/ShaftSpeed:0.f);
        // Keep fast bites from catching up with a slow overhead blow.
        // Only defer a new tell. Never slow down an attack already shown.
        auto Interferes=[Arrival](float Existing){return FMath::Abs(Existing-Arrival)<.23f;};
        int32 Warnings=0;
        for(const auto& Other:Foes)if(!Other.Info.Threat.IsNone()&&Other.Body.HP>0)
        {
            const auto& A=Other.Body.Action;
            const bool Arrow=Other.Info.Threat=="arrow";
            float Left=A.Contact-A.Elapsed;
            if(Arrow)Left+=FlightTo(V.Centre,Other.Body.Feet,Other.Info.Aim,ArcherRange,ShaftSpeed,ArrowSize,H.Feet,V.Room.Layout);
            if((Bow&&Arrow)||A.Elapsed<.215f||Interferes(Left))Turn=false;
            ++Warnings;
        }
        if(Turn&&Warnings<2)
            for(const auto& S:G.Shots)if(S.Owner>0&&Interferes(FlightTo(V.Centre,S.Position,S.Velocity,
                ArcherRange-S.Distance,S.Velocity.Size2D(),S.Radius,H.Feet,V.Room.Layout))){Turn=false;break;}
        if(Turn&&Warnings<2)
        {
            Warn(E,Next);
            Move(F,FVector::ZeroVector,W.Radius,Dt);
            return;
        }
    }
    F.Guarding=Shield&&(!Bulwark||F.AwakenedAt<0)&&Gap<(Bulwark?630:268)&&E.Recovery>.36f&&E.Flinch<=0&&Sight;
    F.GuardTime=F.Guarding?F.GuardTime+Dt:0.f;
    const FVector Across(-Toward.Y,Toward.X,0);
    const float Side=W.Id%2?-1.f:1.f;
    // Make room at the front line. A blocked archer always tries to
    // restore sight before retreating. The flanking goal is inside the room.
    FVector Goal=H.Feet;
    float Rate=F.Stats.Move*.93f;
    if(Hook&&Sight&&Gap<290&&E.Pattern>0&&E.Recovery>.15f&&E.Flinch<=0)
    {
        // Back out to spear range between hooks. Pinning him against a
        // wall denies this retreat, so he must fight at close quarters.
        Goal=H.Feet-Toward*290+Across*(E.Pattern%2?74.:-74.);
        Rate*=.84f;
    }
    else if(Bow&&Sight&&Gap<856)
    {
        if(Gap<445)Goal=F.Feet-Toward*192+Across*Side*125;
        else if(E.Recovery>.66f){Goal=F.Feet+Across*Side*158;Rate*=.51f;}
        else Goal=F.Feet;
    }
    else if(Sight&&Gap<353&&!W.Boss&&!Bow)
    {
        // Approach from the side the creature is already on. The old two
        // goals rotated with the resident's aim and drew the rear rank
        // straight through the resident whenever the target changed.
        const bool Rest=E.Pattern>0&&E.Recovery>.48f&&E.Flinch<=0;
        const float Reach=Rest?(Dog?219.f:Shield?181.f:202.f):
            F.Stats.Reach*(Dog?.71f:Shield?.785f:.746f);
        Goal=H.Feet-Toward*Reach;
        double Shift=0.;
        for(const auto& Other:Foes)
        {
            if(Other.Info.Id==W.Id||Other.Body.HP<=0)continue;
            const FVector Between=Goal-Other.Body.Feet;
            const double Spacing=W.Radius+Other.Info.Radius+(Rest?92.:62.);
            const double Overlap=Spacing-Between.Size2D();
            if(Overlap<=0)continue;
            // Give a committed attacker its lane. Two waiting bodies
            // share the correction. The id only breaks a dead-centre tie.
            const double Offset=FVector::DotProduct(Between,Across);
            const double Sign=FMath::Abs(Offset)<1.?
                (W.Id<Other.Info.Id?-1.:1.):FMath::Sign(Offset);
            Shift+=Sign*Overlap*(Other.Info.Threat.IsNone()?.52:.98);
        }
        // Rotate the goal to preserve weapon distance. Markers and ice
        // still use planted feet, never a projected position.
        const auto Away=-Toward;
        const auto Flank=Away+Across*FMath::Clamp(Shift/Reach,-.6,.6);
        Goal=H.Feet+Flank.GetSafeNormal2D()*Reach;
        if(Rest)Rate*=Dog?.83f:.77f;
        else if(Close)Rate*=.49f;
    }
    else if(Sight&&Close)Goal=F.Feet;
    if(F.Guarding)Rate*=.66f;
    if(F.Effects.FindRef("frost")>0)Rate*=.51f;
    Goal=DelveGround::Constrain(V.Centre,Goal,W.Radius,V.Room.Layout);
    const float Travel=FVector::Dist2D(F.Feet,Goal);
    const FVector Direction=Travel<4?FVector::ZeroVector:DelveGround::Steer(V.Centre,F.Feet,Goal,W.Radius,V.Room.Layout);
    Move(F,Direction*FMath::Min(Travel/Dt,Rate),W.Radius,Dt);
}

void FDelve::ReadParry()
{
    auto& Cue=V.Parry;
    Cue=FDelveParry{};
    const auto& H=G.Fighters[0];
    const auto& A=H.Action;
    if(V.Phase!=EDelvePhase::Fight||H.HP<=0||H.GuardDelay>FixedStep||
        (A.Kind!="idle"&&A.Kind!="reload"&&!Drawing&&!Recovering(A,FixedStep)))return;
    // A promise about the current line only. Keep the earliest threat,
    // and show the key only if guard started on the NEXT step would parry.
    auto Offer=[&](int32 Actor,float Left,FVector Direction)
    {
        if(Left<=0||Left>FDelveParry::Lead||H.Invulnerable>Left||
            (Cue.Source>0&&Left>=Cue.Arrival))return;
        const auto Turn=FMath::FixedTurn(H.Yaw,float(GuardHeading().Rotation().Yaw),1510.f*Left);
        if(!FacesImpact(FRotator(0,Turn,0).Vector(),Direction))return;
        const float Window=H.Guarding?H.GuardWindow-H.GuardTime:GuardWindow();
        if(H.Guarding&&Window<Left)return;
        Cue.Source=Actor;Cue.Arrival=Left;Cue.Window=Window;Cue.Raised=H.Guarding;
    };
    for(const auto& E:Foes)
    {
        const auto& F=E.Body;
        const auto& W=E.Info;
        if(F.HP<=0||W.Frozen>0||W.Threat.IsNone()||W.Threat=="storm"||W.Threat=="echo")continue;
        const auto& Swing=F.Action;
        if(Swing.Fired||Swing.Contact-Swing.Elapsed>FDelveParry::Lead)continue;
        // Advance on the same fixed grid as the attack clock, including
        // the last partial wind-up step at non-integral attack speeds.
        float Wait=0;
        for(float T=Swing.Elapsed;T<Swing.Contact;T+=FixedStep)Wait+=FixedStep;
        if(W.Threat=="arrow")
        {
            const float Flight=FlightTo(V.Centre,F.Feet,W.Aim,ArcherRange,ShaftSpeed,ArrowSize,H.Feet,V.Room.Layout);
            if(Flight<=FDelveParry::Lead)Offer(W.Id,Wait+FMath::Max(1,FMath::CeilToInt(Flight/FixedStep))*FixedStep,W.Aim);
        }
        else if(InArc(F.Feet,W.Aim,H.Feet,HeroSize,W.Reach,W.HalfAngle)&&
            DelveGround::Clear(V.Centre,F.Feet,H.Feet,3,V.Room.Layout))
            Offer(W.Id,Wait,(H.Feet-F.Feet).GetSafeNormal2D());
    }
    for(const auto& S:G.Shots)if(S.Owner>0&&S.Kind=="arrow")
    {
        const float Flight=FlightTo(V.Centre,S.Position,S.Velocity,ArcherRange-S.Distance,
            S.Velocity.Size2D(),S.Radius,H.Feet,V.Room.Layout);
        if(Flight<=FDelveParry::Lead)Offer(S.Owner,FMath::Max(1,FMath::CeilToInt(Flight/FixedStep))*FixedStep,
            S.Velocity.GetSafeNormal2D());
    }
}

void FDelve::Hurt(FDelveFoe& E,FName Type,float Damage,bool Heavy,bool Circle,FVector HitDirection,FName Stroke)
{
    auto& H=G.Fighters[0];auto& F=E.Body;
    const int32 Id=E.Info.Id;
    // An arrow can outlive its shooter or arrive after the archer has
    // circled the shield. Its line of travel determines the impact.
    const FVector Dir=HitDirection.IsNearlyZero()?(H.Feet-F.Feet).GetSafeNormal2D():HitDirection;
    const FVector At=H.Feet+FVector(0,0,101);
    if(H.Invulnerable>0)
    {
        Pulse("evade",Type,Id,0,At,0,Dir);
        return;
    }
    const auto& S=H.Stats;
    const bool Guard=H.Guarding&&!Circle&&FacesImpact(H.Facing(),Dir);
    if(Guard&&H.GuardTime<=H.GuardWindow)
    {
        const FName Interrupted=F.Action.Kind;
        H.CounterTime=FDelveParry::Counter;H.GuardWindow=0;
        H.Stamina=FMath::Min(S.Stamina,H.Stamina+14);
        if(F.HP>0&&F.Creature!="archer")
        {
            F.Impulse=-Dir*495;
            E.Info.Threat=NAME_None;
            Action(F,"stagger",.67f,0,F.Facing());E.Recovery=.94f;F.Poise=0;
        }
        Pulse("parry",Type,Id,0,At,0,Dir);
        V.Pulses.Last().InterruptedStroke=Interrupted;
        Impact(.061f,8.f);
        return;
    }
    const float GuardCost=S.GuardCost*(Heavy?29:16)*RankGuard;
    const bool Defended=Guard&&H.Stamina>=GuardCost;
    if(Guard)
    {
        H.Stamina=FMath::Max(0.f,H.Stamina-GuardCost);
        H.LastEffort=G.Clock;
    }
    if(Defended)Damage*=1.f-FMath::Clamp(S.Block,.32f,.92f);
    if(H.Effects.FindRef("ward")>0)Damage*=H.Has("refuge")?.27f:.42f;
    const float Armour=S.Armor*(1.f-F.Stats.Pierce);
    Damage*=Circle?1.f-S.Resist:100.f/(100.f+Armour);
    const float Loss=FMath::Min(H.HP,FMath::Max(1.f,FMath::RoundToFloat(Damage)));
    H.HP-=Loss;H.LastHurt=G.Clock;
    if(Loss>0)
    {
        using EOpening=FDelveWound::EOpening;
        const FName State=H.Action.Kind;
        const bool Committed=!H.Action.Fired&&!Drawing&&(State=="light"||State=="heavy"||State=="cast");
        const EOpening Gap=Circle?(Stroke=="echo"?EOpening::Echo:EOpening::Storm):
            Defended?EOpening::Chip:Guard?EOpening::Drained:H.Guarding?EOpening::Flank:
            State=="drink"?EOpening::Flask:State=="stagger"?
                (V.CanRecover&&H.Action.Elapsed>=RecoveryStart?EOpening::Escape:EOpening::Stagger):
            Committed?EOpening::Windup:EOpening::Open;
        if(V.Wounds.Num()==3)V.Wounds.RemoveAt(0,1,EAllowShrinking::No);
        V.Wounds.Add(FDelveWound{F.Creature,Stroke,G.Clock,Loss,Gap});
    }
    Pulse(Defended?"guard":"hit",Type,Id,0,At,Loss,Dir);
    if(Defended)V.Pulses.Last().InterruptedStroke=F.Action.Kind;
    Impact(Defended?.016f:Heavy?.039f:.018f,Defended?2.f:Heavy?8.f:4.f);
    if(H.HP<=0)
    {
        Action(H,"down",.85f,0,H.Facing());
        Pulse("kill",Type,Id,0,At,Loss,Dir);
        return;
    }
    if(Defended)return;
    H.Impulse+=Dir*(Heavy?481.f:174.f);
    if(F.Creature=="hound")H.Mana=FMath::Max(0.f,H.Mana-6.f);
    if(F.Creature=="ferryman"&&Heavy)H.Impulse=-Dir*1390.f;
    if(RingsBell(V,E)&&Heavy&&!Circle)
    {
        H.Effects.Add("silence",1.38f);
        Hint(TEXT("Silenced by the bell"),TEXT("O sino silenciou você"),1.37f);
    }
    H.Poise+=Heavy?37.f:13.f;
    const bool Break=Guard||H.Poise>=S.Poise;
    if(Break&&StunGate<=0)
    {
        if(H.Action.Fired&&(Queue=="light"||Queue=="heavy"))
        {
            Queue=NAME_None;Buffer=0;Chase=INDEX_NONE;Follow=false;
        }
        H.Poise=0;H.GuardDelay=.38f;
        Action(H,"stagger",.325f,0,H.Facing());StunGate=1.48f;
        Pulse(Guard?"break":"stagger",Type,Id,0,At,0,Dir);
    }
    else if(H.Action.Kind=="idle"&&StunGate<=0)
    {
        Action(H,"hit",.134f,0,H.Facing());StunGate=.42f;
    }
}

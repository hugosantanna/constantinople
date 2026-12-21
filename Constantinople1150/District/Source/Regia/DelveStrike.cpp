#include "Delve.h"
#include "DelveGround.h"
#include "YardHunt.h"

namespace
{
    constexpr int32 ThroughLimit=3;

    int32 Spread(FName Weapon,bool Heavy)
    {
        return Heavy&&Weapon=="bow"?2:0;
    }
    FVector Bearing(FVector Heading,int32 Lane)
    {
        return Heading.RotateAngleAxis(12.f*Lane,FVector::UpVector);
    }
    bool Braced(const FYardFighter& Body,FVector Heading)
    {
        return Body.Guarding&&FVector::DotProduct(Heading,Body.Facing())<-.28;
    }
}

int32 FDelveFoe::Heat()const
{
    // Think in whole remaining ticks. A fire that would go out before
    // its next tick is spent, even if its last visual sparks are alive.
    // Brain removes expired fire before ticking, then resets the timer
    // without carrying a fractional frame. Count those steps exactly.
    const int32 End=FMath::CeilToInt(Body.Effects.FindRef("burn")/FDelve::FixedStep);
    const int32 Next=FMath::Max(1,FMath::CeilToInt(Burn/FDelve::FixedStep));
    const int32 Span=FMath::CeilToInt(TickSpan/FDelve::FixedStep);
    return Next<End?1+(End-1-Next)/Span:0;
}

void FDelve::Contact()
{
    auto& H=G.Fighters[0];
    const auto& A=H.Action;
    if(A.Kind=="cast"){Magic(A.Spell);return;}
    if(A.Kind=="drink")
    {
        const float Gain=FMath::Min(58.f,H.Stats.HP-H.HP);
        if(Gain<=0||V.Flasks<=0)return;
        --V.Flasks;V.Flask=V.FlaskMax;H.HP+=Gain;
        Pulse("heal","red",0,0,H.Feet+FVector(0,0,103),Gain);
        return;
    }
    const bool Heavy=A.Kind=="heavy";
    if(!Heavy&&A.Kind!="light")return;
    const auto& S=H.Stats;
    const FName Weapon=H.Weapon();
    const auto& Item=G.Items.FindChecked(Weapon);
    if(Ranged(Weapon))
    {
        const bool Cross=Weapon=="crossbow";
        const float Speed=Cross?2190.f:Weapon=="longbow"?1900.f:1560.f;
        // Keep the lane in view long enough to read the last contact.
        if(Heavy&&SightAge>.10f)
            FlightTime=.25f+FVector::Dist2D(SightEnd,H.Feet)/Speed;
        // The recurve covers a fan. A drawn longbow rewards lining up
        // bodies. Windlass bolts trade that extra reach for guard pressure.
        const int32 Count=Spread(Weapon,Heavy);
        const float Power=S.Damage*A.Power*(!Heavy?1.08f:Count?.345f:Cross?1.11f:1.02f);
        for(int32 I=-Count;I<=Count;++I)
        {
            const FVector Aim=Bearing(A.Heading,I);
            Launch(0,Weapon,NAME_None,H.Feet+FVector(0,0,109),Aim,Speed,Power);
            if(Heavy&&Count==0)G.Shots.Last().Kind=Cross?"breach":"piercing";
            if(Heavy)V.Pulses.Last().ShotKind=Count?FName("volley"):G.Shots.Last().Kind;
        }
        H.Reload=Cross;
        H.Chain=Heavy||Finisher?0:H.Chain+1;H.Combo=FDelveSequence::Shot;
        return;
    }
    const bool Pole=Weapon=="staff"||Weapon=="froststaff";
    const bool Point=Weapon=="spear",Maul=Weapon=="mace",Long=Weapon=="longsword";
    const float Half=Point?(Heavy?22:11):Maul?(Heavy?88:38):
        Pole?(Heavy?147:74):Long?(Heavy?126:75):Heavy?103:Finisher?85:57;
    const float Reach=S.Reach+(Heavy?(Point?102.f:19.f):0.f);
    Pulse("swing",Item.Type,0,0,H.Feet,Heavy?2.f:1.f,A.Heading,Reach,Half);
    struct FCandidate {int32 Index;double Rank;};
    TArray<FCandidate,TInlineAllocator<8>> Targets;
    for(int32 I=0;I<Foes.Num();++I)
    {
        const auto& E=Foes[I];
        if(E.Body.HP<=0||!InArc(H.Feet,A.Heading,E.Body.Feet,E.Info.Radius,Reach,Half)||
            !DelveGround::Clear(V.Centre,H.Feet,E.Body.Feet,3,V.Room.Layout))continue;
        const FVector D=E.Body.Feet-H.Feet;
        // The cursor may already be setting up the next blow. Honour
        // the body the wrist committed to only while it is still in
        // reach and visible. The remaining bodies rank by position.
        Targets.Add(FCandidate{I,E.Info.Id==PoseTarget?-1.:
            D.Size2D()+140.*(1.-FVector::DotProduct(D.GetSafeNormal2D(),A.Heading))});
    }
    Targets.Sort([](const FCandidate& L,const FCandidate& R){return L.Rank<R.Rank;});
    PoseTarget=Targets.IsEmpty()?INDEX_NONE:Foes[Targets[0].Index].Info.Id;
    if(!Targets.Num())
    {
        H.Chain=0;
        if(Heavy&&RankRecovery<1.f)
            H.Action.Duration=A.Contact+(A.Duration-A.Contact)*RankRecovery;
        return;
    }
    auto& Lead=Foes[Targets[0].Index];
    const int32 Ticks=Heavy&&Weapon=="emberblade"&&Lead.Info.Frozen<=0?Lead.Heat():0;
    const float Heat=Ticks*FDelveFoe::TickHeat;
    if(Ticks)
    {
        Lead.Body.Effects.Remove("burn");
        Lead.Burn=0.f;
    }
    const float Price=FDelveSequence::EnchantCost(Item);
    const bool MagicHit=!Ticks&&Price>0&&H.Mana>=Price;
    if(MagicHit){H.Mana-=Price;H.LastSpell=G.Clock;}
    const int32 Limit=Heavy?8:Point?(Finisher?3:1):Maul?1:Long||Pole?4:2;
    V.Footwork.Contacts=FMath::Min(Limit,Targets.Num());
    for(int32 J=0;J<FMath::Min(Limit,Targets.Num());++J)
    {
        auto& E=Foes[Targets[J].Index];
        const float Distance=FVector::Dist2D(H.Feet,E.Body.Feet);
        const float Edge=J==0||Point?1.f:Heavy?.86f:.73f;
        const float Inside=Point?(Distance<115?.89f:Distance>=158?1.18f:1.f):1.f;
        const float Power=S.Damage*A.Power*Inside*Edge;
        const float Stagger=(Maul?35:Long?30:Point?19:16)*(Heavy?2.66f:Finisher?2.14f:1.f);
        const bool Lit=Ticks&&J==0;
        const FName Type=Lit||MagicHit?Item.Element:Item.Type;
        const float Added=Lit?Heat:MagicHit?Item.Magic*Tune.Power*.01f:0.f;
        const int32 Start=V.Pulses.Num();
        const bool Caught=Hit(E,Type,Power+Added,S.Pierce,Stagger,(E.Body.Feet-H.Feet).GetSafeNormal2D(),
            Counter||Finisher||Lit,Lit?EHit::Flare:Heavy?EHit::Heavy:EHit::Ordinary);
        if(V.Pulses.IsValidIndex(Start))V.Pulses[Start].SecondaryMelee=J>0;
        // The contact already carries its own direction and clock. A
        // broken stance, ice or a fall owns the full body without this beat.
        if(!Caught&&E.Body.HP>0&&E.Info.Frozen<=0&&E.Body.Action.Kind!="stagger"&&V.Pulses.IsValidIndex(Start))
            V.Pulses[Start].MeleeLoad=Edge*(Heavy?1.f:Counter||Finisher?.74f:.5f);
        // A secondary shield cannot reverse an already landed cut.
        if(J==0)
        {
            V.Footwork.Deflected=Caught;
            // Record the specific contact before a stagger, kill or flare
            // adds more events for the same target at the same time.
            if(V.Pulses.IsValidIndex(Start))V.Footwork.LeadPulse=V.Pulses[Start].Serial;
        }
    }
    if(Ticks)
    {
        // Pay once at ignition. A heavy on the marked body spends its
        // remaining burn instead of igniting the pack a second time.
        // Count each sword victim once, even if the leading hit kills.
        constexpr float Radius=FDelveFoe::FlareReach;
        const FVector From=Lead.Body.Feet;
        const FVector Core=From+FVector(0,0,Lead.Info.Height*.53f);
        Pulse("flare","fire",0,Lead.Info.Id,Core,Heat,A.Heading,Radius);
        TArray<FCandidate,TInlineAllocator<8>> Nearby;
        for(int32 I=0;I<Foes.Num();++I)
        {
            const auto& F=Foes[I].Body;
            if(F.HP<=0||Targets.ContainsByPredicate([I](const auto& T){return T.Index==I;}))continue;
            const double Gap=FVector::DistSquared2D(From,F.Feet);
            if(Gap<=FMath::Square(Radius)&&DelveGround::Clear(V.Centre,From,F.Feet,6,V.Room.Layout))
                Nearby.Add(FCandidate{I,Gap});
        }
        Nearby.Sort([](const FCandidate& L,const FCandidate& R)
            {return L.Rank==R.Rank?L.Index<R.Index:L.Rank<R.Rank;});
        for(int32 I=0;I<FMath::Min(2,Nearby.Num());++I)
        {
            auto& E=Foes[Nearby[I].Index];
            const FVector Path=E.Body.Feet+FVector(0,0,E.Info.Height*.53f)-Core;
            Pulse("cinder","fire",0,E.Info.Id,Core,Heat,Path.GetSafeNormal(),float(Path.Size()));
            const float Strength=FDelveFoe::Cinder(float(Path.Size2D()));
            Hit(E,"fire",Heat*Strength,1.f,12.f,Path.GetSafeNormal2D(),false,EHit::Flare);
        }
    }
    H.Chain=Heavy||Finisher?0:H.Chain+1;H.Combo=FDelveSequence::Melee;
    if(Finisher)
    {
        H.Stamina=FMath::Min(S.Stamina,H.Stamina+9.f);
        H.Mana=FMath::Min(S.Mana,H.Mana+5.f);
    }
    // One tangible stop on the leading edge, never one pause per victim.
    Impact(Counter?.081f:Heavy?.072f:Finisher?.056f:.032f,Heavy?9.f:Finisher?7.f:2.7f);
}

void FDelve::Magic(FName Spell)
{
    auto& H=G.Fighters[0];
    const auto& Art=G.Spells.FindChecked(Spell);
    if(H.Mana<Art.Cost)return;
    H.Mana-=Art.Cost;H.LastSpell=G.Clock;
    H.Cooldowns.Add(Spell,Art.Cooldown*(H.Has("echo")?.88f:1.f));
    const auto& A=H.Action;
    Pulse("cast",Spell,0,0,H.Feet,0,A.Heading);
    if(Spell=="mend")
    {
        const float Gain=FMath::Min(Art.Heal*H.Stats.SpellPower,H.Stats.HP-H.HP);
        H.HP+=Gain;Pulse("heal","mend",0,0,H.Feet+FVector(0,0,108),Gain);
        return;
    }
    if(Spell=="ward"){H.Effects.Add("ward",Art.Ward);return;}
    const float Power=Art.Damage*H.Stats.SpellPower*Tune.Power*.01f;
    if(Spell=="storm")
    {
        const float T=DelveGround::WallTime(V.Centre,H.Feet,A.Target,4,V.Room.Layout);
        const FVector At=FMath::Lerp(H.Feet,A.Target,double(FMath::Clamp(T-.008f,0.f,1.f)));
        Pulse("landing","shock",0,0,At,0,FVector::ForwardVector,268);
        FDelveCurrent Charge;
        for(auto& E:Foes)
        {
            if(E.Body.HP<=0||FVector::Dist2D(At,E.Body.Feet)>268+E.Info.Radius||
                !DelveGround::Clear(V.Centre,At,E.Body.Feet,1,V.Room.Layout))continue;
            auto Heading=(E.Body.Feet-At).GetSafeNormal2D();
            Hit(E,"shock",Power,1.f,69.f,Heading.IsNearlyZero()?A.Heading:Heading);
            Charge.Struck.Add(E.Info.Id);
        }
        Conduct(MoveTemp(Charge),At,268.f,Power*.37f);
        Impact(.032f,7.f);
        return;
    }
    Launch(0,H.Weapon(),Spell,H.Feet+FVector(0,0,99),A.Heading,Spell=="spark"?1650:1200,Power,16);
}

void FDelve::Launch(int32 Owner,FName Weapon,FName Spell,const FVector& At,FVector Heading,
    float Speed,float Power,float Size)
{
    auto& S=G.Shots.AddDefaulted_GetRef();
    S.Owner=Owner;S.Spell=Spell;S.Weapon=Weapon;S.Kind=Spell.IsNone()?FName("arrow"):FName("cast");
    S.Radius=Size;S.Position=At;S.Velocity=Heading*Speed;S.Power=Power;
    Pulse("shot",Spell.IsNone()?Weapon:Spell,Owner,Owner?0:V.Focus,At,Power,Heading);
}

bool FDelve::Incoming(FVector Centre,FVector From,FVector Heading,float Reach,float Radius,FVector Feet,int32 Layout)
{
    if(Reach<=0||Heading.IsNearlyZero())return false;
    const FVector To=From+Heading.GetSafeNormal2D()*Reach;
    const float Enter=DelveGround::BodyTime(From,To,Feet,HeroSize+Radius);
    return Enter<=1.f&&Enter<DelveGround::WallTime(Centre,From,To,Radius,Layout);
}

void FDelve::Arrows(float Dt)
{
    for(int32 I=G.Shots.Num()-1;I>=0;--I)
    {
        auto& S=G.Shots[I];
        S.Age+=Dt;
        if(!InFlight(S,S.Position+S.Velocity*Dt))G.Shots.RemoveAt(I);
    }
}

float FDelve::FirstImpact(const FYardShot& S,const FVector& Next,int32& Victim) const
{
    float First=DelveGround::WallTime(V.Centre,S.Position,Next,S.Radius,V.Room.Layout);
    Victim=INDEX_NONE;
    if(!S.Owner)
    {
        for(const auto& E:Foes)if(E.Body.HP>0)
        {
            if(S.Passed.Contains(E.Info.Id))continue;
            const float T=DelveGround::BodyTime(S.Position,Next,E.Body.Feet,E.Info.Radius+S.Radius);
            if(T<First){First=T;Victim=E.Info.Id;}
        }
    }
    else
    {
        const float T=DelveGround::BodyTime(S.Position,Next,G.Fighters[0].Feet,HeroSize+S.Radius);
        if(T<First){First=T;Victim=0;}
    }
    return First;
}

void FDelve::Sight()
{
    V.Sights.Reset();
    const auto& H=G.Fighters[0];
    if(!Drawing||V.Phase!=EDelvePhase::Fight||H.Action.Kind!="heavy"||H.Action.Fired)return;
    // Predict on the current positions. Running the real sweep without
    // resolving damage avoids rolling crits or reserving targets at draw time.
    const int32 Count=Spread(H.Weapon(),true);
    for(int32 I=-Count;I<=Count;++I)
    {
        auto& Path=V.Sights.AddDefaulted_GetRef();
        const auto Heading=Bearing(H.Action.Heading,I);
        const auto End=H.Feet+Heading*H.Stats.Reach;
        FYardShot Shot;
        Shot.Owner=0;Shot.Position=H.Feet;Shot.Radius=HeroArrowSize;
        for(;;)
        {
            int32 Victim;
            const float T=FirstImpact(Shot,End,Victim);
            Path.Tip=FMath::Lerp(Shot.Position,End,double(FMath::Min(1.f,T)));
            if(Victim<=0)break;
            Path.Hits.Add(Path.Tip);
            Path.Shield=Braced(Foes[Victim-1].Body,Heading);
            if(H.Weapon()!="longbow"||Path.Shield||Path.Hits.Num()>=ThroughLimit)break;
            Shot.Passed.Add(Victim);
            Shot.Position=Path.Tip;
        }
    }
}

bool FDelve::InFlight(FYardShot& S,const FVector& Next)
{
    const auto& H=G.Fighters[0];
    const FVector Heading=S.Velocity.GetSafeNormal2D();
    const float Reach=S.Owner?ArcherRange:S.Spell.IsNone()?H.Stats.Reach:1350.f;
    const bool Through=S.Kind=="piercing",Breach=S.Kind=="breach";
    // Sweep the remainder of this same step after each penetration.
    // Re-test stone and closest body every time, including overlapping foes.
    for(;;)
    {
        int32 Victim;
        const float First=FirstImpact(S,Next,Victim);
        const auto Previous=S.Position;
        S.Position=FMath::Lerp(Previous,Next,double(FMath::Min(1.f,First)));
        S.Distance+=FVector::Dist2D(Previous,S.Position);
        if(S.Distance<Reach&&First>1)return true;
        if(S.Distance<=Reach&&Victim==0)
        {
            // An arrow already in flight survives the archer, until room clear.
            if(Foes.IsValidIndex(S.Owner-1)&&H.HP>0)Hurt(Foes[S.Owner-1],"pierce",S.Power,false,false,Heading,"arrow");
        }
        else if(S.Distance<=Reach&&Victim>0)
        {
            auto& E=Foes[Victim-1];
            const bool Physical=S.Spell.IsNone();
            const FName Type=Physical?FName("pierce"):G.Spells.FindChecked(S.Spell).Type;
            const bool Long=Physical&&S.Distance>510&&H.Has("needle");
            const bool Shield=Braced(E.Body,Heading);
            const float Pierce=Breach?FMath::Max(H.Stats.Pierce,.71f):Physical?H.Stats.Pierce:1.f;
            const float Force=Breach?(Shield?108.f:71.f):Through?29.f:
                Physical?(S.Weapon=="crossbow"?42.f:18.f):28.f;
            Hit(E,Type,S.Power*(Long?1.34f:1.f),Pierce,Force,Heading,Long,
                S.Spell=="frost"?EHit::Shard:EHit::Ordinary);
            if(S.Spell=="spark"||S.Spell=="frost")
            {
                // The first target conducts lightning, or bursts into frost.
                // Keep a second victim across a column safe.
                const bool Arc=S.Spell=="spark";
                FDelveCurrent Charge;
                if(Arc)Charge.Struck.Add(Victim);
                int32 Left=Arc?2:5;
                for(auto& NextFoe:Foes)
                {
                    if(&NextFoe==&E||NextFoe.Body.HP<=0||
                        FVector::Dist2D(E.Body.Feet,NextFoe.Body.Feet)>(Arc?282:175)||
                        !DelveGround::Clear(V.Centre,E.Body.Feet,NextFoe.Body.Feet,4,V.Room.Layout))continue;
                    Hit(NextFoe,Type,S.Power*(Arc?.80f:.52f),1.f,14,
                        (NextFoe.Body.Feet-E.Body.Feet).GetSafeNormal2D(),false,EHit::Splash);
                    if(Arc)Charge.Struck.Add(NextFoe.Info.Id);
                    if(!--Left)break;
                }
                // A flying bolt clears the water. Only a wet first strike
                // can feed the channel, even if a later jump lands there.
                if(Arc)Conduct(MoveTemp(Charge),E.Body.Feet,0.f,S.Power*.56f);
            }
            Impact(Breach?.039f:Through?.021f:.013f,Breach?6.f:Through?3.8f:2.5f);
            if(Through&&!Shield&&S.Passed.Num()<ThroughLimit-1&&S.Distance<Reach)
            {
                S.Passed.Add(Victim);
                S.Power*=.72f;
                continue;
            }
        }
        return false;
    }
}

void FDelve::Conduct(FDelveCurrent&& Charge,FVector At,float Radius,float Power)
{
    if(V.Phase!=EDelvePhase::Fight||V.Alive<=0||Power<=0)return;
    const auto Local=At-V.Centre;
    for(int32 I=0;I<2;++I)
    {
        const auto Point=DelveWater::Closest(Local,I);
        const bool Touch=Radius>0?FVector::DistSquared2D(Local,Point)<=FMath::Square(double(Radius)):
            DelveWater::Wet(Local,I);
        if(!Touch||
            !DelveGround::Clear(V.Centre,At,V.Centre+Point,2,V.Room.Layout))continue;
        Charge.Entry[I]=Point;Charge.Live[I]=true;
        Pulse("current","shock",0,0,V.Centre+Point,DelveWater::Lifetime);
    }
    if(!Charge.Live[0]&&!Charge.Live[1])return;
    Charge.Start=V.Clock;Charge.Power=Power;
    V.Currents.Add(MoveTemp(Charge));
}

void FDelve::Water()
{
    V.Currents.RemoveAll([this](const FDelveCurrent& C){return V.Clock-C.Start>=DelveWater::Lifetime;});
    for(auto& C:V.Currents)
    {
        for(auto& E:Foes)
        {
            if(E.Body.HP<=0||C.Struck.Contains(E.Info.Id))continue;
            const FVector Foot=E.Body.Feet-V.Centre;
            const int32 I=Foot.Y<0?0:1;
            if(!C.Reaches(Foot,I,V.Clock))continue;
            // Both lanes are convex and entirely clear of the two shafts.
            // Keep this check if a future room adds cover inside the water.
            const FVector Entry=V.Centre+C.Entry[I];
            if(!DelveGround::Clear(V.Centre,Entry,E.Body.Feet,2,V.Room.Layout))continue;
            C.Struck.Add(E.Info.Id);
            Pulse("arc","shock",0,E.Info.Id,E.Body.Feet);
            Hit(E,"shock",C.Power,1.f,14.f,(Foot-C.Entry[I]).GetSafeNormal2D());
        }
    }
}

void FDelve::Thaw(FDelveFoe& E,bool Cracked)
{
    auto& F=E.Body;
    E.Info.Frozen=0;
    E.Recovery=FMath::Max(.46f,E.Recovery);
    F.Poise=0;
    F.Draw=0;
    // A held attack is spent. The next one must have its own full warning.
    F.Action=FYardAction{};
    Pulse(Cracked?"shatter":"thaw","frost",0,E.Info.Id,
        F.Feet+FVector(0,0,E.Info.Height*.57f),0,F.Facing());
}

bool FDelve::Hit(FDelveFoe& E,FName Type,float Raw,float Pierce,float Force,const FVector& Direction,
    bool Critical,EHit Source)
{
    auto& F=E.Body;
    if(F.HP<=0)return false;
    auto& H=G.Fighters[0];
    const bool Dot=Source==EHit::Burn;
    const bool Held=E.Info.Frozen>0;
    const bool Smash=Held&&Source==EHit::Heavy;
    // A direct shard locks immediately. A frost staff needs a chilled
    // target. Splash only slows. The Keeper can still lose poise.
    const bool Ice=Type=="frost"&&!E.Info.Boss&&E.FrostGate<=0&&!Held&&
        (Source==EHit::Shard||(Source!=EHit::Splash&&H.Weapon()=="froststaff"&&
            F.Effects.FindRef("frost")>0));
    Raw*=RankPower;
    if(Smash){Raw*=1.35f;Critical=true;}
    const bool Element=Type=="fire"||Type=="frost"||Type=="shock";
    const float Armour=F.Stats.Armor*(1.f-Pierce);
    const float Reduction=Element?1.f-F.Stats.Resist:104.f/(104.f+Armour);
    const bool Brace=F.Guarding&&!Element&&FVector::DotProduct(Direction,F.Facing())<-.28;
    if(Brace&&H.Weapon()=="axe")Force*=2.2f;
    if(!Dot&&!Held)F.Poise+=Force;
    const bool Broken=!Held&&F.Poise>=F.Stats.Poise&&E.Flinch<=0;
    const float Guard=Brace&&!Broken?.36f:1.f;
    const float Multiplier=YardHunt::Scale(F.Creature,Type);
    const float Damage=FMath::Min(F.HP,FMath::Max(1.f,FMath::RoundToFloat(Raw*Guard*Reduction*Multiplier)));
    F.HP-=Damage;
    const auto Point=F.Feet+FVector(0,0,E.Info.Height*.59f);
    Pulse(Brace&&!Broken?"guard":Critical?"crit":"hit",Type,0,E.Info.Id,Point,Damage,Direction);
    V.Pulses.Last().BrokeGuard=Brace&&Broken;
    V.Damage+=Damage;V.BestHit=FMath::Max(V.BestHit,Damage);
    if(!Dot)
    {
        V.ComboTime=2.4f;V.BestCombo=FMath::Max(V.BestCombo,++V.Combo);
        F.LastHurt=G.Clock;
        if(!Held||Smash)
            F.Impulse+=Direction*FMath::Min(410.f,Force*(E.Info.Boss?1.7f:Brace?2.5f:5.7f));
        if(Type=="fire"&&Source!=EHit::Flare)
        {
            if(F.Effects.FindRef("burn")<=0)E.Burn=FDelveFoe::FirstTick;
            F.Effects.Add("burn",4.01f);
        }
        if(Type=="frost")F.Effects.Add("frost",3.f);
        if(Type=="shock")E.Recovery+=.155f;
    }
    if(Held&&(F.HP<=0||Smash))
    {
        Thaw(E,Smash);
        if(Smash)H.Mana=FMath::Min(H.Stats.Mana,H.Mana+6.f);
    }
    if(F.HP<=0)
    {
        F.LastHurt=G.Clock;
        F.Velocity=FVector::ZeroVector;F.Speed=0;F.Impulse=FVector::ZeroVector;
        Action(F,"down",.8f,0,F.Facing());
        E.Info.Threat=NAME_None;
        ++V.Kills;--V.Alive;
        Pulse("kill",Type,0,E.Info.Id,Point,Damage,Direction);
        Impact(E.Info.Boss?.078f:.033f,E.Info.Boss?12.f:5.f);
    }
    else if(Ice)
    {
        E.Info.Frozen=.90f;
        E.FrostGate=3.2f;
        E.Info.Threat=NAME_None;E.Info.Warning=0;E.EchoDelay=0;
        F.Guarding=false;F.Poise=0;F.Speed=0;
        F.Impulse=F.Velocity=FVector::ZeroVector;
        Pulse("ice",Type,0,E.Info.Id,Point,0,Direction);
    }
    else if(Broken&&!Dot)
    {
        F.Poise=0;E.Flinch=E.Info.Boss?2.15f:1.14f;
        // The axe opens a raised shield long enough to answer with a
        // deliberate light cut. A back hit or ordinary stagger cannot.
        const bool Split=Brace&&Source==EHit::Heavy&&H.Weapon()=="axe"&&!E.Info.Boss;
        Action(F,"stagger",E.Info.Boss?.48f:Split?.93f:.56f,0,F.Facing());
        E.Info.Threat=NAME_None;E.Recovery=Split?1.10f:.74f;
        Pulse(Brace?"break":"stagger",Type,0,E.Info.Id,Point,0,Direction);
    }
    return Brace&&!Broken;
}

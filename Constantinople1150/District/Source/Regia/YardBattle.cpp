#include "Yard.h"
#include "YardHunt.h"
#include "YardAudio.h"
#include "YardJournal.h"
#include "DistrictMode.h"
#include "Engine/World.h"

void FYard::Event(FName Kind,int32 Side,float Damage,FName Type,bool Critical,FName Resource,FName Action,FName Spell,const FVector* EventOrigin)
{
    const FYardFighter& A=Fighters[Side];
    const FYardFighter& B=Fighters[1-Side];
    FYardEvent E;
    E.Creature=A.Creature;
    E.VictimCreature=B.Creature;
    E.Kind=Kind;E.Actor=Side;E.Target=1-Side;E.Action=A.Action.Kind;E.Weapon=A.Weapon();
    E.Shield=B.Shield();E.Spell=A.Action.Spell;E.Seed=++Serial;
    if(!Action.IsNone()){E.Action=Action;E.Spell=Spell;}
    E.Type=Type;E.Resource=Resource;E.Damage=Damage;E.Critical=Critical;
    E.Clock=Clock;E.Duration=A.Action.Duration;E.Contact=A.Action.Contact;
    const bool Hit=Kind=="impact"||Kind=="block"||Kind=="parry"||Kind=="break";
    if(Page=="arena"&&Phase=="fight")
    {
        auto& Offence=Record[Side];
        auto& Defence=Record[1-Side];
        if(Kind=="parry"){++Defence.Parried;++Offence.Deflected;}
        else if(Kind=="miss")++Offence.Missed;
        else if(Hit)
        {
            ++Offence.Landed;
            if(Kind=="block")++Defence.Blocked;
            if(Kind=="break")++Defence.Broken;
        }
        else if(Kind=="out"&&Resource=="stamina")++Offence.Exhausted;
        else if(Kind=="heal")Offence.Healing+=Damage;
    }
    E.At=(Hit?B.Feet:A.Feet)+FVector(0,0,Kind=="step"?2:Kind=="heal"?106:122);
    if(EventOrigin)E.At=*EventOrigin;
    if(const auto* Armour=Items.Find(B.Gear.FindRef("torso")))E.Material=Armour->Type;
    if(Kind=="step")E.Material="stone";
    if(Kind=="block"||Kind=="parry")E.Material=B.Shield().IsNone()?"plate":Items.FindChecked(B.Shield()).Type;
    E.Distance=float((E.At-Eye).Size());
    E.Pan=float(FVector::DotProduct((E.At-Eye).GetSafeNormal(),FRotationMatrix(View).GetUnitAxis(EAxis::Y)));
    if(Hit)CameraHit=FMath::Max(CameraHit,FMath::Min(1.f,.21f+Damage*.016f)*(Side==0?.69f:1.f));
    Events.Add(E);
    if(Sound&&Audio&&Stage.IsValid())Audio->Play(Stage.Get(),E);
}

void FYard::SetSite(int32 Index)
{
    Site=FMath::Clamp(Index,0,1);
    // Flat walkable portions of the survey, in cm. Leave a further camera
    // lane around the closer, enclosed Chalke court.
    Centre=Site==0?FVector(-2050.,10200.,-31.9):FVector(3001.,11597.,-34.3);
    Radius=Site==0?730.f:535.f;
    if(Page=="menu")Preview(Profile);
}

bool FYard::Crossing()const
{
    return Hunting()&&Profile.Relay&&YardHunt::Guardian(Profile.Quarry);
}

int32 FYard::ContestLength()const
{
    if(Hunting()&&YardHunt::Guardian(Profile.Quarry))return Crossing()?2:1;
    return Profile.Rounds;
}

FYard::ELeonCue FYard::LeonCue()const
{
    if(ChapterCombat)return ELeonCue::None;
    auto* World=Stage.Get();
    const auto* Mode=World?World->GetAuthGameMode<ADistrictMode>():nullptr;
    if(!Mode||Mode->Yard.Get()!=this||!Mode->Journal)return ELeonCue::None;
    const auto& Journal=*Mode->Journal;
    if(Journal.Stage==3)return ELeonCue::Trial;
    if(Journal.Stage!=4)return ELeonCue::None;
    // Practice has to accept this result before Leon speaks. Rematches keep their coaching.
    if(LeonTrial&&Page=="result"&&Winner==0&&Journal.Method==Profile.Mode)
        return ELeonCue::Admission;
    return ELeonCue::Well;
}

void FYard::Fight()
{
    ApplyNext();
    Profile.Locked=false;HasKept=false;
    Page="arena";Round=1;Score[0]=Score[1]=0;WonCoins=0;
    LeonTrial=(Profile.Mode=="duel"||Profile.Mode=="drill")&&LeonCue()==ELeonCue::Trial;
    FilmAwaken=-1;
    Dice.Initialize(115011+Wins*103+Losses*251);
    Clock=0;Fraction=0;Serial=0;Drill=0;Passes=0;CameraHit=0;
    FightSeconds=0;
    for(auto& Stats:Record)Stats=FYardRecord{};
    Events.Reset();
    PrepareRound();
    UpdateCamera(0,16.f/9.f);
}

void FYard::PrepareRound()
{
    Phase="ready";Countdown=2.55f;Winner=-1;Shots.Reset();
    NextStrike=1.f;AIThink=AICommit=AIReact=0;AIShift=(Round%2==0)?-1.f:1.f;
    LastSeen=-10.f;AICycle=0;
    FYardProfile Other=Profile;
    Other.Locked=false;
    Trial(Other,"build",Hunting()?FName("warden"):Profile.Trainer);
    if(Profile.Mode=="drill")Trial(Other,"build","warden");
    const bool Second=Crossing()&&Round==2;
    const auto* Quarry=Hunting()?YardHunt::Find(Second?YardHunt::Partner(Profile.Quarry):Profile.Quarry):nullptr;
    const bool Ranged=Items.FindChecked(Profile.Gear.FindRef("weapon")).Family=="bow"||
        Items.FindChecked(Quarry?Quarry->Weapon:Other.Gear.FindRef("weapon")).Family=="bow";
    const float Start=Profile.Mode=="drill"?196.f:Ranged?719.f:418.f;
    const float Bearing=Site==1?158.f:-84.f;
    const FVector Axis=FRotator(0.,Bearing,0.).Vector();
    for(int32 Side=0;Side<2;Side++)
    {
        FYardFighter& A=Fighters[Side];
        A=FYardFighter{};
        static_cast<FYardProfile&>(A)=Side?Other:Profile;
        A.Side=Side;A.Stats=Attributes(A);A.Clock=Clock;
        if(Side&&Quarry)YardHunt::Prepare(A,*Quarry,Profile.Difficulty);
        A.Feet=Centre+Axis*(Start*(Side?.5:-.5));
        A.Yaw=(Side?180.f:0.f)+Bearing;
        A.HP=A.Stats.HP;A.Mana=A.Stats.Mana;A.Stamina=A.Stats.Stamina;A.Poise=A.Stats.Poise;
        if(A.Creature=="hound")A.Mana=17.f;
        A.LastHurt=A.LastEffort=A.LastSpell=Clock-20;
        Input[Side]=FYardIntent{};
        if(Side&&Profile.Mode=="dummy"){A.Stats.HP=1000;A.HP=1000;}
    }
    Range=Start;Event("start");
}

void FYard::StartAction(int32 Side,FName Kind,float Duration,float Contact,FName Spell,float Power)
{
    FYardFighter& A=Fighters[Side];
    A.Action=FYardAction{};
    A.Action.Kind=Kind;A.Action.Duration=Duration;A.Action.Contact=Contact;
    A.Action.Spell=Spell;A.Action.Power=Power;A.Action.Heading=A.Facing();
    A.Guarding=Kind=="block";
    if(A.Guarding)
    {
        A.GuardWindow=A.GuardDelay>0?0.f:A.Shield()=="buckler"?.236f:A.Shield()=="kite"?.148f:.18f;
        A.GuardDelay=.43f;A.GuardTime=0;
    }
}

static float YardDown(float Time,float Dt){return FMath::Max(0.f,Time-Dt);}

void FYard::Act(int32 Side,float Dt)
{
    FYardFighter& A=Fighters[Side];
    auto& Next=Input[Side];
    const FYardItem& W=Items.FindChecked(A.Weapon());
    const bool Bow=W.Family=="bow",Bolt=W.Id=="crossbow";
    auto& X=A.Action;
    A.Clock=Clock;
    A.GuardDelay=YardDown(A.GuardDelay,Dt);
    A.GuardWindow=YardDown(A.GuardWindow,Dt);
    A.Invulnerable=YardDown(A.Invulnerable,Dt);
    A.Combo=YardDown(A.Combo,Dt);
    A.CounterTime=YardDown(A.CounterTime,Dt);
    for(auto& Pair:A.Cooldowns)Pair.Value=YardDown(Pair.Value,Dt);
    for(auto& Pair:A.Effects)Pair.Value=YardDown(Pair.Value,Dt);
    if(A.Effects.FindRef("burn")>0)
    {
        const float Before=A.HP;
        A.HP=FMath::Max(0.f,A.HP-2.4f*Dt*(1.f-A.Stats.Resist));
        Record[1-Side].Damage+=Before-A.HP;
        A.LastHurt=Clock;
    }
    if(A.HP<=0||X.Kind=="down")return;
    const bool Rest=X.Kind=="idle"||X.Kind=="move";
    if(Clock-A.LastEffort>.58f&&X.Kind!="draw")
    {
        const float Slow=A.Effects.FindRef("shock")>0?.32f:A.Guarding?.32f:Rest?1.f:.65f;
        A.Stamina=FMath::Min(A.Stats.Stamina,A.Stamina+Dt*A.Stats.StaminaRegen*Slow);
    }
    if(Clock-A.LastSpell>1.32f)A.Mana=FMath::Min(A.Stats.Mana,A.Mana+A.Stats.ManaRegen*Dt);
    if(Clock-A.LastHurt>5.5f&&Rest)
        A.HP=FMath::Min(A.Stats.HP,A.HP+(Side&&Profile.Mode=="dummy"?90.f:A.Stats.HPRegen)*Dt);
    if(Clock-A.LastHurt>1.58f)A.Poise=FMath::Min(A.Stats.Poise,A.Poise+29.f*Dt);
    if(Next.Buffer>0)
    {
        Next.Buffer=YardDown(Next.Buffer,Dt);
        if(Next.Buffer<=0)Next.Press=NAME_None;
    }
    X.Elapsed+=Dt;
    X.Progress=X.Duration>0?FMath::Min(1.f,X.Elapsed/X.Duration):0.f;
    if(X.Kind=="draw")
    {
        const float Full=W.Id=="longbow"?1.13f:.76f;
        A.Draw=FMath::Clamp(X.Elapsed/Full,0.f,1.f);X.Progress=A.Draw;
        if(Next.Press=="dodge"||Next.Block)
        {
            A.Draw=0;StartAction(Side,"idle",0);
        }
        else if(!Next.Hold||X.Elapsed>=2.5f)
        {
            const float Power=.76f+.74f*A.Draw;
            const bool Strong=A.Draw>.86f;
            const float Contact=FMath::Max(.09f,.25f-X.Elapsed);
            StartAction(Side,Strong?"heavy":"light",Strong?.46f:.39f,Contact,NAME_None,Power);
            Event("wind",Side);
            return;
        }
        else return;
    }
    if(X.Contact>0&&!X.Fired&&X.Elapsed>=X.Contact)
    {
        X.Fired=true;Strike(Side);
    }
    if(X.Kind=="block")
    {
        A.GuardTime+=Dt;
        if(Next.Block&&(Next.Press.IsNone()||Next.Press=="block"))return;
        StartAction(Side,"idle",0);
    }
    if(X.Duration>0&&X.Elapsed>=X.Duration)
    {
        if(X.Kind=="reload"){A.Reload=false;A.Draw=0;}
        StartAction(Side,"idle",0);
    }
    if(X.Kind!="idle"&&X.Kind!="move")return;
    if(A.Reload)
    {
        const float Total=1.f/A.Stats.Speed;
        StartAction(Side,"reload",Bolt?FMath::Max(1.05f,Total-.35f):FMath::Max(.23f,Total-.45f));
        Event("reload",Side);return;
    }
    const FName Key=Next.Press;
    Next.Press=NAME_None;
    if(Key.IsNone())
    {
        if(Next.Block&&A.Stamina>3){StartAction(Side,"block",0);return;}
        const FName Locomotion=A.Speed>12?"move":"idle";
        if(X.Kind!=Locomotion)StartAction(Side,Locomotion,0);
        return;
    }
    if(Key=="red"||Key=="blue"||Key=="green")
    {
        const bool Full=Key=="red"?A.HP>=A.Stats.HP:Key=="blue"?A.Mana>=A.Stats.Mana:A.Stamina>=A.Stats.Stamina;
        if(Full||A.Stock.FindRef(Key)<=0||A.Cooldowns.FindRef("flask")>0)
        {Event("out",Side,0,NAME_None,false,Key);return;}
        StartAction(Side,"drink",.73f,.43f,Key);return;
    }
    if(const auto* Spell=Spells.Find(Key))
    {
        if(A.Cooldowns.FindRef(Key)>0||A.Mana<Spell->Cost)
        {Event("out",Side,0,NAME_None,false,A.Mana<Spell->Cost?"mana":"cooldown");return;}
        if(Key=="mend"&&A.HP>=A.Stats.HP){Event("out",Side,0,NAME_None,false,"health");return;}
        A.Mana-=Spell->Cost;A.LastSpell=Clock;A.Cooldowns.Add(Key,Spell->Cooldown);
        const float Total=Key=="storm"?1.47f:Key=="mend"?1.11f:Key=="spark"?.54f:Key=="ward"?.5f:.8f;
        StartAction(Side,"cast",Total,Total*(Key=="storm"?.76f:.59f),Key);
        if(Key=="storm")A.Action.Target=Fighters[1-Side].Feet;
        Event("charge",Side,0,Spell->Type);
        return;
    }
    const bool Dodge=Key=="dodge",Bash=Key=="bash",Heavy=Key=="heavy";
    if(!Dodge&&!Bash&&!Heavy&&Key!="light")return;
    const float Cost=Dodge?(A.Has("slip")?17.f:25.f):Bash?18.f:A.Stats.Cost*(Heavy?1.62f:1.f);
    if(A.Stamina+.001f<Cost){Event("out",Side,0,NAME_None,false,"stamina");return;}
    A.Stamina=FMath::Max(0.f,A.Stamina-Cost);A.LastEffort=Clock;
    if(Dodge)
    {
        StartAction(Side,"dodge",.51f);
        const FVector F=A.Facing(),R=FVector::CrossProduct(FVector::UpVector,F);
        FVector V=F*Next.Ahead+R*Next.Right;
        X.Heading=V.IsNearlyZero()?-F:V.GetSafeNormal();
        A.Invulnerable=A.Has("slip")?.36f:.28f;
        Event("dodge",Side);return;
    }
    if(Bash){StartAction(Side,"bash",.63f,.225f);Event("wind",Side);return;}
    if(Bow&&!Bolt&&!Heavy&&Next.Hold)
    {
        StartAction(Side,"draw",2.5f);
        Event("charge",Side);return;
    }
    const float Time=Bow?(Bolt?.43f:Heavy?.85f:.48f):(Heavy?1.46f:1.f)/A.Stats.Speed;
    const float At=Bow?(Bolt?.15f:Heavy?.59f:.25f):Time*(Heavy?.575f:.425f);
    StartAction(Side,Key,Time,At,NAME_None,Heavy?(Bolt?1.13f:1.52f):1.f);
    Event("wind",Side);
}

void FYard::Advance(float Dt,bool Think)
{
    if(Page!="arena")return;
    constexpr float Unit=1.f/120.f;
    Fraction+=FMath::Clamp(Dt,0.f,.15f);
    while(Fraction>=Unit-.0000001f&&Page=="arena")
    {
        Fraction-=Unit;
        Step(Unit,Think);
    }
}

void FYard::Step(float Dt,bool Think)
{
    Clock+=Dt;
    Events.RemoveAll([this](const FYardEvent& E){return Clock-E.Clock>2.f;});
    if(Phase!="fight")
    {
        for(auto& A:Fighters)
        {
            A.Clock=Clock;
            if(Phase=="finish"&&A.Action.Duration>0)
            {
                A.Action.Elapsed+=Dt;
                A.Action.Progress=FMath::Min(1.f,A.Action.Elapsed/A.Action.Duration);
            }
        }
        Countdown-=Dt;
        if(Countdown>0)return;
        if(Phase=="ready"){Phase="fight";NextStrike=Clock+.48f;Countdown=0;return;}
        if(Phase=="finish")
        {
            if(Crossing()&&Round==1&&Winner==0)
            {
                // One expedition. The intermission restores a quarter of
                // maximum health, a full breath and no flasks or mana.
                const auto Previous=Fighters[0];
                Events.Reset();++Round;PrepareRound();
                auto& A=Fighters[0];
                A.HP=FMath::Min(A.Stats.HP,Previous.HP+.25f*A.Stats.HP);
                A.Mana=Previous.Mana;A.Stock=Previous.Stock;
                A.Cooldowns=Previous.Cooldowns;
                A.LastHurt=Clock;A.LastSpell=Clock;
            }
            else if(Profile.Mode=="drill"||Crossing()||FMath::Max(Score[0],Score[1])>ContestLength()/2)
                Settle();
            else {Round++;PrepareRound();}
        }
        return;
    }
    FightSeconds+=Dt;
    if(Think)Decide(Dt);
    Position(Dt);
    for(int32 Side=0;Side<2;Side++)Act(Side,Dt);
    Projectiles(Dt);
    if(Hunting())YardHunt::Awaken(*this);
    CheckRound();
}

void FYard::CheckRound()
{
    if(Phase!="fight")return;
    if(Profile.Mode=="dummy")
    {
        if(Fighters[1].HP<=0)Fighters[1].HP=Fighters[1].Stats.HP;
        return;
    }
    if(Profile.Mode=="drill")
    {
        for(auto& A:Fighters)A.HP=FMath::Max(1.f,A.HP);
        if(Passes<5)return;
        Winner=0;
    }
    else
    {
        if(Fighters[0].HP>0&&Fighters[1].HP>0)return;
        Winner=Fighters[0].HP>0?0:1;
    }
    Phase="finish";Countdown=1.65f;Score[Winner]++;
    Shots.Reset();Events.RemoveAll([](const FYardEvent& E){return E.Kind=="step";});
    for(auto& A:Fighters)
    {
        A.Speed=A.Forward=A.Strafe=0;A.Velocity=FVector::ZeroVector;
        A.HP=FMath::Max(0.f,A.HP);
        StartAction(A.Side,A.Side==Winner?"idle":"down",1.54f);
    }
    Event("down",1-Winner);Event(Winner==0?"win":"lose",Winner);
}

void FYard::Settle()
{
    Phase="over";Page="result";
    // Story encounters have their own consequences and no practice purse.
    if(ChapterCombat)return;
    if(Profile.Mode=="duel"||Hunting())
    {
        if(Winner==0)
        {
            Wins=FMath::Min(Wins+1,1000000);
            const int32 Prize=Profile.Difficulty=="easy"?8:Profile.Difficulty=="expert"?24:15;
            int32 Bonus=0;
            if(Hunting())
            {
                auto Award=[&](FName Id)
                {
                    if(Seals.Contains(Id))return;
                    Seals.Add(Id);Bonus+=12;
                };
                Award(Profile.Quarry);
                if(Crossing())
                {
                    Award(YardHunt::Partner(Profile.Quarry));
                    if(!Crossed)Bonus+=20;
                    Crossed=true;
                }
                if(YardHunt::Completed(Seals))
                {
                    Profile.Owned.AddUnique("fare");
                    if(HasNext)NextBuild.Owned.AddUnique("fare");
                }
            }
            WonCoins=FMath::Min(99999-Profile.Coins,Prize*(Crossing()?2:(ContestLength()+1)/2)+Bonus);
            Profile.Coins+=WonCoins;
        }
        else Losses=FMath::Min(Losses+1,1000000);
        if(SaveEnabled)Save();
    }
}

#include "Yard.h"
#include "YardHunt.h"

void FYard::Position(float Dt)
{
    Range=float(FVector::Dist2D(Fighters[0].Feet,Fighters[1].Feet));
    for(int32 Side=0;Side<2;Side++)
    {
        auto& A=Fighters[Side];
        const auto& X=A.Action;
        const auto& Move=Input[Side];
        const auto& B=Fighters[1-Side];
        const float Facing=float((B.Feet-A.Feet).Rotation().Yaw);
        const bool Attack=X.Kind=="heavy"||X.Kind=="light"||X.Kind=="bash";
        const bool Free=!Attack&&X.Kind!="stagger"&&X.Kind!="dodge";
        const float Turn=Dt*(Free?540.f:X.Fired?96.f:185.f);
        A.Yaw=FMath::FixedTurn(A.Yaw,Facing,Turn);
        const FVector F=A.Facing(),R=FVector::CrossProduct(FVector::UpVector,F);
        const float Slow=A.Effects.FindRef("chill")>0?.62f:1.f;
        const float Gain=X.Kind=="idle"||X.Kind=="move"?1.f:X.Kind=="block"?.56f:
            X.Kind=="reload"?.4f:X.Kind=="draw"?.47f:X.Kind=="drink"?.28f:
            X.Kind=="cast"?.15f:Attack?.23f:0.f;
        const FVector Direction=(F*Move.Ahead+R*Move.Right).GetClampedToMaxSize(1.);
        const FVector Wanted=Direction*(A.Stats.Move*Gain*Slow*(Move.Ahead<0?.83f:1.f));
        A.Velocity=FMath::VInterpTo(A.Velocity,Wanted,Dt,Gain>.15f?18.f:37.f);
        FVector Step=A.Velocity;
        if(X.Kind=="dodge")
        {
            const float Sweep=FMath::Sin(PI*FMath::Min(1.f,X.Elapsed/.45f));
            Step=X.Heading*(644.f*Sweep);
        }
        if(Attack&&Items.FindChecked(A.Weapon()).Family!="bow"&&!X.Fired)
        {
            const float At=FMath::Clamp(X.Elapsed/FMath::Max(X.Contact,.001f),0.f,1.f);
            const float Lunge=X.Kind=="heavy"?(A.Creature=="gryphon"?88.f:A.Creature=="hound"?92.f:48.f):22.f;
            Step+=X.Heading*(Lunge*1.5708f*FMath::Sin(PI*At)/FMath::Max(.12f,X.Contact));
        }
        A.Impulse*=FMath::Exp(-9.5f*Dt);
        if(Profile.Mode=="dummy"&&Side)Step=A.Impulse=A.Velocity=FVector::ZeroVector;
        const FVector Before=A.Feet;
        A.Feet+=(Step+A.Impulse)*Dt;
        A.Feet=Centre+(A.Feet-Centre).GetClampedToMaxSize(Radius);
        const FVector Actual=(A.Feet-Before)/Dt;
        A.Speed=float(Actual.Size2D());
        A.Forward=float(FVector::DotProduct(F,Actual));A.Strafe=float(FVector::DotProduct(R,Actual));
        A.Foot+=A.Speed*Dt;
        if(A.Foot>76.f&&A.Speed>40&&X.Kind!="dodge"){Event("step",Side);A.Foot=0;}
    }
    // Resolve the two body discs symmetrically, including along the edge.
    const double Spacing=Hunting()?YardHunt::Spacing(Fighters[1].Creature):94.;
    for(int32 J=0;J<4;J++)
    {
        const FVector Delta=Fighters[1].Feet-Fighters[0].Feet;
        const double Length=Delta.Size2D();
        if(Length>=Spacing)break;
        const FVector Axis=Length>.01?Delta/Length:FVector::ForwardVector;
        const double Share=Profile.Mode=="dummy"?1.:.5;
        Fighters[0].Feet-=Axis*((Spacing-Length)*Share);
        Fighters[1].Feet+=Axis*((Spacing-Length)*(1.-Share));
        for(auto& A:Fighters)A.Feet=Centre+(A.Feet-Centre).GetClampedToMaxSize(Radius);
    }
    Range=float(FVector::Dist2D(Fighters[0].Feet,Fighters[1].Feet));
}

// Leon only samples visible actions at decision times. He never reads the
// visitor's queued command, cooldowns or future projectile endpoints.
void FYard::Decide(float Dt)
{
    if(Hunting()){YardHunt::Decide(*this,Dt);return;}
    FYardIntent& I=Input[1];
    const auto& Trainer=Fighters[1];
    const auto& Player=Fighters[0];
    if(Profile.Mode=="dummy"){I=FYardIntent{};return;}
    if(Profile.Mode=="drill")
    {
        I.Ahead=Range>150.f?.65f:0.f;I.Right=0;I.Block=false;
        if(Range<168&&Clock>=NextStrike&&(Trainer.Action.Kind=="move"||Trainer.Action.Kind=="idle"))
        {
            I.Queue((Drill++%3)==1?"light":"heavy");NextStrike=Clock+2.15f;
        }
        return;
    }
    const bool Novice=Profile.Difficulty=="easy",Expert=Profile.Difficulty=="expert";
    const auto& X=Trainer.Action;
    const auto& Seen=Player.Action;
    const auto& W=Items.FindChecked(Trainer.Weapon());
    const bool Bow=W.Family=="bow",Caster=Trainer.Build=="sage";
    if(X.Kind=="draw")I.Hold=X.Elapsed<(Expert?.74f:Novice?.36f:.61f);
    else I.Hold=false;
    AIThink-=Dt;
    if(AIThink>0)return;
    AIThink=Dice.FRandRange(.8f,1.19f)*(Novice?.295f:Expert?.095f:.172f);
    if(Clock>=AICommit)
    {
        AICommit=Clock+Dice.FRandRange(.68f,1.69f);
        AIShift=Dice.FRand()>.5f?1.f:-1.f;
    }
    I.Ahead=0;I.Right=0;I.Block=false;
    const bool Windup=(Seen.Kind=="light"||Seen.Kind=="heavy"||Seen.Kind=="bash")&&!Seen.Fired;
    const bool Warning=Seen.Kind=="cast"&&Seen.Spell=="storm"&&!Seen.Fired;
    const bool Defense=Trainer.Stamina>20&&X.Kind!="stagger"&&X.Kind!="reload";
    const float React=Novice?.29f:Expert?.13f:.225f;
    const bool Incoming=Shots.ContainsByPredicate([&](const FYardShot& S){
        return S.Owner==0&&FVector::Dist2D(S.Position,Trainer.Feet)<370.;
    });
    const bool Threat=Defense&&((Windup&&Seen.Elapsed>=React&&Range<Player.Stats.Reach+60)||
        Incoming||(Warning&&Seen.Elapsed>.52f));
    if(Threat&&Dice.FRand()<(Novice?.39f:Expert?.91f:.69f))
    {
        if((Warning||Bow||Dice.FRand()<.18f)&&Trainer.Stamina>=26)
        {
            I.Right=AIShift;I.Ahead=-.29f;I.Queue("dodge");
        }
        else I.Block=true;
        return;
    }
    const bool Spent=Trainer.Stamina<19;
    const float Preferred=Bow?595.f:Caster&&Trainer.Mana>22?418.f:Trainer.Stats.Reach-15.f;
    const double RadiusUsed=(Trainer.Feet-Centre).Size2D();
    const bool Edge=RadiusUsed>Radius-104;
    if(Edge)
    {
        const FVector Across=FVector::CrossProduct(FVector::UpVector,Trainer.Facing());
        const double Corridor=FVector::DotProduct(Across,Centre-Trainer.Feet);
        if(FMath::Abs(Corridor)>55.)AIShift=Corridor>0?1:-1;
    }
    if(Range>Preferred+18)I.Ahead=Novice?.63f:.91f;
    if(Range<(Spent?Preferred+83:Preferred-40))I.Ahead=Edge?.04f:-.66f;
    if(Edge||Range<Preferred+180.f)I.Right=AIShift*(Edge?.74f:Novice?.14f:.32f);
    if(Spent)
    {
        I.Ahead=Edge?.37f:-.68f;return;
    }
    if(X.Kind!="idle"&&X.Kind!="move"&&X.Kind!="block")return;
    if(Clock<NextStrike)
    {
        if(Trainer.Build=="warden"&&Range<215&&Trainer.Stamina>35&&Dice.FRand()<.45f)I.Block=true;
        return;
    }
    FName Key;
    auto Can=[&](FName Id)
    {
        return Trainer.Spells.Contains(Id)&&Trainer.Mana>=Spells[Id].Cost&&Trainer.Cooldowns.FindRef(Id)<=0;
    };
    if(Can("mend")&&Trainer.HP<Trainer.Stats.HP*.36f&&Range>244)Key="mend";
    else if(Can("ward")&&Range>202&&AICycle%5==1)Key="ward";
    else if(Range<135&&Player.Guarding&&Trainer.Stamina>=18)Key="bash";
    else if(Trainer.Build=="duelist"&&Can("flame")&&Range>230)Key="flame";
    else if(Caster&&Can("storm")&&Range>222&&AICycle>0)Key="storm";
    else if((Caster||Bow)&&Can("frost")&&(Caster||Range<310))Key="frost";
    else if(Expert&&Can("spark")&&Range>268&&AICycle%3==2)Key="spark";
    else if(Bow)
    {
        if(Range<174&&Trainer.Stamina>29){I.Right=AIShift;I.Ahead=-.93f;Key="dodge";}
        else {Key="light";I.Hold=W.Id!="crossbow"&&Range>320;}
    }
    else if(Range<=Trainer.Stats.Reach+(Novice?5.f:Expert?35.f:20.f))
    {
        const bool Heavy=Trainer.Stamina>=Trainer.Stats.Cost*1.62f&&(Player.Guarding||
            Dice.FRand()<(Trainer.Build=="breaker"?.58f:.28f));
        if(Trainer.Stamina>=Trainer.Stats.Cost)Key=Heavy?"heavy":"light";
    }
    if(Key.IsNone())return;
    I.Queue(Key);
    ++AICycle;
    const float Rest=Novice?1.04f:Expert?.18f:.46f;
    const float Length=Key=="heavy"?1.46f/Trainer.Stats.Speed:Key=="light"?1.f/Trainer.Stats.Speed:.64f;
    NextStrike=Clock+Length+Rest*Dice.FRandRange(.72f,1.32f);
}

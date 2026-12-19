#include "Yard.h"
#include "YardHunt.h"
#include "YardArms.h"

void FYard::Strike(int32 Side)
{
    auto& A=Fighters[Side];
    auto& B=Fighters[1-Side];
    auto& X=A.Action;
    const auto& W=Items.FindChecked(A.Weapon());
    const bool Spell=X.Kind=="cast",Bash=X.Kind=="bash";
    if(X.Kind=="drink")
    {
        const FName Id=X.Spell;
        if(A.Stock.FindRef(Id)<=0)return;
        A.Stock[Id]--;A.Cooldowns.Add("flask",5.75f);
        if(Id=="red")
        {
            const float Before=A.HP;
            A.HP=FMath::Min(A.Stats.HP,A.HP+48);
            Record[Side].Healing+=A.HP-Before;
        }
        if(Id=="blue")A.Mana=FMath::Min(A.Stats.Mana,A.Mana+55);
        if(Id=="green")A.Stamina=FMath::Min(A.Stats.Stamina,A.Stamina+65);
        Event("drink",Side,0,Id,false,Id);
        return;
    }
    if(Spell)
    {
        const FYardItem& Art=Spells.FindChecked(X.Spell);
        if(Art.Heal>0)
        {
            const float Was=A.HP;
            A.HP=FMath::Min(A.Stats.HP,A.HP+Art.Heal*A.Stats.SpellPower+(A.Has("refuge")?12.f:0.f));
            Event("heal",Side,A.HP-Was,"heal");return;
        }
        if(Art.Ward>0)
        {
            A.Effects.Add("ward",Art.Ward+(A.Has("refuge")?2.f:0.f));
            Event("cast",Side,0,"ward");return;
        }
        Event("cast",Side,0,Art.Type);
        if(X.Spell=="storm")
        {
            if(FVector::Dist2D(B.Feet,X.Target)>164||B.Invulnerable>0)
            {
                const FVector Ground=X.Target+FVector(0,0,3);
                Event("miss",Side,0,"shock",false,NAME_None,X.Kind,X.Spell,&Ground);
            }
            else Impact(Side,X.Kind,X.Spell,1);
            return;
        }
    }
    if(!Bash&&(W.Family=="bow"||Spell))
    {
        FYardShot Shot;
        Shot.Owner=Side;Shot.Power=X.Power;Shot.Kind=X.Kind;Shot.Spell=X.Spell;Shot.Weapon=W.Id;
        Shot.Gravity=Spell?0.f:980.f;
        const float Speed=Spell?(X.Spell=="spark"?1650.f:X.Spell=="frost"?1260.f:1080.f):
            W.Id=="crossbow"?3450.f:W.Id=="longbow"?2960.f:2330.f;
        const FVector Front=A.Facing();
        const FVector Fallback=A.Feet+Front*55+FVector(0,0,138);
        const FVector Socket=Arms?Arms->Socket(Side,Spell?"hand":"muzzle"):Fallback;
        Shot.Position=FVector::Dist(Socket,Fallback)<118.?Socket:Fallback;
        Shot.Radius=Spell?14.f:4.f;
        // Aim at the chest where it was at release. Lateral motion afterwards
        // can evade the shaft. Solve the vertical component for flight time.
        const FVector End=B.Feet+FVector(0,0,119);
        const FVector Gap=End-Shot.Position;
        const float Time=FMath::Max(.025f,float(Gap.Size2D())/Speed);
        Shot.Velocity=Gap/Time;
        Shot.Velocity.Z+=Shot.Gravity*.5f*Time;
        if(!Spell)
        {
            A.Reload=true;
            Event("fire",Side,0,"pierce");
        }
        Shots.Add(Shot);
        return;
    }
    Event("swing",Side,0,Bash?"crush":W.Type);
    const float Distance=float(FVector::Dist2D(A.Feet,B.Feet));
    float Reach=Bash?137.f:A.Stats.Reach;
    // The Lion keeps the two roots 139 cm apart. Without room to meet
    // the near side of its body, a bash falls short even at full contact
    // and the recommended mace works only on the exact spacing boundary.
    if(!B.Creature.IsNone())Reach=FMath::Max(Reach,YardHunt::Spacing(B.Creature)+12.f);
    const float Alignment=float(FVector::DotProduct(X.Heading,(B.Feet-A.Feet).GetSafeNormal2D()));
    if(Distance>Reach||Alignment<(W.Id=="spear"?.72f:.32f)||B.Invulnerable>0)
    {
        Event("miss",Side);
        if(Profile.Mode=="drill"&&Side==1&&B.Invulnerable>0)++Passes;
        A.Chain=0;return;
    }
    float Force=X.Power;
    // The Ferryman hooks at the haft and draws inward. A human spear
    // still needs space in front of its point.
    if(W.Id=="spear"&&A.Creature.IsNone()&&Distance<113.f)Force*=.66f;
    if(!Bash)
    {
        A.Chain=A.Combo>0?(A.Chain+1)%3:1;
        if(A.Chain==0)Force*=1.25f;
        A.Combo=1.44f;
    }
    Impact(Side,X.Kind,NAME_None,Force);
}

void FYard::Projectiles(float Dt)
{
    for(int32 Index=Shots.Num()-1;Index>=0;--Index)
    {
        auto& S=Shots[Index];
        const int32 Side=S.Owner;
        auto& A=Fighters[Side];
        const auto& B=Fighters[1-Side];
        const FVector From=S.Position;
        S.Position+=S.Velocity*Dt-FVector(0,0,.5f*S.Gravity*Dt*Dt);
        S.Velocity.Z-=S.Gravity*Dt;
        S.Age+=Dt;S.Distance+=float((S.Position-From).Size());
        // Sweep the last segment against a vertical capsule. A single
        // point test can step right through a torso at crossbow velocity.
        FVector OnShot,OnBody;
        FMath::SegmentDistToSegmentSafe(From,S.Position,B.Feet+FVector(0,0,42),
            B.Feet+FVector(0,0,154),OnShot,OnBody);
        const bool Hit=FVector::DistSquared(OnShot,OnBody)<FMath::Square(26.+S.Radius);
        const bool End=S.Position.Z<Centre.Z||FVector::Dist2D(S.Position,Centre)>Radius+58||
            S.Distance>(S.Spell.IsNone()?A.Stats.Reach:1830.f)||S.Age>2.3f;
        if(!Hit&&!End)continue;
        if(Hit&&B.Invulnerable<=0)
            Impact(Side,S.Kind,S.Spell,S.Power,S.Distance);
        else
        {
            Event("miss",Side,0,NAME_None,false,NAME_None,S.Kind,S.Spell,&S.Position);
        }
        Shots.RemoveAtSwap(Index,1,EAllowShrinking::No);
    }
}

void FYard::Impact(int32 Side,FName Kind,FName Spell,float Power,float Flight)
{
    FYardFighter& A=Fighters[Side];
    FYardFighter& B=Fighters[1-Side];
    const auto& W=Items.FindChecked(A.Weapon());
    const bool Magic=!Spell.IsNone(),Shot=Flight>0,Bash=Kind=="bash",Heavy=Kind=="heavy";
    const bool Edge=!Magic&&!Shot&&!Bash;
    const bool Charged=Edge&&W.Magic>0&&A.Mana>=(W.Id=="froststaff"?9.f:8.f);
    const bool FarEye=Shot&&!Magic&&A.Has("needle")&&Heavy&&Flight>=500;
    const bool Counter=Edge&&A.CounterTime>0;
    FName Type=Magic?Spells.FindChecked(Spell).Type:Bash?"crush":W.Type;
    if(!Side&&Profile.Mode=="drill")Power*=.2f;
    if(Side&&Profile.Difficulty=="easy")Power*=.72f;
    if(FarEye)Power*=1.3f;
    if(Counter){Power*=1.45f;A.CounterTime=0;}
    const float Armour=B.Stats.Armor*(B.Effects.FindRef("sunder")>0?.667f:1.f);
    const float Effective=Armour*(1.f-(Bash?.08f:A.Stats.Pierce));
    const float Mitigation=91.f/(91.f+Effective);
    const bool Ward=B.Effects.FindRef("ward")>0;
    const bool Guard=B.Guarding&&FVector::DotProduct(B.Facing(),(A.Feet-B.Feet).GetSafeNormal2D())>.33;
    const bool Parry=Guard&&!Magic&&!Bash&&B.GuardWindow>0&&(!Shot||!B.Shield().IsNone());
    float Contact=Bash?(A.Shield().IsNone()?6.f:11.f):A.Stats.Damage;
    float Damage=Magic?Spells.FindChecked(Spell).Damage*A.Stats.SpellPower*(1.f-B.Stats.Resist):Contact*Mitigation;
    FName Outcome="impact";
    if(Parry)
    {
        B.GuardWindow=0;B.Stamina=FMath::Min(B.Stats.Stamina,B.Stamina+8);
        if(B.Gear.FindRef("charm")=="fare")B.Mana=FMath::Min(B.Stats.Mana,B.Mana+10.f);
        if(B.Has("riposte"))B.CounterTime=2.f;
        if(!Shot)
        {
            StartAction(Side,"stagger",.71f);
            A.Impulse-=A.Facing()*156.;
        }
        Event("parry",Side,0,Type,false,NAME_None,Kind,Spell);
        if(Profile.Mode=="drill"&&Side==1)++Passes;
        return;
    }
    // A charge adds an element to the physical blow. Keep both parts
    // separate so a frost-resistant Lion still takes the staff's crush.
    if(!B.Creature.IsNone())Damage*=YardHunt::Scale(B.Creature,Type);
    if(Charged)
    {
        A.Mana-=W.Id=="froststaff"?9.f:8.f;
        A.LastSpell=Clock;Type=W.Element;
        float Extra=W.Magic*(1.f-B.Stats.Resist);
        if(!B.Creature.IsNone())Extra*=YardHunt::Scale(B.Creature,Type);
        Damage+=Extra;
    }
    Damage*=Power*(Ward?(Magic?.24f:.59f):1.f);
    bool Broke=false;
    if(Guard)
    {
        const float Drain=(Bash?42.f:Magic?11.f:Contact*(W.Id=="axe"?1.11f:.73f))*
            Power*B.Stats.GuardCost*(B.Shield().IsNone()?1.21f:.92f);
        B.LastEffort=Clock;B.Stamina=FMath::Max(0.f,B.Stamina-Drain);
        Broke=B.Stamina<=.001f;
        if(Broke)
        {
            Outcome="break";Damage*=.76f;
            StartAction(1-Side,"stagger",1.06f);B.GuardDelay=1.1f;
        }
        else
        {
            const float Block=B.Stats.Block*(Magic?.37f:Shot&&B.Shield().IsNone()?.16f:Bash?.36f:1.f);
            Damage*=1.f-Block;
            Outcome="block";
        }
    }
    if(!Guard||Broke)
    {
        if(!Ward&&(Magic||Charged))
        {
            const float More=A.Has("echo")?2.f:0;
            if(Type=="fire")B.Effects.Add("burn",4.f+More);
            if(Type=="frost")B.Effects.Add("chill",3.f+More);
            if(Type=="shock")
            {
                B.Effects.Add("shock",2.2f);
                B.Stamina=FMath::Max(0.f,B.Stamina-(More>0?27.f:14.f));B.LastEffort=Clock;
            }
        }
        if(Heavy&&Edge&&A.Has("sunder"))B.Effects.Add("sunder",5.f);
        if(!Broke)
        {
            const float Force=(Bash?65.f:Heavy?38.f:19.f)*(W.Id=="mace"?1.27f:1.f);
            B.Poise-=Force*(Ward?.5f:1.f);
            const bool Stagger=B.Poise<=0;
            const bool Free=B.Action.Kind=="move"||B.Action.Kind=="idle";
            if(Stagger||Free)
            {
                if(Stagger)B.Poise=B.Stats.Poise;
                StartAction(1-Side,Stagger?"stagger":"hit",Stagger?.47f:.197f);
            }
        }
    }
    B.Impulse+=(B.Feet-A.Feet).GetSafeNormal2D()*(Bash?365.:Broke?249.:Heavy?154.:69.);
    // The archer's charged arrow applies its effect on an actual capsule
    // hit. A close bash and a spell using the same bow never trigger it.
    const bool Natural=A.Creature=="archer"?(Shot&&!Magic&&!Bash):Edge;
    if(!A.Creature.IsNone()&&A.ChapterSkin.IsNone()&&!Ward&&(!Guard||Broke)&&Natural)
        YardHunt::OnContact(A,B,Heavy);
    // The damage readout shows the force of the blow. The record counts
    // only health actually lost, even on a finishing blow.
    Record[Side].Damage+=FMath::Min(B.HP,Damage);
    B.HP=FMath::Max(0.f,B.HP-Damage);
    B.LastHurt=Clock;
    Event(Outcome,Side,Damage,Type,Counter||FarEye,NAME_None,Kind,Spell);
}

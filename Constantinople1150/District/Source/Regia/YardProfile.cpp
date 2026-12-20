#include "Yard.h"
#include "YardHunt.h"

FYardStats FYard::Attributes(const FYardProfile& P)const
{
    FYardStats S;
    auto Has=[&P](FName T){return P.Talents.Contains(T);};
    auto Wears=[&P](FName Slot,FName Id){return P.Gear.FindRef(Slot)==Id;};
    for(const auto& Slot:P.Gear)
    {
        if(const auto* Item=Items.Find(Slot.Value))
        {
            S.Armor+=Item->Armor;S.Weight+=Item->Weight;
            S.Block=FMath::Max(S.Block,Item->Block);
        }
    }
    const FYardItem& W=Items.FindChecked(P.Gear.FindRef("weapon"));
    const bool Bow=W.Family=="bow";
    const float LoadRatio=FMath::Clamp(S.Weight/S.Capacity,0.f,1.2f);
    S.Damage=W.Damage*(Bow?(Has("fletch")?1.16f:1.f):(Has("iron")?1.10f:1.f));
    S.Pierce=FMath::Min(.85f,W.Pierce+(Has("wedge")?.15f:0.f));
    S.Reach=W.Reach;
    S.Speed=W.Speed*(Bow&&Wears("hands","bracers")?1.1f:1.f)*(1.f-.085f*LoadRatio);
    S.Cost=W.Cost*(1.f+.15f*LoadRatio);
    S.GuardCost=(Has("wall")?.75f:1.f)*(W.Id=="staff"?.75f:1.f);
    S.Move*=(Has("step")?1.09f:1.f)*(1.f-.26f*LoadRatio);
    S.Poise=34.f+.44f*S.Armor;
    S.StaminaRegen*=(1.f-.23f*LoadRatio);
    if(Has("step"))S.Stamina+=12;
    if(Has("breath"))S.StaminaRegen+=6;
    if(Has("ink")){S.Mana+=22;S.ManaRegen+=2;}
    if(Has("shell")){S.HP+=10;S.Resist+=.18f;}
    if(Has("focus"))S.SpellPower+=.18f;
    if(W.Id=="froststaff")S.SpellPower+=.12f;
    if(Wears("torso","robe")){S.Mana+=18;S.Resist+=.14f;}
    if(Wears("charm","sun")){S.HP+=20;S.HPRegen+=.9f;}
    if(Wears("charm","wave")){S.Stamina+=18;S.StaminaRegen+=3;}
    if(Wears("charm","owl")){S.Mana+=25;S.ManaRegen+=3;}
    if(Wears("charm","balance")){S.Poise+=12;S.GuardCost*=.85f;}
    if(Wears("charm","knot")){S.ManaRegen+=2;S.StaminaRegen+=3;}
    if(Wears("charm","fare"))S.Resist+=.08f;
    return S;
}

// Copy before trying a transaction. Rejection must leave the current build,
// shield and purse intact. A shield can be stowed by a two-handed weapon,
// never by a failed purchase.
bool FYard::Trial(FYardProfile& P,FName Type,FName Id,FName Slot,int32 Index)const
{
    if(P.Locked)return false;
    auto Next=P;
    if(Type=="equip"||Type=="buy"||Type=="sell")
    {
        const auto* D=Items.Find(Id);
        if(!D)return false;
        const bool Has=P.Owned.Contains(Id);
        if(Type=="buy")
        {
            if(Has||D->Price<=0||P.Coins<D->Price)return false;
            Next.Owned.Add(Id);Next.Coins-=D->Price;
        }
        else if(Type=="sell")
        {
            if(!Has||P.Starter.Contains(Id)||P.Gear.FindRef(D->Slot)==Id||D->Price<=0)return false;
            if(P.Coins>99999-(D->Price*3)/5)return false;
            Next.Owned.Remove(Id);Next.Coins+=(D->Price*3)/5;
        }
        else
        {
            if(!Has)return false;
            if(D->Slot=="shield"&&Items.FindChecked(P.Gear.FindRef("weapon")).Hands==2)return false;
            Next.Gear.Add(D->Slot,Id);
            if(D->Hands==2)Next.Gear.Add("shield",NAME_None);
        }
    }
    else if(Type=="remove")
    {
        const FName Part=Slot.IsNone()?Id:Slot;
        if(!Slots.Contains(Part)||Part=="weapon"||P.Gear.FindRef(Part).IsNone())return false;
        Next.Gear[Part]=NAME_None;
    }
    else if(Type=="spell")
    {
        if(!Spells.Contains(Id)||!P.Spells.IsValidIndex(Index))return false;
        int32 Previous=P.Spells.IndexOfByKey(Id);
        if(Previous!=INDEX_NONE)Next.Spells[Previous]=P.Spells[Index];
        Next.Spells[Index]=Id;
    }
    else if(Type=="learn"||Type=="refund")
    {
        const auto* T=Talents.Find(Id);
        if(!T)return false;
        if(Type=="learn")
        {
            if(P.Points<=0||P.Talents.Contains(Id)||(!T->Parent.IsNone()&&!P.Talents.Contains(T->Parent)))return false;
            Next.Talents.Add(Id);Next.Points--;
        }
        else
        {
            if(!P.Talents.Contains(Id))return false;
            for(FName Key:P.Talents)if(Talents.FindChecked(Key).Parent==Id)return false;
            Next.Talents.Remove(Id);Next.Points++;
        }
    }
    else if(Type=="reset")
    {
        Next.Talents.Reset();Next.Points=5;
    }
    else if(Type=="build")
    {
        const auto* B=Builds.Find(Id);
        if(!B)return false;
        Next.Build=Id;Next.Gear=B->Gear;Next.Spells=B->Spells;Next.Talents=B->Talents;
        Next.Points=5-Next.Talents.Num();
    }
    else if(Type=="trainer"&&Builds.Contains(Id))Next.Trainer=Id;
    else if(Type=="quarry"&&YardHunt::Find(Id))
    {
        Next.Quarry=Id;
        if(!YardHunt::Guardian(Id))Next.Relay=false;
    }
    else if(Type=="relay"&&P.Mode=="hunt"&&YardHunt::Guardian(P.Quarry)&&(Index==0||Index==1))
        Next.Relay=Index==1;
    else if(Type=="difficulty"&&Difficulties.Contains(Id))Next.Difficulty=Id;
    else if(Type=="mode"&&(Id=="duel"||Id=="dummy"||Id=="drill"||Id=="hunt"))
    {
        Next.Mode=Id;
        if(Id!="hunt")Next.Relay=false;
    }
    else if(Type=="rounds"&&(Index==1||Index==3||Index==5))Next.Rounds=Index;
    else return false;
    const auto S=Attributes(Next);
    if(S.Weight>S.Capacity)return false;
    P=MoveTemp(Next);
    return true;
}

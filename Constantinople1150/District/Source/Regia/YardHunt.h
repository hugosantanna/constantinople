#pragma once
#include "CoreMinimal.h"

struct FYard;
struct FYardFighter;

// Fictional opponents have separate keys. A hunt can never turn a monster
// into a player build, a merchant item or evidence in the baker's case.
struct FYardQuarry
{
    FName Id,Weapon,Spell,Weakness,Affinity;
    const TCHAR* EN;
    const TCHAR* PT;
    const TCHAR* TraitEN;
    const TCHAR* TraitPT;
    const TCHAR* HintEN;
    const TCHAR* HintPT;
    float Life,Stamina,Mana,Armour,Resistance,Poise,Damage,Speed,Reach,Rate,Pierce,Guard,Spacing;
    FString Name(bool Portuguese) const {return Portuguese?PT:EN;}
    FString Trait(bool Portuguese) const {return Portuguese?TraitPT:TraitEN;}
    FString Hint(bool Portuguese) const {return Portuguese?HintPT:HintEN;}
    FString Clue(bool Portuguese) const;
    float Health(FName Difficulty)const
    {
        const bool Bulwark=Id=="sentinel";
        return Life*(Difficulty=="easy"?.78f:Difficulty=="expert"?(Bulwark?1.06f:1.16f):1.f);
    }
};

namespace YardHunt
{
    TConstArrayView<FYardQuarry> All();
    const FYardQuarry* Find(FName Id);
    FName Cycle(FName Current,int32 Direction);
    bool Completed(TConstArrayView<FName> Seals);
    bool Guardian(FName Id);
    FName Partner(FName Id);
    int32 Stories(TConstArrayView<FName> Seals);
    void Awaken(FYard& G);
    void Prepare(FYardFighter& F,const FYardQuarry& Q,FName Difficulty);
    void Decide(FYard& G,float Dt);
    float Scale(FName Id,FName DamageType);
    float Spacing(FName Id);
    void OnContact(FYardFighter& A,FYardFighter& B,bool Heavy);
    bool Verify(FString& Report,const FString& ReviewFile);
}

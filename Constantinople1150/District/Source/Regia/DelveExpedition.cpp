#include "Delve.h"
#include "CryptChoice.h"

bool FDelve::CheckWithdrawal()
{
    if(!V.Expedition||V.Phase==EDelvePhase::Won||V.Phase==EDelvePhase::Fallen||
        V.Phase==EDelvePhase::Ready||Withdraw>0.f)return true;
    if(V.Pack.PalaceSeed)
        Hint(TEXT("Abandon your finds? Press B again for the workshop."),
            TEXT("Abandonar o saque? Aperte B de novo para ir à oficina."),2.6f);
    else Hint(TEXT("Abandon your finds? Press B again to return home."),
        TEXT("Abandonar o saque? Aperte B de novo para voltar."),2.6f);
    Withdraw=2.6f;
    return false;
}

void FDelve::ChooseDoor()
{
    if(V.Near==1)
    {
        if(!Run->Secure(V.Pack))
        {
            V.SaveFailed=true;
            return;
        }
        V.SaveFailed=false;
        Pulse("escape",NAME_None,0,0,G.Fighters[0].Feet);
        End(EDelvePhase::Won);
    }
    else if(V.Near==2||V.Near==3)NewRoom(V.Near==3);
    else Hint(TEXT("Walk to the stairs, bell or coffer."),
        TEXT("Vá até a escada, o sino ou o cofre."));
}

void FDelve::NewRoom(bool Treasure)
{
    const bool Descend=V.Room.Boss;
    const auto Next=FCryptChoice::Beyond(Run->Seed(),V.Room,Treasure);
    // A chamber owns its own living bodies, projectiles, warnings and
    // animated meshes. Never reuse an opponent's pose or serial in a new hall.
    const auto Pack=V.Pack;
    const auto& Before=G.Fighters[0];
    const auto Weapon=Before.Weapon();
    const float HP=Before.HP,Mana=Before.Mana;
    const int32 Flasks=V.Flasks+(Descend?1:0);
    const int32 Kills=V.Kills,Best=V.BestCombo;
    const float Time=V.Elapsed,Damage=V.Damage,High=V.BestHit;
    Release();
    G.Eye=FVector::ZeroVector;
    Reset(EDelveMode::Passage,Weapon,&Next);
    auto& H=G.Fighters[0];
    H.HP=FCryptChoice::OnEntry(HP,H.Stats.HP,Treasure);
    H.Mana=Mana;
    H.LastHurt=H.LastSpell=G.Clock;
    V.Pack=Pack;
    V.Flasks=Flasks;
    V.Kills=Kills;V.BestCombo=Best;
    V.Elapsed=Time;V.Damage=Damage;V.BestHit=High;
    V.Phase=EDelvePhase::Fight;
    Pulse("ring",NAME_None,0,0,H.Feet,0,FVector::ForwardVector,365);
    const int32 Gained=FCryptChoice::ShownGain(HP,H.HP);
    if(Gained>0)Pulse("heal","rest",0,0,H.Feet+FVector(0,0,103),float(Gained));
    if(Treasure)Hint(TEXT("Treasure wardens  ·  Extra loot"),TEXT("Guardiões do tesouro  ·  Saque extra"),1.75f);
    else if(Descend)Hint(TEXT("A deeper floor  ·  +1 flask"),TEXT("Andar mais fundo  ·  +1 frasco"),1.75f);
}

#include "YardHunt.h"
#include "Yard.h"

TConstArrayView<FYardQuarry> YardHunt::All()
{
    // HP, stamina, mana, armour, resistance, poise, damage, cm/s, reach,
    // attacks/s, penetration, block and minimum distance between roots.
    static const FYardQuarry Roster[]={
        {"ferryman","spear","frost","fire","frost",
         TEXT("Drowned Ferryman"),TEXT("Barqueiro Afogado"),
         TEXT("Undead   /   Hook and frost"),TEXT("Morto-vivo   /   Gancho e gelo"),
         TEXT("Sidestep the long hook. A heavy hit reels you in. Fire sears his bindings."),
         TEXT("Desvie do gancho que puxa você. O fogo queima as amarras."),
         176,104,62,24,.16f,82,32,252,205,1.06f,.33f,.42f,100},
        {"sentinel","mace","ward","shock","cut",
         TEXT("Hollow Sentinel"),TEXT("Sentinela Vazia"),
         TEXT("Undead   /   Iron bulwark"),TEXT("Morto-vivo   /   Bastião de ferro"),
         TEXT("Bash the raised shield. Lightning travels through the empty shell."),
         TEXT("Empurre o escudo erguido. Um raio atravessa a armadura vazia."),
         154,128,52,79,.11f,96,33,183,164,.87f,.46f,.79f,109},
        {"gryphon","axe","storm","pierce","shock",
         TEXT("Mosaic Gryphon"),TEXT("Grifo de Mosaico"),
         TEXT("Beast   /   Diving talons"),TEXT("Fera   /   Garras do céu"),
         TEXT("Leave the storm circle. Pierce the seams as the wings fold."),
         TEXT("Saia do círculo da tempestade. Perfure as juntas quando as asas baixarem."),
         203,120,67,35,.2f,87,31,332,192,1.13f,.31f,.35f,125},
        {"basilisk","spear","flame","frost","fire",
         TEXT("Cistern Basilisk"),TEXT("Basilisco da Cisterna"),
         TEXT("Beast   /   Searing bite"),TEXT("Fera   /   Mordida ardente"),
         TEXT("Circle away from the fangs. Frost slows its approach. Guard against the burning bite."),
         TEXT("Desvie das presas. O gelo retarda o bote. Bloqueie a mordida de fogo."),
         173,110,65,30,.13f,78,28,278,178,1.22f,.36f,.35f,119},
        {"archer","bow","spark","crush","shock",
         TEXT("Ash Archer"),TEXT("Arqueira das Cinzas"),
         TEXT("Undead   /   Charged arrow"),TEXT("Morta-viva   /   Flecha elétrica"),
         TEXT("Watch the bow. A full draw saps stamina recovery. Close in with a mace."),
         TEXT("Um tiro carregado retarda a recuperação de vigor. Aproxime-se com uma maça."),
         159,100,54,22,.18f,69,31,258,1450,1.12f,.35f,.24f,103},
        {"hound","axe","flame","cut","fire",
         TEXT("Kiln Hound"),TEXT("Cão da Fornalha"),
         TEXT("Beast   /   Mana thief"),TEXT("Fera   /   Ladrão de mana"),
         TEXT("Guard the leap. Its bite steals mana for fire. Cut the hide between the plates."),
         TEXT("Defenda o salto. A mordida rouba mana para o fogo. Corte entre as placas."),
         199,122,45,31,.12f,79,29,361,168,1.18f,.32f,.32f,117},
        {"keeper","mace","storm","fire","shock",
         TEXT("Bell Keeper"),TEXT("Guardiã do Sino"),
         TEXT("Undead   /   Silence"),TEXT("Morta-viva   /   Silêncio"),
         TEXT("Leave the storm circle. Guard the swinging bell or lose spells for a moment. Use fire."),
         TEXT("Saia do círculo. Defenda o sino para não perder os feitiços por instantes. Use fogo."),
         232,126,78,43,.15f,102,34,222,198,.92f,.38f,.58f,116},
        {"lion","mace","frost","crush","frost",
         TEXT("Porphyry Lion"),TEXT("Leão de Pórfiro"),
         TEXT("Automaton   /   Rime"),TEXT("Autômato   /   Geada"),
         TEXT("A heavy paw freezes your flasks. Guard or roll away. Crack the stone with a mace."),
         TEXT("A patada congela os frascos. Defenda ou role. Quebre a pedra com uma maça."),
         244,140,62,56,.11f,104,33,325,212,1.04f,.36f,.39f,139}
    };
    return MakeArrayView(Roster);
}

FString FYardQuarry::Clue(bool Portuguese) const
{
    // The same clue survives in the bestiary after the result screen.
    if(Id=="ferryman")return Portuguese?TEXT("Uma moeda de latão cai da mão dele. Há uma coroa na face."):
        TEXT("A brass fare rolls from his fist. A tiny crown marks one face.");
    if(Id=="sentinel")return Portuguese?TEXT("No elmo vazio, uma criança desenhou um barco com carvão."):
        TEXT("Inside the empty helm, a child has drawn a boat in charcoal.");
    if(Id=="gryphon")return Portuguese?TEXT("Uma peça azul se solta. Debaixo dela, degraus levam à água."):
        TEXT("One blue tile falls loose. Under it, steps lead down to water.");
    if(Id=="basilisk")return Portuguese?TEXT("A cisterna se cala. Na outra margem, uma menina pede a passagem."):
        TEXT("The cistern falls quiet. A girl on the far bank asks for her fare.");
    if(Id=="archer")return Portuguese?TEXT("Uma flecha aponta para o forno. Na cinza, uma coroa e uma pegada."):
        TEXT("An arrow points to the kiln. In its ash, a crown and a paw print.");
    if(Id=="hound")return Portuguese?TEXT("A coleira tem um encaixe do tamanho de uma moeda com coroa."):
        TEXT("The socket on the collar would fit a coin that bears a crown.");
    if(Id=="keeper")return Portuguese?TEXT("Uma fita no badalo traz dois nomes. Só um está riscado."):
        TEXT("Two names are sewn into the bell rope. Only one is struck out.");
    if(Id=="lion")return Portuguese?TEXT("O leão abre a boca. Entre os dentes há um segundo bilhete."):
        TEXT("The lion opens its jaw. A second ticket lies between its teeth.");
    return {};
}

const FYardQuarry* YardHunt::Find(FName Id)
{
    for(const auto& Q:All())if(Q.Id==Id)return &Q;
    return nullptr;
}

FName YardHunt::Cycle(FName Current,int32 Direction)
{
    const auto Choices=All();
    for(int32 I=0;I<Choices.Num();++I)if(Choices[I].Id==Current)
        return Choices[(I+(Direction<0?-1:1)+Choices.Num())%Choices.Num()].Id;
    return Choices[0].Id;
}

bool YardHunt::Guardian(FName Id){return Id=="keeper"||Id=="lion";}

FName YardHunt::Partner(FName Id)
{
    return Id=="keeper"?FName("lion"):Id=="lion"?FName("keeper"):NAME_None;
}

int32 YardHunt::Stories(TConstArrayView<FName> Seals)
{
    // The Fare belongs to this story. Later challenge opponents must
    // never move the finish line for a visitor who already earned it.
    int32 Found=0;
    for(FName Key:{FName("ferryman"),FName("sentinel"),FName("gryphon"),
        FName("basilisk"),FName("archer"),FName("hound")})
        if(Seals.Contains(Key))++Found;
    return Found;
}

bool YardHunt::Completed(TConstArrayView<FName> Seals){return Stories(Seals)==6;}

void YardHunt::Awaken(FYard& G)
{
    // At the end of a live 120 Hz tick. This sees burns, blocks and
    // missiles too. Defeat always takes priority over a second phase.
    auto& F=G.Fighters[1];
    if(!Guardian(F.Creature)||F.AwakenedAt>=0.f||G.Fighters[0].HP<=0.f||
       F.HP<=0.f||F.HP>F.Stats.HP*.5f)return;
    F.AwakenedAt=G.Clock;
    if(F.Creature=="keeper")
    {
        // One more storm. It still has to be aimed, paid for and cast.
        F.Mana=FMath::Min(F.Stats.Mana,F.Mana+G.Spells.FindChecked("storm").Cost);
        F.Cooldowns.Remove("storm");
    }
    else
    {
        // The plates lift. The joints now move faster and take more damage.
        F.Stats.Armor*=.55f;F.Stats.Move*=1.16f;F.Stats.Speed*=1.12f;
    }
    G.Event("awaken",1);
}

float YardHunt::Scale(FName Id,FName DamageType)
{
    const auto* Q=Find(Id);
    return !Q?1.f:Q->Weakness==DamageType?1.35f:Q->Affinity==DamageType?.64f:1.f;
}

float YardHunt::Spacing(FName Id)
{
    const auto* Q=Find(Id);
    return Q?Q->Spacing:94.f;
}

void YardHunt::Prepare(FYardFighter& F,const FYardQuarry& Q,FName Difficulty)
{
    F.Creature=Q.Id;
    F.Gear.Reset();
    F.Gear.Add("weapon",Q.Weapon);
    if(Q.Id=="sentinel")F.Gear.Add("shield","roundshield");
    F.Talents.Reset();F.Spells={Q.Spell};F.Stock.Reset();
    auto& S=F.Stats;
    S.HP=Q.Health(Difficulty);
    S.Stamina=Q.Stamina;S.Mana=Q.Mana;
    S.HPRegen=0;S.StaminaRegen=16;S.ManaRegen=Q.Id=="hound"?.75f:3.7f;
    S.Armor=Q.Armour;S.Resist=Q.Resistance;S.Poise=Q.Poise;
    S.Damage=Q.Damage;S.Speed=Q.Rate;S.Reach=Q.Reach;S.Pierce=Q.Pierce;
    S.Cost=Q.Id=="sentinel"?21.f:17.f;
    S.Block=Q.Guard;S.GuardCost=1;S.SpellPower=.85f;
    S.Weight=0;S.Move=Q.Speed;
    if(Difficulty=="expert")
    {
        S.SpellPower=1.f;
        if(Q.Id!="sentinel"){S.Speed*=1.07f;S.Move*=1.06f;}
    }
}

void YardHunt::OnContact(FYardFighter& A,FYardFighter& B,bool Heavy)
{
    if(!Heavy)return;
    if(A.Creature=="ferryman")
    {
        // Pull after a clean hook. The body solver still owns separation.
        B.Impulse=(A.Feet-B.Feet).GetSafeNormal2D()*640.;
        B.Effects.Add("chill",1.45f);
    }
    if(A.Creature=="sentinel")B.Effects.Add("sunder",3.5f);
    if(A.Creature=="keeper")
    {
        const float Time=A.AwakenedAt>=0.f?3.f:2.f;
        B.Effects.Add("hush",Time);
        for(FName Id:B.Spells)
            if(!Id.IsNone())B.Cooldowns.Add(Id,FMath::Max(Time,B.Cooldowns.FindRef(Id)));
    }
    if(A.Creature=="lion")
    {
        const float Time=A.AwakenedAt>=0.f?5.f:3.5f;
        B.Effects.Add("rime",Time);
        B.Cooldowns.Add("flask",FMath::Max(Time,B.Cooldowns.FindRef("flask")));
    }
    if(A.Creature=="archer")
    {
        B.LastEffort=A.Clock;
        B.Effects.Add("shock",FMath::Max(2.4f,B.Effects.FindRef("shock")));
    }
    if(A.Creature=="hound")
    {
        // A bite can only take what the hound can store. Blocking the
        // leap denies its next cast, as does spending the last mana.
        const float Drain=FMath::Clamp(FMath::Min(14.f,B.Mana),0.f,FMath::Max(0.f,A.Stats.Mana-A.Mana));
        if(Drain>0.f){B.Mana-=Drain;A.Mana+=Drain;B.LastSpell=A.Clock;}
    }
    if(A.Creature=="basilisk")B.Effects.Add("burn",FMath::Max(B.Effects.FindRef("burn"),3.5f));
    if(A.Creature=="gryphon")
    {
        B.LastEffort=A.Clock;
        B.Stamina=FMath::Max(0.f,B.Stamina-13.f);
    }
}

void YardHunt::Decide(FYard& G,float Dt)
{
    auto& I=G.Input[1];
    const auto& F=G.Fighters[1];
    const auto* Q=Find(F.Creature);
    if(!Q){I=FYardIntent{};return;}
    const bool Slow=G.Profile.Difficulty=="easy",Hard=G.Profile.Difficulty=="expert";
    const bool Iron=Q->Id=="sentinel",Bird=Q->Id=="gryphon",Hook=Q->Id=="ferryman";
    const bool Snake=Q->Id=="basilisk",Bow=Q->Id=="archer",Dog=Q->Id=="hound";
    const bool Keeper=Q->Id=="keeper",Lion=Q->Id=="lion",Awake=F.AwakenedAt>=0.f;
    const bool Pressed=F.HP<=F.Stats.HP*.5f;
    G.AIThink-=Dt;
    if(G.AIThink>0.f)return;
    G.AIThink=G.Dice.FRandRange(.9f,1.12f)*(Slow?.26f:Hard?.094f:.15f);
    if(G.Clock>=G.AICommit)
    {
        G.AICommit=G.Clock+G.Dice.FRandRange(1.05f,2.15f);
        G.AIShift=G.Dice.FRand()>.5f?1.f:-1.f;
    }
    I=FYardIntent{};
    const auto& Seen=G.Fighters[0].Action;
    const bool Swing=(Seen.Kind=="light"||Seen.Kind=="heavy")&&!Seen.Fired;
    const bool Launcher=G.Items.FindChecked(G.Fighters[0].Weapon()).Family=="bow";
    const bool Aiming=Launcher&&(Seen.Kind=="draw"||Swing);
    const bool Exposed=Swing&&Seen.Elapsed>(Hard?.14f:.245f)&&G.Range<220.f;
    const bool Free=F.Action.Kind=="idle"||F.Action.Kind=="move"||F.Action.Kind=="block";
    const bool Spent=F.Stamina<F.Stats.Cost;
    const float Gap=G.Range;
    const float Close=Q->Reach-(Bird?38.f:Hook?18.f:24.f);
    const bool Edge=FVector::Dist2D(F.Feet,G.Centre)>G.Radius-120.;
    // Keep a drawn arrow through AI think intervals. The same frame
    // rules as the player's bow determine pull, release, flight and reload.
    if(Bow&&(F.Action.Kind=="draw"||F.Action.Kind=="reload"))
    {
        const bool Draw=F.Action.Kind=="draw";
        I.Hold=Draw&&F.Draw<(Gap<219.f?.31f:Gap<343.f?.68f:.93f);
        I.Right=G.AIShift*(Edge?.87f:Draw?.16f:.60f);
        if(!Edge&&Gap<451.f)I.Ahead=Draw?-.36f:-.95f;
        return;
    }
    if(Free)
    {
        if(Gap>Close+15)I.Ahead=Slow?.59f:Bird||Pressed?1.f:.89f;
        if(!Edge&&(Spent||Gap<Close-37.f))I.Ahead=-.53f;
        if((Gap<Close+135.f||Edge)&&!Iron)I.Right=G.AIShift*(Bird?.54f:.22f);
        // A bow can interrupt a straight approach. Advance diagonally while
        // the bow bends, then turn directly into the dive after release.
        if(Aiming&&Gap>Q->Reach&&!Slow&&!Edge&&!Iron)
            I.Right=G.AIShift*(Bird?.82f:.51f);
        // Spot a raised bow or an arrow already in flight. A diagonal
        // advance costs stamina, has a cooldown and can be baited by
        // holding a draw. Never sample a visitor's button or next input.
        const bool Shaft=G.Shots.ContainsByPredicate([](const FYardShot& S)
        {
            return S.Owner==0&&S.Spell.IsNone();
        });
        if(Launcher&&!Slow&&Gap>(Bow?324.f:Q->Reach+45.f)&&G.Clock>=G.AIReact&&F.Stamina>=46.f&&
           (Shaft||(Swing&&Seen.Elapsed>.11f)||(Seen.Kind=="draw"&&Seen.Elapsed>.56f)))
        {
            G.AIReact=G.Clock+(Hard?1.93f:2.86f);
            if(Iron){I.Block=true;I.Ahead=.9f;return;}
            if(!Edge)
            {
                I.Ahead=.82f;I.Right=G.AIShift*.86f;
                I.Queue("dodge");++G.AICycle;
                return;
            }
        }
        if(Iron&&Launcher&&Aiming&&Gap>190.f&&F.Stamina>20.f&&!Slow)I.Block=true;
        if(Bow)
        {
            I.Ahead=Gap>789.f?.53f:Gap<535.f&&!Edge?-.92f:0.f;
            I.Right=G.AIShift*(Edge?.92f:Slow?.23f:.45f);
            if(!Slow&&Exposed&&Gap<195.f&&G.Clock>=G.AIReact&&F.Stamina>=51.f)
            {
                G.AIReact=G.Clock+(Hard?2.52f:3.74f);
                I.Ahead=Edge?.39f:-.94f;I.Right=G.AIShift*(Edge?.98f:.39f);
                I.Queue("dodge");++G.AICycle;
                return;
            }
        }
        if(Keeper&&Gap<324.f)
        {
            // Let the visitor bait the lantern out of position. The bell
            // needs more room, so she retreats before an overhead blow.
            I.Right=G.AIShift*.26f;
            if(Gap<146.f&&!Edge&&G.Clock<G.NextStrike)I.Ahead=-.67f;
            if(Exposed&&G.Clock<G.NextStrike&&F.Stamina>34.f&&!Slow)I.Block=true;
        }
        if(Lion&&Gap<463.f)
        {
            // Trace a crescent before lunging. Leave a shorter opening
            // between charges once the mane has unfolded.
            I.Right=G.AIShift*(Awake?.84f:.58f);
            if(!Edge&&Gap<174.f&&G.Clock<G.NextStrike)I.Ahead=Awake?-.77f:-.52f;
        }
        if(Dog&&Gap<375.f)
        {
            I.Right=G.AIShift*(Gap>208.f?.57f:.82f);
            if(!Edge&&Gap<198.f&&G.Clock<G.NextStrike)I.Ahead=-.86f;
        }
        if(Hook&&Gap<125.f&&!Edge&&G.Clock<G.NextStrike)I.Ahead=-.86f;
        if(Snake&&Gap<315.f&&!Edge)
        {
            I.Right=G.AIShift*.69f;
            if(G.Clock<G.NextStrike&&Gap<190.f)I.Ahead=-.78f;
        }
        if(Iron&&!Spent&&Gap<214.f&&G.Clock<G.NextStrike)I.Block=true;
        if(Iron&&Exposed&&F.Stamina>25.f&&G.Dice.FRand()<(Slow?.25f:.66f))
        {
            I.Block=true;
            return;
        }
    }
    if(!Free||G.Clock<G.NextStrike||Spent)return;
    auto Commit=[&](FName Move,float Recovery)
    {
        I.Ahead=0;I.Right=0;I.Block=false;I.Queue(Move);
        ++G.AICycle;
        const float Pause=Slow?.52f:Hard?.02f:.19f;
        G.NextStrike=G.Clock+Recovery+(Pressed&&!Iron?Pause*.52f:Pause);
    };
    const auto& Magic=G.Spells.FindChecked(Q->Spell);
    const bool Ready=F.Mana>=Magic.Cost&&F.Cooldowns.FindRef(Q->Spell)<=0;
    if(Keeper)
    {
        if(Ready&&Gap<810.f&&(Gap>244.f||Awake||G.AICycle%4==3))Commit("storm",1.62f);
        else if(Gap<137.f&&F.Stamina>=18.f&&(G.Fighters[0].Guarding||G.AICycle%4==2))
            Commit("bash",.88f);
        else if(Gap<=Q->Reach+29.f&&F.Stamina>=F.Stats.Cost*1.62f&&
           (Gap>Q->Reach-12.f||G.AICycle%3==1||(Awake&&G.AICycle%2==0)))
            Commit("heavy",1.46f/F.Stats.Speed+.13f);
        else if(Gap<=Q->Reach+6.f)Commit("light",1.f/F.Stats.Speed+.08f);
        return;
    }
    if(Lion)
    {
        if(Ready&&Gap<805.f&&(Gap>291.f||(Awake&&G.AICycle%3==0)))Commit("frost",.92f);
        else if(Gap<=Q->Reach+40.f&&F.Stamina>=F.Stats.Cost*1.62f&&
           (Gap>Q->Reach-16.f||G.AICycle%3==2))
            Commit("heavy",1.46f/F.Stats.Speed+.11f);
        else if(Gap<=Q->Reach+7.f)Commit("light",1.f/F.Stats.Speed+.03f);
        return;
    }
    if(Bow)
    {
        if(Gap<=137.f&&F.Stamina>=18.f&&(G.AICycle%2==1||G.Fighters[0].Guarding))
            Commit("bash",.76f);
        else if(Ready&&Gap<428.f&&(Gap<184.f||G.AICycle%3==2))
            Commit(Q->Spell,.82f);
        else if(Gap<1250.f)
        {
            Commit("light",1.09f);
            I.Hold=true;
        }
        return;
    }
    if(Dog)
    {
        if(Ready&&Gap<680.f&&(Gap>172.f||G.AICycle%3==1))
            Commit(Q->Spell,.94f);
        else if(Gap<=Q->Reach+77.f&&F.Stamina>=F.Stats.Cost*1.62f&&
            (Gap>Q->Reach||G.AICycle%3==0))
            Commit("heavy",1.46f/F.Stats.Speed+.07f);
        else if(Gap<Q->Reach+9.f)
            Commit("light",1.f/F.Stats.Speed+.055f);
        return;
    }
    if(Ready&&(Iron?(Gap>226.f&&F.Effects.FindRef("ward")<=0.f):
          Gap>(Bird?315.f:Snake?245.f:285.f)&&Gap<905.f))
    {
        Commit(Q->Spell,Bird?1.58f:Iron?1.24f:.86f);
        return;
    }
    if(Iron&&Gap<=137.f&&F.Stamina>=18.f&&(G.Fighters[0].Guarding||G.AICycle%4==3))
    {
        Commit("bash",.94f);
        return;
    }
    const bool Power=F.Stamina>=F.Stats.Cost*1.62f&&
        (Iron?G.AICycle%2==1:Snake?G.AICycle%2==0:Bird?G.AICycle%3==1||Gap>217.f:
            G.AICycle%3==0||Gap>190.f||Seen.Kind=="reload"||(Hard&&Exposed));
    if(Gap>Q->Reach+(Power?(Bird?73.f:29.f):8.f))return;
    Commit(Power?"heavy":"light",(Power?1.46f:1.f)/F.Stats.Speed+
        (Iron||Slow?(Power?.19f:.10f):Pressed?.02f:.07f));
}

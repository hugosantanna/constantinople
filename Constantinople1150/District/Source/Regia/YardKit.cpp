#include "Yard.h"

// The practice stores use a separate purse. Borrowed weapons and clothing
// stay on the rack, so every build remains available even at zero coins.
void FYard::Init()
{
    if(Ready)return;
    Ready=true;
    const auto Text=[](FYardItem& D,FName Key,const TCHAR* EN,const TCHAR* PT,const TCHAR* A,const TCHAR* B)
    {
        D.Id=Key; D.EN=EN; D.PT=PT; D.DetailEN=A; D.DetailPT=B;
    };
    const auto Slot=[&](FName Key,const TCHAR* EN,const TCHAR* PT,const TCHAR* A,const TCHAR* B)
    {
        Text(Slots.Add(Key),Key,EN,PT,A,B);
    };
    Slot("weapon",TEXT("Main hand"),TEXT("Mão principal"),TEXT("Weapon and stance"),TEXT("Arma e postura"));
    Slot("shield",TEXT("Off hand"),TEXT("Mão de apoio"),TEXT("Shield or second grip"),TEXT("Escudo ou segunda empunhadura"));
    Slot("head",TEXT("Head"),TEXT("Cabeça"),TEXT("Helm or hood"),TEXT("Elmo ou capuz"));
    Slot("torso",TEXT("Chest"),TEXT("Tronco"),TEXT("Body protection"),TEXT("Proteção do corpo"));
    Slot("hands",TEXT("Hands"),TEXT("Mãos"),TEXT("Wrist and forearm"),TEXT("Pulsos e antebraços"));
    Slot("legs",TEXT("Legs"),TEXT("Pernas"),TEXT("Thigh and knee"),TEXT("Coxas e joelhos"));
    Slot("feet",TEXT("Feet"),TEXT("Pés"),TEXT("Foot and shin"),TEXT("Pés e canelas"));
    Slot("charm",TEXT("Neck"),TEXT("Pescoço"),TEXT("One seal"),TEXT("Um selo"));
    const auto Weapon=[&](FName Id,FName Family,FName Type,int32 Hands,float Damage,float Pierce,float Reach,
                           float Rate,float Cost,float Weight,const TCHAR* EN,const TCHAR* PT,const TCHAR* A,const TCHAR* B)
        ->FYardItem&
    {
        auto& W=Items.Add(Id);
        Text(W,Id,EN,PT,A,B);
        W.Slot="weapon"; W.Family=Family; W.Type=Type; W.Hands=Hands; W.Damage=Damage;
        W.Pierce=Pierce; W.Reach=Reach; W.Speed=Rate; W.Cost=Cost; W.Weight=Weight;
        W.Block=Family=="bow"?.15f:Hands==2?.56f:.39f;
        return W;
    };
    Weapon("sword","blade","cut",1,26,.15f,158,1.5f,13,1.2f,TEXT("Double-edged sword"),TEXT("Espada de dois gumes"),
        TEXT("Quick ripostes. Chain three cuts for a stronger finish."),TEXT("Respostas rápidas. O terceiro corte em sequência é mais forte."));
    Weapon("axe","haft","cut",1,36,.23f,143,1.08f,20,1.75f,TEXT("Bearded axe"),TEXT("Machado barbado"),
        TEXT("The hooked edge drains an extra share of guard stamina."),TEXT("O gancho consome mais vigor da guarda inimiga."));
    Weapon("longsword","blade","cut",2,45,.29f,175,.94f,25,2.35f,TEXT("Longsword"),TEXT("Espada longa"),
        TEXT("Both hands on the hilt. Stagger armoured opponents with a heavy cut."),TEXT("Empunhe com as duas mãos. O corte forte abala oponentes de armadura."));
    Weapon("mace","haft","crush",1,31,.58f,139,1.13f,18,1.55f,TEXT("Flanged mace"),TEXT("Maça de aletas"),
        TEXT("Short reach. The flanges carry force through mail."),TEXT("Alcance curto. As aletas vencem a cota de malha."));
    Weapon("staff","pole","crush",2,25,.26f,184,1.38f,12,1.65f,TEXT("Ash staff"),TEXT("Bastão de freixo"),
        TEXT("A light, long guard. Spend less stamina deflecting blows."),TEXT("Guarda leve e longa. Gaste menos vigor ao desviar golpes."));
    Weapon("spear","pole","pierce",2,34,.39f,228,1.08f,18,2.1f,TEXT("Leaf spear"),TEXT("Lança de folha"),
        TEXT("Thrust beyond a sword. A foe inside the point takes less damage."),TEXT("Supere o alcance da espada. Bem perto, a ponta perde força."));
    Weapon("bow","bow","pierce",2,26,.23f,1450,1.34f,10,1.1f,TEXT("Recurve bow"),TEXT("Arco recurvo"),
        TEXT("Loose quickly or hold the draw for a stronger arrow."),TEXT("Dispare rápido ou segure para dar força à flecha."));
    Weapon("longbow","bow","pierce",2,37,.38f,2100,.92f,17,1.56f,TEXT("Longbow"),TEXT("Arco longo"),
        TEXT("Slower draw. A full pull sends a fast, heavy arrow."),TEXT("Puxada lenta. A corda tensa lança uma flecha veloz e pesada."));
    Weapon("crossbow","bow","pierce",2,54,.67f,1850,.55f,11,3.95f,TEXT("Crossbow"),TEXT("Besta"),
        TEXT("A bolt is ready. Give yourself space to wind the next."),TEXT("Um virote a postos. Abra espaço para rearmar a besta."));
    auto& Ember=Weapon("emberblade","arcane","cut",1,21,.17f,158,1.37f,13,1.25f,TEXT("Ember blade"),TEXT("Lâmina de brasa"),
        TEXT("Spend 8 mana on contact for fire and a lingering burn."),TEXT("Gaste 8 de mana ao acertar e deixe o alvo em chamas."));
    Ember.Magic=11; Ember.Element="fire";
    auto& Frost=Weapon("froststaff","arcane","crush",2,24,.25f,184,1.19f,14,1.86f,TEXT("Staff of rime"),TEXT("Bastão de geada"),
        TEXT("Spend 9 mana on contact to chill a target. Amplifies spells."),TEXT("Gaste 9 de mana ao acertar para gelar o alvo. Amplifica feitiços."));
    Frost.Magic=13; Frost.Element="frost";
    const auto Armor=[&](FName Id,FName Part,FName Material,float Rating,float Weight,int32 Price,
                         const TCHAR* EN,const TCHAR* PT,float Block=0.f)
    {
        auto& D=Items.Add(Id);
        Text(D,Id,EN,PT,TEXT(""),TEXT(""));
        D.Slot=Part;D.Type=Material;D.Weight=Weight;D.Price=Price;D.Armor=Rating;D.Block=Block;
        D.Family=Part=="shield"?"shield":Part=="charm"?"charm":"armor";
        if(Block>0)
        {
            D.DetailEN=Id=="buckler"?TEXT("Widest parry window. Lightest to carry."):
               Id=="kite"?TEXT("Deep cover against missiles. Slows footwork."):TEXT("Balanced protection and guard cost.");
            D.DetailPT=Id=="buckler"?TEXT("Mais tempo para aparar. Muito leve."):
               Id=="kite"?TEXT("Protege de projéteis. Passos mais lentos."):TEXT("Equilíbrio entre proteção e custo de defesa.");
        }
        else
        {
            D.DetailEN=FString::Printf(TEXT("%s  /  %.1f kg  /  %s"),*Slots[Part].EN,Weight,Price?TEXT("Merchant stock"):TEXT("On loan"));
            D.DetailPT=FString::Printf(TEXT("%s  /  %.1f kg  /  %s"),*Slots[Part].PT,Weight,Price?TEXT("À venda"):TEXT("Empréstimo"));
        }
    };
    Armor("buckler","shield","plate",2,1.3f,0,TEXT("Buckler"),TEXT("Broquel"),.70f);
    Armor("roundshield","shield","wood",4,3.1f,0,TEXT("Round shield"),TEXT("Escudo redondo"),.82f);
    Armor("kite","shield","wood",7,5.1f,0,TEXT("Kite shield"),TEXT("Escudo em gota"),.91f);
    Armor("hood","head","cloth",3,.46f,0,TEXT("Wool hood"),TEXT("Capuz de lã"));
    Armor("helm","head","plate",10,1.86f,0,TEXT("Iron cap"),TEXT("Elmo de ferro"));
    Armor("ridge","head","plate",15,2.85f,62,TEXT("Ridge helm"),TEXT("Elmo de crista"));
    Armor("linen","torso","cloth",7,1.4f,0,TEXT("Padded linen"),TEXT("Linho acolchoado"));
    Armor("leather","torso","leather",16,3.6f,0,TEXT("Leather coat"),TEXT("Casaco de couro"));
    Armor("mail","torso","mail",32,10.8f,0,TEXT("Mail shirt"),TEXT("Cota de malha"));
    Armor("lamellar","torso","plate",43,14.9f,108,TEXT("Lamellar coat"),TEXT("Armadura lamelar"));
    Armor("robe","torso","cloth",6,1.8f,0,TEXT("Indigo robe"),TEXT("Manto índigo"));
    Armor("wraps","hands","cloth",2,.28f,0,TEXT("Linen wraps"),TEXT("Faixas de linho"));
    Armor("bracers","hands","leather",6,1.1f,0,TEXT("Bow bracers"),TEXT("Braçadeiras"));
    Armor("gloves","hands","mail",10,1.65f,44,TEXT("Mail gloves"),TEXT("Luvas de malha"));
    Armor("hose","legs","cloth",4,1.2f,0,TEXT("Wool hose"),TEXT("Calças de lã"));
    Armor("chausses","legs","mail",11,4.4f,0,TEXT("Mail leggings"),TEXT("Calças de malha"));
    Armor("scales","legs","plate",16,5.25f,76,TEXT("Scale skirt"),TEXT("Saia de escamas"));
    Armor("sandals","feet","leather",2,.48f,0,TEXT("Strapped sandals"),TEXT("Sandálias"));
    Armor("boots","feet","leather",5,1.3f,0,TEXT("Road boots"),TEXT("Botas de viagem"));
    Armor("greaves","feet","plate",9,2.4f,55,TEXT("Bronze greaves"),TEXT("Grevas de bronze"));
    Armor("sun","charm","gold",0,.06f,0,TEXT("Sun seal"),TEXT("Selo do sol"));
    Armor("wave","charm","gold",0,.06f,0,TEXT("Tide seal"),TEXT("Selo da maré"));
    Armor("owl","charm","gold",0,.06f,0,TEXT("Owl seal"),TEXT("Selo da coruja"));
    Armor("balance","charm","gold",0,.06f,-1,TEXT("Balance seal"),TEXT("Selo da balança"));
    Armor("knot","charm","gold",0,.06f,-1,TEXT("Knot seal"),TEXT("Selo do nó"));
    Armor("fare","charm","gold",0,.06f,-1,TEXT("Fare seal"),TEXT("Selo da passagem"));
    const auto Note=[&](FName Id,const TCHAR* A,const TCHAR* B){Items[Id].DetailEN=A;Items[Id].DetailPT=B;};
    Note("sun",TEXT("+20 health. Heals faster away from danger."),TEXT("+20 de vida. Recuperação rápida fora de perigo."));
    Note("wave",TEXT("+18 stamina and +3 stamina per second."),TEXT("+18 de vigor e +3 de vigor por segundo."));
    Note("owl",TEXT("+25 mana and +3 mana per second."),TEXT("+25 de mana e +3 de mana por segundo."));
    Note("balance",TEXT("Leon's mark. +12 poise and 15% less guard cost."),TEXT("Marca de Leão. +12 de firmeza e guarda 15% mais leve."));
    Note("knot",TEXT("Anna's thread. +2 mana and +3 stamina per second."),TEXT("Fio de Anna. +2 de mana e +3 de vigor por segundo."));
    Note("fare",TEXT("Six hunts. +8% elemental resistance. A parry restores 10 mana."),
         TEXT("Seis caçadas. +8% de resistência elemental. Aparar recupera 10 de mana."));
    Note("robe",TEXT("+18 mana and 14% elemental resistance."),TEXT("+18 de mana e 14% de resistência elemental."));
    Note("bracers",TEXT("10% faster attacks with a bow or crossbow."),TEXT("Ataques 10% mais rápidos com arco ou besta."));
    const auto Art=[&](FName Id,FName Element,float Mana,float Damage,float Cooldown,float Heal,float Ward,
                      const TCHAR* EN,const TCHAR* PT,const TCHAR* A,const TCHAR* B)
    {
        auto& D=Spells.Add(Id);
        Text(D,Id,EN,PT,A,B);
        D.Type=Element;D.Cost=Mana;D.Damage=Damage;D.Cooldown=Cooldown;D.Heal=Heal;D.Ward=Ward;
    };
    Art("spark","shock",18,20,1.6f,0,0,TEXT("Spark"),TEXT("Faísca"),
        TEXT("Quick bolt. Saps stamina and slows its return."),TEXT("Raio rápido. Consome vigor e atrasa a recuperação."));
    Art("frost","frost",24,24,3.2f,0,0,TEXT("Hoarfrost"),TEXT("Geada"),
        TEXT("A shard slows the target for three seconds."),TEXT("Um estilhaço desacelera o alvo por três segundos."));
    Art("mend","heal",36,0,9,36,0,TEXT("Mend"),TEXT("Cura"),
        TEXT("Stand your ground through the cast to recover health."),TEXT("Mantenha a postura até o fim para recuperar vida."));
    Art("ward","ward",27,0,7,0,4,TEXT("Glass ward"),TEXT("Égide de vidro"),
        TEXT("Four seconds of cover against steel and sorcery."),TEXT("Quatro segundos de proteção contra aço e magia."));
    Art("storm","shock",48,45,6.8f,0,0,TEXT("Thunderhead"),TEXT("Trovoada"),
        TEXT("A delayed sky strike. Roll as the light gathers."),TEXT("Raio com atraso. Esquive quando a luz se concentrar."));
    Art("flame","fire",30,29,3.6f,0,0,TEXT("Firebrand"),TEXT("Labareda"),
        TEXT("A heavy ember burns the target for four seconds."),TEXT("Uma brasa queima o alvo por quatro segundos."));
    FillTrees();
    for(const auto& Pair:Items)if(Pair.Value.Price==0)Profile.Starter.Add(Pair.Key);
    Profile.Owned=Profile.Starter;
    Profile.Stock={{"red",3},{"blue",3},{"green",3}};
    Trial(Profile,"build","warden");
}

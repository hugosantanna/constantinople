#include "CryptLoot.h"

namespace CryptLoot
{
namespace
{
    struct FArm
    {
        const TCHAR *Id,*EN,*PT,*UseEN,*UsePT;
        FCryptLoot Unlock;
    };

    // Save version 1. The identifiers select existing Bell Vault kits.
    constexpr FArm Rack[]={
        {TEXT("sword"),TEXT("Sword and shield"),TEXT("Espada e escudo"),
            TEXT("Parry with the kite shield and counter."),TEXT("Apare com o escudo em gota e revide."),{}},
        {TEXT("longsword"),TEXT("Longsword"),TEXT("Espada longa"),
            TEXT("A light cut can catch four foes."),TEXT("O corte leve atinge até quatro inimigos."),{}},
        {TEXT("axe"),TEXT("Bearded axe"),TEXT("Machado barbado"),
            TEXT("Strike a raised shield to break the guard."),TEXT("Golpeie o escudo para romper a guarda."),{1,1}},
        {TEXT("mace"),TEXT("Flanged mace"),TEXT("Maça de aletas"),
            TEXT("Stagger one foe with light blows."),TEXT("Golpes leves desequilibram um alvo."),{1,2}},
        {TEXT("staff"),TEXT("Ash staff"),TEXT("Bastão de freixo"),
            TEXT("Sweep both flanks with a heavy blow."),TEXT("O golpe forte cobre os dois lados."),{1,1}},
        {TEXT("spear"),TEXT("Leaf spear"),TEXT("Lança de folha"),
            TEXT("Thrust at full reach for more damage."),TEXT("A ponta causa mais dano à distância."),{1,2}},
        {TEXT("bow"),TEXT("Recurve bow"),TEXT("Arco recurvo"),
            TEXT("Shoot five arrows in a fan."),TEXT("Dispare cinco flechas em leque."),{2,2}},
        {TEXT("longbow"),TEXT("Longbow"),TEXT("Arco longo"),
            TEXT("Pierce up to three foes in a line."),TEXT("Perfure até três alvos em linha."),{3,4}},
        {TEXT("crossbow"),TEXT("Crossbow"),TEXT("Besta"),
            TEXT("Break a guard, then reload."),TEXT("Rompa a guarda e recarregue."),{3,4}},
        {TEXT("emberblade"),TEXT("Ember blade"),TEXT("Lâmina de brasa"),
            TEXT("Ignite a foe, then strike hard to flare."),TEXT("Incendeie o alvo e detone com um golpe forte."),{2,3,1}},
        {TEXT("froststaff"),TEXT("Staff of rime"),TEXT("Bastão de geada"),
            TEXT("Freeze with two hits, then shatter."),TEXT("Congele com dois golpes e quebre o gelo."),{2,3,1}}
    };
    static_assert(UE_ARRAY_COUNT(Rack)==FCryptProfile::WeaponCount);
    constexpr int32 Sword=0,Longsword=1,DamageStep=8,FittingStep=10;
    bool InRack(int32 Index){return Index>=0&&Index<FCryptProfile::WeaponCount;}

    // Version 1 stores the three groups contiguously after the two starters.
    constexpr int32 Axe=2,Bow=6,Ember=9,Rime=10;
    static_assert(FCryptProfile::WeaponCount<32);
    constexpr uint32 KitRange(int32 First,int32 End){return (1u<<End)-(1u<<First);}
    constexpr uint32 Melee=KitRange(Axe,Bow),Ranged=KitRange(Bow,Ember),Magic=KitRange(Ember,FCryptProfile::WeaponCount);
    constexpr uint32 Findable=Melee|Ranged|Magic;

    int32 BossWeapon(const FCryptSatchel& Bag,uint32 Seed,int32 Floor)
    {
        uint32 Choices=Bag.LockedMask&~Bag.FoundMask;
        if(!Choices)return INDEX_NONE;
        const uint32 Preferred=Floor==1?Melee:Floor==2?Ranged:Magic;
        if(Choices&Preferred)Choices&=Preferred;
        // Select the Nth available rack bit. Fold in the high bits to avoid
        // reusing the silver roll when choosing among three bows.
        const uint32 Pick=(Seed^(Seed>>16))%uint32(FMath::CountBits(Choices));
        for(uint32 I=0;I<Pick;++I)Choices&=Choices-1;
        return int32(FMath::CountTrailingZeros(Choices));
    }

    bool Nonnegative(const FCryptLoot& A)
    {
        return A.Iron>=0&&A.Silver>=0&&A.Amber>=0&&A.Trophies>=0;
    }

    // Check the whole transfer first. A full chest must leave the bag intact.
    bool Add(FCryptLoot& To,const FCryptLoot& From)
    {
        if(!Nonnegative(To)||!Nonnegative(From)||To.Iron>MAX_int32-From.Iron||
            To.Silver>MAX_int32-From.Silver||To.Amber>MAX_int32-From.Amber||
            To.Trophies>MAX_int32-From.Trophies)return false;
        To.Iron+=From.Iron;To.Silver+=From.Silver;
        To.Amber+=From.Amber;To.Trophies+=From.Trophies;
        return true;
    }

    bool Ready(const FCryptSatchel& Bag)
    {
        if(Bag.Serial<=0||Bag.Deepest<0||!Nonnegative(Bag.Carried))return false;
        const int32 Candidates=FMath::CountBits(Bag.LockedMask);
        if((Bag.LockedMask&~Findable)||(Bag.FoundMask&~Bag.LockedMask)||
            DropCount(Bag)!=FMath::Min(Bag.Carried.Trophies,Candidates))return false;
        const bool Cleared=Bag.Carried.Trophies==Bag.Deepest;
        const bool Dropped=Cleared&&Bag.Deepest>0&&Bag.Deepest<=Candidates;
        if(Dropped!=(Bag.LastWeapon!=INDEX_NONE))return false;
        if(Dropped&&!FoundWeapon(Bag,Bag.LastWeapon))return false;
        if(!Bag.Deepest)return Bag.LastSlot==INDEX_NONE&&Bag.Carried.Empty();
        // One bell closes each floor, in the second or third chamber.
        return Bag.Carried.Iron>0&&Bag.Carried.Silver>0&&
            (Cleared?(Bag.LastSlot==1||Bag.LastSlot==2):
                Bag.Carried.Trophies==Bag.Deepest-1&&(Bag.LastSlot==0||Bag.LastSlot==1));
    }

    int32 Steps(const FCryptProfile& Home)
    {
        if(!InRack(Home.Equipped))return 0;
        const int32 Rank=Home.Ranks[Home.Equipped];
        return Rank>0&&Rank<=FCryptProfile::MaxRank?Rank-1:0;
    }
}

bool Valid(const FCryptProfile& Home)
{
    if(!InRack(Home.Equipped)||!Home.Ranks[Home.Equipped]||!Home.Ranks[Sword]||!Home.Ranks[Longsword])
        return false;
    for(int32 Rank:Home.Ranks)if(Rank<0||Rank>FCryptProfile::MaxRank)return false;
    if(!Nonnegative(Home.Chest)||!Nonnegative(Home.Receipt)||Home.Returns<0||
        Home.Returns>Home.LastDeposit||Home.LastDeposit>Home.Serial)return false;
    if(Home.Returns==0)return Home.LastDeposit==0&&Home.BestFloor==0&&Home.Receipt.Empty();
    // Materials in the last receipt may have been spent. Bells never are.
    return Home.BestFloor>0&&Home.Receipt.Iron>0&&Home.Receipt.Silver>0&&
        Home.Receipt.Trophies<=Home.BestFloor&&Home.Receipt.Trophies<=Home.Chest.Trophies;
}

bool Depart(FCryptProfile& Home,FCryptSatchel& Bag)
{
    if(!Valid(Home)||Home.Serial==MAX_int32)return false;
    Bag=FCryptSatchel{};
    Bag.Serial=++Home.Serial;
    for(int32 I=Axe;I<FCryptProfile::WeaponCount;++I)
        if(!Home.Ranks[I])Bag.LockedMask|=1u<<I;
    return true;
}

bool Collect(FCryptSatchel& Bag,uint32 Seed,int32 Floor,int32 Slot,bool Boss,bool Treasure,FCryptLoot* Found)
{
    if(Found==&Bag.Carried)return false;
    if(Found)*Found={};
    if(!Ready(Bag)||Floor<1||Slot<0||Slot>2||(Boss?Slot==0:Slot==2))return false;
    // A rerolled route or a repeated victory event cannot pay out twice.
    if(Bag.Carried.Trophies==Bag.Deepest)
    {
        if(Floor-1!=Bag.Deepest||Slot!=0)return false;
    }
    else if(Floor!=Bag.Deepest||Slot!=Bag.LastSlot+1)return false;

    // Only the room seed affects the roll, never combat RNG or frame timing.
    // A first safe return always pays for either starter fitting. A full
    // first floor buys either enchanted weapon, even on the poorest roll.
    const int32 Bonus=Treasure?1:0;
    FCryptLoot Drop;
    Drop.Iron=1+Bonus+(Floor>=3?1:0);
    Drop.Silver=1+int32(Seed%3u)+Bonus+(Boss?1:0)+FMath::Min(Floor-1,3);
    Drop.Amber=Bonus+(Boss?1:0);
    Drop.Trophies=Boss?1:0;
    if(!Add(Bag.Carried,Drop))return false;
    Bag.Deepest=Floor;Bag.LastSlot=Slot;
    Bag.LastWeapon=Boss?BossWeapon(Bag,Seed,Floor):INDEX_NONE;
    if(Bag.LastWeapon!=INDEX_NONE)Bag.FoundMask|=1u<<Bag.LastWeapon;
    if(Found)*Found=Drop;
    return true;
}

bool Deposit(FCryptProfile& Home,FCryptSatchel& Bag)
{
    if(!Valid(Home)||!Ready(Bag)||Bag.Carried.Empty()||Bag.Serial!=Home.Serial||
        Bag.Serial<=Home.LastDeposit||!Add(Home.Chest,Bag.Carried))return false;
    for(int32 I=Axe;I<FCryptProfile::WeaponCount;++I)
        if(FoundWeapon(Bag,I)&&!Home.Ranks[I])Home.Ranks[I]=1;
    Home.Receipt=Bag.Carried;
    Home.LastDeposit=Bag.Serial;
    ++Home.Returns; // bounded by LastDeposit
    Home.BestFloor=FMath::Max(Home.BestFloor,Bag.Deepest);
    Bag=FCryptSatchel{};
    return true;
}

int32 DropCount(const FCryptSatchel& Bag)
{
    return FMath::CountBits(Bag.FoundMask&Findable);
}

bool FoundWeapon(const FCryptSatchel& Bag,int32 Index)
{
    return Index>=Axe&&InRack(Index)&&(Bag.FoundMask&(1u<<Index))!=0;
}

FString WeaponSummary(const FCryptSatchel& Bag,bool PT)
{
    FString Line;
    for(int32 I=Axe;I<FCryptProfile::WeaponCount;++I)
    {
        if(!FoundWeapon(Bag,I))continue;
        if(!Line.IsEmpty())Line+=TEXT(" · ");
        Line+=Label(I,PT);
    }
    return Line;
}

FName Weapon(int32 Index)
{
    return InRack(Index)?FName(Rack[Index].Id):NAME_None;
}

bool Equip(FCryptProfile& Home,int32 Index)
{
    if(!Valid(Home)||!InRack(Index)||!Home.Ranks[Index])return false;
    Home.Equipped=Index;
    return true;
}

FCryptLoot Cost(const FCryptProfile& Home,int32 Index)
{
    if(!InRack(Index))return {};
    const int32 Rank=Home.Ranks[Index];
    if(Rank==0)return Rack[Index].Unlock;
    if(Rank<0||Rank>=FCryptProfile::MaxRank)return {};
    constexpr FCryptLoot Fittings[]={{1,0},{3,4},{6,8}};
    static_assert(UE_ARRAY_COUNT(Fittings)==FCryptProfile::MaxRank-1);
    FCryptLoot Price=Fittings[Rank-1];
    if(Rack[Index].Unlock.Amber)Price.Amber=Rank;
    return Price;
}

bool NeedsBell(const FCryptProfile& Home,int32 Index)
{
    return (Index==Ember||Index==Rime)&&Home.Ranks[Index]==0&&Home.Chest.Trophies==0;
}

bool CanImprove(const FCryptProfile& Home,int32 Index)
{
    const FCryptLoot Price=Cost(Home,Index);
    return !Price.Empty()&&Valid(Home)&&!NeedsBell(Home,Index)&&Home.Chest.Iron>=Price.Iron&&
        Home.Chest.Silver>=Price.Silver&&Home.Chest.Amber>=Price.Amber;
}

bool Improve(FCryptProfile& Home,int32 Index)
{
    if(!CanImprove(Home,Index))return false;
    const FCryptLoot Price=Cost(Home,Index);
    Home.Chest.Iron-=Price.Iron;
    Home.Chest.Silver-=Price.Silver;
    Home.Chest.Amber-=Price.Amber;
    ++Home.Ranks[Index];
    return true;
}

// Keep whole percentage points and round to float once. Under /fp:fast,
// 108 / 100.f can become 108 * .01f, one float below the advertised 1.08f.
static float Scale(int32 Percent){return static_cast<float>(Percent/100.0);}
float Power(const FCryptProfile& Home){return Scale(100+DamageStep*Steps(Home));}
float GuardCost(const FCryptProfile& Home){return Home.Equipped==Sword?Scale(100-FittingStep*Steps(Home)):1.f;}
float Recovery(const FCryptProfile& Home){return Home.Equipped==Longsword?Scale(100-FittingStep*Steps(Home)):1.f;}

FString Label(int32 Index,bool PT)
{
    if(!InRack(Index))return {};
    return PT?Rack[Index].PT:Rack[Index].EN;
}

FString Style(int32 Index,bool PT)
{
    if(!InRack(Index))return {};
    return PT?Rack[Index].UsePT:Rack[Index].UseEN;
}

FString Summary(const FCryptLoot& Goods,bool PT)
{
    FString Line;
    auto Show=[&](int32 Amount,const TCHAR* EN,const TCHAR* BR)
    {
        if(Amount<=0)return;
        if(!Line.IsEmpty())Line+=TEXT(" · ");
        Line+=FString::Printf(TEXT("%d %s"),Amount,PT?BR:EN);
    };
    Show(Goods.Iron,TEXT("iron"),TEXT("ferro"));
    Show(Goods.Silver,TEXT("silver"),TEXT("prata"));
    Show(Goods.Amber,TEXT("amber"),TEXT("âmbar"));
    Show(Goods.Trophies,Goods.Trophies==1?TEXT("bell"):TEXT("bells"),Goods.Trophies==1?TEXT("sino"):TEXT("sinos"));
    if(Line.IsEmpty())return PT?TEXT("Vazio"):TEXT("Empty");
    return Line;
}

FString Benefit(const FCryptProfile& Home,int32 Index,bool PT)
{
    if(!InRack(Index))return {};
    const int32 Rank=Home.Ranks[Index];
    if(Rank<0||Rank>FCryptProfile::MaxRank)return {};
    if(NeedsBell(Home,Index))return PT?TEXT("Traga o sino de um guardião para casa."):TEXT("Bring home a guardian’s bell.");
    if(!Rank)return PT?TEXT("Desbloqueia a arma e seu equipamento."):TEXT("Unlocks this weapon and its kit.");
    auto Stat=[&](const TCHAR* EN,const TCHAR* BR,int32 Step)
    {
        const int32 Now=100+(Rank-1)*Step;
        FString Line=FString::Printf(TEXT("%s %d%%"),PT?BR:EN,Now);
        if(Rank<FCryptProfile::MaxRank)Line+=FString::Printf(TEXT(" %s %d%%"),PT?TEXT("para"):TEXT("to"),Now+Step);
        return Line;
    };
    FString Line=Stat(TEXT("Damage"),TEXT("Dano"),DamageStep);
    if(Index==Sword)Line+=TEXT(" · ")+Stat(TEXT("Guard cost"),TEXT("Custo da guarda"),-FittingStep);
    if(Index==Longsword)Line+=TEXT(" · ")+Stat(TEXT("Heavy miss recovery"),TEXT("Recuperação ao errar golpe forte"),-FittingStep);
    return Line;
}

bool Verify(FString& Report)
{
    int32 Checks=0,Failed=0;
    auto Expect=[&](bool OK,const TCHAR* What)
    {
        ++Checks;
        if(!OK){++Failed;Report+=FString::Printf(TEXT("FAILED crypt loot %s\n"),What);}
    };
    FCryptProfile Home;
    FCryptSatchel Bag;
    FCryptLoot Found;
    Expect(Valid(Home)&&Home.Chest.Empty()&&Home.Receipt.Empty()&&Home.Equipped==Sword&&
        Weapon(Sword)=="sword"&&Weapon(Longsword)=="longsword"&&Equip(Home,Longsword)&&
        Power(Home)==1.f&&GuardCost(Home)==1.f&&Recovery(Home)==1.f,TEXT("fresh resident"));
    const auto Starter=Home;
    Expect(!Equip(Home,-1)&&!Equip(Home,FCryptProfile::WeaponCount)&&!Equip(Home,9)&&
        !Improve(Home,-1)&&!Improve(Home,Sword)&&!Improve(Home,9)&&Home==Starter,TEXT("locked or unaffordable"));
    Expect(!Collect(Bag,0,1,0,false)&&!Deposit(Home,Bag)&&Depart(Home,Bag)&&
        Home.Serial==1&&Bag.Serial==1&&!Deposit(Home,Bag),TEXT("no reward before the first victory"));
    Expect(!Collect(Bag,1,0,0,false)&&!Collect(Bag,1,2,0,false)&&!Collect(Bag,1,1,-1,false)&&
        !Collect(Bag,1,1,0,true)&&!Collect(Bag,1,1,1,true)&&Bag.Carried.Empty(),TEXT("no skipped rooms"));
    Expect(Collect(Bag,0,1,0,false,false,&Found)&&Found==FCryptLoot{1,1}&&Bag.Carried==Found&&
        Home.Chest.Empty()&&!CanImprove(Home,Sword),TEXT("carried iron is at risk"));
    const auto Lost=Bag;
    Expect(!Collect(Bag,42,1,0,false,true,&Found)&&Found.Empty()&&!Collect(Bag,1,2,0,false)&&
        Bag.Carried==Lost.Carried,TEXT("no duplicate or rerolled prize"));
    // Quit after the first fight, reload only the saved home, then clear the
    // same room. An older copy of the bag must never pay into the next run.
    auto Stale=Lost;
    Bag={};
    Expect(Depart(Home,Bag)&&Home.Serial==2&&!Deposit(Home,Stale)&&Home.Chest.Empty()&&
        Collect(Bag,0,1,0,false)&&Bag.Carried==Lost.Carried,TEXT("quit, reload and replay"));
    Stale=Bag;
    Expect(Deposit(Home,Bag)&&Bag.Carried.Empty()&&!Bag.Serial&&Home.Chest==Lost.Carried&&
        Home.Receipt==Home.Chest&&Home.LastDeposit==2&&Home.BestFloor==1&&Home.Returns==1&&
        Valid(Home),TEXT("safe return banks every item"));
    const auto Safe=Home;
    Expect(!Deposit(Home,Bag)&&!Deposit(Home,Stale)&&Home==Safe,TEXT("deposit once per serial"));
    Expect(Improve(Home,Longsword)&&Home.Chest==FCryptLoot{0,1}&&Home.Receipt==Safe.Receipt&&
        FMath::IsNearlyEqual(Recovery(Home),.9f)&&GuardCost(Home)==1.f&&
        FMath::IsNearlyEqual(Power(Home),1.08f),TEXT("longsword fitting spends one iron"));
    Home=Safe;
    Expect(Improve(Home,Sword)&&Equip(Home,Sword)&&FMath::IsNearlyEqual(GuardCost(Home),.9f)&&
        Recovery(Home)==1.f&&Equip(Home,Longsword)&&Power(Home)==1.f&&GuardCost(Home)==1.f,
        TEXT("shield grip stays with the sword"));
    const auto Fitted=Home;
    Expect(Depart(Home,Bag)&&Collect(Bag,2,1,0,false)&&Collect(Bag,3,1,1,true,true)&&
        Bag.Carried.Trophies==1&&Bag.Carried.Amber==2&&DropCount(Bag)==1&&
        FoundWeapon(Bag,Bag.LastWeapon)&&!Collect(Bag,4,1,2,true),TEXT("treasure boss closes floor"));
    Bag={};
    auto Survived=Fitted;
    ++Survived.Serial;
    Expect(Home==Survived&&!Deposit(Home,Bag)&&!DropCount(Bag)&&WeaponSummary(Bag,false).IsEmpty(),
        TEXT("death loses the new weapon and keeps prior fittings and receipt"));

    {
        FCryptProfile Resident;
        FCryptSatchel Trip;
        Expect(Depart(Resident,Trip)&&Trip.LockedMask==Findable&&!DropCount(Trip)&&
            Trip.LastWeapon==INDEX_NONE,TEXT("all nine unowned weapons eligible at departure"));
        const auto Ticket=Trip;
        const auto Departed=Resident;
        // The map can preview the next boss even before this room is claimed.
        auto Preview=Trip;
        Expect(Collect(Preview,7,1,0,false)&&Collect(Preview,0,1,1,true)&&Preview.LastWeapon==Axe&&
            WeaponSummary(Preview,false)==Label(Axe,false)&&Trip==Ticket&&Resident==Departed,
            TEXT("preview a seeded melee drop without changing the trip"));
        Expect(Collect(Trip,7,1,0,false)&&Collect(Trip,0,1,1,true)&&Trip==Preview&&
            !Collect(Trip,1,1,1,true,true)&&Trip==Preview,TEXT("live drop matches preview and cannot be rerolled"));
        auto Alternate=Ticket;
        Expect(Collect(Alternate,7,1,0,false)&&Collect(Alternate,1,1,1,true)&&
            Alternate.LastWeapon!=Trip.LastWeapon,TEXT("room seed varies the weapon"));
        Expect(Collect(Trip,0,2,0,false,true)&&Trip.LastWeapon==INDEX_NONE&&
            FoundWeapon(Trip,Axe)&&DropCount(Trip)==1&&!FoundWeapon(Trip,INDEX_NONE)&&
            !FoundWeapon(Trip,MAX_int32),TEXT("ordinary rooms retain earlier weapons without announcing them again"));
        Expect(Collect(Trip,0,2,1,true)&&Trip.LastWeapon==Bow&&DropCount(Trip)==2&&
            FoundWeapon(Trip,Bow)&&WeaponSummary(Trip,true)==Label(Axe,true)+TEXT(" · ")+Label(Bow,true)&&
            Resident==Departed,TEXT("second boss adds a ranged weapon, both still at risk"));
        auto Invalid=Trip;Invalid.FoundMask|=1u<<Sword;
        Expect(!Deposit(Resident,Invalid)&&Resident==Departed,TEXT("reject starter bit in found weapons"));
        Invalid=Trip;Invalid.FoundMask=1u<<Axe;
        Expect(!Deposit(Resident,Invalid)&&Resident==Departed,TEXT("reject missing weapon after two bosses"));
        Invalid=Trip;Invalid.LockedMask&=~(1u<<Bow);
        Expect(!Deposit(Resident,Invalid)&&Resident==Departed,TEXT("reject a weapon owned at departure"));
        Invalid=Trip;Invalid.LastWeapon=MAX_int32;
        Expect(!Deposit(Resident,Invalid)&&Resident==Departed,TEXT("reject inconsistent latest pickup"));
        auto Upgraded=Resident;
        Upgraded.Ranks[Axe]=FCryptProfile::MaxRank;
        auto Overlap=Trip;
        Expect(Deposit(Upgraded,Overlap)&&Upgraded.Ranks[Axe]==FCryptProfile::MaxRank&&
            Upgraded.Ranks[Bow]==1,TEXT("never replace an improved weapon with a plain find"));
        auto Held=Trip;
        Expect(Deposit(Resident,Trip)&&Trip==FCryptSatchel{}&&Resident.Ranks[Axe]==1&&
            Resident.Ranks[Bow]==1&&Resident.Equipped==Sword&&!Deposit(Resident,Held),
            TEXT("bank two kits once without equipping them"));
        Resident.Ranks[Axe]=FCryptProfile::MaxRank;
        Expect(Equip(Resident,Axe)&&Depart(Resident,Trip)&&!(Trip.LockedMask&Held.FoundMask),
            TEXT("new trip excludes earlier finds"));
        bool Unique=true;
        for(int32 Floor=1;Floor<=8;++Floor)
        {
            const auto Before=Trip;
            Unique&=Collect(Trip,0,Floor,0,false)&&Collect(Trip,0,Floor,1,true)&&
                DropCount(Trip)==FMath::Min(Floor,7)&&!FoundWeapon(Before,Trip.LastWeapon);
            if(Floor==3)Unique&=Trip.LastWeapon==Ember;
            if(Floor==4)Unique&=Trip.LastWeapon==Rime;
        }
        Expect(Unique&&Trip.LastWeapon==INDEX_NONE&&Trip.FoundMask==Trip.LockedMask&&
            Trip.Carried.Trophies==8&&Deposit(Resident,Trip)&&Resident.Equipped==Axe&&
            Resident.Ranks[Axe]==FCryptProfile::MaxRank,TEXT("enchanted weapons, fallback and no duplicate or downgrade"));
        Expect(Depart(Resident,Trip)&&!Trip.LockedMask&&Collect(Trip,0,1,0,false)&&
            Collect(Trip,0,1,1,true)&&Trip.LastWeapon==INDEX_NONE&&!DropCount(Trip)&&
            Trip.Carried==FCryptLoot{2,3,1,1}&&Deposit(Resident,Trip),
            TEXT("full rack still earns the usual materials and boss bell"));
        Resident.Ranks[Rime]=0;
        Expect(Depart(Resident,Trip)&&Collect(Trip,7,1,0,false)&&Collect(Trip,0,1,1,true)&&
            Trip.LastWeapon==Rime&&DropCount(Trip)==1&&Deposit(Resident,Trip)&&Resident.Ranks[Rime]==1,
            TEXT("first boss can drop the only missing weapon even if enchanted"));
    }

    Home={};
    Expect(Depart(Home,Bag)&&Collect(Bag,0,1,0,false)&&Collect(Bag,0,1,1,true)&&
        Deposit(Home,Bag)&&Home.Chest==FCryptLoot{2,3,1,1}&&
        Summary(Home.Chest,false)==TEXT("2 iron · 3 silver · 1 amber · 1 bell")&&
        Summary(Home.Chest,true)==TEXT("2 ferro · 3 prata · 1 âmbar · 1 sino"),TEXT("poorest boss return in both languages"));
    Expect(Weapon(Ember)=="emberblade"&&Weapon(Rime)=="froststaff",TEXT("enchanted kits"));
    for(int32 Index:{Ember,Rime})
    {
        for(int32 FCryptLoot::* Field:{&FCryptLoot::Iron,&FCryptLoot::Silver,&FCryptLoot::Amber})
        {
            auto Short=Home;
            --(Short.Chest.*Field);
            const auto Before=Short;
            Expect(!CanImprove(Short,Index)&&!Improve(Short,Index)&&Short==Before,
                TEXT("one missing material prevents the entire purchase"));
        }
        auto Patrol=Home;
        Patrol.Receipt=Patrol.Chest={2,4,1,0};
        const auto NoBell=Patrol;
        Expect(Valid(Patrol)&&NeedsBell(Patrol,Index)&&!CanImprove(Patrol,Index)&&
            !Improve(Patrol,Index)&&Patrol==NoBell&&CanImprove(Patrol,Bow)&&
            !NeedsBell(Patrol,-1)&&!NeedsBell(Patrol,FCryptProfile::WeaponCount),
            TEXT("a rich patrol can pay for a bow but cannot replace a guardian bell"));
        Patrol.Ranks[Index]=1;
        Expect(!NeedsBell(Patrol,Index)&&Equip(Patrol,Index)&&Improve(Patrol,Index)&&
            Patrol.Ranks[Index]==2&&Patrol.Chest==FCryptLoot{1,4},
            TEXT("existing enchantments may be equipped and upgraded before a bell"));
        auto Choice=Home;
        Expect(!NeedsBell(Choice,Index)&&Improve(Choice,Index)&&Choice.Equipped==Sword&&Equip(Choice,Index)&&
            Choice.Chest==FCryptLoot{0,0,0,1}&&!Improve(Choice,Index==Ember?Rime:Ember)&&Choice.Receipt==Home.Receipt&&
            Valid(Choice),TEXT("choose one enchantment and retain the bell"));
    }
    const auto Prior=Home;
    bool Route=Depart(Home,Bag);
    for(int32 Floor=1;Floor<=5;++Floor)
    {
        const int32 Last=1+Floor%2;
        for(int32 Slot=0;Slot<=Last;++Slot)
            Route&=Collect(Bag,17*Floor+Slot,Floor,Slot,Slot==Last,Slot>0);
    }
    const auto Haul=Bag.Carried;
    const auto Drops=Bag;
    Expect(Route&&Haul.Trophies==5&&Deposit(Home,Bag)&&Home.Receipt==Haul&&
        Home.BestFloor==5&&Home.Returns==2&&Home.Chest.Iron==Haul.Iron+2&&
        Home.Chest.Silver==Haul.Silver+3&&Home.Chest.Amber==Haul.Amber+1&&
        Home.Chest.Trophies==6&&Valid(Home),TEXT("two and three chambers, all floors banked together"));
    for(int32 I=0;I<FCryptProfile::WeaponCount;++I)
    {
        auto Kit=Home;
        bool Good=!Weapon(I).IsNone()&&Kit.Ranks[I]==(FoundWeapon(Drops,I)?1:Prior.Ranks[I]);
        // Test every shop price even when this run already found the weapon.
        if(I>=Axe)Kit.Ranks[I]=0;
        for(int32 J=0;J<I;++J)Good&=Weapon(I)!=Weapon(J);
        for(int32 Rank=Kit.Ranks[I];Rank<FCryptProfile::MaxRank;++Rank)
        {
            const auto Price=Cost(Kit,I);
            const auto Before=Kit.Chest;
            Good&=Price.Iron>0&&Price.Trophies==0&&CanImprove(Kit,I)&&Improve(Kit,I)&&
                Kit.Ranks[I]==Rank+1&&Kit.Chest==FCryptLoot{Before.Iron-Price.Iron,
                    Before.Silver-Price.Silver,Before.Amber-Price.Amber,Before.Trophies}&&
                Kit.Receipt==Home.Receipt&&Valid(Kit);
            constexpr float Damage[]={1.f,1.08f,1.16f,1.24f};
            constexpr float Fitting[]={1.f,.9f,.8f,.7f};
            static_assert(UE_ARRAY_COUNT(Damage)==FCryptProfile::MaxRank&&UE_ARRAY_COUNT(Fitting)==FCryptProfile::MaxRank);
            Good&=Equip(Kit,I)&&Power(Kit)==Damage[Rank]&&GuardCost(Kit)==(I==Sword?Fitting[Rank]:1.f)&&
                Recovery(Kit)==(I==Longsword?Fitting[Rank]:1.f);
        }
        Good&=Equip(Kit,I)&&Cost(Kit,I).Empty()&&!CanImprove(Kit,I)&&FMath::IsNearlyEqual(Power(Kit),1.24f)&&
            FMath::IsNearlyEqual(GuardCost(Kit),I==Sword?.7f:1.f)&&FMath::IsNearlyEqual(Recovery(Kit),I==Longsword?.7f:1.f);
        const auto Peak=Kit;
        Good&=!Improve(Kit,I)&&Kit==Peak;
        for(bool PT:{false,true})Good&=!Label(I,PT).IsEmpty()&&!Style(I,PT).IsEmpty()&&!Benefit(Kit,I,PT).IsEmpty();
        Expect(Good,Rack[I].Id);
    }
    auto Bad=Home;Bad.Equipped=MAX_int32;
    Expect(!Valid(Bad)&&!Equip(Bad,0)&&Power(Bad)==1.f,TEXT("corrupt weapon index"));
    Bad=Home;Bad.Ranks[0]=0;Expect(!Valid(Bad),TEXT("missing starter"));
    Bad=Home;Bad.Ranks[1]=MAX_int32;Expect(!Valid(Bad)&&!Improve(Bad,1),TEXT("invalid rank"));
    Bad=Home;Bad.LastDeposit=0;Expect(!Valid(Bad),TEXT("unbacked return"));
    Bad=Home;Bad.Chest.Silver=-1;Expect(!Valid(Bad)&&!Depart(Bad,Bag),TEXT("negative balance"));
    Bad=Home;Bad.Receipt.Amber=-1;Expect(!Valid(Bad),TEXT("negative receipt"));
    Bad=Home;Bad.Serial=MAX_int32;Expect(!Depart(Bad,Bag)&&Bad.Serial==MAX_int32,TEXT("serial never wraps"));
    Bad=Home;Bad.Chest.Silver=MAX_int32;
    Expect(Depart(Bad,Bag)&&Collect(Bag,5,1,0,false)&&Collect(Bag,6,1,1,true)&&
        DropCount(Bag)==1,TEXT("start overflow test with an unbanked weapon"));
    const auto Full=Bad;
    const auto Pending=Bag;
    Expect(!Deposit(Bad,Bag)&&Bad==Full&&Bag==Pending,TEXT("full chest refuses the whole transfer"));
    auto Retry=Bad;
    Retry.Chest.Silver=Home.Chest.Silver;
    auto Retained=Bag;
    Expect(Deposit(Retry,Retained)&&InRack(Pending.LastWeapon)&&Retry.Ranks[Pending.LastWeapon]==1&&
        Retry.Receipt==Pending.Carried&&Retained==FCryptSatchel{},TEXT("retry deposits the original weapon and materials"));
    Bag.Carried.Iron=-1;
    Expect(!Deposit(Bad,Bag)&&Bad==Full&&!Collect(Bag,1,1,1,true),TEXT("negative award rejected"));
    Report+=FString::Printf(TEXT("crypt loot checks=%d failed=%d\n"),Checks,Failed);
    return Failed==0;
}
}

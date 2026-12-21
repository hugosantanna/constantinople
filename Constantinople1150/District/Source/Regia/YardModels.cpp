#include "YardModels.h"
#include "YardModelsView.h"
#include "Delve.h"
#include "CryptLayout.h"
#include "YardCollection.h"
#include "YardHunt.h"

namespace RegiaModelTakes
{
    // Keep this platform well clear of the district and the item turntable.
    const FVector Floor(0.,0.,62000.);
    constexpr int32 Cue=18;
    bool Special(FName Id){return Id=="toll"||Id=="hook"||Id=="rush"||Id=="double";}
    bool Vault(FName Id){return Id=="roll"||Id=="chain"||Id=="cleave";}
}

void FYardModels::Start(FYard& Live)
{
    Test.TestOnly=true;
    Test.Sound=Test.SaveEnabled=false;
    Test.Init();
    Test.Portuguese=Live.Portuguese;
    Test.Centre=RegiaModelTakes::Floor;
    Test.Radius=1800.f;
    Initial=Test.Profile;
    for(FName Key:{FName("warden"),FName("breaker"),FName("scout"),FName("lancer"),FName("sage"),FName("duelist")})
    {
        const auto& B=Test.Builds.FindChecked(Key);
        Subjects.Add({{Key,B.EN,B.PT},ERole::Player,Key});
    }
    Subjects.Add({{"leon",TEXT("Leon"),TEXT("Leão")},ERole::Trainer,Initial.Trainer});
    for(const auto& Q:YardHunt::All())Subjects.Add({{Q.Id,Q.EN,Q.PT},ERole::Hunt,Q.Id});
    for(const auto& Q:YardHunt::All())if(YardHunt::Guardian(Q.Id))
    {
        const auto Id=FName(*(Q.Id.ToString()+TEXT("-2")));
        Subjects.Add({{Id,Q.EN,Q.PT},ERole::Awake,Q.Id});
    }
    for(int32 I=0;I<3;++I)
    {
        const FName Skin=I==0?"cryptdead":I==1?"cryptdead1":"cryptdead2";
        Subjects.Add({{Skin,FString::Printf(TEXT("Crypt dead   %02d"),I+1),
            FString::Printf(TEXT("Morto da cripta   %02d"),I+1)},ERole::Dead,"ferryman"});
    }
    Select(0,"cleave");
    Aim(Live);
}

FString FYardModels::Group(bool PT)const
{
    switch(Actor().Role)
    {
    case ERole::Player:return PT?TEXT("PERSONAGEM"):TEXT("FIGHTER");
    case ERole::Trainer:return PT?TEXT("INSTRUTOR"):TEXT("TRAINER");
    case ERole::Resident:return PT?TEXT("CIDADE"):TEXT("CITY");
    case ERole::Dead:return PT?TEXT("CRIPTA"):TEXT("CRYPT");
    case ERole::Awake:return PT?TEXT("GUARDIÃO   /   FASE II"):TEXT("GUARDIAN   /   PHASE II");
    default:break;
    }
    if(RegiaModelTakes::Special(Motion()))return PT?TEXT("CHEFE DA CRIPTA"):TEXT("CRYPT BOSS");
    if(YardHunt::Guardian(Actor().Rig))
    {
        if(Motion()=="awaken"&&Samples[Frame].Body.AwakenedAt>=0.f)
            return PT?TEXT("GUARDIÃO   /   FASE II"):TEXT("GUARDIAN   /   PHASE II");
        return PT?TEXT("GUARDIÃO   /   FASE I"):TEXT("GUARDIAN   /   PHASE I");
    }
    return PT?TEXT("CAÇADA"):TEXT("HUNT");
}

bool FYardModels::BossSequence()const{return RegiaModelTakes::Special(Motion());}

FString FYardModels::Code()const
{
    const FString Gear=Held().IsNone()?FString():TEXT("/")+Held().ToString();
    return FString::Printf(TEXT("%s%s/%s  #%03d%s"),*Actor().Id.ToString(),*Gear,*Motion().ToString(),Frame,
        *RegiaModelView::Suffix(*this)).ToLower();
}


// Resolve only IDs from this map's live catalogue. A code is a sample
// address, independent of the translation or the order of the cast.
bool FYardModels::OpenPose(const FString& Address)
{
    FString Path,Number;
    if(Address.Len()>128||!Address.Split(TEXT("@"),&Path,&Number))return false;
    int32 ViewFocus=0,ViewAngle=INDEX_NONE;
    const int32 Colon=Number.Find(TEXT(":"));
    if(Colon!=INDEX_NONE)
    {
        if(!RegiaModelView::Read(Number.Mid(Colon+1),ViewFocus,ViewAngle))return false;
        Number.LeftInline(Colon);
    }
    if(Number.IsEmpty()||Number.Len()>6)return false;
    for(TCHAR Digit:Number)if(Digit<'0'||Digit>'9')return false;
    const int32 Target=FCString::Atoi(*Number);
    TArray<FString> Keys;
    Path.ParseIntoArray(Keys,TEXT("/"),false);
    if(Keys.Num()!=2&&Keys.Num()!=3)return false;
    const int32 ActorIndex=Subjects.IndexOfByPredicate([&](const FSubject& S)
    {
        return S.Id.ToString().Equals(Keys[0],ESearchCase::IgnoreCase);
    });
    if(ActorIndex==INDEX_NONE)return false;
    const auto Role=Subjects[ActorIndex].Role;
    if((Role==ERole::Player||Role==ERole::Trainer)!=(Keys.Num()==3))return false;
    if(ViewFocus>=3&&Keys.Num()!=3)return false;
    Playing=false;
    Select(ActorIndex);
    if(Person())
    {
        const int32 Fit=Weapons.IndexOfByPredicate([&](const FChoice& Choice)
        {
            return Choice.Id.ToString().Equals(Keys[1],ESearchCase::IgnoreCase);
        });
        if(Fit==INDEX_NONE)return false;
        if(Fit!=Weapon)Refit(Fit);
    }
    const int32 Track=Clips.IndexOfByPredicate([&](const FChoice& Choice)
    {
        return Choice.Id.ToString().Equals(Keys.Last(),ESearchCase::IgnoreCase);
    });
    if(Track==INDEX_NONE)return false;
    if(Track!=Clip)Play(Track);
    if(Target>Last())return false;
    ResetView();
    if(ViewAngle!=INDEX_NONE){Focus=ViewFocus;RegiaModelView::Apply(*this,ViewAngle);}
    Seek(Target);
    return true;
}

FString FYardModels::Beat(bool PT)const
{
    const auto& S=Samples[Frame];
    const auto& A=S.Body.Action;
    if(Contacts.Contains(Frame))return PT?TEXT("Contato"):TEXT("Contact");
    if(A.Kind=="draw")return PT?TEXT("Puxada"):TEXT("Draw");
    if(A.Kind=="reload")return PT?TEXT("Recarga"):TEXT("Reload");
    if(A.Kind=="stagger"||A.Kind=="hit")return PT?TEXT("Recuo"):TEXT("Recoil");
    if(A.Kind=="block")return PT?TEXT("Defesa"):TEXT("Guard");
    if(A.Contact<=0.f)return {};
    if(A.Fired||A.Elapsed>=A.Contact)return PT?TEXT("Retorno"):TEXT("Follow-through");
    return A.Kind=="cast"?(PT?TEXT("Conjuração"):TEXT("Casting")):(PT?TEXT("Preparo"):TEXT("Windup"));
}

float FYardModels::Rate()const
{
    constexpr float Speeds[]={.125f,.25f,.5f,1.f};
    return Speeds[Speed];
}

void FYardModels::Select(int32 Index,FName Preferred)
{
    if(!Subjects.IsValidIndex(Index))return;
    // Keep a named view while comparing the same angle across the cast.
    const int32 Kept=RegiaModelView::Current(*this),Target=Focus;
    Subject=Index;
    Side=Person()&&Actor().Role==ERole::Player?0:1;
    Weapons.Reset();
    Weapon=0;
    if(Person())
    {
        // Ask the real equipment rules. A two-handed preview stows a shield
        // on this copy only. Returning to one hand restores the class kit.
        FYardProfile P=Initial;
        Test.Trial(P,"build",Actor().Rig);
        const FName Default=P.Gear.FindRef("weapon");
        for(FName Key:FYardCollection::Items())
        {
            const auto* Item=Test.Items.Find(Key);
            if(!Item||Item->Slot!="weapon")continue;
            FYardProfile Trial=P;
            Trial.Owned.AddUnique(Key);
            if(!Test.Trial(Trial,"equip",Key))continue;
            if(Key==Default)Weapon=Weapons.Num();
            Weapons.Add({Key,Item->EN,Item->PT});
        }
    }
    ResetView();
    if(Kept!=INDEX_NONE)
    {
        Focus=Target>=3&&!Person()?0:Target;
        RegiaModelView::Apply(*this,Kept);
    }
    Motions();
    const int32 Match=Clips.IndexOfByPredicate([&](const FChoice& C){return C.Id==Preferred;});
    Play(FMath::Max(Match,0));
}

void FYardModels::Refit(int32 Index)
{
    if(!Weapons.IsValidIndex(Index))return;
    const FName Keep=Motion();
    Weapon=Index;
    Motions();
    Play(FMath::Max(0,Clips.IndexOfByPredicate([&](const FChoice& C){return C.Id==Keep;})));
}

void FYardModels::Motions()
{
    Clips.Reset();
    if(Neighbour()){Clips=Actor().Tracks;return;}
    const auto Role=Actor().Role;
    const auto Id=Actor().Rig;
    const bool Dead=Role==ERole::Dead;
    const bool Archer=Person()?Test.Items.FindChecked(Held()).Family=="bow":Id=="archer";
    const bool Player=Role==ERole::Player;
    Clips.Add({"idle",TEXT("Idle"),TEXT("Repouso")});
    Clips.Add({"move",TEXT("Advance"),TEXT("Avanço")});
    if(Player&&!Archer)
    {
        Clips.Add({"cleave",TEXT("Vault cleave"),TEXT("Corte da cripta")});
        Clips.Add({"chain",TEXT("Vault combo"),TEXT("Sequência da cripta")});
    }
    if(Archer)
    {
        Clips.Add({"light",TEXT("Quick shot"),TEXT("Tiro rápido")});
        Clips.Add({"heavy",TEXT("Charged shot"),TEXT("Tiro carregado")});
    }
    else
    {
        Clips.Add({"light",TEXT("Quick strike"),TEXT("Golpe rápido")});
        Clips.Add({"heavy",TEXT("Heavy strike"),TEXT("Golpe forte")});
    }
    if(Person()||(!Dead&&(Id=="sentinel"||Id=="keeper")))
        Clips.Add({"guard",TEXT("Block a blow"),TEXT("Bloqueio")});
    if(Person()||Id=="sentinel"||Id=="keeper"||Id=="archer")
        Clips.Add({"bash",TEXT("Bash"),TEXT("Empurrão")});
    if(Player)Clips.Add({"roll",TEXT("Vault roll"),TEXT("Rolamento da cripta")});
    if(!Dead)Clips.Add({"dodge",TEXT("Sidestep"),TEXT("Esquiva")});
    Clips.Add({"hit",TEXT("Take a hit"),TEXT("Sofrer um golpe")});
    if(Role==ERole::Hunt&&YardHunt::Guardian(Id))
        Clips.Add({"awaken",TEXT("Awakening"),TEXT("Despertar")});
    if(Dead)
    {
        Clips.Add({"rise",TEXT("Rise"),TEXT("Erguer-se")});
        Clips.Add({"sleep",TEXT("Dormant"),TEXT("Adormecido")});
    }
    else
    {
        const auto AddSpell=[&](FName Key)
        {
            const auto& Spell=Test.Spells.FindChecked(Key);
            Clips.Add({Key,Spell.EN,Spell.PT});
        };
        if(Person())for(const auto Key:Test.Builds.FindChecked(Id).Spells)AddSpell(Key);
        else if(const auto* Q=YardHunt::Find(Id))AddSpell(Q->Spell);
    }
    // The expedition reuses these bodies. Its actual attack sequences are
    // different from the Bronze Yard duels, with separate second phases.
    if(Role==ERole::Hunt)
    {
        if(Id=="keeper")Clips.Add({"toll",TEXT("Double toll"),TEXT("Toque duplo")});
        if(Id=="ferryman")Clips.Add({"hook",TEXT("Hook and cut"),TEXT("Gancho e corte")});
        if(Id=="sentinel")
        {
            Clips.Add({"rush",TEXT("Shield rush"),TEXT("Investida")});
            Clips.Add({"double",TEXT("Double blow"),TEXT("Golpe duplo")});
        }
    }
    Clips.Add({"down",TEXT("Defeat"),TEXT("Derrota")});
}

void FYardModels::Loadout()
{
    Test.Profile=Initial;
    Test.Profile.Trainer=Initial.Trainer;
    if(Person())
    {
        if(Side==0)Test.Trial(Test.Profile,"build",Actor().Rig);
        else Test.Profile.Trainer=Actor().Rig;
    }
    else
    {
        Test.Profile.Mode="hunt";
        Test.Profile.Quarry=Actor().Rig;
    }
    Test.Wins=Test.Losses=0;
    Test.Fight();
    Test.Phase="fight";Test.Countdown=0;
    auto& F=Test.Fighters[Side];
    if(Person())
    {
        F.Owned.AddUnique(Held());
        Test.Trial(F,"equip",Held());
        F.Stats=Test.Attributes(F);
        F.HP=F.Stats.HP;F.Mana=F.Stats.Mana;F.Stamina=F.Stats.Stamina;F.Poise=F.Stats.Poise;
    }
    if(Actor().Role==ERole::Dead)
    {
        F.ChapterSkin=Actor().Id;
        // The underground profile from ChapterRun::Battle.
        F.Stats.Speed=.94f;F.Stats.Reach=121.f;F.Stats.Move=182.f;
        F.Stats.Block=0.f;F.Stats.Poise=F.Poise=28.f;
    }
    if(Actor().Role==ERole::Awake)
    {
        F.HP*=.49f;
        YardHunt::Awaken(Test);
        F.AwakenedAt=0.f;
        Test.Clock=1.f;
    }
}

void FYardModels::Play(int32 Index)
{
    if(!Clips.IsValidIndex(Index))return;
    Clip=Index;
    Rehearse();
    Seek(Playing?0:Contacts.IsEmpty()?Last()/3:Contacts[0]);
}

void FYardModels::Seek(int32 To)
{
    To=FMath::Clamp(To,0,Last());
    if(To<Frame||To-Frame>12)Cut=true;
    Frame=To;
    Fraction=0;
}

void FYardModels::Rehearse()
{
    ++Take;
    Test.Vault.Reset();
    Test.Centre=RegiaModelTakes::Floor;
    Samples.Reset();Contacts.Reset();
    Ready=false;Posed=INDEX_NONE;Rendered=NAME_None;
    Cut=true;
    if(Neighbour())
    {
        Samples.SetNum(FMath::Max(2,Clips[Clip].Frames));
        return;
    }
    Loadout();
    const FName Move=Motion();
    if(RegiaModelTakes::Vault(Move))Dungeon();
    else if(RegiaModelTakes::Special(Move))Guardian();
    else Hunt();
    // Presentation only. Preserve the reactions of an actual hit, but
    // never spawn another fighter, effects or an incoming projectile.
    Test.Shots.Reset();
    Test.Events.RemoveAll([](const FYardEvent& E){return E.Kind!="parry"&&E.Kind!="block";});
}

void FYardModels::Sample(const FYardFighter& Fighter,FName Threat)
{
    const int32 At=Samples.Num();
    if(At)
    {
        const auto& Before=Samples.Last().Body;
        const auto& A=Fighter.Action;
        // Contact is the live simulation sample at release, including
        // damage-free casts. A hit reaction uses the incoming strike.
        if((A.Fired&&!Before.Action.Fired)||
           (A.Contact>0&&A.Elapsed>=A.Contact&&Before.Action.Elapsed<A.Contact)||
           (Fighter.LastHurt>Before.LastHurt&&Fighter.LastHurt>0)||
           (A.Kind=="down"&&Before.Action.Kind!="down"))
            Contacts.AddUnique(At);
    }
    auto& S=Samples.AddDefaulted_GetRef();
    S.Body=Fighter;
    S.Range=Test.Range;
    S.Other=Test.Fighters[1-Side].Feet;
    S.Threat=Threat;
    if(Test.Vault)S.Step=Test.Vault->Read().Footwork;
}

void FYardModels::Apply(int32 At)
{
    const auto& S=Samples[At];
    Test.Fighters[Side]=S.Body;
    Test.Clock=S.Body.Clock;
    Test.Range=S.Range;
    Test.Fighters[1-Side].Feet=S.Other;
    if(Test.Vault)Test.Vault->V.Footwork=S.Step;
}

void FYardModels::Hunt()
{
    using namespace RegiaModelTakes;
    const auto Move=Motion();
    const bool Defence=Move=="hit"||Move=="down"||Move=="guard";
    const bool Bow=Test.Items.FindChecked(Test.Fighters[Side].Weapon()).Family=="bow";
    auto& F=Test.Fighters[Side];
    auto& B=Test.Fighters[1-Side];
    const float Gap=Move=="move"?1240.f:Defence?146.f:Move=="bash"?120.f:Bow?585.f:
        FMath::Clamp(F.Stats.Reach-6.f,125.f,245.f);
    F.Feet=Test.Centre;F.Yaw=0.f;
    B.Feet=F.Feet+FVector(Gap,0.,0.);B.Yaw=180.f;
    Test.Range=Gap;
    F.Clock=B.Clock=Test.Clock;
    if(Move=="mend")F.HP*=.66f;
    if(Move=="down")F.HP=1.f;
    if(const auto* Spell=Test.Spells.Find(Move))F.Mana=FMath::Max(Spell->Cost,F.Mana);
    if(Move=="rise"||Move=="sleep")Test.StartAction(Side,Move,Move=="rise"?1.62f:0.f);
    const bool FullDraw=Move=="heavy"&&Bow&&F.Weapon()!="crossbow";
    const int32 Release=Cue+(F.Weapon()=="longbow"?143:101);
    const int32 Length=Move=="down"?247:Move=="guard"?208:Move=="hit"?164:Move=="dodge"?132:
        Move=="move"||Move=="idle"?360:Move=="rise"||Move=="awaken"?254:FullDraw?352:300;
    int32 Rest=0;
    for(int32 I=0;I<=Length;++I)
    {
        Sample(F);
        if(I==Length)break;
        if(I>Cue+15&&Move!="idle"&&Move!="move"&&!Defence&&Move!="sleep"&&Move!="awaken")
        {
            Rest=F.Action.Kind=="idle"&&!F.Reload?Rest+1:0;
            if(Rest==48)break;
        }
        auto& Input=Test.Input[Side];
        Input.Block=Move=="guard"&&I>=Cue&&I<148;
        Input.Ahead=Move=="move"&&I>=6&&I<310?.75f:0.f;
        Input.Hold=FullDraw&&I>=Cue&&I<Release;
        if(I==Cue)
        {
            if(Defence)Test.Input[1-Side].Queue("light");
            else if(Move=="awaken")F.HP*=.49f;
            else if(Move=="light"||Move=="heavy"||Move=="dodge"||Move=="bash"||Test.Spells.Contains(Move))
                Input.Queue(FullDraw?FName("light"):Move);
        }
        Test.Advance(1.f/Hz,false);
        if(Move=="guard"&&B.Action.Fired&&Contacts.IsEmpty())Contacts.Add(I+1);
    }
}

void FYardModels::Dungeon()
{
    // Use the resident's actual turn, foot plant, combo recovery and tumble.
    // No floor, game save or expedition is needed to run the combat clock.
    const auto Move=Motion();
    const FYardFighter Load=Test.Fighters[0];
    Test.Vault=MakeShared<FDelve>(Test);
    auto& D=*Test.Vault;
    D.Reset(EDelveMode::Solo,Held());
    D.Start();
    auto& Hero=Test.Fighters[0];
    const auto Origin=Hero.Feet;
    Hero=Load;Hero.Feet=Origin;Hero.Yaw=0;
    auto& Other=D.Foes[0];
    Other.Recovery=20;
    Other.Body.Feet=Hero.Feet+FVector(Move=="roll"?550.:176.,0.,0.);
    D.Present();
    int32 Rest=0;
    for(int32 I=0;I<=420;++I)
    {
        Sample(Hero);
        if(I>RegiaModelTakes::Cue+22)
        {
            Rest=Hero.Action.Kind=="idle"?Rest+1:0;
            if(Rest==42)break;
        }
        FDelveInput Order;
        Order.Pad=true;
        Order.Stick=FVector::ForwardVector;
        if(I==RegiaModelTakes::Cue)Order.Press=Move=="roll"?"dodge":Move=="chain"?"light":"heavy";
        if(Move=="roll"&&I>=RegiaModelTakes::Cue&&I<RegiaModelTakes::Cue+2)Order.Move=FVector::ForwardVector;
        Order.Hold=Move=="chain"&&I>=RegiaModelTakes::Cue&&I<320&&Contacts.Num()<3;
        D.Play(Order,FDelve::FixedStep);
    }
}

void FYardModels::Guardian()
{
    // Reproduce the fixed-step encounter from CryptThreats::Verify. Boss
    // titles refer to the real crypt behaviour on a shared creature rig.
    const auto Move=Motion();
    const bool Bell=Move=="toll",Hook=Move=="hook",Rush=Move=="rush";
    FCryptRoom Room;
    Room.Boss=true;Room.Index=1;Room.Depth=Bell?1:2;
    Room.Guardian=Bell?ECryptGuardian::Keeper:Hook?ECryptGuardian::Ferryman:ECryptGuardian::Sentinel;
    FDelve D(Test);
    D.V.Game=&Test;D.V.Phase=EDelvePhase::Fight;D.V.Expedition=true;D.V.Room=Room;D.V.Centre=Test.Centre;
    auto& H=Test.Fighters[0];
    H.Feet=Test.Centre+CryptLayout::Arrival();
    D.PopulateCrypt(Room);
    auto& E=D.Foes[0];
    const double Gap=Bell?600.:Hook?270.:Rush?398.:135.;
    E.Body.Feet=H.Feet+FVector(Gap,0.,0.);
    E.Body.Yaw=180.f;E.Recovery=0.f;
    if(!Rush)E.Body.HP*=.49f;
    for(int32 I=0;I<390;++I)
    {
        Test.Range=float(FVector::Dist2D(E.Body.Feet,H.Feet));
        Sample(E.Body,E.Info.Threat);
        if(Contacts.Num()>=(Rush?1:2)&&I>=Contacts.Last()+64)break;
        Test.Clock+=FDelve::FixedStep;
        D.V.Clock=Test.Clock;
        E.Body.Clock=Test.Clock;
        if(I>=RegiaModelTakes::Cue)D.Brain(E,FDelve::FixedStep);
    }
}

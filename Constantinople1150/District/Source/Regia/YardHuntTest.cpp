#include "YardHunt.h"
#include "Yard.h"
#include "YardJournal.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonSerializer.h"
#include "Misc/FileHelper.h"

// Run from -YardFilm=Check in an isolated review folder. A fresh profile
// per encounter gives the same seed across weapons and difficulty levels.
bool YardHunt::Verify(FString& Report,const FString& ReviewFile)
{
    FYard G;
    G.SaveEnabled=G.Sound=false;G.TestOnly=true;G.Init();
    bool Pass=true;
    int32 Count=0,Hunts=0,Finished=0,Hunters=0;
    auto Require=[&](bool OK,const TCHAR* Note)
    {
        ++Count;
        if(!OK){Pass=false;Report+=TEXT("FAILED hunt ")+FString(Note)+TEXT("\n");}
    };
    auto& P=G.Profile;
    const auto Base=P;
    auto& A=G.Fighters[0];
    auto& B=G.Fighters[1];
    Require(!G.Trial(P,"quarry","warden")&&!G.Trial(P,"trainer","sentinel")&&P.Quarry==Base.Quarry,
        TEXT("opponents have distinct identities"));
    Require(G.Trial(P,"mode","hunt")&&G.Hunting(),TEXT("hunt mode"));
    Require(!G.Trial(P,"relay",NAME_None,NAME_None,1),TEXT("only guardians can start a crossing"));
    Require(!G.Trial(P,"equip","fare")&&!G.Trial(P,"buy","fare"),TEXT("fare unavailable at the counter"));
    const auto Roster=All();
    TSet<FName> Ids;
    for(const auto& Q:Roster)
    {
        Require(!Ids.Contains(Q.Id)&&Find(Q.Id)==&Q&&G.Items.Contains(Q.Weapon)&&G.Spells.Contains(Q.Spell)&&
            Cycle(Cycle(Q.Id,-1),1)==Q.Id&&Q.Reach>Q.Spacing,TEXT("catalogue and cycling"));
        Ids.Add(Q.Id);
        Require(!Q.Clue(false).IsEmpty()&&!Q.Clue(true).IsEmpty()&&Q.Clue(true)!=Q.Clue(false),
            TEXT("read a seal clue in both languages"));
        Require(Scale(Q.Id,Q.Weakness)>1.f&&Scale(Q.Id,Q.Affinity)<1.f&&Scale(Q.Id,NAME_None)==1.f,
            TEXT("weakness and affinity"));
        Require(G.Trial(P,"quarry",Q.Id),TEXT("select opponent"));
        P.Rounds=1;
        G.Fight();
        Require(B.Creature==Q.Id&&A.Creature.IsNone()&&B.Weapon()==Q.Weapon&&B.Spells.Contains(Q.Spell)&&
            B.HP==Q.Life&&B.Stats.Reach==Q.Reach,TEXT("distinct fighter and moves"));
        auto Special=[&]()
        {
            if(Q.Id=="ferryman")return A.Effects.FindRef("chill")>0.f&&FVector::DotProduct(A.Impulse,B.Feet-A.Feet)>0.;
            if(Q.Id=="sentinel")return A.Effects.FindRef("sunder")>0.f;
            if(Q.Id=="gryphon")return A.Stamina<A.Stats.Stamina;
            if(Q.Id=="basilisk")return A.Effects.FindRef("burn")>0.f;
            if(Q.Id=="archer")return A.Effects.FindRef("shock")>0.f;
            if(Q.Id=="hound")return A.Mana<A.Stats.Mana&&B.Mana>17.f;
            if(Q.Id=="keeper")return A.Effects.FindRef("hush")>0.f&&A.Cooldowns.FindRef("spark")>=2.f;
            if(Q.Id=="lion")return A.Effects.FindRef("rime")>0.f&&A.Cooldowns.FindRef("flask")>=3.5f;
            return false;
        };
        auto Heavy=[&](){G.Impact(1,"heavy",NAME_None,1.f,Q.Id=="archer"?640.f:0.f);};
        Heavy();
        Require(Special(),TEXT("heavy signature"));
        G.Fight();A.Effects.Add("ward",1.f);
        Heavy();
        Require(!Special(),TEXT("ward counters signature"));
        G.Fight();
        G.StartAction(0,"block",0.f);A.GuardWindow=0.f;
        Heavy();
        Require(A.Guarding&&A.Stamina>0.f&&A.Effects.IsEmpty()&&(Q.Id!="hound"||A.Mana==A.Stats.Mana)&&
            FVector::DotProduct(A.Impulse,B.Feet-A.Feet)<0.,TEXT("guard counters signature"));
        if(Q.Id=="lion"||Q.Id=="hound")
        {
            const auto Original=P;
            const bool Cold=Q.Id=="lion";
            const auto& Tool=G.Items.FindChecked(Cold?FName("froststaff"):FName("emberblade"));
            Require(G.Trial(P,"equip",Tool.Id),TEXT("equip a mixed damage weapon"));
            G.Fight();A.Mana=0.f;
            G.Impact(0,"light",NAME_None,1.f);
            const float Physical=B.Stats.HP-B.HP;
            G.Fight();
            const float Extra=Tool.Magic*(1.f-B.Stats.Resist)*Scale(Q.Id,Tool.Element);
            G.Impact(0,"light",NAME_None,1.f);
            Require(Physical>0.f&&FMath::IsNearlyEqual(B.Stats.HP-B.HP,Physical+Extra,.001f)&&
                A.Mana==A.Stats.Mana-(Cold?9.f:8.f),TEXT("charging keeps the physical damage and adds the element"));
            P=Original;
        }
        if(Q.Id=="archer")
        {
            G.Fight();G.Phase="fight";G.NextStrike=0;
            Require(G.Range>610.f,TEXT("start a bow hunt out of melee range"));
            bool Drew=false,Flew=false,Reloaded=false,ChargedHit=false;
            for(int32 I=0;I<260;++I)
            {
                G.Step(1.f/120.f,true);
                Drew|=B.Action.Kind=="draw"&&B.Draw>.86f;
                Flew|=G.Shots.ContainsByPredicate([](const FYardShot& S){
                    return S.Owner==1&&S.Kind=="heavy"&&S.Spell.IsNone()&&S.Distance>80.f;
                });
                ChargedHit|=Special();
                Reloaded|=B.Action.Kind=="reload";
            }
            Require(Drew&&Flew&&ChargedHit&&Reloaded,TEXT("held draw, arrow flight, shock and reload"));
            G.Fight();G.Phase="fight";
            G.StartAction(1,"heavy",.46f,.09f);G.Strike(1);
            A.Feet+=FVector::CrossProduct(FVector::UpVector,A.Facing())*144.;
            for(int32 I=0;I<100&&!G.Shots.IsEmpty();++I)G.Projectiles(1.f/120.f);
            Require(G.Shots.IsEmpty()&&A.HP==A.Stats.HP&&!Special()&&G.Record[1].Missed==1,
                TEXT("a sidestep after release avoids the arrow"));
            G.Fight();G.Impact(1,"light",NAME_None,1.f,610.f);
            Require(A.HP<A.Stats.HP&&!Special(),TEXT("short draw does not shock"));
            G.Fight();G.Impact(1,"heavy",NAME_None,1.f);
            Require(!Special(),TEXT("no charged arrow without flight"));
        }
        if(Q.Id=="hound")
        {
            G.Fight();A.Mana=6.f;B.Mana=B.Stats.Mana-2.f;
            Heavy();
            Require(A.Mana==4.f&&B.Mana==B.Stats.Mana,TEXT("no mana lost past the hound capacity"));
            G.Fight();A.Mana=3.f;
            Heavy();
            Require(A.Mana==0.f&&B.Mana==20.f,TEXT("only the remaining mana transfers"));
            G.Fight();G.Phase="fight";G.NextStrike=0;G.Range=230;
            const float Cost=G.Spells.FindChecked(Q.Spell).Cost;
            Require(B.Mana<Cost,TEXT("kiln starts cold"));
            Heavy();G.Decide(1.f/120.f);
            Require(B.Mana>=Cost&&G.Input[1].Press==Q.Spell,TEXT("heavy bite fuels a fire attack"));
        }
        if(Q.Id=="lion")
        {
            const auto Saved=P;
            Require(G.Trial(P,"equip","mace"),TEXT("equip the Lion's recommended weapon"));
            auto Connects=[&](FName Action,float Gap)
            {
                G.Fight();G.Phase="fight";
                A.Feet=G.Centre;
                B.Feet=A.Feet+A.Facing()*(Q.Spacing+Gap);
                G.StartAction(0,Action,.5f,.2f);
                G.Strike(0);
                return B.HP<B.Stats.HP;
            };
            Require(Connects("light",6.f)&&Connects("bash",6.f),TEXT("mace and bash reach the Lion up close"));
            Require(!Connects("light",24.f)&&!Connects("bash",24.f),TEXT("short attacks still miss at distance"));
            P=Saved;
        }
        if(Guardian(Q.Id))
        {
            const bool Bell=Q.Id=="keeper";
            const FName Key=Bell?"spark":"flask";
            G.Fight();A.Cooldowns.Add(Key,14.f);
            Heavy();
            Require(Special()&&A.Cooldowns.FindRef(Key)==14.f,TEXT("never shorten an existing cooldown"));
            G.Fight();G.Phase="fight";
            B.Mana=0.f;B.Cooldowns.Add(Q.Spell,9.f);
            const float Before=B.Stats.Armor;
            B.HP=B.Stats.HP*.5f+.01f;
            G.Step(1.f/120.f,false);
            Require(B.AwakenedAt<0.f,TEXT("no early phase change"));
            B.Effects.Add("burn",1.f);
            G.Step(1.f/120.f,false);
            const auto Awoke=B.AwakenedAt;
            const auto Plate=B.Stats.Armor;
            Require(Awoke==G.Clock&&B.HP>0.f&&B.HP<=B.Stats.HP*.5f&&
                (Bell?B.Mana>=G.Spells.FindChecked("storm").Cost&&!B.Cooldowns.Contains("storm"):
                    Plate<Before&&B.Stats.Speed>Q.Rate),TEXT("burn crosses the guardian threshold"));
            B.Mana=0.f;
            G.Step(1.f/120.f,false);
            int32 Calls=0;
            for(const auto& E:G.Events)if(E.Kind=="awaken"&&E.Actor==1)++Calls;
            Require(Calls==1&&B.AwakenedAt==Awoke&&B.Stats.Armor==Plate&&B.Mana<1.f,
                TEXT("no second phase event or repeated refill"));
            Heavy();
            Require(A.Cooldowns.FindRef(Key)>=(Bell?3.f:5.f),TEXT("stronger second phase signature"));
            G.Fight();G.Phase="fight";B.HP=0.f;G.Step(1.f/120.f,false);
            Require(B.AwakenedAt<0.f&&G.Winner==0,TEXT("lethal hit skips awakening"));
        }
        const int32 Purse=P.Coins;
        auto Finish=[&](int32 Victim)
        {
            G.Fight();G.Phase="fight";G.Fighters[Victim].HP=0;
            G.CheckRound();G.Advance(1.f/30.f);
            for(int32 I=0;I<62&&G.Page=="arena";++I)G.Advance(1.f/30.f);
        };
        Finish(0);
        Require(G.Page=="result"&&!G.Seals.Contains(Q.Id)&&P.Coins==Purse,TEXT("no reward on defeat"));
        Finish(1);
        Require(G.Page=="result"&&G.WonCoins==27&&P.Coins==Purse+27&&G.Seals.Contains(Q.Id),
            TEXT("earn hunting seal"));
        Finish(1);
        Require(G.WonCoins==15&&P.Coins==Purse+42&&G.Seals.Num()==Ids.Num(),TEXT("one first prize per species"));
        Require(P.Owned.Contains("fare")==(Ids.Num()>=6),TEXT("a complete set of six grants the fare"));
    }
    Require(YardHunt::Completed(G.Seals)&&G.Trial(P,"equip","fare")&&!G.Trial(P,"sell","fare"),
        TEXT("fare equipped and bound"));
    auto Without=P;
    const auto Fitted=G.Attributes(P);
    Require(G.Trial(Without,"remove","charm")&&!G.Trial(Without,"sell","fare")&&
        FMath::IsNearlyEqual(Fitted.Resist-G.Attributes(Without).Resist,.08f),TEXT("fare resistance and resale"));
    FYardJournal Case;
    Case.Stage=3;
    Case.Practice(G);
    Require(G.Page=="result"&&G.Winner==0&&Case.Stage==3,TEXT("a hunt does not advance the baker's case"));
    G.Fight();G.Phase="fight";
    A.Mana=5.f;
    G.StartAction(0,"block",0.f);G.Impact(1,"light",NAME_None,1.f);
    Require(A.Mana==15.f&&G.Record[0].Parried==1,TEXT("timed parry restores ten mana"));
    G.Impact(1,"light",NAME_None,1.f);
    Require(A.Mana==15.f&&G.Record[0].Blocked==1,TEXT("sustained guard does not restore mana"));
    A.Mana=A.Stats.Mana-1.f;A.GuardDelay=0.f;
    G.StartAction(0,"block",0.f);G.Impact(1,"light",NAME_None,1.f);
    Require(A.Mana==A.Stats.Mana,TEXT("fare respects maximum mana"));
    if(!ReviewFile.IsEmpty())
    {
        G.ProfileFile=ReviewFile;G.SaveEnabled=true;G.Save();G.SaveEnabled=false;
        FYard R;R.Init();R.ProfileFile=ReviewFile;R.Load();
        Require(R.SaveEnabled&&R.Hunting()&&R.Profile.Quarry==P.Quarry&&R.Seals==G.Seals&&R.Profile.Coins==P.Coins,
            TEXT("saved quarry and awards"));
        Require(R.Profile.Owned.Contains("fare")&&R.Profile.Gear.FindRef("charm")=="fare",
            TEXT("restore an equipped fare from six seals"));
        FString Bytes;
        TSharedPtr<FJsonObject> J;
        const bool Read=FFileHelper::LoadFileToString(Bytes,*ReviewFile)&&
            FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Bytes),J)&&J.IsValid();
        Require(Read,TEXT("read test save"));
        if(Read)
        {
            auto Variant=[&](const TCHAR* Extension,bool Legacy)
            {
                const FString Path=ReviewFile+Extension;
                FString Text;
                if(!FJsonSerializer::Serialize(J.ToSharedRef(),TJsonWriterFactory<>::Create(&Text))||
                   !FFileHelper::SaveStringToFile(Text,*Path))return false;
                FYard Copy;Copy.Init();Copy.ProfileFile=Path;Copy.Load();
                Copy.Save();
                FString Kept;
                if(!Legacy)return !Copy.SaveEnabled&&Copy.Seals.IsEmpty()&&
                    FFileHelper::LoadFileToString(Kept,*Path)&&Kept==Text;
                return Copy.SaveEnabled&&Copy.Profile.Mode=="duel"&&Copy.Seals.IsEmpty()&&
                    Copy.Profile.Coins==P.Coins&&Copy.Wins==G.Wins&&!Copy.Profile.Owned.Contains("fare")&&
                    Copy.Profile.Gear.FindRef("charm")!="fare";
            };
            TArray<TSharedPtr<FJsonValue>> Repeated;
            Repeated.Add(MakeShared<FJsonValueString>(TEXT("gryphon")));
            Repeated.Add(MakeShared<FJsonValueString>(TEXT("gryphon")));
            J->SetArrayField(TEXT("seals"),Repeated);
            Require(Variant(TEXT(".duplicates"),false),TEXT("preserve damaged seals"));
            J->RemoveField(TEXT("seals"));J->RemoveField(TEXT("hunt"));J->RemoveField(TEXT("quarry"));
            Require(Variant(TEXT(".old"),true),TEXT("upgrade pre-hunt save"));
        }
    }
    for(FName First:{FName("keeper"),FName("lion")})
    {
        G.Seals.Reset();G.Crossed=false;P=Base;P.Rounds=5;
        Require(G.Trial(P,"mode","hunt")&&G.Trial(P,"quarry",First)&&G.ContestLength()==1&&
            G.Trial(P,"relay",NAME_None,NAME_None,1)&&G.Crossing()&&G.ContestLength()==2,
            TEXT("select either guardian first"));
        const int32 Purse=P.Coins;
        auto Finish=[&](int32 Victim)
        {
            G.Phase="fight";G.Fighters[Victim].HP=0.f;G.CheckRound();
            for(int32 N=0;N<64&&G.Phase=="finish";++N)G.Advance(1.f/30.f);
        };
        G.Fight();Finish(0);
        Require(G.Page=="result"&&!G.Crossed&&P.Coins==Purse&&G.Seals.IsEmpty(),
            TEXT("loss at the first gate"));
        G.Fight();A.HP=40.f;A.Stamina=8.f;A.Mana=13.f;
        A.Stock.Add("red",1);A.Cooldowns.Add("flask",2.9f);
        const float Life=A.Stats.HP;
        A.Effects.Add("burn",4.f);
        Finish(1);
        Require(G.Page=="arena"&&G.Round==2&&B.Creature==Partner(First)&&B.HP==B.Stats.HP&&
            B.AwakenedAt<0.f&&FMath::IsNearlyEqual(A.HP,40.f+.25f*Life)&&A.Stamina==A.Stats.Stamina&&
            A.Mana==13.f&&A.Stock.FindRef("red")==1&&A.Cooldowns.FindRef("flask")==2.9f&&
            A.Effects.IsEmpty()&&G.Seals.IsEmpty()&&P.Coins==Purse,TEXT("carry resources and swap guardians"));
        Finish(0);
        Require(G.Page=="result"&&!G.Crossed&&P.Coins==Purse&&G.Seals.IsEmpty(),
            TEXT("no prize for half a crossing"));
        G.Fight();Finish(1);Finish(1);
        Require(G.Page=="result"&&G.Winner==0&&G.Crossed&&G.WonCoins==74&&G.Seals.Num()==2&&
            Stories(G.Seals)==0&&!P.Owned.Contains("fare"),TEXT("pair and first crossing bonuses"));
        if(!ReviewFile.IsEmpty())
        {
            G.ProfileFile=ReviewFile+TEXT(".")+First.ToString();G.SaveEnabled=true;G.Save();G.SaveEnabled=false;
            FYard R;R.Init();R.ProfileFile=G.ProfileFile;R.Load();
            Require(R.SaveEnabled&&R.Crossed&&R.Crossing()&&R.Seals==G.Seals&&R.Profile.Quarry==First,
                TEXT("restore the selected crossing and both trophies"));
        }
        G.Fight();Finish(1);Finish(1);
        Require(G.WonCoins==30&&P.Coins==Purse+104,TEXT("no duplicate guardian or crossing bonuses"));
        Require(G.Trial(P,"quarry","archer")&&!G.Crossing()&&G.ContestLength()==5,
            TEXT("return to previous round choice"));
    }
    G.Crossed=false;
    for(const auto& D:G.Difficulties)
    for(const auto& Player:G.Builds)
    for(const auto& Q:Roster)
    {
        G.Seals.Reset();G.Wins=G.Losses=0;
        P=Base;P.Rounds=1;P.Difficulty=D.Key;
        Require(G.Trial(P,"build",Player.Key)&&G.Trial(P,"mode","hunt")&&G.Trial(P,"quarry",Q.Id),
            TEXT("legal equipment in hunt"));
        G.SetSite(Hunts%2);G.Fight();++Hunts;
        bool Valid=true;
        for(int32 F=0;F<30*70&&G.Page=="arena";++F)
        {
            auto& Move=G.Input[0];
            Move.Ahead=G.Range>A.Stats.Reach-20?1.f:0.f;
            if((A.Action.Kind=="idle"||A.Action.Kind=="move")&&
                G.Range<A.Stats.Reach+12&&A.Stamina>=A.Stats.Cost)Move.Queue("light");
            G.Advance(1.f/30.f);
            for(const auto& R:G.Fighters)Valid&=!R.Feet.ContainsNaN()&&R.Stamina>=0.f&&R.Mana>=0.f&&
                R.HP>=0.f&&R.HP<=R.Stats.HP&&FVector::Dist2D(G.Centre,R.Feet)<=G.Radius+.01;
        }
        Require(Valid&&G.AICycle>0,TEXT("arena bounds, vitals and AI"));
        Finished+=G.Page=="result";Hunters+=G.Winner==0;
        Report+=FString::Printf(TEXT("hunt %s %s %s %.2f winner=%d moves=%d\n"),*D.Key.ToString(),
            *Player.Key.ToString(),*Q.Id.ToString(),G.Clock,G.Winner,G.AICycle);
    }
    Require(Finished==Hunts&&Hunts>0&&Hunters>0&&Hunters<Finished,TEXT("encounter progress"));
    // Test visible cues separately. The baseline script quick-fires and
    // never spends a half-second winding a held bow.
    for(const auto& Q:Roster)
    {
        P=Base;P.Mode="hunt";P.Quarry=Q.Id;P.Difficulty="expert";
        G.Trial(P,"build","scout");
        G.Fight();G.Phase="fight";G.NextStrike=2.f;
        G.StartAction(0,"draw",2.5f);
        A.Action.Elapsed=.67f;
        G.Decide(1.f/120.f);
        Require(Q.Id=="sentinel"?G.Input[1].Block:
            G.Input[1].Press=="dodge"&&G.Input[1].Ahead>0.f&&FMath::Abs(G.Input[1].Right)>.25f,
            TEXT("read the drawn bow"));
        G.Fight();G.Phase="fight";G.NextStrike=2.f;G.Input[0].Queue("light");G.Input[0].Hold=true;
        G.Decide(1.f/120.f);
        Require(G.Input[1].Press.IsNone()&&!G.Input[1].Block,TEXT("ignore hidden player input"));
    }
    Report+=FString::Printf(TEXT("huntChecks=%d hunts=%d finished=%d hunterWins=%d\n"),Count,Hunts,Finished,Hunters);
    return Pass;
}

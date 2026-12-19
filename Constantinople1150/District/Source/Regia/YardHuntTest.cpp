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
    const auto Roster=All();
    TSet<FName> Ids;
    for(const auto& Q:Roster)
    {
        Require(!Ids.Contains(Q.Id)&&Find(Q.Id)==&Q&&G.Items.Contains(Q.Weapon)&&G.Spells.Contains(Q.Spell)&&
            Cycle(Cycle(Q.Id,-1),1)==Q.Id&&Q.Reach>Q.Spacing,TEXT("catalogue and cycling"));
        Ids.Add(Q.Id);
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
            return A.Effects.FindRef("burn")>0.f;
        };
        G.Impact(1,"heavy",NAME_None,1.f);
        Require(Special(),TEXT("heavy signature"));
        G.Fight();A.Effects.Add("ward",1.f);
        G.Impact(1,"heavy",NAME_None,1.f);
        Require(!Special(),TEXT("ward counters signature"));
        G.Fight();
        G.StartAction(0,"block",0.f);A.GuardWindow=0.f;
        G.Impact(1,"heavy",NAME_None,1.f);
        Require(A.Guarding&&A.Stamina>0.f&&A.Effects.IsEmpty()&&
            FVector::DotProduct(A.Impulse,B.Feet-A.Feet)<0.,TEXT("guard counters signature"));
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
    }
    FYardJournal Case;
    Case.Stage=3;
    Case.Practice(G);
    Require(Case.Stage==3,TEXT("a hunt does not advance the baker's case"));
    if(!ReviewFile.IsEmpty())
    {
        G.ProfileFile=ReviewFile;G.SaveEnabled=true;G.Save();G.SaveEnabled=false;
        FYard R;R.Init();R.ProfileFile=ReviewFile;R.Load();
        Require(R.SaveEnabled&&R.Hunting()&&R.Profile.Quarry==P.Quarry&&R.Seals==G.Seals&&R.Profile.Coins==P.Coins,
            TEXT("saved quarry and awards"));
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
                    Copy.Profile.Coins==P.Coins&&Copy.Wins==G.Wins;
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

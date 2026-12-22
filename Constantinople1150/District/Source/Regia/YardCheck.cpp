#include "Yard.h"
#include "YardEffort.h"
#include "Delve.h"
#include "YardMenu.h"
#include "YardAudio.h"
#include "YardJournal.h"
#include "YardStudio.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"

// Exercise the live fixed-step actions, including projectile travel and AI.
// The review harness supplies a disposable profile path under DistrictReview.
bool FYard::Verify(FString& Report)
{
    bool Pass=FYardMenu::Verify(Report);
    int32 Count=0;
    auto Require=[&](bool OK,const FString& Hint)
    {
        ++Count;
        if(!OK){Pass=false;Report+=TEXT("FAILED ")+Hint+TEXT("\n");}
    };
    Require(FYardAudio::Verify(Report),TEXT("yard audio"));
    Require(FDelve::Verify(Report),TEXT("Bell Vault"));
    Require(FYardReview::Verify(Report),TEXT("combat study"));
    if(!ProfileFile.IsEmpty())Require(FYardJournal::Verify(Report,FPaths::GetPath(ProfileFile)),TEXT("blue knot"));
    FYard G;
    G.TestOnly=true;G.SaveEnabled=G.Sound=false;G.Init();
    auto& P=G.Profile;
    const auto Default=P;
    auto& A=G.Fighters[0];auto& B=G.Fighters[1];
    auto Setup=[&](FName Weapon,float Distance)
    {
        P=Default;P.Rounds=1;
        G.Trial(P,"equip",Weapon);
        G.SetSite(0);G.Fight();G.Phase="fight";G.Countdown=0;
        A.Feet=G.Centre-FVector(Distance*.5f,0,0);B.Feet=G.Centre+FVector(Distance*.5f,0,0);
        A.Yaw=0;B.Yaw=180;
        G.Range=Distance;
    };
    auto Run=[&](int32 Frames){for(int32 I=0;I<Frames;++I)G.Advance(1.f/60.f,false);};
    auto Found=[&](FName Kind){return G.Events.ContainsByPredicate([&](const FYardEvent& E){return E.Kind==Kind;});};
    Require(G.Items.Num()==37&&G.Slots.Num()==8&&G.Spells.Num()==6&&G.Talents.Num()==15,TEXT("catalogue"));
    for(const auto& Entry:G.Items)
    {
        const auto& Item=Entry.Value;
        const bool Effect=!Item.DetailEN.IsEmpty()&&!Item.DetailPT.IsEmpty();
        Require(Effect||(Item.PlainArmour()&&!Item.Type.IsNone()&&G.Slots.Contains(Item.Slot)),
                Item.EN+TEXT(" bilingual detail or armour summary"));
    }
    Require(G.Items.FindChecked("lamellar").PlainArmour()&&!G.Items.FindChecked("robe").PlainArmour()&&
            !G.Items.FindChecked("bracers").PlainArmour(),TEXT("live armour ownership and authored effects"));
    for(const auto& Slot:G.Slots)
    {
        int32 Options=0;
        for(const auto& Item:G.Items)Options+=Item.Value.Slot==Slot.Key;
        Require(Options>=(Slot.Key=="weapon"?11:3),Slot.Value.EN+TEXT(" choices"));
    }
    for(const auto& Pair:G.Items)
    {
        const auto& W=Pair.Value;
        if(W.Slot!="weapon")continue;
        Setup(W.Id,W.Family=="bow"?705.f:W.Reach-3.f);
        Require(A.Weapon()==W.Id&&(W.Hands==1||A.Shield().IsNone()),W.EN+TEXT(" grip"));
        G.Input[0].Queue("light");Run(74);
        Require(Found("impact")&&B.HP<B.Stats.HP&&A.Stamina<=A.Stats.Stamina,W.EN+TEXT(" contact"));
        Require(W.Magic<=0||A.Mana<A.Stats.Mana,W.EN+TEXT(" elemental cost"));
        Report+=FString::Printf(TEXT("weapon %s damage=%.2f speed=%.3f reach=%.0f\n"),*W.Id.ToString(),B.Stats.HP-B.HP,A.Stats.Speed,A.Stats.Reach);
    }
    for(const auto& Pair:G.Spells)
    {
        Setup("froststaff",563.f);
        A.HP-=50;G.Input[0].Queue(Pair.Key);Run(91);
        Require(A.Mana<A.Stats.Mana&&A.Cooldowns.Contains(Pair.Key)&&
            (Pair.Key=="mend"?A.HP>A.Stats.HP-25:Pair.Key=="ward"?A.Effects.FindRef("ward")>0:B.HP<B.Stats.HP),Pair.Value.EN);
    }
    // Test the HUD thresholds against the actual next action. Suppress
    // regeneration for the tick so a nearly sufficient input stays short.
    for(const FName Key:{FName("light"),FName("heavy"),FName("bash"),FName("dodge")})
    {
        Setup("sword",150);
        A.Talents.Remove("slip");
        const float Cost=YardEffort::Cost(A,Key);
        const float Expected=Key=="dodge"?25.f:Key=="bash"?18.f:Key=="heavy"?A.Stats.Cost*1.62f:A.Stats.Cost;
        A.Stamina=Expected-.01f;A.LastEffort=G.Clock;
        Require(Cost==Expected&&!YardEffort::Enough(A,Cost),Key.ToString()+TEXT(" below stamina cost"));
        G.Input[0].Queue(Key);G.Act(0,1.f/120.f);
        Require(Found("out")&&A.Action.Kind!=Key,Key.ToString()+TEXT(" unavailable"));
        A.Stamina=Expected;
        Require(YardEffort::Enough(A,Cost),Key.ToString()+TEXT(" at stamina cost"));
        G.Input[0].Queue(Key);G.Act(0,1.f/120.f);
        Require(A.Action.Kind==Key&&A.Stamina==0.f,Key.ToString()+TEXT(" spends exact cost"));
    }
    Setup("sword",150);
    A.Talents.AddUnique("slip");
    A.Stamina=17;A.LastEffort=G.Clock;
    Require(YardEffort::Cost(A,"dodge")==17.f,TEXT("learned dodge threshold"));
    G.Input[0].Queue("dodge");G.Act(0,1.f/120.f);
    Require(A.Action.Kind=="dodge"&&A.Stamina==0.f,TEXT("learned dodge at minimum"));
    Setup("sword",150);
    A.Stamina=3;A.LastEffort=G.Clock;G.Input[0].Block=true;
    G.Act(0,1.f/120.f);
    Require(!YardEffort::CanRaiseGuard(A)&&!A.Guarding,TEXT("cannot raise guard on three stamina"));
    A.Stamina=3.01f;G.Act(0,1.f/120.f);
    Require(YardEffort::CanRaiseGuard(A)&&A.Guarding,TEXT("can raise guard above three stamina"));
    for(const FName Key:{FName("red"),FName("blue"),FName("green"),FName("mend")})
    {
        Setup("sword",150);
        G.Input[0].Queue(Key);G.Act(0,1.f/120.f);
        Require(YardEffort::Full(A,Key)&&Found("out")&&A.Action.Kind=="idle",Key.ToString()+TEXT(" already full"));
    }
    for(const FName Kind:{FName("break"),FName("stagger")})
    {
        Setup("sword",150);
        A.HP-=45.f;A.LastHurt=G.Clock;
        const FName Key=Kind=="break"?"red":"mend";
        const float Mana=A.Mana;
        G.StartAction(0,Kind,.5f);
        G.Input[0].Queue(Key);
        for(int32 I=0;I<46;++I)G.Act(0,1.f/120.f);
        Require(YardEffort::Recovering(A)&&!YardEffort::Full(A,Key)&&G.Input[0].Press.IsNone()&&
            A.Mana==Mana&&A.Stock.FindRef("red")==3,Kind.ToString()+TEXT(" early heal expires without spending"));
        G.Input[0].Queue(Key);
        for(int32 I=0;I<17;++I)G.Act(0,1.f/120.f);
        Require(!YardEffort::Recovering(A)&&A.Action.Spell==Key&&A.Action.Kind==(Key=="red"?"drink":"cast"),
            Kind.ToString()+TEXT(" buffered heal starts on recovery"));
    }
    Setup("sword",290);G.Input[0].Queue("light");Run(45);
    Require(Found("miss")&&B.HP==B.Stats.HP,TEXT("out of reach"));
    Require(G.Record[0].Missed==1&&G.Record[0].Landed==0&&G.Record[0].Damage==0,TEXT("miss recorded"));
    Setup("sword",150);G.Input[1].Queue("light");Run(23);G.Input[0].Block=true;Run(14);
    Require(Found("parry")&&A.HP==A.Stats.HP&&A.CounterTime>0,TEXT("kite counter window"));
    Require(G.Record[0].Parried==1&&G.Record[1].Deflected==1&&G.Record[1].Damage==0,TEXT("credit defender"));
    Setup("sword",150);G.Input[1].Queue("light");G.Input[0].Block=true;Run(45);
    Require(Found("block")&&A.HP<A.Stats.HP&&A.Stamina<A.Stats.Stamina,TEXT("early guard chip"));
    Require(G.Record[0].Blocked==1&&FMath::IsNearlyEqual(A.Stats.HP-A.HP,G.Record[1].Damage,.001f),
        TEXT("guard record counts chip"));
    Setup("axe",150);G.Input[1].Queue("light");Run(20);G.Input[0].Queue("dodge");Run(20);
    Require(A.HP==A.Stats.HP&&Found("dodge"),TEXT("dodge"));
    Setup("sword",175);A.HP=A.Mana=A.Stamina=10;A.LastEffort=A.LastSpell=A.LastHurt=G.Clock;
    Run(29);Require(A.HP==10&&A.Mana==10&&A.Stamina==10,TEXT("recovery delays"));
    Run(341);Require(A.HP>10&&A.Mana>40&&A.Stamina>60,TEXT("recovery rates"));
    G.Input[0].Queue("red");Run(55);G.Input[0].Queue("blue");Run(55);
    Require(A.Stock["red"]==2&&A.Stock["blue"]==3&&A.HP>=58,TEXT("flask cooldown"));
    const float HeldHP=A.HP;
    G.OpenMenu("gear");G.Change("equip","longsword");G.CloseMenu();
    Require(A.Weapon()=="sword"&&A.HP==HeldHP&&G.Page=="pause",TEXT("pause snapshot"));
    const float ActiveTime=G.FightSeconds;
    G.Advance(.1f);
    Require(FMath::IsNearlyEqual(G.Record[0].Healing,48.f,.001f)&&G.FightSeconds==ActiveTime,
        TEXT("pause preserves recovery record and clock"));
    G.Fight();Require(A.Weapon()=="longsword"&&A.Shield().IsNone(),TEXT("next duel"));
    Require(!G.Record[0].Landed&&G.Record[0].Healing==0&&G.FightSeconds==0,TEXT("fresh bout record"));
    Setup("sword",150);B.HP=1;G.Input[0].Queue("light");Run(66);
    Require(G.Phase=="finish"&&B.Action.Progress>0,TEXT("fall"));
    Run(80);Require(G.Page=="result"&&P.Coins==Default.Coins+15,TEXT("settlement"));
    Require(G.Record[0].Landed==1&&G.Record[0].Damage>=1.f&&G.Record[0].Damage<3.f&&G.FightSeconds<1.f,
        TEXT("exclude excess damage and settlement time"));
    G.Advance(.1f);Require(P.Coins==Default.Coins+15,TEXT("single payment"));
    {
        // At the purse limit the result must show the amount actually
        // credited. The cap on records must agree with the save reader.
        FYard Cap;Cap.Init();Cap.SaveEnabled=false;
        Cap.Profile.Coins=99996;Cap.Wins=1000000;Cap.Winner=0;
        Cap.Settle();
        Require(Cap.WonCoins==3&&Cap.Profile.Coins==99999&&Cap.Wins==1000000,TEXT("purse and record ceilings"));
    }
    {
        // React to Leon's visible wind-up rather than granting drill credit.
        FYard Lesson;Lesson.Init();Lesson.SaveEnabled=Lesson.Sound=false;
        Lesson.Profile.Mode="drill";Lesson.SetSite(1);Lesson.Fight();
        const int32 Before=Lesson.Profile.Coins;
        for(int32 Frame=0;Frame<30*45&&Lesson.Page=="arena";++Frame)
        {
            const auto& Swing=Lesson.Fighters[1].Action;
            const float Until=Swing.Contact-Swing.Elapsed;
            Lesson.Input[0].Block=!Swing.Fired&&Until>0&&Until<.112f;
            Lesson.Advance(1.f/30.f);
        }
        Require(Lesson.Page=="result"&&Lesson.Winner==0&&Lesson.Passes==5&&Lesson.Wins==0&&
                Lesson.Profile.Coins==Before,TEXT("five live parries without duel credit"));
        Require(Lesson.Record[0].Parried==5&&Lesson.Record[1].Deflected==5,TEXT("record the full drill"));
    }
    if(!ProfileFile.IsEmpty())
    {
        G.ProfileFile=ProfileFile;G.SaveEnabled=true;
        G.Trial(P,"buy","ridge");G.Trial(P,"equip","ridge");G.Trial(P,"learn","step");
        G.Trial(P,"spell","storm",NAME_None,2);G.SetSite(1);G.Save();
        FYard R;R.Init();R.ProfileFile=ProfileFile;R.Load();
        Require(R.Profile.Gear.FindRef("head")=="ridge"&&R.Profile.Coins==P.Coins&&R.Site==1&&
            R.Profile.Talents==P.Talents&&R.Profile.Spells==P.Spells&&R.Wins==G.Wins,TEXT("profile round trip"));
        // Use separate review files. A damaged primary may borrow the
        // backup, but the session must never write over either one.
        R.ProfileFile=ProfileFile+TEXT(".recovery");
        R.Save();R.Save();
        auto Preserve=[&](const FString& Invalid,bool ReadBackup)
        {
            if(!FFileHelper::SaveStringToFile(Invalid,*R.ProfileFile))return false;
            FYard Copy;Copy.Init();Copy.ProfileFile=R.ProfileFile;Copy.Load();
            const bool CorrectGear=Copy.Profile.Gear.FindRef("head")=="ridge";
            Copy.Save();
            FString Original;
            return CorrectGear==ReadBackup&&!Copy.SaveEnabled&&
                FFileHelper::LoadFileToString(Original,*Copy.ProfileFile)&&Original==Invalid;
        };
        Require(Preserve(TEXT("{"),true),TEXT("read-only backup"));
        Require(Preserve(TEXT("{\"version\":2}"),false),TEXT("preserve newer profile"));
        G.SaveEnabled=false;
    }
    int32 Duels=0,Finished=0,Victories=0;
    for(auto D:G.Difficulties)
    for(auto Player:G.Builds)
    for(auto Opponent:G.Builds)
    {
        P=Default;P.Rounds=1;P.Difficulty=D.Key;P.Trainer=Opponent.Key;
        G.Trial(P,"build",Player.Key);
        G.SetSite(Duels%2);G.Fight();++Duels;
        for(int32 F=0;F<30*70&&G.Page=="arena";++F)
        {
            auto& Move=G.Input[0];
            const bool ReadyToHit=A.Action.Kind=="idle"||A.Action.Kind=="move";
            Move.Ahead=G.Range>A.Stats.Reach-20?1.f:0.f;
            if(ReadyToHit&&G.Range<A.Stats.Reach+12&&A.Stamina>=A.Stats.Cost)Move.Queue("light");
            G.Advance(1.f/30.f);
        }
        for(auto& R:G.Fighters)Require(!R.Feet.ContainsNaN()&&R.Stamina>=0&&R.Mana>=0&&R.HP>=0&&
            R.HP<=R.Stats.HP&&FVector::Dist2D(G.Centre,R.Feet)<=G.Radius+.01,TEXT("duel bounds"));
        Finished+=G.Page=="result";Victories+=G.Winner==0;
        Report+=FString::Printf(TEXT("duel %s %s %s %.2f winner=%d\n"),*D.Key.ToString(),*Player.Key.ToString(),
            *Opponent.Key.ToString(),G.Clock,G.Winner);
    }
    Require(Finished>=Duels*9/10&&Victories>0&&Victories<Finished,TEXT("AI progress"));
    Report+=FString::Printf(TEXT("checks=%d duels=%d finished=%d attackerWins=%d\n"),Count,Duels,Finished,Victories);
    return Pass;
}

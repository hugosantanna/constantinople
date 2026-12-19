#include "ChapterRun.h"

// Call from the isolated -YardFilm=Check suite. No player controller,
// saved profile, persistent chapter, rendering, audio or world is needed.
bool FChapterRun::VerifyCombat(FString& Report)
{
    bool Pass=true;
    auto Require=[&](bool OK,const TCHAR* Text)
    {
        if(!OK)
        {
            Report+=FString::Printf(TEXT("FAILED chapter combat %s\n"),Text);
            Pass=false;
        }
    };
    FChapterRun Run;
    FYard G;
    G.SaveEnabled=G.Sound=false;
    G.TestOnly=G.ChapterCombat=true;
    G.Init();
    G.Centre=Run.Centre;G.Radius=432.f;
    const int32 Coins=G.Profile.Coins;
    auto Isolated=[&]()
    {
        return G.Wins==0&&G.Losses==0&&G.WonCoins==0&&G.Profile.Coins==Coins&&
            G.Seals.IsEmpty()&&!G.Profile.Owned.Contains("fare")&&!G.Crossed;
    };
    constexpr float Dt=1.f/30.f;
    auto& A=G.Fighters[0];
    auto& B=G.Fighters[1];
    auto Tick=[&]()
    {
        Run.Beat+=Dt;
        Run.AdvanceCombat(G,Dt);
    };

    // A defeat must settle exactly once and leave the same battle retryable.
    Run.State.Step=4;Run.Under=true;
    Run.Battle(G,true);
    A.HP=0.f;
    for(int32 Frame=0;Frame<180&&G.Page=="arena";++Frame)Tick();
    Require(G.Page=="result"&&G.Winner==1&&Run.State.Step==4&&Isolated(),TEXT("loss isolation"));
    Run.Battle(G,true);
    Require(Run.Kills==0&&A.HP==A.Stats.HP&&B.HP==B.Stats.HP,TEXT("retry from fresh aisle"));
    G.Impact(1,"heavy",NAME_None,1.f);
    Require(A.HP<A.Stats.HP&&A.Effects.FindRef("chill")==0.f,TEXT("the risen have no Ferryman hook"));
    Run.Kills=1;
    A.HP=81.f;A.Mana=13.f;A.Stock.Add("red",1);A.Cooldowns.Add("flask",2.f);
    Run.Battle(G,false);
    Require(A.Mana==13.f&&A.Stock.FindRef("red")==1&&A.Cooldowns.FindRef("flask")==2.f&&
        FMath::IsNearlyEqual(A.HP,81.f+.08f*A.Stats.HP,.01f),TEXT("spent resources carry between enemies"));

    // Keep the real Keeper's second phase and silence, even in chapter mode.
    Run.State.Step=6;
    Run.Battle(G,true);
    B.HP=B.Stats.HP*.49f;
    for(int32 Frame=0;Frame<60&&B.AwakenedAt<0.f;++Frame)Tick();
    G.Impact(1,"heavy",NAME_None,1.f);
    Require(B.AwakenedAt>=0.f&&A.Effects.FindRef("hush")>0.f,TEXT("Keeper awakens and silences"));

    // The same forward-and-light script as YardHuntTest. Verify progression
    // on Apprentice. Report Veteran outcomes without requiring a win.
    for(const FName Build:{FName("duelist"),FName("warden"),FName("scout")})
    {
        const bool Required=Build=="duelist";
        if(!G.Trial(G.Profile,"build",Build))return false;
        G.Profile.Difficulty=Required?"easy":"regular";
        for(int32 At:{2,4,6})
        {
            Run.State.Step=At;Run.Under=At>=3;
            Run.Battle(G,true);
            const bool Keeper=At==6;
            const int32 Expected=Keeper?1:At==4?5:2;
            if(Run.Total!=Expected)
            {
                Require(false,TEXT("unexpected encounter count"));
                return false;
            }
            for(int32 Index=0;Index<Expected;++Index)
            {
                bool Valid=G.Page=="arena"&&G.Phase=="ready"&&!G.Crossing()&&G.ContestLength()==1&&
                    (Keeper?(B.Creature=="keeper"&&B.ChapterSkin.IsNone()):!B.ChapterSkin.IsNone());
                for(int32 Frame=0;Frame<30*60&&G.Page=="arena";++Frame)
                {
                    if(G.Phase=="fight")
                    {
                        auto& Input=G.Input[0];
                        Input.Ahead=G.Range>A.Stats.Reach-20.f?1.f:0.f;
                        if((A.Action.Kind=="idle"||A.Action.Kind=="move")&&
                            G.Range<A.Stats.Reach+12.f&&A.Stamina>=A.Stats.Cost)Input.Queue("light");
                    }
                    Tick();
                    for(const auto& F:G.Fighters)
                        Valid&=!F.Feet.ContainsNaN()&&F.HP>=0.f&&F.HP<=F.Stats.HP&&F.Mana>=0.f&&F.Stamina>=0.f&&
                            FVector::Dist2D(F.Feet,G.Centre)<=G.Radius+.01;
                    if(!Keeper)Valid&=B.Action.Kind!="cast";
                }
                Report+=FString::Printf(TEXT("chapter %s step=%d enemy=%d seconds=%.2f winner=%d hp=%.1f actions=%d\n"),
                    *Build.ToString(),At,Index+1,G.FightSeconds,G.Winner,A.HP,G.AICycle);
                Require(Valid&&G.Page=="result"&&(G.Winner==0||G.Winner==1)&&Isolated(),TEXT("bounded chapter bout"));
                if(Keeper)Require(G.AICycle>0,TEXT("Keeper chooses actions"));
                if(Required)Require(G.Winner==0,TEXT("Apprentice progression"));
                if(G.Winner!=0)break;
                ++Run.Kills;
                if(Run.Kills==Expected)break;
                const float Mana=A.Mana;
                const int32 Bottles=A.Stock.FindRef("red");
                const float Health=FMath::Min(A.Stats.HP,A.HP+.08f*A.Stats.HP);
                Run.Battle(G,false);
                Require(A.Mana==Mana&&A.Stock.FindRef("red")==Bottles&&
                    FMath::IsNearlyEqual(A.HP,Health,.01f),TEXT("carry through the aisle"));
            }
        }
    }
    return Pass;
}

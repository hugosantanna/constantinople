#include "DistrictMode.h"
#include "Yard.h"
#include "YardMenu.h"
#include "YardAudio.h"
#include "Acoustics.h"
#include "UnrealClient.h"
#include "CoreGlobals.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
#include "Misc/CommandLine.h"

namespace RegiaYardFilm
{
static void SetDuel(FYard& G,FName Shot,int32 Segment)
{
    const bool Gear=Shot=="TestGear";
    G.Trial(G.Profile,"build",Shot=="Bow"?"scout":Shot=="Spell"?"sage":Shot=="Result"?"breaker":"warden");
    G.Profile.Rounds=1;
    G.Profile.Trainer=Shot=="Bow"?"lancer":Shot=="Spell"?"duelist":Shot=="Result"?"scout":"breaker";
    if(Gear)
    {
        const FName Weapons[]={"sword","axe","longsword","mace","staff","spear","bow","longbow","crossbow","emberblade","froststaff"};
        G.Trial(G.Profile,"equip",Weapons[Segment%11]);
        if(Segment==1)G.Trial(G.Profile,"equip","roundshield");
        if(Segment==3)G.Trial(G.Profile,"equip","buckler");
    }
    if(Shot=="Bow")G.Trial(G.Profile,"equip","longbow");
    G.SetSite(Shot=="Spell"?1:0);
    G.Fight();
    G.Phase="fight";G.Countdown=0;
    auto& A=G.Fighters[0];auto& B=G.Fighters[1];
    const float Gap=G.Items[A.Weapon()].Family=="bow"?718.f:Shot=="Spell"?469.f:Shot=="Guard"?190.f:A.Stats.Reach-8.f;
    G.Range=Gap;
    const FVector Offset=A.Facing()*(Gap*.5f);
    A.Feet=G.Centre-Offset;B.Feet=G.Centre+Offset;
    G.UpdateCamera(0,16.f/9.f);
}

static void Play(FYard& G,FName Shot,int32 Frame)
{
    if(Frame==-120)SetDuel(G,Shot,0);
    if(Frame<0&&Shot!="Result")return;
    auto& A=G.Input[0];auto& B=G.Input[1];
    if(Shot=="TestGear")
    {
        int32 F=Frame%60;
        if(F==0&&Frame>0)SetDuel(G,Shot,Frame/60);
        if(F==7)A.Queue("light");
        A.Hold=F>=7&&F<37;
    }
    if(Shot=="Guard")
    {
        if(Frame==3||Frame==100)B.Queue("heavy");
        if(Frame==165)B.Queue("light");
        A.Block=(Frame>=28&&Frame<=34)||(Frame>=112&&Frame<133);
        if(Frame==35||Frame==136)A.Queue("heavy");
        if(Frame==73||Frame==189)A.Queue("light");
        A.Ahead=G.Range>150&&Frame>33?.75f:0.f;
        A.Right=Frame>=61&&Frame<109?.39f:0.f;
    }
    if(Shot=="Bow")
    {
        if(Frame==4||Frame==85)A.Queue("light");
        A.Hold=(Frame>=4&&Frame<43)||(Frame>=85&&Frame<116);
        B.Ahead=G.Range>200?.38f:0.f;
        if(Frame==59){A.Right=1;A.Queue("dodge");}
        if(Frame==61)A.Right=0;
        if(Frame==145)A.Queue("frost");
        if(Frame==160)B.Queue("heavy");
    }
    if(Shot=="Spell")
    {
        if(Frame==3)A.Queue("ward");
        if(Frame==9||Frame==146)B.Queue("flame");
        if(Frame==33||Frame==169)A.Queue("frost");
        if(Frame==76)A.Queue("storm");
        if(Frame==127)B.Queue("ward");
        if(Frame==194)A.Queue("blue");
        if(Frame==218)A.Queue("light");
        B.Ahead=G.Range>153&&Frame>121?.69f:0.f;
        A.Right=Frame>62&&Frame<82?.51f:0.f;
    }
    if(Shot=="Result")
    {
        if(Frame==-116||Frame==-61||Frame==-5)A.Queue("heavy");
        if(Frame==37)A.Queue("light");
        A.Ahead=G.Range>152?.6f:0.f;
    }
    G.Advance(1.f/30.f,Shot=="TestAI");
}
}

bool ADistrictMode::RecordYard(AVisitor* V,APlayerController* PC,float Dt)
{
    const FString Take=FPaths::GetCleanFilename(FilmFolder);
    auto Write=[&](const TCHAR* Name,const FString& Content)
    {
        return FFileHelper::SaveStringToFile(Content,*(FilmFolder/Name),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    };
    if(FilmShot=="Check")
    {
        FYard Review;
        Review.ProfileFile=FilmFolder/TEXT("Trial.json");
        const bool OK=Review.Verify(FilmNotes);
        FilmNotes+=FString::Printf(TEXT("success=%d\n"),int32(OK));
        Write(TEXT("result.txt"),FilmNotes);
        UE_LOG(LogTemp,Display,TEXT("REGIA yard evaluation success=%d"),int32(OK));
        RequestEngineExit(TEXT("Bronze Yard checks complete"));
        return true;
    }
    if(FilmFrame>=FilmLength)
    {
        if(FScreenshotRequest::IsScreenshotRequested())return true;
        Acoustics->Close(FilmFolder);
        Write(TEXT("stamps.tsv"),FString::Printf(TEXT("%s\t120\t%d\n"),*Take,FilmLength));
        Write(TEXT("result.txt"),FilmNotes+Acoustics->Report()+TEXT("complete=1\n"));
        UE_LOG(LogTemp,Display,TEXT("REGIA filmed %s frames=%d step=%d"),*Take,FilmLength,FilmStep);
        RequestEngineExit(TEXT("Yard film complete"));
        return true;
    }
    const bool MenuTake=FilmShot=="Arm"||FilmShot=="Talent"||FilmShot=="Train"||FilmShot=="Magic"||FilmShot=="TestMenu";
    const bool Duel=FilmShot=="Guard"||FilmShot=="Bow"||FilmShot=="Spell"||FilmShot=="Result"||
        FilmShot=="TestGear"||FilmShot=="TestAI";
    if(FilmFrame==-120)
    {
        FApp::SetUseFixedTimeStep(true);FApp::SetFixedDeltaTime(1./30.);
        if(MenuTake||Duel)
        {
            Yard=MakeShared<FYard>();Yard->Playback=true;
            Yard->Start(this,V,PC);
            Yard->Portuguese=FParse::Param(FCommandLine::Get(),TEXT("YardPT"));
            Yard->Cinematic=FParse::Param(FCommandLine::Get(),TEXT("YardClean"));
            SetLight(FParse::Param(FCommandLine::Get(),TEXT("YardNight")));
        }
    }
    if(Yard)
    {
        auto& G=*Yard;
        if(FilmShot=="TestMenu")
        {
            const FName Tabs[]={"Arm","Talent","Magic","Train"};
            G.Menu->StageShot(G,Tabs[(FMath::Max(0,FilmFrame)/150)%4],FilmFrame%150);
        }
        else if(MenuTake)G.Menu->StageShot(G,FilmShot,FilmFrame);
        else RegiaYardFilm::Play(G,FilmShot,FilmFrame);
        G.Tick(this,V,PC,1.f/30.f);
        if(G.Audio)G.Audio->Capture(FilmFrame,FilmLength,FilmFolder);
        if(FilmFrame>=0)
        {
            auto& A=G.Fighters[0];auto& B=G.Fighters[1];
            FilmNotes+=FString::Printf(TEXT("%d %s %s %s %.3f %.1f %s %s %.3f %.1f %.1f %s\n"),
                FilmFrame,*G.Page.ToString(),*A.Weapon().ToString(),*A.Action.Kind.ToString(),A.Action.Progress,A.HP,
                *B.Weapon().ToString(),*B.Action.Kind.ToString(),B.Action.Progress,B.HP,G.Range,*G.Phase.ToString());
        }
    }
    else YardFilm(FilmShot,FilmFrame,V,PC);
    if(FilmFrame>=0&&FilmFrame%FilmStep==0&&!GUsingNullRHI)
    {
        const FString Path=FilmFolder/FString::Printf(TEXT("%s_%05d.png"),*Take,FilmFrame);
        FScreenshotRequest::RequestScreenshot(Path,false,false,false);
    }
    ++FilmFrame;
    return true;
}

#include "DistrictMode.h"
#include "StreetTalk.h"
#include "Passers.h"
#include "Yard.h"
#include "Delve.h"
#include "DelveDoor.h"
#include "CryptResident.h"
#include "YardHunt.h"
#include "YardArms.h"
#include "YardJournal.h"
#include "YardStudio.h"
#include "YardModels.h"
#include "ProceduralMeshComponent.h"
#include "YardMenu.h"
#include "YardAudio.h"
#include "YardShowcase.h"
#include "FolioTurntable.h"
#include "InterfaceStyle.h"
#include "ArrivalVoyage.h"
#include "ChapterRun.h"
#include "CampaignProof.h"
#include "InterfaceWalk.h"
#include "LoadoutWalk.h"
#include "ArchiveWalk.h"
#include "ShowroomWalk.h"
#include "PauseMenu.h"
#include "UpperLykos.h"
#include "ValleyHomes.h"
#include "CryptEvidence.h"
#include "ArrivalSound.h"
#include "Acoustics.h"
#include "UnrealClient.h"
#include "Engine/World.h"
#include "CollisionQueryParams.h"
#include "CoreGlobals.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
#include "Misc/CommandLine.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"

namespace RegiaYardFilm
{
// A change to the shared square can leave a duellist below the paving or
// put a new column in the shoulder camera. Test the actual imported level.
static bool Courts(UWorld& World,AVisitor* Visitor,FString& Report)
{
    FYard Game;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(YardPaving),false,Visitor);
    const FCollisionObjectQueryParams Static(ECC_WorldStatic);
    bool Clear=true;
    for(int32 Site=0;Site<2;++Site)
    {
        Game.SetSite(Site);
        int32 Samples=0,Obstructions=0;
        double Worst=0.;
        FVector First=FVector::ZeroVector;
        for(int32 Ring=0;Ring<=16;++Ring)
        {
            const int32 Count=Ring?8*Ring:1;
            for(int32 I=0;I<Count;++I)
            {
                const double Angle=2.*UE_DOUBLE_PI*I/Count;
                const FVector Radial(FMath::Cos(Angle),FMath::Sin(Angle),0.);
                const FVector Foot=Game.Centre+Radial*(Game.Radius*Ring/16.);
                const FVector Chest=Foot+FVector(0,0,128.);
                FHitResult Hit;
                bool Ok=World.LineTraceSingleByObjectType(Hit,Chest,Foot-FVector(0,0,28.),Static,Query);
                if(Ok)
                {
                    Worst=FMath::Max(Worst,FMath::Abs(Hit.ImpactPoint.Z-Foot.Z));
                    Ok=FMath::Abs(Hit.ImpactPoint.Z-Foot.Z)<1.5&&Hit.ImpactNormal.Z>.97;
                }
                if(Ok&&Ring==16)
                {
                    for(double Shoulder:{-1.,1.})
                    {
                        const FVector Eye=Chest+Radial*314.+FVector(-Radial.Y,Radial.X,0.)*(184.*Shoulder)+FVector(0,0,46.);
                        if(World.LineTraceSingleByObjectType(Hit,Chest,Eye,Static,Query))Ok=false;
                    }
                }
                if(!Ok&&++Obstructions==1)First=Foot;
                ++Samples;
            }
        }
        Report+=FString::Printf(TEXT("court %d paving=%d camera=256 deltaCm=%.3f blocked=%d\n"),
            Site,Samples,Worst,Obstructions);
        if(Obstructions)
        {
            Clear=false;
            Report+=FString::Printf(TEXT("FAILED court %d near %s\n"),Site,*First.ToString());
        }
    }
    return Clear;
}

static void SetDuel(FYard& G,FName Shot,int32 Segment)
{
    if(const auto* Q=YardHunt::Find(Shot))
    {
        G.Trial(G.Profile,"build","warden");
        G.Profile.Mode="hunt";G.Profile.Quarry=Q->Id;G.Profile.Rounds=1;
        G.Profile.Difficulty="regular";
        G.SetSite(Q->Id=="sentinel"||Q->Id=="basilisk"||Q->Id=="hound"||Q->Id=="keeper"?1:0);
        G.Fight();
        G.Phase="fight";G.Countdown=0;G.NextStrike=.35f;
        return;
    }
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
    if(Shot=="Duel")return; // Keep both the ordinary spawn and countdown.
    G.Phase="fight";G.Countdown=0;
    auto& A=G.Fighters[0];auto& B=G.Fighters[1];
    const float Gap=G.Items[A.Weapon()].Family=="bow"?718.f:Shot=="Spell"?469.f:
        Shot=="TestAI"?311.f:Shot=="Guard"?190.f:A.Stats.Reach-8.f;
    G.Range=Gap;
    const FVector Offset=A.Facing()*(Gap*.5f);
    A.Feet=G.Centre-Offset;B.Feet=G.Centre+Offset;
    G.UpdateCamera(0,16.f/9.f);
}

// Only drive the visitor. Do not inject Leon's attacks, damage or result.
// Use the visible wind-up and our own resources to time a shield response.
static void Spar(FYard& G)
{
    auto& Move=G.Input[0];
    const auto& Self=G.Fighters[0];
    const auto& Other=G.Fighters[1];
    Move=FYardIntent{};
    if(G.Phase=="fight")
    {
        const float T=G.FightSeconds;
        Move.Ahead=G.Range>148.f?.86f:G.Range<116.f?-.42f:0.f;
        Move.Right=FMath::Sin(T*1.37f)*.42f;
        const FName Act=Self.Action.Kind;
        const bool Ready=Act=="idle"||Act=="move"||Act=="block";
        const auto& Swing=Other.Action;
        if(Ready)
        {
            const bool Windup=(Swing.Kind=="heavy"||Swing.Kind=="light")&&!Swing.Fired;
            if(Windup&&G.Range<214.f&&Swing.Progress>.275f&&Self.Stamina>=9.f)
                Move.Block=true;
            else if(G.Range<133.f&&Other.Guarding&&Self.Stamina>27.f)
                Move.Queue("bash");
            else if(G.Range<175.f&&Swing.Kind=="stagger"&&Self.Stamina>Self.Stats.Cost*1.62f)
                Move.Queue("heavy");
            else if(G.Range<161.f&&Self.Stamina>Self.Stats.Cost&&(!Windup||T<2.f))
                Move.Queue("light");
            else if(G.Range>175.f&&T>2.f&&Self.Mana>=G.Spells.FindChecked("spark").Cost&&
                    Self.Spells.Contains(FName("spark"))&&Self.Cooldowns.FindRef("spark")<=0)
                Move.Queue("spark");
        }
    }
    G.Advance(1.f/30.f,true);
}

// Measure the same 12-second bout as the film before rendering. This is
// timing evidence, never a way to decide the boss health or force a kill.
static void GuardianRehearsal(FString& Report)
{
    for(FName Id:{FName("keeper"),FName("lion")})
    {
        FYard Run;
        Run.TestOnly=true;Run.Sound=Run.SaveEnabled=false;Run.Init();
        SetDuel(Run,Id,0);
        int32 Wake=-1,Down=-1;
        for(int32 Frame=0;Frame<360;++Frame)
        {
            Spar(Run);
            if(Wake<0&&Run.Fighters[1].AwakenedAt>=0.f)Wake=Frame;
            if(Down<0&&Run.Phase=="finish")Down=Frame;
        }
        Report+=FString::Printf(TEXT("guardian %s awake=%d finish=%d hits=%d/%d hp=%.1f/%.1f\n"),
            *Id.ToString(),Wake,Down,Run.Record[0].Landed,Run.Record[1].Landed,
            Run.Fighters[0].HP,Run.Fighters[1].HP);
    }
}

// Determine only the sample budget. Play the match afresh for the camera.
// Audio needs the exact frame count before it allocates its stereo buffer.
static int32 DuelLength(FString& Report)
{
    FYard Run;
    Run.TestOnly=true;Run.Sound=Run.SaveEnabled=false;Run.Init();
    SetDuel(Run,"Duel",0);
    int32 Count=0;
    while(Count<2100&&Run.Page=="arena"){Spar(Run);++Count;}
    const bool Ended=Run.Page=="result"&&Run.Winner>=0&&Run.Record[0].Landed+Run.Record[1].Landed>0;
    Report+=FString::Printf(TEXT("%s rehearsal frames=%d hits=%d/%d parries=%d/%d\n"),
        Ended?TEXT("PASS"):TEXT("FAILED"),Count,Run.Record[0].Landed,Run.Record[1].Landed,
        Run.Record[0].Parried,Run.Record[1].Parried);
    return Ended?Count+68:0;
}

static void Play(FYard& G,FName Shot,int32 Frame)
{
    if(Frame==-120)SetDuel(G,Shot,0);
    if(Frame<0&&Shot!="Result")return;
    if(Shot=="Duel"||YardHunt::Find(Shot)){Spar(G);return;}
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
    if(Shot=="TestAI")
    {
        // Drive just the near fighter. Leon keeps the native perception,
        // decision clock, stamina constraints and action selection.
        A.Ahead=G.Range>159.f?.85f:0.f;
        A.Right=(Frame>=33&&Frame<65)?.7f:0.f;
        A.Block=Frame>=80&&Frame<106;
        if(Frame==14||Frame==108||Frame==173)A.Queue("light");
        if(Frame==43)A.Queue("dodge");
        if(Frame==62||Frame==137)A.Queue("heavy");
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
        const bool Tests=Review.Verify(FilmNotes);
        const bool Timed=RegiaYardFilm::DuelLength(FilmNotes)>0;
        RegiaYardFilm::GuardianRehearsal(FilmNotes);
        const bool Beasts=YardHunt::Verify(FilmNotes,FilmFolder/TEXT("Trophy.json"));
        const bool Passage=FArrivalVoyage::Verify(FilmNotes)&&FArrivalSound::Verify(FilmNotes);
        const bool ChapterBook=FChapterState::Verify(FilmNotes,FilmFolder);
        const bool Story=FChapterRun::VerifyCombat(FilmNotes);
        const bool Valley=FUpperLykos::Verify(FilmNotes)&&FValleyHomes::Verify(FilmNotes);
        const bool Church=FCryptEvidence::Verify(FilmNotes)&&FCryptSound::Verify(FilmNotes);
        const bool Controls=FRegiaPause::Verify(FilmNotes)&&FStreetTalk::Verify(FilmNotes);
        const bool OK=RegiaYardFilm::Courts(*GetWorld(),V,FilmNotes)&&Tests&&Timed&&Beasts&&Passage&&ChapterBook&&Story&&Valley&&Church&&Controls;
        FilmNotes+=FString::Printf(TEXT("success=%d\n"),int32(OK));
        Write(TEXT("result.txt"),FilmNotes);
        UE_LOG(LogTemp,Display,TEXT("REGIA yard evaluation success=%d"),int32(OK));
        RequestEngineExit(TEXT("Bronze Yard checks complete"));
        return true;
    }
    const bool Campaign=FilmShot=="TestCampaign";
    if((Campaign||(FilmShot=="TestSteps"&&FilmFrame==1))&&FilmNotes.Contains(TEXT("FAILED")))
    {
        if(FScreenshotRequest::IsScreenshotRequested())return true;
        Write(TEXT("result.txt"),FilmNotes+TEXT("complete=0\n"));
        RequestEngineExit(TEXT("Live control rehearsal failed"));
        return true;
    }
    if(FilmFrame>=FilmLength)
    {
        if(FScreenshotRequest::IsScreenshotRequested())return true;
        Acoustics->Close(FilmFolder);
        Write(TEXT("stamps.tsv"),FString::Printf(TEXT("%s\t120\t%d\n"),*Take,FilmLength));
        if(Yard&&Yard->Vault)Yard->Vault->AppendRehearsal(FilmNotes);
        Write(TEXT("result.txt"),FilmNotes+Acoustics->Report()+TEXT("complete=1\n"));
        UE_LOG(LogTemp,Display,TEXT("REGIA filmed %s frames=%d step=%d"),*Take,FilmLength,FilmStep);
        RequestEngineExit(TEXT("Yard film complete"));
        return true;
    }
    const bool MenuTake=FilmShot=="Arm"||FilmShot=="Talent"||FilmShot=="Train"||FilmShot=="Magic"||
        FilmShot=="TestMenu"||FilmShot=="Fitting"||FilmShot=="Fare";
    const bool Duel=FilmShot=="Guard"||FilmShot=="Bow"||FilmShot=="Spell"||FilmShot=="Result"||
        FilmShot=="TestGear"||FilmShot=="TestAI"||FilmShot=="Duel"||YardHunt::Find(FilmShot);
    const bool VaultTake=FilmShot=="TestVault"||FilmShot=="Vault"||FilmShot=="VaultPack"||FilmShot=="VaultSolo";
    if(FilmFrame==-120)
    {
        FApp::SetUseFixedTimeStep(true);FApp::SetFixedDeltaTime(1./30.);
        if(FilmShot=="Duel")FilmLength=FMath::Max(1,RegiaYardFilm::DuelLength(FilmNotes));
        if(MenuTake||Duel||VaultTake||FilmShot=="TestModels"||FilmShot=="Pose"||FilmShot=="Study"||FilmShot=="Collection"||FilmShot=="TestShowroom")
        {
            Yard=MakeShared<FYard>();Yard->Playback=true;
            Yard->Start(this,V,PC);
            // This fixture stages the completed collection in the isolated film
            // profile. The actual route to the seal is tested in YardHuntTest.
            if(FilmShot=="Fare"&&!Yard->SaveEnabled)
            {
                for(const auto& Q:YardHunt::All())if(!YardHunt::Guardian(Q.Id))Yard->Seals.AddUnique(Q.Id);
                if(YardHunt::Completed(Yard->Seals))Yard->Profile.Owned.AddUnique("fare");
            }
            Yard->Portuguese=FParse::Param(FCommandLine::Get(),TEXT("YardPT"));
            Yard->Cinematic=FParse::Param(FCommandLine::Get(),TEXT("YardClean"));
            if(VaultTake)
            {
                FString WeaponChoice;
                FParse::Value(FCommandLine::Get(),TEXT("VaultWeapon="),WeaponChoice);
                const bool Solo=FilmShot=="VaultSolo",Pack=FilmShot=="VaultPack";
                const FName Selected=FilmShot=="TestVault"?FName("sword"):!WeaponChoice.IsEmpty()?FName(*WeaponChoice):
                    Solo?FName("bow"):Pack?FName("froststaff"):FName("longsword");
                Yard->Vault=MakeShared<FDelve>(*Yard);
                // Start through the same camera preset as the playable
                // shortcut. Later wheel and pitch inputs stay live.
                const bool StartNear=FilmShot!="TestVault"&&FParse::Param(FCommandLine::Get(),TEXT("VaultCloseView"));
                Yard->Vault->Begin(Solo?EDelveMode::Solo:Pack?EDelveMode::Pack:EDelveMode::Passage,Selected,StartNear);
                if(StartNear)FilmNotes+=FString::Printf(TEXT("vaultStartCamera yaw=%.1f zoom=%.3f\n"),
                    Yard->View.Yaw,Yard->Vault->Read().Zoom);
            }
            FString Angle;
            if(Duel&&FParse::Value(FCommandLine::Get(),TEXT("YardView="),Angle)&&
                (Angle==TEXT("Ringside")||Angle==TEXT("Contact")))
            {
                Yard->FilmView=FName(*Angle);
                FilmNotes+=TEXT("camera=")+Angle+TEXT("\n");
            }
            SetLight(FParse::Param(FCommandLine::Get(),TEXT("YardNight")));
        }
    }
    // Feed the same player controller used by the walk. Keep all input
    // local to this offscreen world, including the return to city controls.
    const bool ArrivalTake=FilmShot=="Landfall"||FilmShot=="TestArrival"||FilmShot=="TestReturning";
    const bool StoryTake=FilmShot=="TestChapter"||FilmShot=="TheBell"||FilmShot=="Valley";
    const bool PauseTake=FilmShot=="TestPause"||FilmShot=="TestWarnings";
    const bool Visit=Campaign||StoryTake||ArrivalTake||FilmShot=="TestVaultDoor"||FCryptResident::Film(FilmShot)||FilmShot=="TestInterface"||FilmShot=="TestLoadout"||FilmShot=="TestSteps"||FilmShot=="TestArchive"||
        PauseTake||FilmShot=="TestCollection"||FilmShot=="TestVisit"||FilmShot=="TestBench"||FilmShot=="TestPad"||
        FilmShot=="TestGalata"||FilmShot=="TestHunt";
    if(VaultTake&&Yard&&Yard->Vault)
    {
        Yard->Vault->Rehearse(*PC,FilmShot,FilmFrame,FilmLength,FilmNotes);
        if(Yard->Audio)Yard->Audio->Capture(FilmFrame,FilmLength,FilmFolder);
    }
    else if(FilmShot=="TestModels"&&Yard&&Yard->Models)
        Yard->Models->Record(*Yard,*PC,FilmFrame,FilmNotes);
    else if(FilmShot=="Pose"&&Yard&&Yard->Models)
    {
        // Open the same address as the player launcher after the map's
        // residents have joined the catalogue. Leave time for exposure.
        auto& Desk=*Yard->Models;
        if(FilmFrame==-100)
        {
            FString Address;
            if(!FParse::Value(FCommandLine::Get(),TEXT("RegiaPose="),Address)||!Desk.OpenPose(Address))
                FilmNotes+=TEXT("FAILED unknown model pose\n");
        }
        if(FilmFrame==0)
        {
            const bool Ready=Desk.Ready&&Desk.Posed==Desk.Frame&&!Desk.Playing&&
                !Yard->SaveEnabled&&Yard->ProfileFile.IsEmpty()&&Yard->Arms.IsValid();
            FilmNotes+=FString::Printf(TEXT("%s pose %s rig=%s last=%d\n"),
                Ready?TEXT("PASS"):TEXT("FAILED"),*Desk.Code(),*Desk.Mesh,Desk.Last());
            if(Ready&&Desk.Held()=="longsword")Yard->Arms->CheckLongsword(Desk.Side,FilmNotes);
        }
        if(FilmFrame>0)Desk.Seek(Desk.Frame+1);
    }
    else if(FilmShot=="Collection"&&Yard)
    {
        if(!Yard->Gallery)Yard->Gallery=MakeShared<FYardShowcase>();
        Yard->Gallery->Record(*Yard,*PC,FilmFrame,FilmNotes);
    }
    else if(FilmShot=="TestVaultDoor")FDelveDoor::Rehearse(*this,*V,*PC);
    else if(FilmShot=="TestOpening"){} // Input follows the recording gate in DistrictMode.
    else if(FCryptResident::Film(FilmShot)&&CryptHome)CryptHome->Rehearse(*this,*V,*PC);
    else if(PauseTake){} // Input is injected before the simulation gate.
    else if(FilmShot=="TestInterface")InterfaceWalk::Rehearse(*this,*V,*PC);
    else if(FilmShot=="TestArchive")ArchiveWalk::Rehearse(*this,*V,*PC);
    else if(FilmShot=="TestSteps")InterfaceWalk::RunSteps(*this,*V,*PC);
    else if(FilmShot=="TestLoadout")LoadoutWalk::Rehearse(*this,*V,*PC);
    else if(Campaign)RegiaCampaign::Rehearse(*this,*V,*PC);
    else if(StoryTake&&Chapter)Chapter->Rehearse(*this,*PC);
    else if(ArrivalTake)RecordArrival(V,PC);
    else if(FilmShot=="TestCollection")
    {
        const int32 F=FilmFrame;
        auto Key=[&](int32 At,FKey Which,int32 Hold=1)
        {
            if(F==At||F==At+Hold)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Which,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
        };
        auto Check=[&](int32 At,bool Pass,const TCHAR* Note)
        {
            if(F==At)FilmNotes+=FString::Printf(TEXT("%s %d %s\n"),Pass?TEXT("PASS"):TEXT("FAILED"),F,Note);
        };
        auto* Shelf=Yard?Yard->Gallery.Get():nullptr;
        auto Piece=[&](FName Id)
        {
            return Shelf&&Shelf->Collection.Items().IsValidIndex(Shelf->Index)&&
                Shelf->Collection.Items()[Shelf->Index]==Id&&Shelf->Collection.Triangles()>0;
        };
        if(RegiaInterface::FolioActive())
        {
            // Feed simulated pointer buttons through the same controller.
            // Never warp the desktop cursor during a headless rehearsal.
            int32 SX=0,SY=0;
            PC->GetViewportSize(SX,SY);
            const FolioTurntable::FLayout Board(SX,SY);
            const auto Click=[&](int32 At,int32 Action,int32 Hold=1)
            {
                const auto R=Board.Region(Action);
                if(Shelf&&F==At-1)Shelf->WalkPointer=FVector2D(R.CX()*Board.Unit,R.CY()*Board.Unit);
                Key(At,EKeys::LeftMouseButton,Hold);
            };
            if(F==35)
            {
                int32 Passed=0,Expected=0;
                for(FIntPoint Size:{FIntPoint(800,600),FIntPoint(960,1080),FIntPoint(1024,768),
                    FIntPoint(1280,720),FIntPoint(1440,810),FIntPoint(1920,1080),FIntPoint(2560,1080),
                    FIntPoint(1920,1200),FIntPoint(3440,1440),FIntPoint(3840,2160),FIntPoint(1080,1920)})
                {
                    const FolioTurntable::FLayout A(Size.X,Size.Y);
                    for(int32 K=0;K<FolioTurntable::Count;++K)
                    {
                        const auto B=A.Region(K);
                        for(const float X:{B.X-1.f,B.X+1.f,B.CX(),B.X+B.W-1.f,B.X+B.W+1.f})
                            for(const float Y:{B.Y-1.f,B.Y+1.f,B.CY(),B.Y+B.H-1.f,B.Y+B.H+1.f})
                            {
                                ++Expected;
                                const bool Hit=A.Pick(X*A.Unit,Y*A.Unit)==K;
                                if(Hit==B.Contains(X,Y)&&X>0&&Y>0&&X<A.W&&Y<A.H)++Passed;
                            }
                    }
                }
                FilmNotes+=FString::Printf(TEXT("gallery pointer regions %d/%d\n"),Passed,Expected);
                Check(35,Passed==Expected,TEXT("gallery edges at eleven viewport sizes"));
            }
            Click(37,FolioTurntable::Detail);
            Check(40,Shelf&&Shelf->Zoom>2.f&&Shelf->Hover==FolioTurntable::Detail,TEXT("detail at the weapon fitting"));
            Click(41,FolioTurntable::Reset);
            // InputKey is delivered at the start of the next player tick.
            // Sample after that tick and before the next selection changes.
            Check(43,Shelf&&Shelf->Zoom==1.f&&Shelf->Hover==FolioTurntable::Reset,TEXT("button resets the presentation"));
            Click(51,FolioTurntable::Next);
            Check(53,Piece("sword"),TEXT("click across the end of the catalogue"));
            Click(54,FolioTurntable::Previous);
            Check(56,Piece("boltcase"),TEXT("previous skips unearned gear"));
            Click(78,FolioTurntable::Language);
            Check(81,Yard&&Yard->Portuguese!=FParse::Param(FCommandLine::Get(),TEXT("YardPT")),TEXT("translated item"));
            Click(83,FolioTurntable::Language);
            Check(86,Yard&&Yard->Portuguese==FParse::Param(FCommandLine::Get(),TEXT("YardPT")),TEXT("restore item language"));
            Click(113,FolioTurntable::Spin,5);
            Check(115,Shelf&&Shelf->ButtonHeld&&Shelf->AutoTurn&&Shelf->Hover==FolioTurntable::Spin,
                TEXT("spin owns the press before the pointer moves"));
            if(Shelf&&(F==115||F==116))Shelf->WalkPointer=FVector2D(SX*(F==115?.4f:.6f),SY*.5f);
            Check(117,Shelf&&Shelf->ButtonHeld&&Shelf->AutoTurn&&Shelf->Hover==INDEX_NONE&&
                FMath::Abs(Shelf->Yaw)<10.f,TEXT("click and drag off the rail keeps spin"));
            Click(118,FolioTurntable::Reset);
            Key(151,EKeys::Gamepad_RightThumbstick);
            Check(153,Shelf&&Shelf->Zoom>2.f&&Yard&&Yard->UsingPad,TEXT("controller close-up"));
            Key(158,EKeys::F8);
            Check(161,Piece("sword"),TEXT("reopen after controller back"));
            Click(163,FolioTurntable::Back);
            Check(169,!Shelf&&Yard&&Yard->Page=="menu"&&PC->bShowMouseCursor&&Yard->Fighters[0].Weapon()=="sword",
                TEXT("pointer returns to fitted gear"));
        }
        Key(7,EKeys::B);Key(27,EKeys::F8);
        Check(35,Yard&&!Yard->SaveEnabled&&PC->bShowMouseCursor&&Piece("sword"),TEXT("open from a fitted sword"));
        Key(43,EKeys::Left);
        Check(49,Piece("boltcase"),TEXT("wrap to bolt case"));
        Key(57,EKeys::Gamepad_DPad_Right);Key(66,EKeys::Gamepad_DPad_Right);
        Check(73,Piece("axe")&&Yard&&Yard->UsingPad,TEXT("inspect an axe using a controller"));
        Key(75,EKeys::SpaceBar);
        Check(89,Shelf&&Shelf->AutoTurn&&Shelf->Yaw>3.f,TEXT("turn the weapon"));
        Key(92,EKeys::W,9);Key(96,EKeys::MouseScrollUp);
        Check(108,Shelf&&!Shelf->AutoTurn&&Shelf->Tilt>7.f&&Shelf->Zoom>1.04f,TEXT("tilt and zoom"));
        Key(111,EKeys::R);
        Check(120,Shelf&&Shelf->Tilt==0.f&&Shelf->Yaw==0.f&&Shelf->Zoom==1.f,TEXT("reset presentation"));
        Key(124,EKeys::Escape);
        Check(135,Yard&&!Shelf&&Yard->Page=="menu"&&Yard->Profile.Coins==160&&Yard->Fighters[0].Weapon()=="sword",
              TEXT("keep the original equipment and purse"));
        Key(140,EKeys::Gamepad_Special_Right);
        Check(150,Piece("sword"),TEXT("controller gallery"));
        Key(155,EKeys::Gamepad_FaceButton_Right);Key(173,EKeys::F);
        Check(190,Yard&&!Shelf&&Yard->Page=="arena",TEXT("fight with the same sword"));
        Key(203,EKeys::B);
        Check(223,!Yard&&!PC->bShowMouseCursor,TEXT("close on foot"));
        if(F==224&&!FilmNotes.Contains(TEXT("FAILED")))FilmNotes+=TEXT("PASS gallery controls\n");
    }
    else if(FilmShot=="Study"&&Yard)
    {
        if(FilmFrame==-120)
        {
            Yard->Review=MakeShared<FYardReview>();
            Yard->Review->Start(*Yard);
        }
        auto& Desk=*Yard->Review;
        const int32 F=FMath::Max(0,FilmFrame);
        Desk.Selected=F<54?FYardReview::Move:F<98?FYardReview::Pierce:FYardReview::Angle;
        if(FilmFrame==62)Desk.Cycle(FYardReview::Pierce,4);
        if(FilmFrame==90)Desk.Swap();
        Desk.Values[FYardReview::Angle]=-74.f+48.f*FMath::SmoothStep(100.f,177.f,float(F));
        Desk.Seek(F<60?F:F<101?90:F-11);
        Desk.Playing=F<60||F>=101;
        int32 StageW=0,StageH=0;
        PC->GetViewportSize(StageW,StageH);
        Desk.Aim(StageW>0&&StageH>0?float(StageW)/StageH:16.f/9.f);
        if(FilmFrame==FilmLength-1)FilmNotes+=TEXT("PASS combat study\n");
    }
    else if(FilmShot=="TestPad")FYardMenu::TestPad(*PC,Yard.Get(),FilmFrame,FilmNotes);
    else if(FilmShot=="TestHunt")
    {
        const int32 F=FilmFrame;
        auto Key=[&](int32 At,FKey Which)
        {
            if(F==At||F==At+1)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Which,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
        };
        auto Check=[&](int32 At,bool OK,const TCHAR* Note)
        {
            if(F==At)FilmNotes+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Note);
        };
        auto Portrait=[&](FName Who)
        {
            return Yard&&Yard->HuntPreview()&&Yard->Profile.Quarry==Who&&Yard->Arms&&
                Yard->Arms->CreatureParts()>12&&Yard->Arms->Socket(0,"head").Z>Yard->Centre.Z+65.;
        };
        Key(12,EKeys::B);Key(30,EKeys::Four);Key(48,EKeys::H);
        Key(90,EKeys::RightBracket);Key(132,EKeys::RightBracket);Key(174,EKeys::RightBracket);
        Key(216,EKeys::RightBracket);Key(258,EKeys::RightBracket);Key(300,EKeys::RightBracket);
        Key(336,EKeys::C);Key(354,EKeys::RightBracket);Key(382,EKeys::C);Key(420,EKeys::RightBracket);
        Key(435,EKeys::LeftBracket);Key(445,EKeys::LeftBracket);Key(454,EKeys::LeftBracket);
        Key(463,EKeys::LeftBracket);Key(472,EKeys::LeftBracket);
        Key(480,EKeys::H);Key(495,EKeys::H);Key(510,EKeys::F);Key(645,EKeys::B);
        Check(23,Yard&&Yard->Tab=="gear"&&!Yard->SaveEnabled,TEXT("enter isolated yard"));
        Check(42,Yard&&Yard->Tab=="train"&&!Yard->Hunting(),TEXT("open training"));
        Check(81,Portrait("ferryman"),TEXT("drowned ferryman portrait"));
        Check(123,Portrait("sentinel"),TEXT("hollow sentinel portrait"));
        Check(165,Portrait("gryphon"),TEXT("mosaic gryphon portrait"));
        Check(207,Portrait("basilisk"),TEXT("cistern basilisk portrait"));
        Check(249,Portrait("archer"),TEXT("ash archer portrait"));
        Check(291,Portrait("hound"),TEXT("kiln hound portrait"));
        Check(333,Portrait("keeper")&&!Yard->Crossing(),TEXT("bell keeper portrait"));
        Check(348,Portrait("keeper")&&Yard->Crossing(),TEXT("select both guardians"));
        Check(375,Portrait("lion")&&Yard->Crossing(),TEXT("porphyry lion portrait"));
        Check(405,Portrait("lion")&&!Yard->Crossing(),TEXT("return to solo"));
        Check(429,Portrait("ferryman"),TEXT("wrap to first creature"));
        Check(441,Portrait("lion"),TEXT("wrap back to last creature"));
        Check(450,Portrait("keeper"),TEXT("step back to keeper"));
        Check(459,Portrait("hound"),TEXT("step back to hound"));
        Check(468,Portrait("archer"),TEXT("step back to archer"));
        Check(477,Portrait("basilisk"),TEXT("choose basilisk"));
        Check(489,Yard&&!Yard->Hunting()&&Yard->Arms&&Yard->Arms->CreatureParts()==0,TEXT("return to human preview"));
        Check(504,Portrait("basilisk"),TEXT("restore chosen hunt"));
        Check(543,Yard&&Yard->Page=="arena"&&Yard->Fighters[0].Creature.IsNone()&&
            Yard->Fighters[1].Creature=="basilisk"&&Yard->Arms&&Yard->Arms->CreatureParts()>12&&
            Yard->Arms->Socket(1,"head").Z>Yard->Centre.Z+65.,TEXT("face the chosen creature"));
        Check(636,Yard&&Yard->Phase=="fight"&&Yard->AICycle>0&&
            Yard->Fighters[1].Mana<Yard->Fighters[1].Stats.Mana,TEXT("basilisk casts fire"));
        Check(663,!Yard&&!PC->bShowMouseCursor&&Journal&&!Journal->Open&&Journal->Stage==0,TEXT("leave hunt on foot"));
    }
    else if(FilmShot=="TestGalata")
    {
        // Exercise the actual visitor input path. A map view must never
        // open the trainer or journal behind the comparison camera.
        const int32 F=FilmFrame;
        auto Key=[&](int32 At,FKey Which)
        {
            if(F==At||F==At+1)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Which,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
        };
        auto Check=[&](int32 At,bool OK,const TCHAR* Note)
        {
            if(F==At)FilmNotes+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Note);
        };
        Key(8,EKeys::M);Key(22,EKeys::G);Key(35,EKeys::B);Key(42,EKeys::F6);Key(49,EKeys::J);
        Key(62,EKeys::T);Key(77,EKeys::Right);Key(93,EKeys::T);Key(105,EKeys::Escape);
        Key(120,EKeys::B);Key(137,EKeys::B);Key(149,EKeys::J);Key(165,EKeys::J);
        Check(15,bMap&&GalataIndex<0&&!Yard,TEXT("open city map"));
        Check(31,GalataIndex==0&&!bMap&&!bFlying,TEXT("view the Golden Horn"));
        Check(55,GalataIndex==0&&!Yard&&Journal&&!Journal->Open,TEXT("lock yard and journal shortcuts"));
        Check(70,!bLaterTower&&LaterTower.IsValid()&&LaterTower->IsHidden(),TEXT("hide later tower"));
        Check(86,GalataIndex==1&&!bLaterTower,TEXT("move to the fort"));
        Check(99,bLaterTower&&LaterTower.IsValid()&&!LaterTower->IsHidden(),TEXT("restore comparison"));
        Check(115,GalataIndex<0&&!bMap&&!bFlying&&!PC->bShowMouseCursor&&
            FVector::Dist(V->GetActorLocation(),GalataPark)<2.,TEXT("return to the same pavement"));
        Check(131,Yard&&Yard->Page=="menu",TEXT("enter yard after map"));
        Check(158,!Yard&&Journal&&Journal->Open,TEXT("open journal after yard"));
        Check(178,!Yard&&Journal&&!Journal->Open&&GalataIndex<0,TEXT("resume the street"));
    }
    else if(FilmShot=="TestBench")
    {
        const int32 F=FilmFrame;
        auto Key=[&](int32 At,FKey Which)
        {
            if(F==At||F==At+1)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Which,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
        };
        auto Check=[&](int32 At,bool OK,const TCHAR* Note)
        {
            if(F==At)FilmNotes+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Note);
        };
        Key(12,EKeys::B);Key(32,EKeys::F7);Key(60,EKeys::SpaceBar);
        Key(75,EKeys::Home);Key(90,EKeys::Period);Key(100,EKeys::Comma);
        Key(110,EKeys::Down);Key(120,EKeys::Right);Key(134,EKeys::Tab);
        Key(145,EKeys::Tab);Key(155,EKeys::S);Key(165,EKeys::R);Key(179,EKeys::L);
        Key(192,EKeys::Escape);Key(210,EKeys::F);Key(314,EKeys::F7);
        Key(355,EKeys::F7);Key(386,EKeys::B);
        const auto* D=Yard?Yard->Review.Get():nullptr;
        Check(48,D&&D->Frame>0&&D->Test.TestOnly&&!D->Test.SaveEnabled,TEXT("study loop"));
        Check(68,D&&!D->Playing,TEXT("freeze"));
        Check(97,D&&D->Frame==1,TEXT("step"));
        Check(106,D&&D->Frame==0,TEXT("rewind"));
        Check(128,D&&D->Values[FYardReview::Reply]==1,TEXT("edit"));
        Check(139,D&&D->Second&&D->Values[FYardReview::Reply]==0,TEXT("alternate"));
        Check(173,D&&D->Values[FYardReview::Reply]==0,TEXT("reset"));
        Check(186,D&&!D->Second&&D->Values[FYardReview::Reply]==1,TEXT("read preset"));
        Check(203,Yard&&!D&&Yard->Cursor&&Yard->Page=="menu",TEXT("return to gear"));
        Check(332,D&&Yard->Page=="arena"&&Yard->Wins==0&&Yard->Profile.Coins==160,TEXT("live isolation"));
        Check(377,Yard&&!D&&Yard->Page=="pause"&&Yard->Profile.Coins==160,TEXT("paused bout"));
        Check(408,!Yard&&!PC->bShowMouseCursor,TEXT("close on foot"));
    }
    else if((FilmShot=="Balance"||FilmShot=="Knot")&&Journal)
    {
        if(FilmFrame==-120)
        {
            Journal->Stage=6;Journal->Path=FilmShot=="Balance"?1:2;
            Journal->Compose(bPortuguese);
        }
        YardFilm(FilmShot,FilmFrame,V,PC);
        if(FilmFrame==0)FilmNotes+=FString::Printf(TEXT("%s 3D evidence %s\n"),
            Journal->Trace.IsValid()?TEXT("PASS"):TEXT("FAILED"),*Journal->Reward().ToString());
    }
    else if(FilmShot=="Journal"&&Journal)
    {
        YardFilm("Well",FilmFrame,V,PC);
        if(FilmFrame==-120)
        {
            Journal->Open=true;Journal->Stage=5;Journal->Witness="Anna";
            Journal->Meeting="Anna";Journal->Method="drill";
            Journal->Compose(bPortuguese);
        }
        if(FilmFrame==68)Journal->Focus=1;
        if(FilmFrame==112)Journal->Choose(bPortuguese);
        if(FilmFrame==FilmLength-1)
            FilmNotes+=FString::Printf(TEXT("journal=%d focus=%d confirm=%d\n"),Journal->Stage,Journal->Focus,int32(Journal->Confirm));
    }
    else if(FilmShot=="TestKnot"&&Journal)
    {
        const int32 F=FilmFrame;
        auto Check=[&](int32 At,int32 Expected)
        {
            if(F==At)FilmNotes+=FString::Printf(TEXT("%s frame=%d expected=%d stage=%d\n"),
                Journal->Stage==Expected?TEXT("PASS"):TEXT("FAILED"),F,Expected,Journal->Stage);
        };
        if(F<30)
        {
            if(F==-120)Journal->Choose(bPortuguese);
            YardFilm("Well",F,V,PC);
            Check(27,2);
        }
        else if(F<610)
        {
            YardFilm("Bakery",F-150,V,PC);
            if(!Trade.Active())Journal->Receipt(Trade.Orders,bPortuguese);
            Check(609,3);
        }
        else if(F<865)
        {
            if(F==610)
            {
                Yard=MakeShared<FYard>();Yard->Playback=true;Yard->Start(this,V,PC);
            }
            RegiaYardFilm::Play(*Yard,"Result",F-730);
            Yard->Tick(this,V,PC,1.f/30.f);
            Journal->Practice(*Yard);
            Check(864,4);
        }
        else
        {
            if(F==865)
            {
                Yard->Leave();Yard->Tick(this,V,PC,1.f/30.f);
                Yard.Reset();
            }
            YardFilm("Well",F-985,V,PC);
            Check(1005,5);
            if(F==1006){Journal->Open=true;Journal->Focus=bPortuguese?1:0;}
            if(F==1060||F==1105)Journal->Choose(bPortuguese);
            Check(1080,5);Check(1120,6);
            if(F==1140)
            {
                Journal->Open=false;
                Yard=MakeShared<FYard>();Yard->Playback=true;Yard->Start(this,V,PC);
                bool OK=Journal->Trace.IsValid()&&Yard->Change("equip",Journal->Reward());
                FilmNotes+=FString::Printf(TEXT("%s equipped=%s\n"),OK?TEXT("PASS"):TEXT("FAILED"),*Journal->Reward().ToString());
                Yard->Tick(this,V,PC,1.f/30.f);
            }
        }
    }
    else if(Visit)
    {
        const int32 F=FilmFrame;
        auto Key=[&](int32 At,FKey Which,int32 Hold=1)
        {
            if(F==At||F==At+Hold)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Which,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
        };
        if(F==5){SetStreetHour(true,true);HourSeconds=91.25f;TorchChoice=1;}
        Key(12,EKeys::B);Key(25,EKeys::T);Key(32,EKeys::Three);Key(46,EKeys::Two);
        Key(60,EKeys::Four);Key(75,EKeys::One);Key(89,EKeys::F);
        Key(172,EKeys::W,20);Key(190,EKeys::Z);Key(210,EKeys::I);
        if(Yard){Key(226,EKeys::Escape);Key(242,EKeys::Escape);}
        Key(260,EKeys::B);Key(277,EKeys::T);Key(280,EKeys::F6);Key(292,EKeys::T);Key(299,EKeys::B);
        Key(314,EKeys::J);Key(327,EKeys::Enter);Key(344,EKeys::J);
        // B takes the visitor to Mangana while the map is open. A repeat
        // after travel must not reopen the yard on the newly visible street.
        Key(352,EKeys::M);Key(354,EKeys::B,3);
        if(F==356)PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::B,IE_Repeat,1.f));
        auto Check=[&](int32 At,bool OK,const TCHAR* Note)
        {
            if(F!=At)return;
            FilmNotes+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Note);
        };
        const bool Menu=Yard&&Yard->Page=="menu";
        Check(9,!Yard,TEXT("on foot"));
        Check(11,Pedestrians.IsValid()&&Pedestrians->TorchInHand(),TEXT("carry a torch at night"));
        Check(23,Menu&&Yard->Tab=="gear"&&Yard->Cursor&&!Yard->SaveEnabled,TEXT("inventory"));
        Check(24,Pedestrians.IsValid()&&!Pedestrians->TorchInHand(),TEXT("stow the street torch in training"));
        Check(30,Menu&&!bNight&&!bLateNight,TEXT("independent yard daylight"));
        Check(39,Menu&&Yard->Tab=="talents",TEXT("talents"));
        Check(52,Menu&&Yard->Tab=="spells",TEXT("spells"));
        Check(66,Menu&&Yard->Tab=="train",TEXT("trainer"));
        Check(102,Yard&&Yard->Page=="arena"&&!Yard->Cursor,TEXT("bout"));
        Check(179,Yard&&Yard->Phase=="fight"&&Yard->Fighters[0].Speed>0,TEXT("advance"));
        Check(196,Yard&&Yard->Fighters[0].Action.Kind=="light",TEXT("strike"));
        Check(216,Menu&&Yard->HasKept,TEXT("pause for gear"));
        Check(234,Yard&&Yard->Page=="pause",TEXT("close inventory"));
        Check(251,Yard&&Yard->Page=="arena",TEXT("resume"));
        Check(273,!Yard&&!PC->bShowMouseCursor,TEXT("return to walk"));
        Check(276,bNight&&bLateNight&&HourSeconds==91.25f,TEXT("restore sleeping street and clock"));
        Check(277,TorchChoice==1&&Pedestrians.IsValid()&&Pedestrians->TorchInHand(),TEXT("relight the street torch"));
        Check(279,TorchChoice==0&&!WantsTorch(),TEXT("put out torch on foot"));
        Check(289,Menu&&Yard->Tab=="gear",TEXT("alternate entrance"));
        Check(310,!Yard&&!PC->bShowMouseCursor,TEXT("return again"));
        Check(311,bNight&&TorchChoice==0&&Pedestrians.IsValid()&&!Pedestrians->TorchInHand(),TEXT("honour unlit torch after daylight practice"));
        if(F==311)SetStreetHour(false,false);
        Check(322,Journal&&Journal->Open&&Journal->Stage==0,TEXT("open journal"));
        Check(334,Journal&&Journal->Open&&Journal->Stage==1,TEXT("accept the case"));
        Check(351,Journal&&!Journal->Open,TEXT("close journal"));
        Check(354,bMap&&!Yard&&PC->bShowMouseCursor,TEXT("open city map"));
        Check(356,!bMap&&!Yard&&MapIndex==10&&!PC->bShowMouseCursor,TEXT("map B selects Mangana"));
        if(F==359)
        {
            // The surveyed deck allows a 108 cm landing search around the pin.
            const FVector Landing=V->GetActorLocation();
            const FVector Pier=FVector(476.289625,-410.582252,-32.932)*100.;
            Check(359,!bMap&&!Yard&&!PC->IsInputKeyDown(EKeys::B)&&!PC->bShowMouseCursor&&
                FVector::Dist2D(Landing,Pier)<109.&&FMath::Abs(Landing.Z-Pier.Z-90.)<17.,
                TEXT("on foot at Mangana"));
        }
    }
    else if(Yard)
    {
        auto& G=*Yard;
        if(FilmShot=="TestMenu")
        {
            const FName Tabs[]={"Arm","Talent","Magic","Train"};
            G.Menu->StageShot(G,Tabs[(FMath::Max(0,FilmFrame)/150)%4],FilmFrame%150);
        }
        else if(MenuTake)G.Menu->StageShot(G,FilmShot,FilmFrame);
        else if(FilmShot=="TestShowroom")ShowroomWalk::Rehearse(*this);
        else RegiaYardFilm::Play(G,FilmShot,FilmFrame);
        G.Tick(this,V,PC,1.f/30.f);
        if(YardHunt::Guardian(FilmShot)&&G.Fighters[1].AwakenedAt>=0.f&&G.FilmAwaken<0)
            G.FilmAwaken=FilmFrame;
        if(FilmFrame==FilmLength-1&&YardHunt::Find(FilmShot))
        {
            const int32 Parts=G.Arms?G.Arms->CreatureParts():0;
            const bool Live=G.Fighters[1].Creature==FilmShot&&Parts>12&&G.AICycle>0&&
                G.Record[0].Landed+G.Record[1].Landed+G.Record[0].Parried+G.Record[1].Parried>0;
            FilmNotes+=FString::Printf(TEXT("creature=%s parts=%d moves=%d hits=%d/%d parries=%d/%d"),
                *FilmShot.ToString(),Parts,G.AICycle,G.Record[0].Landed,G.Record[1].Landed,
                G.Record[0].Parried,G.Record[1].Parried);
            if(YardHunt::Guardian(FilmShot))FilmNotes+=FString::Printf(TEXT(" awakenFrame=%d"),G.FilmAwaken);
            FilmNotes+=TEXT("\n");
            FilmNotes+=FString::Printf(TEXT("%s hunt %s\n"),Live?TEXT("PASS"):TEXT("FAILED"),*FilmShot.ToString());
        }
        if(FilmShot=="Duel"&&FilmFrame>=0)
        {
            if((G.Page=="result")!=(FilmFrame>=FilmLength-69)&&!FilmNotes.Contains(TEXT("FAILED duel clock")))
                FilmNotes+=TEXT("FAILED duel clock\n");
            if(FilmFrame==FilmLength-1)
                FilmNotes+=G.Page=="result"&&G.Winner>=0&&!FilmNotes.Contains(TEXT("FAILED"))?
                    TEXT("PASS trainer duel\n"):TEXT("FAILED trainer duel\n");
        }
        if(FilmShot=="Fitting"&&FilmFrame>=0&&G.Menu&&G.Menu->FocusedPiece()&&
            !FilmNotes.Contains(TEXT("PASS equipment focus")))
            FilmNotes+=TEXT("PASS equipment focus\n");
        if(FilmShot=="Fare"&&FilmFrame==FilmLength-1)
        {
            const bool Worn=!G.SaveEnabled&&G.Menu&&G.Menu->FocusedPiece()&&
                G.Profile.Gear.FindRef("charm")=="fare"&&YardHunt::Completed(G.Seals);
            FilmNotes+=FString::Printf(TEXT("%s fare fitting\n"),Worn?TEXT("PASS"):TEXT("FAILED"));
        }
        if(FilmShot=="Result"&&FilmFrame==FilmLength-1)
            FilmNotes+=FString::Printf(TEXT("%s bout review\n"),
                G.Page=="result"&&G.Record[0].Landed>0&&G.Record[0].Damage>0?TEXT("PASS"):TEXT("FAILED"));
        if(G.Audio)G.Audio->Capture(FilmFrame,FilmLength,FilmFolder);
        if(FilmFrame>=0)
        {
            auto& A=G.Fighters[0];auto& B=G.Fighters[1];
            // Sample inside the equipped segment. Passers draws after
            // the game mode, so the switch frame still holds the axe.
            if(FilmShot=="TestGear"&&!GUsingNullRHI&&FilmFrame%60==21&&A.Weapon()=="longsword")
            {
                if(G.Arms)G.Arms->CheckLongsword(0,FilmNotes);
                else FilmNotes+=TEXT("FAILED missing gear trial arms\n");
            }
            FilmNotes+=FString::Printf(TEXT("%d %s %s %s %.3f %.1f %s %s %.3f %.1f %.1f %s\n"),
                FilmFrame,*G.Page.ToString(),*A.Weapon().ToString(),*A.Action.Kind.ToString(),A.Action.Progress,A.HP,
                *B.Weapon().ToString(),*B.Action.Kind.ToString(),B.Action.Progress,B.HP,G.Range,*G.Phase.ToString());
        }
    }
    else YardFilm(FilmShot,FilmFrame,V,PC);
    if(FilmFrame>=0&&!GUsingNullRHI&&(FilmSamples.IsEmpty()?FilmFrame%FilmStep==0:FilmSamples.Contains(FilmFrame)))
    {
        const FString Path=FilmFolder/FString::Printf(TEXT("%s_%05d.png"),*Take,FilmFrame);
        FScreenshotRequest::RequestScreenshot(Path,false,false,false);
    }
    ++FilmFrame;
    return !Visit;
}

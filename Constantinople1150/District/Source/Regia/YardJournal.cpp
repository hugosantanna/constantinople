#include "YardJournal.h"
#include "ChapterState.h"
#include "Yard.h"
#include "YardMenuPaint.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonSerializer.h"

namespace
{
FName KnownWitness(const FString& S)
{
    if(S==TEXT("Anna"))return "Anna";
    if(S==TEXT("Leontios"))return "Leontios";
    return NAME_None;
}
}

void FYardJournal::Init(const FString& Filename,bool PT)
{
    File=Filename;
    auto& Files=IFileManager::Get();
    if(!File.IsEmpty()&&Files.FileExists(*File))
    {
        FString Data,First,Last,Win;
        TSharedPtr<FJsonObject> J;
        int32 Number=0,Position=0,Result=0;
        Writable=Files.FileSize(*File)<4096&&FFileHelper::LoadFileToString(Data,*File)&&
            FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),J)&&J.IsValid()&&
            J->TryGetNumberField(TEXT("version"),Number)&&Number==1&&
            J->TryGetNumberField(TEXT("stage"),Position)&&Position>=1&&Position<=6&&
            J->TryGetNumberField(TEXT("ending"),Result)&&(Position==6?(Result==1||Result==2):Result==0)&&
            J->TryGetStringField(TEXT("witness"),First)&&(Position<2||!KnownWitness(First).IsNone())&&
            J->TryGetStringField(TEXT("return"),Last)&&(Position<5||!KnownWitness(Last).IsNone())&&
            J->TryGetStringField(TEXT("trial"),Win)&&(Position<4||Win.Equals(TEXT("duel"),ESearchCase::IgnoreCase)||
                Win.Equals(TEXT("drill"),ESearchCase::IgnoreCase));
        if(Writable)
        {
            Stage=Position;Path=Result;
            Witness=KnownWitness(First);Meeting=KnownWitness(Last);
            if(Stage>=4)Method=FName(*Win);
        }
        else UE_LOG(LogTemp,Warning,TEXT("REGIA Blue Knot journal unavailable, preserving original"));
    }
    Compose(PT);
}

void FYardJournal::Store()
{
    if(File.IsEmpty()||!Writable)return;
    auto J=MakeShared<FJsonObject>();
    J->SetNumberField(TEXT("version"),1);
    J->SetNumberField(TEXT("stage"),Stage);
    J->SetNumberField(TEXT("ending"),Path);
    auto Name=[](FName Id)->FString
    {
        if(Id=="Anna")return TEXT("Anna");
        if(Id=="Leontios")return TEXT("Leontios");
        return TEXT("");
    };
    J->SetStringField(TEXT("witness"),Name(Witness));
    J->SetStringField(TEXT("return"),Name(Meeting));
    J->SetStringField(TEXT("trial"),Method=="duel"?TEXT("duel"):Method=="drill"?TEXT("drill"):TEXT(""));
    FString Text;
    auto& Files=IFileManager::Get();
    Files.MakeDirectory(*FPaths::GetPath(File),true);
    const FString Temp=File+TEXT(".new");
    Writable=FJsonSerializer::Serialize(J,TJsonWriterFactory<>::Create(&Text))&&
        FFileHelper::SaveStringToFile(Text,*Temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)&&
        Files.Move(*File,*Temp,true);
    if(!Writable)UE_LOG(LogTemp,Warning,TEXT("REGIA Blue Knot journal could not be saved"));
}

void FYardJournal::Next(bool PT)
{
    if(Stage>=6)return;
    Stage++;Focus=0;Confirm=false;
    Store();Compose(PT);
    Flash=5;
    UE_LOG(LogTemp,Display,TEXT("REGIA journal stage=%d path=%d"),Stage,Path);
}

FName FYardJournal::Reward()const
{
    if(Stage!=6)return NAME_None;
    return Path==1?FName("balance"):Path==2?FName("knot"):NAME_None;
}

void FYardJournal::Hear(const FString& Name,bool PT)
{
    const FName Id=KnownWitness(Name);
    if(Id.IsNone())return;
    if(Stage==1){Witness=Id;Next(PT);}
    else if(Stage==4){Meeting=Id;Next(PT);}
}

void FYardJournal::Receipt(int32 Orders,bool PT)
{
    // Accept a receipt already earned on this walk, including the third
    // and last coin, so a visitor who ate first can finish the case.
    if(Stage==2&&Orders>0)Next(PT);
}

void FYardJournal::Practice(const FYard& Yard)
{
    if(Stage!=3||Yard.Page!="result"||Yard.Winner!=0)return;
    if(Yard.Profile.Mode!="duel"&&Yard.Profile.Mode!="drill")return;
    Method=Yard.Profile.Mode;
    Next(Yard.Portuguese);
}

void FYardJournal::Choose(bool PT)
{
    if(Stage==0){Next(PT);return;}
    if(Stage!=5)return;
    if(!Confirm){Confirm=true;Compose(PT);return;}
    Path=1+FMath::Clamp(Focus,0,1);
    Next(PT);
}

bool FYardJournal::Handle(APlayerController& PC,bool& PT,bool Available,bool LocalCase)
{
    auto Press=[&](FKey Which){return PC.WasInputKeyJustPressed(Which);};
    auto Cursor=[&PC](bool Show)
    {
        if(PC.bShowMouseCursor==Show)return;
        PC.SetShowMouseCursor(Show);
        if(Show)PC.SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        else PC.SetInputMode(FInputModeGameOnly());
    };
    const bool Chord=PC.IsInputKeyDown(EKeys::Gamepad_RightShoulder)&&
        (Press(EKeys::Gamepad_LeftThumbstick)||(LocalCase&&Press(EKeys::Gamepad_Special_Left)));
    const bool Book=Press(EKeys::J)||(LocalCase&&Press(EKeys::Tab));
    if(!Open)
    {
        if(!Available||(!Book&&!Chord))return false;
        Open=true;Confirm=false;Pad=Chord;Flash=0;Focus=0;Compose(PT);
        Cursor(!Pad&&!Choices.IsEmpty());
        return true;
    }
    const bool Back=Press(EKeys::Escape)||Press(EKeys::Gamepad_FaceButton_Right)||Press(EKeys::RightMouseButton);
    if(Back||Book||Chord)
    {
        if(Confirm&&Back){Confirm=false;Compose(PT);return true;}
        Open=false;Confirm=false;Flash=0;Cursor(false);
        return true;
    }
    if(Press(EKeys::P)){PT=!PT;Pad=false;Cursor(!Choices.IsEmpty());Compose(PT);return true;}
    // The mouse may inspect a branch, never sign it. Consume the entire tick
    // even if the mouse and a confirmation key went down at the same time.
    if(!Choices.IsEmpty()&&Press(EKeys::LeftMouseButton))
    {
        Pad=false;Cursor(true);
        float X=0,Y=0;
        int32 Width=0,Height=0;
        PC.GetViewportSize(Width,Height);
        const int32 Hit=PC.GetMousePosition(X,Y)?ChoiceAt(X,Y,Width,Height):INDEX_NONE;
        if(Choices.IsValidIndex(Hit))
        {
            Focus=Hit;Confirm=false;Compose(PT);
        }
        return true;
    }
    const bool PadLeft=Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::Gamepad_DPad_Up);
    const bool PadRight=Press(EKeys::Gamepad_DPad_Right)||Press(EKeys::Gamepad_DPad_Down);
    const bool PadOK=Press(EKeys::Gamepad_FaceButton_Bottom);
    const bool Before=PadLeft||Press(EKeys::Left)||Press(EKeys::Up)||Press(EKeys::One);
    const bool After=PadRight||Press(EKeys::Right)||Press(EKeys::Down)||Press(EKeys::Two);
    if(Before||After)
    {
        Pad=PadLeft||PadRight;Focus=After&&Choices.Num()>1?1:0;
        Confirm=false;Compose(PT);
        Cursor(!Pad&&!Choices.IsEmpty());
    }
    else if(PadOK||Press(EKeys::Enter)||Press(EKeys::E))
    {
        Pad=PadOK;
        if(Choices.IsEmpty())Open=false;
        else Choose(PT);
        Cursor(Open&&!Pad&&!Choices.IsEmpty());
    }
    return true;
}

// Create a fresh pair in the verifier's scratch directory. Never damage a
// working save or reuse the successful reload fixtures below.
static bool VerifyReadOnlyOutfit(const FString& Directory,const FYardJournal& Journal)
{
    const FString File=Directory/(FGuid::NewGuid().ToString()+TEXT(".json"));
    const FString Backup=File+TEXT(".bak");
    auto& Files=IFileManager::Get();
    if(Files.FileExists(*File)||Files.FileExists(*Backup))return false;
    FYard Earlier;
    Earlier.Init();Earlier.Origin="warden";Earlier.Wins=3;Earlier.ProfileFile=Backup;
    if(!Earlier.Trial(Earlier.Profile,"build",Earlier.Origin))return false;
    Earlier.Save();
    TArray<uint8> Source,Previous,Check;
    if(!FFileHelper::LoadFileToArray(Previous,*Backup)||
       !FFileHelper::SaveStringToFile(TEXT("{"),*File,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,
           &Files,FILEWRITE_NoReplaceExisting)||!FFileHelper::LoadFileToArray(Source,*File))return false;

    const FName Seal=Journal.Reward();
    FYard First;
    First.Init();First.ProfileFile=File;First.LoadVisitor(nullptr,&Journal);
    if(First.SaveEnabled||!First.ProfileReadOnly||First.Wins!=3||First.Profile.Gear.FindRef("charm")==Seal||
       !First.Trial(First.Profile,"equip",Seal))return false;
    First.Wins++;
    First.Profile.Coins+=7;
    First.Sound=!Earlier.Sound;
    const auto Retained=First.RememberVisit();
    FYard Again;
    Again.Init();Again.ProfileFile=File;Again.LoadVisitor(Retained.Get(),&Journal);
    Again.Save();
    if(Again.SaveEnabled||!Again.ProfileReadOnly||Again.Wins!=4||Again.Sound!=First.Sound||
       Again.Profile.Coins!=First.Profile.Coins||Again.Origin!=First.Origin||
       Again.Profile.Gear.FindRef("charm")!=Seal||
       !Again.Profile.Gear.OrderIndependentCompareEqual(First.Profile.Gear)||
       !FFileHelper::LoadFileToArray(Check,*File)||Check!=Source||
       !FFileHelper::LoadFileToArray(Check,*Backup)||Check!=Previous)return false;

    // A directory in place of a private staging file gives a deterministic
    // failed write even under an administrator. The valid primary survives.
    const FString Blocked=Directory/(FGuid::NewGuid().ToString()+TEXT(".json"));
    if(Files.FileExists(*Blocked)||Files.Copy(*Blocked,*Backup,false)!=COPY_OK||
       !Files.MakeDirectory(*(Blocked+TEXT(".new")),false))return false;
    FYard Denied;
    Denied.Init();Denied.ProfileFile=Blocked;Denied.LoadVisitor(nullptr,&Journal);
    if(!Denied.SaveEnabled||Denied.ProfileReadOnly||Denied.Wins!=3)return false;
    Denied.Wins=8;
    Denied.HasNext=true;
    Denied.NextBuild=Denied.Profile;
    Denied.NextSite=1;
    if(!Denied.Trial(Denied.NextBuild,"equip",Seal))return false;
    Denied.Save();
    const auto Pending=Denied.RememberVisit();
    FYard Reopen;
    Reopen.Init();Reopen.ProfileFile=Blocked;Reopen.LoadVisitor(Pending.Get(),&Journal);
    Reopen.Save();
    return !Denied.SaveEnabled&&Denied.ProfileReadOnly&&!Reopen.SaveEnabled&&Reopen.ProfileReadOnly&&
        Reopen.Wins==8&&Reopen.Site==1&&Reopen.Profile.Gear.FindRef("charm")==Seal&&
        FFileHelper::LoadFileToArray(Check,*Blocked)&&Check==Previous&&!Files.FileExists(*(Blocked+TEXT(".bak")));
}

bool FYardJournal::Verify(FString& Report,const FString& Directory)
{
    if(!VerifyTrace(Report))return false;
    // Old profiles, replayed arrivals and both languages share one quest.
    const FName Callings[]={"warden","breaker","scout","lancer","sage","duelist"};
    for(bool PT:{false,true})
    {
        FYardJournal Plain,Page;
        Plain.Compose(PT);
        if(!Plain.FirstThought(PT).IsEmpty())return false;
        TSet<FString> Voices;
        for(FName Id:Callings)
        {
            Page.Calling=Id;Page.Compose(PT);
            const FString Thought=Page.FirstThought(PT);
            if(Thought.IsEmpty()||Thought==Page.FirstThought(!PT)||Page.Body!=Plain.Body||
                Page.Line!=Plain.Line||Page.Goal!=Plain.Goal||Page.Hint!=Plain.Hint||
                Page.Choices!=Plain.Choices||Page.Details!=Plain.Details)return false;
            Voices.Add(Thought);
        }
        if(Voices.Num()!=int32(UE_ARRAY_COUNT(Callings)))return false;
        Page.Calling="unknown";
        if(!Page.FirstThought(PT).IsEmpty())return false;
        Page.Calling="warden";
        for(Page.Stage=1;Page.Stage<=6;++Page.Stage)if(!Page.FirstThought(PT).IsEmpty())return false;
    }
    Report+=TEXT("Blue Knot passenger voices passed in both languages.\n");
    for(int32 PathIndex=0;PathIndex<2;++PathIndex)
    {
        const bool PT=PathIndex!=0;
        FYardJournal J;
        const FString Temp=Directory/FString::Printf(TEXT("Knot%d.json"),PathIndex);
        J.File=Temp;J.Compose(PT);
        if(J.Choices.Num()!=1||J.Title.IsEmpty()||J.Marks.Num()!=5)return false;
        J.Hear(TEXT("Anna"),PT);
        J.Receipt(1,PT);
        if(J.Stage!=0)return false;
        J.Choose(PT);J.Hear(TEXT("Petros"),PT);
        if(J.Stage!=1||J.ChoiceAt(1200,864,1920,1080)!=INDEX_NONE)return false;
        J.Hear(PT?TEXT("Leontios"):TEXT("Anna"),PT);
        J.Receipt(0,PT);
        if(J.Stage!=2)return false;
        J.Receipt(PT?3:1,PT);
        FYard G;
        G.TestOnly=true;G.SaveEnabled=false;G.Sound=false;G.Init();G.SetSite(0);
        G.Profile.Mode=PT?"drill":"duel";G.Profile.Rounds=1;
        G.Fight();G.Phase="fight";J.Practice(G);
        if(J.Stage!=3)return false;
        if(PT)G.Passes=5;else G.Fighters[1].HP=0;
        G.CheckRound();
        for(int32 I=0;I<120;++I)G.Advance(1.f/60.f,false);
        J.Practice(G);
        if(J.Stage!=4||J.Method!=G.Profile.Mode)return false;
        J.Hear(PT?TEXT("Anna"):TEXT("Leontios"),PT);
        if(J.Stage!=5||J.Choices.Num()!=2||!J.Reward().IsNone())return false;
        // The gap, left margin and empty screens must not choose either path.
        // Exercise known pixel positions independently from the drawing formula.
        if(J.ChoiceAt(1200,864,1920,1080)!=0||J.ChoiceAt(1620,864,1920,1080)!=1||
           J.ChoiceAt(1401,864,1920,1080)!=INDEX_NONE||J.ChoiceAt(640,864,1920,1080)!=INDEX_NONE||
           J.ChoiceAt(580,574,1024,768)!=0||J.ChoiceAt(801,574,1024,768)!=1||
           J.ChoiceAt(694,574,1024,768)!=INDEX_NONE||J.ChoiceAt(2400,864,2560,1080)!=1||
           J.ChoiceAt(1620,580,1920,1080)!=INDEX_NONE||J.ChoiceAt(0,0,0,0)!=INDEX_NONE)return false;
        J.Focus=J.ChoiceAt(PathIndex?1620.f:1200.f,864,1920,1080);J.Choose(PT);
        if(J.Stage!=5||!J.Confirm)return false;
        J.Choose(PT);J.Choose(PT);
        FYardJournal Loaded;Loaded.Init(Temp,!PT);
        if(!J.Writable||!Loaded.Writable||Loaded.Method!=J.Method||Loaded.Meeting!=J.Meeting||
           Loaded.Witness!=J.Witness||Loaded.Reward()!=(PT?FName("knot"):FName("balance"))||
           Loaded.Path!=1+PathIndex||Loaded.Stage!=6)return false;
        const FName Seal=Loaded.Reward();
        if(!VerifyReadOnlyOutfit(Directory,Loaded))
        {
            Report+=TEXT("FAILED temporary yard visit lost progress or altered a saved profile\n");
            return false;
        }
        Report+=TEXT("PASS read-only profile and blocked save kept this visit and preserved original bytes\n");
        if(G.Trial(G.Profile,"buy",Seal)||G.Trial(G.Profile,"equip",Seal))return false;
        G.Profile.Owned.AddUnique(Seal);
        if(!G.Trial(G.Profile,"equip",Seal)||G.Profile.Gear.FindRef("charm")!=Seal||
            G.Trial(G.Profile,"sell",Seal))return false;

        // A film carries a temporary outfit between scenes. A real player
        // reopens three different files and the journal authorises the seal.
        // Rehearse that sequence with completely new objects in the test dir.
        for(const FName Id:Callings)
        {
            const FString Prefix=Directory/FString::Printf(TEXT("Resume-%d-%s-"),PathIndex,*Id.ToString());
            FYard Out;
            Out.Init();Out.ProfileFile=Prefix+TEXT("Yard.json");Out.Origin=Id;
            if(!Out.Trial(Out.Profile,"build",Id))return false;
            Out.Profile.Owned.AddUnique(Seal);
            if(!Out.Trial(Out.Profile,"equip",Seal))return false;
            Out.Save();
            FChapterState Entry;
            Entry.Init(Prefix+TEXT("Chapter.json"),Loaded);
            if(!Entry.Advance(1)||!Entry.Advance(2)||!Entry.Rescue(1)||!Entry.Writable)return false;
            Entry.TrackSide(true);

            FYardJournal Reload;
            Reload.Init(Temp,PT);
            FYard Worn;
            Worn.Init();Worn.ProfileFile=Out.ProfileFile;
            Worn.Profile.Owned.AddUnique(Reload.Reward());
            Worn.Load();
            Reload.Calling=Worn.Origin;
            FChapterState ContinueAt;
            ContinueAt.Init(Entry.File,Reload);
            if(!Reload.Writable||Reload.Reward()!=Seal||Reload.Calling!=Id||
               !Worn.SaveEnabled||Worn.Profile.Build!=Id||Worn.Profile.Gear.FindRef("charm")!=Seal||
               !Worn.Profile.Gear.OrderIndependentCompareEqual(Out.Profile.Gear)||
               !ContinueAt.Writable||ContinueAt.Recovered||ContinueAt.Path!=Loaded.Path||
               ContinueAt.Step!=3||ContinueAt.Rescued!=2||!ContinueAt.TracksSide)
            {
                Report+=FString::Printf(TEXT("FAILED reload %s path=%d\n"),*Id.ToString(),Loaded.Path);
                return false;
            }
        }
    }
    Report+=TEXT("PASS campaign reload for six callings, two verdicts, worn seals and a partially recovered crypt\n");
    Report+=TEXT("Blue Knot: two witnesses, receipt, duel, drill, both endings, reload and seals passed.\n");
    return true;
}

void FYardJournal::Welcome(AHUD& Hud,UCanvas& Canvas,bool PT,float Remaining)const
{
    using namespace RegiaYardUI;
    const float K=FMath::Min(Canvas.SizeY/1080.f,Canvas.SizeX/1660.f);
    if(!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||K<=0)return;
    const float Alpha=FMath::Clamp(Remaining*2,0.f,1.f);
    FPaint Paint(Hud,Canvas,K,Canvas.SizeX-459*K,41*K);
    Paint.UseGuideType();
    Paint.Cut(0,0,410,56,Fade(Ink,.9f*Alpha),Fade(Ink,.73f*Alpha),10);
    Paint.Diamond(22,28,4,Fade(Brass,Alpha));
    Paint.Label(TEXT("B"),43,28,22,Fade(Gold,Alpha));
    Paint.Label(PT?TEXT("Pátio de Bronze"):TEXT("Bronze Yard"),70,28,20,Fade(Ivory,Alpha),135);
    Paint.Line(216,16,216,40,Fade(Edge,Alpha));
    Paint.Label(TEXT("J"),237,28,22,Fade(Gold,Alpha));
    Paint.Label(PT?TEXT("Diário"):TEXT("Journal"),261,28,20,Fade(Ivory,Alpha),122);
    Paint.Diamond(389,28,4,Fade(Brass,Alpha));
    Paint.Flush();
}

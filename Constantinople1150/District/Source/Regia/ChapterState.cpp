#include "ChapterState.h"
#include "YardJournal.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/ScopeExit.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonWriter.h"

namespace ChapterSave
{
constexpr int32 AllTags=7;

bool Resolved(const FYardJournal& Journal)
{
    return Journal.Stage==6&&(Journal.Path==1||Journal.Path==2);
}

bool Valid(const FChapterState& S)
{
    return S.Step>=1&&S.Step<=8&&(S.Path==1||S.Path==2)&&
        (S.Step==8?(S.Choice==1||S.Choice==2):S.Choice==0)&&
        S.Rescued>=0&&S.Rescued<=AllTags&&(S.Step>=3||S.Rescued==0)&&
        S.SideDone==(S.Rescued==AllTags)&&!(S.SideDone&&S.TracksSide);
}

bool ReadText(const FString& Filename,FString& Text)
{
    const int64 Size=IFileManager::Get().FileSize(*Filename);
    return Size>0&&Size<=4096&&FFileHelper::LoadFileToString(Text,*Filename);
}

// The v1 record is flat. Read tokens to reject duplicate keys, coerced
// booleans and fractional or rounded numbers before installing any progress.
bool Decode(const FString& Text,FChapterState& Out,bool& Incompatible)
{
    auto Reader=TJsonReaderFactory<>::Create(Text);
    EJsonNotation Token;
    if(!Reader->ReadNext(Token)||Token!=EJsonNotation::ObjectStart)return false;
    FChapterState S;
    TSet<FString> Keys;
    while(Reader->ReadNext(Token)&&Token!=EJsonNotation::ObjectEnd)
    {
        const FString& Key=Reader->GetIdentifier();
        if(Keys.Contains(Key))return false;
        Keys.Add(Key);
        if(Key.Equals(TEXT("version")))
        {
            if(Token!=EJsonNotation::Number||Reader->GetValueAsNumberString()!=TEXT("1"))
            {
                Incompatible=true;
                return false;
            }
        }
        else if(Key.Equals(TEXT("tracksSide")))
        {
            if(Token!=EJsonNotation::Boolean)return false;
            S.TracksSide=Reader->GetValueAsBoolean();
        }
        else
        {
            if(Token!=EJsonNotation::Number)return false;
            const FString& Digits=Reader->GetValueAsNumberString();
            if(Digits.Len()!=1||Digits[0]<'0'||Digits[0]>'9')return false;
            const int32 Value=Digits[0]-'0';
            if(Key.Equals(TEXT("step")))S.Step=Value;
            else if(Key.Equals(TEXT("path")))S.Path=Value;
            else if(Key.Equals(TEXT("choice")))S.Choice=Value;
            else if(Key.Equals(TEXT("rescued")))S.Rescued=Value;
            else return false;
        }
    }
    S.SideDone=S.Rescued==AllTags;
    if(Token!=EJsonNotation::ObjectEnd||Reader->ReadNext(Token)||Keys.Num()!=6||!Valid(S))return false;
    Out=MoveTemp(S);
    return true;
}

bool Encode(const FChapterState& S,FString& Text)
{
    auto Writer=TJsonWriterFactory<>::Create(&Text);
    Writer->WriteObjectStart();
    Writer->WriteValue(TEXT("version"),1);
    Writer->WriteValue(TEXT("step"),S.Step);
    Writer->WriteValue(TEXT("path"),S.Path);
    Writer->WriteValue(TEXT("choice"),S.Choice);
    Writer->WriteValue(TEXT("rescued"),S.Rescued);
    Writer->WriteValue(TEXT("tracksSide"),S.TracksSide);
    Writer->WriteObjectEnd();
    return Writer->Close();
}
}

void FChapterState::Init(const FString& Filename,const FYardJournal& Journal)
{
    using namespace ChapterSave;
    FChapterState Next;
    auto& Files=IFileManager::Get();
    if(!Filename.IsEmpty()&&(Files.FileExists(*Filename)||Files.FileExists(*(Filename+TEXT(".bak")))))
    {
        FString Text;
        bool Incompatible=false;
        auto Read=[&](const FString& Name){return ReadText(Name,Text)&&Decode(Text,Next,Incompatible);};
        const bool Primary=Read(Filename);
        const bool Backup=!Primary&&!Incompatible&&Read(Filename+TEXT(".bak"));
        // Only this journal's ending can unlock this chapter. Keep a different
        // journey intact if either of the two files was restored independently.
        if(!Resolved(Journal)||Journal.Path!=Next.Path)Next=FChapterState();
        else if(Primary)Next.LastSaved=MoveTemp(Text);
        else Next.Recovered=Backup;
        Next.Writable=Primary&&!Next.LastSaved.IsEmpty();
        if(!Next.Writable)UE_LOG(LogTemp,Warning,TEXT("REGIA chapter read-only, backup used=%d"),Next.Recovered);
    }
    Next.File=Filename;
    *this=MoveTemp(Next);
    Sync(Journal);
}

void FChapterState::Sync(const FYardJournal& Journal)
{
    if(!Journal.Writable)Writable=false;
    if(Step!=0||!ChapterSave::Resolved(Journal))return;
    Path=Journal.Path;
    Step=1;
    Store();
}

bool FChapterState::Advance(int32 ExpectedStep,int32 Pick)
{
    // Stale interactions and retried encounters cannot finish the next step.
    if(Step!=ExpectedStep||Step<1||Step>7)return false;
    if(Step==7?(Pick!=1&&Pick!=2):Pick!=0)return false;
    Choice=Pick;
    ++Step;
    Store();
    return true;
}

bool FChapterState::Rescue(int32 Id)
{
    if(Step<3||Step>8||Id<0||Id>2||(Rescued&(1<<Id)))return false;
    Rescued|=1<<Id;
    SideDone=Rescued==ChapterSave::AllTags;
    if(SideDone)TracksSide=false;
    Store();
    return true;
}

void FChapterState::TrackSide(bool Enabled)
{
    if(Enabled==TracksSide||Step<1||Step>8||SideDone)return;
    TracksSide=Enabled;
    Store();
}

void FChapterState::Store()
{
    using namespace ChapterSave;
    if(File.IsEmpty()||!Writable)return;
    auto& Files=IFileManager::Get();
    const FString Backup=File+TEXT(".bak");
    const bool Replace=!LastSaved.IsEmpty();
    FString Current,Text;
    // Never rotate a changed, damaged or newer file over a known good backup.
    const bool Unchanged=Replace?(ReadText(File,Current)&&Current.Equals(LastSaved)):
        (!Files.FileExists(*File)&&!Files.FileExists(*Backup));
    const FString Folder=FPaths::GetPath(File);
    const FString Temp=File+TEXT(".new");
    const FString Copy=Backup+TEXT(".new");
    Writable=Unchanged&&Valid(*this)&&Encode(*this,Text)&&
        (Folder.IsEmpty()||Files.MakeDirectory(*Folder,true))&&
        FFileHelper::SaveStringToFile(Text,*Temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)&&
        (!Replace||(Files.Copy(*Copy,*File)==COPY_OK&&Files.Move(*Backup,*Copy,true)))&&
        Files.Move(*File,*Temp,Replace);
    if(Writable)LastSaved=MoveTemp(Text);
    else UE_LOG(LogTemp,Warning,TEXT("REGIA chapter could not be saved. Progress is temporary."));
}

bool FChapterState::Verify(FString& Report,const FString& Directory)
{
    using namespace ChapterSave;
    auto Fail=[&](const TCHAR* Reason)
    {
        Report+=FString::Printf(TEXT("FAILED Chapter 1 state (%s)\n"),Reason);
        return false;
    };
    if(Directory.IsEmpty())return Fail(TEXT("no test directory"));
    auto& Files=IFileManager::Get();
    for(int32 Route=1;Route<=2;++Route)
    {
        FYardJournal Note;
        FChapterState Preview;
        Preview.Init(FString(),Note);
        Preview.TrackSide(true);
        Note.Stage=5;Note.Path=Route;Preview.Sync(Note);
        if(Preview.Step||Preview.Path||Preview.TracksSide||Preview.Advance(0)||Preview.Rescue(0))
            return Fail(TEXT("unresolved journal"));
        Note.Stage=6;Preview.Sync(Note);
        for(int32 At=1;At<7;++At)if(!Preview.Advance(At))return Fail(TEXT("preview progression"));
        if(!Preview.Advance(7,3-Route)||Preview.Choice!=3-Route||Preview.SideDone||!Preview.File.IsEmpty())
            return Fail(TEXT("preview ending without tags"));

        const FString Test=FPaths::CreateTempFilename(*Directory,TEXT("Chapter-"),TEXT(".json"));
        const FString Backup=Test+TEXT(".bak");
        ON_SCOPE_EXIT
        {
            Files.Delete(*Test);
            Files.Delete(*Backup);
            Files.Delete(*(Test+TEXT(".new")));
            Files.Delete(*(Backup+TEXT(".new")));
        };
        FChapterState S;
        S.Init(Test,Note);
        S.TrackSide(true);
        if(!S.Writable||!S.TracksSide||S.Step!=1||S.Path!=Route)return Fail(TEXT("journal import"));
        for(int32 At=1;At<7;++At)
        {
            if(At<3&&S.Rescue(0))return Fail(TEXT("early tag"));
            if(At==3)
            {
                S.TrackSide(false);
                if(S.TracksSide||S.Rescue(-1)||S.Rescue(3)||!S.Rescue(2)||S.Rescue(2)||S.Rescued!=4)
                    return Fail(TEXT("unique tags"));
                S.TrackSide(true);
            }
            if(At==4&&(!S.Rescue(0)||S.Rescued!=5))return Fail(TEXT("tag order"));
            if(At==5&&Route==1&&!S.Rescue(1))return Fail(TEXT("early return"));
            if(S.Advance(At+1)||S.Advance(At,1)||!S.Advance(At)||S.Advance(At))
                return Fail(TEXT("encounter gate"));
            FChapterState Resume;
            Resume.Init(Test,Note);Resume.Sync(Note);
            if(!Resume.Writable||Resume.Recovered||Resume.Step!=At+1||Resume.Path!=Route||Resume.Choice||
                Resume.Rescued!=S.Rescued||Resume.TracksSide!=S.TracksSide||Resume.SideDone!=S.SideDone)
                return Fail(TEXT("checkpoint reload"));
            S=MoveTemp(Resume);
        }
        if(S.Advance(7)||S.Advance(7,-1)||S.Advance(7,3)||!S.Advance(7,Route)||
            S.Advance(7,3-Route)||S.Advance(8))return Fail(TEXT("final choice"));
        if(Route==2&&(!S.TracksSide||S.SideDone||!S.Rescue(1)))return Fail(TEXT("late return"));
        S.TrackSide(true);
        S.Init(Test,Note);
        if(S.Step!=8||S.Choice!=Route||S.Path!=Route||S.Rescued!=7||!S.SideDone||S.TracksSide||
            !S.Writable||S.Rescue(1))return Fail(TEXT("completed reload"));

        if(Route!=1)continue;
        FString Before,After;
        const FString Broken=TEXT("{\"version\":1,\"step\":");
        if(!ReadText(Backup,Before)||!FFileHelper::SaveStringToFile(Broken,*Test))
            return Fail(TEXT("recovery fixture"));
        S.Init(Test,Note);
        if(!S.Recovered||S.Writable||S.Step!=7||!S.SideDone||!S.Advance(7,2)||
            !ReadText(Test,After)||!After.Equals(Broken)||!ReadText(Backup,After)||!After.Equals(Before))
            return Fail(TEXT("read-only backup"));
        const FString Future=TEXT("{\"version\":2}");
        if(!FFileHelper::SaveStringToFile(Future,*Test))return Fail(TEXT("future fixture"));
        S.Init(Test,Note);
        if(S.Recovered||S.Writable||S.Step!=1||!S.Advance(1)||!ReadText(Test,After)||!After.Equals(Future))
            return Fail(TEXT("newer save"));
    }

    const FString Example=TEXT("{\"version\":1,\"step\":3,\"choice\":0,\"path\":2,\"rescued\":4,\"tracksSide\":true}");
    FChapterState Decoded;
    bool Future=false;
    if(!Decode(Example,Decoded,Future))return Fail(TEXT("valid v1"));
    for(const FString& Bad:{Example.Replace(TEXT("3"),TEXT("3.1")),Example.Replace(TEXT("3"),TEXT("\"3\"")),
        Example.Replace(TEXT("3"),TEXT("2")),Example.Replace(TEXT("3"),TEXT("8")),
        Example.Replace(TEXT("4"),TEXT("7")),Example.Replace(TEXT("4"),TEXT("8")),
        Example.Replace(TEXT("true"),TEXT("1")),Example.Replace(TEXT("true"),TEXT("true,\"step\":3")),
        Example.Replace(TEXT("step"),TEXT("Step")),Example+TEXT("x")})
        if(Decode(Bad,Decoded,Future))return Fail(TEXT("invalid v1 accepted"));
    Report+=TEXT("Chapter 1 state passed (both paths and choices, retries, tags, reload, v1 and backup).\n");
    return true;
}

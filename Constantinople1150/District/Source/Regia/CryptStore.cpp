#include "CryptStore.h"
#include "HAL/CriticalSection.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformFile.h"
#include "HAL/PlatformFileManager.h"
#include "Misc/Crc.h"
#include "Misc/DateTime.h"
#include "Misc/Guid.h"
#include "Misc/Paths.h"
#include "Misc/ScopeExit.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"

namespace CryptStore
{
namespace
{
constexpr uint32 Magic=0x544c564d; // MVLT
constexpr TCHAR MutexName[]=TEXT("RegiaManganaExpeditions");
enum class ESlot { Missing, Valid, Damaged, Protected };

// Serialize fixed-width fields explicitly. Neither struct padding nor a
// length supplied by a damaged file can affect the layout of this record.
void Transfer(FArchive& Ar,FCryptProfile& P)
{
    Ar<<P.Revision<<P.Serial<<P.LastDeposit<<P.Returns<<P.BestFloor;
    Ar<<P.Chest.Iron<<P.Chest.Silver<<P.Chest.Amber<<P.Chest.Trophies;
    Ar<<P.Receipt.Iron<<P.Receipt.Silver<<P.Receipt.Amber<<P.Receipt.Trophies;
    for(int32& Rank:P.Ranks)Ar<<Rank;
    Ar<<P.Equipped;
}

TArray<uint8> Encode(FCryptProfile P,int32 Version=FCryptProfile::Version)
{
    TArray<uint8> Bytes;
    FMemoryWriter Writer(Bytes,true);
    uint32 Tag=Magic;
    Writer<<Tag<<Version;
    Transfer(Writer,P);
    uint32 Checksum=FCrc::MemCrc32(Bytes.GetData(),Bytes.Num());
    Writer<<Checksum;
    return Bytes;
}

ESlot ReadRecord(const FString& File,FCryptProfile& Out)
{
    auto& Files=FPlatformFileManager::Get().GetPlatformFile();
    if(Files.DirectoryExists(*File))return ESlot::Protected;
    if(!Files.FileExists(*File))return ESlot::Missing;
    TUniquePtr<IFileHandle> Handle(Files.OpenRead(*File));
    if(!Handle)return ESlot::Protected;
    const int64 Size=Handle->Size();
    if(Size<0)return ESlot::Protected;
    if(Size<8)return ESlot::Damaged;
    TArray<uint8> Bytes;
    Bytes.SetNumUninitialized(int32(FMath::Min<int64>(Size,4096)));
    if(!Handle->Read(Bytes.GetData(),Bytes.Num())||Handle->Tell()!=Bytes.Num())return ESlot::Protected;
    FMemoryReader Reader(Bytes,true);
    uint32 Tag=0,Checksum=0;
    int32 Version=0;
    Reader<<Tag<<Version;
    if(Tag!=Magic)return ESlot::Damaged;
    // Do not roll back over a newer game or an inaccessible save.
    if(Version!=FCryptProfile::Version)return ESlot::Protected;
    FCryptProfile P;
    Transfer(Reader,P);
    Reader<<Checksum;
    if(Reader.IsError()||Reader.Tell()!=Size||
       Checksum!=FCrc::MemCrc32(Bytes.GetData(),Bytes.Num()-int32(sizeof(Checksum)))||
       P.Revision==0||!CryptLoot::Valid(P))return ESlot::Damaged;
    Out=P;
    return ESlot::Valid;
}

bool WriteRecord(const FString& File,const TArray<uint8>& Bytes)
{
    TUniquePtr<IFileHandle> Handle(FPlatformFileManager::Get().GetPlatformFile().OpenWrite(*File));
    return Handle&&Handle->Write(Bytes.GetData(),Bytes.Num())&&Handle->Flush(true);
}

// Under the cross-process lock, choose the newest verified slot and leave
// it untouched. Only its sibling can be replaced by the next commit.
ELoad Inspect(const FString& Folder,FCryptProfile& Out,FString& Next)
{
    const FString Left=Folder/TEXT("ChestA.sav"),Right=Folder/TEXT("ChestB.sav");
    FCryptProfile A,B;
    const ESlot First=ReadRecord(Left,A),Second=ReadRecord(Right,B);
    if(First==ESlot::Protected||Second==ESlot::Protected)return ELoad::Failed;
    if(First==ESlot::Missing&&Second==ESlot::Missing)
    {
        if(IFileManager::Get().FileExists(*Folder))return ELoad::Failed;
        Out=FCryptProfile{};
        Next=Left;
        return ELoad::New;
    }
    if(First!=ESlot::Valid&&Second!=ESlot::Valid)return ELoad::Failed;
    if(A.Revision==B.Revision&&!(A==B))return ELoad::Failed;
    const bool UseA=A.Revision>=B.Revision;
    Out=UseA?A:B;
    Next=UseA?Right:Left;
    const ESlot Other=UseA?Second:First;
    return Other==ESlot::Damaged||(Other==ESlot::Missing&&Out.Revision>1)?
        ELoad::Recovered:ELoad::Loaded;
}

TSharedPtr<IFileHandle> LeaseAt(const FString& Folder)
{
    if(!IFileManager::Get().MakeDirectory(*Folder,true))return nullptr;
    const auto File=Folder/TEXT("Chest.lock");
    return MakeShareable(FPlatformFileManager::Get().GetPlatformFile().OpenWrite(*File,true,false));
}

ELoad LoadFrom(const FString& Folder,FCryptProfile& Out)
{
    FSystemWideCriticalSection Lock(MutexName,FTimespan::FromMilliseconds(500));
    FString Next;
    return Lock.IsValid()?Inspect(Folder,Out,Next):ELoad::Failed;
}

bool SaveTo(const FString& Folder,FCryptProfile& Profile)
{
    if(!CryptLoot::Valid(Profile)||Profile.Revision==MAX_uint64)return false;
    FSystemWideCriticalSection Lock(MutexName,FTimespan::FromMilliseconds(500));
    if(!Lock.IsValid())return false;
    FCryptProfile Current;
    FString Next;
    const ELoad State=Inspect(Folder,Current,Next);
    if(State==ELoad::Failed||Current.Revision!=Profile.Revision)return false;

    auto& Files=IFileManager::Get();
    const FString Pending=Folder/TEXT("Chest.new");
    if(!Files.MakeDirectory(*Folder,true)||Files.DirectoryExists(*Pending))return false;
    ON_SCOPE_EXIT {Files.Delete(*Pending,false,false,true);};
    FCryptProfile Proposed=Profile,ReadBack;
    ++Proposed.Revision;
    // A second game may still hold the lost revision. Skip that value and
    // start a fresh sequence on repair, including after repeated damage.
    if(State==ELoad::Recovered)
    {
        if(Proposed.Revision==MAX_uint64)return false;
        Proposed.Revision=FMath::Max(Proposed.Revision+1,uint64(FDateTime::UtcNow().GetTicks()));
    }
    if(!WriteRecord(Pending,Encode(Proposed))||ReadRecord(Pending,ReadBack)!=ESlot::Valid||
       !(ReadBack==Proposed)||!Files.Move(*Next,*Pending,State!=ELoad::New,false,false,true))return false;
    Profile=Proposed;
    return true;
}
}

TSharedPtr<IFileHandle> Lease()
{
    return LeaseAt(FPaths::ProjectSavedDir()/TEXT("ManganaExpeditions"));
}

ELoad Load(FCryptProfile& Out)
{
    return LoadFrom(FPaths::ProjectSavedDir()/TEXT("ManganaExpeditions"),Out);
}

bool Save(FCryptProfile& Profile)
{
    return SaveTo(FPaths::ProjectSavedDir()/TEXT("ManganaExpeditions"),Profile);
}

bool Verify(FString& Report)
{
    auto Fail=[&](const TCHAR* Reason)
    {
        Report+=FString::Printf(TEXT("FAILED expedition profile (%s)\n"),Reason);
        return false;
    };
    auto& Files=IFileManager::Get();
    const FString Folder=FPaths::ProjectSavedDir()/TEXT("DistrictReview")/
        (TEXT("CryptStore-")+FGuid::NewGuid().ToString(EGuidFormats::Digits));
    if(Files.DirectoryExists(*Folder)||!Files.MakeDirectory(*Folder,true))return Fail(TEXT("test directory"));
    const FString A=Folder/TEXT("ChestA.sav"),B=Folder/TEXT("ChestB.sav"),Pending=Folder/TEXT("Chest.new");
    ON_SCOPE_EXIT
    {
        Files.Delete(*(Folder/TEXT("Chest.lock")));
        Files.Delete(*A);
        Files.Delete(*B);
        if(Files.DirectoryExists(*Pending))Files.DeleteDirectory(*Pending);
        else Files.Delete(*Pending);
        Files.DeleteDirectory(*Folder);
    };

#if PLATFORM_WINDOWS
    {
        auto Session=LeaseAt(Folder);
        if(!Session||LeaseAt(Folder))return Fail(TEXT("exclusive resident session"));
        Session.Reset();
        if(!LeaseAt(Folder))return Fail(TEXT("reopen after exit"));
    }
#endif
    FCryptProfile Home,Resume;
    Home.Serial=12;
    if(LoadFrom(Folder,Home)!=ELoad::New||!(Home==FCryptProfile{}))return Fail(TEXT("new profile"));
    FCryptSatchel Bag;
    if(!CryptLoot::Depart(Home,Bag)||!SaveTo(Folder,Home)||Home.Revision!=1||
       !CryptLoot::Collect(Bag,19,1,0,false)||!CryptLoot::Collect(Bag,20,1,1,true)||
       LoadFrom(Folder,Resume)!=ELoad::Loaded||!(Resume==Home)||!Resume.Chest.Empty())
        return Fail(TEXT("departure and unbanked loot"));
    FCryptProfile Stale=Home;
    FCryptSatchel Duplicate=Bag;
    if(!CryptLoot::Deposit(Home,Bag)||!SaveTo(Folder,Home)||Home.Revision!=2||
       SaveTo(Folder,Stale)||Stale.Revision!=1||LoadFrom(Folder,Resume)!=ELoad::Loaded||
       !(Resume==Home)||CryptLoot::Deposit(Resume,Duplicate))return Fail(TEXT("deposit and stale writer"));
    const FCryptProfile Deposit=Home;
    if(!CryptLoot::Improve(Home,1)||!CryptLoot::Equip(Home,1)||
       !Files.MakeDirectory(*Pending)||SaveTo(Folder,Home)||Home.Revision!=2||
       !Files.DeleteDirectory(*Pending)||LoadFrom(Folder,Resume)!=ELoad::Loaded||!(Resume==Deposit))
        return Fail(TEXT("failed write preserves deposit"));
    if(!SaveTo(Folder,Home)||LoadFrom(Folder,Resume)!=ELoad::Loaded||!(Resume==Home))
        return Fail(TEXT("upgrade and equipment"));
    FCryptProfile Invalid=Home;
    Invalid.Ranks[1]=FCryptProfile::MaxRank+1;
    if(SaveTo(Folder,Invalid)||!WriteRecord(Pending,Encode(Invalid))||
       ReadRecord(Pending,Resume)!=ESlot::Damaged||LoadFrom(Folder,Resume)!=ELoad::Loaded||!(Resume==Home))
        return Fail(TEXT("invalid ranks and abandoned write"));
    FCryptProfile Conflict=Deposit;
    Conflict.Revision=Home.Revision;
    if(!WriteRecord(B,Encode(Conflict))||LoadFrom(Folder,Resume)!=ELoad::Failed||
       SaveTo(Folder,Home)||!WriteRecord(B,Encode(Deposit)))return Fail(TEXT("conflicting revisions"));
    if(!WriteRecord(A,Encode(Home,FCryptProfile::Version+1))||LoadFrom(Folder,Resume)!=ELoad::Failed||
       SaveTo(Folder,Home)||ReadRecord(A,Resume)!=ESlot::Protected)return Fail(TEXT("future version"));
    TArray<uint8> Broken=Encode(Home);
    Broken.Last()^=1;
    if(!WriteRecord(A,Broken)||LoadFrom(Folder,Resume)!=ELoad::Recovered||!(Resume==Deposit)||
       !SaveTo(Folder,Resume)||SaveTo(Folder,Home)||LoadFrom(Folder,Home)!=ELoad::Loaded||!(Resume==Home))
        return Fail(TEXT("checksum and recovery"));
    if(!WriteRecord(A,Broken))return Fail(TEXT("damage fixture"));
    Broken.SetNum(7);
    if(!WriteRecord(B,Broken)||LoadFrom(Folder,Resume)!=ELoad::Failed||!(Resume==Home)||
       SaveTo(Folder,Home)||Files.FileSize(*B)!=7||ReadRecord(A,Resume)!=ESlot::Damaged)
        return Fail(TEXT("two damaged records preserved"));
    Report+=TEXT("Expedition profile passed (reload, stale writer, failed write, ranks, version, checksum and recovery).\n");
    return true;
}
}

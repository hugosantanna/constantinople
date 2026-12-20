#include "Yard.h"
#include "YardHunt.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonSerializer.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

// A separate practice purse. Neither the street ledger nor the visitor's
// settings are written by a sparring session, even while reviewing footage.
void FYard::Save()
{
    if(!SaveEnabled||ProfileFile.IsEmpty())return;
    auto ReadOnly=[this]()
    {
        SaveEnabled=false;ProfileReadOnly=true;
        UE_LOG(LogTemp,Warning,TEXT("REGIA could not replace yard profile. Keeping the current visit in memory."));
    };
    const auto& P=HasNext?NextBuild:Profile;
    auto J=MakeShared<FJsonObject>();
    J->SetNumberField(TEXT("version"),1);
    J->SetNumberField(TEXT("coins"),Profile.Coins);
    J->SetNumberField(TEXT("rounds"),P.Rounds);
    J->SetNumberField(TEXT("court"),HasNext?NextSite:Site);
    J->SetNumberField(TEXT("wins"),Wins);
    J->SetNumberField(TEXT("losses"),Losses);
    J->SetBoolField(TEXT("sound"),Sound);
    J->SetStringField(TEXT("build"),P.Build.ToString());
    if(!Origin.IsNone())J->SetStringField(TEXT("origin"),Origin.ToString());
    J->SetStringField(TEXT("trainer"),P.Trainer.ToString());
    J->SetStringField(TEXT("difficulty"),P.Difficulty.ToString());
    // A pre-hunt v1 game can still read this visitor and their equipment.
    J->SetStringField(TEXT("mode"),P.Mode=="hunt"?FString(TEXT("duel")):P.Mode.ToString());
    J->SetBoolField(TEXT("hunt"),P.Mode=="hunt");
    J->SetBoolField(TEXT("relay"),P.Relay);
    J->SetBoolField(TEXT("crossed"),Crossed);
    J->SetStringField(TEXT("quarry"),P.Quarry.ToString());
    auto List=[&](const TCHAR* Key,const TArray<FName>& Ids)
    {
        TArray<TSharedPtr<FJsonValue>> Values;
        for(FName Id:Ids)if(!Id.IsNone())Values.Add(MakeShared<FJsonValueString>(Id.ToString()));
        J->SetArrayField(Key,Values);
    };
    TArray<FName> Gear;
    P.Gear.GenerateValueArray(Gear);
    List(TEXT("gear"),Gear);List(TEXT("talents"),P.Talents);
    List(TEXT("owned"),P.Owned);List(TEXT("spells"),P.Spells);
    List(TEXT("seals"),Seals);
    FString Bytes;
    if(!FJsonSerializer::Serialize(J,TJsonWriterFactory<>::Create(&Bytes))){ReadOnly();return;}
    auto& Files=IFileManager::Get();
    const FString Directory=FPaths::GetPath(ProfileFile);
    if(!Files.DirectoryExists(*Directory)&&!Files.MakeDirectory(*Directory,true)){ReadOnly();return;}
    const FString Temp=ProfileFile+TEXT(".new");
    if(Files.DirectoryExists(*ProfileFile)||Files.DirectoryExists(*Temp)||
       !FFileHelper::SaveStringToFile(Bytes,*Temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)||
       (Files.FileExists(*ProfileFile)&&Files.Copy(*(ProfileFile+TEXT(".bak")),*ProfileFile)!=COPY_OK)||
       !Files.Move(*ProfileFile,*Temp,true))
        ReadOnly();
}

void FYard::Load()
{
    if(!SaveEnabled||ProfileFile.IsEmpty())return;
    auto& Files=IFileManager::Get();
    if(!Files.FileExists(*ProfileFile)&&!Files.FileExists(*(ProfileFile+TEXT(".bak"))))return;
    bool Future=false;
    auto Read=[&](const FString& File)
    {
        const int64 Size=Files.FileSize(*File);
        if(Size<=0||Size>16384)return false;
        FString Text;
        TSharedPtr<FJsonObject> J;
        if(!FFileHelper::LoadFileToString(Text,*File)||
           !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text),J)||!J.IsValid())return false;
        int32 Version=0,Victory=0,Defeat=0,Money=0,Location=0,Count=0;
        bool Hear=true;
        if(!J->TryGetNumberField(TEXT("version"),Version))return false;
        if(Version!=1){Future=true;return false;}
        if(!J->TryGetNumberField(TEXT("coins"),Money)||Money<0||Money>99999||
           !J->TryGetNumberField(TEXT("rounds"),Count)||
           !J->TryGetNumberField(TEXT("wins"),Victory)||Victory<0||Victory>1000000||
           !J->TryGetNumberField(TEXT("losses"),Defeat)||Defeat<0||Defeat>1000000||
           !J->TryGetNumberField(TEXT("court"),Location)||Location<0||Location>1||
           !J->TryGetBoolField(TEXT("sound"),Hear))return false;
        FYardProfile P=Profile;
        auto Key=[](const FString& S){return S.IsEmpty()||S.Len()>32?NAME_None:FName(*S,FNAME_Find);};
        for(const TCHAR* Field:{TEXT("build"),TEXT("trainer"),TEXT("difficulty"),TEXT("mode")})
        {
            FString Id;
            if(!J->TryGetStringField(Field,Id)||!Trial(P,FName(Field),Key(Id)))return false;
        }
        if(!Trial(P,"rounds",NAME_None,NAME_None,Count))return false;
        FName Registered;
        if(J->HasField(TEXT("origin")))
        {
            FString Identity;
            if(!J->TryGetStringField(TEXT("origin"),Identity)||!Builds.Contains(Key(Identity)))return false;
            Registered=Key(Identity);
        }
        TArray<FName> Collected;
        if(J->HasField(TEXT("hunt"))||J->HasField(TEXT("quarry"))||J->HasField(TEXT("seals")))
        {
            // Instantiate the small catalogue before looking up saved names.
            const int32 Entries=YardHunt::All().Num();
            bool Selected=false;
            FString Which;
            TArray<FString> Found;
            if(!J->TryGetBoolField(TEXT("hunt"),Selected)||
               !J->TryGetStringField(TEXT("quarry"),Which)||!Trial(P,"quarry",Key(Which))||
               !J->TryGetStringArrayField(TEXT("seals"),Found)||Found.Num()>Entries)return false;
            if(Selected&&!Trial(P,"mode","hunt"))return false;
            for(const auto& S:Found)
            {
                const FName Id=Key(S);
                if(!YardHunt::Find(Id)||Collected.Contains(Id))return false;
                Collected.Add(Id);
            }
        }
        bool Relay=false,Cleared=false;
        if((J->HasField(TEXT("relay"))&&!J->TryGetBoolField(TEXT("relay"),Relay))||
           (J->HasField(TEXT("crossed"))&&!J->TryGetBoolField(TEXT("crossed"),Cleared)))return false;
        P.Relay=false;
        if(Relay&&!Trial(P,"relay",NAME_None,NAME_None,1))return false;
        if(Cleared&&(!Collected.Contains("keeper")||!Collected.Contains("lion")))return false;
        TArray<FString> Owned,Equipped,Study,Arts;
        if(!J->TryGetStringArrayField(TEXT("owned"),Owned)||Owned.Num()>Items.Num()||
           !J->TryGetStringArrayField(TEXT("gear"),Equipped)||Equipped.Num()>Slots.Num()||
           !J->TryGetStringArrayField(TEXT("talents"),Study)||Study.Num()>5||
           !J->TryGetStringArrayField(TEXT("spells"),Arts)||Arts.Num()!=3)return false;
        P.Owned=P.Starter;
        // Journal rewards come from the case. The fare is derived from
        // verified trophies in this file, including when reading a backup.
        for(FName Id:Profile.Owned)
            if(Id!="fare"&&Items.Contains(Id)&&Items[Id].Price<0)P.Owned.AddUnique(Id);
        if(YardHunt::Completed(Collected))P.Owned.AddUnique("fare");
        for(const auto& S:Owned)
        {
            FName Id=Key(S);
            if(!Items.Contains(Id))return false;
            if(Items[Id].Price<0)continue;
            P.Owned.AddUnique(Id);
        }
        P.Spells.Reset();
        for(const auto& S:Arts)
        {
            FName Id=Key(S);
            if(!Spells.Contains(Id)||P.Spells.Contains(Id))return false;
            P.Spells.Add(Id);
        }
        for(auto& Pair:P.Gear)Pair.Value=NAME_None;
        for(const auto& S:Equipped)
        {
            FName Id=Key(S);
            const auto* I=Items.Find(Id);
            if(I&&I->Price<0&&!P.Owned.Contains(Id))continue;
            if(!I||!P.Owned.Contains(Id)||!P.Gear.FindRef(I->Slot).IsNone())return false;
            P.Gear.Add(I->Slot,Id);
        }
        const auto* W=Items.Find(P.Gear.FindRef("weapon"));
        if(!W||(W->Hands==2&&!P.Gear.FindRef("shield").IsNone())||!Trial(P,"reset"))return false;
        for(const auto& S:Study)if(!Trial(P,"learn",Key(S)))return false;
        P.Coins=Money;
        Profile=MoveTemp(P);Wins=Victory;Losses=Defeat;Site=Location;Sound=Hear;
        Seals=MoveTemp(Collected);Crossed=Cleared;
        Origin=Registered;
        return true;
    };
    if(Read(ProfileFile))return;
    const bool Backup=!Future&&Read(ProfileFile+TEXT(".bak"));
    // Preserve incompatible or damaged originals and the last backup for
    // recovery. A player can still practise in memory for this visit.
    SaveEnabled=false;ProfileReadOnly=true;
    UE_LOG(LogTemp,Warning,TEXT("REGIA yard profile read-only, backup used=%d"),Backup);
}

#include "RegiaVaultCommandlet.h"
#include "Delve.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

URegiaVaultCommandlet::URegiaVaultCommandlet(const FObjectInitializer& ObjectInitializer)
    : Super(ObjectInitializer)
{
    IsClient=false;
    IsServer=false;
    IsEditor=true;
    LogToConsole=true;
    ShowErrorCount=true;
}

int32 URegiaVaultCommandlet::Main(const FString& Params)
{
#if WITH_EDITOR
    const FString Folder=FPaths::ProjectSavedDir()/TEXT("DistrictReview/VaultCheck");
    const FString Result=Folder/TEXT("result.txt");
    auto& Files=IFileManager::Get();
    if(!Files.MakeDirectory(*Folder,true)||Files.FileExists(*Result))
    {
        UE_LOG(LogTemp,Error,TEXT("Choose a new VaultCheck user directory."));
        return 2;
    }
    FString Report=TEXT("Regia Bell Vault commandlet\n");
    const bool Passed=FParse::Param(FCommandLine::Get(),TEXT("CryptBalance"))?
        FDelve::BalanceCrypt(Report):FDelve::Verify(Report);
    Report+=Passed?TEXT("success=1\n"):TEXT("success=0\n");
    if(!FFileHelper::SaveStringToFile(Report,*Result,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
    {
        UE_LOG(LogTemp,Error,TEXT("Could not save VaultCheck result."));
        return 2;
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA VaultCheck success=%d"),int32(Passed));
    return Passed?0:1;
#else
    return 2;
#endif
}

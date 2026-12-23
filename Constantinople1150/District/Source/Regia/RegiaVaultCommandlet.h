#pragma once
#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "RegiaVaultCommandlet.generated.h"

// Exercise the live combat rules without entering a district or a profile.
// Yard's Check take remains responsible for the rendered world and full suite.
UCLASS()
class URegiaVaultCommandlet final : public UCommandlet
{
    GENERATED_BODY()
public:
    URegiaVaultCommandlet(const FObjectInitializer& ObjectInitializer);
    virtual int32 Main(const FString& Params) override;
};

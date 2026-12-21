#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BoukoleonFleet.generated.h"

struct FBoukoleonWatch;

// Only First Hill supplies tagged hulls. There are no gameplay actors,
// inventory objects or save fields for these ambient voyages.
UCLASS()
class UBoukoleonFleet final : public UTickableWorldSubsystem
{
    GENERATED_BODY()
public:
    virtual void OnWorldBeginPlay(UWorld& InWorld) override;
    virtual void OnWorldEndPlay(UWorld& InWorld) override;
    virtual bool IsTickable() const override { return Watch.IsValid(); }
    virtual void Tick(float DeltaTime) override;
    virtual TStatId GetStatId() const override;
protected:
    virtual bool DoesSupportWorldType(EWorldType::Type WorldType) const override;
private:
    TSharedPtr<FBoukoleonWatch> Watch;
    void ReleaseCrew();
    void SeatCrew(const FVector& Eye,double Travel,double Seconds,bool Inspect);
};

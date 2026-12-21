#pragma once

#include "CoreMinimal.h"

class ADistrictMode;
class UStaticMeshComponent;

// Bound by the harbour's existing actor scan. No autonomous pawns, traces,
// audio components, animation instances or world state to save.
struct FEastSeabirds
{
    void Bind(FName Tag,UStaticMeshComponent* Component);
    bool Complete() const;
    void Tick(const ADistrictMode* Mode,const FVector& Eye,double Seconds);

private:
    static constexpr int32 Count=4,Parts=6;
    struct FBird
    {
        TWeakObjectPtr<UStaticMeshComponent> Mesh[Parts];
        int32 Found=0;
        float Fade=1.f;
        bool bVisible=false;
    };
    FBird Flock[Count];
};

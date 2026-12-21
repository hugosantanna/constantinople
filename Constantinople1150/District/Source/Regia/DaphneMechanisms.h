#pragma once
#include "CoreMinimal.h"
#include "DaphneSequence.h"

class AActor;
class ADistrictMode;
class AVisitor;
class UPointLightComponent;

// These actors belong to the First Hill overlay. Their real location, rather
// than the survey origin, drives activation, movement, sound and collision.
struct FDaphneMechanisms
{
    void Collect(AActor& Part);
    void Init();
    void Tick(ADistrictMode& Mode,const AVisitor& Visitor,float Dt);
    bool Review(ADistrictMode& Mode,const AVisitor& Visitor,const FString& Label);
    bool Strike(ADistrictMode& Mode,const AVisitor& Visitor);
    FString Hint(const ADistrictMode& Mode,const AVisitor& Visitor)const;
private:
    struct FSlider
    {
        TWeakObjectPtr<AActor> Actor;
        FVector Home=FVector::ZeroVector;
        double Travel=0.;
        void Bind(AActor& Part);
        void Set(double NewHeight);
        void Block(double HalfWidth,double Height);
    };

    RegiaDaphne::FSequence Sequence;
    FSlider Seal,Gallery,West;
    TWeakObjectPtr<AActor> Bowls[3],Fires[3],Lyre;
    TWeakObjectPtr<UPointLightComponent> Glows[3];
    bool bGallery=false,bSanctuary=false;
    int32 Focus(const AVisitor& Visitor)const;
};

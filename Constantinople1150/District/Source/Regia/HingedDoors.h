#pragma once
#include "CoreMinimal.h"
#include "HingeMotion.h"
#include "DaphneMechanisms.h"

class AActor;
class ADistrictMode;
class AVisitor;

/** One action and one unobstructed sweep per doorway, including pairs. */
struct FRegiaDoors
{
    void Init(ADistrictMode& Mode);
    void Tick(ADistrictMode& Mode,AVisitor& Visitor,float Dt);
    bool Action(ADistrictMode& Mode,const AVisitor& Visitor);
    bool ReviewDaphne(ADistrictMode& Mode,const AVisitor& Visitor,const FString& Label);
    FString GetHint(const ADistrictMode& Mode,const AVisitor& Visitor)const;

private:
    struct FLeaf
    {
        TWeakObjectPtr<AActor> Part;
        FVector Pin=FVector::ZeroVector;
        double Closed=0.,Arc=0.;
        double Yaw(float Travel)const{return Closed+Arc*RegiaHinge::FMotion::Ease(Travel);}
    };

    struct FDoor
    {
        FLeaf Leaves[2];
        RegiaHinge::FMotion Motion;
        FVector Centre=FVector::ZeroVector,Along=FVector::ForwardVector;
        int32 Count=0;
        double Span=0.,Depth=0.,Height=0.,Sill=0.;
        float Duration=1.f,Stagger=0.f;
        bool bDomestic=false;
        bool InPassage(const FVector& Feet)const;
        bool Clear(const ADistrictMode& Mode,const AVisitor& Visitor,float Next)const;
        void Pose(float Travel);
    };
    FDaphneMechanisms Daphne;
    bool bMechanismWalk=false;
    TArray<FDoor> Doors;
    bool CanInteract(const ADistrictMode& Mode,const AVisitor& Visitor)const;
    int32 Focus(const ADistrictMode& Mode,const AVisitor& Visitor)const;
    struct FCheck;
    TSharedPtr<FCheck> Check;
    void PrepareCheck(const ADistrictMode& Mode);
    void CheckDoors(ADistrictMode& Mode,AVisitor& Visitor,float Dt);
    void RecordAction(int32 Index);
};

#pragma once
#include "CoreMinimal.h"

struct FDelveView;
struct FYardFighter;

// Player only. The existing vault brush owns the material sections and room
// transform. The inks share its fixed quad buffers with combat effects.
struct FDelveSweep
{
    enum ELayer : uint8 { Glass,Edge,Wire,Silver,Ember };
    using FEmit=TFunctionRef<void(ELayer,const FVector&,const FVector&,const FVector&,const FVector&)>;
    void Draw(const FDelveView& V,const FYardFighter& Hero,int32 Strength,FEmit Emit);
    FVector VelocityAt(const FVector& Contact)const;
    static bool Verify(FString& Report);
private:
    struct FPose
    {
        FVector Root,Tip,Y,Feet;
        float Time;
    };
    TArray<FPose,TInlineAllocator<26>> Poses;
    FName Weapon;
    float Start=-1.f;
    int32 Leading=0;

    // One tongue of fire can detach from the leading edge. Its origin
    // stays pinned to the stroke that landed, including during hit pause.
    struct FFlame
    {
        int32 Serial=INDEX_NONE;
        bool Glancing=false;
        FVector Point=FVector::ZeroVector,Along=FVector::ZeroVector;
    } Flame;

    void Paint(const FDelveView& V,const FYardFighter& Hero,int32 Strength,const FPose& Now,FEmit Emit);
};

#pragma once
#include "CoreMinimal.h"

class AActor;
class FHarbourWater;
struct FMinimalViewInfo;
struct FArrivalRig;

// A non-colliding passenger craft. The district keeps ownership
// of its original boats, shore workers, water solver and first-person pawn.
struct FArrivalVoyage
{
    static constexpr float Duration=18.f;
    bool Begin(AActor& Owner);
    void SetTime(float Seconds,const FHarbourWater* Surface=nullptr);
    void Camera(FMinimalViewInfo& Out) const;
    void TieUp();
    bool AtBerth() const;
    void Release();

    // Absolute world centimetres. Clerk(), Landing() and Preview() give
    // foot positions on Mangana's eastern pier, without a capsule offset.
    static FVector Clerk();
    static float ClerkYaw();
    static FVector Landing();
    static FVector Preview();
    static float PreviewYaw();
    static void PreviewCamera(FMinimalViewInfo& Out);
    static void PreviewCamera(FMinimalViewInfo& Out,FName Weapon,float ActorYaw,float Aspect);
    static bool Verify(FString& Report);

private:
    TSharedPtr<FArrivalRig> Rig;
};

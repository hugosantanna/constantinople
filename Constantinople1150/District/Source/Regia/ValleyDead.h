#pragma once
#include "CoreMinimal.h"
#include "YardCreature.h"

// A chapter apparition on the Upper Lykos approach. One local batch covers
// the procession. Only the nearest three use the full rig and its light.
struct FCryptProcession
{
    void Tick(APassers& Cast,const FVector& Eye,float Dt,float SkyDusk,bool LateNight,int32 Step);
    void Release();
    static FVector Centre();
    static FVector Lookout();
    int32 ActiveCount() const {return Active;}
    int32 DetailedCount() const;
    // Horizontal centimetres. An empty procession returns 1e9 and At.
    double Nearest(const FVector& At) const;
    FVector Closest(const FVector& At) const;
private:
    static constexpr int32 Count=36+12*6,Limit=3;
    struct FWalker
    {
        FVector Feet=FVector::ZeroVector;
        float Yaw=0.f,Speed=0.f,Forward=0.f,Side=0.f,Rise=0.f,Stride=0.f;
        bool Visible=false,Full=false;
    };
    struct FClose
    {
        FYardCreature Rig;
        TMap<FName,FVector> Sockets;
        int32 Index=INDEX_NONE;
    };
    FWalker Walkers[Count];
    FClose Close[Limit];
    TWeakObjectPtr<APassers> Owner;
    TWeakObjectPtr<UProceduralMeshComponent> Group;
    YardForge::FBench Batch;
    float Clock=0.f,Dark=0.f,NextBatch=0.f,NextRig=0.f;
    int32 Active=0;
    void Travel(int32 I,float Dt,bool Returning);
    void Distant(APassers& Cast);
    int32 ClosestIndex(const FVector& At) const;
};

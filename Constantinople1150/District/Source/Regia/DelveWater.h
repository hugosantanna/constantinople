#pragma once
#include "CoreMinimal.h"

// Local centimetres. The two shallow watercourses have semicircular ends.
// The paving, ripples and contact tests all use these same wet boundaries.
namespace DelveWater
{
    constexpr double From=-610.,To=638.,Offset=269.,Radius=54.;
    constexpr double Speed=2310.; // cm/s along the run
    constexpr float Lifetime=1.3f;

    inline double Lane(int32 I){return I==0?-Offset:Offset;}
    inline FVector Axis(FVector Local,int32 I)
    {
        return FVector(FMath::Clamp(Local.X,From,To),Lane(I),0.);
    }
    inline bool Wet(FVector Local,int32 I)
    {
        return FVector::DistSquared2D(Local,Axis(Local,I))<=Radius*Radius;
    }
    inline FVector Closest(FVector Local,int32 I)
    {
        const auto Centre=Axis(Local,I);
        Local.Z=0.;
        return Centre+(Local-Centre).GetClampedToMaxSize(Radius);
    }
    inline double Width(double X)
    {
        const double Beyond=X-FMath::Clamp(X,From,To);
        return FMath::Sqrt(FMath::Max(0.,Radius*Radius-Beyond*Beyond));
    }
}

// One record per cast. Enemies hit directly, by a chain, or by either
// branch of a single wave are all in the same list.
struct FDelveCurrent
{
    float Start=0,Power=0;
    FVector Entry[2]={FVector::ZeroVector,FVector::ZeroVector};
    bool Live[2]={false,false};
    TArray<int32,TInlineAllocator<8>> Struck;

    bool Reaches(FVector Local,int32 I,float Clock)const
    {
        const double Age=Clock-Start;
        return Live[I]&&Age>=0.&&Age<DelveWater::Lifetime&&
            DelveWater::Wet(Local,I)&&FMath::Abs(Local.X-Entry[I].X)<=Age*DelveWater::Speed;
    }
};

#pragma once
#include "CoreMinimal.h"

// Offline phase-conditioned motion. These are sparse control curves,
// not bone transforms. The contact, feet and two-hand solve are live.
namespace DelveGesture
{
enum EMove : int32 { Cut,Back,Sweep,Across,Drop,Drive,Count };
struct FDriveSample
{
    FVector Hips;
    double Pivot,Twist,Lean,Tilt;
    FVector Wrist;
    double Elbow,Shift,Brace;
};

inline FDriveSample Read(EMove Move,double Phase)
{
    constexpr int32 Last=20,Channels=13;
    static constexpr double Values[Count][Last+1][Channels]={
#include "DelveMotionSet.inl"
    };
    const double Time=FMath::Clamp(Phase,0.,2.)*(Last*.5);
    const int32 Index=FMath::Min(int32(Time),Last-1);
    const double U=Time-Index;
    const auto& Sequence=Values[Move];
    auto Channel=[&](int32 I)
    {
        const double A=Sequence[FMath::Max(0,Index-1)][I],B=Sequence[Index][I];
        const double C=Sequence[Index+1][I],D=Sequence[FMath::Min(Index+2,Last)][I];
        return B+.5*U*(C-A+U*(2.*A-5.*B+4.*C-D+U*(3.*(B-C)+D-A)));
    };
    return {FVector(Channel(0),Channel(1),Channel(2)),Channel(3),Channel(4),Channel(5),Channel(6),
        FVector(Channel(7),Channel(8),Channel(9)),Channel(10),Channel(11),Channel(12)};
}
}

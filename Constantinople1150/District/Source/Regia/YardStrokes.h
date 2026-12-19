#pragma once
#include "CoreMinimal.h"

// Native Wayfarer tracks. Time in seconds, coordinates in centimetres,
// angles in degrees. The two hands share one rigid shaft. A second roll
// controls the trailing palm without twisting the weapon.
namespace YardMotion
{
struct FStroke
{
    double T;
    FVector Grip;
    double Bearing,Pitch,Roll,Swivel,RearRoll,RearSwivel,Yaw,Lean;
    FVector Hips;
};
inline const FStroke Free={0.,{-25.8,41.3,117.2},17.,57.,1.,13.,0.,0.,-8.,6.,{-1.3,1.4,-5.1}};
inline const FStroke Pair={0.,{-7.8,51.2,128.7},-45.,50.,-78.,6.,-3.,-29.,4.,5.,{0.,1.8,-6.1}};
inline const FStroke Quick[]={
    Free,
    {.084,{-34.8,33.7,126.7},-12.,66.,-14.,14.,0.,0.,8.,3.,{-3.5,-1.3,-5.7}},
    {.156,{-41.2,28.5,130.9},-39.,58.,-39.,15.,0.,0.,17.,2.,{-5.3,-3.,-6.7}},
    {.237,{-35.2,49.2,129.2},-26.,38.,-34.,18.,0.,0.,-6.,8.,{-2.5,1.5,-6.}},
    {.320,{-18.4,66.6,112.5},10.,8.,-9.,56.,0.,0.,-22.,8.,{-.4,3.2,-5.2}},
    {.422,{-7.5,60.3,99.4},38.,-15.,-3.,79.,0.,0.,-32.,14.,{2.9,6.2,-8.2}},
    {.557,{-18.3,48.7,106.1},29.,18.,-3.,49.,0.,0.,-17.,9.,{1.8,3.2,-6.6}},
    {.720,Free.Grip,17.,57.,1.,13.,0.,0.,-8.,6.,Free.Hips}};
inline const FStroke Hard[]={
    Free,
    {.112,{-35.5,32.4,130.9},17.,75.,6.,10.,0.,0.,10.,2.,{-2.9,-1.6,-7.8}},
    {.321,{-36.8,21.7,158.2},9.,102.,-5.,0.,0.,0.,23.,-4.,{-6.1,-4.8,-8.6}},
    {.447,{-31.3,29.,169.4},7.,106.,-10.,0.,0.,0.,16.,1.,{-5.3,-2.8,-5.3}},
    {.524,{-29.4,54.9,148.7},-2.,64.,-18.,10.,0.,0.,-10.,9.,{-2.7,3.6,-5.7}},
    {.600,{-20.2,71.1,112.5},11.,8.,-5.,55.,0.,0.,-27.,13.,{1.5,5.2,-7.4}},
    {.704,{-13.4,64.1,89.5},27.,-22.,5.,87.,0.,0.,-31.,22.,{3.2,8.2,-15.5}},
    {.824,{-15.7,56.2,94.7},31.,-18.,-3.,73.,0.,0.,-29.,18.,{2.5,7.7,-11.4}},
    {1.037,{-23.9,45.9,108.3},19.,23.,-5.,43.,0.,0.,-15.,11.,{1.9,2.7,-8.3}},
    {1.230,Free.Grip,17.,57.,1.,13.,0.,0.,-8.,6.,Free.Hips}};
inline const FStroke Sweep[]={
    Pair,
    {.150,{-19.7,39.2,132.9},-79.,45.,-108.,2.,-40.,-30.,16.,2.,{-5.1,-2.6,-6.8}},
    {.227,{-20.5,55.,120.9},-43.,31.,-71.,23.,4.,-45.,0.,6.,{-2.3,.7,-6.1}},
    {.276,{-17.9,69.4,116.8},-11.,26.,-39.,41.,30.,-43.,-15.,8.,{-1.4,2.7,-6.3}},
    {.320,{-12.8,70.1,111.9},9.2,9.,-19.,57.,46.,-36.,-21.,9.,{-.7,3.3,-7.1}},
    {.420,{2.4,66.8,97.8},28.,-3.,-4.,83.,51.,-28.,-29.,16.,{2.1,7.1,-10.5}},
    {.571,{-4.8,65.5,116.},4.,36.,-34.,42.,40.,-34.,-14.,9.,{1.3,3.7,-7.2}},
    {.720,Pair.Grip,-45.,50.,-78.,6.,-3.,-29.,4.,5.,Pair.Hips}};
inline const FStroke Hammer[]={
    Pair,
    {.139,{-19.2,39.1,128.5},-63.,56.,-91.,8.,-19.,-26.,14.,4.,{-3.8,-2.3,-10.7}},
    {.311,{-16.5,30.9,153.1},-47.,89.,-65.,4.,-1.,-21.,21.,-4.,{-6.8,-5.4,-10.3}},
    {.442,{-11.3,33.8,163.4},-41.,103.,-63.,7.,4.,-25.,18.,-1.,{-5.2,-3.7,-7.9}},
    {.525,{2.,60.,145.8},-23.,60.,-70.,34.,15.,-36.,-7.,9.,{-1.,4.,-7.4}},
    {.600,{12.6,64.5,110.1},-11.,7.,-39.,48.,21.,-52.,-21.,9.,{-.7,3.3,-7.1}},
    {.739,{21.1,65.8,87.5},-11.,-2.,-46.,36.,32.,-58.,-33.,24.,{3.3,9.5,-15.3}},
    {.836,{18.7,65.,90.8},-14.,1.,-53.,34.,29.,-55.,-31.,21.,{2.4,8.8,-14.3}},
    {.949,{11.7,66.9,110.8},-17.,28.,-61.,28.,21.,-44.,-23.,14.,{1.8,5.5,-10.4}},
    {1.053,{2.5,56.1,123.4},-28.,48.,-74.,21.,9.,-33.,-12.,10.,{1.1,2.4,-7.8}},
    {1.230,Pair.Grip,-45.,50.,-78.,6.,-3.,-29.,4.,5.,Pair.Hips}};
// Retract and thrust on the right of the ribs. The heel of the spear must
// remain outside the cuirass even when a hit interrupts recovery.
inline const FStroke Thrust[]={
    Pair,
    {.096,{-20.,49.,119.},-42.,29.,-63.,1.,5.,-29.,11.,3.,{-2.,-1.,-8.}},
    {.193,{-27.,47.6,111.},-8.,13.,-47.,22.,27.,-38.,15.,1.,{-4.7,-4.8,-8.}},
    {.244,{-21.,57.,110.7},3.,7.,-33.,39.,37.,-42.,-7.,8.,{-2.,2.1,-7.}},
    {.320,{-9.3,72.1,114.4},3.55,2.3,-15.,60.,53.,-42.,-23.,14.,{-1.,8.,-10.5}},
    {.364,{-8.7,71.7,113.7},4.,2.1,-16.,59.,53.,-43.,-22.,13.,{-.7,8.3,-11.}},
    {.492,{-21.,54.,108.7},-6.,11.,-47.,19.,26.,-37.,3.,6.,{-1.7,-1.3,-8.}},
    {.600,{-17.,50.,122.7},-33.,33.,-70.,11.,11.,-32.,6.,4.,{-1.,.3,-7.}},
    {.720,Pair.Grip,-45.,50.,-78.,6.,-3.,-29.,4.,5.,Pair.Hips}};

inline FStroke Mix(const FStroke& A,const FStroke& B,double U)
{
    const auto L=[U](auto X,auto Y){return X+(Y-X)*U;};
    return {L(A.T,B.T),L(A.Grip,B.Grip),L(A.Bearing,B.Bearing),L(A.Pitch,B.Pitch),
        L(A.Roll,B.Roll),L(A.Swivel,B.Swivel),L(A.RearRoll,B.RearRoll),L(A.RearSwivel,B.RearSwivel),
        L(A.Yaw,B.Yaw),L(A.Lean,B.Lean),L(A.Hips,B.Hips)};
}

// Monotone Hermite slopes keep fast wrist arcs continuous, without overshoot
// at a held guard or an abrupt stop in the middle of a swing.
template<SIZE_T N> FStroke Sample(const FStroke (&Keys)[N],double T)
{
    int32 I=0;
    const int32 Last=int32(N)-1;
    while(I<Last-1&&T>Keys[I+1].T)++I;
    const FStroke& P=Keys[FMath::Max(0,I-1)];
    const FStroke& A=Keys[I];
    const FStroke& B=Keys[I+1];
    const FStroke& Q=Keys[FMath::Min(Last,I+2)];
    const double H=B.T-A.T,L=A.T-P.T,R=Q.T-B.T;
    const double U=FMath::Clamp((T-A.T)/H,0.,1.);
    auto Scalar=[&](double X0,double X1,double X2,double X3)
    {
        auto Slope=[](double Before,double After,double A0,double A1)
        {
            if(Before*After<=0.)return 0.;
            return 3.*(A0+A1)/((A0+2.*A1)/Before+(2.*A0+A1)/After);
        };
        const double D=(X2-X1)/H;
        const double M=L>0.?Slope((X1-X0)/L,D,L,H):0.;
        const double V=R>0.?Slope(D,(X3-X2)/R,H,R):0.;
        return X1+(X2-X1)*U*U*(3.-2.*U)+H*U*(1.-U)*((1.-U)*M-U*V);
    };
    auto Vector=[&](const FVector& P0,const FVector& P1,const FVector& P2,const FVector& P3)
    {
        return FVector(Scalar(P0.X,P1.X,P2.X,P3.X),Scalar(P0.Y,P1.Y,P2.Y,P3.Y),Scalar(P0.Z,P1.Z,P2.Z,P3.Z));
    };
    return {T,Vector(P.Grip,A.Grip,B.Grip,Q.Grip),
        Scalar(P.Bearing,A.Bearing,B.Bearing,Q.Bearing),Scalar(P.Pitch,A.Pitch,B.Pitch,Q.Pitch),
        Scalar(P.Roll,A.Roll,B.Roll,Q.Roll),Scalar(P.Swivel,A.Swivel,B.Swivel,Q.Swivel),
        Scalar(P.RearRoll,A.RearRoll,B.RearRoll,Q.RearRoll),Scalar(P.RearSwivel,A.RearSwivel,B.RearSwivel,Q.RearSwivel),
        Scalar(P.Yaw,A.Yaw,B.Yaw,Q.Yaw),Scalar(P.Lean,A.Lean,B.Lean,Q.Lean),
        Vector(P.Hips,A.Hips,B.Hips,Q.Hips)};
}
}

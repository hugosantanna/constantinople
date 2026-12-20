#pragma once
#include "CoreMinimal.h"

namespace RegiaHill
{
// The same original district metres govern flight, travel and saved views.
inline FVector2D OnMap(const FVector2D& P)
{
    static const FVector2D Edge[]={
        #include "HillBounds.inl"
    };
    // The cut is convex. Use the closest point on its actual outline, so
    // fast diagonals cannot overshoot a corner in free-camera mode.
    double Best=TNumericLimits<double>::Max();
    bool Outside=false;
    FVector2D Foot=P;
    for(int32 I=0;I<UE_ARRAY_COUNT(Edge);++I)
    {
        const FVector2D A=Edge[I],D=Edge[(I+1)%UE_ARRAY_COUNT(Edge)]-A;
        const FVector2D Delta=P-A;
        Outside|=(D.X*Delta.Y-D.Y*Delta.X)<0.;
        const FVector2D Q=A+D*FMath::Clamp((D|Delta)/D.SizeSquared(),0.,1.);
        const double GapSquared=(P-Q).SizeSquared();
        if(GapSquared<Best){Best=GapSquared;Foot=Q;}
    }
    return Outside?Foot:P;
}

inline bool WalkableExtent(const FVector& Centimetres)
{
    const FVector2D P(Centimetres.X*.01,Centimetres.Y*.01);
    return Centimetres.Z>=-3420. && Centimetres.Z<=2750. && P.Equals(OnMap(P),.001);
}
}

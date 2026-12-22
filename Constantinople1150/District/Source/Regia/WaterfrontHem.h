#pragma once

// Dressed visitor only. Work in the pelvis frame, centimetres, +Y forward.
// Supply vectors after foot placement, so the folds follow the actual knees.
// The same calculation runs in the Blender intersection check.
#include <cmath>

namespace WaterfrontHem
{
struct Leg
{
    double Lift,Out,Bend;
};
struct Fold
{
    double Pitch,Tilt,X,Y,Z;
};
inline double Clamp(double Value,double Low,double High)
{
    return Value<Low?Low:(Value>High?High:Value);
}

// Hip to knee and ankle to knee in pelvis space. Side is +1 on the left.
inline Leg Measure(double X,double Y,double Z,double ShinY,double ShinZ,double Side)
{
    constexpr double Degrees=57.29577951308232;
    return {Degrees*std::atan2(Y,-Z),Degrees*std::atan2(Side*X,std::hypot(Y,Z)),
            Clamp(Degrees*std::atan2(ShinY,ShinZ),0.,103.)};
}

// This costume carries its purse below the resting hand. Guide the bare
// hand around its outer edge as the idle gesture opens into an arm swing.
// The wrist is in pelvis space. Source right is -X, +Y points forward.
struct Shoulder
{
    double Forward,Out;
};

inline double Ease(double Value)
{
    const double T=Clamp(Value,0.,1.);
    return T*T*(3.-2.*T);
}

inline Shoulder ClearPouch(double X,double Y,double Walking)
{
    constexpr double Radians=.017453292519943295;
    const double Side=Ease((-X-12.5)/9.);
    const double NearBag=Ease((Y+24.5)/31.)*Ease((55.8-Y)/32.5)*Ease((43.5+X)/20.5);
    const double Opening=Ease(Walking/.28)*Ease((.91-Walking)/.59);
    return {NearBag*Radians*(6.-2.5*Side+7.*Opening),
            NearBag*Radians*(11.*Side+4.*Opening)};
}

inline double Weight(double Walking)
{
    return Ease(Walking*4.);
}

inline Fold Fit(int I,const Leg& Left,const Leg& Right)
{
    constexpr double Radians=.017453292519943295;
    constexpr double Q=.7071067811865476;
    constexpr double Ring[]={0.,Q,1.,Q,0.,-Q,-1.,-Q};
    const double Side=Ring[I],Fore=Ring[(I+2)%8];
    const Leg& Near=Side>0.?Left:Right;
    const double Front=Left.Lift>Right.Lift?Left.Lift:Right.Lift;
    const double Back=Left.Lift<Right.Lift?Left.Lift:Right.Lift;
    const double Spread=Front-Back;
    // The side panels travel less than the front or back. Leave the waist
    // under the purse and use the lower leg to lift the trailing hem.
    double Pitch=.33*(Near.Lift-4.);
    double Y=.43*Fore,Z=0.;
    if(Fore>0.)
    {
        const double Angle=I==0?Front-4.-.16*Spread:.34*Near.Lift+.66*Front-2.5;
        Pitch=.58*(Angle>0.?Angle:0.);
        Y+=.012*(Front>0.?Front:0.);
        Z=-4.*std::sin(Pitch*Radians);
    }
    else if(Fore<0.)
    {
        const double Bend=I==4?(Left.Bend>Right.Bend?Left.Bend:Right.Bend):Near.Bend;
        const double Sweep=Clamp((Bend-12.)*.34,0.,27.);
        const double Angle=(I==4?Back+.16*Spread:.51*Near.Lift+.49*Back)-6.-Sweep;
        Pitch=.54*(Angle<0.?Angle:0.);
        Z=.13*.54*Sweep;
    }
    const double Tilt=-Side*.28*Clamp(Near.Out+1.5,4.,32.);
    const double X=Side*(1.19*.28-2.*Clamp((Spread-15.)/55.,0.,1.));
    return {Pitch*Radians,Tilt*Radians,X,Y,Z};
}
}

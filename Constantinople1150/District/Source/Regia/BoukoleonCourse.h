#pragma once

#include <cmath>

// The path evaluation also runs in a source-only check with the actual
// exported marks. All lengths are in metres until the Unreal boundary.
namespace Boukoleon
{
    struct FMark { double T,X,Y,Dx,Dy; };
    struct FPassage
    {
        const TCHAR* Name;
        const FMark* Marks;
        int Count;
        double Offset,Deck,LampX,LampY,LampZ;
        bool Drift;
    };
    struct FSeat
    {
        int Boat;
        const TCHAR* Prefix;
        double X,Y,Yaw,Phase;
        bool Rowing;
    };
    #include "BoukoleonSailing.inl"

    struct FSample { double X,Y,Heading,Speed; };
    struct FStroke { double Phase,Rest; };

    // End the last return stroke with both blades level. During the
    // stationary interval the crew can breathe without sweeping their
    // oars. Changing phase at sea instead of blending a mid-drive frame
    // with a rest pose keeps the hands on their common rigid shaft.
    inline FStroke Stroke(const FPassage& Vessel,double Clock,double Offset)
    {
        constexpr double Arrival=PacketCourse[4].T,Departure=PacketCourse[5].T;
        constexpr double Period=PacketCourse[UE_ARRAY_COUNT(PacketCourse)-1].T;
        constexpr double Run=Period-(Departure-Arrival),Ease=7.;
        const double T=std::fmod(Clock+Vessel.Offset+Period-Departure,Period);
        if(T>=Run)
        {
            const double Edge=T-Run<Period-T?T-Run:Period-T;
            const double Mix=Edge<.78?Edge/.78:1.;
            return {.75,Mix*Mix*(3.-2.*Mix)};
        }
        const double Remain=Run-T;
        const double U=T<Ease?.5*T*T/Ease:
            Remain<Ease?Run-Ease-.5*Remain*Remain/Ease:T-.5*Ease;
        // An integral number of strokes closes the circuit. Crew timing
        // offsets taper to zero as the packet lies to, then rise again.
        const double Edge=T<Remain?T:Remain;
        const double Mix=Edge<Ease?Edge/Ease:1.;
        return {std::fmod(.75+83.*U/(Run-Ease)+Offset*Mix*Mix*(3.-2.*Mix),1.),0.};
    }

    inline FSample Course(const FPassage& Vessel,double Clock)
    {
        if(Vessel.Drift)
        {
            const double Phase=Clock/17.;
            return {NetX+1.37*std::sin(Phase),NetY+.62*std::cos(.61*Phase),
                    4.+6.*std::sin(Phase),0.};
        }
        if(!Vessel.Marks)return {LaunchX,LaunchY,0.,0.};
        const FMark* A=Vessel.Marks;
        const FMark* End=A+Vessel.Count-1;
        const double Time=std::fmod(Clock+Vessel.Offset,End->T);
        while(A+1<End&&(A+1)->T<=Time)++A;
        const FMark* B=A+1;
        const double Duration=B->T-A->T;
        const double T=(Time-A->T)/Duration;
        auto Fit=[T,Duration](double X0,double X1,double Dx0,double Dx1,double& Dx)
        {
            const double M=Dx0*Duration,N=Dx1*Duration;
            const double C=3.*(X1-X0)-2.*M-N,D=2.*(X0-X1)+M+N;
            Dx=(M+T*(2.*C+3.*D*T))/Duration;
            return X0+T*(M+T*(C+D*T));
        };
        double Dx,Dy;
        const double X=Fit(A->X,B->X,A->Dx,B->Dx,Dx);
        const double Y=Fit(A->Y,B->Y,A->Dy,B->Dy,Dy);
        const double Speed=std::sqrt(Dx*Dx+Dy*Dy);
        return {X,Y,Speed>.005?std::atan2(Dy,Dx)*57.29577951308232:0.,Speed};
    }
}

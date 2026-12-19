#include "YardForge.h"
#include "YardForgeTools.h"

namespace YardForge
{
FVector Nock(FName Id,double Amount)
{
    if(Id=="crossbow")return FVector(0.,31.8-30.1*Amount,3.11);
    return FVector(-2.13,-17.35-(Id=="longbow"?42.7:40.9)*Amount,5.36);
}

void Projectile(FBench& B,FName Id)
{
    const bool Bolt=Id=="bolt";
    const double H=Length(Id),R=Bolt?.58:.421;
    B.Turn({{-H,.04,Dark},{-H+.3,R,Dark},{-H+1.4,R,Flax},{H-7.,R,Wood},{H-4.,R,Dark}},
           EFinish::Timber,12);
    B.Band(-H+1.61,R+.061,.8,Blue,EFinish::Cloth,12);
    B.Band(H-7.24,R+.073,1.2,Wine,EFinish::Cloth,12);
    B.Turn({{H-6.7,R+.13,Iron},{H-6.,R+.09,Steel},{H-4.2,.43,Iron},
            {H-3.8,Bolt?.97:1.21,Steel,Bolt?.97:.38},{H-3.3,Bolt?.97:1.38,Bright,Bolt?.97:.38},
            {H,.022,Bright}},EFinish::Metal,4,UE_DOUBLE_PI*.25);
    // Helical vanes and bound quills. The cock feather carries the dye.
    const int32 Vanes=Bolt?2:3;
    for(int32 I=0;I<Vanes;++I)
    {
        B.Grid(EFinish::Cloth,10,4,false,[&](int32 J,int32 K)->FPoint
        {
            const double T=J/9.,D=K/3.,A=I*Tau/Vanes+T*.153+(Bolt?0.:.4);
            const double F=(R-.048)+D*(.33+1.376*FMath::Sin((.227+.773*T)*UE_DOUBLE_PI));
            return {{F*FMath::Cos(A),F*FMath::Sin(A),-H+2.2+(Bolt?6.8:10.8)*T+.63*D},
                K==0?Flax:I==0?Wine:J==3?Dark:0xebe1c6};
        });
    }
}

static void Stock(FBench& B)
{
    // The stock passes through both palms, narrowing at the tiller grip.
    // Raised guide rails keep the bolt clear of the serving and nut.
    constexpr double Long[]={-21.,-20.1,-18.,-13.,-8.,-5.,4.2,6.,15.,23.,32.,39.,41.};
    constexpr double Width[]={.2,2.1,2.2,1.73,1.7,1.55,1.56,2.24,2.11,1.72,1.78,2.31,2.12};
    constexpr double Deep[]={.2,3.9,3.83,2.52,1.66,1.65,1.69,2.62,2.17,1.65,1.79,2.6,2.35};
    B.Grid(EFinish::Timber,UE_ARRAY_COUNT(Long),16,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/16.;
        const double X=FMath::Sin(A),Z=FMath::Cos(A);
        const double Drop=I<3?2.55:I==3?1.36:0.;
        return {{Width[I]*FMath::Sign(X)*FMath::Sqrt(FMath::Abs(X)),Long[I],
                 Deep[I]*FMath::Sign(Z)*FMath::Sqrt(FMath::Abs(Z))-Drop},J%3?0x814025u:0xaa6740u};
    });
    for(double Sign:{-1.,1.})
    {
        B.Rod({{Sign*.89,.6,2.12},{Sign*.89,8.,2.27},{Sign*.89,25.,2.27},{Sign*.89,41.,2.27}},
            .43,Brass,EFinish::Metal,6);
        B.Stud({Sign*1.42,.43,1.07},{.55,1.38,1.35},Iron);
        B.Pin({Sign*1.96,.43,1.07},.56,Gilt);
        B.Rod({{Sign*1.1,-9.2,-.17},{Sign*1.49,-13.,.12},{Sign*1.88,-18.,-1.7}},.24,Brass);
        for(double Y:{-18.,-13.,12.,36.})
            B.Pin({Sign*(Y<0.?1.86:1.92),Y,Y<0.?-.81:.34},.39,Gilt);
    }
    B.Rod({{0.,-3.1,-1.24},{0.,-6.4,-4.89},{0.,-12.8,-5.4},{0.,-14.4,-4.72}},
        .56,Iron);
    B.Rod({{-2.1,38.,-.7},{-4.7,43.,-.95},{-5.3,50.,-1.72},{-3.8,52.4,-2.},
           {3.8,52.4,-2.},{5.3,50.,-1.72},{4.7,43.,-.95},{2.1,38.,-.7}},.55,Iron);
    for(int32 I=0;I<7;++I)
    {
        const double Y=33.6+I*.65;
        B.Rod({{-3.21,Y,1.72},{-3.11,Y,-2.13},{0.,Y,-3.62},{3.11,Y,-2.13},{3.21,Y,1.72}},
              .32,Flax,EFinish::Cloth,6);
    }
}

void LauncherStock(FBench& B,FName Id)
{
    if(Id=="crossbow"){Stock(B);return;}
    const uint32 C=Id=="longbow"?Wood:0x643622;
    B.Turn({{-14.,1.87,C},{-8.,1.69,C},{5.,1.51,C},{7.1,1.44,C},{13.9,1.91,C}},EFinish::Timber);
    B.Wrap(-6.9,5.3,1.61,Dark,Russet,11);
    B.Band(-7.2,1.97,.97);
    B.Band(5.15,1.81,.44,Gilt);
    B.Band(11.6,2.,.65);
    B.Band(-11.6,2.,.65);
    B.Stud({-1.56,0.,4.39},{.94,1.14,.36},Bronze);
}

// Both limbs and the serving share one updateable section. The nock is also
// queried by the archer's hand and the visible practice arrow. The section
// always has identical topology, including when the fingers release it.
void Spring(FBench& B,FName Id,double Amount)
{
    const bool Cross=Id=="crossbow",Long=Id=="longbow";
    const auto N=Nock(Id,Amount);
    const int32 Steps=Cross?14:22;
    for(double Sign:{-1.,1.})
    {
        auto Limb=[=](double T,double Side,double Height)
        {
            const double Bow=T*T;
            if(Cross)return FVector(Sign*(1.13+(34.9-5.38*Amount)*T),
                36.9-(5.1+18.2*Amount)*Bow+Height*(1.04-.64*T),1.1+1.6*T+Side*(1.93-1.31*T));
            const double Curl=Long?0.:18.*FMath::Pow(T,5.)-7.*FMath::Sin(UE_DOUBLE_PI*T);
            const double Sweep=Long?-20.*Bow:-16.7*Bow;
            const double Bend=(Long?31.2:25.7)*Amount*Bow;
            const double Span=(Long?74.3:54.4)-(Long?17.4:15.1)*Amount;
            const double Thickness=(Long?1.48:1.26)-.79*T;
            return FVector(Side*((Long?1.64:2.01)-1.22*T),Sweep+Curl-Bend+Height*Thickness,
                           Sign*(11.64+Span*T));
        };
        B.Grid(EFinish::Spring,Steps+1,12,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=J*Tau/12.,T=double(I)/Steps;
            const double Side=-Sign*FMath::Sin(A),Face=FMath::Cos(A);
            const uint32 C=I==1||I==Steps-3?Brass:I==2||I==Steps-4?Wine:
                I>Steps-3?Dark:Cross?Steel:J%3==0?Flax:Long?Wood:0x6e3424;
            return {Limb(T,Side,Face),C};
        });
        const FVector Tip=Limb(1.,0.,0.);
        const FVector At=Tip+FVector(0.,-.37,Cross?.42:0.);
        B.Pin(Tip,Cross?.91:.87,Brass,EFinish::Spring,8);
        const FVector Straight=At-N;
        B.Rod({N,N+Straight*.116,N+Straight*.81,At},Cross?.217:.109,Flax,EFinish::Spring,6);
        B.Rod({N,N+Straight*.078},Cross?.263:.175,Dark,EFinish::Spring,6);
        B.Rod({N+Straight*.943,At},Cross?.313:.201,Russet,EFinish::Spring,6);
        for(double T:{.12,.16,.82,.86})
        {
            TArray<FVector> Lashing;
            for(int32 I=0;I<=12;++I)
            {
                const double A=Tau*I/12.;
                Lashing.Add(Limb(T,FMath::Sin(A)*1.014,FMath::Cos(A)*1.014));
            }
            B.Rod(Lashing,.141,T>.5?Flax:Brass,EFinish::Spring,5);
        }
    }
}
}

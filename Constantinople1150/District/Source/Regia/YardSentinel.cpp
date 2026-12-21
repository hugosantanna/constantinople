#include "YardCreature.h"

// A fictional custodian. The brass eye recurs on the shield, breast and belt.
// Its owner is gone. The shell is open at the throat, elbows, waist and knees.
namespace HollowSentinel
{
using namespace YardForge;
using V=FVector;
using Q=FQuat;
using T=FTransform;
using M=EFinish;
constexpr uint32 Ash=0x202330,Black=0x15131d,Oxide=0x365f65,Patina=0x438984;
constexpr uint32 BrassEdge=0xf2cb84,OldGold=0xb8884e,Tarnish=0x745437,Pale=0xf9dfae;
constexpr uint32 Cobalt=0x223d5a,Night=0x121e34,Marrow=0x622734;
constexpr uint32 Cord=0x9c4842,Silk=0xb5a169,Clay=0x432c2d,Tallow=0x95ebf0;
constexpr double Radians=Tau/360.;
static double Sin(double A){return FMath::Sin(A);}
static double Cos(double A){return FMath::Cos(A);}
static Q Tilt(double D){return Q(V::RightVector,D*Radians);}
static Q Roll(double D){return Q(V::ForwardVector,D*Radians);}
static Q Turn(double D){return Q(V::UpVector,D*Radians);}
static double Ramp(double X,double A,double B)
{
    const double U=FMath::Clamp((X-A)/(B-A),0.,1.);
    return U*U*(3.-2.*U);
}
static V Ellipse(double R,double W,double H,double A){return V(R*Cos(A),W*Sin(A),H);}
static void Hoop(FBench& B,double H,double R,double W,double Diameter,uint32 Colour,
                 M Finish=M::Metal,int32 N=24)
{
    TArray<V> Points;
    for(int32 I=0;I<=N;++I)Points.Add(Ellipse(R,W,H,Tau*I/N));
    B.Rod(Points,.5*Diameter,Colour,Finish,6);
}
static void Rivet(FBench& B,V At,V Normal,double Size,uint32 Hue=BrassEdge,int32 N=6)
{
    const Q Axis=Q::FindBetweenNormals(V::UpVector,Normal.GetSafeNormal(1.e-8,V::UpVector));
    B.Grid(M::Metal,3,N,true,[&](int32 I,int32 J)->FPoint
    {
        const double Radius=I==0?1.:I==1?.82:.21;
        return {At+Axis.RotateVector(Ellipse(Radius,Radius,I==0?-.19:I==1?.46:.69,J*Tau/N)*Size),Hue};
    });
}

// An empty breast lined with oxidised copper. Each lamella stands proud of
// the leather backing at its lower end. Brass binding passes over the joins.
static void Cuirass(FBench& B)
{
    B.Turn({{-1,16,Black,20},{-.35,18,OldGold,22},{4,18.5,Tarnish,22.5},{12,19,Ash,23.5},
            {27,22,Ash,28.6},{39,22.4,Ash,30.3},{49,20,Ash,29},{54,16,Oxide,23},
            {58,13,BrassEdge,15.5},{57,10.6,Tarnish,12.7},{49,13,Black,17},
            {37,16,Black,25},{14,14,Black,19},{0,16,Black,20}},M::Leather,32);
    auto Plate=[](double A,double H,double D)
    {
        const double F=Ramp(H,4.,37.)-Ramp(H,38.,54.)*.41;
        return Ellipse(19.1+4.8*F+D,23.1+7.9*F+D,H,A);
    };
    constexpr int32 N=24;
    for(int32 I=0;I<5;++I)for(int32 J=0;J<N;++J)
    {
        const int32 Index=(11*I+7*J)%17;
        const double A=(J+((I&1)?.42:0.))*Tau/N;
        const double Base=2.5+I*8.63+Sin(3.*A)*.23;
        const uint32 Hue=Index==1?Patina:Index<4?Oxide:Index<9?0x58646a:0x62676c;
        B.Grid(M::Metal,5,5,false,[&](int32 R,int32 K)->FPoint
        {
            constexpr double Levels[]={-.35,.16,1.45,8.52,10.14};
            constexpr double Lift[]={.42,1.42,1.55,.28,-.27};
            const double U=K*.5-1.;
            const double L=Base+Levels[R]+(R<3?.81*U*U:0.);
            const uint32 Tint=R==1?(Index==4?Oxide:OldGold):R==0||R==4?Ash:Hue;
            return {Plate(A+U*.125,L,Lift[R]-.34*U*U),Tint,.78+.22*Cos(J*4.13+I+U*.84)};
        });
        const double H=Base+6.51;
        Rivet(B,Plate(A,H,.61),Ellipse(1,1,0,A),.61,Index==1?Tarnish:BrassEdge,5);
    }
    // Paired burgundy leather bands follow the taper up to the shoulder.
    for(double Sign:{-1.,1.})
    {
        for(int32 Side=0;Side<2;++Side)
        {
            const double A=Side?UE_DOUBLE_PI:0.;
            B.Grid(M::Leather,16,5,false,[&](int32 I,int32 J)->FPoint
            {
                const double U=I/15.;
                const double W=(J-2)*.056;
                return {Plate(A+Sign*(.92-.44*U)+W,1.+46.*U,1.95-.29*W),
                    J==0||J==4?OldGold:Marrow,.92+.08*Cos(I*1.22)};
            });
            for(int32 K=0;K<5;++K)
            {
                const double U=.11+.194*K,Az=A+Sign*(.92-.44*U);
                Rivet(B,Plate(Az,1.+46.*U,2.01),Ellipse(1,1,0,Az),.94);
            }
        }
        B.Rod({{20.,Sign*13.,46.},{16.,Sign*14.,51.},{7.,Sign*16.,54.5},
               {-6.,Sign*16.,54.5},{-17.,Sign*14.,51.},{-20.,Sign*13.,46.}},
              3.,Marrow,M::Leather,9);
        // Three narrow chains, each with a different sag, run to the seal.
        for(int32 K=0;K<3;++K)
        {
            TArray<V> Chain;
            for(int32 J=0;J<=10;++J)
            {
                const double U=J/10.;
                const double H=31.-K*3.+14.*U+K*3.*U-Sin(UE_DOUBLE_PI*U)*(2.1+K*.59);
                Chain.Add(Plate(Sign*.6*U,H,2.44+.18*Sin(U*10.)));
            }
            B.Rod(Chain,.43,K==1?Tarnish:BrassEdge,M::Metal,6);
        }
        B.Stud({20.6,Sign*17.,46.},{3.85,4.55,4.6},Tarnish,M::Metal,10);
        B.Stud({23.35,Sign*17.,46.},{1.46,3.6,3.6},OldGold,M::Metal,10);
        B.Stud({24.49,Sign*17.,46.},{.97,1.8,1.8},Patina,M::Enamel,8);
    }
    B.Stud({26.,0.,28.},{2.24,9.,9.},OldGold,M::Metal,16);
    B.Stud({27.,0.,28.},{1.8,8.2,8.2},Night,M::Enamel,16);
    for(double Sign:{-1.,1.})
        B.Rod({{28.6,-7.7,28.},{29.,-3.6,28.+Sign*3.1},{29.,0.,28.+Sign*4.1},
            {29.,3.6,28.+Sign*3.1},{28.6,7.7,28.}},.61,BrassEdge,M::Metal,6);
    B.Stud({29.,0.,28.},{1.6,2.85,3.14},Oxide,M::Enamel,10);
    B.Stud({30.28,0.,28.},{.63,.77,2.08},Tallow,M::Ice,7);
    B.Rod({{27.,0.,20.},{25.7,0.,16.},{23.2,0.,10.}},.55,BrassEdge,M::Metal,7);
    B.Stud({24.,0.,10.},{1.3,1.86,2.8},Patina,M::Enamel,7);
    Hoop(B,1.,18.5,23.,2.48,OldGold);
    Hoop(B,3.,19.,23.45,.93,BrassEdge);
    Hoop(B,52.,17.6,26.,2.3,OldGold);
    Hoop(B,54.,16.4,23.5,1.44,BrassEdge);
    Hoop(B,56.7,14.,18.8,1.06,Tarnish);
}

// The fire sits below the lip of an open lamp. Broken bronze teeth make
// a crown when seen from the ground. The raised wick survives a stagger.
static void Cresset(FBench& B)
{
    B.Turn({{-.25,10.8,Tarnish},{.4,13.4,OldGold},{3.9,14.45,Oxide},{6.6,16.8,Tarnish},
            {7.1,17.,BrassEdge},{8.8,16.5,OldGold},{8.8,14.72,Pale},
            {7.2,14.34,Oxide},{4.,11.,Black},{2.,5.6,Ash}},M::Metal,32);
    B.Turn({{2.2,.3,Black},{2.8,6.,Black},{3.8,7.,Patina},{4.55,5.,Tallow}},M::Enamel,16);
    B.Band(1.,13.52,1.24,OldGold);
    B.Band(8.1,17.55,.82,BrassEdge);
    for(int32 I=0;I<12;++I)
    {
        const double A=I*Tau/12.;
        const double Height=I==4?3.4:I%2?11.2:7.6;
        B.Grid(M::Metal,6,5,false,[&](int32 J,int32 K)->FPoint
        {
            const double U=J*.2;
            const double W=(K-2)*.5;
            const double Width=(.18+.023*Sin(U*Tau*1.65))*(1.-U*.91);
            const double R=16.2+2.51*U+.87*Cos(U*Tau+1.)-1.7*U*U-.86*W*W;
            return {Ellipse(R,R,7.66+Height*U,A+W*Width),
                (K==0||K==4)?BrassEdge:K==2?OldGold:Tarnish};
        });
        Rivet(B,Ellipse(14.83,14.83,4.55,A),Ellipse(1.,1.,.2,A),1.12,BrassEdge);
    }
}
static void Flame(FBench& B,int32 Seed)
{
    // Undulating, hollow tongues. The dark intervals between them are
    // as important as the small emissive surfaces at the core.
    for(int32 K=0;K<3;++K)
    {
        const double Phase=Tau*K/3.+Seed*1.61;
        const double Height=(Seed?24.5:34.5)-4.5*K;
        B.Grid(M::Ice,10,9,true,[&](int32 I,int32 J)->FPoint
        {
            const double U=I/9.,A=J*Tau/9.;
            const double Bend=Phase+.48*Sin(U*6.2+Phase)+U*.81;
            const double Offset=(Seed?7.6:3.4)+U*(Seed?4.3:1.8)+1.5*Sin(U*5.3);
            const double Radius=(Seed?2.23:3.48)*(1.-U*.98)*(.95+.29*Sin(U*10.));
            return {Ellipse(Offset,Offset,U*Height,Bend)+Ellipse(Radius,Radius*.76,0.,A),
                    U<.31?Tallow:U<.76?0x5dc5dfu:0x3179c2u,.97-.5*U};
        });
    }
}

// Half a dozen shield dents continue through the paint, the turned rim and
// its bronze binding. The slash across the gilding breaks the symmetry.
static void WatchShield(FBench& B)
{
    auto Board=[](double A,double U,double Lift)
    {
        const double S=Sin(A),K=Cos(A);
        const double Scar=FMath::Max(0.,1.-FMath::Abs(A-1.22)*9.6)*3.4+
            FMath::Max(0.,1.-FMath::Abs(A-4.61)*6.9)*2.64+
            FMath::Max(0.,1.-FMath::Abs(A-5.01)*8.5)*1.86;
        const double Rim=Ramp(U,.73,.986);
        const double R=(43.-Rim*(Scar+.18*Sin(31.*A)))*U;
        return V(16.3-7.*U*U+Lift-Rim*Scar*.71,R*S,R*K);
    };
    constexpr int32 N=80;
    auto Stripe=[&](double Inner,double Outer,double Lift,uint32 Colour)
    {
        B.Grid(M::Metal,3,N,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=Tau*J/N;
            return {Board(A,FMath::Lerp(Inner,Outer,.5*I),Lift+(I==1?.21:0.)),Colour,.8+.16*Sin(A*14.+Lift)};
        });
    };
    B.Grid(M::Timber,7,N,true,[&](int32 I,int32 J)->FPoint
    {
        return {Board(J*Tau/N,1.-I*.16664,-2.32),J%9?0x624637u:0x493736u};
    });
    B.Grid(M::Enamel,12,N,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/N,U=.001+I*.0908;
        const bool Field=I<9;
        const double Wear=Sin(15.*A+U*1.7)+.3*Sin(33.*A+.46*I);
        return {Board(A,U,0.),Field?J%11==0?0x30455du:0x1d354bu:Marrow,.89+.17*Wear};
    });
    B.Grid(M::Metal,7,N,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double R[]={.926,.984,1.,1.008,1.,.981,.931};
        constexpr double X[]={-2.86,-2.77,-2.45,-1.,.26,.75,.62};
        const double A=Tau*J/N;
        return {Board(A,R[I],X[I]),I==4?Steel:I==3?Tarnish:OldGold,.84+.23*Sin(19.*A)};
    });
    Stripe(.919,.94,.7,BrassEdge);
    Stripe(.761,.786,.19,OldGold);
    Stripe(.717,.725,.24,Silk);
    Stripe(.354,.385,.26,Tarnish);
    // Deliberately leave one palmette broken.
    for(int32 K=0;K<16;++K)
    {
        const double A=Tau*K/16.;
        Rivet(B,Board(A,.963,.65),V::ForwardVector,1.01,K==3?Oxide:Steel);
        Rivet(B,Board(A,.848,.28),V::ForwardVector,.72,BrassEdge);
        B.Grid(M::Metal,5,5,false,[&](int32 I,int32 J)->FPoint
        {
            const double U=I*.25;
            const double W=(J-2)*.5;
            constexpr double Breadth[]={.087,.15,.07,.046,.01};
            return {Board(A+W*Breadth[I],.302+(K==12?.26:.392)*U,.55+.44*(1.-W*W)),
                    J==2?BrassEdge:K%2?0xab6e48u:Oxide,.91+.09*W};
        });
        for(double Side:{-1.,1.})
        {
            TArray<V> Flourish;
            for(int32 I=0;I<6;++I)
            {
                const double U=I*.2;
                Flourish.Add(Board(A+Side*(.065+.082*U),.788+.077*Sin(U*2.63),.56));
            }
            B.Rod(Flourish,.44,OldGold,M::Metal,5);
        }
    }
    // A socketed eye over the dished boss, echoed at much smaller scale on
    // the chest. High relief keeps its outline readable in grazing light.
    B.Grid(M::Metal,8,36,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Radii[]={.006,4.,7.,8.,10.5,12.2,13.8,14.};
        constexpr double Depths[]={9.1,8.82,8.,6.31,5.46,2.15,1.75,.48};
        const double A=J*Tau/36.;
        return {{16.13+Depths[I],Radii[I]*Sin(A),Radii[I]*Cos(A)},
            I==5?Pale:I>5?OldGold:Oxide};
    });
    for(double Side:{-1.,1.})
    {
        TArray<V> Lid;
        for(int32 I=-10;I<=10;++I)
        {
            const double U=I*.1;
            Lid.Emplace(26.-6.28*U*U,13.91*U,Side*6.3*(1.-U*U));
        }
        B.Rod(Lid,1.18,OldGold,M::Metal,7);
    }
    B.Stud({25.75,0.,0.},{2.5,4.86,5.72},Night,M::Enamel,12);
    B.Stud({27.6,0.,0.},{1.54,1.39,4.03},Tallow,M::Ice,9);
    // Each slash follows the curved front and falls short of the rim.
    for(int32 I=0;I<5;++I)
    {
        const double A=I<3?4.71+.078*I:1.27+.034*(I-4);
        TArray<V> Scratch;
        for(int32 J=0;J<=5;++J)
        {
            const double U=J*.2;
            Scratch.Add(Board(A-U*.59,.957-U*(.45-.047*I),1.15-.54*U));
        }
        B.Rod(Scratch,.09,I==2?Clay:Steel,M::Metal,4,{.31,.48,.28,.36,.19,.03});
    }
    for(double Side:{-1.,1.})
    {
        TArray<V> Brace;
        for(int32 I=-7;I<=7;++I)
        {
            const double Y=I*4.7,Z=Side*14.8;
            Brace.Emplace(13.25-7.*(Y*Y+Z*Z)/(43.*43.),Y,Z);
        }
        B.Rod(Brace,1.08,OldGold,M::Metal,7);
        for(int32 I:{1,5,9,13})Rivet(B,Brace[I]-V(1.09,0.,0.),V(-1.,0.,0.),1.09,Iron);
        B.Rod({{0.,0.,Side*8.7},{1.,0.,Side*12.4},{7.,0.,Side*14.1},{13.,0.,Side*14.8}},
              1.91,Tarnish,M::Metal,11);
    }
    B.Wrap(-9.3,9.3,2.,Clay,Marrow,5);
}

// The head centre is 70 cm from the gripping fingers. Each blade is a
// folded leaf of iron with a broad shoulder and a separate striking edge.
static void Mace(FBench& B)
{
    B.Turn({{-11.1,.22,Tarnish},{-10.9,2.86,OldGold},{-10.35,3.37,Oxide},
            {-9.82,3.31,BrassEdge},{-9.63,2.84,Tarnish},{-9.5,2.47,Iron},
            {-8.5,1.97,Dark},{53.1,2.64,Iron},{54.5,2.91,Steel},
            {56.9,4.31,OldGold},{61.,4.58,Tarnish},{63.,5.01,Steel},
            {78.,5.11,Iron},{80.,5.4,OldGold},{83.,3.7,Tarnish},
            {84.5,2.24,Steel},{86.,.08,Bright}},M::Metal,14);
    B.Wrap(-8.39,14.7,2.34,Marrow,Cord,8);
    B.Band(-8.55,2.81,1.3,OldGold,M::Metal,14);
    B.Band(14.68,2.83,1.7,OldGold,M::Metal,14);
    for(int32 K=0;K<7;++K)
    {
        const double A=Tau*K/7.;
        B.Rod({Ellipse(2.24,2.24,16.,A),Ellipse(2.67,2.67,53.3,A)},.19,OldGold,M::Metal,5);
        B.Grid(M::Metal,9,7,false,[&](int32 I,int32 J)->FPoint
        {
            constexpr double H[]={55.,58.,62.,67.,73.,77.,79.,80.,81.};
            constexpr double R[]={4.29,6.27,9.5,12.85,13.55,13.52,11.,6.5,4.8};
            constexpr double Radius[]={0.,.26,.57,1.,.57,.26,0.};
            constexpr double Width[]={-.324,-.188,-.083,0.,.083,.188,.324};
            const double S=FMath::Lerp(3.76,R[I],Radius[J]);
            const double Wear=K==2&&I==5&&J==3?1.15:0.;
            return {Ellipse(S-Wear,S-Wear,H[I],A+Width[J]),
                J==3?Steel:J==2||J==4?0x6e7784u:Oxide,.78+.21*Sin(K+J*.88)};
        });
        Rivet(B,Ellipse(5.16,5.16,69.,A+Tau/14.),Ellipse(1.,1.,0.,A+Tau/14.),1.31,OldGold);
    }
    B.Band(51.73,3.16,1.23,OldGold,M::Metal,14);
    B.Band(54.6,3.81,1.03,BrassEdge,M::Metal,14);
    B.Band(60.14,4.99,1.04,BrassEdge,M::Metal,14);
    B.Band(80.,5.52,1.06,BrassEdge,M::Metal,14);
    B.Band(-10.36,3.47,.54,BrassEdge,M::Metal,14);
}

// Each glove wraps the shaft about local +Z. The thumb crosses the
// lower two knuckles. A separate leather palm meets the wrist socket.
static void Gauntlet(FBench& B,double Side)
{
    B.Stud({-3.71,Side*2.4,-.21},{3.6,3.83,7.88},Clay,M::Leather,10);
    B.Stud({-4.46,Side*3.04,.35},{2.71,3.76,6.33},Oxide,M::Metal,11);
    for(int32 I=0;I<4;++I)
    {
        const double H=4.99-I*3.28;
        B.Rod({{-5.2,Side*3.7,H+.29},{-2.,Side*4.2,H},{1.1,Side*3.7,H},
               {3.48,Side*1.45,H-.23},{3.42,-Side*1.28,H-.64},{2.1,-Side*2.74,H-.79}},
              1.72,Iron,M::Metal,8,{1.37,1.87,1.77,1.55,1.43,1.07});
        B.Stud({-.88,Side*4.52,H+.45},{2.13,1.41,1.33},I==0?OldGold:Steel,M::Metal,6);
        Rivet(B,{3.97,Side*1.76,H-.19},V(1.,Side*.52,0.),.61,BrassEdge);
    }
    B.Rod({{-4.28,0.,4.79},{-2.5,-Side*3.4,3.63},{.65,-Side*4.86,2.11},
           {2.4,-Side*4.58,-.64},{4.32,-Side*1.72,-1.86}},1.86,OldGold,M::Metal,8,
          {2.35,2.54,2.15,1.74,1.42});
    B.Stud({-4.61,Side*4.43,1.17},{2.63,1.93,2.76},Tarnish,M::Metal,7);
}

static void Pauldron(FBench& B,double Side)
{
    // Three stepped lames with a flared outside edge. They share one
    // rigid cap. The upper arm can rotate underneath without stretching it.
    for(int32 I=0;I<3;++I)
    {
        const double Z=-10.8+I*6.;
        B.Grid(M::Metal,5,28,true,[&](int32 J,int32 K)->FPoint
        {
            constexpr double Lift[]={1.37,0.,.56,1.72,7.85};
            constexpr double Reach[]={-1.,-.08,.27,.22,-2.13};
            const double A=K*Tau/28.,Outside=.5+.5*Side*Sin(A);
            const double D=15.86+Reach[J]-I*.98;
            const double H=Z+Lift[J]-Outside*2.32+.57*Cos(A*7.);
            return {Ellipse(D,D*(.91+.27*Outside),H,A),
                    J==1?OldGold:J==2?BrassEdge:I%2?0x54616bu:0x43505bu,.93+.07*Sin(6.*A)};
        });
    }
    B.Turn({{5.,12.,Tarnish},{6.1,13.,Iron},{8.6,12.4,Oxide},
            {12.32,8.4,0x507374},{13.51,5.,OldGold},{14.3,.22,BrassEdge}},M::Metal,28);
    B.Band(7.,13.21,.92,OldGold,M::Metal,24);
    for(int32 I=0;I<10;++I)
    {
        const double A=I*Tau/10.;
        B.Rod({Ellipse(12.91,12.91,7.12,A),Ellipse(11.92,11.92,9.6,A),
               Ellipse(8.04,8.04,12.7,A),Ellipse(4.,4.,13.96,A)},.44,OldGold,M::Metal,5);
        Rivet(B,Ellipse(15.,16.,-4.2,A),Ellipse(1.,1.,0.,A),.87,BrassEdge);
    }
    B.Stud({13.9,Side*3.5,-.72},{2.37,4.7,4.96},OldGold,M::Metal,10);
    B.Stud({15.8,Side*3.8,-.68},{.86,3.02,3.32},Cobalt,M::Enamel,8);
    B.Stud({16.23,Side*3.8,-.68},{.72,1.63,2.68},Patina,M::Enamel,8);
}

// Arm and leg shells are drawn along +Z, from proximal to distal.
// The returned interior lips remain visible through the empty joints.
static void Upper(FBench& B,bool Thigh)
{
    const double S=Thigh?1.32:1.;
    const double End=Thigh?41.2:34.25;
    B.Turn({{4.,6.1*S,Black},{3.3,7.78*S,Tarnish},{5.,9.01*S,Cobalt},
            {13.,9.4*S,Night},{End-5.,7.9*S,Cobalt},
            {End-1.,7.74*S,Oxide},{End,7.42*S,OldGold},{End,5.8*S,BrassEdge},
            {End-2.5,5.71*S,Ash},{6.,6.1*S,Black}},M::Metal,16);
    for(int32 I=0;I<10;++I)
    {
        const double A=Tau*I/10.;
        B.Grid(M::Metal,5,4,false,[&](int32 J,int32 K)->FPoint
        {
            const double U=K/3.-.5;
            constexpr double Radii[]={9.7,9.88,8.71,8.54,8.07};
            const double H=J==0?10.:J==1?12.:J==2?End-9.:J==3?End-5.91:End-4.14;
            const double W=Radii[J]*S-U*U;
            return {Ellipse(W,W,H-U*U*4.04,A+U*.576),J==3?OldGold:I%3?0x59616du:Oxide};
        });
        Rivet(B,Ellipse(8.53*S,8.53*S,End-7.74,A),Ellipse(1.,1.,0.,A),.65);
    }
    B.Band(End-1.26,7.95*S,1.49,OldGold,M::Metal,16);
}

static void Lower(FBench& B,bool Shin)
{
    const double L=Shin?45.22:30.85,Wide=Shin?10.42:9.43,End=Shin?7.43:6.3;
    B.Turn({{6.,Wide-2.,Black},{3.42,Wide-2.,Tarnish},{3.,Wide,OldGold},{5.6,Wide+.3,Oxide},
            {9.7,Wide,Iron},{L-4.8,End,Iron},{L-.47,End+.13,OldGold},
            {L,End-.33,BrassEdge},{L,End-2.,Black},{7.,Wide-2.,Black}},M::Metal,18);
    B.Band(5.8,Wide+.69,1.48,OldGold,M::Metal,18);
    B.Band(L-2.8,End+.55,1.5,OldGold,M::Metal,18);
    B.Band(L-5.,End+.37,.72,BrassEdge,M::Metal,18);
    for(int32 J=0;J<8;++J)
    {
        const double Az=J*Tau/8.;
        const double Mid=FMath::Lerp(Wide,End,.28);
        B.Rod({Ellipse(Wide,Wide,6.,Az),Ellipse(Wide,Wide,10.,Az),
               Ellipse(Mid,Mid,6.+L*.28,Az),Ellipse(End,End,L-4.,Az)},.58,
               J%2?0x8694a1u:OldGold,M::Metal,6,{.71,.78,.5,.32});
        Rivet(B,Ellipse(Wide+.11,Wide+.11,8.47,Az),Ellipse(1.,1.,0.,Az),.72);
    }
    // Fluted front ridge and a raised almond-shaped poleyn.
    B.Grid(M::Metal,8,9,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=I/7.,W=(J-4)/4.;
        const double R=FMath::Lerp(Wide+.83,End+.51,U)+1.53*(1.-FMath::Abs(W));
        const double Height=(6.-(Shin?10.6:6.88)*(1.-W*W))*(1.-U)+(L-5.-4.*W*W)*U;
        return {Ellipse(R,R,Height,W*(.86-U*.44)),J==0||J==8||J==4?OldGold:Oxide};
    });
    B.Stud({Wide+.49,0.,5.94},{2.47,4.8,6.1},Tarnish,M::Metal,9);
    B.Stud({Wide+2.1,0.,6.36},{1.52,3.4,4.04},OldGold,M::Metal,9);
    B.Stud({Wide+3.18,0.,6.53},{.91,1.61,2.8},Marrow,M::Enamel,7);
}
static void Boot(FBench& B)
{
    // Modelled to an ankle pivot 10 cm above a flat, leather sole.
    constexpr double Height[]={-9.96,-9.56,-7.62,-7.2,-3.8,.12,3.61,7.2,9.6,9.7,7.2};
    constexpr double Heel[]={-9.,-10.,-10.,-9.67,-9.2,-8.5,-7.8,-7.6,-7.6,-6.,-6.};
    constexpr double Toe[]={22.,23.,23.8,24.,24.61,23.7,14.7,8.53,7.3,6.,6.};
    constexpr double Half[]={6.47,7.36,7.78,7.88,8.4,8.5,7.98,7.61,7.8,6.1,6.};
    B.Grid(M::Leather,11,24,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/24.,Tread=.5+.5*Cos(A);
        const double X=FMath::Lerp(Heel[I],Toe[I],Tread);
        const double Up=I<6?2.54*Ramp(X,15.,24.):0.;
        return {{X,Half[I]*Sin(A)*(1.+.16*Cos(A)),Height[I]+Up},I<4?Black:Clay};
    });
    for(int32 I=0;I<4;++I)
    {
        const double U=I/3.;
        B.Grid(M::Metal,4,13,false,[&](int32 K,int32 J)->FPoint
        {
            const double A=J*UE_DOUBLE_PI/12.;
            const double W=FMath::Lerp(8.87,5.74,U*U);
            const double H=12.23-5.67*U;
            const double X=4.+I*4.76+K*2.05+Sin(A)*.52;
            return {{X,W*Cos(A),H*Sin(A)-2.3-.8*K},K==2?OldGold:I%2?0x607079u:Iron};
        });
    }
    B.Band(8.08,8.2,2.,OldGold,M::Metal,16);
    B.Grid(M::Metal,6,13,false,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Rise[]={-6.3,-5.85,-5.,.14,4.15,5.};
        constexpr double Guard[]={10.28,10.72,10.35,9.2,8.53,8.35};
        const double V0=(J-6)/6.;
        const double A=UE_DOUBLE_PI+1.37*V0;
        return {Ellipse(Guard[I],8.47,Rise[I]+(I>=3?2.56*(1.-V0*V0):0.),A),
                I==1||I==5?OldGold:J==6?Oxide:Iron};
    });
}

static void Belt(FBench& B)
{
    B.Turn({{-.4,16.4,Black,19.2},{-1.,20.2,OldGold,24.6},{.3,21.74,Clay,25.7},
            {4.,21.5,Marrow,25.4},{11.2,19.4,Marrow,23.6},{12.,18.78,OldGold,23.31},
            {11.2,15.1,Dark,18.6},{-.4,16.4,Black,19.2}},M::Leather,32);
    Hoop(B,.63,21.83,25.77,1.82,OldGold);
    Hoop(B,11.23,19.61,23.61,1.62,BrassEdge);
    for(int32 I=0;I<16;++I)
    {
        const double A=I*Tau/16.;
        Rivet(B,Ellipse(21.,25.,6.,A),Ellipse(1.,1.,.1,A),1.28,BrassEdge);
        B.Rod({Ellipse(21.,25.1,1.,A+.05),Ellipse(21.42,25.6,5.,A+.14),
               Ellipse(20.3,24.52,10.4,A+.05)},.33,OldGold,M::Metal,5);
    }
    B.Stud({20.91,0.,5.31},{2.45,8.1,6.92},OldGold,M::Metal,12);
    B.Stud({22.32,0.,5.47},{2.31,6.6,5.4},Night,M::Enamel,12);
    B.Stud({23.98,0.,5.4},{1.42,3.31,3.93},Oxide,M::Enamel,9);
    B.Stud({25.09,0.,5.34},{.76,1.07,2.41},BrassEdge,M::Metal,8);
}

// Four separate gores pivot at the waist. The leading pair follow the
// thighs. The rear pair trail them. Outer drops are longer and bluer.
static void Tasset(FBench& B,double Side,bool Rear)
{
    const double A0=Rear?UE_DOUBLE_PI:0.;
    auto Fall=[&](double T0,double W)
    {
        const double A=A0+Side*(Rear?-1.:1.)*(.054+W*1.478);
        const double Pleat=1.26*Sin(W*24.+.47*T0)+.41*Sin(13.*T0+W);
        const double R=21.1+T0*(Rear?13.:10.61)+Pleat;
        const double H=((Rear?55.:42.)+W*10.+2.5*Sin(W*11.+Side)+1.8*Sin(W*25.))*T0;
        return Ellipse(R,R+5.+2.*T0,-H,A);
    };
    B.Grid(M::Cloth,14,19,false,[&](int32 I,int32 J)->FPoint
    {
        constexpr double H[]={0.,.10,.2,.3,.4,.5,.6,.7,.8,.854,.865,.892,.903,1.};
        const double W=J/18.;
        return {Fall(H[I],W),J==0||J==18||I==10||I==11?Silk:J<9?Marrow:Cobalt,.87+.16*Cos(24.*W+I*.066)};
    });
    for(int32 I=0;I<5;++I)
    {
        const double W=.103+I*.198;
        const double U=.49+.13*Sin(1.4*I);
        B.Grid(M::Leather,6,4,false,[&](int32 J,int32 K)->FPoint
        {
            const double T0=U*J*.2;
            auto At=Fall(T0,W+(K-1.5)*.052);
            At.X*=1.058;At.Y*=1.058;
            At.Z-=K==1||K==2?1.8*T0:0.;
            return {At,J==5?Tarnish:I%2?Night:0x63393au,.82+.17*Sin(2.*K)};
        });
        auto At=Fall(U-.07,W);
        At.X*=1.069;At.Y*=1.069;
        Rivet(B,At,V(At.X,At.Y,0.),1.12,OldGold);
    }
}

static void Mantle(FBench& B,double Side)
{
    // Pleats leave the back at shoulder level. Differing cut lengths on
    // alternate folds produce a torn silhouette without alpha textures.
    B.Grid(M::Cloth,19,24,false,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Hem[]={.844,.85,.864,.87,.93,1.};
        const double U=I<13?I/15.:Hem[I-13],W=J/23.;
        const double Fold=Cos(23.*W+2.*U+.34*Sin(U*8.));
        const double Rip=(J%5==3?8.:0.)+(J%7==5?11.:0.)+(J==9?13.:0.);
        const double X=-18.6-16.2*Ramp(U,0.,.4)-12.7*U*U+5.48*W*W+
            Fold*(2.1+1.7*U)+1.84*Sin(5.27*U+W);
        const double Length=124.+Side*6.54+9.*Sin(W*8.25+Side)-9.*W*W;
        const double H=2.-U*Length+Rip*Ramp(U,.86,1.);
        const uint32 Color=J==22||J==2||I==14||I==15?Silk:J==0||J==23?Marrow:J>17?Cobalt:Night;
        return {{X,Side*(W*(32.+10.*U)-2.+(J==0?6.*U:0.)),H},Color,.84-.21*Fold};
    });
}

// The performer uses four two-link chains. The direction of a bend is
// fixed by a pole, so a winding shoulder cannot reverse the elbow. Each
// piece spans its own sockets, leaving the dark gaps modelled above.
static V Hinge(V From,V To,V Pole,double LengthA,double LengthB,double Floor=-1000.)
{
    const V Dir=(To-From).GetSafeNormal(1.e-8,V::DownVector);
    const double D=FMath::Clamp(V::Dist(From,To),FMath::Abs(LengthA-LengthB)+.13,LengthA+LengthB-.13);
    const double Along=(D*D+LengthA*LengthA-LengthB*LengthB)/(2.*D);
    const double Across=FMath::Sqrt(FMath::Max(.01,LengthA*LengthA-Along*Along));
    const V Centre=From+Dir*Along;
    V Axis=V::VectorPlaneProject(Pole,Dir).GetSafeNormal(1.e-8,V::ForwardVector);
    if(Centre.Z+Axis.Z*Across<Floor)
    {
        // Keep the kneecap on the stones while the ankle folds out. The
        // allowed joint positions form a circle in the plane normal to Dir.
        const V Up=V::VectorPlaneProject(V::UpVector,Dir).GetSafeNormal();
        const V Flat=V::CrossProduct(Up,Dir);
        const double Rise=FMath::Clamp((Floor-Centre.Z)/FMath::Max(.01,Across*Up.Z),-1.,1.);
        Axis=Up*Rise+Flat*(FMath::Sign(V::DotProduct(Flat,Axis))*FMath::Sqrt(1.-Rise*Rise));
    }
    return Centre+Axis*Across;
}
static T Span(V A,V B,V Face,double Length)
{
    const V D=(B-A).GetSafeNormal(1.e-8,V::DownVector);
    const Q Base=Q::FindBetweenNormals(V::UpVector,D);
    const V Ref=Base.GetAxisX();
    const V Out=V::VectorPlaneProject(Face,D).GetSafeNormal(1.e-8,Ref);
    const double Twist=FMath::Atan2(V::DotProduct(V::CrossProduct(Ref,Out),D),V::DotProduct(Ref,Out));
    return T(Q(D,Twist)*Base,A,V(1.,1.,V::Dist(A,B)/Length));
}

// All envelopes use the simulation's contact tick. Keeping the hand
// target independent from the torso gives each swing a planted recovery.
struct FAct
{
    bool Heavy;
    double Chamber,Deliver,Follow,Drive,Cast,Reel,Flinch,Dodge,Brace,Walk;
    double Kneel,Spill,Settle,Pulse,Sway,Gap,Load,Step,Spring;
    explicit FAct(const FCritterPose& P)
    {
        Heavy=P.SwingKind()=="heavy";
        const bool Strike=Heavy||P.SwingKind()=="light";
        // Set the shield foot, turn the cuirass, then let the mace overtake
        // the elbow. The club is still travelling at the instant of contact.
        const double Wind=Heavy?.55:.44;
        const double U=FMath::Clamp((P.Before-Wind)/(1.-Wind),0.,1.);
        const double Sweep=U*U*(1.76-.76*U);
        Chamber=Strike?Ramp(P.Before,0.,Wind)*(1.-Sweep):0.;
        Deliver=Strike?Sweep*(1.-Ramp(P.After,.09,.96)):0.;
        Follow=Strike?(1.-FMath::Square(1.-FMath::Min(1.,P.After/.21)))*(1.-Ramp(P.After,.21,.59)):0.;
        Spring=Strike?Ramp(P.After,.21,.45)*(1.-Ramp(P.After,.49,.9))*P.StrokeWeight():0.;
        Load=Strike?Ramp(P.Before,.0,.34)*(1.-Ramp(P.Before,.41,.79))*P.StrokeWeight():0.;
        Step=Strike?(Ramp(P.Before,.39,.58)*(1.-Ramp(P.Before,.62,.86))+
             .73*Ramp(P.After,.24,.49)*(1.-Ramp(P.After,.51,.79)))*P.StrokeWeight():0.;
        Chamber*=P.StrokeWeight();Deliver*=P.StrokeWeight();Follow*=P.StrokeWeight();
        Drive=P.Action=="bash"?Ramp(P.Before,.08,1.)*(1.-Ramp(P.After,.05,.86)):0.;
        Cast=P.Action=="cast"?Ramp(P.Before,0.,.82)*(1.-Ramp(P.After,.08,.94)):0.;
        Reel=P.Action=="stagger"?Ramp(P.Progress,0.,.19)*(1.-Ramp(P.Progress,.27,.92)):0.;
        Flinch=FMath::Max(P.Action=="hit"?Sin(UE_DOUBLE_PI*P.Progress):0.,P.Hit);
        Dodge=P.Action=="dodge"?Sin(UE_DOUBLE_PI*P.Progress):0.;
        Brace=P.Guard*(1.-Deliver)*(1.-Chamber);
        Kneel=Ramp(P.Down,.015,.49);
        Spill=Ramp(P.Down,.28,.73);
        Settle=Ramp(P.Down,.66,.79)*(1.-Ramp(P.Down,.82,1.));
        Pulse=Sin(2.11*P.Time);
        Walk=P.Move*(1.-Kneel);
        Sway=Sin(P.Stride)*Walk;
        Gap=P.Gap>0.?P.Gap:142.;
    }
};
static void Legs(FYardCreature& C,const FCritterPose& P,const FAct& A,V Hip,Q Waist,double Side)
{
    const bool R=Side>0.;
    const double Phase=FMath::Frac(P.Stride/Tau+(R?0.:.5));
    const double PassTime=FMath::Max(0.,Phase*2.-1.);
    const double Reach=(.25-Phase+Ramp(PassTime,0.,1.))*FUndeadMotion::Cycle(142.,P.Strafe)*A.Walk;
    const double Pass=Sin(UE_DOUBLE_PI*PassTime);
    const double Lift=Pass*Pass*A.Walk;
    const double Step=R?0.:A.Step*(1.-A.Walk);
    const V Socket=Hip+Waist.RotateVector({0.,Side*13.,2.});
    const double Bank=FMath::Abs(P.Strafe)*A.Walk;
    const double Stance=12.5+7.*A.Brace+9.*A.Drive+(R?0.:8.9*A.Deliver)-8.*A.Walk+8.5*Bank;
    V Foot={-Side*Stance+Reach*P.Forward,Side*(18.8+5.4*A.Dodge+6.2*Bank)+
            FMath::Clamp(Reach*P.Strafe,-26.,26.),10.+Lift*(11.2+4.*A.Dodge)+4.24*Step};
    Foot=FMath::Lerp(Foot,V(-11.+Side*5.,Side*41.,10.),A.Kneel);
    double Yaw=Side*(R?17.:7.)+Side*106.*A.Kneel;
    C.Motion.Plant(R,FMath::Max(Lift,Step),A.Kneel,Foot,Yaw);
    const Q Sole=Turn(Yaw)*Tilt((18.1-32.7*PassTime)*Lift*P.Forward);
    const V Goal=(V(31.3+Side*3.,Side*26.5,13.5)-Socket).GetSafeNormal();
    const V Pole=FMath::Lerp(V(1.,Side*.18,-.24),Goal,A.Kneel);
    const V Knee=Hinge(Socket,Foot,Pole,48.,49.,14.52);
    const V Face=Sole.GetAxisX();
    C.Part(R?"ThighR":"ThighL",Span(Socket,Knee,V(1.,Side*.26,0.),48.),[](FBench& B){Upper(B,true);});
    C.Part(R?"ShinR":"ShinL",Span(Knee,Foot,Face,49.),[](FBench& B){Lower(B,true);});
    C.Part(R?"ShoeR":"ShoeL",T(Sole,Foot),Boot);
    // Front panels swing with a lifted knee, rear panels follow the
    // planted leg. During the fall the hems concertina onto the paving.
    for(bool Rear:{false,true})
    {
        const double Angle=Rear?7.5+5.7*A.Walk+Side*6.*A.Sway:
            -11.1-17.2*Lift-11.2*A.Kneel-.32*Reach*P.Forward;
        const Q Swing=Waist*Tilt(Angle)*Roll(Side*(1.5+4.*Lift));
        const V Scale(1.,1.,1.-.61*A.Kneel);
        const auto Label=Rear?(R?"SkirtBackR":"SkirtBackL"):(R?"SkirtR":"SkirtL");
        C.Part(Label,T(Swing,Hip+V(0.,0.,5.37),Scale),[Side,Rear](FBench& B){Tasset(B,Side,Rear);});
    }
}

static T ArmSpan(V From,V To,Q Alignment)
{
    const V D=(To-From).GetSafeNormal(1.e-8,V::DownVector);
    const Q Facing=Q::FindBetweenNormals(Alignment.GetAxisZ(),D)*Alignment;
    return T(Facing,From);
}

static Q Arm(FYardCreature& C,const FAct& A,V Shoulder,V& Grip,Q Rotation,double Side)
{
    const bool R=Side>0.;
    const double Push=FMath::Max(A.Drive,A.Brace);
    // Keep the elbow pole outside the cone traced by the wrist. A
    // retracted shield alongside a charging shoulder points down and back.
    const V ElbowBias=R?V(-1.28,1.2,-.43+(A.Heavy?1.54:.78)*A.Deliver):
                          V(-1.7+1.83*Push,-.72-1.15*Push,-.49);
    const V Pole=FMath::Lerp(ElbowBias,V(-1.,Side*1.63,.32),A.Spill);
    if(R)
    {
        // Roll the grip around the shaft toward the approaching forearm.
        // The flanges follow the same rotation as the closed fingers.
        const V Shaft=Rotation.GetAxisZ();
        const V Back=Rotation.RotateVector(V(-7.61,2.4,0.)).GetSafeNormal();
        const V Bend=Hinge(Shoulder,Grip,Pole,39.,39.);
        const V Palm=V::VectorPlaneProject(Bend-Grip,Shaft);
        // As the shaft crosses the forearm axis, the roll becomes
        // ambiguous. Relax into a neutral grip through that crossing.
        const double Spin=FMath::Atan2(V::DotProduct(V::CrossProduct(Back,Palm),Shaft),
                                       FMath::Max(11.,V::DotProduct(Back,Palm)));
        Rotation=Q(Shaft,Spin)*Rotation;
    }
    const V Inset=Rotation.RotateVector(V(R?-9.75:-7.61,Side*2.4,R?-3.24:.5));
    V Wrist=Grip+Inset;
    const V Line=Wrist-Shoulder;
    const double Distance=Line.Size();
    if(Distance>77.58)Wrist=Shoulder+Line*(77.58/Distance);
    Grip=Wrist-Inset;
    const V Elbow=Hinge(Shoulder,Wrist,Pole,39.,39.);
    C.Part(R?"ArmR":"ArmL",ArmSpan(Shoulder,Elbow,Roll(-90.*Side)),[](FBench& B){Upper(B,false);});
    C.Part(R?"CuffR":"CuffL",ArmSpan(Elbow,Wrist,Tilt(90.)*Turn(90.*Side)),[](FBench& B){Lower(B,false);});
    C.Part(R?"GauntletR":"GauntletL",T(Rotation,Grip),[Side](FBench& B){Gauntlet(B,Side);});
    return Rotation;
}

static void MaceArm(FYardCreature& C,const FCritterPose& P,const FAct& A,V Shoulder)
{
    const double Load=A.Chamber,Strike=A.Deliver;
    const double Reach=FMath::Clamp(A.Gap,103.,176.);
    const double Extended=Ramp(Reach,114.,176.);
    // A short cut sweeps the opponent's near shoulder. Bring an overhead
    // blow closer to the centre line, catching the upper rim of a guard.
    const double Block=P.Stop.Weight();
    const double Aim=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(P.Stop.At.Y-48.,
        FMath::Max(24.,P.Stop.At.X-24.))),-67.,-12.);
    const double Az=FMath::Lerp(A.Heavy?-45.+30.*Extended:-39.+16.*Extended,Aim,Block);
    const double Pitch=FMath::Lerp(A.Heavy?-15.:-6.4,A.Heavy?-24.:-12.,Block);
    const Q Impact=Turn(Az)*Tilt(90.-Pitch);
    const V Natural(Reach-(A.Heavy?20.5:16.3),A.Heavy?7.6:15.8,A.Heavy?142.:124.5);
    const V Catch=Natural+((P.Stop.At-Natural).GetClampedToMaxSize(65.)*Block);
    const V AtContact=Catch-Impact.GetAxisZ()*70.;
    V Hand(25.+6.3*A.Pulse+8.1*A.Sway-12.4*A.Brace,49.4+3.6*A.Sway+6.*A.Brace,
           112.5+2.41*A.Pulse+9.*A.Brace-4.*A.Walk);
    Hand+=V(-12.*A.Drive-18.*A.Reel,11.*A.Flinch+7.2*A.Dodge,6.*A.Reel-8.*A.Dodge);
    Hand=FMath::Lerp(Hand,V(45.,44.,179.),A.Cast);
    const V Wind=A.Heavy?V(-4.,46.,206.):V(-7.,71.,152.);
    Hand=Hand*(1.-Load-Strike)+Wind*Load+AtContact*Strike;
    const double Blocked=Block*A.Follow;
    Hand+=V(2.1,-2.8,A.Heavy?-7.8:-2.1)*A.Follow+V(-8.,3.4,11.)*Blocked+
          V(-4.9,3.,3.3)*A.Spring;
    Hand=FMath::Lerp(Hand,V(12.,54.,70.),A.Kneel);
    Hand=FMath::Lerp(Hand,V(48.,48.,11.+2.83*A.Settle),A.Spill);
    const double Hilt=1.-Load-Strike;
    double Bearing=(22.+6.*A.Pulse+9.*A.Reel)*Hilt+(A.Heavy?1.:119.)*Load+Az*Strike;
    double Elevation=(66.+2.2*Sin(P.Time*1.72)+7.1*A.Brace-32.*A.Cast)*Hilt+
        (A.Heavy?143.:19.)*Load+Pitch*Strike;
    Bearing-=(A.Heavy?7.4:16.6)*A.Follow-8.1*Blocked;
    Elevation+=(A.Heavy?-11.2:-3.6)*A.Follow+19.7*Blocked+5.3*A.Spring;
    Bearing=FMath::Lerp(Bearing,48.,A.Kneel);
    Elevation=FMath::Lerp(Elevation,36.,A.Kneel);
    Elevation=FMath::Lerp(Elevation,3.6+4.6*A.Settle,A.Spill);
    const Q Sweep=Turn(Bearing)*Tilt(90.-Elevation)*Turn(-17.+19.*Strike);
    const Q Swing=Arm(C,A,Shoulder,Hand,Sweep,1.);
    C.Part("Mace",T(Swing,Hand),Mace);
    C.Socket("hand",Hand);
    C.Socket("weapon",Hand+Swing.GetAxisZ()*70.);
    C.Socket("tip",Hand+Swing.GetAxisZ()*83.);
}
static void ShieldArm(FYardCreature& C,const FAct& A,V Shoulder)
{
    const double Raise=A.Brace;
    const double Push=A.Drive;
    const double Away=A.Deliver+.51*A.Chamber;
    V Hand(35.-21.*Away+7.*A.Sway-11.*A.Reel+8.6*A.Load,-54.-12.*Away-6.*A.Dodge,
           126.-4.*A.Pulse-9.*Away-14.*A.Reel-8.*A.Dodge+7.5*A.Load-4.9*A.Follow);
    // Tuck a raised shield in a clinch. The projecting boss should
    // stay outside the resident's chest when the feet almost meet.
    const double Tuck=1.-Ramp(A.Gap,94.,132.);
    Hand=FMath::Lerp(Hand,V(53.-20.*Tuck,-14.4+6.*Tuck,135.),Raise);
    // The dished face and boss add another 29 cm beyond the fingers.
    Hand=FMath::Lerp(Hand,V(FMath::Clamp(A.Gap-49.,46.,93.),-5.2,121.),Push);
    Hand=FMath::Lerp(Hand,V(68.,-64.,57.),A.Kneel);
    Hand=FMath::Lerp(Hand,V(81.,-91.,15.2+1.9*A.Settle),A.Spill);
    const double Bearing=FMath::Lerp((-27.-18.*Away+15.*Raise)*(1.-Push),-21.,A.Kneel);
    const double Pitch=FMath::Lerp(-6.4+5.2*Raise-5.2*A.Reel,-72.+3.7*A.Settle,A.Spill);
    const Q Face=Turn(Bearing)*Tilt(Pitch)*Roll(2.*A.Pulse-7.*Raise-9.*A.Flinch);
    Arm(C,A,Shoulder,Hand,Face,-1.);
    C.Part("WatchShield",T(Face,Hand),WatchShield);
    C.Socket("shield",Hand+Face.GetAxisX()*28.);
    // Three binds on the actual convex board. Keep the gilded boss
    // separate for the weapon and spell effects that already use it.
    auto OnBoard=[&](double Across,double High)
    {
        const double Rise=16.3-7.*(Across*Across+High*High)/(43.*43.)+.88;
        return Hand+Face.RotateVector(V(Rise,Across,High));
    };
    // Keep the gilded boss between the two diagonals. Bind the
    // resident's short blade on a raised petal above the centre.
    C.Socket("block_edge",Hand+Face.RotateVector(V(14.585,10.206,24.639)));
    C.Socket("block_pair",OnBoard(-18.,9.));
    C.Socket("block_head",OnBoard(32.,-4.));
    C.Socket("board",Hand);
    C.Socket("board_x",Hand+Face.GetAxisX()*30.);
    C.Socket("board_y",Hand+Face.GetAxisY()*30.);
    C.Socket("board_z",Hand+Face.GetAxisZ()*30.);
}

static void Animate(FYardCreature& C,const FCritterPose& P)
{
    const FAct A(P);
    const double Wind=A.Chamber,Land=A.Deliver;
    const double Drive=Land+A.Drive;
    const double Lift=1.81*A.Pulse+1.64*A.Walk*Cos(2.*P.Stride);
    V Hip(.4+5.4*Drive-4.8*A.Reel-4.2*A.Load+1.76*A.Follow-2.62*A.Flinch,
          A.Sway*3.61+3.03*A.Load-3.09*Drive+1.1*A.Flinch,
          101.+Lift-4.*A.Walk-5.*A.Brace-13.*A.Dodge-7.*Drive-4.8*A.Load-
          2.7*A.Follow-5.1*A.Reel-1.27*A.Flinch);
    Hip=FMath::Lerp(Hip,V(-4.,-3.,39.),A.Kneel);
    Hip=FMath::Lerp(Hip,V(-4.,-2.,26.+2.*A.Settle),A.Spill);
    const double Alive=1.-A.Kneel;
    const Q Waist=Turn(Alive*(2.5*A.Pulse+4.11*A.Sway-8.3*Land+7.*A.Drive+7.21*A.Load-4.1*A.Follow));
    const double Twist=Alive*(3.+2.7*A.Pulse-7.2*A.Sway+(A.Heavy?12.:28.)*Wind-
        (A.Heavy?11.:24.)*Land+13.*A.Drive+9.*A.Flinch-7.41*A.Follow+3.93*A.Spring);
    const double Lean=FMath::Lerp(3.+2.6*A.Pulse+1.8*A.Walk-9.6*Wind+
        12.*Drive-17.*A.Reel-6.*A.Flinch+14.*A.Dodge+4.*A.Brace+5.38*A.Follow-2.41*A.Spring,19.,A.Kneel);
    const Q Body=P.Reaction.Bend(Turn(Twist)*Tilt(FMath::Lerp(Lean,73.-5.*A.Settle,A.Spill))*
        Roll((3.3*A.Sway+7.7*A.Flinch-11.*A.Reel-7.1*A.Dodge)*Alive+5.*A.Spill),6.9);
    const V Spine=Hip+Body.RotateVector(V(0.,0.,15.83+1.45*A.Pulse*Alive));
    C.Part("Waist",T(Waist,Hip),Belt);
    C.Part("Lamellar",T(Body,Spine),Cuirass);
    const V Lamp=Spine+Body.RotateVector({0.,0.,57.});
    C.Part("Brazier",T(Body,Lamp),Cresset);
    const double Fade=1.-.98*Ramp(P.Down,.19,.72);
    for(int32 K=0;K<2;++K)
    {
        const double Flux=1.+.09*Sin(P.Time*12.2+K)+.045*Sin(P.Time*19.43-K);
        const double Power=Fade*(.78+.21*P.HP+.23*Wind+.16*A.Brace+.45*A.Cast);
        const double Rate=K?-21.:17.;
        const Q Flicker=Body*Roll(4.*A.Sway)*Tilt(-5.*A.Walk-10.*Land)*Turn(P.Time*Rate);
        C.Part(K?"BlueVeil":"ColdFlame",T(Flicker,Lamp+Body.GetAxisZ()*3.39,V(Fade,Fade,Power*Flux)),
               [K](FBench& B){Flame(B,K);});
    }
    C.Socket("head",Lamp+Body.GetAxisZ()*15.);
    C.Socket("chest",Spine+Body.RotateVector({21.,0.,24.}));
    for(double Side:{-1.,1.})
    {
        const bool R=Side>0.;
        Legs(C,P,A,Hip,Waist,Side);
        const V Shoulder=Spine+Body.RotateVector({.2,Side*31.5,48.});
        const Q Cap=Body*Roll(-Side*(5.3+3.81*A.Sway+(R?Wind*19.:10.*A.Brace)));
        C.Part(R?"CapR":"CapL",T(Cap,Shoulder),[Side](FBench& B){Pauldron(B,Side);});
        const double Extension=1.-.52*A.Kneel-.23*A.Spill;
        const double Drift=1.63*Sin(P.Time*2.+Side)+2.8*A.Sway;
        const Q Cape=Turn(.34*Twist)*Tilt(5.+A.Walk*9.+6.*Drive+Drift+12.*A.Spill)*Roll(Side*2.);
        const V Collar=Spine+Body.RotateVector(V(-21.44,Side*10.,46.));
        const V Pin=Collar-Cape.RotateVector(V(-23.,Side*10.,0.));
        C.Part(R?"MantleR":"MantleL",T(Cape,Pin,V(1.,1.,Extension)),[Side](FBench& B){Mantle(B,Side);});
        if(R)MaceArm(C,P,A,Shoulder);
        else ShieldArm(C,A,Shoulder);
    }
}
}

void YardCreatures::Sentinel(FYardCreature& C,const FCritterPose& P)
{
    HollowSentinel::Animate(C,P);
}

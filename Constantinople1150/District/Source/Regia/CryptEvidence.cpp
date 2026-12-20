#include "CryptEvidence.h"
#include "YardForgeTools.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"
#include "RHI.h"

// Original props for the fictional chapter. The signet on the torn packet
// and the casting on the handbell use the same two halves of a split fruit.
namespace RegiaCryptEvidence
{
using YardForge::FBench;
using YardForge::FPoint;
using YardForge::EFinish;
using YardForge::Tau;

static constexpr uint32 Umber=0x563322,Bronze=0xad7745,Gold=0xe5b66b,Worn=0xffda91;
static constexpr uint32 Patina=0x50746a,Dark=0x231c1e,Ink=0x37262a,Oak=0x805338;
static constexpr uint32 Indigo=0x263b67,Blue=0x45669a,Sky=0x7c9bba,Flax=0xddbf8b;
static constexpr uint32 Oxblood=0x762324,Wax=0xb13027,Red=0xf16b46;
static constexpr int32 SealIndex=3,BellIndex=4,FirstBier=5;

// Model local -X is the side visible from the aisle. Y runs to the right
// on that face. A sloped surface uses the same axes as a vertical one.
struct FFace
{
    FVector Origin,Up;
    FVector At(double U,double V,double Relief=0.)const
    {
        return Origin+FVector(-Relief*Up.Z,U,Relief*Up.X)+Up*V;
    }
};

static void Beam(FBench& B,FVector A,FVector End,double Width,double Height,uint32 Dye)
{
    const FVector D=(End-A).GetSafeNormal();
    const FVector Across=FVector::CrossProduct(FMath::Abs(D.Z)>.9?FVector::RightVector:FVector::UpVector,D).GetSafeNormal();
    const FVector Vertical=FVector::CrossProduct(D,Across);
    constexpr double U[]={1.,.88,-.88,-1.,-1.,-.88,.88,1.};
    constexpr double V[]={.88,1.,1.,.88,-.88,-1.,-1.,-.88};
    // Narrow bevels catch lamplight along the board, square faces keep the
    // grain continuous and the four ends tucked into the joinery.
    for(int32 Side=0;Side<8;++Side)
    {
        B.Grid(EFinish::Timber,6,2,false,[&](int32 I,int32 J)->FPoint
        {
            constexpr double T[]={0.,0.,.017,.983,1.,1.};
            constexpr double Scale[]={.002,.91,1.,1.,.91,.002};
            const int32 K=(Side+J)%8;
            const FVector Profile=Across*(.5*Width*U[K])+Vertical*(.5*Height*V[K]);
            return {FMath::Lerp(A,End,T[I])+Profile*Scale[I],Dye,
                (Side%2?.91:1.13)*(.94+.093*FMath::Sin(Side*2.13+I*.63+J*2.25))};
        });
    }
}

// Two crossed rays, each tapering to a point at both ends. They touch an
// actual fastener on the object, and share its last (emissive) section.
static void Glint(FBench& B,const FFace& Face,double U,double V,double Relief,double Size)
{
    const FVector P=Face.At(U,V,Relief);
    B.Pin(P,Size*.173,0xffdd89,EFinish::Ember);
    for(int32 I=0;I<2;++I)
    {
        const FVector Axis=I?Face.Up*Size:FVector(0.,Size*.64,0.);
        B.Rod({P-Axis,P,P+Axis},0.,0xffd278,EFinish::Ember,5,{.019,Size*.105,.019});
    }
}

// Local drawing units. The fruit, calyx, seeds and leaves wrap around the
// bell's curved waist. On the seal each side of the die moves with its shard.
template<class TProject>
static void Pomegranate(FBench& B,double S,bool IsWax,TProject Project)
{
    const EFinish Finish=IsWax?EFinish::Leather:EFinish::Metal;
    const uint32 Outer=IsWax?Oxblood:0x41291d,Inner=IsWax?Red:Gold;
    for(double Side:{-1.,1.})
    {
        auto At=[&](double X,double Z,double D){return Project(Side,X*Side*S,Z*S,D*S);};
        auto Cut=[&](const TArray<FVector2D>& Curve,double Radius)
        {
            TArray<FVector> Path;
            for(const FVector2D& P:Curve)Path.Add(At(P.X,P.Y,.043));
            B.Rod(Path,Radius*S,Outer,Finish,6);
            Path.Reset();
            for(const FVector2D& P:Curve)Path.Add(At(P.X+.041,P.Y-.048,Radius*.84));
            B.Rod(Path,Radius*.61*S,Inner,Finish,6);
        };
        Cut({{.02,-3.91},{.1,-2.85},{.36,-2.36},{1.11,-2.26},{1.86,-1.94},
            {2.5,-1.36},{2.89,-.61},{2.99,.24},{2.78,1.13},{2.32,1.91},
            {1.67,2.43},{.85,2.84},{.73,3.43},{1.31,4.36},{.53,3.97},{.02,4.83}},.135);
        Cut({{.035,3.25},{.096,2.53},{.034,1.96},{.116,1.32},{.03,.56},
            {.11,-.17},{.05,-.79},{.16,-1.47},{.035,-2.24}},.092);
        Cut({{.02,-4.81},{.84,-3.85},{1.57,-3.32},{2.89,-2.8},{3.81,-1.91},
            {4.37,-.89},{4.68,.29},{4.67,1.54},{4.35,2.09}},.126);
        for(int32 J=0;J<6;++J)
        {
            constexpr double RootX[]={.64,1.77,2.98,3.95,4.57,4.66};
            constexpr double RootZ[]={-4.03,-3.26,-2.7,-1.68,-.19,.97};
            constexpr double DX[]={1.92,2.7,2.44,1.91,1.03,-1.07};
            constexpr double DZ[]={-.27,-.61,-.07,.96,1.8,1.51};
            TArray<FVector2D> Outline;
            for(int32 K=0;K<=10;++K)
            {
                const double A=Tau*K/10.,T=.5-.5*FMath::Cos(A);
                const double Bend=.134*FMath::Sin(A)-.13*FMath::Sin(T*UE_DOUBLE_PI);
                Outline.Emplace(RootX[J]+DX[J]*T-DZ[J]*Bend,RootZ[J]+DZ[J]*T+DX[J]*Bend);
            }
            Cut(Outline,.079);
        }
        for(int32 Row=-2;Row<=2;++Row)for(int32 Col=0;Col<3;++Col)
        {
            const double X=.57+Col*.74+.18*(Row&1),Z=.24+Row*.81-.12*Col;
            if(X*X+Z*Z>5.93)continue;
            B.Pin(At(X,Z,.065),.175*S,Inner,Finish,6);
        }
    }
}

struct FSkirt
{
    double Z,R,Split,Gap;
    uint32 Dye;
};

// Mouth, two rolled ribs, waist and shoulder. Split is the azimuth of the
// fracture in radians. Gap is half its width in cm. The jagged edges turn
// back to the hollow interior, leaving an actual opening through the rim.
static constexpr FSkirt Rows[]={
    {0.,13.51,.339,.54,Umber},{.13,13.93,.356,.51,Gold},{.41,14.,.38,.45,Worn},
    {.91,13.92,.39,.42,Bronze},{1.93,13.47,.446,.33,Bronze},{2.88,12.99,.398,.31,Bronze},
    {3.46,12.64,.411,.32,Umber},{3.58,12.84,.425,.36,Gold},{3.84,12.72,.437,.31,Worn},
    {3.96,12.37,.443,.29,Umber},{4.65,12.04,.484,.31,Bronze},{4.76,12.16,.503,.28,Gold},
    {5.04,12.09,.517,.32,Worn},{5.14,11.80,.535,.27,Umber},{5.79,11.52,.611,.26,Bronze},
    {6.82,11.04,.571,.32,Bronze},{7.82,10.67,.533,.28,Bronze},{8.47,10.45,.623,.24,Bronze},
    {9.43,10.17,.711,.23,Bronze},{10.5,9.88,.746,.19,Bronze},{11.03,9.74,.819,.205,Bronze},
    {11.79,9.57,.848,.16,Bronze},{12.69,9.39,.82,.12,Bronze},{13.25,9.32,.865,.099,Bronze},
    {14.51,9.15,.92,.071,Bronze},{15.4,9.05,.99,.034,Bronze},{16.21,9.,1.11,0.,Bronze},
    {17.55,8.97,1.11,0.,Bronze},{19.27,9.06,1.11,0.,Bronze},{20.39,9.05,1.11,0.,Bronze},
    {21.84,8.88,1.11,0.,Bronze},{22.78,8.48,1.11,0.,Bronze},{23.65,7.59,1.11,0.,Gold},
    {24.42,6.03,1.11,0.,Bronze},{25.,4.29,1.11,0.,Bronze},{25.29,2.41,1.11,0.,Patina},
    {25.42,.025,1.11,0.,Umber}};

static FVector BronzePoint(double Z,double R,double A)
{
    const double Pits=.031*FMath::Sin(13.*A+Z*.93)+.02*FMath::Cos(27.*A-Z*2.4);
    const double D=R+Pits*FMath::Min(1.,R*.5);
    return {-D*FMath::Cos(A),D*FMath::Sin(A),Z};
}

static void Casting(FBench& B)
{
    constexpr int32 Count=UE_ARRAY_COUNT(Rows),Segments=88;
    auto Surface=[](int32 I,int32 J,bool Inside)->FPoint
    {
        const auto& Row=Rows[I];
        const double Gap=Row.Gap/Row.R;
        const double T=J/double(Segments);
        const double A=Row.Split-Gap-T*(Tau-2.*Gap);
        const double Shell=Inside?FMath::Min(.78,Row.R*.44):0.;
        const double Z=Row.Z-Shell*FMath::Clamp((Row.Z-21.)*.24,0.,1.);
        const double Blow=.39*FMath::Sin(11.7*Row.Z+13.*A)+.31*FMath::Cos(24.*A+I*2.61)+.3*FMath::Sin(5.*A-I*.43);
        const bool Raw=Row.Gap>0.&&(J==0||J==Segments);
        const bool Oxide=Blow<-.56&&(Inside||I>12||I==9);
        const uint32 Dye=Raw?Umber:Oxide?Patina:Inside?0x6d462c:Row.Dye;
        return {BronzePoint(Z,Row.R-Shell,A),Dye,(Inside?.61:.94)+Blow*.29};
    };
    for(bool Inside:{false,true})
        B.Grid(EFinish::Metal,Count,Segments+1,false,[&](int32 I,int32 J)
        {
            return Surface(Inside?Count-1-I:I,J,Inside);
        });
    B.Grid(EFinish::Metal,2,Segments+1,false,[&](int32 I,int32 J){return Surface(0,J,I==0);});
    for(int32 Edge:{0,Segments})
        B.Grid(EFinish::Metal,27,2,false,[&](int32 I,int32 J)->FPoint
        {
            const auto V=Surface(I,Edge,J==(Edge==0?0:1));
            return {V.At,Dark,.56};
        });
    Pomegranate(B,1.15,false,[](double,double U,double V,double D)
    {
        const double Z=13.75+V;
        int32 I=0;
        while(Rows[I+1].Z<Z)++I;
        const auto& A=Rows[I];const auto& C=Rows[I+1];
        const double R=FMath::Lerp(A.R,C.R,(Z-A.Z)/(C.Z-A.Z));
        return BronzePoint(Z,R+D,(U-.34)/R);
    });

    // Iron staple, link and the pear of the clapper, free inside the shell.
    B.Rod({{0.,-1.07,24.95},{0.,-1.11,22.34},{0.,-.65,21.56},{0.,.65,21.56},
        {0.,1.11,22.34},{0.,1.07,24.95}},.39,0x564338);
    B.Rod({{0.,0.,19.56},{-.88,0.,20.88},{-.69,0.,22.39},{0.,0.,22.71},
        {.69,0.,22.39},{.88,0.,20.88},{0.,0.,19.56}},.32,Umber);
    B.Turn({{2.1,.04,Dark},{2.46,1.66,Umber},{3.33,2.28,0x675046},{4.83,2.64,Umber},
        {6.23,2.1,0x594235},{8.91,1.19,0x523c2e},{10.14,.49,Dark},{19.83,.41,Umber}},EFinish::Metal,16);
}

static void LinenEnd(FBench& B,FVector Knot,double Length,double Reach,double Phase)
{
    auto Thread=[&](double T,double Across,double Depth)
    {
        const double Y=Reach*(1.-FMath::Exp(-4.*T))+.62*FMath::Sin(5.1*T);
        const double A=.48*FMath::Sin(5.9*T+Phase)+1.02;
        const double Roll=Across*(1.16-.19*FMath::Cos(T*9.));
        return Knot+FVector(-1.17*T+.29*FMath::Cos(Phase+7.*T)-.48*Depth-Roll*FMath::Cos(A),
            -Y+Roll*FMath::Sin(A)-.56*Depth,-T*Length+.45*Roll*T);
    };
    B.Grid(EFinish::Cloth,17,12,true,[&](int32 I,int32 J)->FPoint
    {
        const double T=I/16.,A=Tau*J/12.;
        const double Ragged=I==16?.02*FMath::Cos(4.*A+Phase):0.;
        const double Warp=.11*FMath::Sin(3.*I+J);
        return {Thread(T+Ragged,.91*FMath::Cos(A),.62*FMath::Sin(A)),J%3?Indigo:Blue,
                .96+Warp+.19*FMath::Sin(7.*T+Phase)};
    });
    for(double S:{-1.,1.})
    {
        TArray<FVector> Edge;
        for(int32 I=0;I<=16;++I)Edge.Add(Thread(I/16.,S*.89,.12));
        B.Rod(Edge,.079,S>0.?Sky:Blue,EFinish::Cloth,5);
        for(int32 I=1;I<13;++I)
        {
            const double T=I/13.;
            B.Rod({Thread(T,S*.88,.21),Thread(T+.011,S*.67,.47)},
                .044,I%3?Sky:Flax,EFinish::Cloth,5);
        }
    }
    for(int32 I=-3;I<=3;++I)
    {
        const double U=.246*I;
        const double L=.049+.11*FMath::Square(FMath::Sin(Phase+1.6*I));
        B.Rod({Thread(.94,U,.15),Thread(1.,U,.06),Thread(1.+L*.62,U+.16,.27),
               Thread(1.+L,.17*FMath::Cos(Phase+I)+U,.43)},0.,I%3?Blue:Flax,EFinish::Cloth,5,
              {.11,.098,.067,.016});
    }
}

static void Handle(FBench& B)
{
    // Twin cast ears with unequal wear around each through hole. The bases
    // flare into the shoulder beneath the strip of indigo linen.
    for(double S:{-1.,1.})
    {
        B.Grid(EFinish::Metal,29,12,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=Tau*I/28.,T=Tau*J/12.;
            const double Foot=FMath::Max(0.,-FMath::Sin(A));
            const double D=.94+.49*Foot+.054*FMath::Cos(5.*A+S);
            const double Y=3.035*S+(2.16+D*FMath::Cos(T))*FMath::Cos(A);
            const double Z=28.01+(2.41+D*FMath::Cos(T))*FMath::Sin(A);
            const uint32 Tint=Z<25.91?Patina:J==1||J==11?Gold:J==6?Umber:Bronze;
            return {{-D*1.24*FMath::Sin(T),Y,Z},Tint,.93+.158*FMath::Sin(I*2.37+J)};
        });
        B.Stud({0.,3.2*S,25.1},{1.34,2.36,.91},Bronze,EFinish::Metal,14);
    }
    // Thread the centre of both ears, crossing once behind the casting.
    B.Rod({{-1.09,-5.39,26.98},{-1.94,-4.21,27.55},{-1.68,-3.4,27.67},
        {-.16,-2.98,27.88},{1.62,-2.81,28.12},{1.86,-1.36,27.79},
        {1.91,1.17,27.76},{1.66,2.72,27.64},{.05,3.08,27.71},
        {-1.59,3.09,27.8},{-1.87,2.37,27.91},{-1.85,.44,27.98},
        {-1.81,-1.36,28.19},{-1.69,-3.67,28.04},{-1.17,-5.49,27.16}},
        .765,Indigo,EFinish::Cloth,10);
    for(int32 K=0;K<2;++K)
    {
        TArray<FVector> Ply;
        for(int32 J=0;J<=32;++J)
        {
            const double T=J/32.,A=T*Tau*5.6+K*UE_DOUBLE_PI;
            Ply.Emplace(-1.81-.77*FMath::Cos(A),-3.7+6.25*T,28.13-.28*T+.77*FMath::Sin(A));
        }
        B.Rod(Ply,.069,K?Blue:Sky,EFinish::Cloth,5);
    }
    const FVector Knot(-1.69,-7.42,25.62);
    for(int32 I=0;I<2;++I)
    {
        TArray<FVector> Loop;
        for(int32 J=0;J<=22;++J)
        {
            const double T=Tau*J/22.;
            Loop.Add(Knot+FVector(1.12*FMath::Cos(T),.66*FMath::Sin(T)-.75*I,
                                  -.77*FMath::Sin(T)-.58*I));
        }
        B.Rod(Loop,.576,I?Indigo:Blue,EFinish::Cloth,8);
    }
    LinenEnd(B,Knot+FVector(-.71,-.85,-.34),12.95,3.89,.42);
    LinenEnd(B,Knot+FVector(.26,-.67,.08),8.21,6.47,2.9);

    // The old wax has set around the knot and run into the weave.
    B.Rod({{-1.41,-4.92,27.83},{-1.58,-5.88,27.09},{-1.48,-6.85,25.84}},
        1.04,0xb57434,EFinish::Leather,10);
    for(int32 J=0;J<17;++J)
    {
        const double T=J/16.,A=J*2.39;
        const double Y=-5.03-1.26*T-.63*FMath::Sin(A);
        const double Z=27.95-1.67*T+.84*FMath::Sin(A);
        const double R=.44+.192*FMath::Sin(1.91*J);
        B.Stud({-1.49+1.02*FMath::Cos(A),Y,Z},{R,R,.69*R+.45},
            J%4?0xd99a43:0xf7c15d,EFinish::Leather,7);
    }
    Glint(B,{{-2.98,-6.14,27.18},FVector::UpVector},0.,0.,.1,5.2);
}

static void Wheat(FBench& B,FVector At,double Tilt,double Scale,uint32 Dye)
{
    const FVector Along(FMath::Cos(Tilt),FMath::Sin(Tilt),0.);
    const FVector Across(-Along.Y,Along.X,0.);
    B.Grid(EFinish::Cloth,5,5,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double W[]={.029,.82,1.,.8,.034};
        const double T=Tau*J/5.;
        const FVector Offset=Along*((I-2)*.24)+
            (Across*(.24*FMath::Cos(T))+FVector::UpVector*(.202*FMath::Sin(T)))*W[I];
        return {At+Offset*Scale,Dye,J==1?.72:1.};
    });
}

static void Sack(FBench& B,FVector At,bool Torn)
{
    constexpr double Z[]={0.,.86,2.32,4.11,6.32,8.1,10.7,13.9,16.2,18.65,21.97,
        26.3,31.,34.2,37.97,39.,41.,43.,44.21,45.4,47.24};
    constexpr double Radius[]={.07,11.1,14.5,16.1,16.66,16.83,16.59,16.35,16.21,
        16.17,16.33,16.56,15.37,13.45,8.44,5.43,3.27,3.66,4.97,7.16,8.28};
    constexpr double Tear[]={0.,0.,.21,2.67,4.66,4.17,3.3,2.94,3.1,2.04,1.07,.59,0.};
    constexpr int32 N=UE_ARRAY_COUNT(Z),Sides=44;
    auto Burlap=[&](int32 I,double T,double Lift)->FPoint
    {
        const double Z0=Z[I],H=Z0/47.24;
        const double Gap=(Torn&&I<int32(UE_ARRAY_COUNT(Tear)))?Tear[I]/Radius[I]:0.;
        const double A=-.31+.051*FMath::Cos(H*17.)-Gap-T*(Tau-2.*Gap);
        const double Fold=FMath::Sin(7.*A+.036*Z0)+.52*FMath::Sin(11.*A-.055*Z0);
        const double R=Radius[I]*(1.+(.031+.119*H*H*H)*Fold+.029*FMath::Sin(A*3.-Z0*.52))+Lift;
        const double Sag=I>=18?.76*Fold:I<=1?0.:.51*FMath::Sin(A*4.+H*8.4);
        const double X=-.94*R*FMath::Cos(A)+H*H*3.2;
        const double Y=1.06*R*FMath::Sin(A)+H*2.3;
        const uint32 Dye=I==19?0xccaa70:Torn?0xcda567:0x977044;
        return {At+FVector(X,Y,Z0+Sag),Dye,.926+.121*Fold+.079*FMath::Sin(I*2.4+A*19.)};
    };
    B.Grid(EFinish::Cloth,N,Sides+1,false,[&](int32 I,int32 J){return Burlap(I,J/double(Sides),0.);});
    // Woven merchant's stripe. The pattern follows the creasing of the
    // linen exactly, with the same warps and the same knot at the neck.
    B.Grid(EFinish::Cloth,7,Sides+1,false,[&](int32 I,int32 J)->FPoint
    {
        constexpr double W[]={-.48,-.38,-.29,0.,.29,.38,.48};
        const double T=J/double(Sides);
        const auto P=Burlap(12,T,.092),Q=Burlap(I<3?11:13,T,.092);
        return {FMath::Lerp(P.At,Q.At,FMath::Abs(W[I])),I==0||I==6?Blue:I==1||I==5?Flax:Indigo,P.Shade};
    });
    for(int32 J=0;J<Sides;++J)
    {
        const auto A=Burlap(12,J/double(Sides),.147),C=Burlap(12,(J+1)/double(Sides),.147);
        const FVector P=FMath::Lerp(A.At,C.At,.54);
        B.Rod({FMath::Lerp(A.At,P,.33),P+FVector(0.,0.,(J%2?.52:-.52)),
            FMath::Lerp(P,C.At,.67)},.087,J%3?Sky:Flax,EFinish::Cloth,5);
    }
    for(int32 I:{16,17,20})
    {
        TArray<FVector> Loop;
        for(int32 J=0;J<=Sides;++J)Loop.Add(Burlap(I,J/double(Sides),.19).At);
        B.Rod(Loop,I==20?.32:.61,I==20?Flax:Indigo,EFinish::Cloth,7);
    }
    const FVector Tie=Burlap(17,0.,.44).At;
    B.Rod({Tie,Tie+FVector(-1.23,-1.51,-.1),Tie+FVector(-2.17,-2.21,-1.1),
           Tie+FVector(-4.21,-2.17,-2.98),Tie+FVector(-6.18,-2.21,-4.41)},
        .48,Blue,EFinish::Cloth,6);
    B.Rod({Tie,Tie+FVector(-1.91,.7,-.77),Tie+FVector(-3.54,1.82,-2.31),
           Tie+FVector(-5.19,3.34,-4.41)},.41,Indigo,EFinish::Cloth,6);
    if(!Torn)return;

    // A parted seam leaves the wheat visible between its whipped edges.
    // The split narrows above the pressure of the grain at the foot.
    B.Grid(EFinish::Cloth,11,9,false,[&](int32 I,int32 J)->FPoint
    {
        const double T=J/8.;
        const FVector P=FMath::Lerp(Burlap(I+2,1.,-.13).At,Burlap(I+2,0.,-.13).At,T);
        return {P+FVector(-.81*FMath::Sin(T*UE_DOUBLE_PI),0.,0.),0xad6931,.83+.1*FMath::Sin(double(I+J))};
    });
    for(int32 Side:{0,1})
    {
        TArray<FVector> Seam;
        for(int32 I=1;I<=15;++I)
        {
            const FVector P=Burlap(I,Side,.095).At;
            Seam.Add(P);
            if(I<3||I>11)continue;
            const double S=Side?1.:-1.;
            B.Rod({P,P+FVector(-.49,-S*.71,.08),P+FVector(-.65,-S*1.12,-.65),
                P+FVector(-.69,-S*1.41,-1.53+.41*FMath::Sin(I*3.2))},
                .11,I%2?Flax:Blue,EFinish::Cloth,5);
        }
        B.Rod(Seam,.248,Side?Indigo:Blue,EFinish::Cloth,6);
    }
    FRandomStream Scatter(1147);
    for(int32 I=0;I<76;++I)
    {
        const int32 Row=Scatter.RandRange(3,10);
        const double T=Scatter.FRandRange(.04f,.96f);
        const double Rise=Scatter.FRand();
        auto Between=[&](int32 K){return FMath::Lerp(Burlap(K,1.,0.).At,Burlap(K,0.,0.).At,T);};
        const FVector P=FMath::Lerp(Between(Row),Between(Row+1),Rise);
        Wheat(B,P-FVector(.76*FMath::Sin(T*UE_DOUBLE_PI)+.15,0.,0.),Scatter.FRand()*Tau,1.15,
            I%3?0xe7b765:0xffdb80);
    }
    const FVector Foot=At+FVector(-15.,-6.,0.);
    B.Stud(Foot,{8.21,8.2,2.89},0xc89546,EFinish::Cloth,16);
    for(int32 I=0;I<150;++I)
    {
        const double A=I*2.4,R=I<111?7.94*FMath::Sqrt(I/111.):Scatter.FRandRange(8.3f,14.f);
        const double H=2.92*FMath::Sqrt(FMath::Max(0.,1.-FMath::Square(R/8.21)));
        Wheat(B,Foot+FVector(R*FMath::Cos(A),R*FMath::Sin(A),.16+H),Scatter.FRand()*Tau,
            Scatter.FRandRange(.83f,1.38f),I%3?0xebbb67:0xffdc89);
    }
}

// The left rim of the tally pins the short end of a curled claim slip.
// Reserve the stand's unused enamel section so only this sheet can disappear.
static void ClaimSlip(FBench& B,FVector Coin)
{
    const FVector Origin=Coin+FVector(-.82,-15.76,-.302);
    auto Paper=[&](double U,double V)
    {
        const double Curl=FMath::Square(FMath::Max(0.,1.-U*.54));
        return Origin+FVector(V-.047*U,U+.047*V+.47*Curl,Curl*(.77-.086*V));
    };
    B.Grid(EFinish::Enamel,25,7,false,[&](int32 I,int32 J)->FPoint
    {
        const bool Rim=I==0||I==24||J==0||J==6;
        const double U=I*.53+(I==0?.08*FMath::Sin(8.*J):0.);
        const double V=(J-3)*.82+(J==0||J==6?.052*FMath::Sin(2.7*I+J):0.);
        return {Paper(U,V),Rim?0xc79b63u:0xe7cc98u,.98+.046*FMath::Sin(2.68*I+J)};
    });

    // Petros, in a quicker hand than his tag. X and Y locate the nib on
    // the flat part of the sheet. Z sets the width of each pen stroke.
    auto Stroke=[&](const TArray<FVector>& P)
    {
        B.Grid(EFinish::Enamel,P.Num(),2,false,[&](int32 I,int32 J)->FPoint
        {
            const auto D=P[FMath::Min(I+1,P.Num()-1)]-P[FMath::Max(0,I-1)];
            const double W=(J?.5:-.5)*P[I].Z/D.Size2D();
            return {Paper(P[I].X-D.Y*W,P[I].Y+D.X*W)+FVector(0.,0.,.022),Ink};
        });
    };
    Stroke({{2.04,.67,.03},{2.46,1.09,.19},{3.15,1.21,.24},{4.58,1.08,.18},{5.2,1.25,.04}});
    Stroke({{2.98,.99,.18},{2.75,.46,.28},{2.55,-.68,.16},{2.19,-1.03,.03}});
    Stroke({{4.22,.94,.16},{3.86,-.43,.26},{3.96,-.78,.23},{4.24,-.85,.14},{4.87,-.49,.03}});
    Stroke({{5.84,.36,.03},{5.68,.66,.15},{5.43,.72,.17},{5.12,.57,.22},{5.02,.29,.18},
        {5.15,.14,.17},{5.53,.02,.11},{5.13,-.15,.19},{4.99,-.37,.25},{5.04,-.61,.21},
        {5.33,-.71,.19},{5.62,-.67,.12},{5.9,-.47,.06}});
    Stroke({{5.39,.98,.04},{5.7,1.47,.21},{5.89,1.53,.05}});
    Stroke({{6.03,.41,.04},{6.86,.69,.22},{7.61,.59,.06}});
    Stroke({{6.84,.52,.19},{6.5,-.46,.22},{6.73,-.78,.18},{7.3,-.55,.04}});
    Stroke({{7.33,-1.42,.04},{7.71,-.05,.24},{8.06,.55,.2},{8.55,.6,.13},{8.75,.22,.18},
        {8.56,-.29,.24},{8.1,-.46,.17},{7.87,-.31,.03}});
    Stroke({{9.81,.57,.04},{9.55,.61,.15},{9.28,.48,.24},{9.09,.15,.28},{9.05,-.26,.19},
        {9.19,-.47,.14},{9.47,-.51,.14},{9.82,-.34,.21},{10.,.04,.22},{9.97,.4,.12},{9.86,.55,.04}});
    Stroke({{11.51,.47,.04},{11.27,.62,.19},{10.87,.55,.22},{10.55,.24,.25},{10.42,-.15,.24},
        {10.61,-.46,.22},{11.17,-.73,.17},{11.29,-.98,.15},{11.09,-1.17,.11},{10.61,-1.24,.08},{8.14,-1.19,.03}});
}

static void Stand(FBench& B)
{
    Casting(B);
    Handle(B);
    constexpr double Top=93.;
    for(auto& Part:B.Sections)for(auto& V:Part.Points)V+=FVector(-7.,-15.,Top);

    // Three split boards, pegged to trestles with splayed feet.
    for(int32 J=-1;J<=1;++J)
    {
        const double X=J*22.;
        Beam(B,{X,-48.,Top-2.2},{X,48.,Top-2.2},21.91,4.4,J?0x966545:0x9e704d);
        for(double S:{-1.,1.})B.Stud({X,S*39.,Top},{.86,.85,.21},0x736457);
    }
    for(double S:{-1.,1.})
    {
        for(double D:{-1.,1.})
        {
            Beam(B,{D*28.,S*39.,.18},{D*21.,S*39.,Top-9.},5.32,5.84,Oak);
            Beam(B,{D*22.,S*39.,Top-24.},{D*22.,S*22.,Top-5.},3.12,3.75,0x72412d);
        }
        Beam(B,{-28.,S*39.,Top-7.},{28.,S*39.,Top-7.},7.,5.5,0x623927);
        Beam(B,{S*21.,-43.,Top-10.},{S*21.,43.,Top-10.},3.64,9.86,Oak);
        Beam(B,{S*27.,-42.,18.},{S*27.,42.,18.},3.12,4.2,0x73412d);
        for(double D:{-1.,1.})B.Pin({S*22.91,D*39.,Top-10.},.81,0x6c5243);
    }
    Sack(B,{4.,24.,Top},true);
    Sack(B,{4.,19.,0.},false);

    // A small stamped baker's counter lies just beyond the spilled wheat.
    const FVector Coin(-23.,4.3,Top+.36);
    B.Stud(Coin,{3.58,3.58,.48},Umber,EFinish::Metal,22);
    B.Stud(Coin+FVector(0.,0.,.27),{3.39,3.39,.28},Gold,EFinish::Metal,22);
    B.Stud(Coin+FVector(0.,0.,.56),{1.52,2.61,.21},Bronze,EFinish::Metal,16);
    for(double V:{-1.,0.,1.})
        B.Rod({Coin+FVector(-.87,V-.21,.74),Coin+FVector(.84,V+.27,.74)},.111,Worn);
    ClaimSlip(B,Coin);
}

// Eight clipped corners, with the broad upper face inset inside its bevel.
// The backing, cover and inset field can be stacked on the same plane.
static void Panel(FBench& B,const FFace& Face,double X,double Y,double Back,double Front,
                  double Bevel,uint32 Colour,EFinish Material)
{
    const FVector2D Outline[]={{X,Y-Bevel},{X,-Y+Bevel},{X-Bevel,-Y},{-X+Bevel,-Y},
        {-X,-Y+Bevel},{-X,Y-Bevel},{-X+Bevel,Y},{X-Bevel,Y}};
    B.Grid(Material,6,8,true,[&](int32 I,int32 J)->FPoint
    {
        const double Levels[]={Back,Back,Back+.18*(Front-Back),Front-.19*(Front-Back),Front,Front};
        constexpr double T[]={.002,.976,1.,1.,.969,.002};
        const auto P=Outline[J]*T[I];
        return {Face.At(P.X,P.Y,Levels[I]),Colour,I==0?.59:I==1||I==2?.71:I==3?1.08:1.};
    });
}

static double Break(double V)
{
    return (.51*FMath::Sin(1.69*V+.12)+.37*FMath::Cos(.83*V)+.2*FMath::Sin(3.7*V))*
        FMath::Max(0.,1.-.01*V*V);
}

static void Seal(FBench& B)
{
    // The small limestone reader's stand is approached along +X. Keep its
    // base open on all sides and prop the packet up towards the threshold.
    B.Turn({{0.,.02,0x77665a},{.05,29.1,0x77665a},{2.4,31.,0xa8957c},
        {5.8,30.9,0xc7b596},{7.8,29.,0xe1d5ae},{8.1,23.,0x78675c},
        {10.,23.93,0x968674},{13.,23.,0xe1d5ae},{16.,17.6,0xb7a68e},
        {18.,17.61,0x867563},{55.,16.72,0xe1d5ae},{56.,19.42,0xc7b596},
        {60.,21.34,0xdad0ae},{62.,27.51,0x95836c},{63.9,29.,0xe1d5ae},
        {69.3,29.,0xcab897},{71.95,28.1,0xefe0c5},{72.,.03,0xc7b596}},EFinish::Timber,12);
    B.Band(18.6,18.2,1.07,Bronze,EFinish::Metal,12);
    B.Band(56.,19.71,1.04,Gold,EFinish::Metal,12);
    for(double S:{-1.,1.})
        Beam(B,{10.,S*13.,71.92},{9.5,S*13.,89.05},2.12,2.3,Oak);
    const FFace Face{{0.,0.,83.62},{.8,0.,.6}};
    Panel(B,Face,20.7,17.,-1.72,0.,1.16,Oak,EFinish::Timber);
    Panel(B,Face,18.61,15.,0.,.79,1.03,0xc09052,EFinish::Leather);
    Panel(B,Face,18.05,14.27,.78,1.08,.54,Flax,EFinish::Cloth);
    Panel(B,Face,17.76,13.83,1.06,1.32,.31,0xf1d8a5,EFinish::Cloth);

    // The cut blue twine retains the imprint of the missing centre.
    for(double S:{-1.,1.})
    {
        B.Rod({Face.At(S*18.34,.42,-.1),Face.At(S*18.61,.03,.91),Face.At(S*17.7,-.16,1.71),
            Face.At(S*14.,-1.38,1.72),Face.At(S*11.,.25,1.69),Face.At(S*7.,0.,1.53)},
            .46,Indigo,EFinish::Cloth,7);
        B.Rod({Face.At(S*.27,S*14.85,.12),Face.At(S*.96,S*14.86,1.04),
            Face.At(S*1.74,S*13.74,1.68),Face.At(S*2.11,S*11.72,1.71),Face.At(S*2.84,S*8.1,1.66)},
            .41,Blue,EFinish::Cloth,7);
        B.Rod({Face.At(S*2.78,S*12.19,1.44),Face.At(S*3.4,S*13.01,1.66),
            Face.At(S*4.72,S*12.09,1.83),Face.At(S*5.71,S*11.46,1.76)},.14,Sky,EFinish::Cloth,5);

        // Independent pressed halves. The low rim is pinched at irregular
        // intervals. The central face remains flat under the raised device.
        B.Grid(EFinish::Leather,35,12,false,[&](int32 I,int32 J)->FPoint
        {
            constexpr double U[]={0.,0.,.025,.053,.18,.43,.68,.83,.9,.95,1.,1.};
            constexpr double D[]={1.36,2.66,3.13,3.28,3.29,3.29,3.29,3.28,3.88,3.91,3.52,1.32};
            const double A=(.5-I/34.)*3.133*S;
            const double W=10.*FMath::Cos(A),V=10.*FMath::Sin(A);
            const double Rough=.35*FMath::Sin(A*11.+S)+.16*FMath::Sin(A*23.-S);
            const double U0=S*1.19+Break(V),U1=S*(1.19+W*(1.+.05*Rough));
            const double Height=D[J]+(J>7?.74*Rough:0.);
            const uint32 Colour=J<=1||J==7||J==11?Oxblood:J==8||J==9?Red:Wax;
            return {Face.At(FMath::Lerp(U0,U1,U[J]),V+S*.51,Height),Colour,.93+.21*Rough};
        });
    }
    Pomegranate(B,1.13,true,[&](double S,double U,double V,double D)
    {
        return Face.At(U+1.19*S+Break(V)*.77,V+S*.51,D+3.29);
    });
    for(int32 K=0;K<11;++K)
    {
        const double V=K*1.96-9.81;
        const double R=.26+.18*FMath::Sin(K*1.47);
        B.Stud(Face.At(Break(V)+.29*FMath::Cos(K*4.7),V,1.55),{R*.92,R,1.24*R},
               K%3?Wax:Red,EFinish::Leather,6);
    }
    B.Pin(Face.At(-14.72,10.68,1.53),1.12,Gold);
    Glint(B,Face,-14.72,10.68,2.56,5.63);
}

static constexpr double Bed=32.;
static const uint32 Edges[]={0x456284,0x47766c,0x995334};
static const FFace Tablet{{-19.65,-4.,Bed+25.74},{.74,0.,.672607}};

static void Cover(FBench& B,int32 Id)
{
    // A second length of cloth lies under the winding sheet. Gravity opens
    // the folds once the cloth rolls over the board's front edge.
    constexpr double X[]={-31.,-31.,-31.,-31.,-31.,-31.,-31.,-30.87,-30.5,-30.,-29.,-25.,16.,26.};
    constexpr double Z[]={-12.,-11.54,-10.83,-10.28,-8.82,-8.13,-5.2,-1.4,-.42,.04,.23,.26,.26,.21};
    auto Pleat=[&](int32 I,int32 J)
    {
        const double Y=J*2.25-90.;
        const double Hang=FMath::Max(0.,-Z[I]/12.);
        const double Sway=.54*FMath::Cos(.31*Y+Id)+.31*FMath::Cos(.86*Y+Hang+.22*Id);
        const double Fall=Hang*(Sway+.28*FMath::Sin(.12*Y)-.09*FMath::Abs(Y));
        const double Billow=Hang*(.46+Sway);
        return FVector(X[I]-Billow,Y,Bed+Z[I]-Fall);
    };
    B.Grid(EFinish::Cloth,UE_ARRAY_COUNT(X),81,false,[&](int32 I,int32 J)->FPoint
    {
        const uint32 Colour=I==0||I==2||I==5||J==1||J==79?Flax:I==3||I==4?Edges[Id]:0x91765a;
        const double Shade=.91+.133*FMath::Cos(J*.81+Id)+.06*FMath::Sin(I*1.13+J*.94);
        return {Pleat(I,80-J),Colour,Shade};
    });
    for(int32 J=3;J<79;J+=2)
    {
        const FVector A=Pleat(0,J),P=Pleat(0,J+1);
        const double Drop=1.11+.53*FMath::Cos(3.62*J+Id);
        B.Rod({A,A+FVector(-.24,.78,-.84),P+FVector(-.41,-.81,-Drop),P},
            .178,J%4==1?Flax:Edges[Id],EFinish::Cloth,5);
    }
}

static void Bier(FBench& B,int32 Id)
{
    // Three low, pegged boards support an adult-sized linen winding sheet.
    for(int32 J=-1;J<=1;++J)
        Beam(B,{J*20.3,-95.,Bed-2.},{J*20.3,95.,Bed-2.},20.1,4.,J==0?0x876247:Oak);
    for(double S:{-1.,1.})
    {
        Beam(B,{-31.,S*69.,Bed-7.},{31.,S*69.,Bed-7.},7.,6.14,0x633d2b);
        for(double D:{-1.,1.})
        {
            Beam(B,{D*25.,S*69.,.19},{D*23.,S*69.,Bed-5.},6.7,8.08,Oak);
            B.Pin({D*26.31,S*69.,Bed-11.54},.91,Bronze);
        }
        Beam(B,{S*24.,-78.,12.38},{S*24.,78.,12.38},3.4,4.2,0x61402d);
    }
    Cover(B,Id);

    constexpr double Y[]={-91.,-89.,-85.,-80.,-74.,-68.,-63.,-60.,-56.,-53.,-48.,-43.,-38.,
        -32.,-26.,-20.,-14.,-8.,-2.,4.,10.,16.,22.,28.,34.,39.,44.,49.,54.,59.,64.,68.,
        72.,76.,80.,84.,87.,89.,90.};
    constexpr double Width[]={.08,6.,10.,12.,13.,12.5,11.4,10.7,12.,16.,22.3,24.4,25.3,
        25.1,24.2,23.8,23.5,23.2,23.7,23.3,23.,22.,21.3,20.2,18.6,17.6,16.8,16.,15.2,14.,13.,
        11.,10.4,11.2,12.,12.62,11.8,8.,.14};
    constexpr double Height[]={11.7,18.2,23.,26.,29.,27.3,24.35,21.1,20.1,22.1,25.6,27.21,
        29.3,31.,30.5,29.7,29.3,29.4,29.92,29.63,29.,27.1,25.,22.4,21.75,21.3,20.21,18.11,
        17.08,16.2,15.,14.2,14.15,15.3,19.,22.32,21.,15.32,10.6};
    constexpr int32 N=UE_ARRAY_COUNT(Y),Sides=40;
    static_assert(UE_ARRAY_COUNT(Width)==N&&UE_ARRAY_COUNT(Height)==N);
    const double Length=Id==0?.933:Id==1?1.007:.968;
    const double Bulk=Id==0?.946:Id==1?1.035:.99;
    auto Cloth=[&](int32 I,double A,double Lift)->FPoint
    {
        const double Along=Y[I];
        const double Fold=1.07*FMath::Sin(5.*A+.23*Along+Id)+
            .81*FMath::Cos(9.*A+.103*Along)+.46*FMath::Cos(15.*A-.19*Along+Id*.82);
        const double Crease=FMath::Cos(A*3.+.58*Along)+.36*FMath::Sin(Along*.91-A);
        const double Gather=I==7||I==15||I==31?.86:I==8||I==16||I==30?.942:1.;
        const double Wrinkle=(.54*Fold+.34*Crease)*FMath::Min(1.,Width[I]/8.);
        const double X=(Width[I]*Bulk*Gather+Wrinkle+Lift)*FMath::Cos(A);
        const double R=.5*Height[I];
        const double Z=Bed+R+(Gather*R+Wrinkle+Lift)*FMath::Sin(A);
        const double Shade=.84+.083*Fold+.043*Crease+.19*FMath::Sin(A);
        const uint32 C=I<3||I>N-4?0xb9a17e:Id==0?0xe6d4ac:Id==1?0xc3b498:0xd7c6aa;
        return {{X,Length*Along,Z},C,Shade};
    };
    B.Grid(EFinish::Cloth,N,Sides,true,[&](int32 I,int32 J){return Cloth(I,-Tau*J/Sides,0.);});
    // The same fold continues under the cords. Its narrow selvage follows
    // each compressed section around the shoulders, knees and feet.
    for(int32 Band=0;Band<2;++Band)
    {
        TArray<FVector> Hem;
        for(int32 I=1;I<N-1;++I)
        {
            const double A=1.86+.37*FMath::Sin(Y[I]*.036+Id)+.047*Band;
            Hem.Add(Cloth(I,A,.32).At);
        }
        B.Rod(Hem,Band?.143:.42,Band?Edges[Id]:0xffe8ba,EFinish::Cloth,6);
    }
    for(int32 I:{7,15,31})
    {
        B.Grid(EFinish::Cloth,6,Sides,true,[&](int32 K,int32 J)->FPoint
        {
            constexpr double T[]={-.4,-.32,-.26,.24,.31,.4};
            const double A=-Tau*J/Sides;
            const FVector P=Cloth(I,A,.42).At;
            const FVector Q=Cloth(I+(K<3?-1:1),A,.41).At;
            return {FMath::Lerp(P,Q,FMath::Abs(T[K])),K==0||K==5?Flax:Edges[Id],.94+.14*FMath::Sin(A*7.)};
        });
        const FVector Tie=Cloth(I,2.31,.69).At;
        B.Stud(Tie,{1.76,2.25,1.75},Edges[Id],EFinish::Cloth,8);
        for(double S:{-1.,1.})
        {
            B.Rod({Tie,Tie+FVector(-1.72,S*2.,1.64),Tie+FVector(-2.71,S*3.11,.08),
                Tie+FVector(-3.4,S*4.43,-3.41),Tie+FVector(-4.67,S*4.89,-6.97-1.12*S)},
                0.,Edges[Id],EFinish::Cloth,7,{1.19,1.02,.87,.71,.32});
        }
    }
}

// Short lapidary strokes in a three-by-five cell. Shape the names as
// geometry so that neither locale nor a runtime font changes the tags.
static void Name(FBench& B,int32 Id)
{
    static const TCHAR* Names[]={TEXT("ΖΩΗ"),TEXT("ΠΕΤΡΟΣ"),TEXT("ΜΥΡΩΝ")};
    const TCHAR* Letters=Names[Id];
    const int32 N=FCString::Strlen(Letters);
    for(int32 I=0;I<N;++I)
    {
        const double U=3.63+(I-.5*(N-1))*3.59;
        auto Stroke=[&](const TArray<FVector2D>& P)
        {
            TArray<FVector> Mark;
            for(const auto& V:P)Mark.Add(Tablet.At(U+V.X*1.296,V.Y*2.24,1.34));
            B.Rod(Mark,.206,Ink,EFinish::Leather,6);
        };
        switch(Letters[I])
        {
            case TEXT('Ζ'):Stroke({{-1.,1.},{1.,1.},{-1.,-1.},{1.,-1.}});break;
            case TEXT('Ω'):Stroke({{-1.,-1.},{-.33,-1.},{-.91,-.35},{-1.,.33},{-.66,.87},
                {0.,1.},{.66,.87},{1.,.33},{.91,-.35},{.33,-1.},{1.,-1.}});break;
            case TEXT('Η'):Stroke({{-1.,1.},{-1.,-1.}});Stroke({{-1.,.03},{1.,.03}});
                Stroke({{1.,1.},{1.,-1.}});break;
            case TEXT('Π'):Stroke({{-1.,-1.},{-1.,1.},{1.,1.},{1.,-1.}});break;
            case TEXT('Ε'):Stroke({{1.,1.},{-1.,1.},{-1.,-1.},{1.,-1.}});
                Stroke({{-1.,.07},{.73,.07}});break;
            case TEXT('Τ'):Stroke({{-1.,1.},{1.,1.}});Stroke({{0.,1.},{0.,-1.}});break;
            case TEXT('Ρ'):Stroke({{-1.,-1.},{-1.,1.},{.43,1.},{.96,.74},{.96,.34},
                {.54,.06},{-1.,.06}});break;
            case TEXT('Ο'):Stroke({{-.68,-.84},{-.98,-.34},{-.98,.34},{-.68,.84},{0.,1.},
                {.68,.84},{.98,.34},{.98,-.34},{.68,-.84},{0.,-1.},{-.68,-.84}});break;
            case TEXT('Σ'):Stroke({{1.,1.},{-1.,1.},{.29,.03},{-1.,-1.},{1.,-1.}});break;
            case TEXT('Μ'):Stroke({{-1.,-1.},{-1.,1.},{0.,-.21},{1.,1.},{1.,-1.}});break;
            case TEXT('Υ'):Stroke({{-1.,1.},{0.,.09},{1.,1.}});Stroke({{0.,.09},{0.,-1.}});break;
            case TEXT('Ν'):Stroke({{-1.,-1.},{-1.,1.},{1.,-1.},{1.,1.}});break;
        }
    }
}

static void Tag(FBench& B,int32 Id)
{
    // A blue suspension cord passes through a brass eyelet at the corner.
    const FVector Eye=Tablet.At(-13.84,4.37,1.53);
    B.Rod({{-15.24,-20.02,Bed+22.51},{-17.12,-19.92,Bed+25.81},
        {-18.13,-18.82,Bed+29.42},Eye,Eye+FVector(-1.16,-1.21,.34),
        Eye+FVector(-1.62,-1.65,-2.91),Eye+FVector(-1.86,-2.12,-5.18)},
        .42,Indigo,EFinish::Cloth,7);
    Panel(B,Tablet,15.82,6.84,0.,1.05,1.31,0xa06937,EFinish::Timber);
    Panel(B,Tablet,15.41,6.39,1.01,1.18,1.07,Edges[Id],EFinish::Timber);
    Panel(B,Tablet,14.97,5.92,1.17,1.34,.94,0xffe0a2,EFinish::Timber);
    auto Mark=[&](const TArray<FVector2D>& C)
    {
        TArray<FVector> P;
        for(auto V:C)P.Add(Tablet.At(V.X-10.91,V.Y-.42,1.39));
        B.Rod(P,.248,Edges[Id],EFinish::Leather,6);
    };
    Mark({{3.02,-3.95},{3.02,4.77}});
    if(Id==0) // Zoe, spindle and whorl.
    {
        Mark({{.47,3.98},{-.56,-3.96}});
        Mark({{-1.94,-2.03},{1.27,-2.21}});
        Mark({{.38,3.03},{-1.43,1.11},{-.34,-1.86},{1.46,.94},{.38,3.03}});
        Mark({{-.91,1.41},{1.43,.86},{-1.07,.29},{.74,-.23}});
    }
    else if(Id==1) // Petros, fish.
    {
        Mark({{-2.69,.11},{-1.39,1.41},{-.06,1.51},{2.34,-1.32},{2.34,1.69},
            {-.05,-1.24},{-1.65,-1.09},{-2.69,.11}});
        B.Pin(Tablet.At(-12.34,-.12,1.46),.27,Ink);
    }
    else // Myron, two-handled jug.
    {
        Mark({{-1.33,2.41},{1.33,2.41}});
        for(double S:{-1.,1.})
        {
            Mark({{S*.86,2.39},{S*.78,1.38},{S*1.55,.16},{S*1.26,-1.33},{S*.56,-2.74},{0.,-2.74}});
            Mark({{S*.82,1.79},{S*2.11,2.01},{S*2.27,.86},{S*1.55,.16}});
        }
    }
    Name(B,Id);
    B.Pin(Eye,1.08,Gold);
    Glint(B,Tablet,-13.84,4.37,2.42,5.24);
}

static FTransform Site(int32 Index,const FVector& Centre)
{
    static const FVector Positions[]={{-540.,-416.,0.},{0.,420.,0.},{525.,-412.,0.},
        {-350.,0.,0.},{630.,120.,0.}};
    static constexpr double Yaw[]={-90.,90.,-90.,0.,12.};
    const int32 Id=Index>=FirstBier?Index-FirstBier:Index;
    return FTransform(FRotator(0.,Yaw[Id],0.),Centre+Positions[Id]);
}

static void Build(FBench& B,int32 Index)
{
    if(Index>=FirstBier)Bier(B,Index-FirstBier);
    else if(Index==BellIndex)Stand(B);
    else if(Index==SealIndex)Seal(B);
    else Tag(B,Index);
}

static bool Present(int32 Index,int32 Phase,int32 Rescued)
{
    return Phase>=3&&Phase<=8&&(Index>=SealIndex||(Rescued&(1<<Index))==0);
}

static bool Shines(int32 Index,int32 Phase)
{
    return Index<SealIndex||(Index==SealIndex&&Phase==3)||(Index==BellIndex&&Phase==5);
}
}

bool FCryptEvidence::Begin(AActor& Owner,const FVector& Centre)
{
    using namespace RegiaCryptEvidence;
    Release();
    if(GUsingNullRHI)return true;
    for(int32 I=0;I<int32(UE_ARRAY_COUNT(Parts));++I)
    {
        FBench B;
        Build(B,I);
        auto* Mesh=NewObject<UProceduralMeshComponent>(&Owner,NAME_None,RF_Transient);
        Parts[I]=Mesh;
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCastShadow(true);
        Mesh->SetCullDistance(2900.f);
        Mesh->SetWorldTransform(Site(I,Centre));
        Mesh->SetVisibility(false);
        B.Apply(*Mesh);
        if(I==BellIndex)
        {
            // The sheet precedes the glint. Share the sack's matte material.
            const int32 Slip=Mesh->GetNumSections()-2;
            Mesh->SetMaterial(Slip,Mesh->GetMaterial(Slip-1));
            Mesh->SetMeshSectionVisible(Slip,false);
        }
        Mesh->RegisterComponent();
        if(!Mesh->IsRegistered()||Mesh->GetNumSections()==0)
        {
            Release();
            return false;
        }
    }
    return true;
}

void FCryptEvidence::Advance(float Seconds,int32 Phase,int32 Rescued)
{
    using namespace RegiaCryptEvidence;
    if(!FMath::IsFinite(Seconds))Seconds=0.f;
    for(int32 I=0;I<int32(UE_ARRAY_COUNT(Parts));++I)
    {
        auto* Mesh=Parts[I].Get();
        if(!Mesh)continue;
        const bool Show=Present(I,Phase,Rescued);
        if(Mesh->IsVisible()!=Show)Mesh->SetVisibility(Show);
        if(!Show||I>=FirstBier)continue;
        const int32 Last=Mesh->GetNumSections()-1;
        if(I==BellIndex&&Mesh->IsMeshSectionVisible(Last-1)!=(Phase==7))
            Mesh->SetMeshSectionVisible(Last-1,Phase==7);
        const bool Lit=Shines(I,Phase);
        if(Mesh->IsMeshSectionVisible(Last)!=Lit)Mesh->SetMeshSectionVisible(Last,Lit);
        if(!Lit)continue;
        if(auto* Glow=Cast<UMaterialInstanceDynamic>(Mesh->GetMaterial(Last)))
        {
            const float T=.5f+.5f*FMath::Cos(Seconds*2.41f+I*1.73f);
            const float Bright=1.7f+6.12f*T*T*T;
            Glow->SetVectorParameterValue(TEXT("Glow"),FLinearColor(Bright,Bright*.61f,Bright*.136f));
        }
    }
}

void FCryptEvidence::Release()
{
    for(auto& Part:Parts)
    {
        if(auto* Mesh=Part.Get())Mesh->DestroyComponent();
        Part.Reset();
    }
}

bool FCryptEvidence::Verify(FString& Report)
{
    using namespace RegiaCryptEvidence;
    int32 Triangles=0,Sections=0;
    for(int32 I=0;I<8;++I)
    {
        FBench B;
        Build(B,I);
        const bool OwnsGlint=!B.Sections[int32(EFinish::Ember)].Faces.IsEmpty();
        if(OwnsGlint!=(I<FirstBier))return false;
        const FVector Max=I==BellIndex?FVector(36.,49.,145.):I==SealIndex?
            FVector(32.,32.,101.):FVector(33.,97.,70.);
        int32 Faces=0;
        for(const auto& Part:B.Sections)
        {
            if(Part.Points.IsEmpty())continue;
            ++Sections;
            if(Part.Faces.IsEmpty()||Part.Faces.Num()%3||Part.Normals.Num()!=Part.Points.Num()||
                Part.UV.Num()!=Part.Points.Num()||Part.Colours.Num()!=Part.Points.Num())return false;
            Faces+=Part.Faces.Num()/3;
            for(int32 Index:Part.Faces)if(!Part.Points.IsValidIndex(Index))return false;
            for(int32 J=0;J<Part.Faces.Num();J+=3)
            {
                const auto& A=Part.Points[Part.Faces[J]];
                const auto& C=Part.Points[Part.Faces[J+1]];
                const auto& D=Part.Points[Part.Faces[J+2]];
                if(FVector::CrossProduct(C-A,D-A).SizeSquared()<1.e-18)
                {
                    Report+=FString::Printf(TEXT("Crypt evidence part %d has a collapsed triangle.\n"),I);
                    return false;
                }
            }
            for(int32 J=0;J<Part.Points.Num();++J)
            {
                const FVector& V=Part.Points[J];
                if(V.ContainsNaN()||Part.Normals[J].ContainsNaN()||!Part.Normals[J].IsNormalized()||
                    FMath::Abs(V.X)>Max.X||FMath::Abs(V.Y)>Max.Y||V.Z<-.5||V.Z>Max.Z)
                {
                    Report+=FString::Printf(TEXT("Crypt evidence part %d out of bounds at %s.\n"),I,*V.ToString());
                    return false;
                }
            }
        }
        if(Faces<500||Faces>65000)return false;
        Triangles+=Faces;
    }
    for(int32 Phase=2;Phase<=9;++Phase)for(int32 Mask=0;Mask<8;++Mask)
    {
        const bool InCrypt=Phase>=3&&Phase<=8;
        for(int32 I=0;I<3;++I)
        {
            if(Present(I,Phase,Mask)!=(InCrypt&&!(Mask&(1<<I)))||
               Present(I+FirstBier,Phase,Mask)!=InCrypt||!Shines(I,Phase))return false;
        }
        if(Present(SealIndex,Phase,Mask)!=InCrypt||Present(BellIndex,Phase,Mask)!=InCrypt||
           Shines(SealIndex,Phase)!=(Phase==3)||Shines(BellIndex,Phase)!=(Phase==5))return false;
    }
    Report+=FString::Printf(TEXT("Crypt evidence, %d triangles in %d sections, all tag masks and phases.\n"),
        Triangles,Sections);
    return true;
}

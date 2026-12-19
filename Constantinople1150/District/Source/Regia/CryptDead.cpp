#include "CryptDead.h"

// Original fictional attendants of Saint Thekla. The mesh is authored at
// life size in centimetres. Build each rigid piece once and let CryptMotion
// move it. Dye and grime are vertex colours on the existing district shells.
namespace RegiaCryptDead
{
using YardForge::FBench;
using YardForge::FPoint;
using YardForge::Tau;
using V=FVector;
using M=YardForge::EFinish;

static const V X(1.,0.,0.),Y(0.,1.,0.),Z(0.,0.,1.);
constexpr uint32 Deep=0x5b5143,Clay=0x786b56,Sallow=0x9d9072,
    Shadow=0x372e29,Gum=0x362625,Void=0x140f12,Pearl=0xb5ccc8,Tooth=0xa89a78,
    Soil=0x554639,Soot=0x332d2b,Smoke=0x635648,Straw=0xc7ac85,Twine=0x8b714e,
    Bark=0x685032,Hide=0x51392c,Welt=0x2d221d,Iron=0x423d37,Worn=0x94856b;

static double Sn(double T){return FMath::Sin(T);}
static double Cs(double T){return FMath::Cos(T);}
static double Unit(double T){return FMath::Clamp(T,0.,1.);}
static double Bump(double X0,double R){const double T=Unit(1.-FMath::Abs(X0)/R);return T*T*(3.-2.*T);}
static double Grain(int32 I,int32 J)
{
    // Stable variation across the UV seam and between different poses.
    uint32 H=uint32(I)*15731u+uint32(J)*789221u;
    H=(H<<13)^H;
    return double((H*(H*H*15731u+789221u)+1376312589u)&65535u)/32767.5-1.;
}
static uint32 Mix(uint32 A,uint32 B,double U)
{
    const double T=Unit(U);
    auto Byte=[&](int32 Shift)
    {
        return uint32(double((A>>Shift)&255)*(1.-T)+double((B>>Shift)&255)*T+.5)<<Shift;
    };
    return Byte(16)|Byte(8)|Byte(0);
}

struct FDress
{
    uint32 Skin,Hair,LightHair,Flax,Trim,Breeches;
    double Fullness;
};
constexpr FDress Dress[]={
    {0x94866a,0x3a352e,0x857b6b,0xc9b698,0x844831,0x4e423a,1.},
    {0x786f55,0x635c50,0xb4a996,0xb19b77,0x594535,0x393130,1.065},
    {0x9c8e76,0x292627,0x675e51,0xbcb49e,0x694131,0x493b31,.962}
};

static void Loop(FBench& B,V At,V U,V W,double R,uint32 C,M Surface,int32 N=16)
{
    TArray<V> Path;
    for(int32 J=0;J<=N;++J)Path.Add(At+U*Cs(Tau*J/N)+W*Sn(Tau*J/N));
    B.Rod(Path,R,C,Surface,6);
}

// Elliptical loft, assembled from the lower end of each bone. The slight
// twist keeps the long vertical folds from looking machined.
struct FLayer
{
    double H,Depth,Width,Offset;
    uint32 Dye;
};
static void Loft(FBench& B,M Surface,const TArray<FLayer>& Rows,int32 N=16,double Crease=0.)
{
    B.Grid(Surface,Rows.Num(),N,true,[&](int32 I,int32 J)->FPoint
    {
        const FLayer& L=Rows[I];
        const double A=Tau*J/N;
        const double Fold=Crease*(.76*Sn(7.*A+.29*I)+.42*Cs(4.*A-.48*I));
        return {{L.Offset+(L.Depth+Fold)*Cs(A),(L.Width+Fold)*Sn(A),L.H},L.Dye,
            .96+.054*Sn(A*3.3+.7*I)+.047*Cs(A*17.+1.24*I)+.097*Fold};
    });
}

// Sculpted cross sections. The eleven depths run from the centre seam out
// to the ear. The rear arc continues to the nape. Subdivide between control
// points to blend brow, orbital floor, cheekbone and bridge in one surface.
struct FPlane
{
    double H,W,Back;
    double Depths[11];
};
constexpr FPlane Skull[]={
    {-6.22,5.73,-5.7, {8.79,8.74,8.68,8.46,8.13,7.52,6.28,4.68,3.34,1.38,-.5}},
    {-5.74,5.64,-6.5, {8.92,9.04,8.93,8.64,8.37,7.62,6.29,4.53,3.05,1.28,-.5}},
    {-5.12,5.91,-7.4, {8.76,8.86,8.84,8.46,8.08,7.46,6.27,4.43,2.96,1.11,-.6}},
    {-4.38,6.11,-8.1, {8.96,9.11,9.14,8.52,8.01,7.24,6.21,4.69,3.23,1.25,-.6}},
    {-3.81,6.32,-8.6, {10.8,9.74,9.64,8.86,8.12,7.46,6.42,4.97,3.57,1.57,-.7}},
    {-3.41,6.52,-9.1, {11.7,10.8,9.81,9.27,8.19,7.61,6.71,5.53,4.13,1.78,-.7}},
    {-2.81,6.77,-9.6, {11.6,10.7,9.32,8.84,8.24,7.92,7.34,6.11,4.88,2.42,-.6}},
    {-2.04,7.17,-10., {11.1,10.2,8.98,8.54,8.36,8.14,7.81,6.88,5.64,3.08,-.6}},
    {-1.21,7.48,-10.3,{10.6,9.87,8.62,8.27,8.08,7.94,7.91,7.06,5.88,3.17,-.8}},
    {-.44,7.48,-10.6, {10.2,9.48,8.24,7.85,7.61,7.44,7.54,6.92,5.64,3.02,-.9}},
    {.37,7.43,-10.8,  {9.76,9.12,7.98,7.29,7.12,7.05,7.16,6.68,5.26,2.88,-.9}},
    {1.15,7.4,-10.86, {9.44,8.96,7.91,7.34,7.14,7.09,7.18,6.56,5.12,2.65,-.94}},
    {1.85,7.38,-10.9, {9.27,9.16,8.77,8.48,8.27,8.01,7.67,6.66,5.08,2.57,-.95}},
    {2.54,7.39,-10.87,{9.48,9.53,9.54,9.32,9.03,8.73,8.09,7.02,5.35,2.79,-1.}},
    {3.18,7.48,-10.73,{9.39,9.39,9.29,9.04,8.78,8.58,7.99,6.96,5.14,2.45,-1.}},
    {4.05,7.67,-10.5, {9.15,9.15,9.06,8.84,8.58,8.23,7.54,6.51,4.89,2.36,-1.}},
    {5.64,7.76,-10.1, {8.88,8.84,8.73,8.49,8.16,7.68,6.94,5.94,4.56,2.19,-1.}},
    {7.04,7.52,-9.7,  {8.32,8.28,8.16,7.93,7.58,7.04,6.22,5.08,3.82,1.67,-1.}},
    {8.47,6.98,-9.15, {7.37,7.34,7.24,7.02,6.61,5.98,5.02,4.12,2.92,1.18,-1.}},
    {9.81,6.05,-8.02, {6.06,6.02,5.93,5.72,5.32,4.76,4.01,3.08,2.03,.87,-1.}},
    {10.91,4.66,-6.61,{4.65,4.61,4.52,4.33,4.12,3.66,3.12,2.29,1.34,.47,-1.}},
    {11.73,2.79,-4.54,{2.49,2.46,2.43,2.31,2.17,1.91,1.58,1.12,.54,-.14,-1.}},
    {12.08,.07,-1.07, {-.93,-.93,-.93,-.94,-.94,-.95,-.96,-.96,-.97,-.98,-1.}}
};
constexpr double Width[]={0.,.11,.21,.31,.42,.54,.675,.79,.892,.967,1.};

static V PlanePoint(const FPlane& L,int32 J)
{
    if(J<0)return V(L.Depths[1],-Width[1]*L.W,L.H);
    if(J<=10)return V(L.Depths[J],Width[J]*L.W,L.H);
    const double A=(J-10)*Tau/24.;
    return {L.Depths[10]+(L.Back-L.Depths[10])*Sn(A),L.W*Cs(A),L.H};
}
static void Head(FBench& B,int32 K)
{
    const FDress& D=Dress[K];
    constexpr int32 Half=32;
    const auto& Skin=B.Sections[int32(M::Leather)];
    const int32 Base=Skin.Points.Num();
    B.Grid(M::Leather,UE_ARRAY_COUNT(Skull),2*Half,true,[&](int32 I,int32 J)->FPoint
    {
        const FPlane& L=Skull[I];
        const int32 A=J>Half?2*Half-J:J,H=A/2;
        const double S=J>Half?-1.:1.;
        V P=PlanePoint(L,H);
        if(A%2)P=(P+PlanePoint(L,H+1))*.5625-(PlanePoint(L,H-1)+PlanePoint(L,H+2))*.0625;
        const double Eye=Bump(P.Y-3.36,3.18)*Bump(P.Z-.66,2.89);
        const double Hollow=Bump(P.Y-4.74,2.07)*Bump(P.Z+4.17,3.);
        const double Fold=Bump(P.Y-1.1+.31*P.Z,.72)*Bump(P.Z+4.48,2.6);
        const double Nose=Bump(P.Y,1.46)*Bump(P.Z+2.96,4.9);
        const double Front=Unit(P.X/4.);
        P.X+=Front*(Nose*(K==1?-.51:K==2?.26:0.)-.32*Fold-.45*Hollow+.09*Cs(P.Y+S)*Sn(P.Z*1.7));
        P.Y=P.Y*S*D.Fullness-.24*Nose*Front;
        P.Z+=Front*(.13*S*Eye-.14*Bump(P.Z+6.22,.84)*FMath::Abs(P.Y));
        if(I==0)P.Z-=1.29*Bump(P.X-3.54,3.91);
        uint32 C=Mix(D.Skin,Sallow,.4*Bump(P.Z-6.31,6.));
        C=Mix(C,Shadow,Front*(1.35*Eye+.68*Hollow+.46*Fold));
        C=Mix(C,K==1?D.Hair:Deep,.66*Bump(P.Z+6.21,2.1));
        const double Fade=Unit((11.72-P.Z)/5.);
        return {P,C,.94+Fade*(.084*Grain(I,J)+.042*Cs(2.27*J-1.42*I))-.11*Hollow};
    });
    // Continue the cheek under the moving jaw, keeping an open mouth.
    auto Surface=[&](int32 I,int32 J)
    {
        return Skin.Points[Base+(2*Half+1)*I+(J+2*Half)%(2*Half)];
    };
    B.Grid(M::Leather,4,2*Half,true,[&](int32 I,int32 J)->FPoint
    {
        const V P=Surface(0,J);
        const double U=1.-I/3.,Side=Bump(P.X-3.42,3.94);
        const V Inner(1.62+.31*P.X,.42*P.Y,-7.03+.51*Unit(P.X/6.));
        V At=FMath::Lerp(P,Inner,U*U);
        At.Z-=1.18*Side*Sn(UE_DOUBLE_PI*U);
        return {At,Mix(D.Skin,Deep,U*.84),.94-.19*U};
    });
    // Follow the actual skull surface instead of floating painted detail
    // in front of it. Short, broken furrows disappear toward the temples.
    for(int32 I=0;I<3;++I)
    {
        TArray<V> Line;
        TArray<double> Thickness;
        const int32 Extent=I==2?8:11;
        for(int32 J=-Extent;J<=Extent;++J)
        {
            const double T=.16+.41*(I%2)+.073*Sn(.46*J+I)+.045*Grain(I,J);
            const V P=FMath::Lerp(Surface(15+I/2,J),Surface(16+I/2,J),T);
            Line.Add(P+X*.006);
            Thickness.Add(.013+.036*Bump(J,Extent));
        }
        B.Rod(Line,.047,Mix(D.Skin,Deep,.42),M::Leather,4,Thickness);
    }
    // Upper lip and oral shadow extend behind the articulated mandible.
    B.Stud({6.12,0.,-6.31},{1.88,3.56,1.94},Void,M::Leather,11);
    B.Rod({{7.56,-3.01,-6.45},{8.51,-1.93,-6.05},{8.89,-.64,-5.89},
        {8.83,0.,-6.01},{8.92,.56,-5.92},{8.51,1.94,-6.05},{7.57,3.07,-6.46}},
        .25,Gum,M::Leather,6,{.06,.18,.27,.18,.24,.18,.06});
    for(int32 I=-3;I<=3;++I)
    {
        if(I==1&&K==1)continue;
        B.Stud({8.37-.094*I*I,.727*I,-6.32},{.27,.36,I==2?.24:.38},Tooth,M::Leather,5);
    }
    for(double S:{-1.,1.})
    {
        const double Side=S*D.Fullness;
        const int32 Sign=S>0.?1:-1;
        B.Rod({Surface(5,Sign*5),Surface(4,Sign*6),Surface(3,Sign*7),
            Surface(2,Sign*8),Surface(1,Sign*9),Surface(0,Sign*10)},
            .062,Deep,M::Leather,5,{.018,.061,.082,.097,.069,.021});
        B.Stud({9.31,-.12+1.18*Side,-3.63},{.85,.82,.62},Clay,M::Leather,9);
        B.Stud({9.81,-.12+1.08*Side,-4.01},{.37,.48,.17},Shadow,M::Leather,8);

        // Small cloudy irises sit below heavy brows. Reserve emissive
        // material for the pinprick of reflected light in the pupil.
        const double H=.76+.11*S;
        const V Eye(7.68,3.14*Side,H);
        B.Stud(Eye,{.84,1.61,.77},0x352e2a,M::Leather,12);
        B.Stud(Eye+X*.29,{.66,1.32,.55},K==2&&S<0.?0x483d34:0x686553,M::Leather,12);
        B.Stud(Eye+V(.91,-.12*S,0.),{.12,.414,.383},0x435257,M::Enamel,10);
        if(K!=2||S>0.)
            B.Stud(Eye+V(1.,-.13*S,.02),{.12,.235,.22},Pearl,M::Ice,9);
        for(double L:{-1.,1.})
        {
            TArray<V> Lid;
            for(int32 I=0;I<=8;++I)
            {
                const double U=I/8.,Curve=Sn(UE_DOUBLE_PI*U);
                Lid.Add({8.15+.43*Curve-.59*U,(1.57+3.21*U)*Side,
                    H-.12+.14*U+(L<0.?-.32:.58)*Curve});
            }
            B.Rod(Lid,.18,L>0.?Shadow:Deep,M::Leather,6,{.04,.12,.2,.19,.18,.18,.21,.17,.04});
        }
        B.Rod({{9.11,1.22*Side,2.16},{9.19,2.11*Side,2.47},{8.87,3.64*Side,2.79},
            {8.05,4.81*Side,2.68},{7.15,5.76*Side,2.28},{6.32,6.19*Side,1.96}},
            .29,D.Hair,M::Leather,7,{.04,.23,.29,.21,.12,.02});
        B.Rod({{8.48,1.58*Side,-.15},{7.98,2.38*Side,-.66},{7.83,3.78*Side,-.94},
            {7.88,4.88*Side,-.57},{7.27,5.71*Side,-.11}},
            .14,Clay,M::Leather,5,{.01,.085,.087,.07,.01});

        // A folded helix with a sunken concha, and a separate tragus.
        B.Stud({.57,7.51*Side,-.88},{1.46,1.31,2.96},Clay,M::Leather,11);
        B.Stud({1.37,8.23*Side,-.76},{.57,.41,1.72},Shadow,M::Leather,10);
        B.Rod({{1.93,7.51*Side,.09},{1.79,8.03*Side,1.04},{.87,8.59*Side,1.92},
            {-.17,8.74*Side,1.27},{-.66,8.71*Side,-.43},{.02,8.56*Side,-1.86},
            {1.,8.34*Side,-3.01},{1.79,7.87*Side,-2.44},{1.82,7.66*Side,-1.46}},
            .36,Clay,M::Leather,7,{.11,.26,.36,.34,.29,.31,.48,.28,.12});
        B.Rod({{1.14,8.67*Side,.65},{1.44,8.66*Side,.1},{1.26,8.55*Side,-.94},
            {1.69,8.24*Side,-1.53}},.2,D.Skin,M::Leather,6);
    }
}

// Hair recedes to the nape. Tufts start on the scalp, then sweep around
// the ear. The second attendant has a silver mane, the third a brow wrap.
static void Hair(FBench& B,int32 K)
{
    const FDress& D=Dress[K];
    auto Locks=[&](double U,double T)
    {
        const double A=1.085+(Tau-2.17)*U;
        const double Behind=(1.-Cs(A))*.5;
        const double High=5.76+3.14*Behind+(K==1?1.46:K==2?-1.28:0.);
        const double Low=1.34-8.23*Behind+(K==1?-2.61:K==2?.74:0.);
        const double H=High+(Low-High)*T+T*T*(.72*Sn(29.*A)+.5*Cs(13.*A));
        const double Groove=.36*Sn(22.*A-2.5*T)+.19*Sn(41.*A+T);
        const double Pillow=.7*Sn(T*3.74)+Groove+.31*T;
        const double W=7.68-Unit((H-6.)/6.)*2.27-Unit(-H/6.)*1.82+Pillow;
        const double R=9.81-Unit((H-5.)/6.)*2.57-Unit(-H/6.)*.98+Pillow;
        const double Sweep=A+.34*T*Sn(A);
        return V(-1.+R*Cs(Sweep),W*Sn(Sweep)*D.Fullness,H);
    };
    B.Grid(M::Leather,10,55,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=J/54.,T=1.-I/9.;
        return {Locks(U,T),I==9?Mix(D.Hair,D.Skin,.51):D.Hair,
                .94+.25*Cs(3.31*J+.46*I)+.16*Sn(5.82*J+.29*I)};
    });
    for(int32 I=0;I<38;++I)
    {
        const double U=(I+.38)/38.;
        const double End=1.+.1*Cs(1.71*I);
        TArray<V> Path;
        for(int32 J=0;J<6;++J)
        {
            const double T=.18+.16*Sn(2.41*I)+(End-.18-.16*Sn(2.41*I))*J/5.;
            V P=Locks(U+.012*Sn(J+I*3.),T);
            P.X*=1.01;
            P.Y*=1.035;
            P.Z-=J==5?.72+.55*Cs(2.97*I):0.;
            Path.Add(P);
        }
        B.Rod(Path,.13,I%4==0?D.LightHair:I%3==0?Deep:D.Hair,M::Leather,4,
            {.025,.14,.17,.15,.12,.017});
    }
    if(K!=2)return;
    B.Grid(M::Cloth,7,38,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/38.;
        const double R=10.68+.17*Sn(4.16*I+A)-.13*I;
        const double W=8.63+.18*Sn(2.33*I+A)-.061*I;
        return {{-.86+R*Cs(A),W*Sn(A),4.08+.67*I+.77*Sn(A+.55)},
            I==0?D.Trim:I==4?Twine:D.Flax,.84+.19*Cs(8.*A+.52*I)};
    });
    B.Rod({{-.19,8.06,5.32},{-2.26,8.81,4.37},{-4.92,8.74,2.41},
        {-6.19,8.71,-.38},{-6.47,8.52,-3.39},{-7.36,8.22,-6.91}},
        1.,D.Flax,M::Cloth,6,{1.38,1.23,.87,.82,.64,.16});
}

static void Mandible(FBench& B,int32 K)
{
    const FDress& D=Dress[K];
    struct FChin {double Front,Back,W,Low,High;uint32 Dye;};
    const FChin Chin[]={
        {6.31,5.68,.36,-10.79,-10.72,Deep},
        {7.88,3.91,2.41,-10.57,-9.97,Clay},
        {8.59,1.76,3.79,-9.69,-8.76,Clay},
        {8.73,-.53,4.68,-8.96,-7.16,D.Skin},
        {8.51,-.96,5.21,-8.01,-5.65,D.Skin},
        {8.59,-1.06,5.45,-7.47,-4.46,Deep},
        {8.93,-1.12,5.49,-6.96,-3.12,Clay},
        {8.74,-.93,5.29,-6.41,-1.36,Gum},
        {7.72,-.74,4.91,-6.17,-.81,Shadow}
    };
    B.Grid(M::Leather,UE_ARRAY_COUNT(Chin),32,true,[&](int32 I,int32 J)->FPoint
    {
        const FChin& L=Chin[I];
        const double A=Tau*J/32.,U=.5+.5*Cs(A);
        const double Side=Sn(A),Rise=Unit((.5-Cs(A))/.61);
        const double Vary=.09*Sn(21.*A+I);
        const double H=L.Low+(L.High-L.Low)*Rise+.07*Sn(3.*A);
        const double Dimple=.24*Bump(Side,.24)*Bump(H+8.6,1.8);
        const uint32 C=Mix(Mix(L.Dye,D.Skin,Unit((.93-U)*5.2)),D.Hair,
            .37*Unit((.63-U)*2.6)+.29*Bump(H+10.,1.9));
        const double Tuck=Unit((I-1.)/3.)*Bump(U-.71,.29);
        return {{L.Back+(L.Front-L.Back)*U+Vary-Dimple-1.84*Tuck,
            (L.W-1.21*Tuck)*Side*D.Fullness,H},C,
            .93+.13*Sn(A*14.+.12*I)+.065*Cs(A*5.7+I)};
    });
    B.Rod({{7.68,-2.82,-6.64},{8.51,-1.48,-6.59},{8.79,.13,-6.56},
        {8.51,1.53,-6.59},{7.68,2.82,-6.64}},.28,Deep,M::Leather,7,{.04,.25,.34,.26,.04});
    for(int32 I=-2;I<=2;++I)
        B.Stud({8.12-.083*I*I,.74*I,-6.32},{.31,.32,.28},Tooth,M::Leather,5);

    // Unshaven jaw on the keeper, a longer uncombed beard on his elder.
    const double Beard=K==1?3.58:.19;
    if(K==1)
    {
        B.Grid(M::Leather,6,31,false,[&](int32 I,int32 J)->FPoint
        {
            const double U=(J-15.)/15.,A=1.44*U,T=1.-I/5.;
            const double W=4.61+.39*Sn(T*3.54)-.63*T;
            const double H=-7.91+1.06*U*U-T*(5.41-1.27*U*U+.53*Grain(2,J));
            return {{4.02+W*Cs(A)-.41*T+.24*Cs(2.48*J+.36*I),W*Sn(A),H},
                I==5?Clay:D.Hair,.93+.27*Grain(11,J)+.12*Sn(7.*A+.81*I)};
        });
    }
    for(int32 I=-16;I<=16;++I)
    {
        const double U=I/16.,A=U*1.41;
        const double R=Beard*(.83+.24*Grain(I,K))+.36*Grain(I,11);
        const double H=-9.37+1.62*U*U+.37*Grain(I,14);
        const V P(4.28+4.13*Cs(A),4.56*D.Fullness*Sn(A),H);
        const double Tuft=K==1?.21:.058;
        B.Rod({P+V(-.35,-.17*U,1.12),P+V(.13,.13*U,.12),
            P+V(-.09,-.52*U,-R),P+V(-.65,-.89*U+.33*Grain(I,21),-R-.81)},.24,
            I%4==1?D.LightHair:Mix(D.Hair,Clay,.22),M::Leather,4,{.05,Tuft,Tuft*.74,.012});
    }
}

// The neckline exposes a narrow sternum, collarbones and two neck tendons.
// The skull can turn or pitch independently inside the top of this loft.
static void Tunic(FBench& B,int32 K)
{
    const FDress& D=Dress[K];
    Loft(B,M::Leather,{
        {35.,9.9,14.,0.,Shadow},{44.,10.72,16.41,.02,Deep},
        {51.,9.61,14.22,.06,D.Skin},{54.,8.66,12.2,.24,Clay},
        {56.3,7.54,9.4,.66,D.Skin},{58.31,6.58,7.13,.92,D.Skin},
        {60.6,5.62,5.73,1.37,Clay},{64.45,5.24,5.16,2.68,D.Skin},
        {68.93,5.73,5.43,3.97,Deep},{71.2,4.76,4.85,4.35,Deep}
    },24,.19);
    for(double S:{-1.,1.})
    {
        B.Rod({{8.31,1.39*S,52.},{7.79,2.48*S,55.5},{6.32,3.19*S,59.47},
            {5.79,4.16*S,62.43},{5.03,4.93*S,65.71},{4.21,5.11*S,69.28}},
            .59,Clay,M::Leather,8,{.09,.44,.53,.62,.64,.31});
        B.Rod({{8.57,1.16*S,53.27},{8.29,3.44*S,54.52},{7.11,6.04*S,55.43},
            {4.32,9.31*S,55.81},{2.11,13.43*S,56.22}},
            .63,D.Skin,M::Leather,7,{.14,.39,.54,.63,.14});
    }
    // Where the tunic bunches above the girdle, each fold narrows into a
    // separate pleat. The placket opens near the throat, the back stays high.
    struct FFold {double H,R,W,Dx,Gap,Amplitude,Shade;};
    const FFold Rows[]={
        {2.4,10.41,14.1,-.32,0.,.36,.62},{6.9,11.21,14.91,-.33,0.,.56,.68},
        {10.4,11.49,15.26,-.24,0.,.51,.67},{11.8,12.15,16.04,-.22,0.,.88,.73},
        {13.4,12.66,17.23,-.32,0.,1.37,.93},{16.22,13.14,18.27,-.29,0.,1.56,1.},
        {19.26,12.49,17.22,-.49,0.,1.32,.93},{23.61,12.09,16.87,-.66,0.,1.06,.89},
        {28.4,12.18,17.5,-.77,0.,.86,.94},{33.51,12.45,18.08,-.78,0.,.85,1.},
        {38.61,12.89,18.81,-.71,0.,.78,.93},{40.4,13.01,19.12,-.65,.054,.69,.96},
        {44.,13.08,19.73,-.67,.086,.7,.99},{48.17,12.96,20.47,-.72,.095,.63,.96},
        {51.83,12.71,21.62,-.73,.101,.61,.97},{54.52,12.04,22.01,-.81,.108,.56,1.},
        {56.74,11.63,21.62,-.67,.119,.54,.99},{58.34,11.07,19.12,-.34,.132,.51,.97},
        {59.52,10.51,16.18,-.14,.156,.42,.96},{60.29,9.91,12.42,.14,.191,.29,.96},
        {60.41,9.19,9.71,.52,.245,.28,.69}
    };
    constexpr int32 N=UE_ARRAY_COUNT(Rows),Around=76;
    auto At=[&](int32 I,double U)
    {
        const FFold& L=Rows[I];
        const double A=L.Gap+(Tau-2.*L.Gap)*U;
        const double Gather=1.+.16*Sn(A*2.+I*.42+K);
        const double Crinkle=.51*Sn(13.*A+.19*I+K)+.42*Cs(7.*A-.16*I)
            +.31*Sn(17.*A-.03*I)+.14*Cs(A*4.+I*1.32);
        const double Fold=L.Amplitude*Crinkle*Gather+.16*Sn(22.*A+.23*I);
        const double Rim=Unit((I-13.)/7.);
        const double Scoop=Rim*(6.23*Unit(Cs(A))+.35*Cs(2.*A)-.48*Sn(A));
        const double Tuck=3.42*Bump(L.H-12.61,10.54)*Unit(Cs(A));
        return V(L.Dx+(L.R+Fold)*Cs(A)-Tuck,(L.W*D.Fullness+Fold)*Sn(A),
            L.H-Scoop+.55*Sn(2.*A+.24*I)+.26*Sn(6.*A-I*.39));
    };
    auto Cloth=[&](int32 I,int32 J)->FPoint
    {
        const V P=At(I,double(J)/Around);
        const double Dirt=.56*Bump(P.Y-8.*Sn(K+2.),6.2)*Bump(P.Z-27.41,18.)*Unit(P.X/8.);
        const double Wear=.26*Bump(P.Y+9.,5.8)*Bump(P.Z-51.12,14.);
        const uint32 C=Mix(D.Flax,Smoke,Dirt+Wear+.11*Sn(.22*J+.88*I)+.22*Grain(I,J));
        const bool Edge=I>=11&&(I==N-1||J==0||J==Around);
        return {P,Edge?D.Trim:C,Rows[I].Shade+.19*Grain(J,I)+.11*Sn(J*1.81+.23*I)};
    };
    auto& Fabric=B.Sections[int32(M::Cloth)];
    const int32 Seam=Fabric.Points.Num();
    B.Grid(M::Cloth,N,Around+1,false,Cloth);
    // Weld the shading below the open slit. UVs still occupy both sides
    // of the join so the panel can open naturally above the sternum.
    for(int32 I=0;I<=10;++I)
    {
        const int32 L=Seam+I*(Around+1),R=L+Around;
        const V Normal=(Fabric.Normals[L]+Fabric.Normals[R]).GetSafeNormal(1.e-9,X);
        Fabric.Normals[L]=Normal;
        Fabric.Normals[R]=Normal;
        Fabric.Colours[R]=Fabric.Colours[L];
    }
    // One continuous russet woven binding around the neck and down the slit.
    TArray<V> Binding;
    for(int32 I=10;I<N-1;++I)Binding.Add(At(I,0.));
    for(int32 J=0;J<=Around;++J)Binding.Add(At(N-1,double(J)/Around));
    for(int32 I=N-2;I>=10;--I)Binding.Add(At(I,1.));
    B.Rod(Binding,.51,D.Trim,M::Cloth,6);
    for(int32 I=1;I<Binding.Num();I+=2)
    {
        const V A=Binding[I-1],Delta=Binding[I]-A;
        const V Out=V(A.X*.08,A.Y*.04,A.Z>52.?.79:.03).GetSafeNormal();
        B.Rod({A+Out*.51,A+Delta*.47+Out*.53},.099,Straw,M::Cloth,4);
    }
    // Two loops crossing over the throat. Leave a shadow beneath the slit.
    for(int32 I:{12,13})
    {
        const V P=At(I,0.),Q=At(I,1.);
        B.Rod({P,P+X*.57,(P+Q)*.5+V(.64,0.,-.32),Q+X*.46,Q},.16,Twine,M::Cloth,6);
        B.Pin(P+X*.35,.37,Bark,M::Cloth,6);
    }
}

// A pair of twisted hemp cords follow the hips. The hanging ends untwist
// below the knot. The key strap passes through both courses on the left.
static void Girdle(FBench& B,int32 K)
{
    const FDress& D=Dress[K];
    Loft(B,M::Cloth,{{-10.32,9.89,14.56,0.,D.Breeches},{-4.37,12.26,17.82,-.21,Smoke},
        {1.21,13.31,18.24,-.16,D.Flax},{5.92,13.95,18.18,.18,D.Flax},
        {9.53,13.49,17.83,.11,D.Flax},{11.21,12.6,16.84,.17,Smoke},
        {13.54,10.19,14.67,.86,D.Flax},{15.21,7.61,11.53,1.21,D.Flax}},28,.29);
    for(int32 Course=0;Course<2;++Course)
    {
        for(int32 Strand=0;Strand<2;++Strand)
        {
            TArray<V> Path;
            for(int32 I=0;I<=88;++I)
            {
                const double A=Tau*I/88.,Twist=16.*A+Strand*Tau*.5+Course;
                const double R=.59*Cs(Twist);
                Path.Add({.61+(14.62+R)*Cs(A),(18.92+.53*(D.Fullness-1.)*18.+R)*Sn(A),
                    6.33+2.34*Course+.51*Sn(Twist)+1.18*Sn(A+.49+Course*.29)});
            }
            B.Rod(Path,.86,Strand==1?Twine:Bark,M::Cloth,5);
        }
    }
    B.Rod({{13.71,-3.93,9.32},{14.88,-2.42,9.81},{15.79,-1.48,8.68},
        {15.92,-.38,6.16},{14.97,1.37,5.83},{13.87,2.16,7.29},{14.13,1.57,9.07},
        {15.13,.08,10.32},{15.94,-1.88,9.25},{16.53,-2.04,7.48},{15.82,-1.21,5.02}},
        1.14,Twine,M::Cloth,8);
    B.Rod({{14.11,3.07,8.93},{15.13,2.26,9.51},{16.51,.15,9.37},
        {16.89,-.86,8.61},{16.54,-1.48,6.98},{15.79,-.28,5.71}},
        .92,Straw,M::Cloth,7);
    for(double S:{-1.,1.})
    {
        const double H=K==1?16.+S*6.:K==2?10.+S*2.:21.+S*5.;
        V End(0.,0.,0.);
        for(int32 Strand=0;Strand<2;++Strand)
        {
            TArray<V> Cord;
            for(int32 I=0;I<=20;++I)
            {
                const double U=I/20.,T=Tau*(3.5*U+Strand*.5);
                End=V(16.56+(.46*H)*U+.55*Cs(U*4.+S),S*(.77+1.8*U)-2.21*U,6.16-H*U);
                Cord.Add(End+V(.39*Cs(T),.39*Sn(T),0.));
            }
            B.Rod(Cord,.67,Strand?Twine:Bark,M::Cloth,6);
        }
        for(int32 I=0;I<8;++I)
        {
            const double A=I*Tau/8.;
            B.Rod({End+V(.51*Cs(A),.57*Sn(A),.28),
                End+V(.86*Cs(A),.96*Sn(A),-1.82),
                End+V(1.26*Cs(A),1.54*Sn(A),-3.33+Grain(I,K))},
                .26,I%2?Twine:Straw,M::Cloth,4,{.32,.22,.025});
        }
    }
    const double W=D.Fullness;
    B.Rod({{9.36,-12.99*W,9.73},{11.74,-13.96*W,8.72},{12.17,-14.09*W,6.21},
        {12.31,-14.13*W,3.48},{11.47,-13.64,1.61},{9.31,-12.74,3.02},{9.39,-12.75,6.54}},
        .83,Hide,M::Leather,7);
}

static void KeyRing(FBench& B)
{
    // Rusted double-bitted keys hang from a single bent iron bow. Their
    // different profiles stay readable in silhouette against the light flax.
    const V Across(.54,.84,0.),Out(.84,-.54,0.);
    const V Centre=Out*5.31-Z*3.02;
    B.Rod({Out*.81,Out*3.44+Z*.84,Centre+Z*4.56,Centre+Z*3.73},
        .68,Hide,M::Leather,6);
    Loop(B,Centre,Across*3.61,Z*4.09,.41,Iron,M::Metal,21);
    Loop(B,Centre+Out*.27,Across*3.61,Z*4.09,.094,Worn,M::Metal,20);
    for(double S:{-1.,1.})
    {
        const V Bow=Centre+Across*(1.41*S)-Z*4.79+Out*(.13*S);
        const V Lateral=(Across+Out*(.31*S)).GetSafeNormal();
        const V Axis=(Across*(S*.072)-Z+Out*.18).GetSafeNormal();
        const double H=S<0.?12.57:14.74;
        const V End=Bow+Axis*H;
        Loop(B,Bow,Lateral*1.27,Axis*1.58,.42,Iron,M::Metal,12);
        B.Rod({Bow+Axis*1.29,Bow+Axis*1.74,Bow+Axis*2.43,Bow+Axis*2.69,
            Bow+Axis*3.08,End-Axis*3.66,End-Axis*3.38,End-Axis*.38,End},
            .44,Iron,M::Metal,8,{.44,.57,.67,.76,.49,.49,.62,.48,.13});
        B.Rod({Bow+Axis*3.17+Out*.44,End-Axis*3.76+Out*.45},.092,Worn,M::Metal,4);
        const V Bit=Lateral*S;
        B.Rod({End-Axis*.77,End-Axis*.77+Bit*2.12,
            End-Axis*1.63+Bit*2.12,End-Axis*1.63+Bit*.88},
            .44,Iron,M::Metal,5);
        B.Rod({End-Axis*2.61,End-Axis*2.61+Bit*(S<0.?1.51:2.26)},.42,Iron,M::Metal,6);
    }
}

// The leg on each side carries half of the tunic below the rope. The
// two curved front edges overlap in repose and part with the leading knee.
static void Skirt(FBench& B,int32 K,double S)
{
    const FDress& D=Dress[K];
    constexpr int32 Rows=15,Columns=46;
    auto At=[&](double T,double U)
    {
        const double A=S*(-.049+(Tau*.5+.104)*U);
        const double Fold=Sn(14.*A+K+.34*T)+.6*Cs(7.*A-.3*T)+.32*Sn(24.*A+2.*T);
        const double Waving=Fold*(.63+T*.79);
        const double Rip=S<0.?Unit(1.-FMath::Abs(U-.224)/.101):0.;
        const double Vee=(K==1?8.43:K==2?15.89:13.07)*Rip;
        const double High=K==1?1.23:K==2?5.83:0.;
        const double Length=49.9-High-.84*Sn(5.*A)+1.87*Cs(A+.9*K);
        const double Tatters=2.6*Sn(23.*A+K)+1.57*Cs(14.*A)+1.19*Sn(53.*A);
        const double Depth=13.6+6.41*T+Waving+2.38*Bump(T-.32,.39)*Unit(-Cs(A));
        return V(-1.08*T+Depth*Cs(A),
            (17.41*D.Fullness+5.13*T+Waving+1.92*Bump(T-.31,.39))*Sn(A),
            7.61-Length*T+T*T*T*(Tatters+Vee)+.77*Sn(4.*A-T));
    };
    B.Grid(M::Cloth,Rows,Columns+1,false,[&](int32 I,int32 J)->FPoint
    {
        const double T=1.-I/double(Rows-1),U=(S<0.?Columns-J:J)/double(Columns);
        const V P=At(T,U);
        const double Streak=.25*Sn(43.*U+.42*T+K)+.19*Cs(31.*U+2.81*T);
        const double Dirt=Unit(.83*T*T*T+Streak+.21*Grain(I,J)+.19*Bump(T-.16,.27));
        const uint32 C=Mix(D.Flax,Smoke,Dirt*.78);
        return {P,I==0?Mix(C,Twine,.47):C,.91+.08*Sn(33.*U+I*.49)+.13*Grain(J,I)-.15*Dirt};
    });
    TArray<V> Stitch;
    for(int32 I=0;I<Rows;++I)Stitch.Add(At(I/double(Rows-1),.515));
    B.Rod(Stitch,.165,Twine,M::Cloth,5);
    for(int32 I=0;I<Columns;++I)
    {
        const V P=At(1.,(I+.24)/Columns);
        const double L=1.79+1.11*Grain(I,K)+.44*Sn(7.54*I);
        const V Drift(.81*Grain(I,19),.76*Grain(I,11),-L);
        B.Rod({P+Z*.72,P+Drift*.51,P+Drift+X*.28},
            .19,I%3?Twine:Straw,M::Cloth,4,{.25,.11,.018});
    }
}

static void Sleeve(FBench& B,int32 K,double S)
{
    const FDress& D=Dress[K];
    // Rounded shoulder cap and an exposed elbow inside a wide scorched cuff.
    Loft(B,M::Leather,{{14.,3.71,3.62,0.,Deep},{24.,4.47,4.54,.21,Clay},
        {28.13,3.71,3.92,.48,D.Skin},{31.71,3.86,4.09,.06,Clay},
        {34.31,2.32,3.09,-.06,Deep},{34.59,.51,.51,0.,Deep}},14,.11);
    constexpr int32 N=26;
    const FLayer L[]={
        {-6.06,.07,.09,0.,D.Flax},{-5.19,4.96,4.83,-.86,D.Flax},
        {-2.54,7.11,6.91,-.52,D.Flax},{.46,7.98,7.71,-.32,D.Flax},
        {3.74,8.09,7.98,-.04,D.Flax},{8.41,7.83,7.64,.19,D.Flax},
        {12.63,7.21,7.36,.62,Mix(D.Flax,Soil,.29)},{16.42,7.31,7.19,.46,Mix(D.Flax,Soil,.51)},
        {20.61,7.29,7.12,.67,Smoke},{23.38,7.68,7.36,.52,Soil},
        {26.87,7.54,7.71,.38,Soot},{30.21,7.68,8.04,.14,Smoke}
    };
    constexpr int32 Count=UE_ARRAY_COUNT(L);
    auto At=[&](int32 I,double A)
    {
        const double T=I/double(Count-1);
        const double R=.69*Sn(9.*A+T*2.4)+.74*Sn(4.*A-T*2.87)+.33*Sn(11.*A+3.54*I);
        const double Tatter=3.11*Sn(A*7.+K)+1.66*Cs(A*4.+S)+2.04*Cs(A);
        const double Tear=K==2&&S>0.?9.3*Bump(A-1.13,1.3):0.;
        return V(L[I].Offset+(L[I].Depth+R*T)*Cs(A),(L[I].Width+R*T)*Sn(A),
            L[I].H+T*T*T*T*(Tatter-Tear)+.81*T*Cs(A*3.+I*.62));
    };
    B.Grid(M::Cloth,Count,N,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/N;
        const double Dirt=Unit((I-4.)/5.+.33*Sn(A*3.+.37*I+S)+.16*Grain(I,J));
        const uint32 C=Mix(L[I].Dye,Soot,.58*Dirt+.13*Grain(J,I));
        return {At(I,A),C,.95+.21*Grain(I,J)+.13*Cs(5.*A-.14*I)};
    });
    // Lapped sleeve seam and small loop stitches in the singed cloth.
    const double Seam=(S<0.?18.:6.)*Tau/N;
    TArray<V> SeamLine;
    for(int32 I=2;I<Count;++I)SeamLine.Add(At(I,Seam));
    B.Rod(SeamLine,.17,Smoke,M::Cloth,5);
    for(int32 I=3;I<Count-1;++I)
    {
        const V P=At(I,Seam);
        const V Rise(Cs(Seam)*.18,Sn(Seam)*.18,0.);
        B.Rod({At(I,Seam-.065),P+Rise,At(I,Seam+.065)},
            .088,I>6?Twine:Straw,M::Cloth,4);
    }
    for(int32 J=0;J<N;J+=2)
    {
        const V P=At(Count-1,Tau*J/N);
        B.Rod({P-Z*.51,P+Z*.69,P+V(.61*Sn(J),.5*Cs(J),1.62+Grain(K,J))},
            .13,J%3?Soil:Twine,M::Cloth,4,{.19,.12,.024});
    }
}

// Overlapping lengths of flax compress around the calf and wrist. Each
// course rises more on one side. Opposing binds cross the broad diagonals.
static void Wrapping(FBench& B,int32 K,double S,bool Calf)
{
    const FDress& D=Dress[K];
    const double Start=Calf?11.03:4.32,End=Calf?42.03:26.18;
    const int32 Count=Calf?9:7;
    const double Step=(End-Start)/Count;
    auto Radius=[&](double U)
    {
        const double Swell=Calf?1.21:1.04;
        const double Base=Calf?5.37:3.79;
        return Base+Swell*Bump(U-.19,.56)-.97*U;
    };
    auto At=[&](double H,double A,double Lift)
    {
        const double U=Unit((H-Start)/(End-Start));
        const double R=Radius(U)+Lift+.11*Cs(5.*A+.69*H);
        return V(R*Cs(A)-.21*Sn(U*3.14),R*(Calf?1.:1.09)*Sn(A),H);
    };
    B.Grid(M::Cloth,Count*3+1,16,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/16.,T=I/(3.*Count);
        const double Slope=Step*(.39*Sn(A+S*4.61*T)+.23*Cs(2.*A+T));
        const double H=Start+T*(End-Start)+Slope;
        const uint32 C=Mix(D.Flax,Twine,.23+.13*Grain(J,I)+.51*(Calf?T:1.-T));
        return {At(H,A,I%3==1?.063:.21),I%3==0?Mix(C,Soil,.46):C,
            .98+.14*Grain(I,J)+.08*Cs(2.*A+.75*I)};
    });
    // Thin raised selvedges throw a dark line along each crossing.
    for(int32 I=1;I<Count;I+=2)
    {
        const double Height=Start+I*Step;
        const double Angle=S*(I%4==1?1.:-1.);
        B.Grid(M::Cloth,4,17,true,[&](int32 R,int32 J)->FPoint
        {
            const double A=Tau*J/17.;
            const double H=Height+Step*(Angle*.97*Cs(A)+.19*Sn(A+I)+.15*(R-1.51));
            const uint32 C=R==0?Soil:R==3?Twine:Mix(D.Flax,Twine,.22);
            return {At(H,A,R==0?.18:R==3?.29:.44),C,.95+.13*Grain(R,J)};
        });
    }
}

static void Forearm(FBench& B,int32 K,double S)
{
    const FDress& D=Dress[K];
    Loft(B,M::Leather,{{-2.04,2.51,3.26,0.,Deep},{.31,3.97,4.14,0.,Clay},
        {3.81,4.22,4.58,-.04,D.Skin},{8.22,4.17,4.26,-.13,Clay},
        {13.64,3.24,3.92,-.22,Deep},{20.04,2.81,3.11,-.11,Deep},
        {24.77,2.37,2.97,0.,Clay},{27.91,2.07,3.14,.33,D.Skin},
        {29.23,1.49,2.31,.42,Deep}},16,.11);
    Wrapping(B,K,S,false);
}

static void Hand(FBench& B,int32 K,double S)
{
    const FDress& D=Dress[K];
    Loft(B,M::Leather,{{-1.66,1.16,2.21,.2,Deep},{-.06,1.93,2.97,.31,Clay},
        {1.89,1.89,3.47,.19,D.Skin},{4.62,1.72,4.17,.03,Clay},
        {7.21,1.54,4.21,.16,D.Skin},{8.61,1.34,3.99,.26,D.Skin},
        {9.47,.78,3.19,.08,Clay},{9.68,.13,1.12,.03,Deep}},18,.08);
    // Knuckles stand proud of a narrow palm. Each fingertip ends on the
    // inside of the curl, with an opaque horn nail on the dorsal side.
    for(int32 I=0;I<4;++I)
    {
        const double Y0=(1.5-I)*1.91*S;
        const double Z0=9.12-.32*FMath::Abs(1.-I)-.17*I;
        const double Length=I==0?.92:I==1?1.:I==2?.94:.79;
        const double Curl=I==0?.82:I==1?1.:I==2?1.16:1.38;
        const double Spread=1.+.069*(K+1);
        const V Root(.31,Y0,Z0);
        const V First(.23+.13*I,Y0*Spread,Z0+3.92*Length);
        const V Middle(-.94*Curl,Y0*Spread*1.12,Z0+6.39*Length);
        const V Tip(-3.32*Curl,Y0*Spread*1.19,Z0+7.82*Length);
        B.Rod({{1.37,Y0*.51,.42},{1.88,Y0*.72,3.11},{1.63,Y0*.93,6.57},
            {1.48,Y0,8.31}},.21,D.Skin,M::Leather,6,{.05,.17,.23,.38});
        B.Rod({Root-Z*1.11,Root,Root*.47+First*.53,First,First*.43+Middle*.57,Middle,
            Middle*.48+Tip*.52,Tip,Tip+V(-.53*Curl,0.,.16)},.79,D.Skin,M::Leather,8,
            {.73,.99,.76,.88,.69,.73,.64,.51,.11});
        B.Stud(Root+V(.59,0.,-.17),{.82,.91,1.17},D.Skin,M::Leather,8);
        B.Rod({Middle+V(.43,0.,.53),Tip+V(.31,0.,.52),Tip+V(-.31,0.,.37)},
            .28,Deep,M::Leather,5,{.14,.33,.08});
        B.Rod({First+V(.77,-.39,.12),First+V(.89,0.,.11),First+V(.77,.39,.14)},
            .07,Deep,M::Leather,4);
    }
    B.Rod({{-.09,2.63*S,2.17},{-.82,3.62*S,4.12},{-1.86,4.78*S,5.08},
        {-3.16,5.37*S,6.88},{-4.78,5.12*S,8.74},{-5.57,4.46*S,10.02},
        {-5.79,4.18*S,10.11}},1.,D.Skin,M::Leather,9,{1.72,1.53,1.16,1.09,.83,.67,.13});
    B.Rod({{-4.59,5.69*S,8.83},{-5.21,5.07*S,9.86},{-5.54,4.71*S,10.03}},
        .28,Deep,M::Leather,5,{.06,.32,.09});
}

static void Thigh(FBench& B,int32 K)
{
    const FDress& D=Dress[K];
    // A shorter layer of gathered cloth follows the thigh beneath the
    // loose hem. It stays in place when a knee rises through the split.
    const uint32 Lining=Mix(D.Flax,Smoke,.36);
    Loft(B,M::Cloth,{{-5.26,5.84,6.47,.02,Soil},{-.73,9.54,8.92,.18,Lining},
        {6.57,10.11,9.14,.49,Lining},{13.81,9.19,8.76,.71,Lining},
        {22.13,8.76,8.31,.69,Lining},{25.19,8.52,8.18,.64,Smoke},
        {25.73,8.13,7.94,.59,D.Breeches},{28.54,8.14,7.99,.51,D.Breeches},
        {33.17,7.63,7.24,.48,D.Breeches},{36.41,7.98,7.56,.72,Smoke},
        {39.83,7.56,7.64,.47,D.Breeches},{43.31,7.43,7.1,.08,D.Breeches},
        {46.51,5.28,6.23,-.19,Soil},{47.17,3.54,3.61,-.21,D.Breeches}},18,.49);
}
static void Shin(FBench& B,int32 K,double S)
{
    const FDress& D=Dress[K];
    Loft(B,M::Cloth,{{-4.68,5.12,5.11,.42,D.Breeches},{-1.32,7.62,7.43,.22,Smoke},
        {1.78,7.37,7.64,-.11,D.Breeches},{4.25,7.68,7.48,-.57,D.Breeches},
        {7.83,7.42,7.73,-.62,D.Breeches},{9.28,7.12,7.29,-.48,Smoke},
        {10.54,6.38,6.46,-.32,D.Breeches},{12.61,5.54,5.83,-.11,Soil},
        {22.29,4.98,5.15,-.24,Soil},{38.64,3.94,4.01,0.,Twine},
        {42.71,3.84,3.81,0.,Smoke}},18,.39);
    Wrapping(B,K,S,true);
}

static void Shoe(FBench& B,int32 K,double S)
{
    // Low turnshoes. A narrow heel, high instep, broad asymmetric toe box
    // and a continuous worn edge around the sole. The ankle sits 8 cm up.
    struct FLast {double H,Toe,Heel,W;uint32 C;};
    const FLast Last[]={
        {-7.96,17.99,-6.72,4.44,Welt},{-7.9,19.14,-7.18,5.14,Welt},
        {-7.38,19.52,-7.32,5.36,Hide},{-6.64,19.64,-7.35,5.41,Smoke},
        {-6.28,19.16,-7.13,5.23,Welt},{-5.89,19.33,-7.17,5.39,Hide},
        {-4.57,19.31,-7.07,5.41,Hide},{-3.41,18.33,-6.96,5.19,Smoke},
        {-2.93,16.98,-6.75,5.14,Hide},{-2.11,11.35,-6.46,5.04,Hide},
        {-.81,8.83,-6.18,4.82,K==1?Soil:Hide},{1.12,6.85,-5.89,4.64,Hide},
        {3.71,5.24,-5.31,4.48,Smoke},{4.27,4.87,-4.96,4.31,Welt}
    };
    constexpr int32 Rows=UE_ARRAY_COUNT(Last),N=24;
    auto At=[&](int32 I,double A)
    {
        const FLast& L=Last[I];
        const double T=Cs(A),W=Sn(A);
        const double Stretch=T*(1.+.32*(1.-T*T));
        const double X0=.5*(L.Toe+L.Heel)+.5*(L.Toe-L.Heel)*Stretch;
        const double Inside=S*W<0.?1.-.19*Bump(X0-4.21,5.04):1.;
        return V(X0,L.W*W*Inside*(1.+.13*T)-S*.69*Unit((X0-7.2)/10.),
            L.H+(I>4?.22*Sn(3.*A+I*.56):0.));
    };
    B.Grid(M::Leather,Rows,N,true,[&](int32 I,int32 J)->FPoint
    {
        const V P=At(I,Tau*J/N);
        const double Dirt=Unit((P.X-11.)/8.)*.71;
        return {P,Mix(Last[I].C,Smoke,Dirt),.92+.14*Grain(I,J)+.07*Cs(J*.63+I)};
    });
    B.Grid(M::Leather,2,N,true,[&](int32 I,int32 J)->FPoint
    {
        return {At(0,Tau*J/N)*V(I==0?.002:1.,I==0?.002:1.,1.),Welt};
    });
    for(double Side:{-1.,1.})
    {
        B.Rod({{6.81,4.83*Side,-6.41},{6.63,5.27*Side,-4.24},
            {5.26,4.81*Side,-1.44},{2.59,4.52*Side,2.67},
            {-.31,4.54*Side,3.52}},.18,Welt,M::Leather,5);
        for(int32 I=0;I<3;++I)
        {
            const double H=-1.04+I*1.71;
            const V P(6.07-1.14*I,3.96*Side,H);
            B.Pin(P,.34,Welt,M::Leather,6);
            B.Rod({P,P+V(.88,-1.51*Side,.64),
                {8.27-I*1.19,.13*Side,H+1.21}},.154,Twine,M::Leather,5);
        }
    }
    TArray<V> Rim;
    for(int32 J=0;J<=N;++J)Rim.Add(At(12,Tau*J/N));
    B.Rod(Rim,.29,Hide,M::Leather,6);
}
}

void FCryptDead::Build(YardForge::FBench& B,ECryptPart Part,int32 Variant)
{
    using namespace RegiaCryptDead;
    using E=ECryptPart;
    const int32 K=FMath::Clamp(Variant,0,2);
    switch(Part)
    {
        case E::Face: Head(B,K);Hair(B,K);break;
        case E::Jaw: Mandible(B,K);break;
        case E::Body: Tunic(B,K);break;
        case E::Belt: Girdle(B,K);break;
        case E::Keys: KeyRing(B);break;
        case E::ShroudL: case E::ShroudR: Skirt(B,K,Part==E::ShroudL?-1.:1.);break;
        case E::HandL: case E::HandR: Hand(B,K,Part==E::HandL?-1.:1.);break;
        case E::SleeveL: case E::SleeveR: Sleeve(B,K,Part==E::SleeveL?-1.:1.);break;
        case E::ForearmL: case E::ForearmR: Forearm(B,K,Part==E::ForearmL?-1.:1.);break;
        case E::ThighL: case E::ThighR: Thigh(B,K);break;
        case E::ShinL: case E::ShinR: Shin(B,K,Part==E::ShinL?-1.:1.);break;
        case E::ShoeL: case E::ShoeR: Shoe(B,K,Part==E::ShoeL?-1.:1.);break;
    }
}

#include "YardCreature.h"

// The Bell Keeper is a fictional revenant of the crossing. Six gilt rays,
// six lamp panes and six sockets on the bell carry the same enamel motif.
// Geometry and surface wear are built once in local centimetres.
namespace YardKeeper
{
using YardForge::FBench;
using YardForge::FPoint;
using YardForge::Tau;
using V=FVector;
using Q=FQuat;
using T=FTransform;
using M=YardForge::EFinish;

constexpr double Deg=Tau/360.;
constexpr uint32 Ink=0x100f18,Soot=0x242028,Iron=0x524644,Steel=0x82706a,
    Walnut=0x42272a,Hide=0x6b4031,Leather=0x935435,
    Shadow=0x1e1726,Plum=0x41172c,Wine=0x692030,Red=0x922e2c,Scarlet=0xb74633,
    Hem=0x2b2a3b,Deep=0x152733,Sea=0x135265,Peacock=0x248389,Glass=0x5db9b1,
    Oxide=0x33766c,DarkOxide=0x254640,Old=0x593625,Bronze=0x99603b,
    Brass=0xb97d41,Light=0xd7a15e,Gold=0xf2cb82,
    Veil=0xc79a65,Silk=0xdcb780,Husk=0x8d684c,Bone=0xba9066,
    Chalk=0xe1c494,Ivory=0xffebc8,Ember=0xf47630,Fire=0xffcb6b;

static double Sn(double A){return FMath::Sin(A);}
static double Cs(double A){return FMath::Cos(A);}
static double Ease(double U,double A=0.,double B=1.){return FMath::SmoothStep(A,B,U);}
static double Pulse(double U,double A,double B,double C,double D){return Ease(U,A,B)*(1.-Ease(U,C,D));}

// Keep wear in object space. Samples along a closed seam see the same
// colour, including on the moving links. Only exposed bronze turns green.
static void Age(FBench& B)
{
    const FLinearColor Salt=FLinearColor::FromSRGBColor(FColor(54,118,101,255));
    for(M Finish:{M::Metal,M::Leather,M::Cloth,M::Timber,M::Enamel})
    {
        auto& Section=B.Sections[int32(Finish)];
        for(int32 I=0;I<Section.Points.Num();++I)
        {
            const V P=Section.Points[I];
            V& N=Section.Normals[I];
            auto& Colour=Section.Colours[I];
            const double Pit=Cs(P.Y*4.31+P.X*2.03-.85*P.Z)*Sn(P.Z*6.27+P.X*2.54+P.Y);
            const double Scale=Sn(P.Y*.47+P.Z*.29+P.X*.12)+.71*Cs(P.Y*.08-P.X*.84-P.Z*.71);
            const double Fleck=Sn(P.Z*1.16-P.Y*2.21+P.X*3.09);
            const double Shade=1.+.08*Scale+.12*Pit+.062*Fleck;
            Colour=Colour*float(Shade);
            Colour.A=1.f;
            if(Finish!=M::Metal)continue;
            const float Stain=float(Ease(Scale+.86*Pit-.21*N.Z,.86,1.91)*.64);
            if(Colour.R>Colour.B*1.3f)
            {
                Colour.R+=(Salt.R-Colour.R)*Stain;
                Colour.G+=(Salt.G-Colour.G)*Stain;
                Colour.B+=(Salt.B-Colour.B)*Stain;
            }
            N=(N+V(Pit,Fleck,Scale)*.042).GetSafeNormal(1.e-10,N);
        }
    }
}

template<class TBuild>
static void Part(FYardCreature& C,FName Name,const T& Local,TBuild Make)
{
    C.Part(Name,Local,[&](FBench& B){Make(B);Age(B);});
}

static Q Turn(double Yaw=0.,double Lean=0.,double Cant=0.)
{
    return Q(V::UpVector,Yaw*Deg)*Q(V::RightVector,Lean*Deg)*Q(V::ForwardVector,Cant*Deg);
}

static Q Axis(double Bearing,double Elevation,double Roll=0.)
{
    return Turn(Bearing,90.-Elevation)*Q(V::UpVector,Roll*Deg);
}

static V Joint(V Start,V End,V Pole,double Upper,double Lower)
{
    const double Span=FMath::Max(1.,(End-Start).Size());
    const V Line=(End-Start)/Span;
    const double Along=(Upper*Upper-Lower*Lower+Span*Span)/(2.*Span);
    const double Rise=FMath::Sqrt(FMath::Max(1.69,Upper*Upper-Along*Along));
    return Start+Line*Along+V::VectorPlaneProject(Pole,Line).GetSafeNormal(1.e-10,V::RightVector)*Rise;
}

static T Limb(V Start,V End,double Base,V Face)
{
    const V D=(End-Start).GetSafeNormal(1.e-9,V::UpVector);
    const V Right=V::CrossProduct(D,Face).GetSafeNormal(1.e-8,V::RightVector);
    const V Out=V::CrossProduct(Right,D).GetSafeNormal(1.e-8,V::ForwardVector);
    return T(FRotationMatrix::MakeFromXZ(Out,D).ToQuat(),Start,V(1.,1.,(End-Start).Size()/Base));
}

// Raking light should pick up cloth gathers and hammered relief, while the
// colour remains legible at the scale of the third-person camera.
struct FRow
{
    double Z,DX,RX,RY;
    uint32 Dye;
};

static void Shape(FBench& B,M Finish,const TArray<FRow>& Rows,int32 Segments=24,
                  double Fold=0.,double Offset=0.,double Flutter=0.)
{
    B.Grid(Finish,Rows.Num(),Segments,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& L=Rows[I];
        const double A=J*Tau/Segments;
        const double Ripple=Sn(8.*A+.15*I)+.47*Cs(5.*A-.37*I);
        const double K=1.+Fold*Ripple;
        return {{L.DX+L.RX*Cs(A)*K,Offset+L.RY*Sn(A)*K,L.Z+Flutter*Cs(3.*A+.07*I)},
                L.Dye,.94+.04*Cs(A*6.+.71*I)+Fold*1.5*Ripple};
    });
}

static void Loop(FBench& B,V Centre,V U,V W,double Size,uint32 Dye,M Finish=M::Metal,int32 N=18,int32 Tubes=6)
{
    TArray<V> Path;
    for(int32 I=0;I<=N;++I)Path.Add(Centre+U*Cs(Tau*I/N)+W*Sn(Tau*I/N));
    B.Rod(Path,Size,Dye,Finish,Tubes);
}

static void Jewel(FBench& B,V Centre,V U,V W,double Depth,uint32 Dye,M Finish=M::Enamel)
{
    const V N=V::CrossProduct(U,W).GetSafeNormal(1.e-8,V::ForwardVector);
    B.Grid(Finish,4,4,true,[&](int32 I,int32 J)->FPoint
    {
        const double H[]={-.61,.0,.48,1.};
        const double K[]={.77,1.,.89,.004};
        const double A=J*.25*Tau;
        return {Centre+(U*Cs(A)+W*Sn(A))*K[I]+N*Depth*H[I],Dye,.78+.13*I};
    });
}

static void Clasp(FBench& B,V At,double R,uint32 Dye)
{
    B.Stud(At,{R*.40,R,R},Brass,M::Metal,12);
    B.Stud(At+V(.25*R,0.,0.),{R*.36,R*.78,R*.78},DarkOxide,M::Metal,12);
    Jewel(B,At+V(.59*R,0.,0.),{0.,.51*R,0.},{0.,0.,.76*R},.35*R,Dye);
    for(double S:{-1.,1.})B.Pin(At+V(.41*R,.82*S*R,0.),.124*R,Gold,M::Metal,6);
}

static void Mask(FBench& B)
{
    // The hood is pinched under the chin. The forehead, lips and nose
    // sit on a thin ivory funeral mask over a charred, hollow face.
    Shape(B,M::Cloth,{
        {-15.,-3.,7.1,8.,Shadow},{-13.1,-3.,10.8,11.,Plum},
        {-6.9,-3.,11.8,13.,Wine},{2.,-2.,12.2,13.6,Red},
        {9.,-1.,11.6,12.6,Wine},{14.7,-1.8,9.8,10.6,Plum},
        {17.,-2.3,6.2,7.,Shadow},{18.1,-2.7,.47,.71,Wine}},36,.029);
    B.Rod({{-12.,0.,-12.},{-14.6,.3,-6.2},{-14.5,-.18,1.31},
           {-12.86,.0,9.3},{-10.8,.0,15.14},{-5.1,.0,17.5},{2.6,.0,16.74}},
          .42,Veil,M::Cloth,7);
    for(int32 I=0;I<9;++I)
    {
        const double H=-10.4+1.93*I;
        const double X=-14.9+.023*FMath::Square(H+2.);
        B.Rod({{X,1.15,H},{X-.13,.0,H+.3},{X,-1.11,H-.1}},.21,Bronze,M::Cloth,6);
    }
    Shape(B,M::Timber,{
        {-11.,4.7,.5,2.,Ink},{-8.6,5.,5.,6.,Husk},
        {-3.,4.6,6.7,9.32,Soot},{3.51,5.,6.34,9.51,Ink},
        {8.9,4.,5.9,9.9,Soot},{12.3,3.,3.,6.,Walnut}},24);
    Shape(B,M::Enamel,{
        {-6.83,8.82,2.38,5.41,Husk},{-5.88,8.97,3.21,6.21,Chalk},
        {-4.2,8.84,3.74,7.23,Ivory},{-2.21,8.71,3.01,7.91,Chalk},
        {-1.31,8.46,2.12,8.09,Husk}},24);
    // The hinge leaves a strip of blackened teeth visible when he tolls.
    B.Stud({7.41,0.,-7.46},{2.98,6.12,3.81},Ink,M::Timber,18);
    for(int32 I=-4;I<=4;++I)
    {
        const double H=.76+.16*Cs(I*2.5);
        const double X=10.86-.103*I*I;
        B.Stud({X,1.01*I,-6.41},{.48,.45,H},I==-2?Brass:Husk,M::Timber,8);
    }
    // An asymmetric pair of swept cheeks and heavy inset eye sockets.
    for(double S:{-1.,1.})
    {
        const double Y=4.24*S;
        B.Stud({10.21,Y,1.84},{1.65,3.97,2.81},Husk,M::Timber,13);
        B.Stud({10.79,Y,1.39},{1.51,3.68,2.26},Ink,M::Timber,15);
        B.Stud({11.82,Y,1.21},{.71,1.57,1.42},Soot,M::Enamel,13);
        B.Stud({12.34,Y,1.18},{.41,.67,.82},Fire,M::Ember,12);
        B.Stud({12.69,Y-.04*S,1.18},{.13,.14,.61},Ink,M::Enamel,8);
        B.Pin({12.77,Y-.22*S,1.56},.186,Gold,M::Enamel,7);
        B.Rod({{12.04,1.33*S,1.62},{12.25,3.*S,2.52},{11.91,5.39*S,2.76},
               {10.9,7.8*S,2.42}},.32,Old,M::Metal,6,{.13,.4,.34,.095});
        B.Rod({{12.46,.94*S,2.84},{12.76,2.95*S,3.65},{12.28,5.1*S,4.44},
               {10.39,7.28*S,4.13},{8.8,9.21*S,3.43}},1.,Ivory,M::Enamel,8,{.49,.91,1.22,.9,.15});
        B.Rod({{12.64,1.10*S,2.68},{13.09,2.95*S,3.53},{12.55,5.53*S,4.26},
               {10.52,7.57*S,4.24}},.29,Brass,M::Metal,6);
        Shape(B,M::Enamel,{
            {-6.74,8.74,.71,.43,Husk},{-5.,9.7,1.52,1.97,Chalk},
            {-2.38,10.12,2.15,2.85,Chalk},{-.91,10.17,2.59,3.48,Ivory},
            {-.28,10.12,1.94,2.91,Chalk},{.20,9.65,.62,.95,Bone}},16,.0,4.78*S);
        // The line under either eye lengthens into a soot-stained tear.
        B.Rod({{12.14,4.66*S,-.03},{12.77,4.81*S,-1.32},{11.97,5.34*S,-2.43},
               {11.51,5.12*S,-3.99},{10.89,5.29*S,-5.38}},.16,Ink,M::Timber,5,
              {.36,.31,.23,.18,.07});
        B.Rod({{12.08,2.16*S,.08},{12.91,3.41*S,-.56},{12.76,4.68*S,-.81},
               {12.41,6.24*S,-.63},{11.21,7.35*S,-.12}},.23,Husk,M::Timber,6,
              {.11,.20,.31,.27,.091});
        B.Rod({{11.78,7.1*S,-1.18},{11.29,7.48*S,-1.57},{11.13,7.63*S,-2.43}},
              .21,Bronze,M::Metal,6);
        B.Rod({{8.1,9.3*S,-6.83},{8.79,9.9*S,-4.3},{9.43,10.42*S,1.14},
               {9.17,10.67*S,6.22},{8.67,9.59*S,9.87}},.64,Brass,M::Metal,6);
        // Textured return of the cowl around the face.
        for(int32 K=0;K<3;++K)
        {
            const double D=K*.96;
            B.Rod({{7.-D,8.*S,-12.76},{7.7-D,(10.18+D)*S,-8.41},
                   {7.91-D,(11.03+D)*S,-3.92},{8.3-D,(11.17+D)*S,3.},
                   {8.21-D,(10.1+D)*S,9.41},{7.6-D,(8.14+D)*S,12.41}},
                   1.,K?K==1?Plum:Wine:Red,M::Cloth,7,{.76,1.13,1.38,1.4,1.23,.56});
        }
    }
    Shape(B,M::Enamel,{{3.51,7.61,4.17,6.56,Husk},{5.4,7.06,5.49,8.57,Chalk},
        {9.32,6.44,5.44,8.3,Ivory},{12.31,5.3,4.53,6.2,Chalk},{13.9,4.1,2.7,3.8,Bone}});
    Shape(B,M::Enamel,{{-3.52,12.46,.98,.85,Husk},{-2.98,13.18,1.49,1.92,Bone},
        {-2.,13.75,1.77,1.47,Ivory},{.37,12.66,1.56,1.12,Chalk},
        {3.51,11.51,1.46,1.41,Ivory},{5.6,11.14,1.15,2.28,Chalk}},16);
    for(double S:{-1.,1.})
    {
        B.Stud({13.37,1.29*S,-2.6},{.93,1.06,.66},Chalk,M::Enamel,8);
        B.Stud({14.04,1.23*S,-2.92},{.31,.57,.29},Old,M::Timber,7);
        B.Rod({{12.34,.05,-5.16},{12.59,1.24*S,-4.98},{12.28,2.31*S,-5.32},
               {11.48,3.91*S,-6.14}},.39,Old,M::Metal,6,{.25,.42,.33,.13});
        B.Rod({{2.7,12.18*S,8.5},{8.66,9.23*S,7.71},{11.44,6.12*S,7.01},
               {12.4,2.7*S,6.53},{12.72,0.,6.32}},.56,Gold,M::Metal,7);
    }
    B.Rod({{11.64,-6.13,7.82},{11.91,-5.43,5.98},{12.41,-4.01,5.04},
           {13.27,-4.41,3.6},{12.91,-2.53,2.69}},.17,Walnut,M::Timber,5);
    B.Rod({{12.77,-3.88,-.26},{12.79,-4.65,-1.24},{12.46,-3.63,-2.17},
           {12.56,-3.12,-3.51},{12.38,-1.84,-4.17},{12.31,-2.02,-5.21}},
          .19,Walnut,M::Timber,5,{.23,.21,.18,.14,.09,.06});
    B.Rod({{12.84,-4.71,-1.16},{12.42,-6.32,-1.73},{11.71,-6.92,-2.71}},
          .13,Husk,M::Timber,5);
    for(double H:{-1.71,-3.21})B.Rod({{12.61,H-2.28,H-.21},{12.89,H-1.71,H+.13}},
                                     .14,Brass,M::Metal,6);
    // Stepped diadem, blue enamel centre and hand-hammered brow.
    Shape(B,M::Metal,{{7.71,-.2,12.9,13.84,Old},{8.21,-.17,13.27,14.3,Light},
        {9.05,-.14,13.24,14.21,Bronze},{11.1,-.4,12.64,13.98,Brass},
        {12.21,-.44,12.55,13.62,Light},{12.73,-.72,12.08,13.07,Old}},32);
    for(int32 I=0;I<12;++I)
    {
        const double A=I*Tau/12.;
        const V Point(12.85*Cs(A)-.13,14.07*Sn(A),10.23);
        const V Tan(-Sn(A),Cs(A),0.);
        Jewel(B,Point,Tan*2.25,{0.,0.,1.67},.79,I%2?DarkOxide:Peacock);
        B.Pin(Point+Tan*3.19,.53,Gold,M::Metal,6);
    }
    Clasp(B,{12.51,0.,9.01},3.61,Peacock);
}

static void Jaw(FBench& B)
{
    B.Stud({5.31,.0,-.97},{2.31,5.32,1.46},Ink,M::Timber,12);
    Shape(B,M::Enamel,{{-7.1,3.41,1.56,2.4,Husk},{-6.57,4.12,3.56,4.4,Chalk},
        {-4.31,4.1,4.35,5.97,Ivory},{-1.11,2.32,5.97,7.21,Chalk},{-.35,1.,4.87,6.32,Husk}},20);
    B.Rod({{8.01,-3.4,-1.1},{8.56,-1.2,-1.53},{8.69,.0,-1.51},
           {8.56,1.2,-1.53},{8.01,3.4,-1.1}},.42,Bronze,M::Metal,6);
    for(double S:{-1.,1.})B.Rod({{6.57,5.31*S,-1.1},{6.41,4.62*S,-4.28},{6.28,2.93*S,-5.3}},
                                .23,Old,M::Metal,5);
    B.Rod({{8.7,1.4,-1.77},{8.59,1.81,-2.71},{8.39,1.14,-3.71},
           {8.15,1.51,-4.4},{7.43,1.21,-5.81}},
          .17,Walnut,M::Timber,6,{.17,.2,.13,.11,.04});
}


static void Halo(FBench& B)
{
    // A thin disk of pierced gilt copper sits behind the cowl. Broken outer
    // rings leave the silhouette of each pendulum visible in profile.
    const auto Arc=[](double R,double X,double A){return V(X,R*Sn(A),R*Cs(A));};
    for(double S:{-1.,1.})
    {
        B.Grid(M::Metal,6,31,false,[&](int32 I,int32 J)->FPoint
        {
            const double R[]={19.9,20.6,21.2,24.2,24.9,25.5};
            const double H[]={-.61,.52,.11,.11,.49,-.41};
            const uint32 C[]={DarkOxide,Gold,Brass,Old,Light,Oxide};
            const double A=(S<0.?1.-J/30.:J/30.)*2.27*S;
            return {Arc(R[I],H[I],A),C[I],.88+.11*Sn(J*1.5)};
        });
        TArray<V> Rim;
        for(int32 I=0;I<=40;++I)Rim.Add(Arc(28.01,.05,S*2.03*I/40.));
        B.Rod(Rim,.51,Light,M::Metal,6);
        for(int32 I=0;I<9;++I)
        {
            const double A=S*(.102+I*.226);
            B.Rod({Arc(20.24,.18,A),Arc(25.21,.16,A),Arc(28.01,.0,A)},.48,
                I%2?Oxide:Light,M::Metal,6);
            B.Pin(Arc(22.71,.52,A),.77,I%3?Gold:Peacock,M::Enamel,6);
        }
        B.Rod({{2.,8.4*S,-9.},{1.,13.1*S,-16.},{0.,18.*S,-16.1}},
              1.2,Bronze,M::Metal,8);
        B.Stud({.0,19.05*S,-16.1},{1.37,2.21,2.21},Brass,M::Metal,9);
    }
}

static void Ray(FBench& B)
{
    // The tip is forked like a tuning fork. The blade slides radially
    // through a hammered collar as the last half of the health bar burns.
    Shape(B,M::Metal,{{-.13,0.,.46,.65,Old},{1.7,0.,.8,1.66,Brass},
        {8.2,0.,.74,2.17,Light},{12.17,0.,1.,3.31,Bronze},
        {12.79,.0,.91,2.9,Gold},{14.6,.0,.67,1.84,Brass},
        {17.41,.0,.29,.29,Gold}},8);
    Jewel(B,{.88,0.,11.47},{0.,1.53,0.},{0.,0.,2.86},.77,Peacock);
    for(double S:{-1.,1.})
        B.Rod({{0.,S*1.93,9.1},{.2,S*3.73,11.6},{0.,S*3.11,14.4},{.0,S*2.7,18.7}},
               .4,Light,M::Metal,5,{.71,.55,.42,.087});
    B.Rod({{.92,0.,1.3},{1.01,0.,7.61}},.34,Ember,M::Ember,5);
}

static void Pendulum(FBench& B)
{
    for(int32 I=0;I<3;++I)
    {
        const double H=-1.01-2.54*I;
        Loop(B,{0.,0.,H},I%2?V(.98,0.,0.):V(0.,.98,0.),{0.,0.,1.66},.31,Light,M::Metal,9,5);
    }
    B.Stud({0.,0.,-9.4},{.62,2.67,3.3},Brass,M::Metal,9);
    Jewel(B,{.41,0.,-9.4},{0.,1.9,0.},{0.,0.,2.61},.61,Peacock);
    B.Pin({0.,0.,-12.91},.69,Gold,M::Metal,6);
}

// A scalloped mantle, linen body, spangled vest and a six-point brooch.
static void Doublet(FBench& B)
{
    Shape(B,M::Cloth,{{-5.8,0.,14.,17.,Shadow},{-2.,0.,17.2,20.,Plum},
        {8.,0.,15.,17.87,Wine},{18.,-.7,14.,17.8,Plum},
        {29.,-.84,15.72,20.,Wine},{41.,-.11,17.,23.,Red},
        {48.,.74,17.4,24.,Wine},{56.,.4,15.3,26.,Plum},
        {61.,-.7,13.48,25.,Wine},{64.,-.41,11.18,20.34,Red},
        {66.14,-.58,8.62,11.8,Plum},{73.64,.0,8.21,9.,Shadow}},32,.045);
    // Padded vertical battens and the two gold-edged tubes of the stole.
    for(double S:{-1.,1.})
    {
        B.Rod({{10.,12.*S,11.1},{11.,12.1*S,24.4},{12.11,15.5*S,36.4},
               {12.61,16.31*S,45.7},{12.3,15.1*S,55.1}},1.,Plum,M::Cloth,7,{2.41,3.21,3.62,4.,2.8});
        B.Rod({{12.,10.12*S,11.1},{13.41,10.3*S,24.4},{15.17,13.93*S,36.4},
               {16.,14.39*S,45.7},{14.6,13.11*S,55.1}},.83,Silk,M::Cloth,6);
        for(int32 I=0;I<4;++I)
        {
            const double H=17.1+I*7.01;
            const double X=15.+I*1.18;
            B.Rod({{X,-.3*S,H+.4},{X-.37,6.*S,H-.4},{X-1.3,(9.8+I*.71)*S,H+1.7}},.65,
                I%2?Silk:Veil,M::Cloth,6);
            B.Pin({X-.11,6.1*S,H-.16},.91,Light,M::Metal,7);
        }
    }
    Shape(B,M::Cloth,{{42.,2.,17.41,24.7,Shadow},{44.1,2.,17.2,25.4,Silk},
        {45.21,2.,17.46,25.74,Wine},{50.9,1.1,18.54,27.94,Red},
        {59.7,-.52,19.1,30.7,Plum},{63.11,-1.,17.42,27.84,Wine},
        {65.5,-1.35,15.01,23.,Scarlet},{67.1,-1.45,12.07,17.1,Wine},
        {68.9,-.45,10.12,12.41,Shadow}},36,.037,0.,1.49);
    // The double collar consists of a high inner fold and a plated bib
    // which turns inward at the sternum. Individual ribs catch the light.
    Shape(B,M::Cloth,{{60.,-.6,16.,24.,Deep},{62.8,.0,19.41,25.6,Sea},
        {64.1,.0,18.74,24.,Peacock},{65.1,-.51,18.3,23.6,Deep},
        {67.3,-.22,17.1,20.3,Sea},{69.1,-.39,14.88,17.6,Deep},
        {71.54,.0,11.6,13.7,Ink}},32,.042);
    Loop(B,{-.33,.0,65.4},{18.42,.0,.0},{.0,23.53,.0},.57,Bronze,M::Metal,40);
    for(int32 I=0;I<19;++I)
    {
        const double A=I*Tau/19.;
        const V At(18.82*Cs(A)-.32,23.71*Sn(A),65.19);
        B.Pin(At,.67,I%3?Brass:Veil,M::Metal,7);
    }
    for(double S:{-1.,1.})
    {
        TArray<V> Upper,Lower,Thread;
        for(int32 I=0;I<=19;++I)
        {
            const double A=I*.092;
            Upper.Emplace(19.76*Cs(A)-.26,31.*S*Sn(A),56.2+4.76*Sn(A));
            Lower.Emplace(20.76*Cs(A)-.17,29.7*S*Sn(A),44.7+11.35*Sn(A));
            Thread.Emplace(18.93*Cs(A)+.27,25.7*S*Sn(A),41.14+11.43*Sn(A));
        }
        B.Rod(Upper,.88,Gold,M::Metal,7);B.Rod(Lower,.77,Brass,M::Metal,7);
        B.Rod(Thread,.33,Light,M::Metal,6);
        for(int32 I=0;I<7;++I)
        {
            const double A=.22+I*.203;
            const V N(Cs(A),Sn(A)*S,0.),Edge(-Sn(A)*S,Cs(A),.0);
            const V W(20.56*Cs(A)-.25,31.1*S*Sn(A),50.71+8.31*Sn(A));
            const double H=5.78-I*.47;
            Jewel(B,W,Edge*(2.82-.092*I),V(0.,0.,H),1.76,I%3?Brass:Light,M::Metal);
            Jewel(B,W+N*1.12,Edge*1.91,V(0.,0.,H*.63),1.12,I%3?DarkOxide:Peacock);
            B.Pin(W+V(0.,0.,-H-.61),.83,Light,M::Metal,6);
        }
        for(int32 I=0;I<4;++I)
        {
            const double A=.24+I*.207;
            B.Stud({19.4*Cs(A),25.3*S*Sn(A),39.46+11.19*Sn(A)},
                {.44,1.31,1.63},Silk,M::Metal,7);
        }
    }
    Clasp(B,{20.21,0.,50.29},6.97,Sea);
    for(int32 I=0;I<6;++I)
    {
        const double A=I*Tau/6.;
        B.Pin({23.39,5.71*Sn(A),50.29+5.71*Cs(A)},.97,Gold,M::Metal,6);
    }
    B.Rod({{24.7,0.,46.8},{25.2,0.,50.1},{24.7,0.,53.8}},.59,Fire,M::Ember,7);
}

static void Girdle(FBench& B)
{
    Shape(B,M::Cloth,{{-9.,-.2,16.,20.,Plum},{-8.,-.3,17.4,22.,Red},
        {-.3,-.2,18.8,23.7,Wine},{5.,-.3,18.3,22.6,Plum},{9.,-.4,15.91,18.41,Red}},28,.055);
    Shape(B,M::Leather,{{.58,0.,18.92,23.24,Walnut},{1.1,0.,19.3,23.6,Hide},
        {3.,-.21,19.72,24.15,Leather},{10.1,-.44,18.65,21.84,Hide},
        {11.2,-.44,18.47,21.86,Walnut},{11.8,-.45,17.74,20.93,Hide}},28,.01);
    for(double H:{2.41,9.8})
    {
        const bool Top=H>5.;
        Loop(B,{-.21,.0,H},{Top?18.81:19.68,0.,0.},{0.,Top?22.01:24.05,0.},.58,Brass,M::Metal,30,6);
    }
    for(int32 J=1;J<10;++J)
    {
        const double A=J*Tau/10.;
        const V At(19.31*Cs(A),23.22*Sn(A),6.03);
        B.Stud(At,{1.47,1.61,2.74},Brass,M::Metal,7);
        B.Pin(At+V(1.1*Cs(A),1.1*Sn(A),0.),.83,DarkOxide,M::Enamel,6);
    }
    Clasp(B,{19.71,.0,5.94},5.14,Scarlet);
}

static void Tabard(FBench& B)
{
    // Woven bell and split arch on a hanging end of the red sash.
    auto Cloth=[](double U,double D)
    {
        const double Edge=FMath::Abs(U);
        const double Wave=Sn(6.3*U+2.31*D)*(.51+D*.43);
        return V(.72+3.2*Sn(3.11*D)+Wave-.92*U*U,
                 (7.73+1.51*Sn(2.3*D))*U-1.53*D,-33.4*D+Edge*5.31*D*D+.53*U);
    };
    B.Grid(M::Cloth,25,15,false,[&](int32 I,int32 J)->FPoint
    {
        const V At=Cloth((J-7.)/7.,I/24.);
        const int32 Edge=FMath::Min(FMath::Min(J,14-J),24-I);
        return {At,Edge==0?Plum:Edge==1?Veil:Edge==2?Red:Wine,.91+.083*At.X};
    });
    auto Thread=[&](double U,double D){return Cloth(U,D)+V(.44,.0,.0);};
    for(double S:{-1.,1.})
    {
        TArray<V> Line;
        for(int32 I=0;I<=19;++I)Line.Add(Thread(.71*S,.01+I*.048));
        B.Rod(Line,.32,Silk,M::Cloth,6);
        B.Rod({Thread(0.,.18),Thread(S*.3,.23),Thread(S*.46,.32),Thread(S*.51,.46),
               Thread(S*.46,.56),Thread(S*.61,.64)},.43,Veil,M::Cloth,6);
        B.Rod({Thread(.0,.67),Thread(.28*S,.66),Thread(.61*S,.64)},.49,Silk,M::Cloth,6);
        const V End=Thread(.56*S,.97);
        B.Rod({End,End+V(.0,.0,-2.71),End+V(.0,.14*S,-4.71)},.66,Veil,M::Cloth,6,{.24,.48,.83});
    }
    B.Rod({Thread(.0,.42),Thread(.0,.56),Thread(.0,.72)},.41,Silk,M::Cloth,6);
    B.Pin(Thread(.0,.73),1.21,Gold,M::Metal,8);
    B.Pin(Thread(.0,.17),.92,Gold,M::Metal,8);
}

static void Thigh(FBench& B,double S)
{
    Shape(B,M::Cloth,{{-4.,0.,7.8,9.4,Shadow},{.0,.0,10.17,10.4,Deep},
        {7.4,.68,11.01,11.6,Sea},{12.27,.54,10.53,11.6,Deep},{18.1,.73,10.12,10.84,Sea},
        {24.8,1.2,11.18,11.,Deep},{34.14,.49,11.86,11.41,Sea},
        {46.14,.42,12.61,12.74,Deep},{52.28,.0,9.2,10.91,Ink}},22,.051);
    // Each half of the split surcoat travels with its supporting knee.
    B.Grid(M::Cloth,11,18,false,[&](int32 I,int32 J)->FPoint
    {
        const double H[]={-5.2,-4.3,-3.3,-1.3,-.5,8.3,16.,26.,35.,40.,47.};
        const uint32 C[]={Plum,Silk,Wine,Veil,Red,Wine,Red,Wine,Plum,Wine,Shadow};
        const double A=(J/17.-.5)*3.25+.61*S;
        const double R=14.7+1.08*Cs(A*6.+.19*I)+.7*Sn(11.*A)-.16*I;
        const double Z=H[I]-.84*Sn(A*3.71)+FMath::Max(0.,7.-I)*.91*(.35+Cs(A));
        const double X=R*Cs(A);
        return {{1.7+X,R*Sn(A),Z},C[I],.86+.14*Sn(A*6.+.19*I)};
    });
    B.Grid(M::Cloth,10,9,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=(J-4.)/4.;
        const double Wave=.93*Sn(2.97*U+.4*I);
        const double Z=-1.+I*5.13+FMath::Abs(U)*2.68;
        const double X=18.47-1.11*U*U+Wave*.54-I*.33;
        const uint32 Dye=J==0||J==8?Silk:J==1||J==7?Gold:I<2?Veil:Deep;
        return {{X,7.11*U-(4.47+I*.34)*S,Z},Dye,.91+.11*Wave};
    });
    for(int32 I=0;I<4;++I)
    {
        const double Z=7.69+I*9.41,X=18.33-I*.63,Y=(-5.1-.59*I)*S;
        Jewel(B,{X,Y,Z},{0.,3.24,.0},{.0,.0,4.28},.82,Silk,M::Cloth);
        Jewel(B,{X+.56,Y,Z},{.0,1.78,.0},{.0,.0,2.95},.72,I%2?Plum:Sea);
    }
}

static void Calf(FBench& B,double S)
{
    Shape(B,M::Leather,{{-3.,0.,5.4,4.3,Walnut},{2.,0.,6.74,5.61,Hide},
        {6.01,-.42,6.28,5.,Walnut},{9.36,-.22,6.68,5.9,Leather},
        {16.3,-.13,6.61,6.21,Hide},{27.8,-1.,8.32,7.64,Walnut},
        {36.1,-.88,8.13,7.51,Hide},{40.,-.72,7.01,7.39,Walnut},
        {45.,0.,7.6,7.49,Ink},{50.,0.,6.1,6.27,Deep}},18,.018);
    B.Grid(M::Metal,8,13,false,[&](int32 I,int32 J)->FPoint
    {
        const double H[]={7.19,7.83,9.15,18.3,30.1,37.2,39.2,40.31};
        const double R[]={7.14,7.33,7.48,8.04,8.74,8.53,8.36,8.08};
        const uint32 C[]={Old,Light,Bronze,DarkOxide,Oxide,Bronze,Brass,Light};
        const double A=(J-6.)*.221;
        const double K=J==6?1.17:1.;
        return {{Cs(A)*R[I]*K,Sn(A)*R[I],H[I]+(1.-Cs(A))*(I<2?2.3:-3.1)},C[I]};
    });
    for(double H:{11.4,32.7})
    {
        const double R=H>18.?8.65:7.12;
        Loop(B,{-.1,.0,H},{R,0.,0.},{0.,R,0.},.78,Hide,M::Leather,17,6);
        B.Stud({2.65,S*(R-.12),H},{1.9,.67,1.62},Brass,M::Metal,7);
    }
    B.Rod({{8.23,0.,9.02},{9.51,0.,21.1},{10.31,.0,30.6},{9.68,.0,39.}},
          .58,Brass,M::Metal,6);
}

static void Knee(FBench& B)
{
    B.Stud({0.,0.,0.},{8.95,8.2,8.34},Deep,M::Cloth,12);
    B.Stud({4.47,.0,.0},{4.83,8.72,8.62},Bronze,M::Metal,11);
    Clasp(B,{8.53,.0,.0},4.52,DarkOxide);
}

static void Foot(FBench& B,double S)
{
    // The sole is flat in the standing frame. Toe roll and heel lift use
    // its full footprint when finding the height of a foot in transfer.
    Shape(B,M::Leather,{{-9.51,5.1,.21,.13,Walnut},{-9.51,5.1,9.16,4.17,Iron},
        {-9.51,5.1,13.97,5.98,Ink},{-9.41,5.13,15.61,7.1,Walnut},
        {-8.52,5.34,16.12,7.31,Soot},{-7.32,5.5,16.38,7.35,Walnut},
        {-6.83,5.44,16.28,7.34,Leather},{-5.64,5.21,15.74,7.28,Hide},
        {-2.71,4.93,14.12,7.07,Leather},{-.84,2.6,10.6,6.92,Hide},
        {4.14,-.53,7.3,6.16,Walnut},{6.8,-.73,7.19,6.48,Hide},
        {9.71,-.87,7.17,6.31,Walnut}},20);
    for(double Side:{-1.,1.})
    {
        for(int32 I=0;I<7;++I)
        {
            const double X=-6.11+3.76*I;
            const double Y=Side*4.51*(1.-.0039*FMath::Square(X-5.1));
            B.Stud({X,Y,-9.46},{.67,.67,.12},I%2?Old:Iron,M::Metal,7);
        }
        for(int32 J=0;J<3;++J)
        {
            const double H=.13+J*2.03;
            B.Rod({{4.1,5.01*Side,H},{7.77,3.71*Side,H+.71},
                   {8.08,.0,H+1.27},{7.21,-3.41*Side,H+1.84}},.39,Hide,M::Leather,6);
        }
    }
    Loop(B,{-.71,.0,5.1},{7.23,.0,.0},{.0,6.44,.0},.83,Leather,M::Leather,18);
    Shape(B,M::Metal,{{-6.74,16.41,4.43,5.08,Bronze},{-6.02,16.68,5.97,5.7,Light},
        {-4.29,16.61,5.66,5.28,Brass},{-2.24,15.4,4.56,4.31,Bronze},
        {-1.71,14.41,3.7,3.53,DarkOxide}},15);
    B.Rod({{7.71,-6.8,-4.54},{9.84,-4.42,-1.79},{10.16,.0,.12},
           {9.84,4.42,-1.79},{7.71,6.8,-4.54}},.87,Walnut,M::Leather,7);
    B.Pin({9.91,S*3.9,-1.6},.97,Brass,M::Metal,7);
}

// Include the centre overlap in both meshes where the train folds below
// the waist. A second pair of hanging panels swings from the belt.
static void Train(FBench& B,double S,bool Back,bool Tail)
{
    const double Reach=Back?106.:73.5;
    const int32 N=Back?29:17;
    auto Fabric=[&](double U,double D)
    {
        const double Fold=Cs((Back?3.:2.)*Tau*U+2.13*D);
        const double Flutter=D*D*(3.2-.8*Sn(Tau*U*7.23));
        const double W=Back?14.31+7.83*D:10.12+1.75*D;
        const double Wave=1.64*Fold+.33*Sn(U*10.7+D);
        const double Z=-Reach*D+Flutter*(2.58*U*U-.8*U+.45*Sn(4.4*U));
        const double Tuck=10.91*(1.-Ease(D,.0,.18));
        if(Back)return V(-6.8-5.97*Sn(D*2.71)+Wave-6.84*D*D+Tuck,
                         S*((U+1.)*W-12.12),Z);
        return V(U*W-3.51*D*D-1.34,S*(Wave+2.72+4.63*D),Z);
    };
    const double Heights[]={.0,.039,.063,.096,.13,.166,.205,.247,.29,.33,.37,.413,.456,.50,.507,.514,
                            .52,.561,.603,.647,.69,.73,.77,.82,.861,.881,.909,.925,.946,.963,.982,1.};
    B.Grid(M::Cloth,Tail?19:17,N,false,[&](int32 I,int32 J)->FPoint
    {
        const double D=Heights[I+(Tail?13:0)];
        const double U=S*(2.*J/(N-1)-1.);
        const bool Edge=!J||J==N-1||D>.985;
        const bool SilkEdge=J==1||J==N-2||D==.925||D==.963;
        const uint32 Tint=Edge?Shadow:SilkEdge?Veil:D>.9?Red:Back?D<.19?Plum:Wine:Deep;
        const V Layer=Tail?V(Back?.38:0.,Back?0.:-.35*S,.0):V::ZeroVector;
        return {Fabric(U,D)+Layer,Tint,.74+.23*Cs(Tau*(Back?3.:2.)*U+D*2.13)};
    });
    // Narrow woven orphreys follow the actual cloth relief.
    auto Stitch=[&](double U,double D)
    {
        return Fabric(U,D)+(Back?V(Tail?-.09:-.51,.0,.0):V(.0,S*(Tail?.21:.46),.0));
    };
    for(double Side:{-1.,1.})
    {
        TArray<V> Cord;
        for(int32 I=0;I<=18;++I)Cord.Add(Stitch(.83*Side,(Tail?.51:.056)+I*.025));
        B.Rod(Cord,.35,Back?Veil:Leather,M::Cloth,5);
    }
    if(Back)
    {
        for(int32 I=0;I<3;++I)
        {
            const double H=(Tail?.63:.227)+.117*I;
            TArray<V> Embroidery;
            for(int32 J=-12;J<=12;++J)
            {
                const double U=J*.06;
                Embroidery.Add(Stitch(U,H-.071*FMath::Abs(U)));
            }
            B.Rod(Embroidery,.41,I%2?Silk:Scarlet,M::Cloth,6);
            for(int32 J=-2;J<=2;++J)
            {
                const double U=J*.281;
                const double D=H-.071*FMath::Abs(U)-.049;
                const V At=Stitch(U,D);
                const V Along=Stitch(U-.1*S,D)-At;
                Jewel(B,At,Along,{.0,.0,J?2.31:3.24},.76,I%2?Scarlet:Veil,M::Cloth);
            }
        }
    }
    if(!Tail)return;
    for(int32 I=0;I<4;++I)
    {
        const double U=-.74+I*.47;
        const V At=Fabric(U,.98);
        B.Rod({At,At+V(-.71,.0,-2.21),At+V(-1.,.0,-6.61-.89*I)},.7,
              I%2?Veil:Red,M::Cloth,6,{.35,.66,1.1});
        B.Pin(At+V(-.48,.0,-2.3),.82,Light,M::Metal,6);
    }
}

static void Drape(FYardCreature& C,double S,bool Back,const T& Top,double Bend)
{
    const V Pivot(Back?-13.9:-2.1,S*(Back?6.1:5.1),Back?-54.1:-37.4);
    const Q Lag=Turn(.0,Bend);
    const T Bottom=T(Lag,Pivot-Lag.RotateVector(Pivot))*Top;
    const FName Shoulder=Back?(S>0.?"KeeperTrainR":"KeeperTrainL"):(S>0.?"KeeperApronR":"KeeperApronL");
    const FName HemName=Back?(S>0.?"KeeperTrainHemR":"KeeperTrainHemL"):(S>0.?"KeeperApronHemR":"KeeperApronHemL");
    Part(C,Shoulder,Top,[S,Back](FBench& B){Train(B,S,Back,false);});
    Part(C,HemName,Bottom,[S,Back](FBench& B){Train(B,S,Back,true);});
}

static void Sleeve(FBench& B,double S)
{
    Shape(B,M::Cloth,{{-4.6,0.,.73,.73,Shadow},{-3.,0.,6.3,6.3,Deep},{1.2,0.,8.11,8.31,Hem},
        {6.24,0.,9.6,9.8,Peacock},{9.3,0.,9.,9.1,Deep},
        {12.76,-.1,10.,9.73,Sea},{17.7,-.21,10.41,10.09,Deep},
        {24.41,-.11,11.73,11.42,Wine},{33.1,0.,12.49,12.2,Plum},
        {39.1,.0,12.1,12.31,Wine},{45.,.0,10.1,10.,Shadow}},24,.044);
    B.Band(5.6,10.51,2.6,Silk,M::Cloth,19);
    Shape(B,M::Metal,{{17.7,.0,11.9,11.86,Old},{18.71,.0,12.19,12.26,Light},
        {20.2,.0,12.22,12.36,Brass},{23.71,.0,11.86,11.9,Bronze},
        {24.26,.0,12.51,12.46,Gold},{25.4,.0,12.67,12.77,Old},
        {29.91,.0,12.21,12.75,Oxide},{30.71,.0,13.04,13.46,Brass},
        {31.21,.0,13.42,13.48,Light}},20);
    for(int32 I=0;I<7;++I)
    {
        const double A=I*Tau/7.;
        B.Pin({12.6*Cs(A),13.11*Sn(A),26.21},.85,Gold,M::Metal,6);
    }
    Clasp(B,{.0,13.62*S,31.21},2.24,Peacock);
}

static void Pauldron(FBench& B,double S)
{
    // Asymmetrical flared scallops echo the bell's rolled sound bow.
    const double Flare=S>0.?1.:1.21;
    Shape(B,M::Metal,{{-7.,.0,13.97,13.41*Flare,Old},{-6.33,.0,14.67,14.01*Flare,Light},
        {-5.4,.0,14.94,14.24*Flare,Brass},{-3.71,.0,14.64,13.67*Flare,Bronze},
        {-2.61,.0,14.01,13.42*Flare,Oxide},{1.1,.0,13.61,12.63*Flare,DarkOxide},
        {4.71,.0,12.14,11.74*Flare,Bronze},{7.42,.0,9.31,8.21*Flare,Brass},
        {9.41,.0,4.67,4.21*Flare,Light},{10.11,.0,.63,.51*Flare,Bronze}},20,.027);
    for(int32 I=0;I<8;++I)
    {
        const double A=Tau*I/8.;
        B.Rod({{14.72*Cs(A),14.39*Flare*Sn(A),-5.11},{13.61*Cs(A),13.44*Flare*Sn(A),1.61},
               {10.61*Cs(A),9.86*Flare*Sn(A),6.31},{3.5*Cs(A),3.48*Flare*Sn(A),9.7}},
              .47,Brass,M::Metal,6,{.88,.53,.47,.19});
    }
    Loop(B,{.0,.0,-2.3},{14.3,.0,.0},{.0,13.74*Flare,.0},.48,Gold,M::Metal,22);
    for(int32 I=0;I<7;++I)
    {
        const double A=S*(I*.44+.23);
        const V N(Cs(A),Sn(A)*Flare,0.),Tangent(-Sn(A),Cs(A)*Flare,0.);
        const V At=14.01*N+V(.0,.0,-1.31);
        B.Stud(At,{1.17,1.17,1.22},I%3?Brass:Oxide,M::Metal,7);
        if(I%2==0)
        {
            B.Rod({14.47*N+V(.0,.0,-4.67),13.8*N+V(.0,.0,1.21),
                12.53*N+V(.0,.0,4.13),10.11*N+V(.0,.0,6.97)},
                .34,Light,M::Metal,6,{.44,.31,.37,.16});
        }
        if(S<0.)continue;
        // Three overlapping lames protect the bell arm below the shell.
        if(I==0||I==6||I%2==0)continue;
        B.Grid(M::Metal,7,9,false,[&](int32 J,int32 K)->FPoint
        {
            const double U=(K-4.)/4.;
            const double Z[]={-14.71,-13.96,-13.17,-9.63,-6.13,-5.21,-4.86};
            const uint32 Tint[]={Old,Brass,Bronze,DarkOxide,Oxide,Brass,Gold};
            const double Arc=15.31+1.76*Sn(J*.61)-1.69*U*U;
            return {N*Arc+Tangent*5.9*U+V(.0,.0,Z[J]+U*U*1.71),Tint[J]};
        });
    }
}

static void Cuff(FBench& B,double S)
{
    Shape(B,M::Leather,{{-2.4,0.,4.31,4.42,Walnut},{2.3,.0,5.01,5.13,Hide},
        {8.3,0.,5.26,5.33,Leather},{14.01,0.,6.38,6.19,Hide},
        {24.11,.0,7.65,7.42,Walnut},{30.41,.0,7.44,7.72,Hide},
        {35.8,.0,6.11,6.14,Soot},{37.81,.0,2.11,2.14,Ink}},16);
    B.Stud({.0,.0,34.11},{7.11,7.43,7.31},Walnut,M::Leather,12);
    for(int32 I=0;I<6;++I)
    {
        const double A=I*Tau/6.;
        B.Pin({7.07*Cs(A),7.31*Sn(A),34.41},.72,Brass,M::Metal,7);
    }
    B.Grid(M::Metal,10,13,false,[&](int32 I,int32 J)->FPoint
    {
        const double H[]={1.71,3.32,5.4,7.02,12.31,17.4,22.1,24.82,27.3,28.1};
        const double K[]={5.8,5.93,5.77,5.9,6.81,7.47,8.24,8.31,8.43,8.24};
        const uint32 D[]={Old,Light,Brass,Bronze,DarkOxide,Oxide,DarkOxide,Brass,Light,Bronze};
        const double A=(J-6.)*.345+S*.41;
        return {{K[I]*Cs(A),K[I]*Sn(A),H[I]-.39*FMath::Abs(J-6)},J%4==2?Brass:D[I]};
    });
    B.Band(2.45,6.11,2.12,Brass,M::Metal,17);
    B.Band(25.6,8.41,2.72,Light,M::Metal,17);
    Jewel(B,{6.74,.0,14.41},{.0,3.83,.0},{1.3,0.,8.31},1.43,Brass,M::Metal);
    Jewel(B,{7.86,.0,14.41},{.0,2.31,.0},{1.,0.,5.39},1.14,Peacock);
}

static void Grasp(FBench& B,double S)
{
    // The grip runs straight up local Z between the curled fingers. The
    // thumb closes across the index finger, clear of the wrapped haft.
    Shape(B,M::Leather,{{-7.3,-3.47,2.24,2.1,Walnut},{-5.04,-2.7,3.06,2.59,Hide},
        {-1.34,-1.7,4.7,2.26,Leather},{3.36,-.83,4.44,2.21,Hide},
        {5.48,-.86,3.89,1.79,Walnut}},12,.0,S*3.37);
    B.Stud({-5.,S*2.57,-3.67},{4.56,3.6,4.39},Walnut,M::Leather,10);
    for(int32 I=0;I<4;++I)
    {
        const double H=3.84-I*2.22;
        const double Hinge=I==3?.47:.0;
        const V A(1.19-Hinge,3.97*S,H),Mid(3.56-Hinge,1.89*S,H-.12);
        const V End(3.35-Hinge,-1.42*S,H-.54),Curl(1.45-Hinge,-2.93*S,H-.78);
        B.Rod({A+V(-1.74,0.,.0),A,Mid,End,Curl},1.,Bone,M::Timber,8,{1.34,1.39,1.13,1.06,.84});
        B.Stud(Mid,{1.53,1.29,1.08},Chalk,M::Timber,7);
        B.Pin(End,1.16,I==1?Light:Husk,I==1?M::Metal:M::Timber,7);
        B.Pin(A+V(.0,1.05*S,0.),.98,I%2?Bronze:Brass,M::Metal,7);
    }
    B.Rod({{-5.67,1.82*S,1.96},{-3.89,-2.31*S,4.9},{-.93,-3.61*S,4.03},
           {2.26,-3.32*S,2.24}},1.,Bone,M::Timber,9,{2.15,1.81,1.27,1.08});
    B.Pin({-3.49,-2.21*S,4.68},1.61,Chalk,M::Timber,8);
}

constexpr double Pivot=32.5,Pitch=5.84,Lip=37.5,Rim=21.4;

static void Haft(FBench& B)
{
    B.Turn({{-17.71,.17,Walnut},{-16.4,1.58,Hide},{-9.6,2.06,Leather},
            {6.8,2.12,Hide},{18.,2.24,Walnut},{24.3,2.09,Leather},
            {28.1,1.52,Hide},{29.21,.44,Walnut}},M::Timber,14);
    B.Wrap(-9.6,7.41,2.26,Walnut,Leather,7);
    B.Turn({{-19.38,.19,Brass},{-18.41,2.32,Light},{-16.34,3.34,Bronze},
        {-15.41,3.4,DarkOxide},{-13.74,2.11,Old},{-10.81,2.27,Bronze},{-9.43,2.11,Light}},M::Metal,14);
    for(double H:{-10.1,7.73,14.,19.61})B.Band(H,2.61,1.33,Brass,M::Metal,14);
    B.Turn({{20.64,2.11,Old},{24.71,3.11,Bronze},{25.71,3.57,Brass},
        {26.81,3.71,Light},{28.7,2.12,DarkOxide},{30.41,1.51,Bronze}},M::Metal,14);
    Loop(B,{.0,.0,Pivot},{.0,3.43,.0},{.0,.0,3.94},1.11,Brass,M::Metal,17,8);
    B.Pin({.0,0.,-17.63},2.53,Peacock,M::Enamel,8);
}

static void Link(FBench& B)
{
    // The 6 cm pitch lets the adjacent link sit inside the return.
    const TArray<V> LoopPath={
        {.0,.0,-3.89},{.0,1.51,-3.48},{.0,2.27,-2.3},{.0,2.28,2.29},
        {.0,1.5,3.51},{.0,.0,3.89},{.0,-1.51,3.48},{.0,-2.27,2.3},
        {.0,-2.28,-2.29},{.0,-1.5,-3.51},{.0,.0,-3.89}};
    B.Rod(LoopPath,.91,Steel,M::Metal,7);
    B.Rod({{.0,2.28,-.79},{0.,2.28,.79}},1.03,Bronze,M::Metal,7);
}

static void Bell(FBench& B)
{
    Loop(B,{.0,.0,.0},{3.61,0.,0.},{.0,.0,3.88},1.21,Bronze,M::Metal,18,8);
    // Continue the turned profile down the inside. The heavy sound bow
    // is several centimetres thick where the clapper strikes the bronze.
    const TArray<YardForge::FRow> Profile={{2.41,.11,Old},{2.62,2.14,Bronze},{3.74,3.59,Brass},
        {4.47,4.1,Light},{5.46,4.09,DarkOxide},{6.13,6.17,Brass},{6.66,8.15,Oxide},
        {7.19,9.31,Bronze},{8.71,10.22,Brass},{9.21,10.41,Light},
        {10.08,10.61,Old},{11.16,10.58,Oxide},{12.61,10.9,Bronze},
        {14.34,11.33,Old},{16.97,11.61,Bronze},{19.12,11.79,Bronze},
        {21.77,12.48,Brass},{23.,12.82,Bronze},{24.91,13.62,Brass},
        {26.9,14.58,Bronze},{28.71,15.61,DarkOxide},{29.72,16.24,Light},
        {30.72,17.03,Brass},{31.54,17.74,Old},{33.56,19.61,DarkOxide},
        {34.3,20.47,Bronze},{35.21,20.79,Gold},{36.77,Rim,Brass},
        {Lip,21.31,Light},{Lip,19.02,Brass},{37.15,18.33,Bronze},
        {35.46,16.89,Old},{32.02,14.39,Walnut},{28.93,12.68,Old},
        {24.,10.74,Ink},{18.01,9.04,DarkOxide},{14.5,8.71,Old},
        {11.41,8.42,Ink},{9.02,6.1,Soot},{8.48,.11,Ink}};
    B.Grid(M::Metal,Profile.Num(),78,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& Ring=Profile[I];
        const double A=J*Tau/78.;
        const double Dirt=Cs(7.*A+.067*I)+.57*Sn(A*14.-I*.21)+.34*Cs(A*31.+.42*I);
        const double Patina=Pulse(Ring.Height,9.,11.,25.,29.);
        const double R=Ring.Radius+.081*Dirt*Patina;
        const uint32 Tint=R>10.5&&Dirt*Patina>.98?DarkOxide:Ring.Dye;
        return {{R*Cs(A),R*Sn(A),Ring.Height},Tint,.92+.13*Dirt};
    });
    for(int32 I=0;I<6;++I)
    {
        const double A=I*Tau/6.;
        const V N(Cs(A),Sn(A),.0),Side(-Sn(A),Cs(A),0.);
        const V Peak=N*11.39+V(0.,0.,12.61);
        const V Base=N*13.74+V(0.,0.,25.);
        const V Centre=N*12.61+V(0.,0.,20.4);
        // Six pointed arches with irregular verdigris at their haunches.
        for(double S:{-1.,1.})
        {
            B.Rod({Peak,Peak+S*3.71*Side+V(0.,0.,2.28),
                   Centre+Side*S*4.72+V(0.,0.,-2.86),Base+Side*S*5.27,
                   Base+Side*S*6.11+N*1.14+V(0.,0.,2.4)},
                   .41,I%3==1?Oxide:Light,M::Metal,6,{.31,.72,.52,.56,.71});
            B.Pin(Base+S*5.44*Side+N*.33,.85,Brass,M::Metal,7);
        }
        const V Blade=N*1.69+V(0.,0.,6.26);
        Jewel(B,Centre,Side*4.13,Blade,1.68,Light,M::Metal);
        Jewel(B,Centre+N*1.19,Side*2.91,Blade*.71,.98,I%3?Peacock:Sea);
        B.Pin(Centre+N*2.13,.78,Glass,M::Enamel,6);
        B.Rod({N*9.63+V(0.,0.,7.9),N*11.36+V(0.,0.,9.61),N*11.21+V(0.,0.,11.21)},
              .4,Gold,M::Metal,6);
    }
    TArray<V> Thread;
    for(int32 I=0;I<=48;++I)
    {
        const double A=I*Tau/48.;
        const double Z=32.23+Sn(A*12.)*.99;
        const double R=18.73+(Z-32.23)*.92;
        Thread.Emplace(Cs(A)*R,Sn(A)*R,Z);
    }
    B.Rod(Thread,.36,Light,M::Metal,5);
    for(int32 I=0;I<18;++I)
    {
        const double A=I*Tau/18.;
        B.Pin({10.52*Cs(A),10.52*Sn(A),10.27},.49,I%3?Bronze:Light,M::Metal,7);
    }
    // A second crack runs through the front band beneath a repair strap.
    const V Break(-.94,.341,.0),Across(-.341,-.94,.0);
    const V Scar=Break*16.37+V(.0,.0,29.79);
    B.Rod({Break*21.37+V(.0,.0,37.46),Break*20.8+Across*.56+V(.0,.0,35.17),
           Break*19.53-Across*.47+V(.0,.0,33.38),Break*18.19+Across*.94+V(.0,.0,31.87),
           Scar,Break*15.21+Across*1.11+V(.0,.0,27.74),Break*13.84+V(.0,.0,24.99)},
           .41,Ink,M::Timber,6,{.58,.48,.42,.38,.31,.25,.11});
    for(double S:{-1.,1.})
    {
        const V Rivet=Scar+Across*S*2.31+Break*.09;
        B.Rod({Scar+Break*.44,Rivet},.64,Bronze,M::Metal,7);
        B.Pin(Rivet,.81,Brass,M::Metal,7);
    }
    // The broken lip has been stitched back to the waist with three pins.
    B.Rod({{18.51,10.91,36.31},{16.32,9.93,32.81},{16.07,9.1,32.2},
           {14.31,8.76,30.1},{13.89,7.07,28.3},{12.46,6.49,25.2}},
           .4,Old,M::Timber,5,{.71,.41,.54,.29,.22,.13});
    for(double H:{29.21,31.64,34.41})
    {
        const V Pt=V(.871,.491,0.)*(16.31+(H-29.21)*.85)+V(0.,0.,H);
        B.Rod({Pt+V(1.06,-1.97,.12),Pt+V(-1.06,1.97,-.12)},.31,Bronze,M::Metal,5);
    }
}

static void Clapper(FBench& B)
{
    B.Turn({{-1.5,1.22,Soot},{1.24,2.31,Steel},{3.21,1.57,Bronze},
        {4.79,1.38,Old},{12.4,1.02,Iron},{23.97,1.28,Steel},{25.21,2.86,Brass},
        {27.79,4.05,DarkOxide},{29.03,4.29,Bronze},{30.51,3.87,Brass},
        {32.4,2.71,Light},{33.41,1.82,Gold},{34.38,.12,Old}},M::Metal,16);
    B.Band(30.04,4.31,1.02,Fire,M::Ember,16);
}

static void Lamp(FBench& B)
{
    // An open-handled travel lamp and bronze shield in one. The left hand
    // closes around the rear bar, and the lit glass moves with the fist.
    B.Turn({{-14.04,.11,Bronze},{-13.87,2.21,Brass},{-9.01,1.97,Bronze},
        {8.04,1.95,Iron},{11.31,2.17,Brass},{13.,.29,Bronze}},M::Metal,12);
    B.Wrap(-8.8,7.71,2.14,Hide,Walnut,4);
    for(double S:{-1.,1.})
    {
        B.Rod({{.0,.0,S*11.6},{3.2,.0,S*14.11},{11.32,.0,S*14.79},{15.6,.0,S*13.76}},
              1.23,Bronze,M::Metal,8);
        B.Pin({.0,.0,S*11.6},2.4,Brass,M::Metal,9);
    }
    Shape(B,M::Metal,{{-18.86,17.,.61,.68,Old},{-16.8,17.,4.26,4.26,Light},
        {-15.71,17.,8.74,8.74,Bronze},{-13.46,17.,10.56,10.56,Light},
        {-12.44,17.,10.41,10.41,DarkOxide},{-10.51,17.,8.51,8.51,Brass},
        {-9.84,17.,6.81,6.81,Old}},12);
    Shape(B,M::Enamel,{{-10.74,17.,7.21,7.21,Deep},{-6.67,17.,7.91,7.91,Sea},
        {-.4,17.,8.2,8.2,Peacock},{7.31,17.,7.46,7.46,Glass},
        {11.04,17.,6.61,6.61,Sea}},12);
    Shape(B,M::Metal,{{9.44,17.,6.47,6.47,Old},{10.21,17.,10.71,10.71,Light},
        {11.41,17.,10.12,10.12,Brass},{13.12,17.,8.91,8.91,Bronze},
        {15.31,17.,6.36,6.36,Oxide},{16.86,17.,4.17,4.17,Bronze},
        {18.81,17.,2.17,2.17,Light},{19.6,17.,.42,.42,Brass}},12);
    for(int32 I=0;I<6;++I)
    {
        const double A=Tau*I/6.;
        const V N(Cs(A),Sn(A),0.),Side(-Sn(A),Cs(A),.0),Centre(17.,.0,.0);
        B.Rod({Centre+N*9.61+V(0.,0.,-11.9),Centre+N*10.67+V(0.,0.,-7.4),
               Centre+N*10.69+V(0.,0.,6.87),Centre+N*9.84+V(0.,0.,10.71)},
              1.,Brass,M::Metal,7,{1.36,.94,.89,1.31});
        const V Window=Centre+V(Cs(A+Tau/12.),Sn(A+Tau/12.),0.)*7.88;
        const V Tangent=Side*.866-N*.5;
        Jewel(B,Window,Tangent*2.74,{0.,0.,8.35},1.14,Light,M::Metal);
        Jewel(B,Window+N*.89,Tangent*1.74,{0.,0.,6.71},.88,Glass,M::Ice);
        for(double S:{-1.,1.})
        {
            const V Frame=Window+N*.41+Tangent*3.06*S;
            B.Rod({Frame+V(.0,.0,-9.34),Frame-N*.11+V(.0,.0,-5.11),Frame+N*.45,
                   Frame+V(.0,.0,5.71),Frame+V(.0,.0,9.61)},.39,Light,M::Metal,6);
        }
        B.Pin(Centre+N*10.69,1.57,Light,M::Metal,7);
        B.Pin(Centre+N*11.91,.81,DarkOxide,M::Enamel,6);
    }
    Loop(B,{17.,.0,21.4},{2.51,.0,.0},{.0,.0,3.31},.67,Brass,M::Metal,12);
}

struct FMotion
{
    double Walk,Stride,Shift,Breath,Hit,Duck,Recoil,Brace,TurnSide,Fury,Wind,Contact,Return,Cast,Bash,Heavy;
    double Falling,Sink,Fold,Release,DeathTime,Awaken,Load,Plant,RecoverFoot;
    V Hip;
    Q Pelvis;
    T Trunk,Face;

    explicit FMotion(const FCritterPose& P)
    {
        // The final bow takes 1.16 authored seconds. The Vault's shorter
        // defeat clock must still place the bell and the supporting palm.
        DeathTime=P.Action=="down"?P.Progress*(P.Duration>0.f?FMath::Max(1.16,double(P.Duration)):1.54):0.;
        Sink=Ease(DeathTime,.035,.61);
        Fold=Ease(DeathTime,.42,1.16);
        Release=Ease(DeathTime,.22,.89);
        Falling=Ease(DeathTime,.0,.63);
        const double Still=1.-Falling;
        const bool Swing=P.Action=="light"||P.Action=="heavy";
        const bool Spell=P.Action=="cast";
        const bool Shove=P.Action=="bash";
        const double U=P.Progress;
        const double Recover=Ease(P.After,.07,1.);
        Heavy=P.SwingKind()=="heavy"?1.:0.;
        Cast=Spell?Ease(P.Before,0.,.85)*(1.-Recover):0.;
        Bash=Shove?Ease(P.Before,.22,1.)*(1.-Recover):0.;
        Wind=Swing?Pulse(P.Before,.0,.53,.59,.95):0.;
        // Keep the loaded shoulder over the lead knee when the guard
        // catches the bell. The chain reverses before the hips unload.
        Contact=P.Returning()?1.-Ease(P.Stop.Age,.007,.164):
            Swing?Ease(P.Before,.56,.985)*(1.-Recover):0.;
        Return=Swing?Pulse(P.After,0.,.18,.24,.94):0.;
        // A seated blow checks the forward roll of the shoulder. Keep
        // the weight on the front leg while the wrist rolls off the rim.
        if(Swing&&P.Stop.Stroke==P.Action&&!P.Stop.Parried)
            Return*=1.-.87*Pulse(P.Stop.Age,.0,.048,.134,.232);
        Recoil=P.Action=="stagger"?Pulse(U,.018,.19,.32,.91):0.;
        Load=Swing?Pulse(P.Before,.03,.39,.47,.82):Spell?Pulse(P.Before,.0,.3,.4,.68):0.;
        Plant=Swing?Pulse(P.Before,.39,.61,.63,.84):0.;
        RecoverFoot=P.Returning()?Pulse(P.Stop.Age,.019,.069,.083,.17):
            Swing?Pulse(P.After,.18,.48,.52,.81):0.;
        const double Busy=FMath::Max(FMath::Max(Contact,Wind),FMath::Max(Cast,Bash));
        Hit=P.Hit*Still*(1.-.73*Busy);
        Duck=P.Action=="dodge"?Pulse(U,.0,.23,.56,1.):0.;
        Brace=P.Guard*Still*(1.-Busy);
        TurnSide=P.Strafe<-.02?-1.:1.;
        Walk=P.Move*Still;
        Stride=Walk*Sn(P.Stride);
        Shift=Walk*Cs(P.Stride);
        Breath=Sn(P.Time*2.14)*Still;
        Awaken=P.HP<=.5?P.Awaken:0.;
        Fury=Ease(Awaken,.04,.421);
        const double Weight=Walk*(5.16+1.94*Cs(2.*P.Stride));
        Hip=V(1.27*Stride+7.41*Contact+4.61*Bash-6.78*Wind-3.91*Hit-4.7*Recoil+2.4*Return,
               3.46*Stride-3.37*Contact+.81*Breath+4.91*Duck*TurnSide+3.76*Load+1.97*Recoil,
               99.61-Weight+1.12*Breath-4.47*Contact-5.41*Wind-3.31*Bash-2.91*Brace-
               3.09*Hit-5.12*Recoil-10.71*Duck-1.97*Fury-2.1*Load-1.36*Return);
        // The thigh pivots about the planted kneecap as he bows. Let the
        // hips rise a little as the torso goes over the supporting arm.
        Hip=FMath::Lerp(Hip,V(-14.91+4.*Fold,.61*Fold,
            55.09+2.01*Fold+.69*Pulse(DeathTime,.61,.7,.75,.92)),Sink);
        const double List=Cs(P.Time*1.71)*Still;
        Pelvis=Turn(Still*(5.+3.11*Shift)+8.31*Wind-14.33*Contact+8.71*Bash+4.82*Load-4.12*Return,
                    2.75*Contact+1.96*Sink,1.61*Stride+2.6*Load-2.23*Contact);
        const double Lean=5.12+.9*List+3.4*Walk*P.Forward+13.5*Contact+10.64*Return+
            15.11*Bash-9.81*Hit-11.64*Recoil+8.1*Duck+3.94*Brace+
            1.13*Fury-6.36*Wind*Heavy-6.31*Cast+4.1*Load+2.14*Plant;
        const double Twist=13.6*Still+1.12*Breath+4.41*Shift+23.1*Wind-
            40.08*Contact-10.54*Return+17.2*Bash-8.14*Hit-9.4*Cast+4.73*Brace+8.3*Recoil;
        const double Roll=1.56*List+8.41*Hit+6.91*Recoil+Duck*17.44*TurnSide+
            7.31*Wind*Heavy-3.84*Contact-3.37*Bash+2.27*Stride;
        Trunk=T(P.Reaction.Bend(Turn(Twist+5.14*Fold,FMath::Lerp(Lean,72.21,Fold)+4.26*Pulse(DeathTime,.37,.6,.64,.9),
                     FMath::Lerp(Roll,5.1,Fold)),4.2),Hip);
        const V Centre=Trunk.TransformPosition({2.73,0.,84.61});
        const Q Look=Turn(-4.2*Still+1.24*Breath+8.3*Wind-7.1*Contact-8.7*Hit+4.51*Fold,
                     5.81+1.51*List+2.34*Fury+7.41*Brace-18.32*Hit-12.31*Recoil-
                     17.*Cast+9.33*Contact+9.74*Duck+8.12*Sink+60.*Fold,
                     -4.01*Still+1.47*Breath+4.14*Stride+11.41*Hit+13.4*TurnSide*Duck+6.01*Fold);
        Face=T(Look,Centre);
    }

    // A slam may turn directly into a second toll. Match the outgoing
    // trunk and planted leg before solving the arms to the carried chain.
    void ContinueFrom(const FMotion& A,double Amount)
    {
        auto Blend=[&](double& Value,double Before){Value=FMath::Lerp(Value,Before,Amount);};
        Blend(Wind,A.Wind);Blend(Contact,A.Contact);Blend(Return,A.Return);Blend(Cast,A.Cast);
        Blend(Heavy,A.Heavy);Blend(Brace,A.Brace);Blend(Hit,A.Hit);Blend(Recoil,A.Recoil);
        Blend(Load,A.Load);Blend(Plant,A.Plant);Blend(RecoverFoot,A.RecoverFoot);
        Blend(Stride,A.Stride);Blend(Shift,A.Shift);Blend(Walk,A.Walk);Blend(Breath,A.Breath);
        Hip=FMath::Lerp(Hip,A.Hip,Amount);
        Pelvis=Q::Slerp(Pelvis,A.Pelvis,Amount);
        Trunk=T(Q::Slerp(Trunk.GetRotation(),A.Trunk.GetRotation(),Amount),Hip);
        Face=T(Q::Slerp(Face.GetRotation(),A.Face.GetRotation(),Amount),
               Trunk.TransformPosition({2.73,0.,84.61}));
    }
};

static void Upper(FYardCreature& C,const FMotion& A)
{
    Part(C,"KeeperBelt",T(A.Pelvis,A.Hip),Girdle);
    const V Knot=A.Hip+A.Pelvis.RotateVector({19.51,-.71,3.11});
    const double Angle=-24.61-17.41*A.Walk-6.11*A.Contact-4.21*A.Bash-2.61*A.Breath;
    Part(C,"KeeperTabard",T(Turn(-3.7+3.7*A.Shift,FMath::Lerp(Angle,-12.7,A.Sink),
                                3.11*A.Stride+5.7*A.Duck),Knot),Tabard);
    Part(C,"KeeperCoat",A.Trunk,Doublet);
    Part(C,"KeeperFace",A.Face,Mask);
    const double Life=1.-A.Fold;
    const double Open=Life*(3.1+.8*A.Breath+17.6*A.Cast+11.7*A.Contact+10.4*A.Hit)+9.4*A.Sink;
    Part(C,"KeeperJaw",T(Turn(0.,Open),{3.72,.0,-4.91})*A.Face,Jaw);
    const T Corona(A.Face.GetRotation(),A.Face.TransformPosition({-15.,0.,-.3}));
    Part(C,"KeeperNimbed",Corona,Halo);
    const FName Rays[]={"KeeperRay1","KeeperRay2","KeeperRay3","KeeperRay4","KeeperRay5","KeeperRay6"};
    for(int32 I=0;I<6;++I)
    {
        const double Tilt=(I-2.5)*37.;
        const Q Trace=Turn(0.,0.,Tilt);
        // Six alternating catches click open, from the crown outward.
        // The last pair seats at the low toll, 421 ms after the break.
        const int32 Order=I>=3?(I-3)*2:(2-I)*2+1;
        const double Catch=.091+.057*Order;
        const double Flare=Ease(A.Awaken,Catch-.048,Catch+.045)+
                           .079*Pulse(A.Awaken,Catch-.021,Catch+.008,Catch+.011,Catch+.045);
        const double Radiance=Life*FMath::Max(Flare,Ease(A.Cast,.04*Order,.98));
        const double Out=15.1+8.71*Radiance+.34*A.Breath;
        const T Ring(Trace*Turn(0.,-11.3*Radiance),Trace.RotateVector({-1.,0.,Out}),
                     {1.,1.,.86+.21*Radiance});
        Part(C,Rays[I],Ring*Corona,Ray);
    }
    for(double S:{-1.,1.})
    {
        const V At=A.Face.TransformPosition({7.11,12.83*S,6.51});
        const double Drift=Life*(-3.6+6.8*A.Stride+17.36*A.Hit+9.16*A.Return-11.21*A.Wind);
        Part(C,S>0.?"KeeperTempleR":"KeeperTempleL",
               T(Turn(12.*S,Drift+46.*A.Fold,(9.61+4.*A.Breath+7.*A.Cast)*S),At),Pendulum);
        const double Motion=A.Shift*5.9*S+3.42*A.Breath+7.91*A.Duck;
        const V High=A.Trunk.TransformPosition({-13.84,12.71*S,59.61});
        const V Low=A.Hip+A.Pelvis.RotateVector({-5.91,21.41*S,5.1});
        const double TrainAngle=FMath::Lerp(10.1+Motion+16.1*A.Walk+13.*A.Contact+9.7*A.Bash,
                                            66.7+7.61*A.Fold,A.Sink);
        const double Apron=FMath::Lerp(8.73+Motion+13.*A.Walk+A.Contact*6.83,59.1,A.Sink);
        const double Drag=-7.31+S*6.57*A.Stride-4.13*A.Breath+
                          16.4*A.Return-12.71*A.Contact+7.51*A.Hit;
        Drape(C,S,true,T(Turn(2.7*S+4.2*A.Wind-6.8*A.Return,TrainAngle,S*(2.91+3.1*A.Walk)),High),
              FMath::Lerp(Drag,-32.61+8.31*Pulse(A.DeathTime,.61,.73,.77,1.02),A.Sink));
        Drape(C,S,false,T(Turn(-4.76*S,Apron,S*(6.83+5.31*A.Walk)),Low),
              FMath::Lerp(Drag*.71,-17.13,A.Sink));
    }
    C.Socket("head",A.Face.GetTranslation());
    C.Socket("eyes",A.Face.TransformPosition({12.34,0.,1.46}));
    C.Socket("chest",A.Trunk.TransformPosition({16.34,.0,48.77}));
    C.Socket("corona",Corona.TransformPosition({.0,.0,25.}));
}

static void Leg(FYardCreature& C,const FCritterPose& P,const FMotion& A,double S)
{
    // The two stance phases overlap briefly. At full stride each planted
    // foot travels -142 cm per turn. A cubic return matches its velocity.
    const double Cycle=FMath::Frac(P.Stride/Tau+(S>0.?.0:.5));
    const double Return=FMath::Clamp((Cycle-.514)/.486,0.,1.);
    const double Transfer=Sn(.5*Tau*Return);
    const double Travel=FUndeadMotion::Cycle(142.,P.Strafe)*(.257-Cycle+Ease(Return))*A.Walk;
    const double Side=FMath::Clamp(P.Strafe,-1.,1.);
    const double Fore=FMath::Clamp(P.Forward,-1.,1.);
    const double Swing=Transfer*Transfer*A.Walk;
    const double Bank=FMath::Abs(Side)*A.Walk;
    const double Straddle=19.1+3.9*Bank+4.97*A.Duck;
    const double Track=FMath::Clamp(Travel*Side,-27.4,27.4);
    const double Run=FMath::Lerp(-S*(13.14+(S<0.?9.64*A.Contact:0.)+4.2*A.Bash),
                                  -S*15.21*FMath::Abs(Side),A.Walk);
    double Yaw=S*(13.7-8.83*A.Walk)+4.6*A.Shift*Side;
    const double Lift=S<0.?(A.Plant+.81*A.RecoverFoot)*(1.-A.Walk):0.;
    const V Seat=A.Hip+A.Pelvis.RotateVector({.0,12.71*S,.0});
    const double TurnFoot=FMath::Lerp((21.6-36.9*Return)*Transfer*A.Walk*Fore,66.3,A.Sink);
    const double Cosine=Cs(TurnFoot*Deg),Sine=Sn(TurnFoot*Deg);
    const double Contact=FMath::Max(9.51*Cosine+FMath::Max(20.74*Sine,-10.48*Sine),
                                    6.02*Cosine+22.65*Sine)+.26;
    V Ankle(FMath::Lerp(Run+Travel*Fore,-36.91,A.Sink),
            FMath::Lerp(S*Straddle+Track,S*19.71,A.Sink),Contact+10.63*Swing+5.6*Lift);
    C.Motion.Plant(S>0.,FMath::Max(Swing,Lift),A.Sink,Ankle,Yaw);
    const V Kneel(9.51,S*18.31,12.52);
    const V Pole=FMath::Lerp(V(1.,S*(.19+.16*A.Brace),.38),(Kneel-Seat)/49.4,Ease(A.Sink,.46,1.));
    const V KneeAt=FMath::Lerp(Joint(Seat,Ankle,Pole,49.4,47.8),Kneel,Ease(A.Sink,.97,1.));
    const T Lower=Limb(Ankle,KneeAt,47.8,{1.,.0,-.34});
    const T UpperLeg=Limb(KneeAt,Seat,49.4,{1.,.0,.46});
    Part(C,S>0.?"KeeperThighR":"KeeperThighL",UpperLeg,[S](FBench& B){Thigh(B,S);});
    Part(C,S>0.?"KeeperShinR":"KeeperShinL",Lower,[S](FBench& B){Calf(B,S);});
    Part(C,S>0.?"KeeperFootR":"KeeperFootL",T(Turn(Yaw,TurnFoot),Ankle),[S](FBench& B){Foot(B,S);});
    const double KneeAngle=FMath::Lerp(8.61+5.2*Swing,69.3,A.Sink);
    Part(C,S>0.?"KeeperKneeR":"KeeperKneeL",T(Turn(Yaw*.74,KneeAngle),KneeAt),Knee);
    C.Socket(S>0.?"heelR":"heelL",Ankle);
}

static void Arm(FYardCreature& C,const FMotion& A,double S,const T& Hand)
{
    const bool Right=S>0.;
    const V Base=A.Trunk.TransformPosition({0.,27.81*S,57.34});
    const V Wrist=Hand.TransformPosition({-5.12,S*2.07,-3.88});
    // Let the clavicle travel before the elbow straightens completely.
    const V Span=Wrist-Base;
    const double Reach=Span.Size();
    const V Slide=Span.GetSafeNormal()*(Reach-FMath::Clamp(Reach,17.2,70.6));
    const V Shoulder=Base+Slide;
    const V Pole(-.65,S*(.81+.26*A.Wind),-.81+.39*A.Fold+.32*A.Brace);
    const V Elbow=Joint(Shoulder,Wrist,Pole,39.4,34.71);
    const V Outside(.67,.75*S,.36);
    Part(C,Right?"KeeperUpperR":"KeeperUpperL",Limb(Elbow,Shoulder,39.4,Outside),
           [S](FBench& B){Sleeve(B,S);});
    Part(C,Right?"KeeperArmR":"KeeperArmL",Limb(Wrist,Elbow,34.71,Outside),
           [S](FBench& B){Cuff(B,S);});
    Part(C,Right?"KeeperFistR":"KeeperFistL",Hand,[S](FBench& B){Grasp(B,S);});
    const T Plate(Turn(-A.Wind*14.*S,3.1*A.Return,-S*(5.3+4.71*A.Cast+9.1*A.Heavy*A.Wind)),
                  A.Trunk.TransformPosition({-.91,28.14*S,59.31})+Slide*.71);
    Part(C,Right?"KeeperCapR":"KeeperCapL",Plate,[S](FBench& B){Pauldron(B,S);});
    C.Socket(Right?"right":"left",Hand.GetTranslation());
}

// A wrist, three axes in degrees, and curvature per chain link. Unwrapped
// angles preserve the long overhead swing when the bell passes the zenith.
struct FToll
{
    V Hand;
    double HandleYaw,HandleLift,ChainYaw,ChainLift,BellYaw,BellLift,Bow;

    T Grip() const {return T(Axis(HandleYaw,HandleLift),Hand);}
    Q Swing() const {return Axis(BellYaw,BellLift);}
    V LinkAxis(int32 I)const {return Axis(ChainYaw,ChainLift+(I-3.)*Bow).GetAxisZ();}
    V Head()const
    {
        V End=Grip().TransformPosition({.0,.0,Pivot});
        for(int32 I=0;I<7;++I)End+=LinkAxis(I)*Pitch;
        return End;
    }
    static FToll Mix(const FToll& A,const FToll& B,double U)
    {
        return {FMath::Lerp(A.Hand,B.Hand,U),FMath::Lerp(A.HandleYaw,B.HandleYaw,U),
            FMath::Lerp(A.HandleLift,B.HandleLift,U),FMath::Lerp(A.ChainYaw,B.ChainYaw,U),
            FMath::Lerp(A.ChainLift,B.ChainLift,U),FMath::Lerp(A.BellYaw,B.BellYaw,U),
            FMath::Lerp(A.BellLift,B.BellLift,U),FMath::Lerp(A.Bow,B.Bow,U)};
    }
};

static V Edge(double Across)
{
    const double A=Across*.25*Tau;
    return V(-Rim*Cs(A),Rim*Sn(A),Lip);
}

static FToll Contact(double Gap,bool Heavy)
{
    // Solve backwards from the lip rather than scaling the hand or
    // compressing the chain. In close quarters bring the arc across the
    // shoulder. At full reach let the bell carry past the wrist.
    const double Width=FMath::Clamp(Gap,116.,198.);
    const double Short=(198.-Width)/82.;
    const double Yaw=Heavy?-13.-21.*Short:-26.-29.*Short;
    const double Lift=Heavy?-29.-20.*Short:-12.-3.*Short;
    FToll Strike{V::ZeroVector,Yaw+(Heavy?3.:-6.),Lift+(Heavy?21.:16.),
                 Yaw,Lift,Yaw+(Heavy?0.:3.),Lift-(Heavy?10.:3.),.0};
    const V Target(Width-15.,0.,Heavy?132.:121.);
    Strike.Hand=Target-Strike.Head()-Strike.Swing().RotateVector(Edge(Heavy?0.:1.));
    return Strike;
}

static FToll MeetGuard(const FCritterPose& P,bool Heavy)
{
    FToll Strike=Contact(P.Gap,Heavy);
    if(P.Stop.Stroke.IsNone())return Strike;
    // Shorten the swing as the guard comes up. Aim the chain from
    // the wrist and solve back from the visible striking lip. Neither
    // the haft nor the seven pitches change length to make up a gap.
    const V Mark=P.Stop.At;
    auto Block=Contact(Mark.X+15.,Heavy);
    const double Across=FMath::Clamp(FMath::Atan2(Mark.Y,Mark.X)/Deg,-24.,24.);
    Block.HandleYaw+=Across;
    Block.ChainYaw+=Across;
    Block.BellYaw+=Across;
    // In a clinch lead with the elbow and keep the haft outboard.
    // This lets the chain double back from its pivot without dragging
    // the pauldron away from the collar to keep a straight handle.
    const FToll Tuck{V::ZeroVector,98.+Across,Heavy?25.:-8.,(Heavy?-64.:-67.)+Across,
        Heavy?-50.:-25.,(Heavy?-62.:-66.)+Across,Heavy?-60.:-26.,.0};
    Block=FToll::Mix(Tuck,Block,Ease(Mark.X,49.,139.));
    const V Offset=Block.Head()-Block.Hand+Block.Swing().RotateVector(Edge(Heavy?0.:1.));
    const V Shoulder(6.,27.,154.);
    Block.Hand=Shoulder+(Mark-Offset-Shoulder).GetClampedToMaxSize(70.);
    // Keep the contact fixed in the attacker's frame. Swing releases
    // the hand and bell together, including on an interrupted slam.
    if(P.Stop.Age>=0.&&(P.Stop.Stroke==P.Action||P.Returning()))return Block;
    return FToll::Mix(Strike,Block,P.Stop.Weight());
}

static FToll Swing(const FCritterPose& P,const FMotion& A)
{
    const double Sway=Sn(P.Time*3.14)+3.14*A.Stride;
    const double Rock=1.97*Sn(P.Time*2.3)+4.47*A.Shift;
    const double Low=A.Hip.Z-99.61;
    FToll Rest{{21.91+8.2*A.Stride+3.71*A.Breath+3.34*A.Brace,
                49.6+3.31*A.Shift+2.81*A.Breath+7.73*A.Duck,123.1+Low+1.8*Rock+16.4*A.Brace},
                21.+Rock,34.+3.7*Sway+12.44*A.Brace,
                17.4,-83.1+1.77*Rock,17.81,-89.4+3.1*Rock,1.7};
    if(P.Action=="heavy"||P.Action=="light")
    {
        const bool Heavy=P.Action=="heavy";
        FToll Strike=MeetGuard(P,Heavy);
        const FToll Draw=Heavy?
            FToll{{-5.1,65.1,191.7},-19.,112.,-18.,-185.,-17.,-156.,-3.2}:
            FToll{{-6.1,81.1,139.4},101.,30.,108.,-23.,113.,-41.,-2.1};
        const FToll Lower=Heavy?
            FToll{{50.8,38.1,128.41},-34.,-27.,-37.,-425.,-42.,-430.,-1.5}:
            FToll{{62.1,21.1,129.4},-71.,-9.,-84.,-28.,-87.,-33.,-1.6};
        if(Heavy){Strike.ChainLift-=360.;Strike.BellLift-=360.;}
        const double U=P.Before,R=P.After;
        if(R<=0.)
        {
            const double Wind=Ease(U,.0,Heavy?.46:.48);
            const double Vary=FMath::Clamp((U-.51)/.49,0.,1.);
            const double Arc=Vary*Vary*(2.-Vary);
            FToll At=FToll::Mix(FToll::Mix(Rest,Draw,Wind),Strike,Arc);
            // Lead with the arm. The bell follows the accelerating hand,
            // rises outside the halo, then catches up on a taut chain.
            const double Pull=Pulse(U,.45,.71,.76,1.);
            At.Hand+=V(14.1*Pull,(Heavy?9.41:3.11)*Pull,(Heavy?6.8:2.61)*Pull);
            At.HandleLift-=(Heavy?20.1:-3.31)*Pull;
            At.HandleYaw-=(Heavy?0.:21.81)*Pull;
            At.BellLift+=(Heavy?5.81:-1.31)*Pull;
            At.ChainLift+=Heavy?-38.*Pull:2.24*Pull;
            At.Bow*=1.-Pulse(U,.37,.49,.54,.68);
            return At;
        }
        if(Heavy){Rest.ChainLift-=360.;Rest.BellLift-=360.;}
        const double Overshoot=1.-FMath::Square(1.-FMath::Min(1.,R/.24));
        FToll At=FToll::Mix(FToll::Mix(Strike,Lower,Overshoot),Rest,Ease(R,.25,1.));
        At.ChainLift-=10.31*Pulse(R,.21,.42,.44,.81);
        At.BellLift-=19.11*Pulse(R,.28,.48,.51,.89);
        // Gather the low chain on the weapon side, clear of the
        // opponent's shins, before the elbow settles at rest.
        const double Gather=Heavy?Pulse(R,.31,.484,.61,.88):Pulse(R,.48,.64,.68,.88);
        At.HandleYaw+=(Heavy?35.:16.)*Gather;
        At.Hand.Y+=(Heavy?16.:11.)*Gather;
        if(P.Stop.Stroke==P.Action&&!P.Stop.Parried&&P.Stop.Age>=0.)
        {
            // The event can arrive partway through a simulation tick.
            // Seat the lip on that tick, then turn the haft outwards
            // and let the lower links spill over the defender's flank.
            const double Age=P.Stop.Age;
            const double Roll=Pulse(Age,.007,.102,.144,.234);
            At=FToll::Mix(Strike,At,Ease(Age,.01,.234));
            At.Hand+=V(1.,8.,12.)*Roll;
            At.HandleYaw+=13.*Roll;
            At.ChainYaw+=(Heavy?44.:61.)*Roll;
            At.BellYaw+=(Heavy?48.:70.)*Roll;
            At.ChainLift-=(Heavy?13.:26.)*Roll;
            At.BellLift-=6.*Roll;
            At.Bow-=3.4*Roll;
            // Let the hand take up the force before allowing the lip
            // to cross the plane of the shield.
            At.Hand.X-=(Heavy?21.:24.)*Pulse(Age,.007,.06,.062,.134);
        }
        return At;
    }
    if(P.Action=="cast")
    {
        const FToll Lift{{17.8,64.1,184.4},21.,45.8,15.,-113.,14.,-115.,-1.7};
        const FToll Ring{{33.1,52.8,155.1},14.,11.01,12.,-44.,8.,-33.,1.6};
        const double Toll=Ease(P.Before,.69,1.);
        const FToll At=FToll::Mix(FToll::Mix(Rest,Lift,Ease(P.Before,.0,.64)),Ring,Toll);
        return FToll::Mix(At,Rest,Ease(P.After,.03,1.));
    }
    if(P.Action=="down")
    {
        const double Tile=Pulse(A.DeathTime,.89,.958,.966,1.06);
        const FToll Land{{31.,49.1,16.71+Tile*2.31},-4.,-14.,.0,.0,.0,18.48,1.1};
        FToll At=FToll::Mix(Rest,Land,A.Release);
        At.Hand.Z=FMath::Lerp(123.1,Land.Hand.Z,Ease(A.DeathTime,.35,.89));
        At.ChainLift+=14.7*Pulse(A.DeathTime,.37,.61,.64,.79);
        At.BellLift+=8.1*Pulse(A.DeathTime,.49,.66,.7,.83);
        return At;
    }
    Rest.Hand+=V(-15.31*A.Recoil-8.73*A.Bash,9.4*A.Recoil+3.6*A.Hit,6.9*A.Hit+11.3*A.Recoil);
    Rest.HandleYaw+=18.9*A.Bash;
    Rest.ChainLift+=19.5*A.Recoil+9.4*A.Hit;
    Rest.BellLift+=28.41*A.Recoil;
    if(P.Stop.Parried&&P.Action=="stagger")
    {
        // A successful parry replaces the attack in the same simulation
        // step. Carry the wrist and bell through that instant, then let
        // the chain recoil outside the body as the shoulder falls away.
        const double Age=P.Stop.Age;
        const double Bounce=Pulse(Age,.0,.063,.077,.217);
        auto At=FToll::Mix(MeetGuard(P,P.Stop.Stroke=="heavy"),Rest,Ease(Age,.007,.231));
        const double Short=1.-Ease(P.Stop.At.X,52.,94.);
        At.Hand+=V(-9.2-8.*Short,5.1+6.*Short,3.4)*Bounce;
        At.HandleYaw+=11.*Short*Bounce;
        At.HandleLift+=12.4*Bounce;
        At.ChainYaw+=8.3*Bounce;
        At.BellLift+=10.1*Bounce;
        At.Bow-=1.1*Bounce;
        return At;
    }
    return Rest;
}

static double Knell(const FCritterPose& P,const FMotion& A)
{
    // At 24.3 degrees the 4.05 cm shoulder of the iron tongue reaches
    // the inner wall of the sound bow. Both rebounds traverse the full
    // diameter, the second more slowly as energy leaves the bell.
    constexpr double Stop=24.3;
    if(P.Stop.Parried&&P.Action=="stagger")
    {
        const double Age=P.Stop.Age;
        return FMath::Lerp(Stop*Cs(Age*39.)*FMath::Exp(-Age*4.),1.71*Sn(P.Time*3.87)+
            3.1*A.Shift+7.91*A.Recoil,Ease(Age,.082,.226));
    }
    if(P.Action=="heavy"||P.Action=="light"||P.Action=="cast")
    {
        const double Default=P.Action=="cast"?1.47:P.Action=="heavy"?1.46/.92:1./.92;
        const double Total=P.Duration>0.f?double(P.Duration):Default;
        const double Left=P.Duration>0.f?1.-P.Impact:P.Action=="cast"?.24:P.Action=="heavy"?.425:.575;
        // Resolve may land partway through a tick. Keep the tongue on
        // the sound bow with the lip for the first frame of a block.
        const double Time=P.Stop.Stroke==P.Action&&P.Stop.Age==0.?0.:Total*Left*P.After;
        const double Draw=FMath::Max(0.,(P.Before-.74)/.26);
        if(Time<=0.)return -11.1*Pulse(P.Before,.11,.46,.64,.91)+Stop*Draw*Draw;
        if(Time<=.21)
        {
            const bool First=Time<=.08;
            const double Flight=First?Time/.08:(Time-.08)/.13;
            const double Bend=Flight*(1.+.28*(1.-Flight));
            return Stop*(First?1.:-1.)*(1.-2.*Bend);
        }
        const double Fade=Ease(Time,.21,Total*Left);
        const double Shake=Stop*Cs((Time-.21)*21.61);
        return FMath::Lerp(Shake,1.71*Sn(P.Time*3.87),Fade);
    }
    if(P.Action=="down")
    {
        if(A.DeathTime<.89)return -17.*Pulse(A.DeathTime,.38,.64,.69,.87)+Stop*Ease(A.DeathTime,.76,.89);
        const double Hop=FMath::Clamp((A.DeathTime-.89)/.29,0.,1.);
        return Stop-121.*Hop*(1.-Hop)-3.12*Pulse(A.DeathTime,1.18,1.22,1.23,1.31);
    }
    return 1.71*Sn(P.Time*3.87)+3.1*A.Shift+7.91*A.Recoil;
}

static FToll LiftFrom(const FToll& Start,const FToll& End,double Remaining)
{
    // The authored slam uses unwrapped angles. On the way back take the
    // short rotation instead of sending the links round another revolution.
    auto Close=[](double From,double To){return To+FMath::UnwindDegrees(From-To);};
    FToll First=Start;
    First.HandleYaw=Close(Start.HandleYaw,End.HandleYaw);
    First.HandleLift=Close(Start.HandleLift,End.HandleLift);
    First.ChainYaw=Close(Start.ChainYaw,End.ChainYaw);
    First.ChainLift=Close(Start.ChainLift,End.ChainLift);
    First.BellYaw=Close(Start.BellYaw,End.BellYaw);
    First.BellLift=Close(Start.BellLift,End.BellLift);
    return FToll::Mix(End,First,Remaining);
}

static double LipSide(const FCritterPose& P)
{
    return P.Action=="light"?Ease(P.Before,.33,1.)*(1.-Ease(P.After,.32,1.)):
        P.Stop.Parried&&P.Stop.Stroke=="light"?1.-Ease(P.Stop.Age,.02,.18):0.;
}

static void Weapon(FYardCreature& C,const FCritterPose& P,const FMotion& A)
{
    auto At=Swing(P,A);
    double Tilt=Knell(P,A),Side=LipSide(P);
    if(P.Carry>0.)
    {
        const auto& Prior=C.Outgoing();
        const FMotion Start(Prior);
        At=LiftFrom(Swing(Prior,Start),At,P.Carry);
        Tilt=FMath::Lerp(Tilt,Knell(Prior,Start),P.Carry);
        Side=FMath::Lerp(Side,LipSide(Prior),P.Carry);
    }
    const T GripAt=At.Grip();
    Arm(C,A,1.,GripAt);
    Part(C,"KeeperHaft",GripAt,Haft);
    const FName Names[]={"KeeperLink1","KeeperLink2","KeeperLink3","KeeperLink4","KeeperLink5","KeeperLink6"};
    const V Hook=GripAt.TransformPosition({0.,0.,Pivot});
    V Pin=Hook;
    for(int32 I=0;I<6;++I)
    {
        Pin+=At.LinkAxis(I)*Pitch;
        const double Roll=I%2?.0:90.;
        const Q Heading=Axis(At.ChainYaw,At.ChainLift+(I-2.5)*At.Bow,Roll);
        Part(C,Names[I],T(Heading,Pin),Link);
    }
    const T BronzeAt(At.Swing(),Pin+At.LinkAxis(6)*Pitch);
    Part(C,"KeeperBell",BronzeAt,Bell);
    const T TongueAt=T(Turn(-Side*90.,Tilt),{.0,.0,9.43})*BronzeAt;
    Part(C,"KeeperClapper",TongueAt,Clapper);
    C.Socket("weapon",BronzeAt.TransformPosition({.0,.0,29.31}));
    C.Socket("chain",Hook);
    C.Socket("bell",BronzeAt.TransformPosition({.0,.0,Lip}));
    C.Socket("clapper",TongueAt.TransformPosition({.0,.0,29.}));
    if(P.Action!="bash")C.Socket("tip",BronzeAt.TransformPosition(Edge(Side)));
}

static void Beacon(FYardCreature& C,const FCritterPose& P,const FMotion& A)
{
    const double Cast=A.Cast;
    const double Parry=A.Brace;
    const double Set=FMath::Max(Cast,Parry);
    const double ReachOut=FMath::Max(A.Wind,A.Contact);
    const double LampYaw=FMath::Lerp(-14.5+5.67*A.Stride-7.01*ReachOut,.0,A.Bash);
    const double Dip=FMath::Lerp(-4.33+2.71*A.Breath+4.11*A.Recoil,.0,A.Bash);
    const double Bend=FMath::Lerp(-6.71+4.61*A.Hit,-2.8,Cast);
    const Q Hold=Turn(LampYaw,Dip,Bend);
    V At(36.4-7.28*A.Stride-9.7*A.Hit-15.71*A.Contact+17.9*A.Wind+9.7*Set,
         -42.8+A.Shift*2.46+24.7*Parry-11.91*ReachOut-5.71*A.Duck,
         A.Hip.Z+32.64+2.81*A.Breath+18.4*Parry+9.41*A.Wind+67.2*Cast-5.7*A.Recoil);
    At=FMath::Lerp(At,V(FMath::Clamp(P.Gap,116.,137.)-43.91,.0,133.),A.Bash);
    At=FMath::Lerp(At,V(46.61,-48.2,25.57),A.Release);
    At.Z-=7.81*Ease(A.DeathTime,.77,1.09);
    const T LampAt(Hold,At);
    Arm(C,A,-1.,LampAt);
    Part(C,"KeeperLamp",LampAt,Lamp);
    const V Pane=LampAt.TransformPosition({25.31,.0,3.16});
    const V Boss=LampAt.TransformPosition({28.91,.0,.0});
    C.Socket("shield",Boss);
    C.Socket("hand",Pane);
    C.Socket("muzzle",Pane);
    C.Socket("lantern",Pane);
    if(P.Action=="bash")C.Socket("tip",Boss);
}

static void Animate(FYardCreature& C,const FCritterPose& P)
{
    FMotion A(P);
    if(P.Carry>0.)A.ContinueFrom(FMotion(C.Outgoing()),P.Carry);
    Upper(C,A);
    Leg(C,P,A,-1.);
    Leg(C,P,A,1.);
    Weapon(C,P,A);
    Beacon(C,P,A);
}
}

void YardCreatures::Keeper(FYardCreature& C,const FCritterPose& P)
{
    YardKeeper::Animate(C,P);
}

bool YardCreatures::CheckKeeperGuard(FString& Report)
{
    using namespace YardKeeper;
    int32 Cases=0;
    double Error=0.,Change=0.,Recovery=0.,BodyChange=0.;
    for(bool Heavy:{false,true})for(bool Shield:{false,true})
    for(double Gap:{116.,137.,169.,198.})
    {
        FCritterPose P;
        P.Action=Heavy?"heavy":"light";
        P.Gap=Gap;P.Progress=P.Impact=.6;P.Before=1.;
        const V At=Shield?V(Gap-68.,9.,124.):V(Gap-43.,-5.,146.);
        P.Stop={P.Action,At,.0,false};
        const FMotion Strike(P);
        const auto In=Swing(P,Strike);
        P.Action="stagger";P.Progress=P.Before=0.;P.Stop.Parried=true;
        const FMotion Catch(P);
        const auto Out=Swing(P,Catch);
        BodyChange=FMath::Max(BodyChange,V::Dist(Strike.Face.GetTranslation(),Catch.Face.GetTranslation())+
            V::Dist(Strike.Hip,Catch.Hip));
        const auto LipAt=Out.Head()+Out.Swing().RotateVector(Edge(Heavy?0.:1.));
        if(LipAt.ContainsNaN())return false;
        Error=FMath::Max(Error,V::Dist(At,LipAt));
        Change=FMath::Max(Change,V::Dist(In.Hand,Out.Hand)+V::Dist(In.Head(),Out.Head()));
        P.Stop.Age=.24;P.Progress=.24/.67;
        const auto Settle=Swing(P,FMotion(P));
        P.Stop=FCritterStop{};
        const auto Rest=Swing(P,FMotion(P));
        Recovery=FMath::Max(Recovery,V::Dist(Settle.Hand,Rest.Hand)+V::Dist(Settle.Head(),Rest.Head()));
        ++Cases;
    }
    // A close guard can arrive partway through a tick. Hold at the
    // shield boss, clear the defender and rejoin before the stop expires.
    double Clearance=1.e6;
    for(bool Heavy:{false,true})
    {
        FCritterPose Held;
        Held.Action=Heavy?"heavy":"light";Held.Gap=96.;Held.Before=1.;
        Held.Stop={Held.Action,{46.56,9.57,124.1},.0,false};
        for(int32 I=0;I<=29;++I)
        {
            Held.Stop.Age=I/120.;
            Held.After=(Held.Stop.Age+.0029)/(Heavy?.495:.34);
            const auto At=Swing(Held,FMotion(Held));
            const V Tip=At.Head()+At.Swing().RotateVector(Edge(LipSide(Held)));
            if(Tip.ContainsNaN())return false;
            if(!I)Error=FMath::Max(Error,V::Dist(Tip,Held.Stop.At));
            Clearance=FMath::Min(Clearance,(Tip-V(Held.Gap,.0,.0)).Size2D());
            if(I==29)
            {
                Held.Stop=FCritterStop{};
                const auto Free=Swing(Held,FMotion(Held));
                Recovery=FMath::Max(Recovery,V::Dist(At.Hand,Free.Hand)+V::Dist(At.Head(),Free.Head()));
            }
        }
    }
    // Reproduce the interrupted slam. The old chain finishes past a
    // full turn. Comparing its two endpoints cannot detect a long spin.
    FCritterPose Slam;
    Slam.Action="heavy";Slam.Gap=138.;Slam.Before=1.;Slam.After=.32;
    const auto Low=Swing(Slam,FMotion(Slam));
    FCritterPose Echo;
    Echo.Action="cast";Echo.Gap=Slam.Gap;
    const auto Rising=Swing(Echo,FMotion(Echo));
    double Travel=0.;
    auto Prior=Low.Head();
    for(int32 I=0;I<=32;++I)
    {
        const auto Next=LiftFrom(Low,Rising,1.-Ease(I/32.)).Head();
        Travel+=V::Dist(Prior,Next);
        Prior=Next;
    }
    FMotion Toll(Echo);
    const FMotion Blow(Slam);
    Toll.ContinueFrom(Blow,1.);
    BodyChange=FMath::Max(BodyChange,V::Dist(Toll.Face.GetTranslation(),Blow.Face.GetTranslation())+
        V::Dist(Toll.Hip,Blow.Hip));
    const bool OK=Error<.01&&Change<.01&&Recovery<.01&&BodyChange<.01&&Clearance>=34.&&
        Travel<1.5*V::Dist(Low.Head(),Rising.Head());
    Report+=FString::Printf(TEXT("Keeper close guard spacing %.2f cm\n"),Clearance);
    Report+=FString::Printf(TEXT("Keeper head and hip continuity %.2f cm\n"),BodyChange);
    Report+=FString::Printf(TEXT("Keeper return %.2f cm over %.2f cm\n"),Travel,V::Dist(Low.Head(),Rising.Head()));
    Report+=FString::Printf(TEXT("%s Keeper contact poses=%d lip=%.2f change=%.2f rest=%.2f cm\n"),
        OK?TEXT("PASS"):TEXT("FAILED"),Cases,Error,Change,Recovery);
    return OK;
}

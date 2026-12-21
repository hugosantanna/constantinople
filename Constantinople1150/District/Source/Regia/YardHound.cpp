#include "YardCreature.h"

// A fictional guard dog from the potters' yard. Curved courses of roof
// tile, sealed with a glassy black glaze, leave the kiln vents uncovered.
// All dimensions are centimetres. The mesh builders are pose independent.
namespace YardHound
{
using namespace YardForge;
using V=FVector;
using F=EFinish;
constexpr double Deg=Tau/360.;
constexpr uint32 Soot=0x18171e, Pitch=0x100f17, Char=0x292630, Smoke=0x413c40, Flint=0x58535a,
    Brindle=0x57443f, Fawn=0x946f56, Tawny=0x80634f,
    DarkSlip=0x512e2a, Brick=0xad482e,
    Clay=0xcb6134, Biscuit=0xec9a55, Glaze=0x23222c, Ridge=0x584d55, Pool=0x181623,
    Copper=0x885035, Weather=0x456762, BrassEdge=0xd2944c, Sun=0xffcb79, Coal=0xe53312,
    Heat=0xff8227, Gum=0x702a29, Lip=0x220f18, Tongue=0x9a423e, Ivory=0xe5cf9c;

static double Sn(double X){return FMath::Sin(X);}
static double Cs(double X){return FMath::Cos(X);}
static double Ease(double X,double A,double B){return FMath::SmoothStep(A,B,X);}
static double Arc(double X,double A,double B,double D,double E)
{
    return Ease(X,A,B)*(1.-Ease(X,D,E));
}
static FQuat Tilt(double PitchDeg,double Yaw=0.,double Roll=0.)
{
    return FQuat(V::UpVector,Yaw*Deg)*FQuat(V::RightVector,-PitchDeg*Deg)*FQuat(V::ForwardVector,Roll*Deg);
}
static FTransform Span(V A,V End,double Rest)
{
    const V D=(End-A).GetSafeNormal(1.e-10,V::ForwardVector);
    const V N=V::CrossProduct(D,V::RightVector).GetSafeNormal(1.e-10,V::UpVector);
    return FTransform(FRotationMatrix::MakeFromXZ(D,N).ToQuat(),A,V(V::Dist(A,End)/Rest,1.,1.));
}

// Sections run along the bone. Barrel lets the nose and lips keep a
// squared-off profile while the ribs and legs have a round section.
struct FRing
{
    double X,Z,Width,Height;
    uint32 Dye;
};
static void Skin(FBench& B,const TArray<FRing>& Rings,F Finish=F::Leather,int32 Count=16,
                 double Barrel=0.,double Grain=.05)
{
    B.Grid(Finish,Rings.Num(),Count,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& H=Rings[I];
        const double A=Tau*J/Count,Y=Cs(A),Z=Sn(A);
        const double Flow=Cs(7.*A+.82*I)+.5*Sn(3.*A-.71*I);
        const double W=1.+Grain*.21*Flow;
        return {{H.X,H.Width*Y*(W+Barrel*Z*Z),H.Z+H.Height*Z*(W+Barrel*Y*Y)},H.Dye,
            .97+Grain*Flow+.1*Z};
    });
}

// A lock is a tapered, ridged volume. Its curved guard hairs break up
// large silhouettes. Shorter underfur is painted with the ring colours.
static void Lock(FBench& B,V A,V Tip,V Out,double R,uint32 Root,uint32 End,double ArcHeight=1.1)
{
    const V D=(Tip-A).GetSafeNormal();
    const V T=V::CrossProduct(Out,D).GetSafeNormal(1.e-8,V::RightVector);
    const V N=V::CrossProduct(D,T);
    B.Grid(F::Leather,5,6,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double L[]={0.,.29,.58,.81,1.};
        constexpr double W[]={.56,1.,.76,.42,.013};
        const double A0=Tau*J/6.,U=L[I],Width=R*W[I];
        return {A+(Tip-A)*U+N*(4.*ArcHeight*U*(1.-U)+Width*.61*Cs(A0))+T*(Width*Sn(-A0)),
                I<2?Root:End,J==0?1.19:J==3?.65:.94};
    });
    if(R<2.1)return;
    // Thin groups of guard hairs catch grazing light. Offsets are
    // deterministic even if a different action builds the model first.
    for(int32 K=-1;K<=1;++K)
    {
        const double Spice=Sn(2.41*A.X+3.7*A.Y+1.3*Tip.Z+2.4*K);
        const double Bias=K*.44+.11*Spice;
        B.Grid(F::Leather,4,3,false,[&](int32 I,int32 J)->FPoint
        {
            constexpr double L[]={.19,.52,.77,1.04};
            constexpr double W[]={.28,.53,.35,.009};
            constexpr double Splay[]={.74,1.,.87,.54};
            const double U=L[I]+.051*Spice;
            const double Width=(1.-J)*W[I]*R*.47;
            const double Bow=ArcHeight*4.*U*(1.-U);
            const double Lift=W[I]*R*(1.18-.54*Bias*Bias)+(J==1?.27:.08)*R*.47;
            const V Point=A+(Tip-A)*U+N*(Bow+Lift+U*U*R*.19)+T*(Bias*R*Splay[I]+Width);
            return {Point,I==0?Root:End,J==1?1.38+.34*Spice:.69+.17*Spice};
        });
    }
}

static void Coil(FBench& B,V Centre,V U,V W,double Radius,uint32 Dye,F Finish=F::Metal,int32 N=18)
{
    TArray<V> Path;
    for(int32 I=0;I<=N;++I)
    {
        const double A=Tau*I/N;
        Path.Add(Centre+U*Cs(A)+W*Sn(A));
    }
    B.Rod(Path,Radius,Dye,Finish,6);
}

// The tile follows an irregular lozenge. One beveled rim, a stamped
// channel and a split expose the pale earthenware under the coloured slip.
static void Tile(FBench& B,V At,V Normal,V Headward,double Length,double Width,
                 double Relief,int32 Seed,bool Black=false)
{
    const V N=Normal.GetSafeNormal();
    const V U=V::VectorPlaneProject(Headward,N).GetSafeNormal();
    const V W=V::CrossProduct(N,U);
    const uint32 Body=Black?Glaze:Seed%3?Brick:Clay;
    const uint32 Edge=Black?Ridge:Biscuit;
    const uint32 Cut=Black?Pool:DarkSlip;
    const F Finish=Black?F::Enamel:F::Timber;
    auto ReliefAt=[&](double X,double Y)
    {
        return At+U*(Length*X)+W*(Width*Y)+
            N*(Relief*(1.-.18*X*X-.73*Y*Y-.16*FMath::Abs(Y))-.88*X);
    };
    constexpr int32 K=12;
    B.Grid(Finish,7,K,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double X[]={1.,.88,.44,-.18,-.69,-.92,-1.,-.79,-.58,-.11,.57,.92};
        constexpr double Y[]={0.,.49,.82,1.,.78,.42,0.,-.52,-.89,-1.,-.87,-.5};
        constexpr double R[]={.94,1.,.983,.86,.8,.72,.009};
        constexpr double H[]={-1.4,-.18,0.,.05,-.11,.05,.02};
        const bool Chip=(J+(Seed+31)*7)%K==0;
        const double A=X[J]*R[I]*(Chip?.79:1.),D=Y[J]*R[I]*(Chip?.82:1.);
        const uint32 Pigment=I==0?Soot:I==1||I==4?Cut:I==2||Chip?Edge:Body;
        return {ReliefAt(A,D)+N*(H[I]*Relief),Pigment,.94+.11*Cs(4.*J+Seed)};
    });
    const double S=Seed%2?1.:-1.;
    B.Rod({ReliefAt(-.67,.71*S),ReliefAt(-.38,.44*S),ReliefAt(-.42,.27*S),
           ReliefAt(.03,.04*S),ReliefAt(.19,-.32*S)},.11,Cut,Finish,5,{.21,.18,.13,.11,.03});
    if(Seed%3==0)
        B.Rod({ReliefAt(-.42,.27*S),ReliefAt(-.37,-.12*S),ReliefAt(-.59,-.38*S)},.09,
              Black?Heat:Cut,Black?F::Ember:Finish,5,{.13,.11,.02});
    B.Pin(ReliefAt(.55,.02),.75,BrassEdge,F::Metal,6);
    // A double scroll is pressed into green clay before firing. The
    // carved fields alternate between bare biscuit and copper slip.
    if(Length>8.9||Length<7.)
    {
        for(double Side:{-1.,1.})
        {
            B.Grid(Finish,9,4,false,[&](int32 I,int32 J)->FPoint
            {
                constexpr double X[]={.45,.26,.12,.01,-.22,-.36,-.32,-.22,-.19};
                constexpr double Y[]={.08,.32,.47,.52,.46,.33,.14,.15,.24};
                const double A=I*.58-.38;
                const double Offset=(J-1.5)*.044*(I==0||I==8?.28:1.);
                const double H=J==0||J==3?.018:.16;
                return {ReliefAt(X[I]+Offset*Sn(A),(Y[I]+Offset*Cs(A))*Side)+N*H,
                        J==2?(Black?Copper:Biscuit):J==1?Cut:Body};
            });
        }
    }
}

// The last rib and the loin overlap under the hackles. The rear can
// tuck under the ribs during collection and open out on the push-off.
static void Loin(FBench& B)
{
    Skin(B,{{-57.,4.,.8,1.,Soot},{-55.,3.,9.,12.,Smoke},{-50.,2.,15.,17.,Char},
        {-43.,.4,18.,20.,Smoke},{-36.,.1,18.4,20.2,Char},{-27.,1.4,15.7,17.4,Brindle},
        {-21.,1.6,14.7,16.8,Soot},{-16.,1.,12.,14.,Char},{-11.,1.,.6,.8,Soot}},
        F::Leather,32,.01,.115);
    Tile(B,{-29.,0.,19.4},{-.18,0.,1.},{1.,.06,0.},8.03,6.68,2.9,0,true);
}

static void Trunk(FBench& B)
{
    Skin(B,{{-32.,1.,.8,1.,Soot},{-27.,1.4,13.8,15.5,Smoke},
        {-21.,1.6,14.4,16.7,Soot},{-13.,.5,15.6,18.8,Char},{-6.,-.6,18.4,21.5,Smoke},
        {3.,-1.8,21.7,24.8,Char},{13.,-2.8,23.8,27.6,Soot},{23.,-2.5,24.1,28.5,Char},
        {32.,-2.,21.,27.,Brindle},{39.,-2.,16.7,22.,Fawn},{44.,1.,10.,14.,Brindle},
        {46.,4.,.5,.7,Char}},F::Leather,32,.01,.115);
    // Each arch of the furnace has a recessed central seam with short
    // breaks in the incandescent strip. The front pair run under the scapula.
    for(double S:{-1.,1.})
    {
        for(int32 I=0;I<5;++I)
        {
            const double X=-14.8+8.35*I;
            const double Y=16.2+1.9*I+.84*Sn(.94*I);
            const double H=18.7+2.37*I;
            const V Top(X+3.7,S*(Y-3.6),.66*H);
            const V Wide(X+.3,S*(Y+1.4),-.074*H);
            const V Under(X-3.8,S*(Y-1.24),-.63*H);
            const V Base(X-3.4,S*(Y-6.2),-.91*H);
            const V Mid(X-2.3,S*(Y+.84),-.39*H);
            B.Rod({Top,Wide,Mid,Under,Base},1.,Soot,F::Leather,8,{2.,4.1,3.6,3.12,.52});
            const V Surface(0.,S,0.);
            B.Rod({Top,Wide+Surface*3.16,Mid+Surface*3.,Under+Surface*2.55,Base},
                  1.,Coal,F::Enamel,7,{1.2,1.81,1.36,1.38,.14});
            B.Rod({Wide+Surface*4.43,Mid+Surface*4.17,Under+Surface*3.42,
                  (Under+Base)*.5+Surface*2.},1.,Heat,F::Ember,6,{.28,.66,.42,.05});
            Tile(B,V(X+1.,S*(Y+2.8),H*.29),{-.27,S,.38},{.48,0.,1.},
                11.4+I,5.57,2.61,I+(S>0.?9:2),I==0||I==3);
            Tile(B,V(X+1.8,S*(Y*.57),H*.84),{-.12,.59*S,.98},{.34,-S,.6},
                10.6,5.3,2.54,I+(S>0.?4:11),I!=2);
        }
        for(int32 I=0;I<8;++I)
        {
            const double X=-18.+6.6*I;
            Lock(B,{X,9.*S,-13.-1.43*I},{X-11.71,8.1*S,-22.3-I*1.66+2.*Cs(I)},
                 {.09,S,-.88},4.2,Brindle,I%3?Smoke:Fawn);
        }
        for(int32 I=0;I<8;++I)
        {
            const double X=-20.4+7.11*I;
            const double Z=16.4+1.17*I;
            Lock(B,{X,2.9*S,Z-3.2},{X-15.31,6.24*S,Z+6.2+2.*Sn(3.8*I)},
                 {0.,.44*S,1.},4.24,Char,I%3?Soot:Flint,2.);
        }
    }
    // Glazed pot sherds rising through the singed dorsal fur.
    for(int32 I=1;I<8;++I)
    {
        const double X=-29.+8.6*I;
        const double Z=19.4+1.*I;
        Tile(B,{X,.67*Sn(I*5.),Z},{-.18,0.,1.},{1.,.06*Sn(I),0.},
             8.03,6.68,2.9,I,true);
    }
}

static void Mane(FBench& B)
{
    Skin(B,{{-9.,0.,13.,16.,Soot},{0.,0.,22.,24.7,Smoke},{8.,.57,21.8,23.4,Char},
        {17.,.64,19.8,21.1,Smoke},{25.,0.,17.1,18.92,Soot},{33.,0.,14.,15.,Brindle},
        {39.,0.,6.,7.,Pitch}},F::Leather,24,.08,.16);
    for(int32 I=0;I<22;++I)
    {
        const double A=I*Tau/22.;
        const V N(0.,Cs(A),Sn(A));
        const double Lift=FMath::Max(.0,Sn(A));
        const uint32 Ends=Sn(A)<-.56?Fawn:I%3?Soot:Flint;
        Lock(B,V(8.,0.,0.)+N*17.1,V(-12.-5.*Sn(4.3*I),0.,0.)+N*(27.6+4.*Lift),
             N,5.61,Smoke,Ends,2.9);
        Lock(B,V(31.,0.,0.)+N*12.,V(16.-2.*Sn(3.3*I),0.,0.)+N*22.,
             N,4.52,Brindle,Ends,1.9);
    }
}

// Hammered bronze is rigid. Only the neck beneath the collar may stretch.
static void Collar(FBench& B)
{
    Skin(B,{{7.4,0.,20.4,21.4,Pitch},{7.7,0.,23.4,24.9,Copper},
        {8.7,0.,23.57,25.2,Sun},{9.4,0.,22.78,24.45,BrassEdge},
        {10.1,0.,22.74,24.37,Weather},{11.,0.,22.57,24.,Copper},
        {16.8,0.,21.4,22.8,Copper},{17.3,0.,21.64,23.1,Weather},
        {18.2,0.,22.,23.6,BrassEdge},{19.,0.,22.1,23.45,Sun},
        {19.5,0.,21.53,22.84,Copper},{19.8,0.,19.3,20.4,Pitch}},F::Metal,40,0.,.012);
    for(int32 I=0;I<20;++I)
    {
        const double A=Tau*I/20.;
        auto Point=[&](double X,double T){return V(X,(24.74-.193*X)*Cs(T),(26.38-.207*X)*Sn(T));};
        B.Rod({Point(11.,A-.132),Point(16.4,A),Point(11.,A+.132)},.43,BrassEdge,F::Metal,5);
        B.Pin(Point(11.74,A),.82,I%4?Sun:Weather,F::Metal,6);
    }
    Coil(B,{14.,0.,-29.},{0.,7.51,0.},{0.,0.,7.93},1.04,BrassEdge,F::Metal,24);
    B.Stud({14.,0.,-23.1},{2.53,3.,3.4},BrassEdge,F::Metal,8);
    Tile(B,{15.,0.,-30.7},{1.,0.,-.08},{0.,0.,1.},5.7,4.64,1.84,3);
}

// The canine catches the lower jaw between the outer incisors and
// carnassials. Wide roots disappear into the dark gum as the bite shuts.
static void Tooth(FBench& B,V Root,V Tip,double R)
{
    const V D=Tip-Root;
    const V Curve(.16*FMath::Abs(D.Z),0.,0.);
    B.Rod({Root-D*.06,Root+D*.29+Curve*.79,Root+D*.61+Curve*.96,Root+D*.84+Curve*.57,Tip},
          R,Ivory,F::Timber,9,{R*.78,R,R*.71,R*.38,.06});
}

static V Orbit(double S){return {14.45,11.58*S,7.72};}
static void Eye(FBench& B,double S)
{
    const V At=Orbit(S);
    const V N=V(.79,.69*S,.16).GetSafeNormal();
    const V T=V::CrossProduct(V::UpVector,N).GetSafeNormal();
    const V Up=V::CrossProduct(N,T);
    // The outer rim is asymmetrical. The circular pupil has its own
    // normal, lit ring and pinprick of reflected fire in the upper left.
    B.Grid(F::Enamel,11,24,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Width[]={5.6,5.1,4.42,4.12,3.3,2.27,2.03,1.62,.94,.78,.028};
        constexpr double Height[]={3.28,3.06,2.65,2.44,2.28,2.09,1.92,1.61,1.05,.91,.024};
        constexpr double D[]={-.31,1.1,1.83,1.81,1.98,2.2,2.44,2.63,2.87,2.94,3.04};
        constexpr uint32 Dye[]={Smoke,Soot,Pitch,Lip,Gum,DarkSlip,Coal,Heat,Sun,Pitch,Pitch};
        const double A=Tau*J/24.,U=Cs(A),W=Sn(A),Angle=.32*S*(I<4?1.:(9.-I)*.154);
        return {At+N*D[I]+T*(Width[I]*U*.94-.059*S*I)+Up*(Height[I]*W*.91+Width[I]*U*Angle),Dye[I]};
    });
    for(int32 I=0;I<9;++I)
    {
        const double A=.63+.59*I;
        B.Rod({At+N*2.62+T*(1.53*Cs(A)-.39*S)+Up*(1.54*Sn(A)),
               At+N*2.87+T*(1.03*Cs(A)-.39*S)+Up*(1.01*Sn(A))},
              .115,Heat,F::Ember,5);
    }
    B.Pin(At+N*2.91-T*.92+Up*.73,.31,Sun,F::Ember,6);
    B.Rod({{9.8,15.4*S,6.71},{12.,15.2*S,5.76},{15.2,13.1*S,4.95},
        {18.2,9.9*S,5.57},{20.,7.1*S,6.12}},.91,Brindle,F::Leather,8,{.23,1.,1.16,.93,.16});
    // Soot-black projecting brow, with a thin line of lighter guard fur.
    B.Rod({{18.2,6.7*S,8.12},{17.72,9.11*S,9.51},{14.11,12.71*S,11.37},
           {10.81,14.2*S,11.83},{7.1,15.1*S,11.41},{4.1,15.2*S,10.21}},
           2.,Soot,F::Leather,10,{.52,1.78,2.38,2.44,2.31,.14});
    Lock(B,{16.88,8.36*S,9.62},{6.74,16.27*S,12.1},{.64,S,.87},2.94,Char,Brindle,1.47);
    Lock(B,{14.33,7.73*S,11.82},{3.71,15.27*S,12.83},{.44,S,.97},3.34,Smoke,Char,1.44);
    B.Rod({{17.31,6.41*S,9.3},{16.45,10.11*S,11.68},{13.81,13.41*S,13.21},{8.1,14.41*S,13.8}},
           1.,Tawny,F::Leather,7,{.21,1.14,1.27,.14});
}

static void Lid(FBench& B,double S)
{
    const V N=V(.79,.69*S,.16).GetSafeNormal();
    const V T=V::CrossProduct(V::UpVector,N).GetSafeNormal();
    const V Up=V::CrossProduct(N,T);
    B.Grid(F::Leather,8,15,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=(J-7.)/7.,W=1.-I/3.5;
        const double H=FMath::Sqrt(FMath::Max(.0,1.-.91*U*U));
        return {T*(U*5.01)+Up*(W*H*3.31+S*1.34*U)+N*(3.61-2.1*U*U-1.36*W*W),
                I==7?Pitch:I<4?Char:Soot};
    });
}

static void Ear(FBench& B,double S)
{
    // The left ear has a notch. The cupped inner surface turns slightly
    // forward while the tip and the fringes point back.
    B.Grid(F::Leather,8,18,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Z[]={-4.,.2,4.9,8.1,10.7,13.6,16.1,17.7};
        constexpr double W[]={4.1,7.1,7.4,6.3,5.,3.6,1.68,.08};
        constexpr double X[]={.74,.81,.24,-.13,-.71,-1.43,-2.54,-3.7};
        const double A=Tau*J/18.,U=Sn(A),Q=Cs(A);
        const double Nick=S<0.&&I==4&&U<-.52?2.51:0.;
        const double Y=U*(W[I]-Nick);
        const double Depth=Q<0.?.56:.37-.72*Q*Q+.39*U*U;
        const uint32 Tint=I==7||Q<-.16?Char:Q<.37?Flint:Q<.65?Soot:I<3?Pitch:DarkSlip;
        return {{X[I]+W[I]*Depth*Q-.21*S*Y,Y+Z[I]*S*.29,Z[I]},Tint};
    });
    for(int32 I=-2;I<=2;++I)
    {
        const double Y=2.2*I;
        Lock(B,{.71,Y,-1.23},{-.21,Y*1.1+S*2.,6.4+.91*Cs(2.87*I)},
             {1.,.3*S,0.},1.58,Char,I%2?Brindle:Smoke,.61);
    }
    if(S>0.)
        Coil(B,{-.41,8.84,5.1},{1.8,.88,0.},{0.,0.,2.48},.44,BrassEdge);
}

static void Nose(FBench& B)
{
    Skin(B,{{31.6,3.2,3.74,2.8,Soot},{34.6,3.28,6.43,4.2,Char},
         {37.,3.24,6.34,4.26,Char},{38.34,3.04,5.62,3.84,Soot},
         {38.95,2.41,3.67,2.54,Char},{39.04,2.3,.13,.21,Soot}},F::Enamel,20,.16,.09);
    B.Rod({{37.45,0.,5.61},{38.93,0.,3.16},{39.11,0.,1.57},{38.,0.,-.77},
        {35.84,0.,-3.31}},.29,Pitch,F::Leather,5);
    for(double S:{-1.,1.})
    {
        const V At(38.29,3.69*S,3.18);
        const V N=V(.95,.37*S,.19).GetSafeNormal();
        const V U=V::CrossProduct(V::UpVector,N).GetSafeNormal();
        const V W=V::CrossProduct(N,U);
        B.Grid(F::Leather,6,16,true,[&](int32 I,int32 J)->FPoint
        {
            constexpr double L[]={1.09,.55,.36,.19,.006,.003};
            constexpr double H[]={.99,1.,1.,.77,.51,.02};
            const double A=Tau*J/16.,X=Cs(A),Y=Sn(A);
            const double Width=2.47*H[I];
            const double Lift=1.39-.95*L[I]-.138*I;
            return {At+N*Lift+U*(Width*X)+W*(Width*(.58*Y+.22*S*X)),I<2?Smoke:I==2?Soot:0x05050a};
        });
        B.Rod({{36.,6.14*S,2.61},{37.56,5.45*S,2.41},{38.52,4.11*S,1.97}},.36,Pitch,F::Leather,5);
    }
}

static void Head(FBench& B)
{
    Skin(B,{{-17.,2.,2.1,3.,Soot},{-14.,2.3,12.4,13.2,Brindle},{-9.,2.,16.1,15.91,Smoke},
        {-1.,2.7,18.,17.1,Char},{5.,3.1,17.6,16.7,Brindle},{10.,3.9,15.9,14.9,Smoke},
        {14.1,4.1,13.4,12.1,Char},{17.7,2.62,10.13,9.47,Soot},{20.5,1.5,9.3,7.91,Smoke},
        {24.8,1.36,10.1,7.32,Brindle},{29.,1.24,10.81,7.13,Smoke},
        {33.71,.84,9.5,6.9,Char},{36.6,.7,5.9,4.96,Char},{37.15,.6,.24,.31,Pitch}},
        F::Leather,30,.087,.086);
    // A broken black tile above the stop carries the potter's seal.
    Tile(B,{2.71,0.,18.51},{.081,.03,1.},{1.,0.,-.14},9.36,7.74,2.37,4,true);
    Tile(B,{14.71,0.,14.77},{.78,0.,.69},{1.,0.,-.78},5.47,5.43,1.74,7);
    B.Rod({{17.72,-1.51,12.12},{18.04,.21,11.48},{18.81,.43,10.63},{19.6,2.14,9.21}},
          .25,Heat,F::Ember,6,{.08,.33,.19,.03});
    for(int32 I=0;I<3;++I)
    {
        const double X=19.8+2.21*I,Z=9.19-.51*I;
        B.Rod({{X-1.91,-9.,4.61},{X-.47,-6.1,Z-1.43},{X,0.,Z},{X-.47,6.1,Z-1.43},
            {X-1.91,9.,4.61}},1.,I==0?Char:Smoke,F::Leather,7,{.31,1.1,1.21,1.11,.23});
    }
    Skin(B,{{5.,-6.23,6.72,2.42,Lip},{11.,-5.7,12.,3.1,Pitch},{19.,-5.89,9.14,1.9,Gum},
        {27.,-5.11,10.72,2.37,Gum},{32.,-4.94,9.17,2.63,Lip},{35.19,-5.74,5.1,1.73,Lip},
        {35.81,-5.24,.16,.12,Lip}},F::Leather,20,.12);
    for(double S:{-1.,1.})
    {
        B.Stud({4.,11.44*S,-2.4},{11.86,7.43,11.72},Smoke,F::Leather,14);
        for(int32 I=0;I<8;++I)
        {
            const double Z=10.51-2.64*I;
            const V A(5.14+.68*I,14.5*S,Z+1.38*Sn(4.4*I));
            const V N(.23,S,.016*Z);
            Lock(B,A,{-13.8-3.91*Sn(I*2.71),S*(19.51+5.9*Cs((I-4)*.46)),Z-6.74-1.16*I},
                 N,4.2,Char,I==1?Fawn:I%3?Soot:Smoke,1.7);
            Lock(B,A+V(4.2,-1.58*S,.42),{-6.94-3.1*Sn(4.*I),S*(19.21+3.71*Cs((I-3)*.52)),Z-5.1},
                 N,3.61,I<2?Brindle:Smoke,I%3?Char:Brindle,1.94);
        }
        B.Rod({{9.,16.*S,3.2},{13.13,14.12*S,2.38},{16.2,11.38*S,.71},{21.,9.61*S,.13},
               {23.8,9.7*S,-1.68}},2.,Brindle,F::Leather,9,{.23,1.43,1.24,1.33,.24});
        Eye(B,S);
        // Flews turn into the snarl over the upper fangs. The cheek
        // whiskers grow out of individual, staggered dark follicles.
        B.Grid(F::Leather,10,16,true,[&](int32 I,int32 J)->FPoint
        {
            constexpr double X[]={15.,18.,20.1,23.,26.1,29.1,32.,34.4,35.6,36.3};
            constexpr double Y[]={9.1,9.41,9.51,9.14,9.41,9.39,8.54,7.24,5.83,4.74};
            constexpr double Z[]={1.01,.23,-.23,-.41,-.14,.22,-.51,-1.12,-1.07,-1.04};
            constexpr double W[]={1.44,2.84,2.92,3.41,3.68,3.53,3.78,3.91,3.47,.41};
            constexpr double H[]={2.41,3.61,4.41,5.02,5.27,5.01,5.41,5.77,4.92,1.01};
            const double A=Tau*J/16.,U=Cs(A),D=Sn(A);
            const uint32 Pigment=D<-.61?Soot:D>.37?Char:I<6?Brindle:Smoke;
            return {{X[I],S*Y[I]+W[I]*U,Z[I]+H[I]*D},Pigment,.96+.17*Sn(3.*I+1.71*J)};
        });
        B.Rod({{10.1,14.41*S,-6.62},{15.4,11.92*S,-7.51},{21.63,10.58*S,-6.41},
            {26.91,10.61*S,-4.31},{30.38,10.91*S,-4.84},{33.84,8.92*S,-5.71},
            {36.41,4.38*S,-6.41},{36.92,0.,-5.51}},1.,Lip,F::Leather,8,
            {1.22,2.06,1.32,1.37,1.54,1.28,1.4,.73});
        for(int32 I=0;I<6;++I)
        {
            const double X=25.4+2.74*(I%3)+1.12*(I/3),Z=I<3?1.11:-1.23;
            const V At(X,(12.84-.041*FMath::Square(X-27.42))*S,Z);
            B.Pin(At,.34,Pitch,F::Leather,5);
            B.Rod({At,At+V(-1.9,1.1*S,.14),At+V(-5.37-I*.51,(2.71+I*.42)*S,.8+1.31*Sn(I))},
                  .08,Smoke,F::Leather,4,{.11,.074,.018});
        }
        Tooth(B,{31.41,9.21*S,-4.72},{28.84,9.14*S,-15.31},1.81);
        for(int32 I=0;I<5;++I)
        {
            const double X=14.71+2.72*I,Y=S*(10.14-.27*I);
            Tooth(B,{X,Y,-5.87},{X-1.1,Y,-10.96+1.42*Sn(.76*I)},1.29);
        }
        for(int32 I=0;I<3;++I)
        {
            const double Y=S*(1.12+2.25*I),X=35.4-.041*Y*Y;
            Tooth(B,{X,Y,-6.21},{X-.71,Y,-9.31-.11*I},1.08);
        }
    }
    Nose(B);
}

static void Jaw(FBench& B)
{
    Skin(B,{{-9.,-1.,2.,2.,Smoke},{-5.,-1.71,10.,6.81,Char},
          {2.,-2.87,13.5,8.81,Brindle},{9.,-4.31,11.,7.61,Char},
          {15.,-5.91,8.81,5.88,Fawn},{24.,-6.43,8.74,5.63,Brindle},
          {29.,-6.71,7.61,4.71,Char},{32.,-6.87,4.3,3.77,Char},
          {32.6,-6.93,.11,.23,Pitch}},F::Leather,20,.12);
    Skin(B,{{-1.,1.31,6.,2.26,Lip},{7.,.38,10.,3.37,Pitch},{14.,-.21,8.91,2.88,Gum},
          {22.,-.82,8.67,2.64,Gum},{29.,-1.51,7.2,2.04,Lip},
          {31.54,-3.21,3.1,1.1,Gum}},F::Leather,18,.07);
    for(double S:{-1.,1.})
    {
        B.Rod({{2.,12.02*S,-2.3},{11.,10.3*S,-2.14},{18.,8.59*S,-2.31},
               {24.,8.71*S,-2.81},{29.,7.54*S,-3.74},{31.67,4.46*S,-4.01},{32.3,0.,-4.48}},
              1.11,Lip,F::Leather,7);
        Tooth(B,{28.41,6.77*S,-3.1},{27.61,6.49*S,4.3},1.41);
        for(int32 I=0;I<5;++I)
        {
            const double X=9.41+3.2*I,Y=S*(8.17-.14*I);
            Tooth(B,{X,Y,-1.7},{X-.83,Y,3.24+.82*Sn(2.1*I)},1.07);
        }
        for(int32 I=0;I<3;++I)
        {
            const double Y=S*(1.06+2.04*I),X=30.47-.041*Y*Y;
            Tooth(B,{X,Y,-2.71},{X-.41,Y,.82+.48*I},.91);
        }
        B.Rod({{1.41,3.21*S,3.31},{8.31,6.1*S,2.86},{13.1,6.53*S,1.96}},
              .84,Heat,F::Ember,7,{.36,1.12,.16});
    }
}

static void Palate(FBench& B)
{
    Skin(B,{{-1.,0.,3.2,2.1,Lip},{6.,.64,6.1,3.6,Gum},{12.,.18,6.34,2.87,Tongue},
        {18.,-.39,5.43,2.17,Tongue},{23.,-.62,4.44,1.32,Tongue},
        {26.,-.33,2.91,1.1,Tongue},{26.54,-.21,.14,.11,Gum}},F::Enamel,14);
    B.Rod({{7.,0.,4.11},{12.,0.,3.11},{18.,0.,1.81},{24.,0.,.71}},.3,Gum,F::Enamel,5);
}

// The red heat in the back of the throat grows toward the mouth
// before a cast. The projectile itself belongs to the combat system.
static void Furnace(FBench& B)
{
    Skin(B,{{-2.,0.,2.9,1.9,DarkSlip},{2.,0.,5.7,3.1,Coal},{5.,.12,5.62,3.21,Heat},
        {7.,.3,3.71,2.16,Heat},{11.,.32,1.71,1.38,Heat},{17.,0.,.08,.12,Coal}},
        F::Ember,12);
    for(int32 I=0;I<8;++I)
    {
        const double A=Tau*I/8.;
        const V N(0.,Cs(A),Sn(A));
        const V T=V::CrossProduct(V::ForwardVector,N);
        B.Rod({N*1.45,V(3.,0.,0.)+N*3.1,V(7.,0.,0.)+N*3.7+T*1.2,
               V(11.,0.,0.)+N*2.44+T*.36,V(15.6+3.11*Sn(2.3*I),0.,0.)+N*2.9},
               1.,I%2?Heat:Coal,I%2?F::Ember:F::Enamel,7,{.4,1.24,1.1,.73,.04});
    }
}

// Local X runs down each leg. Local Z faces the toes on a standing dog.
// The heavy shoulders carry the last glazed tile over a broad scapula.
static void Upper(FBench& B,double S,bool Fore)
{
    if(Fore)
    {
        Skin(B,{{-20.,-2.3,1.3,1.7,Soot},{-15.,-2.1,8.36,11.28,Char},
            {-8.,-.91,11.8,15.74,Smoke},{0.,.1,12.8,16.21,Char},
            {9.,1.2,12.3,15.36,Brindle},{18.,2.2,10.81,12.82,Soot},
            {25.,1.7,9.54,10.32,Char},{31.,.18,8.1,8.64,Smoke},{36.,-.43,6.3,6.44,Brindle},
            {41.,.1,.39,.51,Char}},F::Leather,18,0.,.1);
        for(int32 I=0;I<6;++I)
        {
            const double A=(I-2.5)*.51;
            const V N(0.,S*Cs(A),Sn(A));
            Lock(B,V(9.,0.,0.)+N*8.7,V(30.+5.*Cs(3.73*I),0.,-3.)+N*11.,N,
                4.4,I%3?Smoke:Brindle,I%2?Soot:Char,2.8);
        }
        Tile(B,{8.7,12.01*S,2.71},{.09,S,.15},{1.,0.,-.06},12.41,11.17,3.8,3);
        Tile(B,{-7.4,11.74*S,1.11},{-.34,S,.13},{1.,0.,-.41},9.74,10.82,4.7,4,true);
        Tile(B,{2.,5.52*S,13.08},{.08,.51*S,1.},{1.,0.,.11},11.61,7.73,3.3,9,true);
        B.Rod({{-6.,7.2*S,13.21},{3.91,8.84*S,13.41},{13.8,8.04*S,11.88},{23.8,7.42*S,7.42}},
              1.,BrassEdge,F::Metal,6,{.11,.63,.69,.13});
    }
    else
    {
        Skin(B,{{-17.,.4,.43,.47,Soot},{-13.,.1,7.03,9.9,Smoke},
            {-7.,-.1,11.2,14.3,Char},{0.,-.2,12.4,16.1,Smoke},
            {8.,-1.1,12.9,17.7,Brindle},{15.,-1.61,12.36,17.12,Smoke},
            {23.,-2.1,11.1,14.51,Char},{29.,-.6,9.64,11.82,Brindle},
            {35.,.2,7.8,8.67,Fawn},{40.,-.1,5.,5.1,Char},
            {42.,-.6,.63,.71,Soot}},F::Leather,18,0.,.14);
        for(int32 I=0;I<9;++I)
        {
            const double A=1.1-I*.36;
            const V N(0.,S*Cs(A),Sn(A));
            Lock(B,V(-1.,0.,0.)+N*8.6,V(23.+3.41*Cs(2.37*I),0.,-5.)+N*13.7,N,
                4.7,Char,I%3?Smoke:Fawn,2.61);
        }
        Tile(B,{.71,S*12.1,1.4},{-.17,S,.06},{.86,0.,.52},10.1,8.3,2.83,8,true);
    }
}

static void Lower(FBench& B,bool Fore)
{
    if(Fore)
    {
        Skin(B,{{-7.2,-.81,1.,1.,Pitch},{-4.,-.37,6.4,7.81,Brindle},
            {2.,0.,7.91,8.51,Smoke},{9.,.6,7.03,8.17,Char},{17.,.97,5.8,6.73,Brindle},
            {24.,1.21,4.84,5.57,Fawn},{29.,.53,5.,5.4,Brindle},{33.,0.,5.41,5.6,Char},
            {36.,-.31,4.4,4.5,Smoke},{38.,0.,.66,.81,Soot}},F::Leather,14);
        Skin(B,{{14.4,.73,5.6,6.3,Pitch},{14.71,.71,7.23,8.24,BrassEdge},
            {15.73,.64,7.11,8.1,Sun},{16.,.72,7.14,8.01,Copper},{17.,.74,6.88,7.91,Weather},
            {24.9,.83,6.23,7.13,Copper},{25.1,.76,6.41,7.41,BrassEdge},
            {26.13,.79,6.38,7.31,Sun},{26.52,.81,4.91,5.21,Copper}},F::Metal,16);
        Tile(B,{20.,0.,7.3},{.12,0.,1.},{1.,0.,-.11},8.21,5.31,1.53,5,true);
        for(double S:{-1.,1.})
            for(int32 I=0;I<3;++I)
                B.Pin({20.,S*6.61*Cs((I-1)*.66),.8+7.43*Sn((I-1)*.66)},.83,BrassEdge,F::Metal,6);
    }
    else
    {
        Skin(B,{{-6.,.3,.76,.73,Char},{-3.,-.61,5.87,6.3,Fawn},
            {2.,-1.1,8.32,9.23,Brindle},{9.,-2.1,8.81,10.21,Smoke},
            {17.,-1.4,7.63,8.83,Brindle},{25.,-.3,5.28,6.59,Char},
            {31.,.72,4.56,5.01,Fawn},{36.,.23,5.17,5.34,Brindle},
            {41.,-.1,4.,4.,Smoke},{44.,0.,.38,.41,Pitch}},F::Leather,14);
        B.Rod({{7.,0.,-8.7},{16.,0.,-9.81},{25.,0.,-6.73},{33.,0.,-5.11},
               {38.,0.,-4.34},{40.,0.,-3.2}},1.,Char,F::Leather,8,{3.,2.4,1.41,1.23,1.62,1.33});
        for(int32 I=0;I<8;++I)
        {
            const double A=I*.64-3.81;
            const V N(0.,Cs(A),Sn(A));
            Lock(B,V(2.,0.,-1.61)+N*6.7,V(18.7+3.14*Cs(3.51*I),0.,-2.91)+N*7.67,
                 N,2.8,Smoke,I%3?Char:Brindle,1.31);
        }
    }
}

static void Pastern(FBench& B,bool Fore,double S)
{
    if(Fore)
    {
        Skin(B,{{-5.,0.,.62,.71,Char},{-3.,0.,4.97,5.11,Smoke},{1.,-.6,5.31,5.62,Char},
            {5.,-.43,4.82,5.3,Brindle},{10.,-.31,5.45,6.24,Smoke},
            {14.,0.,6.41,6.23,Char},{17.,0.,2.06,2.31,Soot}},F::Leather,14);
        B.Rod({{3.,-3.81*S,-1.4},{5.,-5.33*S,-1.9},{7.,-6.11*S,-2.43},
            {9.,-6.17*S,-3.1}},1.,Pitch,F::Enamel,7,{1.52,1.47,1.,.08});
        B.Stud({.5,0.,-5.44},{3.3,3.2,2.08},Soot,F::Leather,8);
    }
    else
        Skin(B,{{-5.,-.9,1.43,1.88,Soot},{-2.,-.74,4.58,5.47,Brindle},
            {3.,-.21,4.37,4.8,Smoke},{11.,-.21,4.21,4.36,Char},
            {18.,.36,4.8,4.91,Brindle},{24.,0.,5.61,5.74,Char},
            {28.,.21,1.23,1.52,Soot}},F::Leather,13);
}

static void Paw(FBench& B)
{
    B.Stud({.46,0.,-.1},{7.11,7.76,6.44},Char,F::Leather,13);
    B.Stud({.91,0.,-4.83},{6.31,6.53,2.11},Pitch,F::Leather,12);
    for(int32 I=0;I<4;++I)
    {
        const double Y=(I-1.5)*4.52;
        const double X=8.03-.064*Y*Y;
        B.Stud({X,Y,-1.73},{5.88,3.47,4.95},I==1?Brindle:Smoke,F::Leather,10);
        B.Stud({X+.47,Y,-5.27},{4.01,2.77,1.74},Soot,F::Leather,8);
        Lock(B,{X-6.54,Y*.62,2.81},{X+4.61,Y*1.1,.76},{.1,0.,1.},2.76,Char,Brindle,.84);
        B.Rod({{X+2.34,Y,-2.33},{X+4.26,Y*1.04,-2.07},{X+6.27,Y*1.08,-2.93},
            {X+7.44,Y*1.1,-4.61},{X+7.96,Y*1.11,-6.33}},
            1.,Pitch,F::Enamel,8,{1.51,1.47,1.19,.81,.07});
    }
}

static void Brush(FBench& B,int32 I)
{
    const double R=7.91+1.1*Sn(I*1.14)-.61*I;
    const bool End=I==6;
    Skin(B,{{-3.,0.,R*.69,R*.71,Char},{.2,0.,R,R,Brindle},
        {6.,0.,R*.97,R*.96,Smoke},{10.,0.,R*.91,R*.9,Char},
        {13.,0.,R*.62,R*.71,Soot}},F::Leather,12);
    for(int32 J=0;J<10;++J)
    {
        const double A=Tau*J/10.+.37*I;
        const V N(0.,Cs(A),Sn(A));
        const V Tip=V((End?21.4:16.47)+2.8*Sn(I+2.43*J),0.,0.)+N*(End?1.18:R*1.21);
        Lock(B,V(.7,0.,0.)+N*(R*.64),Tip,N,R*.47,Sn(A)<-.41?Brindle:Smoke,
            End?Soot:J%3?Char:Brindle,1.88);
    }
}

// Timing is tied to the action's real contact frame. A heavy bite loads
// the haunches, lifts all four feet, closes on the target and rolls the
// wrists forward to take the landing. The faster nip leads with the head.
struct FMotion
{
    double Time,Down,Live,Step,Breath,Look,Guard,Hurt,Evade,Walk;
    double Heavy,Bite,Fire,Load,Reach,Room,Lift,Land,Blow,Air,Show,Open,Flinch;
    double Sink,Roll,Rest,Shift,Stride,Spring,Drive,Gather;
    FTransform Body,Pelvis,HeadPose;
    const V ToothPoint=V(28.84,0.,-15.31);

    explicit FMotion(const FCritterPose& P)
    {
        Time=P.Time;
        Down=FMath::Clamp(P.Down,0.,1.);
        Live=1.-Down;
        Step=P.Stride;
        Breath=Sn(2.78*Time+.38*Sn(Time*1.11))*Live;
        Look=Sn(.98*Time+.51*Sn(Time*2.04))*Live;
        Heavy=P.SwingKind()=="heavy"?Live:0.;
        Bite=P.SwingKind()=="light"||P.Action=="bash"?Live:Heavy;
        Heavy*=P.StrokeWeight();Bite*=P.StrokeWeight();
        Fire=P.Action=="cast"?Live:0.;
        const double Before=P.Before,After=P.After,Beat=Before+After;
        const double Stop=P.Stop.Weight();
        // Shorten the whole bound as a shield comes up. Moving the head
        // alone would leave both shoulders travelling through the guard.
        const double Gap=FMath::Lerp(FMath::Clamp(P.Gap>1.?P.Gap:168.,117.,168.),
            FMath::Clamp(P.Stop.At.X+16.,90.,168.),Stop);
        Room=(Gap-117.)/51.;
        Guard=P.Guard*Live;
        Hurt=FMath::Max(P.Hit,P.Action=="stagger"?1.-Ease(P.Progress,.09,.92):0.)*Live;
        if(P.Returning())Hurt*=Ease(P.Stop.Age,.024,.159);
        if(!P.Leaving.IsNone())Hurt*=1.-P.Carry;
        Flinch=(P.Action=="stagger"?Arc(P.Progress,.13,.4,.43,.93):0.)*Live;
        Evade=(P.Action=="dodge"?Arc(P.Progress,0.,.32,.53,1.):0.)*Live;
        // The hindquarters start to open as the Vault lunge begins
        // moving the root at 48% of the warning. Keep the jaw on its own
        // contact clock, including short bounds into a raised shield.
        Load=(Bite+Fire)*Arc(Before,.0,.35,.43,.73);
        Drive=Bite*Arc(Before,.38,.595,.62,.97);
        Gather=Bite*Arc(After,.32,.57,.59,.97);
        Reach=Bite*Ease(Before,.39,1.)*(1.-Ease(After,.067,.79));
        Show=(Bite+Fire)*Arc(Beat,.0,.52,1.26,1.91);
        Blow=Fire*Arc(Beat,.42,.98,1.34,1.91);
        Spring=Heavy+(Bite-Heavy)*FMath::Max(.24,.27+.54*Room);
        Air=Spring*Arc(Beat,.465,.786,.789,1.26);
        Lift=Air+.76*Evade;
        Land=Bite*Arc(After,.08,.33,.41,.73);
        const double Ground=(1.-Show)*(1.-.85*Evade)*Live;
        Walk=P.Move*Ground;
        Stride=Ease(P.Move,0.,.34)*Ground;
        Open=Bite*Arc(Before,.14,.68,.79,1.);
        // Each diagonal takes weight just after touching down. The
        // shoulders meet the floor before the rump on the way back in.
        const double Pace=-Walk*Cs(2.*Step-1.63);
        // The wrists buckle first, then the shoulder meets the paving.
        // P.Down itself eases over the first 87% of the 1.54 s action.
        Sink=.45*Ease(Down,.04,.443)+.55*Ease(Down,.49,.797);
        Roll=Ease(Down,.31,.85);
        Rest=Arc(Down,.31,.443,.446,.56);
        Shift=(12.1+40.8*Room)*Reach-14.7*Load-6.6*Hurt-4.3*Guard-5.4*Evade-
              4.2*Gather+2.8*Drive;
        const double Nod=-5.3*Load-6.1*Guard+7.3*Reach+2.6*Lift+4.8*Drive-8.8*Land+1.67*Pace+
                         4.2*Hurt-5.7*Flinch+4.1*Blow-2.13*Sink-7.61*Rest;
        const double Yaw=1.52*Look+4.2*Walk*Sn(Step)-8.4*Load+6.3*Land-2.7*Gather-5.6*Hurt+6.6*Roll;
        const double Rock=2.63*Walk*Cs(Step)+5.16*Hurt+4.3*Guard+8.8*Load-4.1*Land
                          -15.4*Evade-46.*Roll;
        const double Heave=78.+.94*Breath+3.11*Pace-14.2*Load+6.4*Reach+14.1*Lift-
            10.3*Land+3.7*Gather-6.1*Guard-4.7*Hurt-4.31*Flinch-1.9*Blow-45.3*Sink-2.1*Rest+1.44*Arc(Down,.81,.89,.9,1.);
        Body=FTransform(Tilt(Nod,Yaw,Rock),
            V(Shift+3.33*Blow-6.4*Sink,2.08*Walk*Cs(Step)+10.6*Evade-4.2*Hurt-6.4*Roll,Heave)+P.Reaction.Shift(3.1));

        const V Pivot(-21.,0.,1.6);
        const FQuat Fold=Tilt(9.6*Load-9.8*Drive+9.4*Reach-7.8*Land+4.2*Gather-3.1*Pace,
            -6.2*Walk*Sn(Step-.39)+7.6*Load-5.8*Land,4.1*Walk*Cs(Step-.35)-6.4*Load+5.3*Land);
        Pelvis=FTransform(Fold,Pivot-Fold.RotateVector(Pivot))*Body;

        // Solve for the upper canine instead of guessing a head offset.
        // A short jaw closure on contact leaves time to see the wind-up.
        const double PitchDeg=-3.9+2.14*Breath+1.64*Pace-4.2*Guard+13.51*Load+
              16.2*Reach+6.6*Open-11.4*Land+17.2*Blow+13.1*Hurt-14.1*Flinch-1.61*Sink-9.17*Rest;
        const double Turn=5.84*Look+3.16*Walk*Sn(Step-.61)+17.71*Load-14.9*Land-17.6*Hurt+
              9.4*Flinch-9.16*Evade+23.1*Roll;
        const double Twist=3.66*Sn(Time*1.61)*Live-8.92*Load+(9.3-15.91*Heavy)*Reach+14.41*Land+
              11.3*Hurt-10.4*Evade-62.*Roll;
        const FQuat Q=Tilt(PitchDeg,Turn,Twist);
        const V Mark(Gap-16.,FMath::Clamp(P.Stop.At.Y,-20.,20.)*Stop,
            FMath::Lerp(112.+10.*Heavy,FMath::Clamp(P.Stop.At.Z,99.,129.),Stop));
        const V Aim=Mark-Q.RotateVector(ToothPoint);
        const V Free(56.51+1.14*Breath+1.51*Look-14.51*Load+5.63*Blow-4.7*Evade-
                    8.88*Hurt+8.1*Land+6.31*Roll,
                    3.13*Look+3.84*Walk*Sn(Step)-7.11*Load-6.71*Hurt+13.3*Evade+20.4*Roll,
                    103.1+1.73*Breath+3.4*Pace-23.1*Load+10.31*Lift-24.31*Land-23.1*Guard+
                    7.43*Hurt-12.51*Flinch+5.21*Blow-72.51*Sink-10.34*Rest+3.6*Arc(Down,.81,.88,.89,1.));
        const V Pull=V(7.3,0.,23.1)*(Reach*Land);
        HeadPose=FTransform(Q,FMath::Lerp(Free+P.Reaction.Shift(6.7),Aim,Reach)-Pull);
    }
};

// Opposite diagonal pairs almost share a beat. The trailing hind paw
// leaves the ground first. The return curve matches the stance velocity
// at both ends to avoid abrupt reversals at toe-off and touchdown.
static V Trot(const FCritterPose& P,const FMotion& M,double S,bool Fore)
{
    const double Phase=M.Step/Tau+(Fore?0.:.447)+(S>0.?0.:.5);
    const double U=Phase-FMath::FloorToDouble(Phase);
    // A quick lateral bound needs a shorter support phase so opposing
    // pads can clear one another without losing ground-speed contact.
    const double Stance=.39-.101*P.Strafe*P.Strafe;
    const double Flight=FMath::Max(0.,(U-Stance)/(1.-Stance));
    const double Travel=.5*Stance-U+Ease(Flight,0.,1.);
    const double Lift=.5-.5*Cs(Tau*Flight);
    // Distance, not the smoothed animation speed, sets the length
    // travelled under a planted pad. Only lift shortens at a slow walk.
    return V(132.*Travel*P.Forward,132.*Travel*P.Strafe+2.81*S*Lift,
             (Fore?20.4:14.3)*Lift*(.62+.38*P.Move))*M.Stride;
}

static V Bend(V A,V End,double H,double L,double Direction,double S)
{
    const V D=(End-A).GetSafeNormal(1.e-10,V::DownVector);
    const double SpanLength=V::Dist(A,End);
    const double Ratio=FMath::Clamp(SpanLength,FMath::Abs(H-L)+.1,H+L-.38);
    const double Axis=(Ratio*Ratio+H*H-L*L)/(2.*Ratio);
    const double Bow=FMath::Sqrt(FMath::Max(0.,H*H-Axis*Axis));
    const V Pole(D.Z*Direction,.071*S,-D.X*Direction);
    const V N=V::VectorPlaneProject(Pole,D).GetSafeNormal(1.e-8,V::RightVector*S);
    return A+D*(Axis*SpanLength/Ratio)+N*Bow;
}

static void Limb(FYardCreature& C,const FCritterPose& P,const FMotion& M,double S,bool Fore)
{
    const bool Right=S>0.;
    const V Travel=Trot(P,M,S,Fore);
    const double Reach=M.Reach;
    const double Release=Fore?.405+.034*S:.475-.01*S;
    const double Crest=Fore?.722+.031*S:.844-.036*S;
    const double Catch=Fore?1.26-.031*S:1.292+.037*S;
    const double Spring=M.Spring*Arc(P.Before+P.After,Release,Crest,Crest,Catch)+.76*M.Evade;
    const double Fold=Fore?.64*Ease(M.Down,.08,.443)+.36*Ease(M.Down,.47,.79):Ease(M.Down,.17,.78);
    const double Yaw=5.41*S+M.Roll*(Fore?41.:52.)+M.Guard*7.1*S;
    // Reach with one forepaw, then the other. Bring opposite pairs
    // home on separate beats so the supporting feet stay under load.
    const double Start=Fore?.455+.119*S:.499-.141*S;
    const double End=Fore?.837+.101*S:.821-.112*S;
    const double Bound=M.Bite*Ease(P.Before,Release,Fore?.854:.969)*(1.-Ease(P.After,Start,End));
    const double Return=M.Bite*Arc(P.After,Start,Start+.45*(End-Start),End-.46*(End-Start),End);
    V Shoulder=Fore?
        M.Body.TransformPosition({33.+.31*Travel.X+4.1*Reach-3.8*M.Load+2.8*Spring,
            16.41*S+.29*Travel.Y+2.5*S*P.Strafe*P.Strafe*M.Stride,-1.91-2.4*M.Land+1.3*Spring-4.8*Reach}):
        M.Pelvis.TransformPosition({-38.+.13*Travel.X-3.6*M.Drive,14.1*S+.08*Travel.Y,1.36});
    if(!Fore)Shoulder.Z+=2.63*M.Roll;
    // The planted elbow folds back. The stifle folds forward with the
    // calcaneus maintained behind the hind pad, even while crouching.
    const double Up=(Fore?28.1:22.4)*Spring+Travel.Z+(Fore?14.9:11.16)*Return;
    // Aim in the air, then catch on fixed marks. A moving target or
    // the expiry of a shield stop cannot tow a planted foot sideways.
    const double Extension=(M.Room-.45)*Bound*Spring;
    V Pad=Fore?
        V(34.6+3.6*S+Bound*(36.1+2.1*S)-7.6*Spring+32.*Extension,
          (18.81+6.31*Bound+2.1*Spring)*S+14.2*M.Evade,
          7.32+Up+5.6*Spring*S):
        V(-43.1-3.71*S+Bound*22.4-4.2*Spring+19.*Extension,
          (16.6+2.7*Spring)*S+11.3*M.Evade,
          7.32+Up-3.23*Spring*S);
    const double Across=P.Strafe*P.Strafe;
    const double Spread=(Fore?18.1:21.5)*Across*S;
    const double Lengthen=((Fore?6.53:-6.53)+(Fore?-3.6:3.71)*S)*(1.-Across);
    Pad+=V(Travel.X+Lengthen*M.Stride,Travel.Y+Spread*M.Stride,0.);
    const V Rest=Fore?V(49.1+7.8*S,39.4+26.6*S,8.11):V(-30.7-8.1*S,40.3+28.*S,8.21);
    Pad=FMath::Lerp(Pad,Rest,Fold);
    const double PitchDeg=Travel.Z*.046*FMath::Clamp(Travel.X,-22.,16.)-(Fore?14.1:21.9)*Spring-(Fore?16.4:9.11)*Return;
    const double X=Fore?-4.81-.12*Travel.X-6.11*Spring:
        -12.7-.19*Travel.X-4.13*M.Load-4.6*Spring+2.8*Reach;
    const double Z=Fore?12.4-2.72*M.Load-2.4*Spring-2.6*M.Land+1.8*Reach:
        21.31-4.61*M.Load-4.8*Spring+2.6*M.Drive-2.9*M.Land;
    const V Ankle=Pad+FMath::Lerp(V(X,-1.3*S,Z),Fore?V(-7.1,-10.8,4.1):V(-18.2,-14.1,3.8),Fold);
    const double A=Fore?34.:36.,L=Fore?33.:38.;
    const V Ground=Fore?V(15.+4.*S,14.+22.*S,16.-3.*S):V(-25.7-5.9*S,9.2+18.2*S,20.-3.2*S);
    // Keep the elbow with its shoulder until the chest has caught up
    // with the folding wrists. Otherwise it stretches down to the floor.
    V Joint=FMath::Lerp(Bend(Shoulder,Ankle,A,L,Fore?1.:-1.,S),Ground,Ease(M.Down,.26,.78));
    if(Fore)Joint.Z=FMath::Lerp(Joint.Z,FMath::Max(10.4,Shoulder.Z-30.2),M.Rest);
    else Joint.Z+=2.36*M.Roll;
    C.Part(Fore?(Right?"RShoulder":"LShoulder"):(Right?"RHaunch":"LHaunch"),
           Span(Shoulder,Joint,A),[S,Fore](FBench& B){Upper(B,S,Fore);});
    C.Part(Fore?(Right?"RElbow":"LElbow"):(Right?"RShank":"LShank"),
           Span(Joint,Ankle,L),[Fore](FBench& B){Lower(B,Fore);});
    C.Part(Fore?(Right?"RWrist":"LWrist"):(Right?"RHock":"LHock"),
           Span(Ankle,Pad,Fore?13.4:24.7),[S,Fore](FBench& B){Pastern(B,Fore,S);});
    C.Part(Fore?(Right?"RForepaw":"LForepaw"):(Right?"RHindpaw":"LHindpaw"),
           FTransform(Tilt(PitchDeg,Yaw),Pad),Paw);
    if(Fore)C.Socket(Right?"right":"left",Pad);
}

static void Tail(FYardCreature& C,const FMotion& M)
{
    static const FName Keys[]={"BrushI","BrushII","BrushIII","BrushIV","BrushV","BrushVI","BrushVII"};
    V Base=M.Pelvis.TransformPosition({-51.,0.,9.7});
    for(int32 I=0;I<7;++I)
    {
        const double U=I/6.;
        const double Wave=Sn(M.Time*2.36-2.17*U)*M.Live;
        const double TrotSwing=Sn(M.Step-2.16*U)*M.Walk;
        const double Whip=M.Drive*(1.-U)+M.Reach*U;
        const double ArcDeg=-24.-44.1*Sn(UE_DOUBLE_PI*U)+61.4*U*U+7.6*Wave+
            M.Show*(43.1+17.6*U)+M.Walk*31.4+9.3*TrotSwing-16.4*M.Hurt-
            25.3*Whip+16.1*M.Land*(1.-U)+11.2*M.Gather*U;
        const double Turn=180.+17.4*M.Look+(11.3+28.4*U)*Wave+16.4*TrotSwing-25.3*M.Reach;
        const double Ground=FMath::Atan2((I==6?7.44:11.43)-Base.Z,I==6?24.4:16.6)/Deg;
        const double Lift=FMath::Max(Ground,FMath::Lerp(ArcDeg,-44.+52.*U,M.Sink));
        const FTransform Local(Tilt(Lift,FMath::Lerp(Turn,174.-77.*U,M.Roll)),Base);
        C.Part(Keys[I],Local,[I](FBench& B){Brush(B,I);});
        Base=Local.TransformPosition({10.81,0.,0.});
    }
}
}

void YardCreatures::Hound(FYardCreature& C,const FCritterPose& P)
{
    using namespace YardHound;
    const FMotion M(P);
    const auto& HeadPose=M.HeadPose;
    const V Throat=M.Body.TransformPosition({30.1,0.,8.});
    const double Pant=(.5+.5*Sn(6.81*P.Time+.36*M.Breath))*M.Live;
    const double Gape=12.61+3.61*Pant+2.14*M.Breath+4.83*M.Walk+32.11*M.Open-
        11.11*M.Reach+4.7*M.Land+6.51*M.Load+26.3*M.Blow+9.1*M.Hurt+3.9*M.Roll;
    const FTransform Mandible=FTransform(Tilt(-Gape),{4.,0.,-5.61})*HeadPose;
    const FTransform Mouth=FTransform(Tilt(1.61*Pant+6.1*M.Blow),{.64,0.,1.21})*Mandible;
    C.Part("Ribs",M.Body,Trunk);
    C.Part("Loin",M.Pelvis,Loin);
    FTransform Neck=Span(Throat,HeadPose.GetLocation(),32.);
    Neck.SetRotation(Neck.GetRotation()*Tilt(0.,0.,-56.*M.Roll));
    C.Part("Hackles",Neck,Mane);
    const V BandAnchor=Neck.TransformPosition({13.5,0.,0.});
    C.Part("Gorget",FTransform(Neck.GetRotation(),BandAnchor-Neck.GetRotation().RotateVector({13.5,0.,0.})),Collar);
    C.Part("Skull",HeadPose,Head);
    C.Part("Jaw",Mandible,Jaw);
    C.Part("Tongue",Mouth,Palate);
    const double Stoke=.19+.81*M.Blow;
    const double Spark=1.+.081*Sn(P.Time*47.)*M.Live;
    const FTransform Fire(Tilt(-.47*Gape),{11.7+3.6*M.Blow,0.,-7.71-.064*Gape},
                          V(Stoke*Spark,Stoke,Stoke*Spark));
    C.Part("Furnace",Fire*HeadPose,Furnace);
    const double Blink=P.Time-3.76*FMath::FloorToDouble(P.Time/3.76);
    const double Shut=FMath::Max(Ease(M.Down,.26,.78),
        FMath::Max(Arc(Blink,3.04,3.13,3.16,3.25)*(1.-M.Show),M.Hurt*.73));
    for(double S:{-1.,1.})
    {
        const FTransform Cover(Tilt(0.),Orbit(S)+V(-2.91,-2.54*S,4.31)*(1.-Shut));
        C.Part(S>0.?"RLid":"LLid",Cover*HeadPose,[S](FBench& B){Lid(B,S);});
        const double Beat=Sn(P.Time*1.94+S)*M.Live;
        const double Twitch=Arc(Blink,1.1+.23*S,1.16+.23*S,1.21+.23*S,1.39+.23*S)*M.Live;
        const FTransform Flap(Tilt(4.6*Beat+13.1*Twitch+41.4*M.Show+31.3*M.Hurt+48.3*M.Roll,
            (3.63*Beat+12.1*Twitch-14.1*M.Guard)*S,-(7.36*Beat+15.31*M.Show)*S),
            {-5.4,10.91*S,12.6});
        C.Part(S>0.?"REar":"LEar",Flap*HeadPose,[S](FBench& B){Ear(B,S);});
        Limb(C,P,M,S,true);
        Limb(C,P,M,S,false);
    }
    Tail(C,M);
    C.Socket("chest",Throat);
    C.Socket("shield",M.Body.TransformPosition({42.,0.,4.}));
    C.Socket("head",HeadPose.TransformPosition({5.4,0.,7.4}));
    C.Socket("eyes",HeadPose.TransformPosition({15.81,0.,7.73}));
    C.Socket("weapon",HeadPose.TransformPosition({31.4,0.,-5.61}));
    C.Socket("tip",HeadPose.TransformPosition(M.ToothPoint));
    // Use the opening between the canines, projected to the muzzle, as
    // the origin of the combat system's existing flame projectile.
    const V Breath=HeadPose.TransformPosition({38.4,0.,-7.74-.31*Gape});
    C.Socket("hand",Breath);
    C.Socket("muzzle",Breath);
}

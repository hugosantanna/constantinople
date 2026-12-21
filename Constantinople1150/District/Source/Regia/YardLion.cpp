#include "YardCreature.h"

// The Porphyry Lion is a fictional automaton. Veined stone, gliding
// scapulae and the eyes of a peacock refer back to the palace pavement.
// Shape builders own immutable local meshes. A pose can be sampled afresh
// at any time in the training study without accumulating motion history.
namespace YardLion
{
using YardForge::FBench;
using YardForge::FPoint;
using YardForge::Tau;
using V=FVector;
using Q=FQuat;
using T=FTransform;
using E=YardForge::EFinish;
constexpr double Rad=Tau/360.;
constexpr double Sole=9.88;
constexpr uint32 Pit=0x191320,Ink=0x29172a,Core=0x341d35,Deep=0x4e2543,
    Plum=0x68304f,Red=0x81405e,Grape=0x904868,Blush=0xad6b81,
    Feldspar=0xd2958c,Ash=0xe5bda3,Bevel=0x50281c,Copper=0x99502b,
    Bronze=0xbf7637,Gold=0xe0a54d,Leaf=0xf7cc7a,Gleam=0xffe8b0,
    Ivory=0xfeeacd,Jade=0x196964,Lake=0x1e4960,Sea=0x298c93,
    Ultramarine=0x153249,Sapphire=0x186890,Turquoise=0x58d6cb,
    Crystal=0xa9f3ea;

static double Sn(double A){return FMath::Sin(A);}
static double Cs(double A){return FMath::Cos(A);}
static double Ease(double A,double B,double T0){return FMath::SmoothStep(A,B,T0);}
static double Rise(double U,double A,double B,double C,double D)
{
    return Ease(A,B,U)*(1.-Ease(C,D,U));
}
static Q Angle(double Pitch,double Yaw=0.,double Roll=0.)
{
    return Q(V::UpVector,Rad*Yaw)*Q(V::RightVector,-Rad*Pitch)*Q(V::ForwardVector,Rad*Roll);
}
static T Between(V A,V End,double Length,bool Descending=false)
{
    const V Dir=(End-A).GetSafeNormal(1.e-9,V::ForwardVector);
    // The shank occasionally passes straight through -X. Bind it from
    // the downward axis so its hinge never flips as it crosses that line.
    const Q Swing=Descending?Q::FindBetweenNormals(V::DownVector,Dir)*Angle(-90.):
        Q::FindBetweenNormals(V::ForwardVector,Dir);
    return T(Swing,A,V(V::Dist(End,A)/Length,1.,1.));
}

struct FRib
{
    double X,Z,YRadius,Height;
    uint32 Hue;
};

// Cross sections use X as the long axis. A cut along the top of each
// rib catches light between the polished bosses. The grain is local to
// the stone, so it never slides over the surface as the creature moves.
static void Shape(FBench& B,const TArray<FRib>& Body,E Surface=E::Timber,int32 N=22,
                  double Flute=0.,double Facet=.0,int32 Flecks=0)
{
    auto& Layer=B.Sections[int32(Surface)];
    const int32 Base=Layer.Points.Num();
    B.Grid(Surface,Body.Num(),N,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& R=Body[I];
        const double A=Tau*(J+.5)/N;
        const double C=Cs(A),S=Sn(A);
        const double Scale=1.+Flute*Cs(6.*A+.042*R.X);
        const double Y=R.YRadius*C*(1.+Facet*S)*Scale;
        const double Z=R.Z+R.Height*S*Scale;
        const double Ripple=.078*Sn(.31*R.X+.17*Y+.18*Z)+.044*Cs(.72*Y+Z*.28);
        return {{R.X,Y,Z},R.Hue,.924+.09*S+Ripple};
    });
    // Tiny angular inclusions lie in a single triangle of the surface.
    // Axial noise alone looks like stripes, especially on the rump.
    uint32 Seed=uint32(Body.Num()*2519+N);
    auto Unit=[&]()
    {
        Seed=Seed*1664525u+1013904223u;
        return double(Seed>>8)/16777216.;
    };
    for(int32 I=0;I<Flecks;++I)
    {
        const int32 Axis=int32(Unit()*(Body.Num()-1));
        const int32 J=Base+Axis*(N+1)+int32(Unit()*N);
        const V Along=Layer.Points[J+N+1]-Layer.Points[J];
        const V Across=Layer.Points[J+1]-Layer.Points[J];
        const V Face=V::CrossProduct(Across,Along);
        const double Area=Face.Size();
        if(Area<6.||Unit()>.22+Area*.019)continue;
        const double R=Unit(),H=.18+.74*Unit();
        const V Centre=Layer.Points[J]+Face*(.043/Area)+
            Across*(.12+.51*Unit())+Along*(.12+.17*Unit());
        const V U=Across.GetSafeNormal()*FMath::Min(H,Across.Size()*.061);
        const V W=Along.GetSafeNormal()*FMath::Min(H*.58,Along.Size()*.061);
        const uint32 Hue=R<.22?Core:R<.89?Blush:Feldspar;
        B.Grid(Surface,2,2,false,[&](int32 Row,int32 Col)->FPoint
        {
            return {Centre+U*(Col*2.-1.+Row*.55)+W*(Row*2.-1.+Col*.37),Hue};
        });
    }
}

// An oval volume with its nose on +X. Used for the muscular cheek and
// the ball of a joint so that neither needs a separate skin component.
static void Oval(FBench& B,V At,V Size,uint32 Hue,E Surface=E::Timber,
                 double Pitch=0.,double Yaw=0.,double Roll=0.,int32 N=12,int32 Rows=8)
{
    const Q Turn=Angle(Pitch,Yaw,Roll);
    B.Grid(Surface,Rows,N,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/N;
        const double U=(I/double(Rows-1)-.5)*(UE_DOUBLE_PI-.013);
        const V Offset(Sn(U),Cs(A)*Cs(U),Sn(A)*Cs(U));
        return {At+Turn.RotateVector(Size*Offset),Hue,.94+.073*Offset.Z+.044*Sn(4.3*J+I)};
    });
}

static void ArcBand(FBench& B,V At,V Axis,V Up,double R,uint32 Hue,
                    E Surface=E::Metal,int32 N=20,double Begin=0.,double End=Tau)
{
    TArray<V> Ring;
    for(int32 I=0;I<=N;++I)
    {
        const double A=Begin+(End-Begin)*I/N;
        Ring.Add(At+Axis*Cs(A)+Up*Sn(A));
    }
    B.Rod(Ring,R,Hue,Surface,6);
}

struct FLeaf
{
    V Root,Knee,Arc,Tip,Out;
    double Width,Depth;
    uint32 Base,Body,Cap;

    V Point(double U)const
    {
        const double H=1.-U;
        return Root*(H*H*H)+Knee*(3.*U*H*H)+Arc*(3.*U*U*H)+Tip*(U*U*U);
    }
    V Along(double U)const
    {
        return ((Knee-Root)*FMath::Square(1.-U)+(Arc-Knee)*(2.*U*(1.-U))+
            (Tip-Arc)*(U*U)).GetSafeNormal(1.e-9,V::UpVector);
    }
    V Normal(double U)const
    {
        return V::VectorPlaneProject(Out,Along(U)).GetSafeNormal(1.e-9,V::ForwardVector);
    }
    V Side(double U)const {return V::CrossProduct(Along(U),Normal(U));}
    double Size(double U)const
    {
        return (.73+.27*Sn(4.1*U))*(1.-.976*Ease(.40,1.,U));
    }

    // A carved rib with a high centre arris, flutes on both sides and a
    // rolled gold edge. Edges travel on the same curve as the stone.
    void Make(FBench& B,E Surface,bool Trim=false,int32 Rows=8,int32 N=10)const
    {
        B.Grid(Surface,Rows,N,true,[&](int32 I,int32 J)->FPoint
        {
            const double U=I/double(Rows-1),A=Tau*J/N;
            const double Flute=.87+.13*Cs(5.*A);
            const double H=Size(U);
            const V At=Point(U)+Normal(U)*(H*Depth*Cs(A)*Flute)+Side(U)*(H*Width*Sn(A));
            const uint32 Hue=I<2?Base:I+2>=Rows?Cap:Body;
            return {At,Hue,.96+.10*Cs(A)+.09*Cs(A*5.)};
        });
        if(Trim)
        {
            TArray<V> Line;
            TArray<double> Radii;
            for(int32 I=1;I<Rows;++I)
            {
                const double U=I/double(Rows-1);
                Line.Add(Point(U)+Normal(U)*(Size(U)*Depth));
                Radii.Add(.07+FMath::Min(.77,Depth*.14)*Size(U));
            }
            B.Rod(Line,.61,Leaf,E::Metal,5,Radii);
        }
    }
};

// A flared bearing, with a dark race between two narrow lips. The axis
// runs outward to the side, the centre is recessed into the socket.
static void Hinge(FBench& B,V At,double S,double Radius,bool Jewel=false)
{
    const double R=Radius;
    const V Side(0.,S,0.);
    const V X(R,0.,0.),Z(0.,0.,R);
    Oval(B,At,{R,.36*R,R},Bevel,E::Metal,0.,0.,0.,14);
    ArcBand(B,At+Side*(R*.19),X*.89,Z*.89,.108*R,Gold,E::Metal,16);
    ArcBand(B,At+Side*(R*.31),X*.64,Z*.64,.071*R,Copper,E::Metal,14);
    Oval(B,At+Side*(R*.32),{.46*R,.147*R,.46*R},Jewel?Jade:Bronze,
        Jewel?E::Enamel:E::Metal,0.,0.,0.,12,6);
    B.Pin(At+Side*(R*.46),.13*R,Jewel?Turquoise:Leaf,Jewel?E::Enamel:E::Metal,7);
    if(Jewel)for(int32 I=0;I<6;++I)
    {
        const double A=Tau*I/6.;
        B.Pin(At+Side*(.248*R)+(X*Cs(A)+Z*Sn(A))*.756,.057*R,Leaf,E::Metal,5);
    }
}

// Deep sternum, a higher loin and a round pelvis. The rib plates move
// together. Their gold bands and the tattoo-like stone flecks share that
// transform even during a heavy landing.
// The breastplate is centred on the sternum. Four little wings face
// inwards to the blue stone, a miniature of the palace floor plan.
static void Pectoral(FBench& B)
{
    const V Base(58.6,0.,-29.7),N(.7826,0.,-.6225),U(.6225,0.,.7826);
    const V Y=V::RightVector;
    struct FRing {double Radius,Height;uint32 Colour;};
    const FRing Rim[]={{14.2,-4.3,Ink},{14.5,-.71,Bevel},{14.2,.83,Gold},
        {13.7,1.41,Leaf},{13.1,1.63,Bronze},{12.6,1.41,Bevel},
        {12.1,2.13,Gold},{11.9,2.26,Leaf},{11.41,2.13,Bronze},
        {10.93,1.63,Bevel},{10.67,2.1,Ultramarine},{8.31,2.34,Lake},
        {5.36,2.66,Jade},{.16,2.73,Sea}};
    B.Grid(E::Metal,UE_ARRAY_COUNT(Rim),40,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/40.;
        const auto& R=Rim[I];
        const double Scallop=I<5?1.+.043*Cs(4.*A):1.;
        return {Base+(Y*Cs(A)+U*Sn(A))*(R.Radius*Scallop)+N*R.Height,R.Colour};
    });
    const V Boss=Base+N*3.1;
    ArcBand(B,Boss,Y*4.6,U*4.6,.8,Gold,E::Metal,18);
    Oval(B,Boss,{2.11,4.,4.},Jade,E::Enamel,-38.5,0.,0.,14);
    Oval(B,Boss+N*1.21,{1.6,2.62,2.68},Turquoise,E::Enamel,-38.5);
    B.Pin(Boss+N*2.51+U*.56,.61,Crystal,E::Ice,6);
    for(int32 I=0;I<4;++I)
    {
        const V R=Y*Cs(Tau*I/4.)+U*Sn(Tau*I/4.);
        const V W=V::CrossProduct(N,R);
        for(double S:{-1.,1.})
        {
            const V A=Boss+R*5.41,D=W*S;
            const FLeaf Blade{A,A+R*6.61+D*.7+N*1.21,A+R*2.61+D*4.36+N,
                A+R*1.1+D*5.8,N,1.26,.97,Bevel,Bronze,Leaf};
            Blade.Make(B,E::Metal,false,6,8);
        }
        B.Pin(Boss+R*9.47,.93,Gold,E::Metal,6);
    }
    for(double S:{-1.,1.})
    {
        B.Rod({{64.7,7.*S,-20.1},{65.4,10.8*S,-14.31},{65.1,14.1*S,-8.6},
             {61.6,19.41*S,-5.7},{56.3,27.31*S,-4.6}},
             1.31,Bronze,E::Metal,8,{1.1,1.31,1.26,.86,.16});
        B.Rod({{52.1,9.*S,-36.7},{48.71,14.4*S,-37.41},{44.1,19.41*S,-35.81},
             {37.1,25.71*S,-31.41},{26.1,29.3*S,-28.6},{18.3,30.31*S,-23.4}},
             .84,Gold,E::Metal,6,{1.04,1.27,1.14,.94,.72,.09});
    }
}

static void Trunk(FBench& B)
{
    Shape(B,{{-101.,5.,1.1,1.2,Deep},{-96.,3.,15.,13.,Plum},
        {-89.,2.,23.,22.6,Plum},{-81.,-.8,28.,28.1,Red},
        {-71.,-1.1,29.2,30.8,Grape},{-61.,.2,28.,30.2,Red},
        {-50.,1.,26.,27.6,Plum},{-41.,1.2,24.7,25.6,Deep},
        {-34.,2.8,24.4,24.2,Plum},{-27.,1.,25.7,25.4,Red},
        {-20.,-1.4,27.7,27.6,Plum},{-12.,-2.2,29.8,29.8,Plum},
        {-3.,-2.9,32.1,32.1,Red},{5.,-3.7,33.8,34.5,Red},
        {13.,-4.6,35.2,37.6,Grape},{23.,-4.2,36.8,39.6,Red},
        {34.,-3.4,37.8,41.3,Plum},{43.,-2.6,36.1,40.6,Deep},
        {52.,-.9,32.9,37.6,Plum},{61.,2.9,27.1,31.8,Core},
        {67.,3.1,17.3,23.4,Ink},{71.,4.1,1.7,1.2,Ink}},E::Timber,38,.008,.118,965);

    Shape(B,{{-37.,2.1,24.4,23.8,Core},{-36.,2.1,25.6,25.4,Bevel},
        {-34.7,2.1,26.4,26.1,Gold},{-33.,2.1,26.1,25.8,Leaf},
        {-32.6,2.,25.9,25.6,Bevel},{-28.2,1.2,27.,26.7,Copper},
        {-27.,1.,27.1,26.8,Gold},{-25.4,.51,27.4,27.1,Leaf},
        {-24.6,.31,27.2,26.9,Bevel},{-23.1,.1,26.4,25.7,Core}},E::Metal,32,.002,.094);

    for(double Side:{-1.,1.})
    {
        // Long inlaid lines draw back from the ribcage like folded wings.
        const V A(-31.,26.4*Side,4.2);
        B.Rod({A,{-20.,28.3*Side,4.2},{-11.,30.6*Side,1.5},{-.6,31.9*Side,-4.9},
             {8.3,32.2*Side,-12.1},{16.4,28.5*Side,-23.1},{21.,21.1*Side,-35.}},
            .98,Gold,E::Metal,7,{1.3,1.45,1.51,1.32,1.14,.89,.13});
        B.Rod({{-30.,25.2*Side,12.},{-19.,27.2*Side,11.},{-11.,30.1*Side,8.},
            {3.,33.1*Side,1.2},{13.1,35.4*Side,-4.},{25.,28.5*Side,-21.5}},
            .61,Bronze,E::Metal,6,{.48,.84,.97,1.,.82,.14});

        B.Rod({A,{-39.,25.1*Side,4.1},{-47.,25.2*Side,9.1},{-58.,25.1*Side,14.9},
            {-72.,24.8*Side,18.1},{-88.,17.1*Side,19.}},1.1,Bronze,E::Metal,7);
        Hinge(B,A,Side,6.1,true);
        for(int32 I=0;I<8;++I)
        {
            const double Z=4.1-I*1.7;
            B.Pin({-21.5+3.63*I,Side*(27.7+I*.83),Z-4.7},.85-I*.041,Bronze,E::Metal,6);
        }
    }
    Pectoral(B);
    // Three gilded keels pick up a travelling highlight in rear view.
    for(int32 I=-1;I<=1;++I)
    {
        const double Edge=I?1.:0.;
        B.Rod({{-95.,I*3.,15.6},{-89.,I*8.,24.8-1.31*Edge},{-81.,I*9.,27.4-1.26*Edge},
            {-71.,I*8.,29.8-.91*Edge},{-61.,I*7.,30.6-.7*Edge},{-50.,I*7.,28.8-.81*Edge},
            {-41.,I*6.,26.9-.61*Edge},{-31.,I*6.,26.2},{-20.,I*8.,26.31-.83*Edge},
            {-12.,I*8.,27.7-.87*Edge},{-3.,I*8.,29.31-.91*Edge},{13.,I*11.,33.1-1.61*Edge},
            {23.,I*12.,35.6-1.8*Edge},{30.,I*14.,35.}},I?.71:1.73,I?Bronze:Gold,E::Metal,7);
    }
}

// An enamel ocellus is mounted tangent to a bronze lappet. The concentric
// outlines are flattened on the pointing end like the eye of a feather.
static void Eyelet(FBench& B,const FLeaf& L,bool Open)
{
    const double U=.41;
    const V N=L.Normal(U),D=L.Along(U),W=L.Side(U)*-1.;
    const V Centre=L.Point(U)+N*(L.Depth*L.Size(U)*.85);
    const double R=L.Width*.63,H=L.Width*.94;
    struct FRound {double Radius,Step;uint32 Hue;};
    const FRound Discs[]={{1.,-.46,Bevel},{.98,.26,Gold},{.85,.71,Leaf},
        {.78,.69,Jade},{.67,.98,Turquoise},{.57,1.1,Ultramarine},
        {.39,1.29,Sapphire},{.13,1.5,Lake},{.011,1.53,Crystal}};
    B.Grid(E::Enamel,UE_ARRAY_COUNT(Discs),16,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& Row=Discs[I];
        const double A=J*Tau/16.,C=Cs(A),S=Sn(A),K=Row.Radius;
        return {Centre+D*(K*C*H+.9*(1.-K))+W*(K*S*R*(1.-.21*C))+
                N*(Row.Step-1.3*K*K),Row.Hue};
    });
    B.Pin(Centre+N*1.41+D*1.12+W*.51,Open?1.1:.94,Open?Crystal:Ivory,
          Open?E::Ice:E::Enamel,7);
}

// The five fans ray out about +X. Each lock rolls away from the face;
// alternating directions keep the outline legible from both shoulders.
static void Mane(FBench& B,int32 Row,double Side=0.)
{
    const bool Outer=Row==2,Inner=Row==0;
    const int32 Count=Outer?10:Inner?19:21;
    for(int32 I=0;I<Count;++I)
    {
        const double A=Outer?(-1.414+(I+.5)*2.96/Count):
            Tau*(I+(Inner?.281:.836))/Count;
        const double S=Outer?Side:1.;
        const V N(0.,S*Cs(A),Sn(A));
        const V W(0.,-S*Sn(A),Cs(A));
        const V X(1.,0.,0.);
        const double Cheek=FMath::Abs(N.Y),Top=N.Z,Bottom=FMath::Max(0.,-Top);
        const double Scatter=Sn(31.34*I+8.41*Row),Swing=Scatter*3.2;
        const double Curve=4.4+Cheek*3.8+Sn(5.16*I)*2.;
        const double Span=Inner?40.1:Outer?62.1:50.4;
        const double Length=Span+Scatter*(Outer?4.6:3.87)+
            Bottom*(Inner?1.:8.31)+Cheek*(Outer?3.83:0.);
        const double Radius=Inner?19.:Outer?29.1:24.9;
        const double Shift=Inner?11.4:Outer?-9.71:.21;
        const double Width=(Inner?7.96:Outer?12.26:10.1)+.83*Sn(7.*I);
        const double Offset=Outer?1.:-1.;
        const V Root=X*(Shift+11.)+N*Radius;
        const V Knee=X*(Shift+28.+Swing)+N*(Radius+10.1)+W*Offset*2.1;
        const V Bow=X*(Shift+13.7+Swing)+N*(Length-3.81)+W*(Curve*Offset);
        const V Tip=X*(Shift-5.1-5.73*Cheek+Swing*1.6)+N*Length+W*(1.81*Offset+Swing*.67);
        const V Front=(X*.89+N*.49).GetSafeNormal();
        const bool Inlay=Outer&&(I==1||I==3||I==5||I==7||I==9);
        const bool Bright=Inner||Inlay||I%3==1;
        const bool Dark=Outer&&!Inlay;
        FLeaf L{Root,Knee,Bow,Tip,Front,Width,Inner?6.3:Outer?9.2:8.2,
            Dark?Core:Bevel,Dark?Deep:Bright?Bronze:Copper,Dark?Grape:Bright?Leaf:Gold};
        L.Make(B,Dark?E::Timber:E::Metal,!Inlay,9,12);
        if(Inlay)Eyelet(B,L,I==5);
        if(Inner||Inlay)continue;
        for(double K:{-1.,1.})
        {
            TArray<V> Vein;
            for(int32 J=0;J<5;++J)
            {
                const double U=.234+.151*J;
                Vein.Add(L.Point(U)+(L.Normal(U)*(L.Depth*.676)+L.Side(U)*(K*Width*.67))*L.Size(U));
            }
            B.Rod(Vein,.43,Bright?Copper:Gold,E::Metal,5,{.18,.47,.51,.46,.08});
        }
    }
}

static void Collar(FBench& B)
{
    Shape(B,{{-59.,-12.3,.41,.55,Core},{-56.,-10.4,12.2,11.6,Ink},
        {-51.,-7.7,21.4,23.6,Deep},{-44.,-3.4,27.6,28.1,Plum},
        {-39.,-.9,32.,32.,Core},{-29.,.1,45.,40.,Plum},
        {-17.,1.2,49.5,45.1,Deep},{-7.,1.,50.1,47.2,Ink},
        {3.,.2,43.7,41.8,Bevel},{16.,.2,37.9,34.6,Core},
        {24.,0.,28.2,26.1,Ink},{29.,0.,20.1,20.6,Core},
        {36.,0.,6.3,6.7,Deep},{37.,0.,.42,.63,Deep}},E::Timber,31,.015,.041,312);
    // Spiral parting along the back of the ruff.
    for(int32 I=0;I<15;++I)
    {
        const double A=I*Tau/15.;
        const V U(0.,Cs(A),Sn(A)),D(0.,-Sn(A),Cs(A));
        const FLeaf L{U*35.1+V(-4.,0.,0.),U*54.3+V(-16.,0.,0.),
            U*46.51+V(-30.,0.,0.)+D*5.41,U*34.7+V(-46.,0.,0.)+D*8.3,
            U,10.1,9.2,Ink,I%3?Deep:Copper,I%3?Red:Gold};
        L.Make(B,I%3?E::Timber:E::Metal,true,8,10);
    }
    // Shorter locks fold back over the nape. Their polished tips overlap
    // the ends of the main fan even with the head tilted back to roar.
    for(int32 I=0;I<11;++I)
    {
        const double A=.342*(I-5)+.25*Tau;
        const V U(0.,Cs(A),Sn(A)),W(0.,-Sn(A),Cs(A));
        const double Top=FMath::Max(0.,U.Z);
        const bool Gem=I==2||I==5||I==8;
        const FLeaf L{V(-31.1,0.,0.)+U*32.,
            V(-43.1,0.,.1)+U*45.+W*2.,V(-55.1,0.,-1.2)+U*35.4+W*5.4,
            V(-58.6-Top*7.,0.,-5.4)+U*19.1+W*3.3,U*.71-V::ForwardVector*.76,
            8.46,5.46,Core,Gem?Bronze:Plum,Gem?Gold:Blush};
        L.Make(B,Gem?E::Metal:E::Timber,true,9,12);
        if(Gem)Eyelet(B,L,false);
    }
}

// Cheek masses frame a broad, short feline muzzle. The longitudinal
// groove and two nostrils are separate from the paired whisker pads.
static void Nose(FBench& B)
{
    Shape(B,{{31.2,-2.1,6.,4.,Ink},{33.4,-2.7,8.2,5.5,Core},
        {36.1,-2.7,9.12,5.4,Ink},{39.7,-3.,9.44,5.25,Pit},
        {41.2,-3.1,8.3,4.8,Ink},{42.,-2.73,4.12,3.1,Core},{42.5,-2.1,.03,.03,Ink}},
        E::Enamel,22,0.,.65);
    for(double S:{-1.,1.})
    {
        Oval(B,{41.,5.25*S,-2.6},{1.4,2.71,1.36},0x120e17,E::Enamel,0.,S*22.,S*28.,10);
        B.Rod({{41.55,2.21*S,-3.97},{41.31,3.91*S,-1.74},{40.74,6.1*S,-.47},
            {39.66,8.32*S,-.8},{39.77,8.66*S,-2.56},{40.21,7.5*S,-4.62}},
            .56,Copper,E::Metal,7,{.14,.61,.81,.66,.48,.14});
        B.Rod({{38.1,.1*S,2.23},{37.1,3.*S,2.24},{36.66,7.1*S,1.61},
            {34.11,10.21*S,-.7},{30.7,12.11*S,-3.86}},.49,Gold,E::Metal,6);
    }
}

static void Fang(FBench& B,V Root,V Tip,double R)
{
    const V D=Tip-Root;
    const V Axis=V::VectorPlaneProject(V::RightVector,D.GetSafeNormal()).GetSafeNormal();
    const V Other=V::CrossProduct(D.GetSafeNormal(),Axis);
    B.Grid(E::Enamel,7,10,true,[&](int32 I,int32 J)->FPoint
    {
        const double U=I/6.,A=J*Tau/10;
        const V Stem=Root+D*U+V(Sn(U*UE_DOUBLE_PI)*R*.64,0.,0.);
        return {Stem+(Axis*Cs(A)+Other*Sn(A)*1.23)*R*(1.-.961*U),
                I==0?Copper:I<2?Ash:Ivory,.91+.124*Sn(A)};
    });
}

static V EyeAt(double S){return {21.62,13.87*S,8.4};}

static void Eye(FBench& B)
{
    // Socket and beveled inlay seen through the aperture of the lid.
    Oval(B,{-.85,0.,0.},{3.94,6.44,4.83},Pit,E::Enamel,0.,0.,0.,20);
    Oval(B,{.43,0.,0.},{3.72,5.34,3.69},Ink,E::Metal,0.,0.,0.,18);
    Oval(B,{1.02,0.,0.},{3.63,4.41,3.23},Sapphire,E::Enamel,0.,0.,0.,18);
    Oval(B,{2.32,0.,0.},{2.68,3.4,2.87},Sea,E::Enamel,0.,0.,0.,18);
    Oval(B,{3.74,0.,.12},{1.53,2.69,2.51},Turquoise,E::Ice,0.,0.,0.,16);
    Oval(B,{4.59,.0,.22},{.94,1.36,2.06},Pit,E::Enamel,0.,0.,0.,15);
    B.Pin({5.49,-.63,.73},.39,Ivory,E::Ice,8);
    // A raised lower rim holds back the glass. Only a narrow aperture
    // catches the pale reflection at the centre of the stone face.
    B.Grid(E::Metal,6,19,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=(9.-J)/9.14;
        const double A=Rad*(-16.-12.*I+10.*U*U);
        return {{5.76*Cs(A)*FMath::Sqrt(1.-U*U)+.21,6.7*U,
            5.59*Sn(A)*FMath::Sqrt(1.-U*U)},I==0?Pit:I<2?Gold:I<4?Bevel:Ink};
    });
}

static void Lid(FBench& B)
{
    B.Grid(E::Metal,8,15,false,[&](int32 I,int32 J)->FPoint
    {
        const double Arc=Rad*(-76.+J*152./14.),A=Rad*(1.3+I*14.);
        const V Point(6.1*Cs(A)*Cs(Arc),6.8*Sn(Arc),5.83*Sn(A)*Cs(Arc));
        return {Point,I==0?Ink:I==1?Gold:I<4?Bronze:Core};
    });
}

static void Ear(FBench& B,double S)
{
    // Rounded, heavy pinna cups swivel independently under the fringe.
    Oval(B,{-.5,3.5*S,3.8},{5.31,8.67,10.33},Plum,E::Timber,-11.,28.*S,-13.*S,16);
    Oval(B,{2.96,5.39*S,4.61},{2.41,6.74,8.91},Core,E::Timber,0.,26.*S,-16.*S);
    Oval(B,{4.,6.1*S,4.3},{2.,4.71,5.9},Ink,E::Enamel,0.,26.*S,0.);
    const V Width(-3.63,7.16*S,-1.),Height(.7,1.*S,8.91);
    const V Origin(3.86,5.76*S,4.71);
    ArcBand(B,Origin,Width,Height,1.2,Gold,E::Metal,18,-1.94,3.64);
    ArcBand(B,Origin+V(.81,0.,.4),Width*.81,Height*.75,.71,Copper,E::Metal,14,-1.3,2.83);
    B.Pin({-.71,12.84*S,2.1},1.49,Turquoise,E::Enamel,9);
}

static void Whiskers(FBench& B,double S)
{
    Oval(B,{30.7,8.4*S,-8.6},{11.68,10.2,8.47},Ash,E::Timber,-7.,-13.*S,-11.*S,18,10);
    Oval(B,{23.7,13.46*S,-8.9},{9.8,8.42,7.67},Feldspar,E::Timber,-8.,-9.*S,4.1*S,14,9);
    B.Rod({{41.,.14*S,-11.71},{40.2,5.83*S,-14.43},{37.52,10.7*S,-15.64},
        {32.1,15.*S,-15.7},{24.21,18.7*S,-12.83},{19.91,19.4*S,-12.6}},
        1.39,Ink,E::Enamel,8,{1.11,1.38,1.52,1.63,1.49,.48});
    for(int32 J=0;J<3;++J)
    for(int32 I=0;I<4;++I)
    {
        const double A=.37+.364*I+.11*J;
        const double H=.17-.29*J;
        const V Path(Cs(A)*Cs(H),S*Sn(A)*Cs(H),Sn(H));
        const V P=V(30.7,8.4*S,-8.6)+Angle(-7.,-13.*S,-11.*S).RotateVector(Path*V(11.68,10.2,8.47));
        B.Pin(P,.61-J*.067,I%2?Copper:Deep,E::Enamel,6);
        if((J+I)%2==1)
        {
            const double H0=.97-J*3.37+I*.76;
            B.Rod({P,P+V(2.1,S*6.1,H0*.4),P+V(1.12,S*(14.+J),H0),
                P+V(-4.7-3.*I,S*(22.-J*1.9+I),H0-1.6)},
                .21,Leaf,E::Metal,5,{.27,.25,.17,.045});
        }
    }
}

static void Head(FBench& B)
{
    Shape(B,{{-29.,4.,2.6,3.,Core},{-23.,4.,17.,17.,Deep},{-14.,5.,22.7,22.6,Plum},
        {-7.,4.,25.9,25.47,Red},{-.6,3.4,28.,26.33,Grape},{7.4,3.4,27.7,24.4,Red},
        {12.6,2.6,25.1,22.6,Plum},{17.3,1.9,21.6,20.3,Deep},
        {21.1,1.4,17.5,18.1,Plum},{24.6,-1.1,12.14,12.5,Red},
        {27.4,-3.41,7.3,8.11,Plum},{28.1,-2.8,1.,1.,Ink}},E::Timber,30,.012,.12,265);
    Shape(B,{{9.,8.,6.,9.,Deep},{15.,8.,7.5,9.6,Red},{21.,5.,8.2,10.2,Grape},
        {25.9,2.1,8.7,9.,Red},{29.1,1.2,9.43,7.2,Grape},{34.1,-.9,10.23,6.8,Blush},
        {38.,-2.11,8.1,4.,Plum}},E::Timber,18,.018,.04,60);
    // Inside the mouth and the enamel gum line.
    Oval(B,{18.1,0.,-14.9},{21.1,17.1,6.18},Ink,E::Enamel,-1.,0.,0.,20);
    Oval(B,{22.1,0.,-16.5},{16.1,15.6,4.9},Core,E::Enamel,-4.,0.,0.,20);
    for(double S:{-1.,1.})
    {
        Fang(B,{33.4,11.48*S,-14.3},{30.6,10.8*S,-30.31},3.1);
        Fang(B,{23.4,13.28*S,-14.8},{22.4,13.*S,-23.11},1.76);
        for(int32 I=0;I<3;++I)
        {
            const double Y=(1.45+2.81*I)*S;
            Fang(B,{36.8-.19*I,Y,-14.71},{36.7-.26*I,Y,-20.41-.44*I},1.43);
        }
        // Sharp plane below the cheekbone framing the dark tear groove.
        Oval(B,{13.1,19.21*S,-1.9},{14.4,9.46,11.3},Plum,E::Timber,-18.,-21.*S,-7.*S,15);
        for(int32 I=0;I<4;++I)
        {
            const V A(16.4-2.66*I,S*(13.1+1.47*I),-8.01+I*6.04);
            const V D(19.1-1.3*I,S*(35.66+1.32*I),-26.1+7.41*I);
            const FLeaf L{A,A+V(17.1,5.46*S,1.),D+V(-1.7,-3.41*S,8.63),
                D,V(.8,.41*S,-.22),5.32,5.37,Core,I%2?Red:Copper,I%2?Grape:Gold};
            L.Make(B,I%2?E::Timber:E::Metal,true);
        }
        Whiskers(B,S);
        B.Rod({{25.3,8.7*S,9.1},{26.9,9.3*S,5.4},{27.86,12.*S,1.71},
            {28.1,15.6*S,-1.7},{27.51,18.01*S,-4.91}},1.25,Pit,E::Enamel,8,
            {.73,1.6,1.52,1.14,.25});
        B.Rod({{24.71,8.1*S,8.3},{26.84,8.23*S,3.81},{28.56,11.1*S,.21},
            {29.3,13.43*S,-1.56}},.56,Gold,E::Metal,7);
        const FLeaf Brow{{20.,3.6*S,13.2},{31.4,11.4*S,9.7},{19.2,21.4*S,20.8},
                         {9.7,26.3*S,22.1},V(.82,.26*S,.48),4.95,5.7,Bevel,Bronze,Gold};
        Brow.Make(B,E::Metal,true,10);
        B.Rod({{26.,6.7*S,12.12},{26.81,12.71*S,12.1},{23.4,19.6*S,14.41},
            {18.67,22.9*S,16.41},{9.7,26.3*S,22.1}},.87,Leaf,E::Metal,7);
        B.Rod({{23.5,3.2*S,16.11},{28.1,5.91*S,9.21},{32.26,6.47*S,4.13},
            {36.1,6.*S,1.2}},.71,Gold,E::Metal,6);
    }
    Nose(B);
    B.Rod({{42.,0.,-5.1},{41.01,0.,-8.31},{41.,0.,-13.31}},.57,Ink,E::Enamel,6);
    // A single turquoise drop over the brow echoes the larger fan.
    const FLeaf Jewel{{25.1,0.,11.1},{24.41,0.,17.21},{15.1,0.,30.},
        {3.3,0.,35.61},V(.8,0.,.65),7.68,2.71,Bevel,Gold,Leaf};
    Jewel.Make(B,E::Metal,false,12);
    Eyelet(B,Jewel,false);
}

static void Jaw(FBench& B)
{
    Shape(B,{{-10.,-1.,3.1,1.4,Deep},{-5.,-2.,12.41,6.2,Plum},
        {4.,-3.,15.72,7.71,Plum},{15.,-3.31,14.61,6.64,Red},
        {23.,-3.51,13.37,6.83,Ash},{29.,-3.51,12.74,6.61,Ash},
        {33.,-2.31,8.21,4.7,Feldspar},{34.,-1.61,.031,.033,Ash}},E::Timber,18,.012,0.,45);
    Oval(B,{17.1,0.,2.1},{16.4,13.7,3.67},Ink,E::Enamel,0.,0.,0.,16);
    Oval(B,{20.1,0.,3.1},{11.61,8.23,2.4},Plum,E::Enamel,-3.,0.,0.,16);
    for(double S:{-1.,1.})
    {
        Fang(B,{27.,7.74*S,1.3},{28.91,7.5*S,10.4},1.94);
        Fang(B,{19.6,12.5*S,1.7},{20.7,12.7*S,7.8},1.46);
        for(int32 I=0;I<3;++I)
        {
            const double Y=(1.26+2.18*I)*S;
            Fang(B,{30.6,Y,.81},{31.84,Y,5.1},1.27);
        }
        for(int32 I=0;I<3;++I)
        {
            const V R(21.61-4.11*I,S*(3.8+4.1*I),-6.21);
            const FLeaf Chin{R,R+V(4.,1.6*S,-7.),R+V(-4.1,S*3.,-12.73),
                R+V(-7.3,2.41*S,-16.61+2.61*I),V(1.,.17*S,-.11),4.17,4.16,Bevel,Bronze,Gold};
            Chin.Make(B,E::Metal,true);
        }
    }
}

static void Winter(FBench& B)
{
    // Leave a dark blue lip visible around the luminous core. A single
    // large emissive surface would wash out both fangs in the close view.
    Oval(B,V::ZeroVector,{6.3,9.41,7.9},Ultramarine,E::Enamel,0.,0.,0.,18);
    Oval(B,{4.6,0.,0.},{3.61,5.41,4.83},Turquoise,E::Ice,0.,0.,0.,16);
    ArcBand(B,{5.4,0.,0.},{0.,8.,0.},{0.,0.,6.71},.47,Crystal,E::Ice,21);
    for(int32 I=0;I<7;++I)
    {
        const double A=Tau*I/7.;
        const V P(0.,7.6*Cs(A),6.73*Sn(A));
        const V Wing(0.,-2.4*Sn(A),2.4*Cs(A));
        const V Tip=P*.67+V(12.61+1.6*Cs(I),0.,0.);
        const FLeaf Nozzle{P,P+V(4.,0.,0.)+Wing,P+V(9.,0.,0.)+Wing,Tip,
            P.GetSafeNormal(),2.06,1.31,Ultramarine,Sea,Crystal};
        Nozzle.Make(B,E::Enamel,false,6,7);
        B.Rod({P+V(1.,0.,0.),P*.93+V(8.43,0.,0.)+Wing*.72,Tip},
              .53,Crystal,E::Ice,6,{1.11,.84,.09});
    }
}

// The outside of each elbow is driven by a sliding gilt piston. Anchor
// positions are in the local spaces of the adjoining carved segments.
static V Bearing(bool Fore,bool Top,double S)
{
    if(Fore)return Top?V(20.,19.3*S,-11.1):V(15.,15.2*S,-7.6);
    return Top?V(20.,23.4*S,12.1):V(12.,17.4*S,11.4);
}

static void Pivot(FBench& B,bool Fore,bool Top,double S)
{
    const V At=Bearing(Fore,Top,S),Y(0.,S,0.);
    const double R=Top?3.93:3.47;
    B.Rod({At-Y*11.7,At-Y*6.3,At-Y*5.6,At-Y*3.7,At},R,Bevel,E::Metal,10,
           {R*1.36,R*1.51,R*1.49,R*.81,R*.71});
    B.Pin(At,R,Bronze,E::Metal,10);
    ArcBand(B,At+Y*(R*.76),V(R*.64,0.,0.),V(0.,0.,R*.64),.51,Gold,E::Metal,12);
    B.Pin(At+Y*(R*.93),R*.39,Bevel,E::Metal,6);
}

static void Sleeve(FBench& B)
{
    Shape(B,{{-.61,0.,2.11,2.11,Bevel},{1.2,0.,2.61,2.61,Copper},
        {2.46,0.,2.7,2.7,Leaf},{3.41,0.,2.4,2.4,Bronze},{4.1,0.,2.21,2.21,Bevel},
        {4.61,0.,2.26,2.26,Copper},{16.31,0.,2.26,2.26,Gold},
        {16.71,0.,2.46,2.46,Leaf},{17.41,0.,2.51,2.51,Gold},{17.86,0.,2.2,2.2,Bevel},
        {18.7,0.,2.27,2.27,Bronze},{19.1,0.,2.51,2.51,Leaf},{19.6,0.,1.43,1.43,Ink}},
        E::Metal,12,.031);
}

static void Piston(FBench& B)
{
    Shape(B,{{.21,0.,1.43,1.43,Bevel},{8.,0.,1.5,1.5,Bronze},
        {17.,0.,1.51,1.51,Gleam},{31.,0.,1.53,1.53,Leaf},
        {33.6,0.,1.61,1.61,Bronze},{34.1,0.,2.1,2.1,Gold},
        {36.,0.,2.1,2.1,Bevel},{37.,0.,2.21,2.21,Copper}},E::Metal,11);
}

static void Upper(FBench& B,bool Fore,double S)
{
    Pivot(B,Fore,true,S);
    if(Fore)
    {
        Shape(B,{{-30.,-2.4,.31,.25,Core},{-26.,-1.7,10.1,12.3,Plum},
            {-20.,-2.1,15.4,16.7,Red},{-9.,-.49,18.1,20.7,Red},
            {-.1,2.,19.01,21.4,Grape},{11.,2.78,17.1,21.7,Red},
            {19.,1.88,16.4,20.3,Grape},{27.,1.15,15.4,17.5,Red},
            {36.,.51,13.1,14.6,Plum},{42.,-1.18,11.9,13.72,Plum},
            {49.,-1.2,9.46,10.8,Deep},{54.,-.67,.31,.25,Core}},E::Timber,22,.018,.09,228);
    }
    else
    {
        Shape(B,{{-27.,2.7,.18,.26,Deep},{-24.,1.21,9.6,14.51,Plum},
            {-17.,-.16,16.47,21.61,Red},{-8.,-2.2,20.1,25.1,Grape},
            {2.,-3.71,21.7,27.2,Red},{11.,-4.1,21.1,29.4,Grape},
            {18.,-3.86,20.2,28.91,Red},{25.,-2.6,18.4,26.1,Plum},
            {33.,-1.42,16.1,22.51,Red},{42.,-1.1,13.6,17.46,Plum},
            {48.,-.6,12.1,14.7,Deep},{56.,-1.,9.43,11.46,Deep},
            {62.,-.82,.31,.28,Core}},E::Timber,24,.014,.081,324);
    }
    const double Radius=Fore?18.42:21.33;
    const V Mid(Fore?6.:3.,S*Radius,Fore?1.28:-1.47);
    Hinge(B,Mid,S,Fore?12.8:13.7,true);

    // The gilt spiral follows the stone muscle rather than floating as
    // a separate flat crest. The inner curve ends at the shoulder bearing.
    for(int32 I=0;I<5;++I)
    {
        const double A=(I-2)*.48;
        const V N(0.,Cs(A)*S,Sn(A));
        const V W(0.,-Sn(A)*S,Cs(A));
        const V Root=V(-10.,0.,.2)+N*(Radius*.69)+W*9.;
        const V Top=V(-9.,0.,-.51)+N*(Radius+.91);
        const V Bulge=V(11.,0.,-.87)+N*(Radius+7.3);
        const V End=V((Fore?29.:37.)-1.7*I,0.,-1.61)+N*(Radius*.8)+W*(-2.4-1.81*I);
        if(I==2)continue;
        FLeaf L{Root,Top,Bulge,End,N,4.01,2.26,Deep,I%2?Bronze:Plum,I%2?Gold:Grape};
        L.Make(B,I%2?E::Metal:E::Timber,true,8,8);
    }
    const V Trig(15.2,S*Radius*.94,.14);
    B.Rod({Trig,Trig+V(4.1,-.31*S,-1.3),{24.8,(Radius-1.81)*S,-4.},
          {29.81,(Radius-3.71)*S,-4.2},{33.1,(Radius-5.71)*S,-3.01}},
          .93,Gold,E::Metal,7,{1.12,1.05,.98,.81,.13});
}

static void Lower(FBench& B,bool Fore,double S)
{
    Pivot(B,Fore,false,S);
    if(Fore)
    {
        Shape(B,{{-9.,-.67,.45,.51,Ink},{-7.4,-1.3,9.21,10.71,Plum},
            {-.73,-1.,11.37,12.27,Red},{8.,.46,10.2,12.1,Red},
            {18.,1.7,8.93,10.1,Grape},{27.,2.23,7.91,9.47,Plum},
            {36.,1.82,7.2,8.46,Red},{43.,.81,7.78,8.36,Deep},
            {48.,.12,8.12,8.11,Core},{54.,.31,3.61,4.11,Ink}},E::Timber,18,.019,.0,155);
        Hinge(B,{.21,10.18*S,.31},S,7.75);
        Shape(B,{{15.4,1.21,8.94,9.6,Bevel},{16.,1.1,11.4,13.01,Bronze},
            {16.61,1.1,11.8,13.41,Leaf},{17.82,1.1,11.41,13.01,Gold},
            {18.51,1.21,10.71,12.1,Bevel},{26.,1.88,9.92,11.67,Copper},
            {36.2,1.81,9.14,10.87,Bronze},{37.,1.71,9.47,11.1,Gold},
            {38.,1.6,9.6,11.3,Leaf},{39.,1.51,9.34,11.1,Bronze},
            {39.8,1.43,7.31,8.11,Bevel}},E::Metal,20,.015);
        // Arm guard with a blue petal. Reveal the tip as the elbow
        // extends, giving the swipe an identifiable starting edge.
        const FLeaf L{{14.,3.1*S,11.6},{19.3,3.7*S,17.1},{34.,4.3*S,15.9},
            {46.,2.1*S,9.9},V(.08,.32*S,.95),7.3,2.3,Bevel,Gold,Leaf};
        L.Make(B,E::Metal);
        Eyelet(B,L,false);
        for(int32 I=0;I<6;++I)
        {
            const double A=Tau*I/6.;
            B.Pin({28.,Cs(A)*10.1,1.77+11.31*Sn(A)},1.01,Leaf,E::Metal,6);
        }
    }
    else
    {
        Shape(B,{{-11.,1.,.41,.67,Ink},{-6.,.71,8.61,9.73,Deep},
            {2.,-.24,12.43,14.28,Plum},{8.1,-1.41,12.47,15.77,Red},
            {16.1,-1.91,12.41,16.41,Grape},{25.1,-1.48,11.42,14.86,Red},
            {33.,-.21,9.16,10.91,Plum},{41.,1.41,7.82,8.3,Red},
            {48.,.23,8.36,8.91,Core},{54.,.48,6.74,7.91,Deep},
            {59.,.1,.41,.61,Ink}},E::Timber,18,.016,.03,189);
        Hinge(B,{46.4,7.38*S,1.2},S,6.36);
        B.Rod({{11.,0.,-16.81},{23.,0.,-15.27},{34.,0.,-10.71},
            {41.1,0.,-8.1},{48.,0.,-6.73},{52.,0.,-4.31}},
            2.13,Deep,E::Timber,8,{2.81,3.13,2.61,2.38,2.,1.1});
        B.Rod({{6.,S*10.71,-7.3},{14.,S*11.24,-8.3},{24.,S*11.13,-5.9},
            {31.,S*9.89,-3.61},{38.,S*8.1,-2.41},{44.1,S*7.31,-1.43}},
            .73,Bronze,E::Metal,6,{.16,.74,.85,.84,.68,.31});
    }
}

static void Wrist(FBench& B,bool Fore,double S)
{
    if(Fore)
    {
        Shape(B,{{-5.,0.,1.4,1.87,Ink},{-2.6,.1,8.4,8.3,Deep},
            {1.2,-.41,8.84,8.81,Plum},{9.,.41,8.36,8.61,Red},
            {16.,.3,9.1,8.76,Grape},{22.,.3,9.7,8.63,Deep},
            {26.,.1,4.1,4.67,Core}},E::Timber,15,.009);
        Shape(B,{{-3.6,0.,8.01,8.2,Core},{-2.41,-.34,9.86,9.8,Bevel},
            {-.6,-.34,9.94,10.1,Copper},{.13,-.34,9.94,10.21,Gold},
            {1.24,-.17,9.8,10.,Copper},{2.,-.17,9.7,9.91,Bevel},
            {3.,-.17,9.61,9.9,Bevel},{4.,-.14,9.67,9.93,Bronze},
            {5.,-.1,9.87,10.13,Leaf},{10.,.1,9.4,9.61,Copper},
            {11.41,.12,9.56,10.,Leaf},{12.,.1,9.4,9.6,Gold},
            {12.81,.18,8.44,8.2,Bevel}},E::Metal,17);
        Fang(B,{7.,-7.93*S,-3.1},{15.41,-9.4*S,-5.76},2.2);
    }
    else
    {
        Shape(B,{{-4.,.1,1.01,1.71,Ink},{-1.,.31,7.27,7.69,Core},
            {4.,-.41,7.21,7.43,Deep},{13.,-.41,6.67,6.71,Plum},
            {21.,.17,7.2,7.72,Red},{29.3,.4,8.4,8.36,Plum},
            {34.,.18,7.1,6.1,Core}},E::Timber,16,.016,.0,66);
        Shape(B,{{9.1,-.31,6.8,6.7,Core},{10.,-.24,8.3,8.6,Gold},
            {11.,-.21,8.54,8.76,Leaf},{12.,-.16,8.2,8.41,Bronze},
            {17.,-.1,8.01,8.23,Copper},{18.,-.07,8.51,8.64,Gold},
            {19.,-.02,8.56,8.71,Leaf},{19.7,.01,6.71,6.54,Core}},E::Metal,16);
    }
}

static V Talon(int32 I)
{
    const double Y=(I-1.5)*7.01;
    return V(24.31-.057*Y*Y,1.19*Y,-7.17);
}

static void Paw(FBench& B)
{
    Oval(B,{-.61,0.,1.31},{11.87,13.67,9.23},Plum,E::Timber,-3.,0.,0.,16);
    Oval(B,{.56,0.,-6.9},{9.2,11.2,3.1},Ink,E::Leather,0.,0.,0.,14);
    for(int32 I=0;I<4;++I)
    {
        const double Y=(I-1.5)*7.01;
        const double X=10.9-.042*Y*Y;
        Oval(B,{X,Y,-1.71},{8.7,5.47,7.74},I%2?Red:Plum,E::Timber,-5.,Y*.61,0.,12);
        Oval(B,{X+1.1,Y*.984,-7.62},{5.8,4.3,2.44},Ink,E::Leather,0.,Y*.51,0.,10,6);
        // The gold shoe follows each phalanx into its polished black talon.
        const FLeaf Cap{{X-9.,Y*.52,6.3},{X-4.6,Y*.81,10.3},{X+5.7,Y,8.41},
            {X+7.4,1.09*Y,.4},V(.48,.0,.88),3.51,1.47,Bevel,Bronze,Gold};
        Cap.Make(B,E::Metal,false,7,8);
        const V End=Talon(I);
        B.Rod({{X+4.7,Y,-1.9},{End.X-6.11,Y*1.12,.1},{End.X-4.,Y*1.14,.26},
            {End.X-1.71,End.Y,-1.47},{End.X-.56,End.Y,-3.91},End},
            2.1,Pit,E::Enamel,9,{2.94,2.69,2.13,1.71,.97,.092});
        B.Rod({{End.X-7.1,Y*1.12,2.1},{End.X-4.4,Y*1.14,2.46},
             {End.X-.61,End.Y,-.41},{End.X+.18,End.Y,-3.9},End},
             .56,Gold,E::Metal,5,{.76,.71,.54,.33,.068});
    }
}

static void TailRing(FBench& B,int32 Index)
{
    const double R=5.46-Index*.19;
    Shape(B,{{-3.,0.,R*.66,R*.68,Core},{-.31,0.,R,R,Red},
        {6.,0.,R*.984,R*.971,Plum},{11.4,0.,R*.94,R*.97,Grape},
        {14.1,0.,R*.49,R*.44,Core}},E::Timber,12,.019);
    Shape(B,{{8.1,.01,R*.98,R*.96,Bevel},{8.6,.01,R+.64,R+.51,Bronze},
        {9.4,.01,R+.87,R+.89,Leaf},{10.6,.01,R+.61,R+.56,Gold},
        {11.4,.01,R+.17,R+.17,Bevel}},E::Metal,12);
    if(Index!=10)return;
    Shape(B,{{5.,0.,2.61,2.2,Deep},{14.,0.,7.1,7.27,Plum},{18.,0.,8.3,8.14,Red},
        {26.4,.71,7.81,7.61,Plum},{33.,1.6,4.11,4.2,Deep},{37.,3.,.31,.62,Core}},
        E::Timber,15,.06);
    for(int32 I=0;I<11;++I)
    {
        const double A=Tau*I/11.;
        const V N(0.,Cs(A),Sn(A)),D(0.,-Sn(A),Cs(A));
        const V End=V(39.41+5.81*Cs(2.31*I),0.,3.2)+N*1.2;
        const FLeaf Blade{V(9.7,0.,0.)+N*3.31,V(17.4,0.,0.)+N*11.61,
            V(26.1,0.,1.6)+N*13.1+D*4.41,End,N,3.6,2.31,Bevel,I%2?Bronze:Deep,I%2?Gold:Grape};
        Blade.Make(B,I%2?E::Metal:E::Timber,I%2==0);
    }
}

// Motion in centimetres. Anticipation and recovery are separate clocks,
// so the two main strikes keep their contact even when attack speed changes.
struct FAct
{
    double Down,Live,Room,Gap,Walk,Rage,Beat,Guard,Blow,Evade,Hop;
    double Light,Heavy,Load,Sweep,Rear,Slam,Land,Draw,Roar,Flare,JawOpen;
    double Knees,Fall,Settle,Drive,Jar,Recoil;
    T Body,Neck,Mask;

    explicit FAct(const FCritterPose& P)
    {
        const double U=P.Before,R=P.After;
        Down=P.Down;
        Live=1.-Down;
        Gap=FMath::Clamp(P.Gap>0.?P.Gap:210.,139.,212.);
        Room=(Gap-139.)/73.;
        Light=P.SwingKind()=="light"||P.Action=="bash"?Live*P.StrokeWeight():0.;
        Heavy=P.SwingKind()=="heavy"?Live*P.StrokeWeight():0.;
        const double Cast=P.Action=="cast"?Live:0.;
        const double Latch=Ease(.073,.441,P.Awaken);
        const double Click=Rise(P.Awaken,.372,.451,.452,.613);
        const double Cry=Rise(P.Awaken,.034,.312,.384,.813);
        Rage=FMath::Max(.74*Latch,1.-Ease(.34,.50,P.HP))*Live;
        Beat=Sn(P.Time*2.26-.4)*Live+.23*Sn(P.Time*5.3)*Rage;
        Walk=Ease(0.,.34,P.Move)*Live*(1.-Ease(0.,.2,Down));
        Guard=P.Guard*Live;
        Blow=(P.Action=="stagger"?FMath::Max(P.Hit,(1.-P.Carry)*Rise(P.Progress,0.,.16,.29,.97)):P.Hit)*Live;
        Evade=P.Action=="dodge"?Rise(P.Progress,.0,.21,.63,1.)*Live:0.;
        Hop=P.Action=="dodge"?Rise(P.Progress,.14,.43,.45,.81)*Live:0.;
        Load=(Light*Rise(U,0.,.43,.48,.91)+Heavy*Rise(U,0.,.29,.31,.58))*(1.-Ease(0.,.1,R));
        // Lock the hind hocks to lever up the brass chest. The carriage
        // checks at contact, then the heavy collar swings past its stop.
        Drive=Heavy*Rise(U,.24,.463,.49,.719);
        Jar=Heavy*Rise(R,.022,.187,.211,.47)+Light*Rise(R,0.,.12,.15,.41);
        Recoil=Heavy*Rise(R,.31,.536,.59,.954)+Light*Rise(R,.22,.45,.49,.807);
        Sweep=Light*Ease(.47,.986,U)*(1.-Ease(.12,.71,R));
        Rear=Heavy*Rise(U,.29,.66,.75,.99);
        Slam=Heavy*Ease(.73,1.,U)*(1.-Ease(.25,.79,R));
        Land=Heavy*Rise(R,.012,.292,.316,.73);
        Draw=Cast*Rise(U,.0,.51,.71,1.);
        Roar=Cast*Ease(.28,.78,U)*(1.-Ease(.3,.72,R));
        const double Frost=Cast*Ease(.36,.95,U)*(1.-Ease(.28,.77,R));
        const double Angry=(.81*Rage*Latch+.113*Live*Click+.11*Blow*Latch)*(1.+.041*Beat);
        Flare=FMath::Max(Frost,Angry)*(1.-Ease(.16,.5,Down));
        const double Exhale=Cast*Ease(.81,1.,U)*(1.-Ease(.24,.71,R));
        const double Snarl=Light*Ease(.17,.81,U)*(1.-Ease(.1,.59,R));
        Walk*=1.-FMath::Max(FMath::Max(FMath::Max(Load,Sweep),FMath::Max(Rear,Slam)),FMath::Max(Draw,Roar));
        Walk*=1.-.93*Evade;
        JawOpen=FMath::Clamp(5.6+1.8*Beat+4.1*Rage-2.*Guard+14.7*Snarl-5.4*Jar+3.2*Recoil+
            20.1*Rear+8.1*Slam+30.2*Roar+4.2*Exhale+10.1*Blow+16.*Cry*Live,2.,42.);
        JawOpen=FMath::Lerp(JawOpen,8.4,Ease(0.,.62,Down))+17.*Rise(Down,.04,.2,.36,.74);

        // The knees take the first load. Only then does the left shoulder
        // give way and roll the whole brass carriage on to its side.
        Knees=Ease(.04,.36,Down);
        Fall=Ease(.361,.77,Down);
        Settle=Rise(Down,.77,.836,.851,.968);
        const double Rock=Rise(Down,.36,.412,.426,.51);
        const double Rebound=Heavy*Rise(R,.296,.368,.392,.519);
        const double Strut=Sn(P.Stride-.36)*Walk;
        const double Bob=-Cs(2.*P.Stride-1.53)*Walk;
        const double Pitch=-1.1*Walk+1.34*Bob+.33*Beat-4.*Guard+4.1*Blow+
            3.2*Drive-2.7*Jar+2.4*Recoil+
            7.*Hop-6.8*Load+6.4*Sweep+34.*Rear+12.*Slam-24.*Land+5.*Draw-4.6*Exhale+1.9*Rebound;
        const double Yaw=2.8*Strut-6.4*Guard+4.8*Blow+12.3*Light*Load-11.7*Sweep-
            5.4*Jar*Light+3.6*Recoil*Light;
        const double Roll=2.41*Strut+6.3*Guard-9.38*Evade+8.*Blow+7.82*Light*Load+
            8.3*Sweep-3.6*Drive+4.7*Jar*Heavy-3.2*Recoil;
        const V Post(-3.7*Guard-9.1*Blow-6.*Evade-14.7*Load+(-8.+38.7*Room)*Sweep-
            4.2*Drive+3.6*Jar-5.2*Recoil-
            22.1*Rear+(-18.+55.4*Room)*Slam+(32.-23.*Room)*Land-9.*Draw+11.4*Exhale,
            2.43*Strut-6.61*Guard-4.21*Blow+12.4*Evade-11.*Light*Load-16.4*Sweep,
            .67*Beat+3.83*Bob-5.41*Walk-9.4*Guard-6.7*Blow-9.1*Evade+
            4.5*Drive-3.1*Jar+3.8*Recoil+
            24.8*Hop-10.3*Load+4.3*Sweep+30.7*Rear+17.7*Slam-37.1*Land-4.11*Draw-
            7.4*Exhale-2.73*Rage+3.63*Rebound);
        const V Shift(5.7*Knees-8.6*Fall,-7.8*Knees-37.4*Fall,
            100.-28.7*Knees+6.4*Rock-24.2*Fall+3.6*Settle);
        Body=T(Angle(Pitch-15.6*Knees+15.6*Fall+2.1*Rock,
                     Yaw-4.7*Knees+7.8*Fall,Roll+8.3*Knees+75.4*Fall-5.6*Settle),
               Post+Shift);
        const double Look=Sn(P.Time*.86)*Live*(1.-P.Move)*(1.-Roar);
        const double Nod=.82*Beat-1.1*Bob-4.4*Guard+8.7*Blow-7.1*Load+7.7*Sweep+
            3.9*Drive-5.3*Jar+3.6*Recoil+
            13.4*Rear+10.1*Slam-21.*Land+17.6*Draw-1.72*Exhale+4.1*Cry*Live;
        const double Turn=1.21*Look-Yaw*.28+12.4*Blow-3.61*Evade+11.4*Sweep;
        const double Lean=Roll*.71+Look-6.2*Blow+5.4*Load;
        const V NeckBase=Body.TransformPosition({44.-7.4*Sweep-4.6*Slam-4.8*Draw,
            -4.4*Sweep,37.+.51*Beat-1.1*Bob-4.1*Guard+6.8*Sweep+7.2*Slam+6.1*Draw})+
            V(0.,0.,-10.4*Knees);
        Neck=T(Angle(Nod-8.3*Knees+4.1*Fall,Turn-8.*Knees+6.1*Fall,
                     Lean+8.31*Knees+72.6*Fall-7.1*Settle),
            FMath::Lerp(NeckBase,V(42.,-69.1,65.2+3.7*Settle),Fall));
        const double Aim=-2.+.73*Beat-.41*Bob-1.8*Guard+8.9*Blow-3.6*Load-
            4.1*Drive+3.8*Jar-4.9*Recoil-
            3.6*Sweep-19.1*Rear+4.4*Slam-13.*Land+22.4*Draw+9.6*Roar-2.61*Exhale+7.6*Cry*Live;
        const V HeadAt=Neck.TransformPosition({22.+2.4*Exhale-3.4*Sweep,-3.8*Sweep,4.+.28*Beat});
        Mask=T(Angle(Aim-15.*Knees+13.1*Fall,Turn-7.*Knees+3.6*Fall,
                     Lean+9.*Knees+74.7*Fall-7.3*Settle),
            FMath::Lerp(HeadAt,V(68.1,-76.,53.4+3.8*Settle),Fall));
    }
};

// Four independently timed paws. During support d(X,Y)/d(stride)
// cancels forward and sideways root travel. A shorter support window
// and a wider set keep the toes clear of each other during a sidestep.
static V Step(const FCritterPose& P,const FAct& A,double S,bool Fore)
{
    const double U=P.Stride/Tau+(Fore?0.:.419)+(S<0.?.5:0.);
    const double Phase=U-FMath::FloorToDouble(U);
    const double Support=.414-.137*P.Strafe*P.Strafe;
    const double T0=FMath::Max(0.,(Phase-Support)/(1.-Support));
    const double Travel=178.*(.5*Support-Phase+Ease(0.,1.,T0));
    const double Up=.5-.5*Cs(Tau*T0);
    return V(P.Forward*Travel,P.Strafe*Travel+S*Up*3.63,(Fore?21.2:16.8)*Up)*A.Walk;
}

static V Elbow(V A,V End,double L0,double L1,bool Fore,double S,double Open)
{
    const double Dist=V::Dist(A,End);
    const V D=(End-A).GetSafeNormal(1.e-9,V::DownVector);
    const double Span=FMath::Clamp(Dist,FMath::Abs(L0-L1)+1.,L0+L1-.21);
    const double Along=.5*(Span+(L0*L0-L1*L1)/Span);
    const double Radius=FMath::Sqrt(FMath::Max(0.,L0*L0-Along*Along));
    // The elbow tucks under, the stifle points forward. Roll the
    // foreleg outwards as its wrist comes up past the shoulder.
    const V Pole=Fore?V(D.Z,(.19+1.14*Ease(-.69,.16,D.Z)+.76*Open)*S,-D.X):V(-D.Z,.11*S,D.X);
    const V Bow=V::VectorPlaneProject(Pole,D).GetSafeNormal(1.e-9,V::RightVector*S);
    return A+D*(Along*Dist/Span)+Bow*Radius;
}

static void Leg(FYardCreature& C,const FCritterPose& P,const FAct& A,double S,bool Fore)
{
    const bool Right=S>0.;
    const double U=P.Before,R=P.After;
    const V Travel=Step(P,A,S,Fore);
    const double Across=P.Strafe*P.Strafe;
    const double Rest=A.Fall;
    const double Start=Fore?.377+.046*S:Right?.714:.241;
    const double End=Fore?.79+.076*S:Right?.971:.45;
    const double Advance=A.Heavy*Ease(.74,.971,U)*(1.-Ease(Start,End,R));
    const double Spring=A.Heavy*Rise(R,Start,Start+(End-Start)*.44,End-(End-Start)*.42,End);
    const double StepOut=(Fore?22.4:24.3)*S*Across;
    const double Length=(Fore?7.31-4.1*S:-7.31+4.1*S)*(1.-Across);
    const double Lead=(Fore?1.:-1.)*S;
    const double Bound=P.Action=="dodge"?Rise(P.Progress,.09+.041*Lead,.411+.048*Lead,
        .466+.048*Lead,.89+.047*Lead)*A.Live:0.;
    const double Pounce=Bound*(Fore?17.7+4.*S:13.1-3.6*S);
    const double Tilt=Travel.Z*.039*FMath::Clamp(Travel.X,-23.,17.);
    double Pitch=Tilt-11.*Bound;
    double Yaw=(Fore?5.9:6.6)*S+4.4*A.Guard*S-15.6*Bound;
    double Roll=0.;
    V Pad=V(Fore?49.6+4.1*S:-71.3-4.1*S,S*(Fore?31.7:28.1),Sole)+
        Travel+V(Length*A.Walk,StepOut*A.Walk+8.73*Bound,Pounce);
    V Root=A.Body.TransformPosition(Fore?
        V(45.7+Travel.X*.32,23.3*S+Travel.Y*.27,9.61-3.6*A.Jar+2.8*A.Recoil):
        V(-64.4+Travel.X*.23-3.1*A.Drive,20.3*S+Travel.Y*.21,4.31+3.3*A.Drive-3.1*A.Load));
    if(!Fore&&!Right)Root.Z+=9.8*A.Fall;
    double Lift=0.;
    const int32 Finger=Right?1:2;
    if(Fore)
    {
        // The swipe crosses the body's centre line. The slam is led
        // by the opposite shoulder. A second, slightly late paw lands
        // beside it rather than occupying the same point in space.
        const double Swipe=Right?A.Light:0.;
        const double Wind=Swipe*Ease(.024,.59,U)*(1.-Ease(.0,.57,R));
        const double Hook=Swipe*Ease(.54,1.,U)*(1.-Ease(.0,.56,R));
        const double AcrossBody=Swipe*Rise(R,0.,.197,.23,.54);
        const double Strike=A.Heavy*(Right?
            (.78*Ease(.76,1.,U)+.22*Ease(0.,.08,R))*(1.-Ease(.08,.303,R)):
            Ease(.74,1.,U)*(1.-Ease(.0,.282,R)));
        const double Up=A.Heavy*Ease(.27,.714,U)*(1.-Ease(Right?.08:0.,Right?.303:.282,R));
        const double Power=Up-Strike;
        Lift=FMath::Max(Wind,Up);
        Pitch+=-26.*(Wind-Hook)+10.1*Hook-17.8*AcrossBody+
            29.6*Power-13.4*Strike-14.*Spring;
        Yaw+=14.3*(Wind-Hook)-32.*Hook-18.*AcrossBody+9.*S*Power-14.1*S*Strike;
        Roll+=-32.*(Wind-Hook)-46.*Hook+10.3*S*Power-11.2*S*Strike;
        const Q Grip=Angle(Pitch,Yaw,Roll);
        // Let the leading claw travel through contact instead of
        // decelerating to a stop just as damage is dealt. Both curves
        // cross zero at the combat clock's actual impact.
        const double Pass=(U-1.)*.425+R*.575;
        const double Drop=(U-1.)*.575+(R-(Right?.08:0.))*.425;
        const double Cut=Pass*(1.-Ease(0.,.105,FMath::Abs(Pass)));
        const double Thrust=Drop*(1.-Ease(0.,.09,FMath::Abs(Drop)));
        const V SwipeAt=V(A.Gap-15.+5.6*AcrossBody,-52.*AcrossBody,122.-19.1*AcrossBody)+
            V(72.6,-308.1,-79.)*Cut;
        const V SlamAt=V(A.Gap-15.-4.2*(Right?1.:0.),Right?34.6:0.,Right?117.1:130.4)+
            V(111.,0.,-314.2)*Thrust;
        // The swing can still adapt to range in the air. During
        // recovery the pads bear weight on fixed, staggered marks.
        Pad+=V(48.6*Advance,6.6*S*Advance,20.6*Spring);
        const V Claw=Grip.RotateVector(Talon(Finger));
        Pad=Pad*(1.-Lift)+V(75.,85.3,123.4)*(Wind-Hook)+
            V(96.+3.1*S,52.3*S,175.4+5.8*S)*Power+
            (SwipeAt-Claw)*Hook+(SlamAt-Claw)*Strike;
        Root+=V((4.+9.*A.Room)*Hook+(4.+10.*A.Room)*Strike+6.6*A.Room*Advance,
            6.2*S*Lift,9.3*Lift-13.3*A.Knees*(1.-A.Fall)+(Right?0.:3.1)*A.Fall);
        const double Kneel=Ease(.042,.323,A.Down);
        Pad+=V(33.4*Kneel,0.,14.3*Rise(A.Down,.017,.16,.18,.348));
    }
    else
    {
        const double Kick=A.Heavy*Rise(U+R,.693+.033*S,.818+.034*S,.851+.034*S,1.042+.036*S);
        Pad+=V(5.7*Advance-8.2*Kick,2.6*S*Kick,13.2*Spring+16.4*Kick);
        Pitch+=-16.1*Spring-10.1*Kick;
    }

    // Toe clearance while banking the paw, including the claw at the
    // edge of the spread. Planted paws always meet the same plane.
    const V Laid=Fore?V(80.5+7.5*S,9.7+20.*S,Sole):V(-59.-4.*S,17.5+20.5*S,Sole);
    Pad=FMath::Lerp(Pad,Laid,Rest);
    Pad.Z+=(Right?18.:6.)*Rise(A.Down,.39,.56,.57,.77);
    Pitch*=1.-Rest;
    Roll*=1.-Rest;
    Yaw=FMath::Lerp(Yaw,Fore?34.8+8.2*S:64.4+16.7*S,Rest);
    Pad.Z=FMath::Max(Pad.Z,Sole+FMath::Max(0.,-Sn(Pitch*Rad))*22.1+
        FMath::Abs(Sn(Roll*Rad))*14.61);
    const T Shoe(Angle(Pitch,Yaw,Roll),Pad);
    const V Hock=Fore?V(-6.61-.14*Travel.X,-1.1*S,19.6-2.4*A.Load-2.6*A.Jar):
        V(-17.4-.17*Travel.X-5.1*A.Rear+4.1*A.Drive,-1.41*S,26.7-6.1*A.Load+4.3*A.Drive);
    const V Flex=FMath::Lerp(Hock,Shoe.GetRotation().RotateVector({-20.3,0.,5.1}),Lift);
    const V Ankle=Pad+FMath::Lerp(Flex,Fore?V(-16.3,-12.6,4.6):V(-9.2,-26.1,5.4),Rest);
    const double Top=Fore?43.:48.,Bottom=Fore?47.:48.;
    const V Bent=Elbow(Root,Ankle,Top,Bottom,Fore,S,FMath::Max(Lift,A.Slam));
    const V Floor=Fore?V(28.1+12.*S,-20.+9.*S,32.+10.*S):
        V(-34.5-12.5*S,-27.5+9.5*S,31.5+7.5*S);
    const V Kneel=Fore?FMath::Lerp(Bent,V(35.+4.1*S,23.7*S,25.7+1.3*S),A.Knees):Bent;
    const V Joint=FMath::Lerp(Kneel,Floor,A.Fall);

    const T Proximal=Between(Root,Joint,Top,true),Distal=Between(Joint,Ankle,Bottom,!Fore);
    C.Part(Fore?(Right?"RShoulder":"LShoulder"):(Right?"RHaunch":"LHaunch"),
        Proximal,[S,Fore](FBench& B){Upper(B,Fore,S);});
    C.Part(Fore?(Right?"RElbow":"LElbow"):(Right?"RShank":"LShank"),
        Distal,[S,Fore](FBench& B){Lower(B,Fore,S);});
    const V A0=Proximal.TransformPosition(Bearing(Fore,true,S));
    const V A1=Distal.TransformPosition(Bearing(Fore,false,S));
    const T Rod=Between(A0,A1,37.,true);
    C.Part(Fore?(Right?"RForeRod":"LForeRod"):(Right?"RHindRod":"LHindRod"),Rod,Piston);
    C.Part(Fore?(Right?"RForeTube":"LForeTube"):(Right?"RHindTube":"LHindTube"),
        T(Rod.GetRotation(),A0,V(Fore?1.:1.23,1.,1.)),Sleeve);
    C.Part(Fore?(Right?"RWrist":"LWrist"):(Right?"RHock":"LHock"),
        Between(Ankle,Pad,Fore?21.:31.),[S,Fore](FBench& B){Wrist(B,Fore,S);});
    C.Part(Fore?(Right?"RForepaw":"LForepaw"):(Right?"RHindpaw":"LHindpaw"),Shoe,Paw);
    if(!Fore)return;
    const V Claw=Shoe.TransformPosition(Talon(Finger));
    C.Socket(Right?"right":"left",Pad);
    C.Socket(Right?"pawR":"pawL",Claw);
    if(Right!=(P.SwingKind()=="heavy"))
    {
        C.Socket("tip",Claw);
        C.Socket("weapon",Ankle);
    }
}

static void Tail(FYardCreature& C,const FCritterPose& P,const FAct& A)
{
    static const FName Ring[]={"TrainA","TrainB","TrainC","TrainD","TrainE",
        "TrainF","TrainG","TrainH","TrainI","TrainJ","TrainK"};
    V Base=A.Body.TransformPosition({-93.,0.,10.1});
    for(int32 I=0;I<UE_ARRAY_COUNT(Ring);++I)
    {
        const double U=.1*I;
        const double Wave=Sn(1.96*P.Time-3.6*U)*A.Live;
        const double Lash=Sn(4.1*P.Time-6.7*U)*A.Rage;
        const double Swing=Sn(P.Stride-2.51*U)*A.Walk;
        const double Sweep=31.7*A.Sweep-14.6*A.Load+21.4*A.Evade-
            14.8*A.Jar*(1.-U)-9.1*A.Recoil*U;
        const double Yaw=184.+106.*Ease(.0,.93,U)+15.3*Wave+4.*Lash+
            9.*Swing+Sweep*U+7.5*A.Guard-34.3*A.Roar;
        const double Pitch=-32.-28.7*Sn(UE_DOUBLE_PI*1.41*U)+
            67.4*Ease(.34,.92,U)+9.6*Wave+4.8*Lash+6.6*Swing+23.1*A.Roar+20.*A.Rear+
            15.3*A.Jar*(1.-U)+11.7*A.Recoil*U;
        // Bring the tip down last. The final section is longer because
        // it carries a pointed brush of carved leaves around the core.
        const double Drop=Ease(.21+.41*U,.723+.207*U,A.Down);
        const double Bow=FMath::Lerp(Pitch,-24.+14.4*U+2.1*U*U,Drop);
        const double Length=I==10?45.3:11.8;
        const double Low=(I>=9?13.8:7.31)-Base.Z;
        const double Floor=FMath::Atan2(Low,FMath::Sqrt(FMath::Max(.01,Length*Length-Low*Low)))/Rad;
        const double Arc=FMath::Lerp(Yaw,156.6+118.1*U-34.*U*U,Drop);
        const T Frame(Angle(FMath::Max(Bow,Floor),Arc),Base);
        C.Part(Ring[I],Frame,[I](FBench& B){TailRing(B,I);});
        Base=Frame.TransformPosition({Length,0.,0.});
    }
    C.Socket("tail",Base);
}

static void Face(FYardCreature& C,const FCritterPose& P,const FAct& A)
{
    const T& Neck=A.Neck;
    const T& Mask=A.Mask;
    C.Part("Cranium",Mask,Head);
    C.Part("Ruff",Neck,Collar);
    C.Part("Inner",Neck,[](FBench& B){Mane(B,0);});
    const T Fringe=T(Angle(2.21*A.Beat+4.5*A.Jar-3.4*A.Recoil,0.,3.6*A.Flare),V::ZeroVector)*Neck;
    C.Part("Middle",Fringe,[](FBench& B){Mane(B,1);});

    const double Blink=P.Time/4.17-FMath::FloorToDouble(P.Time/4.17);
    const double Shut=FMath::Max(Ease(.43,.77,A.Down),
        FMath::Max(.82*A.Blow,Rise(Blink,.864,.88,.886,.91)*(1.-A.Roar)));
    for(double S:{-1.,1.})
    {
        const double Ripple=Sn(P.Time*3.17+S*1.26)*A.Live;
        const double Spread=A.Flare+.046*Ripple+.11*A.Rear-.067*A.Load+.27*A.Jar-.12*A.Recoil;
        const V Mount(.51*A.Beat,7.4*S*Spread,5.6*Spread);
        const V Scale(1.,1.+.138*Spread-.084*A.Fall,1.+.052*Spread-.082*A.Fall);
        const T Fan=T(Angle(.86*Ripple+6.7*A.Jar-4.1*A.Recoil,-S*8.1*Spread,S*1.47*Spread),
            Mount,Scale)*Neck;
        C.Part(S>0.?"WingR":"WingL",Fan,[S](FBench& B){Mane(B,2,S);});
        C.Socket(S>0.?"maneR":"maneL",Fan.TransformPosition({9.1,46.4*S,10.6}));
        const T Glaze=T(Angle(-3.,S*13.,S*16.),EyeAt(S))*Mask;
        C.Part(S>0.?"EyeR":"EyeL",Glaze,Eye);
        const double Lift=16.2+5.1*A.Roar-3.6*A.Guard-3.7*A.Rage;
        C.Part(S>0.?"LidR":"LidL",T(Angle(FMath::Lerp(Lift,-29.,Shut)),V::ZeroVector)*Glaze,Lid);
        const double Twitch=Rise(Blink,.21+S*.031,.23+S*.031,.237+S*.031,.319+S*.031);
        const double Flat=FMath::Max(FMath::Max(A.Roar,A.Blow),A.Down);
        const double Swivel=11.8*Twitch*A.Live+3.1*Ripple-21.*Flat;
        const T Pinna=T(Angle(Swivel,3.1*Ripple-S*8.4*Flat,-S*13.1*Flat),{-4.,25.*S,24.})*Mask;
        C.Part(S>0.?"EarR":"EarL",Pinna,[S](FBench& B){Ear(B,S);});
    }
    C.Part("Jaw",T(Angle(-A.JawOpen),{3.3,0.,-16.9})*Mask,Jaw);
    const double Charge=A.Roar*(1.+.046*Sn(22.1*P.Time));
    C.Part("Winter",T(Angle(-6.1),V(18.4+7.6*Charge,0.,-19.3-.16*A.JawOpen),
           V(.041+.97*Charge))*Mask,Winter);
    const V Mouth=Mask.TransformPosition({40.4,0.,-18.7-.171*A.JawOpen});
    C.Socket("head",Mask.TransformPosition({7.,0.,4.}));
    C.Socket("eyes",Mask.TransformPosition({26.1,0.,8.4}));
    C.Socket("sun",Mask.TransformPosition({22.,0.,23.4}));
    C.Socket("shield",Neck.TransformPosition({23.4,-26.4,-8.1}));
    C.Socket("hand",Mouth);
    C.Socket("muzzle",Mouth);
    C.Socket("throat",Mask.TransformPosition({23.,0.,-21.3}));
}
}

void YardCreatures::Lion(FYardCreature& C,const FCritterPose& P)
{
    const YardLion::FAct A(P);
    C.Part("Body",A.Body,YardLion::Trunk);
    C.Socket("chest",A.Body.TransformPosition({34.,0.,8.}));
    YardLion::Face(C,P,A);
    for(double Side:{-1.,1.})
    {
        YardLion::Leg(C,P,A,Side,true);
        YardLion::Leg(C,P,A,Side,false);
    }
    YardLion::Tail(C,P,A);
}

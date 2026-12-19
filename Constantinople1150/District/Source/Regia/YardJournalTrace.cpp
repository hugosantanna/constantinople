#include "YardJournal.h"
#include "YardForgeTools.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/Actor.h"
#include "RHI.h"

// Fictional evidence for The Blue Knot, in the Mese street frame. All pieces
// use existing vertex-colour materials. Distances in the workshop are cm.
namespace RegiaKnot
{
using YardForge::FBench;
using YardForge::EFinish;
using YardForge::FPoint;
using YardForge::Tau;

static constexpr uint32 Indigo=0x335787,Azure=0x628bb0,Undyed=0xe1c793;
static constexpr uint32 Copper=0xd99466,Scoured=0xffc593,Oxide=0x754837;
static constexpr uint32 Iron=0x514642;

static void Eye(FBench& Work,FVector At,FVector Side,FVector Up,double Radius,uint32 Metal)
{
    TArray<FVector> Loop;
    Loop.Reserve(21);
    for(int32 I=0;I<=20;++I)
    {
        const double A=Tau*I/20.;
        Loop.Add(At+Side*FMath::Cos(A)+Up*FMath::Sin(A));
    }
    Work.Rod(Loop,Radius,Metal,EFinish::Metal,7);
}

// A flattened linen braid twists gradually under its own weight. One long
// and one short end leave each overhand knot. The pair stays attached at
// the same height even if the frayed ends have been cut to different lengths.
static void Tail(FBench& Work,FVector At,double Run,double Width,double Phase,
                 int32 Direction,uint32 Colour)
{
    constexpr int32 Steps=18;
    const bool Long=Run>18.;
    const double Swing=Long?.71:.49;
    auto Centre=[&](double T)
    {
        const double Wave=FMath::Sin(Phase+T*4.1);
        return At+FVector(Direction*(.74+Swing*Wave)*T+1.32*T*T,
            .25*T+T*(.42*FMath::Cos(Phase+T*5.4)+1.03*T),-Run*T);
    };
    auto Weft=[&](double T)
    {
        const double A=Direction*(.39*FMath::Sin(T*5.+Phase)+.64*T)+.4*FMath::Cos(Phase*.73);
        return FVector(FMath::Cos(A),FMath::Sin(A),0.);
    };
    Work.Grid(EFinish::Cloth,Steps+2,8,true,[&](int32 I,int32 J)->FPoint
    {
        const double T=FMath::Min(1.,I/double(Steps)),A=J*Tau/8.;
        const FVector D=(Centre(T+.01)-Centre(T-.01)).GetSafeNormal();
        const FVector Across=FVector::VectorPlaneProject(Weft(T),D).GetSafeNormal();
        const FVector Normal=FVector::CrossProduct(D,Across);
        const double Slub=1.+.065*FMath::Sin(13.*T+Phase);
        const double Breadth=Width*Slub*(I==0?.56:I==Steps?.78:1.);
        const double Shade=.93+.09*FMath::Cos(T*13.7+Phase)+.09*FMath::Sin(A);
        const double Tip=I>Steps?.013:1.;
        const FVector V=Centre(T)+D*(I>Steps?.1:0.)+Across*(Tip*Breadth*FMath::Cos(A))+Normal*(.16*Tip*FMath::Sin(A));
        return {V,J==0?Azure:Colour,Shade*(I<2?.74:1.)};
    });
    const FVector End=Centre(1.),Across=Weft(1.);
    for(int32 K=-1;K<=1;++K)
    {
        const double L=1.76+.69*FMath::Cos(K*1.39+Phase);
        const auto Start=End+Across*(K*Width*.51);
        Work.Rod({Start+FVector(0.,0.,.26),Start+FVector(.16*K,.12,-L*.56),
                  Start+FVector(.32*K+.1,.17,-L)},.11,K==1?Azure:Colour,EFinish::Cloth,5,{.15,.11,.026});
    }
}

static void Threads(FBench& Work)
{
    // Tools/lanes.py south_lane, Tools/neighbours.py courtyard_well.
    // Follow the fourteen actual facets of the 82 mm radius windlass.
    // The central 42 cm belong to the hauling rope. Keep both posts clear.
    static constexpr double Stations[]={-77.1,-65.8,-56.4,-44.3,-34.9,-26.5,27.2,37.8,46.1,55.8,66.5,75.7};
    static constexpr double Lengths[]={32.,26.1,39.3,34.7,29.3,36.9,31.6,40.4,28.6,33.1,38.2,26.9};
    static constexpr uint32 Dyes[]={0x3e6698,0x2c4674,0x486e96,0x304e78,0x5084a0,0x3b5486};
    static_assert(UE_ARRAY_COUNT(Stations)==12&&UE_ARRAY_COUNT(Lengths)==12);
    for(int32 I=0;I<12;++I)
    {
        const double X=Stations[I],Phase=I*2.4+.53;
        const uint32 Dye=Dyes[(I+I/4)%6];
        TArray<FVector> Loop;
        Loop.Reserve(15);
        for(int32 J=0;J<=14;++J)
        {
            const double A=Tau*J/14.;
            Loop.Emplace(X+.82*(J/14.-.5)+.22*FMath::Sin(A+Phase),
                8.53*FMath::Cos(A),8.53*FMath::Sin(A));
        }
        Work.Rod(Loop,.38,Dye,EFinish::Cloth,7);

        // A single crossing returns in front. Leave the underside of the
        // knot open to the two ends instead of stacking decorative beads.
        const FVector Tie(X,9.18,-.61);
        TArray<FVector> Knot;
        Knot.Reserve(29);
        for(int32 J=0;J<=28;++J)
        {
            const double A=.21+(Tau-.42)*J/28.;
            Knot.Add(Tie+FVector(.54*(FMath::Sin(A)+2.*FMath::Sin(2.*A)),
                .49*FMath::Sin(3.*A),.55*(FMath::Cos(A)-2.*FMath::Cos(2.*A))));
        }
        Work.Rod({Loop[0],Tie+FVector(-.5,-.38,.29),Tie+FVector(.42,-.28,.12),Loop.Last()},
            .34,Dye,EFinish::Cloth,7);
        Work.Rod(Knot,.407,Dye,EFinish::Cloth,7);
        const double Width=.61+.063*FMath::Cos(Phase);
        Tail(Work,Knot.Last(),Lengths[I],Width,Phase,-1,Dye);
        Tail(Work,Knot[0],9.1+3.2*FMath::Sin(Phase),Width*.85,Phase+.81,1,Dye);
    }
}

static void Imprint(FBench& Work,FVector Centre)
{
    // The squeezed edge of the wax is irregular. Keep the design in relief
    // on the smooth, impressed part of the face. No lettering is inferred.
    constexpr uint32 Rim=0xc44b37,Body=0xa23224,Shade=0x772522,Mark=0xd35a3d;
    constexpr double R[]={.018,1.63,1.77,1.99,2.18,2.39,2.54,2.49,2.26,.018};
    constexpr double Height[]={.61,.61,.55,.69,.72,.61,.33,.11,-.03,-.07};
    Work.Grid(EFinish::Leather,10,32,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/32.;
        const double Variation=.06*FMath::Sin(3.*A+.85)+.036*FMath::Cos(7.*A)+.022*FMath::Sin(11.*A);
        const double W=I<2?0.:Variation;
        const double Size=R[I]*(1.+W);
        const FVector Point(Size*FMath::Cos(A),Height[I]+.41*W,Size*FMath::Sin(A));
        return {Centre+Point,I<2?Body:I==2?Shade:I==3||I==4?Rim:I<7?Body:Shade,.97+W};
    });
    const FVector C=Centre+FVector(0.,.625,0.);
    auto Impress=[&](double X0,double Z0,double X1,double Z1,double Thick)
    {
        Work.Rod({C+FVector(X0,0.,Z0),C+FVector(X1,0.,Z1)},Thick,Mark,EFinish::Leather,6);
    };
    Impress(0.,-.99,0.,1.14,.133);
    Impress(-.62,-.96,.62,-.96,.124);
    Impress(-1.16,.62,1.16,.62,.113);
    Work.Pin(C+FVector(0.,0.,1.04),.191,Mark,EFinish::Leather);
    for(const int32 Side:{-1,1})
    {
        const double X=.85*Side;
        for(const int32 I:{-1,1})Impress(X,.64,X+I*.42,-.21,.078);
        Impress(X-.48,-.21,X+.48,-.21,.11);
        Work.Stud(C+FVector(X,0.,-.33),FVector(.41,.114,.19),Mark,EFinish::Leather);
    }
}

static void Tally(FBench& Work)
{
    // The folded slip dangles from the pin between the pans. Blue tie,
    // twelve short tally marks, and an impression of the balance.
    auto Face=[](double X,double Z)
    {
        // A crease runs out from under the wax. The left and right corners
        // curl in different directions where the cross tie pulls them in.
        const double Pinch=FMath::Abs(Z+12.92);
        const double Curve=.11*FMath::Sin(.77*X+.3)+.1*FMath::Cos(Z*.59)+.003*X*X+
            .042*FMath::Sin(2.3*X-1.4*Z)*FMath::Exp(-.55*Pinch)+.00045*X*X*X*Pinch;
        return FVector(X,1.69+Curve,Z);
    };
    for(int32 Fold=0;Fold<3;++Fold)
    {
        Work.Grid(EFinish::Cloth,9,17,false,[&](int32 I,int32 J)->FPoint
        {
            const double U=J/16.,V=I/8.;
            const double Edge=I==8?.041*FMath::Sin(J*3.7+Fold):0.;
            const double X=(-.5+U)*(Fold==2?11.92:11.72)+V*.21+.051*FMath::Sin(I*1.7+J*2.3);
            const double Z=-6.91-V*(Fold==2?2.32:8.04)+.034*X+.09*FMath::Sin(4.*U+V)+Edge;
            const double Turn=Fold==2?.09+.27*FMath::Sin(V*2.15):Fold==1?0.:-.24;
            const double Shadow=Fold==1&&I<3?.57:1.;
            const double Bias=Fold==2&&I==8?.79:1.;
            return {Face(X,Z)+FVector(0.,Turn,Fold==0?-.16:0.),Fold==0?0xb49058:Undyed,
                Bias*Shadow*(.91+.077*FMath::Cos(1.1*X+.28*I)+.049*FMath::Sin(1.14*I+J*1.78))};
        });
    }
    for(const int32 Side:{-1,1})
    {
        const double S=Side;
        Work.Rod({FVector(.28*S,1.22,-.63),FVector(.65*S,1.6,-3.51),
            FVector(1.07*S,1.91,-6.76),FVector(1.03*S,2.31,-8.53),
            FVector(.95*S,2.2,-9.37),FVector(.65*S,1.87,-11.9)},
            .179,Indigo,EFinish::Cloth,7);
        for(int32 J=0;J<6;++J)
        {
            const double X=S*(3.074+J*.414),Z=-10.12+.16*FMath::Sin(J*1.4);
            Work.Rod({Face(X,Z)+FVector(0.,.072,0.),Face(X+.16,Z-1.53)+FVector(0.,.072,0.)},
                .069,0x784737,EFinish::Leather,5);
        }
        // At this height the slanted fold has drifted 1.6 mm to the right.
        const double EdgeX=5.86*S+.16;
        TArray<FVector> Tie;
        for(int32 J=0;J<=11;++J)
        {
            const double T=J/11.;
            Tie.Add(Face(EdgeX*T,-12.93+.21*FMath::Sin(T*3.))+FVector(0.,.102,0.));
        }
        // Roll over each cut edge and join the other end behind the slip.
        // A turn of the free camera sees a complete lashing on the back.
        Tie.Add(Tie.Last()+FVector(.14*S,-.19,0.));
        for(int32 J=11;J>=0;--J)
        {
            const double T=J/11.;
            Tie.Add(Face(EdgeX*T,-12.93+.21*FMath::Sin(T*3.))-FVector(0.,.343,0.));
        }
        Work.Rod(Tie,.16,Indigo,EFinish::Cloth,7);
    }
    Imprint(Work,FVector(.09,1.83,-12.17));
}

static void Pan(FBench& Work,int32 Side,double Tilt)
{
    const double X=Side*19.46;
    const FVector Hinge(X,0.,X*Tilt),Foot=Hinge-FVector(0.,0.,22.75);
    Work.Stud(Hinge,FVector(1.04,.82,.94),Scoured);
    Work.Rod({Hinge+FVector(0.,-.91,0.),Hinge+FVector(0.,.92,0.)},.43,Oxide);
    Work.Pin(Hinge+FVector(0.,.9,0.),.394,Scoured);

    // A hammered, shallow pan. Roll the rim back in on the inside. Three
    // wire stays meet just below the tiny through pin at either end.
    constexpr double R[]={.03,1.78,3.52,5.28,6.42,6.84,6.99,6.97,6.79,6.67,6.23,5.15,3.48,1.79,.03};
    constexpr double Z[]={0.,0.,.34,1.02,1.88,2.47,2.66,2.85,2.94,2.69,2.05,1.28,.61,.28,.28};
    Work.Grid(EFinish::Metal,15,36,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/36.;
        // Small planishing marks change the surface normal. The same
        // waves follow the inside of the bowl to preserve its thickness.
        const double Band=FMath::Min(I,14-I);
        const double Blow=FMath::Cos(A*11.+Band*.78)+.7*FMath::Sin(A*5.+Band*.34+Side);
        const double Depth=Band>0&&Band<6?.032*Blow:0.;
        const double Radius=R[I]*(1.+.007*FMath::Sin(5.*A+.77*Side))+.57*Depth;
        const double Hammer=.95+.108*Blow;
        const uint32 Dye=I==0||I==5?Oxide:I==6||I==7||I==8?Scoured:Copper;
        return {Foot+FVector(Radius*FMath::Cos(A),Radius*FMath::Sin(A),Z[I]+Depth),Dye,Hammer};
    });
    for(int32 J=0;J<3;++J)
    {
        const double A=Tau*J/3.+Side*.38;
        const FVector Ray(FMath::Cos(A),FMath::Sin(A),0.);
        const auto Stud=Foot+6.73*Ray+FVector(0.,0.,2.47);
        const auto End=Hinge+.38*Ray-FVector(0.,0.,.71);
        Work.Pin(Stud,.514,Scoured,EFinish::Metal,8);
        Work.Rod({Stud,End},.134,0x977151,EFinish::Metal,6);
        Work.Rod({Stud,Stud+(End-Stud)*.062},.191,Oxide,EFinish::Metal,6);
    }
}

// A timber joist above the long table bears the whole assembly. The tabletop
// beam and pans remain where the baker uses them, 14 cm below this balance.
static void Scales(FBench& Work)
{
    Work.Stud(FVector(0.,0.,149.67),FVector(2.62,2.47,.77),Oxide);
    Work.Rod({FVector(0.,0.,150.6),FVector(0.,0.,147.4)},.71,Iron);
    Eye(Work,{0.,0.,144.87},{2.59,0.,0.},{0.,0.,3.27},.574,Iron);
    // The twist in the suspension is carried by the section normals, with
    // a broad colour change across each ply rather than strands in mid-air.
    Work.Grid(EFinish::Cloth,66,12,true,[](int32 I,int32 J)->FPoint
    {
        const double T=I/65.,A=J*Tau/12.;
        const double Strand=FMath::Cos(A*3.+T*15.*Tau);
        const double R=.51+.055*Strand;
        return {{R*FMath::Cos(A),R*FMath::Sin(A),10.87+T*131.55},0xb18957,.87+.18*Strand};
    });
    for(const int32 S:{-1,1})
    {
        const double Z=S==1?141.79:11.4;
        TArray<FVector> Winding;
        Winding.Reserve(37);
        for(int32 I=0;I<=36;++I)
        {
            const double A=Tau*I/9.;
            Winding.Emplace(.561*FMath::Cos(A),.561*FMath::Sin(A),Z-S*(.12+.041*I));
        }
        Work.Rod(Winding,.194,Oxide,EFinish::Metal,5);
    }

    Eye(Work,{0.,0.,7.87},{2.96,0.,0.},{0.,0.,3.67},.667,Copper);
    Work.Rod({{0.,0.,.0},{0.,0.,2.85},{0.,0.,5.13}},.77,Copper,EFinish::Metal,12,{1.04,.853,.62});
    Work.Stud(FVector(0.,0.,3.64),FVector(1.36,1.36,.57),Scoured);
    Work.Stud(FVector(0.,0.,2.82),FVector(1.18,1.18,.42),Oxide);

    constexpr double Tilt=.017;
    Work.Grid(EFinish::Metal,39,10,true,[](int32 I,int32 J)->FPoint
    {
        const double X=(I-19)*(19.47/19.),A=J*Tau/10.;
        const double Proportion=FMath::Abs(X)/19.47;
        const double Height=1.116-.65*Proportion+.17*FMath::Cos(Proportion*Tau*1.26);
        const double Depth=.69-.298*Proportion;
        return {{X,Depth*FMath::Cos(A),X*Tilt+Height*FMath::Sin(A)},
            J==2||J==3?Scoured:J==7||J==8?Oxide:Copper,.981+.052*FMath::Sin(.78*I)};
    });
    for(const int32 S:{-1,1})
    {
        Pan(Work,S,Tilt);
        for(int32 I=0;I<9;++I)
        {
            const double X=S*(2.64+1.82*I),Y=.68-.298*FMath::Abs(X)/19.47;
            const double Depth=I%3==1?.37:.22;
            Work.Rod({{X,Y,X*Tilt-Depth},{X,Y,X*Tilt+Depth}},.08,Oxide,EFinish::Metal,5);
        }
    }
    Work.Stud(FVector(0.,0.,0.),FVector(2.01,1.37,1.98),Copper,EFinish::Metal,16);
    Work.Stud(FVector(0.,1.14,0.),FVector(1.47,.62,1.47),Scoured,EFinish::Metal,16);
    Work.Stud(FVector(0.,1.57,0.),FVector(.92,.51,.92),Indigo,EFinish::Enamel,16);
    Tally(Work);
}

static FTransform Anchor(bool Baker)
{
    // Tools/street.py streetFrame. See Tools/bread.py LOT and the third
    // joist in Tools/bakehouse.py bake_shell. The well's axle is exactly
    // 2 m above the local datum of its curb, which is 21 mm below streetFrame's zero.
    constexpr double Joist=10.883*(2.5/17.-.5);
    const FVector Site=Baker?FVector(-16.533-Joist,9.47+3.548,.061+1.84):
                              FVector(-57.944,28.893,2.-.021);
    const FVector Mese=FVector(-128.,116.,-.46)+Site.RotateAngleAxis(-16.15,FVector::UpVector);
    // Angle the copper beam towards the buyer, keeping its hook on axis.
    return FTransform(FRotator(0.,Baker?145.35:163.85,0.),Mese*100.);
}

static void Make(FBench& Work,bool Baker)
{
    if(Baker)Scales(Work);
    else Threads(Work);
}
}

bool FYardJournal::VerifyTrace(FString& Report)
{
    // Validate both branches with no world, file writes or graphics device.
    for(const bool Baker:{true,false})
    {
        const auto World=RegiaKnot::Anchor(Baker);
        const FVector Bearing=Baker?FVector(-13657.008,13203.457,294.):FVector(-17562.067,15987.009,151.9);
        if(!World.TransformPosition(FVector(0.,0.,Baker?149.9:0.)).Equals(Bearing,.05))return false;
        YardForge::FBench Work;
        RegiaKnot::Make(Work,Baker);
        int32 Triangles=0,Sections=0;
        for(const auto& Part:Work.Sections)
        {
            if(Part.Points.IsEmpty())continue;
            ++Sections;
            if(Part.Points.Num()!=Part.Normals.Num()||Part.UV.Num()!=Part.Points.Num()||
               Part.Colours.Num()!=Part.Points.Num()||Part.Faces.Num()%3)return false;
            Triangles+=Part.Faces.Num()/3;
            for(const int32 Index:Part.Faces)if(!Part.Points.IsValidIndex(Index))return false;
            for(int32 I=0;I<Part.Points.Num();++I)
            {
                const FVector V=Part.Points[I];
                if(V.ContainsNaN()||Part.Normals[I].ContainsNaN())return false;
                // Respect the existing scales and the moving customer's head.
                // At the well, leave the handle, hauling rope and posts clear.
                if(Baker)
                {
                    if(FMath::Abs(V.X)>28.||FMath::Abs(V.Y)>9.||V.Z< -24.||V.Z>152.)return false;
                }
                else if(FMath::Abs(V.X)<21.5||FMath::Abs(V.X)>82.||FMath::Abs(V.Y)>14.||
                        V.Z< -48.||V.Z>10.)return false;
            }
        }
        if(Triangles<1000||Triangles>25000||Sections!=(Baker?4:1))return false;
        Report+=FString::Printf(TEXT("Blue Knot %s geometry: %d triangles in %d sections.\n"),
            Baker?TEXT("balance"):TEXT("threads"),Triangles,Sections);
    }
    return true;
}

void FYardJournal::Place(AActor& Street)
{
    if(Trace.IsValid()||Stage!=6||(Path!=1&&Path!=2)||GUsingNullRHI)return;
    const bool Baker=Path==1;
    YardForge::FBench Work;
    RegiaKnot::Make(Work,Baker);
    auto* Mesh=NewObject<UProceduralMeshComponent>(&Street);
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCastShadow(true);
    Mesh->SetCullDistance(Baker?2650.f:2120.f);
    Mesh->SetWorldTransform(RegiaKnot::Anchor(Baker));
    Work.Apply(*Mesh);
    if(Baker)
    {
        // The new copper standard catches a narrower reflection than yard
        // armour. This instance belongs exclusively to the first section.
        static_assert(int32(YardForge::EFinish::Metal)==0);
        if(auto* Surface=Cast<UMaterialInstanceDynamic>(Mesh->GetMaterial(0)))
        {
            Surface->SetScalarParameterValue(TEXT("Roughness"),.254f);
            Surface->SetScalarParameterValue(TEXT("Metallic"),.857f);
        }
    }
    Mesh->RegisterComponent();
    Trace=Mesh;
    UE_LOG(LogTemp,Display,TEXT("REGIA journal trace=%s sections=%d"),Baker?TEXT("balance"):TEXT("knot"),Mesh->GetNumSections());
}

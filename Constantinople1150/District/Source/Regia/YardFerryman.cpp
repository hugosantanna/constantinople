#include "YardCreature.h"
#include "Math/RotationMatrix.h"

// A fictional ferryman. The brass tally, broken net, painted grip and
// barbed mooring hook identify his trade from either side of the fight.
// All pieces are built once in their own joint space, in centimetres.
namespace RegiaFerryman
{
using YardForge::FBench;
using YardForge::FPoint;
using YardForge::EFinish;
using YardForge::Tau;
using EF=EFinish;
using Vec=FVector;
using Rot=FQuat;
using Joint=FTransform;
constexpr double Degree=UE_DOUBLE_PI/180.;
constexpr uint32 Salt=0xd1bf93, Bone=0xbaa679, Marrow=0x8d7353, Tooth=0xe0d1a7;
constexpr uint32 Pitch=0x15191a, Silt=0x35332a, Hollow=0x0b1012, Glow=0x9beaf3;
constexpr uint32 Sea=0x265055, Spray=0x527b73, Tar=0x132d33, Fray=0x938462;
constexpr uint32 Weed=0x45553a, Olive=0x7c804c, Wax=0x8b5c3e, Oak=0x53382a;
constexpr uint32 Rust=0x873d30, Brick=0xb3583c, Brass=0xb4884a, Edge=0xdfb46f;
constexpr uint32 Oxide=0x407066, Steel=0x727d7c, Sharp=0xb5c0b8, Cord=0xb19561;
constexpr EF Matte=EF::Timber, Metal=EF::Metal, Cloth=EF::Cloth, Hide=EF::Leather;
static const Vec Z(0,0,1), X(1,0,0), Y(0,1,0);

static double Ramp(double V,double A,double B)
{
    const double U=FMath::Clamp((V-A)/(B-A),0.,1.);
    return U*U*(3.-2.*U);
}
static Rot Bend(double Lean,double Yaw=0.,double Roll=0.)
{
    return Rot(Z,Degree*Yaw)*Rot(Y,Degree*Lean)*Rot(X,Degree*Roll);
}

// Variable elliptical sections. Row order is bottom to top, with +X at the seam.
struct FSlice
{
    double H,R,W,Dx;
    uint32 Dye;
};
static void Hull(FBench& B,EF Finish,const TArray<FSlice>& Rings,int32 N=18,double Ripple=0.)
{
    B.Grid(Finish,Rings.Num(),N,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& K=Rings[I];
        const double A=J*Tau/N;
        const double R=1.+Ripple*(.61*FMath::Cos(7.*A+.16*I)+.39*FMath::Sin(4.*A-.27*I));
        return {{K.Dx+K.R*R*FMath::Cos(A),K.W*R*FMath::Sin(A),K.H},K.Dye,
            .955+.05*FMath::Sin(3.*A-.61*I)+.035*FMath::Sin(19.*A+2.*I)};
    });
}
static void Ring(FBench& B,Vec Origin,Vec U,Vec V,double Width,uint32 Dye,EF Finish=Metal,int32 N=16)
{
    TArray<Vec> Loop;
    for(int32 I=0;I<=N;++I)
    {
        const double A=Tau*I/N;
        Loop.Add(Origin+U*FMath::Cos(A)+V*FMath::Sin(A));
    }
    B.Rod(Loop,Width,Dye,Finish,6);
}
static void Coin(FBench& B,Vec At,double R,bool Pierced)
{
    // Worn stamped counter, rope eye and a spark-catching raised rim.
    B.Stud(At,{.27,R,R},Brass,Metal,10);
    Ring(B,At+X*.17,Y*(R*.87),Z*(R*.87),.115,Edge,Metal,12);
    if(Pierced)Ring(B,At+Z*(R+.035),Y*.46,Z*.52,.19,Brass,Metal,9);
    B.Rod({At+Vec(.29,-.54*R,-.21*R),At+Vec(.29,.0,.51*R),At+Vec(.29,.54*R,-.21*R)},
          .12,Oxide,Metal,5);
    B.Rod({At+Vec(.29,-.41*R,-.38*R),At+Vec(.29,.41*R,-.38*R)},.1,Edge,Metal,5);
}

// A salt-stained skull, with separate arches, hollow orbital floors and
// an independently hinged jaw. The tiny light sits inside a much larger socket.
static void Skull(FBench& B)
{
    Hull(B,Matte,{
        {-5.8,1.,1.,-3.,Marrow},{-5.2,6.8,5.5,-2.4,Marrow},{-3.4,8.,6.2,-2.2,Bone},
        {-.4,8.4,6.7,-1.9,Marrow},{2.7,9.45,7.65,-1.4,Bone},{5.8,10.12,8.1,-1.2,Salt},
        {8.6,9.82,7.9,-1.34,Bone},{11.,7.34,6.34,-1.4,Bone},{12.4,4.,3.9,-1.1,Marrow},
        {12.96,.12,.12,-1.1,Salt}},26,.025);
    Hull(B,Matte,{
        {-6.45,2.55,3.,6.45,Marrow},{-5.4,3.,4.6,6.34,Salt},{-3.08,3.02,4.05,5.97,Bone},
        {-1.26,2.6,3.95,5.13,Marrow},{1.2,2.,3.7,4.87,Marrow}},18,.042);
    for(double S:{-1.,1.})
    {
        B.Stud({7.15,3.82*S,1.54},{1.48,3.12,3.15},Hollow,Hide,13);
        B.Stud({8.44,3.51*S,1.36},{.31,1.04,1.13},Oxide,EF::Enamel,10);
        B.Stud({8.71,3.53*S,1.45},{.21,.52,.69},Glow,EF::Ice,10);
        B.Rod({{8.27,.39*S,3.05},{9.23,1.72*S,3.69},{8.82,4.46*S,4.57},
               {7.33,6.15*S,4.18},{5.96,7.01*S,3.03},{5.91,6.86*S,.64},
               {7.2,5.72*S,-.71},{8.58,3.97*S,-1.32},{8.91,2.09*S,-.83}},
               1.,Salt,Matte,10,{1.45,1.35,1.15,1.27,1.07,1.4,1.58,1.01,.54});
        // Zygomatic bridge over the deep hollow at the temple.
        B.Rod({{7.74,4.89*S,-1.29},{5.35,7.35*S,-.3},{1.72,7.44*S,.14},{-.71,6.57*S,-.5}},
               .81,Bone,Matte,8,{1.27,1.09,.69,.88});
        B.Rod({{7.,5.1*S,-2.},{7.03,4.44*S,-3.48},{7.75,3.62*S,-4.79}},
               .92,Bone,Matte,7,{1.34,.97,.73});
        B.Rod({{8.95,.36*S,3.66},{9.82,.65*S,1.79},{10.17,.69*S,.02},
               {9.4,1.83*S,-2.9},{9.04,1.31*S,-4.02}},.5,Bone,Matte,8,
               {1.04,.91,.57,.46,.49});
        B.Stud({9.02,.6*S,-2.26},{.55,.86,1.66},Hollow,Hide,8);
    }
    B.Rod({{9.62,0.,-3.86},{9.85,0.,-2.49},{10.02,0.,-.95}},.19,Marrow,Matte,5);
    B.Stud({6.21,0.,-7.12},{2.53,4.65,2.46},Hollow,Hide,10);
    for(int32 I=-5;I<=5;++I)
    {
        if(I==3||I==-5)continue;
        const double H=I==-3?.97:I==2?.48:.71;
        B.Stud({9.02-.103*I*I,.91*I,-6.1-H*.64},{.55,.478,1.19*H},I==-1?Salt:Tooth,Matte,6);
    }
    // A torn red cap, identifying knot on the left temple, verdigris token.
    Hull(B,Cloth,{{6.,10.03,8.19,-1.04,Pitch},{6.54,10.57,8.69,-1.08,Rust},
        {7.35,10.76,8.86,-1.13,Brick},{7.86,10.47,8.64,-1.2,Rust},
        {8.56,10.29,8.53,-1.24,Wax},{9.31,9.61,8.12,-1.36,Rust},
        {11.19,8.59,7.62,-1.81,Rust},{13.07,6.54,5.42,-2.62,0x692f26},
        {14.12,4.24,2.15,-3.85,Rust},{14.41,.12,.12,-4.32,Pitch}},30,.035);
    Ring(B,{-1.,0.,6.62},{10.52,0.,.33},{0.,8.76,-.41},.23,Cord,Cloth,29);
    // With the seam worn away the wrapped lower edge exposes a thin line of waxed flax.
    Ring(B,{-1.04,0.,7.13},{10.85,0.,.24},{0.,9.1,-.32},.29,Rust,Cloth,28);
    for(int32 I=0;I<13;++I)
    {
        const double A=I*Tau/13.+.31;
        B.Rod({{-1.06+10.66*FMath::Cos(A),8.91*FMath::Sin(A),7.32},
               {-1.18+10.38*FMath::Cos(A+.04),8.61*FMath::Sin(A+.04),8.18}},
              .121,I%3?0x95503a:Fray,Cloth,4);
    }
    B.Stud({-.5,-8.72,7.25},{2.61,1.57,1.64},Rust,Cloth,10);
    B.Rod({{-1.01,-8.54,7.09},{-2.34,-9.36,4.28},{-3.,-9.4,.33},{-2.27,-9.61,-1.32}},
          .85,Brick,Cloth,7,{1.63,1.12,.8,.05});
    B.Rod({{-1.17,-8.72,7.21},{-5.77,-8.44,4.91},{-7.88,-7.62,.26},
           {-9.57,-7.29,-2.91},{-10.33,-7.51,-7.22},{-12.01,-7.74,-9.83}},
           1.,Rust,Cloth,7,{1.41,1.46,1.33,1.13,.89,.08});
    // Fine fracture through the temple.
    B.Rod({{2.11,7.17,5.97},{2.64,7.37,5.24},{2.29,7.47,4.38},
           {3.07,7.28,3.54},{3.16,7.11,2.94}},.13,Silt,Matte,5);
    Coin(B,{9.98,-.21,8.72},1.36,false);
    Ring(B,{.2,7.96,-1.49},Y*1.34,Z*2.3,.24,Brass,Metal,14);
    B.Rod({{6.79,-3.02,5.15},{8.93,-2.7,5.46},{8.88,-2.96,5.88},
           {8.66,-2.53,6.61}},.12,Silt,Matte,5);
}

static void Jaw(FBench& B)
{
    // Coordinates use the skull's hinge as their origin.
    for(double S:{-1.,1.})
        B.Rod({{0.,5.9*S,0.},{.01,5.67*S,-.65},{.43,5.5*S,-3.59},{1.4,5.7*S,-6.24},
               {5.1,4.84*S,-7.93},{7.04,3.26*S,-8.63},{8.32,1.6*S,-8.81},{8.51,0.,-8.87}},
               .95,Bone,Matte,8,{.71,1.05,1.01,1.19,1.03,1.01,1.11,1.18});
    for(int32 I=-4;I<=4;++I)
    {
        if(I==-2||I==4)continue;
        B.Stud({8.4-.112*I*I,.89*I,-7.57+.015*I*I},{.5,.46,I==2?.41:.83},Salt,Matte,6);
    }
}

static void Thorax(FBench& B)
{
    // Dark wet underlayer inside the ribs. Leave the sternum and clavicles exposed.
    Hull(B,Hide,{{0.,8.1,11.,0.,Pitch},{12.,8.9,11.9,-.44,Tar},{24.,8.2,10.7,-1.,Silt},
        {36.,8.68,13.22,-1.2,Hollow},{48.,8.32,14.57,-1.19,Hollow},
        {56.,7.,12.62,-1.3,Pitch},{60.,4.32,6.45,-.27,Hollow}},18,.06);
    for(int32 I=0;I<7;++I)
    {
        const double U=I/6.,H=49.4-U*22.91;
        const double W=15.+2.53*FMath::Sin(U*UE_DOUBLE_PI)-2.5*U;
        const double D=9.7+1.12*FMath::Sin(U*UE_DOUBLE_PI)-1.89*U;
        for(double S:{-1.,1.})
        {
            const bool Broken=(I==4&&S<0.)||(I==6&&S>0.);
            TArray<Vec> Bones;
            TArray<double> Sizes;
            for(int32 J=0;J<=11;++J)
            {
                const double T=J/11.,A=.092+T*2.28+(Broken?.42:0.);
                // The upper hoops rise toward the spine. Lower costal
                // cartilage turns up under the sternum before breaking away.
                const double Arch=(1.77-6.91*U)*FMath::Sin(T*2.98)+5.26*T;
                const double Lip=Ramp(U,.44,1.)*(2.61-3.02*Ramp(T,.0,.34));
                Bones.Add({-.21+D*FMath::Cos(A),S*W*FMath::Sin(A),
                           H+Arch+Lip+S*(.23+.26*FMath::Sin(3.41*I))});
                Sizes.Add((1.12-.22*U)*(Broken&&J==0?.26:1.-.19*FMath::Sin(3.1*T)));
            }
            B.Rod(Bones,1.,I%3==0?Salt:Bone,Matte,7,Sizes);
        }
    }
    Hull(B,Matte,{{27.,.5,.62,8.22,Marrow},{33.,.98,1.66,8.98,Bone},
        {42.,.99,1.91,9.75,Bone},{49.,1.42,2.23,9.34,Salt},
        {52.,1.09,3.72,8.79,Bone},{53.47,.67,2.04,8.58,Marrow}},12,.075);
    for(double S:{-1.,1.})
    {
        B.Rod({{8.81,1.49*S,52.2},{8.07,4.01*S,53.},{7.64,9.24*S,54.15},
               {4.4,14.98*S,55.26},{2.53,19.5*S,55.97}},1.41,Bone,Matte,9,
               {1.78,1.17,1.32,1.27,1.93});
    }
    for(int32 I=0;I<6;++I)
        B.Stud({.66+I*.65,.16*FMath::Sin(2.*I),56.+I*2.51},{4.08-.17*I,4.49-.22*I,1.92},
               I%2?Bone:Marrow,Matte,10);
    // A split wool coat. Individual hem loops follow the folds all the way
    // from the torn waistband, over the collar and around the shoulder blades.
    const FSlice Coat[]={{4.9,11.9,16.9,-.8,Pitch},{10.,12.1,16.9,-.65,Tar},
        {17.8,11.9,16.3,-.37,Sea},{25.3,12.3,16.9,-.42,Sea},{34.9,13.1,19.44,-.26,Tar},
        {42.44,14.08,20.91,-.39,Sea},{50.,14.,22.42,-.5,Sea},{55.,13.12,23.7,-.5,Spray},
        {59.99,10.28,18.91,-.43,Sea},{62.,8.31,12.44,-.76,Tar},{64.26,7.19,8.93,-.7,Sea}};
    constexpr int32 Count=UE_ARRAY_COUNT(Coat);
    const double Opening[]={.04,.21,.43,.62,.69,.77,.66,.59,.74,.83,1.12};
    auto Fold=[&](int32 I,double U,double Raise)
    {
        const auto& K=Coat[I];
        const double A=Opening[I]+(Tau-2.*Opening[I])*U+.074*FMath::Sin(.64*I);
        const double Frill=.59*FMath::Sin(14.*A+I*.31)+.32*FMath::Sin(7.*A+I*.82);
        return Vec(K.Dx+(K.R+Frill+Raise)*FMath::Cos(A),(K.W+Frill+Raise)*FMath::Sin(A),
            K.H+FMath::Sin(3.*A+I*.51)*(I==Count-1?2.4:.55));
    };
    B.Grid(Cloth,Count,45,false,[&](int32 I,int32 J)->FPoint
    {
        return {Fold(I,J/44.,0.),Coat[I].Dye,.87+.12*FMath::Cos(J*1.91+I*.71)+.08*FMath::Sin(J+I*.44)};
    });
    for(int32 Side=0;Side<2;++Side)
    {
        TArray<Vec> Hem,Stitch;
        for(int32 I=0;I<Count;++I)
        {
            Hem.Add(Fold(I,double(Side),0.));
            Stitch.Add(Fold(I,Side?.978:.022,.26));
        }
        B.Rod(Hem,.51,Fray,Hide,6);
        B.Rod(Stitch,.197,Oxide,Cloth,5);
        for(int32 I=2;I<=8;I+=2)
        {
            const Vec At=Fold(I,double(Side),.45);
            Ring(B,At,Y*.56,Z*.59,.16,Brass,Metal,8);
        }
    }
    // Doubled coil of old hemp emerging from under the cowl.
    B.Rod({{-11.,-7.1,48.},{-14.87,-4.,44.},{-14.7,.7,36.},
           {-12.76,7.,26.},{-8.46,14.68,17.},{-3.98,16.2,11.}},1.27,Cord,Cloth,8);
    B.Rod({{-10.91,-9.14,48.},{-14.31,-6.22,44.},{-14.69,-1.77,36.},
           {-12.8,4.76,26.},{-9.91,12.79,17.},{-6.62,15.61,11.}},1.07,Fray,Cloth,7);
    // Split cowl, heavier on one shoulder and edged in old madder.
    auto Cape=[&](double U,double T)
    {
        const double A=.61+5.063*U;
        const double Pleat=1.24*FMath::Sin(A*11.+T*.5)+.75*FMath::Sin(A*5.+T*.93);
        const double W=8.86+18.51*FMath::Sin(T*1.78)+Pleat;
        const double R=8.35+8.17*FMath::Sin(T*1.48)+.73*Pleat;
        return Vec(-1.68+R*FMath::Cos(A),W*FMath::Sin(A),
            68.83-20.*T+T*(3.84*FMath::Sin(A)-8.*(1.-FMath::Cos(A))*.5)+.52*Pleat);
    };
    B.Grid(Cloth,7,51,false,[&](int32 I,int32 J)->FPoint
    {
        return {Cape(J/50.,1.-I/6.),I==0?Rust:I==1?0x234347:I==5?Spray:Sea,
                .9+.11*FMath::Sin(J*.62+I*.32)+.069*FMath::Cos(4.76*J)};
    });
    for(double T:{.931,1.})
    {
        TArray<Vec> Path;
        for(int32 J=0;J<=50;++J)Path.Add(Cape(J/50.,T));
        B.Rod(Path,T==1.?.47:.22,T==1.?Fray:Rust,Cloth,6);
    }
    // A fragment of fishing net caught in the left shoulder clasp.
    // One broken corner hangs lower, with lead sinkers along the salvage.
    auto Knot=[&](int32 Row,int32 Column)
    {
        const double U=.487+(Column+(Row%2)*.48)*.053;
        const double T=.245+.102*Row+.017*FMath::Sin(2.74*Column);
        const Vec At=Cape(U,T);
        return At+Vec(-.41,-.5,.57)+Vec(.0,.0,Row==7&&Column>3?-5.4:.0);
    };
    for(int32 I=0;I<7;++I)for(int32 J=0;J<6;++J)
    {
        if(J==0&&I>4)continue;
        const int32 K=J+((I%2)?1:-1);
        const Vec P=Knot(I,J);
        B.Rod({P,Knot(I+1,J)},.188,0x8d7858,Cloth,5);
        if(K>=0&&K<6)B.Rod({P,Knot(I+1,K)},.136,0xb49a6a,Cloth,5);
        if((I+J)%3==0)B.Pin(P,.43,Fray,Cloth,5);
        if(I==6)B.Stud(Knot(7,J),{.84,.86,1.36},J==4?Oxide:Steel,Metal,6);
    }
    TArray<Vec> Line;
    for(int32 J=0;J<6;++J)Line.Add(Knot(0,J));
    B.Rod(Line,.45,Cord,Cloth,7);
    for(double U:{.0,1.})
    {
        TArray<Vec> EdgeCord;
        for(int32 I=0;I<=6;++I)EdgeCord.Add(Cape(U,I/6.));
        B.Rod(EdgeCord,.65,Fray,Cloth,7);
    }
    for(double S:{-1.,1.})
    {
        const Vec At(11.52,13.2*S,53.53+2.*S);
        B.Stud(At,{1.29,3.4,3.61},Oxide,Metal,13);
        Coin(B,At+Vec(1.12,0.,0.),2.72,false);
    }
    B.Rod({{12.28,-12.88,50.93},{12.49,-9.71,48.5},{12.22,-4.34,47.41},
           {11.58,-1.54,47.29},{11.97,5.66,49.72},{12.36,12.51,55.23}},
           .44,Edge,Metal,6);
    // Matted fibres on the exposed side of the cowl.
    for(int32 I=0;I<5;++I)
    {
        const Vec A=Cape(.905+.017*I,.963);
        B.Rod({A,A+Vec(.2,-.63,-1.76),A+Vec(1.51,-1.4,-3.9-I),
            A+Vec(.44,-1.19,-6.-.87*I)},.32,I%2?Olive:Weed,Cloth,5,{.67,.52,.41,.03});
    }
}
static void Waist(FBench& B)
{
    Hull(B,Cloth,{{-10.,9.87,14.52,0.,Tar},{-4.,12.4,17.6,.1,Sea},{1.7,12.8,18.06,-.13,Tar},
                  {9.,12.91,17.43,.2,Sea},{15.,11.54,15.84,.2,Tar}},22,.052);
    Hull(B,Hide,{{4.3,13.22,18.39,.23,Oak},{5.,13.81,18.67,.2,Rust},
        {9.2,13.78,18.16,.15,Wax},{13.5,13.01,17.84,.12,Rust},{14.,12.53,17.22,.08,Pitch}},26);
    // Three strands of twisted hemp around the whole belt.
    for(int32 Strand=0;Strand<3;++Strand)
    {
        TArray<Vec> Path;
        for(int32 I=0;I<=100;++I)
        {
            const double A=I*Tau/100.,Twist=14.*A+Strand*Tau/3.;
            const double Horizon=.73*FMath::Cos(Twist);
            Path.Emplace((14.31+Horizon)*FMath::Cos(A),(18.91+Horizon)*FMath::Sin(A),
                9.29+1.91*FMath::Sin(A+.55)+.73*FMath::Sin(Twist));
        }
        B.Rod(Path,.71,Strand==1?Cord:Fray,Cloth,5);
    }
    B.Stud({14.43,1.12,9.36},{1.32,5.63,4.76},Oxide,Metal,12);
    Ring(B,{15.18,1.12,9.36},Y*5.09,Z*4.27,.62,Brass);
    Coin(B,{15.59,1.12,9.36},2.99,false);
    for(double S:{-1.,1.})
    {
        B.Rod({{14.74,4.26*S,10.9},{14.91,7.32*S,8.63},{14.52,9.43*S,4.1},{12.53,13.18*S,2.24}},
              .76,S<0.?Cord:Rust,Cloth,6);
        Ring(B,{12.41,12.99*S,1.45},Y*1.62,Z*1.76,.48,Brass,Metal,11);
    }
    for(int32 I=0;I<4;++I)
    {
        const double A=1.73+.37*I;
        B.Pin({13.73*FMath::Cos(A),18.56*FMath::Sin(A),6.32},.51,Brass,Metal,6);
    }
}

// A swinging purse of tally counters and loose pieces of weed.
static void Tally(FBench& B)
{
    for(int32 I=0;I<3;++I)
    {
        const double Offset=(I-1)*3.36,Depth=6.67+I*3.45;
        B.Rod({{0.,0.,.82},{1.69,.5*Offset,-2.76},{1.23,Offset,-Depth}},.35,Cord,Cloth,6);
        Coin(B,{1.36,Offset,-Depth-2.05},1.93+I*.24,true);
    }
}
static void Kelp(FBench& B)
{
    for(int32 I=0;I<4;++I)
    {
        const double H=10.+5.29*I;
        B.Grid(Cloth,10,4,false,[&](int32 J,int32 K)->FPoint
        {
            const double U=1.-J/9.,A=I*2.167+.33*J;
            const double Half=(.41+.75*FMath::Sin(U*2.74))*((K-1.5)/1.5);
            return {{1.12*FMath::Sin(A*2.4)+Half*FMath::Cos(A),
                    U*(I-1.5)*2.02+Half*FMath::Sin(A),-U*H+.4*FMath::Cos(3.*J+I)},
                    I%2?Olive:Weed,K==0?.68:1.};
        });
    }
}

// Skirt panels sweep away from the leading thigh. The back hangs almost
// to the calves. Each narrow gore is free to trail a different distance.
static void Tails(FBench& B,double S,bool Back)
{
    constexpr int32 N=13;
    auto At=[&](double U,double T)
    {
        const double A=S*(Back?1.45+1.777*U:.034+1.537*U);
        const double Phase=2.51*A+S;
        const double L=Back?47.1+5.43*FMath::Sin(Phase):35.9-9.*FMath::Cos(Phase*2.);
        const double Torn=FMath::Sin(37.*A)+.53*FMath::Sin(14.*A-1.);
        const double Pleat=FMath::Cos(A*16.+T*.25)*1.88+FMath::Sin(7.*A-T*.55);
        return Vec((13.85+11.46*T+T*Pleat)*FMath::Cos(A)-T*1.68,
                   (17.42+8.3*T+T*Pleat)*FMath::Sin(A),
                   5.-T*(L+6.6*T*T*T*Torn));
    };
    B.Grid(Cloth,7,N,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=J/(N-1.),T=1.-I/6.;
        return {At(S>0.?U:1.-U,T),I==0?Fray:I==1?Tar:Back?0x20393e:Sea,
                .86+.13*FMath::Sin(J*1.8+I*.31)+.07*FMath::Sin(J*3.-I*.52)};
    });
    if(!Back)
    {
        for(double U:{0.,.0833})
        {
            TArray<Vec> Seam;
            for(int32 I=0;I<=6;++I)Seam.Add(At(U,I/6.));
            B.Rod(Seam,U==0.?.39:.26,U==0.?Cord:Rust,Cloth,5);
        }
    }
    for(int32 I=1;I<N-1;I+=3)
    {
        const Vec End=At(I/(N-1.),1.);
        B.Rod({End,End+Vec(-1.,S*.44,-2.3),End+Vec(-.93,S*.1,-5.4)},
              .32,I%2?Fray:Weed,Cloth,5,{.55,.35,.04});
    }
}

static void UpperArm(FBench& B,double S)
{
    // The cloth opens at the inside of the elbow. A shoulder cuff makes
    // a deliberate dark seam when the elbow rolls under the pole.
    Hull(B,Cloth,{{-4.,4.2,4.87,0.,Tar},{.1,8.7,8.3,0.,Sea},
        {5.,8.11,8.71,.15,Spray},{11.,6.64,7.22,.46,Sea},{15.7,7.4,7.68,.8,Tar},
        {17.31,7.02,7.47,.83,Sea},{22.4,6.33,6.78,.41,Tar},{23.11,5.,5.43,.1,Pitch}},18,.088);
    B.Band(11.56,7.89,2.36,Rust,Hide,14);
    B.Band(12.69,8.01,.52,Brass,Metal,14);
    B.Turn({{18.,.74,Marrow},{22.,1.45,Bone},{27.41,1.26,Salt},
            {30.82,2.19,Bone},{32.03,2.28,Marrow}},Matte,10);
    B.Stud({0.,0.,32.},{2.98,3.48,2.86},Bone,Matte,9);
    B.Grid(Cloth,4,19,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/19.,T=1.-I/3.,R=6.98+.87*FMath::Sin(7.*A+T*.41)+T*.23;
        const double Tear=2.51*FMath::Sin(8.*A)+2.14*FMath::Cos(4.*A)+1.46*FMath::Sin(A);
        return {{R*FMath::Cos(A),R*FMath::Sin(A),16.3+(1.-T)*(8.5+Tear)},I==3?Fray:Sea};
    });
    if(S<0.)
    {
        B.Stud({0.,.13,3.6},{8.89,9.08,8.46},Oxide,Metal,13);
        Ring(B,{0.,0.,5.51},X*8.72,Y*8.98,.64,Brass,Metal,18);
        for(int32 I=0;I<8;++I)
        {
            const double A=I*Tau/8.;
            B.Pin({8.66*FMath::Cos(A),8.89*FMath::Sin(A),3.81},.61,Edge,Metal,6);
        }
    }
}
static void Forearm(FBench& B)
{
    // Radius and ulna turn toward one another just above the wrapping.
    B.Rod({{-.3,-1.63,0.},{-.58,-1.75,3.43},{-.66,-1.43,14.5},
           {-.39,-.76,21.31},{.06,-.59,27.24}},1.,Bone,Matte,8,{2.32,1.43,.96,1.08,1.39});
    B.Rod({{.77,1.86,.3},{1.2,2.02,4.},{.87,1.93,12.3},
           {.28,1.44,19.89},{0.,.68,28.43}},1.,Salt,Matte,8,{1.74,1.23,.96,1.1,1.56});
    B.Turn({{16.,2.18,Pitch},{16.45,3.71,Oak},{17.6,3.83,Wax},
            {20.91,3.38,Rust},{24.32,3.17,Oak},{26.67,3.46,Pitch},{27.48,2.01,Wax}},Hide,13);
    B.Band(17.36,3.96,1.22,Brass,Metal,13);
    B.Band(25.44,3.66,.91,Oxide,Metal,13);
    TArray<Vec> Wrap;
    for(int32 I=0;I<=25;++I)
    {
        const double T=I/25.,A=T*3.*Tau,R=3.85-.5*T;
        Wrap.Add({R*FMath::Cos(A),R*FMath::Sin(A),18.1+6.62*T});
    }
    B.Rod(Wrap,.38,Cord,Cloth,5);
    B.Stud({0.,0.,28.16},{2.22,2.26,2.65},Marrow,Matte,8);
}

// +Z is the shaft, +X the palmar side away from the timber. Faces and
// knuckles share a wrist pivot so the pole cannot swim in the hands.
static void Fingers(FBench& B,double S)
{
    B.Stud({3.92,0.,-.63*S},{1.55,2.87,4.01},Wax,Hide,10);
    B.Stud({5.48,-.33,-1.06*S},{2.09,2.29,2.76},Silt,Hide,9);
    for(int32 I=0;I<4;++I)
    {
        const double H=S*(I*1.61-2.7);
        const Vec Tip(-3.04,.82+.22*I,H-.31*S);
        const Vec Knuckle(2.45,3.06,H);
        B.Rod({{4.53,-.33,.57*H-.63*S},{4.05,1.58,H},Knuckle},
              .69,Bone,Matte,7,{.57,.64,.81});
        B.Rod({Knuckle,{.23,3.51,H},{-1.91,3.06,H-.13*S},Tip,Tip+Vec(.12,-.53,.0)},
              .68,I%2?Bone:Salt,Matte,7,{.82,.67,.73,.62,.31});
        B.Pin(Knuckle,.89,Marrow,Matte,7);
    }
    B.Rod({{4.01,-1.03,.44*S},{2.64,-2.67,2.45*S},{-.06,-3.59,3.41*S},
           {-1.91,-2.51,3.08*S},{-2.62,-1.15,2.2*S}},
           .81,Salt,Matte,7,{1.19,1.08,.87,.79,.46});
    B.Rod({{5.26,-2.04,-2.75*S},{5.51,-.21,-2.35*S},{5.12,2.04,-2.14*S}},
          .28,Rust,Hide,6);
}

static void Thigh(FBench& B)
{
    Hull(B,Cloth,{{-3.74,5.97,6.4,0.,Pitch},{2.,8.58,8.33,0.,Tar},
        {12.63,8.69,8.16,.65,0x42413a},{23.44,7.3,7.46,.9,0x312f2e},
        {28.89,7.13,6.89,.79,Pitch},{32.34,7.7,7.21,.48,0x51473d},
        {36.71,6.36,6.4,.29,Oak},{40.89,4.49,4.76,0.,Pitch}},16,.071);
    B.Band(36.45,6.62,2.73,Wax,Hide,14);
    B.Stud({0.,0.,42.23},{5.24,4.7,4.86},Marrow,Matte,10);
    B.Stud({4.27,0.,42.57},{1.78,3.57,4.03},Bone,Matte,9);
}
static void Shin(FBench& B,double S)
{
    B.Rod({{.71,-1.24*S,.16},{1.06,-1.12*S,3.98},{1.72,-.88*S,12.08},
           {1.11,-.66*S,27.78},{1.21,-1.57*S,40.24}},1.,Bone,Matte,8,
           {3.68,2.15,1.43,1.23,1.87});
    B.Rod({{-.56,2.9*S,2.},{-.96,2.77*S,8.},{-.62,2.43*S,27.6},{-.21,2.28*S,41.}},
           1.,Marrow,Matte,7,{1.29,.81,.71,1.24});
    Hull(B,Hide,{{13.45,3.16,3.37,.11,Pitch},{14.03,6.02,5.72,-.81,Wax},
        {17.89,5.37,5.17,-.65,Oak},{23.66,4.71,4.88,-.48,Oak},
        {30.41,4.27,4.24,-.28,Pitch},{35.43,4.74,4.64,.16,Wax},
        {39.76,4.18,4.12,.1,Silt},{41.31,4.01,4.11,-.1,Pitch}},14,.058);
    B.Band(15.58,6.16,1.96,Rust,Hide,15);
    B.Band(31.31,4.83,3.16,Silt,Hide,13);
    B.Band(35.46,5.02,1.14,Brass,Metal,13);
    for(double Yaw:{0.,UE_DOUBLE_PI})
    {
        TArray<Vec> Laces;
        for(int32 I=0;I<=20;++I)
        {
            const double A=I*Tau/10.+Yaw,R=6.1-.079*I;
            Laces.Emplace(R*FMath::Cos(A)-.4,R*FMath::Sin(A),17.36+.74*I);
        }
        B.Rod(Laces,.32,Cord,Cloth,5);
    }
}
static void Shoe(FBench& B)
{
    // Anchor at the ankle, with the outside of the sole exactly eight cm below it.
    Hull(B,Hide,{{-7.97,.41,.26,5.,Pitch},{-7.97,13.84,5.42,6.47,Pitch},
        {-6.42,14.02,5.71,6.48,Silt},{-5.78,14.12,5.86,6.48,Wax},
        {-4.11,14.07,5.7,6.41,Oak},{-2.22,13.21,5.65,5.81,Oak},
        {-.07,9.81,5.38,2.69,0x483a32},{3.66,5.81,4.72,-.43,Pitch},
        {6.,5.47,4.71,-.53,Oak}},16);
    B.Band(3.47,5.84,1.47,Wax,Hide,15);
    B.Rod({{7.51,-5.07,-4.95},{6.55,-4.51,-.52},{6.23,0.,.97},
           {6.55,4.51,-.52},{7.51,5.07,-4.95}},.47,Fray,Cloth,6);
}

static void Gaff(FBench& B)
{
    // The pike catches a line on the return. Bark grain follows the timber
    // all the way to the socket, including the exposed strip between grips.
    B.Turn({{-61.,.27,Oak},{-60.,1.59,Wax},{-42.,1.93,Oak},{-12.56,1.97,Wax},
        {7.17,1.92,0x735334},{47.,1.87,Wax},{79.,1.91,0x71442b},{104.,1.78,Wax},
        {123.,1.68,Oak},{139.,1.49,Marrow}},Matte,16);
    B.Turn({{-62.9,.13,Silt},{-62.1,1.41,Steel},{-60.27,2.42,Silt},{-56.32,2.39,Oxide},
        {-55.98,2.05,Brass},{-44.76,2.05,Steel},{-44.,2.18,Silt}},Metal,12);
    B.Band(-44.42,2.35,1.22,Brass,Metal,14);
    for(double H:{0.,44.,89.})
    {
        B.Wrap(H-8.66,H+8.49,2.22,H==44.?Silt:Rust,Fray,5);
        for(double D:{-8.88,8.71})B.Band(H+D,2.31,.66,Brass,Metal,13);
    }
    B.Wrap(114.41,124.72,2.11,Rust,Cord,5);
    B.Turn({{123.,1.75,Silt},{123.48,2.62,Oxide},{125.,2.51,Brass},
            {126.,2.21,Steel},{133.98,2.37,Silt},{136.07,2.48,Steel},
            {138.43,1.96,Sharp},{140.,1.41,Oxide},{141.,.25,Silt}},Metal,14);
    B.Band(132.,2.78,1.83,Brass,Metal,14);
    // A forged diamond-section spike, with an offset spine.
    auto Prong=[&](double H,double W,double Dz)
    {
        return Vec(Dz,W,H);
    };
    constexpr double Stalk[]={136.,139.02,142.14,145.11,153.42,160.};
    constexpr double Width[]={1.44,2.27,3.67,3.18,1.68,.04};
    constexpr double Ridge[]={1.45,1.11,.94,.85,.58,.03};
    for(int32 I=0;I<4;++I)
    {
        B.Grid(Metal,6,3,false,[&](int32 J,int32 K)->FPoint
        {
            const double A=Tau*I*.25,T=K==0?.0:K==1?.86:1.;
            const double D=FMath::Lerp(FMath::Cos(A),FMath::Cos(A+Tau*.25),T);
            const double W=FMath::Lerp(FMath::Sin(A),FMath::Sin(A+Tau*.25),T);
            return {Prong(Stalk[J],Width[J]*W,Ridge[J]*D),K==2?Sharp:K==1?Steel:Oxide};
        });
    }
    // Hammered return lip, distinct inner cutting edge and oxidised back.
    const Vec Curve[]={{.45,0.,134.13},{4.88,0.,136.11},{9.21,0.,137.41},
        {14.73,0.,136.29},{18.71,0.,132.36},{19.28,0.,127.65},
        {17.6,0.,121.71},{13.89,0.,116.41}};
    const double Flare[]={2.38,2.55,2.88,3.19,3.1,2.51,1.48,.05};
    auto Hook=[&](int32 I,double D,double W)
    {
        const Vec T=(Curve[FMath::Min(I+1,7)]-Curve[FMath::Max(I-1,0)]).GetSafeNormal();
        const Vec EdgeAt(-T.Z,0.,T.X);
        return Curve[I]+Flare[I]*(D*EdgeAt+Y*(W*.48));
    };
    for(double S:{-1.,1.})
    {
        B.Grid(Metal,8,6,false,[&](int32 I,int32 J)->FPoint
        {
            const int32 K=S<0.?J:5-J;
            constexpr double Radius[]={-1.,-.69,.02,.78,1.,1.};
            constexpr double Height[]={0.,.61,1.,.78,.44,0.};
            return {Hook(I,Radius[K],S*Height[K]),K==0||K==1?Sharp:K==2?Steel:K==3?Oxide:Silt};
        });
    }
    for(int32 I=1;I<5;++I)
    {
        const Vec At=Hook(I,.04,1.);
        for(double S:{-1.,1.})
            B.Pin({At.X,S*At.Y,At.Z},.41,I==2?Sharp:Brass,Metal,6);
    }
    B.Rod({{.14,.62,135.08},{-3.51,.72,132.44},{-4.33,.56,129.9},
           {-2.73,.4,127.27},{.02,.31,126.86}},.55,Brass,Metal,7);
    B.Stud({-1.89,1.84,131.21},{1.11,.61,1.21},Glow,EF::Ice,8);
    for(int32 I=0;I<6;++I)
    {
        const double A=Tau*I/6.;
        B.Rod({{1.98*FMath::Cos(A),1.98*FMath::Sin(A),17.14},
               {1.96*FMath::Cos(A+.08),1.96*FMath::Sin(A+.08),23.32},
               {1.95*FMath::Cos(A-.03),1.95*FMath::Sin(A-.03),32.9}},
               .084,I%2?Marrow:Oak,Matte,4);
    }
}

static Joint Segment(Vec A,Vec B,Vec Facing,double Length)
{
    const Vec Delta=B-A;
    const Rot Axis=FRotationMatrix::MakeFromZX(Delta.GetSafeNormal(1.e-9,Z),Facing).ToQuat();
    return Joint(Axis,A,Vec(1.,1.,FMath::Max(.01,Delta.Size()/Length)));
}

// Analytic two-bone solve. Keep the hand or sole fixed even on a deep
// lunge. The rig parts divide the rare excess reach equally between joints.
static Vec Hinge(Vec Root,Vec End,Vec Pole,double Upper,double Lower)
{
    const Vec Dir=(End-Root).GetSafeNormal(1.e-9,X);
    const double Distance=FMath::Max(1.,Vec::Dist(Root,End));
    const double Along=(Upper*Upper-Lower*Lower+Distance*Distance)/(2.*Distance);
    const double Height=FMath::Sqrt(FMath::Max(.81,Upper*Upper-Along*Along));
    return Root+Dir*Along+Vec::VectorPlaneProject(Pole,Dir).GetSafeNormal(1.e-9,Y)*Height;
}

static void Pose(FYardCreature& C,const FCritterPose& P)
{
    const double Tide=FMath::Sin(1.64*P.Time), List=FMath::Sin(2.32*P.Time+.29);
    const double Step=FMath::Sin(P.Stride), Pace=FMath::Cos(P.Stride);
    const double Sink=Ramp(P.Down,.01,.53), Fall=Ramp(P.Down,.37,.96);
    const double Life=1.-Ramp(P.Down,.03,.53);
    const double Move=P.Move*Life;
    const bool Heavy=P.SwingKind()=="heavy",Bash=P.Action=="bash",Cast=P.Action=="cast";
    const bool Attacking=Heavy||Bash||Cast||P.SwingKind()=="light";
    const double Tension=Attacking?Life*P.StrokeWeight():0.;
    const double Load=Tension*Ramp(P.Before,.01,.35)*(1.-Ramp(P.Before,.43,.79));
    const double Wind=Tension*Ramp(P.Before,.0,.46)*(1.-Ramp(P.Before,.53,.92));
    // The rear hand pushes after the front foot sets. The pole reaches
    // its mark on the contact tick and the shoulder carries past it.
    const double Thrust=FMath::Clamp((P.Before-(Heavy?.42:.49))/(Heavy?.58:.51),0.,1.);
    const double Lunge=Tension*Thrust*Thrust*(1.89-.89*Thrust)*(1.-Ramp(P.After,.018,.66));
    const double Return=Tension*Ramp(P.After,.07,.4)*(1.-Ramp(P.After,.43,1.));
    const double Follow=Tension*Ramp(P.After,0.,.143)*(1.-Ramp(P.After,.17,.43));
    const double Check=Follow*P.Stop.Weight();
    const double Hit=Life*FMath::Max(P.Hit,P.Action=="stagger"?
        Ramp(P.Progress,.015,.18)*(1.-Ramp(P.Progress,.29,.9)):.0);
    const double Slip=P.Action=="dodge"?Life*FMath::Sin(P.Progress*UE_DOUBLE_PI):0.;
    const double Guard=P.Guard*Life*(1.-.93*FMath::Max(Wind,Lunge));
    const double Turn=P.Strafe<0.?-1.:1.;
    const double Weak=Life*FMath::Clamp(1.-P.HP,0.,1.);
    const double Rock=FMath::Sin(2.*P.Stride);
    const double Roll=FMath::Cos(2.*P.Stride);
    const double Drag=Move*P.Forward;

    Vec Hip(-1.9+8.9*Lunge-6.92*Wind-4.9*Hit+2.1*Follow-3.64*Check,
            1.48*List*Life-2.94*Pace*Move+6.8*Turn*Slip+3.42*Load-2.93*Lunge+2.17*Hit,
            88.61+1.18*Tide*Life-Move*(4.38-2.71*Roll)-4.68*Lunge-3.43*Wind-
            9.8*Slip-5.1*Hit-3.04*Guard-3.22*Weak-2.36*Load-1.89*Follow);
    // Knees take the first impact. The body then pitches forward over
    // the planted knees, drawing the heels out behind it.
    const double Kneel=Degree*(-27.+102.*Fall),KneeX=9.-13.2*Fall;
    const double Splay=5.+5.*Fall,ThighRun=FMath::Sqrt(42.45*42.45-Splay*Splay);
    Hip=FMath::Lerp(Hip,Vec(KneeX+ThighRun*FMath::Sin(Kneel),3.+3.*Fall,
                           7.41+ThighRun*FMath::Cos(Kneel)),Sink);
    const double PelvisYaw=Life*6.1+Move*Step*6.31-Wind*8.-Load*5.1+Lunge*9.+Follow*2.7;
    const Rot WaistRot=Bend(0.,PelvisYaw,Move*Pace*1.89);
    const Joint Pelvis(WaistRot,Hip);
    const double Lean=Life*(9.53+1.57*List)+3.22*Weak+3.11*Drag+10.12*Lunge-
        (Heavy?12.73:5.7)*Wind+5.21*Return-16.03*Hit+9.11*Slip+4.72*Guard+5.31*Sink+75.19*Fall+
        4.51*Follow-6.1*Check;
    const double Yaw=Life*(19.+1.89*Tide)+Move*Step*6.45-(Heavy?32.:17.)*Wind+
        (Bash?-8.:16.)*Lunge+13.71*Return+8.11*Hit+5.9*Guard-5.2*Fall;
    const double Cant=-2.89*Life+4.18*Move*Pace+8.81*Hit+21.34*Turn*Slip-7.2*Wind+7.*Return+1.4*Fall;
    const Joint Spine(P.Reaction.Bend(Bend(Lean,Yaw,Cant),8.3),Hip);
    C.Part("ferryBody",Spine,Thorax);
    C.Part("ferryBelt",Pelvis,Waist);
    C.Socket("chest",Spine.TransformPosition({4.1,0.,41.}));
    const Vec Face=Spine.TransformPosition({5.94,0.,75.72});
    const Rot Gaze=Bend(4.6*Life+5.41*Weak+3.71*Guard+2.63*Tide*Life+16.*Lunge-
                       22.43*Hit+6.9*Return+12.*Sink+63.5*Fall,
                       3.11*List*Life-12.1*Wind+7.7*Lunge-17.8*Hit+16.1*Fall,
                       -6.12*Life+4.71*Step*Move+15.41*Hit+17.*Slip*Turn+3.87*Fall);
    const Joint Head(Gaze,Face);
    const double Open=Life*(4.9+3.45*List)+12.5*Wind+17.84*Lunge+19.7*Hit+8.21*Return+12.*Sink;
    C.Part("ferrySkull",Head,Skull);
    C.Part("ferryJaw",Joint(Gaze*Bend(Open),Head.TransformPosition({.09,0.,-.93})),Jaw);
    C.Socket("head",Face);

    const double Swing=Move*Step*16.+Wind*6.84-Return*13.8+Hit*17.9+8.24*Follow-5.17*Load;
    C.Part("ferryCoin",Joint(Bend(Swing-16.1-72.*Fall,21.,5.71*List*Life),
                            Pelvis.TransformPosition({12.4,12.99,1.45})),Tally);
    C.Part("ferryWrack",Joint(Bend(-12.7+Swing*.8-74.*Fall,-21.,-11.21*Life),
                             Pelvis.TransformPosition({12.4,-12.99,1.45})),Kelp);
    C.Part("ferryTangle",Joint(Bend(7.43+Swing*.42+69.*Fall,-37.,-6.*Life),
                              Spine.TransformPosition({-.44,-23.51,43.1})),Kelp);

    // Aim with the pole first and close both hands around the same rigid
    // shaft. Choking up for a short stab keeps the spear out of the torso.
    const double Gap=FMath::Clamp(P.Gap>0.?P.Gap:174.,92.,205.);
    const double Far=Ramp(Gap,98.,205.);
    Vec Rear(18.1+3.61*List-2.*Drag,25.3+1.24*Tide,Hip.Z+13.77+2.7*List+2.51*Move*Step);
    Vec Axis(.54+.10*Tide,-.536-.061*List,.682+.08*Step*Move);
    double Separation=43.;
    const auto Steer=[&](double T,Vec Palm,Vec Direction,double Span)
    {
        Rear=FMath::Lerp(Rear,Palm,T);
        Axis=FMath::Lerp(Axis,Direction.GetSafeNormal(),T);
        Separation=FMath::Lerp(Separation,Span,T);
    };
    Steer(Guard,{42.,24.74,100.9},{.09,-.78,.59},48.);
    Steer(Slip,{17.51,29.,95.1},{.13,-.53,.86},45.);
    if(Heavy)
        Steer(Wind,{7.71,28.41,144.2},{.65,-.66,.51},39.);
    else if(Bash)
        Steer(Wind,{33.42,22.43,98.4},{.09,-.92,.38},44.);
    else if(Cast)
        Steer(Wind,{14.57,35.71,98.12},{.22,-.34,.91},41.);
    else
        Steer(Wind,{-14.3,27.6,95.9},{.91,-.24,.31},45.);
    const double Stop=P.Stop.Weight();
    const Vec Drive(14.43+(Heavy?31.57:20.19)*Far-Stop*13.,24.31,Heavy?121.74:111.53);
    const Vec Natural(Gap-(Heavy?18.2:14.3),Heavy?9.8:3.7,Heavy?142.75:119.43);
    const Vec Aim=Natural+(P.Stop.At-Natural).GetClampedToMaxSize(66.)*Stop;
    if(Bash)
        Steer(Lunge,{59.39,20.71,117.3},{.38,-.91,.22},42.);
    else if(Cast)
        Steer(Lunge,{29.9,27.15,107.1},{.46,-.26,.84},47.);
    else
        Steer(Lunge,Drive,Aim-Drive,Heavy?35.2+3.18*Far:37.31+4.88*Far);
    Steer(Return*.77,{8.91,31.87,98.8},{.85,-.48,.12},40.);
    Rear+=Vec(1.79*Follow-8.1*Check,4.1*Check,-1.17*Follow+4.81*Check);
    Axis+=Vec(0.,-.035*Follow+.11*Check,-.059*Follow+.14*Check);
    Steer(Hit*.88,{6.2,28.52,97.2},{.67,-.34,.51},39.);
    Steer(Sink,{-1.,27.2,63.2},{.88,.02,.29},38.);
    Steer(Fall,{53.54,38.72,4.46},{1.,.06,.0},38.);
    Axis.Y-=1.39*Fall*(1.-Fall);
    Axis=Axis.GetSafeNormal(1.e-9,X);
    const double Stance=FMath::Clamp((186.-Gap)*.43,0.,42.);
    const double Choke=FMath::Clamp((Heavy?137.:160.)-(Aim-Drive).Size(),.0,92.);
    const double Off=FMath::Min(FMath::Lerp(Stance,Choke,Lunge)*Life,Axis.Z>.04?
                     FMath::Max(0.,(Rear.Z-4.)/Axis.Z-63.):92.);
    const Vec Front=Rear+Axis*Separation;
    const Rot Shaft=FRotationMatrix::MakeFromZX(Axis,Vec(0.,Fall,-1.+Fall)).ToQuat();
    const Joint Pole(Shaft,Rear-Axis*Off);
    C.Part("ferryGaff",Pole,Gaff);
    C.Socket("hand",Front);
    C.Socket("left",Front);
    C.Socket("right",Rear);
    C.Socket("eyes",Head.TransformPosition({8.71,0.,1.45}));
    C.Socket("weapon",Rear);
    C.Socket("tip",Pole.TransformPosition({0.,0.,160.}));
    C.Socket("barb",Pole.TransformPosition({13.89,0.,116.41}));
    C.Socket("shield",Front);

    for(double S:{-1.,1.})
    {
        const bool Right=S>0.;
        const Vec Palm=Right?Rear:Front;
        const Vec Shoulder=Spine.TransformPosition({.37,20.6*S,55.35});
        const Vec OpenPalm=Shoulder-Palm+Vec(-13.,S*34.,-11.);
        const Rot Grip=FRotationMatrix::MakeFromZX(Axis,OpenPalm).ToQuat();
        const Joint Hand(Grip,Palm);
        const Vec Wrist=Hand.TransformPosition({5.89,-.38,-.93*S});
        const Vec Elbow=Hinge(Shoulder,Wrist,Vec(-.72,1.35*S,-.94),32.31,28.63);
        C.Part(Right?"ferryRArm":"ferryLArm",Segment(Shoulder,Elbow,Y*S,32.31),
               [S](FBench& B){UpperArm(B,S);});
        C.Part(Right?"ferryRUlna":"ferryLUlna",Segment(Elbow,Wrist,X,28.63),Forearm);
        C.Part(Right?"ferryRHand":"ferryLHand",Hand,[S](FBench& B){Fingers(B,S);});

        // Match the 128 cm gait in FYardCreature. On the planted half,
        // subtract the root travel exactly. The return curve matches the
        // same velocity at both ends so the grounded boot never snaps.
        const double Phase=FMath::Frac(P.Stride/Tau+(Right?.75:.25));
        const double SwingPhase=FMath::Max(0.,2.*Phase-1.);
        const double LiftFoot=FMath::Sin(SwingPhase*UE_DOUBLE_PI);
        const double Heel=LiftFoot*LiftFoot*Move;
        const double Blend=Move;
        const double FootRun=Blend*FUndeadMotion::Cycle(128.,P.Strafe)*(.25-Phase+Ramp(SwingPhase,0.,1.));
        const double Bank=Blend*FMath::Abs(P.Strafe);
        const double Lead=-S*(14.72*(1.-Blend)+11.43*Bank)+FootRun*P.Forward;
        const double Side=S*(12.12+Bank*10.2)+FMath::Clamp(FootRun*P.Strafe,-23.8,23.8);
        const double Plant=Right?0.:Tension*(1.-Blend)*(
            Ramp(P.Before,.28,.52)*(1.-Ramp(P.Before,.57,.86))+
            .77*Ramp(P.After,.07,.29)*(1.-Ramp(P.After,.41,.71)));
        Vec Ankle(Lead+(Right?0.:10.64)*Lunge,Side+S*3.1*Guard,8.+11.23*Heel+4.31*Plant);
        const Vec Fold(KneeX,3.+3.*Fall+(9.31+Splay)*S,7.41);
        Ankle=FMath::Lerp(Ankle,Fold+Vec(-41.466,0.,.59),Sink);
        double ToeYaw=S*(14.73+13.55*Guard+25.91*Sink)+5.81*Life;
        C.Motion.Plant(Right,FMath::Max(Heel,Plant),Sink,Ankle,ToeYaw);
        const Vec Pivot=Pelvis.TransformPosition({0.,S*9.31,0.});
        const Vec Hint=FMath::Lerp(Vec(1.,S*.34,0.),(Fold-Pivot).GetSafeNormal(),Sink);
        const Vec Knee=Hinge(Pivot,Ankle,Hint,42.45,41.47);
        C.Part(Right?"ferryRLeg":"ferryLLeg",Segment(Pivot,Knee,Vec::CrossProduct(Knee-Pivot,Y),42.45),Thigh);
        C.Part(Right?"ferryRShin":"ferryLShin",Segment(Knee,Ankle,Vec::CrossProduct(Ankle-Knee,Y),41.47),
               [S](FBench& B){Shin(B,S);});
        C.Part(Right?"ferryRBoot":"ferryLBoot",Joint(Bend(Heel*(18.2-32.*SwingPhase)*
               P.Forward*(1.-Sink),ToeYaw),Ankle),Shoe);

        const double Lift=FMath::Max(0.,Knee.X-Hip.X);
        const double Sway=Rock*Move*S*.94+List*.73*Life;
        const double ForwardDrape=FMath::Lerp(-5.04-.83*Lift,-81.,Fall);
        const double BackDrape=FMath::Lerp(9.14+8.42*Drag+1.3*Sway,81.,Fall);
        const Vec Gather(1.,1.,1.-.36*Ramp(P.Down,.2,.46)+.31*Fall);
        C.Part(Right?"ferryRSkirt":"ferryLSkirt",Joint(Bend(ForwardDrape,PelvisYaw,3.23*S+Sway),Hip,Gather),
               [S](FBench& B){Tails(B,S,false);});
        C.Part(Right?"ferryRTail":"ferryLTail",Joint(Bend(BackDrape,PelvisYaw,3.83*S+Sway),Hip,Gather),
               [S](FBench& B){Tails(B,S,true);});
    }
}
}

void YardCreatures::Ferryman(FYardCreature& C,const FCritterPose& P)
{
    RegiaFerryman::Pose(C,P);
}

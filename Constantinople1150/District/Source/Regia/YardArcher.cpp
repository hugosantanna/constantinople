#include "YardCreature.h"

// The Ash Archer. A fictional revenant of the watch, carrying a small lamp
// pierced like the brass mask. Authored in local centimetres. Joints own their
// meshes for the whole encounter, including the arrow and both bowstrings.
namespace YardArcher
{
using YardForge::FBench;
using YardForge::FPoint;
using YardForge::Tau;
using V=FVector;
using Q=FQuat;
using T=FTransform;
using M=YardForge::EFinish;
constexpr double Degree=Tau/360.;
constexpr uint32 Black=0x14151c,Char=0x28232a,Iron=0x80838a,
    Night=0x182238,Blue=0x263d5a,Lake=0x435e7a,
    Scorch=0x552020,Red=0x84342e,Madder=0xac4c37,Paint=0xe28354,
    Ash=0x8f8170,Skull=0xc4b595,Tooth=0xe3d6b6,Soot=0x615548,
    Chestnut=0x563126,Hide=0x774834,Saddle=0xa36b47,Twine=0xc89f6c,
    Burn=0x50312a,Copper=0x905b37,Brass=0xbe8b51,Honey=0xe4b468,
    Sun=0xffda93,Milk=0xdac194,Oxide=0x386664;
static double Sn(double A){return FMath::Sin(A);}
static double Cs(double A){return FMath::Cos(A);}
static double Ease(double U,double A=0.,double B=1.){return FMath::SmoothStep(A,B,U);}
static double Beat(double U,double A,double B,double D,double E)
{
    return Ease(U,A,B)*(1.-Ease(U,D,E));
}
static Q Attitude(double Yaw=0.,double Lean=0.,double Roll=0.)
{
    return Q(V::UpVector,Yaw*Degree)*Q(V::RightVector,Lean*Degree)*Q(V::ForwardVector,Roll*Degree);
}
static T Joint(V A,V B,double Length)
{
    const V Axis=(B-A).GetSafeNormal(1.e-10,V::UpVector);
    return T(Q::FindBetweenNormals(V::UpVector,Axis),A,V(1.,1.,(B-A).Size()/Length));
}
static V Hinge(V A,V B,V Pole,double Upper,double Lower)
{
    const double L=FMath::Max(1.,(B-A).Size());
    const V D=(B-A)/L;
    const double Along=(L*L+Upper*Upper-Lower*Lower)/(2.*L);
    const double Lift=FMath::Sqrt(FMath::Max(1.45,Upper*Upper-Along*Along));
    return A+D*Along+V::VectorPlaneProject(Pole,D).GetSafeNormal(1.e-9,V::RightVector)*Lift;
}

struct FLayer
{
    double Z,X,R,W;
    uint32 Dye;
};
static void Cloth(FBench& B,M Finish,const TArray<FLayer>& Rows,int32 N=20,double Wrinkle=0.)
{
    B.Grid(Finish,Rows.Num(),N,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& L=Rows[I];
        const double A=J*Tau/N;
        const double Fold=Sn(6.*A+.21*I)+.58*Cs(10.*A-.13*I);
        const double W=1.+Wrinkle*Fold;
        return {{L.X+L.R*W*Cs(A),L.W*W*Sn(A),L.Z+.21*Wrinkle*L.W*Sn(A*3.)},L.Dye,
                .96+.047*Sn(2.4*I+4.1*J)+Wrinkle*1.75*Fold};
    });
}
static void Rim(FBench& B,double X,double R,double W,double Z,double Thickness,uint32 Dye,M Finish=M::Metal)
{
    TArray<V> Path;
    for(int32 J=0;J<=32;++J)Path.Add({X+R*Cs(J*Tau/32.),W*Sn(J*Tau/32.),Z});
    B.Rod(Path,Thickness,Dye,Finish,5);
}
static void Tack(FBench& B,V At,double Radius,uint32 Dye=Honey)
{
    B.Grid(M::Metal,3,6,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/6.,R=Radius*(I==0?1.:I==1?.8:.22);
        return {At+V(.32*Radius*I,R*Cs(A),R*Sn(A)),Dye};
    });
}

// The left eye sits behind a surviving gilded cheek and brow. Opposite,
// scorched bone is open almost to the temple. The ember moves separately.
static void Face(FBench& B)
{
    Cloth(B,M::Timber,{
        {-8.7,2.1,2.8,3.3,Soot},{-6.5,2.,4.7,5.5,Ash},{-4.9,1.,6.6,5.4,Skull},
        {-3.,.3,7.1,6.4,Ash},{-.8,-.4,7.6,7.4,Soot},{1.8,-.7,7.7,7.3,Soot},
        {3.6,.1,8.3,7.7,Ash},{5.8,-.2,8.4,7.6,Skull},{8.9,-1.,7.3,6.8,Skull},
        {11.,-1.,5.,4.6,Ash},{11.8,-.8,1.,1.,Soot}},32,.009);
    B.Stud({5.,0.,-6.2},{3.2,4.9,1.9},Black,M::Timber,14);
    B.Rod({{5.6,-4.72,-7.8},{7.4,-3.2,-7.97},{8.,0.,-8.12},
           {7.4,3.2,-7.97},{5.6,4.72,-7.8}},.81,Ash,M::Timber,9);
    B.Rod({{5.6,-4.72,-4.84},{7.4,-3.2,-4.67},{8.03,0.,-4.58},
           {7.4,3.2,-4.67},{5.6,4.72,-4.84}},.76,Ash,M::Timber,9);
    for(int32 S:{-1,1})
    {
        const double K=double(S);
        B.Rod({{1.8,6.8*K,-2.2},{2.1,6.25*K,-6.5},{3.4,5.9*K,-8.6},{7.,3.2*K,-9.7},
               {7.6,0.,-9.8}},1.,Ash,M::Timber,9,{1.3,1.05,1.4,1.26,1.38});
        B.Rod({{1.4,7.2*K,-1.7},{4.4,6.1*K,-1.3},{6.8,4.8*K,-1.6},{7.3,3.2*K,-2.7},
               {7.8,2.5*K,-4.5}},1.,Skull,M::Timber,9,{.88,1.36,1.17,1.1,.96});
        B.Stud({7.02,3.48*K,1.12},{1.12,2.77,2.13},Black,M::Leather,16);
        B.Rod({{8.16,1.3*K,2.44},{8.36,2.8*K,2.94},{7.12,4.98*K,3.65},{5.6,6.3*K,3.03},
               {4.78,6.49*K,1.26}},1.,Skull,M::Timber,9,{.78,1.04,1.,.84,.6});
        B.Rod({{8.36,1.33*K,.49},{8.,2.54*K,-.87},{7.27,4.2*K,-1.1},{5.94,5.9*K,-.21},
               {5.71,6.16*K,1.4}},.39,Ash,M::Timber,8);
        B.Rod({{8.07,.71*K,2.74},{8.76,.61*K,.29},{9.36,.45*K,-.82},{8.73,1.41*K,-2.37},
               {8.51,1.95*K,-3.55}},1.,Skull,M::Timber,8,{1.,.7,.38,.33,.53});
        for(int32 J=0;J<5;++J)
        {
            const double Y=.53+J*1.03,X=8.44-.102*Y*Y;
            if(!(J==3&&S==1))B.Stud({X,Y*K,-5.31-.09*Cs(J*1.74)},{.64,.51,.94-.081*J},Tooth,M::Timber,7);
            if(J!=2||S>0)B.Stud({X-.17,Y*K,-7.39+.08*J},{.61,.52,.93-.071*J},Skull,M::Timber,7);
        }
    }
    B.Stud({8.36,0.,-2.32},{.65,1.51,1.82},Black,M::Leather,10);
    B.Stud({7.66,0.,-9.14},{1.34,3.13,1.53},Skull,M::Timber,12);
    B.Rod({{6.,6.,-1.85},{7.14,4.77,-1.87},{6.87,4.46,-2.24},{7.78,3.31,-2.85}},
          .104,Soot,M::Timber,5);
    B.Rod({{7.9,3.36,4.8},{7.71,3.6,5.93},{7.14,3.01,7.03},{6.9,3.28,7.45}},
          .091,Soot,M::Timber,5);

    // The mask is formed in three pressed sheets. The eyelid slot and
    // missing flange are real openings, so the cavity still reads in profile.
    struct FPress{double Y,X,Top,Foot;};
    auto Sheet=[&](const TArray<FPress>& Columns,double Lift,uint32 Dye)
    {
        B.Grid(M::Metal,6,Columns.Num(),false,[&](int32 I,int32 J)->FPoint
        {
            const auto& P=Columns[J];
            const double U=I*.2,Bevel=Sn(U*UE_DOUBLE_PI);
            return {{P.X+Lift*Bevel,P.Y,FMath::Lerp(P.Foot,P.Top,U)},
                    I==5?Honey:I==0?Copper:Dye,.89+.14*Bevel+.105*Sn(7.*J+I)};
        });
    };
    Sheet({{-8.3,3.,4.02,-.2},{-7.4,5.45,5.17,.42},{-6.,7.24,5.62,1.64},
           {-4.6,8.44,6.15,2.13},{-3.,9.24,6.37,2.04},{-1.7,9.49,6.31,1.57},
           {-.9,9.6,5.7,.21},{.71,9.2,5.27,1.37},{1.33,9.05,5.9,3.68},
           {2.08,8.69,5.17,4.35}},.63,Brass);
    Sheet({{-8.3,3.,.21,-2.22},{-7.4,5.48,.59,-3.02},{-6.,7.27,1.68,-3.71},
           {-5.19,8.07,.98,-4.47},{-4.02,8.87,.53,-4.02},{-3.35,9.12,.38,-5.19},
           {-2.4,9.42,.44,-4.61},{-1.46,9.58,.9,-4.71},{-.87,9.63,1.2,-3.96}},
          .49,Brass);
    Sheet({{-1.85,9.31,2.11,-3.52},{-1.1,9.77,2.39,-3.86},{-.21,10.76,1.58,-3.42},
           {.4,10.33,.88,-2.84},{.94,9.37,.49,-2.03}},.89,Honey);
    B.Rod({{3.,-8.33,3.17},{5.58,-7.4,4.53},{7.42,-6.,5.28},{8.73,-4.6,5.6},
           {9.58,-3.,5.89},{9.84,-1.7,5.93},{9.53,.65,4.87}},.19,Honey,M::Metal,6);
    B.Rod({{6.12,-7.5,2.04},{7.84,-6.08,2.56},{9.2,-4.77,3.45},{9.99,-2.82,3.04},
           {10.13,-1.64,2.32}},.36,Burn,M::Metal,6);
    B.Rod({{9.84,-1.9,-.16},{10.,-2.41,-1.64},{9.62,-3.26,-1.69},{9.59,-3.04,-2.37},
           {9.26,-3.66,-3.21},{9.15,-3.42,-4.77}},.153,Burn,M::Leather,5);
    for(const V Pin:{V(5.74,-7.52,1.23),V(9.69,-2.68,4.52),V(8.54,-5.23,-2.08)})
        Tack(B,Pin,.39);
    B.Rod({{8.2,-3.9,1.1},{8.38,-3.24,1.28},{8.29,-2.88,1.46}},.09,Red,M::Ember,5);

    // Hood cut away in front with a vermilion facing. The silhouette falls
    // behind the head, clear of the string even at anchor.
    struct FFold{double Z,X,R,W,A;};
    const FFold Rows[]={{-14.1,-1.3,16.5,15.,.5},{-11.3,-1.2,15.,14.5,.41},
        {-8.7,-1.1,13.7,12.4,.69},{-4.1,-1.,12.4,10.8,.84},{1.,-1.,12.5,10.4,.9},
        {5.3,-1.3,13.1,10.8,.62},{6.96,-1.34,13.64,10.9,.43},{7.69,-1.47,14.,11.,.24},
        {7.94,-1.69,14.22,11.2,.0001},{10.1,-2.,13.,10.8,.0001},{12.65,-2.4,9.7,8.82,.0001},
        {14.6,-3.8,6.3,6.6,.0001},{15.5,-5.,2.8,3.3,.0001},{15.7,-5.2,.18,.16,.0001}};
    auto Surface=[&](int32 I,double A)
    {
        const auto& R=Rows[I];
        const double Edge=Sn(A*8.+I*.21),Wave=1.+.035*Edge+.026*Sn(A*5.-I*.31);
        return V(R.X+R.R*Cs(A)*Wave,R.W*Sn(A)*Wave,R.Z+.23*Edge-1.25*Cs(A)*Ease(I,4.,8.)*(1.-Ease(I,9.,11.)));
    };
    constexpr int32 FoldCount=UE_ARRAY_COUNT(Rows);
    B.Grid(M::Cloth,FoldCount,44,false,[&](int32 I,int32 J)->FPoint
    {
        const double A=Rows[I].A+(Tau-2.*Rows[I].A)*J/43.;
        return {Surface(I,A),I==0?Night:I==8?Lake:Blue,.88+.16*Sn(8.*A+.21*I)+.13*Cs(4.*A+.13*I)};
    });
    for(int32 S:{-1,1})
    {
        TArray<V> Seam;
        for(int32 I=0;I<=8;++I)Seam.Add(Surface(I,S*Rows[I].A));
        B.Rod(Seam,.91,Red,M::Cloth,10);
        for(auto& K:Seam)K+=V(.67,.31*S,.18);
        B.Rod(Seam,.3,Paint,M::Cloth,6);
        for(auto& K:Seam)K+=V(-.28,.37*S,.04);
        B.Rod(Seam,.25,Scorch,M::Cloth,6);
    }
    TArray<V> Ridge;
    for(int32 I=8;I<FoldCount;++I)Ridge.Add(Surface(I,0.));
    B.Rod(Ridge,.27,Night,M::Cloth,6);
    B.Rod({{13.11,-1.36,7.12},{13.44,0.,8.36},{13.11,1.36,7.12},
           {13.54,0.,5.62},{13.11,-1.36,7.12}},.32,Copper,M::Metal,7);
    B.Stud({13.23,0.,7.02},{.47,.76,.91},Brass,M::Metal,10);
    for(int32 S:{-1,1})for(int32 K=0;K<4;++K)
    {
        const V P=Surface(9+K,0.);
        B.Rod({P+V(.14,.39*S,.12),P+V(.28,1.32*S,.51)},.103,Twine,M::Cloth,5);
    }
}

// The lamellae are sewn to the upper half of a padded coat. Kept thin
// beneath the drawing arm. Lower edges have a rolled lip and cut corners.
static void Coat(FBench& B)
{
    Cloth(B,M::Cloth,{
        {-4.,0.,11.5,15.,Night},{1.,0.,12.4,15.6,Blue},{5.,.1,13.,16.3,Madder},
        {11.,.3,11.4,14.3,Night},{15.,.27,12.6,15.6,Blue},{18.,.57,12.77,16.2,Lake},
        {21.,.4,12.,15.67,Blue},{24.42,.42,12.87,16.,Night},{27.,.1,13.35,17.31,Blue},
        {35.,0.,14.01,18.41,Blue},{40.,.25,14.,19.,Lake},{46.,.1,13.8,19.9,Blue},
        {51.,-.9,12.76,21.4,Night},{55.,-1.,10.68,19.08,Blue},{57.,-.66,9.,11.,Night},
        {63.,.41,6.,6.64,Char}},32,.035);
    Cloth(B,M::Leather,{{21.,0.,12.5,16.4,Char},{22.1,0.,13.93,17.53,Hide},
        {33.,0.,14.85,19.21,Chestnut},{42.,0.,15.,19.87,Chestnut},{49.,0.,14.35,20.,Hide},
        {52.2,0.,13.5,17.7,Char}},28);
    for(int32 Row=0;Row<3;++Row)
    {
        const double H=21.6+8.45*Row,R=14.94+.72*Row-.24*Row*Row,W=18.55+1.1*Row;
        constexpr int32 N=23;
        for(int32 J=0;J<N;++J)
        {
            const double A=(J+.5*(Row%2))*Tau/N;
            const double Wear=Cs(J*2.31+Row*3.81);
            if((Row==2&&Sn(A)>.75)||(Row==0&&J==6))continue;
            auto Point=[&](double Alpha,double Z,double Lift)
            {
                return V((R+Lift)*Cs(Alpha),(W+Lift)*Sn(Alpha),H+Z+.27*Wear);
            };
            B.Grid(M::Metal,5,6,false,[&](int32 I,int32 Index)->FPoint
            {
                const double U=Index*.4-1.,D=FMath::Abs(U);
                const double Z=I==0?.92*D*D:I==1?.26+.92*D*D:I==2?4.:I==3?8.1:9.72-.94*D*D;
                const double L=(I==0?.47:I==1?.84:I==2?.69:I==3?.4:.12)-.41*D*D;
                const uint32 Dye=I==0?Burn:I==1?Honey:I==4?Burn:Wear>.78?Brass:Wear<-.91?Oxide:Copper;
                return {Point(A+U*.139,Z,L),D<.29&&I==2?Brass:Dye,.91+.13*Wear-.18*D};
            });
            // The lower stud and paired punched slots are visible from
            // either end of the draw. Patina is concentrated at the edges.
            if(Row!=2||J%2==0)
            {
                const V Boss=Point(A,2.1,.85);
                B.Grid(M::Metal,3,6,true,[&](int32 I,int32 Index)->FPoint
                {
                    const double Angle=Index*Tau/6.,Rad=I==0?.53:I==1?.43:.13;
                    const V Dir(Cs(A),Sn(A),0.),Tangent(-Sn(A),Cs(A),0.);
                    return {Boss+Dir*(.17*I)+Tangent*(Rad*Cs(Angle))+V(0.,0.,Rad*Sn(Angle)),
                        I==0?Burn:Honey};
                });
            }
            for(int32 S:{-1,1})
            {
                const double Angle=A+.063*S;
                B.Rod({Point(Angle-.027*S,5.2,.05),Point(Angle-.027*S,5.21,.98),
                       Point(Angle+.013*S,7.61,.94),Point(Angle+.013*S,7.6,-.03)},.234,
                      (J+Row)%4?Chestnut:Twine,M::Leather,5);
            }
        }
    }
    Rim(B,0.,15.2,18.86,21.83,.33,Chestnut,M::Leather);
    Cloth(B,M::Cloth,{{11.48,.1,13.32,16.27,Night},{12.4,.19,14.1,17.33,Blue},
        {13.71,.01,14.57,17.89,Lake},{14.08,.24,14.02,17.51,Blue},
        {14.88,.12,13.67,17.18,Night},{16.72,.46,13.93,17.54,Blue},
        {17.94,.39,14.4,17.47,Lake},{19.24,.21,13.42,16.74,Blue},
        {20.,.24,13.92,17.22,Night},{21.92,.23,14.83,18.02,Blue}},30,.043);
    // The short mantle wraps close to the string side shoulder.
    Cloth(B,M::Cloth,{
        {46.4,-.6,14.,18.31,Night},{47.,-.4,16.84,22.11,Red},{47.74,-.4,17.,22.63,Paint},
        {48.27,-.44,17.05,23.11,Red},{50.5,-.58,16.33,23.14,Blue},
        {53.,-.57,16.5,22.6,Lake},{54.8,-.84,15.34,21.74,Blue},
        {56.9,-.77,15.67,18.45,Night},{59.32,-.47,15.22,17.4,Lake},
        {61.7,-.78,13.94,14.44,Blue},{62.2,-1.,8.6,10.,Night}},36,.056);
    for(int32 S:{-1,1})
    {
        const double K=double(S);
        B.Rod({{3.,21.95*K,51.7},{11.02,17.36*K,49.73},{15.1,10.6*K,47.7},
               {16.3,4.1*K,46.16},{16.9,0.,45.5}},.7,Red,M::Cloth,8);
        B.Rod({{3.,22.51*K,52.21},{11.38,17.68*K,50.35},{15.44,10.8*K,48.12},
               {16.67,4.1*K,46.56},{17.27,0.,45.9}},.19,Twine,M::Cloth,6);
    }
    // Keep the scarf with the collar. The head can turn over the folds
    // while the two lengths of red lining remain crossed at the shoulder.
    for(int32 K=0;K<2;++K)
    {
        B.Grid(M::Cloth,10,48,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=J*Tau/48.,U=I/9.,F=Sn(5.*A+.28*I);
            const double Fold=Sn(U*Tau*.5);
            const double R=18.03+K*1.22+.71*Fold+.22*F;
            const double W=20.47+K*2.35+.61*Fold+.26*F;
            const double Z=53.2+U*6.36-3.56*K+Sn(A)*(2.48-4.39*K)+.33*F+.57*Cs(3.*A);
            const double Tuck=Ease(U,.86,1.)*(K==0?2.6:1.1)+1.71*(1.-Ease(U,0.,.17));
            const uint32 Dye=I==0||I==9?Scorch:I==8?(K==0?Twine:Madder):I==2?Scorch:K==0?Red:Madder;
            return {{(R-Tuck)*Cs(A),(W-Tuck)*Sn(A),Z},Dye,.74+.1*F+.21*Fold};
        });
    }
    B.Stud({16.37,0.,46.1},{1.14,3.21,2.54},Burn,M::Metal,12);
    B.Stud({17.04,0.,46.1},{.91,2.88,2.12},Brass,M::Metal,12);
    B.Rod({{17.84,-1.25,46.22},{18.2,0.,47.72},{17.84,1.25,46.22},{18.27,0.,44.69},
           {17.84,-1.25,46.22}},.28,Sun,M::Metal,6);
    Tack(B,{17.92,0.,46.32},.71,Oxide);
}

static void Lamp(FBench& B)
{
    B.Rod({{0.,0.,0.},{.47,0.,-1.75},{.57,0.,-3.7}},.37,Brass,M::Metal,7);
    B.Stud({.47,0.,-6.47},{1.57,1.73,3.05},Paint,M::Ember,8);
    for(int32 I=0;I<6;++I)
    {
        const double X=Cs(I*Tau/6.),Y=Sn(I*Tau/6.);
        B.Rod({{.46,0.,-2.7},{.47+X*2.47,Y*2.47,-5.1},{.47+2.05*X,Y*2.05,-8.21},
               {.46,0.,-10.11}},.31,I%2?Copper:Honey,M::Metal,6);
    }
    Rim(B,.47,2.5,2.5,-5.05,.38,Brass);
    Rim(B,.47,2.08,2.08,-8.16,.31,Brass);
    B.Stud({.46,0.,-10.08},{.6,.64,.74},Honey,M::Metal,8);
}

static void Girdle(FBench& B)
{
    Cloth(B,M::Cloth,{{-13.,-.3,11.,15.,Night},{-10.,-.2,15.32,19.87,Night},
        {-7.82,-.46,15.52,19.42,Night},{-5.82,-.33,16.,19.54,Blue},{-3.,.23,15.23,19.33,Blue},
        {-.12,.12,14.,18.33,Night},{2.23,-.38,14.7,18.42,Red},{6.7,-.15,14.1,17.73,Scorch},
        {9.92,.19,14.56,17.51,Madder},{11.5,.14,13.22,16.43,Red},
        {12.4,0.,12.34,15.74,Scorch}},30,.035);
    Cloth(B,M::Leather,{{-.4,0.,14.,17.,Burn},{-.24,0.,15.45,19.15,Saddle},
        {.32,0.,15.67,19.31,Hide},{5.66,0.,15.26,18.97,Chestnut},{6.18,0.,15.19,18.97,Saddle},
        {6.51,0.,14.,17.35,Burn}},32);
    Rim(B,0.,15.53,19.24,.4,.13,Twine,M::Leather);
    Rim(B,0.,15.25,18.99,5.83,.13,Twine,M::Leather);
    for(int32 I=0;I<7;++I)
    {
        const double A=.49*I-1.71;
        B.Stud({15.51*Cs(A),19.11*Sn(A),2.81},{.59,.59,.73},Brass,M::Metal,6);
    }
    B.Rod({{15.77,-.9,-.36},{16.12,-6.52,-.36},{16.1,-7.25,1.45},{16.1,-6.89,5.91},
           {15.77,-.9,6.29},{15.77,-.9,-.36}},.61,Brass,M::Metal,7);
    B.Rod({{16.33,-6.62,2.94},{16.92,-.35,3.01}},.46,Honey,M::Metal,6);
    B.Stud({13.2,-16.86,-4.43},{5.,5.92,7.14},Chestnut,M::Leather,12);
    B.Stud({14.18,-18.12,-2.5},{4.44,4.84,4.77},Hide,M::Leather,12);
    B.Stud({17.59,-20.13,-4.26},{.74,.69,.84},Brass,M::Metal,8);
    // A wrap-front hem under the belt breaks up the split of the skirts.
    B.Grid(M::Cloth,12,18,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=I/11.,A=(J/17.-.54)*(1.18+.21*U);
        const double R=16.35+1.67*(1.-U)+.59*Sn(A*12.-U*3.);
        const double Z=FMath::Lerp(-28.41-3.2*Sn(A*4.)+1.4*Cs(A*6.),.4,U);
        return {{R*Cs(A),19.2*Sn(A),Z},I==0?Scorch:I==1?Red:J==1||J==15?Lake:Blue,
                .81+.16*Sn(A*12.-U*3.)+.08*Cs(J*8.3)};
    });
    B.Stud({9.1,15.72,3.11},{2.34,1.19,1.78},Copper,M::Metal,9);
    B.Stud({-8.74,15.95,3.01},{2.31,1.36,1.94},Copper,M::Metal,9);
}

// Slim split coat skirts travel with their own legs. The two halves have
// different boarding lengths and a darker stripe where the cloth doubles.
static void Thigh(FBench& B,int32 S)
{
    Cloth(B,M::Cloth,{{-5.,0.,2.,2.,Night},{-2.,0.,6.2,5.2,Night},
        {2.,.44,6.41,6.12,Blue},{5.,.23,6.57,6.8,Night},{9.,0.,7.27,6.84,Blue},
        {13.,0.,7.4,7.,Lake},{18.,0.,8.71,8.12,Blue},{29.,0.,10.13,8.6,Night},
        {39.,0.,10.2,9.2,Blue},{44.,0.,8.12,8.2,Night}},18,.049);
    const double Height=S>0?9.2:14.;
    B.Grid(M::Cloth,9,28,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/28.,U=I/8.,F=Sn(A*7.+U)+.61*Sn(A*4.+1.48*U);
        const double Low=Height+3.1*Cs(A)-3.4*S*Sn(A)+.74*F-(J==9?2.1:0.);
        const double Z=FMath::Lerp(Low,40.3,U*U*.79+.21*U);
        const double R=12.6-2.73*U+.71*F;
        const double W=10.8-2.28*U+.54*F;
        const bool Pattern=I==2&&(J%4==2||J%4==1);
        const uint32 Dye=I==0?Scorch:I==1?Madder:I==2?(Pattern?Twine:Red):I==3?Red:(J==0||J==1)?Night:Blue;
        return {{R*Cs(A),W*Sn(A)+S*1.62*(1.-U),Z},Dye,.88+.133*F-.16*U};
    });
}
static void Shin(FBench& B)
{
    Cloth(B,M::Leather,{{-2.,0.,4.43,4.1,Char},{1.52,0.,5.42,4.82,Chestnut},
        {5.,-.13,5.6,5.,Hide},{7.,-.32,5.24,4.71,Chestnut},{10.,-.65,5.81,5.44,Hide},
        {16.,-.89,6.47,5.72,Chestnut},{22.,-1.23,7.32,6.46,Hide},{26.,-.87,7.21,6.51,Hide},
        {30.,-.3,6.21,6.31,Chestnut},{31.21,-.52,6.93,6.71,Saddle},{32.1,-.62,6.8,6.75,Chestnut},
        {34.12,-.69,6.6,6.2,Char}},18,.026);
    B.Turn({{31.6,5.32,Night},{35.,5.7,Blue},{38.3,6.17,Night},{42.,6.42,Blue},
            {45.37,5.9,Night},{47.,2.7,Night}},M::Cloth,16);
    TArray<V> Path;
    for(int32 J=0;J<=60;++J)
    {
        const double U=J/60.,A=U*Tau*3.5;
        Path.Add({-.43-.46*U+(5.92+U*1.66)*Cs(A),(5.14+1.7*U)*Sn(A),6.+21.92*U});
    }
    B.Rod(Path,.86,Char,M::Leather,7);
    for(const double H:{5.1,28.24})
    {
        const double R=H>9.?7.:5.72;
        Rim(B,H>9.?-.6:-.21,R,R-.54,H,.76,Chestnut,M::Leather);
        Rim(B,H>9.?-.6:-.21,R,R-.54,H+.65,.15,Saddle,M::Leather);
        B.Stud({R-.25,0.,H},{.52,1.3,.85},Brass,M::Metal,6);
    }
}
static void KneeCap(FBench& B)
{
    // A doubled piece of hide over the bagged knee of the trousers.
    auto Point=[](double U,double A)
    {
        const double H=6.21-2.03*Sn(A)*Sn(A);
        const double R=7.82-.18*U*U+.43*U-.16*Cs(4.*A);
        return V(.21+R*Cs(A),R*Sn(A),H*U-.84);
    };
    B.Grid(M::Leather,8,16,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=I/3.5-1.,A=(J/7.5-1.)*1.32;
        return {Point(U,A),I==0||I==7?Char:I==1||I==6?Hide:Chestnut,.96+.11*Cs(3.*A+U)};
    });
    for(int32 S:{-1,1})
    {
        TArray<V> Cord;
        for(int32 J=0;J<16;++J)Cord.Add(Point(S*.81,(J/7.5-1.)*1.32));
        B.Rod(Cord,.17,Saddle,M::Leather,5);
        for(int32 I:{-1,1})B.Pin(Point(.59*I,S*.93),.47,Copper,M::Metal,6);
    }
}
static void Boot(FBench& B)
{
    Cloth(B,M::Leather,{{-7.7,5.76,12.38,4.68,Char},{-7.50,5.7,13.24,5.38,Burn},
        {-6.5,5.7,13.3,5.52,Char},{-5.9,5.6,13.48,5.61,Saddle},{-4.97,5.57,13.3,5.42,Chestnut},
        {-2.,5.67,13.1,5.44,Hide},{-.23,5.52,12.72,5.33,Hide},
        {.85,4.24,11.17,5.32,Saddle},{2.,1.04,7.57,5.2,Hide},{5.4,0.,5.45,4.7,Chestnut}},22,.012);
    Cloth(B,M::Leather,{{-7.76,5.76,.1,.1,Char},{-7.72,5.76,12.49,4.73,Char}},22);
    B.Rod({{6.,-4.47,-4.6},{8.82,-4.66,-.67},{10.2,-2.1,.89},{10.45,0.,1.43},
           {10.2,2.1,.89},{8.82,4.66,-.67},{6.,4.47,-4.6}},.24,Chestnut,M::Leather,6);
}

// Short sleeves and fitted wrist guards. The heavier left bracer protects
// the inside of the bow arm. A thumb ring catches the string on the right.
static void Sleeve(FBench& B,int32 S)
{
    Cloth(B,M::Cloth,{{-4.61,0.,3.,2.63,Night},{-2.,0.,5.8,5.2,Night},
        {1.,.2,6.3,6.25,Blue},{5.,0.,6.15,6.34,Blue},{8.,0.,6.92,6.81,Lake},
        {11.,-.32,6.45,6.25,Blue},{15.,-.37,7.32,7.24,Blue},{18.,-.13,7.94,7.75,Lake},
        {21.,.12,7.71,7.69,Night},{24.,.32,7.87,7.37,Blue},{27.,0.,8.47,8.92,Blue},
        {31.,.25,9.,8.74,Blue},{35.,.31,7.62,7.23,Blue},{38.,.14,4.46,4.21,Night},
        {39.2,0.,.56,.42,Night}},22,.057);
    B.Turn({{8.62,6.81,Scorch},{8.92,7.,Madder},{9.28,7.22,Twine},{10.,7.35,Red},
            {13.3,7.5,Red},{13.9,7.58,Madder},{14.18,7.22,Scorch}},M::Cloth,18);
    if(S>0)return;
    for(int32 K=0;K<3;++K)
    {
        const double Z=17.75+4.03*K,R=8.85+.61*K;
        B.Turn({{Z,R-.82,Burn},{Z+.24,R,Brass},{Z+.72,R,Copper},
                {Z+1.82,R-.29,Copper},{Z+4.32,R-.49,Burn}},M::Metal,20);
        for(int32 J=0;J<8;++J)
            B.Pin({R*Cs(Tau*J*.125),R*Sn(Tau*J*.125),Z+1.76},.43,Honey,M::Metal,5);
    }
}
static void Bracer(FBench& B,int32 S)
{
    Cloth(B,M::Cloth,{{-.88,0.,3.6,3.76,Char},{2.,0.,4.,4.32,Red},{5.,0.,4.4,4.43,Madder},
        {21.,0.,5.96,5.32,Red},{24.,0.,5.81,5.71,Scorch},{27.,0.,6.43,6.11,Red},
        {29.,0.,6.32,6.31,Blue},{32.7,0.,3.9,3.61,Night}},16,.031);
    B.Turn({{1.,4.34,Chestnut},{2.,5.04,Hide},{5.,5.28,Hide},{17.,6.38,Chestnut},
            {22.23,6.93,Hide},{23.6,6.94,Chestnut},{24.22,6.51,Char}},M::Leather,18);
    for(int32 K=0;K<3;++K)
    {
        const double Z=3.71+8.78*K,R=5.59+.82*K;
        B.Turn({{Z-1.,R-.33,Char},{Z-.67,R,Saddle},{Z+.42,R+.12,Chestnut},
                {Z+1.08,R-.05,Hide}},M::Leather,16);
    }
    const double Start=(S<0?.23:-.63)*UE_DOUBLE_PI;
    for(int32 K=0;K<(S<0?7:4);++K)
    {
        const double A=Start+K*.455;
        B.Grid(M::Metal,6,6,false,[&](int32 I,int32 J)->FPoint
        {
            const double U=I*.2,Y=J*.4-1.,R=5.57+U*1.68-.37*Y*Y;
            const double Z=FMath::Lerp(1.86+Y*Y,23.64-1.27*Y*Y,U);
            return {{R*Cs(A+.2*Y),R*Sn(A+.2*Y),Z},I==0||I==5?Brass:K%2?Burn:Copper};
        });
    }
    B.Band(2.44,5.72,.81,Copper,M::Metal,18);
    B.Band(22.72,7.34,1.21,Copper,M::Metal,18);
    for(int32 J=0;J<3;++J)
        B.Pin({(5.71+.82*J)*Cs(Start-.45),(5.71+.82*J)*Sn(Start-.45),3.76+8.78*J},.62,Brass,M::Metal,6);
}
static void BowFist(FBench& B)
{
    B.Stud({-3.8,-1.64,-.43},{4.62,3.74,4.91},Chestnut,M::Leather,11);
    B.Stud({-1.21,-2.27,-.47},{4.47,2.83,5.14},Hide,M::Leather,11);
    for(int32 I=0;I<4;++I)
    {
        const double Z=3.09-2.04*I;
        B.Rod({{-.43,-3.34,Z},{1.7,-2.11,Z+.19},{2.86,.19,Z},
               {2.21,2.31,Z-.34},{.16,2.69,Z-.54}},1.,I==1?Saddle:Hide,M::Leather,8,
              {1.23,1.21,1.24,1.09,.84});
    }
    B.Rod({{-4.38,.32,-.36},{-3.44,2.63,2.29},{-.78,3.25,3.3},{1.75,3.31,2.78}},
          1.,Chestnut,M::Leather,9,{1.84,1.62,1.49,1.13});
    B.Rod({{-5.49,-4.32,-3.57},{-3.21,-5.48,-.14},{-1.69,-5.18,3.92}},.43,Twine,M::Leather,6);
}
static void Palm(FBench& B)
{
    B.Stud({-4.36,2.07,-1.72},{4.47,2.64,4.32},Chestnut,M::Leather,12);
    B.Stud({-1.6,2.19,-1.61},{3.11,2.42,4.29},Hide,M::Leather,10);
    B.Rod({{-6.21,3.91,-4.36},{-4.53,4.88,-3.73},{-1.47,4.14,1.92}},.27,Twine,M::Leather,6);
    B.Rod({{-5.13,-.23,-1.92},{-3.1,-.87,.2},{-.8,-.47,.89},{.57,.24,.48}},
          1.04,Saddle,M::Leather,8,{1.39,1.32,1.1,.9});
    B.Rod({{-2.23,-.68,.61},{-.9,-.49,.94}},1.33,Brass,M::Metal,10);
}
static void Fingers(FYardCreature& C,T Hand,double Open)
{
    // The finger pads meet the serving under the arrow. On release, straighten
    // the last two joints and relax the spread before taking the next nock.
    static const FName Keys[4][3]={{"index1","index2","index3"},{"middle1","middle2","middle3"},
                                    {"ring1","ring2","ring3"},{"little1","little2","little3"}};
    for(int32 I=0;I<4;++I)
    {
        const double Length=I==3?.73:I==1?1.04:.95;
        const double Bend=1.-Open;
        V Base(-1.17,2.74,1.43-1.87*I);
        for(int32 J=0;J<3;++J)
        {
            const double L=(J==0?2.73:J==1?2.43:2.32)*Length;
            const double R=(J==0?1.:J==1?.92:.8)*(I==3?.82:1.);
            const double Yaw=(J==0?-9.:J==1?-83.:-154.)*Bend-(J*6.+8.)*Open;
            const Q Lift=Attitude(Yaw,(I-1.41)*12.*Open+3.82*Bend);
            C.Part(Keys[I][J],T(Lift,Base)*Hand,[&](FBench& B)
            {
                B.Rod({{-.34,0.,0.},{0.,0.,0.},{.68*L,0.,0.},{L,0.,0.},{L+.22,0.,0.}},
                    R,J==2?Ash:Hide,J==2?M::Timber:M::Leather,8,{R*.74,R,1.04*R,.86*R,.12*R});
                if(!I&&!J)B.Rod({{.68,0.,0.},{1.41,0.,0.}},1.12,Brass,M::Metal,8);
            });
            Base+=Lift.RotateVector({L,0.,0.});
        }
    }
}

// A hip quiver. The mouth and the fletching line are also the reload path.
static void Feathers(FBench& B,V Nock)
{
    for(int32 I=0;I<3;++I)
    {
        const double A=Tau*I/3.+.3;
        B.Grid(M::Cloth,3,10,false,[&](int32 J,int32 K)->FPoint
        {
            const double U=K/9.,F=J*.5;
            const double R=.33+F*(1.38-.75*U)*(K==8?.63:1.);
            const double D=A+.18*U;
            return {Nock+V(2.43+11.49*U+F*(.74-2.17*U),R*Cs(D),R*Sn(D)),
                    K==2||K==3?Red:J==0?Soot:Milk};
        });
    }
    B.Rod({Nock+V(.02,0.,0.),Nock+V(1.81,0.,0.)},.59,Tooth,M::Timber,7);
    B.Rod({Nock+V(14.,0.,0.),Nock+V(16.,0.,0.)},.48,Madder,M::Cloth,7);
}
static void Dart(FBench& B)
{
    B.Rod({{0.,0.,0.},{14.,0.,0.},{61.,0.,0.},{68.,0.,0.}},.419,Twine,M::Timber,10);
    Feathers(B,V::ZeroVector);
    B.Rod({{65.,0.,0.},{68.,0.,0.}},.57,Red,M::Cloth,8);
    B.Rod({{67.,0.,0.},{68.6,0.,0.},{69.5,0.,0.},{73.,0.,0.},{74.,0.,0.}},1.,Iron,M::Metal,4,
          {.63,.65,1.67,.46,.029});
    B.Rod({{67.1,0.,0.},{68.14,0.,0.}},.69,Honey,M::Metal,8);
}
static void Case(FBench& B)
{
    B.Turn({{-52.,.3,Burn},{-51.71,4.19,Char},{-50.,4.96,Saddle},{-46.2,5.1,Hide},
            {-39.7,5.29,Chestnut},{-16.,6.05,Hide},{-8.,6.71,Chestnut},{-.21,7.,Hide},
            {.33,6.81,Saddle},{.17,6.14,Burn},{-2.69,5.97,Black},{-2.77,.27,Black}},M::Leather,24);
    B.Band(-48.34,5.27,2.44,Copper,M::Metal,18);
    B.Band(-1.,7.23,2.71,Brass,M::Metal,22);
    B.Band(-6.,7.04,4.62,Red,M::Cloth,22);
    for(int32 J=0;J<8;++J)
    {
        const double A=J*Tau/8.,X=Cs(A),Y=Sn(A);
        B.Rod({{5.*X,5.*Y,-47.52},{6.04*X,6.04*Y,-16.},
               {6.84*X,6.84*Y,-3.2}},.33,Saddle,M::Leather,6);
        B.Pin({7.1*X,7.1*Y,-5.92},.72,Brass,M::Metal,6);
        const double Z=20.9+Cs(9.*J)*1.46;
        const V Nock(5.17*X,5.17*Y,Z);
        B.Rod({{3.9*X,3.9*Y,-3.},Nock},.42,Twine,M::Timber,7);
        const Q Turn=Q::FindBetweenNormals(V::ForwardVector,-1.*V::UpVector);
        for(int32 I=0;I<3;++I)
        {
            const double D=A+Tau*I/3.;
            B.Grid(M::Cloth,2,9,false,[&](int32 K,int32 L)->FPoint
            {
                const double F=L*.125,R=.3+K*(1.22-.77*F);
                return {Nock+Turn.RotateVector({1.73+10.61*F-1.21*K*F,R*Cs(D),R*Sn(D)}),
                    L==2||L==3?Red:J%3==1?Madder:Milk};
            });
        }
        B.Rod({Nock-V(0.,0.,.94),Nock+V(0.,0.,.61)},.52,Skull,M::Timber,7);
    }
}

// Four articulated horn-backed limbs. The back and belly follow the same
// recurve, with sinew bindings over the splices rather than circular rods.
constexpr double RootZ=9.2,Inner=29.,Outer=26.,Brace=17.,Shelf=5.94,Offset=2.16;
static void Stave(FBench& B,int32 S,bool Tip)
{
    const double K=double(S);
    const double Length=Tip?Outer:Inner;
    const int32 N=Tip?23:17;
    auto Edge=[&](double U,double X,double Y)
    {
        const double Bend=Tip?-5.64*Sn(U*Tau*.5)*(.44+.78*U)+.82*Sn(U*Tau):1.02*Sn(U*Tau*.5);
        const double R=Tip?.82-.19*U+.21*Sn(U*Tau):1.35-.47*U;
        const double W=Tip?2.12-1.21*U+.16*Sn(U*Tau):2.18+.61*Sn(U*Tau*.5);
        return V(Bend+X*R,Y*W,K*Length*U);
    };
    B.Grid(M::Timber,N,14,true,[&](int32 I,int32 J)->FPoint
    {
        const double U=double(I)/(N-1),A=J*Tau/14.;
        const double X=Cs(A),Y=Sn(A)*K;
        const uint32 C=Tip&&U>.72?Char:X<-.67?Burn:X>.75?Hide:Chestnut;
        return {Edge(U,X,Y),C,.95+.12*Sn(A*3.+U*.8)};
    });
    for(double Side:{-1.,1.})
    {
        TArray<V> Stripe;
        for(int32 I=0;I<N;++I)Stripe.Add(Edge(double(I)/(N-1),.04,Side));
        B.Rod(Stripe,.15,Brass,M::Metal,5);
    }
    for(int32 Patch=0;Patch<2;++Patch)
    {
        const double Mid=Tip?(Patch?.683:.082):(Patch?.908:.094);
        B.Grid(M::Cloth,7,12,true,[&](int32 I,int32 J)->FPoint
        {
            const double U=Mid+(I-3.)*.018,A=Tau*J/12.,R=1.14+.025*Cs(I*Tau*.5);
            return {Edge(U,R*Cs(A),R*Sn(A)*K),I==1||I==5?Twine:I%2?Red:Madder};
        });
    }
    if(Tip)
    {
        B.Stud({0.,0.,K*Outer},{.99,1.07,1.01},Brass,M::Metal,9);
        B.Rod({{-.56,0.,K*(Outer-.41)},{1.31,0.,K*(Outer+1.73)},{2.03,0.,K*(Outer+2.02)},
               {2.89,0.,K*(Outer+1.87)}},1.,Milk,M::Timber,8,{.86,.75,.6,.14});
    }
    else B.Stud({0.,0.,K*Length},{1.12,2.2,1.38},Copper,M::Metal,10);
}
static void Grip(FBench& B)
{
    B.Turn({{-9.8,1.57,Burn,2.27},{-8.2,1.86,Hide,2.38},{-6.8,2.02,Chestnut,2.},
            {-4.2,2.27,Hide,1.82},{4.5,2.27,Chestnut,1.83},{5.2,2.,Hide,1.77},
            {6.6,1.79,Burn,1.43},{8.26,1.58,Chestnut,2.12},{9.74,1.32,Hide,2.3}},M::Timber,18);
    B.Band(-7.7,2.45,2.04,Brass,M::Metal,16);
    B.Band(7.94,2.21,1.54,Brass,M::Metal,16);
    B.Rod({{1.,0.,-7.9},{4.77,0.,-6.64},{5.39,0.,-4.3},{5.06,0.,-.16}},
          1.,Copper,M::Metal,9,{1.43,1.38,.99,.54});
    B.Stud({5.22,0.,-4.61},{1.89,2.21,2.02},Brass,M::Metal,10);
    Tack(B,{6.88,0.,-4.61},1.05,Oxide);
    B.Rod({{1.69,0.,5.01},{1.12,2.53,5.15},{-.06,2.26,5.19}},.37,Tooth,M::Timber,6);
}

static V StringPoint(double Pull)
{
    return {-Brace-48.*Pull,Offset,Shelf};
}
static V Elbow(double Pull,double S)
{
    const double A=.057+.287*Pull;
    return {-Inner*Sn(A),0.,S*(RootZ+Inner*Cs(A))};
}
static void Bow(FYardCreature& C,T Hold,double Pull)
{
    C.Part("riser",Hold,Grip);
    const V Nock=StringPoint(Pull);
    for(int32 S:{-1,1})
    {
        const double K=double(S);
        const V Pivot=Elbow(Pull,K);
        const V Rest=Elbow(0.,K)+V(-Outer*Sn(.43),0.,K*Outer*Cs(.43));
        // Intersect the string and the outer limb circles in the bow plane.
        // The arrow sits slightly off centre. Allow for this in each radius.
        const double Line2=(Rest-StringPoint(0.)).SizeSquared()-Offset*Offset;
        const V Delta=Nock-V(0.,Offset,0.)-Pivot;
        const double L=Delta.Size(),D=(L*L+Outer*Outer-Line2)/(2.*L);
        const V Out=V(Delta.Z,0.,-Delta.X)*K;
        const V End=Pivot+(Delta*D+Out*FMath::Sqrt(FMath::Max(0.,Outer*Outer-D*D)))/L;
        const V Root(0.,0.,K*RootZ);
        auto Set=[&](FName Name,V Base,V Last,bool Tip)
        {
            const V Rod=(Last-Base)*K;
            const Q Tilt(V::RightVector,FMath::Atan2(Rod.X,Rod.Z));
            C.Part(Name,T(Tilt,Base)*Hold,[&](FBench& B){Stave(B,S,Tip);});
        };
        Set(S>0?"upperLimb":"lowerLimb",Root,Pivot,false);
        Set(S>0?"upperEar":"lowerEar",Pivot,End,true);
        C.Part(S>0?"upperCord":"lowerCord",Joint(Nock,End,60.)*Hold,[](FBench& B)
        {
            B.Rod({{0.,0.,0.},{0.,0.,60.}},.127,Milk,M::Cloth,6);
            B.Rod({{0.,0.,0.},{0.,0.,6.}},.21,Madder,M::Cloth,6);
            B.Rod({{0.,0.,55.},{0.,0.,60.}},.19,Twine,M::Cloth,6);
        });
    }
}


// Two burnt silk markers trail from the leather pouch. They fall in world
// space instead of pointing out of the chest as it folds to the ground.
static void Streamer(FBench& B,int32 Side)
{
    B.Grid(M::Cloth,16,10,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=I/15.,Vary=J/9.,R=Vary*2.-1.;
        const double Fray=I>13?2.42*Sn(J*5.71)+.89*Cs(J*3.48):0.;
        const double W=(Side>0?3.27:5.21)*(1.-.24*Cs(U*7.3));
        const double H=Side>0?31.1:38.7;
        const uint32 Dye=I==15?Scorch:J==1||J==8?Twine:I==12?Paint:I==13?Red:Side>0?Red:Madder;
        return {{.97*Cs(U*9.2-2.4*R)+.63*Cs(R*5.2),W*R,-U*H+Fray},Dye,
                1.-.36*U+.16*Cs(5.2*R-U*4.19)};
    });
}

// The first part of recovery plucks the string. The archer uses the rest
// to reach for a spare. Carry this across the attack to reload transition.
struct FBeat
{
    double Draw,Aim,Pull,Loose,Fetch,Load,Cast,Throw,Bash,Drive,Duck,Flinch,Down,Set,Release;
    double Kick,Anchor,Slip,Uncurl;
    bool Fired,Loading;
    explicit FBeat(const FCritterPose& P)
    {
        const bool Shot=P.Action=="light"||P.Action=="heavy";
        const double U=P.Progress,After=P.After,Before=P.Before;
        Down=P.Down;
        Fired=Shot&&After>0.;
        Loading=P.Action=="reload";
        const double Catch=FMath::Lerp(Before,Ease(Before),.27);
        Draw=P.Action=="draw"?U:Shot?FMath::Lerp(P.Draw,1.,Catch):0.;
        Loose=Shot?Ease(After,0.,.145):0.;
        Pull=Draw*(1.-Loose);
        const double Raise=FMath::Lerp(FMath::Min(1.,Draw/.94),Ease(Draw,0.,.91),.58);
        Aim=Raise*(Shot?1.-Ease(After,.17,1.):1.);
        Set=Beat(Draw,.03,.31,.41,.91)*(Shot?1.-Ease(After,.0,.05):1.);
        Release=Shot?Beat(After,.0,.17,.22,.62):0.;
        Load=Loading?U:0.;
        Fetch=Loading?1.-Ease(U,.51,1.):Shot?Ease(After,.24,1.):0.;
        Kick=Loose*(1.-Ease(After,.16,.58));
        Anchor=Draw*(Fired?Aim:1.);
        Slip=Fired?4.*Fetch*(1.-Fetch):0.;
        Uncurl=Loose*Ease(After,0.,.25)*(1.-Fetch);
        Cast=P.Action=="cast"?Ease(Before,0.,.52)*(1.-Ease(After,.24,1.)):0.;
        Throw=Cast*Ease(Before,.46,1.)*(1.-Ease(After,.16,.85));
        Bash=P.Action=="bash"?Ease(Before,0.,.65)*(1.-Ease(After,.22,1.)):0.;
        Drive=Bash*Ease(Before,.22,1.)*(1.-Ease(After,0.,.79));
        Duck=P.Action=="dodge"?Beat(U,.02,.33,.62,.98):0.;
        Flinch=FMath::Max(P.Hit,P.Action=="stagger"?Beat(U,0.,.2,.33,1.):0.)*
               (1.-Drive)*(1.-.97*Ease(Aim,.21,.96))*(1.-.91*Throw);
    }
    void Interrupt(const FBeat& Previous,double Weight)
    {
        auto Keep=[&](double& Value,double Old){Value=FMath::Lerp(Value,Old,Weight);};
        Keep(Draw,Previous.Draw);Keep(Aim,Previous.Aim);Keep(Pull,Previous.Pull);
        Keep(Loose,Previous.Loose);Keep(Fetch,Previous.Fetch);Keep(Set,Previous.Set);
        Keep(Cast,Previous.Cast);Keep(Throw,Previous.Throw);Keep(Release,Previous.Release);
        Keep(Kick,Previous.Kick);Keep(Anchor,Previous.Anchor);Keep(Slip,Previous.Slip);
        Keep(Uncurl,Previous.Uncurl);
        Keep(Flinch,Previous.Flinch);
    }
};

static void Animate(FYardCreature& C,const FCritterPose& P)
{
    FBeat A(P);
    if(P.Carry>0.)A.Interrupt(FBeat(C.Outgoing()),P.Carry);
    const double Down=A.Down,Live=1.-Down;
    const double Pace=P.Move*Live,Swing=Pace*Sn(P.Stride),Pump=Pace*Cs(2.*P.Stride);
    const double Air=Live*(.63*Sn(P.Time*2.5)+.22*Cs(P.Time*5.03));
    const double Rest=(1.-A.Aim)*(1.-A.Cast)*(1.-A.Bash);
    // Settle the shoulders before anchoring. Fatigue still affects foot
    // height, but it cannot drag the padded collar through the serving.
    const double SwayWeight=1.-Ease(A.Aim,.09,.78);
    const double Push=FMath::Clamp(P.Gap-19.,85.,105.);
    const double Advance=Push-85.;
    const double SideStep=P.Strafe*A.Duck;
    const double Sag=1.-P.HP;
    V Hips(1.63*Swing+1.03*Air-7.*A.Duck-4.7*A.Flinch+A.Drive*(8.+.57*Advance)-2.*A.Bash-
           3.35*A.Set-1.88*A.Release,
           -7.69*A.Aim-2.73*Swing+8.3*SideStep-3.32*A.Cast+2.4*A.Set+1.53*A.Release,
           88.3+Air-1.64*Pump-1.72*Pace-14.*A.Duck-5.1*A.Flinch-3.4*A.Drive-2.1*Sag-
           3.34*A.Set-1.12*A.Release);
    Hips=FMath::Lerp(Hips,V(-11.,-4.,50.2),Ease(Down,0.,.73));
    const double Turn=FMath::Lerp(18.+37.*A.Aim+4.1*Swing*SwayWeight-30.*A.Throw+25.*A.Drive+
        19.*A.Flinch+12.*A.Duck+7.*P.Guard+1.27*Air+6.21*A.Set+3.87*A.Release,8.,Down);
    const double Lean=FMath::Lerp(6.3+(2.4*Pace+4.1*Sag)*SwayWeight-4.6*A.Aim+8.6*A.Throw+
        (6.8+.39*Advance)*A.Drive+15.*A.Duck-19.*A.Flinch-.77*Air+3.2*A.Set-2.9*A.Release,
        114.,Ease(Down,.32,1.));
    const Q Waist=Attitude(FMath::Lerp(17.+8.*A.Aim+4.*Swing+5.6*A.Set-4.1*A.Flinch,4.,Down),
                           3.*A.Duck+46.*Ease(Down,.27,1.));
    const T Belt(Waist,Hips);
    const Q Body=P.Reaction.Bend(Attitude(Turn,Lean,1.9*Swing*SwayWeight-6.*A.Flinch+4.1*A.Duck+2.2*A.Throw-4.*Down),
                                  5.8*(1.-A.Aim));
    const T Spine(Body,Hips);
    C.Part("tunic",Spine,Coat);
    C.Part("belt",Belt,Girdle);
    const V Pendant=Spine.TransformPosition({17.5,0.,44.69});
    const Q Sway=Attitude(Turn,Lean*.72+2.6*Air-4.8*A.Duck-3.7*Pace,7.3*Swing+4.*Air-8.5*A.Throw);
    C.Part("lamp",T(Sway,Pendant),Lamp);
    for(int32 S:{-1,1})
    {
        const V At=Belt.TransformPosition({12.1,-16.9+1.4*S,-5.31});
        const Q Drift=Attitude(-30.+4.*S,-14.+S*6.5+11.*Pace+4.2*Air+5.2*Swing-8.*Down,
                               -19.+7.*S+4.22*Swing+2.37*Sn(P.Time*4.7+S));
        C.Part(S<0?"broadSilk":"thinSilk",T(Drift,At),[&](FBench& B){Streamer(B,S);});
    }

    const V Head=Spine.TransformPosition({2.41,-.39,70.72});
    const Q Look=Attitude(3.1*Air*Rest-6.7*A.Aim+8.*A.Flinch+26.*Down,
        FMath::Lerp(4.7+2.1*Sag-4.21*A.Aim+.71*Swing-16.*A.Flinch+5.2*A.Duck,97.,Ease(Down,.28,1.)),
        -4.4-5.*A.Aim+3.21*Air*Rest-12.*A.Flinch+11.*Down);
    const T Mask(Look,Head);
    C.Part("mask",Mask,Face);
    const V Eye=Mask.TransformPosition({8.19,3.31-.21*A.Aim,1.06+.16*Air});
    const double Fire=(1.-Ease(Down,.37,.94))*(.93+.22*A.Cast+.14*A.Aim+.08*Air)+.061;
    const double Focus=1.-.21*A.Aim-.44*A.Flinch+.08*Sn(13.3*P.Time);
    C.Part("ember",T(Look,Eye,V(Fire,Fire,Fire*Focus)),[](FBench& B)
    {
        B.Stud({0.,0.,0.},{.49,.94,.66},Sun,M::Ember,12);
        B.Stud({.41,0.,0.},{.12,.19,.47},Red,M::Enamel,7);
        B.Rod({{-.12,.19,.47},{.14,.55,.92},{-.21,.32,1.29}},
              .29,Paint,M::Ember,6,{.37,.24,.06});
    });

    for(int32 S:{-1,1})
    {
        const bool Left=S<0;
        // A narrow retreat still needs a full stationary support phase.
        // Open the heels into two lanes when slipping across the target.
        const double K=double(S),Phase=FMath::Frac(P.Stride/Tau+(Left?0.:.5));
        const double SwingTime=FMath::Max(0.,2.*Phase-1.);
        const double Reach=(.25-Phase+Ease(SwingTime))*FUndeadMotion::Cycle(128.,P.Strafe)*Pace;
        const double Lift=FMath::Square(Sn(UE_DOUBLE_PI*SwingTime))*Pace;
        const double Bank=FMath::Abs(P.Strafe)*Pace;
        const double Set=Left?(1.-Pace)*(A.Set+.8*A.Bash*(1.-A.Drive)):0.;
        const V Hip=Belt.TransformPosition({.22,K*8.74,0.});
        V Ankle(-K*(20.-15.1*Pace+9.5*Bank)+P.Forward*Reach,
            K*(17.1-4.*Pace+9.3*Bank)+FMath::Clamp(P.Strafe*Reach,-23.4,23.4),
            8.2+9.97*Lift+3.98*Set);
        Ankle.X+=Left?(5.2+.34*Advance)*A.Drive:-.92*A.Drive;
        const double Fall=Ease(Down,0.,.81);
        Ankle=FMath::Lerp(Ankle,V(Left?-43.1:-48.,K*20.71-4.,9.27),Fall);
        double Yaw=FMath::Lerp((Left?-8.:41.)*(1.-Pace*.74)+15.*P.Strafe*Pace,K*126.,Fall);
        C.Motion.Plant(!Left,FMath::Max(Set,Lift),Fall,Ankle,Yaw);
        const V Pole(1.,K*(.48+.44*A.Duck)*(1.-Fall),.06);
        const V Knee=Hinge(Hip,Ankle,Pole,44.7,43.);
        const Q Toe=Attitude(Yaw,(16.8-32.1*SwingTime)*Lift*P.Forward-5.92*Fall);
        C.Part(Left?"leftBoot":"rightBoot",T(Toe,Ankle),Boot);
        C.Part(Left?"leftShin":"rightShin",Joint(Ankle,Knee,43.),Shin);
        const Q Cap=Attitude(K*(15.+6.*A.Duck),-9.+5.*Lift+8.*Fall);
        C.Part(Left?"leftKnee":"rightKnee",T(Cap,Knee),KneeCap);
        C.Part(Left?"leftSkirt":"rightSkirt",Joint(Knee,Hip,44.7),[&](FBench& B){Thigh(B,S);});
    }

    const Q CaseAxis=Attitude(8.72,31.32+3.1*Swing-4.3*Down,-5.4+.89*Swing);
    const V Mouth=Hips+V(-1.3,25.84,6.12);
    const T Quiver(CaseAxis,Mouth);
    C.Part("quiver",Quiver,Case);
    for(int32 S:{-1,1})
    {
        const V Attach=Belt.TransformPosition({S*8.12,16.1,3.2});
        const V Lug=Quiver.TransformPosition({S*3.21,-4.73,S>0?-5.9:-22.});
        C.Part(S>0?"frontLoop":"backLoop",Joint(Attach,Lug,15.),[](FBench& B)
        {
            B.Turn({{-.4,1.84,Burn},{0.,2.13,Hide},{14.,1.65,Chestnut},
                    {15.7,1.89,Hide},{16.,.12,Char}},M::Leather,10);
            B.Band(12.,1.98,2.23,Copper,M::Metal,10);
        });
    }
    const V Spare=Quiver.TransformPosition({0.,0.,21.43});

    // Track the charge independently of the string. Let the hand finish
    // behind the jaw while the limbs spring forward after release.
    const double Kick=A.Kick;
    V GripAt=Hips+V(43.16+1.13*Swing,-8.14-1.36*Air,18.72+.76*Air-2.6*Pump);
    GripAt=FMath::Lerp(GripAt,Hips+V(77.82+1.16*Kick,14.56,55.44+1.16*Kick),A.Aim);
    GripAt.X+=22.7*A.Aim*(1.-A.Aim);
    GripAt+=V(14.3*A.Duck-6.4*A.Flinch,-3.4*A.Duck-14.*A.Flinch,-6.3*A.Flinch+4.*A.Duck);
    GripAt=FMath::Lerp(GripAt,Hips+V(26.,-32.,25.),A.Cast);
    GripAt=FMath::Lerp(GripAt,Hips+V(33.,-21.,35.),A.Bash);
    GripAt=FMath::Lerp(GripAt,V(Push,-4.,119.),A.Drive);
    GripAt=FMath::Lerp(GripAt,Hips+V(48.,-11.,39.),P.Guard);
    GripAt=FMath::Lerp(GripAt,V(35.,-49.,8.3),Ease(Down,.2,.98));
    const double Pitch=FMath::Clamp((622.-P.Gap)*.013,-3.,4.1);
    const double Bearing=FMath::Lerp(-22.+1.76*Air-5.*Swing,-.93,A.Aim);
    const Q BowAngle=Attitude(Bearing+80.*A.Bash-14.*A.Cast-22.*A.Duck+6.*P.Guard,
        FMath::Lerp(18.43+1.53*Air+2.7*Swing,Pitch-1.71*Kick,A.Aim)-15.*A.Bash-22.*A.Cast-9.4*A.Flinch,
        FMath::Lerp(27.4+1.62*Swing,6.4,A.Aim)-36.*A.Cast-31.*A.Bash+21.*A.Duck+28.*P.Guard);
    const Q GripAngle=Q::Slerp(BowAngle,Attitude(90.,0.,90.),Ease(Down,.09,.91));
    const T Hold(GripAngle,GripAt);
    Bow(C,Hold,A.Pull);
    C.Part("bowHand",Hold,BowFist);

    const V Nock=Hold.TransformPosition(StringPoint(A.Pull));
    const V Anchor=Hold.TransformPosition(StringPoint(A.Anchor));
    const V Pick=Spare+CaseAxis.RotateVector(V(0.,0.,52.))*Ease(A.Load,0.,.53);
    const V Fletch=FMath::Lerp(Anchor,Pick,A.Fetch);
    const Q Stored=CaseAxis*Q(V::RightVector,90.*Degree);
    const Q ReloadAngle=Q::Slerp(GripAngle,Stored,1.-Ease(A.Load,.4,.9));
    const Q Shaft=A.Loading?ReloadAngle:GripAngle;
    // The game owns the flying dart as soon as contact has passed. The
    // hand rig can now reuse its one shaft for the next one in the quiver.
    const T Arrow=A.Fired?T(Stored,Spare):T(Shaft,A.Loading?Fletch:Nock);
    C.Part("shaft",Arrow,Dart);

    const double Release=A.Loose*(1.-A.Fetch);
    V Hand=Fletch+V(-8.91,5.42,2.61)*Release;
    Hand+=V(7.8,5.1,1.74)*A.Slip;
    Hand=FMath::Lerp(Hand,Hips+V(26.,18.,37.),A.Cast);
    Hand=FMath::Lerp(Hand,Hips+V(68.,10.,48.),A.Throw);
    Hand=FMath::Lerp(Hand,Hips+V(19.,21.,33.),A.Bash);
    Hand=FMath::Lerp(Hand,Hips+V(29.,21.,25.),Ease(Down,.1,.44));
    Hand=FMath::Lerp(Hand,V(44.,33.,8.32),Ease(Down,.33,.98));
    const double Reach=A.Fetch*(1.-Ease(A.Load,.1,.74));
    Q Wrist=Q::Slerp(GripAngle,Attitude(12.,-18.,4.),Reach);
    Wrist=Q::Slerp(Wrist,Attitude(-21.,-23.,-22.),A.Cast);
    Wrist=Q::Slerp(Wrist,Attitude(-6.,-18.,-11.),A.Throw);
    Wrist=Q::Slerp(Wrist,Attitude(-18.,-34.,22.),A.Bash);
    Wrist=Q::Slerp(Wrist,Attitude(19.,0.,6.),Down);
    const T StringHand(Wrist,Hand);
    C.Part("drawHand",StringHand,Palm);
    const double Open=FMath::Max(A.Cast,FMath::Max(.73*A.Uncurl,.53*Down));
    Fingers(C,StringHand,Open);
    const V Spell=StringHand.TransformPosition({6.16,-.87,1.3});
    const double Spark=.024+A.Cast*(.89+.27*Sn(21.*P.Time)+.51*A.Throw)*(1.-Ease(P.After,0.,.29));
    const V Coals=FMath::Lerp(Hand,Spell,A.Cast);
    C.Part("signal",T(Attitude(57.*A.Cast,12.,315.*P.Time),Coals,V(Spark)),[](FBench& B)
    {
        B.Stud({0.,0.,0.},{1.81,1.7,1.73},Sun,M::Ember,10);
        for(int32 J=0;J<7;++J)
        {
            const double D=J*Tau/7.;
            B.Rod({{.3,.92*Cs(D),.92*Sn(D)},{.61,2.41*Cs(D+.44),2.41*Sn(D+.44)},
                   {-1.8,4.*Cs(D+.96),4.*Sn(D+.96)}},.37,Paint,M::Ember,5,{.49,.32,.06});
        }
    });

    for(int32 S:{-1,1})
    {
        const bool Left=S<0;
        const V Shoulder=Spine.TransformPosition({.44,19.14*S,50.2});
        const V Cuff=Left?Hold.TransformPosition({-7.19,-1.64,-.68}):
                           StringHand.TransformPosition({-7.29,2.04,-1.74});
        V Pole=Left?V(.16,-1.,-.83+.34*A.Aim):
            V(-.15-.61*A.Aim-.52*A.Fetch,1.,(-1.+.89*A.Aim)*(1.-.81*A.Fetch));
        Pole=FMath::Lerp(Pole,V(-.43,1.21*S,.18),Ease(Down,.21,.92));
        const V Bend=Hinge(Shoulder,Cuff,Pole,32.7,28.85);
        C.Part(Left?"leftSleeve":"rightSleeve",Joint(Bend,Shoulder,32.7),[&](FBench& B){Sleeve(B,S);});
        C.Part(Left?"leftBracer":"rightBracer",Joint(Cuff,Bend,28.85),[&](FBench& B){Bracer(B,S);});
    }

    const V Boss=Hold.TransformPosition({7.12,0.,-4.61});
    C.Socket("chest",Spine.TransformPosition({5.5,0.,39.}));
    C.Socket("head",Head);C.Socket("eyes",Eye);
    C.Socket("left",GripAt);C.Socket("right",Hand);C.Socket("hand",Spell);
    C.Socket("weapon",GripAt);C.Socket("shield",Boss);
    const V Point=Hold.TransformPosition(StringPoint(A.Pull)+V(74.,0.,0.));
    C.Socket("tip",P.Action=="bash"?Boss:Point);
    C.Socket("nock",A.Loading?Fletch:Nock);
    C.Socket("muzzle",A.Loading?Arrow.TransformPosition({74.,0.,0.}):Point);
}
}

void YardCreatures::Archer(FYardCreature& C,const FCritterPose& P)
{
    // The crossing has an explicit reload. The Vault goes straight to
    // idle with the fingers in the quiver. Finish that pickup on the rig's
    // own clock, yielding immediately to an attack or an interruption.
    auto& Start=C.Motion.FetchAt;
    FCritterPose Draw=P;
    if((P.Action=="light"||P.Action=="heavy")&&P.After>0.)
        Start=P.Time+(1.-P.Progress)*P.Duration;
    else if(Start>=0.&&(P.Action=="idle"||P.Action=="move")&&P.Time-Start<.41)
    {
        Draw.Action="reload";
        Draw.Progress=FMath::Clamp((P.Time-Start)/.41,0.,1.);
    }
    else Start=-1.;
    YardArcher::Animate(C,Draw);
}

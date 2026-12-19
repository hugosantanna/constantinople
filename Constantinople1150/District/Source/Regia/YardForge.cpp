#include "YardForge.h"
#include "YardForgeTools.h"
#include "ProceduralMeshComponent.h"

namespace YardForge
{
bool Bow(FName Id){return Id=="bow"||Id=="longbow";}
bool Launcher(FName Id){return Bow(Id)||Id=="crossbow";}
bool TwoHands(FName Id){return Id=="longsword"||Id=="staff"||Id=="spear"||Id=="froststaff";}

double Length(FName Id)
{
    if(Id=="sword")return 85.6;
    if(Id=="axe")return 67.2;
    if(Id=="mace")return 62.8;
    if(Id=="longsword")return 105.2;
    if(Id=="spear")return 149.;
    if(Id=="staff")return 106.4;
    if(Id=="emberblade")return 87.;
    if(Id=="froststaff")return 107.9;
    if(Id=="arrow")return 38.;
    if(Id=="bolt")return 22.;
    return 0.;
}

static void Pommel(FBench& B,bool Long,bool Fire)
{
    const double End=Long?-32.1:-7.1;
    B.Turn({{End-2.4,.8,Iron},{End,1.5,Iron},{5.8,1.5,Iron},{9.,2.2,Iron}});
    B.Wrap(End,5.6,1.61,Fire?Wine:Dark,Fire?0xac4f32:0x694235,Long?31:12);
    B.Band(End,1.86,1.1);
    B.Band(5.6,1.86,1.1);
    if(Long)
    {
        B.Band(-18.9,1.86,.65);
        B.Band(-8.6,1.86,.65);
        B.Turn({{End-7.8,.2,Iron},{End-7.4,1.7,Steel},{End-5.2,2.5,Iron},
            {End-2.2,2.2,Steel},{End-1.2,1.7,Iron},{End,1.4,Iron}},EFinish::Metal,10);
        B.Band(End-4.6,2.56,.6,Gilt,EFinish::Metal,10);
        return;
    }
    constexpr double X[]={-2.,-1.9,-1.6,-1.2,1.2,1.6,1.9,2.};
    constexpr double Shape[]={.04,.4,.83,1.,1.,.83,.4,.04};
    B.Grid(EFinish::Metal,8,24,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/24.,R=3.3*Shape[I];
        return {{X[I],R*FMath::Cos(A),End-3.1-R*FMath::Sin(A)},(I==3||I==4)?Iron:Brass};
    });
    for(double Sign:{-1.,1.})
    {
        B.Stud({1.8*Sign,0.,End-3.1},{.6,1.1,1.1},Fire?0xff9e39:Iron,Fire?EFinish::Ember:EFinish::Metal);
        for(int32 I=0;I<8;++I)
        {
            const double A=I*Tau/8.;
            B.Pin({1.7*Sign,2.06*FMath::Cos(A),End-3.1+2.06*FMath::Sin(A)},.28);
        }
    }
}

static void Blade(FBench& B,double Tip,bool Long,bool Fire)
{
    // Stations along a tapered blade. The hollow, shoulder and final edge
    // have different thickness, so the highlight travels across a cut.
    const uint32 Face=Fire?0x464453:0xacb4ba,Gutter=Fire?0x292534:0x626e7a;
    const double Width=Long?2.9:Fire?3.6:2.7;
    struct FBevel { double T,R; uint32 C; };
    TArray<FBevel> Profile={{-1.,.03,Bright},{-.92,.32,Bright},{-.58,1.,Face},{-.51,1.,Face},{-.38,.62,Gutter}};
    if(Long)Profile.Append({{-.21,.59,Gutter},{-.15,.94,Face},{0.,1.04,Steel},{.15,.94,Face},{.21,.59,Gutter}});
    Profile.Append({{.38,.62,Gutter},{.51,1.,Face},{.58,1.,Face},{.92,.32,Bright},{1.,.03,Bright}});
    const double Z[]={6.7,10.7,16.,Tip*.46,Tip*.69,Tip*.82,Tip*.94,Tip};
    constexpr double W[]={1.,1.,.99,.885,.75,.609,.4,.006};
    constexpr double D[]={1.,1.,1.,.84,.72,.65,.45,.03};
    B.Grid(EFinish::Metal,8,Profile.Num()*2,true,[&](int32 I,int32 J)->FPoint
    {
        const bool Reverse=J>=Profile.Num();
        const auto& P=Profile[Reverse?Profile.Num()*2-1-J:J];
        const double X=I<5?P.R:1.-FMath::Abs(P.T)*.97;
        return {{(Reverse?-.57:.57)*D[I]*X,Width*W[I]*P.T,Z[I]},P.C};
    });
    for(double Sign:{-1.,1.})
    {
        for(double Y:{-1.,1.})
            B.Rod({{Sign*.49,.2*Y,9.2},{Sign*.56,.6*Y,11.7},{Sign*.5,.4*Y,13.5},
                {Sign*.59,1.12*Y,15.6},{Sign*.42,0.,18.1}},.105,Gilt,EFinish::Metal,6);
        if(!Fire)continue;
        TArray<FVector> Line;
        TArray<double> Weight;
        for(int32 I=0;I<28;++I)
        {
            const double T=I/27.;
            Line.Emplace(Sign*.48*(1.-.63*T*T),.65*(1.-T)*FMath::Sin(I*2.5+.1),9.3+75.*T);
            Weight.Add(.36-.351*T);
        }
        B.Rod(Line,0.,0xffb950,EFinish::Ember,7,Weight);
        for(int32 I:{3,6,10,15,18})
        {
            const auto& P=Line[I];
            const double Dir=I%2?1.:-1.;
            B.Rod({P,{Sign*.57,Dir,P.Z+1.8},{P.X,Dir*2.05,P.Z+4.2}},0.,0xff7f23,EFinish::Ember,6,{.18,.126,.016});
        }
    }
}

static void Sword(FBench& B,FName Id)
{
    const bool Long=Id=="longsword",Fire=Id=="emberblade";
    Pommel(B,Long,Fire);
    Blade(B,Length(Id),Long,Fire);
    const double Span=Long?17.8:Fire?13.7:12.2;
    for(double Sign:{-1.,1.})
    {
        TArray<FVector> Rail;
        TArray<double> Gauge;
        for(int32 I=0;I<15;++I)
        {
            const double T=I/14.;
            const double Curl=Fire?8.4*T*T:Long?-3.4*T*T:1.6*FMath::Sin(T*3.2)-2.3*T*T;
            Rail.Emplace(0.,Span*T*Sign,7.4+Curl);
            Gauge.Add(1.8-1.2*FMath::Sqrt(T)+.3*FMath::Cos(T*Tau));
        }
        B.Rod(Rail,0.,Fire?Ebony:Long?Iron:Bronze,EFinish::Metal,9,Gauge);
        B.Stud(Rail.Last(),{1.1,1.3,1.2},Brass);
        for(int32 I=0;I<15;++I)Rail[I].Z+=Gauge[I]*.932;
        B.Rod(Rail,.2,Gilt,EFinish::Metal,6);
        if(Fire)
        {
            B.Rod({{0.,0.,6.9},{0.,Sign*4.4,11.5},{0.,Sign*6.8,17.8},{0.,Sign*6.,21.5}},
                0.,Brass,EFinish::Metal,8,{1.6,1.1,.7,.03});
            B.Pin({0.,Sign*6.2,16.},.61,0xff9521,EFinish::Ember);
        }
        B.Stud({1.5*Sign,0.,7.6},{.9,2.6,2.1},Brass,EFinish::Metal,12);
        B.Stud({2.3*Sign,0.,7.6},{.4,1.4,1.3},Fire?0xffad29:Long?Blue:Wine,Fire?EFinish::Ember:EFinish::Enamel);
    }
}

static void Handle(FBench& B,double End,uint32 Grain)
{
    B.Turn({{-11.9,1.2,Grain},{-9.9,1.9,Grain},{-6.,1.6,Grain},{8.1,1.5,Grain},
        {End*.47,1.4,Grain},{End*.72,1.55,Grain},{End,2.,Grain}},EFinish::Timber,18);
    B.Wrap(-8.6,9.1,1.65,Dark,Russet,16);
    for(double Z:{-9.6,9.3,End-11.7})B.Band(Z,2.,.9);
    B.Turn({{-13.5,.4,Iron},{-12.8,1.8,Steel},{-11.2,2.1,Iron},{-9.8,1.9,Iron}});
    B.Band(-11.4,2.2,.5,Gilt);
}

static void Axe(FBench& B,double H)
{
    Handle(B,H+3.9,Wood);
    B.Turn({{H-10.5,1.8,Iron},{H-6.7,2.3,Iron},{H+4.7,2.5,Iron},{H+6.2,2.3,Steel},{H+6.5,.6,Iron}},
        EFinish::Metal,14);
    // Hammer back, narrowed cheeks, dropped beard and curved cutting strip.
    struct FBit {double Y,Lo,Hi,Half;uint32 C;};
    constexpr FBit Rows[]={
        {-7.5,-2.6,2.9,2.1,Bright},{-6.7,-2.5,2.8,2.1,Steel},{-3.9,-2.3,2.5,1.7,Iron},
        {-1.4,-4.2,4.1,2.1,Iron},{2.4,-4.3,4.1,2.2,Iron},{5.2,-3.5,4.3,1.9,Steel},
        {8.2,-6.1,5.1,1.3,Steel},{9.6,-11.2,6.2,1.,Iron},{10.2,-15.5,6.4,.9,Iron},
        {10.9,-16.7,6.6,.8,Steel},{14.6,-14.3,7.6,.4,Steel},{15.7,-13.9,7.9,.29,Bright},
        {17.1,-13.3,8.3,.022,Bright},{17.108,-13.3,8.3,.001,Bright}};
    B.Grid(EFinish::Metal,UE_ARRAY_COUNT(Rows),34,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& R=Rows[I];
        const double T=(J<17?16-J:J-17)/16.;
        const double Edge=FMath::Max(0.,R.Y-5.);
        return {{(J<17?1.:-1.)*R.Half*(.96-.14*FMath::Cos(Tau*T)),
                 R.Y+Edge*.19*FMath::Sin(UE_DOUBLE_PI*T),H+R.Lo+(R.Hi-R.Lo)*T},R.C};
    });
    B.Band(H-7.4,2.6,.9);
    B.Band(H+4.5,2.67,.9);
    for(double Sign:{-1.,1.})
    {
        B.Pin({Sign*2.31,0.,H+.6},.92,Brass);
        B.Pin({Sign*1.95,5.2,H+.6},.52,Brass);
        B.Pin({Sign*1.37,8.8,H+.6},.41,Brass);
        B.Rod({{.86*Sign,11.,H-12.6},{.86*Sign,11.4,H-9.},{.87*Sign,11.4,H-1.8},{.86*Sign,10.6,H+5.3}},
              .11,Brass);
    }
}

static void Mace(FBench& B,double H)
{
    Handle(B,H,0x653527);
    B.Turn({{22.,1.5,Iron},{24.,1.7,Steel},{H-10.6,1.9,Iron},{H-8.1,2.6,Steel},{H+6.1,2.4,Iron},
        {H+8.3,1.8,Steel},{H+9.6,.16,Bright}},EFinish::Metal,16);
    for(double Z:{24.4,30.,H-10.7,H-7.8,H+6.4})B.Band(Z,Z>50.?2.9:1.95,.9);
    constexpr double Depth[]={-9.4,-6.9,-3.1,-.9,1.9,5.4,7.};
    constexpr double Width[]={2.2,4.4,7.1,6.1,7.4,4.6,1.8};
    constexpr double Wall[]={-.9,-.7,-.2,.2,.7,.9};
    for(int32 K=0;K<7;++K)
    {
        const double A=K*Tau/7.,S=FMath::Sin(A),C=FMath::Cos(A);
        B.Grid(EFinish::Metal,7,6,true,[&](int32 I,int32 J)->FPoint
        {
            const double X=Wall[J];
            const double Y=J==0||J==5?1.9:J==1||J==4?Width[I]-1.2:Width[I];
            return {{X*C+Y*S,Y*C-X*S,H+Depth[I]},J==2||J==3?Bright:J==0||J==5?Iron:Steel};
        });
        B.Pin({3.2*S,3.2*C,H-5.8},.37);
    }
}

static void SpearHead(FBench& B,double Tip)
{
    const double Z=Tip-36.3;
    B.Turn({{Z-9.8,2.,Iron},{Z-9.3,2.2,Steel},{Z,1.5,Iron},{Z+7.2,.9,Steel}});
    B.Band(Z-8.2,2.3,1.2);
    B.Band(Z-4.6,2.05,.5,Gilt);
    const double P[]={Z-1.4,Z+1.2,Z+6.9,Z+11.1,Tip-13.1,Tip};
    constexpr double Radius[]={.8,2.3,4.2,3.9,2.3,.02};
    constexpr double X[]={.015,.3,.5,1.,.5,.3};
    constexpr double Y[]={1.,.82,.18,0.,-.18,-.82};
    B.Grid(EFinish::Metal,6,12,true,[&](int32 I,int32 J)->FPoint
    {
        const double Sign=J<6?-1.:1.,R=Radius[I];
        const int32 K=J%6;
        return {{Sign*X[K]*FMath::Min(1.,R/1.7),-Sign*Y[K]*R,P[I]},
                K==0||K==3?Bright:K==1||K==5?Steel:Iron};
    });
    for(double Sign:{-1.,1.})
    {
        B.Pin({1.81*Sign,0.,Z-6.7},.4);
        B.Rod({{0.,0.,Z-4.9},{0.,Sign*6.8,Z-4.2},{0.,Sign*8.9,Z-1.9}},
            0.,Brass,EFinish::Metal,8,{1.1,.8,.11});
    }
}

static void Crystal(FBench& B,double Tip)
{
    const double Start=Tip-26.3;
    B.Turn({{Start-4.8,1.7,Iron},{Start,3.,Steel},{Start+2.3,2.7,Iron},{Start+4.4,4.4,Brass}},EFinish::Metal,8);
    for(int32 I=0;I<6;++I)
    {
        const double A=I*Tau/6.;
        TArray<FVector> Claw;
        TArray<double> Gauge;
        for(int32 J=0;J<11;++J)
        {
            const double T=J*.1,D=2.4+5.2*FMath::Square(FMath::Sin(2.51*T));
            Claw.Emplace(D*FMath::Sin(A+T*.59),D*FMath::Cos(A+T*.59),Start+22.1*T);
            Gauge.Add(1.2*(1.-FMath::Pow(T,1.4))+.02);
        }
        B.Rod(Claw,0.,I%2?Steel:Brass,EFinish::Metal,6,Gauge);
        B.Pin(Claw[7],.9,0x97edfc,EFinish::Ice);
    }
    B.Turn({{Start+2.2,.1,Blue},{Start+7.4,3.6,0x74ceff},{Tip-9.4,4.4,0x84dcff},{Tip,.05,Bright}},EFinish::Ice,6);
}

static void Pole(FBench& B,FName Id)
{
    const bool Cold=Id=="froststaff",Spear=Id=="spear";
    const double Tip=Length(Id),End=Spear?Tip-34.:Cold?Tip-23.:Tip,Foot=Spear?-34.6:-37.55;
    const uint32 C=Cold?0x46414b:Wood;
    B.Turn({{Foot,1.4,C},{Foot+9.1,1.7,C},{-27.8,1.5,C},{-12.5,1.4,C},
        {.6,1.5,C},{26.,1.6,C},{End-10.,1.55,C},{End,1.7,C}},EFinish::Timber);
    for(double Z:{-25.5,0.})
    {
        B.Wrap(Z-6.3,Z+6.3,1.6,Cold?Blue:Dark,Cold?0x608098:Russet,12);
        for(double Sign:{-1.,1.})B.Band(Z+Sign*6.5,1.75,.4,Cold?Steel:Brass);
    }
    B.Turn({{Foot-1.3,.2,Iron},{Foot-1.1,1.9,Iron},{Foot+(Spear?1.81:4.6),1.9,Iron},{Foot+(Spear?2.21:5.1),1.5,Steel}});
    B.Band(Foot+(Spear?.52:2.4),2.1,.8);
    B.Band(End-17.,1.77,.7);
    if(Spear)SpearHead(B,Tip);
    else if(Cold)Crystal(B,Tip);
    else
    {
        B.Wrap(End-14.1,End-5.6,1.73,Wine,Flax,8);
        B.Turn({{End-6.1,1.7,Iron},{End-4.9,2.1,Iron},{End-.6,1.9,Steel},{End,.3,Iron}});
        B.Band(End-4.3,2.2,.9);
        B.Band(End-1.7,2.,.6,Gilt);
    }
}

// Small glazed pilgrim bottle. The hand grips the leather at z=0.
// Its pitched, hollow lip is the animation contact, 76 mm above the grip.
static void Flask(FBench& B,FName Id)
{
    const bool Red=Id=="red",BlueGlaze=Id=="blue";
    const uint32 Deep=Red?0x661d2d:BlueGlaze?0x13315e:0x154339;
    const uint32 Clay=Red?0xcf4138:BlueGlaze?0x257ccc:0x2ba073;
    const uint32 Light=Red?0xfc8654:BlueGlaze?0x67ccea:0x71daa5;
    B.Turn({{-12.6,.12,Deep},{-12.55,1.76,Deep},{-12.29,2.08,Clay},
            {-11.88,2.08,Clay},{-11.27,2.74,Clay},{-10.12,3.24,Clay},
            {-9.09,3.42,Light},{-7.78,3.31,Clay},{-6.91,3.02,Deep},
            {-6.13,2.36,Clay},{-5.47,1.68,Light},{-5.32,1.56,Clay},
            {3.68,1.56,Clay},{4.2,1.32,Light},{5.42,.81,Clay},
            {6.87,.78,Deep},{7.04,.95,Clay},{7.34,.95,Light},{7.6,.81,Clay},
            {7.6,.59,Dark},{7.31,.59,Deep},{6.82,.59,Ebony},{4.1,.83,Ebony},
            {3.8,.06,Ebony}},EFinish::Enamel);
    B.Wrap(-5.15,3.57,1.57,Dark,Russet,11);
    B.Band(-12.02,2.19,.35,Bronze);
    B.Band(-5.23,1.77,.44);
    B.Band(3.69,1.69,.41);
    B.Band(6.74,.86,.11);
    // Distinguish the contents in silhouette and by touch as well as glaze.
    const int32 Belts=Red?1:BlueGlaze?2:3;
    for(int32 J=0;J<Belts;++J)
        B.Band(-8.98+.43*(J-.5*(Belts-1)),3.53,.18,Gilt);
    for(int32 J=0;J<8;++J)
    {
        const double A=Tau*J/8.;
        const FVector Ray(FMath::Cos(A),FMath::Sin(A),0.);
        auto Relief=[&](double Radius,double Z){return Ray*Radius+FVector(0.,0.,Z);};
        B.Rod({Relief(2.41,-6.21),Relief(3.06,-7.),Relief(3.37,-8.),
            Relief(3.45,-8.84),Relief(3.35,-9.97),Relief(2.8,-11.2)},.095,Light,EFinish::Enamel,6);
    }
}

void Build(UProceduralMeshComponent& Mesh,FName Id)
{
    Mesh.ClearAllMeshSections();
    FBench B;
    if(Id=="sword"||Id=="longsword"||Id=="emberblade")Sword(B,Id);
    else if(Id=="axe")Axe(B,Length(Id));
    else if(Id=="mace")Mace(B,Length(Id));
    else if(Id=="staff"||Id=="spear"||Id=="froststaff")Pole(B,Id);
    else if(Id=="red"||Id=="blue"||Id=="green")Flask(B,Id);
    else if(Launcher(Id)){LauncherStock(B,Id);Spring(B,Id,0.);}
    else if(Id=="arrow"||Id=="bolt")Projectile(B,Id);
    else if(Id=="buckler"||Id=="roundshield"||Id=="kite")Shield(B,Id);
    else if(!Id.IsNone())Armour(B,Id);
    B.Apply(Mesh);
}

void Draw(UProceduralMeshComponent& Mesh,FName Id,double Amount)
{
    if(!Launcher(Id))return;
    FBench B;
    Spring(B,Id,FMath::Clamp(Amount,0.,1.));
    B.Apply(Mesh,true);
}
}

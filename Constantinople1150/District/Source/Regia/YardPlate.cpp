#include "YardForgeTools.h"

namespace YardForge
{
void Shield(FBench& B,FName Id)
{
    const bool Kite=Id=="kite",Small=Id=="buckler";
    const double R=Small?20.7:Kite?31.8:35.2;
    const double Bow=Small?3.1:5.2,Depth=Small?7.4:8.,Thick=Small?.9:1.9;
    const uint32 C=Small?0x434953:Kite?0x24516a:0x8c3525;
    const uint32 Second=Small?0x7a7d87:Kite?0xc3ac7c:0xb96335;
    const EFinish Finish=Small?EFinish::Metal:EFinish::Enamel;
    const int32 N=Kite?96:80;
    // Shaping the lower half independently keeps the hand behind the broad
    // shoulder, rather than putting it halfway down the tail of the kite.
    auto Point=[&](double A,double T,double Detail)
    {
        const double Z=FMath::Cos(A),X=FMath::Sin(A);
        const bool Tail=Kite&&Z<0.;
        return FVector(X*R*T*(Tail?1.-.85*Z*Z:1.),Depth+Bow*(1.-T*T)+Detail,
            Z*T*R*(Tail?2.03:Kite?1.03:1.));
    };
    auto Strip=[&](const TArray<FVector2D>& Steps,EFinish Mat,uint32 Dye)
    {
        B.Grid(Mat,Steps.Num(),N,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=J*Tau/N;
            return {Point(A,Steps[I].X,Steps[I].Y),Dye,.976+.032*FMath::Cos(11.*A)};
        });
    };
    Strip({{.98,-Thick},{.8,-Thick},{.6,-Thick},{.3,-Thick},{.002,-Thick}},
          Small?EFinish::Metal:EFinish::Timber,Small?Iron:0x774730);
    Strip({{.002,0.},{.24,0.},{.43,0.},{.62,0.},{.8,0.},{.96,0.},{1.,0.}},Finish,C);
    Strip({{.912,-Thick-.1},{.993,-Thick-.2},{1.007,-Thick},{1.007,.2},{.99,.7},{.931,.5},{.922,-.2}},
          EFinish::Metal,Small?Brass:Iron);
    Strip({{.904,.03},{.908,.31},{.927,.31},{.929,.03}},EFinish::Metal,Brass);
    Strip({{.756,.17},{.766,.17}},EFinish::Metal,Gilt);
    Strip({{.382,.15},{.397,.15}},Finish,Small?Brass:Second);
    const int32 Rays=Small?10:Kite?8:12;
    for(int32 I=0;I<Rays;++I)
    {
        const double A=I*Tau/Rays;
        for(double Sign:{-1.,1.})
        {
            const double D=Tau/Rays*Sign;
            constexpr double Q[]={.291,.425,.579,.736},W[]={.153,.245,.083,.008};
            B.Grid(Finish,4,2,false,[&](int32 J,int32 K)->FPoint
            {
                return {Point(A+D*(K==0?.001:W[J]),Q[J],.17),I%2?Second:Small?Brass:0xe1bf82};
            });
            TArray<FVector> Loop;
            for(int32 J=0;J<=6;++J)
                Loop.Add(Point(A+D*J*.083,.786+.08*FMath::Sin(J*UE_DOUBLE_PI/6.),.22));
            B.Rod(Loop,.176,Brass,EFinish::Metal,5);
        }
        for(double K:{.25,.75})B.Pin(Point(A+K*Tau/Rays,.875,.1),Small?.48:.68,Gilt);
        B.Pin(Point(A,.96,.6),Small?.44:.63,Gilt);
    }
    // Back-facing boards and bronze braces are deliberately modelled.
    // Looking over a shoulder gives the player this view most often.
    if(!Small)for(double X:{-.74,-.44,-.15,.15,.44,.74})
    {
        TArray<FVector> Line;
        for(int32 I=0;I<=48;++I)
        {
            const double Z=.866*(I/24.-1.);
            double U=X;
            if(Kite&&Z<0.)
            {
                double Low=FMath::Abs(X),High=1.;
                for(int32 Step=0;Step<9;++Step)
                {
                    const double M=.5*(Low+High);
                    if(M*(1.-.85*Z*Z/(M*M+Z*Z))<FMath::Abs(X))Low=M;
                    else High=M;
                }
                U=FMath::Sign(X)*High;
            }
            const double D=FMath::Sqrt(U*U+Z*Z);
            if(D<.907)Line.Add(Point(FMath::Atan2(U,Z),D,-Thick-.043));
        }
        B.Rod(Line,.126,Dark,EFinish::Leather,5);
    }
    const double Boss=Small?7.8:8.4;
    constexpr double Width[]={.002,.13,.3,.45,.61,.67,.73,.93,1.,1.};
    constexpr double High[]={7.,6.9,6.4,5.8,4.2,2.1,1.5,1.5,.9,0.};
    B.Grid(EFinish::Metal,10,32,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/32.,D=Width[I]*Boss;
        return {{D*FMath::Sin(A),Depth+Bow+High[I],D*FMath::Cos(A)},I>=6?Brass:Small?Iron:Steel};
    });
    for(int32 I=0;I<10;++I)
    {
        const double A=I*Tau/10.;
        B.Pin({.834*Boss*FMath::Sin(A),Depth+Bow+1.6,.834*Boss*FMath::Cos(A)},.45);
    }
    B.Stud({0.,Depth+Bow+6.9,0.},{1.9,.6,1.9},Gilt);
    B.Wrap(-7.8,7.8,1.63,Dark,Russet,13);
    for(double Sign:{-1.,1.})
    {
        B.Band(Sign*7.4,1.9,.9);
        B.Rod({{0.,0.,Sign*6.9},{0.,.7,Sign*8.5},{0.,3.8,Sign*10.3},{0.,Depth+Bow-1.7,Sign*11.}},
              0.,Iron,EFinish::Metal,10,{1.4,1.6,1.4,1.9});
        B.Stud({0.,Depth+Bow-Thick-.9,Sign*11.6},{3.2,.9,3.1},Brass);
        TArray<FVector> Brace;
        for(int32 I=0;I<=16;++I)
        {
            const double X=.74*(I/8.-1.);
            const double Z=Sign*.36;
            Brace.Add(Point(FMath::Atan2(X,Z),FMath::Sqrt(X*X+Z*Z),-Thick-.36));
        }
        B.Rod(Brace,.64,Small?Brass:Russet,Small?EFinish::Metal:EFinish::Leather);
        for(int32 I:{0,4,12,16})B.Pin(Brace[I],.79,Brass);
    }
}

static void Head(FBench& B,FName Id)
{
    const bool Hood=Id=="hood",Ridge=Id=="ridge";
    const uint32 C=Hood?0x394c5d:Ridge?0x5b6370:0x78828c;
    const auto F=Hood?EFinish::Cloth:EFinish::Metal;
    // The brow line rises above the eyes but drops to cover the back of
    // the skull. Keep the open nasal guard narrow enough for both pupils.
    auto Bowl=[&](double T,double A,double Extra)
    {
        const double Edge=5.4-5.9*(1.-FMath::Cos(A))-(Hood?3.4:1.2);
        const double Shape=FMath::Sqrt(FMath::Max(.0001,1.-FMath::Pow(T,3.73)));
        return FVector(-FMath::Sin(A)*(10.42+Extra)*Shape,
            FMath::Cos(A)*(12.51+Extra)*Shape-.25,(1.-T)*Edge+T*(Ridge?19.8:18.5));
    };
    B.Grid(F,17,40,true,[&](int32 I,int32 J)->FPoint
    {
        return {Bowl(I/16.,J*Tau/40.,Hood?.65:0.),C,.91+.075*FMath::Sin(J*1.46)};
    });
    for(double Lift:{0.,1.3})
    {
        TArray<FVector> Rim;
        for(int32 I=0;I<=40;++I)Rim.Add(Bowl(0.,I*Tau/40.,Hood?.66:.07)+FVector(0.,0.,Lift));
        B.Rod(Rim,.47,Hood?Flax:Brass,Hood?EFinish::Cloth:EFinish::Metal);
    }
    for(int32 J=0;J<16;++J)
    {
        const double A=J*Tau/16.;
        B.Pin(Bowl(0.,A,.13)+FVector(0.,0.,.65),.43,Gilt);
        if(J%4!=0||Hood)continue;
        TArray<FVector> Seam;
        for(int32 I=1;I<=20;++I)Seam.Add(Bowl(I/20.,A,.22));
        B.Rod(Seam,J%8==0&&Ridge?1.08:.46,Ridge?Gilt:Brass);
    }
    if(!Hood)
    {
        B.Rod({{0.,12.37,5.},{0.,13.01,2.1},{0.,13.8,-2.9}},.77,Brass);
        B.Stud({0.,12.55,5.1},{1.73,.61,1.62},Gilt);
    }
    for(double Sign:{-1.,1.})
    {
        B.Grid(F,4,8,false,[&](int32 I,int32 J)->FPoint
        {
            const double A=Sign*(1.05+J*(Hood?.305:.112));
            auto P=Bowl(.05,A,Hood?.66:.18);
            P.Z-=I*(Hood?4.9:2.84);
            P.Y-=I*1.02;
            P.X*=1.-I*.041;
            return {P,I==3?(Hood?Flax:Brass):C};
        });
    }
    if(Ridge)
        B.Rod({{0.,11.,10.},{0.,8.,18.},{0.,1.,21.3},{0.,-7.,18.},{0.,-13.,10.},{0.,-16.,5.}},
            0.,Wine,EFinish::Cloth,12,{.39,1.47,2.13,2.4,1.97,.19});
}

static void Chest(FBench& B,FName Id)
{
    const bool Mail=Id=="mail",Scale=Id=="lamellar",Soft=Id=="robe"||Id=="linen";
    const uint32 Colour=Soft?(Id=="robe"?Blue:0xc9ae84):Mail?0x67686d:Scale?Iron:0x6a3925;
    const EFinish F=Soft?EFinish::Cloth:Mail||Scale?EFinish::Metal:EFinish::Leather;
    // Front half of a cuirass. The back remains free for the simulated
    // mantle and bag. The lower rim clears the hips when the wearer ducks.
    auto Panel=[](double T,double A,double Extra)
    {
        const double Width=17.35+3.9*FMath::Sin(T*2.62);
        const double Depth=15.76+1.66*FMath::Sin(T*3.27);
        const double C=FMath::Cos(A);
        return FVector(-FMath::Sin(A)*(Width+Extra),
            5.16+C*(Depth+Extra),-6.8+T*(31.7-2.6*C)-2.2*C*(1.-T));
    };
    B.Grid(F,17,35,false,[&](int32 I,int32 J)->FPoint
    {
        const double T=I/16.,A=(J-17)*.087;
        return {Panel(T,A,.11*FMath::Cos(J*2.71)),Colour,.93+.07*FMath::Cos(3.*I+.73*J)};
    });
    for(double T:{.015,.988})
    {
        TArray<FVector> Edge;
        for(int32 J=-17;J<=17;++J)Edge.Add(Panel(T,J*.087,.13));
        B.Rod(Edge,.48,Soft?Flax:Brass,Soft?EFinish::Cloth:EFinish::Metal);
    }
    if(Scale||Mail)
    {
        const int32 Count=Mail?29:15,Rows=Mail?18:8;
        const double Gap=2.75/Count;
        for(int32 I=0;I<Rows;++I)for(int32 J=0;J<Count;++J)
        {
            const double A=(J-.5*(Count-1)+(I%2?.16:-.16))*Gap;
            const double T=(I+.5)/Rows;
            if(Mail)
            {
                TArray<FVector> Link;
                for(int32 K=0;K<=8;++K)
                {
                    const double U=K*Tau/8.;
                    Link.Add(Panel(T+.029*FMath::Sin(U),A+.046*FMath::Cos(U),.31+.17*FMath::Sin(U*2.)));
                }
                B.Rod(Link,.145,(I+J)%5?0x989ba1:0x777b84,EFinish::Metal,4);
            }
            else
            {
                B.Grid(EFinish::Metal,4,5,false,[&](int32 Y,int32 X)->FPoint
                {
                    const double H=(Y-1.5)*.039;
                    return {Panel(T+H+.006*FMath::Square(X-2),A+(X-2)*Gap*.245,.48+.2*Y+.11*FMath::Cos(X-2.)),
                        Y==0?Brass:(I+J)%3?0x818489:0x6b7172};
                });
                B.Pin(Panel(T+.034,A,1.01),.27,Gilt);
            }
        }
    }
    for(double Sign:{1.,-1.})
    {
        TArray<FVector> Strap;
        for(int32 I=0;I<=14;++I)Strap.Add(Panel(I/14.,Sign*(.78-.21*I/14.),1.07));
        Strap.Emplace(-Sign*12.9,13.,26.);
        Strap.Emplace(-Sign*13.72,6.1,30.8);
        Strap.Emplace(-Sign*13.29,-2.5,28.2);
        B.Rod(Strap,1.23,Soft?Wine:Russet,EFinish::Leather,9);
        B.Stud(Strap[12],{1.74,1.62,1.74},Brass);
    }
}

static void Sleeve(FBench& B,FName Id)
{
    const bool Shin=Id=="sandals"||Id=="boots"||Id=="greaves";
    const bool Leg=Id=="hose"||Id=="chausses"||Id=="scales";
    const bool Wrap=Id=="wraps"||Id=="sandals"||Id=="hose";
    const bool Plate=Id=="greaves"||Id=="bracers"||Id=="scales"||Id=="chausses";
    const uint32 C=Plate?0x70767d:Wrap?0xb68e5e:0x653b29;
    const EFinish F=Plate?EFinish::Metal:Wrap?EFinish::Cloth:EFinish::Leather;
    const double R=Leg?8.66:Shin?5.97:5.37;
    const double D=Leg?10.52:Shin?8.12:7.47;
    const double Start=Leg?4.9:Shin?7.7:2.64,End=Leg?17.7:Shin?31.6:18.5;
    B.Turn({{Start,R*.87,C},{Start+.26,R,C},{End-.32,D,C},{End,D*.95,C}},F,18);
    for(double T:{.048,.932})
        B.Band(FMath::Lerp(Start,End,T),FMath::Lerp(R,D,T)+.3,1.,Plate?Brass:Russet,Plate?EFinish::Metal:EFinish::Leather);
    if(Wrap)
    {
        TArray<FVector> Cord;
        for(int32 I=0;I<=111;++I)
        {
            const double T=I/111.,A=I*Tau/18.,S=FMath::Lerp(R,D,T);
            Cord.Emplace(S*FMath::Sin(A),S*FMath::Cos(A),FMath::Lerp(Start,End,T));
        }
        B.Rod(Cord,.41,Flax,EFinish::Cloth,6);
    }
    if(Plate) for(int32 I=0;I<8;++I)
    {
        const double A=I*Tau/8.;
        B.Rod({{R*FMath::Sin(A),R*FMath::Cos(A),Start+.6},
            {D*FMath::Sin(A),D*FMath::Cos(A),End-.6}},.24,Steel);
        B.Pin({D*FMath::Sin(A),D*FMath::Cos(A),End-1.},.49,Brass);
    }
}

void Armour(FBench& B,FName Id)
{
    if(Id=="helm"||Id=="hood"||Id=="ridge"){Head(B,Id);return;}
    if(Id=="mail"||Id=="leather"||Id=="lamellar"||Id=="linen"||Id=="robe"){Chest(B,Id);return;}
    if(Id=="sun"||Id=="wave"||Id=="owl")
    {
        B.Stud({0.,0.,0.},{3.41,.93,3.41},Brass,EFinish::Metal,16);
        B.Stud({0.,.78,0.},{2.71,.67,2.71},Id=="sun"?Gilt:Id=="owl"?Wine:Blue,EFinish::Enamel,14);
        for(int32 I=0;I<8;++I)B.Pin({2.7*FMath::Sin(I*Tau/8.),1.1,2.7*FMath::Cos(I*Tau/8.)},.37,Gilt);
        if(Id=="owl")for(double S:{-1.,1.})B.Pin({.95*S,1.4,.47},.77);
        if(Id=="wave")B.Rod({{-2.31,1.35,0.},{-.83,1.49,.91},{.84,1.49,-.71},{2.31,1.35,0.}},.23,Gilt);
        return;
    }
    Sleeve(B,Id);
}
}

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
    // The chased circle passes over the rays. A two-tenths millimetre
    // separation disappears near the chord across the curved face.
    Strip({{.382,.32},{.397,.32}},Finish,Small?Brass:Second);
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
                return {Point(A+D*(K==0?0.:W[J]),Q[J],.17),I%2?Second:Small?Brass:0xe1bf82};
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
    const bool Hood=Id=="hood",Ridge=Id=="ridge",Open=Id=="helm";
    const uint32 C=Hood?0x394c5d:Ridge?0x5b6370:0x78828c;
    const auto F=Hood?EFinish::Cloth:EFinish::Metal;
    // The brow line rises above the eyes but drops to cover the back of
    // the skull. Keep the open nasal guard narrow enough for both pupils.
    auto Bowl=[&](double T,double A,double Extra)
    {
        const double Edge=7.89-(Open?5.94:6.98)*(1.-FMath::Cos(A))-(Hood?.62:0.);
        const double Shape=FMath::Sqrt(FMath::Max(.0001,1.-FMath::Pow(T,Open?3.25:3.73)));
        return FVector(-FMath::Sin(A)*(10.42+Extra)*Shape,
            FMath::Cos(A)*(12.51+Extra)*Shape-.25,(1.-T)*Edge+T*(Ridge?19.8:18.5));
    };
    B.Grid(F,17,40,true,[&](int32 I,int32 J)->FPoint
    {
        const double Shade=.91+.075*FMath::Sin(J*1.46);
        if(Open)return {Bowl(I/16.,J*Tau/40.,0.),I<2?Iron:0x647282,
            Shade+.045*FMath::Sin(.9*I+2.6*J)};
        return {Bowl(I/16.,J*Tau/40.,Hood?.65:0.),C,Shade};
    });
    if(Open)
    {
        // A turned underlip darkens the gap between shell and temple.
        // The original eye line stays clear on both district wearers.
        constexpr double Inset[]={-1.34,-.29,.15,.17,.06,-.3};
        constexpr double Rise[]={-.08,-.19,.02,1.13,1.37,1.48};
        constexpr uint32 Tone[]={Dark,Iron,Bronze,0x764222,Brass,Iron};
        B.Grid(F,6,40,true,[&](int32 I,int32 J)->FPoint
        {
            return {Bowl(0.,J*Tau/40.,Inset[I])+FVector(0.,0.,Rise[I]),Tone[I]};
        });
        B.Stud({0.,-.25,18.51},{1.14,1.16,.57},Bronze);
    }
    for(double Lift:{0.,1.3})
    {
        TArray<FVector> Rim;
        for(int32 I=0;I<=40;++I)Rim.Add(Bowl(0.,I*Tau/40.,Hood?.66:.07)+FVector(0.,0.,Lift));
        B.Rod(Rim,Open?.21:.47,Hood?Flax:Brass,Hood?EFinish::Cloth:EFinish::Metal);
    }
    for(int32 J=0;J<16;++J)
    {
        const double A=J*Tau/16.;
        B.Pin(Bowl(0.,A,Open?.17:.13)+FVector(0.,0.,.65),Open?.31:.43,Gilt);
        if(J%4!=0||Hood)continue;
        TArray<FVector> Seam;
        for(int32 I=1;I<=20;++I)Seam.Add(Bowl(I/20.,A,.22));
        B.Rod(Seam,J%8==0&&Ridge?1.08:Open?.32:.46,Ridge?Gilt:Brass);
    }
    if(Open)
    {
        // Narrow steel at the pupils, then a flared, rolled point over
        // the nose. Keep the front clear of the larger trainer's face.
        struct FGuard {double Z,Y,Width;};
        constexpr FGuard Rib[]={{-.94,13.58,.06},{-.76,13.64,.64},{-.19,13.67,.97},
            {.91,13.51,.72},{2.91,13.01,.51},{5.37,12.63,.52},
            {7.06,12.47,.94},{7.94,12.42,1.61},{8.81,12.31,1.06}};
        B.Grid(F,UE_ARRAY_COUNT(Rib),8,true,[&](int32 I,int32 J)->FPoint
        {
            const auto& R=Rib[I];
            const double A=Tau*J/8.;
            return {{-R.Width*FMath::Sin(A),R.Y+.39*FMath::Cos(A),R.Z},
                J==0?Steel:J==2||J==6?Brass:Iron};
        });
        B.Stud({0.,12.61,8.49},{1.54,.49,1.42},Brass);
        B.Stud({0.,12.98,8.49},{1.16,.33,1.07},0x51301f);
        B.Stud({0.,13.16,8.49},{.78,.34,.73},Gilt);
    }
    else if(!Hood)
    {
        B.Rod({{0.,12.37,8.1},{0.,13.01,2.1},{0.,13.84,-1.18}},.69,Brass);
        B.Stud({0.,12.55,8.26},{1.73,.61,1.62},Gilt);
    }
    for(double Sign:{-1.,1.})
    {
        if(Open)
        {
            // Shaped cheek lames turn in towards the jaw. Wrap the
            // lower edge back into the steel instead of a square cut.
            auto Cheek=[&](double T,double U)
            {
                const double A=Sign*(1.042+.796*U+T*(.036-.193*U));
                FVector P=Bowl(.04,A,.16);
                P.X*=1.-.214*T*T;
                P.Y+=T*(.51+1.13*T);
                P.Z-=T*(11.24-4.21*U-1.64*FMath::Square(2.*U-1.));
                return P;
            };
            B.Grid(F,7,9,false,[&](int32 I,int32 J)->FPoint
            {
                const double U=Sign>0.?1.-J/8.:J/8.;
                return {Cheek(I/6.,U),I==6?Bronze:J==0||J==8?Iron:0x566472,
                    .87+.093*FMath::Cos(1.43*J)};
            });
            TArray<FVector> Lip;
            for(int32 I=0;I<6;++I)Lip.Add(Cheek(I/6.,0.));
            for(int32 I=0;I<=8;++I)Lip.Add(Cheek(1.,I/8.));
            for(int32 I=5;I>=0;--I)Lip.Add(Cheek(I/6.,1.));
            B.Rod(Lip,.196,Brass,F,6);
            for(double U:{.18,.78})B.Pin(Cheek(.22,U),.36,Brass,F,7);
            continue;
        }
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

// A folded hide strap follows the turn over the shoulder. Carry the
// section around that turn so the seam and buckle stay on the grain side.
static void MailStrap(FBench& B,const TArray<FVector>& Path,double Sign)
{
    TArray<FVector> Side,Out;
    for(int32 I=0;I<Path.Num();++I)
    {
        const auto D=(Path[FMath::Min(I+1,Path.Num()-1)]-Path[FMath::Max(0,I-1)]).GetSafeNormal();
        const double Turn=FMath::SmoothStep(13.,19.,double(I));
        const FVector Width(1.,Sign*.68*(1.-Turn),Sign*.64*Turn);
        Side.Add(FVector::VectorPlaneProject(Width,D).GetSafeNormal());
        Out.Add(FVector::CrossProduct(D,Side.Last()));
    }
    auto At=[&](int32 I,double X,double H){return Path[I]+Side[I]*X+Out[I]*H;};
    constexpr double Across[]={1.27,1.47,1.46,1.26,.91,-.91,-1.26,-1.46,-1.47,-1.27};
    constexpr double Depth[]={-.26,-.16,.11,.26,.23,.23,.26,.11,-.16,-.26};
    constexpr uint32 Dye[]={Dark,Dark,0x573122,0xa56843,0x72402b,0x663720,
                            0x965a36,0x4c271a,Dark,Dark};
    B.Grid(EFinish::Leather,Path.Num(),10,true,[&](int32 I,int32 J)->FPoint
    {
        return {At(I,Across[J],Depth[J]),Dye[J],.97+.048*FMath::Sin(1.8*I+.51*J)};
    });
    // A narrow padded return takes up the difference in shoulder slope
    // between the Wayfarer and the taller tavern keeper.
    B.Grid(EFinish::Leather,Path.Num()-13,6,true,[&](int32 I,int32 J)->FPoint
    {
        const double H=.39+3.37*FMath::SmoothStep(0.,4.,double(I));
        constexpr double X[]={1.16,1.21,-1.21,-1.16,-.89,.89};
        const double L=J==1||J==2?.16:J==0||J==3?.35:H;
        return {At(13+I,X[J],-L),J==0||J==3?0x543223:Dark};
    });
    for(double S:{-1.,1.})for(int32 I=0;I+1<Path.Num();++I)
    {
        const auto A=At(I,1.06*S,.267);
        const auto End=FMath::Lerp(A,At(I+1,.91*S,.27),.58);
        B.Rod({A,End},.058,0xc69865,EFinish::Leather,4);
    }
    // A cast keeper, a punched tongue and the two rivets at the return.
    const auto Z=(Path[13]-Path[11]).GetSafeNormal();
    TArray<FVector> Loop;
    for(double U:{-1.,1.})
    {
        Loop.Add(At(12,1.39*U,.49)-Z*(U*1.63));
        Loop.Add(At(12,1.75*U,.45)-Z*(U*1.26));
        Loop.Add(At(12,1.75*U,.45)+Z*(U*1.26));
        Loop.Add(At(12,1.39*U,.49)+Z*(U*1.63));
    }
    Loop.Add(FVector(Loop[0]));
    B.Rod(Loop,.237,Brass,EFinish::Metal,7);
    B.Rod({At(12,0.,.15),At(12,0.,.47)+Z*.46,At(12,0.,.7)+Z*1.72},.176,Brass,EFinish::Metal,6);
    for(int32 I:{1,10,14})B.Stud(At(I,0.,.25),FVector(.37,.32,.37),Gilt,EFinish::Metal,7);
}

static void Chest(FBench& B,FName Id)
{
    const bool Mail=Id=="mail",Scale=Id=="lamellar",Soft=Id=="robe"||Id=="linen";
    const uint32 Colour=Soft?(Id=="robe"?Blue:0xc9ae84):Mail?0x35393f:Scale?Iron:0x6a3925;
    const EFinish F=Soft?EFinish::Cloth:Mail||Scale?EFinish::Metal:EFinish::Leather;
    // Front half of a cuirass. The back remains free for the simulated
    // mantle and bag. The lower rim clears the hips when the wearer ducks.
    auto Panel=[Mail](double T,double A,double Extra)
    {
        const double Hem=Mail?1.-FMath::SmoothStep(.177,.49,T):0.;
        const double Width=17.35+3.9*FMath::Sin(T*2.62)+1.36*Hem;
        const double Depth=15.76+1.66*FMath::Sin(T*3.27);
        const double C=FMath::Cos(A);
        const double Fit=Mail?Hem*(1.05+3.52*(1.-C*C))*FMath::SmoothStep(.08,.56,C)
            -1.67*FMath::SmoothStep(.802,1.,T)*FMath::Square(C*C):0.;
        return FVector(-FMath::Sin(A)*(Width+Extra),
            5.16+C*(Depth+Extra)+Fit,-6.8+T*(31.7-2.6*C)-2.2*C*(1.-T));
    };
    B.Grid(F,17,35,false,[&](int32 I,int32 J)->FPoint
    {
        const double T=I/16.,A=(J-17)*.087;
        return {Panel(T,A,.11*FMath::Cos(J*2.71)),Colour,.93+.07*FMath::Cos(3.*I+.73*J)};
    });
    for(double T:{.015,.988})
    {
        if(Mail)
        {
            const double End=T<.5?0.:1.,S=End==0.?1.:-1.;
            B.Grid(EFinish::Leather,4,35,false,[&](int32 I,int32 J)->FPoint
            {
                constexpr double H[]={0.,.31,.39,.13};
                return {Panel(End+S*.013*I,(J-17)*.087,H[I]),I==1?0x935737:Dark};
            });
        }
        TArray<FVector> Edge;
        for(int32 J=-17;J<=17;++J)Edge.Add(Panel(T,J*.087,Mail?.44:.13));
        B.Rod(Edge,Mail?.164:.48,Soft?Flax:Brass,Soft?EFinish::Cloth:EFinish::Metal);
    }
    if(Scale||Mail)
    {
        const int32 Count=Mail?32:15,Rows=Mail?19:8;
        const double Gap=2.75/Count;
        for(int32 I=0;I<Rows;++I)for(int32 J=0;J<Count;++J)
        {
            const double A=(J-.5*(Count-1)+(I%2?.16:-.16))*Gap;
            const double T=(I+.5)/Rows;
            if(Mail)
            {
                // Opposed rows bank alternately into the dark backing.
                // Only the exposed half of the wire needs a bevel. The
                // returned edges tuck under the bindings at both hems.
                const double S=I%2?1.:-1.;
                const double Level=.072+.856*I/(Rows-1);
                const uint32 SteelTint=(I*3+J)%7?0x8b939e:0x777d86;
                B.Grid(F,3,10,true,[&](int32 K,int32 L)->FPoint
                {
                    const double U=L*Tau/10.,X=FMath::Cos(U),Z=FMath::Sin(U);
                    const double R=1.18-.18*K;
                    const double Y=.303+.176*S*X+.071*FMath::Sin(2.*U)+(K==1?.161:0.);
                    return {Panel(Level+.0354*Z*R,A+Gap*(.09*S+.48*X*R+.143*S*Z),Y),
                        K==1?SteelTint:0x515862,.974+.081*Z};
                });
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
        if(Mail)
        {
            for(int32 I=0;I<=14;++I)
            {
                const double T=.013+.967*I/14.;
                Strap.Add(Panel(T,Sign*(.789-.173*T),1.13));
            }
            Strap.Emplace(-Sign*12.17,17.94,24.4);
            Strap.Emplace(-Sign*12.62,16.46,26.61);
            Strap.Emplace(-Sign*13.06,14.52,29.16);
            Strap.Emplace(-Sign*13.4,11.44,30.84);
            Strap.Emplace(-Sign*13.6,8.32,31.76);
            Strap.Emplace(-Sign*13.54,5.37,31.98);
            Strap.Emplace(-Sign*13.47,3.06,31.76);
            Strap.Emplace(-Sign*13.14,.2,31.32);
            Strap.Emplace(-Sign*13.17,-3.5,28.3);
            MailStrap(B,Strap,Sign);
            continue;
        }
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
    const double R=Leg?7.34:Shin?6.42:5.48;
    const double D=Leg?7.8:Shin?8.19:7.68;
    const double Start=Leg?-9.7:Shin?5.2:2.64,End=Leg?1.8:Shin?31.6:18.5;
    B.Turn({{Start+.26,R*.58,Dark},{Start,R*.87,C},{Start+.26,R,C},
            {End-.32,D,C},{End,D*.95,C},{End-.13,D*.66,Dark},{End-1.16,D*.63,Dark}},F,24);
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

// A crown above a ferry, with a kiln flame on the brow. Each raised
// strip has a bevel at the lip and turns back into the blue enamel.
static void Fare(FBench& B)
{
    struct FStation { double X,Low,High; };
    auto CastBand=[&](const TArray<FStation>& Profile,uint32 Side,uint32 Face,uint32 Lip,EFinish Mat)
    {
        constexpr double T[]={0.,.16,.71,.92,1.,1.,0.};
        constexpr double Depth[]={1.14,1.34,1.44,1.36,1.13,.74,.74};
        B.Grid(Mat,Profile.Num(),7,true,[&](int32 I,int32 J)->FPoint
        {
            const auto& S=Profile[I];
            const double Y=I==0||I==Profile.Num()-1?(J<5?.77:.73):Depth[J];
            return {{S.X,Y,FMath::Lerp(S.Low,S.High,T[J])},J==2?Face:J==3?Lip:Side};
        });
    };
    CastBand({{-2.08,1.99,2.08},{-1.94,1.57,2.02},{-1.52,.47,1.68},{-.84,.39,1.21},
              {0.,.36,2.83},{.84,.39,1.21},{1.52,.47,1.68},{1.94,1.57,2.02},{2.08,1.99,2.08}},
             Bronze,Brass,Gilt,EFinish::Metal);
    B.Rod({{-1.54,1.22,.61},{-1.42,1.35,.56},{0.,1.42,.47},
           {1.42,1.35,.56},{1.54,1.22,.61}},.119,Gilt);
    B.Pin({0.,1.24,2.78},.24,Gilt);
    for(double S:{-1.,1.})
    {
        B.Pin({S*1.95,1.22,2.04},.218,Gilt);
        B.Stud({S*1.14,1.43,.91},{.17,.13,.17},0x80d6d4,EFinish::Enamel);
    }
    B.Stud({0.,1.37,1.17},{.48,.21,.62},Gilt,EFinish::Metal,12);
    B.Stud({0.,1.53,1.17},{.37,.18,.49},0xbd301b,EFinish::Enamel,12);
    B.Rod({{-.05,1.69,1.},{.055,1.71,1.2},{0.,1.65,1.48}},0.,0xff9428,EFinish::Enamel,7,{.084,.153,.021});

    CastBand({{-3.07,.14,.24},{-2.91,-.21,.24},{-2.41,-.84,-.11},{-1.57,-1.28,-.2},
              {0.,-1.39,-.24},{1.57,-1.28,-.2},{2.41,-.84,-.11},{2.91,-.21,.24},{3.07,.14,.24}},
             0x73351f,0xcf7943,Gilt,EFinish::Metal);
    B.Rod({{-2.97,1.31,.27},{-2.44,1.41,-.12},{-1.5,1.45,-.22},{0.,1.45,-.26},
           {1.5,1.45,-.22},{2.44,1.41,-.12},{2.97,1.31,.27}},.118,Gilt);
    for(int32 I=0;I<6;++I)
    {
        const double X=(I-2.5)*.61;
        B.Pin({X,1.45,-.79+.075*X*X},.109,0x653425);
    }

    for(int32 J=0;J<2;++J)
    {
        TArray<FStation> Wave;
        for(int32 I=0;I<=16;++I)
        {
            const double U=I/8.-1.;
            const double Z=-1.88-.77*J+.128*FMath::Sin(Tau*U*.88+J*2.18);
            const double H=.195-.139*U*U;
            Wave.Add({U*(2.6-.82*J),Z-H,Z+H});
        }
        CastBand(Wave,0x174475,J?0x267ac3:0x38acce,0xacebfa,EFinish::Enamel);
    }
}

// All seals share a dished bronze back and a rolled rim. Their separate
// inlays are built as relief so a grazing light still describes the mark.
static void Seal(FBench& B,FName Id)
{
    const bool Lock=Id=="knot",Scale=Id=="balance";
    const bool Sun=Id=="sun",Owl=Id=="owl";
    const bool FareMark=Id=="fare";
    const uint32 Base=FareMark?0x14385f:Lock?0x3f3a70:Scale?0x245278:Sun?0x942e26:Owl?0x613538:0x206076;
    constexpr double Rim[]={.04,3.54,4.06,4.29,4.31,4.14,3.77,3.49};
    constexpr double Height[]={-1.32,-1.05,-.8,-.36,.43,.86,1.05,.79};
    B.Grid(EFinish::Metal,8,48,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/48.;
        return {{Rim[I]*FMath::Sin(A),Height[I],Rim[I]*FMath::Cos(A)},I<3?Bronze:I==5?Gilt:Brass};
    });
    B.Grid(EFinish::Enamel,6,40,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/40.,R=3.61-.72*I;
        return {{R*FMath::Sin(A),1.02-.018*R*R,R*FMath::Cos(A)},Base,.62+.07*I};
    });
    const int32 Count=FareMark?12:16;
    for(int32 J=0;J<Count;++J)
    {
        const double A=J*Tau/Count;
        B.Pin({3.96*FMath::Sin(A),.97,3.96*FMath::Cos(A)},.234,J%2?Bronze:Gilt);
    }
    B.Stud({0.,.1,4.26},{.81,.7,.69},Brass);
    if(FareMark)Fare(B);
    else if(Scale)
    {
        // The two dishes are level at rest. The beam pivots about a stud.
        B.Rod({{0.,1.17,-2.12},{0.,1.17,2.38}},.184,Gilt);
        B.Rod({{-1.12,1.15,-2.23},{0.,1.16,-1.97},{1.12,1.15,-2.23}},.218,Gilt);
        B.Rod({{-1.94,1.19,1.18},{-1.35,1.19,1.51},{0.,1.19,1.47},
               {1.35,1.19,1.51},{1.94,1.19,1.18}},.168,Gilt);
        B.Pin({0.,1.22,1.47},.39,Brass);
        B.Pin({0.,1.24,2.27},.34,Gilt);
        for(double S:{-1.,1.})
        {
            const double X=1.94*S;
            B.Rod({{X-.95,1.18,-.66},{X,1.18,1.21},{X+.95,1.18,-.66}},.119,Gilt);
            B.Pin({X,1.18,1.21},.24,Gilt);
            B.Grid(EFinish::Metal,5,10,false,[&](int32 I,int32 J)->FPoint
            {
                const double U=J/4.5-1.;
                return {{X+U*1.09,1.23+.24*FMath::Sin(I*Tau/8.),
                         -.61-(1.02-.91*U*U)*I*.18},I<4?Gilt:Brass};
            });
            B.Rod({{X-1.08,1.28,-.59},{X+1.08,1.28,-.59}},.133,Gilt);
        }
    }
    else if(Lock)
    {
        // Both closed ovals rise and dip in depth. At each crossing the
        // far strand of one link passes behind the near strand of the other.
        for(double S:{-1.,1.})
        {
            TArray<FVector> Link;
            for(int32 I=0;I<=36;++I)
            {
                const double A=I*Tau/36.;
                const double U=1.03*S+1.95*FMath::Cos(A),V=1.23*FMath::Sin(A);
                Link.Emplace(.81*U-.586*V,1.697+.39*S*FMath::Sin(A),.586*U+.81*V);
            }
            B.Rod(Link,.268,Gilt,EFinish::Metal,9);
            B.Stud(S<0.?Link[18]:Link[0],{.31,.31,.33},Brass);
        }
    }
    else if(Sun)
    {
        B.Stud({0.,1.17,0.},{1.57,.55,1.57},Gilt,EFinish::Metal,18);
        for(int32 J=0;J<10;++J)
        {
            const double A=J*Tau/10.;
            const FVector Radial(FMath::Sin(A),0.,FMath::Cos(A));
            const auto Offset=FVector(0.,1.17,0.);
            B.Rod({Offset+Radial*1.75,Offset+Radial*(J%2?2.59:3.07)},
                0.,Gilt,EFinish::Metal,7,{.30,.087});
        }
    }
    else if(Owl)
    {
        for(double S:{-1.,1.})
        {
            B.Stud({S*1.24,1.15,.55},{1.07,.27,1.07},Gilt,EFinish::Metal,14);
            B.Stud({S*1.24,1.41,.53},{.56,.23,.56},Ebony,EFinish::Enamel,12);
            B.Rod({{0.,1.23,1.13},{S*1.29,1.19,1.97},{S*2.32,1.12,2.32}},.184,Gilt);
            B.Rod({{S*2.59,1.17,.59},{S*1.89,1.19,-1.47},{0.,1.19,-2.56}},.19,Brass);
        }
        B.Rod({{0.,1.45,.18},{0.,1.34,-1.32}},0.,Gilt,EFinish::Metal,7,{.47,.062});
    }
    else
    {
        for(double Level:{-.89,.89})
        {
            TArray<FVector> Line;
            for(int32 I=0;I<=24;++I)
            {
                const double A=I/24.;
                Line.Emplace((A-.5)*5.34,1.19,Level+.62*FMath::Sin(1.29*A*Tau-.3));
            }
            B.Rod(Line,.244,Gilt,EFinish::Metal,7);
        }
    }
}

void Armour(FBench& B,FName Id)
{
    if(Id=="helm"||Id=="hood"||Id=="ridge"){Head(B,Id);return;}
    if(Id=="mail"||Id=="leather"||Id=="lamellar"||Id=="linen"||Id=="robe"){Chest(B,Id);return;}
    if(Id=="sun"||Id=="wave"||Id=="owl"||Id=="balance"||Id=="knot"||Id=="fare"){Seal(B,Id);return;}
    Sleeve(B,Id);
}
}

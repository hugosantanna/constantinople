#include "YardForgeTools.h"

namespace YardForge
{
void Shield(FBench& B,FName Id)
{
    const bool Kite=Id=="kite",Small=Id=="buckler";
    const double R=Small?20.7:Kite?31.8:35.2;
    const double Bow=Small?3.1:5.2,Depth=Small?7.4:8.,Thick=Small?.9:1.9;
    const uint32 Field=Small?0x425368u:Kite?0x245670u:0x9f3221u;
    const EFinish Face=Small?EFinish::Metal:EFinish::Enamel;
    const int32 N=Kite?96:80,Rays=Small?10:Kite?8:12;
    // Keep the rim, the centre grip and boss in the same place as the
    // contact study. The kite tapers below the hand.
    auto Point=[&](double A,double T,double Detail)
    {
        const double Z=FMath::Cos(A),X=FMath::Sin(A);
        const bool Tail=Kite&&Z<0.;
        return FVector(X*R*T*(Tail?1.-.85*Z*Z:1.),Depth+Bow*(1.-T*T)+Detail,
            Z*T*R*(Tail?2.03:Kite?1.03:1.));
    };
    // The crest points along local +Y. Walk the loops clockwise from the
    // inside on the face, then reverse the order of the rows on the back.
    auto Inlay=[&](double Inner,double Outer,double Rise,uint32 Dye)
    {
        B.Grid(EFinish::Metal,3,N,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=-Tau*J/N;
            return {Point(A,FMath::Lerp(Inner,Outer,.5*I),I==1?Rise:-.035),Dye,
                .88+.115*FMath::Cos(13.*A+Inner)+.06*FMath::Sin(37.*A)};
        });
    };
    const int32 Rows=Small?7:9;
    B.Grid(Small?EFinish::Metal:EFinish::Timber,Rows,N,true,[&](int32 I,int32 J)->FPoint
    {
        const double T=.002+I*.99/(Rows-1),A=-Tau*J/N;
        const auto P=Point(A,T,0.);
        const double Brush=.053*FMath::Sin(P.X*2.+P.Z*.13)+.069*FMath::Cos(A*13.+T*7.);
        const double Relief=.32*FMath::Sin(A*Rays+.6*T)+.31;
        const bool Border=I==Rows-3||I==Rows-2;
        return {P,Border?(Small?0x304151u:Kite?0x132e42u:0x5c2021u):Field,
            .89+Brush+Relief*(Small?.51:.21)};
    });

    if(Small)
    {
        B.Grid(EFinish::Metal,6,N,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=-Tau*J/N;
            return {Point(A,.982-.196*I,-Thick),Iron,.88+.067*FMath::Cos(10.*A)};
        });
    }
    else
    {
        // Lay the seven boards side by side. A radial grain would fan out
        // from the hand. Solve the taper at constant x for each edge and
        // bevel the two edges of every joint into the wood.
        constexpr double Edges[]={-.978,-.74,-.44,-.15,.15,.44,.74,.978};
        constexpr double Along[]={0.,.021,.07,.167,.228,.39,.44,.61,.749,.804,.921,.976,1.};
        constexpr double End=.985;

        // Fit the two curved ends of each plank, then invert the same
        // narrowing used by Point() to locate its back at each height.
        auto WidthAt=[&](double W,auto Project)
        {
            if(!Kite)return W;
            double Lo=W,Hi=End;
            for(int32 L=0;L<11;++L)
            {
                const double M=.5*(Lo+Hi);
                if(Project(M)<W)Lo=M;
                else Hi=M;
            }
            return Hi;
        };
        constexpr int32 Columns=UE_ARRAY_COUNT(Along);
        for(int32 K=0;K<7;++K)
        {
            double Across[Columns],Top[Columns],Bottom[Columns];
            for(int32 J=0;J<Columns;++J)
            {
                const double X=FMath::Lerp(Edges[K],Edges[K+1],Along[J]);
                const double U=WidthAt(FMath::Abs(X),[&](double M){return M*(.15+.85*M*M/(End*End));});
                Across[J]=X;
                Top[J]=FMath::Sqrt(End*End-X*X);
                Bottom[J]=-FMath::Sqrt(End*End-U*U);
            }
            B.Grid(EFinish::Timber,15,Columns,false,[&](int32 I,int32 J)->FPoint
            {
                const double X=Across[J],Z=FMath::Lerp(Bottom[J],Top[J],I/14.);
                const double U=Z>=0.?FMath::Abs(X):WidthAt(FMath::Abs(X),
                    [&](double M){return M*(1.-.85*Z*Z/(M*M+Z*Z));});
                const bool Seam=J==0||J==Columns-1;
                const double Y=Depth+Bow*(1.-U*U-Z*Z)-Thick;
                const double Grain=.117*FMath::Sin(5.3*J+K*2.1+Z*.513)+.064*FMath::Cos(3.2*J-Z);
                return {{X*R,Y+(Seam?.147:0.),R*Z*(Kite?(Z<0.?2.03:1.03):1.)},
                    Seam?Dark:J==1?0x996440u:K%2?0x72412au:0x865336u,.92+Grain};
            });
        }
    }
    // A rolled binding with a bright worn outer edge and dark folded lip.
    B.Grid(EFinish::Metal,8,N,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Edge[]={.894,.912,.993,1.007,1.007,.99,.931,.922};
        const double Step[]={-Thick+.11,-Thick-.1,-Thick-.2,-Thick,.2,.7,.5,-.2};
        const double A=Tau*J/N;
        const double Wear=.91+.113*FMath::Sin(21.*A)+.213*FMath::Sin(9.*A+.83);
        const uint32 Rim=Small?Brass:Kite?0x836038u:0x68402au;
        const uint32 Dye=I==5?(Small?Gilt:0xc3a473u):I==3||I==4?Iron:I==0?Dark:Rim;
        return {Point(A,Edge[I],Step[I]),Dye,Wear};
    });
    Inlay(.903,.924,.27,Small?Iron:Brass);
    Inlay(.732,.752,.19,Small?Steel:Gilt);

    // Each folded leaf has a raised midrib and a narrow dark return. A
    // curved centreline keeps the decoration clear of the kite's tip.
    auto Leaf=[&](double A,double Root,double Tip,double Sweep,double Half,uint32 Shade,uint32 Light)
    {
        B.Grid(Face,8,5,false,[&](int32 I,int32 J)->FPoint
        {
            constexpr double Width[]={.36,.63,.94,1.,.82,.54,.28,.038};
            const double T=I/7.,U=1.-.5*J;
            const double Fold=1.-FMath::Abs(U);
            const double Mid=Sweep*T*(1.47-.47*T);
            const double Lift=J==0||J==4?-.066:.065+.414*Fold*Width[I];
            return {Point(A+Mid+Half*U*Width[I],FMath::Lerp(Root,Tip,T),Lift),
                J==2?Light:Shade,J<2?1.1:J==2?1.:.76};
        });
    };
    if(Kite)
    {
        // Two wings arc away from the sun, with a lance below it.
        Leaf(0.,.252,.703,0.,.204,Brass,Flax);
        Leaf(UE_DOUBLE_PI,.13,.741,0.,.548,Brass,Flax);
        for(double Sign:{-1.,1.})
        {
            for(int32 K=0;K<4;++K)
            {
                const double A=Sign*(.61+.414*K);
                Leaf(A,.234,.707-.022*K,Sign*(-.114-.124*K),.143+.009*K,
                    K%2?0xc4995eu:0xd9c9a0u,K%2?Gilt:0xffefc7u);
            }
            Leaf(Sign*2.31,.191,.681,Sign*.093,.232,0x488197,0xa6d0d0);
            Leaf(Sign*1.97,.204,.692,Sign*.031,.118,0xb98a45,0xe8c883);
        }
    }
    else for(int32 I=0;I<Rays;++I)
    {
        const double A=Tau*I/Rays;
        if(Small)
        {
            // Swept flutes forged into blued steel.
            Leaf(A,.36,.706,.383,.18,0x62798d,0xc2d4d6);
            Leaf(A+.34,.423,.68,.292,.064,Bronze,Gilt);
        }
        else if(I%2==0)
        {
            // Pairs of curled red leaves surround a pale six-petal flower.
            Leaf(A,.255,.717,0.,.221,0xdba261,0xffedbc);
            for(double Sign:{-1.,1.})
                Leaf(A+Sign*.272,.318,.677,Sign*.05,.055,0xb64926,0xec9a54);
        }
        else Leaf(A,.268,.596,0.,.117,0x8b482a,Brass);
    }
    // Two strands woven around the border. The crossing switches height.
    for(double Side:{-1.,1.})
    {
        B.Grid(EFinish::Metal,3,N,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=-Tau*J/N,W=A*Rays*.5;
            const double T=.826+.052*Side*FMath::Sin(W)+.012*(I-1);
            return {Point(A,T,.315+.115*Side*FMath::Cos(W)+(I==1?.077:0.)),
                Side>0.?Gilt:Small?Steel:0xb98345u,I==1?1.:.84};
        });
    }
    for(int32 I=0;I<Rays;++I)
    {
        const double A=I*Tau/Rays;
        B.Pin(Point(A,.96,.6),Small?.44:.63,Gilt);
        B.Stud(Point(A+Tau*.5/Rays,.825,.21),Small?FVector(.53,.31,.53):FVector(.8,.46,.8),
               Small?Brass:Kite?0x64acb7u:0xdf9353u,EFinish::Metal,6);
    }

    // Keep the boss height used by bashes and the light on the shield.
    const double Boss=Small?7.8:8.4;
    constexpr double Width[]={.002,.13,.3,.45,.61,.67,.73,.93,1.,1.};
    constexpr double Crown[]={7.,6.9,6.4,5.8,4.2,2.1,1.5,1.5,.9,0.};
    B.Grid(EFinish::Metal,10,32,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=-J*Tau/32.,D=Width[I]*Boss;
        return {{D*FMath::Sin(A),Depth+Bow+Crown[I],D*FMath::Cos(A)},
            I>=6?Brass:I==5?Iron:Small?0x607485u:Steel,.94+.088*FMath::Cos(A*8.)};
    });
    for(int32 I=0;I<10;++I)
    {
        const double A=I*Tau/10.;
        B.Pin({.834*Boss*FMath::Sin(A),Depth+Bow+1.6,.834*Boss*FMath::Cos(A)},.45);
    }
    B.Stud({0.,Depth+Bow+6.9,0.},{1.9,.6,1.9},Kite?0x64b6bbu:Gilt);

    // Work in centimetres above and below the hand, so the lower band
    // stays the same width when the kite narrows.
    auto Back=[&](double X,double Height,double Rise)
    {
        const double Z=Height/(R*(Kite?(Height<0.?2.03:1.03):1.));
        return Point(FMath::Atan2(X,Z),FMath::Sqrt(X*X+Z*Z),-Thick-Rise);
    };
    const double Span=Small?.676:.793;
    if(!Small)
    {
        // A folded leather loop on the left forearm side shares two of
        // the through-rivets. Its bow stays clear of the knuckles.
        const FVector Bottom=Back(Span*.53,-11.5,.68);
        const FVector Top=Back(Span*.53,11.5,.68);
        B.Grid(EFinish::Leather,17,7,false,[&](int32 I,int32 J)->FPoint
        {
            constexpr double Edge[]={-1.,-.911,-.776,0.,.776,.911,1.};
            const double Arch=1.-FMath::Square(I*.125-1.);
            const FVector P=FMath::Lerp(Bottom,Top,I/16.);
            const double Base=FMath::Lerp(P.Y,.27,FMath::SmoothStep(0.,.95,Arch));
            const double Lip=.17*Edge[J]*Edge[J]+(J==0||J==6?.27:0.);
            const uint32 C=J==1||J==5?0xb78a5cu:Kite?0x864a2cu:0x73391fu;
            return {{P.X+1.96*Edge[J]-.82*Arch,Base+Lip,P.Z},C,.92+.093*FMath::Sin(I*2.36)};
        });
    }
    B.Wrap(-7.8,7.8,1.63,Dark,Russet,13);
    for(double Sign:{-1.,1.})
    {
        const double Height=Sign*11.5;
        B.Grid(Small?EFinish::Metal:EFinish::Leather,23,7,false,[&](int32 I,int32 J)->FPoint
        {
            constexpr double Across[]={-1.,-.98,-.84,0.,.84,.98,1.};
            constexpr double Lift[]={-.12,.29,.54,.65,.54,.29,-.12};
            const double X=Span*(1.-I/11.);
            const double Flare=.97+.41*FMath::Cos(X*7.4);
            const uint32 Body=Small?Iron:Kite?0x70402au:0x663122u;
            return {Back(X,Height+(Small?.96:1.74)*Across[J]*Flare,Lift[J]),
                J==1||J==5?(Small?Brass:0xb27341u):Body,.92+.069*FMath::Cos(X*24.)};
        });
        for(double K:{-.95,-.53,.53,.95})
            B.Stud(Back(K*Span,Height,.71),FVector(.82,.49,.82),Brass,EFinish::Metal,7);
        B.Band(Sign*7.4,1.9,.9);
        const FVector Foot=Back(0.,Height,1.38);
        B.Stud(Foot,FVector(2.94,1.59,2.58),Bronze,EFinish::Metal,12);
        B.Rod({{0.,0.,Sign*6.9},{0.,.7,Sign*8.5},{0.,3.8,Sign*10.3},Foot},
              0.,Iron,EFinish::Metal,10,{1.4,1.6,1.4,1.9});
        for(double Side:{-1.,1.})B.Pin(Foot+FVector(2.18*Side,-1.,0.),.44,Brass);
    }
}

// Shape the crown and the high opening in a single surface. The folded
// edge of the lining follows the bend around the temple and broadens
// into a loose cowl below the ears. Leave clear sight past both brows.
static void WoolHood(FBench& B)
{
    constexpr int32 Around=64;
    auto Hood=[](double T,double A,double Lift)
    {
        const double S=FMath::Sin(A),C=FMath::Cos(A);
        const double Side=1.-FMath::SmoothStep(.16,.876,C);
        const double Lobe=1.-FMath::SmoothStep(.46,.82,C);
        const double Puff=FMath::Square(1.-T);
        const double Nape=1.-FMath::SmoothStep(-.53,.24,C);
        const double Edge=7.42-19.36*Side+6.62*Nape+.279*FMath::Sin(A*3.)+.175*S;
        const double Round=FMath::Sqrt(FMath::Max(.00007,1.-FMath::Pow(FMath::Max(0.,T),4.19)));
        const double Pleat=.17*FMath::Sin(7.*A+5.47*T)+.12*FMath::Cos(11.*A-2.36*T)
            +Puff*Lobe*(.59*FMath::Sin(8.*A+.73)+.26*FMath::Cos(14.*A));
        const double R=11.63+Lift+Pleat+1.16*Side*Puff+.38*T;
        const double D=13.74+Lift+Pleat+1.17*Lobe*Puff+.38*T;
        return FVector(-S*R*Round+.27*T*T, C*D*Round-.47-2.58*T*T*T,
            FMath::Lerp(Edge,20.22,T)+.31*Side*FMath::Sin(7.*A+T)*Puff);
    };
    B.Grid(EFinish::Cloth,24,Around,true,[&](int32 I,int32 J)->FPoint
    {
        const double T=FMath::Sin(UE_DOUBLE_PI*.5*I/23.);
        const double A=J*Tau/Around;
        return {Hood(T,A,0.),0x334961,.943+.096*FMath::Cos(8.*A-.33*I)+.042*FMath::Cos(1.84*J+.78*I)};
    });
    constexpr double Tuck[]={.091,.043,.006,-.009,-.002,.018,.066,.081,.087,.091};
    constexpr double Roll[]={-.88,-.82,-.623,-.18,.177,.37,.336,.312,.147,-.105};
    constexpr uint32 Edge[]={0x151e2a,0x23212d,0x4b2329,0x73372c,0xc9a05a,
                              0x70342a,0x782f30,0xc59852,0xddba82,0x243347};
    B.Grid(EFinish::Cloth,10,Around,true,[&](int32 I,int32 J)->FPoint
    {
        return {Hood(Tuck[I],J*Tau/Around,Roll[I]),Edge[I],.945+.059*FMath::Cos(2.13*J)};
    });
    for(int32 I=0;I<56;++I)
    {
        const double A=Tau*I/56.;
        B.Rod({Hood(.041,A,.399),Hood(.057,A+.026,.38)},.068,Flax,EFinish::Cloth,4);
    }
    for(double A:{0.,UE_DOUBLE_PI})
    {
        TArray<FVector> Seam;
        for(int32 I=1;I<=24;++I)
            Seam.Add(Hood(FMath::Sin(I*UE_DOUBLE_PI/48.),A,.054));
        B.Rod(Seam,.112,0x506477,EFinish::Cloth,6);
    }
    // A little extra weight along the bottom keeps the fold readable in
    // profile, without tying the hood to the independently moving cloak.
    B.Grid(EFinish::Cloth,9,49,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=J/48.,A=1.26+U*(Tau-2.52);
        const double D=FMath::Sin(UE_DOUBLE_PI*U);
        const double T=.118+.013*I+.037*FMath::Cos(3.*A+.33);
        return {Hood(T,A,-.187+.782*D*FMath::Sin(UE_DOUBLE_PI*I/8.)),0x3b526d};
    });
    B.Stud({.27,-3.05,20.17},{.43,.62,.22},0x364962,EFinish::Cloth,8);
}

static void RidgeCrest(FBench& B)
{
    // A channel of darkened bronze retains the crest. The rear is drawn
    // away from the neck as the head tilts down towards a crouching foe.
    struct FCentre {double Y,Z,Width,Lift,Sweep;};
    constexpr FCentre Rows[]={
        {12.35,9.21,.16,.51,.06},{12.16,12.3,.79,.91,.09},{11.04,15.49,1.08,1.83,.08},
        {9.39,17.47,1.44,3.31,.04},{7.56,18.64,1.61,4.26,-.11},{5.34,19.41,1.74,4.87,-.44},
        {2.78,19.78,1.81,5.29,-.74},{.22,19.94,1.86,5.52,-1.25},{-2.39,19.58,1.88,5.65,-1.93},
        {-4.6,18.94,1.92,5.42,-2.94},{-6.94,17.72,1.96,4.63,-4.05},{-8.87,15.94,1.93,3.8,-4.84},
        {-10.79,12.37,1.77,3.26,-5.1},{-11.88,8.84,1.52,2.07,-4.89},{-12.61,5.48,.76,1.33,-3.66},
        {-12.76,2.21,.061,.83,-2.26}};
    constexpr int32 Count=UE_ARRAY_COUNT(Rows);
    for(double Sign:{-1.,1.})
    {
        TArray<FVector> Channel;
        for(const FCentre& Row:Rows)Channel.Emplace(Sign*.91*Row.Width,Row.Y,Row.Z-.12);
        B.Rod(Channel,.424,Bronze,EFinish::Metal,7);
        for(int32 I:{2,5,8,11,13})B.Pin(Channel[I],.5,Brass,EFinish::Metal,7);
    }
    B.Grid(EFinish::Cloth,Count,20,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& Row=Rows[I];
        const double A=J*Tau/20.,X=FMath::Sin(A),H=.5+.5*FMath::Cos(A);
        const double Tip=H*(1.-.13*FMath::Sin(I*1.5+.22*J));
        return {{-X*Row.Width*(1.-.26*H),Row.Y+Row.Sweep*Tip,Row.Z+Tip*Row.Lift-.46},
                H<.3?0x552023u:H>.86?0xb54c35u:0x8e2723u,.986+.093*FMath::Cos(I*2.8-4.*H)};
    });
}

static void Head(FBench& B,FName Id)
{
    if(Id=="hood"){WoolHood(B);return;}
    const bool Ridge=Id=="ridge";
    constexpr EFinish F=EFinish::Metal;
    // The brow rises over the eyes and falls at the nape. A rounded
    // shoulder clears both wearers' hair before turning into the crown.
    auto Bowl=[&](double T,double A,double Extra)
    {
        const double C=FMath::Cos(A);
        const double Edge=7.89-(Ridge?6.98:5.94)*(1.-C);
        const double Shape=FMath::Sqrt(FMath::Max(.0001,1.-FMath::Pow(T,Ridge?3.73:3.82)));
        return FVector(-FMath::Sin(A)*(10.59+Extra)*Shape,
            C*(12.72+Extra)*Shape-.25,(1.-T)*Edge+T*(Ridge?19.8:18.5));
    };
    B.Grid(F,21,48,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/48.,T=FMath::Sin(I*UE_DOUBLE_PI/40.);
        const double Flute=Ridge?.169*FMath::Square(FMath::Sin(4.*A)):0.;
        return {Bowl(T,A,Flute),I<2?Iron:Ridge?0x536373:0x647282,
            .932+.052*FMath::Sin(J*1.46)+.027*FMath::Sin(.9*I+2.6*J)};
    });
    constexpr double Inset[]={-1.34,-.29,.15,.17,.06,-.3};
    constexpr double Rise[]={-.08,-.19,.02,1.13,1.37,1.48};
    B.Grid(F,6,48,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr uint32 Tone[]={Dark,Iron,Bronze,0x764222,Brass,Iron};
        return {Bowl(0.,J*Tau/48.,Inset[I])+FVector(0.,0.,Rise[I]*(Ridge?1.42:1.)),
            I==3&&Ridge?0x233546:Tone[I]};
    });
    for(double Lift:{0.,Ridge?1.84:1.3})
    {
        TArray<FVector> Rim;
        for(int32 I=0;I<=48;++I)Rim.Add(Bowl(.0,I*Tau/48.,.14)+FVector(0.,0.,Lift));
        B.Rod(Rim,Ridge?.256:.19,Brass,F,7);
    }
    for(int32 J=0;J<16;++J)
    {
        const double A=J*Tau/16.;
        const auto Seat=Bowl(0.,A,.246)+FVector(0.,0.,Ridge?.915:.647);
        if(Ridge&&J%2)B.Stud(Seat,{.466,.466,.62},0xbc5a33,EFinish::Enamel,6);
        else B.Pin(Seat,.327,Gilt,F,7);
        if(J%(Ridge?2:4)!=0)continue;
        TArray<FVector> Seam;
        for(int32 I=1;I<=20;++I)Seam.Add(Bowl(FMath::Sin(I*UE_DOUBLE_PI/40.),A,.173));
        B.Rod(Seam,Ridge?.347:.262,Ridge?Brass:0xb18849,F,6);
        if(Ridge)for(int32 I:{2,6,10})B.Pin(Seam[I],.445,Gilt,F,6);
    }
    if(Ridge)RidgeCrest(B);
    else B.Stud({0.,-.25,18.51},{1.14,1.16,.57},Bronze);

    // Keep the central nasal narrow at eye level and turn the point back
    // onto itself. The flared top sits under a stamped brow roundel.
    struct FGuard {double Z,Y,Width;};
    constexpr FGuard Rib[]={{-.94,13.68,.06},{-.76,13.74,.64},{-.19,13.77,.97},
        {.91,13.61,.72},{2.91,13.11,.51},{5.37,12.73,.52},
        {7.06,12.68,.94},{7.94,12.63,1.61},{8.81,12.52,1.06}};
    B.Grid(F,UE_ARRAY_COUNT(Rib),8,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& R=Rib[I];
        const double A=Tau*J/8.;
        return {{-R.Width*FMath::Sin(A),R.Y+.39*FMath::Cos(A),R.Z},
            J==0?(Ridge?Gilt:Steel):J==2||J==6?Brass:Iron};
    });
    B.Stud({0.,12.82,8.49},{1.54,.49,1.42},Brass);
    B.Stud({0.,13.19,8.49},{1.16,.33,1.07},0x51301f);
    if(Ridge)B.Stud({0.,13.37,8.49},{.83,.47,.9},0x912a1b,EFinish::Enamel,8);
    else B.Stud({0.,13.37,8.49},{.78,.34,.73},Gilt);
    for(double Sign:{-1.,1.})
    {
        auto Cheek=[&](double T,double U)
        {
            const double A=Sign*(1.042+.796*U+T*(.036-.193*U));
            FVector P=Bowl(.04,A,.16);
            P.X*=1.-.214*T*T;
            P.Y+=T*(.51+1.13*T);
            P.Z-=T*((Ridge?13.01:11.24)-4.21*U-1.64*FMath::Square(2.*U-1.));
            return P;
        };
        B.Grid(F,7,9,false,[&](int32 I,int32 J)->FPoint
        {
            const double U=Sign>0.?1.-J/8.:J/8.;
            return {Cheek(I/6.,U),I==6?Bronze:J==0||J==8?Iron:0x566472,.87+.093*FMath::Cos(1.43*J)};
        });
        TArray<FVector> Lip;
        for(int32 I=0;I<6;++I)Lip.Add(Cheek(I/6.,0.));
        for(int32 I=0;I<=8;++I)Lip.Add(Cheek(1.,I/8.));
        for(int32 I=5;I>=0;--I)Lip.Add(Cheek(I/6.,1.));
        B.Rod(Lip,.196,Brass,F,6);
        for(double U:{.18,.78})B.Pin(Cheek(.22,U),.36,Brass,F,7);
        if(!Ridge)continue;
        for(double U:{.28,.66})
            B.Rod({Cheek(.31,U),Cheek(.49,U),Cheek(.72,.5),Cheek(.83,.5)},.15,Brass,F,6);
        B.Pin(Cheek(.47,.464),.597,Brass,F,8);
    }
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
    const bool Mail=Id=="mail",Scale=Id=="lamellar",Indigo=Id=="robe",Padded=Id=="linen";
    const bool Soft=Padded||Indigo;
    const uint32 Colour=Padded?0xd2b989:Indigo?0x29365a:Mail?0x35393f:Scale?0x422a22:0x6f3b24;
    const EFinish F=Soft?EFinish::Cloth:Mail?EFinish::Metal:EFinish::Leather;
    // The same pattern block under every coat leaves room for the pendant,
    // underlying belt and purse. Soft straps pass under the moving mantle.
    auto Panel=[](double T,double A,double Extra)
    {
        const double Hem=1.-FMath::SmoothStep(.177,.49,T);
        const double Width=17.35+3.9*FMath::Sin(T*2.62)+1.36*Hem;
        const double Depth=15.76+1.66*FMath::Sin(T*3.27);
        const double C=FMath::Cos(A);
        const double Fit=Hem*(1.05+3.52*(1.-C*C))*FMath::SmoothStep(.08,.56,C)
            -1.67*FMath::SmoothStep(.802,1.,T)*FMath::Square(C*C);
        return FVector(-FMath::Sin(A)*(Width+Extra),
            5.16+C*(Depth+Extra)+Fit,-6.8+T*(31.7-2.6*C)-2.2*C*(1.-T));
    };
    // Hide the reverse of the quilting and metalwork under an independent
    // lining. Return the cloth to the edge at the armholes. The tint is
    // strongest close to the sweat patches under the crossing straps.
    auto Lining=[&](double T,double A,double H)
    {
        return Panel(T,A,H-.48-.13*FMath::Sin(T*UE_DOUBLE_PI)*FMath::Cos(8.*A+T));
    };
    B.Grid(EFinish::Cloth,16,37,false,[&](int32 I,int32 J)->FPoint
    {
        const double T=I/15.,A=(18-J)*.082;
        return {Lining(T,A,0.),I==0||I==15?Dark:Soft?0xb49368u:0x73492eu,
            .873+.061*FMath::Sin(1.91*J+I)-.172*FMath::Square(FMath::Sin(A*2.4))};
    });
    for(double S:{-1.,1.})
    {
        TArray<FVector> Hem;
        for(int32 I=0;I<=16;++I)
        {
            const double T=I/16.;
            Hem.Add(Lining(T,S*(1.-.071*T),-.044));
        }
        B.Rod(Hem,.131,Soft?0x81614au:Dark,EFinish::Cloth,5);
    }
    if(Padded)
    {
        // The quilting changes the actual surface. The diagonal rows draw
        // in the wool, leaving soft diamonds under the outer linen.
        B.Grid(F,41,73,false,[&](int32 I,int32 J)->FPoint
        {
            const double T=I/40.,A=(J-36)*.041;
            const double D=FMath::Abs(FMath::Sin((I+J)*Tau/16.)*FMath::Sin((I-J)*Tau/16.));
            const double Grain=.052*FMath::Cos(I*2.27+.68*J);
            return {Panel(T,A,.03+.474*D+Grain),Colour,.81+.179*D+Grain};
        });
    }
    else if(Indigo)
    {
        // Unequal folded panels, bordered by two woven clavi. Alternate
        // small lozenges are woven into the cloth rather than riveted on.
        B.Grid(F,24,56,false,[&](int32 I,int32 J)->FPoint
        {
            const double T=I/23.,A=1.476*(J/27.5-1.);
            const double Fold=.08+.148*FMath::Sin(19.*A+T*1.31)+.078*FMath::Cos(32.*A-T*3.04);
            return {Panel(T,A,Fold),Colour,.976+.72*Fold+.04*FMath::Cos(I+2.217*J)};
        });
        for(double S:{-1.,1.})
        {
            constexpr uint32 Braid[]={0x4e3453,0xcf9645,0xe5b971,0x4e3040,0x592340,
                0x692643,0x592340,0x4e3040,0xe5b971,0xcf9645,0x4e3453};
            auto Silk=[&](double T,double X,double Y)
            {
                const double A=S*(.462-.089*T)+.11*X;
                return Panel(T,A,Y+.047*FMath::Cos(A*25.+3.*T));
            };
            B.Grid(F,24,11,false,[&](int32 I,int32 J)->FPoint
            {
                return {Silk(I/23.,(J-5)*.2,J==0||J==10?.052:.361),Braid[J]};
            });
            for(int32 I=0;I<7;++I)
            {
                const double T=.131+.122*I;
                B.Grid(F,3,3,false,[&](int32 J,int32 K)->FPoint
                {
                    return {Silk(T+.04*(J-1),(.093+.356*(J==1))*(K-1),.45),J==1?Gilt:0xb77c31};
                });
            }
        }
    }
    else
    {
        B.Grid(F,18,37,false,[&](int32 I,int32 J)->FPoint
        {
            const double T=I/17.,A=(J-18)*.082;
            const double Grain=.043*FMath::Cos(2.71*J+1.29*I)+.057*FMath::Sin(1.45*J+3.04*I);
            return {Panel(T,A,Grain),Colour,.94+Grain};
        });
    }
    auto Roll=[&](double T,double Width,double H,uint32 C,EFinish Mat)
    {
        constexpr double Y[]={-.51,-.5,-.443,-.341,.341,.443,.5,.51};
        constexpr double Lift[]={-.51,-.16,.046,-.026,-.026,.046,-.16,-.51};
        B.Grid(Mat,8,45,false,[&](int32 I,int32 J)->FPoint
        {
            return {Panel(T+Width*Y[I],(J-22)*.0674,H+Lift[I]),I==0||I==7?Dark:C,
                (I==2||I==5?1.13:.945)+.039*FMath::Sin(3.24*J+I)};
        });
    };
    for(double S:{-1.,1.})
    {
        // A darker returned facing gives the armhole an edge in profile.
        B.Grid(F,19,7,false,[&](int32 I,int32 J)->FPoint
        {
            constexpr double Angle[]={1.397,1.425,1.482,1.494,1.512,1.52,1.39};
            constexpr double Y[]={-.1,.44,.51,.36,-.23,-1.38,-1.41};
            const int32 K=S>0.?J:6-J;
            return {Panel(I/18.,S*Angle[K],Y[K]),K>=4?Dark:Colour,K==2?1.17:.83};
        });
    }
    const uint32 Trim=Padded?0x975d35:Indigo?0x77354b:Scale?0x53271c:Mail?0x784027:0x46241e;
    Roll(.038,.074,.62,Trim,Soft?F:EFinish::Leather);
    Roll(.971,.055,.61,Trim,Soft?F:EFinish::Leather);
    for(double T:{.016,.984})
    {
        TArray<FVector> Edge;
        for(int32 J=-22;J<=22;++J)Edge.Add(Panel(T,J*.067,.65));
        B.Rod(Edge,Indigo?.243:.144,Padded?Flax:Indigo?Gilt:Brass,Soft?F:EFinish::Metal,6);
    }
    if(Scale)
    {
        // Tall iron lamellae. Each has a turned lower lip, two pierced
        // holes and a short bridge of rawhide tying it to the next plate.
        constexpr int32 Rows=5,Count=19;
        constexpr double Pitch=2.79/Count;
        for(int32 I=0;I<Rows;++I)for(int32 J=0;J<Count;++J)
        {
            const double T=.091+I*.172,A=(J-9.)*Pitch;
            auto Plate=[&](double X,double Z,double H)
            {
                return Panel(T+Z,A+X*Pitch,H);
            };
            B.Grid(EFinish::Metal,8,7,false,[&](int32 K,int32 L)->FPoint
            {
                constexpr double Rise[]={-.036,-.026,-.016,-.003,.028,.123,.146,.157};
                constexpr double Lift[]={.317,.681,.779,.711,.554,.389,.233,.104};
                const double X=(L-3)/3.;
                const double Z=Rise[K]+FMath::Square(X)*(K<4?.0056*(4-K):K>5?-.004*(K-5):0.);
                const uint32 Tint=(I*3+J*7)%11<2?0x61676f:0x737c81;
                return {Plate(.495*X,Z,Lift[K]+.118*(1.-X*X)),K<2?Brass:K==2?Steel:
                    L==0||L==6?Iron:Tint,.986+.078*FMath::Cos(1.36*L+2.24*J)};
            });
            // The holes are flush disks. Recess the ends of the tie in
            // them so that the inside of the plate stays clear.
            for(double S:{-1.,1.})
            {
                B.Grid(EFinish::Leather,2,6,true,[&](int32 K,int32 L)->FPoint
                {
                    const double U=Tau*L/6.,X=FMath::Cos(U)*(K?.004:.093);
                    const double Z=FMath::Sin(U)*(K?.0004:.008);
                    return {Plate(S*.228+X,.084+Z,.598-.94*Z),Dark};
                });
            }
            B.Rod({Plate(-.228,.084,.548),Plate(-.139,.095,.771),
                   Plate(.139,.095,.771),Plate(.228,.084,.548)},.123,0xc89c62,EFinish::Leather,5);
        }
    }
    else if(!Mail&&!Soft)
    {
        // Three leather panels meet at a pair of sewn ridges. Offset the
        // second stitch of each pair by half a pitch to show the crossing.
        for(double S:{-1.,1.})
        {
            auto Seam=[&](double T,double H)
            {
                return S*(.385-.143*T+.065*FMath::Cos(5.3*T))+H;
            };
            B.Grid(F,19,7,false,[&](int32 I,int32 J)->FPoint
            {
                const double T=.043+.915*I/18.;
                return {Panel(T,Seam(T,(J-3)*.012),J==0||J==6?-.12:J==3?.238:.337),
                    J==3?Dark:0x8f5430};
            });
            for(int32 I=0;I<15;++I)
            {
                const double T=.09+.055*I;
                B.Rod({Panel(T,Seam(T,-.024),.295),Panel(T+.012,Seam(T+.012,0.),.434),
                       Panel(T+.022,Seam(T+.022,.023),.257)},.092,0xc29964,F,5);
            }
            for(int32 I=0;I<3;++I)
            {
                const double T=.28+.252*I;
                B.Grid(F,6,15,false,[&](int32 J,int32 K)->FPoint
                {
                    const double U=(K-7)*S/7.;
                    const double A=S*(1.167+.312*U);
                    const double W=(J-2.5)*.0125*(1.-.71*FMath::Square(U*U));
                    return {Panel(T+W+.016*U,A,J==0||J==5?.034:.317),J==0||J==5?Dark:0x863c22};
                });
                B.Pin(Panel(T-.008,S*.978,.29),.43,Brass,EFinish::Metal,6);
            }
        }
    }
    if(Mail)
    {
        constexpr int32 Count=32,Rows=19;
        const double Gap=2.75/Count;
        for(int32 I=0;I<Rows;++I)for(int32 J=0;J<Count;++J)
        {
            const double A=(J-.5*(Count-1)+(I%2?.16:-.16))*Gap;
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
    }
    for(double Sign:{1.,-1.})
    {
        TArray<FVector> Strap;
        for(int32 I=0;I<=14;++I)
        {
            const double T=.013+.967*I/14.;
            const double Cut=Indigo?.117:Padded?.093:Scale?-.043:0.;
            Strap.Add(Panel(T,Sign*(.789-.173*T+Cut*(1.-T)),Scale?1.18:Mail?1.13:.946));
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
// The shoulder return meets the belt behind the shoulder blade.
        // Lay the back strap flat so it does not project through the cape.
        TArray<FVector> Back;
        for(int32 I=0;I<=14;++I)
        {
            const double T=I/14.;
            Back.Emplace(-Sign*(13.17-9.87*T),-3.5-3.46*FMath::Sin(T*1.56),28.3-25.13*T);
        }
        B.Grid(EFinish::Leather,Back.Num(),8,true,[&](int32 I,int32 J)->FPoint
        {
            constexpr double X[]={-1.18,-1.42,-1.47,-1.21,1.21,1.47,1.42,1.18};
            constexpr double H[]={-.226,-.103,.142,.23,.23,.142,-.103,-.226};
            const int32 K=7-J;
            return {Back[I]+FVector(X[K],-H[K],.38*X[K]*Sign),
                J==1||J==6?Dark:J==3||J==4?0x67331fu:0x8c5030u};
        });
        for(int32 I=2;I<13;++I)for(double S:{1.,-1.})
        {
            const auto Point=Back[I]+FVector(1.07*S,-.239,.403*S*Sign);
            B.Rod({Point,Point+FVector(Sign*.273,-.11,-.81)},.056,0xc6956d,EFinish::Leather,4);
        }
        for(int32 I:{1,13})B.Pin(Back[I]+FVector(0.,-.22,0.),.391,Brass,EFinish::Metal,6);
    }
    // The wearer can cinch the two sides independently of the shoulder
    // buckles. The attachment points disappear inside the armhole facing.
    B.Grid(EFinish::Leather,8,41,false,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Z[]={-1.64,-1.84,-1.86,-1.66,1.66,1.86,1.84,1.64};
        constexpr double Lift[]={-.36,-.154,.135,.27,.27,.135,-.154,-.36};
        const double A=(J-20)*.0806;
        return {{(20.38+Lift[I])*FMath::Sin(A),5.74-(12.39+Lift[I])*FMath::Cos(A),3.17+Z[I]},
                I==1||I==6?Dark:I==3||I==4?0x54281cu:0x834321u};
    });
    B.Rod({{-1.92,-7.08,1.38},{1.92,-7.08,1.38},{1.92,-7.08,4.95},
          {-1.92,-7.08,4.95},{-1.92,-7.08,1.38}},.229,Brass,EFinish::Metal,6);
    B.Rod({{-.97,-7.09,3.21},{-.88,-7.39,3.21},{1.86,-7.31,3.21}},.123,Brass,EFinish::Metal,6);
}

// The upper edge of each boot sits just under the lower edge of the
// leggings. Their frames share the shin axis. A high front and a short
// back let the knee flex under the skirt without a solid ring in the fold.
namespace Apparel
{
struct FCut
{
    bool Arm,Knee;
    double Length() const {return Arm?16.1:Knee?13.5:27.2;}
    double Radius() const {return Arm?6.38:Knee?7.58:7.32;}
    FVector At(double T,double A,double H=0.) const
    {
        const double S=FMath::Sin(A),C=FMath::Cos(A);
        const double U=FMath::Clamp(T,0.,1.);
        const double Belly=FMath::Sin(U*UE_DOUBLE_PI);
        double R,D,Y,Z;
        if(Arm)
        {
            R=5.37+1.91*U+.18*Belly;
            D=R+.073;
            Y=0.;
            Z=1.61+T*Length();
        }
        else if(Knee)
        {
            R=7.66-.87*Belly+.13*U;
            D=7.74-.37*Belly+.37*U;
            Y=-1.31-.29*Belly;
            Z=-11.58+Length()*T+T*(2.06*C+.53*FMath::Cos(2.*A));
        }
        else
        {
            const double Swell=FMath::SmoothStep(.13,.84,U);
            R=5.73+1.94*Swell+.83*Belly;
            D=5.97+2.11*Swell+.98*Belly;
            Y=-.14-1.06*Swell+.072*Belly;
            Z=4.28+T*Length()+.28*U*C;
        }
        return {-S*(R+H),Y+C*(D+H),Z};
    }
};

// A narrow strip of folded hide. The two returned margins are dark, with
// a waxed arris between them. The same profile follows the taper of a limb.
static void Welt(FBench& B,const FCut& Form,double T,double Width,double Lift,
                 uint32 C,EFinish Mat=EFinish::Leather,double Slope=0.)
{
    constexpr double Across[]={-.51,-.5,-.41,-.33,.33,.41,.5,.51};
    constexpr double Fold[]={-.12,.09,.18,.146,.146,.18,.09,-.12};
    B.Grid(Mat,8,28,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/28.;
        const double U=T+(Across[I]*Width+Slope*FMath::Sin(A))/Form.Length();
        return {Form.At(U,A,Lift+Fold[I]),I==0||I==7?Dark:C,
                (I==2||I==5?1.21:.94)+.072*FMath::Cos(3.79*J)};
    });
}

static void Clasp(FBench& B,const FCut& Form,double T,double A,double Lift,double H)
{
    auto Pin=[&](double X,double Z,double Y=0.)
    {
        return Form.At(T+Z*H/Form.Length(),A+X/Form.Radius(),Lift+Y);
    };
    TArray<FVector> Loop;
    for(double S:{1.,-1.})
    {
        Loop.Add(Pin(S*.98,-S*1.14));
        Loop.Add(Pin(S*1.27,-S*.78));
        Loop.Add(Pin(S*1.27,S*.78));
        Loop.Add(Pin(S*.98,S*1.14));
    }
    Loop.Add(FVector(Loop[0]));
    B.Rod(Loop,.196,Brass,EFinish::Metal,6);
    B.Rod({Pin(-.81,-1.11),Pin(-.81,1.11)},.129,Bronze,EFinish::Metal,6);
    B.Rod({Pin(-.83,0.,-.07),Pin(-.49,0.,.19),Pin(1.31,0.,.138)},.13,Gilt,EFinish::Metal,6);
    B.Pin(Pin(-1.88,0.,-.13),.31,Brass,EFinish::Metal,6);
    for(int32 I=0;I<3;++I)B.Pin(Pin(1.92+.73*I,0.,-.19),.118,Dark,EFinish::Leather,5);
}

static void Shell(FBench& B,const FCut& Form,EFinish Mat,uint32 C,double Wrinkle)
{
    constexpr double T[]={.072,.006,.0,.008,.043,.113,.16,.189,.226,.251,.307,.42,.53,
                          .67,.711,.744,.81,.913,.957,.991,1.,.994,.933};
    constexpr double Relief[]={-1.39,-.93,-.24,-.014,.015,.01,-.19,-.055,.146,-.067,
                             .062,-.032,.044,-.027,.103,-.091,.057,.011,.023,.0,-.19,-.91,-1.38};
    B.Grid(Mat,UE_ARRAY_COUNT(T),32,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/32.;
        const double Ridge=Wrinkle*(.069*FMath::Cos(11.*A+.71*I)+.125*FMath::Cos(5.*A-.37*I));
        const bool Return=I<=2||I>=20;
        const double U=T[I]+(Return?.0:.006*Wrinkle*FMath::Cos(2.*A+I));
        const double H=Relief[I]*(I<5||I>17?1.:Wrinkle)+Ridge;
        return {Form.At(U,A,H),Return?Dark:C,.932+.075*FMath::Sin(4.8*A+.34*I)+.32*Ridge};
    });
}

// Half-round wire returns beneath the textile lining. Stagger the rows
// and bank the rings in opposite directions as on the mail shirt.
static void Links(FBench& B,const FCut& Form,int32 Rows,int32 Count)
{
    const double Pitch=Tau/Count;
    for(int32 I=0;I<Rows;++I)for(int32 J=0;J<Count;++J)
    {
        const double Lean=I%2?1.:-1.;
        const double Centre=.145+.71*I/(Rows-1);
        const double Angle=(J+.22*Lean)*Pitch;
        B.Grid(EFinish::Metal,3,8,true,[&](int32 K,int32 L)->FPoint
        {
            const double A=Tau*L/8.;
            const double X=FMath::Cos(A),Z=FMath::Sin(A),R=1.18-.193*K;
            const double Height=.211+.138*Lean*X+(K==1?.144:0.);
            return {Form.At(Centre+Z*R*.54/(Rows-1),Angle+Pitch*(.49*X+.118*Lean*Z)*R,Height),
                    K==1?((I*3+J*7)%11?0x909ca8u:0x717c89u):0x47505bu,.971+.087*Z};
        });
    }
    for(double T:{.063,.937})Welt(B,Form,T,1.38,.463,Russet);
}

static void Wraps(FBench& B,const FCut& Form)
{
    // A broad linen strip overlaps its previous turn. A small ridge along
    // the lifted edge catches grazing light as the wrist rotates.
    constexpr int32 Turns=6,Steps=Turns*24;
    constexpr double Edge[]={-.596,-.54,-.448,-.17,.19,.37,.49,.55,.558};
    constexpr double Puff[]={-.17,.124,.226,.11,.135,.19,.304,.276,.026};
    B.Grid(EFinish::Cloth,9,Steps+1,false,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/24.;
        const double T=.088+.824*(J/24.+Edge[I])/Turns+.012*FMath::Sin(1.73*A+.2);
        const uint32 C=I==0||I==8?0x8c6544:I==6?0xe6ce9d:0xcdb27f;
        return {Form.At(T,A,.073+Puff[I]+.049*FMath::Sin(.36*A+I*1.71)),C,.94+.062*FMath::Cos(4.*A+.2*I)};
    });
    for(double T:{.034,.965})Welt(B,Form,T,1.07,.328,0xb29061,EFinish::Cloth);
    // The end passes back under the last two turns.
    B.Grid(EFinish::Cloth,11,7,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=I/10.,V=(J-3)*.333;
        return {Form.At(.671+.279*U,.15-.253*U+.17*V,.182+.466*FMath::Sin(UE_DOUBLE_PI*U)-.047*V*V),
                J==0||J==6?0x9e7548u:Flax};
    });
}

static void Bracers(FBench& B,const FCut& Form)
{
    // Four pieces of tawny hide over a softer sleeve. The knotted thong
    // sits between panels, clear of the smooth face of the bow bracer.
    for(int32 I=0;I<4;++I)
    {
        const double Mid=I*Tau*.25;
        B.Grid(EFinish::Leather,10,13,false,[&](int32 J,int32 K)->FPoint
        {
            const double U=J/9.,V=(K-6)/6.;
            const double T=.08+.84*U+.022*FMath::Sin(UE_DOUBLE_PI*U)*(1.-V*V);
            return {Form.At(T,Mid+.741*V,(K==0||K==12?.03:.24)+.108*(1.-V*V)),
                    K==0||K==12?Dark:I%2?0x793b24u:0x92482au,
                    .927+.067*FMath::Sin(.64*J+3.42*K)+.048*FMath::Cos(2.73*K)};
        });
        for(double S:{1.,-1.})
        {
            for(int32 K=0;K<8;++K)
            {
                const double T=.201+.074*K;
                B.Rod({Form.At(T,Mid+.601*S,.31),Form.At(T+.042,Mid+.59*S,.31)},
                        .061,0xd2a268,EFinish::Leather,4);
            }
        }
        const double Seam=Mid+Tau*.125;
        for(int32 J=0;J<4;++J)
        {
            const double T=.22+.137*J;
            B.Rod({Form.At(T,Seam-.122,.191),Form.At(T+.044,Seam,.414),
                   Form.At(T+.083,Seam+.122,.173)},.086,0xb58856,EFinish::Leather,5);
        }
    }
    for(double T:{.106,.89})
    {
        Welt(B,Form,T,1.88,.417,0x49251b);
        for(int32 J=0;J<8;++J)B.Pin(Form.At(T,Tau*J/8.,.563),.319,Brass,EFinish::Metal,6);
    }
}

static void Hosiery(FBench& B,const FCut& Form)
{
    // Coarse dyed wool drawn into vertical folds by a split garter.
    for(int32 J=0;J<24;++J)
    {
        TArray<FVector> Rib;
        for(int32 K=0;K<=8;++K)
        {
            const double T=.074+.841*K/8.;
            Rib.Add(Form.At(T,(J+.082*FMath::Sin(.67*K+J))*Tau/24.,.081));
        }
        B.Rod(Rib,.093,J%2?0x83654c:0x9a795b,EFinish::Cloth,4);
    }
    Welt(B,Form,.072,1.57,.18,0x855236,EFinish::Cloth);
    for(double S:{1.,-1.})Welt(B,Form,.68+S*.078,1.47,S>0.?.393:.236,0x93512f,EFinish::Leather,S*1.66);
    Welt(B,Form,.949,1.52,.208,0x5a3830,EFinish::Cloth);
    Clasp(B,Form,.80,.642,.761,.71);
}

static void Scales(FBench& B,const FCut& Form)
{
    constexpr int32 Count=14;
    const double Pitch=Tau/Count;
    for(int32 Row=0;Row<4;++Row)for(int32 J=0;J<Count;++J)
    {
        const double A=Pitch*(J+(Row%2)*.5);
        const double Level=.141+Row*.217;
        B.Grid(EFinish::Metal,6,7,false,[&](int32 I,int32 K)->FPoint
        {
            constexpr double Height[]={-.099,-.088,-.059,.031,.137,.177};
            constexpr double Relief[]={.398,.702,.77,.546,.271,.103};
            const double X=(K-3)/3.;
            const double T=Level+Height[I]+.053*X*X*(1.-I*.2);
            const uint32 Face=(Row+J)%5?0x798489:0x657070;
            return {Form.At(T,A+Pitch*.495*X,Relief[I]-.162*X*X),
                    I<=1?Brass:K==0||K==6?Iron:Face,1.-.136*X*X};
        });
        B.Pin(Form.At(Level+.079,A,.443),.194,Brass,EFinish::Metal,5);
    }
    for(double T:{.056,.949})Welt(B,Form,T,1.36,T<.5?.764:.34,0x5b2b24);
}

static void Thongs(FBench& B,const FCut& Form)
{
    // Two long straps lead up from the ankle and cross at the front.
    // Each pass goes over the one beneath, with the ends tucked into
    // the top band beside the tongue of the buckle.
    for(double S:{1.,-1.})
    {
        B.Grid(EFinish::Leather,6,67,false,[&](int32 I,int32 J)->FPoint
        {
            const double U=(S>0.?J:66-J)/66.;
            const double T=.083+.824*U+(I-2.5)*.013;
            const double A=S*(U*Tau*2.75+Tau*.25);
            const double H=.234+.141*S*FMath::Cos(A)+(I==0||I==5?-.051:.127);
            return {Form.At(T,A,H),I==0||I==5?Dark:I==1||I==4?0xa06038u:0x73391eu};
        });
    }
    for(double T:{.072,.918})Welt(B,Form,T,2.73,.433,0x67301e);
    Welt(B,Form,.984,.67,.397,0xb48a5b,EFinish::Cloth);
    Clasp(B,Form,.919,.712,.747,1.27);
}

static void Boots(FBench& B,const FCut& Form)
{
    // Heavy waxed leather with a warmer side piece. The gathering is
    // strongest above the ankle, where the shoe flexes on a long stride.
    for(double S:{-1.,1.})
    {
        auto Facing=[&](double T,double X,double H)
        {
            const double U=FMath::SmoothStep(.081,.94,T);
            return Form.At(T,S*(1.406-.21*U)+X*(.22+.26*U),H);
        };
        B.Grid(EFinish::Leather,20,7,false,[&](int32 I,int32 J)->FPoint
        {
            const double T=.089+.897*I/19.;
            return {Facing(T,(J-3)/3.,J==0||J==6?.045:.241),
                J==0||J==6?Dark:0x754027,.937+.052*FMath::Cos(1.84*I+3.44*J)};
        });
        for(int32 I=0;I<15;++I)
        {
            const double T=.134+.05*I;
            B.Rod({Facing(T,-.746*S,.255),Facing(T+.023,-.69*S,.248)},
                .075,0xc19a67,EFinish::Leather,4);
        }
    }
    Welt(B,Form,.056,1.92,.206,0x60311c);
    Welt(B,Form,.867,2.47,.372,0x4a251c);
    Welt(B,Form,.961,1.88,.52,0x865135);
    Clasp(B,Form,.867,.702,.83,1.22);
}

static void Greaves(FBench& B,const FCut& Form)
{
    // A hammered bronze plate fits the shin. The long medial ridge fades
    // at the ankle. Keep the two retaining straps behind the flared lip.
    for(double T:{.197,.797})Welt(B,Form,T,2.28,.284,0x6c3323);
    auto At=[&](double T,double X,double Y)
    {
        const double Belly=FMath::Sin(UE_DOUBLE_PI*T),Wing=X*X;
        const double Ridge=FMath::Square(1.-FMath::Abs(X));
        const double Z=.061+.875*T-.039*Wing*T+.037*Wing*(1.-T);
        return Form.At(Z,X*(1.67+.106*Belly+.2*T),.504+Y+(.46+.61*Belly)*Ridge);
    };
    B.Grid(EFinish::Metal,17,29,false,[&](int32 I,int32 J)->FPoint
    {
        const double X=(J-14)/14.;
        const bool Seam=I==0||I==16||J==0||J==28;
        const double H=Seam?-.264:J==14?.173:0.;
        return {At(I/16.,X,H),Seam?0x61432fu:J==14?0xe2b760u:0xab7340u,
            .968+.053*FMath::Cos(3.76*J+2.57*I)+.071*FMath::Sin(4.35*J+.33*I)};
    });
    for(double S:{-1.,1.})
    {
        TArray<FVector> Edge,Flute;
        for(int32 I=0;I<=16;++I)
        {
            const double T=I/16.;
            Edge.Add(At(T,.97*S,-.085));
            Flute.Add(At(.102+.793*T,S*(.181+.396*T+.153*FMath::Sin(2.*T)),.038));
        }
        B.Rod(Edge,.17,Brass,EFinish::Metal,6);
        B.Rod(Flute,.143,Brass,EFinish::Metal,6);
        for(double T:{.158,.831})B.Pin(At(T,S*.879,.035),.349,Gilt,EFinish::Metal,7);
    }
    for(double T:{.027,.978})
    {
        TArray<FVector> Rim;
        for(int32 I=-14;I<=14;++I)Rim.Add(At(T,I/14.,.034));
        B.Rod(Rim,.224,Brass,EFinish::Metal,6);
    }
    // A palmette is pushed out from the reverse. The high points catch
    // the sun and the low ends return under the two flutes.
    for(double S:{-1.,1.})for(int32 P=0;P<4;++P)
    {
        B.Grid(EFinish::Metal,7,5,false,[&](int32 I,int32 J)->FPoint
        {
            const double T=I/6.,Across=(J-2)*.5;
            const double Plump=FMath::Sin(T*UE_DOUBLE_PI);
            const double U=.307+.121*P+.168*T+.036*T*(1.-T);
            const double X=S*(.069+(.204+.035*P)*T)+(.012+.054*Plump)*Across;
            const double H=.013+(.092-.049*FMath::Abs(Across))*Plump;
            return {At(U,X,H),J==0||J==4?Bronze:J==2?Gilt:Brass};
        });
    }
}
}

// Fingers and palms on the visitor already curl around the selected haft.
// Only the padded back travels with the hand joint. The gallery adds a
// hollow palm and the cut ends of the fingers to the same pattern.
namespace Apparel
{
struct FBackhand
{
    bool Left,Display;

    FVector At(double U,double V,double H=0.) const
    {
        const double Side=Left?-1.:1.;
        const double V2=V*V;
        const double Tuck=Display?0.:3.47*V2;
        const double Y=-2.94+U*(12.37-1.12*V2)+(1.-U)*Tuck;
        const double W=FMath::SmoothStep(.0,6.,Y);
        const double K=FMath::SmoothStep(3.,9.,Y);
        const double Thumb=FMath::SmoothStep(.51,.92,Side*V)*FMath::SmoothStep(.46,3.,Y)
                            *(1.-FMath::SmoothStep(5.21,7.38,Y));
        const double X=(3.43+1.24*W)*V+Side*(.12-.67*K+.34*Thumb);
        const double Wrist=.82*(1.-FMath::SmoothStep(-1.,2.74,Y));
        const double Z=2.04+.12*W-.72*K+Wrist-.99*V2-1.98*V2*V2*V2+.35*Thumb+H;
        // The two residents share the same rest axes within a quarter
        // degree. Reverse the transverse axis with the thumb side to
        // preserve the winding on the left hand.
        if(Display)return {X,Z,-Y};
        return {.504*X-Side*(.432*Y+.748*Z),
                Side*.639*X+.769*Y-.015*Z,
                Side*.582*X-.47*Y+.664*Z};
    }
};

static void Palm(FBench& B,const FBackhand& Hand,bool Mail)
{
    const auto Mat=Mail?EFinish::Leather:EFinish::Cloth;
    const uint32 Dye=Mail?0x73432b:0xb49464;
    B.Grid(Mat,15,17,false,[&](int32 I,int32 J)->FPoint
    {
        const double V=(8-J)*.125;
        const double D=(4.91+1.22*V*V)*(1.-V*V);
        return {Hand.At(I/14.,V,-D),J==0||J==16?Dark:Dye,.88+.097*FMath::Cos(J*1.8)};
    });
    for(int32 N=0;N<5;++N)
    {
        const bool Thumb=N==4;
        constexpr double Length[]={4.12,5.01,5.54,5.14,4.23};
        constexpr double Start[]={-3.42,-1.36,.78,2.97,3.04};
        constexpr double Radius[]={.96,1.08,1.12,1.11,1.32};
        constexpr double Station[]={0.,.38,.74,.87,.94,.986,1.,.966,.718};
        constexpr double Roll[]={.0,.07,.0,.08,.13,.09,-.09,-.26,-.28};
        B.Grid(Mat,9,14,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=Tau*J/14.,T=Station[I];
            const double X=(Radius[N]+Roll[I])*FMath::Sin(A);
            const double Z=(1.91-.31*T+Roll[I])*FMath::Cos(A);
            const double D=T*Length[N];
            const double W=Start[N]+(Thumb?.73*X+.84*D-.83*T*T:X+.092*(N-2)*T);
            const double Y=Thumb?3.55+.61*D-.72*X+.71*T*T:7.56+D;
            const double H=(Thumb?-1.58:-.98)-(Thumb?1.34:.71)*T*T+Z;
            return {{W,H,-Y},I>=6?Dark:I==4?Mail?0xb17b4c:Flax:Dye};
        });
    }
}

static void HandPiece(FBench& B,bool Left,bool Display,bool Mail)
{
    const FBackhand Hand{Left,Display};
    const auto Mat=Mail?EFinish::Leather:EFinish::Cloth;
    if(Display)Palm(B,Hand,Mail);
    B.Grid(Mat,15,19,false,[&](int32 I,int32 J)->FPoint
    {
        const double U=I/14.,V=(J-9)/9.;
        const bool Seam=I==14||J==0||J==18;
        const double Roll=Display?0.:I==0?-.96:I==1?-.39:.0;
        return {Hand.At(U,V,Roll+(Seam?(Display?0.:-.068):.014*FMath::Sin(13.*V-5.*U))),
                Seam?Dark:Mail?0x483139u:0xb8955eu};
    });
    if(Mail)
    {
        // Short, banked links follow the padding to the knuckle fold.
        for(int32 I=0;I<6;++I)for(int32 J=0;J<5;++J)
        {
            const double Lean=I%2?-1.:1.;
            B.Grid(EFinish::Metal,3,8,true,[&](int32 K,int32 L)->FPoint
            {
                const double A=Tau*L*.125;
                const double X=FMath::Cos(A),Y=FMath::Sin(A),R=1.-.174*K;
            const double U=.254+.123*I+.074*R*Y;
                const double V=.322*(J-2)+.063*Lean+.18*R*(X+.21*Y*Lean);
                const double D=.142+.101*Lean*X+(K==1?.124:0.);
                return {Hand.At(U,V,D),K==1?0x909ca8u:0x414653u,1.+.084*Y};
            });
        }
        for(double S:{-1.,1.})
        {
            TArray<FVector> Seam;
            for(int32 I=0;I<=12;++I)Seam.Add(Hand.At(I/12.,.927*S,!Display&&I==0?-.51:.09));
            B.Rod(Seam,.183,Russet,EFinish::Leather,6);
        }
    }
    else
    {
        for(int32 I=0;I<4;++I)
        {
            B.Grid(Mat,7,21,false,[&](int32 J,int32 K)->FPoint
            {
                const double X=(K-10)*.1;
                const double U=.168+.203*I+.039*(J-3)+.083*X;
                const double Lift=.054+.027*J+.051*FMath::Sin(X*10.+J);
                return {Hand.At(U,X,J==0||J==6?.036:Lift),J==0||J==6?0xa67d51u:J==5?Flax:0xc6a973u};
            });
        }
    }
    B.Grid(Mat,7,21,false,[&](int32 I,int32 J)->FPoint
    {
        const double V=(J-10)*.1;
        return {Hand.At(.903+.016*I,V,I==0||I==6?-.031:.24),
                I==0||I==6?Dark:Mail?Russet:Flax};
    });
    // A folded binding at the wrist slips inside the moving cuff.
    B.Grid(Mat,6,21,false,[&](int32 I,int32 J)->FPoint
    {
        const double V=(J-10)*.1;
        return {Hand.At(.079+.022*I,V,I==0||I==5?-.05:.211),
                I==0||I==5?Dark:Mail?Russet:Flax};
    });
    if(Mail)for(int32 K=-4;K<=4;++K)
    {
        const double V=.19*K;
        B.Rod({Hand.At(.944,V-.048,.249),Hand.At(.95,V+.044,.249)},.061,Flax,Mat,4);
    }
}

// The residents' soles are already skinned across the toe joint. Leave the
// crease open and travel with each side separately, keeping the ground
// contact, toe roll and ankle bend of the original animation.
struct FLast
{
    bool Toe,Display;

    FVector At(double U,double V,double Lift=0.) const
    {
        // The centre retreats from the shin while the two sides continue
        // under the ankle. The return at the sides tucks into the welt.
        const double Arch=4.83*FMath::Square(1.-V*V);
        const double Y=Toe?2.73+5.32*U:2.68+9.47*U+Arch*(1.-U);
        const double T=Y-2.7;
        const double Turn=Toe?FMath::SmoothStep(.67,1.,U):0.;
        const double Tuck=FMath::SmoothStep(.86,1.,FMath::Abs(V))*(1.-Turn);
        const double Width=Toe?5.22-.278*T-.047*T*T-.209*FMath::Square(FMath::Max(Y-5.4,.0)):
                                 5.97-.013*FMath::Square(Y-9.);
        const double Crown=Toe?4.84-.179*T-.11*FMath::Square(FMath::Max(Y-4.5,.0))
                                  -.45*FMath::Square(FMath::Max(Y-6.53,.0))-.66*FMath::SmoothStep(.86,1.,U):
                                .67-.528*(Y-10.)+.055*FMath::Square(Y-10.);
        const double Edge=Toe?-.13-.32*Turn:-6.12;
        const double Angle=(1.637-.148*Turn)*V;
        const double S=FMath::Sin(Angle),C=FMath::Cos(Angle);
        const double X=S*(1.+(Toe?.12:.212)*C*C)*(Width+Lift-.65*Tuck);
        const double Z=Edge+C*(1.+(Toe?.31:.10)*S*S)*(Crown-Edge+Lift);
        if(Display&&Toe)return {X,Y+12.78,Z-6.24};
        return {X,Y,Z};
    }
};

static void ShoeBody(FBench& B,bool Light)
{
    // The empty display last supplies the lining and sole which are part
    // of the resident mesh in play. Roll the upper into the welt return.
    struct FSlice {double Y,W,Top;};
    constexpr FSlice Profile[]={
        {-7.05,.23,-4.79},{-6.66,1.32,-2.7},{-6.03,2.14,.87},
        {-5.15,3.49,4.16},{-3.92,4.25,5.82},{-2.47,4.69,6.67},
        {-.31,5.07,6.87},{2.36,5.11,6.52},{4.23,5.31,5.42},
        {5.64,5.52,2.44},{6.28,5.71,.51},{7.52,5.82,.07},
        {9.15,5.86,-.8},{11.1,5.71,-1.47},{13.38,5.37,-1.81},
        {15.1,4.91,-1.91},{16.87,4.31,-2.41},{18.03,3.8,-2.61},
        {19.29,2.86,-3.37},{19.98,2.08,-4.17},{20.33,1.37,-5.07},
        {20.66,.54,-5.63},{20.75,.18,-5.74}};
    constexpr double SectionX[]={.28,.69,.91,.98,1.,1.,.998,.977,.932,.77,.51,.28,.11};
    constexpr double SectionZ[]={0.,.003,.018,.054,.172,.194,.216,.47,.68,.847,.953,.992,1.};
    constexpr double Soles[]={1.,1.,1.02,1.073,1.08,1.08,1.02,1.,1.,1.,1.,1.,1.};
    constexpr int32 Rows=UE_ARRAY_COUNT(Profile);
    auto Point=[&](int32 I,int32 J)->FPoint
    {
        const auto& P=Profile[I];
        const int32 Index=FMath::Min(J,25-J);
        const double Floor=-8.1+.39*FMath::SmoothStep(16.,21.,P.Y);
        const double Z=Index<7?Floor+SectionZ[Index]*8.4:
            FMath::Lerp(Floor+1.81,P.Top,SectionZ[Index]);
        const double X=P.W*SectionX[Index]*Soles[Index]*(J>12?1.:-1.);
        return {{X,P.Y,Z},Index<4?0x392019u:Index==4?0x774327u:Index<7?Dark:
                Light?0x916642u:0x512b1eu,.96+.061*FMath::Sin(I*2.71+J*.64)};
    };
    B.Grid(EFinish::Leather,Rows,26,true,Point);
    for(int32 End:{0,Rows-1})B.Grid(EFinish::Leather,2,13,false,[&](int32 I,int32 J)
    {
        const int32 Col=End?J:12-J;
        return Point(End,I?25-Col:Col);
    });
}

static void FootPiece(FBench& B,FName Id,bool Toe,bool Display)
{
    const FLast Last{Toe,Display};
    const bool Light=Id=="sandals",Ironbound=Id=="greaves";
    const auto Mat=Ironbound?EFinish::Metal:Light?EFinish::Cloth:EFinish::Leather;
    const uint32 Dye=Ironbound?0x9d6739u:Light?0x976c40u:0x63321fu;
    // The crossing straps rest on a felt pad. A returned margin closes
    // the slight gap between each rigid overlay and the flexing shoe.
    B.Grid(Mat,17,23,false,[&](int32 I,int32 J)->FPoint
    {
        const double V=(J-11)/11.;
        const double U=I/16.;
        const bool Margin=I==0||I==16||J==0||J==22;
        const double Arch=Ironbound?.25*FMath::Square(1.-FMath::Abs(V)):
                                  .063*FMath::Sin(17.*U+V);
        const double Turn=I==0?(Toe?-.91:-1.94):I==16&&!Toe?-1.39:-.13;
        const double D=Margin?Turn:Light?-.138:.012+Arch;
        const uint32 Face=Ironbound&&J==11?Brass:Dye;
        return {Last.At(U,V,D),Margin&&!(Toe&&I==16)?Dark:Face,.951+.066*FMath::Sin(I*2.91+J*.64)};
    });
    if(Toe)B.Grid(Mat,4,23,false,[&](int32 I,int32 J)->FPoint
    {
        const FVector Edge=Last.At(1.,(J-11)/11.,-.13);
        const double T=I/3.;
        const double Sole=Display?-6.97:-.73;
        return {{Edge.X,Edge.Y-.59*T*T,FMath::Lerp(Edge.Z,Sole,T)},I>1?Dark:Dye};
    });
    if(Light)
    {
        // Plaited leather passes under the sole edge at the sides. The
        // two diagonal passes continue the crossed lacing on the calf.
        for(int32 N=0;N<(Toe?1:2);++N)
        {
            B.Grid(EFinish::Leather,7,23,false,[&](int32 I,int32 J)->FPoint
            {
                const double V=(J-11)/11.;
                const double T=Toe?.28+.067*V:.461+.303*V*(N?1.:-1.);
                const double U=T+(I-3)*(Toe?.052:.032);
                const double D=(I==0||I==6?-.071:I==1||I==5?.137:.094)+.158*N;
                return {Last.At(U,V,D),I==0||I==6?Dark:I==1||I==5?0xb56738u:0x7b3822u};
            });
        }
        if(!Toe)B.Pin(Last.At(.461,0.,.293),.337,Brass,EFinish::Metal,7);
        return;
    }
    const double Seam=Toe?.087:.918;
    TArray<FVector> Binding;
    for(int32 J=-11;J<=11;++J)Binding.Add(Last.At(Seam,J/11.,.143));
    B.Rod(Binding,.134,Ironbound?Brass:Russet,Mat,6);
    for(double S:{-1.,1.})
    {
        if(Ironbound)
        {
            TArray<FVector> Flute;
            for(int32 J=0;J<=9;++J)
            {
                const double U=.07+.092*J;
                Flute.Add(Last.At(U,S*(Toe?.349-.221*U:.112+.246*U),.213));
            }
            B.Rod(Flute,.138,Brass,Mat,6);
            B.Pin(Last.At(Seam,S*.536,.151),.269,Gilt,Mat,7);
        }
        else
        {
            for(int32 J=0;J<7;++J)
            {
                const double X=(.052+.119*J)*S,T=Toe?.161:.846;
                B.Rod({Last.At(T,X,.097),Last.At(T,X+.064*S,.102)},.062,0xbd895du,Mat,4);
            }
        }
    }
}

// A hollow item on the turntable needs the lining otherwise filled by
// the tunic or trouser leg. Reverse the winding for its inner surface.
static void Lining(FBench& B,bool Arm)
{
    const FCut Form{Arm,false};
    B.Grid(EFinish::Cloth,7,32,true,[&](int32 I,int32 J)->FPoint
    {
        const double U=I/6.;
        const double H=I==0||I==6?-.93:-1.51;
        return {Form.At(.036+.928*U,-J*Tau/32.,H),0x463027u,.72+.12*FMath::Cos(2.2*J)};
    });
}

// Presentation ids never enter an inventory. Both presentations use the
// same cuff, vamp, toe and backhand patterns. Rig pieces have independent
// component ids so the existing cache can update them at equip time only.
static FName Fittings(FBench& B,FName Id)
{
    if(Id=="showwraps"||Id=="showgloves")
    {
        Lining(B,true);
        HandPiece(B,false,true,Id=="showgloves");
        return Id=="showgloves"?"gloves":"wraps";
    }
    if(Id=="showsandals"||Id=="showboots"||Id=="showgreaves")
    {
        const FName Pair=Id=="showsandals"?"sandals":Id=="showboots"?"boots":"greaves";
        Lining(B,false);
        ShoeBody(B,Pair=="sandals");
        FootPiece(B,Pair,false,true);
        FootPiece(B,Pair,true,true);
        return Pair;
    }
    if(Id=="wrap_r"||Id=="wrap_l")HandPiece(B,Id=="wrap_l",false,false);
    else if(Id=="mail_r"||Id=="mail_l")HandPiece(B,Id=="mail_l",false,true);
    else if(Id=="lace_vamp"||Id=="lace_toe")FootPiece(B,"sandals",Id=="lace_toe",false);
    else if(Id=="boot_vamp"||Id=="boot_toe")FootPiece(B,"boots",Id=="boot_toe",false);
    else if(Id=="plate_vamp"||Id=="plate_toe")FootPiece(B,"greaves",Id=="plate_toe",false);
    return Id;
}
}

static void Sleeve(FBench& B,FName Id)
{
    using namespace Apparel;
    Id=Fittings(B,Id);
    const bool Arm=Id=="wraps"||Id=="bracers"||Id=="gloves";
    const bool Knee=Id=="hose"||Id=="chausses"||Id=="scales";
    const FCut Form{Arm,Knee};
    if(Id=="gloves"||Id=="chausses")
    {
        Shell(B,Form,EFinish::Cloth,0x343238,.38);
        if(Arm)Links(B,Form,9,18);
        else Links(B,Form,8,21);
    }
    else if(Id=="scales"){Shell(B,Form,EFinish::Leather,Dark,.24);Scales(B,Form);}
    else if(Id=="wraps"){Shell(B,Form,EFinish::Cloth,0xb79461,.17);Wraps(B,Form);}
    else if(Id=="bracers"){Shell(B,Form,EFinish::Leather,Dark,.39);Bracers(B,Form);}
    else if(Id=="hose"){Shell(B,Form,EFinish::Cloth,0x84654b,.83);Hosiery(B,Form);}
    else if(Id=="sandals"){Shell(B,Form,EFinish::Cloth,0xc1a16d,.73);Thongs(B,Form);}
    else if(Id=="boots"){Shell(B,Form,EFinish::Leather,0x51291a,1.03);Boots(B,Form);}
    else if(Id=="greaves"){Shell(B,Form,EFinish::Leather,Dark,.39);Greaves(B,Form);}
}

// The same signet appears on the equipment screen. On the back of the
// seal its strokes follow the shallow cone and the slope of the case.
static void SealSignet(FBench& B)
{
    auto Stamp=[](double X,double Z,double Raise,uint32 Dye)->FPoint
    {
        const double R=FMath::Sqrt(X*X+Z*Z);
        return {{X,-.9917+.0956*R-.109*Z-Raise,Z},Dye};
    };
    B.Grid(EFinish::Metal,4,32,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/32.;
        constexpr double R[]={3.01,3.09,3.18,3.25};
        return Stamp(R[I]*FMath::Sin(A),R[I]*FMath::Cos(A),
            I==0||I==3?-.033:.094,I==1?Gilt:I==2?Brass:0x522c20);
    });
    for(double S:{-1.,1.})
    {
        // A pair of pinions drawn with the four strokes of the die.
        constexpr double X[]={.7,1.61,1.19,.49,.56},Z[]={1.33,1.96,0.,-.84,-1.96};
        for(int32 K=0;K<4;++K)
        {
            const double DX=S*(X[K+1]-X[K]),DZ=Z[K+1]-Z[K];
            const double LengthInv=1./FMath::Sqrt(DX*DX+DZ*DZ);
            B.Grid(EFinish::Metal,2,4,false,[&](int32 I,int32 J)->FPoint
            {
                constexpr double Width[]={-.147,-.069,.069,.147};
                const double U=I+(I?.081:-.081)*LengthInv,V=Width[J]*LengthInv;
                return Stamp(S*X[K]+U*DX+V*DZ,Z[K]+U*DZ-V*DX,
                    J==0||J==3?-.029:.105,J==1?Gilt:Brass);
            });
        }
        for(int32 K=0;K<2;++K)
        {
            B.Grid(EFinish::Metal,3,3,false,[&](int32 I,int32 J)->FPoint
            {
                constexpr double U[][3]={{.78,1.248,.98},{1.96,1.65,1.12}};
                constexpr double V[][3]={{.98,.42,-.7},{.63,-.98,-1.33}};
                return Stamp(S*U[K][I]+(1-J)*(I==1?.372:.073),V[K][I],
                    J==1?.124:-.019,J==1?Gilt:Bronze);
            });
        }
    }
    for(int32 K=0;K<3;++K)
    {
        // The star and the two lozenges hanging below it.
        const int32 Count=K==0?16:4;
        B.Grid(EFinish::Metal,3,Count,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=J*Tau/Count;
            const double Radius=K==0?(J%2?.379:.92):K==1?.556:.35;
            const double R=Radius*(I==0?.032:I==1?.604:1.);
            const double Z=K==0?1.54:K==1?-.35:-1.61;
            return Stamp(R*FMath::Sin(A),Z+R*FMath::Cos(A)*(K==0?1.:1.35),
                I==2?-.024:I==1?.112:.177,I==2?Brass:Gilt);
        });
    }
}

// A light hollow case on a loop of drawn wire. Both halves run through
// the same rolled suspension tube, then sweep up over the collar to turn
// behind the tunic. The offsets are local to the chest-mounted medallion.
static void SealCord(FBench& B,uint32 Wire,uint32 Stone)
{
    constexpr double X[]={-.82,-.82,-.71,-.55,-.48,-.38,.38,.48,.55,.71,.82,.82};
    constexpr double R[]={.25,.51,.56,.56,.49,.51,.51,.49,.56,.56,.51,.25};
    B.Grid(EFinish::Metal,UE_ARRAY_COUNT(X),10,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/10.;
        return {{X[I],-.06+R[I]*FMath::Cos(A),4.66+R[I]*FMath::Sin(A)},
            I==1||I==10?Gilt:I==4||I==7?Bronze:Wire};
    });
    // Rolled cap over the join behind the neck.
    B.Grid(EFinish::Metal,8,8,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Along[]={-.99,-.9,-.7,-.52,.52,.7,.9,.99};
        constexpr double Outer[]={.18,.33,.33,.277,.277,.33,.33,.18};
        const double A=J*Tau/8.;
        return {{Along[I],-19.62+Outer[I]*FMath::Cos(A),18.85+Outer[I]*FMath::Sin(A)},
            I==2||I==5?Gilt:I==3||I==4?Bronze:Brass};
    });
    for(double S:{-1.,1.})
    {
        const TArray<FVector> Path={
            {0.,-.06,4.69},{S*.83,-.06,4.69},{S*1.43,-.35,5.03},
            {S*2.13,-1.23,5.9},{S*2.8,-2.12,6.9},{S*3.43,-2.89,8.1},
            {S*4.02,-3.49,9.2},{S*4.41,-4.36,10.3},{S*4.85,-5.47,11.4},
            {S*5.3,-6.67,12.4},{S*5.66,-7.93,13.32},{S*5.91,-9.14,14.22},
            {S*6.07,-10.36,15.1},{S*6.14,-11.48,16.},{S*6.21,-12.71,16.99},
            {S*6.1,-14.13,17.95},{S*5.8,-15.73,18.8},{S*5.5,-17.71,19.4},
            {S*3.8,-19.14,19.2},{0.,-19.62,18.85}
        };
        B.Rod(Path,.194,Wire,EFinish::Metal,7);
        // The two glass spacers, held between pairs of hammered ferrules,
        // end the open run of wire before the shoulder.
        for(int32 I:{3,7})
        {
            const auto Axis=(Path[I+1]-Path[I-1]).GetSafeNormal();
            B.Stud(Path[I],FVector(.365),Stone,EFinish::Enamel,7);
            for(double Sign:{-1.,1.})
                B.Rod({Path[I]+Axis*(.19*Sign),Path[I]+Axis*(.429*Sign)},.291,Gilt,EFinish::Metal,7);
        }
    }
}

// A rolled lip, a tiny dark recess, then the wire that holds the enamel.
// Stamp a separate edge and inlay colour for each workshop pattern.
static void SealCase(FBench& B,FName Id)
{
    const bool Sun=Id=="sun",Owl=Id=="owl",Tide=Id=="wave";
    const bool Knot=Id=="knot",Scales=Id=="balance",FareMark=Id=="fare";
    const uint32 Base=Sun?0x972c1e:Tide?0x126372:Owl?0x523464:
        Scales?0x214774:Knot?0x343267:0x153562;
    const uint32 Jewel=Sun?0xc63b25:Tide?0x3dcbc0:Owl?0xe59737:
        Scales?0x912d20:Knot?0x61aecd:0x6ac5e8;
    const uint32 Wire=Tide?0xe1daca:Owl?0xd8aa68:Knot?0xcfa57b:0xe5b062;
    const int32 Count=FareMark?12:Sun?10:Tide?12:8;
    const int32 Divisions=Count*(Count==8?6:4);
    constexpr double Radius[]={.018,3.47,3.96,4.15,4.25,4.22,4.09,4.01,3.81,3.71,3.63,3.52,3.43};
    constexpr double Depth[]={-.99,-.66,-.49,-.26,.34,.61,.82,.85,.85,.78,.89,1.02,.72};
    B.Grid(EFinish::Metal,UE_ARRAY_COUNT(Radius),Divisions,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/Divisions;
        const double Press=I<2||I>9?0.:Sun?.12:Tide?.081:Owl?.18:Scales?.19:Knot?.112:0.;
        const double R=Radius[I]+Press*(.5*FMath::Cos(Count*A)-.26);
        const uint32 Dye=I<4?Bronze:I==4?Brass:I==6||I==11?Gilt:I==9?0x5e361d:I==8?0x956232:Wire;
        // The sloping back rests against the folds below the collar.
        const double Z=R*FMath::Cos(A);
        const double Set=Depth[I]-(I<3?.109:I==3?.071:I==4?.033:0.)*Z;
        return {{R*FMath::Sin(A),Set,Z},Dye,.97+.037*FMath::Cos(6.*A+I*.8)};
    });
    B.Grid(EFinish::Enamel,6,36,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/36.,R=3.58-.714*I;
        const double Tint=.61+.066*I+.095*FMath::Cos(A)+.033*FMath::Cos(11.*A+I);
        return {{R*FMath::Sin(A),1.02-.018*R*R,R*FMath::Cos(A)},Base,Tint};
    });
    for(int32 J=0;J<Count;++J)
    {
        // Six gilt bosses on the Fare stand for the six hunts. The
        // intervening copper fasteners stay dark as the seal turns.
        const double A=J*Tau/Count;
        const uint32 Dye=J%2?FareMark?Bronze:Jewel:Gilt;
        const auto Mat=J%2&&!FareMark?EFinish::Enamel:EFinish::Metal;
        B.Grid(Mat,4,6,true,[&](int32 I,int32 K)->FPoint
        {
            constexpr double Width[]={.232,.227,.167,.019};
            constexpr double H[]={.79,.949,1.075,1.129};
            const double D=K*Tau/6.,R=3.92+Width[I]*FMath::Cos(D);
            const double Side=.98*Width[I]*FMath::Sin(D);
            return {{R*FMath::Sin(A)+Side*FMath::Cos(A),H[I],R*FMath::Cos(A)-Side*FMath::Sin(A)},Dye};
        });
    }
    SealCord(B,Wire,Jewel);
    SealSignet(B);
}

// A domed inset, its low edge returned into the backing. Width and height
// are half-axes. No full sphere is needed inside the case.
static void SealInset(FBench& B,FVector At,double Width,double Height,double Rise,
                  uint32 Dye,EFinish Mat=EFinish::Metal,int32 Steps=10)
{
    B.Grid(Mat,4,Steps,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/Steps;
        constexpr double R[]={1.,.93,.61,.013},Y[]={-.32,.36,.84,1.};
        return {At+FVector(Width*R[I]*FMath::Sin(A),Rise*Y[I],Height*R[I]*FMath::Cos(A)),
            Dye,I==0?.68:I==1?.96:1.06};
    });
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
    SealInset(B,{0.,1.16,2.78},.24,.24,.29,Gilt,EFinish::Metal,7);
    for(double S:{-1.,1.})
    {
        SealInset(B,{S*1.95,1.12,2.04},.218,.218,.314,Gilt,EFinish::Metal,7);
        SealInset(B,{S*1.14,1.426,.91},.184,.184,.15,0x80d6d4,EFinish::Enamel,7);
    }
    SealInset(B,{0.,1.37,1.17},.48,.62,.21,Gilt,EFinish::Metal,12);
    SealInset(B,{0.,1.53,1.17},.37,.49,.18,0xbd301b,EFinish::Enamel,12);
    B.Rod({{-.05,1.69,1.},{.055,1.71,1.2},{0.,1.65,1.48}},0.,0xff9428,EFinish::Enamel,7,{.084,.153,.021});

    CastBand({{-3.07,.14,.24},{-2.91,-.21,.24},{-2.41,-.84,-.11},{-1.57,-1.28,-.2},
              {0.,-1.39,-.24},{1.57,-1.28,-.2},{2.41,-.84,-.11},{2.91,-.21,.24},{3.07,.14,.24}},
             0x73351f,0xcf7943,Gilt,EFinish::Metal);
    B.Rod({{-2.97,1.31,.27},{-2.44,1.41,-.12},{-1.5,1.45,-.22},{0.,1.45,-.26},
           {1.5,1.45,-.22},{2.44,1.41,-.12},{2.97,1.31,.27}},.118,Gilt);
    for(int32 I=0;I<6;++I)
    {
        const double X=(I-2.5)*.61;
        SealInset(B,{X,1.425,-.79+.075*X*X},.125,.125,.113,0x653425,EFinish::Metal,6);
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

static void SealSun(FBench& B)
{
    // A die with eight long rays, each followed by a shorter tongue.
    // Opposing bevels catch the light as the wearer turns.
    for(int32 K=0;K<16;++K)
    {
        const double A=K*Tau/16.;
        const double Tip=K%2?2.314:3.238;
        B.Grid(EFinish::Metal,4,5,false,[&](int32 I,int32 J)->FPoint
        {
            constexpr double Width[]={.134,.258,.18,.025};
            constexpr double Height[]={.921,1.19,1.366,1.26,.921};
            const double R=I==0?1.08:I==1?1.461:I==2?1.238+.34*Tip:Tip;
            const double X=(J-2)*.5*Width[I];
            const double Y=I==3?.81+(Height[J]-.921)*.239:Height[J];
            return {{R*FMath::Sin(A)-X*FMath::Cos(A),Y,R*FMath::Cos(A)+X*FMath::Sin(A)},
                J==0||J==4?Bronze:J==1?Brass:Gilt};
        });
    }
    SealInset(B,{0.,1.27,0.},1.345,1.345,.25,Bronze,EFinish::Metal,18);
    SealInset(B,{0.,1.39,0.},1.219,1.219,.35,Gilt,EFinish::Metal,18);
    SealInset(B,{0.,1.66,0.},.757,.757,.28,0xc83d1e,EFinish::Enamel,14);
    SealInset(B,{-.153,1.916,.183},.284,.284,.114,0xffc24b,EFinish::Enamel,8);
}

static void SealTide(FBench& B)
{
    // Three wave bands match the mark on the miniature. Hammer the
    // lower edge blue and leave the top of each crest bright.
    for(int32 K=-1;K<=1;++K)
    {
        B.Grid(EFinish::Metal,19,5,false,[&](int32 I,int32 J)->FPoint
        {
            const double U=I/9.-1.;
            const double Wave=FMath::Sin(U*UE_DOUBLE_PI);
            const double X=(K==0?3.12:2.62)*U+.21*Wave;
            const double Z=1.41*K-(K==0?.735:.586)*Wave;
            const double T=(K==0?.391:.308)*(1.-.53*U*U);
            constexpr double H[]={-1.,-.73,.12,.8,1.};
            constexpr double Y[]={.849,1.154,1.355,1.298,.892};
            constexpr uint32 Tone[]={0x194166,0x51acc4,0xffd78a,0xfff1c2,0x35658d};
            const double End=FMath::Square(FMath::Square(U*U));
            return {{X,.868+(Y[J]-.868)*(1.-.8*End),Z+H[J]*T},Tone[J]};
        });
    }
    for(double S:{-1.,1.})
    {
        SealInset(B,{S*.176,1.02,S*2.27},.272,.272,.31,0x77e1db,EFinish::Enamel,7);
        SealInset(B,{S*.79,.925,S*2.61},.171,.171,.217,Gilt,EFinish::Metal,6);
    }
}

static void SealOwl(FBench& B)
{
    for(double S:{-1.,1.})
    {
        const double Eye=S*1.172;
        // A single chased disk describes a brow, two amber bands and a
        // dark line around the pupil, with no seam through the iris.
        B.Grid(EFinish::Metal,7,14,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=J*Tau/14.;
            constexpr double R[]={1.14,1.125,1.02,.94,.85,.615,.47};
            constexpr double H[]={.89,1.19,1.33,1.31,1.38,1.43,1.29};
            constexpr uint32 Tones[]={Bronze,Brass,Gilt,0x854729,0xffce61,0xe39945,Bronze};
            return {{Eye+R[I]*FMath::Sin(A),H[I],.526+R[I]*FMath::Cos(A)},Tones[I]};
        });
        SealInset(B,{Eye,1.31,.526},.596,.596,.36,0x1b1827,EFinish::Enamel,12);
        SealInset(B,{Eye-.146,1.651,.706},.128,.128,.055,0xffebc9,EFinish::Enamel,7);
        // Feather edges meet at the cheeks, sweeping into the beak.
        B.Rod({{0.,1.29,1.12},{.44*S,1.45,1.46},{1.23*S,1.41,1.84},
               {1.91*S,1.29,2.04},{2.52*S,.86,2.14}},0.,Gilt,EFinish::Metal,8,
               {.16,.257,.321,.209,.062});
        B.Rod({{2.5*S,1.,.64},{2.38*S,1.11,-.26},{1.94*S,1.22,-1.48},
               {1.12*S,1.19,-2.1},{.016*S,1.,-2.7}},0.,Brass,EFinish::Metal,7,
               {.064,.153,.232,.287,.124});
        for(int32 K=0;K<2;++K)
        {
            const double X=1.85-.68*K,Z=-.6-.349*K;
            B.Rod({{S*X,1.,Z},{S*(X-.199),1.21,Z-.326},{S*(X-.77),.91,Z-.78}},
               0.,0xffdd99,EFinish::Metal,6,{.058,.19,.047});
        }
    }
    B.Rod({{0.,1.,.63},{0.,1.39,.39},{0.,1.45,-.095},{0.,1.18,-.95},{0.,.91,-1.37}},
        0.,Gilt,EFinish::Metal,6,{.05,.35,.469,.183,.064});
}

static void SealBalance(FBench& B)
{
    // Both pans level, the pin in a garnet bearing.
    B.Rod({{0.,1.06,-2.26},{0.,1.17,-1.92},{0.,1.17,.9},{0.,1.09,2.38}},
        0.,Gilt,EFinish::Metal,8,{.313,.272,.117,.166});
    B.Rod({{-1.41,.91,-2.32},{-.89,1.15,-2.19},{0.,1.16,-2.02},
           {.89,1.15,-2.19},{1.41,.91,-2.32}},0.,Gilt,EFinish::Metal,8,
           {.079,.231,.27,.231,.079});
    B.Rod({{-1.94,1.19,1.18},{-1.35,1.19,1.51},{0.,1.19,1.47},
           {1.35,1.19,1.51},{1.94,1.19,1.18}},.188,Gilt);
    SealInset(B,{0.,1.26,1.47},.506,.506,.28,Brass);
    SealInset(B,{0.,1.44,1.47},.317,.317,.216,0xb93824,EFinish::Enamel);
    SealInset(B,{0.,1.13,2.421},.37,.46,.295,Gilt,EFinish::Metal,4);
    for(double S:{-1.,1.})
    {
        const double X=1.94*S;
        B.Rod({{X-.95,1.18,-.66},{X,1.18,1.21},{X+.95,1.18,-.66}},.119,Gilt);
        SealInset(B,{X,1.19,1.21},.274,.274,.26,Brass);
        B.Grid(EFinish::Metal,6,11,false,[&](int32 I,int32 J)->FPoint
        {
            const double U=J/5.-1.;
            const double Arch=1.03-.98*U*U;
            constexpr uint32 Tone[]={0x894929,Brass,Gilt,0xffebad,Brass,Bronze};
            return {{X+U*1.09,1.08+.441*FMath::Sin(I*Tau/10.)*Arch,
                    -.61-Arch*I*.193},Tone[I]};
        });
        B.Rod({{X-1.08,1.28,-.59},{X+1.08,1.28,-.59}},.14,Gilt);
    }
}

static void SealKnot(FBench& B)
{
    // The two linked ovals pass over and under each other. The wrap
    // of blue thread sits at the two points where the links are pinned.
    for(double S:{-1.,1.})
    {
        TArray<FVector> Link;
        for(int32 I=0;I<=36;++I)
        {
            const double A=I*Tau/36.;
            const double U=1.03*S+1.95*FMath::Cos(A),V=1.23*FMath::Sin(A);
            Link.Emplace(.81*U-.586*V,1.697+.39*S*FMath::Sin(A),.586*U+.81*V);
        }
        B.Rod(Link,.268,S<0.?Gilt:0xffd998,EFinish::Metal,8);
        const FVector Pin=S<0.?Link[18]:Link[0];
        B.Rod({{Pin.X,.78,Pin.Z},Pin},.247,Brass,EFinish::Metal,7);
        for(int32 I=-1;I<=1;++I)
        {
            const FVector C=Pin+FVector(-.116*I,0.,.15*I);
            B.Rod({C+FVector(-.28,.018,-.172),C+FVector(-.183,.28,-.08),
                   C+FVector(.12,.29,.09),C+FVector(.24,.015,.165)},.104,
                   I==0?0x72ceee:0x2872bf,EFinish::Enamel,6);
        }
    }
}

static void Seal(FBench& B,FName Id)
{
    SealCase(B,Id);
    if(Id=="fare")Fare(B);
    else if(Id=="balance")SealBalance(B);
    else if(Id=="knot")SealKnot(B);
    else if(Id=="sun")SealSun(B);
    else if(Id=="owl")SealOwl(B);
    else SealTide(B);
}

static void SlungShield(FBench& B,FName Id)
{
    Shield(B,Id);
    // Wrap the centre grip. Both halves of the guige disappear under
    // the mantle at the shoulder line, either side of the neck.
    B.Band(4.8,2.23,3.2,Dark,EFinish::Leather,12);
    for(double S:{-1.,1.})
    {
        const FVector Start(1.28*S,-.6,4.9);
        const FVector End(13.*S-5.,-14.,27.);
        const FVector Axis=End-Start;
        const FVector Wide=FVector(Axis.Z,0.,-Axis.X).GetSafeNormal();
        const FVector Out=FVector::CrossProduct(Axis,Wide).GetSafeNormal();
        B.Grid(EFinish::Leather,9,12,true,[&](int32 I,int32 J)->FPoint
        {
            constexpr double X[]={1.,.94,.81,.72,-.72,-.81,-.94,-1.,-.94,-.8,.8,.94};
            constexpr double Y[]={0.,.22,.29,.23,.23,.29,.22,0.,-.19,-.25,-.25,-.19};
            const double T=I*.125;
            const FVector P=FMath::Lerp(Start,End,T)+Wide*(X[J]*(1.28+.57*T))+Out*Y[J];
            const uint32 C=J==2||J==5?0xc48755u:J>7?Dark:0x703922u;
            return {P,C,.94+.08*FMath::Cos(I*2.58)};
        });
        B.Pin(Start+Axis*.174+Out*.2,.46,Brass,EFinish::Metal,7);
    }
}

void Armour(FBench& B,FName Id)
{
    if(Id=="slingkite"){SlungShield(B,"kite");return;}
    if(Id=="slinground"){SlungShield(B,"roundshield");return;}
    if(Id=="slingbuckler"){SlungShield(B,"buckler");return;}
    if(Id=="helm"||Id=="hood"||Id=="ridge"){Head(B,Id);return;}
    if(Id=="mail"||Id=="leather"||Id=="lamellar"||Id=="linen"||Id=="robe"){Chest(B,Id);return;}
    if(Id=="sun"||Id=="wave"||Id=="owl"||Id=="balance"||Id=="knot"||Id=="fare"){Seal(B,Id);return;}
    Sleeve(B,Id);
}
}

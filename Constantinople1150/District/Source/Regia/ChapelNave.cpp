#include "ChapelNave.h"
#include "ChapelStonework.h"
#include "Components/SpotLightComponent.h"

namespace TheklaNave
{
    using namespace TheklaStone;
    struct FNave : FStonework
    {
        void Pavement();
        void Arcade(int32 Side);
        void Roof();
        void West();
        void Apse();
        void Stair();
        void Lamps();
        void Disturbance();
    };

    void FNave::Pavement()
    {
        // The aisle is laid between fields of fired tiles. Keep the entire
        // walking rectangle uninterrupted, including the inlaid roundels.
        Box(Dark,{-15,0,-8.3},1950,1430,16);
        for(int32 S:{-1,1})
        {
            for(int32 Row=0;Row<12;++Row)
            {
                const double A=S*(212.+42.*Row),B=A+41.1*S;
                for(int32 J=0;J<40;++J)
                {
                    const double L=-959.5+48.*J,R=L+47.1;
                    Face(Clay,{L,A,0},{R,A,0},{R,B,0},{L,B,0},Z,Grain.FRandRange(.49f,.97f));
                }
            }
            for(int32 J=0;J<16;++J)
            {
                const double U=-900.+120.*J;
                Box(White,{U,S*75.,-2.},119.35,149.4,4,Grain.FRandRange(.72f,.94f));
                Box(Green,{U,S*177.,-2.},119.6,53,4);
                Box(Red,{U,S*207.5,-2.},119.6,7.5,4);
                for(double V:{154.,200.})Box(Gold,{U,S*V,0},119.6,2.9,.36);
                const FVector C(U,S*177.,.2);
                for(int32 K:{-1,1})
                {
                    const FVector D=C+X*(30.*K);
                    Face(Red,D-Y*17.,D+X*28.,D+Y*17.,D-X*28.,Z);
                    Face(White,D-Y*11.+Z*.19,D+X*18.+Z*.19,D+Y*11.+Z*.19,D-X*18.+Z*.19,Z);
                }
            }
        }
        for(int32 I=-1;I<=1;++I)
        {
            const FVector C(533.*I,0,.22);
            const double R=I?86.:141.;
            Drum(Green,C-Z*.53,C,R,R,48);
            Ring(Gold,C+Z*.06,X,Y,R*.946,R*.044,.13,48);
            Ring(White,C+Z*.09,X,Y,R*.778,R*.116,.18,48,Turn,true);
            Drum(Red,C,C+Z*.22,R*.745,R*.745,48);
            for(int32 K=0;K<16;++K)
            {
                const double A=Turn*K/16.;
                const FVector D=(X*FMath::Cos(A)+Y*FMath::Sin(A))*R;
                const FVector T=(Z^D)*.078,O=C+Z*.44+D*.456;
                Face(K%2?Chalk:Gold,O-D*.179,O+T,O+D*.236,O-T,Z);
            }
            Ring(Gold,C+Z*.455,X,Y,R*.224,R*.027,.11,32);
            Drum(Green,C+Z*.3,C+Z*.52,R*.219,R*.219,32);
        }
    }

    void FNave::Arcade(int32 Side)
    {
        const FVector Out=-Y*Side;
        // Five deep blind bays support a clerestory of paired lights. The
        // piers stay outside the playable aisle even at their broadest foot.
        Box(Wash,{0,Side*742.,358},1992,64,732);
        Box(Brick,{0,Side*699.,67},1920,23,134,.78);
        Box(Red,{0,Side*683.,65},1920,10,104,.75);
        for(double H:{11.,119.})Box(Chalk,{0,Side*681.,H},1920,21,13);
        for(double H:{129.,455.,472.,698.})
            Box(H==472.?Green:White,{0,Side*676.,H},1920,68,H==472.?17.:9.);
        Box(Brick,{0,Side*694.,586},1920,39,216,.78);
        for(int32 I=0;I<=5;++I)
        {
            const double P=-960.+384.*I;
            const FVector Foot(P,Side*649.,0);
            Box(Brick,{P,Side*684.,202},51,52,401,.83);
            Box(Chalk,Foot+Z*10.,78,78,20);
            Drum(White,Foot+Z*20.,Foot+Z*32.,37.,30.,16);
            Drum(I%2?Green:Red,Foot+Z*32.,Foot+Z*231.,26.,22.5,24);
            for(double H:{34.,224.})
            {
                Drum(Brass,Foot+Z*H,Foot+Z*(H+6.),28.,28.,20);
                Drum(Gilt,Foot+Z*(H+2.),Foot+Z*(H+3.6),28.6,28.6,20);
            }
            Drum(White,Foot+Z*230.,Foot+Z*257.,24.,37.,12);
            for(int32 N=0;N<12;++N)
            {
                const double A=Turn*N/12.;
                const FVector V=X*FMath::Cos(A)+Y*FMath::Sin(A);
                Drum(Chalk,Foot+V*24.+Z*232.,Foot+V*34.+Z*254.,1.8,5.6,6);
            }
            Box(White,Foot+Z*261.,81,81,11);
            Box(Red,Foot+Z*269.,76,73,5);
            if(I==5)continue;
            const double Bay=P+192.;
            const FVector ArchAt(Bay,Side*652.,271.);
            Ring(Arch,ArchAt,X,Z,164,28,67,29,HalfTurn,true);
            Ring(Chalk,ArchAt+Out*31.,X,Z,160,5,10,32,HalfTurn);
            Ring(Red,ArchAt+Out*33.,X,Z,187,4,6,32,HalfTurn);
            // A narrow masonry return fills each spandrel behind the bricks.
            for(int32 J=0;J<26;++J)
            {
                auto End=[&](int32 K)
                {
                    const double A=HalfTurn*K/26.;
                    return ArchAt+X*(187.*FMath::Cos(A))+Z*(187.*FMath::Sin(A))-Out*15.;
                };
                const FVector L=End(J),R=End(J+1);
                Face(Wash,L,R,{R.X,R.Y,462},{L.X,L.Y,462},Out,.81);
            }
            const FVector Seal(Bay,Side*707.,289.);
            Ring(Red,Seal,X,Z,72.,6.,7.,36);
            Ring(Gold,Seal+Out*3.,X,Z,66.,3.,4.,36);
            Drum(Blue,Seal-Out*.4,Seal+Out*2.,66.,66.,36);
            if(I%2==0)Cross(Seal+Out*2.2,X,Z,Out,I==2?54.:44.);
            else
            {
                const FVector Centre=Seal+Out*2.4;
                for(int32 K=0;K<12;++K)
                {
                    const double A=K*Turn/12.;
                    const FVector D=X*FMath::Cos(A)+Z*FMath::Sin(A),T=D^Out;
                    Face(K%2?White:Gold,Centre+D*9.,Centre+D*33.+T*8.,Centre+D*58.,
                         Centre+D*33.-T*8.,Out);
                }
                Drum(Gold,Centre,Centre+Out*3.,10.,9.,12);
            }
            // Round-headed lights set behind thin crossed bars. The windows
            // borrow cold sky colour even when the encounter runs at night.
            for(int32 Pair:{-1,1})
            {
                const FVector Sill(Bay+Pair*63.,Side*671.,496.);
                const FVector Spring=Sill+Z*123.;
                Box(Window,Sill+Z*61.5,84,9,123);
                Drum(Window,Spring-Out*3.,Spring+Out*4.,42.,42.,24);
                for(int32 K:{-1,1})
                {
                    Box(Chalk,Sill+X*(K*49.)+Z*61.,14,37,122);
                    Box(Iron,Sill+X*(K*14.)+Z*80.+Out*6.,2.15,3.,160);
                }
                for(double H:{32.,64.,96.,125.})Box(Brass,Sill+Z*H+Out*7.,86,4,2.8);
                Ring(Arch,Spring+Out*5.,X,Z,42,14,33,15,HalfTurn,true);
                Ring(Chalk,Spring+Out*21.,X,Z,41,4,7,18,HalfTurn);
                Box(White,Sill-Z*6.,116,55,12);
            }
        }
    }

    void FNave::Roof()
    {
        for(int32 S:{-1,1})
        {
            const FVector Eave(0,S*723.,712.),Ridge(0,0,954);
            for(int32 K=0;K<24;++K)
            {
                const FVector A=FMath::Lerp(Eave,Ridge,K/24.);
                const FVector B=FMath::Lerp(Eave,Ridge,(K+1.)/24.);
                Face(Beam,A-X*997.,B-X*997.,B+X*997.,A+X*997.,-Z,Grain.FRandRange(.35f,.69f));
                const FVector L=A-Z*3.;
                Rail(Beam,L-X*997.,L+X*997.,3.,6.,.43);
            }
            for(int32 K=0;K<4;++K)
            {
                const FVector P=FMath::Lerp(Eave,Ridge,K*.25)-Z*9.;
                Rail(Beam,P-X*997.,P+X*997.,22.,24.,.73);
            }
            for(int32 I=0;I<=5;++I)
            {
                const FVector Joint(-960.+384.*I,0,697.);
                const FVector Toe=Joint+Y*(S*682.);
                Rail(Beam,Toe,Joint+Z*226.,24.,28.);
                Rail(Beam,Joint+Z*25.,Joint+FVector(0,S*312.,123.),15.,17.);
                if(S<0)continue;
                Rail(Beam,Joint-Y*708.,Joint+Y*708.,27.,33.);
                Rail(Beam,Joint-Z*14.,Joint+Z*241.,19.,20.);
                for(double L:{-566.,0.,566.})
                {
                    Box(Iron,Joint+Y*L,28,18,35);
                    for(int32 K:{-1,1})Box(Brass,Joint+Y*(L+K*7.),29,2.4,36);
                }
            }
            const FVector End(S*989.,0,708.);
            Face(Brick,End-Y*742.,End+Y*742.,End+Z*258.,End+Z*258.,-X*S,.66);
        }
        Rail(Beam,{-1000,0,935},{1000,0,935},34.,39.);
    }

    void FNave::West()
    {
        // From inside, the street doors show two rows of iron straps,
        // matching pull rings and a fan of glass above the timber lintel.
        Box(Wash,{-1018,0,352},67,1440,729);
        Box(Brick,{-974,0,78},23,1430,156,.78);
        Box(White,{-961,0,147},31,1430,12);
        Box(Dark,{-948,0,126},23,269,252);
        for(int32 I=0;I<14;++I)
        {
            const double L=-120.25+18.5*I;
            Box(Door,{-932,L,126},10.,17.85,252,Grain.FRandRange(.57f,.91f));
        }
        for(int32 S:{-1,1})
        {
            Box(Chalk,{-947,S*147.,126},54,35,252);
            Box(Red,{-918,S*147.,126},5,10,252);
            Box(White,{-943,S*145.,250},65,46,17);
            for(double H:{28.,111.,221.})
            {
                Box(Iron,{-925,S*67.,H},5,120,9);
                for(int32 J=0;J<5;++J)
                {
                    const FVector Rivet(-921,S*(17.+J*25.),H);
                    Drum(Brass,Rivet-X*3.,Rivet+X*2.,2.9,2.25,8);
                }
            }
            const FVector Pull(-924,S*32.,129.);
            Drum(Brass,Pull-X*5.,Pull+X*4.,12.,9.,12);
            Drum(Gilt,Pull+X*4.,Pull+X*10.,5.2,4.,10);
            Ring(Brass,Pull+X*8.-Z*10.,Y,Z,8.7,2.8,3.,20);
            const FVector Seal(-924,S*65.,174.);
            Drum(Green,Seal-X*5.,Seal+X*1.,30.,30.,20);
            Ring(Brass,Seal+X*2.,Y,Z,28.,4.,5.,24);
            Cross(Seal+X*2.,Y,Z,X,23.,Gilt);
            // A broad band of fresh pointing between older brick courses.
            Box(Chalk,{-978,S*453.,450},21,540,15);
            Box(Brick,{-982,S*455.,579},12,532,231,.74);
        }
        const FVector Crown(-946,0,258.);
        Ring(Arch,Crown,Y,Z,129,34,58,25,HalfTurn,true);
        Ring(White,Crown+X*27.,Y,Z,124,7,11,25,HalfTurn);
        Drum(Window,Crown-X*25.,Crown-X*11.,129,129,40);
        Box(White,Crown+X*12.,37,263,13);
        for(int32 K=1;K<12;++K)
        {
            const double Angle=HalfTurn*K/12.;
            const FVector P=Crown+X*8.;
            Rail(Brass,P,P+Y*(129.*FMath::Cos(Angle))+Z*(129.*FMath::Sin(Angle)),4.,5.);
        }
        Ring(Brass,Crown+X*8.,Y,Z,58,5,8,20,HalfTurn);
        const FVector O(-979,0,570);
        Drum(Blue,O-X*6.,O+X*2.,105,105,44);
        Ring(Chalk,O+X*7.,Y,Z,104,17,32,29,Turn,true);
        Ring(Gold,O+X*4.,Y,Z,95,5,8,44);
        Cross(O+X*4.,Y,Z,X,78.);
    }

    void FNave::Apse()
    {
        // A shallow conch, open at the front. Its central roundel tilts
        // toward the nave. The lowest edge clears the stair arch.
        const FVector O(960,0,367.);
        auto Shell=[&](int32 I,int32 J)
        {
            const double A=HalfTurn*.5*I/13.,B=HalfTurn*J/40.;
            return O+X*(211.*FMath::Cos(A))+(Y*FMath::Cos(B)+Z*FMath::Sin(B))*(320.*FMath::Sin(A));
        };
        for(int32 J=0;J<40;++J)
        {
            for(int32 I=0;I<13;++I)
            {
                const FVector A=Shell(I,J),B=Shell(I+1,J),C=Shell(I+1,J+1);
                const EFinish M=I==11||I==9?Blue:Gold;
                Face(M,A,B,C,I?Shell(I,J+1):C,O-B,Grain.FRandRange(.87f,1.f));
            }
            const FVector A=Shell(13,J),B=Shell(13,J+1);
            Face(Wash,A,B,{960,B.Y,715},{960,A.Y,715},-X);
        }
        Box(White,{1061,0,362},242,659,13);
        Ring(Arch,O,Y,Z,322,42,57,45,HalfTurn,true);
        Ring(White,O-X*26.,Y,Z,317,10,18,42,HalfTurn);
        Ring(Red,O-X*29.,Y,Z,353,9,10,43,HalfTurn);
        const FVector Halo(1081,0,521),Up(-.3846153846,0,.9230769231),Front=Up^Y;
        Drum(Blue,Halo-Front*10.,Halo,132,132,56);
        Ring(Gold,Halo+Front,Y,Up,124,10,9,56);
        Ring(Red,Halo+Front*3.,Y,Up,117,6,6,56);
        Cross(Halo+Front*1.6,Y,Up,Front,95.);
        for(int32 K=0;K<24;++K)
        {
            const double A=Turn*(K+.5)/24.;
            const FVector D=Y*FMath::Cos(A)+Up*FMath::Sin(A);
            const FVector T=D^Front,C=Halo+D*108.+Front*2.;
            Face(Gold,C-D*5.,C+T*3.,C+D*5.,C-T*3.,Front);
        }
        for(int32 S:{-1,1})
        {
            Box(Wash,{984,S*520.,535},48,400,360);
            Box(Brick,{998,S*419.6,179},63,617.2,358,.84);
            Box(White,{951,S*421.,83},31,613,166);
            Box(Green,{953,S*443.,267},28,535,182,.73);
            for(double H:{15.,92.,348.})Box(H==92.?Red:Chalk,{942,S*433.,H},39,561,14);
            for(double J:{166.,364.,535.})
            {
                const FVector A(935,S*J,0);
                Box(White,A+Z*13.,52,52,26);
                Drum(Chalk,A+Z*26.,A+Z*40.,23.,17.,12);
                Drum(White,A+Z*40.,A+Z*307.,17.,14.,20);
                Drum(Chalk,A+Z*307.,A+Z*333.,14.,24.,12);
                Box(White,A+Z*338.,53,52,13.);
                for(double H:{39.,98.,301.})Drum(Brass,A+Z*H,A+Z*(H+6.),18.,18.,18);
            }
            // Keep the two source paintings uncropped at their native 2:3.
            const FVector Panel(925,S*265.,109.);
            Box(Beam,Panel+X*9.+Z*102.,17,150,223);
            Face(S<0?Michael:Gabriel,Panel-Y*68.,Panel+Y*68.,Panel+Y*68.+Z*204.,
                Panel-Y*68.+Z*204.,-X);
            for(int32 K:{-1,1})
            {
                Box(Gilt,Panel-X*2.+Y*(70.*K)+Z*102.,5,4.8,211.);
                Box(Brass,Panel-X*2.+Z*(102.+K*105.),6,146.,6.);
            }
            for(double J:{265.,449.})
            {
                const FVector Field(934,S*J,53.);
                Box(Red,Field,5.,122.,59.);
                Face(White,Field-X*3.-Z*26.,Field-X*3.+Y*54.,Field-X*3.+Z*26.,Field-X*3.-Y*54.,-X);
                Cross(Field-X*4.,Y,Z,-X,19.,Green);
            }
            for(int32 I=0;I<6;++I)
            {
                const FVector Base(931,S*(385.+I*25.),103.);
                Drum(Brass,Base,Base+Z*230.,3.,3.,10);
                for(double H:{24.,179.})Drum(Gilt,Base+Z*H,Base+Z*(H+13.),6.,5.,8);
            }
        }
    }

    void FNave::Stair()
    {
        // Matches the other end of the descent. Clear width 220, spring
        // 235 and crown 345 above the sill. The real transfer is scripted.
        const FVector O(960,0,235);
        Box(White,{937,0,.2},46,221,4);
        Box(Brass,{954,0,2.3},7,220,.65);
        for(int32 S:{-1,1})
        {
            Box(Chalk,{947,S*128.,117.5},50,36,235);
            Box(Brass,{920,S*119.,117.5},6,8,235);
            Box(White,{944,S*130.4,231},59,40,13);
            Box(Brick,{1184,S*132.5,14},448,44,458,.78);
            // Bronze rails following the actual slope, fixed by wall pegs.
            const FVector A(986,S*97.,84.),B(1370,S*97.,-108.);
            Drum(Brass,A,B,4.,4.);
            for(int32 J=0;J<=4;++J)
            {
                const FVector P=FMath::Lerp(A,B,J*.25);
                Drum(Iron,P,P+Y*(S*16.),2.9,2.9,8);
            }
        }
        Ring(Arch,O,Y,Z,110,33,53,29,HalfTurn,true);
        Ring(Gold,O-X*29.,Y,Z,110,5.,8.,36,HalfTurn);
        Ring(Chalk,O-X*26.,Y,Z,139,6.,12.,36,HalfTurn);
        const FVector Fall(448,0,-224.);
        auto Soffit=[&](int32 J)
        {
            const double A=HalfTurn*J/28.;
            return O+(Y*FMath::Cos(A)+Z*FMath::Sin(A))*111.;
        };
        for(int32 J=0;J<28;++J)
        {
            const FVector P=Soffit(J),Q=Soffit(J+1);
            // Return the two outer edges into the screen. The brick backing
            // stands 6.5 cm behind this face and is visible at oblique angles.
            Face(Wash,P,Q,{960,J==27?-135.:Q.Y,361},{960,J==0?135.:P.Y,361},-X);
            // Unroll the brick courses continuously over the barrel.
            auto& Vertices=Parts[Brick].ProcVertexBuffer;
            const int32 Start=Vertices.Num();
            Face(Brick,P,Q,Q+Fall,P+Fall,O-P,.64);
            for(int32 K=0;K<4;++K)
            {
                auto& Corner=Vertices[Start+K];
                const FVector Across=(Q-P).GetSafeNormal();
                Corner.Tangent=FProcMeshTangent(Across,((Corner.Normal^Across)|Fall)<0.);
                Corner.UV0=FVector2D((J+(K==1||K==2))*111.*HalfTurn/(28.*Swatches[Brick].U),
                    K<2?0.:Fall.Size()/Swatches[Brick].V);
            }
        }
        for(int32 I=1;I<=14;++I)
        {
            const FVector A(928.+I*32.,0,-16.*I);
            Box(Chalk,A+X*16.-Z*10.,32.,221.4,20.,.87-.029*I);
            Box(White,A+X*3.-Z*2.,6.5,221.4,5.,.99-.025*I);
            if(I%5==0)Ring(Arch,O+X*(I*32.)-Z*(I*16.),Y,Z,100.,15.,30.,21,HalfTurn,true);
        }
        Box(Dark,{1418,0,-48},22,249,368);
        // A single votive survives at the turn, out of reach of the draught.
        Box(Chalk,{1340,93,-61},42,39,8.,.55);
        Drum(Brass,{1340,91,-58},{1340,91,-47},6.,11.,10);
        Drum(Flame,{1340,91,-47},{1341,91,-36},2.6,.2,8);
    }

    void FNave::Lamps()
    {
        auto Oil=[&](FVector P,double Scale)
        {
            Drum(Brass,P-Z*(10.*Scale),P,2.*Scale,8.5*Scale,10);
            Drum(Gilt,P,P+Z*(1.8*Scale),9.1*Scale,9.1*Scale,10);
            Drum(Dark,P+Z*(1.8*Scale),P+Z*(2.1*Scale),7.7*Scale,7.4*Scale,10);
            Drum(Flame,P+Z*(2.*Scale),P+Z*(6.*Scale),1.5*Scale,3.1*Scale,7);
            Drum(Flame,P+Z*(6.*Scale),P+(Z*14.+X*1.9)*Scale,3.1*Scale,.24*Scale,7);
        };
        // The suspension clears the apse sightline from the west doors.
        const FVector Hub(-192,0,488);
        Drum(Brass,Hub-Z*21.,Hub+Z*18.,9.,16.,16);
        Ring(Brass,Hub,X,Y,67.,15.,7.,40);
        Ring(Gilt,Hub-Z*3.,X,Y,81.,3.,4.,40);
        Ring(Gilt,Hub+Z*3.,X,Y,65.,3.,4.,40);
        for(int32 I=0;I<12;++I)
        {
            const double A=Turn*I/12.;
            const FVector D=X*FMath::Cos(A)+Y*FMath::Sin(A);
            Oil(Hub+D*75.+Z*11.,1.25);
            Rail(Brass,Hub,Hub+D*72.,6.,4.);
            if(I%3==0)Drum(Brass,Hub+D*68.,Hub+Z*137.,1.3,1.3,7);
        }
        Drum(Brass,Hub+Z*134.,Hub+Z*198.,2.,2.,8);
        Drum(Gilt,Hub+Z*130.,Hub+Z*148.,11.,4.,12);
        for(int32 S:{-1,1})
        {
            const FVector Stand(924,S*442.,148.);
            Box(White,Stand+X*13.,50,136,9);
            for(int32 I=-2;I<=2;++I)
            {
                const FVector A=Stand+Y*(23.*I)+Z*4.;
                const double H=55.-FMath::Abs(I)*13.;
                Drum(Brass,A,A+Z*8.,9.,4.,10);
                Drum(Gilt,A+Z*8.,A+Z*H,2.,3.,8);
                Oil(A+Z*(H+8.),1.);
            }
            for(double L:{-384.,384.})
            {
                const FVector Table(L,655.*S,0);
                Box(Chalk,Table+Z*9.,115,58,18);
                Box(Green,Table+Z*51.,96,45,71);
                Box(White,Table+Z*90.,128,62,12);
                for(int32 I=-2;I<=2;++I)
                {
                    const FVector A=Table+X*(I*22.)+Z*95.;
                    const double H=Grain.FRandRange(19.f,48.f);
                    Drum(Brass,A,A+Z*6.,9.,5.,8);
                    Drum(Chalk,A+Z*6.,A+Z*H,4.9,4.3,10);
                    Oil(A+Z*(H+5.),.73);
                }
            }
        }
    }

    void FNave::Disturbance()
    {
        // A torn winding cloth caught on the south screen. Pleats carry
        // down the hanging part and open out where the hem meets the tiles.
        auto Fold=[](int32 I,int32 J)
        {
            const double U=I/18.,V=J/18.;
            const double Wave=FMath::Sin(U*28.+V*3.);
            const double Edge=J==18?FMath::Abs(FMath::Sin(I*31.))*7.:0.;
            return FVector(917.-V*11.-FMath::Max(0.,V-.53)*227.+Wave*5.+Edge,
                450.+(U-.5)*(51.+V*73.)+V*42.,3.5+FMath::Max(0.,.53-V)*280.+Wave*2.1);
        };
        for(int32 I=0;I<18;++I)for(int32 J=0;J<18;++J)
            Face(Cloth,Fold(I,J),Fold(I+1,J),Fold(I+1,J+1),Fold(I,J+1),Z-X,.61+.12*FMath::Sin(double(I)));

        // The hasp and the end of a snapped chain still lie together.
        FVector Last(910,-152.,4.);
        for(int32 I=1;I<=24;++I)
        {
            const FVector Next(910.-10.*I,-152.-I*4.+21.*FMath::Sin(.23*I),4.);
            const FVector Axis=(Next-Last).GetSafeNormal(),Across=Axis^Z;
            const FVector Tilt=Across*.77+Z*(I%2?.638:-.638);
            Ring(Iron,(Last+Next)*.5,Axis*1.26,Tilt,5.05,1.9,1.62,12);
            Last=Next;
        }
        Box(Brass,Last-X*13.,25,17,6);
        Ring(Iron,Last-X*27.,X,Y,7.,3.,3.,14);
        Box(Dark,Last-X*13.+Z*3.2,8.,3.,.8);

        // Earth below the sill, dragged across the white pavement. Four
        // separate furrows lead back from each palm to the open stair.
        for(int32 I=0;I<4;++I)
        {
            const double S=(I%2)?1.:-1.;
            const FVector Palm(872.-I*64.,S*(43.+I*4.),.98);
            const FVector D(-.948,.318*S,0),Across=Z^D;
            Drum(Red,Palm-Z*.5,Palm,5.2,5.6,9,.29);
            const FVector Thumb=Palm+D*4.+Across*(7.2*S);
            Drum(Red,Thumb-Z*.4,Thumb,1.9,1.6,7,.22);
            for(int32 K=0;K<4;++K)
            {
                const FVector Root=Palm+Across*((K-1.5)*2.9);
                const FVector Tip=Root+D*Grain.FRandRange(8.f,14.f)+Across*(K-1.5);
                const FVector End=Root-D*Grain.FRandRange(24.f,59.f)+Z*.13;
                Face(Red,Tip-Across,Tip+Across,End+Across*.18,End-Across*.18,Z,.23);
            }
            for(int32 K=0;K<12;++K)
            {
                const FVector P=Palm+Across*Grain.FRandRange(-16.f,16.f)+D*Grain.FRandRange(-46.f,4.f);
                const double R=Grain.FRandRange(.48f,2.1f);
                Drum(Arch,P-Z*.38,P+Z*.25,R,.79*R,5,.33);
            }
        }
    }

    struct FSource
    {
        FVector At;
        FLinearColor Colour;
        float Candelas,Radius,Size,Flicker;
        FVector Aim=FVector::ZeroVector;
        float Cone=0.f;
        bool Shadow=false;
    };
    const FLinearColor Amber(1.f,.493f,.178f),Sky(.62f,.766f,1.f);
    const FSource Sources[]={
        {{-192,0,444},Amber,86.f,1060.f,54.f,.045f},
        {{-384,-586,166},Amber,12.f,381.f,27.f,.081f},
        {{-384, 586,166},Amber,13.f,381.f,27.f,.055f},
        {{ 384,-586,166},Amber,11.f,381.f,27.f,.087f},
        {{ 384, 586,166},Amber,12.f,381.f,27.f,.093f},
        {{ 840,-319,229},Amber,19.f,440.f,32.f,.061f},
        {{ 840, 319,229},Amber,19.f,440.f,32.f,.07f},
        {{-748,105,294},Sky,29.f,685.f,74.f,0.f},
        // High side light picks out the broken chain. Only the central
        // shaft casts dynamic shadows across the party and the pavement.
        {{-732,634,588},Sky,695.f,1520.f,34.f,0.f,{-819,-165,0},17.f},
        {{  42,634,588},Sky,850.f,1520.f,36.f,0.f,{ -45,-165,0},19.f,true},
        {{ 769,634,588},Sky,720.f,1520.f,34.f,0.f,{ 682,-165,0},17.f},
        {{ 340,-64,502},{1.f,.832f,.576f},246.f,1125.f,68.f,0.f,{1060,0,375},41.f},
        {{1340,69,-34},Amber,2.7f,165.f,9.f,.12f},
        {{1093,0,112},{.164f,.654f,.91f},16.f,447.f,30.f,.08f}
    };
}

bool FChapelNave::Begin(AActor& Owner,const FVector& Centre)
{
    using namespace TheklaNave;
    Release();
    if(!Owner.GetWorld()||Centre.ContainsNaN())return false;
    auto* Mesh=FStonework::Prepare(Owner,Centre);
    Fabric=Mesh;
    FNave B;
    B.Pavement();
    B.Arcade(-1);
    B.Arcade(1);
    B.Roof();
    B.West();
    B.Apse();
    B.Stair();
    B.Lamps();
    B.Disturbance();
    if(!B.Install(*Mesh)){Release();return false;}
    Mesh->RegisterComponent();
    for(const auto& Source:Sources)
    {
        UPointLightComponent* L=nullptr;
        if(Source.Cone>0.f)
        {
            auto* Spot=NewObject<USpotLightComponent>(&Owner,NAME_None,RF_Transient);
            Spot->SetOuterConeAngle(Source.Cone);
            Spot->SetInnerConeAngle(Source.Cone*.47f);
            Spot->SetWorldRotation((Source.Aim-Source.At).Rotation());
            L=Spot;
        }
        else L=NewObject<UPointLightComponent>(&Owner,NAME_None,RF_Transient);
        L->SetMobility(EComponentMobility::Movable);
        L->SetIntensityUnits(ELightUnits::Candelas);
        L->SetAttenuationRadius(Source.Radius);
        L->SetSourceRadius(Source.Size);
        L->SetCastShadows(Source.Shadow);
        L->SetLightColor(Source.Colour,false);
        L->SetIndirectLightingIntensity(0.f);
        L->SetVolumetricScatteringIntensity(Source.Cone>0.f&&Source.Cone<30.f?2.1f:.12f);
        L->SetIntensity(Source.Candelas);
        L->SetWorldLocation(Centre+Source.At);
        L->RegisterComponent();
        Lights.Add(L);
    }
    if(!Ready()){Release();return false;}
    return true;
}

void FChapelNave::Advance(float Seconds,int32 Phase)
{
    for(int32 I=0;I<Lights.Num();++I)
    {
        const auto& Source=TheklaNave::Sources[I];
        if(!Source.Flicker)continue;
        if(auto* L=Lights[I].Get())
        {
            const float Wave=.64f*FMath::Sin(6.7f*Seconds+I*2.1f)+.36f*FMath::Sin(14.1f*Seconds-I*.9f);
            const float Breath=Phase==2&&I==Lights.Num()-1?1.47f+.18f*FMath::Sin(2.9f*Seconds):1.f;
            L->SetIntensity(Source.Candelas*Breath*(1.f+Source.Flicker*Wave));
        }
    }
}

bool FChapelNave::Ready() const
{
    const auto* Mesh=Fabric.Get();
    return Mesh&&Mesh->IsRegistered()&&Mesh->GetNumSections()==TheklaNave::FinishCount&&
        Lights.Num()==UE_ARRAY_COUNT(TheklaNave::Sources);
}

void FChapelNave::Release()
{
    for(auto& Weak:Lights)if(auto* L=Weak.Get())L->DestroyComponent();
    Lights.Reset();
    if(auto* Mesh=Fabric.Get())Mesh->DestroyComponent();
    Fabric.Reset();
}

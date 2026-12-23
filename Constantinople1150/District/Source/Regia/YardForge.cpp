#include "YardForge.h"
#include "YardForgeTools.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshSocket.h"
#include "GameFramework/Actor.h"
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

// Each flat of a blade has its own normals at the arris. This keeps
// light on the honed edge when the neighbouring fuller is in shadow.
template<class TPoint>
static void Facets(FBench& B,EFinish Finish,int32 Rows,int32 Sides,TPoint Point)
{
    for(int32 Side=0;Side<Sides;++Side)
        B.Grid(Finish,Rows,2,false,[&](int32 I,int32 J)->FPoint
        {
            return Point(I,(J+Side)%Sides,Side);
        });
}

// Overlaid leather with a raised lip at the winding edge. The lip runs
// just outside the grip cylinder and returns beneath the two collars.
static void Grip(FBench& B,double From,double To,double Radius,int32 Turns,uint32 Hide,uint32 Edge)
{
    B.Grid(EFinish::Leather,7,20,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double R[]={.92,.98,1.,.991,1.,.98,.92};
        constexpr double T[]={0.,.037,.145,.5,.855,.963,1.};
        const double A=Tau*J/20.;
        return {{-Radius*R[I]*FMath::Sin(A),Radius*R[I]*FMath::Cos(A),From+T[I]*(To-From)},
            Hide,.85+.11*FMath::Cos(A*5.+I)+.09*FMath::Cos(A*3.-.31*I)};
    });
    const int32 Steps=Turns*14;
    B.Grid(EFinish::Leather,Steps+1,4,false,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Lift[]={-.1,.078,.096,-.1};
        constexpr double Side[]={.18,.08,-.028,-.145};
        const double A=I*Tau/14.;
        const double R=Radius+Lift[J];
        const double Z=From+.154+I*(To-From-.308)/Steps+Side[J];
        return {{R*FMath::Cos(A),R*FMath::Sin(A),Z},J==1?Edge:Hide,.92+.08*FMath::Cos(.64*I)};
    });
}

// A long grain that follows the turned shaft and fades under the socket.
static void Timber(FBench& B,const TArray<FRow>& Rows)
{
    B.Grid(EFinish::Timber,Rows.Num(),32,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& R=Rows[I];
        const double A=Tau*J/32.,T=R.Height;
        const double Drift=.043*FMath::Sin(T*.154)+.027*FMath::Sin(T*.34+A*2.);
        const double Phase=A+Drift;
        const double Shade=.83+.14*FMath::Cos(Phase*8.)+.115*FMath::Sin(Phase*15.+.18*T)
            +.072*FMath::Sin(Phase*4.-.016*T);
        return {{-R.Radius*FMath::Sin(A),R.Depth*FMath::Cos(A),T},R.Dye,Shade};
    });
}

// Paired bezels face outwards along local X on the two sides of the hilt.
static void Bezel(FBench& B,double Z,double Seat,double YRadius,double ZRadius,
                  int32 Sides,uint32 Rim,uint32 Stone,EFinish Finish)
{
    for(double S:{-1.,1.})
    {
        auto Point=[&](int32 J,double D,double R)
        {
            const double A=Tau*J/Sides;
            return FVector(S*(Seat+D),YRadius*R*FMath::Sin(A),Z-S*ZRadius*R*FMath::Cos(A));
        };
        B.Grid(EFinish::Metal,5,Sides,true,[&](int32 I,int32 J)->FPoint
        {
            constexpr double D[]={-.61,-.21,.03,.13,.06};
            constexpr double R[]={.9,1.,.98,.88,.738};
            return {Point(J,D[I],R[I]),I<2?Bronze:Rim};
        });
        Facets(B,Finish,4,Sides,[&](int32 I,int32 J,int32 K)->FPoint
        {
            constexpr double D[]={-.05,.19,.34,.35};
            constexpr double R[]={.81,.66,.38,.003};
            return {Point(J,D[I],R[I]),Stone,.67+.08*(K%4)+.072*I};
        });
    }
}

static void Pommel(FBench& B,bool Long,bool Fire)
{
    const double End=Long?-32.1:-7.1;
    const uint32 Binding=Long?0x345069:Fire?Wine:0x5a3226;
    Grip(B,End,5.6,1.61,Long?31:12,Binding,Long?0x7993a1:Fire?0xb76442:0x985537);
    for(double Z:{End,5.6})
    {
        B.Band(Z,1.93,1.05,Long?Iron:Bronze,EFinish::Metal,16);
        B.Band(Z,1.97,.46,Fire?0xc66938:Brass,EFinish::Metal,16);
    }
    if(Long)
    {
        // Long grip with a waist between the hands and a lobed steel cap.
        for(double Z:{-18.9,-8.6})B.Band(Z,1.85,.56,Brass,EFinish::Metal,16);
        Facets(B,EFinish::Metal,7,16,[&](int32 I,int32 J,int32 K)->FPoint
        {
            constexpr double D[]={-7.8,-7.1,-6.1,-4.5,-3.76,-2.,0.};
            constexpr double R[]={.18,1.44,2.25,2.63,2.63,2.17,1.5};
            const double A=J*Tau/16.,U=R[I]*(J%2?.87:1.);
            return {{U*FMath::Cos(A),U*FMath::Sin(A),End+D[I]},I==3?Brass:K%2?0x8998a4:Steel};
        });
        B.Band(End-4.28,2.68,.46,Gilt,EFinish::Metal,16);
        B.Band(End-1.02,1.97,.44,Brass,EFinish::Metal,16);
        return;
    }
    const double Z=End-3.1;
    const int32 Sides=Fire?8:24;
    B.Grid(EFinish::Metal,10,Sides,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double X[]={-1.86,-1.79,-1.31,-.92,-.63,.63,.92,1.31,1.79,1.86};
        constexpr double R[]={.02,2.68,3.08,3.32,3.32,3.32,3.32,3.08,2.68,.02};
        const double A=J*Tau/Sides+(Fire?UE_DOUBLE_PI/8.:0.);
        const double D=R[I]*(Fire?1.047:1.);
        const bool Trim=I==3||I==6;
        return {{X[I],D*FMath::Cos(A),Z+D*FMath::Sin(A)},Trim?Brass:Fire?Ebony:I==4||I==5?Iron:Bronze};
    });
    Bezel(B,Z,1.98,1.62,1.62,Fire?4:12,Brass,Fire?0xff9946:Wine,Fire?EFinish::Ember:EFinish::Enamel);
    for(double Sign:{-1.,1.})for(int32 I=0;I<8;++I)
    {
        const double A=Tau*I/8.+UE_DOUBLE_PI/8.;
        B.Stud({1.82*Sign,2.14*FMath::Cos(A),Z+2.14*FMath::Sin(A)},{.18,.29,.29},Gilt,EFinish::Metal,6);
    }
}

static void Blade(FBench& B,double Tip,bool Long,bool Fire)
{
    const double Width=Long?2.9:Fire?3.6:2.7;
    const uint32 Core=Fire?0x302432:Long?0x657585:0x5b646e;
    const uint32 Face=Fire?0x4c4859:Long?0x99a9b7:0xacb4ba;
    const uint32 Edge=Fire?0xc87a53:Bright;
    struct FBevel {double T,R;uint32 Dye;};
    TArray<FBevel> P={{-1.,0.,Edge},{-.884,.35,Face},{-.575,.967,Steel},{-.49,1.,Core},{-.37,.57,Core}};
    if(Long)P.Append({{-.226,.56,Core},{-.14,.982,Face},{0.,1.07,Face},{.14,.982,Core},{.226,.56,Core}});
    else P.Add({0.,Fire?.76:.495,Core});
    P.Append({{.37,.57,Core},{.49,1.,Steel},{.575,.967,Face},{.884,.35,Edge},{1.,0.,Edge}});
    const double Z[]={6.75,10.4,13.,16.5,Tip*.29,Tip*.43,Tip*.61,Tip*.72,Tip*.825,Tip*.933,Tip};
    constexpr double W[]={1.,1.,.985,.978,.953,.9,.799,.708,.616,.406,.006};
    constexpr double D[]={1.,1.,1.,.969,.914,.867,.812,.75,.63,.466,.012};
    constexpr double Fuller[]={0.,0.,.14,.65,1.,1.,1.,.73,.2,0.,0.};
    const int32 Half=P.Num()-1;
    Facets(B,EFinish::Metal,UE_ARRAY_COUNT(Z),Half*2,[&](int32 I,int32 J,int32 Side)->FPoint
    {
        const auto& Q=P[J%Half];
        const double S=J<Half?1.:-1.;
        const double X=FMath::Lerp(1.-FMath::Abs(Q.T),Q.R,Fuller[I]);
        uint32 Colour=P[Side%Half].Dye;
        if(Colour==Core&&Fuller[I]<.15)Colour=Face;
        if(Fire&&Colour==Steel)Colour=0x8e5141;
        return {{S*.57*X*D[I],S*Width*W[I]*Q.T,Z[I]},Colour,.92+.055*FMath::Cos(.66*I+.32*Side)};
    });
    for(double S:{-1.,1.})
    {
        if(!Fire)
        {
            // A gilt lozenge at the forte and short inlaid wire in the fuller.
            for(double Y:{-1.,1.})
            {
                B.Rod({{S*.606,0.,10.1},{S*.47,Y*.72,12.4},
                    {S*.47,Y*.7,13.8},{S*(Long?.63:.386),0.,16.74}},.087,Brass,EFinish::Metal,6);
                if(Long)B.Rod({{S*.442,Y*.8,16.5},{S*.321,Y*.726,30.},
                    {S*.302,Y*.648,44.},{S*.273,Y*.572,55.7}},0.,Brass,EFinish::Metal,5,{.11,.085,.078,.012});
            }
            if(!Long)B.Rod({{S*.337,0.,16.8},{S*.275,0.,26.},{S*.246,0.,37.},
                {S*.24,0.,52.}},0.,Gilt,EFinish::Metal,5,{.114,.084,.061,.014});
            continue;
        }
        // A seam of coals in the channel. Keep the two cutting flats dark
        // enough for the edges of the sword to read in the spell bloom.
        TArray<FVector> Seam;
        TArray<double> Weight;
        for(int32 I=0;I<=32;++I)
        {
            const double T=I/32.;
            const double V=.144*FMath::Sin(I*1.465+.1);
            const double At=9.1+74.*T;
            int32 K=0;
            while(K+2<int32(UE_ARRAY_COUNT(Z))&&Z[K+1]<At)++K;
            const double U=(At-Z[K])/(Z[K+1]-Z[K]);
            const double HalfWidth=Width*FMath::Lerp(W[K],W[K+1],U);
            auto Skin=[&](int32 Row)
            {
                const double Profile=FMath::Lerp(1.-FMath::Abs(V),.76-.19*FMath::Abs(V)/.37,Fuller[Row]);
                return .57*D[Row]*Profile;
            };
            // Embed the seam as the fuller runs out into the point.
            const double X=FMath::Lerp(Skin(K),Skin(K+1),U);
            Seam.Emplace(S*X,HalfWidth*V,At);
            Weight.Add((.262+.084*FMath::Cos(I*2.8))*(1.-T)+.036);
        }
        B.Rod(Seam,0.,0xffb950,EFinish::Ember,6,Weight);
        for(int32 I:{3,6,10,15,19})
        {
            const auto& P0=Seam[I];
            const double Dir=I==6||I==15?-1.:1.;
            B.Rod({P0,{S*.46,Dir,P0.Z+1.25},{S*.51,Dir*1.32,P0.Z+3.16},
                  {S*.42,Dir*(2.72-.037*I),P0.Z+5.04}},0.,0xff7f23,EFinish::Ember,5,{.16,.103,.089,.014});
        }
    }
}

static void Sword(FBench& B,FName Id,bool Sheathed=false)
{
    const bool Long=Id=="longsword",Fire=Id=="emberblade";
    Pommel(B,Long,Fire);
    if(!Sheathed)Blade(B,Length(Id),Long,Fire);
    // The short guards turn away from the supporting wrist so the
    // inner quillon clears the round shield when the block is tucked.
    const double Span=Long?17.8:Fire?11.25:8.34;
    const double Sweep=Long?0.:Fire?2.31:1.86;
    const uint32 BronzeWork=Fire?0xd47940:Long?Brass:0xbd854a;
    for(double Sign:{-1.,1.})
    {
        // Flatten the guard along its sides, widen the swept ends and
        // hammer a narrow wire into the underside of each quillon.
        auto Bar=[&](double T,double X,double Height)
        {
            const double Curl=Fire?8.4*T*T:Long?-3.09*T*T:1.64*FMath::Sin(T*3.12)-1.46*T*T;
            const double Flare=FMath::Square(FMath::Clamp((T-.7)/.3,0.,1.));
            const double Radius=2.31-2.64*T+1.05*T*T+.69*Flare;
            return FVector(X*(Radius*.64+.204)-Sign*Sweep*T*T,Span*T*Sign,7.4+Curl+Radius*Height);
        };
        Facets(B,EFinish::Metal,11,8,[&](int32 I,int32 J,int32 K)->FPoint
        {
            const double A=Tau*(J+.5)/8.;
            const double T=I*.1;
            const bool Edge=K==1||K==5;
            const uint32 C=Edge?BronzeWork:Fire?Ebony:Long?0x657282:Bronze;
            return {Bar(T,FMath::Cos(A),-Sign*FMath::Sin(A)),C,K%2?.89:1.12};
        });
        for(double S:{-1.,1.})
        {
            TArray<FVector> Edge;
            for(int32 J=0;J<=9;++J)Edge.Add(Bar(.092+.095*J,.934*S,.07));
            B.Rod(Edge,.098,Long?Steel:Brass,EFinish::Metal,5);
        }
        B.Stud(Bar(1.,0.,0.),{Long?1.186:1.15,Long?1.21:1.014,1.564},
            Long?Steel:BronzeWork,EFinish::Metal,10);
        if(Fire)
        {
            B.Rod({{0.,0.,7.8},{0.,Sign*3.5,10.7},{0.,Sign*5.,13.9},{0.,Sign*6.1,18.6},
                {0.,Sign*5.4,21.5}},0.,BronzeWork,EFinish::Metal,8,{1.67,1.43,1.17,.61,.016});
            B.Rod({Bar(.664,0.,0.),{-Sign*1.07,Sign*7.63,12.54},{-.932*Sign,Sign*8.23,15.7}},
                0.,0x9e542e,EFinish::Metal,7,{.94,.63,.018});
            B.Pin({0.,Sign*5.51,16.},.99,0xff9521,EFinish::Ember);
        }
    }
    B.Stud({0.,0.,7.49},{2.22,Long?4.29:3.88,2.35},Fire?Ebony:Long?Iron:Bronze,EFinish::Metal,14);
    Bezel(B,7.69,2.36,Long?2.69:2.01,Long?1.65:2.23,Long?4:Fire?6:10,
          Gilt,Fire?0xffae31:Long?0x23617a:Wine,Fire?EFinish::Ember:EFinish::Enamel);
}

static void Handle(FBench& B,double End,bool Heavy)
{
    const uint32 Grain=Heavy?0x6e3d2c:0x99542d;
    const uint32 Light=Heavy?0x955539:0xd89e5b;
    Timber(B,{{-11.9,1.2,Grain},{-9.9,1.9,Grain},{-6.,1.49,Grain},{8.1,1.48,Grain},
        {11.4,1.643,Light},{19.7,1.58,Light},{End*.47,1.629,Grain},
        {End*.69,1.604,Light},{End*.8,1.71,Grain},{End*.89,1.81,Light},{End,1.92,Grain}});
    Grip(B,-8.6,9.1,1.65,16,Heavy?0x382231:Dark,Heavy?0x845149:Russet);
    for(double Z:{-9.6,9.3})B.Band(Z,2.,.9,Heavy?Steel:Brass,EFinish::Metal,16);
    B.Turn({{-13.5,.4,Iron},{-12.8,1.8,Steel},{-11.2,2.1,Iron},{-9.8,1.9,Iron}},EFinish::Metal,16);
    B.Band(-11.4,2.2,.5,Brass,EFinish::Metal,16);
    B.Band(10.16,1.84,.35,Heavy?Brass:Bronze,EFinish::Metal,16);
}

static void Axe(FBench& B,double H)
{
    Handle(B,H+3.9,false);
    // The eye and two tapered socket straps are tied to the haft. Keep
    // the toe, heel and the live edge on the existing contact envelope.
    B.Turn({{H-10.5,1.85,Iron},{H-6.7,2.32,Iron},{H+4.7,2.5,Iron},{H+6.2,2.3,Steel},{H+6.5,.6,Iron}},
        EFinish::Metal,16);
    struct FBit {double Y,Lo,Hi,Half;uint32 C;};
    constexpr FBit Rows[]={
        {-7.5,-2.6,2.9,2.1,Bright},{-6.91,-2.47,2.77,2.,Steel},{-6.37,-2.41,2.68,1.78,Iron},
        {-3.86,-2.1,2.46,1.68,Iron},{-1.4,-4.2,4.1,2.1,Iron},{2.4,-4.3,4.1,2.2,Iron},
        {5.2,-3.5,4.3,1.9,0x797d81},{7.,-4.11,4.61,1.58,0x747c82},{8.2,-6.1,5.1,1.31,0x737b84},
        {9.6,-11.2,6.2,1.,0x626b75},{10.2,-15.5,6.4,.925,0x606770},{10.9,-16.7,6.6,.842,0x5d666d},
        {12.4,-15.94,6.96,.776,0x707883},{12.76,-15.6,7.,.69,0x5c626f},{13.21,-15.17,7.15,.669,0x838d97},
        {14.6,-14.3,7.6,.56,Steel},{15.7,-13.9,7.9,.296,Bright},{17.1,-13.3,8.3,.022,Bright}};
    auto Surface=[&](int32 I,double Sign,double T)
    {
        const auto& R=Rows[I];
        const double Edge=FMath::Max(0.,R.Y-5.);
        return FVector(Sign*R.Half*(.96-.14*FMath::Cos(Tau*T)),
            R.Y+Edge*.19*FMath::Sin(UE_DOUBLE_PI*T),H+R.Lo+(R.Hi-R.Lo)*T);
    };
    for(double S:{-1.,1.})
    {
        // Split the broad flat and edge bevel for two distinct specular bands.
        for(int32 First:{0,15})
            B.Grid(EFinish::Metal,First?3:16,17,false,[&](int32 I,int32 J)->FPoint
            {
                const int32 K=I+First;
                return {Surface(K,S,S>0.?1.-J/16.:J/16.),Rows[K].C,
                        .95+.04*FMath::Cos(.72*J)+.05*FMath::Cos(1.61*K+.6*J)};
            });
        B.Grid(EFinish::Metal,UE_ARRAY_COUNT(Rows),2,false,[&](int32 I,int32 J)->FPoint
        {
            return {Surface(I,J==0?S:-S,S<0.?1.:0.),Steel};
        });
        B.Grid(EFinish::Metal,17,2,false,[&](int32 I,int32 J)->FPoint
        {
            const int32 K=S>0.?UE_ARRAY_COUNT(Rows)-1:0;
            return {Surface(K,J==0?S:-S,I/16.),K?Bright:Steel};
        });
        // A fine inlay follows the whole heel and turns back at the toe.
        TArray<FVector> Line;
        for(int32 J=1;J<16;++J)Line.Add(Surface(12,S,J/16.)+FVector(S*.024,0.,0.));
        B.Rod(Line,.092,Brass,EFinish::Metal,5);
        // A second narrow chase dies out where the heel curves in.
        TArray<FVector> Stroke;
        TArray<double> Radius;
        for(int32 J=3;J<15;++J)
        {
            Stroke.Add(Surface(11,S,J/16.)+FVector(S*.026,0.,0.));
            Radius.Add(.022+.057*FMath::Sin((J-3)*UE_DOUBLE_PI/11.));
        }
        B.Rod(Stroke,0.,0xb5844f,EFinish::Metal,5,Radius);
        B.Rod({{1.65*S,0.,H-21.7},{1.77*S,0.,H-17.5},{1.9*S,0.,H-12.22},
               {1.91*S,0.,H-10.4},{2.28*S,0.,H-7.4}},0.,Iron,EFinish::Metal,8,{.028,.39,.551,.59,.7});
        B.Pin({1.98*S,0.,H-16.26},.348,Brass);
        B.Stud({2.26*S,0.,H+.45},{.787,1.26,1.26},Bronze,EFinish::Metal,10);
        B.Stud({2.91*S,0.,H+.45},{.247,.78,.78},Steel,EFinish::Metal,8);
        for(int32 I:{6,8,10})B.Pin(Surface(I,S,I==6?.545:I==8?.61:.73),I==6?.39:.29,Brass);
    }
    B.Band(H-7.4,2.6,.9);
    B.Band(H+4.5,2.67,.9);
    // The two langets swell the cross section across X only. A round
    // washer sized for their span would leave daylight above the wood.
    B.Turn({{H-13.11,1.43,Iron},{H-13.11,2.42,Brass,1.823},{H-12.89,2.49,Brass,1.92},
        {H-12.57,2.476,Bronze,1.9},{H-12.11,2.49,Bronze,1.91},{H-11.94,2.51,Brass,1.97},
        {H-11.64,2.48,Brass,1.91},{H-11.64,1.48,Iron}},EFinish::Metal,16);
}

static void Mace(FBench& B,double H)
{
    Handle(B,H,true);
    // Fluted iron sleeve below the head. The dark valleys keep each
    // striking flange readable against the rim on either side.
    B.Turn({{22.,1.69,Iron},{24.,1.83,Steel},{H-10.6,2.08,Iron},{H-8.1,2.55,Steel},{H+6.1,2.4,Iron},
        {H+8.3,1.8,Steel},{H+9.6,.16,Bright}},EFinish::Metal,18);
    for(double Z:{24.4,30.})B.Band(Z,2.04,.9,Brass,EFinish::Metal,16);
    B.Band(H-10.7,2.49,.9,Brass,EFinish::Metal,18);
    for(double Z:{H-7.8,H+6.4})B.Band(Z,2.9,.9,Brass,EFinish::Metal,18);
    B.Band(H-12.1,2.24,.37,Steel,EFinish::Metal,18);
    constexpr double Depth[]={-9.4,-6.9,-3.1,-1.7,-.9,1.9,2.76,5.4,7.};
    constexpr double Width[]={2.126,4.4,7.1,6.73,6.51,7.4,6.97,4.6,2.064};
    for(int32 K=0;K<7;++K)
    {
        const double A=K*Tau/7.,S=FMath::Sin(A),C=FMath::Cos(A);
        auto Point=[&](double X,double Y,double Height)
        {
            return FVector(X*C+Y*S,Y*C-X*S,H+Height);
        };
        // Wall distances run from the core towards the raised arris.
        // Interpolating as fractions prevents the root from turning inside
        // out where the narrow end of a flange meets its retaining ring.
        Facets(B,EFinish::Metal,UE_ARRAY_COUNT(Depth),8,[&](int32 I,int32 J,int32 Side)->FPoint
        {
            constexpr double Wall[]={.9,.8,.63,.235,-.235,-.63,-.8,-.9};
            constexpr double T[]={0.,.26,.762,1.,1.,.762,.26,0.};
            const double Y=1.88+T[J]*(Width[I]-1.88);
            const uint32 Dye=Side==3?Bright:Side==2||Side==4?Steel:Side==1||Side==5?0x7a8793:Iron;
            return {Point(Wall[J],Y,Depth[I]),Dye,(I==3||I==4)?.88:1.};
        });
        B.Rod({Point(0.,1.85,-32.9),Point(0.,1.96,-21.7),Point(0.,2.061,-10.68)},
            .146,Steel,EFinish::Metal,5);
        B.Pin(Point(0.,2.53,-6.46),.42,Brass);
    }
}

static void SpearHead(FBench& B,double Tip)
{
    // Beyond the ferrule the steel carries its own raised midrib.
    // The ash stops inside the socket, clear of both faces of the leaf.
    const double Z=Tip-36.3;
    B.Turn({{Z-9.8,1.41,Iron},{Z-9.8,2.,Iron},{Z-9.3,2.2,Steel},{Z-2.8,1.69,Iron},{Z,1.5,Iron},
        {Z+3.7,1.05,Steel},{Z+6.8,.63,Steel}},EFinish::Metal,18);
    B.Band(Z-8.2,2.3,1.2);
    B.Band(Z-4.6,2.05,.5,Gilt);
    const double P[]={Z-1.4,Z+1.2,Z+4.9,Z+6.9,Z+11.1,Z+15.7,Tip-13.1,Tip-5.9,Tip};
    constexpr double Radius[]={.8,2.3,3.9,4.2,3.96,3.4,2.3,1.17,.023};
    constexpr double Wall[]={1.05,1.21,1.16,1.08,.96,.886,.657,.375,.009};
    constexpr double X[]={0.,.324,.43,.842,1.,.842,.43,.324};
    constexpr double Y[]={-1.,-.77,-.28,-.172,0.,.172,.28,.77};
    constexpr uint32 Dye[]={Bright,Steel,0x5e6974,Steel,Steel,0x5e6974,Steel,Bright};
    Facets(B,EFinish::Metal,UE_ARRAY_COUNT(P),16,[&](int32 I,int32 J,int32 K)->FPoint
    {
        const double S=J<8?1.:-1.;
        return {{S*X[J%8]*Wall[I],S*Y[J%8]*Radius[I],P[I]},Dye[K%8],.96+.04*FMath::Cos(I*2.31)};
    });
    for(double Sign:{-1.,1.})
    {
        B.Pin({1.87*Sign,0.,Z-6.7},.4);
        B.Rod({{0.,0.,Z-4.6},{0.,Sign*2.1,Z-4.13},{0.,Sign*5.1,Z-3.75},
                {0.,Sign*7.51,Z-3.12},{0.,Sign*8.91,Z-1.91}},
                0.,Steel,EFinish::Metal,8,{1.387,1.096,.813,.79,.06});
        B.Rod({{0.,0.,Z-1.58},{0.,Sign*3.86,Z-3.18},{0.,Sign*6.4,Z-3.4}},
                0.,Iron,EFinish::Metal,7,{1.22,.538,.2});
        B.Stud({0.,Sign*7.51,Z-3.13},{.883,.47,.85},Brass,EFinish::Metal,8);
        B.Rod({{Sign*1.14,0.,Z+5.6},{Sign*1.047,0.,Z+7.9},{Sign*.959,0.,Z+11.3},
            {Sign*.825,0.,Z+16.95}},0.,Brass,EFinish::Metal,6,{.076,.11,.087,.008});
    }
}

static void Crystal(FBench& B,double Tip)
{
    const double Start=Tip-26.3;
    B.Turn({{Start-4.8,1.31,Iron},{Start-4.8,1.86,Iron},{Start-3.4,2.1,0x657a94},{Start,3.,Steel},
        {Start+2.3,2.7,Iron},{Start+4.4,4.4,Brass},{Start+4.39,.12,Iron}},EFinish::Metal,12);
    B.Band(Start-.6,2.96,.486,Steel,EFinish::Metal,12);
    B.Band(Start+4.1,4.39,.39,Brass,EFinish::Metal,12);
    // A luminous core seen through cut silver fins. Only the shoulders
    // and thin fissures emit, preserving facets in the brightest light.
    constexpr double Size[]={.93,2.83,3.9,4.27,4.34,2.26,.026};
    constexpr double Height[]={2.8,5.7,9.6,15.7,16.87,21.61,26.3};
    for(int32 I=0;I<6;++I)
    {
        const double A=I*Tau/6.;
        auto Facet=[&](int32 Row,double T,int32 Next=0)
        {
            const double Phase=.094+.022*Height[Row]+Next*Tau/6.;
            const double X=FMath::Cos(A+Phase),Y=FMath::Sin(A+Phase);
            const double Offset=.5*Size[Row]*T;
            const double D=.8660254*Size[Row];
            return FVector(X*D-Y*Offset,Y*D+X*Offset,Start+Height[Row]);
        };
        B.Grid(EFinish::Metal,7,4,false,[&](int32 J,int32 K)->FPoint
        {
            constexpr double Panels[]={-.904,-.57,.42,.941};
            const uint32 Dye=K==0||K==3?0xb4e5eb:J<3?0x306582:J<5?0x68b4d5:0x99d8eb;
            return {Facet(J,Panels[K]),Dye,I%2?.83:1.};
        });
        B.Grid(EFinish::Ice,7,2,false,[&](int32 J,int32 K)->FPoint
        {
            return {K?Facet(J,-.904,1):Facet(J,.941),0x72b9f5};
        });
        TArray<FVector> Claw;
        TArray<double> Gauge;
        for(int32 J=0;J<13;++J)
        {
            const double T=J/12.,D=2.4+5.2*FMath::Square(FMath::Sin(2.51*T));
            Claw.Emplace(D*FMath::Sin(A+T*.59),D*FMath::Cos(A+T*.59),Start+(I%2?18.6:22.1)*T);
            Gauge.Add(1.2*(1.-FMath::Pow(T,1.4))+.024);
        }
        B.Rod(Claw,0.,I%2?Steel:Brass,EFinish::Metal,7,Gauge);
        B.Stud(Claw[8],{.716,.716,1.119},Iron,EFinish::Metal,6);
        B.Pin(Claw[8]*FVector(1.05,1.05,1.),.558,0x97edfc,EFinish::Ice,6);
    }
}

static void Pole(FBench& B,FName Id)
{
    const bool Cold=Id=="froststaff",Spear=Id=="spear";
    const double Tip=Length(Id),End=Spear?Tip-42.8:Cold?Tip-28.9:Tip-5.65,Foot=Spear?-34.6:-37.55;
    const uint32 C=Cold?0x393b51:Spear?0x86532c:0xbb8549;
    const uint32 Light=Cold?0x5c5870:Spear?0xb37b40:0xdab277;
    // Increasing row heights prevent folded faces under the rear leather.
    Timber(B,{{Foot,1.42,C},{Foot+2.34,1.61,C},{-31.99,1.48,C},{-25.5,1.432,C},
        {-18.99,1.49,C},{-12.5,1.56,Light},{-6.56,1.48,Light},{.6,1.451,C},
        {6.53,1.519,C},{10.7,1.571,Light},{19.8,1.58,C},{26.,1.6,Light},
        {38.,1.55,Light},{51.,1.56,C},{62.,1.57,Light},{End-11.5,1.535,Light},
        {End-5.89,1.51,C},{End,1.61,Light}});
    for(double Z:{-25.5,0.})
    {
        Grip(B,Z-6.3,Z+6.3,1.6,12,Cold?0x27455f:Spear?Dark:Wine,Cold?0x7f9fb0:Spear?Russet:0xb86636);
        for(double S:{-1.,1.})B.Band(Z+S*6.5,1.75,.46,Cold?Steel:Brass,EFinish::Metal,14);
    }
    B.Turn({{Foot-1.3,.2,Iron},{Foot-1.1,1.9,Iron},{Foot+(Spear?1.81:4.6),1.9,Iron},
        {Foot+(Spear?2.21:5.1),1.5,Steel}},EFinish::Metal,16);
    B.Band(Foot+(Spear?.52:2.4),2.1,.8,Cold?Steel:Brass,EFinish::Metal,16);
    for(double Z:{-17.68,8.366,End-11.44})B.Band(Z,1.709,.42,Cold?Steel:Bronze,EFinish::Metal,12);
    if(Spear)SpearHead(B,Tip);
    else if(Cold)
    {
        // Narrow pale wire runs up the black wood and under the crown.
        for(double S:{-1.,1.})
        {
            TArray<FVector> Wire;
            for(int32 J=0;J<=24;++J)Wire.Emplace(1.554*S*FMath::Cos(.323*J),1.554*S*FMath::Sin(.323*J),
                8.366+(End-19.806)*J/24.);
            B.Rod(Wire,.101,0x7e9ca7,EFinish::Metal,5);
        }
        Crystal(B,Tip);
    }
    else
    {
        Grip(B,Tip-14.1,Tip-5.6,1.73,8,0x573026,Flax);
        // The cap carries a crossing wire under both rolled edges. The
        // ash and the red upper wrap both disappear into the ferrule.
        B.Turn({{Tip-6.22,1.55,Iron},{Tip-6.22,1.936,Iron},{Tip-5.32,2.106,Steel},
            {Tip-4.89,1.94,Iron},{Tip-1.84,1.94,Iron},{Tip-1.26,2.116,Steel},
            {Tip-.58,1.935,Steel},{Tip,.21,Iron}},EFinish::Metal,18);
        B.Band(Tip-5.13,2.24,.68,Brass,EFinish::Metal,16);
        B.Band(Tip-1.59,2.16,.47,Gilt,EFinish::Metal,16);
        for(double L:{-1.,1.})
        {
            TArray<FVector> Braid;
            for(int32 I=0;I<=48;++I)
            {
                const double A=Tau*I/48.;
                const double R=1.972+L*.044*FMath::Cos(4.*A);
                Braid.Emplace(R*FMath::Cos(A),R*FMath::Sin(A),Tip-3.352+1.348*L*FMath::Sin(4.*A));
            }
            B.Rod(Braid,.113,L<0.?Bronze:Gilt,EFinish::Metal,5);
        }
        for(double Z:{Tip-15.,Tip-14.28})B.Band(Z,1.78,.34,Brass,EFinish::Metal,14);
    }
}

// Travel gear is built once, in the shield sling's local frame. The
// crossguard and pommel are the fighting sword's own, with the blade
// omitted beneath the leather. These meshes never take part in combat.
static void Scabbard(FBench& B,bool Fire)
{
    const double W=Fire?4.36:3.59;
    const uint32 Hide=Fire?0x432332:0x582b21,Edge=Fire?0x954733:0x9b562f;
    // A turned brass lip, a stiff leather-covered core and a rolled
    // shoe. The two fine ridges follow the taper on both broad faces.
    B.Turn({{9.1,1.13,Hide,W},{18.,1.13,Hide,W},{45.,1.03,Hide,.91*W},
        {68.,.91,Hide,.757*W},{79.,.768,Hide,.61*W},{87.7,.42,Hide,1.07}},EFinish::Leather,20);
    B.Turn({{8.64,.34,Bronze,W*.25},{8.64,1.24,Bronze,W+.123},{8.87,1.43,Brass,W+.317},
        {9.44,1.43,Brass,W+.317},{9.64,1.27,Bronze,W+.18},{11.41,1.266,Bronze,W+.18},
        {11.53,1.39,Brass,W+.26},{11.98,1.37,Brass,W+.26},{12.13,.998,Brass,W*.93}},EFinish::Metal,20);
    B.Turn({{78.42,.68,Bronze,W*.54},{78.45,.973,Brass,W*.68},{78.67,1.013,Brass,W*.684},
        {79.14,1.013,Brass,W*.684},{79.28,.916,Bronze,W*.649},{80.45,.89,Bronze,W*.638},
        {84.6,.81,Brass,W*.48},{87.73,.689,Bronze,1.324},{88.9,.674,Brass,.894},
        {89.26,.594,Brass,.761},{89.71,.027,Brass,.036}},EFinish::Metal,16);
    for(double S:{-1.,1.})
    {
        for(double K:{-1.,1.})
        {
            B.Rod({{S*.842,K*.639*W,11.7},{S*.842,K*.639*W,18.},
                   {S*.777,K*.579*W,45.},{S*.692,K*.483*W,68.},
                   {S*.57,K*.39*W,79.}},.121,Edge,EFinish::Leather,6);
            B.Rod({{S*1.13,0.,13.15},{S*.865,K*.588*W,24.8},
                   {S*1.086,0.,34.43}},.104,Fire?Brass:Bronze,EFinish::Metal,6);
            // Tapered metal tongues extend the shoe around the stitching.
            B.Rod({{S*.806,K*.184*W,72.3},{S*.674,K*.307*W,76.2},
                {S*.624,K*.389*W,79.8}},0.,Brass,EFinish::Metal,6,{.02,.105,.164});
        }
        B.Stud({S*1.094,0.,24.8},{.27,.99,1.87},Brass,EFinish::Metal,8);
        B.Stud({S*1.316,0.,24.8},{.189,.621,1.16},Fire?Wine:Blue,EFinish::Enamel,8);
    }
}

// The retaining straps pass behind the core. Their inner ends tuck
// beneath the mantle so the exposed leather can move with the sling.
static void CarrierStrap(FBench& B,FVector From,FVector To)
{
    const FVector Along=(To-From).GetSafeNormal();
    const FVector Side=FVector::CrossProduct(FVector::UpVector,Along).GetSafeNormal();
    const FVector Rise=FVector::CrossProduct(Along,Side);
    auto Centre=[&](double T)
    {
        return FMath::Lerp(From,To,T)-Rise*(.81*FMath::Sin(UE_DOUBLE_PI*T));
    };
    B.Grid(EFinish::Leather,9,8,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Width[]={1.55,1.55,1.37,-1.37,-1.55,-1.55,-1.37,1.37};
        constexpr double Depth[]={.21,-.21,-.401,-.401,-.21,.21,.401,.401};
        return {Centre(I/8.)+Side*Depth[J]+Rise*Width[J],J==2||J==3||J>5?0x563125u:0x98623eu};
    });
    for(double S:{-1.,1.})
    {
        B.Pin(Centre(.73)+Side*(S*.387),.313,Brass,EFinish::Metal,7);
        for(double R:{-1.,1.})
        {
            TArray<FVector> Bead;
            for(int32 I=0;I<=8;++I)Bead.Add(Centre(I/8.)+Side*(S*.386)+Rise*(R*1.218));
            B.Rod(Bead,.077,0xc08751,EFinish::Leather,5);
        }
    }
}

static void Carry(FBench& B,FName Id)
{
    const bool Fire=Id=="sheathfire",Edged=Id=="sheathsword"||Fire,Hatchet=Id=="slingaxe";
    if(Edged)
    {
        Sword(B,Fire?FName("emberblade"):FName("sword"),true);
        Scabbard(B,Fire);
    }
    else if(Hatchet)Axe(B,Length("axe"));
    else Mace(B,Length("mace"));

    // Strap the haft head-up. The two keepers sit below the axe eye
    // and clear the raised flame ornaments on the wider sword.
    const double At=Edged?14.5:Hatchet?58.1:53.2;
    const double Upper=Edged?14.6:Hatchet?51.2:48.,Lower=Edged?40.:Hatchet?32.2:30.5;
    for(double Z:{Upper,Lower})
    {
        const bool Top=Z==Upper;
        const double H=Edged?(Top?1.52:1.4):Top?2.71:2.42;
        const double W=Edged?(Fire?4.36:3.59)*(Top?1.:.941)+.359:H;
        B.Turn({{Z-1.87,H*.65,Dark,W*.64},{Z-1.87,H-.1,Dark,W-.11},
            {Z-1.68,H,Russet,W},{Z-1.32,H,Dark,W},{Z+1.32,H,Dark,W},{Z+1.68,H,Russet,W},
            {Z+1.87,H-.1,Dark,W-.11},{Z+1.87,H*.65,Dark,W*.64}},EFinish::Leather,16);
        for(double S:{-1.,1.})for(double Offset:{-1.,1.})
            B.Pin({S*H,0.,Z+Offset*.89},.34,Brass,EFinish::Metal,7);
    }
    const double Cant=Edged?.143:.177;
    const FVector Seat(18.65,Edged?-3.67:-3.14,Edged?31.3:35.95);
    const FVector Z=FVector(Cant,Edged?.121:.1,-1.).GetSafeNormal()*(Edged?1.:-1.);
    const FVector Y=FVector(1.,0.,Cant).GetSafeNormal();
    const FVector X=FVector::CrossProduct(Y,Z);
    auto Rotate=[&](const FVector& P){return X*P.X+Y*P.Y+Z*P.Z;};
    for(auto& Part:B.Sections)
    {
        for(auto& P:Part.Points)P=Rotate(P)+Seat-Z*At;
        for(auto& N:Part.Normals)N=Rotate(N);
    }
    CarrierStrap(B,{13.6,-15.7,31.4},Seat+Z*(Upper-At));
    CarrierStrap(B,{8.8,-17.1,3.9},Seat+Z*(Lower-At));
}

// Small glazed pilgrim bottle. The hand grips the leather at z=0.
// Its pitched, hollow lip is the animation contact, 76 mm above the grip.
static void Flask(FBench& B,FName Id)
{
    const bool Red=Id=="red",BlueGlaze=Id=="blue";
    const uint32 Deep=Red?0x661d2d:BlueGlaze?0x13315e:0x154339;
    const uint32 Clay=Red?0xcf4138:BlueGlaze?0x257ccc:0x2ba073;
    const uint32 Light=Red?0xfc8654:BlueGlaze?0x67ccea:0x71daa5;
    // The pomegranate has a low belly, the blue flask a broad shoulder
    // and the green bottle an eight-sided foot. All share one drinking
    // pose. Recess the clay beneath the leather to keep its seam intact.
    const double Foot=Red?1.71:BlueGlaze?1.98:1.56;
    constexpr double Z[]={-12.59,-12.56,-12.28,-11.86,-11.37,-10.28,-9.61,
                          -9.04,-8.41,-7.77,-7.12,-6.34,-5.77,-5.28};
    constexpr double Fig[]={.02,1.64,1.71,1.72,2.86,3.38,3.44,3.46,3.38,3.23,2.97,2.36,1.74,1.41};
    constexpr double Tide[]={.02,1.84,1.98,1.98,2.42,2.81,3.07,3.24,3.24,3.32,3.55,3.17,1.92,1.41};
    constexpr double Leaf[]={.02,1.43,1.56,1.56,1.84,2.44,2.96,3.12,3.17,3.22,3.26,2.45,1.72,1.41};
    const double* Radius=Red?Fig:BlueGlaze?Tide:Leaf;
    B.Grid(EFinish::Enamel,UE_ARRAY_COUNT(Z),32,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/32.;
        const double Facet=!Red&&!BlueGlaze&&I>2&&I<12?1.-.038*(1.-FMath::Cos(A*8.)):1.;
        const double R=Radius[I]*Facet;
        return {{-R*FMath::Sin(A),R*FMath::Cos(A),Z[I]},I<4||I==9?Deep:I==6||I==10?Light:Clay,
                .93+.075*FMath::Sin(3.*A+.6*I)};
    });
    B.Turn({{-5.33,1.38,Clay},{3.68,1.32,Clay},{4.2,1.32,Light},{5.42,.81,Clay},
            {6.87,.78,Deep},{7.04,.95,Clay},{7.34,.95,Light},{7.6,.81,Clay},
            {7.6,.59,Dark},{7.31,.59,Deep},{6.82,.59,Ebony},{4.1,.83,Ebony},
            {3.8,.06,Ebony}},EFinish::Enamel);
    B.Wrap(-5.15,3.57,1.57,Dark,Red?0xb4663c:BlueGlaze?0x9a8774:0x9d773e,11);
    B.Band(-12.04,Foot+.12,.47,Bronze);
    B.Band(-5.23,1.77,.44);
    B.Band(3.69,1.69,.41);
    B.Band(6.74,.86,.11);
    // The raised bands are tactile. The rosette on the underside turns
    // toward the player as the hand lifts the flask.
    const int32 Belts=Red?1:BlueGlaze?2:3;
    for(int32 J=0;J<Belts;++J)
        B.Band(-8.87+.39*(J-.5*(Belts-1)),Red?3.55:BlueGlaze?3.33:3.29,.154,Gilt,
            EFinish::Metal,Red||BlueGlaze?32:8);
    for(int32 J=0;J<8;++J)
    {
        const double A=Tau*J/8.;
        const FVector Ray(FMath::Cos(A),FMath::Sin(A),0.);
        auto Relief=[&](double R,double H){return Ray*R+FVector(0.,0.,H);};
        const int32 Top=BlueGlaze?10:11;
        B.Rod({Relief(Radius[4],Z[4]),Relief(Radius[5],Z[5]),Relief(Radius[6],Z[6]),
               Relief(Radius[8],Z[8]),Relief(Radius[9],Z[9]),Relief(Radius[Top],Z[Top])},
             0.,Light,EFinish::Enamel,6,{.036,.092,.089,.068,.092,.033});
        B.Rod({Relief(.19,-12.587),Relief(.82,-12.59),Relief(Foot*.78,-12.56)},
             0.,Brass,EFinish::Metal,6,{.063,.171,.047});
    }
    for(double Sign:{-1.,1.})
    {
        B.Rod({{Sign*1.54,0.,-5.73},{Sign*2.71,0.,-5.59},{Sign*3.49,0.,-5.83},
              {Sign*3.74,0.,-6.54},{Sign*Radius[10],0.,-7.12}},
              0.,Deep,EFinish::Enamel,9,{.32,.23,.24,.21,.34});
    }
}

void Shape(FBench& B,FName Id)
{
    if(Id=="sword"||Id=="longsword"||Id=="emberblade")Sword(B,Id);
    else if(Id=="axe")Axe(B,Length(Id));
    else if(Id=="mace")Mace(B,Length(Id));
    else if(Id=="sheathsword"||Id=="sheathfire"||Id=="slingaxe"||Id=="slingmace")Carry(B,Id);
    else if(Id=="staff"||Id=="spear"||Id=="froststaff")Pole(B,Id);
    else if(Id=="red"||Id=="blue"||Id=="green")Flask(B,Id);
    else if(Launcher(Id)){LauncherStock(B,Id);Spring(B,Id,0.);}
    else if(Id=="arrow"||Id=="bolt")Projectile(B,Id);
    else if(Id=="bowcase"||Id=="boltcase")Quiver(B,Id=="boltcase");
    else if(Id=="bowpack"||Id=="longpack"||Id=="boltpack")
        TravelStock(B,Id=="boltpack"?FName("crossbow"):Id=="longpack"?FName("longbow"):FName("bow"));
    else if(Id=="buckler"||Id=="roundshield"||Id=="kite")Shield(B,Id);
    else if(!Id.IsNone())Armour(B,Id);
}

void Build(UProceduralMeshComponent& Mesh,FName Id)
{
    Mesh.ClearAllMeshSections();
    FBench B;
    Shape(B,Id);
    B.Apply(Mesh);
}

static UStaticMesh* Longsword()
{
    // The rig supplies the roll. The short reference grip is not compatible
    // with the rear hand or the swept hit path of the playable longsword.
    auto* Blade=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Arms/Rosette/SM_Rosette_Regia.SM_Rosette_Regia"));
    const auto At=[&](FName Name,double Height)
    {
        const auto* Socket=Blade?Blade->FindSocket(Name):nullptr;
        return Socket&&Socket->RelativeLocation.Equals(FVector(0.,0.,Height),.01);
    };
    if(At("Grip_R",0.)&&At("Grip_L",-TwoHandSpacing)&&At("Tip",Length("longsword"))&&Blade->GetMaterial(0))
        return Blade;
    // A source checkout can run the editor before the Blender import.
    UE_LOG(LogTemp,Warning,TEXT("Regia longsword missing or incompatible. Using the procedural training blade."));
    return nullptr;
}

UMeshComponent* Equip(AActor& Owner,UMeshComponent* Previous,FName Id)
{
    UMeshComponent* Part;
    if(auto* Blade=Id=="longsword"?Longsword():nullptr)
    {
        auto* Held=Cast<UStaticMeshComponent>(Previous);
        if(!Held)Held=NewObject<UStaticMeshComponent>(&Owner,NAME_None,RF_Transient);
        Held->SetStaticMesh(Blade);
        Part=Held;
    }
    else
    {
        auto* Made=Cast<UProceduralMeshComponent>(Previous);
        if(!Made)Made=NewObject<UProceduralMeshComponent>(&Owner,NAME_None,RF_Transient);
        Build(*Made,Id);
        Part=Made;
    }
    if(Previous!=Part)
    {
        if(Previous)Previous->DestroyComponent();
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCastShadow(true);
    }
    return Part;
}

void Draw(UProceduralMeshComponent& Mesh,FName Id,double Amount)
{
    if(!Launcher(Id))return;
    FBench B;
    Spring(B,Id,FMath::Clamp(Amount,0.,1.));
    B.Apply(Mesh,true);
}
}

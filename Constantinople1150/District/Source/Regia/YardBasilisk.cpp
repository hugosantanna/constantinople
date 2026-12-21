#include "YardCreature.h"

// The old water-keeper. A fictional cistern guardian, with eyespots like
// votive mirrors and the split palmette of a fountain on its crown.
// All joints are solved in local centimetres. Only the poses change in play.
namespace YardBasilisk
{
using namespace YardForge;
using F=EFinish;
constexpr uint32 Coal=0x1d2426,Scale=0x475657,Slate=0x63706b,Ash=0x8c9589,
    Chalk=0xbab9a6,Dust=0xd7c8a8,Ivory=0xf7e6bc,Onyx=0x0f1317,Jade=0x23635d,
    Lagoon=0x359285,Mint=0x92dbbc,Patina=0x164441,Antique=0x84502a,Leaf=0xd89f4c,
    Sun=0xffdb84,Cinder=0xac3724,Ruby=0x7e241f,Throat=0x3b1420,Tongue=0xd8523b,
    Iris=0xffa321,Lip=0x643331;
constexpr double Rad=UE_DOUBLE_PI/180.;
constexpr int32 Coils=14,Discs=12;
static double Sin(double A){return FMath::Sin(A);}
static double Cos(double A){return FMath::Cos(A);}
static double Ease(double T,double A=0.,double B=1.){return FMath::SmoothStep(A,B,T);}
static double Sweep(double T,double A,double B,double D,double E)
{
    return Ease(T,A,B)*(1.-Ease(T,D,E));
}
static FQuat Arc(double Pitch,double Yaw=0.,double Roll=0.)
{
    return FQuat(FVector::UpVector,Rad*Yaw)*FQuat(FVector::RightVector,-Rad*Pitch)*
           FQuat(FVector::ForwardVector,Rad*Roll);
}
static FVector Cross(FVector A,FVector B){return FVector::CrossProduct(A,B);}
static double Width(int32 I)
{
    const double R=double(I)/Coils;
    if(I<=Coils)return 4.7+14.5*FMath::Sqrt(R)*(1.+.095*Sin(R*UE_DOUBLE_PI));
    const double N=(I-Coils)/double(Discs);
    return 19.2-6.35*Ease(N,.12,.82)+1.55*Ease(N,.81,1.);
}

// A low, rounded muscular core under staggered overlapping scales. Keep the
// broad belly scutes on the ventral side as the throat turns to the player.
static void ArmourRing(FBench& B,int32 K,double L)
{
    const int32 Rows=K<Coils?4:2;
    const int32 Around=K<3?10:14;
    const double R0=Width(K),R1=Width(K+1);
    const double Span=L/Rows;
    auto Surface=[&](double X,double A,double Rise)
    {
        const double R=FMath::Lerp(R0,R1,FMath::Clamp(X/L,-.35,1.32))+Rise;
        const double C=Cos(A),S=Sin(A);
        const double Z=C<-.61?-.61+(C+.61)*.61:C;
        return FVector(X,-R*S,R*Z);
    };
    const double End=FMath::Min(.63*R1,L*.81);
    const double Begin=FMath::Min(.63*R0,L*.81);
    B.Grid(F::Leather,7,20,true,[&](int32 I,int32 J)->FPoint
    {
        const double Steps[]={-Begin,-Begin*.73,0.,.48*L,L,L+End*.73,L+End};
        const double Bevel[]={-.24,-.09,-.025,0.,-.025,-.09,-.24};
        const double A=J*Tau/20.;
        const bool Ventral=Cos(A)<-.55;
        const uint32 Base=Ventral?0xc4bda6:Scale;
        const double Shadow=Ventral?.973-.062*Cos(A*5.):.74+.14*Cos(A);
        return {Surface(Steps[I],A,Bevel[I]*R0),Base,Shadow};
    });
    for(int32 I=0;I<Rows;++I)
    {
        const double X=I*Span;
        for(int32 J=0;J<Around;++J)
        {
            const double A=Tau*(J+.5*(I%2))/Around;
            if(Cos(A)<-.60)continue;
            const double Unit=Tau/Around;
            const int32 Seed=K*57+I*29+J*17;
            const double Variation=.92+.105*Cos(Seed*2.15);
            const bool Crest=Cos(A)>.96;
            const bool Stripe=Cos(A*2.6+(K+double(I)/Rows)*2.42)>.48;
            const bool Eye=(K%4==1||K%4==2)&&FMath::Abs(Cos(A))<.33;
            const uint32 Dye=Crest?(K%4==1?Jade:Chalk):Eye?Patina:Stripe?Slate:Ash;
            B.Grid(F::Leather,4,5,false,[&](int32 U,int32 V)->FPoint
            {
                constexpr double Up[]={-.495,-.07,.54,1.02},Waist[]={.075,.48,.54,.32};
                const double T=V*.5-1.,Bend=Up[U]+.22*T*T;
                const double Lift=U==3?-.032:.047+.056*(1.-FMath::Abs(T))+(Crest?.065:.0);
                const uint32 Colour=U==3?Scale:U==0?(Eye?Lagoon:Chalk):Dye;
                return {Surface(X+Bend*Span,A+Unit*Waist[U]*T,R0*Lift),Colour,
                        Variation*(V==2?1.13:V==0||V==4?.75:.93)};
            });
        }
        B.Grid(F::Leather,4,9,false,[&](int32 U,int32 V)->FPoint
        {
            const double T=V*.25-1.;
            constexpr double Back[]={-.28,.02,.79,1.14};
            constexpr double Relief[]={.027,.069,.052,-.014};
            constexpr uint32 Palette[]={0x8d6b51,Dust,Chalk,0x998675};
            // Carry a pale overlapping skirt through the outside of each bend.
            const double Skirt=K>=Coils&&I==0?R0*(U==0?.24:U==1?.105:0.):0.;
            return {Surface(X+Span*(Back[U]+.16*T*T)-Skirt,UE_DOUBLE_PI+1.024*T,R0*Relief[U]),
                    Palette[U],.96+.094*Cos(4.*T)};
        });
    }
    // Sparse bronze stays join the paler scutes to a row of green stone.
    if(K%4!=2||K<3)return;
    B.Grid(F::Metal,6,24,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Cut[]={0.,.08,.21,.78,.92,1.};
        constexpr double Height[]={.01,.147,.162,.162,.147,.01};
        constexpr uint32 Dye[]={Antique,Leaf,Sun,Leaf,Antique,Coal};
        const double A=Tau*J/24.;
        return {Surface((.52+.25*Cut[I]+.07*Cos(6.*A))*L,A,R0*Height[I]),Dye[I]};
    });
    for(int32 S:{-1,1})
    {
        B.Stud(Surface(.65*L,1.46*S,.164*R0),FVector(1.92,1.22,2.12),Jade,F::Enamel);
    }
}

// The end of the tail is a keeled, asymmetric lancet with two side barbs.
static void Barb(FBench& B)
{
    B.Grid(F::Metal,8,10,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double X[]={-1.,1.1,3.1,6.2,8.1,11.7,19.6,28.};
        constexpr double R[]={4.5,5.2,5.6,5.2,3.4,5.9,3.2,.06};
        const double A=Tau*J/10.;
        return {{X[I],-R[I]*Sin(A),.82*R[I]*Cos(A)+.021*X[I]*X[I]},I==2?Sun:I<5?Leaf:J==0?Sun:Antique};
    });
    for(double S:{-1.,1.})
        B.Rod({{7.,S*2.,1.1},{11.,S*5.7,2.2},{14.8,S*6.8,6.1},{17.,S*6.,11.2}},
               1.,Jade,F::Enamel,7,{2.2,2.7,1.83,.075});
    B.Rod({{5.,0.,4.},{12.,0.,8.1},{18.,0.,10.},{25.,0.,14.}},1.,Cinder,F::Enamel,7,{.2,1.55,1.25,.1});
}

// Hood ribs spread in a fan from just behind the skull. The ornament is
// sampled on the same curved surface as the membrane so it stays attached
// when the hood opens or folds. S is the side, U runs from nape to breast.
static FVector Web(double S,double U,double V,double H)
{
    const double Fan=FMath::Sqrt(FMath::Max(.0,Sin(UE_DOUBLE_PI*U)));
    const double W=10.+54.*Fan*(1.43-.96*U);
    const double Flute=Cos(11.*Tau*U)*V;
    const double Lobe=.029*Flute*V*V;
    return {-9.-32.*U-5.*Sin(UE_DOUBLE_PI*U)+12.*V*V+H+1.32*Flute,
            S*(1.+V*W*(1.+Lobe)),12.-78.*U+9.*V-1.44*Flute*V};
}
static void Hood(FBench& B,double S)
{
    for(double Side:{-1.,1.})
    {
        const int32 Rows=Side>0.?66:44,Columns=Side>0.?10:7;
        B.Grid(F::Leather,Rows+1,Columns+1,false,[&](int32 I,int32 J)->FPoint
        {
            const double U=double(I)/Rows,V=double(Side*S<0.?J:Columns-J)/Columns;
            const uint32 D=V<.22?Scale:V<.33?Slate:V<.41?Patina:V<.78?Jade:V<.88?Patina:Ruby;
            return {Web(S,U,V,Side*(2.82-1.5*V)),D,.83+.19*Cos(U*Tau*11.)+.12*V};
        });
    }
    B.Grid(F::Metal,67,5,false,[&](int32 I,int32 J)->FPoint
    {
        const double T=(S>0.?J:4-J)*.25;
        return {Web(S,I/66.,.973+.057*Sin(T*UE_DOUBLE_PI),1.58*Cos(T*UE_DOUBLE_PI)),J==2?Sun:Leaf};
    });
    for(int32 I=0;I<12;++I)
    {
        const double U=I/11.;
        TArray<FVector> Rib;
        for(int32 J=0;J<=10;++J)Rib.Add(Web(S,U,J*.1,2.7-1.12*J*.1));
        const bool Broad=I%3==0||I==11;
        const uint32 Dye=Broad?Leaf:Lagoon;
        B.Rod(Rib,Broad?.91:.63,Dye,Broad?F::Metal:F::Enamel,6);
        if(I==0||I==11)
        {
            for(int32 J=0;J<=10;++J)Rib[J]=Web(S,U,J*.1,-1.9+J*.08);
            B.Rod(Rib,2.41,Slate,F::Leather,7);
            B.Pin(Rib[0],2.46,Slate,F::Leather,6);
            B.Pin(Rib.Last(),2.54,Antique,F::Metal,6);
        }
        else
        {
            const FVector P=Web(S,U,1.,0.);
            B.Rod({P+FVector(0.,-S*3.,0.),P,P+FVector(-1.6,S*2.8,2.1),P+FVector(-4.8,S*(Broad?7.2:4.5),Broad?6.8:4.3)},
                  1.,Broad?Leaf:Chalk,Broad?F::Metal:F::Leather,7,{2.2,2.35,1.6,.09});
            B.Pin(Web(S,U,.914,1.87),1.12,Broad?Sun:Leaf);
        }
    }
    // Mosaics sit on both faces. On the outer face only the gilt rim and
    // dark eye remain, like the paired marks on a cobra's hood.
    for(double Side:{-1.,1.})
    {
        const int32 Rays=Side>0.?36:24;
        B.Grid(F::Enamel,11,Rays,true,[&](int32 I,int32 J)->FPoint
        {
            constexpr double R[]={1.08,1.,.96,.88,.79,.70,.63,.52,.42,.24,.009};
            constexpr double Relief[]={1.,3.3,3.82,3.76,3.49,3.52,4.4,4.87,4.88,5.1,5.3};
            constexpr uint32 Tiles[]={Coal,Antique,Sun,Leaf,Coal,Mint,Lagoon,Jade,Cinder,Ruby,Onyx};
            const double A=-Side*S*J*Tau/Rays;
            const double U=.389+.208*R[I]*Sin(A);
            const double V=.65+R[I]*(.211*Cos(A)+.048*Sin(A));
            const uint32 Colour=I==6&&J%3==1?Chalk:Side<0.&&I>6?Coal:Tiles[I];
            return {Web(S,U,V,Side*Relief[I]),Colour,.94+.13*Cos(4.*A)};
        });
    }
    B.Pin(Web(S,.39,.65,5.2),2.05,Sun,F::Metal);
    for(double V:{.31,.86})
    {
        TArray<FVector> Cord;
        for(int32 I=0;I<=55;++I)Cord.Add(Web(S,I/55.,V,2.77-1.04*V));
        B.Rod(Cord,.65,Leaf,F::Metal,6);
    }
}

// Cross sections of the upper jaw. The wider cheeks hold the venom sacs.
// Leave a flat, dark palate under the nose and sharpen the brow caudally.
struct FSectionHead
{
    double X,Width,Height,Bottom;
};
constexpr FSectionHead Skull[]={
    {-24.,1.2,3.6,1.},{-21.,13.,10.,-6.},{-15.,20.,15.,-10.},{-9.,24.5,17.,-11.},
    {-2.,26.1,18.5,-10.},{5.,25.1,19.8,-8.2},{11.,23.,20.,-6.},{16.,20.6,18.4,-5.6},
    {21.,17.4,16.,-5.4},{27.,14.8,13.,-5.2},{33.,13.8,11.8,-5.6},{38.,12.,9.8,-5.4},
    {42.,9.4,7.2,-4.2},{44.7,5.3,4.8,-3.},{45.2,.3,1.,.61}};
static FVector HeadAt(int32 I,double A,double Rise=0.)
{
    const FSectionHead& H=Skull[I];
    const double C=Cos(A),S=Sin(A);
    const double Z=FMath::Lerp(H.Bottom,H.Height,FMath::Max(.0,C+.43)/1.43);
    return {H.X,-S*(H.Width+Rise),Z+C*Rise};
}
static void Upper(FBench& B)
{
    constexpr int32 N=UE_ARRAY_COUNT(Skull);
    B.Grid(F::Leather,N,32,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/32.,H=Cos(A);
        const uint32 D=H<-.68?Throat:H<-.48?Lip:H<.06?Dust:H<.32?Slate:H<.71?Ash:Slate;
        return {HeadAt(I,A),D,.93+.076*Cos(6.*A+I*.36)};
    });
    for(int32 I=2;I<12;++I)
    for(int32 J=-4;J<=4;++J)
    {
        const double A=(J+.43*(I%2))*.44;
        const bool Brow=I<=8&&I>=5&&FMath::Abs(J)>=2&&FMath::Abs(J)<=3;
        if(Brow)continue;
        const double H=I<8?1.98:1.1;
        B.Grid(F::Leather,4,5,false,[&](int32 U,int32 V)->FPoint
        {
            constexpr double Y[]={.11,.87,1.,.78};
            constexpr double X[]={.15,.58,1.14,1.66};
            const double T=V*.5-1.,Angle=A+T*.241*Y[U];
            const double Relief=U==3?.11:H*(1.-.67*T*T);
            const FVector Start=HeadAt(I-1,Angle,Relief);
            const FVector End=HeadAt(I,Angle,Relief);
            const uint32 D=FMath::Abs(J)==4?Chalk:U==3?Scale:
                FMath::Abs(J)==3?Jade:(I+J)%3==0?Slate:Ash;
            return {FMath::Lerp(Start,End,X[U]),D,.84+.11*U+.13*Cos(I*7.+J*3.)};
        });
    }
    for(double S:{-1.,1.})
    {
        // The arc of the lip and the heat pits under the nose.
        TArray<FVector> Gum;
        for(int32 I=2;I<N-1;++I)
        {
            const FSectionHead& H=Skull[I];
            Gum.Add({H.X,H.Width*.91*S,H.Bottom+.67});
            if(I>=5&&I<=12)
                B.Stud({H.X,H.Width*.994*S,H.Bottom+2.23},FVector(1.07,.83,.76),Coal,F::Enamel,7);
        }
        B.Rod(Gum,1.17,Lip,F::Leather,7);
        B.Stud({37.,S*8.6,7.6},FVector(4.89,2.74,2.39),Chalk,F::Leather);
        B.Stud({38.2,S*9.6,8.3},FVector(3.61,2.08,1.54),Onyx,F::Enamel);
        B.Rod({{34.3,S*7.7,8.55},{37.4,S*6.99,10.2},{41.1,S*8.,8.3}},
              .93,Slate,F::Leather,7,{.74,1.35,.52});
        for(int32 I=0;I<5;++I)
        {
            const double X=13.+3.37*I,Y=S*(14.25-I*1.21),Low=7.98+(I%2)*1.46;
            B.Rod({{X,Y,-3.8},{X+.22,Y,-5.71},{X-.72,Y*.98,-Low}},
                  1.,Ivory,F::Leather,7,{1.44,1.17,.05});
        }
        // Eye sockets extend into flared, ridged brows. A rear spur and a
        // second hooked horn make the head legible from either shoulder.
        B.Rod({{22.5,13.6*S,8.4},{24.1,15.7*S,10.4},{19.9,19.9*S,13.3},{14.,22.4*S,15.1},{6.,24.*S,16.7},
              {-.3,25.7*S,18.7},{-9.,29.7*S,24.8},{-17.6,30.9*S,33.2}},
              1.,Chalk,F::Leather,10,{.06,1.22,2.89,4.02,4.38,3.72,2.52,.07});
        B.Rod({{22.,17.9*S,11.9},{15.,23.9*S,15.61},{6.,26.2*S,15.44},{-2.,27.6*S,18.71},
               {-8.,31.*S,24.2},{-15.,31.1*S,30.12}},
              1.,Jade,F::Enamel,7,{.36,1.82,2.01,1.58,1.12,.11});
        B.Rod({{13.,21.22*S,4.1},{5.,25.42*S,5.2},{-4.,26.*S,8.7},{-16.,29.82*S,13.13},{-27.,28.1*S,19.8}},
               1.,Ash,F::Leather,9,{.1,3.8,4.1,2.33,.04});
        B.Rod({{12.,21.68*S,1.27},{3.,25.73*S,.81},{-8.,25.91*S,3.6},{-22.1,28.13*S,8.7}},
               1.,Lagoon,F::Enamel,7,{.41,1.36,1.82,.06});
        B.Stud({-.12,S*26.1,3.31},FVector(3.71,1.48,3.65),Leaf,F::Metal);
        B.Stud({-.12,S*27.2,3.31},FVector(2.72,1.14,2.68),Cinder,F::Enamel);

        B.Rod({{8.,S*1.1,20.14},{5.,S*8.6,20.87},{-.86,S*14.8,21.12},
               {-10.2,S*17.9,26.1},{-17.6,S*18.4,35.7},{-18.,S*17.3,40.1}},
               1.,Leaf,F::Metal,9,{2.1,2.91,4.11,3.72,1.93,.06});
        B.Rod({{11.8,S*1.08,20.1},{6.,S*8.6,23.1},{-.16,S*14.8,23.12},
               {-10.,S*17.9,28.5},{-15.4,S*18.4,35.87}},
               1.,Patina,F::Enamel,7,{.6,1.39,2.2,1.84,.12});
        B.Rod({{3.4,S*2.,20.1},{4.85,S*6.2,24.2},{5.,S*7.4,30.5},{1.,S*5.,35.2},{-2.,S*.21,39.1}},
               1.,Sun,F::Metal,8,{1.45,2.04,1.72,1.31,.68});
    }
    B.Rod({{19.,0.,14.8},{12.,0.,20.7},{5.,0.,23.5},{.76,0.,31.},{-3.,0.,40.9}},
           1.,Leaf,F::Metal,9,{.3,2.85,3.2,4.7,.1});
    B.Stud({5.47,0.,29.31},FVector(3.32,5.25,6.18),Cinder,F::Enamel,12);
    B.Stud({8.37,0.,30.6},FVector(.83,1.16,2.13),Iris,F::Ember);
    B.Stud({14.8,0.,19.93},FVector(4.7,3.63,2.27),Jade,F::Enamel,10);
    // Single rostral scale over the paired heat pits. A bone rim ties
    // the upper lips together without filling the tongue channel.
    B.Stud({41.71,0.,2.68},FVector(3.91,6.67,4.36),Ash,F::Leather,13);
    B.Rod({{40.72,-8.2,-2.2},{43.81,-5.2,-2.14},{44.62,-2.13,-2.11},
           {44.94,0.,-1.86},{44.62,2.13,-2.11},{43.81,5.2,-2.14},{40.72,8.2,-2.2}},
           1.11,0x8d6450,F::Leather,7);
    B.Rod({{33.7,0.,10.1},{38.4,0.,9.61},{41.92,0.,6.82},{44.66,0.,4.99},{45.95,0.,2.11}},
          1.,Slate,F::Leather,7,{1.,1.29,1.66,1.14,.04});
}

// A curved iris, a fine ring of fire, then the vertical slit and catchlight.
// The horns cast real shadows over these eyes. Only the rim glows.
static void Eye(FBench& B,double S)
{
    constexpr int32 Count=26;
    auto Glass=[&](int32 I,int32 J)->FPoint
    {
        constexpr double Y[]={9.1,8.9,8.11,7.83,7.56,6.42,6.21,5.07,3.96,2.21,1.11,.49,.04};
        constexpr double Z[]={6.6,6.12,5.7,5.6,5.2,4.83,4.63,4.34,4.04,3.93,3.91,2.9,.11};
        constexpr double Depth[]={-3.43,-.86,.11,.32,.97,1.16,1.22,2.01,2.36,2.58,2.64,2.73,2.85};
        constexpr uint32 D[]={Scale,Coal,Chalk,Onyx,Onyx,Leaf,Sun,Iris,Iris,Cinder,Onyx,Onyx,Onyx};
        const double A=Tau*J/Count,C=Cos(A),T=Sin(A);
        return {{Depth[I]-.82*C*C*.083*Y[I],Y[I]*C,Z[I]*T+.23*S*Y[I]*C},
                D[I],(I==7||I==8)?.84+.21*Cos(11.*A):1.};
    };
    B.Grid(F::Enamel,13,Count,true,Glass);
    B.Grid(F::Ember,2,Count,true,[&](int32 I,int32 J)
    {
        auto P=Glass(I+6,J);P.At.X+=.074;
        P.At.Y*=.976+.024*I;
        return P;
    });
    B.Stud({2.87,-1.83*S,1.71},FVector(.43,.81,.52),Ivory,F::Enamel);
    B.Pin({2.74,1.32*S,2.48},.31,Sun,F::Enamel);
}

// Independent maxillary hinges swing two hollow needles out of the
// sheaths. Attack and socket share the same distal point.
static FVector Needle(double S){return {1.8,-1.04*S,-16.8};}
static void Fang(FBench& B,double S)
{
    B.Stud({.1,.32*S,-.62},FVector(4.45,3.01,2.93),Lip,F::Leather);
    B.Rod({{.03,0.,.15},{1.87,.42*S,-3.7},{2.92,.64*S,-7.8},{3.15,-.04*S,-11.7},
           {2.63,-.62*S,-14.7},Needle(S)},1.,Ivory,F::Enamel,11,{2.61,2.58,2.13,1.59,.97,.06});
    B.Rod({{3.68,1.26*S,-3.45},{4.58,1.51*S,-7.4},{4.42,.66*S,-11.31},{3.14,-.22*S,-14.8}},
           1.,0x9d7547,F::Leather,6,{.28,.35,.23,.052});
}
static void Mandible(FBench& B,double S)
{
    constexpr int32 N=10;
    constexpr double X[]={-5.,-1.,5.,10.,16.,24.,31.,37.,40.7,42.8};
    constexpr double Y[]={12.8,12.7,11.1,9.,7.5,6.1,5.4,4.33,3.28,2.4};
    constexpr double W[]={4.3,10.4,10.8,9.86,8.84,7.86,7.55,6.09,4.21,.22};
    constexpr double D[]={3.7,6.1,6.8,6.2,5.3,4.9,4.6,4.2,3.03,.29};
    B.Grid(F::Leather,N,18,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=Tau*J/18.,C=Cos(A),T=-Sin(A);
        const double Shift=I>6?.44*(I-6):0.;
        const uint32 Colour=C>.61?Throat:C>.21?Lip:C<-.5?Dust:I%2?Ash:Chalk;
        return {{X[I],S*Y[I]+T*W[I],C*D[I]-3.91+Shift},Colour,.92+.11*Cos(A*6.)};
    });
    TArray<FVector> Mouth;
    for(int32 I=1;I<N-1;++I)
    {
        Mouth.Add({X[I],S*(Y[I]+W[I]*.8),D[I]*.6-3.72});
        if(I>=3)
        {
            const double V=S*(Y[I]+W[I]*.39),Z=D[I]-5.12+(I>6?.44*(I-6):0.);
            B.Rod({{X[I],V,Z-1.67},{X[I]-.5,V,Z+.83},{X[I]-2.02,V*.97,Z+3.38}},
                   1.,Ivory,F::Leather,7,{1.56,1.12,.07});
        }
    }
    B.Rod(Mouth,.92,Lip,F::Leather,7);
    B.Rod({{33.,S*9.,-6.4},{25.,S*12.,-6.66},{15.,S*14.1,-7.81},{6.,S*17.4,-8.15},{-2.,S*20.4,-8.1}},
           1.,Jade,F::Enamel,7,{.2,1.45,2.18,1.96,.25});
}
// Dark elastic floor of the mouth. It shares the jaw pitch and stretches
// across the cheeks, leaving both forward tips free to separate.
static void Gular(FBench& B)
{
    B.Grid(F::Leather,10,12,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double X[]={-3.,1.,5.,9.,15.,19.,23.,27.,31.,34.};
        constexpr double R[]={2.8,9.1,8.7,7.1,6.9,6.8,6.4,6.18,5.96,.33};
        const double A=J*Tau/12.,C=Cos(A);
        const uint32 Dye=C<-.42?Slate:I%2?Throat:Lip;
        return {{X[I],R[I]*Sin(A)*(-1.),-4.66+C*(I==9?.27:2.36)},Dye};
    });
    for(double S:{-1.,1.})
        B.Rod({{.4,S*4.,-2.81},{8.,S*4.3,-2.16},{16.,S*3.7,-2.31},{24.,S*4.2,-2.4},{30.,S*5.,-3.76}},
               1.,0x912e30,F::Leather,6,{.35,.87,1.02,.81,.23});
}
static void Fire(FBench& B)
{
    B.Stud({0.,0.,0.},FVector(8.,11.,6.51),Throat,F::Leather,12);
    B.Stud({5.11,0.,.15},FVector(5.3,8.53,4.93),Cinder,F::Enamel,13);
    B.Stud({8.08,0.,0.},FVector(4.24,5.69,3.4),Iris,F::Ember,13);
    for(double S:{-1.,1.})
        B.Rod({{7.75,S*2.,-2.1},{9.45,S*5.,-2.76},{10.3,S*7.8,-1.51},{11.7,S*9.31,.79}},
               1.,Sun,F::Ember,6,{.15,.66,1.08,.06});
}
static void Taste(FBench& B)
{
    B.Rod({{0.,0.,-.4},{12.,0.,-.2},{22.,0.,1.04},{30.,0.,.56},{36.,0.,-.5}},
           1.,Tongue,F::Enamel,8,{1.68,1.8,1.53,1.36,.97});
    for(double S:{-1.,1.})
        B.Rod({{35.,0.,-.45},{38.,S*1.16,-1.17},{44.,S*4.63,-1.85},{49.,S*5.88,-.43}},
               1.,Tongue,F::Enamel,7,{1.1,.94,.73,.061});
}

// Separate the lash from its slow gathering motion. The fang frames are
// children of the skull, so a moving target is still met at contact.
struct FMotion
{
    double Time=0.,Step=0.,Live=1.,Down=0.,Breath=0.,Travel=0.,Sway=0.,Reel=0.;
    double Gather=0.,Flare=0.,Spread=0.,Open=0.,Heat=0.,TasteAir=0.;
    double Drive=0.,Pulse=0.,Release=0.,Settle=0.,Trail=0.;
    FVector Direction;
    FTransform Head=FTransform::Identity;
    FTransform Tooth[2];

    explicit FMotion(const FCritterPose& P)
    {
        Time=P.Time;Step=P.Stride;
        Direction=FVector(P.Forward,P.Strafe,0.);
        Down=P.Down;Live=1.-Down;
        const bool Heavy=P.Action=="heavy",Bite=P.Action=="light"||Heavy||P.Action=="bash";
        const bool Cast=P.Action=="cast";
        const double L=P.Before,R=P.After,U=P.Progress;
        Breath=Sin(Time*2.59)*Live;
        Travel=P.Move*Live;
        Sway=Sin(Time*1.68)*Live;
        const double Stun=P.Action=="stagger"?Sweep(U,.0,.19,.33,1.):0.;
        Reel=FMath::Max(P.Hit*.86,Stun)*Live;
        const double Dart=P.Action=="dodge"?Sweep(U,.0,.33,.5,1.):0.;
        Gather=(Bite||Cast)?Sweep(L,0.,.52,Heavy?.64:.59,1.):0.;
        const double Snap=Bite?Ease(L,Heavy?.626:.466,.997)*(1.-Ease(R,.06,.79)):0.;
        Heat=Cast?Ease(L,.04,.88)*(1.-Ease(R,.27,.94)):0.;
        const double Spit=Cast?Ease(L,.66,1.)*(1.-Ease(R,.09,.87)):0.;
        Drive=Snap*(Heavy?1.:.83)+.36*Spit;
        const double Over=Heavy?Gather:Cast?Heat*.65:0.;
        // The base of the S opens first. The hood and throat catch up
        // after contact and the smaller recoil runs down to the spur.
        Pulse=Bite?Sweep(L+R,Heavy?.40:.31,Heavy?.76:.65,.79,1.11):
            Cast?Sweep(L+R,.35,.74,.81,1.06):0.;
        Release=(Bite?1.:Cast?.65:0.)*Sweep(R,.0,.19,.21,.56);
        Settle=(Bite?1.:Cast?.65:0.)*Sweep(R,.23,.56,.61,.97);
        Trail=FMath::Lerp(4.,23.,Ease(P.Gap,119.,178.))*Snap;
        Flare=FMath::Max(Heat,Gather);
        Spread=FMath::Clamp(.789+.042*Breath+.211*Flare+.16*P.Guard-.39*Snap-.12*Travel-.29*Reel-.14*Release+.085*Settle,.21,1.)*Live;
        const double Lift=Bite?Ease(L,.15,.77)*(1.-Ease(R,.0,.54)):0.;
        const double Close=Bite?Ease(L,.83,.99)*(1.-Ease(R,.08,.48)):0.;
        const double Look=Time-3.87*FMath::FloorToDouble(Time/3.87);
        const double Retract=Bite||Cast?Sweep(U,.0,.15,.81,1.):0.;
        TasteAir=Sweep(Look,.52,.83,1.12,1.39)*(1.-Reel)*(1.-Retract)*Live;
        Open=(2.9+1.72*Breath+3.8*TasteAir+Heat*38.+Lift*(Heavy?43.:32.)-Close*(Heavy?27.:21.)+
              12.*Reel)*Live+10.*Down;
        const double FangPitch=-62.+77.*Lift+64.*Heat+22.*Reel*(1.-Snap);
        const double Flick=2.*Sin(Step+.6)*Travel;
        const double Pitch=-8.+2.21*Breath+8.*Gather+12.*Over-12.*Spit+17.*Reel-3.5*Travel+5.6*Heat;
        const double Yaw=4.11*Sway+7.2*Gather-17.2*Reel-11.*Travel*P.Strafe+Flick;
        const double Roll=2.37*Cos(Time*1.49)*Live+3.7*Sway-8.4*Gather+5.3*Reel+1.9*Flick;
        const FQuat A=Arc(FMath::Lerp(Pitch,Heavy?-14.:-8.,Snap),
                          FMath::Lerp(Yaw,.0,Snap),FMath::Lerp(Roll,.0,Snap));
        const FQuat Q=FQuat::Slerp(A,Arc(-7.,19.,42.),Ease(Down,.13,1.));
        FVector Nose(21.+2.45*Breath+3.*Sway-(Heavy?31.:21.)*Gather-17.*Reel+17.*Spit+4.*Travel-18.*Dart,
                     7.51*Sway+12.2*Gather-18.*Reel+2.66*Flick-8.*P.Strafe*Travel+16.*Dart,
                     153.+3.14*Breath+9.*Over-10.*Gather+9.2*Heat-5.2*Spit-9.*Travel+Flick+4.9*Reel-17.*Dart);
        for(int32 I=0;I<2;++I)
        {
            const double S=I==1?1.:-1.;
            Tooth[I]=FTransform(Arc(FangPitch,S*2.,S*3.),{31.56,9.48*S,-4.42});
        }
        const FVector Tip=Q.RotateVector(Tooth[1].TransformPosition(Needle(1.)));
        const double Goal=FMath::Clamp(P.Gap,119.,178.)-16.;
        Nose=FMath::Lerp(Nose,FVector(Goal-Tip.X,0.,(Heavy?121.:116.)-Tip.Z),Snap);
        if(Bite)
        {
            // Carry the bite through its target instead of stopping at
            // full extension. The offset vanishes on the contact frame.
            const double Pass=(L-1.)*P.Impact+R*(1.-P.Impact);
            Nose+=FVector(42.,Heavy?-48.:-82.,Heavy?-121.:-68.)*
                (Pass*(1.-Ease(FMath::Abs(Pass),0.,.085)));
        }
        Nose+=FVector(0.,-4.8,-7.8)*Release+FVector(-5.3,2.7,2.4)*Settle;
        const double Fall=Ease(Down,.02,.91);
        Nose=FMath::Lerp(Nose,FVector(43.,44.,43.),Fall);
        Nose.Z+=7.8*Sweep(Down,.62,.83,.87,1.);
        Head=FTransform(Q,Nose);
    }

    // Recover from the actual pose of an interrupted bite or fire cast.
    // The mesh, sockets and ornaments all use this same blended frame.
    void Recover(const FMotion& From,double Weight)
    {
        auto Mix=[Weight](double& A,double B){A=FMath::Lerp(A,B,Weight);};
        Direction=FMath::Lerp(Direction,From.Direction,Weight);
        Mix(Time,From.Time);Mix(Live,From.Live);Mix(Down,From.Down);
        Step+=FMath::FindDeltaAngleRadians(Step,From.Step)*Weight;
        Mix(Breath,From.Breath);Mix(Travel,From.Travel);Mix(Sway,From.Sway);
        Mix(Reel,From.Reel);Mix(Gather,From.Gather);
        Mix(Flare,From.Flare);Mix(Spread,From.Spread);Mix(Open,From.Open);
        Mix(Heat,From.Heat);Mix(TasteAir,From.TasteAir);Mix(Drive,From.Drive);
        Mix(Pulse,From.Pulse);Mix(Release,From.Release);Mix(Settle,From.Settle);
        Mix(Trail,From.Trail);
        Head=FTransform(FQuat::Slerp(Head.GetRotation(),From.Head.GetRotation(),Weight),
            FMath::Lerp(Head.GetLocation(),From.Head.GetLocation(),Weight));
        for(int32 I=0;I<2;++I)Tooth[I].SetRotation(
            FQuat::Slerp(Tooth[I].GetRotation(),From.Tooth[I].GetRotation(),Weight));
    }
};

// The anchored coil opens into the lunge from the inside out. The outer
// half counterbalances with a delayed wave travelling toward the tail.
static FVector Coil(const FMotion& M,double T)
{
    const double R=81.-41.*Ease(T,.37,1.);
    // Keep resting ripples out of the two load-bearing runs.
    // The spur and neck continue to undulate freely.
    const double Free=1.-Ease(T,.03,.27)*(1.-Ease(T,.66,1.));
    const double Drag=Sin(M.Step-T*7.71)*M.Travel*Free;
    const double Wave=Sin(2.8*M.Time-5.7*T)*M.Live*Free;
    const double A=1.5*UE_DOUBLE_PI-5.72*(1.-T)+.14*Wave*(1.-T)+.08*Drag;
    const double Curl=Ease(1.-T,.77,1.);
    const double Slide=Ease(T,.38,1.);
    const double Radius=R+3.8*Drag+1.65*Wave+
        (6.9*M.Gather-4.1*M.Pulse+3.1*M.Settle)*(1.-Slide);
    const double X=-29.+Radius*Cos(A)+15.6*M.Drive*Slide+4.1*M.Breath*Slide*Free;
    const double Y=4.+Radius*Sin(A)+5.8*M.Sway*Slide*Free+8.*M.Drive*Slide;
    const double H=Width(FMath::Clamp(FMath::FloorToInt(T*Coils+.5),0,Coils));
    const double Lift=Curl*(14.+9.4*Wave+8.4*M.Drive+7.3*M.Gather+8.3*M.Release)*M.Live;
    const double Rise=Slide*Slide*Slide*(7.3+5.*M.Drive+3.*M.Gather);
    return {X,Y,.91*H+1.3+Lift+Rise};
}

// Alternate the pressure between two broad runs of belly scutes.
// Both supports use the same world-space grip as the upright rigs.
// A turn releases one side at a time. Interpolate their corrections
// along the coil so the neighbouring scale rings stay joined.
struct FSupport
{
    FVector Pivot,At;
    FQuat Twist;

    FSupport(FYardCreature& C,const FMotion& M,double T,bool Second)
    {
        Pivot=At=Coil(M,T);
        // Sidewinding trades the load twice per stride. Match the
        // displacement of the supporting scales to the root's travel.
        const double Phase=2.*M.Step/Tau+(Second?.5:0.);
        const double U=Phase-FMath::FloorToDouble(Phase);
        const double Fly=FMath::Max(0.,(U-.48)/.52);
        const double Weight=Ease(M.Travel,.025,.32);
        const double Lift=(.5-.5*Cos(Tau*Fly))*Weight;
        const double Length=.5*FUndeadMotion::Cycle(128.,M.Direction.Y)*FMath::Clamp(M.Travel,.39,1.);
        At+=M.Direction*(Length*(.24-U+Ease(Fly))*Weight);
        At.Z+=5.3*Lift;
        double Yaw=0.;
        // While travelling the stride already accounts for ground
        // speed. Hand the anchor to the pivot solver as we slow down.
        C.Motion.Plant(Second,FMath::Max(Lift,.4*Weight),M.Down,At,Yaw);
        // The rear support is almost a metre from the pivot. Follow
        // its held angle around the root. Limit the twist on a sudden
        // reversal to keep the middle of the coil from folding over.
        Twist=Arc(0.,FMath::Clamp(Yaw,-23.,23.));
        const double Lock=Ease(FMath::Abs(Yaw),1.,7.)*(1.-Weight);
        const FVector Held=Twist.RotateVector(Pivot);
        At.X=FMath::Lerp(At.X,Held.X,Lock);
        At.Y=FMath::Lerp(At.Y,Held.Y,Lock);
    }
    FVector Apply(FVector Point)const
    {
        return At+Twist.RotateVector(Point-Pivot);
    }
};

static void Segment(FYardCreature& C,int32 K,FVector A,FVector D)
{
    static const FName Names[]={
        "Tail01","Tail02","Tail03","Tail04","Tail05","Tail06","Tail07",
        "Tail08","Tail09","Tail10","Tail11","Tail12","Tail13","Tail14",
        "Neck01","Neck02","Neck03","Neck04","Neck05","Neck06",
        "Neck07","Neck08","Neck09","Neck10","Neck11","Neck12"};
    const FVector Axis=(D-A).GetSafeNormal(1.e-9,FVector::ForwardVector);
    const FVector N=K<Coils?FVector::UpVector:Cross(Axis,FVector::RightVector);
    const FQuat Q=FRotationMatrix::MakeFromXZ(Axis,N).ToQuat();
    const double L=K<Coils?33.-15.*Ease(K/14.,.39,.94):15.;
    const FTransform Part(Q,A,FVector(FVector::Dist(D,A)/L,1.,1.));
    C.Part(Names[K],Part,[K,L](FBench& B){ArmourRing(B,K,L);});
}

static void Spine(FYardCreature& C,const FMotion& M)
{
    constexpr double Front=4./Coils,Back=9./Coils;
    const FSupport A(C,M,Front,false),Bend(C,M,Back,true);
    auto Rest=[&](double T)
    {
        const FVector Point=Coil(M,T);
        const FVector Held=FMath::Lerp(A.Apply(Point),Bend.Apply(Point),Ease(T,Front,Back));
        return FMath::Lerp(Held,Point,Ease(T,Back,1.)*.68);
    };
    FVector Base=Rest(0.);
    const double Curl=16.+12.*M.Sway+19.*M.Flare-14.*M.Pulse+17.*M.Settle;
    C.Part("TailSpur",FTransform(Arc(Curl,227.+20.*M.Breath),Base),Barb);
    for(int32 K=0;K<Coils;++K)
    {
        const FVector B=Rest((K+1)/double(Coils));
        Segment(C,K,Base,B);
        Base=B;
    }
    // Re-sample the moving neck by arc length. Equal spacing lets the S
    // straighten without a large stretch at the skull or a pinched base.
    const FVector End=M.Head.GetLocation();
    const double Fold=Ease(M.Down,.02,.91);
    const FVector P1=FMath::Lerp(FVector(60.+12.*M.Drive+15.4*M.Pulse-8.3*M.Gather,
        -16.+6.*M.Sway+7.*M.Travel*Sin(M.Step-1.4)-7.*M.Release,
        56.-17.*M.Gather-4.2*M.Drive+8.2*M.Pulse-4.7*M.Settle),FVector(67.,-27.,49.),Fold);
    const FVector P2=FMath::Lerp(FVector(-66.-19.*M.Gather+107.*M.Drive-7.*M.Reel+12.8*M.Release,
        6.6-8.*M.Sway+23.*M.Gather+9.*M.Travel*Sin(M.Step-.72)-11.*M.Pulse,
        139.-14.*M.Gather-21.*M.Drive-9.6*M.Release+4.8*M.Settle),FVector(-53.,52.,54.),Fold);
    constexpr int32 Steps=48;
    FVector Path[Steps+1];
    double ArcLength[Steps+1];
    Path[0]=Base;ArcLength[0]=0.;
    for(int32 I=1;I<=Steps;++I)
    {
        const double U=I/double(Steps),V=1.-U;
        Path[I]=Base*(V*V*V)+P1*(3.*V*V*U)+P2*(3.*V*U*U)+End*(U*U*U);
        ArcLength[I]=ArcLength[I-1]+FVector::Dist(Path[I],Path[I-1]);
    }
    int32 Sample=1;
    for(int32 K=0;K<Discs;++K)
    {
        const double At=ArcLength[Steps]*(K+1)/Discs;
        while(Sample<Steps&&ArcLength[Sample]<At)++Sample;
        const double T=(At-ArcLength[Sample-1])/FMath::Max(.00001,ArcLength[Sample]-ArcLength[Sample-1]);
        const FVector B=FMath::Lerp(Path[Sample-1],Path[Sample],T);
        Segment(C,K+Coils,Base,B);
        Base=B;
        if(K==7){C.Socket("chest",B);C.Socket("shield",B+FVector(12.,0.,0.));}
    }
}
}

void YardCreatures::Basilisk(FYardCreature& C,const FCritterPose& P)
{
    using namespace YardBasilisk;
    FMotion M(P);
    if(P.Carry>0.)
    {
        const double Weight=P.Carry*(P.Action=="cast"?1.-Ease(P.Before,.0,.73):1.);
        M.Recover(FMotion(C.Outgoing()),Weight);
    }
    Spine(C,M);
    C.Part("Skull",M.Head,Upper);
    C.Part("Gular",FTransform(Arc(-M.Open),{.24,0.,-5.33},
           FVector(1.,.72+M.Open*.023,1.))*M.Head,Gular);
    const double H=M.Heat;
    const double Pulse=.12*Sin(M.Time*23.)*H;
    C.Part("Kindle",FTransform(Arc(0.),{5.+8.*H,0.,-7.4-2.1*H},FVector(.46+.71*H+Pulse))*M.Head,Fire);
    const double Lift=Sin(M.Time*27.)*M.TasteAir;
    C.Part("Fork",FTransform(Arc(-4.+4.*Lift,3.*Lift),{10.,0.,-6.4},FVector(.13+1.03*M.TasteAir,1.,1.))*M.Head,Taste);
    for(int32 I=0;I<2;++I)
    {
        const bool Right=I==1;
        const double S=Right?1.:-1.;
        const FTransform Lens(Arc(0.,46.*S,0.),{18.62,S*18.41,7.7});
        C.Part(Right?"RightIris":"LeftIris",Lens*M.Head,[S](FBench& B){Eye(B,S);});
        const FTransform Jaw(Arc(-M.Open,S*(.23+M.Open*.147),-S*M.Open*.087),{.24,S*.74,-5.33});
        C.Part(Right?"RightJaw":"LeftJaw",Jaw*M.Head,[S](FBench& B){Mandible(B,S);});
        const FTransform Blade=M.Tooth[I]*M.Head;
        C.Part(Right?"RightFang":"LeftFang",Blade,[S](FBench& B){Fang(B,S);});
        const FVector Point=Blade.TransformPosition(Needle(S));
        C.Socket(Right?"right":"left",Point);
        if(Right)
        {
            C.Socket("tip",Point);
            C.Socket("weapon",Blade.GetLocation());
        }
        const double Furled=1.-M.Spread;
        const double Fold=8.1*M.Release-4.9*M.Settle;
        const FQuat Fan=Arc(-6.+6.*M.Flare-M.Trail+28.*M.Down-Fold,
            S*(4.+43.*Furled)+4.7*M.Pulse,-S*(6.*Furled+Fold));
        const FTransform Joint(Fan,{-2.,S*4.,3.2+8.4*M.Down},FVector(1.,.49+.51*M.Spread,1.-.59*M.Down));
        C.Part(Right?"RightHood":"LeftHood",Joint*M.Head,[S](FBench& B){Hood(B,S);});
    }
    C.Socket("head",M.Head.TransformPosition({7.,0.,7.}));
    C.Socket("eyes",M.Head.TransformPosition({18.,0.,8.}));
    const FVector Breath=M.Head.TransformPosition({43.2,0.,-7.1-.29*M.Open});
    C.Socket("hand",Breath);C.Socket("muzzle",Breath);
}

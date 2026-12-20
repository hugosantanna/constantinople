#include "ValleyHomes.h"
#include "Passers.h"
#include "UpperLykos.h"
#include "Components/PointLightComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "ReferenceSkeleton.h"

// An invented domestic frontage for the Upper Lykos encounter. Follow the
// district's house.py joinery, quarters_palette.py clay and lime batches and
// household trades. Local +Y points through the door, distances are cm.
namespace RegiaValley
{
struct FPlot
{
    double Along,Bank,Half,Deep,High,Entry,Bay;
    const TCHAR* Walker;
    const TCHAR* Wash;
    const TCHAR* Tiles;
    uint32 Paint,Cloth;
};
static constexpr FPlot Plots[]={
    {-1450, 984,310,453,333,-112, 136,TEXT("P_Dyer_"),  TEXT("ShellWash"),TEXT("RussetPans"),0x9dd4ce,0x425b81},
    {-1450,-969,271,464,393,  94,-124,TEXT("P_Potter_"),TEXT("BuffWash"), TEXT("MarlPans"),  0xebaa76,0xb14736},
    {  375, 995,285,447,356, 101,-128,TEXT("P_Widow_"), TEXT("AshWash"),  TEXT("RosePans"),  0xbddea6,0xce924d},
    {  375,-978,325,466,322,-118, 141,TEXT("P_Guest_"), TEXT("PinkWash"), TEXT("UmberPans"), 0x8cadd6,0x548b84}
};
static constexpr int32 Count=UE_ARRAY_COUNT(Plots);
static constexpr double Inside=202.;
static constexpr double DoorOpen=97.;
static constexpr double ShutterOpen=151.;

// Grade E fiction. The first greeting responds to the bell, the redeemed
// token or the arrest. The other two can be heard on either side of the case.
struct FParishText
{
    const TCHAR* EN;
    const TCHAR* BR;
    const TCHAR* Read(bool PT)const{return PT?BR:EN;}
};
struct FHouseholdLines
{
    FParishText Name,News[3],Trade[2];
};
static constexpr FHouseholdLines Voices[]={
    {
        {TEXT("Theano, dyer"),TEXT("Theano, tintureira")},
        {
            {TEXT("I bring the wool in wet. I won’t wait for that bell."),
             TEXT("Recolho a lã ainda molhada. Não vou esperar aquele sino.")},
            {TEXT("Even the last woman in the queue got a loaf. My sister."),
             TEXT("Até a última da fila ganhou um pão. Era minha irmã.")},
            {TEXT("They took the steward away. My sister came home without bread."),
             TEXT("Levaram o feitor. Minha irmã voltou sem pão.")}
        },{
            {TEXT("Can you see my fingers from there? They stay red till Sunday."),
             TEXT("Dá pra ver meus dedos daí? Ficam vermelhos até domingo.")},
            {TEXT("Kyrillos swears this jar won’t leak. I’ll try it with water first."),
             TEXT("Kyrillos jura que esse jarro não vaza. Vou testar com água primeiro.")}
        }
    },{
        {TEXT("Kyrillos, potter"),TEXT("Kyrillos, oleiro")},
        {
            {TEXT("The jars knock together just before the bell. That’s my warning."),
             TEXT("Os jarros batem um no outro antes do sino. É o meu aviso.")},
            {TEXT("That wheat made a fine loaf. I burnt my tongue on the crust."),
             TEXT("Aquele trigo deu um belo pão. Queimei a língua na casca.")},
            {TEXT("The watch has the steward. I’ve got four bowls and no supper."),
             TEXT("A guarda levou o feitor. Tenho quatro tigelas e nada pra jantar.")}
        },{
            {TEXT("Tap the rim. A cracked pot answers with a cough."),
             TEXT("Dê um toque na borda. Pote rachado responde com uma tosse.")},
            {TEXT("Theano wants a jar that won’t leak. Ask who dropped the last one."),
             TEXT("Theano quer um jarro que não vaze. Pergunte quem derrubou o outro.")}
        }
    },{
        {TEXT("Marina, seamstress"),TEXT("Marina, costureira")},
        {
            {TEXT("I count the bolts sliding shut. Four means everyone’s home."),
             TEXT("Conto o barulho dos ferrolhos. Quatro. Todo mundo em casa.")},
            {TEXT("I wrapped half my loaf in linen. That’s tomorrow’s breakfast."),
             TEXT("Guardei metade do pão num pano de linho. É pra amanhã.")},
            {TEXT("They marched the steward past my door. The queue went home hungry."),
             TEXT("Passaram com o feitor pela minha porta. A fila voltou com fome.")}
        },{
            {TEXT("Saint Thekla’s? End of the lane. The door between the two lamps."),
             TEXT("Santa Tecla? No fim da rua. A porta entre as duas lamparinas.")},
            {TEXT("I can spot a crooked hem from here. Even yours."),
             TEXT("Daqui eu vejo qualquer barra torta. Até a sua.")}
        }
    },{
        {TEXT("Markos, water carrier"),TEXT("Markos, aguadeiro")},
        {
            {TEXT("At dawn I wait for the last pair of feet to go back down."),
             TEXT("Ao amanhecer, espero o último par de pés descer.")},
            {TEXT("The queue got bread. I made three trips with water for them."),
             TEXT("Saiu pão pra todo mundo na fila. Levei água pra eles três vezes.")},
            {TEXT("I carried water down the whole queue. It was all they had."),
             TEXT("Levei água pra fila toda. Era só o que tinham.")}
        },{
            {TEXT("A word of advice! Carry two jars. One pulls you sideways uphill."),
             TEXT("Um conselho! Leve dois jarros. Com um só, você sobe de lado.")},
            {TEXT("Marina sewed a pad for my shoulder. I owe her a jar of water."),
             TEXT("Marina costurou uma almofada pro meu ombro. Devo um jarro a ela.")}
        }
    }
};
static_assert(UE_ARRAY_COUNT(Voices)==Count);

struct FConversation
{
    int32 Next=0,LastEnding=0;

    const TCHAR* Say(int32 I,bool PT,int32 Ending)
    {
        const int32 Outcome=Ending==1||Ending==2?Ending:0;
        if(Outcome!=LastEnding){LastEnding=Outcome;Next=0;}
        const auto& V=Voices[I];
        const auto& Line=Next==0?V.News[Outcome]:V.Trade[Next-1];
        Next=(Next+1)%3;
        return Line.Read(PT);
    }
};

// The turn into the opening is sampled once when the bell sounds. Use arc
// length on the way home and out again, including a reversed dusk transition.
struct FErrand
{
    static constexpr int32 Bend=14;
    FVector Path[Bend+2]{},Place=FVector::ZeroVector;
    double Arc[Bend+2]{},Along=0.,Clock=0.,Delay=0.,Latch=0.;
    bool Flee=false,First=true;

    // The player can only walk within 335 cm of the lane centre. Allow a
    // call across the verge, including from the middle of the road.
    double CallScore(const FVector& Delta,const FVector& View)const
    {
        if(First||Flee||Latch>0.||Place.Y>-110.)return -1.;
        if(FMath::Abs(Delta.Z)>150.||Delta.SizeSquared2D()>FMath::Square(875.))return -1.;
        const double Facing=Delta.GetSafeNormal2D().Dot(View);
        if(Facing<.70)return -1.;
        return Delta.Size2D()+450.*(1.-Facing);
    }

    static FVector Day(int32 I,double T)
    {
        const auto& P=Plots[I];
        const double S=P.Entry<0.?1.:-1.;
        const double Phase=T*(2.*UE_DOUBLE_PI/(14.6+I*.82))+.91+I*1.748;
        const double U=FMath::SmoothStep(-.77,.77,FMath::Sin(Phase));
        const auto A=FVector(P.Bay+S*65.,-171.-I*13.,0.);
        const auto B=FVector(P.Entry-S*85.,-386.+I*7.,0.);
        return A+(B-A)*U-FVector(0.,130.*U*(1.-U),0.);
    }
    void Route(int32 I)
    {
        const double X=Plots[I].Entry;
        const FVector Start=Place,Corner(X,Start.Y+28.,0.),End(X,-92.,0.);
        Path[0]=Start;
        for(int32 J=1;J<=Bend;++J)
        {
            const double U=double(J)/Bend,V=1.-U;
            Path[J]=Start*(V*V)+Corner*(2.*U*V)+End*(U*U);
        }
        Path[Bend+1]=FVector(X,Inside,0.);
        for(int32 J=1;J<=Bend+1;++J)Arc[J]=Arc[J-1]+FVector::Dist(Path[J-1],Path[J]);
    }
    void Move(int32 I,double Dt,double Dusk)
    {
        const bool Night=Dusk>=(Flee?.245-I*.016:.32+I*.025);
        if(First)
        {
            First=false;
            Place=Day(I,Clock);
            if(Dusk>=.65)
            {
                Route(I);
                Place=Path[Bend+1];
                Along=Arc[Bend+1];
                Latch=1.;
                Flee=true;
                return;
            }
        }
        if(Night!=Flee)
        {
            Flee=Night;
            Delay=Flee?.16+I*.12:.08+(Count-I)*.085;
            if(Flee&&Along==0.)Route(I);
        }
        if(Delay>0.)
        {
            const double Wait=FMath::Min(Delay,Dt);
            Delay-=Wait;
            Dt-=Wait;
        }
        if(!Flee&&Along==0.)
        {
            Clock+=Dt;
            Place=Day(I,Clock);
            return;
        }
        if(Flee&&Along>=Arc[Bend+1])
        {
            Latch=FMath::Min(1.,Latch+Dt/.98);
            return;
        }
        if(!Flee&&Latch>0.)
        {
            Latch=FMath::Max(0.,Latch-Dt/1.03);
            return;
        }
        const double Pace=Flee?275.+4.*I:-163.;
        Along=FMath::Clamp(Along+Dt*Pace,0.,Arc[Bend+1]);
        int32 J=1;
        while(J<=Bend&&Arc[J]<Along)++J;
        const double U=(Along-Arc[J-1])/(Arc[J]-Arc[J-1]);
        Place=FMath::Lerp(Path[J-1],Path[J],U);
    }
    // Rotate the door first, followed by the two shutters. The last
    // shutter cannot conceal a resident who has yet to cross the sill.
    double Angle(int32 Leaf)const
    {
        if(Leaf==0)return DoorOpen*(1.-FMath::SmoothStep(0.,.72,Latch));
        const double Start=Leaf==1?.13:.29;
        return (Leaf==1?-1.:1.)*ShutterOpen*(1.-FMath::SmoothStep(Start,Start+.71,Latch));
    }
};

enum class ECoat : uint8 { Wash,Stone,Brick,Oak,Tile,Fabric,Iron,Bronze,Plain,Fire,Total };
struct FSurface
{
    TArray<FVector> V,N;
    TArray<FVector2D> UV;
    TArray<FProcMeshTangent> T;
    TArray<FLinearColor> C;
    TArray<int32> Faces;
};

// Reuse the district's cooked materials with their original metric repeats.
// Only the newly generated corners, ironwork and vessels are local geometry.
struct FJoinery
{
    FSurface Parts[int32(ECoat::Total)];
    const FPlot& Plot;
    explicit FJoinery(const FPlot& House):Plot(House){}
    static FLinearColor Dye(uint32 Hex,double Shade)
    {
        auto C=FLinearColor::FromSRGBColor(FColor(uint8(Hex>>16),uint8(Hex>>8),uint8(Hex)));
        C*=float(Shade);C.A=1;
        return C;
    }
    FVector2D Repeat(ECoat Mat)const
    {
        switch(Mat)
        {
        case ECoat::Wash:return FVector2D(!FCString::Strcmp(Plot.Wash,TEXT("AshWash"))||
            !FCString::Strcmp(Plot.Wash,TEXT("BuffWash"))?134.:578.2);
        case ECoat::Stone:return FVector2D(218.);
        case ECoat::Brick:return FVector2D(452.);
        case ECoat::Oak:return FVector2D(48.,181.);
        case ECoat::Tile:return FVector2D(420.);
        case ECoat::Fabric:return FVector2D(42.);
        case ECoat::Iron:return FVector2D(45.);
        case ECoat::Bronze:return FVector2D(73.);
        default:return FVector2D(100.);
        }
    }
    void Face(ECoat Mat,FVector A,FVector B,FVector C,FVector D,uint32 Colour=0xffffff,double Shade=1.)
    {
        auto& P=Parts[int32(Mat)];
        const int32 V0=P.V.Num();
        const FVector Axis=(B-A).GetSafeNormal();
        const FVector Normal=FVector::CrossProduct(Axis,D-A).GetSafeNormal();
        const FVector Vertical=FVector::CrossProduct(Normal,Axis);
        const auto Paint=Dye(Colour,Shade);
        const auto Scale=Repeat(Mat);
        const bool Grain=Mat==ECoat::Oak&&FVector::DistSquared(A,B)>FVector::DistSquared(A,D);
        const double U0=FVector::DotProduct(A,Axis),V1=FVector::DotProduct(A,Vertical);
        for(const auto& V:{A,B,C,D})
        {
            const double U=U0+FVector::DotProduct(V-A,Axis),W=V1+FVector::DotProduct(V-A,Vertical);
            P.V.Add(V);
            P.N.Add(Normal);
            P.T.Emplace(Grain?Vertical:Axis,true);
            P.UV.Add(Grain?FVector2D(W/Scale.X,U/Scale.Y):FVector2D(U/Scale.X,-W/Scale.Y));
            P.C.Add(Paint);
        }
        P.Faces.Append({V0,V0+2,V0+1,V0,V0+3,V0+2});
    }
    void Box(ECoat Mat,FVector Centre,FVector Extent,uint32 C=0xffffff,double Shade=1.)
    {
        const auto X=FVector(.5*Extent.X,0,0),Y=FVector(0,.5*Extent.Y,0),Z=FVector(0,0,.5*Extent.Z);
        auto Side=[&](FVector O,FVector U,FVector V)
        {
            Face(Mat,O-U-V,O+U-V,O+U+V,O-U+V,C,Shade);
        };
        Side(Centre-Y,X,Z);Side(Centre+Y,-X,Z);
        Side(Centre+X,Y,Z);Side(Centre-X,-Y,Z);
        Side(Centre+Z,X,Y);Side(Centre-Z,-X,Y);
    }
    void Rod(ECoat Mat,FVector A,FVector B,double R,uint32 C=0xffffff,int32 Steps=8,double R2=0.)
    {
        if(R2<=0.)R2=R;
        FVector X,Y;
        const auto Axis=(B-A).GetSafeNormal();
        Axis.FindBestAxisVectors(X,Y);
        Y=FVector::CrossProduct(Axis,X);
        FVector Prev=X;
        for(int32 J=1;J<=Steps;++J)
        {
            const double Angle=J*2.*UE_DOUBLE_PI/Steps;
            const auto Next=X*FMath::Cos(Angle)+Y*FMath::Sin(Angle);
            Face(Mat,A+R*Prev,A+R*Next,B+R2*Next,B+R2*Prev,C);
            Prev=Next;
        }
    }
    void Jar(FVector O,double K,uint32 Shade)
    {
        constexpr double Profile[][2]={{0,10},{12,18},{28,20},{35,15},{39,7},{45,7},{46,9},{49,9},{50,6},{39,5}};
        for(int32 J=1;J<int32(UE_ARRAY_COUNT(Profile));++J)
        {
            const auto& A=Profile[J-1];
            const auto& B=Profile[J];
            Rod(ECoat::Plain,O+FVector(0,0,K*A[0]),O+FVector(0,0,K*B[0]),K*A[1],
                J==3||J==6?0xe1af73:J==9?0x40261f:Shade,14,K*B[1]);
        }
        for(double S:{-1.,1.})
        {
            const auto A=O+K*FVector(S*7.,0,43),B=O+K*FVector(S*20.,0,43);
            Rod(ECoat::Plain,A,B,2.15*K,Shade,6);
            Rod(ECoat::Plain,B,O+K*FVector(S*17.,0,29),2.1*K,Shade,6);
        }
    }
    void Roof()
    {
        const double A=Plot.Half+31.,B=.5*Plot.Deep,H=Plot.High,R=H+116.;
        for(double S:{-1.,1.})
        {
            // Tile bedding and a line of separate half-round covers at the eaves.
            const double Edge=B+S*(B+38.);
            const FVector P(-S*A,Edge,H-12.),Q(S*A,Edge,H-12.),Z(0.,0.,7.);
            const FVector End(0.,B-Edge,R-H+12.);
            Face(ECoat::Tile,Q,P,P+End,Q+End);
            Face(ECoat::Oak,P-Z,Q-Z,Q+End-Z,P+End-Z,0x876249);
            Face(ECoat::Oak,Q-Z,P-Z,P,Q,0x9d7052);
            const int32 Rows=FMath::CeilToInt(2.*A/24.);
            for(int32 I=0;I<Rows;++I)
            {
                const auto At=FVector(-A+2.*A*(I+.5)/Rows,Edge+S*2.,H-12.);
                Rod(ECoat::Plain,At,At+End*.16,4.7,
                    I%3==0?0xaa6242:I%3==1?0xbb7453:0x975134,8,4.3);
            }
            // The gable and two projecting rakes on either end of the ridge.
            const double X=S*Plot.Half;
            Face(ECoat::Wash,{X,B-S*B,H},{X,B+S*B,H},{X,B+S*.3,R-5},{X,B-S*.3,R-5});
            for(double J:{-1.,1.})
                Rod(ECoat::Oak,{S*A,B+J*(B+39.),H-18},{S*A,B,R-3},8.,0xb58e69,8);
        }
        for(int32 J=0;J<17;++J)
        {
            const double U=-A+2.*A*J/17.;
            Rod(ECoat::Plain,{U,B,R},{U+2.*A/17.+1.5,B,R},10.,J%3?0xaf5f43:0xc67855,12,8.1);
        }
        for(int32 J=-4;J<=4;++J)
        {
            const double X=(A-46.)*J*.25;
            Box(ECoat::Oak,{X,-15,H-30},{13,61,16},0xc6976a);
            Box(ECoat::Oak,{X,-40,H-33},{15,9,17});
        }
        Box(ECoat::Oak,{0.,-11.,H-25.},{2.*Plot.Half+25,20,18});
    }
    // These gables face the walker long before the front of a house comes
    // into view. Fixed, barred vents stay covered by an interior textile.
    void Gable(int32 Index,double S)
    {
        const double X=S*Plot.Half,Y=.5*Plot.Deep,H=Plot.High;
        const double W=Index%2?76.:115.,Z=Index%2?183.:199.;
        Box(ECoat::Fabric,{X+S*2.,Y,Z},{4,W,93},0x272422);
        for(double D:{-1.,1.})
        {
            const double SideY=Y+D*W*.5;
            Box(ECoat::Oak,{X+S*6.,SideY,Z},{12,9,104});
            Box(ECoat::Oak,{X+S*9.,Y,Z+48*D},{21,W+31,12});
            Rod(ECoat::Oak,{X+S*3.,Y+S*(W*.5+15.)*D,Z+51.},
                {X+S*3.,Y+S*(W*.5+61.)*D,H-31.},5.,0xc79971,5);
            Rod(ECoat::Oak,{X+S*4.,Y+116.*D,H-18.},{X+S*4.,Y,H+47.},5.6,0xd4ac79,5);
            for(int32 J=0;J<2;++J)
                Box(ECoat::Brick,{X+S*2.,Y+D*(.5*W+13.),Z+J*43.-29.},{6,19,9});
        }
        for(int32 J=-2;J<=2;++J)
            Box(ECoat::Oak,{X+S*6.,Y+J*W/6.,Z},{6,3.9,90},0xd3b285);
        for(double C:{-20.,18.})Box(ECoat::Oak,{X+S*10.,Y,Z+C},{6,W,4});
        Box(ECoat::Oak,{X+S*4.,Y,H+32.},{10,14,100});
        // Leave a deliberate break between stored goods and the doorway.
        if(Index%2)
        {
            // Seat the jars on one kerb rather than individual samples
            // of the uneven ground at the two ends of the lane.
            Box(ECoat::Stone,{X+S*38.,Y,-4.},{76.,194.,24.});
            for(int32 J=0;J<3;++J)
                Jar({X+S*(29.+J%2*15.),Y+(J-1)*64.,8.},J==1?1.55:1.14,J==1?0xb76948:0xc38d58);
        }
        else
        {
            for(double D:{-1.,1.})
                Rod(ECoat::Oak,{X,Y+92.*D,138.},{X+S*47.,Y+92.*D,138.},4.);
            Rod(ECoat::Oak,{X+S*42.,Y-103.,138.},{X+S*42.,Y+103.,138.},3.7);
            for(int32 J=0;J<7;++J)
            {
                const double U=Y+(J-3)*23.;
                const uint32 Shade=J%3?Plot.Cloth:0xe4cb9c;
                const double Bottom=47.+13.*FMath::Sin(1.4*J+Index);
                auto Prev=FVector(X+S*42.,U,145.);
                for(int32 K=1;K<=16;++K)
                {
                    const double A=K*UE_DOUBLE_PI/8.;
                    const FVector Next(X+S*(42.-5.*FMath::Sin(A)),U+6.*FMath::Sin(A),
                        Bottom+.5*(145.-Bottom)*(1.+FMath::Cos(A)));
                    Rod(ECoat::Fabric,Prev,Next,4.3,Shade,5);
                    Prev=Next;
                }
                Box(ECoat::Fabric,{X+S*42.,U,98.},{17.,20.,5.},0xe8bc81);
            }
        }
    }
    void Walls(int32 Index)
    {
        const double A=Plot.Half,D=Plot.Deep,H=Plot.High,U=Plot.Entry,B=Plot.Bay;
        const double Low=FMath::Min(U,B)-62.,High=FMath::Max(U,B)+62.;
        auto Panel=[&](double L,double R,double Z0,double Z1)
        {
            if(Z1<=Z0||L>=R)return;
            Box(ECoat::Wash,{(L+R)*.5,14.,(Z0+Z1)*.5},{R-L,28.,Z1-Z0});
            if(Z0<0.)
            {
                Box(ECoat::Stone,{(L+R)*.5,11.,18.},{R-L,30.,76.});
                Box(ECoat::Brick,{(L+R)*.5,8.,59.},{R-L,29.,10.});
            }
        };
        Panel(-A,Low,-20.,H);
        Panel(Low+124,High-124,-20.,H);
        Panel(High,A,-20.,H);
        Panel(U-62.,U+62.,216.,H);
        Panel(B-62.,B+62.,-20.,107.);
        Panel(B-62.,B+62.,218.,H);
        for(double S:{-1.,1.})
        {
            Box(ECoat::Wash,{S*(A-12),D*.5+14.,H*.5-10},{24,D-28,H+20});
            Box(ECoat::Stone,{S*(A-10),D*.5,18},{28,D,76});
            Box(ECoat::Oak,{S*(A-7.),-5.,H*.5+20.},{16,18,H-40});
            Box(ECoat::Oak,{S*(A+2.),D*.5,H-26.},{11.,D+14,14});
            for(double W:{.15,.85})
                Box(ECoat::Oak,{S*(A+1.),D*W,H*.5+18.},{8.,12,H-62});
            for(int32 I=0;I<5;++I)
                Box(ECoat::Brick,{S*(A-13.),-3,77.+I*31.},{I%2?32.:45.,6,14.});
            Gable(Index,S);
        }
        Box(ECoat::Wash,{0,D-13,H*.5-10},{2*A-48,26,H+20});
        Box(ECoat::Stone,{0,D*.5,0},{2*A-35,D,20});
        // The threshold rises only a few cm above the lane. The broad,
        // wear-darkened boards carry the resident the rest of the way in.
        Box(ECoat::Stone,{U,-8,1},{165,62,16});
        Box(ECoat::Oak,{0,D*.5+15.,10.},{2*A-47,D-42.,4.},0xc78f69);
        for(double S:{-1.,1.})
        {
            Box(ECoat::Oak,{U+S*62.,8.,114.},{10.,48.,213.});
            Box(ECoat::Brick,{U+S*77.,-5.,114.},{21.,19.,222.});
            Box(ECoat::Stone,{U+S*75.,-6.,209.},{28.,24.,19.});
            Box(ECoat::Oak,{B+S*60.,0.,164.},{11.,34.,121.});
        }
        Box(ECoat::Stone,{U,-4.,229.},{179,36,21});
        Box(ECoat::Oak,{U,-4.,217.},{128,33,9});
        // A shallow brick arch and a line of spokes over the timber lintel.
        for(int32 I=0;I<13;++I)
        {
            auto Arc=[&](double Angle,double Radius)
            {
                const double T=UE_DOUBLE_PI*Angle/13.;
                return FVector(U+Radius*FMath::Cos(T),-4.,240.+.62*Radius*FMath::Sin(T));
            };
            Face(ECoat::Brick,Arc(I+.04,61.),Arc(I+.04,76.),Arc(I+.96,76.),Arc(I+.96,61.),
                 I==6?0xffe6b4:0xffffff,I%3?.9:1.);
            Face(ECoat::Plain,Arc(I,1.),Arc(I,61.),Arc(I+1.,61.),Arc(I+1.,1.),0x36231c);
            if(I%2)Rod(ECoat::Iron,{U,-5,240},Arc(I+.5,62.),1.1);
        }
        Box(ECoat::Oak,{B,-6.,105.},{152,42,13});
        Box(ECoat::Oak,{B,-5.,219.},{145,32,14});
        for(int32 I:{-1,0,1})
        {
            Box(ECoat::Oak,{B+I*27.,9.,162.},{4.,5.,102.});
            Box(ECoat::Oak,{B,7.,162.+I*25.},{112.,5.,4.});
        }
        // Sill-height storage in the dim entry. Keep a clear passage from
        // the hinge to the interior stopping point.
        Box(ECoat::Oak,{B,83.,50.},{170,76,75});
        for(int32 I:{-1,0,1})Jar({B+I*44.,64.,88.},I?.69:.92,0xbd7046);
        Box(ECoat::Oak,{U,D-61.,50.},{175.,62.,73.});
        Jar({U+45.,D-59.,87.},1.08,0xc68250);
        Jar({U-19.,D-62.,87.},.82,0x825033);
        Roof();
    }
    // Stout planks, edge-hung pintles, a ring pull and through-bolts.
    // Every coordinate is measured from a real hinge axis.
    void Leaf(int32 Index)
    {
        const bool Door=Index==0;
        const double Side=Index==2?-1.:1.;
        const double W=Door?111.5:56.3,H=Door?200.:98.,Thick=Door?6.6:4.1;
        const int32 Boards=Door?7:4;
        const double Step=W/Boards;
        const uint32 C=Door?0xc18d61:Plot.Paint;
        Box(ECoat::Oak,{Side*W*.5,0,H*.5},{W-.6,Thick-1,H-.6},0x52341e);
        for(int32 J=0;J<Boards;++J)
            Box(ECoat::Oak,{Side*Step*(J+.5),0,H*.5},{Step-.49,Thick,H},C,.84+.06*(J*7%5));
        for(double F:{.17,.83})
        {
            const double Z=H*F,T=-Thick*.5-1.;
            Box(ECoat::Oak,{Side*W*.5,-T+1.4,Z},{W-3,4.6,Door?12.:8.},C,.85);
            Box(ECoat::Iron,{Side*W*.36,T,Z},{W*.72,2.,Door?5.4:4.2});
            Rod(ECoat::Iron,{0.,T,Z-8},{0.,T,Z+8},2.7);
            for(int32 J=0;J<Boards-1;++J)
            {
                const double U=Side*Step*(J+.39);
                Rod(ECoat::Bronze,{U,T-.6,Z},{U,T-2.8,Z},1.35,0xf6cc85,7,.66);
            }
        }
        Rod(ECoat::Oak,{Side*6,Thick*.5+2,H*.21},{Side*(W-6),Thick*.5+2,H*.79},4.5,C,4);
        if(!Door)return;
        Box(ECoat::Iron,{90,-4.6,103},{12.,3.,17.});
        Rod(ECoat::Bronze,{90,-4.,106},{90,-12.,106},3.1);
        FVector Prev(90,-11.,107.);
        for(int32 J=1;J<=18;++J)
        {
            const double A=J*2.*UE_DOUBLE_PI/18;
            const FVector Point(90+7.*FMath::Sin(A),-11.,100.+7.*FMath::Cos(A));
            Rod(ECoat::Bronze,Prev,Point,1.35,0xffdf9a,6);
            Prev=Point;
        }
    }
    FVector Furnish(int32 Index)
    {
        const double B=Plot.Bay;
        const double U=Plot.Entry+(Plot.Entry<0.?-128.:128.);
        const FVector Lamp(U,-54,192);
        // A hanging oil lamp with three suspension wires and a lit spout.
        Box(ECoat::Oak,{U,-28,252},{9,72,8});
        Rod(ECoat::Iron,{U,-9,230},{U,-43,251},2.);
        for(int32 J=0;J<3;++J)
        {
            const double A=J*2.*UE_DOUBLE_PI/3.;
            Rod(ECoat::Bronze,Lamp+FVector(9.*FMath::Cos(A),9.*FMath::Sin(A),0.),
                Lamp+FVector(0,0,60),.62,0xffffff,5);
        }
        Rod(ECoat::Bronze,Lamp-FVector(0,0,8.),Lamp,5.4,0xffffff,16,11.);
        Rod(ECoat::Bronze,Lamp,Lamp+FVector(0,0,2),11.,0xffca94,16);
        Rod(ECoat::Bronze,Lamp,Lamp+FVector(0,-15,1.5),5.4,0xffffff,9,2.);
        Rod(ECoat::Fire,Lamp+FVector(0,-15,2.),Lamp+FVector(.5,-16,9.),2.2,0xffba50,7,.28);
        // The potters leave wares at the sill. Two cloth households have a
        // striped, scalloped apron stretched between separate timber props.
        for(double S:{-1.,1.})
        {
            Box(ECoat::Oak,{B+S*75.,-34,25},{11,42,57});
            Box(ECoat::Oak,{B+S*75.,-34,4},{17,56,19});
        }
        Box(ECoat::Oak,{B,-35,55},{186,66,9});
        if(Index==1||Index==3)
        {
            Jar({B-63,-34,60.},.72,0xba7046);
            Jar({B-24,-40,60.},.91,0x955031);
            Jar({B+19,-31,60.},.76,0xbf8149);
            Jar({B+58,-44,60.},.48,0xa0502d);
        }
        else
        {
            for(double S:{-1.,1.})
            {
                Rod(ECoat::Oak,{B+S*92.,-4.,222.},{B+S*92.,-83.,246.},4.);
                Rod(ECoat::Oak,{B+S*92.,-4.,275.},{B+S*92.,-83.,246.},3.7);
            }
            Rod(ECoat::Oak,{B-98.,-83,245},{B+98.,-83,245},3.4);
            for(int32 J=0;J<11;++J)
            {
                const double X=B+(J-5.5)*17.;
                const uint32 C=J%3?Plot.Cloth:0xf4dfb4;
                const double Sag=4.*FMath::Sin((J+.5)*UE_DOUBLE_PI/11.);
                Face(ECoat::Fabric,{X,-84,249},{X+17.,-84,249},{X+17.,0,281},{X,0,281},C);
                Face(ECoat::Fabric,{X,-84,226.-Sag},{X+17.,-84,226.-Sag},{X+17.,-84,249},{X,-84,249},C);
                Face(ECoat::Fabric,{X,-84.4,229.-Sag},{X+17.,-84.4,229.-Sag},
                    {X+17.,-84.4,232.-Sag},{X,-84.4,232.-Sag},0xfad398);
                Rod(ECoat::Fabric,{X+8.5,-84.,226.-Sag},{X+8.5,-84.,218.-Sag},1.1,C,5,2.2);
            }
            for(int32 J=0;J<4;++J)
                Box(ECoat::Fabric,{B+2.*J,-41.,63.+5.5*J},{82.-3*J,51.,5.4},J%2?Plot.Cloth:0xdfc993);
            Jar({B-65.,-39.,60.},.73,0x975c42);
        }
        return Lamp;
    }
    UProceduralMeshComponent* Mount(APassers& Cast,const FTransform& Pose)const
    {
        const TCHAR* Names[]={Plot.Wash,TEXT("Rubble"),TEXT("OldBrick"),TEXT("Cedar"),Plot.Tiles,
            TEXT("Linen"),TEXT("Iron"),TEXT("Bronze"),nullptr,nullptr};
        static_assert(UE_ARRAY_COUNT(Names)==int32(ECoat::Total));
        auto* M=NewObject<UProceduralMeshComponent>(&Cast);
        M->SetMobility(EComponentMobility::Movable);
        M->SetGenerateOverlapEvents(false);
        M->SetCanEverAffectNavigation(false);
        M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        M->SetWorldTransform(Pose);
        M->SetCastShadow(true);
        int32 Section=0;
        for(int32 I=0;I<int32(ECoat::Total);++I)
        {
            const auto& P=Parts[I];
            if(P.Faces.IsEmpty())continue;
            UMaterialInterface* Surface=nullptr;
            if(Names[I])
            {
                const auto Path=FString::Printf(TEXT("/Game/Minerals/MI_%s.MI_%s"),Names[I],Names[I]);
                Surface=LoadObject<UMaterialInterface>(nullptr,*Path);
            }
            if(!Surface)
            {
                const bool Flame=I==int32(ECoat::Fire);
                auto* Parent=LoadObject<UMaterialInterface>(nullptr,Flame?
                    TEXT("/Game/Minerals/M_Stone_Glow_Shell.M_Stone_Glow_Shell"):
                    TEXT("/Game/Minerals/M_Stone_Shell.M_Stone_Shell"));
                if(Parent)
                {
                    auto* Swatch=UMaterialInstanceDynamic::Create(Parent,M);
                    Swatch->SetVectorParameterValue(TEXT("Pigment"),FLinearColor::White);
                    Swatch->SetScalarParameterValue(TEXT("Roughness"),.76f);
                    if(Flame)Swatch->SetVectorParameterValue(TEXT("Glow"),FLinearColor(6.4f,1.35f,.12f));
                    Surface=Swatch;
                }
            }
            M->CreateMeshSection_LinearColor(Section,P.V,P.Faces,P.N,P.UV,P.C,P.T,false,false);
            if(Surface)M->SetMaterial(Section,Surface);
            ++Section;
        }
        M->RegisterComponent();
        M->SetComponentTickEnabled(false);
        return M;
    }
};

struct FHome
{
    FTransform Axes;
    TWeakObjectPtr<UProceduralMeshComponent> House,Leaves[3];
    TWeakObjectPtr<UPointLightComponent> Lamp;
    FErrand Resident;
    FConversation Conversation;
    FNeighbour Person;
    FRegiaTrack Run;
    float RunStride=0.f,Running=0.f;
    float LastLight=-1.f;
    double LastLatch=-1.;
    // The visitor's second clip is the district running stride (visitor.py).
    // Its first joints form the common adult skeleton. Retain each resident's
    // rest lengths and apply only the movement away from those points.
    void FitRun(const USkeletalMesh& Model,const USkeletalMesh& Source,const FRegiaRig& Runner)
    {
        const auto& Here=Model.GetRefSkeleton();
        const auto& There=Source.GetRefSkeleton();
        const auto& From=There.GetRefBonePose();
        const auto& To=Here.GetRefBonePose();
        if(To.Num()<2||To.Num()>From.Num()||Runner.Joints!=From.Num()||Runner.Talk.Keys<2||
            There.GetBoneName(1)!="pelvis"||From[1].GetLocation().Z<1.)return;
        for(int32 J=0;J<To.Num();++J)
            if(Here.GetBoneName(J)!=There.GetBoneName(J)||Here.GetParentIndex(J)!=There.GetParentIndex(J))return;
        const double K=To[1].GetLocation().Z/From[1].GetLocation().Z;
        if(K<.75||K>1.25)return;
        RunStride=float(Runner.Stride*(2.54/1.38)*K);
        Run.Keys=Runner.Talk.Keys;
        Run.Duration=Runner.Talk.Duration;
        Run.Frames.Reserve(Run.Keys*To.Num());
        for(int32 I=0;I<Run.Keys;++I)for(int32 J=0;J<To.Num();++J)
        {
            auto Frame=Runner.Talk.Frames[I*Runner.Joints+J];
            const FVector Offset=FVector(Frame.GetTranslation())-From[J].GetLocation();
            Frame.SetTranslation(FVector3f(To[J].GetLocation()+K*Offset));
            Run.Frames.Add(Frame);
        }
    }
    void Dash(UPoseableMeshComponent& Body,const FRegiaRig& Rig)const
    {
        const auto& N=Person;
        const auto& Rest=N.Expression?Rig.Talk:Rig.Idle;
        if(Body.BoneSpaceTransforms.Num()!=Rig.Joints)return;
        for(int32 J=0;J<Rig.Joints;++J)
        {
            auto Gait=Run.At(N.Walk,Rig.Joints,J);
            if(Running<1.f)Gait.BlendWith(Rig.Walk.At(N.Walk,Rig.Joints,J),1.f-Running);
            if(N.WalkAlpha<1.f)Gait.BlendWith(Rest.At(N.Rest,Rig.Joints,J),1.f-N.WalkAlpha);
            Body.BoneSpaceTransforms[J]=FTransform(Gait);
        }
        Body.RefreshBoneTransforms();
    }
    FVector Position()const
    {
        FVector P=Axes.TransformPosition(Resident.Place);
        const double Ground=FUpperLykos::Floor(P.X,P.Y);
        const double Ramp=FMath::SmoothStep(-60.,-15.,Resident.Place.Y);
        const double Sill=Axes.GetLocation().Z+9.+3.*FMath::SmoothStep(-14.,10.,Resident.Place.Y);
        P.Z=FMath::Lerp(Ground,Sill,Ramp);
        return P;
    }
    void Rotate()
    {
        if(LastLatch==Resident.Latch)return;
        LastLatch=Resident.Latch;
        for(int32 K=0;K<3;++K)
        {
            const FQuat Swing(FVector::UpVector,FMath::DegreesToRadians(Resident.Angle(K)));
            Leaves[K]->SetWorldRotation(Axes.GetRotation()*Swing);
        }
    }
    double Opening(int32 Leaf)const
    {
        return FMath::RadiansToDegrees(Axes.GetRotation().AngularDistance(Leaves[Leaf]->GetComponentQuat()));
    }
    void Build(APassers& Cast,const FVector& Centre,int32 I)
    {
        const auto& P=Plots[I];
        auto O=Centre+FVector(P.Along,P.Bank,0.);
        O.Z=FUpperLykos::Floor(O.X,O.Y);
        Axes=FTransform(FRotator(0.,P.Bank>0.?0.:180.,0.),O);
        FJoinery Shell(P);
        Shell.Walls(I);
        const FVector Wick=Shell.Furnish(I);
        House=Shell.Mount(Cast,Axes);
        for(int32 K=0;K<3;++K)
        {
            FJoinery Leaf(P);
            Leaf.Leaf(K);
            const FVector Hinge=K==0?FVector(P.Entry-56.,32.,12.5):
                FVector(P.Bay+(K==1?-57.:57.),-18.,112.5);
            Leaves[K]=Leaf.Mount(Cast,FTransform(Axes.GetRotation(),Axes.TransformPosition(Hinge)));
        }
        Rotate();
        auto* Glow=NewObject<UPointLightComponent>(&Cast);
        Glow->SetMobility(EComponentMobility::Movable);
        Glow->SetIntensityUnits(ELightUnits::Candelas);
        Glow->SetIntensity(0.f);
        Glow->SetCastShadows(false);
        Glow->SetAttenuationRadius(368.f);
        Glow->SetSourceRadius(13.f);
        Glow->SetSoftSourceRadius(38.f);
        Glow->SetSpecularScale(.31f);
        Glow->SetIndirectLightingIntensity(0.f);
        Glow->SetVolumetricScatteringIntensity(0.f);
        Glow->SetLightColor(FLinearColor(1.f,.39f,.11f),false);
        Glow->SetWorldLocation(Axes.TransformPosition(Wick+FVector(0.,-21.,8.)));
        Glow->RegisterComponent();
        Lamp=Glow;
    }
};
}

struct FValleyStreet
{
    TWeakObjectPtr<APassers> Owner;
    RegiaValley::FHome Homes[RegiaValley::Count];
    double Time=0.;
};

bool FValleyHomes::Begin(APassers& Cast,const FVector& Centre)
{
    using namespace RegiaValley;
    Release();
    // Refuse a stale scene centre, including the separate underground stage.
    if(!FUpperLykos::Contains(Centre))return false;
    Street=MakeShared<FValleyStreet>();
    Street->Owner=&Cast;
    for(int32 I=0;I<Count;++I)
    {
        const auto& P=Plots[I];
        auto& H=Street->Homes[I];
        auto& N=H.Person;
        // Borrow the clothes and walking tracks, never an existing resident.
        // Do not select a seated costume, a workstation or the traveller.
        for(const TCHAR* Prefix:{P.Walker,TEXT("P_Guest_"),TEXT("P_Clerk_"),TEXT("P_Pilgrim_")})
        {
            N.Costume=Cast.Models.IndexOfByPredicate([&](const TObjectPtr<USkeletalMesh>& Model)
            {
                return Model&&Model->GetName().StartsWith(Prefix);
            });
            if(!Cast.Rigs.IsValidIndex(N.Costume))continue;
            const auto& Rig=Cast.Rigs[N.Costume];
            if(Rig.Idle.Keys>1&&Rig.Talk.Keys>1&&Rig.Walk.Keys>1&&Rig.Stride>0.f&&
                Rig.Drive==INDEX_NONE&&Rig.Held==INDEX_NONE)break;
            N.Costume=INDEX_NONE;
        }
        if(!Cast.Rigs.IsValidIndex(N.Costume)){Release();return false;}
        H.Build(Cast,Centre,I);
        const int32 Traveller=Cast.Traveller.Costume;
        if(Cast.Rigs.IsValidIndex(Traveller)&&Cast.Models.IsValidIndex(Traveller)&&Cast.Models[Traveller])
            H.FitRun(*Cast.Models[N.Costume],*Cast.Models[Traveller],Cast.Rigs[Traveller]);
        H.Resident.Place=FErrand::Day(I,0.);
        N.Location=H.Position();
        N.Heading=P.Bank<0.?90.f:-90.f;
        N.Rest=.17f+.207f*I;
        N.Walk=.19f*I;
        N.Scale=I==0?.96f:I==2?.987f:1.f;
        N.Expression=I%2;
        Cast.SpawnFigure(N);
        auto* Body=N.Body.Get();
        if(!Body||Body->BoneSpaceTransforms.Num()!=Cast.Rigs[N.Costume].Joints)
        {
            Release();
            return false;
        }
        Body->SetForcedLOD(2);
        Body->UpdateLODStatus();
        Cast.Pose(N,900.f);
        N.bVisible=true;
    }
    return Ready();
}

bool FValleyHomes::Ready()const
{
    if(!Street||!Street->Owner.IsValid())return false;
    for(const auto& H:Street->Homes)
        if(!H.House.IsValid()||!H.Lamp.IsValid()||!H.Person.Body.IsValid()||
            !H.Leaves[0].IsValid()||!H.Leaves[1].IsValid()||!H.Leaves[2].IsValid())return false;
    return true;
}

void FValleyHomes::Tick(float Dt,float Dusk)
{
    using namespace RegiaValley;
    if(!Ready())return;
    auto& Cast=*Street->Owner.Get();
    const double Seconds=FMath::Clamp(double(Dt),0.,12.);
    const int32 Steps=FMath::Max(1,FMath::CeilToInt(Seconds*60.));
    const double Substep=Seconds/Steps;
    Street->Time+=Seconds;
    for(int32 I=0;I<Count;++I)
    {
        auto& H=Street->Homes[I];
        auto& E=H.Resident;
        auto& N=H.Person;
        if(!Cast.Rigs.IsValidIndex(N.Costume)){Release();return;}
        const auto& Rig=Cast.Rigs[N.Costume];
        for(int32 Step=0;Step<Steps;++Step)
        {
            const auto Previous=E.Place;
            const bool Cold=E.First&&Dusk>=.65f;
            E.Move(I,Substep,Dusk);
            const FVector Delta=E.Place-Previous;
            const double Travel=Cold?0.:Delta.Size2D();
            const float Speed=Substep>0.?float(Travel/Substep):0.f;
            // Turn before setting off. Phase comes from actual distance, so a
            // short turn on the sill does not advance a whole stride.
            FVector Aim=Delta;
            if(Speed<4.f)
            {
                if(E.Flee&&E.Place.Y<0.)Aim=FVector(Plots[I].Entry,-88.,0.)-E.Place;
                else if(!E.Flee&&E.Place.Y>0.)Aim=FVector(0.,-1.,0.);
                else Aim=FVector(FMath::Sin(1.76*E.Clock+I)*.43,-1.,0.);
            }
            const float Target=float(H.Axes.TransformVectorNoScale(Aim).Rotation().Yaw);
            const float Turn=FMath::FindDeltaAngleDegrees(N.Heading,Target);
            const float Limit=float(Substep)*(E.Flee?536.f:283.f);
            N.Heading+=FMath::Clamp(Turn,-Limit,Limit);
            N.LookYaw=FMath::Clamp(Turn*.46f,-34.f,34.f);
            N.LookPitch=E.Flee?-4.f:-1.5f;
            const bool Sprint=E.Flee&&Speed>190.f&&H.Run.Keys>1;
            H.Running=FMath::FInterpConstantTo(H.Running,Sprint?1.f:0.f,float(Substep),6.7f);
            const float Stride=FMath::Lerp(Rig.Stride,H.RunStride,H.Running);
            N.Walk=FMath::Frac(N.Walk+float(Travel)/(Stride*N.Scale));
            N.WalkAlpha=FMath::FInterpConstantTo(N.WalkAlpha,FMath::Clamp(Speed/62.f,0.f,1.f),float(Substep),8.6f);
            N.Rest=FMath::Frac(N.Rest+float(Substep)/(N.Expression?Rig.Talk.Duration:Rig.Idle.Duration));
            N.Speed=Speed;
        }
        H.Rotate();
        const double T=Street->Time+I*.83;
        const float Glow=FMath::SmoothStep(.11f,.76f,Dusk)*float(8.7+.45*FMath::Sin(T*5.7)+.19*FMath::Sin(T*11.2));
        if(FMath::Abs(Glow-H.LastLight)>.045f||(Glow==0.f&&H.LastLight!=0.f))
        {
            H.Lamp->SetIntensity(Glow);
            H.LastLight=Glow;
        }
        auto* Body=N.Body.Get();
        const bool Visible=E.Latch<1.;
        if(Visible!=N.bVisible)
        {
            N.bVisible=Visible;
            Body->SetVisibility(Visible);
        }
        if(!Visible)continue;
        N.Location=H.Position();
        Body->SetWorldLocationAndRotation(N.Location,FRotator(0.,N.Heading-90.,0.));
        if(H.Running>.001f)H.Dash(*Body,Rig);
        else Cast.Pose(N,900.f);
    }
}

bool FValleyHomes::Neighbour(const FVector& Feet,const FVector& Heading,bool PT,bool Speak,int32 Ending,
                             FString& Label,FString& Reply)
{
    using namespace RegiaValley;
    Label.Reset();
    Reply.Reset();
    if(!Ready()||Feet.ContainsNaN()||Heading.ContainsNaN())return false;
    const FVector View=Heading.GetSafeNormal2D();
    int32 Best=INDEX_NONE;
    double Score=0.;
    for(int32 I=0;I<Count;++I)
    {
        const auto& H=Street->Homes[I];
        if(!H.Person.bVisible||!H.Person.Body->IsVisible())continue;
        const double Cost=H.Resident.CallScore(H.Person.Location-Feet,View);
        if(Cost<0.||(Best!=INDEX_NONE&&Cost>=Score))continue;
        Best=I;
        Score=Cost;
    }
    if(Best==INDEX_NONE)return false;
    Label=Voices[Best].Name.Read(PT);
    if(Speak)Reply=Street->Homes[Best].Conversation.Say(Best,PT,Ending);
    return true;
}

int32 FValleyHomes::Doors()const
{
    int32 Result=0;
    if(Street)for(const auto& H:Street->Homes)if(H.Leaves[0].IsValid())++Result;
    return Result;
}

float FValleyHomes::DoorAngle(int32 Index)const
{
    if(!Street||Index<0||Index>=RegiaValley::Count||!Street->Homes[Index].Leaves[0].IsValid())return -1.f;
    return float(Street->Homes[Index].Opening(0));
}

int32 FValleyHomes::Outside()const
{
    int32 Result=0;
    if(Street)for(const auto& H:Street->Homes)
        if(const auto* Body=H.Person.Body.Get())
            if(Body->IsVisible()&&H.Axes.InverseTransformPosition(Body->GetComponentLocation()).Y<0.)++Result;
    return Result;
}

bool FValleyHomes::Shut()const
{
    if(!Ready()||Outside()!=0)return false;
    for(const auto& H:Street->Homes)
        if(H.Person.Body->IsVisible()||H.Opening(0)>.1||H.Opening(1)>.1||H.Opening(2)>.1)return false;
    return true;
}

void FValleyHomes::Release()
{
    if(!Street)return;
    for(auto& H:Street->Homes)
    {
        if(auto* Body=H.Person.Body.Get())Body->DestroyComponent();
        if(auto* Lamp=H.Lamp.Get())Lamp->DestroyComponent();
        for(auto& Leaf:H.Leaves)if(auto* Mesh=Leaf.Get())Mesh->DestroyComponent();
        if(auto* Mesh=H.House.Get())Mesh->DestroyComponent();
    }
    Street.Reset();
}

bool FValleyHomes::Verify(FString& Report)
{
    using namespace RegiaValley;
    for(int32 I=0;I<Count;++I)
    {
        const auto& P=Plots[I];
        const double Side=P.Bank>0.?1.:-1.;
        const FVector View(0.,Side,0.);
        for(bool PT:{false,true})
        {
            FConversation Chat;
            for(int32 Ending=0;Ending<=2;++Ending)
            {
                FString Lines[3];
                for(auto& Line:Lines)
                {
                    Line=Chat.Say(I,PT,Ending);
                    if(Line.IsEmpty()||Line.Len()>74)return false;
                }
                if(Lines[0]!=Voices[I].News[Ending].Read(PT)||Lines[0]==Lines[1]||
                   Lines[0]==Lines[2]||Lines[1]==Lines[2]||Lines[0]!=Chat.Say(I,PT,Ending))return false;
            }
        }
        FErrand Cold;
        Cold.Move(I,0.,1.);
        if(Cold.Latch!=1.||Cold.Place.Y<Inside||Cold.Angle(0)!=0.||Cold.CallScore(View*500.,View)>=0.)return false;
        for(int32 Start=0;Start<16;++Start)
        {
            FErrand E;
            E.Move(I,0.,0.);
            E.Move(I,double(Start),0.);
            if(FMath::Abs(P.Bank)+E.Place.Y<530.||FMath::Abs(E.Place.X)>395.)return false;
            const FVector Across=E.Place*Side+FVector(0.,P.Bank,0.);
            if(E.CallScore(Across,View)<0.||E.CallScore(Across-View*335.,View)<0.||
               E.CallScore(Across,-View)>=0.||E.CallScore(View*900.,View)>=0.)return false;
            for(double Shoulder:{-73.,73.})
                if(E.CallScore(Across-View*335.,FVector(Shoulder,496.*Side,0.).GetSafeNormal2D())<0.)return false;
            auto Advance=[&](int32 Frames,double Dusk)
            {
                for(int32 J=0;J<Frames;++J)
                {
                    const FVector Before=E.Place;
                    E.Move(I,1./60.,Dusk);
                    if(FVector::Dist(Before,E.Place)>5.||E.Place.ContainsNaN())return false;
                    if(E.Place.Y>=-72.&&FMath::Abs(E.Place.X-P.Entry)>.01)return false;
                    if(E.Latch>0.&&E.Place.Y<Inside-1.)return false;
                    if(E.Angle(0)<0.||E.Angle(0)>DoorOpen)return false;
                    if((E.Flee||E.Place.Y>=-80.)&&E.CallScore(View*500.,View)>=0.)return false;
                }
                return true;
            };
            if(!Advance(270,1.)||E.Latch!=1.||!Advance(360,0.)||E.Latch!=0.||E.Along>0.)return false;
            if(!Advance(17*Start,1.)||!Advance(43,0.)||!Advance(270,1.)||E.Latch!=1.)return false;
        }
    }
    Report+=TEXT("Upper Lykos households passed 64 dusk and dawn paths, reversals and cold night entry.\n");
    Report+=TEXT("Upper Lykos call ranges and bilingual replies passed for four households and both endings.\n");
    return true;
}

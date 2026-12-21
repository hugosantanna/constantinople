#include "DelveHall.h"
#include "CryptLayout.h"
#include "DelveWater.h"

#include "Components/PointLightComponent.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

// A fictional burial court. A torn garland in the opus sectile pavement,
// two sawn-off spolia and a rope leading up to a bronze bell. All relief
// and inlay are drawn here, using the same mineral surfaces as the city.
namespace RegiaDelveHall
{
constexpr double Pi=UE_DOUBLE_PI,Tau=2.*Pi;
const FVector X=FVector::ForwardVector,Y=FVector::RightVector,Z=FVector::UpVector;
constexpr uint32 Pearl=0xf5e5c7,Ash=0xa1a6a8,Teal=0x668985,Wine=0x9c6156,
    Slate=0x59616c,Shadow=0x30333b,Ochre=0xeabb73,White=0xffffff;

// UV0 follows the physical repeats in Tools/finishes.py.
enum EFinish : uint8 { Stone,Marble,Brick,Clay,Oak,Bronze,Gilt,Ember,Sky,Count };
struct FSwatch {const TCHAR* Name;double Width,Height;};
constexpr FSwatch Swatches[]={
    {TEXT("MI_Limestone"),153,153},{TEXT("MI_MarbleCut"),120,120},
    {TEXT("MI_OldBrick"),452,452},{TEXT("MI_ArchBrick"),62,62},
    {TEXT("MI_OldDoor"),180,230},{TEXT("MI_Bronze"),73,73},{TEXT("MI_Gilt"),70,70},
    {TEXT("M_Stone_Glow_Shell"),90,90},{TEXT("M_Stone_Glow_Shell"),90,90}
};
static_assert(UE_ARRAY_COUNT(Swatches)==Count);

// The pavement and the light well carry the floor's colour. The exit,
// coffer and bell retain their own colours on every floor.
enum EGallery : int32 { Watchers,Veins,Hearth,Leathers };
struct FPalette
{
    uint32 Field,Vein,StoneTint;
    FLinearColor Key,Fill,Oil;

    uint32 Flag(uint32 Colour)const
    {
        auto Channel=[&](int32 Shift)
        {
            const uint32 Value=(Colour>>Shift)&255u;
            return (Value*((StoneTint>>Shift)&255u)/255u)<<Shift;
        };
        return Channel(16)|Channel(8)|Channel(0);
    }
};
const FPalette Palettes[]={
    {0x496373,0xb9ad88,0xfff7f0,{.64f,.76f,1.f},{.68f,.70f,.98f},{1.f,.56f,.21f}},
    {0x385e60,0x91b7a5,0xd4f3f0,{.43f,.86f,.93f},{.39f,.63f,1.f},{.48f,.84f,.88f}},
    {0x695546,0xcf9964,0xf5e0c8,{.92f,.73f,.54f},{.49f,.57f,.88f},{1.f,.34f,.09f}},
    {0x724452,0xc7a073,0xffe3dc,{.85f,.69f,.88f},{.63f,.56f,1.f},{1.f,.42f,.17f}}
};

struct FPanel
{
    FVector At,U,V,N;
    FPanel(FVector Origin,FVector Right,FVector Up=Z)
        :At(Origin),U(Right),V(Up),N(Up^Right) {}
    FVector P(double A,double B,double D=0.)const{return At+U*A+V*B+N*D;}
    FPanel Move(double A,double B,double D=0.)const{return {P(A,B,D),U,V};}
    FVector Ray(double T)const{return U*FMath::Cos(T)+V*FMath::Sin(T);}
};

struct FStonework
{
    FProcMeshSection Parts[Count];
    FRandomStream Damage{115043};
    const FCryptRoom* Chamber;
    const FPalette* Style;
    TArray<FVector> Columns;

    FStonework(const FCryptRoom* Room,int32 Theme)
        :Chamber(Room),Style(Room?&Palettes[Theme]:nullptr)
    {
        if(Room)
        {
            Columns=CryptLayout::Pillars(Room->Layout);
            Damage.Initialize(int32(Room->Seed));
        }
        else Columns={{0.,-440.,0.},{0.,440.,0.}};
    }

    double Dice(double Low,double High){return Low+(High-Low)*Damage.FRand();}

    void Face(EFinish M,uint32 Dye,FVector Out,FVector A,FVector B,FVector C,const FVector* D=nullptr)
    {
        FVector Normal=(B-A)^(C-A);
        if(!Normal.Normalize())return;
        const bool Flip=(Normal|Out)<0.;
        if(Flip)Normal=-Normal;
        const FVector U=(FMath::Abs(Normal.Z)>.9?Y^Normal:Normal^Z).GetSafeNormal();
        const FVector V=Normal^U;
        const FLinearColor Tint=FLinearColor::FromSRGBColor(
            FColor(uint8(Dye>>16),uint8(Dye>>8),uint8(Dye),255));
        auto& Section=Parts[M];
        const uint32 I=uint32(Section.ProcVertexBuffer.Num());
        auto Add=[&](FVector P)
        {
            auto& Vertex=Section.ProcVertexBuffer.AddDefaulted_GetRef();
            Vertex.Position=P;
            Vertex.Normal=Normal;
            Vertex.Tangent=FProcMeshTangent(U,false);
            float Level=1.f;
            if(M==Stone&&P.Z==0.)
            {
                // Accumulated grime at the roots of the fallen shafts.
                for(const FVector& Foot:Columns)
                {
                    const double D=FVector::DistSquared2D(P,Foot);
                    if(D<152.*152.)Level=float(FMath::Clamp(.4+(FMath::Sqrt(D)-65.)*.007,.4,1.));
                }
            }
            Vertex.Color=(Tint*Level).ToFColor(false);
            Vertex.UV0=FVector2D((P|U)/Swatches[M].Width,(P|V)/Swatches[M].Height);
            Vertex.UV1=Vertex.UV0*5.4;
            Section.SectionLocalBox+=P;
        };
        Add(A);Add(B);Add(C);
        if(D)Add(*D);
        // Clockwise front faces in the procedural mesh.
        auto Triangle=[&](uint32 J,uint32 K)
        {
            Section.ProcIndexBuffer.Append({I,Flip?J:K,Flip?K:J});
        };
        Triangle(I+1,I+2);
        if(D)Triangle(I+2,I+3);
    }
    void Quad(EFinish M,uint32 Dye,FVector Out,FVector A,FVector B,FVector C,FVector D)
    {
        Face(M,Dye,Out,A,B,C,&D);
    }
    void Plane(EFinish M,uint32 Dye,FVector Mid,FVector U,FVector V,FVector Out)
    {
        Quad(M,Dye,Out,Mid-U-V,Mid+U-V,Mid+U+V,Mid-U+V);
    }
    void Tile(const FPanel& F,EFinish M,uint32 Dye,double W,double H)
    {
        Plane(M,Dye,F.At,F.U*(W*.5),F.V*(H*.5),F.N);
    }
    void Box(const FPanel& F,EFinish M,uint32 Dye,double W,double H,double D)
    {
        const FVector U=F.U*(W*.5),V=F.V*(H*.5),N=F.N*(D*.5);
        for(double Sign:{-1.,1.})
        {
            Plane(M,Dye,F.At+N*Sign,U,V,F.N*Sign);
            Plane(M,Dye,F.At+U*Sign,V,N,F.U*Sign);
            Plane(M,Dye,F.At+V*Sign,N,U,F.V*Sign);
        }
    }
    void Tube(EFinish M,uint32 Dye,FVector A,FVector B,double R,double Top,int32 Sides=10,bool Closed=true)
    {
        const FVector Axis=(B-A).GetSafeNormal();
        FVector U,V;
        Axis.FindBestAxisVectors(U,V);
        const FPanel Profile(A,U,V);
        FVector P=U;
        for(int32 I=1;I<=Sides;++I)
        {
            const FVector Q=Profile.Ray(Tau*I/Sides);
            Quad(M,Dye,P+Q,A+P*R,A+Q*R,B+Q*Top,B+P*Top);
            if(Closed)
            {
                Face(M,Dye,-Axis,A,A+P*R,A+Q*R);
                Face(M,Dye, Axis,B,B+P*Top,B+Q*Top);
            }
            P=Q;
        }
    }
    void Arc(const FPanel& F,EFinish M,uint32 Dye,double Inner,double Outer,double Start=0.,
             double Sweep=Tau,int32 N=40)
    {
        FVector P=F.Ray(Start);
        for(int32 I=1;I<=N;++I)
        {
            const FVector Q=F.Ray(Start+Sweep*I/N);
            if(Inner>0.)Quad(M,Dye,F.N,F.At+P*Inner,F.At+P*Outer,F.At+Q*Outer,F.At+Q*Inner);
            else Face(M,Dye,F.N,F.At,F.At+P*Outer,F.At+Q*Outer);
            P=Q;
        }
    }
    void Paving(double A,double B,double C,double D,int32 Rows);
    void Plait(const FPanel& F,int32 Tiles);
    void Garland();
    void Landing(const FPanel& F,bool Exit);
    void Pavement();
    void Channel(int32 Index);
    void Column(FVector At);
    void Portal(const FPanel& F,double Radius,double Spring);
    void Burial(const FPanel& F,bool Intact,int32 Candles);
    void ExitDoor(const FPanel& F);
    void Toll(const FPanel& F);
    void Sconce(const FPanel& F);
    void Galleries();
    void InlaidWalk(double Start,double End);
    void Roundel();
    void CofferMark(const FPanel& F);
    void CofferDoor(const FPanel& F);
    void Chapel(const FPanel& F,int32 Bay);
    void Landmark(const FPanel& F,int32 Place);
    void Watch(const FPanel& F,int32 Place);
    void Assay(const FPanel& F,int32 Place);
    void Smithy(const FPanel& F,int32 Place);
    void Tannery(const FPanel& F,int32 Place);
};

void FStonework::Paving(double A,double B,double C,double D,int32 Rows)
{
    // Each joint is a shallow v-cut. Old corners have been knocked away
    // into a continuous dark mortar bed. All walking faces finish at zero.
    constexpr uint32 Wash[]={0x9ea6ae,0xa3a9ae,0x9b9ea2,0xb3b6b7,0xaaa9a1,0xabaeb1};
    const double H=(D-C)/Rows;
    for(int32 J=0;J<Rows;++J)
    {
        const double Low=C+J*H+.48,High=Low+H-.96;
        double Edge=A;
        while(Edge<B)
        {
            const double Span=Edge==A?Dice(45.,111.):Dice(81.,142.);
            const double Next=B-Edge<Span+47.?B:Edge+Span;
            const double L=Edge+.48,R=Next-.48;
            const auto Chip=[&](){return Dice(.9,Damage.FRand()<.13f?14.:3.2);};
            const double W=Chip(),E=Chip(),S=Chip(),N=Chip();
            const FVector Flags[]={{L+W,Low,0},{R-E,Low,0},{R,Low+E,0},{R,High-S,0},
                {R-S,High,0},{L+N,High,0},{L,High-N,0},{L,Low+W,0}};
            const FVector Mid((L+R)*.5,(Low+High)*.5,0.);
            uint32 Dye=Wash[Damage.RandRange(0,int32(UE_ARRAY_COUNT(Wash))-1)];
            if(Style)Dye=Style->Flag(Dye);
            auto Toe=[&](FVector P){return P+(P-Mid).GetSafeNormal()*.39-Z*.94;};
            // A few flags split diagonally. Expose the actual bed along
            // a tapered joint instead of drawing a crack over intact stone.
            const bool Split=Damage.FRand()<.068f;
            const int32 Start=Split&&Damage.FRand()<.5f?2:0;
            const FVector Across=(Flags[Start+4]-Flags[Start]).GetSafeNormal()^Z;
            const double Shift=Split?Dice(-10.,10.):0.;
            for(int32 I=0;I<8;++I)
            {
                const FVector P=Flags[(I+Start)%8],Q=Flags[(I+Start+1)%8];
                const FVector Pin=Mid+Across*(Shift+(Split?(I<4?1.45:-1.45):0.));
                Face(Stone,Split&&I<4?0x92959c:Dye,Z,Pin,P,Q);
                Quad(Stone,0x808183,Z,P,Q,Toe(Q),Toe(P));
            }
            Edge=Next;
        }
    }
}

void FStonework::Plait(const FPanel& F,int32 Tiles)
{
    const double Len=80.*Tiles;
    Tile(F.Move(0.,0.,-1.04),Stone,Slate,Len,82.);
    for(double Sign:{-1.,1.})
    {
        Tile(F.Move(0.,Sign*35.,-.41),Marble,0xb7b1a1,Len,8.);
        Tile(F.Move(0.,Sign*26.,-.42),Marble,0x6c6662,Len,9.);
    }
    // Two passing strands of small cubes, interleaved at the joints.
    for(int32 I=0;I<Tiles;++I)
    {
        const auto Bay=F.Move((I+.5-Tiles*.5)*80.,0.);
        const bool Lost=Damage.FRand()<.13f;
        for(int32 J=0;J<10;++J)
        {
            const double A=-40.+J*8.;
            for(double S:{-1.,1.})
            {
                if(Damage.FRand()<(Lost?.49f:.053f))continue;
                auto Tessera=[&](double T,double Side)
                {
                    return Bay.P(T,S*16.*FMath::Cos(Pi*T/80.)+Side*4.5,
                        (I%2?S:-S)*.083-.09);
                };
                Quad(Marble,I%2==(S>0.?1:0)?0xb2a692:0x597972,F.N,
                     Tessera(A+.24,-1.),Tessera(A+7.76,-1.),Tessera(A+7.76,1.),Tessera(A+.24,1.));
            }
        }
        if(!Lost)
        {
            const FVector U=Bay.U*11.,V=Bay.V*8.;
            Quad(Marble,I%3?Wine:Ochre,F.N,Bay.At-U,Bay.At+V,Bay.At+U,Bay.At-V);
        }
    }
}

void FStonework::Garland()
{
    // Four slender concentric fillets enclose eight folded leaves.
    // Missing cubes are more frequent along the broken south-west arc.
    const FPanel F({0.,0.,-.97},Y,X);
    Tile(F,Stone,0x757d83,406.,406.);
    for(int32 I=0;I<4;++I)
    {
        const FPanel Corner(F.P(0.,0.,.08),F.Ray(Pi*.5*I),F.Ray(Pi*.5*(I+1)));
        for(int32 J=0;J<8;++J)
        {
            const FVector P=Corner.Ray(J*Pi/16.),Q=Corner.Ray((J+1)*Pi/16.);
            auto Border=[](FVector V){return V*(202./FMath::Max(FMath::Abs(V.X),FMath::Abs(V.Y)));};
            Quad(Stone,0xaeb2b3,Z,Corner.At+P*187.,Corner.At+Border(P),Corner.At+Border(Q),Corner.At+Q*187.);
        }
    }
    Arc(F.Move(0.,0.,.56),Marble,Ash,0.,127.,0.,Tau,64);
    Arc(F.Move(0.,0.,.66),Marble,0x827f76,118.,122.,0.,Tau,64);
    Arc(F.Move(0.,0.,.74),Marble,0xd3bc8d,124.,128.,0.,Tau,64);
    Arc(F.Move(0.,0.,.67),Marble,0x565c65,130.,172.,0.,Tau,96);
    Arc(F.Move(0.,0.,.65),Marble,0xb4ad9d,173.,179.,0.,Tau,96);
    Arc(F.Move(0.,0.,.62),Marble,0x746b62,180.,185.,0.,Tau,96);
    for(int32 I=0;I<80;++I)
    {
        const double A=Tau*I/80.;
        const double Loss=I>35&&I<50?.46:.05;
        for(int32 J=0;J<4;++J)
        {
            if(Damage.FRand()<Loss)continue;
            const double R=131.+10.*J;
            const bool Link=J==FMath::Abs((I+2)%8-4)||J==FMath::Abs((I+6)%8-4);
            const uint32 Hue=Link?0xcbb998:J==1||J==2?(I%8==4?Ochre:Wine):Teal;
            Arc(F.Move(0.,0.,.79+Dice(0.,.16)),Marble,Hue,R,R+9.4,A+.003,Tau/80.-.006,1);
        }
    }
    for(int32 I=0;I<8;++I)
    {
        const double A=Tau*I/8.;
        const FPanel Leaf(F.P(0.,0.,.84),F.Ray(A+Pi*.5),F.Ray(A));
        for(double S:{-1.,1.})
        {
            for(int32 J=0;J<9;++J)
            {
                if((I==4||I==5)&&Damage.FRand()<.28f)continue;
                auto Tip=[&](double T,double Edge)
                {
                    const double W=FMath::Sin(Pi*T)*(13.+10.*T);
                    return Leaf.P(S*(1.2+W*Edge),29.+82.*T);
                };
                const double T=(J+.018)/9.,U=(J+.97)/9.;
                Quad(Marble,S>0.?0x818e8f:0xb8b4a9,Z,Tip(T,0.),Tip(U,0.),Tip(U,1.),Tip(T,1.));
            }
        }
        const FVector Dot=F.At+F.Ray(A+Pi/8.)*93.+Z*.88;
        Arc({Dot,Y,X},Marble,0x708384,0.,5.5,0.,Tau,8);
    }
    Arc(F.Move(0.,0.,.82),Marble,Teal,0.,25.,0.,Tau,24);
    Arc(F.Move(0.,0.,.94),Marble,0xc5a975,12.,22.,0.,Tau,16);
}

void FStonework::Landing(const FPanel& F,bool Exit)
{
    // The icon is inset directly under the interaction point. The rising
    // steps and suspended bell remain distinct without a colour cue.
    Tile(F.Move(0.,0.,-1.2),Stone,Slate,268.,268.);
    for(double Side:{-1.,1.})
    {
        Tile(F.Move(Side*113.,0.,-.62),Stone,Ash,40.,266.);
        Tile(F.Move(0.,Side*113.,-.62),Stone,Ash,184.,40.);
    }
    const uint32 Trim=Exit?0xc4e5db:0xf0c278;
    Arc(F.Move(0.,0.,-.93),Marble,Exit?0x4b6b70:0x885446,0.,85.);
    for(int32 I=0;I<32;++I)
    {
        const bool Bright=(I%4==0);
        Arc(F.Move(0.,0.,-.32),Marble,Bright?Trim:0xa39379,71.,85.,I*Pi/16.,.181,2);
    }
    Arc(F.Move(0.,0.,-.42),Marble,Trim,62.,65.);
    if(Exit)
    {
        for(int32 I=0;I<3;++I)
            Tile(F.Move(0.,I*14.-36.,-.11),Marble,Trim,75.-I*14.,8.);
        Arc(F.Move(0.,16.,-.13),Marble,Trim,19.,29.,0.,Pi,16);
        for(double S:{-1.,1.})Tile(F.Move(24.*S,7.,-.15),Marble,Trim,10.,18.);
    }
    else
    {
        auto Bell=[&](double A,double B){return F.P(A,B,-.21);};
        Quad(Marble,Trim,Z,Bell(-27.,-13.),Bell(27.,-13.),Bell(18.,12.),Bell(-18.,12.));
        Arc(F.Move(0.,12.,-.21),Marble,Trim,0.,18.,0.,Pi,12);
        Tile(F.Move(0.,-20.,-.21),Marble,Trim,65.,8.);
        Arc(F.Move(0.,-33.,-.21),Marble,Trim,0.,6.,0.,Tau,10);
        Arc(F.Move(0.,34.,-.27),Marble,Trim,4.,9.,0.,Tau,12);
    }
    for(double Side:{-1.,1.})
    {
        Tile(F.Move(79.*Side,105.,-.31),Marble,Trim,8.,21.);
        Tile(F.Move(79.*Side,123.,-.31),Marble,Trim,17.,9.);
    }
}

void FStonework::Channel(int32 Index)
{
    // A film of water between inlaid bronze lips. The regular gutter ends
    // in two round drains. The moving surface lives in FDelveSurface.
    using namespace DelveWater;
    constexpr double Mid=(To+From)*.5,Extent=(To-From)*.5;
    const FVector Bank(0,Lane(Index),0);
    const FVector C=Bank+X*Mid;
    // Independent gravel pattern. Adding a ripple never reshuffles a tomb.
    FRandomStream Stream(4811+Index);
    Plane(Marble,0x354c50,C+Z*.055,X*Extent,Y*Radius,Z);
    for(int32 J=0;J<26;++J)
    {
        const double A=From+24.+48.*J;
        for(int32 K=-1;K<=1;++K)
        {
            const uint32 Colours[]={0x626961,0x595e57,0x515d5a,0x697669,0x64645a};
            Plane(Marble,Colours[Stream.RandRange(0,4)],Bank+X*A+Y*(36.*K)+Z*.11,X*23.43,Y*17.57,Z);
        }
        for(double Sign:{-1.,1.})
        {
            const auto Rim=Bank+X*A+Y*(Sign*(Radius+5.3));
            Plane(Stone,J%3?0x747272:0x646b6c,Rim+Z*.18,X*23.71,Y*3.8,Z);
            if(J%4==1)Plane(Bronze,Ochre,Rim+Z*.28,(X+Y)*1.73,(X-Y)*1.73,Z);
        }
    }
    for(double Sign:{-1.,1.})
    {
        Plane(Bronze,Ochre,C+Y*(Sign*(Radius+.86))+Z*.54,X*Extent,Y*1.18,Z);
        Plane(Bronze,Ash,C+Y*(Sign*(Radius+8.88))+Z*.34,X*Extent,Y*.55,Z);
        const FPanel End(Bank+X*(Sign<0?From:To),Y,X);
        const double Start=Sign<0?Pi:0.;
        Arc(End.Move(0.,0.,.09),Marble,0x536f68,0.,Radius,Start,Pi,22);
        Arc(End.Move(0.,0.,.18),Stone,0x707174,Radius,Radius+9.41,Start,Pi,22);
        Arc(End.Move(0.,0.,.54),Bronze,Ochre,Radius-.32,Radius+2.04,Start,Pi,22);
        Arc(End.Move(0.,0.,.34),Bronze,Ash,Radius+8.33,Radius+9.41,Start,Pi,22);
        const auto Drain=End.Move(0.,Sign*6.,.33);
        Arc(Drain,Stone,0x191e23,0.,29.,0.,Tau,26);
        Arc(Drain.Move(0.,0.,.13),Bronze,Teal,26.,32.,0.,Tau,26);
        Arc(Drain.Move(0.,0.,.25),Bronze,Pearl,29.,30.5,0.,Tau,26);
        for(int32 Rib=-3;Rib<=3;++Rib)
            Tile(Drain.Move(Rib*7.,0.,.32),Bronze,Ash,3.,2.*FMath::Sqrt(729.-49.*Rib*Rib));
        Tile(Drain.Move(0.,0.,.44),Bronze,Ash,53.,4.);
    }
}

void FStonework::Pavement()
{
    // An opaque cutaway beneath the raised room also hides the map below.
    Plane(Stone,0x141321,{0.,0.,-188.},X*6400.,Y*6400.,Z);
    Plane(Stone,0x505057,{0.,0.,-1.62},X*1225.,Y*977.,Z);
    Paving(-1080.,810.,-816.,-204.,8);
    Paving(-1080.,810.,204.,816.,8);
    if(Chamber)
    {
        InlaidWalk(-1080.,-204.);
        InlaidWalk(204.,810.);
    }
    else
    {
        Paving(-1080.,-204.,-204.,204.,5);
        Paving(204.,810.,-204.,204.,5);
    }
    Paving(810.,1080.,-816.,-455.,5);
    if(Chamber)
    {
        Paving(810.,1080.,-185.,-135.,1);
        Paving(810.,1080.,135.,185.,1);
        CofferMark({CryptLayout::Station(3),Y,X});
    }
    else Paving(810.,1080.,-185.,185.,5);
    Paving(810.,1080.,455.,816.,5);
    if(Chamber)Roundel();
    else Garland();
    Channel(0);Channel(1);
    for(double Side:{-1.,1.})
    {
        Plait({{0.,Side*867.,0.},X,-Y},27);
        Plait({{Side*1125.,0.,0.},Y,X},20);
        const FVector At=Chamber?CryptLayout::Station(Side<0.?1:2):FVector(945.,Side*320.,0.);
        Landing({At,Y,X},Side<0.);
        for(double End:{-1.,1.})
        {
            const FPanel Corner({End*1125.,Side*867.,-.23},Y,X);
            Tile(Corner,Marble,0x928879,83.,89.);
            Arc(Corner.Move(0.,0.,.14),Stone,Slate,10.,32.,Pi/4.,Tau,4);
        }
    }
    // A collapsed camera-side wall, exposing the brickwork under the lip.
    Box({{-1199.,0.,-79.},Y},Brick,Slate,1902.,152.,54.);
    for(int32 I=0;I<22;++I)
    {
        const double At=-913.5+87.*I;
        const double Length=Dice(32.,91.);
        Box({{-1175.-Length*.5,At,Dice(-42.,-28.)},Y},Stone,Ash,85.,49.,Length);
        Box({{-1291.,At,Dice(-144.,-107.)},Y},Brick,Slate,83.,85.,Dice(82.,143.));
    }
}

void FStonework::Column(FVector At)
{
    // Stay below the grazing sightline from a 41 degree camera. At the
    // furthest visible feet the centre of a character clears both fractures.
    const double Side=At.Y<0.?-1.:1.;
    const FPanel F(At,Y,X);
    auto Course=[&](double Low,double High,double R,double R2,uint32 Dye)
    {
        Tube(Marble,Dye,At+Z*Low,At+Z*High,R,R2,32,false);
    };
    constexpr double Radius=CryptLayout::PillarRadius;
    Course(-1.,5.,Radius,Radius,0x68686a);
    Course(5.,8.,Radius,79.,Pearl);
    Arc(F.Move(0.,0.,8.),Stone,0x8e8d86,68.,79.,0.,Tau,32);
    Course(7.7,12.,69.,67.,0x636063);
    Course(12.,16.,67.,61.,Pearl);
    Arc(F.Move(0.,0.,16.),Marble,0xc2bbaa,49.,61.,0.,Tau,32);
    Course(15.5,21.,50.,47.,0x989b99);
    Course(21.,24.,47.,40.,Pearl);
    Arc(F.Move(0.,0.,24.),Stone,0x9a9789,33.,40.,0.,Tau,32);
    for(int32 I=0;I<24;++I)
    {
        const double A=I*Pi/12.;
        if(Damage.FRand()<.13f)continue;
        const FVector U=F.Ray(A),V=F.Ray(A+Pi*.5),Mid=At+U*55.+Z*16.23;
        const uint32 Hue=Style?(I%2?Style->Field:Style->Vein):(I%2?Teal:Wine);
        Quad(Marble,Hue,Z,Mid-U*4.8,Mid+V*6.,Mid+U*4.8,Mid-V*6.);
    }
    // Fluted stumps with individual broken ridges and raw aggregate caps.
    const FVector Heart=At+Z*39.;
    auto Rim=[&](int32 I)
    {
        const double A=I*Pi/16.;
        const double H=31.+2.2*FMath::Sin(A*5.+Side)+1.6*FMath::Sin(A*3.);
        return At+F.Ray(A)*(I%2?32.:35.)+Z*H;
    };
    for(int32 I=0;I<32;++I)
    {
        const FVector P=Rim(I),Q=Rim(I+1),A(P.X,P.Y,23.5),B(Q.X,Q.Y,23.5);
        Quad(Marble,I%2?Pearl:0xb9b2a8,A-At,A,B,Q,P);
        Face(Stone,I%5?0xb9ab97:0x938775,Z,Heart,P,Q);
    }
}

void FStonework::Portal(const FPanel& F,double Radius,double Spring)
{
    Tile(F.Move(0.,Spring*.5,1.),Stone,Shadow,Radius*2.,Spring);
    const FPanel Crown=F.Move(0.,Spring,1.);
    Arc(Crown,Stone,Shadow,0.,Radius,0.,Pi,24);
    for(double Sign:{-1.,1.})
    {
        const double A=Sign*(Radius+25.);
        Box(F.Move(A,Spring*.5,17.),Marble,0xb6afa4,37.,Spring,35.);
        Box(F.Move(A,Spring*.5,37.),Stone,0x666970,18.,Spring,9.);
        Box(F.Move(A,15.,25.),Stone,Ash,56.,30.,56.);
        for(int32 I=0;I<3;++I)
            Box(F.Move(A,Spring-18.+7.*I,24.),Marble,I==1?Teal:Pearl,43.+7.*I,6.6,44.+I*6.);
    }
    // The recessed archivolt leaves the open mouth readable from above.
    Arc(Crown.Move(0.,0.,6.),Marble,Pearl,Radius-3.,Radius+6.,0.,Pi,24);
    Arc(Crown.Move(0.,0.,9.),Stone,Slate,Radius+6.,Radius+49.,0.,Pi,24);
    constexpr int32 Pieces=19;
    for(int32 I=0;I<Pieces;++I)
    {
        const FVector U=Crown.Ray(Pi*(I+.03)/Pieces),V=Crown.Ray(Pi*(I+.97)/Pieces);
        const double P=Radius+6.,Q=Radius+(I==9?53.:43.);
        const double D=I==9?54.:Dice(38.,42.);
        const FVector B=Crown.At+F.N*D;
        const FVector A=B+U*P,C=B+U*Q,E=B+V*Q,G=B+V*P;
        const FVector T=F.N*(D-8.);
        Quad(I%3?Clay:Marble,I%3?0xe9d3b7:Pearl,F.N,A,C,E,G);
        Quad(Stone,Ash,U+V,C,C-T,E-T,E);
        Quad(Stone,Slate,-U-V,A,A-T,G-T,G);
        Quad(Stone,Ash,U-V,A,C,C-T,A-T);
        Quad(Stone,Ash,V-U,G,E,E-T,G-T);
    }
    Arc(Crown.Move(0.,0.,20.),Marble,0xadab9c,Radius+44.,Radius+49.,0.,Pi,36);
}

void FStonework::Burial(const FPanel& F,bool Intact,int32 Candles)
{
    Portal(F,117.,107.);
    Box(F.Move(0.,10.,79.),Stone,Ash,225.,20.,106.);
    Box(F.Move(0.,41.,77.),Marble,0xbdb39e,210.,43.,90.);
    for(int32 I=-1;I<=1;++I)
    {
        const auto Panel=F.Move(67.*I,41.,122.5);
        Tile(Panel,Stone,0x817c70,57.,32.);
        Tile(Panel.Move(0.,0.,.27),Stone,0xb4b6ab,51.,27.);
        Arc(Panel.Move(0.,0.,.57),Marble,Teal,0.,11.,Pi/4.,Tau,4);
    }
    const double Offset=Intact?0.:42.;
    if(!Intact)Tile({F.P(0.,63.,77.),F.U,F.N},Stone,Shadow,184.,70.);
    const auto Lid=F.Move(Offset,70.,74.);
    Box(Lid,Marble,Pearl,216.-Offset,15.,102.);
    Box(Lid.Move(0.,10.,0.),Stone,0xc7bbb0,202.-Offset,5.5,89.);
    const FPanel Top(Lid.P(0.,13.,0.),F.U,-F.N);
    for(double Sign:{-1.,1.})
        Tile(Top.Move(Sign*(83.-Offset*.5),0.),Marble,Wine,5.,86.);
    Tile(Top,Stone,Teal,75.,11.);
    Tile(Top.Move(13.,0.,.18),Stone,Teal,12.,49.);
    Arc(Top.Move(13.,0.,.35),Marble,Ochre,0.,8.,0.,Tau,12);
    // Small family offerings on the rim, away from both paths and beacons.
    for(int32 I=0;I<Candles;++I)
    {
        const FVector Base=F.P(50.+11.*I,82.9,I%2?72.:88.);
        const FVector Wick=Base+Z*(I==1?25.:17.-2.*I);
        Tube(Gilt,Ash,Base-Z,Base+Z*2.,7.,6.);
        Tube(Marble,Pearl,Base+Z*2.,Wick,4.,3.7);
        Tube(Ember,White,Wick,Wick+Z*7.+F.U*1.4,2.1,.28,7);
    }
    // Worn red or green roundels at the heads of the graves.
    Arc(F.Move(0.,146.,3.),Marble,Intact?Teal:Wine,0.,39.,0.,Tau,24);
    Arc(F.Move(0.,146.,4.),Marble,0xd2bd93,32.,35.,0.,Tau,24);
    Tile(F.Move(0.,146.,5.),Marble,Pearl,42.,7.);
    Tile(F.Move(0.,143.,5.24),Marble,Pearl,7.,50.);
}

void FStonework::ExitDoor(const FPanel& F)
{
    Portal(F,119.,183.);
    // Taper the oak boards to a round head. Cool light enters through
    // the wicket, the reveal and the joint between the two leaves.
    Tile(F.Move(0.,91.,1.8),Sky,White,235.,182.);
    Arc(F.Move(0.,182.,1.8),Sky,White,0.,117.5,0.,Pi,28);
    for(int32 J=-6;J<6;++J)
    {
        const double A=18.*J+.32+(J==0?2.:0.),B=(J+1)*18.-.32-(J==-1?2.:0.);
        auto Top=[](double P){return 182.+FMath::Sqrt(111.*111.-P*P);};
        Quad(Oak,J%3?0xd7c5ae:White,F.N,F.P(A,6.,4.),F.P(B,6.,4.),F.P(B,Top(B),4.),F.P(A,Top(A),4.));
    }
    for(double S:{-1.,1.})
    {
        for(double H:{31.,153.,202.})
        {
            Box(F.Move(S*61.,H,9.),Bronze,0xd0dadd,89.,10.,6.);
            for(int32 I=0;I<4;++I)
                Tube(Gilt,Pearl,F.P(S*(24.+23.*I),H,12.),F.P(S*(24.+23.*I),H,16.),3.1,2.,8);
        }
        Box(F.Move(S*98.,111.,9.),Bronze,0xbcbaa8,8.,199.,7.);
        const auto Pull=F.Move(S*20.,98.,12.);
        Tube(Bronze,White,Pull.P(0.,0.,-9.),Pull.P(0.,0.,4.),13.,12.,12);
        Arc(Pull.Move(0.,-10.,6.),Gilt,White,7.,11.,0.,Tau,16);
    }
    const auto Grille=F.Move(0.,245.,12.);
    Arc(Grille,Gilt,Pearl,0.,36.,0.,Tau,24);
    Arc(Grille.Move(0.,0.,.4),Sky,White,0.,29.,0.,Tau,24);
    for(int32 I=-1;I<=1;++I)Box(Grille.Move(I*15.,0.,3.),Bronze,Teal,4.,55.,4.);
    Box(Grille.Move(0.,0.,5.),Bronze,Ash,63.,4.,4.);
    for(int32 I=0;I<3;++I)
        Box(F.Move(0.,-.8+I*3.,83.-30.*I),Marble,0xd3d1c6,246.-I*10.,11.,29.);
}

void FStonework::Toll(const FPanel& F)
{
    Portal(F,133.,180.);
    Box(F.Move(0.,267.,119.),Oak,Pearl,294.,22.,27.);
    for(double S:{-1.,1.})
    {
        Box(F.Move(S*122.,133.,117.),Oak,Ash,16.,265.,23.);
        for(double H:{33.,226.,267.})Box(F.Move(S*122.,H,118.),Bronze,White,20.,10.,31.);
        Tube(Bronze,White,F.P(S*121.,190.,116.),F.P(S*61.,259.,116.),6.,6.);
        Box(F.Move(S*21.,262.,119.),Gilt,White,9.,36.,32.);
    }
    const FVector Foot=F.P(0.,0.,120.);
    auto Turn=[&](double Low,double High,double R,double R2,EFinish M,uint32 Dye)
    {
        Tube(M,Dye,Foot+Z*Low,Foot+Z*High,R,R2,32,false);
    };
    // A broad lip, a sweep of green patina and the crown under the yoke.
    Turn(86.,92.,66.,66.,Gilt,White);
    Turn(92.,98.,66.,59.,Gilt,Pearl);
    Turn(98.,112.,59.,49.,Bronze,White);
    Turn(112.,116.,49.,48.,Gilt,White);
    Turn(116.,131.,48.,43.,Bronze,0x9fbabc);
    Turn(131.,185.,43.,36.,Bronze,White);
    Turn(185.,190.,36.,36.,Gilt,White);
    Turn(190.,199.,36.,34.,Bronze,White);
    Turn(199.,203.,34.,34.,Gilt,White);
    Turn(203.,215.,34.,24.,Bronze,Pearl);
    Turn(215.,218.,24.,4.,Gilt,White);
    Arc(F.Move(0.,238.,120.),Bronze,White,12.,21.,0.,Tau,16);
    Tube(Bronze,Ash,Foot+Z*87.,Foot+Z*88.,65.5,65.5,28);
    Tube(Bronze,Pearl,Foot+Z*56.,Foot+Z*88.,7.,4.);
    Tube(Gilt,White,Foot+Z*55.,Foot+Z*68.,12.,14.);
    // A red pull and a thick rope with a weighted knot and five strands.
    const FVector A=F.P(80.,257.,131.),B=F.P(76.,157.,152.),C=F.P(65.,65.,171.);
    Tube(Stone,Ochre,A,B,3.4,3.3);
    Tube(Stone,Ochre,B,C,3.3,3.8);
    for(int32 I=0;I<6;++I)
        Tube(Marble,0xcb4435,C+Z*(I*4.),C+Z*(I*4.+3.9),6.,6.8,12);
    Tube(Gilt,White,C-Z*9.,C,8.,9.);
    for(int32 I=-2;I<=2;++I)
        Tube(Marble,I%2?0x992f25:0xd6543c,C-Z*9.+F.U*(I*2.),C-Z*(29.+I*I)+F.U*(I*4.),2.,3.1,6);
}

void FStonework::Sconce(const FPanel& F)
{
    Box(F,Bronze,Ash,27.,54.,7.);
    Tube(Bronze,White,F.P(0.,-19.),F.P(0.,0.,47.),4.,4.);
    const FVector Bowl=F.P(0.,0.,47.);
    Tube(Bronze,Pearl,Bowl-Z*5.,Bowl+Z*5.,9.,23.,16);
    Tube(Gilt,White,Bowl+Z*5.,Bowl+Z*9.,24.,25.,16);
    for(int32 I=-1;I<=1;++I)
    {
        const FVector Wick=Bowl+F.U*(I*12.)+Z*8.;
        Tube(Ember,White,Wick,Wick+Z*10.,3.,5.,6);
        Tube(Ember,White,Wick+Z*10.,Wick+Z*(I?22.:30.)+F.U*3.,5.,.42,6);
    }
}

#include "CryptHall.inl"
#include "CryptLandmarks.inl"

void FStonework::Galleries()
{
    // Exchange the two end exhibits, then stagger their matching side
    // bays between the entrance and the crossing. Keep all three exits.
    auto Place=[&](double Side)
    {
        return (Side<0.?0:1)^(Chamber?int32(Chamber->Seed&1u):0);
    };
    // Side aisles are open in plan so the high camera can see the lids.
    for(double Side:{-1.,1.})
    {
        // A low diagonal looks across the side lamps. Keep even the
        // flame tips clear of the warning strip along the last paving.
        const FPanel Wall({0.,Side*1126.,0.},-X*Side);
        Box(Wall.Move(0.,-27.,71.),Stone,Slate,2370.,44.,164.);
        for(int32 I=-2;I<=2;++I)
        {
            const FPanel Bay=Wall.Move(I*460.,0.);
            const bool Display=Chamber&&I==(Place(Side)==int32((Chamber->Seed>>1)&1u)?0:int32(Side));
            const double H=Chamber&&!Display&&Chamber->Theme==Hearth?Dice(113.,202.):I?298.:346.;
            Box(Bay.Move(0.,H*.5-28.,-38.),Brick,0xb5afa8,459.,H+56.,76.);
            if(Display)Landmark(Bay,2+Place(Side));
            else if(Chamber)Chapel(Bay,I);
            else Burial(Bay,I!=(Side>0.?1:-2),I==0?3:I%2?0:1);
            if(I==2)continue;
            const FPanel Pier=Bay.Move(230.,0.);
            Box(Pier.Move(0.,135.,33.),Brick,Ash,83.,309.,104.);
            Box(Pier.Move(0.,23.,58.),Stone,Ash,119.,54.,120.);
            Box(Pier.Move(0.,293.,40.),Stone,0x9a9483,103.,19.,125.);
            for(int32 J=0;J<3;++J)
                Box(Pier.Move(0.,228.+J*9.,39.),Clay,Pearl,86.,7.,102.);
            Sconce(Pier.Move(0.,139.,86.));
        }
    }

    const FPanel Wall({1368.,0.,0.},Y);
    Box(Wall.Move(0.,-27.,102.),Stone,Slate,2288.,50.,211.);
    Box(Wall.Move(0.,174.,-37.),Brick,Ash,2288.,443.,74.);
    for(double Side:{-1.,1.})
    {
        const FPanel Bay=Wall.Move(811.*Side,0.,31.);
        Box(Bay.Move(0.,137.,-14.),Brick,0x978f87,480.,345.,29.);
        if(Chamber)Landmark(Bay.Move(-Side*48.,0.),Place(Side));
        else Burial(Bay,Side<0.,2);
        for(double U:{174.,476.})
        {
            const auto Pillar=Wall.Move(Side*U,0.,55.);
            Box(Pillar.Move(0.,172.),Brick,0xb7b0a0,68.,392.,104.);
            Box(Pillar.Move(0.,24.,13.),Stone,Ash,88.,51.,141.);
            Box(Pillar.Move(0.,343.),Marble,0xb8b3a7,89.,31.,151.);
            Box(Pillar.Move(0.,368.),Clay,Pearl,97.,16.,155.);
            Sconce(Pillar.Move(0.,142.,54.));
        }
    }
    // Small central blind arcade between the two full-height portals.
    Box(Wall.Move(0.,167.,23.),Brick,Ash,272.,395.,48.);
    if(Chamber)CofferDoor(Wall.Move(0.,0.,49.));
    else Burial(Wall.Move(0.,0.,49.),true,0);
    const auto Door=Wall.Move(-320.,0.,88.);
    Box(Door.Move(0.,185.,-43.),Brick,0xc9c1ac,304.,409.,86.);
    ExitDoor(Door);
    Toll(Wall.Move(320.,0.));
}

enum class ELight : uint8 { Key,Fill,Oil,Door,Bell,Coffer };
struct FPool
{
    FVector At;
    float Power,Reach;
    ELight Kind;
};
const FPool Pools[]={
    {{-240.,-184.,552.},121.f,1560.f,ELight::Key},
    {{ 445., 235.,431.}, 49.f,1210.f,ELight::Fill},
    {{-714.,-840.,182.}, 31.f, 763.f,ELight::Oil},
    {{-704., 832.,168.}, 33.f, 785.f,ELight::Oil},
    {{ 264.,-842.,173.}, 30.f, 704.f,ELight::Oil},
    {{ 235., 855.,165.}, 30.f, 690.f,ELight::Oil},
    {{1029.,-320.,211.}, 49.f, 633.f,ELight::Door},
    {{1034., 320.,193.}, 54.f, 630.f,ELight::Bell},
    {{1112.,   0.,155.}, 39.f, 383.f,ELight::Coffer}
};

int32 PoolCount(int32 Theme)
{
    return int32(UE_ARRAY_COUNT(Pools))-(Theme==INDEX_NONE?1:0);
}
}

bool FDelveHall::Begin(AActor& Owner,const FVector& Centre,const FCryptRoom* Room)
{
    using namespace RegiaDelveHall;
    if(!Room&&Theme==INDEX_NONE&&Ready()&&Hall->GetOwner()==&Owner&&
       Hall->GetComponentLocation().Equals(Centre,.01))return true;
    Release();
    if(!Owner.GetWorld()||Centre.ContainsNaN())return false;

    if(Room)Theme=FMath::Clamp(Room->Theme,0,int32(UE_ARRAY_COUNT(Palettes))-1);
    FStonework Mason(Room,Theme);
    Mason.Pavement();
    for(const auto& At:Mason.Columns)Mason.Column(At);
    Mason.Galleries();
    auto* Mesh=NewObject<UProceduralMeshComponent>(&Owner,NAME_None,RF_Transient);
    Hall=Mesh;
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetAffectDynamicIndirectLighting(false);
    Mesh->SetCastShadow(true);
    Mesh->SetWorldLocation(Centre);
    for(int32 I=0;I<RegiaDelveHall::Count;++I)
    {
        const TCHAR* Name=Swatches[I].Name;
        const FString Path=FString::Printf(TEXT("/Game/Minerals/%s.%s"),Name,Name);
        auto* Surface=LoadObject<UMaterialInterface>(nullptr,*Path);
        if(!Surface)
        {
            UE_LOG(LogTemp,Warning,TEXT("REGIA burial court missing material %s"),*Path);
            Release();
            return false;
        }
        if(I==Sky||I==Ember||I==Bronze||I==Gilt)
        {
            auto* Finish=UMaterialInstanceDynamic::Create(Surface,Mesh);
            if(I==Sky||I==Ember)
            {
                Finish->SetVectorParameterValue(TEXT("Pigment"),FLinearColor::White);
                Finish->SetVectorParameterValue(TEXT("Glow"),I==Ember?
                    FLinearColor(6.2f,1.91f,.24f):FLinearColor(.23f,.62f,.74f));
                if(I==Sky)Daylight=Finish;
            }
            else
            {
                // Preserve the silhouette in the absence of a sky reflection.
                Finish->SetScalarParameterValue(TEXT("Metallic"),.39f);
                Finish->SetScalarParameterValue(TEXT("Roughness"),.41f);
            }
            Surface=Finish;
        }
        Mesh->SetProcMeshSection(I,Mason.Parts[I]);
        Mesh->SetMaterial(I,Surface);
        Mason.Parts[I].Reset();
    }
    Mesh->RegisterComponent();

    for(int32 I=0;I<PoolCount(Theme);++I)
    {
        const auto& Pool=Pools[I];
        auto* Light=NewObject<UPointLightComponent>(&Owner,NAME_None,RF_Transient);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetWorldLocation(Centre+Pool.At);
        Light->SetIntensityUnits(ELightUnits::Candelas);
        Light->SetIntensity(Pool.Power);
        Light->SetCastShadows(Pool.Kind==ELight::Key);
        Light->SetAttenuationRadius(Pool.Reach);
        const bool High=Pool.Kind==ELight::Key||Pool.Kind==ELight::Fill;
        Light->SetSourceRadius(High?69.f:16.f);
        Light->SetSoftSourceRadius(High?94.f:28.f);
        Light->SetSpecularScale(High?.14f:.58f);
        Light->SetIndirectLightingIntensity(0.f);
        Light->SetVolumetricScatteringIntensity(.02f);
        const FLinearColor Oil=Mason.Style?Mason.Style->Oil:FLinearColor(1.f,.48f,.18f);
        Light->SetLightColor(High?FLinearColor(.53f,.69f,1.f):
            Pool.Kind==ELight::Door?FLinearColor(.51f,1.f,.94f):
            Pool.Kind==ELight::Coffer?FLinearColor(.8f,.46f,1.f):
            Pool.Kind==ELight::Bell?FLinearColor(1.f,.48f,.18f):Oil,false);
        Light->RegisterComponent();
        Lights.Emplace(Light);
    }
    if(!Ready()){Release();return false;}
    Update(0.f,false,false,false);
    return true;
}

void FDelveHall::Update(float Time,bool Choice,bool Boss,bool Won)
{
    using namespace RegiaDelveHall;
    if(!Ready()||!FMath::IsFinite(Time))return;
    const FPalette* Style=Theme==INDEX_NONE?nullptr:&Palettes[Theme];
    // The Keeper may still be the last foe when all three paths reopen.
    const bool AtOffer=Choice&&(!Boss||Style);
    const int32 State=Won?3:AtOffer?1:Boss?2:0;
    const bool Changed=State!=LastState;
    if(Changed)
    {
        const float Shine=State==3?3.1f:State==1?2.2f:.63f;
        Daylight->SetVectorParameterValue(TEXT("Glow"),FLinearColor(.39f,.92f,1.f)*Shine);
    }
    for(int32 I=0;I<Lights.Num();++I)
    {
        const auto& Pool=Pools[I];
        auto* Light=Lights[I].Get();
        const float T=Time+I*3.13f;
        const float Wick=1.f+.031f*FMath::Sin(T*6.17f)+.018f*FMath::Cos(T*11.78f);
        float Factor=1.f;
        switch(Pool.Kind)
        {
        case ELight::Key:
            if(!Changed)continue;
            Light->SetLightColor(State==3?FLinearColor(.87f,.86f,.77f):
                Style?Style->Key:FLinearColor(.53f,.69f,1.f),false);
            Factor=State==3?1.18f:1.f;
            break;
        case ELight::Fill:
            if(!Changed)continue;
            Light->SetLightColor(State==2?FLinearColor(.87f,.43f,.35f):
                Style?Style->Fill:FLinearColor(.49f,.69f,1.f),false);
            break;
        case ELight::Door:
            if(!Changed)continue;
            Factor=State==3?1.64f:State==1?1.37f:.68f;
            break;
        case ELight::Bell:
            Factor=Wick*(State==1?1.41f+.08f*FMath::Sin(Time*2.8f):State==2?1.2f:.84f);
            break;
        case ELight::Coffer:
            Factor=State==1?1.52f+.12f*FMath::Sin(Time*2.2f):.48f;
            break;
        case ELight::Oil:
            Factor=Wick;
            break;
        }
        Light->SetIntensity(Pool.Power*Factor);
    }
    LastState=State;
}

bool FDelveHall::Ready() const
{
    const auto* Mesh=Hall.Get();
    if(!Mesh||!Mesh->IsRegistered()||Mesh->GetNumSections()!=RegiaDelveHall::Count||
       !Daylight.IsValid()||Lights.Num()!=RegiaDelveHall::PoolCount(Theme))return false;
    for(const auto& Light:Lights)if(!Light.IsValid()||!Light->IsRegistered())return false;
    return true;
}

void FDelveHall::Release()
{
    for(auto& Ref:Lights)if(auto* Light=Ref.Get())Light->DestroyComponent();
    Lights.Reset();
    Daylight.Reset();
    if(auto* Mesh=Hall.Get())Mesh->DestroyComponent();
    Hall.Reset();
    Theme=INDEX_NONE;
    LastState=INDEX_NONE;
}

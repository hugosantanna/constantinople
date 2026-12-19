#include "CryptHall.h"

#include "Components/PointLightComponent.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

// A fictional lower church for the chapter. The relief, inlaid floor and
// painted imagery are original interpretations. Surface textures are the
// same cooked Minerals used by the district.
namespace TheklaCrypt
{
constexpr double Pi=UE_DOUBLE_PI;
const FVector X=FVector::ForwardVector,Y=FVector::RightVector,Z=FVector::UpVector;
constexpr uint32 Ivory=0xf3e5bf,Ochre=0xf4ba59,Lapis=0x435576,Madder=0x9b4938,
    Ink=0x3a302e,Green=0x577464;

// Keep the physical repeat lengths used by Tools/finishes.py. Wet limestone
// uses the dry relief map with a thinner surface film.
enum EMat : uint8
{
    Brick,Clay,Lime,Stone,Marble,Red,Grass,Bronze,Gold,Fire,Wet,Flag,Count
};
struct FFinish
{
    const TCHAR* Asset;
    double Tile;
};
constexpr FFinish Finishes[]={
    {TEXT("MI_OldBrick"),452.}, {TEXT("MI_ArchBrick"),62.},
    {TEXT("MI_Lime"),134.}, {TEXT("MI_Limestone"),153.},
    {TEXT("MI_Proconnesian"),273.}, {TEXT("MI_RedMarble"),273.},
    {TEXT("MI_Verde"),273.}, {TEXT("MI_Bronze"),73.},
    {TEXT("MI_Gilt"),70.}, {TEXT("MI_Flame"),70.},
    {TEXT("MI_Limestone"),153.}, {TEXT("MI_MarbleCut"),120.}
};
static_assert(UE_ARRAY_COUNT(Finishes)==Count);

// Right and up as seen by a visitor looking at a surface. A positive depth
// comes out of the wall. The same drawing tools serve a wall and the floor.
struct FPanel
{
    FVector At,U,V,N;
    FPanel(FVector Centre,FVector Right,FVector Up=Z)
        : At(Centre),U(Right),V(Up),N(FVector::CrossProduct(Up,Right)) {}
    FVector P(double A,double B,double D=0.) const {return At+U*A+V*B+N*D;}
    FPanel Shift(double A,double B,double D=0.) const {return {P(A,B,D),U,V};}
};

struct FMason
{
    FRandomStream Random{116482};
    FProcMeshSection Sections[Count];
    double Pick(double Lo,double Hi) {return FMath::Lerp(Lo,Hi,double(Random.FRand()));}

    // Supply an outward hint so the same construction works on opposite
    // walls. UE's front face runs clockwise when viewed from the normal.
    void Face(EMat M,uint32 RGB,FVector Out,FVector A,FVector B,FVector C,
              const FVector* D=nullptr,const FVector2D* UV=nullptr)
    {
        FVector Normal=FVector::CrossProduct(B-A,C-A);
        if(!Normal.Normalize())return;
        const bool Flip=FVector::DotProduct(Out,Normal)<0.;
        if(Flip)Normal=-Normal;
        // Keep the grain continuous across spoke-shaped cuts in one plane.
        const FVector Tangent=UV?(B-A).GetSafeNormal():FMath::Abs(Normal.Z)>.92?
            FVector::VectorPlaneProject(X,Normal).GetSafeNormal():FVector::CrossProduct(Normal,Z).GetSafeNormal();
        const FVector Down=FVector::CrossProduct(Normal,Tangent);
        const double Tile=Finishes[M].Tile;
        const FVector2D Base=UV?*UV:FVector2D(FVector::DotProduct(A,Tangent),FVector::DotProduct(A,Down))/Tile;
        const FColor Dye=FLinearColor::FromSRGBColor(
            FColor(uint8(RGB>>16),uint8(RGB>>8),uint8(RGB),255)).ToFColor(false);
        auto& Part=Sections[M];
        const uint32 I=uint32(Part.ProcVertexBuffer.Num());
        auto Add=[&](const FVector& P)
        {
            auto& Vertex=Part.ProcVertexBuffer.AddDefaulted_GetRef();
            Vertex.Position=P;
            Vertex.Normal=Normal;
            Vertex.Tangent=FProcMeshTangent(Tangent,false);
            Vertex.Color=Dye;
            Vertex.UV0=Base+FVector2D(FVector::DotProduct(P-A,Tangent),FVector::DotProduct(P-A,Down))/Tile;
            Vertex.UV1=Vertex.UV0*5.4;
            Part.SectionLocalBox+=P;
        };
        Add(A);Add(B);Add(C);
        if(D)Add(*D);
        auto Tri=[&](uint32 J,uint32 K)
        {
            Part.ProcIndexBuffer.Add(I);
            Part.ProcIndexBuffer.Add(Flip?J:K);
            Part.ProcIndexBuffer.Add(Flip?K:J);
        };
        Tri(I+1,I+2);
        if(D)Tri(I+2,I+3);
    }
    void Quad(EMat M,uint32 Colour,FVector Out,FVector A,FVector B,FVector C,FVector D)
    {
        Face(M,Colour,Out,A,B,C,&D);
    }
    void Rect(EMat M,uint32 Colour,FVector Centre,FVector U,FVector V,FVector Out)
    {
        Quad(M,Colour,Out,Centre-U-V,Centre+U-V,Centre+U+V,Centre-U+V);
    }
    void Block(const FPanel& F,EMat M,uint32 Colour,double W,double H,double D)
    {
        const FVector U=F.U*(W*.5),V=F.V*(H*.5),N=F.N*(D*.5);
        for(double S:{-1.,1.})
        {
            Rect(M,Colour,F.At+S*N,U,V,S*N);
            Rect(M,Colour,F.At+S*U,N,V,S*U);
            Rect(M,Colour,F.At+S*V,U,N,S*V);
        }
    }
    void Turn(EMat M,uint32 Colour,FVector A,FVector B,double R,double Top,int32 Steps=12)
    {
        const FVector Axis=(B-A).GetSafeNormal();
        FVector U,V;
        Axis.FindBestAxisVectors(U,V);
        auto Radius=[&](int32 I)
        {
            const double T=2.*Pi*I/Steps;
            return U*FMath::Cos(T)+V*FMath::Sin(T);
        };
        for(int32 I=0;I<Steps;++I)
        {
            const FVector P=Radius(I),Q=Radius(I+1);
            Quad(M,Colour,P+Q,A+R*P,A+R*Q,B+Top*Q,B+Top*P);
            Face(M,Colour,-Axis,A,A+R*P,A+R*Q);
            Face(M,Colour,Axis,B,B+Top*P,B+Top*Q);
        }
    }

    // A filled disc when Inner is zero. Positive Inner gives an annulus.
    void Round(const FPanel& F,EMat M,uint32 Dye,double Outer,double Inner=0.,int32 N=32)
    {
        auto Radial=[&](int32 I)
        {
            const double T=2.*Pi*I/N;
            return F.U*FMath::Cos(T)+F.V*FMath::Sin(T);
        };
        for(int32 I=0;I<N;++I)
        {
            const FVector A=Radial(I),B=Radial(I+1);
            if(Inner>0.)Quad(M,Dye,F.N,F.At+Outer*A,F.At+Outer*B,F.At+Inner*B,F.At+Inner*A);
            else Face(M,Dye,F.N,F.At,F.At+Outer*A,F.At+Outer*B);
        }
    }
    void Cross(const FPanel& F,double R,EMat M,uint32 Dye)
    {
        for(int32 I=0;I<4;++I)
        {
            const FVector U=(I%2?F.V:F.U)*(I<2?1.:-1.);
            const FVector V=FVector::CrossProduct(F.N,U);
            const FVector Tip=F.At+U*R;
            Quad(M,Dye,F.N,F.At-R*.104*V,Tip-R*.225*V,Tip+R*.225*V,F.At+R*.104*V);
        }
        Round(F.Shift(0.,0.,.19),M,Dye,R*.22,0.,12);
    }
    void Floor();
    void Vault();
    void Arch(const FPanel& F,double W,double H,double Band,double Depth,int32 N,bool Both=false);
    void Opening(const FPanel& F,double Reach,double Spring,double R,double Rise,double Height,double Depth);
    void Pier(const FPanel& F);
    void Side(const FPanel& F,int32 Bay);
    void Tomb(const FPanel& F,int32 Index);
    void Icon(const FPanel& F,double R,bool Rosette=false);
    void East();
    void West();
    void Lamp(FVector Cup);
};

void FMason::Floor()
{
    const FPanel Ground({0.,0.,-1.3},Y,X);
    Rect(Stone,0x57534c,Ground.At,X*1090.,Y*840.,Z);
    // Recess the bedding and bevel the visible edges. Vary the joints within
    // each course while leaving a single walking datum for the controller.
    constexpr uint32 Tones[]={0xb6ab98,0x999d98,0xc0bcb0,0xaaa794,0xd2c5ae};
    for(int32 Row=0;Row<24;++Row)
    {
        const double V=-838.+70.*Row;
        double A=-1082.;
        while(A<1081.)
        {
            double B=A+Pick(74.,112.);
            if(B>1030.)B=1082.;
            const double H=Pick(-.46,-.04);
            const double W=(B-A)*.5-.35;
            const FVector Centre((A+B)*.5,V+34.5,H);
            const FVector U=X*(W-1.15),D=Y*33.1;
            const uint32 Tint=Tones[Random.RandRange(0,UE_ARRAY_COUNT(Tones)-1)];
            Rect(Flag,Tint,Centre,U,D,Z);
            for(double S:{-1.,1.})
            {
                const FVector Edge=Centre+S*U,Foot=Edge+S*X*1.15-Z*1.3;
                Quad(Flag,Tint,Z,Edge-D,Edge+D,Foot+D+Y,Foot-D-Y);
                const FVector End=Centre+S*D,Base=End+S*Y-Z*1.3;
                Quad(Flag,Tint,Z,End-U,End+U,Base+U+1.15*X,Base-U-1.15*X);
            }
            A=B;
        }
    }
    // Irregular shallow water follows the gutter. Keep the inlay dry.
    for(double S:{-1.,1.})for(int32 Patch=0;Patch<6;++Patch)
    {
        const FVector Mid(-826.+Patch*316.+Pick(-84.,84.),S*Pick(516.,638.),.09);
        const double W=Pick(51.,138.),H=Pick(16.,55.);
        FVector First=Mid+X*W,Last=First;
        for(int32 I=1;I<=26;++I)
        {
            const double T=2.*Pi*I/26.;
            const FVector Next=I==26?First:Mid+Pick(.57,1.13)*(X*W*FMath::Cos(T)+Y*H*FMath::Sin(T));
            Face(Wet,0x657875,Z,Mid,Last,Next);
            Last=Next;
        }
    }
    // A worn opus sectile pavement. Nested roundels and cut lozenges lead
    // from the stair towards the eastern tomb without filling the aisle.
    for(double S:{-1.,1.})
    {
        Rect(Red,Ivory,{0.,S*149.,.13},X*1000.,Y*7.7,Z);
        Rect(Marble,0xb3b3ab,{0.,S*162.,.14},X*1000.,Y*2.5,Z);
        for(int32 I=-15;I<=15;++I)
        {
            const FVector P(I*64.,S*149.,.31);
            if(Random.FRand()<.086f)continue;
            Quad(Marble,0xcab990,Z,P+X*16.,P+Y*6.,P-X*16.,P-Y*6.);
        }
    }
    const FPanel Disc({0.,0.,.13},Y,X);
    Round(Disc,Grass,0xadb5b5,139.,0.,72);
    Round(Disc.Shift(0.,0.,.17),Marble,0xb7ad99,135.,127.,72);
    Round(Disc.Shift(0.,0.,.21),Red,0xc9b8a1,121.,96.,72);
    for(int32 I=0;I<24;++I)
    {
        const double T=2.*Pi*I/24.;
        const FVector U=FMath::Cos(T)*X+FMath::Sin(T)*Y,V=FVector::CrossProduct(Z,U);
        const FVector P=U*108.+Z*.58;
        Quad(Marble,I%5?0xccc1ad:0x908f82,Z,P+U*11.,P+V*12.,P-U*11.,P-V*12.);
        if(I%3)continue;
        const FVector C=Z*.37;
        Quad(Marble,0xbcb097,Z,C+14.*U,C+51.*U+18.*V,C+91.*U,C+51.*U-18.*V);
    }
    Round(Disc.Shift(0.,0.,.47),Red,0xcebd9c,27.);
    Round(Disc.Shift(0.,0.,.69),Marble,0xeee0c2,27.,23.);
}

// Openings are genuine recesses. The returns, soffit and recessed bedding
// remain visible at eye level when a visitor stands next to either jamb.
void FMason::Arch(const FPanel& F,double W,double H,double Band,double Depth,int32 N,bool Both)
{
    auto Arc=[&](double T,double R,double D)
    {
        return F.P((W+R)*FMath::Cos(T),(H+R)*FMath::Sin(T),D);
    };
    for(int32 I=0;I<N;++I)
    {
        const double A=Pi*I/N,B=Pi*(I+1)/N,Mid=(A+B)*.5;
        const double L=A+.035*(B-A),R=B-.035*(B-A);
        const bool Key=I==N/2;
        const EMat M=Key||I%4==0?Stone:Clay;
        const double Project=Key?3.4:Pick(.2,1.25);
        const double Under=Key?-2.:0.;
        const uint32 Tone=Pick(.0,1.)<.45?0xc3b4a1:0xe1d3bc;
        auto Voussoir=[&](double D,double S)
        {
            Quad(Stone,0x756c64,S*F.N,Arc(A,0.,D-S),Arc(B,0.,D-S),
                 Arc(B,Band,D-S),Arc(A,Band,D-S));
            Quad(M,Tone,S*F.N,Arc(L,Under,D+Project*S),Arc(R,Under,D+Project*S),
                 Arc(R,Band,D+Project*S),Arc(L,Band,D+Project*S));
            for(double T:{L,R})
            {
                const FVector End=F.U*FMath::Sin(T)-F.V*FMath::Cos(T);
                Quad(M,0x9c8876,T==L?End:-End,Arc(T,Under,D-S),Arc(T,Band,D-S),
                     Arc(T,Band,D+Project*S),Arc(T,Under,D+Project*S));
            }
        };
        Voussoir(0.,1.);
        if(Both)Voussoir(-Depth,-1.);
        const FVector In=-F.U*FMath::Cos(Mid)-F.V*FMath::Sin(Mid);
        Quad(M,Tone,In,Arc(A,Under,Project),Arc(B,Under,Project),
             Arc(B,Under,-Depth-Project),Arc(A,Under,-Depth-Project));
        Quad(Brick,0x978776,-In,Arc(A,Band,Project),Arc(B,Band,Project),
             Arc(B,Band,-Depth-Project),Arc(A,Band,-Depth-Project));
    }
}

void FMason::Opening(const FPanel& F,double Reach,double Spring,double R,double Rise,double Height,double Depth)
{
    for(double S:{-1.,1.})
    {
        Rect(Brick,0xc8bda8,F.P(S*(R+Reach)*.5,Height*.5),F.U*((Reach-R)*.5),F.V*(Height*.5),F.N);
        Rect(Brick,0x8d857c,F.P(S*R,Spring*.5,-Depth*.5),F.N*(Depth*.5),F.V*(Spring*.5),-S*F.U);
        const int32 Courses=FMath::Max(5,FMath::RoundToInt((Reach-R)/17.));
        double Previous=26.;
        for(int32 J=0;J<Courses;++J)
        {
            const double A=S*FMath::Lerp(R,Reach,double(J)/Courses);
            const double B=S*FMath::Lerp(R,Reach,double(J+1)/Courses);
            const double RiseOfDamp=Pick(19.,58.);
            Quad(Wet,0x85928b,F.N,F.P(A,0.,.2),F.P(B,0.,.2),
                 F.P(B,RiseOfDamp,.2),F.P(A,Previous,.2));
            Previous=RiseOfDamp;
        }
    }
    auto Point=[&](double A){return F.P(R*FMath::Cos(A),Spring+Rise*FMath::Sin(A));};
    for(int32 I=0;I<40;++I)
    {
        const FVector A=Point(Pi*I/40.),B=Point(Pi*(I+1)/40.);
        const FVector TopA=A+F.V*(Height-(A.Z-F.At.Z)),TopB=B+F.V*(Height-(B.Z-F.At.Z));
        Quad(Brick,0xc8bda8,F.N,A,B,TopB,TopA);
    }
}

void FMason::Pier(const FPanel& F)
{
    Block(F.Shift(0.,143.),Brick,0xb7a790,89.,286.,74.);
    Block(F.Shift(0.,14.,4.),Wet,0x75827b,108.,28.,97.);
    Block(F.Shift(0.,35.,4.),Stone,0xbcb3a1,100.,14.,91.);
    const FVector Axis=F.P(0.,0.,35.);
    auto Drum=[&](EMat M,uint32 Dye,double A,double B,double R,double T)
    {
        Turn(M,Dye,Axis+A*Z,Axis+B*Z,R,T,16);
    };
    Drum(Marble,0xb5b2a4,42.,52.,30.,23.);
    Drum(Stone,0x958d81,52.,59.,25.,24.);
    Drum(Marble,0xb6ada5,59.,231.,22.7,19.1);
    Drum(Marble,0xd5cdc0,231.,238.,21.,23.);
    Drum(Stone,0xc4bead,238.,263.,21.,32.);
    for(int32 I=-3;I<=3;++I)
    {
        const double T=I*.41;
        const FVector Radial=F.N*FMath::Cos(T)+F.U*FMath::Sin(T);
        const FVector Across=FVector::CrossProduct(Radial,Z);
        const FVector Tip=Axis+Radial*33.+Z*262.;
        const FVector Foot=Axis+Radial*22.+Z*239.;
        const FVector Vein=FMath::Lerp(Tip,Foot,.46)+Radial*4.;
        for(double S:{-1.,1.})
            Face(Marble,Ivory,Radial,Foot,Vein+Across*S*4.9,Tip);
    }
    Block(F.Shift(0.,269.,6.),Stone,0xb6a88f,94.,12.,99.);
    Block(F.Shift(0.,281.,6.),Marble,0xc4bba9,112.,12.,109.);
}

void FMason::Vault()
{
    // Continuous arc length avoids a vertical seam in the brick bonding as
    // the barrel turns overhead. Each transverse rib lands on two spolia.
    auto Spring=[](double T){return Y*(706.*FMath::Cos(T))+Z*(287.+285.*FMath::Sin(T));};
    double Length=0.;
    for(int32 I=0;I<68;++I)
    {
        const FVector A=Spring(Pi*I/68.),B=Spring(Pi*(I+1)/68.);
        const FVector D=B-X*1030.;
        const FVector2D UV(-1030./452.,Length/452.);
        Face(Brick,0xbba792,-Z,A-X*1030.,A+X*1030.,B+X*1030.,&D,&UV);
        Length+=(B-A).Size();
    }
    for(int32 Bay=0;Bay<=5;++Bay)
    {
        const double U=-960.+384.*Bay;
        Arch({{U-36.,0.,287.},Y},634.,234.,54.,72.,47,true);
        for(double S:{-1.,1.})Pier({{U,S*681.,0.},-S*X});
    }
    for(double S:{-1.,1.})
    {
        for(double End:{-1.,1.})
            Rect(Brick,0xb5ab9b,{End*993.,S*706.,146.},X*33.,Z*147.,-S*Y);
        for(int32 I=0;I<5;++I)
            Side({{-768.+384.*I,S*706.,0.},-S*X},I+(S>0.?5:0));
    }
}

// Flared cross on lime, a dotted red fillet and paired sprays of palm.
// A quieter rosette survives on some of the side bays.
void FMason::Icon(const FPanel& F,double R,bool Rosette)
{
    Round(F,Lime,Madder,R,0.,64);
    Round(F.Shift(0.,0.,.18),Lime,Ochre,R*.949,0.,64);
    Round(F.Shift(0.,0.,.34),Lime,Rosette?Green:Lapis,R*.91,0.,64);
    Round(F.Shift(0.,0.,.57),Lime,0x8fa596,R*.844,R*.818,64);
    for(int32 I=0;I<36;++I)
    {
        const double T=I*2.*Pi/36.;
        const double A=R*FMath::Cos(T),B=R*FMath::Sin(T);
        if(Random.FRand()>.074f)
            Round(F.Shift(.876*A,.876*B,.62),Lime,I%3?Ivory:Ochre,R*.017,0.,7);
        if(Rosette||I%3)continue;
        const FPanel Star=F.Shift(.724*A,.724*B,.73);
        Cross(Star,R*.043,Lime,Ivory);
    }
    if(Rosette)
    {
        for(int32 I=0;I<12;++I)
        {
            const double T=Pi*I/6.;
            const FVector U=R*(F.U*FMath::Cos(T)+F.V*FMath::Sin(T)),V=FVector::CrossProduct(F.N,U);
            const FVector O=F.At+F.N*.9;
            Quad(Lime,I%2?Ivory:Ochre,F.N,O+.08*U,O+.54*U+.118*V,O+.74*U,O+.54*U-.118*V);
        }
    }
    else
    {
        Cross(F.Shift(0.,0.,.88),R*.607,Lime,Madder);
        Cross(F.Shift(0.,0.,1.16),R*.555,Lime,Ochre);
    }
    Round(F.Shift(0.,0.,1.61),Red,0xf5d294,R*.116,0.,16);
    Round(F.Shift(0.,0.,1.82),Gold,Ivory,R*.078,0.,16);
    for(double S:{-1.,1.})for(double H:{-1.,1.})
    {
        if(Rosette)continue;
        const FVector Stem=(F.U*S+F.V*H).GetSafeNormal();
        const FVector Leaf=FVector::CrossProduct(Stem,F.N);
        const FVector Base=F.At+1.34*F.N+R*.198*Stem;
        Face(Lime,Ivory,F.N,Base-Leaf*R*.017,Base+Leaf*R*.017,Base+Stem*R*.396);
        for(int32 I=0;I<4;++I)for(double LeafSide:{-1.,1.})
        {
            const FVector P=Base+Stem*R*(.05+.069*I)+F.N*.16;
            const FVector Tip=P+R*(Stem*.108+LeafSide*Leaf*(.117-.013*I));
            const FVector Bulge=FMath::Lerp(P,Tip,.51)+LeafSide*Leaf*R*.032;
            Face(Lime,I%2?0xb0ba91:0x94a679,F.N,P,Bulge,Tip);
        }
    }
    for(int32 I=0;I<42;++I)
    {
        const double T=Pick(-Pi,Pi),D=R*Pick(.39,1.);
        const FVector P=F.P(D*FMath::Cos(T),D*FMath::Sin(T),2.05);
        const double Width=R*Pick(.003,.032);
        Quad(Lime,I%3?0xbaad99:0x746857,F.N,P+F.U*Width,P+F.V*Width*.5,
             P-F.U*.68*Width,P-F.V*Width*Pick(.8,2.2));
    }
}

void FMason::Tomb(const FPanel& F,int32 Index)
{
    const EMat Body=Index%3==1?Flag:Marble;
    const uint32 Hue=Index%3==1?0xc8b397:0xb8b8ae;
    Block(F.Shift(0.,6.),Stone,0x817d72,229.,12.,99.);
    Block(F.Shift(0.,15.),Body,Hue,219.,9.,94.);
    Block(F.Shift(0.,21.),Body,0xa69b84,211.,5.,87.);
    Block(F.Shift(0.,43.),Body,Hue,205.,42.,82.);
    Block(F.Shift(0.,65.),Body,0x9f9c92,212.,5.,87.);
    Block(F.Shift(0.,71.),Body,Hue,220.,8.,92.);
    const FPanel Faceplate=F.Shift(0.,43.,41.2);
    for(double U:{-65.,0.,65.})
    {
        const FPanel T=Faceplate.Shift(U,0.);
        Round(T,Stone,0x6e655a,17.,13.7,20);
        Round(T.Shift(0.,0.,.3),Body,Ivory,16.4,14.6,20);
        if(Index%2==0||U==0.)Cross(T.Shift(0.,0.,.46),12.1,Body,0x817763);
        else
        {
            for(int32 I=0;I<6;++I)
            {
                const double A=Pi*I/3.;
                Round(T.Shift(FMath::Cos(A)*7.9,FMath::Sin(A)*7.9,.5),Body,0x887964,3.6,0.,8);
            }
        }
    }
    for(double U:{-94.,-32.,32.,94.})
    {
        Block(Faceplate.Shift(U,0.),Body,0x948c81,4.8,39.,2.8);
        Block(Faceplate.Shift(U,0.,1.64),Body,Ivory,2.6,35.,1.1);
    }
    // Two lids sit askew on dark cavities. The rest have pitched roofs
    // with a ridge cap and four projecting stone ears.
    const bool Shifted=Index==3||Index==7;
    const FPanel Top=F.Shift(Shifted?16.:0.,75.,Shifted?-17.:0.);
    if(Shifted)Rect(Stone,0x302c28,F.P(0.,75.16),F.U*99.,F.N*38.,Z);
    Block(Top.Shift(0.,3.),Body,Hue,217.,6.,92.);
    for(double S:{-1.,1.})
    {
        Quad(Body,Hue,Z,Top.P(-108.,6.,S*46.),Top.P(108.,6.,S*46.),
             Top.P(108.,22.),Top.P(-108.,22.));
        Face(Body,Hue,S*F.U,Top.P(S*108.,6.,-46.),Top.P(S*108.,6.,46.),Top.P(S*108.,22.));
        for(double H:{-1.,1.})
            Block(Top.Shift(S*101.,10.,H*40.),Body,Hue,14.,12.,12.);
    }
    Block(Top.Shift(0.,22.),Body,0xc3b9aa,216.,4.,9.);
}

void FMason::Side(const FPanel& F,int32 Bay)
{
    Opening(F,192.,139.,127.,109.,301.,118.);
    Arch(F.Shift(0.,139.,16.),127.,109.,24.,134.,21);
    for(double S:{-1.,1.})
    {
        for(int32 I=0;I<6;++I)
            Block(F.Shift(S*139.,11.5+I*23.,6.),I<2?Wet:Stone,I<2?0x90957f:0xb2ab9a,24.,22.,20.);
        Block(F.Shift(S*139.,135.,6.),Marble,0xe1d8c2,35.,9.,28.);
    }
    Rect(Brick,0x736b5f,F.P(0.,133.,-117.),F.U*132.,Z*135.,F.N);
    Rect(Stone,0x766e60,F.P(0.,.24,-58.),F.U*128.,F.N*60.,Z);
    if(Bay==2||Bay==6||Bay==9)
    {
        // Capped loculi, some with an empty dark recess. Each niche has
        // a lintel bearing a small red-painted cross.
        for(int32 I=0;I<3;++I)
        {
            const FPanel Shelf=F.Shift(0.,I*54.+5.,-56.);
            Block(Shelf,Stone,0xa19b89,255.,10.,117.);
            for(int32 K=-1;K<=1;++K)
            {
                const FPanel Slab=Shelf.Shift(K*83.,27.,39.);
                if((K+2*I+Bay)%5==0)continue;
                Block(Slab,Flag,0xbeb5a7,81.,43.,12.);
                Cross(Slab.Shift(0.,0.,6.3),12.,Lime,Madder);
            }
        }
        Block(F.Shift(0.,167.,-43.),Marble,0x9e9b89,237.,8.,96.);
        for(double U:{-41.5,41.5})Block(F.Shift(U,83.,-46.),Stone,0xaaa597,4.,161.,98.);
    }
    else
    {
        Tomb(F.Shift(0.,1.,-34.),Bay);
        Icon(F.Shift(0.,164.,-116.),55.,Bay%3!=1);
    }
    // A shallow impost course meets the next pier.
    Block(F.Shift(0.,278.,5.),Stone,0xb6b1a5,318.,11.,19.);
    Block(F.Shift(0.,289.,6.),Clay,0xd8b590,320.,7.,17.);
}

void FMason::East()
{
    const FPanel Wall({1025.,0.,0.},Y);
    Opening(Wall,836.,251.,299.,226.,602.,18.);
    Arch(Wall.Shift(0.,251.,43.),299.,226.,43.,45.,37);
    Arch(Wall.Shift(0.,251.,18.),347.,274.,11.,20.,47);
    for(double S:{-1.,1.})
    {
        Pier(Wall.Shift(S*342.,0.,18.));
        Block(Wall.Shift(S*509.,44.,23.),Wet,0x7b867e,231.,88.,52.);
        Block(Wall.Shift(S*509.,92.,23.),Stone,0xc1b7a5,238.,8.,58.);
        Icon(Wall.Shift(S*499.,216.,2.),93.,true);
    }
    // Half cylinder and conch, with the back cut flat for the painted field.
    auto Shell=[&](double A,double B)
    {
        return Wall.P(299.*FMath::Sin(A)*FMath::Cos(B),251.+226.*FMath::Sin(B),
                      -310.*FMath::Cos(A)*FMath::Cos(B));
    };
    for(int32 I=0;I<32;++I)
    {
        const double A=Pi*(I/32.-.5),B=A+Pi/32.;
        const FVector L=Shell(A,0.),R=Shell(B,0.);
        const FVector Inner=Wall.P(0.,251.)-(L+R)*.5;
        Quad(Lime,0xbd9062,Inner,L,R,R-Z*252.,L-Z*252.);
        for(int32 K=0;K<12;++K)
        {
            const double Lo=K*Pi/24.,Hi=(K+1)*Pi/24.;
            const FVector In=Inner-Z*(K*30.);
            if(K==11)Face(Lime,Ochre,In,Shell(A,Lo),Shell(B,Lo),Shell(B,Hi));
            else Quad(Lime,K<2?Madder:Ochre,In,Shell(A,Lo),Shell(B,Lo),Shell(B,Hi),Shell(A,Hi));
        }
    }
    Rect(Lime,0xd3ac72,Wall.P(0.,250.,-170.),Y*305.,Z*252.,-X);
    Icon(Wall.Shift(0.,253.,-169.),158.);
    Block(Wall.Shift(0.,6.,-94.),Stone,0x908874,588.,12.,320.);
    Block(Wall.Shift(0.,18.,-94.),Marble,0xbcb1a3,556.,12.,290.);
    Tomb(Wall.Shift(0.,24.,-58.),10);
}

void FMason::West()
{
    // The upper church and this return stair share a 220 cm opening,
    // a 235 cm spring line and sixteen centimetres of rise per tread.
    const FPanel F({-1025.,0.,0.},-Y);
    Opening(F,836.,235.,110.,110.,602.,448.);
    Arch(F.Shift(0.,235.,38.),110.,110.,36.,41.,19);
    for(double S:{-1.,1.})
    {
        Block(F.Shift(S*129.,117.,13.),Stone,0xc0b69d,38.,234.,43.);
        Block(F.Shift(S*129.,231.,13.),Marble,0xe8ddc5,54.,11.,55.);
        Block(F.Shift(S*381.,46.,9.),Wet,0x7e8b80,454.,92.,24.);
        Block(F.Shift(S*381.,97.,9.),Stone,0xd2c7af,461.,11.,34.);
        Rect(Lime,0xbba18b,F.P(S*385.,237.,2.),F.U*165.,Z*108.,F.N);
        Icon(F.Shift(S*385.,237.,3.),85.);
    }
    Rect(Stone,Ink,F.P(0.,298.,-448.),F.U*115.,Z*303.,F.N);
    for(int32 I=0;I<14;++I)
        Block(F.Shift(0.,I*16.+7.,-16.-32.*I),Stone,I%2?0x9b9386:0xb2a998,222.,18.,32.2);
    for(int32 I=0;I<22;++I)
    {
        auto Arc=[&](int32 K){return F.P(110.*FMath::Cos(K*Pi/22.),235.+110.*FMath::Sin(K*Pi/22.));};
        const FVector A=Arc(I),B=Arc(I+1),Slope=224.*Z-448.*F.N;
        Quad(Brick,0x746553,-Z,A,B,B+Slope,A+Slope);
    }
    for(double S:{-1.,1.})
        Face(Brick,0x86786b,-S*F.U,F.P(S*110.,235.),F.P(S*110.,459.,-448.),
             F.P(S*110.,235.,-448.));
}

void FMason::Lamp(FVector Cup)
{
    // A shallow dish hung by three stays. The chain disappears into the
    // masonry above. Six oil cups share one light source.
    const FVector Join=Cup+Z*57.;
    Turn(Bronze,0x9d927d,Join,Cup+Z*(587.-Cup.Z),.61,.61,5);
    Turn(Bronze,0xc5a470,Cup-Z*12.,Cup-Z*8.,2.,5.,10);
    Turn(Bronze,0xe7c791,Cup-Z*8.,Cup,6.,23.,24);
    Turn(Gold,0xebd7b3,Cup,Cup+Z*2.,23.,24.,24);
    Turn(Bronze,0x837769,Cup+Z*2.,Cup+Z*2.4,22.,22.,24);
    for(int32 K=0;K<6;++K)
    {
        const double T=K*Pi/3.;
        const FVector Radial=FMath::Cos(T)*X+FMath::Sin(T)*Y;
        const FVector P=Cup+Radial*16.+Z*2.;
        if(K%2==0)Turn(Bronze,0xe6d5ae,Cup+Radial*23.,Join,.53,.48,5);
        Turn(Bronze,0xba946a,P,P+Z*5.,2.7,4.4,8);
        Turn(Gold,Ivory,P+Z*5.,P+Z*6.,4.6,4.5,8);
        Turn(Fire,Ivory,P+Z*6.,P+Z*8.1,.85,1.4,7);
        Turn(Fire,Ochre,P+Z*8.1,P+Z*Pick(11.,14.)+X*.73,1.4,.12,7);
    }
    Turn(Gold,Ivory,Join-Z*1.6,Join+Z*2.4,3.2,2.8,9);
}
}

bool FCryptHall::Begin(AActor& Owner,const FVector& Centre)
{
    using namespace TheklaCrypt;
    if(Ready()&&Hall->GetOwner()==&Owner&&Hall->GetComponentLocation().Equals(Centre,.01))return true;
    Release();
    if(!Owner.GetWorld()||Centre.ContainsNaN())return false;

    FMason Work;
    Work.Floor();
    Work.Vault();
    Work.East();
    Work.West();
    // Lamps over the evidence are offset towards the player to catch the
    // cloth folds and the fracture on the western face of the bronze bell.
    struct FSite {FVector Cup;float Power,Radius;EPool Pool;};
    const FSite Sites[]={
        {{-576.,-496.,237.},17.f,546.f,EPool::Oil},
        {{-610., 509.,250.},14.f,585.f,EPool::Oil},
        {{   0., 504.,239.},18.f,552.f,EPool::Oil},
        {{ 117.,-526.,250.},13.f,522.f,EPool::Oil},
        {{ 576.,-494.,237.},18.f,556.f,EPool::Oil},
        {{ 624., 514.,251.},14.f,530.f,EPool::Oil},
        {{-403., -42.,258.},12.f,482.f,EPool::Seal},
        {{ 560., 105.,238.},13.f,474.f,EPool::Bell},
        {{ 886.,-166.,241.},19.f,577.f,EPool::Apse},
        {{ 886., 166.,241.},19.f,577.f,EPool::Apse},
        {{-438., 121.,337.},30.f,891.f,EPool::Bounce},
        {{ 336.,-113.,342.},32.f,932.f,EPool::Bounce}
    };
    // The Keeper can raise the lip of his bell to 308 cm. Lift the four
    // dishes within his reach, leaving the reflected light on the evidence
    // at its original height so the relief still catches it from the front.
    for(const auto& Site:Sites)
    {
        if(Site.Pool==EPool::Bounce)continue;
        FVector Tray=Site.Cup;
        if(Tray.SizeSquared2D()<FMath::Square(660.))Tray.Z=352.;
        Work.Lamp(Tray);
    }
    auto* Mesh=NewObject<UProceduralMeshComponent>(&Owner,NAME_None,RF_Transient);
    Hall=Mesh;
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCastShadow(true);
    Mesh->bCastShadowAsTwoSided=true;
    Mesh->SetWorldLocation(Centre);
    for(int32 I=0;I<TheklaCrypt::Count;++I)
    {
        const TCHAR* Name=Finishes[I].Asset;
        const FString Path=FString::Printf(TEXT("/Game/Minerals/%s.%s"),Name,Name);
        auto* Surface=LoadObject<UMaterialInterface>(nullptr,*Path,nullptr,LOAD_NoWarn);
        // Some development cooks omit the small emissive wick. Retain the
        // illuminated cups and all of the actual lights on those builds.
        if(!Surface&&I==Fire)
            Surface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Minerals/MI_MarbleCut.MI_MarbleCut"));
        if(!Surface)
        {
            UE_LOG(LogTemp,Warning,TEXT("REGIA lower church missing material %s"),*Path);
            Release();
            return false;
        }
        if(I==Wet)
        {
            auto* Film=UMaterialInstanceDynamic::Create(Surface,Mesh);
            Film->SetScalarParameterValue(TEXT("Roughness"),.235f);
            Surface=Film;
        }
        Mesh->SetProcMeshSection(I,Work.Sections[I]);
        Mesh->SetMaterial(I,Surface);
        Work.Sections[I].Reset();
    }
    Mesh->RegisterComponent();
    for(const auto& Site:Sites)
    {
        const bool Fill=Site.Pool==EPool::Bounce;
        const bool Shadows=Site.Pool==EPool::Seal||Site.Pool==EPool::Bell;
        auto* Light=NewObject<UPointLightComponent>(&Owner,NAME_None,RF_Transient);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetIntensityUnits(ELightUnits::Candelas);
        Light->SetCastShadows(Shadows);
        Light->SetAttenuationRadius(Site.Radius);
        Light->SetSourceRadius(Fill?72.f:Shadows?7.f:17.f);
        Light->SetSoftSourceRadius(Fill?108.f:Shadows?13.f:25.f);
        Light->SetSpecularScale(Fill?.09f:.45f);
        Light->SetVolumetricScatteringIntensity(.04f);
        Light->SetIndirectLightingIntensity(0.f);
        // The two working lights sit below their reflectors to keep the
        // bronze dishes out of their own shadow paths.
        Light->SetWorldLocation(Centre+Site.Cup+Z*(Fill?0.:Shadows?-21.:13.));
        Light->SetLightColor(Fill?FLinearColor(.36f,.59f,1.f):FLinearColor(1.f,.449f,.132f),false);
        Light->SetIntensity(Site.Power);
        Light->RegisterComponent();
        Lamps.Add(FLamp{Light,Site.Power,Site.Pool});
    }
    if(Ready())return true;
    Release();
    return false;
}

void FCryptHall::Advance(float Seconds,int32 Phase)
{
    if(!Hall.IsValid()||!FMath::IsFinite(Seconds))return;
    if(LastPhase!=Phase||Seconds<ChangedAt)
    {
        ChangedAt=LastPhase==INDEX_NONE?Seconds-2.f:Seconds;
        LastPhase=Phase;
    }
    const float Dawn=Phase>=8?FMath::SmoothStep(0.f,1.7f,Seconds-ChangedAt):0.f;
    const float Tension=Phase==4||Phase==6?.79f:1.f;
    for(int32 I=0;I<Lamps.Num();++I)
    {
        const auto& Site=Lamps[I];
        auto* Light=Site.Light.Get();
        if(!Light)continue;
        if(Site.Pool==EPool::Bounce)
        {
            Light->SetLightColor(FMath::Lerp(FLinearColor(.36f,.59f,1.f),FLinearColor(1.f,.736f,.434f),Dawn),false);
            Light->SetIntensity(Site.Power*(Tension+Dawn*.41f));
            continue;
        }
        const float T=Seconds+I*3.43f;
        const float Wick=1.f+.042f*FMath::Sin(T*6.43f)+.027f*FMath::Sin(T*13.72f)+.015f*FMath::Cos(T*21.51f);
        float Power=Site.Power*Wick*Tension;
        if(Site.Pool==EPool::Seal&&Phase==3)Power*=1.25f;
        if(Site.Pool==EPool::Bell&&Phase==5)Power*=1.39f;
        if(Site.Pool==EPool::Apse)Power*=1.f+.58f*Dawn;
        Light->SetIntensity(Power);
    }
}

bool FCryptHall::Ready() const
{
    const auto* Mesh=Hall.Get();
    if(!Mesh||!Mesh->IsRegistered()||Mesh->GetNumSections()!=TheklaCrypt::Count||Lamps.IsEmpty())return false;
    for(const auto& Site:Lamps)if(!Site.Light.IsValid()||!Site.Light->IsRegistered())return false;
    return true;
}

void FCryptHall::Release()
{
    for(const auto& Site:Lamps)if(auto* Light=Site.Light.Get())Light->DestroyComponent();
    Lamps.Reset();
    if(auto* Mesh=Hall.Get())Mesh->DestroyComponent();
    Hall.Reset();
    LastPhase=INDEX_NONE;
    ChangedAt=0.f;
}

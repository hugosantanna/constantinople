#pragma once
#include "CoreMinimal.h"

// Shared tools for the yard. All coordinates are local centimetres. These
// objects live only while building an item. The scene owns the resulting
// mesh component. No imported or uncooked mesh data is used.
class UProceduralMeshComponent;

namespace YardForge
{
    constexpr uint32 Iron=0x474950,Steel=0xabb4be,Bright=0xe5e9ed,Brass=0xc89750,
        Gilt=0xf8d68c,Bronze=0x88532c,Dark=0x38241e,Russet=0x834124,Wood=0xb37a47,
        Flax=0xdec393,Wine=0x85362b,Blue=0x365872,Ebony=0x292531;
    constexpr double Tau=UE_DOUBLE_PI*2.;
    enum class EFinish : uint8 {Metal,Timber,Leather,Cloth,Enamel,Ember,Ice,Spring,Count};
    struct FPoint
    {
        FVector At;
        uint32 Dye;
        double Shade=1.;
    };
    struct FRow
    {
        double Height,Radius,Depth;
        uint32 Dye;
        FRow(double Z,double R,uint32 C,double D=0.):Height(Z),Radius(R),Depth(D>0.?D:R),Dye(C){}
    };
    struct FSection
    {
        TArray<FVector> Points,Normals;
        TArray<FLinearColor> Colours;
        TArray<int32> Faces;
        TArray<FVector2D> UV;
    };
    struct FBench
    {
        FSection Sections[int32(EFinish::Count)];
        // Sample an open strip or closed stack. Duplicate the UV seam,
        // preserving smooth normals across it. Acute enamel and metal
        // edges get a separate strip rather than averaged board normals.
        template<class TSample>
        void Grid(EFinish Finish,int32 Rows,int32 Columns,bool Closed,TSample Sample)
        {
            auto& Part=Sections[int32(Finish)];
            const int32 Start=Part.Points.Num();
            const int32 Step=Columns+(Closed?1:0);
            for(int32 I=0;I<Rows;++I)for(int32 J=0;J<Step;++J)
            {
                const auto P=Sample(I,J%Columns);
                Part.Points.Add(P.At);
                const auto C=FLinearColor::FromSRGBColor(FColor(
                    uint8(P.Dye>>16),uint8(P.Dye>>8),uint8(P.Dye),255));
                auto Colour=C*float(P.Shade);
                Colour.A=1.f;
                Part.Colours.Add(Colour);
                Part.UV.Emplace(double(J)/(Step-1),double(I)/(Rows-1));
            }
            for(int32 I=0;I<Rows;++I)for(int32 J=0;J<Step;++J)
            {
                const int32 A=Start+I*Step+J;
                const int32 B=A+Step;
                const int32 Left=J==0?(Closed?A+Columns-1:A):A-1;
                const int32 Right=J==Step-1?(Closed?A-Columns+1:A):A+1;
                const FVector Across=Part.Points[Right]-Part.Points[Left];
                const FVector Along=Part.Points[I+1==Rows?A:B]-Part.Points[I>0?A-Step:A];
                Part.Normals.Add(FVector::CrossProduct(Across,Along).GetSafeNormal(1.e-12,FVector::UpVector));
                if(I+1<Rows&&J+1<Step)Part.Faces.Append({A,B,A+1,B,B+1,A+1});
            }
        }

        void Turn(const TArray<FRow>& Rings,EFinish Finish=EFinish::Metal,int32 Count=24,double Phase=0.);
        void Band(double Z,double R,double H,uint32 C=Brass,EFinish Finish=EFinish::Metal,int32 Count=24);
        void Stud(FVector At,FVector Size,uint32 C=Gilt,EFinish Finish=EFinish::Metal,int32 Count=9);
        void Pin(FVector At,double Radius,uint32 C=Gilt,EFinish Finish=EFinish::Metal,int32 Count=8)
        {
            Stud(At,FVector(Radius),C,Finish,Count);
        }
        void Rod(const TArray<FVector>& Path,double Radius,uint32 C,EFinish Finish=EFinish::Metal,int32 Count=8,
                 const TArray<double>& Radii={});
        void Wrap(double Start,double End,double Width,uint32 Base,uint32 Trim,int32 Turns);
        void Apply(UProceduralMeshComponent& Mesh,bool UpdateSpring=false);
    };

    // Geometry-only pass. Material instances and scene components stay on
    // the game thread, so the same mesh can supply small inventory views.
    void Shape(FBench& B,FName Id);
    void Shield(FBench& Work,FName Id);
    void Spring(FBench& Work,FName Id,double Draw);
    void LauncherStock(FBench& Work,FName Id);
    void Projectile(FBench& Work,FName Id);
    void Quiver(FBench& Work,bool Bolts,bool Slung=false);
    void TravelStock(FBench& Work,FName Weapon);
    void Armour(FBench& Work,FName Id);
}

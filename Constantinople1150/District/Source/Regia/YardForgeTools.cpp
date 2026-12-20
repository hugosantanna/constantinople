#include "YardForgeTools.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

namespace YardForge
{
void FBench::Turn(const TArray<FRow>& Rings,EFinish Finish,int32 Count,double Phase)
{
    Grid(Finish,Rings.Num(),Count,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& R=Rings[I];
        const double A=Phase+Tau*J/Count;
        const double Grain=Finish==EFinish::Timber?.88+.12*FMath::Cos(7.*A+.14*I):.98+.022*FMath::Cos(7.*A+.3);
        return {{-R.Radius*FMath::Sin(A),R.Depth*FMath::Cos(A),R.Height},R.Dye,Grain};
    });
}

void FBench::Band(double Z,double R,double H,uint32 C,EFinish Finish,int32 Count)
{
    const double D=FMath::Min(.16,H*.23),A=Z-H*.5,B=Z+H*.5;
    Turn({{A,R*.81,C},{A,R-.08,C},{A+D,R,C},{B-D,R,C},{B,R-.08,C},{B,R*.81,C}},Finish,Count);
}

void FBench::Stud(FVector At,FVector Size,uint32 C,EFinish Finish,int32 Count)
{
    Grid(Finish,6,Count,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/Count,T=(I*.2-.5)*(UE_DOUBLE_PI-.015);
        return {At+Size*FVector(-FMath::Sin(A)*FMath::Cos(T),FMath::Cos(A)*FMath::Cos(T),FMath::Sin(T)),C};
    });
}

void FBench::Rod(const TArray<FVector>& Path,double Radius,uint32 C,EFinish Finish,int32 Count,const TArray<double>& Radii)
{
    if(Path.Num()<2)return;
    // Transport the previous cross section to avoid a twist as the tangent
    // crosses the vertical, especially at the returning tips of a bow.
    FVector Axis=FVector::ForwardVector,Other=FVector::RightVector;
    Grid(Finish,Path.Num(),Count,true,[&](int32 I,int32 J)->FPoint
    {
        if(J==0)
        {
            const FVector D=(Path[FMath::Min(I+1,Path.Num()-1)]-Path[FMath::Max(I-1,0)]).GetSafeNormal(1.e-12,FVector::UpVector);
            Axis=FVector::VectorPlaneProject(Axis,D);
            if(Axis.SizeSquared()<1.e-7)
                Axis=FVector::CrossProduct(FMath::Abs(D.Z)<.9?FVector::UpVector:FVector::RightVector,D);
            Axis.Normalize();
            Other=FVector::CrossProduct(D,Axis);
        }
        const double A=J*Tau/Count,R=Radii.IsValidIndex(I)?Radii[I]:Radius;
        return {Path[I]+(Other*FMath::Cos(A)-Axis*FMath::Sin(A))*R,C};
    });
}

void FBench::Wrap(double Start,double End,double Width,uint32 Base,uint32 Trim,int32 Turns)
{
    Turn({{Start,Width*.93,Base},{Start+.4,Width,Base},{End-.4,Width,Base},{End,Width*.93,Base}},
         EFinish::Leather,20);
    TArray<FVector> Twist;
    for(int32 I=0;I<=Turns*16;++I)
    {
        const double A=I*Tau/16.;
        Twist.Emplace(Width*FMath::Cos(A),Width*FMath::Sin(A),Start+.18+(End-Start-.36)*I/(16.*Turns));
    }
    Rod(Twist,.096,Trim,EFinish::Leather,5);
}

static UMaterialInterface* FinishFor(UProceduralMeshComponent& Mesh,EFinish Finish)
{
    // These are the district's own untextured, two-sided vertex materials.
    // They are already used by the monuments and the lamps in the map.
    const bool Light=Finish==EFinish::Ember||Finish==EFinish::Ice;
    UMaterialInterface* Parent=LoadObject<UMaterialInterface>(nullptr,Light?
        TEXT("/Game/Minerals/M_Stone_Glow_Shell.M_Stone_Glow_Shell"):
        TEXT("/Game/Minerals/M_Stone_Shell.M_Stone_Shell"));
    if(!Parent)return nullptr;
    UMaterialInstanceDynamic* Surface=UMaterialInstanceDynamic::Create(Parent,&Mesh);
    const bool Metal=Finish==EFinish::Metal;
    const bool Polish=Light||Finish==EFinish::Enamel;
    const bool Soft=Finish==EFinish::Cloth||Finish==EFinish::Leather;
    Surface->SetVectorParameterValue(TEXT("Pigment"),FLinearColor::White);
    Surface->SetScalarParameterValue(TEXT("Roughness"),Metal?.325f:Polish?.21f:Soft?.73f:.51f);
    Surface->SetScalarParameterValue(TEXT("Metallic"),Metal?.68f:Polish?.119f:.015f);
    if(Light)Surface->SetVectorParameterValue(TEXT("Glow"),Finish==EFinish::Ember?
        FLinearColor(7.1f,.92f,.057f):FLinearColor(.19f,3.3f,6.4f));
    return Surface;
}

void FBench::Apply(UProceduralMeshComponent& Mesh,bool UpdateSpring)
{
    TArray<FProcMeshTangent> Tangents;
    int32 Index=0;
    for(int32 I=0;I<int32(EFinish::Count);++I)
    {
        auto& Section=Sections[I];
        if(Section.Faces.IsEmpty())continue;
        // Generate a stable tangent frame even on surfaces with no texture.
        Tangents.Reset(Section.Points.Num());
        for(const auto& N:Section.Normals)
        {
            FVector Axis,Other;
            N.FindBestAxisVectors(Axis,Other);
            Tangents.Emplace(Axis,false);
        }
        if(UpdateSpring)
        {
            const int32 Last=Mesh.GetNumSections()-1;
            if(Last>=0)Mesh.UpdateMeshSection_LinearColor(Last,Section.Points,Section.Normals,Section.UV,Section.Colours,Tangents,false);
            continue;
        }
        Mesh.CreateMeshSection_LinearColor(Index,Section.Points,Section.Faces,Section.Normals,
                                           Section.UV,Section.Colours,Tangents,false,false);
        if(auto* Mat=FinishFor(Mesh,EFinish(I)))Mesh.SetMaterial(Index,Mat);
        ++Index;
    }
}
}

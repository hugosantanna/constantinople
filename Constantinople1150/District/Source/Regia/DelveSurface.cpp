#include "DelveSurface.h"
#include "DelveView.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace RegiaDelveSurface
{
constexpr int32 Bays=208,Cap=10,Bands=14;
constexpr int32 Rows=Bays+1+2*(Cap-1);
constexpr int32 PerLane=Rows*(Bands+1)+2;

struct FWake
{
    FVector Trail;
    float Force;
};
}

void FDelveSurface::Grid(TArray<int32>& Faces)
{
    using namespace RegiaDelveSurface;
    using namespace DelveWater;
    Faces.Reset(2*6*Rows*Bands);
    Points.Reset(2*PerLane);
    for(int32 I=0;I<2;++I)
    {
        const int32 Begin=Points.Add(FVector(From-Radius,Lane(I),.3));
        // One vertex at each drain tip. Crowding the last few sections
        // towards the poles follows the bronze arcs without sliver faces.
        for(int32 J=1-Cap;J<Bays+Cap;++J)
        {
            const double T=double(J-FMath::Clamp(J,0,Bays))/Cap;
            const double X=From+(To-From)*FMath::Clamp(J,0,Bays)/Bays+
                Radius*FMath::Sin(T*UE_DOUBLE_PI*.5);
            const double R=Width(X)-.002;
            for(int32 K=0;K<=Bands;++K)
            {
                const int32 D=Points.Add(FVector(X,Lane(I)+R*(2.*K/Bands-1.),.3));
                if(!K)continue;
                if(J==1-Cap)Faces.Append({Begin,D,D-1});
                else
                {
                    const int32 A=D-Bands-2;
                    Faces.Append({A,A+1,D,D,D-1,A});
                }
            }
        }
        const int32 End=Points.Add(FVector(To+Radius,Lane(I),.3));
        for(int32 K=0;K<Bands;++K)Faces.Append({End-K-2,End-K-1,End});
    }
    Normals.Init(FVector::UpVector,Points.Num());
    Colours.Init(FColor(8,31,39),Points.Num());
}

void FDelveSurface::Flow(const FDelveView& V)
{
    using namespace RegiaDelveSurface;
    using namespace DelveWater;
    TArray<FWake,TInlineAllocator<10>> Wakes;
    auto Step=[&](const FYardFighter& F)
    {
        const FVector At=F.Feet-V.Centre;
        if(F.HP<=0.f||F.Speed<=32.f||!Wet(At,At.Y<0.?0:1))return;
        Wakes.Add({At-F.Velocity.GetSafeNormal2D()*12.,FMath::Min(1.f,F.Speed/305.f)});
    };
    if(V.Game)Step(V.Game->Fighters[0]);
    for(const auto& Enemy:V.Enemies)if(Enemy.Body)Step(*Enemy.Body);

    // Low intersecting waves under the brass lip. Depth and reflected
    // light change with the same slopes, even when the camera is still.
    const float T=V.Clock;
    for(int32 J=0;J<Points.Num();++J)
    {
        const int32 I=J/PerLane;
        auto& P=Points[J];
        const float X=float(P.X),Y=float(P.Y-Lane(I));
        float A,Ax,B,Bx,C,Cx;
        FMath::SinCos(&A,&Ax,.091f*X+.034f*Y+2.28f*T+I*1.77f);
        FMath::SinCos(&B,&Bx,.183f*X-.169f*Y-3.19f*T+1.61f*A);
        FMath::SinCos(&C,&Cx,.27f*X+.14f*Y+4.04f*T+.87f*B);
        const float Edge=float(FVector::Dist2D(P,Axis(P,I))/Radius);
        const float Fade=1.f-.75f*FMath::Square(Edge);
        float Crest=.54f*A+.3f*B+.16f*C;
        float Shine=.47f*Ax+.31f*Bx+.22f*Cx;
        for(const auto& W:Wakes)
        {
            if(FMath::Abs(W.Trail.X-P.X)>68.)continue;
            const float D=float(FVector::Dist2D(P,W.Trail));
            if(D>=68.f)continue;
            const float Wake=W.Force*(1.f-D/68.f)*FMath::Sin(.24f*D-13.7f*T);
            Crest+=Wake;
            Shine+=Wake;
        }
        P.Z=.29+.105*Fade*FMath::Clamp(Crest,-1.f,1.f);
        Normals[J]=FVector(-.087f*Shine,(Bx-Cx-Ax)*.025f,1.).GetSafeNormal();
        const float Slope=FMath::Square(FMath::Max(0.f,Shine));
        const float Catch=FMath::Square(Slope)*Fade;
        const float Light=.43f+.52f*Fade+.21f*Crest+.13f*Shine;
        const float Gold=.5f*Y*(I==0?1.f:-1.f)+X+19.f*A+8.f*B;
        // The warmer reflection is local to the two banks under the oil lamps.
        const float Warm=FMath::Max(0.f,1.f-FMath::Min(FMath::Abs(Gold-196.f),
            FMath::Abs(Gold+529.f))/108.f);
        FLinearColor Ink=FLinearColor(.019f,.083f,.087f)*Light+
            FLinearColor(.21f,.44f,.53f)*Catch+FLinearColor(.77f,.32f,.055f)*Warm*(Slope+.08f);
        for(const auto& Beam:V.Currents)if(Beam.Reaches(P,I,T))
        {
            const float Age=T-Beam.Start;
            const float Behind=float(Speed*Age-FMath::Abs(P.X-Beam.Entry[I].X));
            const float Glow=FMath::Clamp(1.f-Behind/192.f,0.f,1.f);
            const float Energy=FMath::Min(1.f,(Lifetime-Age)*3.f);
            Ink+=FLinearColor(.26f,.15f,.82f)*Energy*(.48f+.32f*Crest+.25f*Shine+Glow);
        }
        Colours[J]=Ink.ToFColor(false);
    }
}

void FDelveSurface::Create(UProceduralMeshComponent& Mesh,int32 Section,UMaterialInterface* Glass)
{
    if(!Glass)return;
    TArray<int32> Faces;
    Grid(Faces);
    Mesh.CreateMeshSection(Section,Points,Faces,Normals,{},Colours,{},false);
    auto* Mat=UMaterialInstanceDynamic::Create(Glass,&Mesh);
    Mat->SetVectorParameterValue(TEXT("Pigment"),FLinearColor::White);
    Mat->SetScalarParameterValue(TEXT("Roughness"),.134f);
    Mat->SetScalarParameterValue(TEXT("Metallic"),.12f);
    Mat->SetScalarParameterValue(TEXT("Clarity"),.734f);
    Mesh.SetMaterial(Section,Mat);
}

void FDelveSurface::Draw(UProceduralMeshComponent& Mesh,int32 Section,const FDelveView& V)
{
    if(Points.IsEmpty()||V.Clock==Previous)return;
    Previous=V.Clock;
    Flow(V);
    Mesh.UpdateMeshSection(Section,Points,Normals,{},Colours,{});
}

bool FDelveSurface::Verify(FString& Report)
{
    using namespace RegiaDelveSurface;
    using namespace DelveWater;
    TArray<int32> Faces;
    FDelveSurface Skin;
    Skin.Grid(Faces);
    FDelveView V;
    V.Clock=.07f;
    Skin.Flow(V);
    bool OK=Skin.Points.Num()==2*PerLane&&Faces.Num()==12*Rows*Bands;
    for(int32 J=0;J<Faces.Num()&&OK;J+=3)
    {
        const auto A=Faces[J],B=Faces[J+1],C=Faces[J+2];
        OK=Skin.Points.IsValidIndex(A)&&Skin.Points.IsValidIndex(B)&&Skin.Points.IsValidIndex(C)&&
            ((Skin.Points[B]-Skin.Points[A])^(Skin.Points[C]-Skin.Points[A])).Z<0.;
    }
    auto Plain=Skin.Colours;
    const auto Before=Skin.Points;
    auto& Beam=V.Currents.AddDefaulted_GetRef();
    Beam.Live[0]=true;
    Beam.Entry[0]=FVector(57,Lane(0),0);
    Skin.Flow(V);
    int32 Bright=0;
    for(int32 J=0;J<Skin.Points.Num();++J)
    {
        const auto& P=Skin.Points[J];
        const bool Active=Plain[J]!=Skin.Colours[J];
        OK&=Wet(P,J/PerLane)&&P.Z>.11&&P.Z<.54&&Skin.Normals[J].IsNormalized();
        OK&=Active==Beam.Reaches(P,J/PerLane,V.Clock);
        Bright+=Active;
    }
    V.Clock=Lifetime;
    Skin.Flow(V);
    OK&=Bright>0&&Bright<PerLane/2&&Skin.Points!=Before;
    const auto After=Skin.Colours;
    V.Currents.Reset();
    Skin.Flow(V);
    OK&=After==Skin.Colours;
    Report.Appendf(TEXT("%s vault surface %d vertices, %d faces, %d charged\n"),
        OK?TEXT("PASS"):TEXT("FAILED"),Skin.Points.Num(),Faces.Num()/3,Bright);
    return OK;
}

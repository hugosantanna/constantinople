#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace TheklaStone
{
    inline const FVector X=FVector::ForwardVector,Y=FVector::RightVector,Z=FVector::UpVector;
    inline constexpr double HalfTurn=UE_DOUBLE_PI,Turn=2.*HalfTurn;

    // Existing Regia finishes. UV0 is metric and UV1 carries the district's
    // original ArchangelMichael.png and Gabriel.png paintings on the screen.
    enum EFinish
    {
        Wash,Brick,Arch,Chalk,White,Red,Green,Clay,Blue,Gold,Brass,Gilt,Iron,
        Beam,Door,Dark,Flame,Window,Michael,Gabriel,Cloth,FinishCount
    };
    struct FSwatch { const TCHAR* Name; double U,V; };
    inline constexpr FSwatch Swatches[]={
        {TEXT("Flaking"),578.2,578.2},{TEXT("OldBrick"),452,452},{TEXT("ArchBrick"),62,62},
        {TEXT("Limestone"),153,153},{TEXT("Proconnesian"),273,273},{TEXT("RedMarble"),273,273},
        {TEXT("Verde"),273,273},{TEXT("RoofClay"),63,72},{TEXT("BlueSmalt"),87.4,87.4},
        {TEXT("GoldVault"),87.4,87.4},{TEXT("Bronze"),73,73},{TEXT("Gilt"),70,70},
        {TEXT("Iron"),45,45},{TEXT("Cedar"),48,181},{TEXT("OldDoor"),180,230},
        {TEXT("Dark"),100,100},{TEXT("Flame"),100,100},{TEXT("CloudGlass"),100,100},
        {TEXT("Panel_Michael"),87.4,87.4},{TEXT("Panel_Gabriel"),87.4,87.4},{TEXT("Flax"),42,42}
    };
    static_assert(UE_ARRAY_COUNT(Swatches)==FinishCount);

    struct FStonework
    {
        FProcMeshSection Parts[FinishCount];
        FRandomStream Grain{115027};

        // Normal hints make opposite jambs and mirrored bays share a pattern.
        // Unreal's front-face order is the reverse of the geometric cross.
        void Face(EFinish M,FVector A,FVector B,FVector C,FVector D,FVector Out,double Shade=1.)
        {
            FVector N=(B-A)^(C-A);
            if(!N.Normalize())return;
            const bool Flip=(N|Out)<0.;
            if(Flip)N=-N;
            const FVector U=(FMath::Abs(N.Z)>.88?Y^N:N^Z).GetSafeNormal();
            const FVector V=N^U;
            const uint8 Level=uint8(FMath::Clamp(FMath::RoundToInt(255.*Shade),0,255));
            auto& S=Parts[M];
            const uint32 I=S.ProcVertexBuffer.Num();
            const bool Triangle=D.Equals(C,.0001);
            auto Corner=[&](FVector P,double Sx,double Sy)
            {
                FProcMeshVertex& W=S.ProcVertexBuffer.AddDefaulted_GetRef();
                W.Position=P;
                W.Normal=N;
                W.Tangent=FProcMeshTangent(U,false);
                W.UV0=FVector2D((P|U)/Swatches[M].U,(P|V)/Swatches[M].V);
                W.UV1=M==Michael||M==Gabriel?FVector2D(Sx,Sy):W.UV0;
                W.Color=FColor(Level,Level,Level,255);
                S.SectionLocalBox+=P;
            };
            Corner(A,0,1);Corner(B,1,1);Corner(C,1,0);
            if(!Triangle)Corner(D,0,0);
            if(Flip)
            {
                S.ProcIndexBuffer.Append({I,I+1,I+2});
                if(!Triangle)S.ProcIndexBuffer.Append({I,I+2,I+3});
            }
            else
            {
                S.ProcIndexBuffer.Append({I,I+2,I+1});
                if(!Triangle)S.ProcIndexBuffer.Append({I,I+3,I+2});
            }
        }

        void Slab(EFinish M,FVector A,FVector B,FVector C,FVector D,FVector Depth,double Shade=1.)
        {
            Face(M,A,B,C,D,-Depth,Shade);
            Face(M,A+Depth,B+Depth,C+Depth,D+Depth,Depth,Shade);
            const FVector P[]={A,B,C,D,A};
            const FVector Middle=(A+B+C+D)*.25;
            for(int32 I=0;I<4;++I)
                Face(M,P[I],P[I+1],P[I+1]+Depth,P[I]+Depth,(P[I]+P[I+1])*.5-Middle,.87*Shade);
        }

        void Box(EFinish M,FVector At,double Width,double Depth,double Height,double Shade=1.)
        {
            const FVector A=At-FVector(Width,Depth,Height)*.5;
            Slab(M,A,A+X*Width,A+X*Width+Y*Depth,A+Y*Depth,Z*Height,Shade);
        }

        void Rail(EFinish M,FVector A,FVector B,double Width,double Height,double Shade=1.)
        {
            const FVector Along=(B-A).GetSafeNormal();
            const FVector U=(Along^(FMath::Abs(Along.Z)>.99?X:Z)).GetSafeNormal();
            const FVector V=(U^Along)*Height;
            const FVector L=(U*Width+V)*.5,R=L-U*Width;
            Slab(M,A-L,B-L,B-R,A-R,V,Shade);
        }

        void Drum(EFinish M,FVector A,FVector B,double R,double Top,int32 Sides=12,double Shade=1.)
        {
            const FVector Axis=(B-A).GetSafeNormal();
            FVector U,V;
            Axis.FindBestAxisVectors(U,V);
            FVector Last=U;
            for(int32 I=1;I<=Sides;++I)
            {
                const double Angle=Turn*I/Sides;
                const FVector Next=U*FMath::Cos(Angle)+V*FMath::Sin(Angle);
                const FVector L=A+Last*R,P=A+Next*R,Q=B+Next*Top,T=B+Last*Top;
                Face(M,L,P,Q,T,Last+Next,Shade);
                Face(M,A,L,P,P,-Axis,Shade);
                Face(M,B,T,Q,Q,Axis,Shade);
                Last=Next;
            }
        }

        void Ring(EFinish M,FVector At,FVector U,FVector V,double R,double Width,
                  double Depth,int32 Count,double Span=Turn,bool Jointed=false)
        {
            const FVector D=(U^V)*Depth;
            const FVector Origin=At-D*.5;
            auto Ray=[&](double I)
            {
                const double Angle=Span*I/Count;
                return U*FMath::Cos(Angle)+V*FMath::Sin(Angle);
            };
            const double Joint=Jointed?.021:0.;
            for(int32 I=0;I<Count;++I)
            {
                const FVector P=Ray(I+Joint),Q=Ray(I+1-Joint);
                const double Edge=R+Width+(Jointed?Grain.FRandRange(-.65f,.75f):0.);
                const double Shade=Jointed?Grain.FRandRange(.65f,1.f):1.;
                Slab(M,Origin+P*R,Origin+Q*R,Origin+Q*Edge,Origin+P*Edge,D,Shade);
            }
        }

        void Cross(FVector At,FVector U,FVector V,FVector Out,double R,EFinish M=Gold)
        {
            // Slightly splayed ends, ruby cabochons and a central boss.
            for(const FVector& A:{U,V,-U,-V})
            {
                const FVector B=(A^Out)*R;
                const FVector Root=At+A*(R*.115),Tip=At+A*R;
                Slab(M,Root-B*.113,Root+B*.113,Tip+B*.233,Tip-B*.233,Out*(R*.039));
                const FVector Pin=At+A*(R*.853)+Out*(R*.04);
                Drum(Red,Pin,Pin+Out*(R*.023),R*.078,R*.058,8);
            }
            Drum(Gilt,At,At+Out*(R*.081),R*.213,R*.175,12);
            Drum(Red,At+Out*(R*.082),At+Out*(R*.11),R*.127,R*.095,12);
        }

        static UProceduralMeshComponent* Prepare(AActor& Owner,const FVector& At)
        {
            auto* Mesh=NewObject<UProceduralMeshComponent>(&Owner,NAME_None,RF_Transient);
            Mesh->SetMobility(EComponentMobility::Movable);
            Mesh->SetGenerateOverlapEvents(false);
            Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Mesh->SetCanEverAffectNavigation(false);
            Mesh->SetAffectDynamicIndirectLighting(false);
            Mesh->SetWorldLocation(At);
            return Mesh;
        }

        UMaterialInstanceDynamic* Glass=nullptr;
        bool Install(UProceduralMeshComponent& Mesh)
        {
            int32 Section=0;
            for(int32 I=0;I<FinishCount;++I)
            {
                if(Parts[I].ProcIndexBuffer.IsEmpty())continue;
                const TCHAR* Name=Swatches[I].Name;
                const FString Path=FString::Printf(TEXT("/Game/Minerals/MI_%s.MI_%s"),Name,Name);
                UMaterialInterface* Surface=LoadObject<UMaterialInterface>(nullptr,*Path);
                if(!Surface)return false;
                if(I==Window)
                {
                    // The district's sky light is far above this separate room.
                    Glass=UMaterialInstanceDynamic::Create(Surface,&Mesh);
                    Glass->SetVectorParameterValue(TEXT("Glow"),FLinearColor(1.23f,1.84f,2.55f));
                    Surface=Glass;
                }
                Mesh.SetProcMeshSection(Section,Parts[I]);
                Mesh.SetMaterial(Section++,Surface);
                Parts[I].Reset();
            }
            return Section>0;
        }
    };
}

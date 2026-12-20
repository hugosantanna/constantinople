#include "YardEffects.h"
#include "YardHuntFX.h"
#include "Yard.h"
#include "YardForge.h"
#include "YardForgeTools.h"
#include "YardArms.h"
#include "Passers.h"
#include "ProceduralMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace RegiaYardFX
{
    constexpr int32 Amber=0,Blue=1,Gold=2,Green=3,Strike=4;
    constexpr int32 Palettes=5;
    constexpr int32 Count=194;
    constexpr double Circle=2.*UE_DOUBLE_PI;
    const FLinearColor Dye[Palettes]={{1.f,.152f,.011f},{.086f,.549f,1.f},{1.f,.61f,.176f},{.227f,1.f,.544f},{.57f,.77f,1.f}};
    static int32 Ink(FName Id)
    {
        return Id=="spark"||Id=="storm"||Id=="shock"?Strike:
            Id=="frost"||Id=="ward"||Id=="blue"||Id=="froststaff"?Blue:
            Id=="mend"||Id=="heal"||Id=="green"?Green:
            Id=="fire"||Id=="flame"||Id=="red"||Id=="emberblade"?Amber:Gold;
    }
    static UProceduralMeshComponent* Part(APassers& Cast)
    {
        auto* M=NewObject<UProceduralMeshComponent>(&Cast);
        M->SetMobility(EComponentMobility::Movable);
        M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        M->SetCanEverAffectNavigation(false);
        M->SetGenerateOverlapEvents(false);
        M->SetCastShadow(false);
        M->RegisterComponent();
        return M;
    }
    struct FStreaks
    {
        TArray<FVector> Points[Palettes];
        void Dash(int32 InkIndex,FVector A,FVector B,double Width)
        {
            TArray<FVector>& P=Points[InkIndex];
            if(P.Num()>=Count*6||Width<.02)return;
            FVector Axis=(B-A).GetSafeNormal(1.e-9,FVector::UpVector),U,V;
            Axis.FindBestAxisVectors(U,V);
            const FVector C=FMath::Lerp(A,B,.6);
            P.Append({A,B,C+U*Width,C+V*Width,C-U*Width,C-V*Width});
        }
        void Orbit(int32 Tint,FVector C,double R,double Height,double Start,double End,double Width,int32 N)
        {
            auto At=[&](double T){return C+FVector(R*FMath::Cos(T),R*FMath::Sin(T),Height);};
            for(int32 I=0;I<N;++I)
            {
                const double A=FMath::Lerp(Start,End,double(I)/N),B=FMath::Lerp(Start,End,(I+.999)/N);
                Dash(Tint,At(A),At(B),Width);
            }
        }
        void Apply(UProceduralMeshComponent& M,int32 Index,FVector Origin)
        {
            auto& V=Points[Index];
            if(V.IsEmpty()){M.SetVisibility(false);return;}
            M.SetVisibility(true);
            M.SetWorldLocation(Origin);
            for(auto& Vertex:V)Vertex-=Origin;
            V.AddZeroed(Count*6-V.Num());
            const TArray<FVector> Normals;
            const TArray<FVector2D> UV;
            const TArray<FProcMeshTangent> Tangents;
            const TArray<FColor> Colors;
            if(M.GetNumSections()==0)
            {
                TArray<int32> Faces;
                for(int32 J=0;J<Count;J++)for(int32 K=0;K<4;K++)
                {
                    const int32 A=6*J,B=A+2+K,C=A+2+(K+1)%4;
                    Faces.Append({A,B,C,A+1,C,B});
                }
                M.CreateMeshSection(0,V,Faces,Normals,UV,Colors,Tangents,false);
                auto* Source=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Minerals/M_Stone_Glow_Shell.M_Stone_Glow_Shell"));
                if(Source)
                {
                    auto* Mat=UMaterialInstanceDynamic::Create(Source,&M);
                    Mat->SetVectorParameterValue(TEXT("Glow"),Dye[Index]*(Index==Strike?23.f:14.f));
                    Mat->SetVectorParameterValue(TEXT("Pigment"),Dye[Index]);
                    M.SetMaterial(0,Mat);
                }
            }
            else M.UpdateMeshSection(0,V,Normals,UV,Colors,Tangents);
        }
    };
}

void FYardEffects::Update(APassers& Cast,const FYard& G,float Dt,float Fill,float Flash)
{
    using namespace RegiaYardFX;
    if(!G.Arms)return;
    if(Parts.IsEmpty())
    {
        for(int32 I=0;I<Palettes+5;I++)
        {
            auto* M=Part(Cast);
            M->SetVisibility(false);Parts.Add(M);
        }
        for(int32 I=0;I<6;I++)
        {
            auto* L=NewObject<UPointLightComponent>(&Cast);
            L->SetMobility(EComponentMobility::Movable);
            L->SetIntensityUnits(ELightUnits::Candelas);
            L->SetCastShadows(false);
            L->SetAttenuationRadius(226.f);
            L->SetSourceRadius(10.f);
            if(I>=4)
            {
                L->SetLightingChannels(false,true,false);
                L->SetAttenuationRadius(330.f);
                L->SetSourceRadius(68.f);
                L->SetSoftSourceRadius(91.f);
                L->SetSpecularScale(.082f);
                L->SetLightColor(FLinearColor(.69f,.84f,1.f),false);
            }
            L->SetIndirectLightingIntensity(0.f);
            L->SetVolumetricScatteringIntensity(0.f);
            L->SetIntensity(0.f);
            L->SetVisibility(false);
            L->RegisterComponent();
            Lights.Add(L);
        }
    }
    FStreaks FX;
    float Energy[4]={};
    auto Shine=[&](int32 Id,FVector P,int32 Tint,float Power)
    {
        if(Power<=Energy[Id])return;
        if(auto* L=Lights[Id].Get())
        {
            L->SetWorldLocation(P);L->SetIntensity(Power*Flash);L->SetLightColor(Dye[Tint],false);
            L->SetVisibility(true);Energy[Id]=Power;
        }
    };
    const bool Preview=G.Page=="menu";
    // Indirect skylight from the open arcade, restricted to the actors.
    // Avoid amplifying the evening street lamps or the blade's flash.
    for(int32 Side=0;Side<2;Side++)if(auto* L=Lights[4+Side].Get())
    {
        const auto& A=G.Fighters[Side];
        const FVector Front=(G.Eye-A.Feet).GetSafeNormal2D();
        const FVector Left=FVector::CrossProduct(Front,FVector::UpVector);
        L->SetVisibility(!G.ChapterInsert&&(!(Preview||G.Page=="chapter")||!Side));
        const FVector Tilt=Preview?Front*114.+Left*86.:Front*148.+Left*31.;
        L->SetWorldLocation(A.Feet+Tilt+FVector(0,0,159));
        L->SetIntensity((Preview?5.3f:4.75f)*Fill);
    }
    const double T=(Preview||G.Page=="chapter")?G.Sequence:G.Clock;
    if(AtSite!=G.Site)
    {
        AtSite=G.Site;
        if(auto* Ring=Parts[Palettes].Get())
        {
            Ring->ClearAllMeshSections();
            YardForge::FBench Work;
            const double R=G.Radius;
            // Broken limestone training marks, laid on the existing paving.
            for(int32 I=0;I<48;++I)
            {
                TArray<FVector> Edge;
                for(int32 J=0;J<=6;J++)
                {
                    const double A=(I+.05+.9*J/6.)*Circle/48;
                    Edge.Emplace(R*FMath::Cos(A),R*FMath::Sin(A),.46);
                }
                Work.Rod(Edge,.83,I%3?0xb4a48d:0xe8d3a8,YardForge::EFinish::Cloth,5);
            }
            Ring->SetWorldLocation(G.Centre);
            Work.Apply(*Ring);
        }
    }
    Parts[Palettes]->SetVisibility(!Preview&&!G.ChapterCombat);
    for(int32 Side=0;Side<2;Side++)
    {
        const auto& A=G.Fighters[Side];
        const auto& Action=A.Action;
        const auto Weapon=A.Weapon();
        const FVector Tip=G.Arms->Socket(Side,"tip");
        if(G.ChapterInsert||((Preview||G.Page=="chapter")&&Side))continue;
        if(!G.HuntPreview()&&(Weapon=="emberblade"||Weapon=="froststaff"))
        {
            const int32 Tint=Ink(Weapon);
            Shine(Side,Tip,Tint,float(1.85+.45*FMath::Sin(16*T)));
            for(int32 K=0;K<11;K++)
            {
                const double Age=FMath::Frac(T*1.47+K*.0911);
                const FVector P=Tip+FVector(4*FMath::Sin(K*5.+T),4*FMath::Cos(K*4.),Age*22.);
                FX.Dash(Tint,P,P+FVector(0,0,1.1+Age*4),.71*(1.-Age));
            }
        }
        if(Preview)continue;
        if(Action.Kind=="cast"&&!Action.Fired)
        {
            const double U=FMath::Min(1.,double(Action.Elapsed/FMath::Max(.03f,Action.Contact)));
            const FName Origin=A.Creature=="gryphon"?"muzzle":A.Creature=="sentinel"?"shield":"hand";
            const FVector P=G.Arms->Socket(Side,Origin)+A.Facing()*13;
            const int32 Tint=Ink(Action.Spell);
            Shine(Side,P,Tint,float(.6+U*13.4));
            for(int32 K=0;K<22;K++)
            {
                const double Age=FMath::Frac(K*.211+T*1.6);
                const double R=(1.-Age)*(8.+21.*U),Angle=K*2.4+Age*4.;
                const FVector Q=P+FVector(R*FMath::Sin(Angle),R*FMath::Cos(Angle),R*FMath::Sin(Angle*3));
                FX.Dash(Tint,Q,FMath::Lerp(Q,P,.16),.26+.52*Age);
            }
            if(Action.Spell=="storm")
            {
                // Match the fixed 164 cm test in FYard::Strike all the way
                // to release. A shrinking edge invites a false safe step.
                if(A.Creature=="gryphon")FX.Orbit(Strike,Action.Target,164.,3.,0.,Circle,.58+.56*U,38);
                else FX.Orbit(Strike,Action.Target,150-88*U,3.,0.,Circle*U,1.14,38);
            }
        }
        if(A.Effects.FindRef("ward")>0)
        {
            FX.Orbit(Blue,A.Feet,43,5,T,T+Circle,.92,32);
            for(int32 I=0;I<6;I++)
            {
                const double Angle=I*Circle/6.+T*.77;
                FX.Orbit(Blue,A.Feet,43,16.+3*FMath::Sin(Angle),Angle,Angle+.63,.78,6);
            }
        }
        if(A.Effects.FindRef("burn")>0)
        {
            const FVector P=A.Feet+FVector(0,0,94);
            Shine(Side,P,Amber,2.1f);
            for(int32 I=0;I<17;I++)
            {
                const double Age=FMath::Frac(2*T+.117*I);
                const FVector Q=P+FVector(22*FMath::Sin(I*5.),19*FMath::Cos(I*4.),Age*67.-14);
                FX.Dash(Amber,Q,Q+FVector(0,0,6.),1.15*(1.-Age));
            }
        }
        const auto* Shot=G.Shots.FindByPredicate([Side](const FYardShot& S){return S.Owner==Side;});
        for(int32 J=0;J<2;++J)
        {
            auto* M=Parts[Palettes+1+2*Side+J].Get();
            const bool Active=Shot&&Shot->Spell.IsNone()&&(J==int32(Shot->Weapon=="crossbow"));
            if(!M)continue;
            M->SetVisibility(Active);
            if(!Active)continue;
            if(M->GetNumSections()==0)YardForge::Build(*M,J?"bolt":"arrow");
            const FVector D=Shot->Velocity.GetSafeNormal();
            M->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(D).ToQuat(),Shot->Position));
        }
        if(Shot&&!Shot->Spell.IsNone())
        {
            const int32 Tint=Ink(Shot->Spell);
            const FVector D=Shot->Velocity.GetSafeNormal();
            Shine(2+Side,Shot->Position,Tint,15.f);
            FX.Dash(Tint,Shot->Position-D*38.,Shot->Position+D*9.,6.8);
            for(int32 I=0;I<24;I++)
            {
                const double Age=FMath::Frac(T*6.+I*.181);
                const FVector Q=Shot->Position-D*(Age*94.)+
                    FVector(FMath::Sin(I*41.),FMath::Cos(I*19.),FMath::Sin(I*13.))*(5.+Age*13.);
                FX.Dash(Tint,Q,Q-D*12.,1.62*(1.-Age));
            }
        }
    }
    if(Preview||G.Page=="chapter"||G.ChapterInsert)
        for(int32 I=Palettes+1;I<Parts.Num();I++)Parts[I]->SetVisibility(false);
    if(!Preview)for(const auto& E:G.Events)
    {
        const double Age=T-E.Clock;
        if(Age<0.||Age>.48)continue;
        const bool Block=E.Kind=="block"||E.Kind=="parry"||E.Kind=="break";
        const bool Restore=E.Kind=="heal"||E.Kind=="drink";
        const bool Bolt=E.Spell=="storm"&&(E.Kind=="impact"||E.Kind=="miss"||Block);
        if(!Block&&!Restore&&E.Kind!="impact"&&!Bolt)continue;
        const int32 Tint=Block?Gold:Ink(E.Type);
        const FVector P=E.At;
        const double Spare=1.-Age/.48;
        const bool Plain=E.Spell.IsNone()&&Tint==Gold&&!Block;
        Shine(2+E.Actor,P+FVector(0,0,8),Tint,float((Bolt?29:Block?3.5:Plain?.48:4.)*Spare*Spare));
        if(Bolt&&Age<.235)
        {
            FRandomStream Rng(E.Seed+FMath::FloorToInt(Age*31));
            FVector From=P;
            for(int32 I=1;I<=18;I++)
            {
                const FVector To=P+FVector(Rng.FRandRange(-32,32),Rng.FRandRange(-32,32),I*53.);
                FX.Dash(Strike,From,To,4.8*Spare);From=To;
            }
        }
        if(Restore)
        {
            FX.Orbit(Tint,P,25+Age*53,Age*210.-92.,T,T+Circle,.81,32);
            continue;
        }
        FRandomStream Dice(E.Seed);
        const int32 N=Block?26:E.Spell.IsNone()?9:29;
        for(int32 I=0;I<N;I++)
        {
            const FVector Velocity=FVector(Dice.VRand())*Dice.FRandRange(115.f,352.f)+FVector(0,0,81);
            const FVector Q=P+Velocity*Age-FVector(0,0,490*Age*Age);
            if(Q.Z>G.Centre.Z)FX.Dash(Tint,Q,Q-Velocity*(.041*Spare),Spare*(Block?1.25:.86));
        }
    }
    // Gameplay strokes take priority when several effects overlap.
    if(G.Hunting())YardHuntFX::Draw(G,
        [&](FName Tint,FVector A,FVector B,double Width){FX.Dash(Ink(Tint),A,B,Width);},
        [&](int32 Side,FName Tint,FVector P,float Power){Shine(Side,P,Ink(Tint),Power);});
    for(int32 I=0;I<4;I++)if(Energy[I]<=0&&Lights[I].IsValid())Lights[I]->SetVisibility(false);
    for(int32 I=0;I<Palettes;++I)if(Parts[I].IsValid())FX.Apply(*Parts[I],I,G.Centre);
}

void FYardEffects::Release()
{
    for(auto& M:Parts)if(M.IsValid())M->DestroyComponent();
    for(auto& L:Lights)if(L.IsValid())L->DestroyComponent();
    Parts.Reset();Lights.Reset();
}

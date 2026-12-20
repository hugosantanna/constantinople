#include "QuayBasin.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/Texture2D.h"
#include "RHI.h"
#include "Misc/App.h"

namespace QuayGrid
{
    static uint8 Encode(float X)
    {
        return uint8(FMath::Clamp(FMath::RoundToInt(X),0,255));
    }
}

void FQuayBasin::Open(UMaterialInstanceDynamic* Material,UInstancedStaticMeshComponent* Spray,
                     const TArray<FVector>& Obstacles,FVector2D Origin,FVector2D Axis)
{
    Gate=Origin;
    BasinCos=Axis.X;
    BasinSin=Axis.Y;
    if(!Material||Obstacles.IsEmpty())return;
    SprayMesh=Spray;
    State.SetNumZeroed(W*H);
    Next.SetNumZeroed(W*H);
    Faces.SetNumZeroed(W*H);
    TArray<float> Depth;
    Depth.SetNumZeroed(W*H);
    for(int32 Y=1;Y<H-1;++Y)
        for(int32 X=1;X<W-1;++X)
        {
            const float U=float((X+.5-W*.5)*Step),V=float(StartV+(Y+.5)*Step);
            if(V<=29.57f&&U>=-30.7f&&U<=32.8f)continue;
            // Dispersion-limited effective depth. Do not accelerate the
            // short waves as if they spanned the entire offshore column.
            const float Bed=1.167f+.061f*(V-21.f)+.00088f*FMath::Square(V-31.f);
            Depth[Y*W+X]=.92f*Bed/(Bed+1.346f);
        }
    // Solid cells have zero normal flux. The same timber centres that
    // generated contact foam reflect disturbances here, to cell accuracy.
    for(const FVector& Obstacle:Obstacles)
    {
        const double U=Obstacle.X/Step+W*.5-.5,V=(Obstacle.Y-StartV)/Step-.5;
        const double R=FMath::Max(Obstacle.Z/Step,.82);
        for(int32 Y=FMath::Max(1,FMath::CeilToInt(V-R));Y<=FMath::Min(H-2,FMath::FloorToInt(V+R));++Y)
            for(int32 X=FMath::Max(1,FMath::CeilToInt(U-R));X<=FMath::Min(W-2,FMath::FloorToInt(U+R));++X)
                if(FMath::Square(X-U)+FMath::Square(Y-V)<=R*R)Depth[Y*W+X]=0.f;
    }
    for(int32 Y=1;Y<H-1;++Y)
        for(int32 X=1;X<W-1;++X)
        {
            const int32 I=Y*W+X;
            if(Depth[I]==0.f){++Solids;continue;}
            ++Fluid;
            auto Flux=[&](int32 Other)
            {
                // Symmetric face coupling in the depth-weighted Laplacian.
                return Depth[Other]>0.f?float(.5*9.81*Tick/(Step*Step))*(Depth[Other]+Depth[I]):0.f;
            };
            const int32 Edge=FMath::Min(FMath::Min(X,W-1-X),FMath::Min(Y,H-1-Y));
            const float Absorb=FMath::Square(FMath::Max(0.f,1.f-Edge/19.f));
            Faces[I]={Flux(I-1),Flux(I+1),Flux(I-W),Flux(I+W),.988f-.195f*Absorb};
        }
    if(GUsingNullRHI||!FApp::CanEverRender())return;
    auto* Field=UTexture2D::CreateTransient(W,H,PF_B8G8R8A8);
    if(!Field)return;
    Field->Filter=TF_Bilinear;
    Field->SRGB=false;
    Field->NeverStream=true;
    Field->AddressX=TA_Clamp;
    Field->AddressY=TA_Clamp;
    Field->UpdateResource();
    Material->SetTextureParameterValue(TEXT("QuayField"),Field);
    Material->SetScalarParameterValue(TEXT("QuayEnabled"),1.f);
    Texture=Field;
    Upload();
}

FVector2D FQuayBasin::Sample(const FVector2D& UV) const
{
    if(!Active)return FVector2D::ZeroVector;
    const double X=UV.X/Step+W*.5-.5,Y=(UV.Y-StartV)/Step-.5;
    if(X<1.||Y<1.||X>=W-2||Y>=H-2)return FVector2D::ZeroVector;
    const int32 I=int32(Y)*W+int32(X);
    auto Pair=[this](int32 K){return FVector2D(State[K].Height,State[K].Rate);};
    const double A=X-int32(X),B=Y-int32(Y);
    return FMath::Lerp(FMath::Lerp(Pair(I),Pair(I+1),A),FMath::Lerp(Pair(I+W),Pair(I+W+1),A),B);
}

void FQuayBasin::Disturb(const FVector2D& UV,double Radius,double Drive,double Aeration)
{
    if(!Active||Radius<=0.)return;
    const double U=UV.X/Step+W*.5-.5,V=(UV.Y-StartV)/Step-.5;
    const double R=Radius/Step,R2=R*R;
    for(int32 Y=FMath::Max(1,FMath::CeilToInt(V-R));Y<=FMath::Min(H-2,FMath::FloorToInt(V+R));++Y)
        for(int32 X=FMath::Max(1,FMath::CeilToInt(U-R));X<=FMath::Min(W-2,FMath::FloorToInt(U+R));++X)
        {
            const int32 I=Y*W+X;
            if(Faces[I].Retention<=0.f)continue;
            const float D=float((FMath::Square(X-U)+FMath::Square(Y-V))/R2);
            if(D>=1.f)continue;
            auto& Cell=State[I];
            // The kernel has zero area integral. Transfer fluid from the
            // centre to a rim without continually filling an enclosed pool.
            const float Falloff=FMath::Square(1.f-D);
            Cell.Rate+=float(Drive)*Falloff*(1.f-4.f*D);
            if(Aeration>0.)
                Cell.Foam=FMath::Min(1.f,Cell.Foam+float(Aeration)*Falloff*Dice.FRandRange(.41f,1.22f));
        }
}

void FQuayBasin::Integrate()
{
    ++Steps;
    SinceHit+=Tick;
    for(int32 I=W+1;I<(H-1)*W-1;++I)
    {
        const auto& Face=Faces[I];
        if(Face.Retention==0.f)continue;
        const auto& C=State[I];
        const auto& L=State[I-1];const auto& R=State[I+1];
        const auto& B=State[I-W];const auto& T=State[I+W];
        const float Flux=(L.Height-C.Height)*Face.W1+(R.Height-C.Height)*Face.E1+
                         (B.Height-C.Height)*Face.S1+(T.Height-C.Height)*Face.N1;
        // Small viscosity damps sub-cell ripples. Open edges absorb waves
        // over 19 cells while masonry and piles reflect the incoming front.
        const float Shear=(L.Rate-C.Rate)*Face.W1+(R.Rate-C.Rate)*Face.E1+
                          (B.Rate-C.Rate)*Face.S1+(T.Rate-C.Rate)*Face.N1;
        auto& Output=Next[I];
        Output.Rate=(C.Rate+Flux+.0094f*Shear)*Face.Retention;
        const float Ht=(C.Height+Output.Rate*float(Tick))*FMath::Min(1.f,Face.Retention+.012f);
        Output.Height=FMath::Clamp(Ht,-.24f,.24f);
        if(Output.Height!=Ht)++ClipCount;
        // Air entrained at a breaking front lingers after the crest passes.
        const float Air=FMath::Max(0.f,FMath::Abs(Output.Rate)-.456f)*.052f;
        Output.Foam=FMath::Min(1.f,C.Foam*.958f+.013f*(R.Foam-C.Foam)+Air);
    }
    Swap(State,Next);
    if(SinceHit<2.8&&Steps%6==0)
    {
        const int32 X=FMath::RoundToInt(ImpactCentre.X/Step+W*.5-.5);
        const int32 Y=FMath::RoundToInt((ImpactCentre.Y-StartV)/Step-.5);
        for(int32 J=FMath::Max(1,Y-27);J<=FMath::Min(H-2,Y+27);++J)
            for(int32 K=FMath::Max(1,X-27);K<=FMath::Min(W-2,X+27);++K)
            {
                const auto& P=State[J*W+K];
                const double Z=FMath::Abs(double(P.Height));
                Peak=FMath::Max(Peak,Z);
                if(Z>.0024)PeakTravel=FMath::Max(PeakTravel,FMath::Sqrt(double((K-X)*(K-X)+(J-Y)*(J-Y)))*Step);
                Energetic=FMath::Max(Energetic,double(P.Foam));
            }
    }
}

void FQuayBasin::Upload()
{
    auto* Tex=Texture.Get();
    if(!Tex)return;
    using namespace QuayGrid;
    // The rendering command owns its copy until the GPU upload completes.
    // Encode world-space slopes, height in 2 mm steps and foam coverage.
    auto* Pixels=static_cast<FColor*>(FMemory::Malloc(W*H*sizeof(FColor)));
    for(int32 I=0;I<W*H;++I)
    {
        const auto& F=Faces[I];
        if(F.Retention<=0.f){Pixels[I]=FColor(128,128,128,0);continue;}
        const auto& C=State[I];
        const float DU=((F.W1?State[I-1].Height:C.Height)-(F.E1?State[I+1].Height:C.Height))*2.5f;
        const float DV=((F.S1?State[I-W].Height:C.Height)-(F.N1?State[I+W].Height:C.Height))*2.5f;
        Pixels[I]=FColor(Encode(128.f+float((DU*BasinCos-DV*BasinSin)*181.)),
                         Encode(128.f+float((DU*BasinSin+DV*BasinCos)*181.)),
                         Encode(128.f+C.Height*500.f),Encode(C.Foam*255.f));
    }
    static const FUpdateTextureRegion2D Region(0,0,0,0,W,H);
    Tex->UpdateTextureRegions(0,1,&Region,W*sizeof(FColor),sizeof(FColor),
        reinterpret_cast<uint8*>(Pixels),[](uint8* Buffer,const FUpdateTextureRegion2D*){FMemory::Free(Buffer);});
    ++Rendered;
}

void FQuayBasin::Splash(const FVector2D& UV,const FVector& P,const FVector& Velocity,double Power)
{
    if(!Active)return;
    const double U=UV.X/Step+W*.5,V=(UV.Y-StartV)/Step;
    if(U<1.||V<1.||U>=W-1||V>=H-1)return;
    SinceHit=0.;
    ImpactCentre=UV;
    ++Contacts;
    const FVector Towards=Velocity.GetSafeNormal2D();
    const FVector2D Dir(Towards.X*BasinCos+Towards.Y*BasinSin,
                       -Towards.X*BasinSin+Towards.Y*BasinCos);
    // Depression at entry, displaced lip and an asymmetric plume. The
    // horizontal momentum sets the down-range side of the splash.
    Disturb(UV,.61+.151*Power,-1.236*Power,1.211*Power);
    Disturb(UV+Dir*.317,.371+.135*Power,.578*Power,.829*Power);
    for(int32 I=0;I<9;++I)
    {
        const double A=I*2.39996;
        Disturb(UV+FVector2D(FMath::Cos(A),FMath::Sin(A))*(.293+.093*Power),
                .245,Dice.FRandRange(.007f,.219f)*Power,Dice.FRandRange(.077f,.473f)*Power);
    }
    const int32 Count=FMath::Min(420-Drops.Num(),FMath::RoundToInt(61.+145.*Power));
    for(int32 I=0;I<Count;++I)
    {
        const double A=I*2.39996+Dice.FRandRange(-.29f,.29f);
        const FVector Out(FMath::Cos(A),FMath::Sin(A),0.);
        const bool Crown=I%5<3;
        const double Speed=FMath::Sqrt(Power)*(.843+.216*FMath::Sin(9.*A+.87));
        const double Across=Speed*(Crown?Dice.FRandRange(63.f,141.f):Dice.FRandRange(35.f,226.f));
        const double Up=Speed*(Crown?Dice.FRandRange(104.f,239.f):Dice.FRandRange(195.f,438.f));
        const FVector Point=P+Out*Dice.FRandRange(6.f,18.f);
        const FVector Launch=Out*Across+Towards*FMath::Min(89.,Velocity.Size2D()*.115)+FVector(0.,0.,Up);
        const float Radius=float(Dice.FRandRange(.361f,Crown?2.46f:1.164f)*FMath::Sqrt(Power));
        Drops.Add({Point,Launch,0.f,Radius});
    }
    Thrown+=Count;
}

void FQuayBasin::UpdateDrops(float Dt,FSurfaceQuery HeightAt)
{
    auto* Mesh=SprayMesh.Get();
    if(Drops.IsEmpty()&&(!Mesh||!Mesh->GetInstanceCount()))return;
    Transforms.Reset();
    for(int32 I=Drops.Num()-1;I>=0;--I)
    {
        auto& Drop=Drops[I];
        Drop.Age+=Dt;
        const double T=Drop.Age;
        const FVector At=Drop.Start+Drop.Velocity*T-FVector(0.,0.,490.*T*T);
        const FVector Speed=Drop.Velocity-FVector(0.,0.,980.*T);
        // The crest that launched a droplet may already have passed.
        // Return momentum to the instantaneous moving surface.
        if(Speed.Z<0.&&At.Z<=HeightAt(At))
        {
            const FVector2D Where((At.X*.01-Gate.X)*BasinCos+(At.Y*.01-Gate.Y)*BasinSin,
                                 (At.Y*.01-Gate.Y)*BasinCos-(At.X*.01-Gate.X)*BasinSin);
            Disturb(Where,.311,-.007*Drop.Radius,.014*Drop.Radius);
            Drops.RemoveAtSwap(I,1,EAllowShrinking::No);
            ++Returned;
            continue;
        }
        const double R=Drop.Radius*FMath::Clamp(1.31-.82*T,.36,1.);
        const double Tail=1.+FMath::Min(1.46,Speed.Size()*.0049);
        Transforms.Emplace(FQuat::FindBetweenNormals(FVector::UpVector,Speed.GetSafeNormal()),
                           At,FVector(R,R,R*Tail));
    }
    if(!Mesh||!Mesh->GetStaticMesh()||GUsingNullRHI)return;
    const int32 Total=Transforms.Num();
    if(!Total)
    {
        Mesh->ClearInstances();
        return;
    }
    if(Mesh->GetInstanceCount()<Total)
    {
        const int32 Start=Mesh->GetInstanceCount();
        TArray<FTransform> Extra;
        Extra.Append(Transforms.GetData()+Start,Total-Start);
        Mesh->AddInstances(Extra,false,true,false);
    }
    // Only a few emitters are live at once. Keep retired slots at zero
    // size until the last drop lands to avoid reallocating each frame.
    const FVector Hide=Transforms[0].GetTranslation();
    while(Transforms.Num()<Mesh->GetInstanceCount())
        Transforms.Emplace(FQuat::Identity,Hide,FVector(.001));
    Mesh->BatchUpdateInstancesTransforms(0,Transforms,true,true,true);
}

void FQuayBasin::Reset()
{
    Active=false;
    Bank=0.;
    Drops.Reset();
    if(auto* Mesh=SprayMesh.Get())Mesh->ClearInstances();
    FMemory::Memzero(State.GetData(),State.Num()*sizeof(FCell));
    FMemory::Memzero(Next.GetData(),Next.Num()*sizeof(FCell));
    Upload();
}

void FQuayBasin::Advance(bool Nearby,float Dt,FSurfaceQuery HeightAt)
{
    if(!State.Num())return;
    if(!Nearby)
    {
        if(Active)Reset();
        return;
    }
    Active=true;
    UpdateDrops(Dt,HeightAt);
    Bank+=FMath::Clamp(double(Dt),0.,.1);
    bool Changed=false;
    while(Bank>=Tick)
    {
        Integrate();
        Bank-=Tick;
        Changed=true;
    }
    if(Changed)Upload();
}

bool FQuayBasin::Verified() const
{
    return Active&&Contacts>=2&&Thrown>80&&Thrown==Returned&&Peak>.007&&PeakTravel>1.1&&
           Energetic>.12&&ClipCount==0&&(GUsingNullRHI||(Rendered>10&&Texture.IsValid()&&SprayMesh.IsValid()));
}

FString FQuayBasin::Report() const
{
    return FString::Printf(TEXT("wetCells=%d\nsolidCells=%d\nwaterSteps=%d\nclippedHeights=%d\nfieldUploads=%d\npeakWaveCm=%.2f\ntravelMetres=%.2f\nfoam=%.3f\nspray=%d\nlanded=%d\n"),
        Fluid,Solids,Steps,ClipCount,Rendered,100.*Peak,PeakTravel,Energetic,Thrown,Returned);
}

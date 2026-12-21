#include "EastSeabirds.h"
#include "BoukoleonCourse.h"
#include "DistrictMode.h"
#include "Components/StaticMeshComponent.h"

namespace EastSeabirds
{
    // Cubic B-splines in harbour metres. The first two sweeps cross the
    // existing calls in EastSounds. Two higher paths visit the outer water.
    // Four equal controls in the west pass give one beat of planted feet.
    struct FPoint { double X,Y,Z; };
    constexpr FPoint Channel[]={
        {-24,20,11},{0,17,9.5},{25,21,7.6},{45,35,7.4},{44,55,9.5},
        {20,70,12},{-3,66,11},{-16,49,9},{-38,43,10.6},{-43,29,12.4}
    };
    constexpr FPoint Fishing[]={
        {-52,19,8.4},{-67,20,8.3},{-78,26,7.3},{-79,38,6.3},
        {-72,47,5.4},{-61,52,4.8},{-48,49,5.1},{-36,46,6.3},
        {-27,41,7.3},{-21,32,7.7},{-25,22,7.9},{-36,20,8.4}
    };
    constexpr FPoint Pile[]={
        {-52,19,8.4},{-67,20,8.3},{-80.44,24.5,4.8},{-80.44,37,1.785},
        {-80.44,37,1.785},{-80.44,37,1.785},{-80.44,37,1.785},{-80.44,49.5,5},
        {-63,54,6.3},{-46,49,7},{-31,34,7.6},{-36,20,8.4}
    };
    static_assert(UE_ARRAY_COUNT(Pile)==UE_ARRAY_COUNT(Fishing));
    constexpr FPoint Pilot[]={
        {-25,38,14.8},{-14,20,13.8},{9,19,14.1},{30,34,15.7},
        {49,47,17.9},{69,40,16.2},{74,21,14.9},{56,12,14.1},
        {32,21,14.2},{16,43,15.2},{1,67,17.5},{-24,65,16.2}
    };
    constexpr FPoint Windward[]={
        {-61,18,18.6},{-81,33,19.6},{-76,58,21.3},{-53,78,23.6},
        {-27,86,23.1},{0,84,22.2},{17,66,20.4},{4,47,19.2},
        {-21,45,19.7},{-40,30,18.9}
    };
    struct FPath
    {
        const FPoint* Marks;
        int32 Size;
        double Step,Start,Scale,Dusk;
    };
    constexpr FPath Paths[]={
        {Channel,UE_ARRAY_COUNT(Channel),2.34,1.,1.032,.53},
        {Fishing,UE_ARRAY_COUNT(Fishing),1.57,.84,1.,.61},
        {Pilot,UE_ARRAY_COUNT(Pilot),2.47,2.18,.952,.36},
        {Windward,UE_ARRAY_COUNT(Windward),2.73,9.17,1.057,.46}
    };

    FVector Fly(const FPath& Path,double T,double& Feet)
    {
        const double Pass=T/Path.Step+Path.Start;
        const double U=FMath::Fmod(Pass,double(Path.Size));
        const bool Landing=Path.Marks==Fishing&&FMath::Fmod(Pass,3.*Path.Size)<Path.Size;
        const FPoint* Points=Landing?Pile:Path.Marks;
        const int32 K=int32(U);
        auto Point=[Points,K,&Path](int32 Offset)
        {
            const FPoint& P=Points[(K+Offset+Path.Size)%Path.Size];
            return FVector(P.X,P.Y,P.Z);
        };
        const double A=U-K,B=1.-A;
        const FVector P=(Point(-1)*(B*B*B)+Point(0)*(4.-6.*A*A+3.*A*A*A)+
            Point(1)*(4.-6.*B*B+3.*B*B*B)+Point(2)*(A*A*A))/6.;
        const double Edge=FMath::Abs(U-4.5)-.5;
        Feet=Landing?1.-FMath::SmoothStep(.06,1.24,Edge):0.;
        const double Wind=Landing?FMath::SmoothStep(1.,2.83,Edge):1.;
        const double Phase=Path.Start*3.4;
        return P+FVector(1.79*FMath::Sin(.211*T+Phase),1.47*FMath::Cos(.302*T-Phase),
                          .61*FMath::Sin(.427*T+Phase))*Wind;
    }

    // The wrist lags the shoulder. Tips sweep aft on recovery and the
    // lifting surfaces flatten on the power stroke. Keep the body on its
    // own flight path throughout the beat.
    void Pose(const FPath& Path,double T,double Feet,const FVector& P,
              const FTransform& Harbour,UStaticMeshComponent* const* Parts)
    {
        constexpr double Step=.045;
        double Ignored;
        const FVector Before=Fly(Path,T-Step,Ignored),After=Fly(Path,T+Step,Ignored);
        const FVector V=(After-Before)/(2.*Step);
        const FVector A=(Before+After-P*2.)/(Step*Step);
        const double Speed=V.Size2D();
        const double Turn=(V.X*A.Y-V.Y*A.X)/FMath::Max(.1,Speed);
        FRotator Facing=Speed<.015?FRotator(0.,90.,0.):V.Rotation();
        Facing.Roll=FMath::RadiansToDegrees(FMath::Atan2(Turn,9.81))*(1.-Feet);
        Facing.Pitch=FMath::Clamp(Facing.Pitch,-12.,15.)*(1.-Feet)+13.*Feet*(1.-Feet);
        const FTransform Body=FTransform(Facing,P*100.,FVector(Path.Scale))*Harbour;
        Parts[0]->SetWorldTransform(Body);
        const FTransform Legs(FRotator(93.*Feet,0.,0.),FVector(-2.3,0.,-2.2));
        Parts[5]->SetWorldTransform(Legs*Body);

        const double Phase=Path.Start*3.4;
        const double Cycle=FMath::Fmod(T+Path.Start+.43*FMath::Sin(T*.61+Phase),7.4+Path.Step*.49);
        const double Burst=FMath::SmoothStep(0.,.42,Cycle)*(1.-FMath::SmoothStep(1.24,1.85,Cycle));
        const double Beat=T*(18.9+1.2*Path.Scale)+Phase+.43*FMath::Sin(.78*T);
        const double Flap=FMath::Max(Burst,4.*Feet*(1.-Feet))*(1.-Feet*Feet);
        const double Lift=3.4+1.9*FMath::Sin(T*1.64+Phase)+29.*Feet+
            Flap*(6.+25.*FMath::Sin(Beat));
        const double Tip=-8.6-2.76*FMath::Cos(T*1.37-Phase)+Flap*(
            18.*FMath::Sin(Beat-.88)-14.*FMath::Cos(Beat));
        const double Sweep=2.5+Flap*(9.+9.*FMath::Cos(Beat));
        for(int32 I=0;I<2;++I)
        {
            const double Side=I?1.:-1.;
            const FTransform Arm=FTransform(FRotator(0.,0.,-Side*Lift-.061*Facing.Roll),
                                            FVector(1.,Side*4.3,1.7))*Body;
            const FTransform Hand=FTransform(FRotator(0.,Side*Sweep,-Side*Tip),
                                             FVector(4.6,Side*25.7,3.1))*Arm;
            Parts[1+2*I]->SetWorldTransform(Arm);
            Parts[2+2*I]->SetWorldTransform(Hand);
        }
    }
}

void FEastSeabirds::Bind(FName Tag,UStaticMeshComponent* Component)
{
    static const TMap<FName,FIntPoint> Names=[]()
    {
        TMap<FName,FIntPoint> Result;
        for(int32 I=0;I<Count;++I)
            for(int32 J=0;J<Parts;++J)
                Result.Add(FName(*FString::Printf(TEXT("MarmaraGull%dX%d"),I,J)),FIntPoint(I,J));
        return Result;
    }();
    const auto* Key=Names.Find(Tag);
    if(!Key||!Component||!Component->GetStaticMesh())return;
    Component->SetVisibility(false);
    Component->SetCustomPrimitiveDataFloat(0,1.f);
    auto& Bird=Flock[Key->X];
    if(!Bird.Mesh[Key->Y].IsValid())++Bird.Found;
    Bird.Mesh[Key->Y]=Component;
}

bool FEastSeabirds::Complete() const
{
    for(const auto& Bird:Flock)
    {
        if(Bird.Found!=Parts)return false;
        for(const auto& Mesh:Bird.Mesh)
            if(!Mesh.IsValid())return false;
    }
    return true;
}

void FEastSeabirds::Tick(const ADistrictMode* Mode,const FVector& Eye,double Seconds)
{
    static_assert(Count==UE_ARRAY_COUNT(EastSeabirds::Paths));
    static const FTransform Harbour(FRotator(0.,Boukoleon::Yaw,0.),
        FVector(Boukoleon::OriginX,Boukoleon::OriginY,Boukoleon::Sea)*100.);
    const FVector Local=Harbour.InverseTransformPosition(Eye)*.01;
    const bool Day=Local.SizeSquared()<FMath::Square(249.)&&Local.Z>-.8&&Mode&&
        Mode->IsFirstHill()&&!Mode->bNight&&!Mode->BelowHill();
    for(int32 I=0;I<Count;++I)
    {
        auto& Bird=Flock[I];
        if(Bird.Found!=Parts)continue;
        const auto& Path=EastSeabirds::Paths[I];
        double Feet=0.;
        FVector P=FVector::ZeroVector;
        float Fade=1.f;
        if(Day&&Mode->SkyDusk<Path.Dusk)
        {
            P=EastSeabirds::Fly(Path,Seconds,Feet);
            const double Distance=FVector::DistSquared(P,Local);
            Fade=float(FMath::Max(FMath::SmoothStep(Path.Dusk-.16,Path.Dusk,double(Mode->SkyDusk)),
                FMath::SmoothStep(101.*101.,131.*131.,Distance)));
        }
        if(Fade>=1.f&&!Bird.bVisible)continue;
        UStaticMeshComponent* Bound[Parts];
        bool Show=Fade<1.f;
        for(int32 J=0;J<Parts;++J)
        {
            Bound[J]=Bird.Mesh[J].Get();
            if(!Bound[J])Show=false;
        }
        if(Show)EastSeabirds::Pose(Path,Seconds,Feet,P,Harbour,Bound);
        const bool UpdateFade=Show&&(FMath::Abs(Bird.Fade-Fade)>.012f||(Fade==0.f&&Bird.Fade!=0.f));
        for(auto* Mesh:Bound)
        {
            if(!Mesh)continue;
            if(UpdateFade)Mesh->SetCustomPrimitiveDataFloat(0,Fade);
            if(Show!=Bird.bVisible)Mesh->SetVisibility(Show);
        }
        Bird.bVisible=Show;
        if(UpdateFade)Bird.Fade=Fade;
    }
}

#include "Riding.h"
#include "Passers.h"
#include "Algo/BinarySearch.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/FileHelper.h"
#include "ReferenceSkeleton.h"
#include "Serialization/MemoryReader.h"

namespace RegiaRide
{
static bool Point(FArchive& Ar,FVector& Out)
{
    float P[3]{};
    Ar.Serialize(P,sizeof P);
    for(float X:P)if(Ar.IsError()||!FMath::IsFinite(X)||FMath::Abs(X)>300000.f)return false;
    Out=FVector(P[0],P[1],P[2]);
    return true;
}

bool FRoute::Read(FArchive& Ar)
{
    int32 N=0;
    Ar<<N;
    if(Ar.IsError()||N<2||N>10000)return false;
    Stops.Reset(N);
    Arc.Reset(N);
    double S=0.;
    for(int32 I=0;I<N;++I)
    {
        FVector P;
        if(!Point(Ar,P))return false;
        if(I)
        {
            const double D=FVector::Dist2D(Stops.Last(),P);
            if(D<2.||D>60.||FMath::Abs(P.Z-Stops.Last().Z)>32.)return false;
            S+=D;
        }
        Stops.Add(P);
        Arc.Add(S);
    }
    return true;
}

FVector FRoute::At(double S)const
{
    const int32 J=FMath::Clamp(Algo::UpperBound(Arc,S),1,Arc.Num()-1);
    const double Phase=FMath::Clamp((S-Arc[J-1])/(Arc[J]-Arc[J-1]),0.,1.);
    return FMath::Lerp(Stops[J-1],Stops[J],Phase);
}

double FRoute::Heading(double S)const
{
    return (At(S+53.)-At(S-53.)).Rotation().Yaw;
}

double FRoute::Nearest(FVector P)const
{
    double Best=UE_DOUBLE_BIG_NUMBER,Along=0.;
    for(int32 I=1;I<Stops.Num();++I)
    {
        const FVector Edge=Stops[I]-Stops[I-1];
        const double T=FMath::Clamp(((P-Stops[I-1])|Edge)/Edge.SizeSquared(),0.,1.);
        const double D=FVector::DistSquared(P,Stops[I-1]+Edge*T);
        if(D<Best)
        {
            Best=D;
            Along=FMath::Lerp(Arc[I-1],Arc[I],T);
        }
    }
    return Along;
}

double FRoute::Limit(double S,double TopSpeed)const
{
    // Leave enough braking distance to walk the sharpest bend on the
    // landing stage. The long stretches of the Hippodrome remain open.
    double V=TopSpeed;
    // A cantering horse needs to see the curve earlier than the pack donkey.
    const double Horizon=V>519.?(V*V-134.*134.)/450.+68.:520.;
    for(double Look=0.;Look<Horizon;Look+=68.)
    {
        const double Delta=FMath::Abs(FMath::FindDeltaAngleDegrees(Heading(S+Look-57.),Heading(S+Look+57.)));
        const double Bend=FMath::Clamp(6550./FMath::Max(1.,Delta),134.,TopSpeed);
        V=FMath::Min(V,FMath::Sqrt(Bend*Bend+450.*Look));
    }
    return FMath::Min(V,FMath::Sqrt(440.*FMath::Max(0.,Length()-S)));
}

bool FData::Decode(TArray<uint8>& Bytes,const FReferenceSkeleton& Rider)
{
    if(Bytes.Num()<128)return false;
    FMemoryReader Ar(Bytes);
    int32 Version=0,JointCount=0,Columns=0;
    Ar<<Version<<JointCount<<Columns<<Count<<Seconds<<Offset<<Mount;
    bHorse=Version==115085;
    if(Ar.IsError()||(!bHorse&&Version!=115084)||JointCount!=Rider.GetNum()||Columns<1||Columns>JointCount||
       Count<2||Count>160||!(Seconds>.5f&&Seconds<4.f&&Offset>60.f&&Offset<101.f&&(bHorse?(Mount>0.f&&Mount<200000.f):(Mount>200.f&&Mount<900.f))))return false;
    if(!Point(Ar,Stall))return false;
    Ar<<StallYaw;
    if(!FMath::IsFinite(StallYaw)||!Point(Ar,Door)||!Home.Read(Ar)||(!bHorse&&!Trial.Read(Ar)))return false;
    if(Home.Length()<20000.||(!bHorse&&Trial.Length()<80000.)||FVector::Dist(Home.Stops.Last(),Door)>800.)return false;
    if(bHorse&&(Mount>=Home.Length()||FVector::Dist(Home.At(Mount),Stall)>15.))return false;
    Indices.Reset(Columns);
    for(int32 I=0;I<Columns;++I)
    {
        int32 J=0;
        ANSICHAR Name[32]{};
        Ar<<J;
        Ar.Serialize(Name,sizeof Name);
        if(Ar.IsError()||J<=0||J>=JointCount||Name[31]||Indices.Contains(J)||
           Rider.GetBoneName(J)!=FName(ANSI_TO_TCHAR(Name)))return false;
        Indices.Add(J);
    }
    const int32 Total=2*Columns*Count;
    if(Ar.TotalSize()-Ar.Tell()!=int64(Total)*7*int64(sizeof(float)))return false;
    Keys.Reset(Total);
    for(int32 I=0;I<Total;++I)
    {
        float P[7]{};
        Ar.Serialize(P,sizeof P);
        for(float U:P)if(!FMath::IsFinite(U))return false;
        const FQuat4f Q(P[0],P[1],P[2],P[3]);
        const FVector3f X(P[4],P[5],P[6]);
        if(!Q.IsNormalized()||X.SizeSquared()>360.f*360.f)return false;
        Keys.Emplace(Q,X);
    }
    return !Ar.IsError()&&Ar.AtEnd();
}

void FData::Apply(UPoseableMeshComponent& Mesh,int Side,float Age,float Weight) const
{
    const int32 N=Indices.Num();
    const float Frame=FMath::Clamp(Age,0.f,1.f)*float(Count-1);
    const int32 Step=FMath::Min(Count-2,FMath::FloorToInt(Frame));
    const int32 Row=((Side>0?0:Count)+Step)*N;
    for(int32 I=0;I<N;++I)
    {
        FTransform3f Pose;
        Pose.Blend(Keys[Row+I],Keys[Row+I+N],Frame-Step);
        auto& Target=Mesh.BoneSpaceTransforms[Indices[I]];
        if(Weight==1.f)Target=FTransform(Pose);
        else Target.BlendWith(FTransform(Pose),Weight);
    }
}
}

bool APassers::CastRiding(const FString& File)
{
#if WITH_EDITOR
    RegiaRide::FData Data;
    TArray<uint8> Bytes;
    const auto* Model=Models.FindByPredicate([](const TObjectPtr<USkeletalMesh>& M)
    {
        return M&&M->GetRefSkeleton().FindBoneIndex(TEXT("HeldLoaf"))!=INDEX_NONE;
    });
    if(!Model||!FFileHelper::LoadFileToArray(Bytes,*File)||!Data.Decode(Bytes,(*Model)->GetRefSkeleton()))return false;
    RidingData=MoveTemp(Bytes);
    MarkPackageDirty();
    return true;
#else
    return false;
#endif
}

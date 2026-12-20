#include "DistrictMode.h"
#include "Acoustics.h"
#include "Rows.h"
#include "EngineUtils.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"

namespace GoldenHorn
{
#include "ChainRig.inl"

    // The chain pays out from the portal, over a roller, then turns at
    // the head of the stage. The far end stays seated in its cradle.
    // Sample by distance so the iron does not stretch across the water.
    struct FRun
    {
        FVector Points[Samples+3];
        double Length[Samples+3];

        explicit FRun(double Phase)
        {
            const double Sag=FMath::Lerp(Slack,Taut,Phase*Phase*(3.-2.*Phase));
            for(int32 I=0;I<=Samples;++I)
            {
                const double T=double(I)/Samples;
                const double S=(1.-T)*Width;
                Points[I]=FVector(DX*S,Lead+DY*S,FMath::Lerp(FarHeight,NearHeight,T)-4.*Sag*T*(1.-T));
            }
            Points[Samples+1]=FVector(0.,25.69,2.233);
            Points[Samples+2]=FVector(0.,17.22,2.391);
            Length[0]=0.;
            for(int32 I=1;I<=Samples+2;++I)
                Length[I]=Length[I-1]+FVector::Dist(Points[I-1],Points[I]);
        }

        FVector At(double Distance,int32& Cursor) const
        {
            while(Cursor<Samples+2&&Distance>Length[Cursor])++Cursor;
            const double K=(Distance-Length[Cursor-1])/(Length[Cursor]-Length[Cursor-1]);
            return FMath::Lerp(Points[Cursor-1],Points[Cursor],K);
        }
    };
}

void URegiaAcoustics::Windlass(FName Cue,float Gain,float Pitch)
{
    if(!bActive)return;
    if(auto* Sample=Wave(Cue))
    {
        UGameplayStatics::PlaySound2D(Mode,Sample,Gain,Pitch);
        ++Events;
    }
}

void ADistrictMode::PrepareBarrier()
{
    if(!ChainStage.IsValid()||!ChainDrum.IsValid())return;
    for(TActorIterator<ARegiaRow> It(GetWorld());It;++It)
    {
        if(!It->ActorHasTag(TEXT("ChainPairs")))continue;
        ChainPairs=It->Geometry.Get();
        break;
    }
    if(!ChainPairs.IsValid()||ChainPairs->GetInstanceCount()!=GoldenHorn::Pairs)return;
    ChainPairs->SetMobility(EComponentMobility::Movable);
    ChainDrum->GetRootComponent()->SetMobility(EComponentMobility::Movable);
    DrumRest=ChainDrum->GetActorQuat();
    ChainPose.Reserve(GoldenHorn::Pairs);
    SlackLength=GoldenHorn::FRun(0.).Length[GoldenHorn::Samples];
    bBarrierReady=PoseBarrier();
    UE_LOG(LogTemp,Display,TEXT("REGIA harbour chain ready=%d pairs=%d"),int32(bBarrierReady),ChainPose.Num());
}

bool ADistrictMode::PoseBarrier()
{
    if(!ChainStage.IsValid()||!ChainDrum.IsValid()||!ChainPairs.IsValid())return false;
    const FTransform Frame=ChainStage->GetActorTransform();
    const GoldenHorn::FRun Run(BarrierPhase);
    ChainPose.Reset();
    int32 Cursor=1;
    FVector A=Run.Points[0];
    for(int32 I=0;I<GoldenHorn::Pairs;++I)
    {
        const FVector B=Run.At((I+1)*GoldenHorn::Pitch,Cursor);
        const FVector Tangent=Frame.TransformVectorNoScale(B-A);
        const FQuat Q=FRotationMatrix::MakeFromXZ(Tangent,FVector::UpVector).ToQuat();
        ChainPose.Emplace(Q,Frame.TransformPosition((A+B)*50.));
        A=B;
    }
    ChainCentre=Run.Points[GoldenHorn::Samples/2].Z;
    DrumAngle=(SlackLength-Run.Length[GoldenHorn::Samples])/.358;
    const FQuat Turn(FVector::ForwardVector,DrumAngle);
    ChainDrum->SetActorRotation(DrumRest*Turn,ETeleportType::TeleportPhysics);
    return ChainPairs->BatchUpdateInstancesTransforms(0,ChainPose,true,true,true);
}

void ADistrictMode::PullBarrier(AVisitor* V,APlayerController* PC)
{
    if(!bBarrierReady)return;
    if(GalataIndex!=2&&GalataIndex!=4)GalataView(V,PC,4);
    bBarrierUp=!bBarrierUp;
    ++ChainCalls;
    Acoustics->Windlass(TEXT("Tap_wood"),.47f,.77f);
    Acoustics->Windlass(TEXT("Tap_metal"),.27f,.62f);
}

void ADistrictMode::StepBarrier(float Dt)
{
    if(!bBarrierReady||(bBarrierUp?BarrierPhase>=1.:BarrierPhase<=0.))return;
    const double Prev=DrumAngle,Height=ChainCentre;
    BarrierPhase=FMath::Clamp(BarrierPhase+(bBarrierUp?Dt:-Dt)/GoldenHorn::TravelTime,0.,1.);
    bBarrierReady=PoseBarrier();
    if(GalataIndex<0||!bBarrierReady)return;
    // The audible beats follow actual shaft rotation. The water cue
    // follows the lowest links as they leave or enter the surface.
    const int32 Beat=FMath::FloorToInt(DrumAngle*3.5);
    if(Beat!=FMath::FloorToInt(Prev*3.5))
    {
        Acoustics->Windlass(TEXT("Tap_metal"),Beat%3?.158f:.231f,.45f+.047f*(Beat%5));
        if(Beat%3==0)Acoustics->Windlass(TEXT("Tap_wood"),.288f,.673f+.019f*(Beat%7));
    }
    if((Height<=0.)!=(ChainCentre<=0.))
        Acoustics->Windlass(TEXT("WaterEntry"),bBarrierUp?.24f:.43f,bBarrierUp?1.27f:.93f);
    if(BarrierPhase==1.||BarrierPhase==0.)
    {
        Acoustics->Windlass(TEXT("Tap_wood"),.56f,.68f);
        Acoustics->Windlass(TEXT("Tap_metal"),.34f,.746f);
    }
}

bool ADistrictMode::CheckBarrier(const FString& Label)
{
    if(!bBarrierReady||ChainPose.Num()!=GoldenHorn::Pairs)return false;
    UE_LOG(LogTemp,Display,TEXT("REGIA chain %s called=%d up=%d phase=%.4f centreMetres=%.4f turns=%.4f"),
           *Label,ChainCalls,int32(bBarrierUp),BarrierPhase,ChainCentre,DrumAngle/(2.*UE_DOUBLE_PI));
    double Bottom=100.;
    const FTransform StageTransform=ChainStage->GetActorTransform();
    for(int32 I=0;I<ChainPose.Num();++I)
    {
        FTransform T;
        if(!ChainPairs->GetInstanceTransform(I,T,true)||!T.Equals(ChainPose[I],.08))return false;
        Bottom=FMath::Min(Bottom,StageTransform.InverseTransformPosition(T.GetLocation()).Z*.01);
        if(I>0&&FVector::Dist(T.GetLocation(),ChainPose[I-1].GetLocation())>82.73)return false;
    }
    if(FMath::Abs(Bottom-ChainCentre)>.045)return false;
    const FQuat Expected=DrumRest*FQuat(FVector::ForwardVector,DrumAngle);
    if(!ChainDrum->GetActorQuat().Equals(Expected,.001))return false;
    if(Label==TEXT("Raised")||Label==TEXT("ClosedWide"))
        return BarrierPhase==1.&&Bottom>.78&&DrumAngle>8.;
    if(Label==TEXT("Open")||Label==TEXT("OpenAgain")||Label==TEXT("Release"))
        return BarrierPhase==0.&&Bottom<-6.1&&FMath::Abs(DrumAngle)<.001;
    if(Label==TEXT("Reverse"))return bBarrierUp&&BarrierPhase>.68&&BarrierPhase<.86;
    if(Label==TEXT("Lower"))return !bBarrierUp&&BarrierPhase>.48&&BarrierPhase<.67;
    return bBarrierUp&&BarrierPhase>.4&&BarrierPhase<.56;
}

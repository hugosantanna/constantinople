#include "Passers.h"
#include "DistrictMode.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PoseableMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"

// Keep the original residents, clocks and passing behaviour. Only their
// presentation budget changes when a roof or the flight camera is above
// street level. No population is created when turning the camera.
void APassers::ExtendFlight(const FVector& Eye,const FVector& Aim,float Fov,bool Evening)
{
    struct FChoice { double Score; int32 Index; };
    TArray<FChoice,TInlineAllocator<64>> Candidates;
    constexpr int32 Capacity=32;
    // Horizontal FOV to a padded diagonal cone, with extra room on exit.
    const double Half=FMath::Atan(1.25*FMath::Tan(FMath::DegreesToRadians(.5*FMath::Clamp(double(Fov),10.,145.))));
    const double EnterCos=FMath::Cos(Half+FMath::DegreesToRadians(12.));
    const double StayCos=FMath::Cos(Half+FMath::DegreesToRadians(19.));
    for(int32 I=0;I<Neighbours.Num();++I)
    {
        auto& N=Neighbours[I];
        const bool Retain=N.bExtended;
        N.bExtended=false;
        if((Evening&&N.bDay)||N.Home.bIndoors)continue;
        const FVector Delta=N.Location-Eye;
        const double R2=Delta.SizeSquared();
        if(R2<FMath::Square(N.bVisible?7530.:6930.)||R2>FMath::Square(Retain?13600.:12000.))continue;
        const FVector ToHead=Delta+FVector(0.,0.,105.*N.Scale);
        const double Cosine=ToHead.Dot(Aim)/ToHead.Size();
        if(Cosine<(Retain?StayCos:EnterCos))continue;
        const double Score=FMath::Sqrt(R2)+(1.-Cosine)*3400.-(Retain?700.:0.);
        Candidates.Add(FChoice{Score,I});
    }
    if(Candidates.Num()>Capacity)
        Candidates.Sort([](const FChoice& A,const FChoice& B){
            return A.Score==B.Score?A.Index<B.Index:A.Score<B.Score;
        });
    for(int32 K=0;K<FMath::Min(Candidates.Num(),Capacity);++K)
        Neighbours[Candidates[K].Index].bExtended=true;
}

// The inspection log is opt-in. "Visible" means resident submitted to the
// renderer. Neither range nor recent rendering proves an unoccluded face.
// A sentinel records every observation, even when no figure was drawn.
void APassers::SampleCrowd(ADistrictMode* Mode,APlayerController* PC,const FVector& Walker,float Dt)
{
    if(!Mode||!Mode->bInspect||!PC->PlayerCameraManager||bTraceFailed)return;
    TraceClock+=Dt;
    if(TraceClock<NextTrace&&TraceStop.IsEmpty())return;
    if(TraceClock>=NextTrace)NextTrace+=.5f;
    if(!bTraceStarted&&TraceBuffer.IsEmpty())
        TraceBuffer=TEXT("t,stop,night,flight,eyeX,eyeY,eyeZ,yaw,pitch,hfov,walkerX,walkerY,walkerZ,visit,model,x,y,z,visible,inside,seated,lod,rendered,passing,extension\n");
    const auto& View=PC->PlayerCameraManager->GetCameraCacheView();
    const FVector Eye=View.Location*.01;
    const FRotator Camera=View.Rotation.GetNormalized();
    const FVector P=Walker*.01;
    TraceStop.ReplaceInline(TEXT(","),TEXT("_"));
    const FString Prefix=FString::Printf(TEXT("%.4f,%s,%d,%d,%.4f,%.4f,%.4f,%.3f,%.3f,%.3f,%.4f,%.4f,%.4f,"),
        TraceClock,*TraceStop,int32(Mode->bNight),int32(Mode->AerialCrowd()),
        Eye.X,Eye.Y,Eye.Z,Camera.Yaw,Camera.Pitch,View.FOV,P.X,P.Y,P.Z);
    TraceStop.Reset();
    TraceBuffer+=Prefix;
    TraceBuffer+=TEXT("-1,-1,0,0,0,0,0,0,-1,0,0,0\n");
    for(int32 I=0;I<Neighbours.Num();++I)
    {
        const auto& N=Neighbours[I];
        const auto* Body=N.Body.Get();
        if(!N.bVisible||!Body)continue;
        const auto Q=N.Location*.01;
        TraceBuffer+=Prefix;
        TraceBuffer.Appendf(TEXT("%d,%d,%.4f,%.4f,%.4f,1,%d,%d,%d,%d,%d,%d\n"),
            I,N.Costume,Q.X,Q.Y,Q.Z,int32(N.Home.bIndoors),int32(N.bSeated),N.Level,
            int32(Body->WasRecentlyRendered(.21f)),int32(N.WalkAlpha>.61f),int32(N.bExtended));
    }
    if(TraceBuffer.Len()>256*1024)FlushCrowdTrace(Mode->ReviewDirectory());
}

bool APassers::FlushCrowdTrace(const FString& Directory)
{
    if(!bAudit||TraceBuffer.IsEmpty()||bTraceFailed)return !bTraceFailed;
    const uint32 Flags=bTraceStarted?uint32(FILEWRITE_Append):0u;
    bTraceFailed=Directory.IsEmpty()||!FFileHelper::SaveStringToFile(TraceBuffer,*(Directory/TEXT("crowd.csv")),
        FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),Flags);
    TraceBuffer.Reset();
    bTraceStarted=true;
    return !bTraceFailed;
}

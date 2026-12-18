#include "Passers.h"
#include "Acoustics.h"
#include "DistrictMode.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SceneComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"

FTransform3f FRegiaTrack::At(float Phase,int32 Bones,int32 Index) const
{
    const float Frame=FMath::Frac(Phase)*Keys;
    const int32 I0=FMath::Min(Keys-1,FMath::TruncToInt(Frame));
    const int32 I1=(I0+1)%Keys;
    FTransform3f Value;
    Value.Blend(Frames[I0*Bones+Index],Frames[I1*Bones+Index],Frame-I0);
    return Value;
}

APassers::APassers()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PrePhysics;
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Parish"));
}
int32 APassers::CastResidents(const TArray<USkeletalMesh*>& People,const FString& Motions,const FString& Routes)
{
#if WITH_EDITOR
    Models.Reset();
    for(auto* Member:People)if(Member)Models.Add(Member);
    if(Models.IsEmpty() || !FFileHelper::LoadFileToArray(Animation,*Motions) ||
        !FFileHelper::LoadFileToArray(Visits,*Routes) || !Decode())return 0;
    const int32 Count=Neighbours.Num();
    Rigs.Empty();Neighbours.Empty();
    MarkPackageDirty();
    return Count;
#else
    return 0;
#endif
}
bool APassers::Decode()
{
    Rigs.Empty();
    Neighbours.Empty();
    if(Animation.Num()<8 || Visits.Num()<8)return false;
    FMemoryReader Reader(Animation);
    int32 Token=0,Count=0;
    Reader<<Token<<Count;
    if((Token!=115073&&Token!=115076&&Token!=115077)||Count!=Models.Num())return false;
    Traveller=FNeighbour();
    Traveller.Costume=Seller=Buyer=INDEX_NONE;
    for(int32 I=0;I<Count;++I)
    {
        FRegiaRig& Rig=Rigs.AddDefaulted_GetRef();
        Reader<<Rig.Joints<<Rig.Stride;
        if(Rig.Joints<1 || Rig.Joints>255 || Rig.Stride<=0 || !Models[I] ||
            Models[I]->GetRefSkeleton().GetNum()!=Rig.Joints)return false;
        Rig.Head=Models[I]->GetRefSkeleton().FindBoneIndex(TEXT("head"));
        Rig.Neck=Models[I]->GetRefSkeleton().FindBoneIndex(TEXT("neck_01"));
        const auto& Bones=Models[I]->GetRefSkeleton();
        Rig.Drive=Bones.FindBoneIndex(TEXT("StationRoot"));
        Rig.Ripeness=Bones.FindBoneIndex(TEXT("Ripeness"));
        Rig.Proof=Bones.FindBoneIndex(TEXT("ProofRound"));
        Rig.Crust=Bones.FindBoneIndex(TEXT("OvenBread"));
        Rig.Loaf=Bones.FindBoneIndex(TEXT("SaleBread"));
        Rig.Held=Bones.FindBoneIndex(TEXT("HeldLoaf"));
        Rig.WoolStart=Bones.FindBoneIndex(TEXT("wool_00_00"));
        if(Rig.WoolStart!=INDEX_NONE)
        {
            const TCHAR* Names[]={TEXT("upperarm_l"),TEXT("lowerarm_l"),TEXT("hand_l"),TEXT("middle_02_l"),TEXT("thigh_l"),TEXT("calf_l"),TEXT("foot_l"),
                TEXT("upperarm_r"),TEXT("lowerarm_r"),TEXT("hand_r"),TEXT("middle_02_r"),TEXT("thigh_r"),TEXT("calf_r"),TEXT("foot_r"),
                TEXT("pelvis"),TEXT("spine_03"),TEXT("neck_01")};
            static_assert(UE_ARRAY_COUNT(Names)==RegiaCloth::Anchors);
            if(Rig.Held==INDEX_NONE||Bones.FindBoneIndex(TEXT("wool_12_12"))!=Rig.WoolStart+RegiaCloth::Count-1)return false;
            for(int32 K=0;K<RegiaCloth::Anchors;++K)
            {
                Rig.WoolAnchors[K]=Bones.FindBoneIndex(Names[K]);
                if(Rig.WoolAnchors[K]==INDEX_NONE)return false;
            }
        }
        if(Rig.Held!=INDEX_NONE)Traveller.Costume=I;
        FRegiaTrack* Tracks[]={&Rig.Idle,&Rig.Talk,&Rig.Walk,&Rig.Offer,&Rig.Examine,&Rig.SetDown};
        const int32 Length=Rig.Held!=INDEX_NONE&&Token>=115076?(Token==115077?6:5):3;
        for(int32 K=0;K<Length;++K)
        {
            auto* Track=Tracks[K];
            Reader<<Track->Keys<<Track->Duration;
            if(Reader.IsError() || Track->Keys<2 || Track->Keys>1024 || Track->Duration<=0)return false;
            Track->Frames.Reserve(Rig.Joints*Track->Keys);
            for(int32 J=0;J<Rig.Joints*Track->Keys;++J)
            {
                float P[7];
                Reader.Serialize(P,sizeof P);
                if(Reader.IsError())return false;
                FQuat4f Q(P[0],P[1],P[2],P[3]);
                if(!Q.IsNormalized())return false;
                Track->Frames.Emplace(Q,FVector3f(P[4],P[5],P[6]));
            }
        }
    }
    if(!Reader.AtEnd()||Reader.IsError()||(Token>=115076&&!HasVisitor()))return false;
    FMemoryReader Map(Visits);
    Map<<Token<<Count;
    if((Token!=115074 && Token!=115075) || Count<1 || Count>4096)return false;
    for(int32 I=0;I<Count;++I)
    {
        auto& N=Neighbours.AddDefaulted_GetRef();
        int32 Stops=0,Flags=0;
        Map<<N.Costume<<N.Expression<<Flags<<Stops<<N.Heading<<N.Motion<<N.Rest<<N.Walk<<N.Scale<<N.Pause<<N.Clearance;
        if(!Models.IsValidIndex(N.Costume)||Map.IsError()||Stops<1||Stops>8096||N.Scale<=0||N.Motion<=0)return false;
        N.bDay=(Flags&1)!=0;
        N.Course.Reserve(Stops);
        N.Wait.Reserve(Stops);
        for(int32 S=0;S<Stops;++S)
        {
            float X,Y,Z,Dwell,Margin=N.Clearance;
            Map<<X<<Y<<Z<<Dwell;
            if(Token>=115075)Map<<Margin;
            if(!FMath::IsFinite(Margin)||Margin<0.f||Margin>210.f)return false;
            if(Map.IsError())return false;
            N.Course.Emplace(X,Y,Z);
            N.Wait.Add(Dwell);
            N.Margins.Add(Margin);
        }
        N.Base=N.Location=N.Last=N.Course[0];
        if(N.Expression==2)
        {
            const auto& Bones=Models[N.Costume]->GetRefSkeleton();
            N.WorkStart=N.Rest;
            if(Bones.FindBoneIndex(TEXT("Fold442"))!=INDEX_NONE)N.WorkStation=1;
            if(Bones.FindBoneIndex(TEXT("OvenPeel"))!=INDEX_NONE)N.WorkStation=2;
            if(Bones.FindBoneIndex(TEXT("SaleBread"))!=INDEX_NONE)N.WorkStation=3;
        }
        if(N.WorkStation==3)Seller=I;
        if(Rigs[N.Costume].Drive!=INDEX_NONE&&N.WorkStation==0){Buyer=I;N.WorkStation=4;}
        N.InitialHeading=N.Heading;
        N.Facing=FRotator(0.,N.Heading,0.).Vector();
        N.Next=1%Stops;
        if(Stops>1&&N.Pause<=0.f)N.WalkAlpha=1.f;
    }
    return Map.AtEnd()&&!Map.IsError();
}
void APassers::BeginPlay()
{
    Super::BeginPlay();
    if(!Decode())
    {
        UE_LOG(LogTemp,Error,TEXT("REGIA could not decode resident data"));
        Neighbours.Empty();Rigs.Empty();SetActorTickEnabled(false);
        return;
    }
    bStudy=FParse::Param(FCommandLine::Get(),TEXT("StudyPeople"));
    bAudit=FParse::Param(FCommandLine::Get(),TEXT("CheckCrowd"));
    if(auto* Mode=GetWorld()->GetAuthGameMode<ADistrictMode>())
    {
        Mode->Pedestrians=this;
        AddTickPrerequisiteActor(Mode);
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA visiting residents=%d models=%d tracks=%d"),Neighbours.Num(),Models.Num(),Animation.Num());
}
void APassers::SpawnFigure(FNeighbour& N)
{
    auto* Body=NewObject<UPoseableMeshComponent>(this);
    Body->SetupAttachment(RootComponent);
    Body->SetMobility(EComponentMobility::Movable);
    Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Body->SetGenerateOverlapEvents(false);
    Body->SetCanEverAffectNavigation(false);
    Body->SetCastShadow(true);
    Body->SetBoundsScale(N.WorkStation==2?2.42f:1.23f);
    Body->SetWorldTransform(FTransform(FRotator(0.,N.Heading-90.,0.),N.Location,FVector(N.Scale)));
    Body->SetSkinnedAssetAndUpdate(Models[N.Costume]);
    Body->RegisterComponent();
    // Schedule individual poses from the crowd manager. Keep components
    // registered for rendering but avoid ticking each skeleton separately.
    Body->SetComponentTickEnabled(false);
    N.Body=Body;
    N.NextPose=-1.f;
}
void APassers::Pose(FNeighbour& N,float Distance)
{
    auto* Body=N.Body.Get();
    if(!Body)return;
    const FRegiaRig& Rig=Rigs[N.Costume];
    if(Body->BoneSpaceTransforms.Num()!=Rig.Joints)return;
    const FRegiaTrack& Rest=N.Expression==1?Rig.Talk:Rig.Idle;
    const float Alpha=N.WalkAlpha;
    const FVector3f Food=Rig.Ripeness!=INDEX_NONE?Rest.At(N.Rest,Rig.Joints,Rig.Ripeness).GetTranslation()*.1f:FVector3f::OneVector;
    for(int32 I=0;I<Rig.Joints;++I)
    {
        FTransform3f Local;
        if(Alpha>.999f)Local=Rig.Walk.At(N.Walk,Rig.Joints,I);
        else if(Alpha<.001f)Local=Rest.At(N.Rest,Rig.Joints,I);
        else Local.Blend(Rest.At(N.Rest,Rig.Joints,I),Rig.Walk.At(N.Walk,Rig.Joints,I),Alpha);
        if(I==Rig.Head||I==Rig.Neck)
        {
            const float Weight=I==Rig.Head?.63f:.37f;
            const FQuat4f Yaw(FVector3f::UpVector,FMath::DegreesToRadians(N.LookYaw*Weight));
            const FQuat4f Pitch(FVector3f::ForwardVector,FMath::DegreesToRadians(N.LookPitch*Weight));
            Local.SetRotation(Yaw*Pitch*Local.GetRotation());
        }
        if(I==Rig.Crust||I==Rig.Proof)
            Local.SetScale3D(FVector3f(FMath::Clamp(I==Rig.Crust?Food.X:Food.Y,.0001f,1.f)));
        if(I==Rig.Loaf)
        {
            auto* District=GetWorld()->GetAuthGameMode<ADistrictMode>();
            if(District&&District->Trade.HideStock())Local.SetScale3D(FVector3f(.0001f));
        }
        Body->BoneSpaceTransforms[I]=FTransform(Local);
    }
    Body->RefreshBoneTransforms();
    // Spend the full frame rate only inside the nearest few paces.
    N.NextPose=Time+(Distance<510.f?0.f:Distance<1060.f?.021f:Distance<2080.f?.043f:Distance<3600.f?.067f:.111f);
    if(Distance>870.f&&!Body->WasRecentlyRendered(.33f))N.NextPose=Time+.193f;
}
void APassers::BodySpace(FNeighbour& N,const FVector& Visitor,bool Enable)
{
    // Only query against a person where collision is useful. No overlap
    // notifications, navigation obstacles or contact response with terrain.
    auto* Shell=N.Space.Get();
    if(!Enable)
    {
        if(Shell&&N.bSolid)Shell->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        N.bSolid=false;
        return;
    }
    const float Radius=21.7f*N.Scale;
    const FVector Center=N.Location+FVector(0.,0.,82.*N.Scale);
    const double Gap=FVector::Dist2D(Visitor,N.Location);
    if(!Shell)
    {
        Shell=NewObject<UCapsuleComponent>(this);
        Shell->SetupAttachment(RootComponent);
        Shell->SetMobility(EComponentMobility::Movable);
        Shell->InitCapsuleSize(Radius,80.f*N.Scale);
        Shell->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Shell->SetCollisionObjectType(ECC_Pawn);
        Shell->SetCollisionResponseToAllChannels(ECR_Ignore);
        Shell->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Shell->CanCharacterStepUpOn=ECB_No;
        Shell->SetGenerateOverlapEvents(false);
        Shell->SetCanEverAffectNavigation(false);
        Shell->SetWorldLocation(Center);
        Shell->RegisterComponent();
        N.Space=Shell;
    }
    // A lighting switch or a return to the market may put someone in
    // occupied space. Defer the shell until the two bodies have separated.
    const float Boundary=Radius+31.05f;
    if(Gap<Boundary-1.f&&N.bSolid)
    {
        Shell->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        N.bSolid=false;
    }
    Shell->SetWorldLocation(Center,false,nullptr,ETeleportType::TeleportPhysics);
    if(Gap>Boundary&&!N.bSolid)
    {
        Shell->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        N.bSolid=true;
    }
}

bool APassers::LandingClear(const FVector& Location,bool Evening) const
{
    for(const auto& N:Neighbours)
    {
        if(Evening&&N.bDay)continue;
        if(FMath::Abs(Location.Z-N.Location.Z)<173.&&FVector::DistSquared2D(Location,N.Location)<FMath::Square(74.))return false;
    }
    return true;
}
FVector APassers::Guide(const FVector& Visitor,const FVector& Input) const
{
    if(Input.SizeSquared2D()<.001)return Input;
    const FVector Forward=Input.GetSafeNormal2D();
    const FVector Right(-Forward.Y,Forward.X,0.);
    float Tilt=0.f;
    for(const auto& N:Neighbours)
    {
        if(!N.bSolid)continue;
        const FVector Relative=N.Location-Visitor;
        if(FMath::Abs(Relative.Z)>151.)continue;
        const float Along=Relative.Dot(Forward);
        if(Along<1.f||Along>119.f)continue;
        const float Lateral=Relative.Dot(Right);
        const float Margin=56.f-FMath::Abs(Lateral);
        if(Margin<=0.f)continue;
        const float Steer=FMath::Min(1.51f,Margin/FMath::Max(22.f,Along-39.f))
                            *FMath::Clamp((119.f-Along)/41.f,0.f,1.f);
        if(Steer>FMath::Abs(Tilt))Tilt=Lateral>=0.f?-Steer:Steer;
    }
    return (Forward+Tilt*Right).GetSafeNormal2D()*FMath::Min(Input.Size2D(),1.);
}

FString APassers::MotionReport() const
{
    int32 Count=0;
    float Longest=0.f,Shortest=FLT_MAX;
    for(const auto& N:Neighbours)
    {
        if(N.Course.Num()<2)continue;
        Count++;
        Longest=FMath::Max(Longest,N.MaxStuck);
        Shortest=FMath::Min(Shortest,N.Progress*.01f);
    }
    return FString::Printf(TEXT("ovenTrips=%d\novenTravelM=%.2f\nwindowTrips=%d\nvisitorRig=%d\nhandoffGapCm=%.3f\n"),OvenTrips,OvenTravel*.01f,WindowTrips,HasVisitor()?1:0,HandoffGap)+
        FString::Printf(TEXT("movingActors=%d\nsmallestWalkM=%.2f\nlongestStallSec=%.3f\n"),Count,Shortest,Longest)+
        FString::Printf(TEXT("woolFrames=%d\nwoolMaxCm=%.2f\n"),WoolFrames,WoolExcursion);
}

void APassers::Move(FNeighbour& N,const FVector& Eye,float Dt)
{
    const auto& Rig=Rigs[N.Costume];
    const auto& Idle=N.Expression==1?Rig.Talk:Rig.Idle;
    N.Rest=FMath::Frac(N.Rest+Dt*N.Motion/Idle.Duration);
    const FVector Toward=Eye-N.Location;
    const float Dist=Toward.Size2D();
    const bool Near=Dist<515.f&&FMath::Abs(Toward.Z)<173.;
    // A passing glance rather than a continuous tracking action. Keep
    // conversation partners attending to one another for most of the cycle.
    float Look=0.f,Pitch=0.f;
    if(Near&&N.Expression!=2)
    {
        const float Turn=FMath::FindDeltaAngleDegrees(N.Heading,float(Toward.Rotation().Yaw));
        const float Interest=FMath::Clamp((515.f-Dist)/190.f,0.f,1.f)*FMath::Clamp((101.f-FMath::Abs(Turn))/39.f,0.f,1.f);
        N.LookTime+=Dt;
        if(Interest>.01f&&FMath::Fmod(N.LookTime,8.721f)<(N.Expression?1.04f:2.37f))
        {
            Look=FMath::Clamp(Turn*.82f,-47.f,47.f)*Interest;
            Pitch=FMath::Clamp(float(FMath::RadiansToDegrees(FMath::Atan2(Toward.Z+80.-156.*N.Scale,FMath::Max(48.f,Dist)))),-12.f,17.f)*Interest;
        }
    }
    else N.LookTime=0;
    N.LookYaw=FMath::FInterpTo(N.LookYaw,Look,Dt,5.61f);
    N.LookPitch=FMath::FInterpTo(N.LookPitch,Pitch,Dt,5.27f);
    if(N.Course.Num()<2)return;
    N.Clearance=N.Margins[N.Next];
    if(N.Pause>0.f)N.Stuck=0.f;
    else
    {
        N.Stuck+=Dt;
        N.MaxStuck=FMath::Max(N.MaxStuck,N.Stuck);
        if(bAudit&&N.Stuck>5.f&&N.Stuck-Dt<=5.f)
            UE_LOG(LogTemp,Display,TEXT("REGIA immobile %d at %s t=%.1f"),int32(&N-Neighbours.GetData()),*N.Location.ToString(),Time);
    }
    const FVector To=N.Course[N.Next]-N.Base;
    const float Length=To.Size2D();
    const FVector Dir=To.GetSafeNormal2D();
    const FVector Across(-Dir.Y,Dir.X,0.);
    if(N.Pause>0.f)N.Pause=FMath::Max(0.f,N.Pause-Dt);
    const float Pace=N.Motion*Rig.Stride*N.Scale/Rig.Walk.Duration;
    const float Turn=FMath::FindDeltaAngleDegrees(N.Heading,float(Dir.Rotation().Yaw));
    float Wanted=N.Pause>0.f?0.f:Pace*FMath::Clamp((110.f-FMath::Abs(Turn))/67.f,0.f,1.f);
    float Side=0.f;
    float Priority=-1.f;
    const float Current=N.Offset.Dot(Across);
    if(Near)
    {
        const auto Approach=Eye-N.Base;
        const float Ahead=Dir.Dot(Approach);
        const float Lat=Across.Dot(Approach);
        if(Ahead>-78.f&&Ahead<279.f&&FMath::Abs(Lat)<92.f)
        {
            float Passing=Lat>=0.f?-1.f:1.f;
            if(FMath::Abs(Current)>21.f&&FMath::Abs(Lat)<27.f)Passing=FMath::Sign(Current);
            const float Need=FMath::Clamp(84.f+Passing*Lat,0.f,N.Clearance);
            Side=Passing*Need*FMath::Clamp((285.f-Ahead)/133.f,0.f,1.f);
            if(Ahead>-38.f&&FMath::Abs(Lat-Current)<68.f)Wanted*=FMath::Clamp((Ahead-77.f)/100.f,0.f,1.f);
            Priority=120.f;
        }
    }
    for(const auto& Other:Neighbours)
    {
        if(&N==&Other||FMath::Abs(Other.Location.Z-N.Location.Z)>150.)continue;
        if(Other.bDay&&!Other.bVisible&&N.bVisible)continue;
        const FVector Delta=Other.Location-N.Base;
        if(Delta.SizeSquared2D()>FMath::Square(241.))continue;
        const float Ahead=Delta.Dot(Dir);
        const float Lat=Delta.Dot(Across);
        if(Ahead < -64.f||FMath::Abs(Lat)>145.f)continue;
        const float Gap=FMath::Abs(Lat-Current);
        const bool Moving=Other.Course.Num()>1&&Other.Pause<=0.f;
        const float Alignment=Moving?Dir.Dot(Other.Facing):0.f;
        if(Alignment>.74f&&Other.BlockedTime<.49f)
        {
            if(Ahead>0.f&&Gap<61.f)Wanted=FMath::Min(Wanted,FMath::Max(0.f,Other.Speed+(Ahead-94.f)*1.85f));
            continue;
        }
        const float Forward=FMath::Max(0.f,Ahead);
        const float Importance=97.f-.31f*Forward-.36f*FMath::Abs(Lat);
        if(Importance>Priority)
        {
            float Passing=Lat>=0.f?-1.f:1.f;
            if(Alignment<-.72f&&FMath::Abs(Lat)<15.f)Passing=1.f;
            if(FMath::Abs(Current)>22.f&&FMath::Abs(Lat)<20.f)Passing=FMath::Sign(Current);
            const float Space=FMath::Clamp(72.f+Passing*Lat,0.f,N.Clearance);
            Side=Passing*Space*FMath::Clamp((236.f-Ahead)/129.f,0.f,1.f);
            Priority=Importance;
        }
        if(Gap>=54.f||Ahead<=0.f)continue;
        const bool HasWay=Moving&&Alignment>-.58f&&(&N<&Other);
        if(!HasWay&&N.Halt<3.73f)Wanted*=FMath::Clamp((Ahead-62.f)/80.f,0.f,1.f);
    }
    if(Time<N.Until&&N.Pause<=0.f)
    {
        // Once someone steps aside maintain that choice through the
        // encounter. Do not switch sides as the other walker's base moves.
        Side=FMath::Clamp(float(N.Detour.Dot(Across)),-N.Clearance,N.Clearance);
        Wanted=FMath::Max(Wanted,Pace*.47f);
    }
    if(N.Pause<=0.f&&(Wanted<5.f||N.BlockedTime>.04f)&&FMath::Abs(Turn)<54.f)N.Halt+=Dt;
    else if(Wanted>4.f&&N.Speed>4.f)N.Halt=0.f;
    if(bAudit&&N.Halt>3.f&&N.Halt-Dt<=3.f)
    {
        ++Stalls;
        UE_LOG(LogTemp,Display,TEXT("REGIA crowd wait %d at %s t=%.1f v=%d heading=%.0f turn=%.0f side=%.0f wanted=%.0f"),int32(&N-Neighbours.GetData()),*N.Location.ToString(),Time,int32(N.bVisible),N.Heading,Turn,Current,Side);
        for(const auto& Other:Neighbours)
        {
            if(&Other==&N||FVector::DistSquared(Other.Location,N.Location)>FMath::Square(155.))continue;
            UE_LOG(LogTemp,Display,TEXT("REGIA crowd obstacle %d at %s heading=%.0f speed=%.1f pause=%.1f"),int32(&Other-Neighbours.GetData()),*Other.Location.ToString(),Other.Heading,Other.Speed,Other.Pause);
        }
    }
    N.Speed=FMath::FInterpConstantTo(N.Speed,Wanted,Dt,327.f);
    const float Along=FMath::Min(N.Speed*Dt,Length);
    const FVector Base=N.Base+To*(Along/FMath::Max(.01f,Length));
    const auto Goal=Time<N.Until?N.Detour.GetClampedToMaxSize(N.Clearance):Across*Side;
    const FVector Offset=FMath::VInterpConstantTo(N.Offset,Goal,Dt,80.f);
    const FVector Position=Base+Offset;
    // A fully occupied lane is a reason to wait. The pawn remains in
    // control of its movement and cannot be shoved backwards by a walker.
    bool bBlocked=Near&&FVector::DistSquared2D(Position,Eye)<FMath::Square(FMath::Min(56.f,Dist));
    FVector Obstacle=Eye;
    if(!bBlocked)
    for(const auto& Other:Neighbours)
    {
        if(&N==&Other||(Other.bDay&&!Other.bVisible&&N.bVisible))continue;
        if(FMath::Abs(Position.Z-Other.Location.Z)>139.)continue;
        const double After=FVector::DistSquared2D(Position,Other.Location);
        if(After<FMath::Square(48.)&&After<FVector::DistSquared2D(N.Location,Other.Location))
        {
            Obstacle=Other.Location;
            bBlocked=true;
            break;
        }
    }
    if(bBlocked)
    {
        N.BlockedTime+=Dt;
        N.Speed=0.f;
        auto CanStep=[&](const FVector& Q)
        {
            if(Near&&FVector::DistSquared2D(Q,Eye)<FMath::Square(56.))return false;
            for(const auto& Person:Neighbours)
            {
                if(&N==&Person||(Person.bDay&&!Person.bVisible&&N.bVisible))continue;
                if(FMath::Abs(Person.Location.Z-Q.Z)<140.f&&FVector::DistSquared2D(Person.Location,Q)<FMath::Square(48.))return false;
            }
            return true;
        };
        FVector Shift=N.Base+Offset;
        // Close quarters. Both people have turned off their lines. Find a
        // path tangent to the obstacle within the surveyed clear radius.
        if(N.BlockedTime>.19f&&N.Clearance>11.f&&N.Pause<=0.f&&(Time>=N.Until||!CanStep(Shift)))
        {
            const FVector Away=(N.Location-Obstacle).GetSafeNormal2D();
            const FVector Tangent(-Away.Y,Away.X,0.);
            double Best=-1.e6;
            for(int32 K=0;K<16;++K)
            {
                const double Alpha=(K-7.5)*UE_DOUBLE_PI/16.;
                const FVector Heading=FMath::Cos(Alpha)*Away+FMath::Sin(Alpha)*Tangent;
                const FVector Trial=(N.Offset+Heading*66.).GetClampedToMaxSize(N.Clearance);
                const FVector Path=Trial-N.Offset;
                const float Extent=Path.Size2D();
                if(Extent<6.f)continue;
                const FVector U=Path/Extent;
                if(U.Dot(Away)<-.02)continue;
                const FVector Next=N.Location+U*FMath::Min(Dt*72.f,Extent);
                if(!CanStep(Next)||!CanStep(N.Base+Trial)||!CanStep(N.Location+Path*.5f))continue;
                const double Score=U.Dot(Dir)*14.+U.Dot(Away)*8.+Extent*.2
                    +FMath::Abs(Trial.Dot(Across))*.34+Trial.Dot(Across)*.053;
                if(Score<=Best)continue;
                Best=Score;N.Detour=Trial;N.Until=Time+.79f;Shift=Next;
            }
        }
        const bool StepAside=CanStep(Shift)&&FVector::DistSquared2D(Shift,N.Location)>.017;
        if(StepAside)
        {
            N.Walk=FMath::Frac(N.Walk+float(FVector::Dist2D(Shift,N.Location))/(Rig.Stride*N.Scale));
            N.Offset=Shift-N.Base;
            N.Last=N.Location=Shift;
        }
        N.WalkAlpha=FMath::FInterpConstantTo(N.WalkAlpha,StepAside?.68f:0.f,Dt,5.47f);
        return;
    }
    N.Progress+=Along;
    if(Along>Dt*12.f)N.Stuck=0.f;
    if(Along>.01f||N.Pause>0.f)N.BlockedTime=0.f;
    N.Base=Base;
    N.Offset=Offset;
    N.Facing=Dir;
    N.Location=Position;
    const FVector Step=Position-N.Last;
    const float Travel=Step.Size2D();
    float Aim=Dir.Rotation().Yaw;
    if(Travel>Dt*8.f&&FMath::Abs(Turn)<62.f)
        Aim+=FMath::Clamp(FMath::FindDeltaAngleDegrees(Aim,float(Step.Rotation().Yaw)),-35.f,35.f);
    if(N.Pause<.57f)
        N.Heading+=FMath::Clamp(FMath::FindDeltaAngleDegrees(N.Heading,Aim),-167.f*Dt,167.f*Dt);
    N.Last=N.Location;
    N.Walk=FMath::Frac(N.Walk+FMath::Min(Travel,26.f)/(Rig.Stride*N.Scale));
    const float Walking=(N.Speed>3.f||Travel>Dt*9.f)?1.f:0.f;
    N.WalkAlpha=FMath::FInterpConstantTo(N.WalkAlpha,Walking,Dt,4.24f);
    if(Length<=Along+.05f)
    {
        N.Pause=N.Wait[N.Next];
        if(N.Pause>0.f)N.Speed=0.f;
        N.Next=(N.Next+1)%N.Course.Num();
    }
}
void APassers::Tick(float Dt)
{
    Super::Tick(Dt);
    auto* PC=GetWorld()->GetFirstPlayerController();
    auto* Visitor=PC?Cast<AVisitor>(PC->GetPawn()):nullptr;
    if(!Visitor)return;
    auto* Mode=GetWorld()->GetAuthGameMode<ADistrictMode>();
    const bool Evening=Mode&&Mode->bNight;
    const FVector Walker=Visitor->GetActorLocation();
    const FVector Eye=Mode?Mode->ReviewPosition(Visitor):Walker;
    const bool Frozen=Mode&&Mode->bFreeze;
    const bool Active=!bStudy&&!Frozen;
    const float Fov=PC->PlayerCameraManager?PC->PlayerCameraManager->GetFOVAngle():82.f;
    const float Angle=FMath::Clamp(FMath::Tan(FMath::DegreesToRadians(.5f*Fov))/.869f,.29f,1.27f);
    if(!Frozen)Time+=Dt;
    if(Active)Market(Mode,Walker,Dt);
    int32 VisibleCount=0;
    for(auto& N:Neighbours)
    {
        const int32 Heel=FMath::FloorToInt(2.f*N.Walk);
        if(Active&&N.Expression==2)Work(N,Mode,Walker,Dt);
        else if(Active)Move(N,Walker,FMath::Min(.098f,Dt));
        const float Range=FVector::Dist(Eye,N.Location);
        const bool Visible=(!Evening||!N.bDay)&&Range<(N.bVisible?7530.f:6930.f);
        const bool Enter=Visible&&!N.bVisible;
        if(Enter&&!N.Body.IsValid())SpawnFigure(N);
        auto* Body=N.Body.Get();
        if(!Body)continue;
        if(Visible!=N.bVisible)
        {
            Body->SetVisibility(Visible);
            N.bVisible=Visible;
        }
        const bool Close=Visible&&FVector::DistSquared(Walker,N.Location)<FMath::Square(520.)&&FMath::Abs(Walker.Z-N.Location.Z)<168.;
        if(Close||N.bSolid)BodySpace(N,Walker,Close);
        if(!Visible)continue;
        if(Range<539.f&&N.WalkAlpha>.61f&&Heel!=FMath::FloorToInt(2.f*N.Walk)&&Mode&&Mode->Acoustics)
            Mode->Acoustics->Other(N.Location,int32(&N-Neighbours.GetData())+Heel);
        ++VisibleCount;
        const float Distance=Range*Angle/N.Scale;
        if(Enter||N.Course.Num()>1||Rigs[N.Costume].Drive!=INDEX_NONE)
            Body->SetWorldLocationAndRotation(N.Location,FRotator(0.,N.Heading-90.,0.));
        if(Enter||Time>=N.NextPose||(N.Expression==2&&Range<1150.f)||(Frozen&&Range<3300.f))
        {
            const float Limit0=N.Requested==0?612.f:544.f;
            const float Limit1=N.Requested==1?1350.f:1220.f;
            const float Limit2=N.Requested==2?3060.f:2730.f;
            const int32 Requested=Distance<Limit0?0:Distance<Limit1?1:Distance<Limit2?2:3;
            if(Requested!=N.Requested)
            {
                Body->SetForcedLOD(Requested+1);
                N.Requested=Requested;
            }
            Body->UpdateLODStatus();
            Pose(N,Distance);
            if(Body->GetPredictedLODLevel()!=N.Level)
            {
                N.Level=Body->GetPredictedLODLevel();
                if(bStudy)UE_LOG(LogTemp,Display,TEXT("REGIA %s LOD %d at %.2f m"),*Body->GetSkinnedAsset()->GetName(),N.Level,Range*.01f);
            }
        }
        if(Close&&Mode&&Mode->bInspect&&Time>2.f)
        {
            const float Gap=FVector::Dist2D(Walker,N.Location);
            if(N.bSolid)Nearest=FMath::Min(Nearest,Gap);
            if(Gap<65.f&&N.Release<Time){++ClosePasses;N.Release=Time+2.1f;}
            if(Gap<42.f)++Contacts;
        }
    }
    if(Mode&&HasVisitor())PlayVisitor(Visitor,Mode,Dt);
    MaxVisible=FMath::Max(MaxVisible,VisibleCount);
    if(bAudit&&Time>NextCheck)
    {
        ++Updates;
        NextCheck=Time+.125f;
        for(int32 I=0;I<Neighbours.Num();++I)
        {
            auto& N=Neighbours[I];
            if(!N.bVisible||N.Course.Num()<2)continue;
            for(int32 J=0;J<Neighbours.Num();++J)
            {
                const auto& Other=Neighbours[J];
                if(I==J||!Other.bVisible||(J<I&&Other.Course.Num()>1))continue;
                const float D=FVector::Dist(N.Location,Other.Location);
                if(D<39.f)UE_LOG(LogTemp,Display,TEXT("REGIA crowd near %d %d (%.1f cm) t=%.1f"),I,J,D,Time);
            }
        }
    }
}

#include "Passers.h"
#include "Yard.h"
#include "Arrival.h"
#include "ChapterRun.h"
#include "YardJournal.h"
#include "Components/ChildActorComponent.h"
#include "Components/AudioComponent.h"
#include "SquareVoices.inl"
#include "StreetLife.h"
#include "Acoustics.h"
#include "DistrictMode.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SceneComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "CollisionQueryParams.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"
#include "Misc/Crc.h"
#include "Serialization/MemoryReader.h"

EStreetJob FRegiaRig::JobFor(const FString& Asset)
{
    // install.py writes P_<resident key>_<content hash>_01. Resolve the key
    // once per rig so a new bake or a reordered cast keeps the same voices.
    if(Asset.StartsWith(TEXT("P_CrewMason_")))return EStreetJob::Mason;
    if(Asset.StartsWith(TEXT("P_CrewSurveyor_")))return EStreetJob::Surveyor;
    if(Asset.StartsWith(TEXT("P_CrewForeman_")))return EStreetJob::Foreman;
    if(Asset.StartsWith(TEXT("P_CrewHauler_")))return EStreetJob::Hauler;
    if(Asset.StartsWith(TEXT("P_CrewRammer_")))return EStreetJob::Rammer;
    if(Asset.StartsWith(TEXT("P_CrewSetter_")))return EStreetJob::Setter;
    if(Asset.StartsWith(TEXT("P_PalaceGuard_"))||Asset.StartsWith(TEXT("P_GardenGuard_")))return EStreetJob::Guard;
    if(Asset.StartsWith(TEXT("P_WatchCaptain_")))return EStreetJob::Captain;
    if(Asset.StartsWith(TEXT("P_CourierClerk_")))return EStreetJob::Courier;
    if(Asset.StartsWith(TEXT("P_SealKeeper_")))return EStreetJob::SealKeeper;
    if(Asset.StartsWith(TEXT("P_SilkPetitioner_")))return EStreetJob::Silk;
    return EStreetJob::None;
}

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
    TrialCostume=nullptr;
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
bool APassers::CastTrial(USkeletalMesh* Coat)
{
#if WITH_EDITOR
    // This additional garment has its own skin sections but shares every
    // motion track, including the saddle, bread and moving cloth joints.
    if(!Coat||!Models.IsValidIndex(Traveller.Costume)||!Models[Traveller.Costume])return false;
    const auto& Original=Models[Traveller.Costume]->GetRefSkeleton();
    const auto& Fitted=Coat->GetRefSkeleton();
    if(Fitted.GetNum()!=Original.GetNum())return false;
    for(int32 I=0;I<Original.GetNum();++I)
    {
        if(Original.GetBoneName(I)!=Fitted.GetBoneName(I)||
           Original.GetParentIndex(I)!=Fitted.GetParentIndex(I)||
           !Original.GetRefBonePose()[I].Equals(Fitted.GetRefBonePose()[I]))return false;
    }
    TrialCostume=Coat;
    MarkPackageDirty();
    return true;
#else
    return false;
#endif
}
bool APassers::Decode()
{
    Rigs.Empty();
    Neighbours.Empty();
    Games.Reset();
    if(Animation.Num()<8 || Visits.Num()<8)return false;
    FMemoryReader Reader(Animation);
    int32 Token=0,Count=0;
    Reader<<Token<<Count;
    if((Token!=115073&&Token!=115076&&Token!=115077&&Token!=115078)||Count!=Models.Num())return false;
    int32 FirstLane=Count;
    if(Token==115078)Reader<<FirstLane;
    if(FirstLane<1||FirstLane>Count||Reader.IsError())return false;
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
        Rig.bListeningRig=Rig.Joints==65&&Rig.Neck==43&&Rig.Head==44&&
            Bones.FindBoneIndex(TEXT("spine_03"))==4&&Bones.FindBoneIndex(TEXT("globe_l"))==53&&
            Bones.FindBoneIndex(TEXT("globe_r"))==55;
        Rig.Job=FRegiaRig::JobFor(Models[I]->GetName());
        Rig.BasketLoad=Bones.FindBoneIndex(TEXT("BasketLoad"));
        Rig.Drive=Bones.FindBoneIndex(TEXT("StationRoot"));
        Rig.AgoraJaw=Bones.FindBoneIndex(TEXT("AgoraJaw"));
        if(Bones.FindBoneIndex(TEXT("Mallet"))!=INDEX_NONE)Rig.Occupation=EQuayTrade::Cooper;
        if(Bones.FindBoneIndex(TEXT("ReedBroom"))!=INDEX_NONE)Rig.Occupation=EQuayTrade::Sweeping;
        if(Bones.FindBoneIndex(TEXT("WoolBale"))!=INDEX_NONE)Rig.Occupation=EQuayTrade::Wool;
        if(Bones.FindBoneIndex(TEXT("WaterJar"))!=INDEX_NONE)Rig.Occupation=EQuayTrade::Water;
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
        const bool Lane=I>=FirstLane;
        if(Lane){Tracks[3]=&Rig.Work;Tracks[4]=&Rig.Fetch;}
        const int32 Length=Lane?5:(Rig.Held!=INDEX_NONE&&Token>=115076?(Token>=115077?6:5):3);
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
    if(HasVisitor())
    {
        const int32 I=Traveller.Costume;
        Traveller.StreetMotion.Bind(Models[I]->GetRefSkeleton(),Rigs[I].Idle.Frames,.375f);
    }
    const bool HasPack=Donkey.Bind(Models);
    bool HasDriver=false;
    FMemoryReader Map(Visits);
    Map<<Token<<Count;
    if((Token!=115074 && Token!=115075 && Token!=115079 && Token!=115080 && Token!=115081) || Count<1 || Count>4096)return false;
    for(int32 I=0;I<Count;++I)
    {
        auto& N=Neighbours.AddDefaulted_GetRef();
        int32 Stops=0,Flags=0;
        Map<<N.Costume<<N.Expression<<Flags<<Stops<<N.Heading<<N.Motion<<N.Rest<<N.Walk<<N.Scale<<N.Pause<<N.Clearance;
        if(!Models.IsValidIndex(N.Costume)||Map.IsError()||Stops<1||Stops>8096||N.Scale<=0||N.Motion<=0)return false;
        N.bDay=(Flags&1)!=0;
        N.bSeated=(Flags&2)!=0;
        if(N.bSeated&&(Stops!=1||N.Expression!=0))return false;
        // Daylight, seat, conversation (six bits), local performance.
        if(Flags<0||(Flags>>8)>int32(EStreetRole::Net))return false;
        N.Voice=uint8((Flags>>2)&63);
        if(N.Voice>UE_ARRAY_COUNT(SquareVoices))return false;
        N.Part=EStreetRole(Flags>>8);
        N.bAway=N.Spectral();
        if(N.Part==EStreetRole::Driver)
        {
            if(!HasPack||HasDriver||!N.bDay)return false;
            HasDriver=true;
        }
        if(N.Part==EStreetRole::Vigil&&N.bDay)return false;
        if((N.Part==EStreetRole::Fruit||N.Part==EStreetRole::Catch||N.Part==EStreetRole::Wine)&&
           (Rigs[N.Costume].BasketLoad==INDEX_NONE||!N.bDay))return false;
        if(N.Part!=EStreetRole::Standard&&(N.bSeated||N.Voice||N.Expression>1))return false;
        if(N.Debater()&&Rigs[N.Costume].AgoraJaw==INDEX_NONE)return false;
        if(N.Voice&&(Stops!=1||N.Expression<0||N.Expression>1))return false;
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
        const bool Delivery=N.Part==EStreetRole::Driver||N.Part==EStreetRole::Wine;
        if(Delivery||N.Spectral()||N.Part==EStreetRole::Home)
        {
            if(Stops<2||N.Wait[0]<0.f||!FMath::IsFinite(N.Wait[0]))return false;
            if(Delivery)
            {
                if(!N.bDay||N.Wait[0]<=0.f||N.Wait[0]>60.f||!N.Course[0].Equals(N.Course.Last(),.5f))return false;
                for(int32 J=1;J<Stops-1;++J)if(N.Wait[J]>0.f)
                {
                    if(N.Drop!=INDEX_NONE||N.Wait[J]>60.f)return false;
                    N.Drop=J;
                }
                if(N.Drop==INDEX_NONE)return false;
            }
            else if(N.Wait[0]>=Stops-1)return false;
            N.Lengths.Reserve(Stops);
            N.Lengths.Add(0.f);
            for(int32 K=1;K<Stops;++K)
            {
                const float Step=FVector::Distance(N.Course[K-1],N.Course[K]);
                if(!FMath::IsFinite(Step)||Step<=.001f)return false;
                N.Lengths.Add(N.Lengths.Last()+Step);
            }
        }
        if(N.Part==EStreetRole::Fruit||N.Part==EStreetRole::Catch)
        {
            for(int32 J=1;J<Stops;++J)if(N.Wait[J]>0.f)
            {
                if(N.Drop!=INDEX_NONE)return false;
                N.Drop=J;
            }
            if(N.Drop==INDEX_NONE)return false;
            N.Pause=N.Wait[0];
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
        // The district's trading pair precedes any appended household jobs.
        // Only the Mese counter has a customer path and an order queue.
        if(N.WorkStation==3&&Seller==INDEX_NONE)Seller=I;
        if(Rigs[N.Costume].Drive!=INDEX_NONE&&N.WorkStation==0)
        {
            if(Buyer==INDEX_NONE)Buyer=I;
            N.WorkStation=4;
        }
        const auto& Rig=Rigs[N.Costume];
        // Standard walking adults only. Keep seats, hand props, the market,
        // performances and authored worker cycles exactly as packed.
        if(N.Part==EStreetRole::Standard&&!N.bSeated&&!N.Voice&&N.Expression==0&&
           Rig.Joints==65&&Rig.Job==EStreetJob::None&&Rig.Occupation==EQuayTrade::None)
            N.StreetMotion.Bind(Models[N.Costume]->GetRefSkeleton(),Rig.Idle.Frames,N.Rest+.173f*N.Walk);
        N.InitialHeading=N.Heading;
        N.Facing=FRotator(0.,N.Heading,0.).Vector();
        N.Next=1%Stops;
        if(Stops>1&&N.Pause<=0.f)N.WalkAlpha=1.f;
    }
    for(int32 I=0;I<Neighbours.Num();++I)
    {
        if(Neighbours[I].Expression<3)continue;
        if(!Neighbours.IsValidIndex(I+2))return false;
        for(int32 J=0;J<3;++J)
        {
            const auto& Player=Neighbours[I+J];
            if(Player.Expression!=3+J||Player.Course.Num()<16||!Player.bDay)return false;
        }
        auto& Game=Games.AddDefaulted_GetRef();
        Game.First=I;
        I+=2;
    }
    if(Token>=115079)
    {
        int32 Number=0;
        Map<<Number;
        if(Number<1||Number>Neighbours.Num()||Number!=Models.Num()-FirstLane)return false;
        for(int32 K=0;K<Number;K++)
        {
            int32 Index,Seed,DutyCode,Tasks,Bytes;
            Map<<Index<<Seed<<DutyCode<<Tasks<<Bytes;
            if(Map.IsError()||!Neighbours.IsValidIndex(Index)||Seed<0||DutyCode<0||DutyCode>8||
               Bytes<1||Bytes>100||Tasks<2||Tasks>120)return false;
            auto& N=Neighbours[Index];
            auto& H=N.Home;
            if(N.Costume!=FirstLane+K||H.Resident()||N.Expression==2||N.Course.Num()<2)return false;
            ANSICHAR Name[101]={};
            Map.Serialize(Name,Bytes);
            H.Name=UTF8_TO_TCHAR(Name);
            H.Seed=Seed;
            H.Duty=DutyCode;
            H.Clock=N.Rest;
            H.NextTick=.01f*(Seed%11);
            bool bReturns=false;
            for(int32 I=0;I<Tasks;I++)
            {
                int32 StopIndex=INDEX_NONE;
                FVisitStop Task;
                Map<<StopIndex<<Task.Activity<<Task.Heading;
                if(Map.IsError()||!N.Wait.IsValidIndex(StopIndex)||N.Wait[StopIndex]<=0.f||
                   Task.Activity<1||Task.Activity>6||!FMath::IsFinite(Task.Heading)||H.Stops.Contains(StopIndex))return false;
                H.Stops.Add(StopIndex,Task);
                bReturns|=Task.Activity==1;
                if(!StopIndex)
                {
                    H.Task=Task.Activity;
                    H.Heading=Task.Heading;
                    H.bIndoors=Task.Activity==1;
                    H.Blend=H.Task==1?0.f:1.f;
                }
            }
            if(!bReturns)return false;
        }
    }
    Floors.Reset();
    if(Token>=115080)
    {
        // 115080 stores a single survey around the well at street zero.
        // 115081 adds a count and the local height in cm before each grid.
        int32 NumFloors=1;
        if(Token==115081)Map<<NumFloors;
        if(Map.IsError()||NumFloors<1||NumFloors>64)return false;
        for(int32 I=0;I<NumFloors;++I)
        {
            auto& F=Floors.AddDefaulted_GetRef();
            if(Token==115081)Map<<F.Datum;
            Map<<F.Width<<F.Height<<F.X<<F.Y<<F.Step;
            const int64 Size=int64(F.Width)*F.Height;
            if(Map.IsError()||F.Width<1||F.Height<1||!FMath::IsFinite(F.X)||!FMath::IsFinite(F.Y)||
               !FMath::IsFinite(F.Datum)||!(F.Step>4.f&&F.Step<20.f)||Size>=4000000||
               Map.TotalSize()-Map.Tell()<Size)return false;
            F.Offset=int32(Map.Tell());
            Map.Seek(Map.Tell()+Size);
        }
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
    for(int32 Index:Watch)
        if(Neighbours.IsValidIndex(Index))Neighbours[Index].bTorchBearer=true;
    PreparePortraits();
    bStudy=FParse::Param(FCommandLine::Get(),TEXT("StudyPeople"));
    bAudit=FParse::Param(FCommandLine::Get(),TEXT("CheckCrowd"));
    StartScenic();
    FindStableHorses();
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
    // Some porters share the base rig. The local casting is player-only.
    const bool Trial=&N==&Traveller&&TravellerLook.bRequested&&TrialCostume;
    Body->SetSkinnedAssetAndUpdate(Trial?TrialCostume.Get():Models[N.Costume].Get());
    Body->RegisterComponent();
    // Schedule individual poses from the crowd manager. Keep components
    // registered for rendering but avoid ticking each skeleton separately.
    Body->SetComponentTickEnabled(false);
    N.Body=Body;
    // Only this cloth buyer uses the narrower tunic. The same model
    // can appear elsewhere in the crowd.
    if(N.Voice==6)Body->SetRelativeScale3D(FVector(.91,.94,1.)*N.Scale);
    N.NextPose=-1.f;
}
// Advance only the addressee and anyone still turning back. Keep a continuous
// envelope when the visitor repeats a greeting or changes partners quickly.
static void StreetReply(FNeighbour& N,const FRegiaRig& Rig,const FVector& Walker,bool Answer,float Dt)
{
    auto& L=N.Listening;
    if(Answer)
    {
        const FVector To=Walker-N.Location;
        const float Gap=To.Size2D();
        const float Turn=FMath::FindDeltaAngleDegrees(N.Heading,float(To.Rotation().Yaw));
        const float Aim=FMath::Clamp(Turn,-104.f,104.f);
        const float Pitch=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(
            float(To.Z)+80.f-156.f*N.Scale,FMath::Max(48.f,Gap))),-12.f,17.f);
        // Leave a blind spot behind the shoulders. A walker can keep moving.
        const float Interest=(1.f-FMath::SmoothStep(124.f,158.f,FMath::Abs(Turn)))*
                             (1.f-FMath::SmoothStep(316.f,536.f,Gap));
        L.Yaw=L.Interest>.001f?FMath::FInterpConstantTo(L.Yaw,Aim,Dt,202.f):Aim;
        L.Pitch=L.Interest>.001f?FMath::FInterpConstantTo(L.Pitch,Pitch,Dt,68.f):Pitch;
        L.Interest=L.Rise>0.f?FMath::FInterpConstantTo(L.Interest,Interest,Dt,3.2f):Interest;
    }
    L.Rise=FMath::Clamp(L.Rise+(Answer?Dt:-.88f*Dt),0.f,.57f);
    if(L.Rise<=0.f){L={};return;}
    L.Age+=Dt;
    if(N.Home.Resident())L.Clock=FMath::Frac(L.Clock+Dt*N.Motion/Rig.Talk.Duration);
}

static void StreetAttention(const FNeighbour& N,TArray<FTransform>& Local)
{
    const auto& L=N.Listening;
    const float Head=L.Interest*FMath::SmoothStep(.035f,.515f,L.Rise);
    const float Shoulders=L.Interest*FMath::SmoothStep(.115f,.57f,L.Rise);
    // Split the weight shift over a standing witness's spine. Household
    // residents already turn in Routine and keep their own reach.
    const auto Rotate=[&](int32 Index,float Yaw,float Pitch,float Bank=0.f)
    {
        auto& Joint=Local[Index];
        const FQuat Q=FRotator(-Bank,Yaw,-Pitch).Quaternion();
        Joint.SetRotation((Q*Joint.GetRotation()).GetNormalized());
    };
    if(N.Voice)
    {
        const float Turn=FMath::Clamp(L.Yaw*.355f,-35.f,35.f)*Shoulders;
        const float Lean=Shoulders*(1.35f+.55f*FMath::Sin(L.Age*1.94f+N.Voice));
        Rotate(2,.20f*Turn,-.26f*Lean,.018f*Turn);
        Rotate(3,.38f*Turn,-.40f*Lean,.021f*Turn);
        Rotate(4,.42f*Turn,-.34f*Lean,.010f*Turn);
    }
    // Measure the existing animated glance relative to the chest. The
    // shoulders catch up after the eyes, without adding two full turns.
    FQuat Chest=Local[0].GetRotation();
    for(int32 I=1;I<=4;++I)Chest*=Local[I].GetRotation();
    const FVector Face=(Local[43].GetRotation()*Local[44].GetRotation()).RotateVector(FVector::RightVector);
    const FVector Goal=Chest.UnrotateVector(FRotator(L.Pitch,90.f+L.Yaw,0.).Vector());
    const auto Angles=[](const FVector& D){return FVector(D.Y,-D.X,D.Z).Rotation();};
    const FRotator From=Angles(Face),To=Angles(Goal);
    const float Limit=N.Voice?54.f:40.f;
    const float Yaw=(FMath::Clamp(float(To.Yaw)*.94f,-Limit,Limit)-float(From.Yaw))*.94f*Head;
    const float Nod=FMath::SmoothStep(.19f,.39f,L.Age)*(1.f-FMath::SmoothStep(.39f,.77f,L.Age));
    const float Pitch=(FMath::Clamp(float(To.Pitch-From.Pitch)*.77f,-17.f,17.f)-3.f*Nod)*Head;
    Rotate(43,.43f*Yaw,.44f*Pitch);
    Rotate(44,.57f*Yaw,.56f*Pitch);
    const float Eyes=L.Interest*FMath::SmoothStep(0.f,.13f,L.Rise);
    const float Glance=FMath::Clamp(float(To.Yaw-From.Yaw)-Yaw,-7.f,7.f)*Eyes;
    Rotate(53,Glance,0.f);
    Rotate(55,Glance,0.f);
}

void APassers::Pose(FNeighbour& N,float Distance)
{
    auto* Body=N.Body.Get();
    if(!Body)return;
    const FRegiaRig& Rig=Rigs[N.Costume];
    if(Body->BoneSpaceTransforms.Num()!=Rig.Joints)return;
    const FRegiaTrack& Rest=N.Expression==1?Rig.Talk:Rig.Idle;
    const float Alpha=N.WalkAlpha;
    const auto& H=N.Home;
    const auto& Job=H.Task>=5?Rig.Talk:(H.Task==2?Rig.Work:Rig.Fetch);
    const float Gesture=N.Voice?FMath::SmoothStep(0.f,1.f,H.Blend):H.Blend;
    const float Answer=H.Resident()?FMath::SmoothStep(0.f,.405f,N.Listening.Rise)*(1.f-Alpha):0.f;
    const bool ShowWork=H.Blend>.001f&&Alpha<.999f&&H.Resident()&&H.Task!=1&&Answer<.999f;
    const FVector3f Food=Rig.Ripeness!=INDEX_NONE?Rest.At(N.Rest,Rig.Joints,Rig.Ripeness).GetTranslation()*.1f:FVector3f::OneVector;
    for(int32 I=0;I<Rig.Joints;++I)
    {
        FTransform3f Local;
        if(Alpha>.999f)Local=Rig.Walk.At(N.Walk,Rig.Joints,I);
        else if(Alpha<.001f)Local=Rest.At(N.Rest,Rig.Joints,I);
        else Local.Blend(Rest.At(N.Rest,Rig.Joints,I),Rig.Walk.At(N.Walk,Rig.Joints,I),Alpha);
        if(ShowWork)
        {
            const auto Working=Job.At(H.Clock,Rig.Joints,I);
            Local.BlendWith(Working,H.Blend*(1.f-Alpha));
        }
        if(Answer>.001f)Local.BlendWith(Rig.Talk.At(N.Listening.Clock,Rig.Joints,I),Answer);
        if((N.Voice||N.Debater())&&H.Blend>.001f&&N.Expression==0&&!N.bSeated)
            Local.BlendWith(Rig.Talk.At(H.Clock,Rig.Joints,I),Gesture);
        if(I==Rig.AgoraJaw)Local.AddToTranslation(FVector3f(0.f,-.105f,-.394f)*N.Jaw);
        // Ease into the shorter stride on bends. The pelvis is joint 1,
        // legs follow Head, and the eight cloth folds are last on both rigs.
        if(N.Expression>=3&&N.ShortStep>.001f&&Alpha>.001f&&
           (I==1||(I>Rig.Head&&I<=Rig.Head+8)||I>=Rig.Joints-8))
        {
            FTransform3f ShortPose=Rig.Talk.At(N.Walk,Rig.Joints,I);
            if(Alpha<.999f)
            {
                FTransform3f Step;
                Step.Blend(Rest.At(N.Rest,Rig.Joints,I),ShortPose,Alpha);
                ShortPose=Step;
            }
            Local.BlendWith(ShortPose,N.ShortStep);
        }
        // Only the upper body reaches out to tag another player. The
        // lower body keeps its own running phase and planted stance.
        if(N.Expression>=3&&H.Blend>.001f&&I>=2&&I<Rig.Neck)
            Local.BlendWith(Rig.Talk.At(H.Clock,Rig.Joints,I),H.Blend);
        if(I==Rig.Head||I==Rig.Neck)
        {
            const float Weight=I==Rig.Head?.63f:.37f;
            const FQuat4f Yaw(FVector3f::UpVector,FMath::DegreesToRadians(N.LookYaw*Weight));
            const FQuat4f Pitch(FVector3f::ForwardVector,FMath::DegreesToRadians(N.LookPitch*Weight));
            FQuat4f Turn=Yaw*Pitch;
            if(N.WorkStation==3&&FMath::Abs(N.Incline)>.01f)
                Turn*=FQuat4f(FVector3f::RightVector,FMath::DegreesToRadians(N.Incline*Weight));
            Local.SetRotation(Turn*Local.GetRotation());
        }
        if(I==Rig.Crust||I==Rig.Proof)
            Local.SetScale3D(FVector3f(FMath::Clamp(I==Rig.Crust?Food.X:Food.Y,.0001f,1.f)));
        if(I==Rig.Loaf)
        {
            auto* District=GetWorld()->GetAuthGameMode<ADistrictMode>();
            if(District&&District->Trade.HideStock())Local.SetScale3D(FVector3f(.0001f));
        }
        // The shared Wayfarer rig carries a trade prop for the player.
        // A street actor never carries that prop in its resting bind pose.
        if(I==Rig.Held||(I==Rig.BasketLoad&&!N.bLoaded))Local.SetScale3D(FVector3f(.0001f));
        Body->BoneSpaceTransforms[I]=FTransform(Local);
    }
    if(!bStudy&&N.StreetMotion.Ready()&&!N.bTorchBearer&&!N.bExtended&&Distance<1190.f)
    {
        const float Weight=(1.f-FMath::SmoothStep(620.f,1190.f,Distance))*
            (1.f-FMath::SmoothStep(.01f,.61f,FMath::Max(H.Blend,Answer)));
        N.StreetMotion.Pose(Body->BoneSpaceTransforms,Body->GetComponentTransform(),Time,N.Heading,
                            N.Walk,Alpha,0.f,Weight);
    }
    else N.StreetMotion.Reset();
    if(N.Listening.Rise>0.f&&N.Listening.Interest>.001f)StreetAttention(N,Body->BoneSpaceTransforms);
    if(N.bTorchBearer)
    {
        const auto* Mode=GetWorld()->GetAuthGameMode<ADistrictMode>();
        if(Mode&&Mode->bNight)CarryTorch(N,false,GetWorld()->GetDeltaSeconds());
        else Extinguish(N);
    }
    Body->RefreshBoneTransforms();
    if(N.Portrait.IsValid())PosePortrait(N);
    // Spend the full frame rate only inside the nearest few paces.
    N.NextPose=Time+(Distance<510.f?0.f:Distance<1060.f?.021f:Distance<2080.f?.043f:Distance<3600.f?.067f:.111f);
    if(N.bExtended)N.NextPose=Time+.143f;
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
    const float Radius=(21.7f+N.ExtraRadius())*N.Scale;
    // Child meshes use their own skeletons with Scale == 1. Keep the
    // walking gap, but do not extend the capsule to adult head height.
    const float Stature=N.Expression==3?.744f:N.Expression==4?.781f:N.Expression==5?.691f:1.f;
    const FVector Center=N.Footprint()+FVector(0.,0.,(N.bSeated?69.:82.*Stature)*N.Scale);
    const double Gap=FVector::Dist2D(Visitor,Center);
    if(!Shell)
    {
        Shell=NewObject<UCapsuleComponent>(this);
        Shell->SetupAttachment(RootComponent);
        Shell->SetMobility(EComponentMobility::Movable);
        Shell->InitCapsuleSize(Radius,(N.bSeated?67.5f:80.f*Stature)*N.Scale);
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
        if(N.bAway||(Evening&&N.bDay))continue;
        if(FMath::Abs(Location.Z-N.Location.Z)<173.&&FVector::DistSquared2D(Location,N.Footprint())<FMath::Square(74.+N.ExtraRadius()))return false;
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
        const FVector Relative=N.Footprint()-Visitor;
        if(FMath::Abs(Relative.Z)>151.)continue;
        const float Along=Relative.Dot(Forward);
        if(Along<1.f||Along>119.f)continue;
        const float Lateral=Relative.Dot(Right);
        const float Margin=56.f+N.ExtraRadius()-FMath::Abs(Lateral);
        if(Margin<=0.f)continue;
        const float Steer=FMath::Min(1.51f,Margin/FMath::Max(22.f,Along-39.f))
                            *FMath::Clamp((119.f-Along)/41.f,0.f,1.f);
        if(Steer>FMath::Abs(Tilt))Tilt=Lateral>=0.f?-Steer:Steer;
    }
    return (Forward+Tilt*Right).GetSafeNormal2D()*FMath::Min(Input.Size2D(),1.);
}

FIntVector APassers::GroveCensus() const
{
    // Count scheduled people whether their street is in view or culled.
    FIntVector Counts(0,0,0);
    for(const auto& N:Neighbours)
    {
        if(N.bAway)continue;
        if(N.Part==EStreetRole::Home)++Counts.X;
        if(N.Part==EStreetRole::Lane)++Counts.Y;
        if(N.Part==EStreetRole::Vault)++Counts.Z;
    }
    return Counts;
}


// Called by the fixed-hour camera passes after people have taken their
// positions. Check the live actors, including those beyond drawing range.
bool APassers::CheckShifts(const ADistrictMode& Mode,bool NightWalk) const
{
    int32 Driver=0,Fruit=0,Fish=0,Wine=0,Night=0;
    for(const auto& N:Neighbours)
    {
        if(N.Part<EStreetRole::Driver)continue;
        const bool Vigil=N.Part==EStreetRole::Vigil;
        const bool Due=Vigil?(NightWalk&&Mode.bNight&&Mode.VigilDark>N.Pause):
            !Mode.bNight&&RegiaShifts::OnDuty(N.Part,Mode.Celestial.Week);
        if(N.bAway==Due)return false;
        if(!Due)continue;
        if(N.Part==EStreetRole::Driver)
        {
            ++Driver;
            const double D=FVector::Dist(PackFeet,N.Location);
            if(D<198.||D>221.)return false;
            if(Mode.HourSeconds>7.f&&Mode.HourSeconds<351.f&&!N.bLoaded)return false;
            if(Mode.HourSeconds>371.f&&N.bLoaded)return false;
        }
        if(N.Part==EStreetRole::Wine)++Wine;
        if(N.Part==EStreetRole::Fruit)++Fruit;
        if(N.Part==EStreetRole::Net||N.Part==EStreetRole::Catch)++Fish;
        if(Vigil)++Night;
    }
    if(NightWalk)return Night==4&&Driver+Wine+Fruit+Fish==0;
    const auto& W=Mode.Celestial.Week;
    // Separate runs supply the monastery and the fruit court on gathering days.
    return Night==0&&Driver==int(W.FreshCatch())&&Wine==2*int(W.WineBoat())&&
           Fruit==2*int(W.Gathering())&&Fish==4*int(W.ShoreCrew());
}

FString APassers::MotionReport() const
{
    int32 Count=0;
    float Longest=0.f,Shortest=FLT_MAX;
    FString Nearby;
    // Keep a failed packaged walk diagnosable with shipping logging off.
    // Only include solid neighbours in reach of the audited visitor.
    if(bAudit)
    {
        const auto* PC=GetWorld()?GetWorld()->GetFirstPlayerController():nullptr;
        if(const APawn* Pawn=PC?PC->GetPawn():nullptr)
        {
            const FVector Walker=Pawn->GetActorLocation();
            for(const auto& N:Neighbours)
            {
                const FVector Delta=N.Footprint()-Walker;
                if(!N.bSolid||FMath::Abs(Delta.Z)>151.||Delta.Size2D()>160.)continue;
                Nearby+=FString::Printf(TEXT("nearby%d=%s relativeCm %.1f %.1f distanceCm %.1f next %d wait %.2f stall %.2f bypass %d yielding %d\n"),
                    int32(&N-Neighbours.GetData()),*N.Home.Name,Delta.X,Delta.Y,Delta.Size2D(),N.Next,N.Pause,N.Stuck,N.Bypass.Num(),int32(N.Yielding));
            }
        }
    }
    for(const auto& N:Neighbours)
    {
        if(N.Course.Num()<2||N.Part!=EStreetRole::Standard)continue;
        Count++;
        Longest=FMath::Max(Longest,N.MaxStuck);
        Shortest=FMath::Min(Shortest,N.Progress*.01f);
    }
    int32 Residents=0,Arrivals=0,Working=0,Inside=0;
    int32 ActiveHomes=0,PorchTrips=0;
    for(const auto& N:Neighbours)
    {
        if(N.Part==EStreetRole::Home&&N.Home.Trips>0)
        {
            ++ActiveHomes;
            PorchTrips+=N.Home.Trips;
        }
        if(!N.Home.Resident())continue;
        ++Residents;
        Arrivals+=N.Home.Trips;
        Working+=N.Home.AtWork;
        if(N.Home.bIndoors)++Inside;
    }
    FString Play;
    Play+=ScenicReport();
    Play+=FString::Printf(TEXT("groveActiveHomes=%d\ngroveErrands=%d\n"),ActiveHomes,PorchTrips);
    Play+=FString::Printf(TEXT("groveHomes=%d\ngroveLane=%d\ngroveVault=%d\ngroveMistakes=%d\nagoraLines=%d\npracticeHits=%d\n"),
         GroveMaxHome,GroveMaxStreet,GroveMaxVault,GroveMistakes,AgoraCount,PracticeHits);
    for(int32 J=0;J<Games.Num();++J)
        Play+=FString::Printf(TEXT("game.%d=%d,%d\n"),J,Games[J].Handovers,Games[J].Footfalls);
    Play+=FString::Printf(TEXT("cooperStrikes=%d\nsweepingFrames=%d\nbaleFrames=%d\npitcherFrames=%d\nbaleMetres=%.3f\npitcherMetres=%.3f\n"),Strikes,BroomFrames,PorterFrames,JugFrames,PorterTravel*.01,JugTravel*.01);
    return Play+FString::Printf(TEXT("visitCount=%d\nvisitCrc32=%08X\n"),Neighbours.Num(),FCrc::MemCrc32(Visits.GetData(),Visits.Num()))+
        FString::Printf(TEXT("laneResidents=%d\nhomecomings=%d\nworkStops=%d\ninsideAtHome=%d\n"),Residents,Arrivals,Working,Inside)+
        FString::Printf(TEXT("ovenTrips=%d\novenTravelM=%.2f\nwindowTrips=%d\nvisitorRig=%d\nhandoffGapCm=%.3f\n"),OvenTrips,OvenTravel*.01f,WindowTrips,HasVisitor()?1:0,HandoffGap)+
        FString::Printf(TEXT("handovers=%d\nrunnerFootfalls=%d\n"),Games.IsEmpty()?0:Games[0].Handovers,RunnerSteps)+
        FString::Printf(TEXT("torchFrames=%d\ntorchGripErrorCm=%.4f\nwatchFrames=%d\npeakTorches=%d\nwatchMetres=%.3f\n"),TorchFrames,TorchMiss,StreetTorches,PeakTorches,TorchTravel*.01)+
        FString::Printf(TEXT("counterShows=%d\nlaneShows=%d\nportraitWaits=%d\nportraitGaps=%d\n"),CounterShows,LaneShows,WaitingPoses,MissingPoses)+
        FString::Printf(TEXT("movingActors=%d\nsmallestWalkM=%.2f\nlongestStallSec=%.3f\n"),Count,Shortest,Longest)+
        FString::Printf(TEXT("woolFrames=%d\nwoolMaxCm=%.2f\n"),WoolFrames,WoolExcursion)+Nearby;
}

#include "SquarePlay.inl"
#include "StreetPassing.inl"
#include "Riding.h"
#include "ScenicCrowd.inl"
#include "GrovePorch.h"
#include "StreetScenes.inl"

void APassers::Move(FNeighbour& N,const FVector& Eye,bool Evening,float Dt)
{
    const auto& Rig=Rigs[N.Costume];
    const auto& Idle=N.Expression==1?Rig.Talk:Rig.Idle;
    N.Rest=FMath::Frac(N.Rest+Dt*N.Motion/Idle.Duration);
    if(N.Voice)
    {
        auto& H=N.Home;
        H.Speaking=Evening?0.f:FMath::Max(0.f,H.Speaking-Dt);
        H.Blend=FMath::FInterpConstantTo(H.Blend,H.Speaking>0.f?1.f:0.f,Dt,2.3f);
        if(!N.bSeated)
            H.Clock=FMath::Frac(H.Clock+Dt*N.Motion/Rig.Talk.Duration);
    }
    const FVector Toward=Eye-N.Location;
    const float Dist=Toward.Size2D();
    const bool Near=Dist<515.f&&FMath::Abs(Toward.Z)<173.;
    // A passing glance rather than a continuous tracking action. Keep
    // conversation partners attending to one another for most of the cycle.
    float Look=0.f,Pitch=0.f;
    if(Near&&N.Expression!=2&&Rig.Occupation!=EQuayTrade::Cooper&&Rig.Occupation!=EQuayTrade::Sweeping)
    {
        const float Turn=FMath::FindDeltaAngleDegrees(N.Heading,float(Toward.Rotation().Yaw));
        const float Interest=FMath::Clamp((515.f-Dist)/190.f,0.f,1.f)*FMath::Clamp((101.f-FMath::Abs(Turn))/39.f,0.f,1.f);
        N.LookTime+=Dt;
        // The new gaze follows its own envelope. Retain the ordinary
        // glance beneath it so a second greeting cannot jerk the head.
        const bool Hold=N.Home.Speaking>0.f&&(!Rig.bListeningRig||N.bSeated);
        if(Interest>.01f&&(Hold||FMath::Fmod(N.LookTime,8.721f)<(N.Expression?1.04f:2.37f)))
        {
            const float Limit=N.bSeated?10.f:47.f;
            const double Height=N.bSeated?124.:156.;
            Look=FMath::Clamp(Turn*.82f,-Limit,Limit)*Interest;
            Pitch=FMath::Clamp(float(FMath::RadiansToDegrees(FMath::Atan2(Toward.Z+80.-Height*N.Scale,FMath::Max(48.f,Dist)))),-12.f,17.f)*Interest;
        }
    }
    else N.LookTime=0;
    N.LookYaw=FMath::FInterpTo(N.LookYaw,Look,Dt,5.61f);
    N.LookPitch=FMath::FInterpTo(N.LookPitch,Pitch,Dt,5.27f);
    if(N.Course.Num()<2)return;
    if(N.Home.Resident())
    {
        if(!N.Bypass.Num()&&N.Stuck>.87f&&N.Pause<=0.f&&Time>=N.RetryAt)
        {
            N.RetryAt=Time+.25f+float(N.Home.Seed%17)*.012f;
            FindPassingRoute(N,Eye,Evening);
        }
        if(N.Bypass.Num())
        {
            FollowPassingRoute(N,Eye,Evening,Dt);
            return;
        }
    }
    const int32 MarginIndex=N.Home.Step>0?N.Next:(N.Next+1)%N.Course.Num();
    N.Clearance=N.Margins[MarginIndex];
    if(N.Home.Step<0)
    {
        const int32 Count=N.Course.Num();
        N.Clearance=FMath::Min(N.Clearance,FMath::Min(N.Margins[(MarginIndex+Count-1)%Count],N.Margins[(MarginIndex+Count-2)%Count]));
    }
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
    if(const auto* District=GetWorld()->GetAuthGameMode<ADistrictMode>())
        if(District->Ride)District->Ride->Pass(N,Dir,Side,Wanted,Priority);
    for(const auto& Other:Neighbours)
    {
        if(&N==&Other||FMath::Abs(Other.Location.Z-N.Location.Z)>150.)continue;
        // Draw distance is independent of the street population.
        if(Other.bAway||(Evening&&Other.bDay))continue;
        const FVector Delta=Other.Footprint()-N.Base;
        if(Delta.SizeSquared2D()>FMath::Square(241.))continue;
        const float Ahead=Delta.Dot(Dir);
        const float Lat=Delta.Dot(Across);
        if(Ahead < -64.f||FMath::Abs(Lat)>145.f)continue;
        const float Gap=FMath::Abs(Lat-Current);
        const bool Moving=Other.Course.Num()>1&&Other.Pause<=0.f;
        const float Alignment=Moving?Dir.Dot(Other.Facing):0.f;
        // Queue behind a moving neighbour. At a bend two stalled
        // people abreast must be allowed to attempt a side step.
        if(Alignment>.74f&&Other.BlockedTime<.49f&&Ahead>37.f&&N.Halt<.68f&&Other.Halt<.68f)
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
            const float Space=FMath::Clamp(72.f+Other.ExtraRadius()+Passing*Lat,0.f,N.Clearance);
            Side=Passing*Space*FMath::Clamp((236.f-Ahead)/129.f,0.f,1.f);
            Priority=Importance;
        }
        if(Gap>=54.f+Other.ExtraRadius()||Ahead<=0.f)continue;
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
    else if(Wanted>30.f&&N.Speed>24.f)N.Halt=0.f;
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
        if(&N==&Other||Other.bAway||(Evening&&Other.bDay))continue;
        if(FMath::Abs(Position.Z-Other.Location.Z)>139.)continue;
        const FVector Footprint=Other.Footprint();
        const double After=FVector::DistSquared2D(Position,Footprint);
        if(After<FMath::Square(48.+Other.ExtraRadius())&&After<FVector::DistSquared2D(N.Location,Footprint))
        {
            Obstacle=Footprint;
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
                if(&N==&Person||(Evening&&Person.bDay))continue;
                if(FMath::Abs(Person.Location.Z-Q.Z)<140.f&&FVector::DistSquared2D(Person.Footprint(),Q)<FMath::Square(48.+Person.ExtraRadius()))return false;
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
        if(N.Home.Resident())Arrive(N);
        else N.Next=(N.Next+1)%N.Course.Num();
    }
}
void APassers::Arrive(FNeighbour& N)
{
    auto& H=N.Home;
    const FVisitStop* Visit=H.Stops.Find(N.Next);
    H.Task=Visit?Visit->Activity:0;
    H.bIndoors=H.Task==1;
    if(Visit)
    {
        H.Heading=Visit->Heading;
        ++H.Visits;
        const uint32 Seed=uint32(H.Seed)+uint32(H.Visits)*15803u;
        N.Pause*=.83f+.0034f*float(Seed%101u);
        if(H.Task==1)++H.Trips;
        if(H.Task==2||H.Task==3)++H.AtWork;
        if(H.bEvening&&!H.bIndoors)N.Pause=0.f;
        if(bAudit)UE_LOG(LogTemp,Display,TEXT("REGIA home %s task=%d stop=%d time=%.1f"),*H.Name,H.Task,N.Next,Time);
    }
    // Stay on the tested path in both directions. The turn is made at
    // a surveyed sample, including when the light changes inside a door.
    N.Next=(N.Next+H.Step+N.Course.Num())%N.Course.Num();
}

void APassers::Routine(FNeighbour& N,const FVector& Walker,bool Evening,float Dt)
{
    auto& H=N.Home;
    const int32 Count=N.Course.Num();
    if(H.bEvening!=Evening)
    {
        H.bEvening=Evening;
        // Finish a short diversion before changing route direction. Its
        // end is a point on the validated path. Re-evaluate there.
        if(N.Bypass.Num())
        {
            H.bEvening=!Evening;
            Move(N,Walker,Evening,Dt);
            return;
        }
        // Every outbound trip and return ends at a separate copy of
        // the same home anchor. The nearest one may lie behind us.
        const int32 Last=(N.Next-H.Step+Count)%Count;
        if(Evening)
        {
            auto Length=[&](int32 Start,int32 Step)
            {
                float Total=0.f;
                FVector Prev=N.Base;
                for(int32 J=0;J<Count;++J)
                {
                    const int32 I=(Start+J*Step+Count)%Count;
                    Total+=float(FVector::Dist2D(Prev,N.Course[I]));
                    if(auto* Visit=H.Stops.Find(I);Visit&&Visit->Activity==1)break;
                    Prev=N.Course[I];
                }
                return Total;
            };
            if(!H.bIndoors&&Length(Last,-H.Step)<Length(N.Next,H.Step))
            {
                H.Step=-H.Step;
                N.Next=Last;
            }
            if(!H.bIndoors)N.Pause=FMath::Min(N.Pause,.43f+.037f*(H.Seed%92));
        }
        else
        {
            if(H.Step<0)
            {
                H.Step=1;
                N.Next=H.bIndoors?(Last+1)%Count:Last;
            }
            if(H.bIndoors)N.Pause=1.1f+.053f*(H.Seed%317);
        }
    }
    const bool GreetingNow=H.Speaking>0.f;
    if(GreetingNow)
    {
        H.Speaking=FMath::Max(0.f,H.Speaking-Dt);
        H.GreetYaw=(Walker-N.Location).Rotation().Yaw;
    }
    // A resident can be interrupted while walking. Ease back to the
    // task or stride once the other person goes on their way.
    const bool AtHome=H.bIndoors&&Evening;
    const bool Resting=N.Pause>.48f||AtHome||GreetingNow;
    if(!Resting&&H.Speaking<=0.f)H.bIndoors=false;
    if(!Resting&&!H.bEvening&&N.Pause<=0.f)H.Task=0;
    // Keep the work phase running underneath the greeting and its release.
    const bool Busy=Resting&&H.Task>=2;
    H.Blend=FMath::FInterpConstantTo(H.Blend,Busy?1.f:0.f,Dt,2.56f);
    const auto& Rig=Rigs[N.Costume];
    const auto& Clip=H.Task>=5?Rig.Talk:(H.Task==2?Rig.Work:Rig.Fetch);
    H.Clock=FMath::Frac(H.Clock+Dt*N.Motion/Clip.Duration);
    if(GreetingNow||AtHome||N.Pause>.48f)
    {
        const float Aim=GreetingNow?H.GreetYaw:H.Heading;
        N.Heading+=FMath::Clamp(FMath::FindDeltaAngleDegrees(N.Heading,Aim),-148.f*Dt,148.f*Dt);
        N.Facing=FRotator(0.,N.Heading,0.).Vector();
        N.Stuck=N.Halt=N.BlockedTime=0.f;
        N.Speed=0.f;
        N.Rest=FMath::Frac(N.Rest+Dt*N.Motion/Rig.Idle.Duration);
        // A caller can arrive with a passing offset across the doorway.
        // Ease back toward the surveyed stop only when each step takes
        // the caller farther from the visitor. Keep the visit and its clock.
        bool StepAside=false;
        const FVector Gap=N.Location-Walker;
        if(H.Task==5&&!Evening&&!GreetingNow&&FMath::Abs(Gap.Z)<173.&&
            Gap.SizeSquared2D()<FMath::Square(119.)&&Gap.Dot(N.Offset)<0.)
        {
            const FVector P=FMath::VInterpConstantTo(N.Location,N.Base,Dt,80.f);
            const bool Occupied=Neighbours.ContainsByPredicate([&](const FNeighbour& Other)
            {
                return &Other!=&N&&FMath::Abs(Other.Location.Z-P.Z)<139.&&
                    FVector::DistSquared2D(P,Other.Footprint())<FMath::Square(48.+Other.ExtraRadius());
            });
            if(!Occupied)
            {
                const float Travel=FVector::Dist2D(P,N.Location);
                N.Walk=FMath::Frac(N.Walk+Travel/(Rig.Stride*N.Scale));
                N.Location=N.Last=P;
                N.Offset=P-N.Base;
                StepAside=true;
            }
        }
        N.WalkAlpha=StepAside?FMath::FInterpConstantTo(N.WalkAlpha,.68f,Dt,5.47f):
            FMath::Max(0.f,N.WalkAlpha-Dt*4.7f);
        N.LookPitch=FMath::FInterpTo(N.LookPitch,0.f,Dt,4.f);
        N.LookYaw=FMath::FInterpTo(N.LookYaw,0.f,Dt,4.f);
        if(!AtHome&&!GreetingNow)N.Pause=FMath::Max(0.f,N.Pause-Dt);
        if(AtHome)N.Pause=1.f;
        return;
    }
    Move(N,Walker,Evening,Dt);
}

void APassers::LookForNeighbour(AVisitor* Pawn,APlayerController* PC,ADistrictMode* Mode)
{
    Focus=INDEX_NONE;
    if(!Pawn||!PC||Mode->bFlying||Mode->bHelp||Mode->bMap||Mode->bOptions||Mode->Reading>=0||
        Mode->Trade.Active()||Mode->Trade.bInReach||Mode->bSignsHidden||Mode->Study.bOpen)return;
    const FVector Origin=Pawn->GetActorLocation();
    const FVector Eye=Origin+FVector(0,0,62.);
    const FVector View=PC->GetControlRotation().Vector().GetSafeNormal2D();
    float Score=268.f;
    for(int32 I=0;I<Neighbours.Num();++I)
    {
        auto& N=Neighbours[I];
        // A seller has a marked counter and its own queue. A passer-by,
        // child or working neighbour can answer without leaving a route.
        if(I==Seller||!N.CanAnswer(Mode->bNight,Mode->GroveCurfew))continue;
        const FVector Delta=N.Location-Origin;
        if(FMath::Abs(Delta.Z)>162.||Delta.SizeSquared2D()>FMath::Square(240.))continue;
        const float Cosine=Delta.GetSafeNormal2D().Dot(View);
        if(Cosine<.779f)continue;
        const float Cost=Delta.Size2D()+215.f*(1.f-Cosine)-(N.Voice?22.f:0.f);
        if(Cost>=Score)continue;
        FCollisionQueryParams Q(SCENE_QUERY_STAT(NeighbourSight),false,Pawn);
        Q.AddIgnoredActor(this);
        const auto Head=N.Location+FVector(0.,0.,(N.bSeated?122.:146.)*N.Scale);
        if(GetWorld()->LineTraceTestByChannel(Eye,Head,ECC_Visibility,Q))continue;
        Score=Cost;
        Focus=I;
    }
    if(Neighbours.IsValidIndex(Speaker))
    {
        const auto& N=Neighbours[Speaker];
        if(ReplyTime<=0.f||!N.CanAnswer(Mode->bNight,Mode->GroveCurfew)||
            FVector::DistSquared2D(Origin,N.Location)>FMath::Square(650.))EndGreeting();
    }
}

void APassers::EndGreeting()
{
    if(Neighbours.IsValidIndex(Speaker))
    {
        auto& N=Neighbours[Speaker];
        if(N.Voice||N.Home.Resident())N.Home.Speaking=0.f;
    }
    Speaker=INDEX_NONE;
    ReplyTime=0.f;
}

bool APassers::Greet(bool Pad,FName* Identity)
{
    if(Identity)*Identity=NAME_None;
    if(!Neighbours.IsValidIndex(Focus))return false;
    auto& N=Neighbours[Focus];
    const auto* Mode=GetWorld()->GetAuthGameMode<ADistrictMode>();
    if(!Mode||!N.CanAnswer(Mode->bNight,Mode->GroveCurfew)||!Rigs.IsValidIndex(N.Costume))return false;
    EndGreeting();
    Speaker=Focus;
    const int32 Visit=Greetings.FindOrAdd(Focus)++;
    bUsedPad=Pad;
    ReplyTime=4.6f;
    if(N.Voice)
    {
        N.bSecondLine=N.bNextLine;
        N.bNextLine=!N.bNextLine;
        if(Identity)*Identity=FName(SquareVoices[N.Voice-1].Name);
    }
    else
    {
        // Cache both languages now. Crossing a schedule stop or repainting
        // after P must not spend another line or change the subject.
        const auto* J=Mode->Journal.Get();
        for(bool PT:{false,true})
            (PT?ReplyPT:ReplyEN)=StreetLife::Reply(N,Rigs[N.Costume],Focus,Visit,PT,Mode->bNight,
                J?J->Stage:0,J?J->Path:0,Mode->Chapter?Mode->Chapter->State.Choice:0,Mode->IsFirstHill());
    }
    // Only these rigs use household talk animation. A porter, runner or
    // moving bread customer answers in motion on their own clock.
    if(N.Voice||N.Home.Resident())
    {
        N.Home.Speaking=ReplyTime;
        if(N.Voice&&N.Home.Blend<.001f)N.Home.Clock=0.f;
        N.NextPose=-1.f;
    }
    return true;
}

bool APassers::Greeting(FString& Label,FString& Answer,bool PT,bool& Pad) const
{
    const bool Talking=ReplyTime>0.f&&Neighbours.IsValidIndex(Speaker);
    const int32 Index=Talking?Speaker:Focus;
    if(!Neighbours.IsValidIndex(Index))return AgoraCaption(Label,Answer,PT,Pad);
    const auto& N=Neighbours[Index];
    const auto* Mode=GetWorld()->GetAuthGameMode<ADistrictMode>();
    if(!Mode||!N.CanAnswer(Mode->bNight,Mode->GroveCurfew)||!Rigs.IsValidIndex(N.Costume))
        return AgoraCaption(Label,Answer,PT,Pad);
    Answer.Reset();
    if(Talking)Pad=bUsedPad;
    if(N.Voice)
    {
        const auto& Line=SquareVoices[N.Voice-1];
        Label=Line.Name;
        if(Talking)Answer=N.bSecondLine?(PT?Line.Outra:Line.Again):(PT?Line.Primeira:Line.First);
    }
    else
    {
        const auto& Rig=Rigs[N.Costume];
        Label=StreetLife::Name(N,Rig,PT,Mode->IsFirstHill());
        if(Talking)Answer=PT?ReplyPT:ReplyEN;
    }
    return true;
}

bool APassers::StoryTarget(bool AtCounter,bool Evening,FVector& Above,bool& Person)const
{
    // Queries never spawn a figure. The baked route remains usable well
    // beyond the display radius. Prefer the person in the player's sights.
    int32 Best=AtCounter?Seller:INDEX_NONE;
    if(!AtCounter)
    {
        for(int32 I=0;I<Neighbours.Num();++I)
        {
            const auto& N=Neighbours[I];
            if(!N.Voice)continue;
            const FName Id(SquareVoices[N.Voice-1].Name);
            if(Id!="Anna"&&Id!="Leontios")continue;
            if(Best==INDEX_NONE||I==Focus||Id=="Anna")Best=I;
            if(I==Focus)break;
        }
    }
    if(!Neighbours.IsValidIndex(Best))return false;
    const auto& Target=Neighbours[Best];
    // Keep the seal just above the crown in a close first-person view.
    // Projecting a fixed extra half metre pushed it into the quest card.
    Above=Target.Location+FVector(0.,0.,(Target.bSeated?149.:179.)*Target.Scale+6.);
    Person=Target.bVisible&&!(Evening&&Target.bDay);
    return !Above.ContainsNaN();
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
    const bool Training=Mode&&Mode->Yard&&Mode->Yard->Active();
    const FVector Eye=Training?Mode->Yard->Eye:Mode?Mode->ReviewPosition(Visitor):Walker;
    const bool Frozen=Mode&&Mode->bFreeze;
    if(Neighbours.IsValidIndex(Speaker)&&!Frozen)
    {
        if(Mode&&Mode->Conversation)
            Neighbours[Speaker].Home.Speaking=ReplyTime=4.6f;
        else
        {
            ReplyTime=FMath::Max(0.f,ReplyTime-Dt);
            if(ReplyTime<=0.f)EndGreeting();
        }
    }
    const bool Active=!bStudy&&!Frozen;
    const float Fov=PC->PlayerCameraManager?PC->PlayerCameraManager->GetFOVAngle():82.f;
    const float Angle=FMath::Clamp(FMath::Tan(FMath::DegreesToRadians(.5f*Fov))/.869f,.29f,1.27f);
    if(!Frozen)Time+=Dt;
    if(!StableHorses.IsEmpty())TickStableHorses(Eye);
    if(Active)Market(Mode,Walker,Dt);
    if(Active)SquarePlay(Walker,Evening,Dt);
    if(Mode)StreetScene(Mode,Eye,Active?Dt:0.f);
    const bool Aerial=Mode&&Mode->AerialCrowd();
    if(Aerial)
    {
        const FVector Aim=(Mode->bFlying?Mode->FlyFacing:PC->GetControlRotation()).Vector();
        ExtendFlight(Eye,Aim,Fov,Evening);
    }
    const FNeighbour* Listener=Neighbours.IsValidIndex(Speaker)?&Neighbours[Speaker]:nullptr;
    int32 VisibleCount=0,LitCount=0,LocalHomes=0,LocalLane=0,LocalVault=0;
    for(auto& N:Neighbours)
    {
        // Group movement happens before the individual updates. Remember
        // the previous foot until all movement for this frame is complete.
        const int32 Heel=N.LastHeel;
        const float BeforeMove=N.Progress;
        const float PreviousPhase=N.Rest;
        if(Mode&&N.Part!=EStreetRole::Standard)
        {
            StreetPose(N,Mode,Walker,Active?Dt:0.f);
            if(!N.bAway)
            {
                if(N.Part==EStreetRole::Home)++LocalHomes;
                if(N.Part==EStreetRole::Lane)++LocalLane;
                if(N.Part==EStreetRole::Vault)++LocalVault;
                if((N.Spectral()&&!Evening&&Mode->GroveVeil<=0.f&&Mode->VigilVeil<=0.f)||
                   (N.Part==EStreetRole::Home&&Mode->GroveCurfew>6.95f))++GroveMistakes;
            }
        }
        else if(Active&&N.Expression==2)Work(N,Mode,Walker,Dt);
        else if(Active&&N.Home.Resident())
        {
            auto& H=N.Home;
            const bool Distant=FVector::DistSquared(Eye,N.Location)>FMath::Square(8200.);
            H.Elapsed+=FMath::Min(.12f,Dt);
            if(!Distant||Time>=H.NextTick||Evening!=H.bEvening)
            {
                // Background households keep walking while invisible.
                // One update per tenth of a second with staggered phases.
                Routine(N,Walker,Evening,H.Elapsed);
                H.NextTick=Time+.092f+.003f*(H.Seed%11);
                H.Elapsed=0.f;
            }
        }
        else if(Active&&N.Expression<3)Move(N,Walker,Evening,FMath::Min(.098f,Dt));
        if(Active&&(&N==Listener||N.Listening.Rise>0.f))
        {
            const auto& Rig=Rigs[N.Costume];
            if((N.Voice||N.StreetMotion.Ready())&&N.Part==EStreetRole::Standard&&!N.bSeated&&
               !N.bTorchBearer&&!N.WorkStation&&Rig.bListeningRig)
                StreetReply(N,Rig,Walker,&N==Listener,FMath::Min(Dt,.098f));
        }
        N.LastHeel=FMath::FloorToInt(2.f*N.Walk);
        const float Range=FVector::Dist(Eye,N.Location);
        if(!Aerial)N.bExtended=false;
        const bool Visible=!N.bAway&&(!Evening||!N.bDay)&&(N.bExtended||Range<(N.bVisible?7530.f:6930.f));
        if(N.Part==EStreetRole::Driver)
            Donkey.Tick(*this,N.Location,N.Heading,N.Scale,PackFeet,PackYaw,N.bLoaded,Visible,Active?Dt:0.f,Range);
        const bool Enter=Visible&&!N.bVisible;
        if(Enter&&!N.Body.IsValid())SpawnFigure(N);
        auto* Body=N.Body.Get();
        if(!Body)continue;
        if(Visible!=N.bVisible)
        {
            Body->SetVisibility(Visible);
            N.bVisible=Visible;
        }
        if(N.WorkStation==3||N.Voice==6)PortraitRange(N,Visible,Range,Range*Angle/N.Scale);
        const bool Close=Visible&&FVector::DistSquared(Walker,N.Location)<FMath::Square(520.)&&FMath::Abs(Walker.Z-N.Location.Z)<168.;
        if((Close||N.bSolid)&&!N.Spectral())BodySpace(N,Walker,Close);
        if(Visible&&N.Spectral()&&(Enter||FMath::Abs(N.Fade-N.LastFade)>.003f))
        {
            Body->SetCustomPrimitiveDataFloat(0,N.Fade);
            N.LastFade=N.Fade;
        }
        if(!Visible){Extinguish(N);continue;}
        const bool DistantShadow=Aerial&&Range>(N.bNoShadow?3760.f:4130.f);
        if(DistantShadow!=N.bNoShadow)
        {
            Body->SetCastShadow(!DistantShadow);
            N.bNoShadow=DistantShadow;
        }
        if(N.bTorchBearer&&N.bLit!=Evening)N.NextPose=-1.f;
        if(Range<2600.f)
        {
            const auto Job=Rigs[N.Costume].Occupation;
            if(Job==EQuayTrade::Cooper&&Range<582.f&&Active)
            {
                // Match contact and rebound in dockhands.cooper. Play at
                // most one tap per marker, independent of frame rate.
                for(float At:{.174f,.339f,.547f,.715f})
                    if(PreviousPhase<At&&N.Rest>=At)
                    {
                        ++Strikes;
                        if(Mode&&Mode->Acoustics)
                            Mode->Acoustics->Work(TEXT("Tap_wood"),N.Location+N.Facing*36.+FVector(0.,0.,88.),.284f);
                    }
            }
            if(bAudit)
            {
                if(Job==EQuayTrade::Sweeping)++BroomFrames;
                if(Job==EQuayTrade::Wool){++PorterFrames;PorterTravel+=FMath::Max(0.f,N.Progress-BeforeMove);}
                if(Job==EQuayTrade::Water){++JugFrames;JugTravel+=FMath::Max(0.f,N.Progress-BeforeMove);}
            }
        }
        if(Range<539.f&&N.WalkAlpha>.61f&&Heel!=N.LastHeel&&Mode&&Mode->Acoustics)
        {
            if(N.Spectral())Mode->Acoustics->Work(TEXT("GroveTread"),N.Location,.33f);
            else Mode->Acoustics->Other(N.Location,int32(&N-Neighbours.GetData())+Heel);
            if(N.Expression>=3&&N.Expression<=5)
            {
                ++RunnerSteps;
                const int32 First=int32(&N-Neighbours.GetData())-(N.Expression-3);
                for(auto& Game:Games)if(Game.First==First){++Game.Footfalls;break;}
            }
        }
        if(N.bLit)
        {
            ++LitCount;
            if(bAudit&&Range<2600.f)
            {
                ++StreetTorches;
                TorchTravel+=FMath::Max(0.f,N.Progress-BeforeMove);
            }
        }
        PeakTorches=FMath::Max(PeakTorches,LitCount);
        ++VisibleCount;
        const float Distance=N.bExtended?FMath::Max(3601.f,Range*Angle/N.Scale):Range*Angle/N.Scale;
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
            const float Gap=FVector::Dist2D(Walker,N.Footprint())-N.ExtraRadius();
            if(N.bSolid)Nearest=FMath::Min(Nearest,Gap);
            if(Gap<65.f&&N.Release<Time){++ClosePasses;N.Release=Time+2.1f;}
            if(Gap<42.f)++Contacts;
        }
    }
    GroveMaxHome=FMath::Max(GroveMaxHome,LocalHomes);
    GroveMaxStreet=FMath::Max(GroveMaxStreet,LocalLane);
    GroveMaxVault=FMath::Max(GroveMaxVault,LocalVault);
    if(Training&&HasVisitor())
    {
        // A street torch uses a separate mesh and light. The visitor's body
        // can move to the yard while the torch stays behind in the street.
        // Restore it on return via PlayVisitor and the saved hour choice.
        Extinguish(Traveller);
        if(Mode->Arrival&&!Mode->Arrival->Complete)
            Mode->Arrival->Pose(*this,*Mode->Yard,Dt);
        else
        {
            Mode->Yard->Pose(*this,Dt);
            if(Mode->Chapter&&Mode->Chapter->Active)Mode->Chapter->Pose(*this,*Mode->Yard,Dt);
        }
    }
    else if(Mode&&HasVisitor())PlayVisitor(Visitor,Mode,Dt);
    MaxVisible=FMath::Max(MaxVisible,VisibleCount);
    if(Scenic)TickScenic(Mode,PC,Eye,Fov,VisibleCount,Active?Dt:0.f,Aerial,Evening);
    if(bAudit)SampleCrowd(Mode,PC,Walker,Dt);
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
                const float D=FVector::Dist(N.Location,Other.Footprint())-Other.ExtraRadius();
                if(D<39.f)UE_LOG(LogTemp,Display,TEXT("REGIA crowd near %d %d (%.1f cm) t=%.1f"),I,J,D,Time);
            }
        }
    }
}

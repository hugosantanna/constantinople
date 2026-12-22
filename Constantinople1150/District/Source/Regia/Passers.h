#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Wool.h"
#include "QuayDay.h"
#include "FishPack.h"
#include "StreetMotion.h"
#include "Passers.generated.h"

class UPoseableMeshComponent;
class UPointLightComponent;
class UStaticMeshComponent;
class UStaticMesh;
class UCapsuleComponent;
class USkeletalMesh;
class AVisitor;
class ADistrictMode;
struct FRegiaTrack
{
    float Duration=0;
    int32 Keys=0;
    TArray<FTransform3f> Frames;
    FTransform3f At(float Phase,int32 Bones,int32 Index) const;
};
enum class EQuayTrade : uint8 { None, Cooper, Sweeping, Wool, Water };
// A costume may serve several routes. The task on a particular route
// (drill, hoist, household) takes precedence over the costume's trade.
enum class EStreetJob : uint8
{
    None, Mason, Surveyor, Foreman, Hauler, Rammer, Setter, Guard, Captain, Courier, SealKeeper, Silk
};
struct FRegiaRig
{
    EQuayTrade Occupation=EQuayTrade::None;
    bool bListeningRig=false;
    EStreetJob Job=EStreetJob::None;
    static EStreetJob JobFor(const FString& Asset);
    float Stride=0;
    int32 Joints=0,Head=INDEX_NONE,Neck=INDEX_NONE;
    int32 Drive=INDEX_NONE,Ripeness=INDEX_NONE,Proof=INDEX_NONE,Crust=INDEX_NONE;
    int32 Loaf=INDEX_NONE,Held=INDEX_NONE,AgoraJaw=INDEX_NONE,BasketLoad=INDEX_NONE;
    int32 WoolStart=INDEX_NONE,WoolAnchors[RegiaCloth::Anchors]{};
    FRegiaTrack Idle,Talk,Walk,Offer,Examine,SetDown,Work,Fetch;
};
struct FVisitStop
{
    int32 Activity=0;
    float Heading=0.f;
};

struct FHousehold
{
    FString Name;
    TMap<int32,FVisitStop> Stops;
    int32 Seed=0,Duty=0,Step=1,Task=0,Trips=0,AtWork=0,Visits=0;
    float Heading=0.f,Blend=0.f,Clock=0.f,Speaking=0.f,GreetYaw=0.f;
    float NextTick=0.f,Elapsed=0.f;
    bool bEvening=false,bIndoors=false;
    bool Resident()const{return !Name.IsEmpty();}
};

/** Optional, local assets. The generated costume is always complete. */
struct FRegiaPortrait
{
    FSoftObjectPath Blueprint,Expression;
    TArray<FSoftObjectPath> Frames,Finishes;
    TSharedPtr<struct FStreamableHandle> Loading;
    bool bSeller=false,bTraveller=false,bSynchronous=false,bRequested=false;
    const TCHAR* Label()const{return bTraveller?TEXT("traveller"):bSeller?TEXT("seller"):TEXT("cloth buyer");}
    void Prepare(bool AtCounter,bool Synchronous,bool Player=false);
    void Request();
    bool Ready() const;
};
// Values match the upper byte of city_cast.py's packed routes.
struct FNeighbour
{
    TWeakObjectPtr<UPoseableMeshComponent> Body;
    TWeakObjectPtr<class UChildActorComponent> Portrait;
    TWeakObjectPtr<class USkeletalMeshComponent> Face;
    TArray<TWeakObjectPtr<class UMaterialInstanceDynamic>> Collars;
    int32 PortraitLevel=INDEX_NONE;
    bool bExpression=false,bPortraitFailed=false,bGreeted=false;
    bool bPortraitVisible=false;
    int32 PreviewWait=0;
    float WelcomeTime=7.2f,Incline=0.f;
    FTransform PortraitOffset=FTransform::Identity;
    TWeakObjectPtr<UCapsuleComponent> Space;
    TWeakObjectPtr<UStaticMeshComponent> Brand;
    TWeakObjectPtr<UPointLightComponent> Firelight;
    bool bTorchBearer=false,bLit=false;
    float WallClearance=1.f;
    FVector Base=FVector::ZeroVector;
    FVector Facing=FVector::ForwardVector;
    FVector Location=FVector::ZeroVector;
    FVector Last=FVector::ZeroVector;
    FVector Offset=FVector::ZeroVector;
    FVector Detour=FVector::ZeroVector;
    FHousehold Home;
    FStreetMotion StreetMotion;
    // Visual response only. The dialogue timer can be renewed every frame.
    struct FListening
    {
        float Rise=0.f,Age=0.f,Clock=0.f,Yaw=0.f,Pitch=0.f,Interest=0.f;
    } Listening;
    TArray<FVector> Course;
    TArray<float> Wait;
    TArray<float> Margins;
    int32 Costume=0,Next=0,Expression=0;
    float ShortStep=0.f;
    uint8 WorkStation=0,Voice=0;
    bool bNextLine=false,bSecondLine=false;
    float WorkStart=0.f,InitialHeading=0.f;
    float Heading=0,Walk=0,Rest=0,WalkAlpha=0,Motion=1.f,Speed=0,Pause=0;
    float NextPose=0,Scale=1.f,Clearance=0,LookYaw=0,LookPitch=0,LookTime=0;
    float Halt=0,Release=0,BlockedTime=0;
    TArray<FVector> Bypass;
    int32 Rejoin=INDEX_NONE;
    float RetryAt=0.f;
    bool Yielding=false;
    float Until=0,Stuck=0,MaxStuck=0,Progress=0;
    int32 Level=-1,Requested=-1,LastHeel=0;
    bool bVisible=false,bDay=false,bSolid=false,bSeated=false;
    bool bExtended=false,bNoShadow=false;
    EStreetRole Part=EStreetRole::Standard;
    bool bAway=false,bLoaded=false;
    int32 Drop=INDEX_NONE;
    bool Spectral() const {return Part==EStreetRole::Lane||Part==EStreetRole::Vault||Part==EStreetRole::Vigil;}
    bool Debater() const {return Part==EStreetRole::Elder||Part==EStreetRole::Tutor;}
    bool CanAnswer(bool Night,float Curfew) const
    {
        if(!bVisible||bAway||(Night&&bDay)||Spectral())return false;
        if(Debater()||Part==EStreetRole::Listener)return false;
        return Part!=EStreetRole::Home||(!Night&&Curfew<=0.f);
    }
    float Jaw=0.f,Fade=0.f,LastFade=-1.f;
    TArray<float> Lengths;
    // The origin of the seated rig is over the bench. Include the knees
    // when steering, leaving space for a visitor to pass behind the seat.
    FVector Footprint()const {return bSeated?Location+Facing*25.:Location;}
    float ExtraRadius()const {return bSeated?14.8f:0.f;}
};

/** A small ensemble for the streets. Mesh assets and poses are generated
 * in the editor. No external files are required by the running game. */
UCLASS()
class APassers : public AActor
{
    GENERATED_BODY()
    friend struct FYardArms;
    friend struct FYardModelStage;
    friend struct FArrivalScribe;
    friend class UBoukoleonFleet;
    friend struct FRide;
    friend struct FEastWater;
    friend struct FValleyHomes;
public:
    APassers();
    UFUNCTION(BlueprintCallable, Category="Residents")
    int32 CastResidents(const TArray<USkeletalMesh*>& People,const FString& Motions,const FString& Routes);
    UFUNCTION(BlueprintCallable, Category="Residents")
    bool CastTrial(USkeletalMesh* Coat);
    UFUNCTION(BlueprintCallable, Category="Residents")
    int32 CastScenic(const FString& Courses);
    UFUNCTION(BlueprintCallable, Category="Residents")
    bool CastRiding(const FString& File);
    UFUNCTION(BlueprintCallable, Category="Residents")
    bool EquipTorches(UStaticMesh* Model,const TArray<int32>& Walkers);
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    FVector Guide(const FVector& Visitor,const FVector& Input) const;
    bool LandingClear(const FVector& Location,bool Evening) const;
    FString MotionReport() const;
    FIntVector GroveCensus() const;
    bool CheckShifts(const ADistrictMode& Mode,bool NightWalk) const;
    bool CheckBakehouses(const FVector& Home) const;
    void MarkCrowdStop(const FString& Label){if(bAudit)TraceStop=Label;}
    bool FlushCrowdTrace(const FString& Directory);
    void LookForNeighbour(AVisitor* Pawn,APlayerController* PC,ADistrictMode* Mode);
    bool Greet(bool Pad,FName* Identity=nullptr);
    void EndGreeting();
    bool StoryTarget(bool AtCounter,bool Evening,FVector& Above,bool& Person)const;
    bool Greeting(FString& Label,FString& Answer,bool PT,bool& Pad) const;
    bool Counter(FVector& Site,FVector& Forward) const;
    bool Ready() const;
    bool HasVisitor() const {return Rigs.IsValidIndex(Traveller.Costume);}
    float WalkingStride() const;
    double GripMiss=-1.;
    int32 GripPoses=0;
    double ClearCamera(const FVector& Pivot,const FVector& Target,double MaxReach) const;
    void ShowTraveller(bool Show,bool OutfitView=true);
    int32 StreetPieces()const;
    bool TorchInHand()const {return Traveller.bLit;}
    int32 OvenTrips=0,WindowTrips=0;
    float OvenTravel=0.f;
    bool bVisitorVisible=false;
    float HandoffGap=-1.f;
    int32 ClosePasses=0,Stalls=0,Contacts=0,Updates=0,MaxVisible=0;
    float Nearest=1000000.f;
private:
    UPROPERTY() TArray<TObjectPtr<USkeletalMesh>> Models;
    UPROPERTY() TObjectPtr<USkeletalMesh> TrialCostume;
    UPROPERTY() TArray<uint8> Animation;
    UPROPERTY() TArray<uint8> Visits;
    UPROPERTY() TArray<uint8> ScenicCourses;
    UPROPERTY() TArray<uint8> RidingData;
    // Retained by the Galata level. A mount is independent of the street cast
    // and must not shift the household animation or route indices.
    UPROPERTY(EditAnywhere, Category="Residents") TObjectPtr<USkeletalMesh> GalataHorse;
    TSharedPtr<struct FRegiaScenic> Scenic;
    struct FStableHorse
    {
        FTransform Site;
        TWeakObjectPtr<UPoseableMeshComponent> Body;
        int32 Model=INDEX_NONE;
        float Next=-1.f;
    };
    TArray<FStableHorse> StableHorses;
    void FindStableHorses();
    void TickStableHorses(const FVector& Eye);
    void StartScenic();
    void TickScenic(ADistrictMode* Mode,APlayerController* PC,const FVector& Eye,float Fov,
                    int32 Regular,float Dt,bool Aerial,bool Evening);
    FString ScenicReport() const;
    UPROPERTY() TObjectPtr<UStaticMesh> TorchMesh;
    UPROPERTY() TArray<int32> Watch;
    void Extinguish(FNeighbour& N);
    void CarryTorch(FNeighbour& N,bool Player,float Dt);
    int32 TorchFrames=0,StreetTorches=0,PeakTorches=0;
    double TorchMiss=0.,TorchTravel=0.;
    int32 Strikes=0,BroomFrames=0,PorterFrames=0,JugFrames=0;
    double PorterTravel=0.,JugTravel=0.;
    TArray<FNeighbour> Neighbours;
    void StreetScene(ADistrictMode* Mode,const FVector& Eye,float Dt);
    void StreetPose(FNeighbour& N,ADistrictMode* Mode,const FVector& Walker,float Dt);
    bool AgoraCaption(FString& Label,FString& Answer,bool PT,bool& Pad) const;
    int32 AgoraLine=0,AgoraCount=0,PracticeHits=0;
    float AgoraTime=-.38f,LastParry=0.f;
    bool bListening=false,bAgoraPT=false;
    TWeakObjectPtr<class UAudioComponent> AgoraAudio;
    int32 GroveMaxHome=0,GroveMaxStreet=0,GroveMaxVault=0,GroveMistakes=0;
    TArray<FRegiaRig> Rigs;
    FFishPack Donkey;
    FVector PackFeet=FVector::ZeroVector;
    float PackYaw=0.f;
    FNeighbour Traveller;
    TSharedPtr<struct FStreetKit> StreetKit;
    FName CarryKind;
    float CarryBlend=0.f,TorchAside=0.f;
    FVector CarryCenter=FVector::ZeroVector,CarryExtent=FVector::ZeroVector;
    FRotator CarryFacing=FRotator::ZeroRotator;
    void PoseCarry(UPoseableMeshComponent* Figure,const FRegiaRig& Rig,
                   const FTransform& Carrier,AVisitor* Pawn,bool Holding);
    UPROPERTY(Transient) TObjectPtr<UPointLightComponent> TravellerBounce;
    float BouncePower=0.f;
    void BounceOnWool(AVisitor* Pawn,ADistrictMode* Mode,float Dt);
    RegiaCloth::Mantle Wool;
    FTransform WoolLast=FTransform::Identity;
    int32 WoolFrames=0;
    float NextRoofTest=0.f,WoolExcursion=0.f;
    bool bWoolOutside=false;
    void Drape(UPoseableMeshComponent* Figure,const FTransform& Carrier,const FRegiaRig& Rig,float Dt,float Run);
    int32 Seller=INDEX_NONE,Buyer=INDEX_NONE;
    float Sale=0.f,Window=0.f,WindowWait=0.f;
    bool bAtWindow=false,bLeaving=false;
    float Time=0.f,NextCheck=0.f;
    void PlayVisitor(AVisitor* Pawn,ADistrictMode* Mode,float Dt);
    void Market(ADistrictMode* Mode,const FVector& Eye,float Dt);
    bool PlaceWorker(FNeighbour& N,const FVector& Eye,float T,bool Trip,bool CheckSpace);
    void Work(FNeighbour& N,ADistrictMode* Mode,const FVector& Eye,float Dt);
    bool Decode();
    void SpawnFigure(FNeighbour& Person);
    FRegiaPortrait CounterLook,LaneLook,TravellerLook;
    int32 PortraitDelayFrames=0,CounterShows=0,LaneShows=0;
    int32 WaitingPoses=0,MissingPoses=0;
    void RemovePortrait(FNeighbour& N);
    void PreparePortraits();
    void DressPortrait(FNeighbour& N,const FRegiaPortrait& Set);
    void PortraitRange(FNeighbour& N,bool Visible,float Range,float Distance);
    void PosePortrait(FNeighbour& N);
    void Pose(FNeighbour& Person,float Distance);
    void BodySpace(FNeighbour& Person,const FVector& Visitor,bool Enable);
    void Move(FNeighbour& Person,const FVector& Eye,bool Evening,float Delta);
    // A local diversion never drops a task from the timetable. Offsets in
    // the baked footpath are centimetres, like the regular route samples.
    struct FStreetFloor
    {
        int32 Width=0,Height=0,Offset=0;
        float X=0.f,Y=0.f,Step=0.f,Datum=0.f;
    };
    TArray<FStreetFloor> Floors;
    bool FindPassingRoute(FNeighbour& N,const FVector& Walker,bool Evening);
    void FollowPassingRoute(FNeighbour& N,const FVector& Walker,bool Evening,float Dt);
    bool bStudy=false,bAudit=false;
    void ExtendFlight(const FVector& Eye,const FVector& Aim,float Fov,bool Evening);
    void SampleCrowd(ADistrictMode* Mode,APlayerController* PC,const FVector& Walker,float Dt);
    FString TraceStop,TraceBuffer;
    float TraceClock=0.f,NextTrace=0.f;
    bool bTraceStarted=false,bTraceFailed=false;
    int32 Focus=INDEX_NONE,Speaker=INDEX_NONE;
    TMap<int32,int32> Greetings;
    FString ReplyEN,ReplyPT;
    float ReplyTime=0.f;
    bool bUsedPad=false;
    void Routine(FNeighbour& N,const FVector& Walker,bool Evening,float Dt);
    void Arrive(FNeighbour& N);
    // One turn and cooldown per courtyard. Only the well track crosses
    // the raised repairs along the old shop fronts.
    struct FTagGame
    {
        int32 First=0,Pursuer=0,Handovers=0,Footfalls=0;
        float NextChase=0.f;
    };
    TArray<FTagGame> Games;
    int32 RunnerSteps=0;
    void Chase(FTagGame& Game,const FVector& Walker,float Dt);
    void SquarePlay(const FVector& Walker,bool Evening,float Dt);
};

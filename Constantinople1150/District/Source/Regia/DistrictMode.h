#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "LightStudy.h"
#include "LivingSky.h"
#include "VisitorTitles.h"
#include "DistrictMode.generated.h"

class UCameraComponent;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class URegiaAcoustics;
class ARegiaProps;
class APointLight;
class APassers;
class UTexture2D;
struct FYard;
struct FYardJournal;
struct FArrival;
struct FHillInterior;
struct FHillCampaign;
struct FChapterRun;
struct FRegiaPause;
struct FStreetTalk;
struct FYardVisit;

enum class ETrade : uint8 { Free,Waiting,Approach,Exchange,Receive,Examine,Raise,Stow,Eat,Withdraw };
struct FRegiaTrade
{
    ETrade State=ETrade::Free;
    int32 Coins=3,Orders=0,Meals=0;
    bool bBread=false,bInReach=false,bPad=false;
    float Clock=0.f,Phase=0.f,Engage=0.f,Grip=0.f,Tilt=0.f,Turn=0.f;
    float Close=0.f,Reminder=0.f,Hold=0.f,Miss=0.f;
    float ReturnFov=82.f;
    float BackFrom=0.f,BackHands=0.f,BackLook=0.f;
    FRotator BackAngle=FRotator::ZeroRotator;
    static constexpr float Greeting=.94f;
    // Ease eye contact into the payment, keeping the loaf visible
    // from the moment the seller reaches for it.
    float LookUp() const
    {
        if(State==ETrade::Approach)return 1.f;
        if(State==ETrade::Exchange)return 1.f-FMath::SmoothStep(Greeting-.12f,Greeting+.57f,Clock);
        if(State==ETrade::Withdraw)return BackLook;
        return 0.f;
    }
    FVector Stand=FVector::ZeroVector,From=FVector::ZeroVector;
    FRotator Facing=FRotator::ZeroRotator,Original=FRotator::ZeroRotator;
    bool Active() const {return State!=ETrade::Free;}
    bool Selling() const {return State==ETrade::Approach||State==ETrade::Exchange||State==ETrade::Receive||State==ETrade::Withdraw;}
    bool HideStock() const {return State==ETrade::Receive||((State==ETrade::Exchange||State==ETrade::Withdraw)&&Phase>.57f);}
    void Start(ETrade Next){State=Next;Clock=0.f;}
};
struct FRegiaInput
{
    bool Use=false,Back=false,Bag=false,Eat=false,Pad=false;
    float X=0.f,Y=0.f;
};

namespace RegiaGuide
{
    // District centimetres. Sea level is -3420. Keep landing traces and
    // fall recovery below the lowest walking surface at the timber pier.
    inline constexpr double BelowShore=-3820.;
    enum class ENotice : uint8 { Saved,Restored,Empty,Stand,Blocked,WriteFailed,Reset,Obsolete,GearTemporary,Count };
    enum class EOptionsWrite : uint8 { Idle,Saved,Failed };
    enum ESetting : uint8 { Lens,Speed,Brightness,Volume,Scale,Sharpen,Limit,SettingCount };
    struct FPreferences
    {
        int32 Values[SettingCount]={3,3,5,10,6,4,4};
        int32 Row=0;
        int32 MousePercent=100;
        bool InvertMouse=false;
        float MouseScale()const{return MousePercent*.01f;}
        float VerticalMouseScale()const{return InvertMouse?-MouseScale():MouseScale();}
        int32 Count(int32 Index) const;
        float Get(int32 Index) const;
        void Change(int32 Direction);
    };
}

UCLASS()
class AVisitor : public ACharacter
{
    GENERATED_BODY()
public:
    AVisitor();
    virtual void CalcCamera(float DeltaTime,FMinimalViewInfo& Out) override;
    bool bShoulder=true,bFocus=false,bBody=true,bResetCamera=true;
    int32 FocusStep=0;
    void InspectLens(bool Hold,int32 Wheel,bool Cycle,float DefaultAngle,float Dt);
    float Arm=0.f,Lateral=0.f,PreviousArm=0.f,SmoothHeight=0.f,Clearance=0.f;
    float Yaw=0.f,Gait=.25f,Walking=0.f,Running=0.f,Breath=0.f,Floor=0.f;
    FVector Feet=FVector::ZeroVector;
    FVector PreviousPivot=FVector::ZeroVector,PreviousStem=FVector::ZeroVector;
    bool bHadReach=false;
    float ApproachLength=0.f,LastClose=0.f,MaxEngageStep=0.f;
    FVector LastLens=FVector::ZeroVector;
    float CarryView=0.f;
    int32 Obstructions=0,WallSwitches=0,EyeFrames=0,ChaseFrames=0;
    float CameraSnap=0.f;
    double ShortestArm=9999.;
    void PoseVisitor(class ADistrictMode* Mode,float Dt,float Delta,bool Grounded);
    UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Sight;
};

struct FWaypoint
{
    FVector Point;
    FRotator Rotation;
    FString Label;
    float Pause;
    bool Teleport;
    bool Dusk;
    bool Late=false;
    float Fov=82.f;
};

UCLASS()
class ADistrictMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ADistrictMode();
    TSharedPtr<FYard> Yard;
    TSharedPtr<FYardJournal> Journal;
    TSharedPtr<FArrival> Arrival;
    TSharedPtr<struct FRide> Ride;
    friend struct FRide;
    TSharedPtr<FChapterRun> Chapter;
    TSharedPtr<FHillInterior> RoomVisit;
    TSharedPtr<struct FRegiaDoors> Hinges;
    TSharedPtr<struct FVintner> Vintage;
    TSharedPtr<struct FEastWater> EastWater;
    TSharedPtr<FHillCampaign> HillCampaign;
    friend struct FHillInterior;
    friend struct FHillCampaign;
    friend struct FDelveDoor;
    TSharedPtr<struct FCryptResident> CryptHome;
    friend struct FCryptResident;
    friend struct FDaphneVisit;
    friend struct FRegiaDoors;
    friend struct FEastWater;
    bool BelowHill() const;
    friend struct FChapterRun;
    TSharedPtr<FRegiaPause> PauseMenu;
    TSharedPtr<FStreetTalk> Conversation;
    friend struct FRegiaPause;
    TMap<FName,FName> StreetGear;
    TSharedPtr<FYardVisit> SessionOutfit;
    void PrepareArrival();
    bool StepArrival(AVisitor* V,APlayerController* PC,float Dt);
    void RecordArrival(AVisitor* V,APlayerController* PC);
    void YardFilm(FName Shot,int32 Frame,AVisitor* V,APlayerController* PC);
    bool RecordYard(AVisitor* V,APlayerController* PC,float Dt);
    FName FilmShot;
    int32 FilmFrame=-120,FilmLength=0,FilmStep=1;
    TSet<int32> FilmSamples;
    FString FilmFolder,FilmNotes;
    bool bFilm=false,bOpenYard=false;
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    void SetLight(bool Evening);
    void SetStreetHour(bool Evening,bool Late);
    void ChangeHour(bool Hold);
    bool ByBed(const AVisitor& Visitor)const;
    void SleepAtHome(AVisitor& Visitor);
    void AdvanceHour(float Delta);
    void RefreshStreetLighting();
    bool CheckStreetClock();
    FLivingSky Celestial;
    void SetStreetActivity(bool Evening,bool Late);
    void StartSky();
    void ChangeSkySpeed();
    void SeekSky(double Seconds,bool Jump=true);
    void IlluminateSky();
    void SkyDesk();
    bool CheckSky();
    bool CaptureSky(const FWaypoint& Point);
    FLightStudy Study;
    float LightValue(FLightStudy::EField Key)const;
    float SkyDusk=0.f,HourSeconds=0.f,HourNotice=0.f;
    bool bLateNight=false,bHoldTime=false;
    // Real seconds, independent of the sky playback rate.
    float GroveCurfew=0.f,GroveDark=0.f,GroveVeil=0.f;
    float VigilDark=0.f,VigilVeil=0.f;
    bool bAbbeyVigil=false;
    float CrewClock=0.f,PracticeClock=0.f;
    // -1 follows dusk and dawn. A manual choice lasts to the next change
    // of daylight, including the intervening late part of the night.
    int8 TorchChoice=-1;
    bool WantsTorch() const {return TorchChoice<0?bNight:TorchChoice!=0;}
    bool UseStudy(AVisitor* V,APlayerController* PC,float Dt);
    void Grade(AVisitor* V,float Dt);
    void SetDaylight(bool Evening);
    bool TestStudy();
    int32 StudyChecks=0;
    int32 Area=INDEX_NONE,PendingArea=INDEX_NONE,Nearby=INDEX_NONE,Reading=INDEX_NONE;
    float AreaDwell=0.f;
    FVisitorTitles Titles;
    bool bTitleSurface=false;
    TSet<FString> SeenLandmarks;
    FString DiscoveryFile;
    void LoadDiscoveries();
    void SaveDiscoveries() const;
    bool bEntryChecked=false;
    FString DiscoveryAudit;
    bool bSignsHidden=false;
    static constexpr int32 Relic=1000;
    static FVector RelicFocus(){return FVector(3390.,0.,191.1);}
    float RelicView=0.f;
    int32 ReadChecks=0;
    bool CheckedAreaRun() const;
    void FindSite(AVisitor* V,APlayerController* PC,float Dt);
    bool UsePlaque(AVisitor* V,bool Open,bool Close,bool Pad);
    bool PlaqueInput(AVisitor* V,APlayerController* PC);
    bool bInspect=false,bPortuguese=false,bHelp=false,bSources=false,bPhotograph=false,bNight=false;
    bool bPreviewUI=false;
    // Only the disputed or extensively reconstructed compositions change.
    // Leave the gold ground, relief, arch and adjacent glass untouched.
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> UncertainGlass;
    bool bShowInferred=true;
    float GlassNotice=0.f;
    bool GlassSetting(bool Show);
    float ProofTime=-1.f;
    FRegiaTrade Trade;
    bool bAvatarTest=false;
    int32 StepCount=0;
    void RecordFootstep(AVisitor* V,float Speed);
    bool bEyeProof=false;
    bool bMap=false;
    // Galata is a set of views. No visitor or flight state is replaced.
    int32 GalataIndex=INDEX_NONE;
    bool bLaterTower=true;
    bool bBarrierUp=false,bBarrierReady=false;
    double BarrierPhase=0.;
    TWeakObjectPtr<AActor> LaterTower;
    FVector GalataEye=FVector::ZeroVector,GalataPark=FVector::ZeroVector;
    FRotator GalataFacing=FRotator::ZeroRotator,GalataHeading=FRotator::ZeroRotator;
    float GalataFov=82.f;
    bool bOptions=false,bOptionsPad=false;
    uint8 MouseOption=0;
    RegiaGuide::EOptionsWrite OptionsWrite=RegiaGuide::EOptionsWrite::Idle;
    RegiaGuide::FPreferences Preferences;
    RegiaGuide::ENotice Message=RegiaGuide::ENotice::Empty;
    float NoticeSeconds=0.f;
    float ArrivalFade=0;
    int32 MapIndex=0;
    bool bMapPad=false;
    TWeakObjectPtr<APassers> Pedestrians;
    UPROPERTY() TObjectPtr<URegiaAcoustics> Acoustics;
    TWeakObjectPtr<ARegiaProps> Market;
    static constexpr int32 ReviewBuild=89;
    bool IsFirstHill() const{return bFirstHill;}
    bool IsManganaHome() const{return bManganaHome;}
    bool IsMilionWalk() const{return TourStart==TEXT("Milion");}
    static constexpr float MilionIntroSeconds=7.f;
    FString LocalFile(const TCHAR* Name) const;
    bool bFlying=false,bFlyCollide=false,bFreeze=false,bFast=false;
    FVector FlyVelocity=FVector::ZeroVector;
    FVector FlyEye=FVector::ZeroVector,Parked=FVector::ZeroVector;
    FRotator FlyFacing=FRotator::ZeroRotator,ParkView=FRotator::ZeroRotator;
    float FlySpeed=5.f,FlyFov=82.f,FlightNotice=0.f;
    int32 FlyStatus=0;
    FVector ReviewPosition(const AActor* V)const{return GalataIndex>=0?GalataEye:(bFlying?FlyEye:V->GetActorLocation());}
    // Preserve the wheel setting when releasing Shift. The camera moves
    // in metres per second. This boost has no effect on the avatar.
    float ReviewSpeed()const{return bFast?FMath::Clamp(20.f*FlySpeed,50.f,240.f):FlySpeed;}
    void DescribeView(APlayerController* PC);
    bool AerialCrowd() const;
    const FString& ReviewDirectory() const {return CaptureDir;}
    float Intro=0;
    FString Place;
    FString Detail;
private:
    TArray<TWeakObjectPtr<APointLight>> Lamps;
    TArray<float> LampOutputs;
    enum class ELampUse : uint8 { Oil, Vesper, House, Door };
    TArray<ELampUse> LampUses;
    float LampScale(ELampUse Use)const;
    TArray<TWeakObjectPtr<AActor>> Wicks,HouseGlows,DoorWicks;
    TArray<TWeakObjectPtr<APointLight>> WindowLights;
    TArray<float> DaylightOutputs;
    TArray<uint8> ShopLights;
    TArray<TWeakObjectPtr<AActor>> Guides;
    float NextLightUpdate=0.f;
    TArray<FWaypoint> Route;
    bool bBenchmark=false;
    void SampleFrame(AVisitor* V,float Dt);
    FString SampleCSV;
    double LastSample=0,SampleMemoryAt=0;
    double VRAM=0,Budget=0,Streamed=0,NonStreamed=0,Pool=0,Resident=0;
    int32 Wanting=0;
    FVector Last=FVector::ZeroVector;
    int32 ShadowHeight=0;
    bool bInitial=true,bApproach=false;
    int32 Leg=0;
    int32 TradeCheck=0;
    float TradeSeconds=0.f;
    FString TradeAudit;
    double LastProof=0.;
    float FilmStart=-1.f;
    void Depart(AVisitor* V,APlayerController* PC);
    void ReturnFromFlight(AVisitor* V,APlayerController* PC);
    bool Land(AVisitor* V,APlayerController* PC);
    void FlyStep(AVisitor* V,const FVector& Axes,float Dt);
    void FlyInput(AVisitor* V,APlayerController* PC,float Dt);
    void FlyAdjust(int32 Steps);
    void FlightCheck(AVisitor* V,APlayerController* PC,float Dt);
    void GalataView(AVisitor* V,APlayerController* PC,int32 View);
    void GalataInput(AVisitor* V,APlayerController* PC);
    void GalataTower(bool Visible);
    TWeakObjectPtr<AActor> ChainStage,ChainDrum;
    TWeakObjectPtr<UInstancedStaticMeshComponent> ChainPairs;
    FQuat DrumRest=FQuat::Identity;
    TArray<FTransform> ChainPose;
    double SlackLength=0.,ChainCentre=0.,DrumAngle=0.;
    int32 ChainCalls=0;
    struct FStreetMovingPart
    {
        TWeakObjectPtr<AActor> Owner;
        FTransform Origin;
        float Lag=0.f;
        uint8 Kind=0;
        bool bLatched=false;
    };
    TArray<FStreetMovingPart> StreetParts;
    TArray<TWeakObjectPtr<class ULocalFogVolumeComponent>> GroveMist;
    int32 GroveDoors=0,GroveClosed=0,GroveReopened=0,GrovePeak=0;
    int32 HillShutters=0,HillPeak=0,HillReopened=0,HillClosed=0;
    bool bSawGroveArea=false,bSawCryptArea=false;
    float MistLevel=-1.f;
    bool bFirstHill=false,bHippodromeStart=false;
    bool bManganaHome=false,bHillTour=false;
    bool bSophiaStart=false,bGeorgeStart=false;
    FString TourStart;
    bool StartLandmarkVisit(AVisitor* V,APlayerController* PC);
    bool StartAtHome(AVisitor* V,APlayerController* PC);
    void ClampHillFlight();
    bool VisitHippodrome(AVisitor* V,APlayerController* PC);
    bool bGroveReturn=false,bGrovePier=false,bGroveStart=false;
    FVector GroveReturnSpot=FVector::ZeroVector;
    FRotator GroveReturnAim=FRotator::ZeroRotator;
    bool IsGroveReview() const;
    void PrepareGrove();
    bool StartGroveVisit(AVisitor* V,APlayerController* PC);
    bool CheckGroveVisit(AVisitor* V,APlayerController* PC,const FVector& StartPoint);
    void StepGrove(float Delta,const FVector& Eye);
    bool VisitGrove(AVisitor* V,APlayerController* PC,bool Pier=false,bool Return=false);
    void PrepareBarrier();
    void PullBarrier(AVisitor* V,APlayerController* PC);
    void StepBarrier(float Dt);
    bool PoseBarrier();
    bool CheckBarrier(const FString& Label);
    void GalataCheck(AVisitor* V,APlayerController* PC,float Dt);
    void Photograph();
    FString ViewFile;
    bool bViewPending=false;
    int32 FlightChecks=0;
    void WalkFilm(AVisitor* V,APlayerController* PC,float Dt);
    void TestPottery(AVisitor* V,APlayerController* PC,float Dt);
    void TestSea(AVisitor* V,APlayerController* PC,float Dt);
    void TestTrade(AVisitor* V,APlayerController* PC,float Dt);
    bool Deal(AVisitor* V,APlayerController* PC,float Dt,const FRegiaInput& Input,bool OfferConversation=false);
    bool SpeakTo(FName Who,AVisitor& Visitor,APlayerController& PC,bool Pad);
    void Converse(AVisitor& Visitor,APlayerController& PC,float Dt);
    bool CounterInput(AVisitor* V,APlayerController* PC,float Dt);
    int32 ProofFrame=0;
    float Time=0,Wait=0,Distance=0,Stall=0;
    float LostGround=0,MaxAirborne=0,MaximumFloorError=0;
    double Travelled=0,BestDistance=0;
    FString CaptureDir,Test;
    bool bTestTravel=false;
    bool bBookmarkTest=false,bInBackground=false,bSkipMouse=false,bCursorVisible=false;
    int32 BookmarksChecked=0;
    FVector2D PreviousCursor=FVector2D(-1.,-1.);
    void UpdateCursor(APlayerController* PC);
    void Notify(RegiaGuide::ENotice Which);
    void ApplyPreferences(AVisitor* V);
    bool SavePreferences();
    bool LoadPreferences();
    bool TestPreferences(AVisitor* V);
    bool SaveSpot(AVisitor* V,APlayerController* PC);
    bool RestoreSpot(AVisitor* V,APlayerController* PC);
    bool FindLanding(AVisitor* V,const FVector& Base,bool Evening,FVector& Foot,double MaxRadius) const;
    bool UseGuide(AVisitor* V,APlayerController* PC);
    bool Visit(AVisitor* V,APlayerController* PC,int32 Index);
    void Move(AVisitor* V,APlayerController* PC,float Dt);
    void Inspect(AVisitor* V,APlayerController* PC,float Dt);
    void ResetVisitor(AVisitor* V,APlayerController* PC);
    void Go(AVisitor* V,APlayerController* PC,FVector Location,FRotator Rotation);
    void Finish(bool bOK,const FString& Comment);
};

UCLASS()
class ADistrictHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void BeginPlay() override;
    virtual void DrawHUD() override;
private:
    UPROPERTY() TArray<TObjectPtr<UTexture2D>> Papers;
    UPROPERTY() TArray<TObjectPtr<UTexture2D>> AbbeyPlans;
    bool DrawGuide(ADistrictMode* Mode,const FString& PrimaryAction);
    void DayName(const FLivingSky& Clock,float X,float MidY,float Height,float Width,float Alpha);
    void WeekStrip(const FLivingSky& Clock,float X,float MidY,float Height,float Width,float Alpha);
    void DrawStudy(ADistrictMode* Mode);
    void ActionHint(const FString& Text);
    void DrawFlight(ADistrictMode* Mode);
    void DrawLocation(ADistrictMode* Mode);
};

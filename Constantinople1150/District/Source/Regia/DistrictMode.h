#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "DistrictMode.generated.h"

class UCameraComponent;
class URegiaAcoustics;
class APointLight;
class APassers;
class UTexture2D;

namespace RegiaGuide
{
    enum class ENotice : uint8 { Saved,Restored,Empty,Stand,Blocked,WriteFailed,Reset,Obsolete,Count };
    enum ESetting : uint8 { Lens,Speed,Brightness,Volume,Scale,Sharpen,Limit,SettingCount };
    struct FPreferences
    {
        int32 Values[SettingCount]={3,3,5,10,6,4,4};
        int32 Row=0;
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
    float Fov=82.f;
};

UCLASS()
class ADistrictMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ADistrictMode();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    void SetLight(bool Evening);
    bool bInspect=false,bPortuguese=false,bHelp=false,bPhotograph=false,bNight=false;
    bool bPreviewUI=false;
    float ProofTime=-1.f;
    bool bMap=false;
    bool bOptions=false;
    RegiaGuide::FPreferences Preferences;
    RegiaGuide::ENotice Message=RegiaGuide::ENotice::Empty;
    float NoticeSeconds=0.f;
    float ArrivalFade=0;
    int32 MapIndex=0;
    bool bMapPad=false;
    TWeakObjectPtr<APassers> Pedestrians;
    UPROPERTY() TObjectPtr<URegiaAcoustics> Acoustics;
    float Intro=0;
    FString Place;
    FString Detail;
private:
    TArray<TWeakObjectPtr<APointLight>> Lamps;
    TArray<float> LampOutputs;
    TArray<uint8> DuskOnly;
    TArray<TWeakObjectPtr<AActor>> Wicks;
    TArray<TWeakObjectPtr<APointLight>> WindowLights;
    TArray<float> DaylightOutputs;
    float NextLightUpdate=0.f;
    TArray<FWaypoint> Route;
    bool bBenchmark=false;
    void SampleFrame(AVisitor* V,float Dt);
    FString SampleCSV;
    double LastSample=0,SampleMemoryAt=0;
    double VRAM=0,Budget=0,Streamed=0,NonStreamed=0,Pool=0,Resident=0;
    int32 Wanting=0;
    FVector Last=FVector::ZeroVector;
    bool bInitial=true,bApproach=false;
    int32 StepCount=0,Leg=0;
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
    FString LocalFile(const TCHAR* Name) const;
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
    bool DrawGuide(ADistrictMode* Mode);
};

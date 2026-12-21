#pragma once
#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "EastSounds.h"
#include "Acoustics.generated.h"

class USoundWave;
class UAudioComponent;
class USoundAttenuation;
class ADistrictMode;

struct FRegiaEmitter
{
    FName Name;
    FVector Location;
    float Range=0,BaseGain=0,Pitch=1,Next=0;
    bool bRepeat=false,bDay=false,bBasin=false,bDaphne=false;
    TWeakObjectPtr<UAudioComponent> Voice;
};

// All sounds are local cooked assets. The test recording is the sum of
// this Unreal world's sound output. There is no microphone or system input.
UCLASS()
class URegiaAcoustics : public UObject
{
    GENERATED_BODY()
public:
    void Open(ADistrictMode* Owner,bool Test,bool Capture);
    void Listen(const FVector& Listener,float Dt,bool Night);
    void Foot(const FVector& Location,float Speed,int32 Step);
    void Hoof(const FVector& P,int32 Leg,float Trot,int32 Count);
    void Other(const FVector& Location,int32 Index);
    void Work(FName Cue,const FVector& Location,float Volume);
    void Temple(FName Cue,const FVector& Location,float Volume);
    UAudioComponent* Say(FName Cue,const FVector& Location);
    void Windlass(FName Cue,float Gain,float Pitch);
    void DiscoverPlace();
    void Close(const FString& Folder);
    FString Report() const;
    bool HasTempleCues() const;
    int32 Count() const {return Sounds.Num();}
    bool IsEnabled() const {return bActive;}
    int32 WaterImpacts() const {return SplashCount;}
    int32 Discoveries() const {return DiscoveryCount;}
private:
    friend struct FEastSounds;
    FEastSounds East;
    UPROPERTY() TObjectPtr<ADistrictMode> Mode;
    UPROPERTY() TMap<FName,TObjectPtr<USoundWave>> Sounds;
    UPROPERTY() TObjectPtr<USoundAttenuation> Near;
    UPROPERTY() TObjectPtr<USoundAttenuation> Lane;
    UPROPERTY() TObjectPtr<USoundAttenuation> Court;
    UPROPERTY() TObjectPtr<USoundAttenuation> Skyline;
    UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Beds;
    TArray<FRegiaEmitter> Sources;
    FRandomStream Dice{451150};
    FVector LastEye=FVector::ZeroVector;
    float Time=0,NextMix=0,Day=1,Vault=0,Interior=0;
    int32 LastSole[4]={-1,-1,-1,-1},OlderSole[4]={-1,-1,-1,-1};
    int32 Kind=0,Peak=0,Nearby=0,Events=0,Footprints[4]={};
    int32 SplashCount=0,DiscoveryCount=0;
    FString SplashAudit;
    bool bActive=false,bRecord=false;
    void Place(FName Name,FVector Metres,float Range,float Gain,bool DayOnly,bool Loop,float Delay=0.f,float Pitch=1.f);
    USoundAttenuation* Attenuate(float Inner,float Falloff);
    int32 Classify(const FVector& P);
    float Level[4]={};
    float AllowOther=0;
    USoundWave* Wave(const FName& Key) const;
};

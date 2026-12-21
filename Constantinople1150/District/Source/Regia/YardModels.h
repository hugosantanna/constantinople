#pragma once

#include "Yard.h"
#include "DelveStride.h"

struct FYardModelStage;

// Only -RegiaModels and its isolated TestModels walk enter this view.
// A take samples the real game clock. The rendered rig is driven from those
// samples, never from the visitor's profile or the machine's refresh rate.
struct FYardModels
{
    static constexpr int32 Hz=120;
    enum class ERole : uint8 { Player,Trainer,Hunt,Awake,Dead,Resident };
    enum class EPanel : uint8 { None,Actors,Motions,Weapons,Help,Quit };
    struct FChoice
    {
        FName Id;
        FString EN,PT;
        int32 Frames=0;
        FString Name(bool Local)const{return Local?PT:EN;}
    };
    struct FSubject : FChoice
    {
        ERole Role;
        FName Rig;
        int32 Costume=INDEX_NONE;
        TArray<FChoice> Tracks;
    };
    struct FSample
    {
        FYardFighter Body;
        FDelveStride Step;
        FVector Other=FVector::ZeroVector;
        float Range=0;
        FName Threat;
    };

    FYard Test;
    FYardProfile Initial;
    TSharedPtr<FYardModelStage> Stage;
    TArray<FSubject> Subjects;
    TArray<FChoice> Clips,Weapons;
    TArray<FSample> Samples;
    TArray<int32> Contacts;
    int32 Subject=0,Clip=0,Weapon=0,Frame=0,Side=0,Take=0;
    bool Playing=true;
    float PoseError=0.f;
    float Fraction=0,Repeat=0;
    int32 RepeatKey=0,StickWeapon=0;
    int32 Speed=2;
    EPanel Panel=EPanel::None;
    int32 Row=0,Hover=INDEX_NONE,Drag=INDEX_NONE;
    FVector2D LastPointer{-1.,-1.},WalkPointer{-1.,-1.};
    float Orbit=0,Pitch=0,Zoom=1,Aspect=16.f/9.f;
    int32 Focus=0;
    bool Cut=true,Ready=false;
    FName Rendered;
    FString Mesh;
    int32 Posed=INDEX_NONE,Parts=0;
    FVector Detail=FVector::ZeroVector,Head=FVector::ZeroVector,Support=FVector::ZeroVector;
    FVector Probe=FVector::ZeroVector;

    void Start(FYard& Live);
    void Tick(FYard& Live,APlayerController& PC,float Dt);
    void Suspend();
    void Render(APassers& Cast,FYard& Live);
    bool Camera(FMinimalViewInfo& Out)const;
    void Draw(AHUD& HUD,UCanvas& Canvas,const FYard& Live)const;
    void Record(FYard& Live,APlayerController& PC,int32 Step,FString& Notes);
    bool OpenPose(const FString& Address);

    const FSubject& Actor()const{return Subjects[Subject];}
    FName Motion()const{return Clips[Clip].Id;}
    bool BossSequence()const;
    bool Person()const{return Actor().Role==ERole::Player||Actor().Role==ERole::Trainer;}
    bool Neighbour()const{return Actor().Role==ERole::Resident;}
    FName Held()const{return Weapons.IsValidIndex(Weapon)?Weapons[Weapon].Id:NAME_None;}
    int32 Last()const{return Samples.Num()-1;}
    float Rate()const;
    FString Code()const;
    FString Group(bool PT)const;
    FString Beat(bool PT)const;
    int32 Count()const;
    FChoice Entry(int32 Index)const;
    void Select(int32 Index,FName Preferred=NAME_None);
    void Refit(int32 Index);
    void Play(int32 Index);
    void Seek(int32 To);
    void ResetView();
    void Aim(FYard& Live);
    void Open(EPanel Page);
    void Choose(FYard& Live,APlayerController& PC,int32 Command);

private:
    bool CheckFrame(bool RepeatView);
    void Loadout();
    void Motions();
    void Rehearse();
    void Hunt();
    void Dungeon();
    void Guardian();
    void Sample(const FYardFighter& Fighter,FName Threat=NAME_None);
    friend struct FYardModelStage;
    void Apply(int32 At);
};

#pragma once
#include "Yard.h"

// The review world borrows the two existing body meshes. Only the isolated
// simulation moves or takes damage. The app can return to an exact live bout.
struct FYardReview
{
    enum EControl
    {
        Move,Reply,Distance,Damage,Pierce,Rate,Armor,Effort,Power,
        Tempo,Angle,Height,Lens,Fill,Flash,Count
    };
    struct FSetting
    {
        const TCHAR* Name;
        const TCHAR* EN;
        const TCHAR* PT;
        float Low,High,Step,Default;
    };
    static const FSetting Options[Count];
    static constexpr int32 LastFrame=360;
    FYard Test;
    FYardProfile Base;
    float Values[Count]={},Compare[Count]={};
    int32 Selected=Move,Frame=0;
    bool Playing=true,Second=false,Rewind=false;
    float Fraction=0,PoseDt=0,FlashTime=0;
    FString Message,StudyFile;

    // Review-only state. Do not write UI state, recorded events or a camera
    // transform into the study preset or the player's yard profile.
    struct FContact
    {
        int32 Frame=0,Actor=0;
        FName Kind;
        float Damage=0;
    };
    TArray<FContact> Contacts;
    bool ExitRequested=false,FileError=false;
    int32 Hover=INDEX_NONE,Drag=INDEX_NONE;
    FVector2D LastPointer{-1.,-1.},WalkPointer{-1.,-1.};
    float ViewAspect=16.f/9.f;

    void Start(const FYard& Live);
    void Defaults();
    void Seek(int32 To);
    void Cycle(int32 Row,int32 Steps);
    void Swap();
    void Aim(float Aspect);
    bool Camera(FMinimalViewInfo& Out)const;
    void NextContact();
    void IronInput(APlayerController& PC,bool Fast);
    void Tick(APlayerController& PC,float Dt,float Aspect,bool Background);
    void Draw(AHUD& HUD,UCanvas& Surface)const;
    void Render(APassers& Cast,FYard& Live);
    FString Describe(int32 Row,bool Alternate=false)const;
    FString Export()const;
    bool Read(const FString& Json);
    void File(bool Saving);
    static bool Verify(FString& Report);
};

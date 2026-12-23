#pragma once
#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"

struct FYard;
struct FYardEvent;
class UAudioComponent;
class UWorld;

// Owned by the yard session. No content import or change to the street mix.
struct FYardAudio
{
    explicit FYardAudio(bool CaptureOnly=false):bCaptureOnly(CaptureOnly){}
    void Play(UWorld* World,const FYardEvent& Event);
    void InterruptWind(int32 Actor);
    void TryOn(const FYard& Game,FName Item,bool Gallery,float ClickWindow=0.f);
    void Update(UWorld* World,const FYard& Game,float Dt);
    void Capture(int32 Frame,int32 Frames,const FString& Folder);
    void Release();

    // An isolated preview can use the same dry performance as the game.
    // Interleaved signed 16-bit stereo, no sound device needed.
    static constexpr int32 Rate=32000;
    static bool Render(const FYardEvent& Event,uint32 Variation,TArray<int16>& Samples);
    static bool Verify(FString& Report);

private:
    struct FPlaying
    {
        TWeakObjectPtr<UAudioComponent> Component;
        FName Kind;
        int32 Actor=0;
        float Remaining=0.f;
        int32 Priority=0;
    };
    TArray<FPlaying> Playing;
    struct FCaptured
    {
        TArray<int16> PCM;
        FName Kind;
        int32 Actor=0,Offset=0,Priority=0,Fade=0;
        float Gain=1.f;
    };
    TArray<FCaptured> Pending;
    TArray<float> Film;
    FString FilmEvents;
    int32 FilmFrame=0;
    bool bRecording=false,bCaptureOnly=false;
    uint32 Serial=0,FittingSerial=0;
    FName OnView;
    float ListenAt=-1.f,QuietUntil=0.f;
    bool InGallery=false;
    float Pulse=0.f,Air=0.f,Reserve=0.f;
    bool bLowMana=false;
};

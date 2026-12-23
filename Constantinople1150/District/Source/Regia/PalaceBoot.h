#pragma once

#include "Engine/World.h"
#include "HAL/PlatformProcess.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "UObject/UObjectGlobals.h"
#if !WITH_EDITOR
#include "Async/Async.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "GameMapsSettings.h"
#include "Misc/PackageName.h"
#include "HAL/PlatformTime.h"
#include "InputKeyEventArgs.h"
#include "Misc/App.h"
#include "RHIGlobals.h"
#endif

// Shipping disables normal editor logs. An opt-in development shortcut
// reads a single, bounded startup record from its own temporary profile.
// A real packaged visit briefly observes the initial draws. No world tick,
// blocking handshake, or persistent observer is needed.
class FRegiaGameModule final : public FDefaultGameModuleImpl
{
public:
    virtual void StartupModule() override
    {
        FDefaultGameModuleImpl::StartupModule();
#if !WITH_EDITOR
        const TCHAR* Args = FCommandLine::Get();
        // Shipping ignores command-line map URLs. Choose only the cooked
        // north bank, only for an isolated survey, before the first load.
        // SetGameDefaultMap changes the in-memory default for this run.
        bNorthBank = FParse::Param(Args,TEXT("GalataWalk")) && FParse::Param(Args,TEXT("DistrictWalk")) &&
            FParse::Param(Args,TEXT("NoYardSave")) && !IsRunningCommandlet() &&
            FPackageName::DoesPackageExist(TEXT("/Game/OldCity/GalataWalk"));
        if (bNorthBank)
            UGameMapsSettings::SetGameDefaultMap(TEXT("/Game/OldCity/GalataWalk.GalataWalk"));
        FGuid Session;
        FString Token;
        if ((!bNorthBank && !FParse::Param(Args,TEXT("FirstHill"))) ||
            !FParse::Param(Args,TEXT("NoYardSave")) ||
            !FParse::Value(Args,TEXT("PalaceBoot="),Token) ||
            !FGuid::ParseExact(Token,EGuidFormats::Digits,Session) || !Session.IsValid())
            return;

        Ticket = Session.ToString(EGuidFormats::Digits).ToLower();
        Mark(1);
        FCoreUObjectDelegates::PreLoadMap.AddRaw(this,&FRegiaGameModule::Map);
        FWorldDelegates::OnPostWorldInitialization.AddRaw(this,&FRegiaGameModule::World);
        FWorldDelegates::OnWorldInitializedActors.AddRaw(this,&FRegiaGameModule::Actors);
        FCoreUObjectDelegates::PostLoadMapWithWorld.AddRaw(this,&FRegiaGameModule::View);
        FCoreDelegates::OnFEngineLoopInitComplete.AddRaw(this,&FRegiaGameModule::Ready);
#endif
    }

    virtual void ShutdownModule() override
    {
#if !WITH_EDITOR
        if (!Ticket.IsEmpty()) Disconnect();
#endif
        FDefaultGameModuleImpl::ShutdownModule();
    }

private:
#if !WITH_EDITOR
    FString Ticket;
    int32 Last = 0;
    TWeakObjectPtr<UGameViewportClient> StartViewport;
    TWeakObjectPtr<UWorld> StartWorld;
    double Started=0.,Changed=0.;
    uint64 TextureKB=0;
    int32 Draws=0;
    bool bProbe=false, bNorthBank=false;

    void Mark(int32 Stage)
    {
        if (Stage <= Last || Ticket.IsEmpty()) return;
        const FString Record=Ticket+TEXT(" ")+FString::FromInt(Stage);
        const FString Path=FPaths::ProjectSavedDir()/TEXT("PalaceStart.txt");
        // A later milestone supersedes a missed progress update. Only
        // completion needs a second chance if the file was briefly busy.
        const int32 Attempts=Stage==6?3:1;
        for(int32 Attempt=0;Attempt<Attempts;++Attempt)
        {
            if(Attempt)FPlatformProcess::SleepNoStats(.004f);
            if(FFileHelper::SaveStringToFile(Record,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            {
                Last=Stage;
                return;
            }
        }
    }

    void Map(const FString& Name)
    {
        if (Name.Contains(bNorthBank?TEXT("/OldCity/GalataWalk"):TEXT("/OldCity/FirstHill"))) Mark(2);
    }
    void World(UWorld* Loaded, const UWorld::InitializationValues)
    {
        if (Last >= 2 && Loaded && Loaded->IsGameWorld()) Mark(3);
    }
    void Actors(const FActorsInitializedParams& Params)
    {
        if (Last >= 2 && Params.World && Params.World->IsGameWorld()) Mark(4);
    }
    void View(UWorld* Loaded) { if (Last >= 2 && Loaded && Loaded->IsGameWorld()) Mark(5); }

    void DetachLoadEvents()
    {
        FCoreUObjectDelegates::PreLoadMap.RemoveAll(this);
        FWorldDelegates::OnPostWorldInitialization.RemoveAll(this);
        FWorldDelegates::OnWorldInitializedActors.RemoveAll(this);
        FCoreUObjectDelegates::PostLoadMapWithWorld.RemoveAll(this);
        FCoreDelegates::OnFEngineLoopInitComplete.RemoveAll(this);
    }

    void Disconnect()
    {
        DetachLoadEvents();
        FCoreDelegates::OnEndFrame.RemoveAll(this);
        if(auto* Viewport=StartViewport.Get())
        {
            Viewport->OnDrawn().RemoveAll(this);
            Viewport->OnInputKey().RemoveAll(this);
            Viewport->OnInputAxis().RemoveAll(this);
        }
        StartViewport.Reset();
        StartWorld.Reset();
        Ticket.Reset();
    }

    void Ready()
    {
        const TCHAR* Args=FCommandLine::Get();
        FString Entry;
        auto* Viewport=GEngine?GEngine->GameViewport.Get():nullptr;
        UWorld* Loaded=Viewport?Viewport->GetWorld():nullptr;
        // A timed offscreen walk can opt in to the same handoff as the player.
        const bool bOffscreen=FParse::Param(Args,TEXT("RenderOffscreen"));
        bProbe=bOffscreen&&FParse::Param(Args,TEXT("ProfileWalk"));
        if(Last!=5||GUsingNullRHI||(!bProbe&&(FApp::IsUnattended()||bOffscreen))||
           !Loaded||!Loaded->GetMapName().EndsWith(TEXT("FirstHill"))||
           !FParse::Value(Args,TEXT("PalaceVisit="),Entry)||
           (Entry!=TEXT("Gardens")&&Entry!=TEXT("Tribunal")&&Entry!=TEXT("Daphne")&&Entry!=TEXT("Boukoleon")))
        {
            Mark(6);
            Disconnect();
            return;
        }

        DetachLoadEvents();
        StartViewport=Viewport;
        StartWorld=Loaded;
        Started=Changed=FPlatformTime::Seconds();
        TextureKB=GRHIGlobals.StreamingTextureMemorySizeInKB;
        Viewport->OnDrawn().AddRaw(this,&FRegiaGameModule::Drawn);
        Viewport->OnInputKey().AddRaw(this,&FRegiaGameModule::Key);
        Viewport->OnInputAxis().AddRaw(this,&FRegiaGameModule::Axis);
        FCoreDelegates::OnEndFrame.AddRaw(this,&FRegiaGameModule::CheckView);
    }

    void Drawn() { ++Draws; }
    // Observe input before the player controller receives it. Never consume it.
    void Key(const FInputKeyEventArgs& Args)
    {
        if(Args.Event==IE_Pressed||Args.Event==IE_Repeat||Args.Event==IE_DoubleClick) ReleaseCard(TEXT("key"));
    }
    void Axis(FViewport*,int32,FKey,float Delta,float,int32,bool Gamepad)
    {
        // The initial mouse recenter is also ignored by StartLandmarkVisit.
        if((Gamepad||Draws>0)&&FMath::Abs(Delta)>(Gamepad ? .15f : 0.f)) ReleaseCard(TEXT("axis"));
    }

    void CheckView()
    {
        const double Now=FPlatformTime::Seconds();
        const uint64 KB=GRHIGlobals.StreamingTextureMemorySizeInKB;
        // Allocation changes are a hint, never proof of Nanite residency.
        if((KB>TextureKB?KB-TextureKB:TextureKB-KB)>=2048)
        {
            TextureKB=KB;
            Changed=Now;
        }
        if(!StartViewport.IsValid()||!StartWorld.IsValid()||StartViewport->GetWorld()!=StartWorld.Get())
            ReleaseCard(TEXT("world"));
        else if(Now-Started>=2.75) ReleaseCard(TEXT("limit"));
        else if(Draws>=68&&Now-Started>=.75&&Now-Changed>=.35) ReleaseCard(TEXT("quiet"));
    }

    void ReleaseCard(const TCHAR* Reason)
    {
        if(Ticket.IsEmpty()) return;
        const FString Record=Ticket+TEXT(" 6");
        const FString Path=FPaths::ProjectSavedDir()/TEXT("PalaceStart.txt");
        const FString Probe=bProbe ? FString::Printf(TEXT("%s %s %d %.4f %.4f"),
            *Ticket,Reason,Draws,FPlatformTime::Seconds()-Started,FPlatformTime::Seconds()-Changed) : FString();
        Disconnect();
        // Do not wait for file I/O or retry sleeps on an input or draw callback.
        // Capture only owned strings. A lost record keeps the helper's 5 s cap.
        AsyncTask(ENamedThreads::AnyBackgroundThreadNormalTask,[Path,Record,Probe]()
        {
            for(int32 Attempt=0;Attempt<3;++Attempt)
                if(FFileHelper::SaveStringToFile(Record,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
                    break;
            if(!Probe.IsEmpty())
                FFileHelper::SaveStringToFile(Probe,*(FPaths::GetPath(Path)/TEXT("PalaceView.txt")),
                    FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        });
    }
#endif
};

#pragma once

#include "Engine/World.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "UObject/UObjectGlobals.h"

// Shipping disables normal editor logs. An opt-in development shortcut
// reads a single, bounded startup record from its own temporary profile.
// No level actors, tick, blocking handshake, or writing during exploration.
class FRegiaGameModule final : public FDefaultGameModuleImpl
{
public:
    virtual void StartupModule() override
    {
        FDefaultGameModuleImpl::StartupModule();
#if !WITH_EDITOR
        const TCHAR* Args = FCommandLine::Get();
        FGuid Session;
        FString Token;
        if (!FParse::Param(Args,TEXT("FirstHill")) ||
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

    void Mark(int32 Stage)
    {
        if (Stage <= Last || Ticket.IsEmpty()) return;
        Last = Stage;
        FFileHelper::SaveStringToFile(Ticket + TEXT(" ") + FString::FromInt(Stage),
            *(FPaths::ProjectSavedDir() / TEXT("PalaceStart.txt")),
            FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    }

    void Map(const FString& Name) { if (Name.Contains(TEXT("/OldCity/FirstHill"))) Mark(2); }
    void World(UWorld* Loaded, const UWorld::InitializationValues)
    {
        if (Last >= 2 && Loaded && Loaded->IsGameWorld()) Mark(3);
    }
    void Actors(const FActorsInitializedParams& Params)
    {
        if (Last >= 2 && Params.World && Params.World->IsGameWorld()) Mark(4);
    }
    void View(UWorld* Loaded) { if (Last >= 2 && Loaded && Loaded->IsGameWorld()) Mark(5); }

    void Disconnect()
    {
        FCoreUObjectDelegates::PreLoadMap.RemoveAll(this);
        FWorldDelegates::OnPostWorldInitialization.RemoveAll(this);
        FWorldDelegates::OnWorldInitializedActors.RemoveAll(this);
        FCoreUObjectDelegates::PostLoadMapWithWorld.RemoveAll(this);
        FCoreDelegates::OnFEngineLoopInitComplete.RemoveAll(this);
        Ticket.Reset();
    }

    void Ready()
    {
        Mark(6);
        Disconnect();
    }
#endif
};

#include "DistrictMode.h"
#include "CityPrompt.h"
#include "PalaceBoot.h"
#include "HillInterior.h"
#include "Yard.h"
#include "Delve.h"
#include "DelveDoor.h"
#include "CryptResident.h"
#include "HingedDoors.h"
#include "FirstHillFrontages.h"
#include "Vintage.h"
#include "EastWater.h"
#include "YardJournal.h"
#include "Arrival.h"
#include "Riding.h"
#include "ChapterRun.h"
#include "CampaignProof.h"
#include "InterfaceStyle.h"
#include "StreetTalk.h"
#include "StoryGuide.h"
#include "StoryHUD.h"
#include "PauseMenu.h"
#include "ProceduralMeshComponent.h"
#include "RegiaProps.h"
#include "Passers.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "Components/LightComponent.h"
#include "Engine/PointLight.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkyLight.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "HAL/IConsoleManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Engine/Canvas.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Acoustics.h"
#include "UnrealClient.h"
#include "CoreGlobals.h"
#include "Misc/FileHelper.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "HAL/PlatformMemory.h"
#include "HAL/FileManager.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "DynamicRHI.h"
#include "RenderUtils.h"
#include "Misc/MessageDialog.h"
#include "RHIStats.h"
#include "RenderTimer.h"
#include "ShaderPipelineCache.h"
#include "ContentStreaming.h"

namespace ManganaSite
{
    #include "ManganaSite.inl"
}

namespace RegiaSky
{
    static bool MovingView(const FString& Route)
    {
        return Route==TEXT("SkyFilm")||Route==TEXT("SkyReel");
    }
    static bool Stills(const FString& Route)
    {
        return Route==TEXT("SkyCycle")||Route==TEXT("SkyEclipse");
    }

    // The same orbit at a variable rate. Give sunrise and sunset room to
    // breathe, with matching speeds across each street-hour boundary.
    static double FilmTime(int32 Index,int32 Frames)
    {
        const double Arc=Wrap(Period*(double(Index)/Frames-.05));
        const double Start=Arc<Day?0.:Day,Length=Arc<Day?Day:Period-Day;
        const double T=(Arc-Start)/Length;
        return Start+Length*(T-.78*std::sin(360.*Degrees*T)/(360.*Degrees));
    }
}

// The Flight regression drives the live controls and the pawn. These
// photographic routes instead reproduce the logged F12 pose exactly.
static bool HarbourTake(const FString& Route)
{
    return Route==TEXT("QuayFilm")||Route==TEXT("StreetFilm");
}
static bool ArchitecturalView(const FString& Route)
{
    return RegiaSky::Stills(Route)||RegiaSky::MovingView(Route)||Route==TEXT("Plates")||Route==TEXT("LimeFlight")||
        Route==TEXT("RepairFlight")||Route==TEXT("RoofFlight")||Route==TEXT("SophiaRoof")||
        Route==TEXT("SophiaTrim")||Route==TEXT("FaceFlight")||Route==TEXT("PalaceFlight")||
        Route==TEXT("UpperPalaceViews")||Route==TEXT("FirstHillArt")||Route==TEXT("LaneDetails")||
        Route==TEXT("WorkyardViews")||Route==TEXT("StableStudies")||
        Route==TEXT("EastViews")||Route==TEXT("EastNight")||Route==TEXT("EastCourtViews")||
        Route==TEXT("EastHarbourViews")||Route==TEXT("EastHouseViews")||
        Route==TEXT("WestHillViews")||Route==TEXT("MarmaraViews")||Route==TEXT("BanquetViews")||
        Route==TEXT("EastHomes")||Route==TEXT("EastHours")||Route==TEXT("EastRooms")||
        Route==TEXT("GeorgeViews")||Route==TEXT("GeorgeDusk")||Route==TEXT("HarvestViews")||
        Route==TEXT("VigilViews")||Route==TEXT("PackViews")||
        Route==TEXT("WingViews")||Route==TEXT("WingDusk")||
        Route==TEXT("StableViews")||Route==TEXT("StableDusk")||
        Route==TEXT("LifeOutside")||Route==TEXT("LifeNight")||Route==TEXT("LifeInside")||Route==TEXT("LifeDusk")||
        Route==TEXT("AbbeyViews")||Route==TEXT("VaultViews")||Route==TEXT("GardenViews")||
        Route==TEXT("LandmarkFlight")||Route==TEXT("QuarterFlight")||
        Route==TEXT("QuarterArt")||Route==TEXT("ForumFlight")||Route==TEXT("LedgerFlight")||
        Route==TEXT("WallFlight")||Route==TEXT("GroveFlight")||
        Route==TEXT("GroveHours")||Route==TEXT("CityLife")||Route==TEXT("CivicFaces")||
        Route==TEXT("PorchFlight")||Route==TEXT("DonorFlight")||Route==TEXT("CrownFlight")||
        Route==TEXT("RenewalFlight")||Route==TEXT("PierFlight")||Route==TEXT("GalleryFlight")||Route==TEXT("BishopFlight");
}

bool ADistrictMode::AerialCrowd() const
{
    return bFlying||(bInspect&&ArchitecturalView(Test));
}

static bool ValidTestName(const FString& S)
{
    if(S.Len()>80||S.IsEmpty())return false;
    for(TCHAR C:S)if(!FChar::IsAlnum(C)&&C!='_'&&C!='-')return false;
    return true;
}

IMPLEMENT_PRIMARY_GAME_MODULE(FRegiaGameModule, Regia, "Regia");

AVisitor::AVisitor()
{
    GetCapsuleComponent()->InitCapsuleSize(31,88);
    bUseControllerRotationYaw=true;
    bUseControllerRotationPitch=false;
    auto* Movement=GetCharacterMovement();
    Movement->MaxWalkSpeed=172;
    Movement->MaxStepHeight=29;
    Movement->MaxAcceleration=950;
    Movement->BrakingDecelerationWalking=1200;
    Movement->AirControl=0.1f;
    Movement->GroundFriction=6.6f;
    // Cap pawn impulses on contact with very light objects. Interact to
    // give a heavy object an intentional two-handed push.
    Movement->PushForceFactor=310.f;
    Movement->InitialPushForceFactor=35.f;
    Movement->bPushForceScaledToMass=true;
    Movement->RepulsionForce=1.5f;
    Movement->bOrientRotationToMovement=false;
    Sight=CreateDefaultSubobject<UCameraComponent>(TEXT("Eyes"));
    Sight->SetupAttachment(GetCapsuleComponent());
    Sight->SetRelativeLocation(FVector(0,0,80));
    Sight->bUsePawnControlRotation=true;
    Sight->SetFieldOfView(82);
    Sight->PostProcessSettings.bOverride_AutoExposureBias=true;
    Sight->PostProcessSettings.AutoExposureBias=-.79f;
    Sight->PostProcessSettings.bOverride_AutoExposureMinBrightness=true;
    Sight->PostProcessSettings.AutoExposureMinBrightness=-3.5f;
    Sight->PostProcessSettings.bOverride_VignetteIntensity=true;
    Sight->PostProcessSettings.VignetteIntensity=0.27f;
    Sight->PostProcessBlendWeight=1;
}
ADistrictMode::ADistrictMode()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bTickEvenWhenPaused=true;
    DefaultPawnClass=AVisitor::StaticClass();
    HUDClass=ADistrictHUD::StaticClass();
}
bool ADistrictMode::GlassSetting(bool Show)
{
    if(UncertainGlass.IsEmpty())return false;
    bShowInferred=Show;
    for(auto& Pane:UncertainGlass)Pane->SetScalarParameterValue(TEXT("ShowImage"),Show?1.f:0.f);
    GlassNotice=bInspect&&!bPreviewUI?0.f:3.3f;
    UE_LOG(LogTemp,Display,TEXT("REGIA inferred mosaics %s slots=%d"),Show?TEXT("on"):TEXT("off"),UncertainGlass.Num());
    return true;
}
void ADistrictMode::BeginPlay()
{
    Super::BeginPlay();
    bFirstHill=GetWorld()->GetMapName().EndsWith(TEXT("FirstHill"));
    if(bFirstHill)RoomVisit=MakeShared<FHillInterior>();
    bPortuguese=FParse::Param(FCommandLine::Get(),TEXT("PT"));
    bInspect=FParse::Value(FCommandLine::Get(),TEXT("RegiaTest="),Test);
    FString Take;
    bFilm=!bInspect&&FParse::Value(FCommandLine::Get(),TEXT("YardFilm="),Take);
    if(bFilm)FilmNotes+=bFirstHill?TEXT("UI map v1 FirstHill\n"):TEXT("UI map v1 HagiaSophia\n");
    // A style is local to this process. Never bake it into player preferences.
    FString UIStyle;
    if(RegiaInterface::RequestedStyle(UIStyle))
    {
        if(!RegiaInterface::ApplyStyle(UIStyle))
        {
            RequestEngineExit(TEXT("Invalid Regia interface style"));
            return;
        }
        if(bFilm)FilmNotes+=TEXT("UI style v1 ")+UIStyle+TEXT("\n");
    }
    bOpenYard=!bInspect&&(FParse::Param(FCommandLine::Get(),TEXT("BronzeYard"))||
        (!bFilm&&(FParse::Param(FCommandLine::Get(),TEXT("BellVault"))||
            FParse::Param(FCommandLine::Get(),TEXT("RegiaModels")))));
    if(bFirstHill&&!bFilm&&!bOpenYard)
    {
        const TCHAR* Args=FCommandLine::Get();
        // The old menu resumes saved cases with DistrictWalk alone. Its
        // temporary tours add NoYardSave. Neither may reopen a resident save.
        const bool Walk=FParse::Param(Args,TEXT("DistrictWalk"));
        const bool OldCase=FParse::Param(Args,TEXT("Arrival"))||FParse::Param(Args,TEXT("ChapterOne"));
        const bool NightStudy=FParse::Param(Args,TEXT("GroveNight"));
        const bool Landmark=FParse::Param(Args,TEXT("Hippodrome"))||FParse::Param(Args,TEXT("ManganaPier"))||
            FParse::Param(Args,TEXT("ManganaGrove"))||FParse::Param(Args,TEXT("Basilica"));
        if(!OldCase&&!NightStudy&&!Landmark)
        {
            bSophiaStart=(!bInspect||Test==TEXT("SophiaEntry"))&&FParse::Param(Args,TEXT("HagiaSophia"));
            bGeorgeStart=!bSophiaStart&&(!bInspect||Test==TEXT("GeorgeEntry"))&&FParse::Param(Args,TEXT("StGeorge"));
        }
        // A named walk never replaces an explicit story, home or trial.
        const bool FreeEntry=!OldCase&&!NightStudy&&!Landmark&&!bSophiaStart&&!bGeorgeStart&&
            !FParse::Param(Args,TEXT("ManganaHome"))&&!FParse::Param(Args,TEXT("Expedition"))&&
            !FParse::Param(Args,TEXT("RideTrial"))&&!FParse::Param(Args,TEXT("RideHome"))&&
            !FParse::Param(Args,TEXT("CheckDoors"));
        const bool NoSave=FParse::Param(Args,TEXT("NoYardSave"));
        if(FreeEntry&&NoSave)
        {
            FString Entry;
            if(FParse::Value(Args,TEXT("PalaceVisit="),Entry)&&
               (Entry==TEXT("Gardens")||Entry==TEXT("Tribunal")||Entry==TEXT("Boukoleon")||Entry==TEXT("Daphne"))&&
               (!bInspect||Test==Entry+TEXT("Entry")))
                TourStart=Entry;
        }
        if(FreeEntry&&TourStart.IsEmpty()&&(!bInspect||Test==TEXT("MilionEntry")))
        {
            bool Milion=FParse::Param(Args,TEXT("Milion"));
#if PLATFORM_WINDOWS && !WITH_EDITOR
            // Only the portable walk ships these instructions beside Regia.exe.
            // This keeps the same binaries and leaves the bakery default
            // in every ordinary distribution. The file contains no commands.
            if(!Milion&&!Walk&&!NoSave)
            {
                const FString Guide=FPaths::RootDir()/TEXT("Visit the Milion.txt");
                Milion=IFileManager::Get().FileExists(*Guide);
            }
#endif
            if(Milion)TourStart=TEXT("Milion");
        }
        if(bSophiaStart||bGeorgeStart||!TourStart.IsEmpty())bHillTour=true;
        else if(bInspect)bManganaHome=Test==TEXT("HomeWalk")||Test==TEXT("HomeDusk")||
            Test==TEXT("HomeViews")||Test==TEXT("HomeShoulder")||Test==TEXT("VigilViews");
        else if(!OldCase&&!NightStudy)
        {
            bManganaHome=!Landmark&&(!Walk||FParse::Param(Args,TEXT("ManganaHome"))||FParse::Param(Args,TEXT("Expedition"))||
                FParse::Param(Args,TEXT("RideHome"))||FParse::Param(Args,TEXT("RideTrial")));
            bHillTour=!bManganaHome&&(Landmark||NoSave);
        }
    }
    if(bFilm)
    {
        if(!ValidTestName(Take))
        {
            RequestEngineExit(TEXT("Expected an alphanumeric take name"));
            return;
        }
        FilmShot=FName(*Take);
        if((FilmShot=="TestVaultDoor"||FCryptResident::Film(FilmShot))&&bFirstHill)bManganaHome=true;
        FParse::Value(FCommandLine::Get(),TEXT("YardFrames="),FilmLength);
        if(FilmShot=="TestCampaign")FilmStep=120;
        FParse::Value(FCommandLine::Get(),TEXT("YardStep="),FilmStep);
        FilmLength=FilmShot=="TestCampaign"?(bFirstHill?RegiaCampaign::HillFrames:RegiaCampaign::Frames):FMath::Clamp(FilmLength,1,3600);
        FilmStep=FMath::Clamp(FilmStep,1,3600);
        FString Samples;
        if(FParse::Value(FCommandLine::Get(),TEXT("YardSamples="),Samples))
        {
            if(!RegiaInterface::ReadSamples(Samples,FilmLength,FilmSamples))
            {
                RequestEngineExit(TEXT("Invalid Yard sample frames"));
                return;
            }
            FilmNotes+=TEXT("UI samples v1 ")+Samples+TEXT("\n");
        }
        FString Group;
        if(FParse::Value(FCommandLine::Get(),TEXT("YardGroup="),Group)&&!ValidTestName(Group))
        {
            RequestEngineExit(TEXT("Expected an alphanumeric group name"));
            return;
        }
        if(FCryptResident::Film(FilmShot))
        {
            const TCHAR* Cmd=FCommandLine::Get();
            FString Profile;
            const bool HasProfile=FParse::Value(Cmd,TEXT("UserDir="),Profile);
            FPaths::NormalizeDirectoryName(Profile);
            FString Saved=FPaths::ProjectSavedDir();
            FPaths::NormalizeDirectoryName(Saved);
            if(!bFirstHill||!FApp::IsUnattended()||bOpenYard||!FParse::Param(Cmd,TEXT("RenderOffscreen"))||
               !FParse::Param(Cmd,TEXT("NoYardSave"))||Group.IsEmpty()||!HasProfile||
               FPaths::GetCleanFilename(Profile)!=Take||FPaths::GetCleanFilename(FPaths::GetPath(Profile))!=Group||
               !FPaths::IsSamePath(Profile/TEXT("Saved"),Saved))
            {
                RequestEngineExit(TEXT("Expedition checks need a separate First Hill review profile"));
                return;
            }
        }
        if(FilmShot=="TestWarnings")
        {
            const TCHAR* Cmd=FCommandLine::Get();
            FString Profile;
            const bool HasProfile=FParse::Value(Cmd,TEXT("UserDir="),Profile);
            FPaths::NormalizeDirectoryName(Profile);
            FString Saved=FPaths::ProjectSavedDir();
            FPaths::NormalizeDirectoryName(Saved);
            if(!FPlatformProperties::RequiresCookedData()||GUsingNullRHI||!FApp::IsUnattended()||bOpenYard||
               !FParse::Param(Cmd,TEXT("RenderOffscreen"))||!FParse::Param(Cmd,TEXT("NoYardSave"))||
               FilmLength!=402||FilmSamples.IsEmpty()||Group.IsEmpty()||
               !HasProfile||FPaths::GetCleanFilename(Profile)!=TEXT("TestWarnings")||
               FPaths::GetCleanFilename(FPaths::GetPath(Profile))!=Group||
               !FPaths::IsSamePath(Profile/TEXT("Saved"),Saved))
            {
                RequestEngineExit(TEXT("TestWarnings needs an isolated offscreen Yard profile"));
                return;
            }
        }
        FilmFolder=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("DistrictReview/Yard")/Group/Take);
        IFileManager::Get().MakeDirectory(*FilmFolder,true);
    }
    bAvatarTest=bInspect&&(Test==TEXT("HomeShoulder")||Test==TEXT("Shoulder")||Test==TEXT("HeadlandShoulder")||Test==TEXT("ShoreShoulder")||Test==TEXT("MarketShoulder")||Test==TEXT("QuayShoulder")||Test==TEXT("WellWalk")||Test==TEXT("BreadWalk")||Test==TEXT("Lantern")||Test==TEXT("LightDesk")||Test==TEXT("BreadTrade")||Test==TEXT("WalkFilm")||Test==TEXT("AvatarRun")||Test==TEXT("Flight")||Test==TEXT("CloakLight")||FParse::Param(FCommandLine::Get(),TEXT("Shoulder")));
    bEyeProof=bInspect&&!bAvatarTest&&!FParse::Param(FCommandLine::Get(),TEXT("ProfileWalk"));
    if(FPlatformProperties::RequiresCookedData()&&!GUsingNullRHI&&!UseNanite(GMaxRHIShaderPlatform))
    {
        if(!FApp::IsUnattended())
        {
            const auto Info=bPortuguese?
                TEXT("Este passeio requer DirectX 12 com suporte a Nanite. Verifique a placa de vídeo e o driver.") :
                TEXT("This walk requires DirectX 12 with Nanite support. Check the graphics card and driver.");
            FMessageDialog::Open(EAppMsgType::Ok,FText::FromString(Info));
        }
        RequestEngineExit(TEXT("Nanite is required for the packaged district"));
        return;
    }
    if(!bInspect)
    {
        if((!bFilm||FilmShot!="TestWarnings")&&!FParse::Param(FCommandLine::Get(),TEXT("RegiaModels")))LoadPreferences();
        if(FParse::Param(FCommandLine::Get(),TEXT("PT")))bPortuguese=true;
        if(FParse::Param(FCommandLine::Get(),TEXT("EN")))bPortuguese=false;
    }
    bPreviewUI=bInspect&&FParse::Param(FCommandLine::Get(),TEXT("PreviewUI"));
    bTestTravel=bInspect&&Test==TEXT("Landmarks");
    bBookmarkTest=bInspect&&(Test==TEXT("Bookmarks")||(bFirstHill&&Test==TEXT("HillBookmarks")));
    bOptions=bPreviewUI&&FParse::Param(FCommandLine::Get(),TEXT("PreviewOptions"));
    bMap=bPreviewUI&&FParse::Param(FCommandLine::Get(),TEXT("PreviewMap"));
    bSources=bPreviewUI&&FParse::Param(FCommandLine::Get(),TEXT("PreviewSources"));
    bHelp=bSources||(bPreviewUI&&FParse::Param(FCommandLine::Get(),TEXT("PreviewHelp")));
    bBenchmark=bInspect && FParse::Param(FCommandLine::Get(),TEXT("ProfileWalk"));
    for(TActorIterator<ARegiaProps> It(GetWorld());It;++It){Market=*It;break;}
    Acoustics=NewObject<URegiaAcoustics>(this);
    Acoustics->Open(this,bInspect&&!bBenchmark,(bInspect||bFilm)&&FParse::Param(FCommandLine::Get(),TEXT("ReviewMix")));
    for(TActorIterator<APointLight> It(GetWorld());It;++It)
        if(It->ActorHasTag(TEXT("Oil"))||It->ActorHasTag(TEXT("Vesper"))||
           It->ActorHasTag(TEXT("HouseLamp"))||It->ActorHasTag(TEXT("DoorLamp")))
        {
            Lamps.Add(*It);
            LampOutputs.Add(It->GetLightComponent()->Intensity);
            LampUses.Add(It->ActorHasTag(TEXT("HouseLamp"))?ELampUse::House:
                         It->ActorHasTag(TEXT("DoorLamp"))?ELampUse::Door:
                         It->ActorHasTag(TEXT("Vesper"))?ELampUse::Vesper:ELampUse::Oil);
        }
        else if(It->ActorHasTag(TEXT("SkyFill"))||It->ActorHasTag(TEXT("ShopDay"))||It->ActorHasTag(TEXT("HouseSky")))
        {
            WindowLights.Add(*It);
            ShopLights.Add(It->ActorHasTag(TEXT("HouseSky"))?2:It->ActorHasTag(TEXT("ShopDay"))?1:0);
            DaylightOutputs.Add(It->GetLightComponent()->Intensity);
        }
    for(TActorIterator<AActor> It(GetWorld());It;++It)
        if(It->ActorHasTag(TEXT("Wick"))) Wicks.Add(*It);
        else if(It->ActorHasTag(TEXT("HouseGlow"))) HouseGlows.Add(*It);
        else if(It->ActorHasTag(TEXT("DoorWick"))) DoorWicks.Add(*It);
        else if(It->ActorHasTag(TEXT("LaterGalata"))) LaterTower=*It;
        else if(It->ActorHasTag(TEXT("ChainStage"))) ChainStage=*It;
        else if(It->ActorHasTag(TEXT("ChainDrum"))) ChainDrum=*It;
        else if(It->ActorHasTag(TEXT("Interpretation"))){Guides.Add(*It);It->SetActorHiddenInGame(bInspect);}
    PrepareBarrier();
    bAbbeyVigil=bManganaHome&&!bFilm&&(bInspect?Test==TEXT("VigilViews"):
        FParse::Param(FCommandLine::Get(),TEXT("HauntedLane")));
    PrepareGrove();
    bSignsHidden=bInspect;
    for(TActorIterator<AActor> It(GetWorld());It;++It)
    {
        if(!It->ActorHasTag(TEXT("ChurchGlass")))continue;
        if(auto* Facade=It->FindComponentByClass<UStaticMeshComponent>())
        {
            for(int32 I=0;I<Facade->GetNumMaterials();++I)
            {
                const UMaterialInterface* Surface=Facade->GetMaterial(I);
                if(!Surface)continue;
                const FString Key=Surface->GetName();
                // These are original compositions, including the reconstructions
                // from fragments or drawings. See Mosaics/Credits.html.
                static const TSet<FString> Inferred={
                    TEXT("MI_Panel_Hexapterygon"),TEXT("MI_Panel_Pantokrator"),TEXT("MI_Panel_Michael"),
                    TEXT("MI_Panel_Basil"),TEXT("MI_Panel_Theologian"),TEXT("MI_Panel_Dionysios"),
                    TEXT("MI_Panel_Nicholas"),TEXT("MI_Panel_Armenia"),TEXT("MI_Panel_Anthimos"),
                    TEXT("MI_Panel_Unidentified"),TEXT("MI_Panel_Methodios"),TEXT("MI_Panel_Thaumaturge"),
                    TEXT("MI_Panel_Cyril"),TEXT("MI_Panel_Athanasius"),
                    TEXT("MI_Panel_Chalkites"),TEXT("MI_Panel_Triumph")};
                if(Inferred.Contains(Key))
                    if(auto* Glass=Facade->CreateDynamicMaterialInstance(I))UncertainGlass.Add(Glass);
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA selectable mosaic slots %d"),UncertainGlass.Num());
    if(FParse::Param(FCommandLine::Get(),TEXT("WithoutInferences")))GlassSetting(false);
    int32 Style=0;
    if(FParse::Value(FCommandLine::Get(),TEXT("LightStudy="),Style))Study.Preset(Style);
    Study.Snapshot=Study.Work;
    Study.bOpen=bPreviewUI&&Test==TEXT("LightDesk");
    StartSky();
    if(!Celestial.bActive)SetLight(false);
    if(bAbbeyVigil)
    {
        SetStreetHour(true,false);
        GroveCurfew=8.f;
        VigilVeil=1.f;
        VigilDark=7.f;
    }
    if(bGroveStart&&FParse::Param(FCommandLine::Get(),TEXT("GroveNight")))
    {
        SetStreetHour(true,true);
        GroveCurfew=8.f;
        GroveVeil=1.f;
        GroveDark=32.f;
    }
    StepGrove(0.f,FVector::ZeroVector);
    if(bFirstHill)
    {
        Hinges=MakeShared<FRegiaDoors>();
        Hinges->Init(*this);
        Vintage=MakeShared<FVintner>();
        if(!Vintage->Init(*this))
        {
            Vintage.Reset();
            UE_LOG(LogTemp,Warning,TEXT("REGIA Mangana press absent or incomplete"));
        }
        EastWater=MakeShared<FEastWater>();
        if(!EastWater->Init(*this))
        {
            EastWater.Reset();
            UE_LOG(LogTemp,Warning,TEXT("REGIA East Gardens sluice absent or incomplete"));
        }
    }
    if(bInspect)
    {
        if(!ValidTestName(Test))
        {
            bInspect=false;
            RequestEngineExit(TEXT("Expected a local inspection name"));
            return;
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("QuietView"))&&!bBenchmark)GEngine->SetMaxFPS(7.5f);
        if(bBenchmark)
        {
            GEngine->SetMaxFPS(FParse::Param(FCommandLine::Get(),TEXT("RegiaCap"))?60.f:0.f);
            if(auto* Screen=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage")))Screen->Set(100.f,ECVF_SetByCode);
            SampleCSV.Reserve(2097152);
            SampleCSV=TEXT("seconds,sim_ms,frame_ms,game_ms,render_ms,rhi_ms,gpu_ms,draws,prims,used_mib,budget_mib,streamed_mib,nonstreamed_mib,pool_mib,resident_mib,wanting,pending_psos,x,y,z,yaw,leg,night,walking,arm_cm,side_cm,body,focus,view_pitch\n");
        }
        CaptureDir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("DistrictReview")/Test);
        IFileManager::Get().MakeDirectory(*CaptureDir,true);
        // An inspection may replay a lighting desk save. Only open the
        // staged copy in this route's scratch directory. The visitor's
        // three interactive banks and the shipping presets are untouched.
        const bool ReplayLight=FParse::Param(FCommandLine::Get(),TEXT("ReplayLight"));
        if(ReplayLight)
        {
            if(!Study.Restore(CaptureDir/TEXT("InputLight.json")))
            {
                Finish(false,TEXT("Invalid lighting profile"));
                return;
            }
            Study.Snapshot=Study.Work;
            SetLight(false);
        }
        if((ReplayLight||FParse::Param(FCommandLine::Get(),TEXT("RecordLight")))&&
            !Study.Store(CaptureDir/TEXT("AppliedLight.json")))
        {
            Finish(false,TEXT("Could not record lighting profile"));
            return;
        }
        FString Text;
        FFileHelper::LoadFileToString(Text,*(FPaths::ProjectSavedDir()/TEXT("DistrictReview")/(Test+TEXT(".json"))));
        TSharedPtr<FJsonObject> Obj;
        if(!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text),Obj) || !Obj.IsValid())
        {
            Finish(false,TEXT("Invalid path specification"));
            return;
        }
        for(auto& Item:Obj->GetArrayField(TEXT("stops")))
        {
            const auto& Args=Item->AsArray();
            if(Args.Num()<9 || Args.Num()>11){Finish(false,TEXT("Invalid stop"));return;}
            FWaypoint W;
            W.Label=Args[0]->AsString();
            if(!ValidTestName(W.Label)){Finish(false,TEXT("Invalid shot"));return;}
            W.Point=FVector(Args[1]->AsNumber(),Args[2]->AsNumber(),Args[3]->AsNumber())*100.;
            W.Rotation=FRotator(Args[4]->AsNumber(),Args[5]->AsNumber(),0.);
            W.Pause=Args[6]->AsNumber();
            W.Teleport=Args[7]->AsBool();
            W.Dusk=Args[8]->AsBool();
            W.Late=Args.Num()>10&&Args[10]->AsBool();
            if(W.Late&&!W.Dusk){Finish(false,TEXT("Late hour requires evening sky"));return;}
            if(ArchitecturalView(Test)&&(!W.Teleport||bBenchmark))
            {
                Finish(false,TEXT("Architectural views require fixed, teleported camera stops"));
                return;
            }
            if(Args.Num()>9)W.Fov=FMath::Clamp(float(Args[9]->AsNumber()),10.f,110.f);
            Route.Add(W);
        }
        UE_LOG(LogTemp,Display,TEXT("REGIA start %s stops=%d audio=%d"),*Test,Route.Num(),Acoustics->Count());
    }
}
void ADistrictMode::Go(AVisitor* V,APlayerController* PC,FVector Location,FRotator Rotation)
{
    V->GetCharacterMovement()->StopMovementImmediately();
    if(Market.IsValid())Market->Drop();
    V->SetActorLocationAndRotation(Location,FRotator(0.,Rotation.Yaw,0.),false,nullptr,ETeleportType::TeleportPhysics);
    PC->SetControlRotation(Rotation);
    V->bResetCamera=true;V->Yaw=Rotation.Yaw;
    bGroveReturn=false;
    RelicView=0.f;
    Area=PendingArea=Nearby=Reading=INDEX_NONE;AreaDwell=0.f;
    Titles.Hide();
    V->Feet=Location-FVector(0.,0.,90.);
    Last=Location;
    Distance=0.f;
}
bool ADistrictMode::StartLandmarkVisit(AVisitor* V,APlayerController* PC)
{
    // The narthex is also the first map destination. The monastery visit
    // starts on the paving at the head of the existing GeorgeWalk approach.
    if(bSophiaStart)return Visit(V,PC,0);
    FVector Floor;
    FVector Target=ManganaSite::Court;
    FRotator Look(8.,ManganaSite::CourtLook,0.);
    if(!TourStart.IsEmpty())
    {
        // Face through the Milion along the Mese. Leave enough room to see
        // the arch and approach the discovery radius on foot.
        if(TourStart==TEXT("Milion"))
        {Target=FVector(-14600.,11790.,-46.);Look=FRotator(11.,-6.,0.);}
        else if(TourStart==TEXT("Gardens"))
        {Target=FVector(14800.,40500.,-1360.);Look=FRotator(3.,78.,0.);}
        else if(TourStart==TEXT("Tribunal"))
        {Target=FVector(-4600.,23130.,-34.3);Look=FRotator(4.,90.,0.);}
        else if(TourStart==TEXT("Boukoleon"))
        {Target=FVector(5757.979,75455.849,-3280.);Look=FRotator(9.,-122.5,0.);}
        else if(TourStart==TEXT("Daphne"))
        {Target=FVector(976.,34200.,-76.);Look=FRotator(4.,180.,0.);}
        else return false;
    }
    else if(!bGeorgeStart)return false;
    if(!FindLanding(V,Target,bNight,Floor,86.))return false;
    const double Height=V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    Go(V,PC,Floor+FVector(0.,0.,Height+3.),Look);
    Intro=0.f;
    bSkipMouse=true;
    return true;
}

bool ADistrictMode::StartAtHome(AVisitor* V,APlayerController* PC)
{
    // ManganaHome.json uses metres at the upper floor. FindLanding queries
    // the actual proxy and keeps the visitor clear of the stair opening.
    FVector Floor;
    if(!FindLanding(V,ManganaSite::Loft,bNight,Floor,46.))return false;
    const double Height=V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    Go(V,PC,Floor+FVector(0.,0.,Height+3.),FRotator(-7.,ManganaSite::Look,0.));
    Intro=0.f;
    bSkipMouse=true;
    return true;
}


bool ADistrictMode::ByBed(const AVisitor& V)const
{
    if(!bManganaHome||bInspect||bFlying||BelowHill()||Yard||Conversation||bMap||bHelp||bOptions||
       bPhotograph||Study.bOpen||GalataIndex>=0||Reading>=0||Trade.Active()||ArrivalFade>0||
       (Market.IsValid()&&Market->Holding())||!V.GetCharacterMovement()->IsMovingOnGround())return false;
    const auto Feet=V.GetActorLocation()-FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    const FVector ToBed=ManganaSite::Bed-Feet;
    return FMath::Abs(ToBed.Z)<33.&&ToBed.Size2D()<171.;
}

void ADistrictMode::SleepAtHome(AVisitor& V)
{
    V.GetCharacterMovement()->StopMovementImmediately();
    Celestial.Week.Advance();
    SetStreetHour(false,false);
    ArrivalFade=.85f;
    HourNotice=5.f;
    bSkipMouse=true;
    Intro=0.f;
    UE_LOG(LogTemp,Display,TEXT("REGIA slept until %s"),Celestial.Weekday());
}

void ADistrictHUD::ActionHint(const FString& Text)
{
    if(RegiaInterface::IronActive())
    {
        RegiaStreetUI::Prompt(*this,*Canvas,{TEXT("E / A"),Text},{},{},FString(),63);
        return;
    }
    auto* Face=GEngine->GetMediumFont();
    if(!Face)return;
    float W=0.f,H=0.f;
    GetTextSize(Text,W,H,Face,1.f);
    const float K=FMath::Min(Canvas->SizeX/1200.f,Canvas->SizeY/870.f);
    const float S=K*FMath::Min(1.48f,570.f/FMath::Max(1.f,W));
    const float X=(Canvas->SizeX-S*W)*.5f,Y=Canvas->SizeY-136.f*K;
    DrawRect(FLinearColor(.009f,.023f,.026f,.93f),X-116*K,Y-13*K,140*K+W*S,H*S+26*K);
    DrawRect(FLinearColor(.92f,.615f,.265f,1.f),X-116*K,Y-13*K,3*K,H*S+26*K);
    DrawText(TEXT("E / A"),FLinearColor(1.f,.755f,.388f),X-89*K,Y,Face,S);
    DrawText(Text,FLinearColor(.95f,.913f,.83f),X,Y,Face,S);
}

void ADistrictMode::ResetVisitor(AVisitor* V,APlayerController* PC)
{
    if(Ride&&Ride->Galata()&&Ride->ReturnToHorse(*this,*V,*PC))return;
    if(bManganaHome)
    {
        if(!StartAtHome(V,PC))Notify(RegiaGuide::ENotice::Blocked);
        return;
    }
    if(bSophiaStart||bGeorgeStart||!TourStart.IsEmpty())
    {
        if(!StartLandmarkVisit(V,PC))Notify(RegiaGuide::ENotice::Blocked);
        return;
    }
    if(bHippodromeStart)
    {
        if(!VisitHippodrome(V,PC))Notify(RegiaGuide::ENotice::Blocked);
        return;
    }
    if(bGrovePier||bGroveStart)
    {
        if(!StartGroveVisit(V,PC))Notify(RegiaGuide::ENotice::Blocked);
        return;
    }
    if(auto* Start=FindPlayerStart(PC))Go(V,PC,Start->GetActorLocation(),Start->GetActorRotation());
}
void AVisitor::InspectLens(bool Hold,int32 Wheel,bool Cycle,float DefaultAngle,float Dt)
{
    constexpr float Angles[]={38.f,27.f,20.f,14.f,10.f};
    constexpr int32 Count=UE_ARRAY_COUNT(Angles);
    if(!bFocus||!Hold)FocusStep=0;
    bFocus=Hold;
    if(Hold)
    {
        FocusStep=FMath::Clamp(FocusStep+Wheel,0,Count-1);
        if(Cycle)FocusStep=(FocusStep+1)%Count;
    }
    const float Target=Hold?Angles[FocusStep]:DefaultAngle;
    Sight->SetFieldOfView(FMath::FInterpTo(Sight->FieldOfView,Target,Dt,12.f));
}
void ADistrictMode::Move(AVisitor* V,APlayerController* PC,float Dt)
{
    auto Held=[PC](FKey K){return PC->IsInputKeyDown(K)?1.f:0.f;};
    auto Press=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if(Press(EKeys::F12))Photograph();
    if(GalataIndex>=0){GalataInput(V,PC);return;}
    if(bFlying){FlyInput(V,PC,Dt);return;}
    if(RoomVisit&&!Study.bOpen&&!bOptions&&!bMap&&!bHelp&&Reading<0&&!Trade.Active()&&
       (!Market.IsValid()||!Market->Holding())&&(Press(EKeys::E)||Press(EKeys::Gamepad_FaceButton_Bottom))&&
       RoomVisit->Use(*this,*V,*PC))return;
    if(!BelowHill())if(auto* Goods=Market.Get())
    {
        if(Goods->Holding()&&(Press(EKeys::G)||Press(EKeys::Y)||Press(EKeys::R)||Press(EKeys::F9)||
            Press(EKeys::F3)||Press(EKeys::M)||Press(EKeys::O)||Press(EKeys::H)))Goods->Drop();
        if((Goods->Holding()||Goods->HasFocus())&&Goods->Input(V,PC))return;
    }
    if(!BelowHill()&&Press(EKeys::Y)&&!Study.bOpen&&!bOptions&&!bMap&&!bHelp&&Reading<0&&!Trade.Active())
    {
        if(!VisitGrove(V,PC,false,bGroveReturn))Notify(RegiaGuide::ENotice::Blocked);
        return;
    }
    if(!BelowHill()&&Press(EKeys::G)&&!Study.bOpen&&!bOptions&&!bMap&&!bHelp&&Reading<0&&!Trade.Active())
    {
        Depart(V,PC);
        return;
    }
    const bool Carrying=Market.IsValid()&&Market->Holding();
    const bool Use=Press(EKeys::E)||Press(EKeys::Gamepad_FaceButton_Bottom);
    if(Use&&ByBed(*V))
    {
        SleepAtHome(*V);
        return;
    }
    if(Use&&!Carrying&&Hinges&&Hinges->Action(*this,*V))return;
    if(Use&&!Carrying&&Vintage&&Vintage->Action(*this,*V))return;
    if(Use&&!Carrying&&EastWater&&EastWater->Action(*this,*V))return;
    if(!BelowHill()&&!Carrying&&Nearby<0&&Reading<0&&(!Market.IsValid()||!Market->HasFocus())&&
       (Press(EKeys::E)||Press(EKeys::Gamepad_FaceButton_Bottom))&&Pedestrians.IsValid())
    {
        FName Who;
        const bool Pad=Press(EKeys::Gamepad_FaceButton_Bottom);
        if(Pedestrians->Greet(Pad,&Who))
        {
            SpeakTo(Who,*V,*PC,Pad);
            return;
        }
    }
    if(!BelowHill()&&!Carrying&&PlaqueInput(V,PC))return;
    if(UseStudy(V,PC,Dt)){UpdateCursor(PC);return;}
    if(!BelowHill()&&!Carrying&&CounterInput(V,PC,Dt))return;
    const bool Guided=UseGuide(V,PC);
    UpdateCursor(PC);
    if(Guided)return;
    if(Press(EKeys::V)||Press(EKeys::Gamepad_RightThumbstick))
    {
        V->bShoulder=!V->bShoulder;
        V->bResetCamera=true;
    }
    if(Press(EKeys::L))ChangeHour(Held(EKeys::LeftShift)||Held(EKeys::RightShift));
    if(Press(EKeys::U))ChangeSkySpeed();
    if(Press(EKeys::T)||Press(EKeys::Gamepad_LeftThumbstick))TorchChoice=WantsTorch()?0:1;
    if(Press(EKeys::R)||V->GetActorLocation().Z < RegiaGuide::BelowShore)ResetVisitor(V,PC);
    float X=0,Y=0;
    PC->GetInputMouseDelta(X,Y);
    if(bSkipMouse){X=Y=0.f;bSkipMouse=false;}
    auto View=PC->GetControlRotation().GetNormalized();
    const float Lens=Preferences.Get(RegiaGuide::Lens);
    V->InspectLens(Held(EKeys::RightMouseButton)+Held(EKeys::Gamepad_RightShoulder)>0,
        int32(Press(EKeys::MouseScrollUp))-int32(Press(EKeys::MouseScrollDown)),
        Press(EKeys::Gamepad_LeftTrigger),Lens,Dt);
    // Keep the length of a mouse movement on screen predictable at high magnification.
    const float Ratio=FMath::Tan(FMath::DegreesToRadians(V->Sight->FieldOfView*.5f))
                     /FMath::Tan(FMath::DegreesToRadians(Lens*.5f));
    const float Zoom=FMath::Clamp(Ratio,.089f,1.f);
    const float Look=Preferences.Get(RegiaGuide::Speed)*Zoom;
    View.Yaw+=Zoom*X*.135f*Preferences.MouseScale()+Look*(Held(EKeys::Right)-Held(EKeys::Left)+PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX))*Dt*94.f;
    View.Pitch=FMath::Clamp(View.Pitch+Zoom*Y*.124f*Preferences.VerticalMouseScale()+
        Look*(Held(EKeys::Up)-Held(EKeys::Down)+PC->GetInputAnalogKeyState(EKeys::Gamepad_RightY))*Dt*71.f,-82.,86.);
    View.Roll=0;
    PC->SetControlRotation(View);
    const float Forward=Held(EKeys::W)-Held(EKeys::S)+PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY);
    const float Right=Held(EKeys::D)-Held(EKeys::A)+PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX);
    const auto Basis=FRotationMatrix(FRotator(0.,View.Yaw,0.));
    FVector Direction=Basis.GetUnitAxis(EAxis::X)*Forward+Basis.GetUnitAxis(EAxis::Y)*Right;
    if(!BelowHill())if(auto* Crowd=Pedestrians.Get())Direction=Crowd->Guide(V->GetActorLocation(),Direction);
    V->AddMovementInput(Direction.GetSafeNormal2D(),FMath::Min(1.,Direction.Size2D()));
    V->GetCharacterMovement()->MaxWalkSpeed=Held(EKeys::LeftShift)+Held(EKeys::Gamepad_LeftShoulder)>0?467:Held(EKeys::LeftControl)>0?81:176;
}
void ADistrictMode::Tick(float Dt)
{
    Super::Tick(Dt);
    auto* PC=GetWorld()->GetFirstPlayerController();
    auto* V=PC?Cast<AVisitor>(PC->GetPawn()):nullptr;
    if(!V||!Acoustics)return;
    if(bBenchmark)SampleFrame(V,Dt);
    // A close shop lamp can cover the screen. Keep its virtual shadow page
    // budget near the 1080p budget across window resizes and 4K captures.
    if(!GIsEditor&&!GUsingNullRHI)
    {
        int32 Width=0,Height=0;
        PC->GetViewportSize(Width,Height);
        if(Height>0&&Height!=ShadowHeight)
        {
            ShadowHeight=Height;
            auto* Bias=IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.ResolutionLodBiasLocal"));
            if(Bias&&(Bias->GetFlags()&ECVF_SetByMask)==ECVF_SetBySystemSettingsIni)
            {
                const float Level=1.f+FMath::Clamp(FMath::Log2(Height/1080.f),0.f,2.f);
                if(!FMath::IsNearlyEqual(Bias->GetFloat(),Level))Bias->SetWithCurrentPriority(Level);
                UE_LOG(LogTemp,Display,TEXT("REGIA local shadows %dx%d bias %.3f"),Width,Height,Bias->GetFloat());
            }
        }
    }
    const bool DoorTake=bFilm&&(FilmShot=="TestVaultDoor"||FCryptResident::Film(FilmShot));
    const bool PauseTake=bFilm&&(FilmShot=="TestPause"||FilmShot=="TestWarnings"||DoorTake);
    if(bInitial)
    {
        Last=V->GetActorLocation();bInitial=false;
        V->bShoulder=!bEyeProof;
        V->Yaw=PC->GetControlRotation().Yaw;
        PC->SetInputMode(FInputModeGameOnly());
        Intro=Test==TEXT("AreaRun")||Test==TEXT("DistrictTitles")?0.f:8.f;
        LoadDiscoveries();
        if(!bInspect&&!bFilm)ApplyPreferences(V);
        const bool StoryTake=bFilm&&(FilmShot=="TestCampaign"||FilmShot=="TheBell"||FilmShot=="TestChapter"||FilmShot=="Valley"||
            PauseTake||FilmShot=="TestInterface"||FilmShot=="TestSteps"||FilmShot=="TestArchive");
        const bool PreviewChapter=!bFirstHill&&!bInspect&&!bFilm&&FParse::Param(FCommandLine::Get(),TEXT("ChapterOne"));
        if(StoryTake)bPortuguese=FParse::Param(FCommandLine::Get(),TEXT("YardPT"));
        const bool GalataWalk=GetWorld()->GetMapName().EndsWith(TEXT("GalataWalk"));
        if(!GalataWalk&&!bManganaHome&&!bHillTour&&!bInspect&&!FParse::Param(FCommandLine::Get(),TEXT("RegiaModels"))&&
           (!bFilm||StoryTake||FilmShot=="Landfall"||FilmShot=="TestArrival"||FilmShot=="TestReturning"||FilmShot=="TestVisit"||FilmShot=="TestGalata"||FilmShot=="TestHunt"||
           FilmShot=="Journal"||FilmShot=="TestKnot"||FilmShot=="Balance"||FilmShot=="Knot"))
        {
            Journal=MakeShared<FYardJournal>();
            const bool Local=!bFilm&&!PreviewChapter&&!FParse::Param(FCommandLine::Get(),TEXT("NoYardSave"))
                &&!FParse::Param(FCommandLine::Get(),TEXT("BellVault"));
            Journal->Init(Local?LocalFile(TEXT("BlueKnot.json")):FString(),bPortuguese);
            if(!bFilm||StoryTake)
            {
                Chapter=MakeShared<FChapterRun>();
                Chapter->Init(*this);
            }
        }
        const bool AtCistern=RoomVisit&&!bFilm&&!bInspect&&FParse::Param(FCommandLine::Get(),TEXT("Basilica"));
        if(bManganaHome)
        {
            if(!bInspect&&(bFilm?FCryptResident::Film(FilmShot):FParse::Param(FCommandLine::Get(),TEXT("Expedition"))))
                CryptHome=MakeShared<FCryptResident>();
            if(!StartAtHome(V,PC))
            {
                if(bInspect){Finish(false,TEXT("Mangana home start blocked"));return;}
                Notify(RegiaGuide::ENotice::Blocked);
                UE_LOG(LogTemp,Warning,TEXT("REGIA Mangana home floor unavailable"));
            }
            else
            {
                if(!bInspect&&!bFilm)HourNotice=5.f;
                UE_LOG(LogTemp,Display,TEXT("REGIA ManganaHome resident upstairs"));
                if(!bInspect&&!bFilm)
                {
                    const TCHAR* Args=FCommandLine::Get();
                    const bool Arena=FParse::Param(Args,TEXT("RideTrial"));
                    // Only the First Hill game introduces a fresh expedition resident by boat.
                    // A busy, unreadable, recovered or returning profile stays in the loft.
                    const bool FirstCrossing=CryptHome&&CryptHome->Run&&
                        CryptHome->Run->Read().Revision==0&&FParse::Param(Args,TEXT("FirstHillGame"))&&
                        !FParse::Param(Args,TEXT("RegiaOpening"));
                    const bool Pier=!Arena&&(FirstCrossing||(!CryptHome&&
                        (FParse::Param(Args,TEXT("RideHome"))||
                         (!FParse::Param(Args,TEXT("ManganaHome"))&&!FParse::Param(Args,TEXT("HauntedLane"))&&
                          !FParse::Param(Args,TEXT("CheckDoors"))))));
                    Ride=MakeShared<FRide>();
                    if(!Ride->Begin(*this,*V,*PC,Pier,Arena))
                    {
                        Ride.Reset();
                        UE_LOG(LogTemp,Warning,TEXT("REGIA riding layer unavailable, using upstairs entry"));
                        if(FParse::Param(Args,TEXT("RideCheck")))RequestEngineExit(TEXT("RideCheck missing mount"));
                    }
                }
            }
        }
        else if(GalataWalk&&!bInspect&&!bFilm)
        {
            Ride=MakeShared<FRide>();
            if(!Ride->Begin(*this,*V,*PC,false,false))
            {
                Ride.Reset();
                UE_LOG(LogTemp,Warning,TEXT("REGIA Galata horse unavailable, walking instead"));
                if(FParse::Param(FCommandLine::Get(),TEXT("RideCheck")))RequestEngineExit(TEXT("RideCheck missing horse"));
            }
        }
        else if(AtCistern)
        {
            if(!RoomVisit->Approach(*this,*V,*PC))Notify(RegiaGuide::ENotice::Blocked);
        }
        else if(bSophiaStart||bGeorgeStart||!TourStart.IsEmpty())
        {
            if(!StartLandmarkVisit(V,PC))
            {
                if(bInspect){Finish(false,TEXT("Landmark landing unavailable"));return;}
                Notify(RegiaGuide::ENotice::Blocked);
            }
            // Arm only at first spawn. R also calls StartLandmarkVisit and must not replay the tip.
            else if(IsMilionWalk()&&!bFilm&&(!bInspect||bPreviewUI))Intro=MilionIntroSeconds;
        }
        else if(bHippodromeStart)
        {
            if(!VisitHippodrome(V,PC))
            {
                if(bInspect){Finish(false,TEXT("Hippodrome entry failed"));return;}
                Notify(RegiaGuide::ENotice::Blocked);
            }
        }
        else if(bGrovePier||bGroveStart)
        {
            if(!StartGroveVisit(V,PC))
            {
                if(bInspect){Finish(false,TEXT("Mangana entry failed"));return;}
                UE_LOG(LogTemp,Warning,TEXT("REGIA Mangana starting point blocked"));
            }
        }
        if((Test==TEXT("HouseHours")||Test==TEXT("ShoreHours"))&&!CheckStreetClock()){Finish(false,TEXT("House clock validation failed"));return;}
        if((RegiaSky::Stills(Test)||RegiaSky::MovingView(Test))&&!CheckSky()){Finish(false,TEXT("Sky cycle validation failed"));return;}
        if(Test==TEXT("VintageCycle")&&(!Vintage||!Vintage->CheckCycle()))
        {Finish(false,TEXT("Wine press joint or bowl validation failed"));return;}
        if(Test==TEXT("LightDesk")&&!TestStudy()){Finish(false,TEXT("Study validation failed"));return;}
        if(bBookmarkTest&&!TestPreferences(V)){Finish(false,TEXT("Settings validation failed"));return;}
        if(!bInspect&&(!bFilm||PauseTake))
        {
            PauseMenu=MakeShared<FRegiaPause>();
            PauseMenu->StartAtHome=RegiaInterface::IronActive()&&CryptHome&&
                (bFilm?FilmShot=="TestOpening":FParse::Param(FCommandLine::Get(),TEXT("RegiaOpening")));
        }
        if(!GalataWalk&&!PreviewChapter&&!AtCistern&&!bManganaHome&&!bHillTour)PrepareArrival();
        UE_LOG(LogTemp,Display,TEXT("REGIA visitor at %s"),*Last.ToString());
    }
    // A headless riding check has no foreground window on either shore.
    // Keep pausing an ordinary player's ride when the window loses focus.
    const bool RideTest=Ride&&FApp::IsUnattended()&&FParse::Param(FCommandLine::Get(),TEXT("RideCheck"));
    if(!bInspect&&!bFilm&&!RideTest&&bInBackground==FApp::HasFocus()&&
       !(bFirstHill&&FParse::Param(FCommandLine::Get(),TEXT("CheckDoors"))))
    {
        bInBackground=!bInBackground;
        GEngine->SetMaxFPS(bInBackground?15.f:Preferences.Get(RegiaGuide::Limit));
        bSkipMouse=true;
    }
    if(PauseMenu&&!Conversation)
    {
        if(PauseTake)
        {
            if(RecordYard(V,PC,Dt))return;
            if(FilmShot=="TestOpening")PauseMenu->RehearseOpening(*this,*V,*PC);
            else if(!DoorTake)PauseMenu->Rehearse(*this,*V,*PC);
        }
        if(CryptHome&&!PauseMenu->Open&&CryptHome->Handle(*this,*V,*PC,Dt))return;
        if(PauseMenu->Handle(*this,*V,*PC))return;
    }
    Time+=Dt;
    HourNotice=FMath::Max(0.f,HourNotice-Dt);
    if(!bInspect&&!bFilm&&!Conversation&&!Yard&&(!Journal||!Journal->Open)&&(!Chapter||!Chapter->Book.Open)&&!bHoldTime&&!bInBackground&&
       !bFreeze&&!bPhotograph&&!Study.bOpen&&!bMap&&!bOptions&&!bHelp)
        AdvanceHour(Dt);
    else if(bInspect&&Celestial.bActive&&(Test==TEXT("WalkFilm")||HarbourTake(Test)))
        AdvanceHour(Dt);
    if(Hinges&&!bInBackground)Hinges->Tick(*this,*V,Dt);
    if(Vintage&&!bInBackground)Vintage->Tick(*this,*V,Dt);
    if(EastWater&&!bInBackground)EastWater->Tick(*this,*V,Dt);
    NoticeSeconds=FMath::Max(0.f,NoticeSeconds-Dt);
    ArrivalFade=FMath::Max(0.f,ArrivalFade-Dt);
    RelicView=FMath::FInterpConstantTo(RelicView,Reading==Relic?1.f:0.f,FMath::Min(Dt,.083f),2.f);
    Grade(V,Dt);
    // Keep the visitor's reading time through slow startup frames or an Alt-Tab.
    if(Intro>0.f)
    {
        const float Step=IsMilionWalk()?(bInBackground?0.f:FMath::Min(Dt,.1f)):Dt;
        Intro=FMath::Max(0.f,Intro-Step);
    }
    GlassNotice=FMath::Max(0.f,GlassNotice-Dt);
    FlightNotice=FMath::Max(0.f,FlightNotice-Dt);
    if(!ViewFile.IsEmpty()&&!bViewPending&&!FScreenshotRequest::IsScreenshotRequested())
    {
        FlyStatus=IFileManager::Get().FileSize(*(ViewFile+TEXT(".png")))>0?1:2;
        FlightNotice=2.4f;
        ViewFile.Reset();
    }
    if(bFlying&&!GUsingNullRHI)
    {
        // Anticipate a fast pass across a block, keeping the camera view
        // itself as the primary streaming origin. No synchronous loads.
        int32 W=0,H=0;
        PC->GetViewportSize(W,H);
        const float ViewSize=float(W)/FMath::Tan(.5f*FMath::DegreesToRadians(FlyFov));
        IStreamingManager::Get().AddViewInformation(FlyEye,float(W),ViewSize,1.28f,false,0.f,nullptr,GetWorld());
        if(!FlyVelocity.IsNearlyZero())
            IStreamingManager::Get().AddViewInformation(FlyEye+FlyVelocity*.36,float(W),ViewSize,.85f,false,0.f,nullptr,GetWorld());
        FlyVelocity=FVector::ZeroVector;
    }
    const auto VisitorPosition=Yard&&Yard->Active()?Yard->Eye:ReviewPosition(V);
    Acoustics->Listen(VisitorPosition,Dt,bNight);
    StepBarrier(Dt);
    if(!bFreeze)StepGrove(Dt,VisitorPosition);
    if(Time>=NextLightUpdate)
    {
        NextLightUpdate=Time+.048f;
        for(int32 J=0;J<Lamps.Num();++J)if(auto* L=Lamps[J].Get())
        {
            const float Output=LampScale(LampUses[J]);
            if(Output<=0.f)continue;
            if(FVector::DistSquared(L->GetActorLocation(),VisitorPosition)>FMath::Square(3800.))continue;
            const float T=Time+J*3.785f;
            const float Flicker=1.f+.043f*FMath::Sin(8.47f*T)+.023f*FMath::Sin(20.f*T);
            L->GetLightComponent()->SetIntensity(LampOutputs[J]*LightValue(FLightStudy::Flame)*Flicker*Output);
        }
    }
    auto Here=V->GetActorLocation();
    const bool Grounded=V->GetCharacterMovement()->IsMovingOnGround();
    const float Delta=FVector::Dist2D(Here,Last);
    if(Grounded&&Delta<64.f)Travelled+=Delta;
    if(!Ride||!Ride->InSaddle())V->PoseVisitor(this,Dt,Delta,Grounded);
    Last=Here;
    if(Journal&&Journal->Stage==6&&!Journal->Trace.IsValid()&&Pedestrians.IsValid())
        Journal->Place(*Pedestrians.Get());
    // Rehearsal ticks count playable frames. A streamed room can take
    // different numbers of real frames to load on warm and cold machines.
    if(bFilm&&FilmShot=="TestSteps"&&RoomVisit&&RoomVisit->Busy()&&RoomVisit->Tick(*this,*V,*PC,Dt))return;
    if(bFilm&&!PauseTake&&RecordYard(V,PC,Dt))return;
    if(Conversation)
    {
        if(!bInBackground)Converse(*V,*PC,Dt);
        return;
    }
    if(Arrival&&StepArrival(V,PC,Dt))return;
    if(RoomVisit&&RoomVisit->Tick(*this,*V,*PC,Dt))return;
    if(Ride&&Ride->Tick(*this,*V,*PC,Dt))return;
    if(!bInspect)
    {
        const bool FreeHands=GalataIndex<0&&!bFlying&&!bHelp&&!bMap&&!bOptions&&!Study.bOpen&&!Trade.Active()&&
            Reading==INDEX_NONE&&(!Market.IsValid()||!Market->Holding());
        if(Chapter)
        {
            const bool Handled=Chapter->Tick(*this,*V,*PC,Dt,FreeHands&&!bPhotograph);
            if(bFilm&&FilmShot=="TestCampaign")RegiaCampaign::FilmAudio(*this);
            else if(bFilm&&!PauseTake&&FilmShot!="TestInterface"&&FilmShot!="TestSteps"&&FilmShot!="TestArchive")Chapter->FilmAudio(*this);
            if(Handled)return;
        }
        if(!BelowHill()&&Journal&&!Yard&&!bInBackground)
        {
            if(!Trade.Active())Journal->Receipt(Trade.Orders,bPortuguese);
            const bool Before=bPortuguese;
            if(Journal->Handle(*PC,bPortuguese,FreeHands&&!bPhotograph,bFirstHill))
            {
                if(!bFilm&&Before!=bPortuguese)SavePreferences();
                Intro=0;V->GetCharacterMovement()->StopMovementImmediately();bSkipMouse=true;
                return;
            }
            if(FreeHands&&!bPhotograph)Journal->Flash=FMath::Max(0.f,Journal->Flash-Dt);
        }
        // B is the pier shortcut on the map. Give M priority when
        // opening the map and selecting the pier in the same frame.
        const bool YardKey=PC->WasInputKeyJustPressed(EKeys::B)&&!PC->WasInputKeyJustPressed(EKeys::M);
        const bool PalaceDoor=CryptHome&&CryptHome->PalaceDoor(*this,*V);
        const bool Descend=FreeHands&&(PC->WasInputKeyJustPressed(EKeys::E)||
            PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom))&&(PalaceDoor||FDelveDoor::Here(*this,*V));
        if(!BelowHill()&&(!Yard||!Yard->Active())&&!bInBackground&&(bOpenYard||Descend||YardKey||
           PC->WasInputKeyJustPressed(EKeys::F6)||(PC->WasInputKeyJustPressed(EKeys::Gamepad_LeftThumbstick)&&
           !PC->IsInputKeyDown(EKeys::Gamepad_RightShoulder)))
           &&FreeHands&&Pedestrians.IsValid()&&Pedestrians->HasVisitor())
        {
            const bool OpenVault=Descend||(bOpenYard&&FParse::Param(FCommandLine::Get(),TEXT("BellVault")));
            const bool OpenCrossing=bOpenYard&&FParse::Param(FCommandLine::Get(),TEXT("YardCrossing"));
            const bool OpenGallery=bOpenYard&&FParse::Param(FCommandLine::Get(),TEXT("YardGallery"));
            const bool OpenHunt=OpenCrossing||(bOpenYard&&FParse::Param(FCommandLine::Get(),TEXT("YardHunt")));
            bOpenYard=false;
            if(Descend&&CryptHome&&!CryptHome->Depart(PalaceDoor))return;
            Yard=MakeShared<FYard>();
            if(OpenVault)Yard->Vault=MakeShared<FDelve>(*Yard);
            Yard->Start(this,V,PC);
            if(OpenVault)
            {
                FString VaultMode,VaultWeapon;
                FParse::Value(FCommandLine::Get(),TEXT("VaultMode="),VaultMode);
                FParse::Value(FCommandLine::Get(),TEXT("VaultWeapon="),VaultWeapon);
                Yard->UsingPad=Descend&&PC->WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom);
                Yard->TestOnly=DoorTake;
                Yard->Vault->Begin(FDelve::Option(VaultMode),FName(*VaultWeapon),
                    FParse::Param(FCommandLine::Get(),TEXT("VaultCloseView")),Descend&&CryptHome?CryptHome->Run:nullptr);
                UE_LOG(LogTemp,Display,TEXT("REGIA Bell Vault open mode=%d weapon=%s"),
                    int32(Yard->Vault->Read().Mode),*Yard->Fighters[0].Weapon().ToString());
            }
            else if(!OpenHunt&&OpenGallery)
                Yard->GalleryRequest=Yard->Profile.Gear.FindRef("weapon");
            else if(OpenHunt)
            {
                // Opening the bestiary alone must not edit the visitor's save.
                Yard->Profile.Mode="hunt";
                if(OpenCrossing)
                {
                    Yard->Profile.Quarry="keeper";
                    Yard->Profile.Relay=true;
                }
                Yard->OpenMenu("train");
                Yard->UpdateCamera(0,16.f/9.f);
            }
            Yard->Pending=true;
        }
        if(Yard&&Yard->Active())
        {
            const bool Before=bPortuguese;
            const bool Temporary=Yard->Vault.IsValid();
            Yard->Tick(this,V,PC,Dt);
            if(!bFilm&&Before!=bPortuguese)SavePreferences();
            if(Journal&&!Temporary)Journal->Practice(*Yard);
            if(!Yard->Active())
            {
                if(!Temporary&&(!Yard->Origin.IsNone()||!StreetGear.IsEmpty()))
                    StreetGear=(Yard->HasNext?Yard->NextBuild:Yard->Profile).Gear;
                if(!Temporary&&!Yard->SaveEnabled&&(Yard->ProfileReadOnly||!Yard->Origin.IsNone()||!StreetGear.IsEmpty()))
                    SessionOutfit=Yard->RememberVisit();
                if(Yard->ProfileReadOnly)Notify(RegiaGuide::ENotice::GearTemporary);
                Yard.Reset();bSkipMouse=true;bCursorVisible=false;
                if(Temporary&&CryptHome)CryptHome->Return(*this,*V,*PC);
            }
            return;
        }
    }
    if(!BelowHill())
    {
        FindSite(V,PC,Dt);
        if(auto* People=Pedestrians.Get())People->LookForNeighbour(V,PC,this);
        if(auto* Goods=Market.Get())
        {
            Goods->Update(this,V,PC,Dt);
            if(Goods->Holding()){Nearby=INDEX_NONE;Trade.bInReach=false;}
        }
    }
    if(bInspect&&(Test==TEXT("Pottery")||Test==TEXT("MarketDay")||Test==TEXT("MarketShoulder")||Test==TEXT("QuayTrade")||Test==TEXT("QuayShoulder")))TestPottery(V,PC,Dt);
    else if(bInspect&&(Test==TEXT("SeaDrop")||Test==TEXT("SeaFilm")))TestSea(V,PC,Dt);
    else if(bInspect&&Test==TEXT("BreadTrade"))TestTrade(V,PC,Dt);
    else if(bInspect&&(Test==TEXT("Galata")||Test==TEXT("GalataShow")||Test==TEXT("GalataChain")))GalataCheck(V,PC,Dt);
    else if(bInspect&&Test==TEXT("Flight"))FlightCheck(V,PC,Dt);
    else if(bInspect&&Test==TEXT("WalkFilm"))WalkFilm(V,PC,Dt);
    else if(bInspect)Inspect(V,PC,Dt);
    else if(!bInBackground)Move(V,PC,Dt);
}

void ADistrictMode::SampleFrame(AVisitor* V,float Dt)
{
    // Real elapsed time is measured separately from game DeltaTime. GPU,
    // game, render and RHI timings follow UE's unit display, in milliseconds.
    const double Now=FPlatformTime::Seconds();
    const double Frame=LastSample>0?1000.*(Now-LastSample):0.;
    LastSample=Now;
    if(Now>=SampleMemoryAt)
    {
        SampleMemoryAt=Now+.253;
        FRHIMemoryStats Mem;
        FTextureMemoryStats Tex;
        RHIGetMemoryStats(Mem);
        RHIGetTextureMemoryStats(Tex);
        VRAM=Mem.UsedLocal/1048576.;
        Budget=Mem.BudgetLocal/1048576.;
        Streamed=Tex.StreamingMemorySize/1048576.;
        NonStreamed=Tex.NonStreamingMemorySize/1048576.;
        Pool=Tex.TexturePoolSize/1048576.;
        Resident=FPlatformMemory::GetStats().UsedPhysical/1048576.;
        Wanting=IStreamingManager::Get().GetNumWantingResources();
    }
    const auto Here=V->GetActorLocation();
    SampleCSV.Appendf(TEXT("%.6f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%d,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d,%u,%.3f,%.3f,%.3f,%.2f,%d,%d,%d,%.2f,%.2f,%d,%d,%.2f\n"),
        Now-GStartTime,1000.*Dt,Frame,FPlatformTime::ToMilliseconds(GGameThreadTime),FPlatformTime::ToMilliseconds(GRenderThreadTime),
        FPlatformTime::ToMilliseconds(GRHIThreadTime),FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles(0)),
        GNumDrawCallsRHI[0],GNumPrimitivesDrawnRHI[0],VRAM,Budget,Streamed,NonStreamed,Pool,Resident,Wanting,
        FShaderPipelineCache::NumPrecompilesRemaining(),Here.X*.01,Here.Y*.01,Here.Z*.01,V->GetControlRotation().Yaw,Leg,int32(bNight),int32(V->GetVelocity().Size2D()>8.),
        V->Arm,V->Lateral,int32(V->bBody),int32(V->bFocus),V->GetControlRotation().Pitch);
}
void ADistrictMode::Finish(bool bOK,const FString& Comment)
{
    if(auto* C=Pedestrians.Get())
        if(!C->FlushCrowdTrace(CaptureDir))bOK=false;
    if(bBenchmark&&!FFileHelper::SaveStringToFile(SampleCSV,*(CaptureDir/TEXT("frames.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))bOK=false;
    const FPlatformMemoryStats Memory=FPlatformMemory::GetStats();
    const auto* Client=GetWorld()->GetGameViewport();
    const FIntPoint Size=Client && Client->Viewport ? Client->Viewport->GetSizeXY() : FIntPoint(0,0);
    const auto* Screen=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"));
    FString Record=FString::Printf(TEXT("passed=%d\ncomment=%s\nstops=%d\nfootfalls=%d\nsounds=%d\nlamps=%d\npeakResidentMiB=%lld\nmetres=%.2f\nmaxFloorErrorCm=%.2f\nmaxAirborneSec=%.3f\nwidth=%d\nheight=%d\nscreenPercent=%.2f\n"),
        bOK,*Comment,Leg,StepCount,Acoustics->Count(),Lamps.Num(),int64(Memory.PeakUsedPhysical/1048576),Travelled*.01,MaximumFloorError,MaxAirborne,Size.X,Size.Y,Screen?Screen->GetFloat():0.f);
    if(auto* PC=GetWorld()->GetFirstPlayerController())
        if(auto* V=Cast<AVisitor>(PC->GetPawn()))
            Record+=FString::Printf(TEXT("thirdPerson=%d\ncameraHits=%d\nshortestArmCm=%.2f\nchaseFrames=%d\ncloseFrames=%d\ncentreFrames=%d\nmaxRetractCm=%.1f\nmaxEngageStepCm=%.1f\n"),V->bShoulder?1:0,V->Obstructions,V->ShortestArm,V->ChaseFrames,V->EyeFrames,V->WallSwitches,V->CameraSnap,V->MaxEngageStep);
    FString UIStyle;
    if(RegiaInterface::RequestedStyle(UIStyle))
        Record+=TEXT("UI style v1 ")+UIStyle+TEXT("\n");
    Record+=bFirstHill?TEXT("UI map v1 FirstHill\n"):TEXT("UI map v1 HagiaSophia\n");
    Record+=FString::Printf(TEXT("inspectionSeconds=%.3f\n"),Time);
    Record+=FString::Printf(TEXT("areaTitles=%d\n"),SeenLandmarks.Num())+DiscoveryAudit;
    Record+=FString::Printf(TEXT("groveDoors=%d\ngrovePeakShut=%d\ngroveReopened=%d\ngroveRemainingShut=%d\n"),
        GroveDoors,GrovePeak,GroveReopened,GroveClosed);
    if(bFirstHill)
        Record+=FString::Printf(TEXT("firstHill=1\nhillShutters=%d\nhillPeakShut=%d\nhillReopened=%d\nhillRemainingShut=%d\n"),
            HillShutters,HillPeak,HillReopened,HillClosed);
    if(RoomVisit&&Test.StartsWith(TEXT("Cistern")))Record+=RoomVisit->Report();
    if(IsGroveReview())
        Record+=FString::Printf(TEXT("groveArea=%d\ngroveBelow=%d\n"),int32(bSawGroveArea),int32(bSawCryptArea));
    if(Test==TEXT("SeaDrop")||Test==TEXT("SeaFilm")||Test==TEXT("TideWatch")||HarbourTake(Test))Record+=TradeAudit;
    if(Test==TEXT("SeaFilm"))
        Record+=FString::Printf(TEXT("framesPerSecond=30\nframes=%d\nleadIn=%.4f\n"),ProofFrame,FilmStart);
    if(Test==TEXT("BreadTrade"))
        Record+=FString::Printf(TEXT("orders=%d\ncoins=%d\nbread=%d\nmeals=%d\nactions=%d\n"),Trade.Orders,Trade.Coins,Trade.bBread?1:0,Trade.Meals,TradeCheck)+TradeAudit;
    if(Test==TEXT("Plaques")||Test==TEXT("PlaqueText")||Test==TEXT("RelicStudy"))
        Record+=FString::Printf(TEXT("guideStands=%d\nreadChecks=%d\n"),Guides.Num(),ReadChecks);
    if(Test==TEXT("WellGreetings"))Record+=FString::Printf(TEXT("greetingChecks=%d\n"),ReadChecks);
    if(Test==TEXT("LightDesk"))Record+=FString::Printf(TEXT("lightChecks=%d\n"),StudyChecks);
    if(Test==TEXT("Flight"))Record+=FString::Printf(TEXT("flightChecks=%d\n"),FlightChecks);
    if(ArchitecturalView(Test))Record+=TEXT("aerial=1\n");
    if(RegiaSky::Stills(Test)||RegiaSky::MovingView(Test))
    {
        if(RegiaSky::MovingView(Test))Record+=FString::Printf(TEXT("framesPerSecond=%d\nframes=%d\n"),
            FMath::RoundToInt32(1./FApp::GetFixedDeltaTime()),ProofFrame);
        Record+=FString::Printf(TEXT("skyChecks=%d\nskyShots=%d\n"),Celestial.Checks,Celestial.Shots);
        FFileHelper::SaveStringToFile(Celestial.Log,*(CaptureDir/TEXT("sky.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    }
    if(Celestial.bActive&&(Test==TEXT("WalkFilm")||HarbourTake(Test)))
        Record+=FString::Printf(TEXT("filmSky=%.4f\nfilmLunarDay=%d\n"),Celestial.Frame.Seconds,Celestial.Week.LunarDay);
    if(Test==TEXT("WalkFilm"))
        Record+=FString::Printf(TEXT("framesPerSecond=30\nframes=%d\nleadIn=%.4f\norders=%d\ncoins=%d\nbread=%d\n"),ProofFrame,FilmStart,Trade.Orders,Trade.Coins,int32(Trade.bBread))+TradeAudit;
    if(Test==TEXT("BakeryFilm")||Test==TEXT("WellFilm")||Test==TEXT("TideWatch")||HarbourTake(Test))Record+=TEXT("framesPerSecond=30\n");
    Acoustics->Close(CaptureDir);
    Record+=Acoustics->Report();
    if(auto* C=Pedestrians.Get())
        Record+=FString::Printf(TEXT("peakResidents=%d\nclosePasses=%d\nnearestSolidCm=%.2f\ncontactFrames=%d\nauditSamples=%d\nwaits=%d\n"),C->MaxVisible,C->ClosePasses,C->Nearest,C->Contacts,C->Updates,C->Stalls);
    if(auto* C=Pedestrians.Get())Record+=C->MotionReport();
    if(bBookmarkTest)Record+=FString::Printf(TEXT("bookmarks=%d\npreferences=%d\n"),BookmarksChecked,BookmarksChecked>0);
    if(Market.IsValid())Record+=Market->Summary();
    if(Pedestrians.IsValid())Record+=FString::Printf(TEXT("carryPoses=%d\ncarryMissCm=%.2f\n"),
        Pedestrians->GripPoses,Pedestrians->GripMiss);
    FFileHelper::SaveStringToFile(Record,*(CaptureDir/TEXT("result.txt")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    UE_LOG(LogTemp,Display,TEXT("REGIA ends %s"),*Record);
    RequestEngineExit(TEXT("Inspection finished"));
}
void ADistrictMode::Inspect(AVisitor* V,APlayerController* PC,float Dt)
{
    if(Time<1.15f)return;
    if(!Route.IsValidIndex(Leg))
    {
        if(bManganaHome&&(Test==TEXT("HomeWalk")||Test==TEXT("HomeDusk")))
        {
            const bool Dusk=Test==TEXT("HomeDusk");
            const auto Count=Pedestrians.IsValid()?Pedestrians->GroveCensus():FIntVector(-1,-1,-1);
            if(Route.IsEmpty()||Journal||Arrival||Chapter||Count.Y!=0||Count.Z!=0||Count.X!=(Dusk?0:16)||
               GroveDark!=0.f||GroveVeil!=0.f||HillClosed!=(Dusk?HillShutters:0)||
               !Pedestrians.IsValid()||!Pedestrians->CheckBakehouses(Route[0].Point)||
               FVector::Dist2D(V->GetActorLocation(),Route[0].Point)>36.)
            {Finish(false,TEXT("Resident return, counter, or curfew mismatch"));return;}
            // The last pose settles for several frames. Emit one receipt
            // while continuing to check the street and counter every tick.
            if(!DiscoveryAudit.Contains(TEXT("homeReturn=")))
                DiscoveryAudit+=TEXT("homeReturn=1\nhomeWorkers=3\nresidentSpectres=0\n");
        }
        if(Test.StartsWith(TEXT("Cistern"))&&(!RoomVisit||!RoomVisit->Passed(Test)))
        {Finish(false,TEXT("Cistern streaming or mechanism checks incomplete"));return;}
        if(Test==TEXT("AreaRun")&&!CheckedAreaRun())
        {Finish(false,TEXT("Area notices or chimes out of sequence"));return;}
        if((Wait+=Dt)>.45f)Finish(true,TEXT("Complete"));
        return;
    }
    const FWaypoint& W=Route[Leg];
    if(!bApproach&&Test==TEXT("Layers")&&!GlassSetting(!W.Label.StartsWith(TEXT("Ground"))))
    {
        Finish(false,TEXT("Missing alternative mosaic layer"));return;
    }
    const bool LensTest=Test==TEXT("StudyLens");
    const float BaseLens=Preferences.Get(RegiaGuide::Lens);
    if(LensTest)
    {
        const int32 Scroll[]={0,0,1,1,1,1,1,-1,0,0,0,0};
        const int32 Goal[]={0,0,1,2,3,4,4,3,4,0,0,0};
        if(Leg>=UE_ARRAY_COUNT(Scroll))
        {
            Finish(false,TEXT("Unexpected lens step"));return;
        }
        const bool Focus=Leg!=0&&Leg!=10;
        V->InspectLens(Focus,!bApproach?Scroll[Leg]:0,!bApproach&&(Leg==8||Leg==9),BaseLens,Dt);
        if(V->bFocus!=Focus||V->FocusStep!=Goal[Leg])
        {
            Finish(false,TEXT("Incorrect focus setting"));return;
        }
    }
    else V->Sight->SetFieldOfView(W.Fov);
    if(Test==TEXT("AvatarRun")&&!bBenchmark&&!GUsingNullRHI)
    {
        // Sample the live chase camera as well as the settled stop frames.
        // Maintain the same 30 Hz simulation with or without rendering.
        if((ProofFrame++%3)==0)
            FScreenshotRequest::RequestScreenshot(CaptureDir/FString::Printf(TEXT("Moving_%04d.png"),ProofFrame),false,false,false);
    }
    if(Test==TEXT("Portrayal"))
    {
        // Resolve the actual poses at repeatable times, including both
        // sides of the transaction and the first flexion of the hands.
        constexpr float At[]={7.19f,8.25f,9.52f,1.78f,3.69f,4.21f,.58f,1.22f,6.53f};
        if(Leg>=UE_ARRAY_COUNT(At)){Finish(false,TEXT("Unknown pose"));return;}
        ProofTime=At[Leg];
    }
    if(Test==TEXT("BakeryFilm")||Test==TEXT("WellFilm")||Test==TEXT("TideWatch")||HarbourTake(Test))
    {
        // Offscreen animation review. Fixed cameras at the same eye height
        // as the visitor. Advance the actual rig by one sample per image.
        if(bBenchmark||!W.Teleport||GUsingNullRHI||W.Pause<=0.f||W.Pause>40.f)
        {
            Finish(false,TEXT("Invalid shot"));return;
        }
        if(!bApproach)
        {
            Go(V,PC,W.Point+FVector(0.,0.,91.),W.Rotation);
            if(W.Dusk!=bNight)SetLight(W.Dusk);
            if(HarbourTake(Test))TorchChoice=0;
            bApproach=true;
            ProofTime=0.f;
            ProofFrame=0;
            return;
        }
        if((Wait+=Dt)<(Leg==0?5.4f:3.4f))return;
        if(!V->GetCharacterMovement()->IsMovingOnGround()||FVector::Dist2D(W.Point,V->GetActorLocation())>18.)
        {
            Finish(false,TEXT("Camera moved from ")+W.Label);return;
        }
        if((Test==TEXT("TideWatch")||HarbourTake(Test))&&ProofFrame==0)
            TradeAudit+=FString::Printf(TEXT("shot.%s=%.5f,%d\n"),*W.Label,Time-Dt,FMath::RoundToInt(W.Pause*30.f));
        ProofTime=ProofFrame/30.f;
        FScreenshotRequest::RequestScreenshot(CaptureDir/(W.Label+FString::Printf(TEXT("_%04d.png"),ProofFrame)),false,false,false);
        if(++ProofFrame>=FMath::RoundToInt(W.Pause*30.f))
        {
            UE_LOG(LogTemp,Display,TEXT("REGIA filmed %s frames=%d"),*W.Label,ProofFrame);
            Leg++;Wait=0.f;bApproach=false;
        }
        return;
    }
    if(ArchitecturalView(Test))
    {
        // A film path supplies one eye pose and one sky time per frame.
        // The first pose absorbs streaming. Every subsequent simulation
        // tick records exactly one frame, with the same live people and sky.
        if(Test==TEXT("SkyReel"))
        {
            if(!FApp::UseFixedTimeStep()||GUsingNullRHI||Route.Num()>3600||
               FMath::Abs(FApp::GetFixedDeltaTime()-1./30.)>.00001||
               !FMath::IsFinite(W.Pause)||W.Pause<0.f||W.Pause>=RegiaSky::Period||
               (Leg>0&&W.Pause<Route[Leg-1].Pause))
            {Finish(false,TEXT("Expected 30 Hz, ordered sky times and a single calendar day"));return;}
            if(!bApproach)
            {
                V->SetActorEnableCollision(false);
                V->GetCharacterMovement()->DisableMovement();
                Go(V,PC,W.Point+FVector(0.,0.,89.9),W.Rotation);
                SeekSky(W.Pause);
                bApproach=true;
            }
            if((Wait+=Dt)<5.4f)return;
            if(Leg>0)
            {
                V->SetActorLocationAndRotation(W.Point+FVector(0.,0.,89.9),FRotator(0.,W.Rotation.Yaw,0.),false);
                PC->SetControlRotation(W.Rotation);
                V->Yaw=W.Rotation.Yaw;
                SeekSky(W.Pause,false);
            }
            if(!CaptureSky(W)){Finish(false,TEXT("Sky mismatch at ")+W.Label);return;}
            FScreenshotRequest::RequestScreenshot(CaptureDir/(W.Label+TEXT(".png")),false,false,false);
            ++ProofFrame;
            ++Leg;
            return;
        }
        if(!bApproach)
        {
            V->SetActorEnableCollision(false);
            V->GetCharacterMovement()->DisableMovement();
            // Blender and saved F12 routes specify a 169.9 cm camera.
            // AVisitor::CalcCamera adds 80 cm above the actor origin.
            Go(V,PC,W.Point+FVector(0.,0.,Test==TEXT("Plates")?91.:89.9),W.Rotation);
            if(Test==TEXT("SkyFilm"))
            {
                if(!FApp::UseFixedTimeStep()||Route.Num()!=1||W.Pause<5.f||W.Pause>60.f||
                   FApp::GetFixedDeltaTime()<1./121.||FApp::GetFixedDeltaTime()>1./14.)
                {Finish(false,TEXT("SkyFilm requires one 5-60 second fixed-step take"));return;}
                ProofFrame=0;
                // The film opens just before the chosen day's dawn. Advance
                // through the seam once, preserving the Moon's continuity.
                Celestial.Week.Advance(-1);
                SeekSky(RegiaSky::FilmTime(0,1));
            }
            else if(RegiaSky::Stills(Test))
            {
                if(!CaptureSky(W)){Finish(false,TEXT("Sky mismatch at ")+W.Label);return;}
            }
            else if(Test==TEXT("PackViews"))
            {
                // The same day clock as play, sampled once per photograph.
                static constexpr int32 Days[]={1,1,2,3,3,3,3,4,5,6,0};
                static constexpr float Clock[]={7.f,72.f,78.f,349.f,357.f,366.f,361.f,183.f,719.5f,357.f,357.f};
                static_assert(UE_ARRAY_COUNT(Days)==UE_ARRAY_COUNT(Clock));
                if(Route.Num()!=UE_ARRAY_COUNT(Days)||!Celestial.Week.Restore(Days[Leg]))
                {Finish(false,TEXT("Landing schedule mismatch"));return;}
                HourSeconds=Clock[Leg];
            }
            else if(bNight!=W.Dusk)SetLight(W.Dusk);
            if(Test==TEXT("GroveFlight")||Test==TEXT("GroveHours"))TorchChoice=0;
            bApproach=true;
            return;
        }
        if(Test==TEXT("SkyFilm"))
        {
            if((Wait+=Dt)<5.4f)return;
            const int32 Frames=FMath::RoundToInt32(W.Pause/FApp::GetFixedDeltaTime());
            const double FilmSecond=RegiaSky::FilmTime(ProofFrame,Frames);
            const bool AcrossDawn=ProofFrame>0&&FilmSecond<Celestial.Frame.Seconds;
            SeekSky(FilmSecond+(AcrossDawn?RegiaSky::Period:0.),false);
            FWaypoint Shot=W;
            Shot.Label+=FString::Printf(TEXT("_%04d"),ProofFrame);
            if(!CaptureSky(Shot)){Finish(false,TEXT("Sky mismatch at ")+Shot.Label);return;}
            if(!GUsingNullRHI)FScreenshotRequest::RequestScreenshot(CaptureDir/(Shot.Label+TEXT(".png")),false,false,false);
            if(++ProofFrame==Frames)
            {
                UE_LOG(LogTemp,Display,TEXT("REGIA filmed %s frames=%d"),*W.Label,ProofFrame);
                Leg++;Wait=0.f;bApproach=false;
            }
            return;
        }
        if((Wait+=Dt)<W.Pause+(Leg==0?2.25f:0.f))return;
        if(Test==TEXT("PackViews")||Test==TEXT("VigilViews"))
        {
            if(!Pedestrians.IsValid()||!Pedestrians->CheckShifts(*this,Test==TEXT("VigilViews")))
            {Finish(false,TEXT("Street shift mismatch at ")+W.Label);return;}
            DiscoveryAudit+=FString::Printf(TEXT("schedule.%s=%d,%.2f\n"),*W.Label,Celestial.Week.Day,HourSeconds);
        }
        if(bPreviewUI&&Test==TEXT("GroveFlight")&&W.Label==TEXT("DayRest"))
        {
            if(!Celestial.bActive){Finish(false,TEXT("Missing live sky"));return;}
            ChangeSkySpeed();
        }
        if(!GUsingNullRHI)FScreenshotRequest::RequestScreenshot(CaptureDir/(W.Label+TEXT(".png")),false,false,false);
        if(auto* C=Pedestrians.Get())C->MarkCrowdStop(W.Label);
        if(Test==TEXT("GroveHours"))
        {
            // Count actual leaf transforms as well as the clock's target state.
            int32 Closed=0,Open=0;
            for(const auto& Door:StreetParts)
            {
                if(Door.Kind!=0||!Door.Owner.IsValid())continue;
                const auto Change=(Door.Owner->GetActorRotation()-Door.Origin.Rotator()).GetNormalized();
                if(FMath::Abs(Change.Yaw)<.1)++Closed;
                if(FMath::Abs(Change.Yaw-102.)<.1)++Open;
            }
            const auto Counts=Pedestrians.IsValid()?Pedestrians->GroveCensus():FIntVector(-1,-1,-1);
            DiscoveryAudit+=FString::Printf(TEXT("grove.%s=%d,%d,%d,%d,%d\n"),
                *W.Label,Open,Closed,Counts.X,Counts.Y,Counts.Z);
            const bool Day=W.Label==TEXT("Open")||W.Label==TEXT("OpenAgain");
            const bool Full=W.Label==TEXT("Patrol");
            if((Day&&(Open!=16||Counts!=FIntVector(16,0,0)))||
               (Full&&(Closed!=16||Counts!=FIntVector(0,20,6))))
            {Finish(false,TEXT("Mangana staging failed at ")+W.Label);return;}
        }
        UE_LOG(LogTemp,Display,TEXT("REGIA elevated view %d %s"),Leg,*W.Label);
        Leg++;Wait=0.f;bApproach=false;
        return;
    }
    auto Here=V->GetActorLocation();
    const bool Loading=bBookmarkTest&&W.Label.StartsWith(TEXT("Restore"));
    if(!Loading&&(W.Dusk!=bNight||W.Late!=bLateNight))SetStreetHour(W.Dusk,W.Late);
    if(!bApproach)
    {
        if(Reading>=0&&(!UsePlaque(V,false,true,false)||Reading!=INDEX_NONE))
        {
            Finish(false,TEXT("Reader did not close"));return;
        }
        if(Test==TEXT("LightDesk"))Study.Page=Leg%FLightStudy::Pages;
        if(Test==TEXT("LampRange")||Test==TEXT("DockShift"))TorchChoice=0;
        if(Test==TEXT("WatchLight"))
        {
            if(W.Label==TEXT("Off")||W.Label==TEXT("Relit")||W.Label==TEXT("Manual"))
                TorchChoice=WantsTorch()?0:1;
            if(WantsTorch()!=(W.Label!=TEXT("Off")&&W.Label!=TEXT("Morning")))
            {Finish(false,TEXT("Torch before or after an hour change"));return;}
        }
        if(Test==TEXT("LightSweep"))
        {
            Study.Preset(FCString::Atoi(*W.Label.Right(1)));
            SetLight(W.Dusk);
        }
        if(W.Teleport)
        {
            if(Test==TEXT("MilionEntry")||Test==TEXT("GardensEntry")||Test==TEXT("TribunalEntry")||
               Test==TEXT("BoukoleonEntry")||Test==TEXT("DaphneEntry"))
            {
                if(Leg!=0||TourStart.IsEmpty()||Test!=TourStart+TEXT("Entry")||
                   !bHillTour||bManganaHome||Journal||Chapter||Arrival||
                   FVector::Dist2D(Here,W.Point)>2.||FMath::Abs(V->Feet.Z-W.Point.Z)>7.||
                   !PC->GetControlRotation().Equals(W.Rotation,.1))
                {Finish(false,TEXT("Walking tour spawn or orientation mismatch"));return;}
                DiscoveryAudit+=Test==TEXT("MilionEntry")?TEXT("milionSpawn=1\n"):TEXT("palaceSpawn=1\n");
            }
            else if(Test==TEXT("SophiaEntry")||Test==TEXT("GeorgeEntry"))
            {
                // Do not warp from a fallback start and hide a broken shortcut.
                if(Leg!=0||!bHillTour||bManganaHome||Journal||Chapter||Arrival||
                   (Test==TEXT("SophiaEntry")?!bSophiaStart:!bGeorgeStart)||
                   FVector::Dist2D(Here,W.Point)>2.||FMath::Abs(V->Feet.Z-W.Point.Z)>7.||
                   !PC->GetControlRotation().Equals(W.Rotation,.1))
                {Finish(false,TEXT("Church tour spawn or orientation mismatch"));return;}
                DiscoveryAudit+=TEXT("churchSpawn=1\n");
            }
            else if(bManganaHome&&(Test==TEXT("HomeWalk")||Test==TEXT("HomeDusk")))
            {
                if(Leg!=0||FVector::Dist2D(Here,W.Point)>2.||FMath::Abs(V->Feet.Z-W.Point.Z)>7.)
                {Finish(false,TEXT("Resident walk must begin upstairs without a warp"));return;}
                DiscoveryAudit+=TEXT("homeSpawn=1\n");
            }
            else if(Loading)
            {
                const auto SavedDate=Celestial.Week;
                Celestial.Week.Advance(2);
                if(!RestoreSpot(V,PC)||Celestial.Week.Day!=SavedDate.Day||Celestial.Week.LunarDay!=SavedDate.LunarDay||
                   bNight!=W.Dusk||bLateNight!=W.Late||!PC->GetControlRotation().Equals(W.Rotation,.05))
                {
                    Finish(false,FString::Printf(TEXT("Restore failed at %s message %d"),*W.Label,int32(Message)));return;
                }
                BookmarksChecked++;
            }
            else if(bTestTravel)
            {
                if(!Visit(V,PC,Leg)){Finish(false,FString::Printf(TEXT("No landing for %s"),*W.Label));return;}
            }
            else if(Leg==0&&(Test==TEXT("GroveLoop")||Test==TEXT("GroveDusk")))
            {
                // Use the same ground and crowd queries as the launcher and Y.
                if(!CheckGroveVisit(V,PC,W.Point)){Finish(false,TEXT("Mangana arrival or return failed"));return;}
                DiscoveryAudit+=TEXT("groveRoundTrip=1\n");
            }
            else Go(V,PC,W.Point+FVector(0.,0.,91.),W.Rotation);
            Here=V->GetActorLocation();
        }
        BestDistance=FVector::Dist2D(W.Point,Here);
        LostGround=0;
        bApproach=true;
        if(W.Teleport)return;
    }
    FVector To=W.Point-Here;
    To.Z=0;
    const bool bGrounded=V->GetCharacterMovement()->IsMovingOnGround();
    LostGround=bGrounded?0.f:LostGround+Dt;
    if(!W.Teleport) MaxAirborne=FMath::Max(MaxAirborne,LostGround);
    // The uncut church–arena return walks 2.08 km and settles at 173 stops.
    // Give it room to finish without relaxing the stall, ground or fall checks.
    const float Limit=Test==TEXT("LaneWatch")?1490.f:(Test==TEXT("PalaceRoundTrip")?900.f:700.f);
    if(Here.Z < RegiaGuide::BelowShore || Stall>3.f || LostGround>.48f || Time>Limit)
    {
        const TCHAR* Cause=Here.Z<RegiaGuide::BelowShore?TEXT("below shore"):
            Stall>3.f?TEXT("no progress"):LostGround>.48f?TEXT("lost ground"):TEXT("inspection time limit");
        Finish(false,FString::Printf(TEXT("%s toward %s at %s (%.2f of %.0f s, stalled %.2f s, airborne %.2f s)"),
            Cause,*W.Label,*Here.ToString(),Time,Limit,Stall,LostGround));
        return;
    }
    // Close the distance at the head and foot of flights, including the
    // three low steps of the treasury. One riser can exceed the error limit.
    const bool Stair=Leg>0 && FMath::Abs(Route[Leg-1].Point.Z-W.Point.Z)>30.;
    if(!W.Teleport && To.Size()>(Stair?10.:28.) && Wait<=0.f)
    {
        V->GetCharacterMovement()->MaxWalkSpeed=FMath::Clamp(float(To.Size())*2.f,110.f,Test==TEXT("AvatarRun")?467.f:381.f);
        FVector Aim=To.GetSafeNormal2D();
        if(!BelowHill())if(auto* C=Pedestrians.Get())Aim=C->Guide(Here,Aim);
        V->AddMovementInput(Aim,1,true);
        PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),FRotator(3.,To.Rotation().Yaw,0.),Dt,6));
        if(To.Size()<BestDistance-3.) { BestDistance=To.Size(); Stall=0; }
        else Stall+=Dt;
        return;
    }
    if(!Loading)PC->SetControlRotation(W.Rotation);
    const bool RelicTest=Test==TEXT("RelicStudy");
    const bool TakeLook=RelicTest&&(W.Label==TEXT("Object")||W.Label==TEXT("FromSide")||W.Label==TEXT("Evening"));
    if(TakeLook&&Wait>.21f&&Reading==INDEX_NONE&&Nearby==Relic)UsePlaque(V,true,false,false);
    const bool SignTest=Test==TEXT("Plaques")||Test==TEXT("PlaqueText");
    if(SignTest&&Wait>.21f&&Reading==INDEX_NONE&&Test==TEXT("PlaqueText")&&Nearby==Leg)
        UsePlaque(V,true,false,false);
    const bool Greetings=Test==TEXT("WellGreetings");
    const bool Leaving=Greetings&&(W.Label==TEXT("Away")||W.Label==TEXT("Dusk"));
    if(Greetings&&Wait>.39f&&ReadChecks==Leg)
    {
        if(!Pedestrians.IsValid()){Finish(false,TEXT("No pedestrians"));return;}
        if(Leaving||Pedestrians->Greet((Leg&1)!=0))++ReadChecks;
    }
    if(Test==TEXT("Neighbour")&&Leg==0&&Wait>.33f&&ReadChecks==0&&Pedestrians.IsValid())
    {
        if(Pedestrians->Greet(false))++ReadChecks;
    }
    if((Wait+=Dt)<W.Pause+(Leg==0?2.25f:0.f))return;
    if(Test==TEXT("SluiceWalk")&&(!EastWater||!EastWater->Review(*this,*V,Leg)))
    {Finish(false,TEXT("Sluice check failed at ")+W.Label);return;}
    if(!bGrounded)return;
    if(Test==TEXT("ShoreHours"))
    {
        // Test the visible transforms as well as the schedule counters.
        int32 Blinds=0,Bars=0;
        if(W.Dusk!=bNight||HillClosed!=(W.Dusk?HillShutters:0)||(Leg==2&&HillReopened<HillShutters))
        {Finish(false,TEXT("Harbour shutters did not follow the clock"));return;}
        for(const auto& P:StreetParts)
        {
            if(P.Kind!=7&&P.Kind!=8)continue;
            const auto* A=P.Owner.Get();
            if(!A){Finish(false,TEXT("Missing counter actor"));return;}
            auto Expected=P.Origin;
            if(P.Kind==7)
            {
                ++Blinds;
                if(!W.Dusk)Expected.SetScale3D(P.Origin.GetScale3D()*FVector(1.,1.,.013));
            }
            else
            {
                ++Bars;
                if(W.Dusk)Expected.SetTranslation(P.Origin.TransformPosition(FVector(0.,0.,-151.)));
            }
            const FTransform& Actual=A->GetActorTransform();
            if(!Actual.Equals(Expected,.001))
            {
                UE_LOG(LogTemp,Error,TEXT("REGIA %s %s height difference %.7f cm scale difference %.7f"),
                       *W.Label,*A->GetName(),Actual.GetLocation().Z-Expected.GetLocation().Z,
                       Actual.GetScale3D().Z-Expected.GetScale3D().Z);
                Finish(false,TEXT("Canvas or weight out of register"));
                return;
            }
        }
        if(Blinds!=FirstHillFrontages::Counters||Bars!=FirstHillFrontages::Counters)
        {
            Finish(false,FString::Printf(TEXT("Expected %d First Hill counter pairs, saw %d blinds and %d bars"),
                FirstHillFrontages::Counters,Blinds,Bars));
            return;
        }
        UE_LOG(LogTemp,Display,TEXT("REGIA counter check %s blinds=%d bars=%d closed=%d reopened=%d"),
               *W.Label,Blinds,Bars,HillClosed,HillReopened);
    }
    if(Greetings)
    {
        FString Who,Answer,Other,Translation;
        bool Pad=false;
        if(!Pedestrians.IsValid()){Finish(false,TEXT("No neighbours"));return;}
        const bool Showing=Pedestrians->Greeting(Who,Answer,bPortuguese,Pad);
        const bool Bilingual=Pedestrians->Greeting(Other,Translation,!bPortuguese,Pad);
        const bool Ready=Leaving?Answer.IsEmpty()&&(!W.Dusk||!Showing):
            Showing&&Bilingual&&Who==Other&&Who==(W.Label==TEXT("Encore")?FString(TEXT("Damianos")):W.Label)&&
            !Answer.IsEmpty()&&!Translation.IsEmpty()&&Answer!=Translation&&Pad==((Leg&1)!=0);
        if(!Ready||ReadChecks!=Leg+1)
        {
            Finish(false,FString::Printf(TEXT("Greeting %s, got %s / %s (%d checks)"),*W.Label,*Who,*Answer,ReadChecks));return;
        }
        UE_LOG(LogTemp,Display,TEXT("REGIA greeting %s / %s / %s"),*W.Label,*Who,*Answer);
    }
    if(Test==TEXT("Neighbour"))
    {
        FString Who,Answer;
        bool Pad=false;
        if(!Pedestrians.IsValid()||!ReadChecks||
            (Leg==0&&(!Pedestrians->Greeting(Who,Answer,bPortuguese,Pad)||Answer.IsEmpty())))
        {
            Finish(false,TEXT("Missing resident greeting"));return;
        }
    }
    if(LensTest)
    {
        const float Expected=V->bFocus?W.Fov:BaseLens;
        if(!FMath::IsNearlyEqual(V->Sight->FieldOfView,Expected,.025f))
        {
            Finish(false,TEXT("Focus did not settle"));return;
        }
    }
    const float Error=FMath::Abs(Here.Z-V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()-2.f-W.Point.Z);
    MaximumFloorError=FMath::Max(MaximumFloorError,Error);
    if(Error>8.f)UE_LOG(LogTemp,Display,TEXT("REGIA floor %s expected %.2f cm, difference %.2f cm, plan error %.2f cm"),*W.Label,W.Point.Z,Error,To.Size());
    if(Error>15.f || To.Size()>49.)
    {
        Finish(false,FString::Printf(TEXT("Wrong landing at %s. Position %s. Floor difference %.1f cm. Plan error %.1f cm."),*W.Label,*Here.ToString(),Error,To.Size()));
        return;
    }
    if(RelicTest)
    {
        const bool Ready=W.Label==TEXT("Approach")?Nearby==Relic:
            TakeLook?(Reading==Relic&&RelicView>.999f):(Nearby!=Relic&&Reading<0);
        if(!Ready)
        {
            Finish(false,FString::Printf(TEXT("Relic at %s. Candidate %d reader %d view %f"),*W.Label,Nearby,Reading,RelicView));
            return;
        }
        ++ReadChecks;
    }
    if(SignTest)
    {
        if((Test==TEXT("Plaques")?Nearby:Reading)!=Leg||Guides.Num()!=18)
        {
            Finish(false,FString::Printf(TEXT("Cannot read %s. Nearby %d. Reading %d. Guides %d"),*W.Label,Nearby,Reading,Guides.Num()));return;
        }
        ++ReadChecks;
    }
    if(bBookmarkTest&&W.Label.StartsWith(TEXT("Save"))&&!SaveSpot(V,PC))
    {
        Finish(false,FString::Printf(TEXT("Save failed at %s message %d"),*W.Label,int32(Message)));return;
    }
    if((Test==TEXT("DaphneCircuit")||Test==TEXT("DaphneDusk")||Test==TEXT("ApolloAnswer"))&&
       (!Hinges||!Hinges->ReviewDaphne(*this,*V,W.Label)))
    {
        Finish(false,TEXT("Daphne mechanism or clearance failed at ")+W.Label);return;
    }
    if(RoomVisit&&Test.StartsWith(TEXT("Cistern"))&&!RoomVisit->Review(*this,*V,*PC,W))
    {
        Finish(false,TEXT("Cistern interaction failed at ")+W.Label);return;
    }
    if(!bBenchmark&&!GUsingNullRHI&&!W.Label.StartsWith(TEXT("_")))
    {
        FScreenshotRequest::RequestScreenshot(CaptureDir/(W.Label+TEXT(".png")),false,false,false);
    }
    if(auto* C=Pedestrians.Get())C->MarkCrowdStop(W.Label);
    UE_LOG(LogTemp,Display,TEXT("REGIA leg %d %s at %s grounded=%d"),Leg,*W.Label,*Here.ToString(),V->GetCharacterMovement()->IsMovingOnGround());
    Leg++;Wait=0.f;bApproach=false;Stall=0.f;
}
void ADistrictHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* Mode=Cast<ADistrictMode>(GetWorld()->GetAuthGameMode());
    // The inspection route owns the camera. Preview the native pause page
    // without grabbing input or pausing its walk between landmarks.
    if(Mode&&Mode->bPreviewUI&&Mode->IsMilionWalk()&&Mode->Intro<=0.f&&
       Canvas&&GEngine&&FParse::Param(FCommandLine::Get(),TEXT("PreviewKeyGuide")))
    {
        FRegiaPauseView Preview;
        Preview.Page=2;
        Preview.PT=Mode->bPortuguese;
        Preview.FirstHill=Mode->IsFirstHill();
        Preview.MilionWalk=true;
        Preview.Draw(*this,*Canvas);
        return;
    }
    if(Mode&&Mode->PauseMenu&&Mode->PauseMenu->Open&&Canvas&&GEngine)
    {
        Mode->PauseMenu->View.Draw(*this,*Canvas);
        return;
    }
    if(Mode&&Mode->CryptHome&&Mode->CryptHome->MenuOpen()&&Canvas&&GEngine)
    {
        Mode->CryptHome->Draw(*this,*Canvas,Mode->bPortuguese);
        return;
    }
    if(Mode&&Mode->Conversation&&Canvas&&GEngine)
    {
        Mode->Conversation->View.Draw(*this,*Canvas);
        return;
    }
    if(Mode&&Mode->Chapter&&Canvas&&GEngine&&Mode->Chapter->Draw(*Mode,*this,*Canvas))return;
    if(Mode&&Mode->Journal&&Mode->Journal->Open&&Canvas&&GEngine)
    {
        Mode->Journal->Draw(*this,*Canvas,Mode->bPortuguese);
        return;
    }
    if(Mode&&Mode->Yard&&Mode->Yard->Active()&&Canvas&&GEngine)
    {
        if(Mode->Arrival&&!Mode->Arrival->Complete)
        {
            Mode->Arrival->Draw(*this,*Canvas,*Mode->Yard);
            return;
        }
        Mode->Yard->Draw(*this,*Canvas);
        return;
    }
    if(Mode)Mode->DescribeView(PlayerOwner);
    if(!Mode||(Mode->bInspect&&!Mode->bPreviewUI)||Mode->bPhotograph||!Canvas||!GEngine)return;
    if(Mode->Study.bOpen){DrawStudy(Mode);return;}
    if(Mode->Ride&&Mode->Ride->Draw(*Mode,*this,*Canvas))return;
    if(Mode->GalataIndex<0&&!Mode->bMap&&!Mode->bHelp&&!Mode->bOptions&&(Mode->bFlying||Mode->FlightNotice>0))DrawFlight(Mode);
    if(Mode->RoomVisit&&!Mode->bMap&&!Mode->bOptions&&!Mode->bHelp&&!Mode->bFlying&&
       Mode->Reading<0&&!Mode->Trade.Active()&&Mode->RoomVisit->Draw(*Mode,*this,*Canvas))return;
    FString PrimaryAction;
    if(PlayerOwner)
        if(const auto* V=Cast<AVisitor>(PlayerOwner->GetPawn()))
        {
            if(Mode->ByBed(*V)&&!Mode->bSignsHidden)
                PrimaryAction=FString(Mode->bPortuguese?TEXT("Dormir até amanhã  ·  "):TEXT("Sleep until tomorrow  ·  "))+
                              Mode->Celestial.Weekday(1);
            else if(!Mode->bSignsHidden)
            {
                if(Mode->Hinges)PrimaryAction=Mode->Hinges->GetHint(*Mode,*V);
                if(PrimaryAction.IsEmpty()&&Mode->Vintage)PrimaryAction=Mode->Vintage->Hint(*Mode,*V);
                if(PrimaryAction.IsEmpty()&&Mode->EastWater)PrimaryAction=Mode->EastWater->Hint(*Mode,*V);
                if(PrimaryAction.IsEmpty())FDelveDoor::Guide(*Mode,*V,*this,*Canvas);
            }
        }
    if(DrawGuide(Mode,PrimaryAction))
    {
        if(Mode->GalataIndex<0&&Mode->Journal&&!Mode->bMap&&!Mode->bHelp&&!Mode->bOptions&&!Mode->bFlying&&
           Mode->Reading<0&&!Mode->Trade.Active()&&!Mode->bSignsHidden)
        {
            if(Mode->Chapter)
            {
                if(Mode->ArrivalFade<.34f&&Mode->FlightNotice<=0.f)
                    StoryHUD::Draw(*this,*Canvas,StoryGuide::Resolve(*Mode),Mode->bPortuguese);
            }
            else if(Mode->Journal->Flash>0)Mode->Journal->Toast(*this,*Canvas,Mode->bPortuguese);
            else if(Mode->Intro>0)Mode->Journal->Welcome(*this,*Canvas,Mode->bPortuguese,Mode->Intro);
        }
        return;
    }
    const bool PT=Mode->bPortuguese;
    if(!PrimaryAction.IsEmpty())ActionHint(PrimaryAction);
    const float W=Canvas->SizeX,H=Canvas->SizeY,K=FMath::Clamp(H/960.f,.66f,1.9f);
    auto* Font=GEngine->GetMediumFont();
    if(!Font)return;
    auto Line=[&](const FString& Text,float X,float Y,float Size,const FLinearColor& Color)
    {
        DrawText(Text,Color,X,Y,Font,K*Size,false);
    };
    const FLinearColor Gold(.97f,.68f,.28f),Ivory(1,.94f,.85f);
    if(Mode->bHelp)
    {
        const float X=W*.5f-248*K,Y=H*.5f-156*K;
        DrawRect(FLinearColor(.015f,.009f,.005f,.94f),X,Y,496*K,312*K);
        DrawRect(Gold,X+24*K,Y+69*K,448*K,1.4f*K);
        Line(PT?TEXT("Constantinopla   1150"):TEXT("Constantinople   1150"),X+27*K,Y+23*K,1.68f,Gold);
        const TArray<FString> Rows=PT?
            TArray<FString>{TEXT("W A S D   Andar       Mouse ou setas   Olhar"),TEXT("Shift   Correr       Ctrl   Passos curtos"),TEXT("Mouse direito   Observar     L   Luzes"),TEXT("R   Voltar ao início     F10   Ocultar texto"),TEXT("P   English      H / Esc   Fechar ajuda")}:
            TArray<FString>{TEXT("W A S D   Walk       Mouse or arrows   Look"),TEXT("Shift   Run        Ctrl   Walk slowly"),TEXT("Right mouse + wheel   Zoom       L   Lighting"),TEXT("R   Return to start      F10   Hide text"),TEXT("P   Português      H / Esc   Close help")};
        for(int32 I=0;I<Rows.Num();I++)Line(Rows[I],X+27*K,Y+(93+I*40)*K,1.12f,Ivory);
    }
    else if(Mode->Intro>0.f&&!Mode->IsMilionWalk())
    {
        DrawRect(FLinearColor(.012f,.008f,.005f,.72f),31*K,H-110*K,365*K,81*K);
        DrawRect(Gold,31*K,H-110*K,2.2f*K,81*K);
        Line(PT?TEXT("SANTA SOFIA   /   1150"):TEXT("HAGIA SOPHIA   /   1150"),51*K,H-97*K,1.35f,Gold);
        Line(PT?TEXT("W A S D   Andar    H   Ajuda    P   English"):TEXT("W A S D   Walk    H   Help    P   Português"),51*K,H-62*K,1.f,Ivory);
    }
}

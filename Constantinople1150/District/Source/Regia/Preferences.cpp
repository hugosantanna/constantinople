#include "DistrictMode.h"
#include "HillBoundary.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "AudioDevice.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "HAL/IConsoleManager.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace RegiaGuide
{
    // Values correspond to the cells in Tools/guide.py::value_labels.
    static constexpr float Table[SettingCount][11]={
        {65,72,78,82,86,90,96,103},
        {.4f,.6f,.8f,1,1.25f,1.5f,1.8f,2.2f},
        {-1.5f,-1,-.75f,-.5f,-.25f,0,.25f,.5f,.75f,1,1.5f},
        {0,.1f,.2f,.3f,.4f,.5f,.6f,.7f,.8f,.9f,1},
        {50,58,67,75,83,90,100},
        {0,.15f,.3f,.4f,.55f,.7f,.85f,1},
        {30,40,45,50,60,72,90,120,144}
    };
    static constexpr int32 Counts[SettingCount]={8,8,11,11,7,8,9};
    static constexpr const TCHAR* Keys[SettingCount]={TEXT("view"),TEXT("look"),TEXT("light"),
        TEXT("volume"),TEXT("resolution"),TEXT("detail"),TEXT("fps")};
    int32 FPreferences::Count(int32 Index) const{return Counts[Index];}
    float FPreferences::Get(int32 Index) const{return Table[Index][Values[Index]];}
    void FPreferences::Change(int32 Direction)
    {
        Values[Row]=FMath::Clamp(Values[Row]+Direction,0,Counts[Row]-1);
    }

    static TSharedPtr<FJsonObject> ReadLocal(const FString& Path)
    {
        if(Path.IsEmpty())return {};
        const int64 Length=IFileManager::Get().FileSize(*Path);
        if(Length<=0||Length>4096)return {};
        FString Text;
        TSharedPtr<FJsonObject> Page;
        int32 Version=0;
        if(FFileHelper::LoadFileToString(Text,*Path)
           &&FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text),Page)&&Page.IsValid()
           &&Page->TryGetNumberField(TEXT("schema"),Version)&&Version==115001)return Page;
        return {};
    }

    static bool Store(const FString& Path,const TSharedRef<FJsonObject>& Page)
    {
        if(Path.IsEmpty()||!IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true))return false;
        FString Text;
        Page->SetNumberField(TEXT("schema"),115001);
        if(!FJsonSerializer::Serialize(Page,TJsonWriterFactory<>::Create(&Text)))return false;
        const FString Temp=Path+TEXT(".new");
        if(!FFileHelper::SaveStringToFile(Text,*Temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))return false;
        return IFileManager::Get().Move(*Path,*Temp,true,false,false,true);
    }
}

FString ADistrictMode::LocalFile(const TCHAR* Name) const
{
    // Never fall back to a player's files from a capture or a worldless test.
    if(!GetWorld()||!Name||!*Name)return {};
    if(bInspect||bFilm)
    {
        const FString& Directory=bInspect?CaptureDir:FilmFolder;
        return Directory.IsEmpty()?FString():Directory/Name;
    }
    if(bManganaHome)return FPaths::ProjectSavedDir()/TEXT("ManganaHome")/Name;
    if(TourStart==TEXT("Milion"))return FPaths::ProjectSavedDir()/TEXT("MilionWalk")/Name;
    return FPaths::ProjectSavedDir()/(bFirstHill?TEXT("FirstHill"):TEXT("HagiaSophia"))/Name;
}

// Separate from settings, gear and campaign state. A gallery capture may
// exercise persistence only inside its dedicated inspection profile.
void ADistrictMode::LoadDiscoveries()
{
    if(bFilm||(bInspect&&Test!=TEXT("DistrictTitles")))return;
    const FString File=LocalFile(TEXT("Landmarks.json"));
    if(File.IsEmpty())return;
    if(IFileManager::Get().FileExists(*File))
    {
        TArray<FString> Keys;
        const auto Page=RegiaGuide::ReadLocal(File);
        if(!Page||!Page->TryGetStringArrayField(TEXT("seen"),Keys)||Keys.Num()>128)return;
        // Preserve unreadable and newer saves verbatim. This visit can
        // still remember discoveries in memory if the disk is read-only.
        for(const FString& Key:Keys)
        {
            if(Key.IsEmpty()||Key.Len()>40)return;
            for(TCHAR C:Key)if(!FChar::IsAlnum(C))return;
        }
        for(const FString& Key:Keys)SeenLandmarks.Add(Key);
    }
    DiscoveryFile=File;
}

void ADistrictMode::SaveDiscoveries() const
{
    if(DiscoveryFile.IsEmpty())return;
    TArray<FString> Keys=SeenLandmarks.Array();
    Keys.Sort();
    const TSharedRef<FJsonObject> Page=MakeShared<FJsonObject>();
    TArray<TSharedPtr<FJsonValue>> Values;
    Values.Reserve(Keys.Num());
    for(const FString& Key:Keys)Values.Add(MakeShared<FJsonValueString>(Key));
    Page->SetArrayField(TEXT("seen"),MoveTemp(Values));
    if(!RegiaGuide::Store(DiscoveryFile,Page))
        UE_LOG(LogTemp,Warning,TEXT("REGIA unable to save landmarks in the visitor profile"));
}

void ADistrictMode::Notify(RegiaGuide::ENotice Which)
{
    Message=Which;
    NoticeSeconds=3.1f;
}

void ADistrictMode::ApplyPreferences(AVisitor* V)
{
    using namespace RegiaGuide;
    UWorld* World=GetWorld();
    if(!V||!World)return;
    V->Sight->SetFieldOfView(Preferences.Get(Lens));
    if(auto* Device=World->GetAudioDeviceRaw())Device->SetTransientPrimaryVolume(Preferences.Get(Volume));
    if(!bInspect)
    {
        GEngine->SetMaxFPS(bInBackground?15.f:Preferences.Get(Limit));
        if(auto* C=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage")))C->Set(Preferences.Get(Scale),ECVF_SetByCode);
        if(auto* C=IConsoleManager::Get().FindConsoleVariable(TEXT("r.Tonemapper.Sharpen")))C->Set(Preferences.Get(Sharpen),ECVF_SetByCode);
    }
}

bool ADistrictMode::SavePreferences()
{
    using namespace RegiaGuide;
    const TSharedRef<FJsonObject> Page=MakeShared<FJsonObject>();
    for(int32 I=0;I<SettingCount;I++)Page->SetNumberField(Keys[I],Preferences.Values[I]);
    Page->SetNumberField(TEXT("mousePercent"),Preferences.MousePercent);
    Page->SetBoolField(TEXT("invertMouseY"),Preferences.InvertMouse);
    Page->SetBoolField(TEXT("portuguese"),bPortuguese);
    if(bFilm&&FilmShot=="TestWarnings")
    {
        // Read-only in-memory fixture. Reject the changed value. Returning to the
        // original sensitivity needs no write. Exercise the normal failure notice.
        const bool Restored=Preferences.MousePercent==FPreferences{}.MousePercent;
        FilmNotes+=Restored?TEXT("fixture preferences restored\n"):TEXT("fixture preferences refused\n");
        if(Restored){OptionsWrite=EOptionsWrite::Saved;return true;}
    }
    else if(Store(LocalFile(TEXT("Settings.json")),Page))
    {
        OptionsWrite=EOptionsWrite::Saved;
        if(Message==ENotice::WriteFailed)NoticeSeconds=0;
        return true;
    }
    OptionsWrite=EOptionsWrite::Failed;
    Notify(ENotice::WriteFailed);
    return false;
}

bool ADistrictMode::LoadPreferences()
{
    using namespace RegiaGuide;
    const auto Page=ReadLocal(LocalFile(TEXT("Settings.json")));
    if(!Page.IsValid())return false;
    FPreferences NewOptions;
    for(int32 I=0;I<SettingCount;I++)
    {
        double Index=-1;
        if(!Page->TryGetNumberField(Keys[I],Index)||!FMath::IsFinite(Index)||Index<0||Index>=Counts[I]||int32(Index)!=Index)return false;
        NewOptions.Values[I]=int32(Index);
    }
    // Older settings used a single look multiplier for all three devices.
    // Preserve its feel, then allow independent mouse and stick adjustments.
    NewOptions.MousePercent=FMath::RoundToInt(NewOptions.Get(Speed)*100.f);
    if(Page->HasField(TEXT("mousePercent")))
    {
        double Percent=0.;
        if(!Page->TryGetNumberField(TEXT("mousePercent"),Percent)||!FMath::IsFinite(Percent)||
           Percent<25.||Percent>300.||int32(Percent)!=Percent||int32(Percent)%5!=0)return false;
        NewOptions.MousePercent=int32(Percent);
    }
    if(Page->HasField(TEXT("invertMouseY"))&&!Page->TryGetBoolField(TEXT("invertMouseY"),NewOptions.InvertMouse))
        return false;
    bool PT=false;
    if(!Page->TryGetBoolField(TEXT("portuguese"),PT))return false;
    Preferences=NewOptions;
    bPortuguese=PT;
    return true;
}

bool ADistrictMode::SaveSpot(AVisitor* V,APlayerController* PC)
{
    using namespace RegiaGuide;
    if(!GetWorld()||!V||!PC)return false;
    if(BelowHill()){Notify(ENotice::Blocked);return false;}
    const auto Base=V->GetActorLocation()-FVector(0,0,V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2.);
    FVector Foot;
    if(!V->GetCharacterMovement()->IsMovingOnGround()||!FindLanding(V,Base,bNight,Foot,0.))
    {
        Notify(ENotice::Stand);
        return false;
    }
    const auto Turn=PC->GetControlRotation().GetNormalized();
    const auto Page=MakeShared<FJsonObject>();
    Page->SetNumberField(TEXT("x"),Foot.X);
    Page->SetNumberField(TEXT("y"),Foot.Y);
    Page->SetNumberField(TEXT("floor"),Foot.Z);
    Page->SetNumberField(TEXT("pitch"),Turn.Pitch);
    Page->SetNumberField(TEXT("yaw"),Turn.Yaw);
    Page->SetBoolField(TEXT("night"),bNight);
    Page->SetBoolField(TEXT("late"),bLateNight);
    Page->SetNumberField(TEXT("weekday"),Celestial.Week.Day);
    Page->SetNumberField(TEXT("lunarDay"),Celestial.Week.LunarDay);
    if(Celestial.bActive)Page->SetNumberField(TEXT("skySeconds"),Celestial.Frame.Seconds);
    const bool OK=Store(LocalFile(TEXT("View.json")),Page);
    Notify(OK?ENotice::Saved:ENotice::WriteFailed);
    Intro=0.f;
    return OK;
}

bool ADistrictMode::RestoreSpot(AVisitor* V,APlayerController* PC)
{
    if(BelowHill())return false;
    using namespace RegiaGuide;
    if(!GetWorld()||!V||!PC)return false;
    const FString Path=LocalFile(TEXT("View.json"));
    if(Path.IsEmpty()||!IFileManager::Get().FileExists(*Path)){Notify(ENotice::Empty);return false;}
    const auto Page=ReadLocal(Path);
    FVector P=FVector::ZeroVector,Foot;
    FRotator R=FRotator::ZeroRotator;
    bool Dusk=false;
    if(!Page.IsValid()||!Page->TryGetNumberField(TEXT("x"),P.X)
       ||!Page->TryGetNumberField(TEXT("y"),P.Y)||!Page->TryGetNumberField(TEXT("floor"),P.Z)
       ||!Page->TryGetNumberField(TEXT("pitch"),R.Pitch)||!Page->TryGetNumberField(TEXT("yaw"),R.Yaw)
       ||!Page->TryGetBoolField(TEXT("night"),Dusk)||P.ContainsNaN()||R.ContainsNaN()
       ||(bFirstHill?!RegiaHill::WalkableExtent(P):
          (P.X< -30500.||P.X>52500.||P.Y< -48960.||P.Y>26800.||P.Z< -3420.||P.Z>2750.))
       ||R.Pitch< -82.1||R.Pitch>86.1||FMath::Abs(R.Yaw)>180.1)
    {
        Notify(ENotice::Obsolete);
        return false;
    }
    // Keep the view close to the player's mark. Wait for a passing person
    // if there is no space adjacent to it. Never relax collision tests.
    if(!FindLanding(V,P,Dusk,Foot,48.)){Notify(ENotice::Blocked);return false;}
    bool Late=false;
    Page->TryGetBoolField(TEXT("late"),Late);
    double SavedDay=0.;
    if(Page->TryGetNumberField(TEXT("weekday"),SavedDay)&&SavedDay>=0.&&SavedDay<double(RegiaWeek::Count)&&
       SavedDay==int32(SavedDay))Celestial.Week.Restore(int32(SavedDay));
    // A pre-lunar bookmark has no phase. Keep the current lunar date.
    double LunarDay=0.;
    if(Page->TryGetNumberField(TEXT("lunarDay"),LunarDay)&&LunarDay>=0.&&LunarDay<double(RegiaSky::LunarDays)&&
       LunarDay==int32(LunarDay))Celestial.Week.RestoreMoon(int32(LunarDay));
    double Mark=0.;
    if(Celestial.bActive&&Page->TryGetNumberField(TEXT("skySeconds"),Mark)&&
        Mark>=0.&&Mark<RegiaSky::Period&&RegiaSky::Sample(Mark).Dark==Dusk&&RegiaSky::Sample(Mark).Quiet==(Dusk&&Late))
        SeekSky(Mark);
    else SetStreetHour(Dusk,Dusk&&Late);
    Go(V,PC,Foot+FVector(0,0,V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+3.),R);
    V->Sight->SetFieldOfView(Preferences.Get(Lens));
    Intro=0.f;
    ArrivalFade=.69f;
    Notify(ENotice::Restored);
    return true;
}

bool ADistrictMode::TestPreferences(AVisitor* V)
{
    using namespace RegiaGuide;
    const bool Original=bPortuguese;
    const auto Defaults=Preferences;
    for(int32 I=0;I<SettingCount;I++)
    {
        Preferences.Row=I;
        Preferences.Change(-30);
        if(Preferences.Values[I]!=0)return false;
        Preferences.Change(30);
        if(Preferences.Values[I]!=Preferences.Count(I)-1)return false;
        Preferences.Change(-1);
    }
    bPortuguese=!Original;
    Preferences.MousePercent=165;
    Preferences.InvertMouse=true;
    const auto Set=Preferences;
    if(!SavePreferences())return false;
    Preferences=Defaults;
    bPortuguese=Original;
    if(!LoadPreferences()||bPortuguese==Original)return false;
    if(Preferences.MousePercent!=165||!Preferences.InvertMouse)return false;
    for(int32 I=0;I<SettingCount;I++)if(Set.Get(I)!=Preferences.Get(I))return false;
    const auto Invalid=MakeShared<FJsonObject>();
    Invalid->SetNumberField(Keys[0],999.);
    if(!Store(LocalFile(TEXT("Settings.json")),Invalid)||LoadPreferences())return false;
    bPortuguese=Original;
    Preferences=Defaults;
    ApplyPreferences(V);
    if(!SavePreferences())return false;
    // The result for a malformed location or a missing floor must not move
    // the player. The following inspection supplies four real saved views.
    FVector InvalidFloor;
    return !FindLanding(V,FVector(0.,0.,100000.),false,InvalidFloor,48.);
}

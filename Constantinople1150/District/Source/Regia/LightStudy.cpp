#include "LightStudy.h"
#include "Folio.h"
#include "DistrictMode.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Camera/CameraComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Engine/Engine.h"
#include "Engine/Canvas.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/FileHelper.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace RegiaLight
{
    struct FControl
    {
        const TCHAR *Key,*Label,*LabelPT;
        float Lo,Hi,Step;
        int32 Precision;
    };
    static constexpr FControl Controls[]={
        {TEXT("altitude"),TEXT("Elevation"),TEXT("Altura"),6,74,.5f,1},
        {TEXT("azimuth"),TEXT("Direction"),TEXT("Direção"),-180,180,1,0},
        {TEXT("direct"),TEXT("Intensity"),TEXT("Intensidade"),.08f,52,.02f,2},
        {TEXT("kelvin"),TEXT("Kelvin"),TEXT("Kelvin"),3100,13000,50,0},
        {TEXT("size"),TEXT("Soft shadows"),TEXT("Penumbra"),.2f,4,.05f,2},
        {TEXT("ambient"),TEXT("Sky"),TEXT("Céu"),.1f,6,.05f,2},
        {TEXT("bounce"),TEXT("Bounce"),TEXT("Luz indireta"),.15f,3,.05f,2},
        {TEXT("haze"),TEXT("Haze"),TEXT("Névoa"),0,65,1,1},
        {TEXT("scatter"),TEXT("Light shafts"),TEXT("Raios de luz"),0,6,.05f,2},
        {TEXT("extinction"),TEXT("Extinction"),TEXT("Extinção"),.1f,4,.05f,2},
        {TEXT("window"),TEXT("Windows"),TEXT("Janelas"),0,1.6f,.01f,2},
        {TEXT("shop"),TEXT("Bakery"),TEXT("Padaria"),0,2,.02f,2},
        {TEXT("flame"),TEXT("Firelight"),TEXT("Chama"),.005f,.55f,.005f,3},
        {TEXT("skyCoolness"),TEXT("Sky tint"),TEXT("Tom do céu"),0,1,.02f,2},
        {TEXT("bias"),TEXT("Exposure"),TEXT("Exposição"),-3,1,.05f,2},
        {TEXT("highlights"),TEXT("Highlights"),TEXT("Altas luzes"),.35f,1,.01f,2},
        {TEXT("shadows"),TEXT("Shadows"),TEXT("Sombras"),.35f,1,.01f,2},
        {TEXT("chroma"),TEXT("Saturation"),TEXT("Saturação"),.45f,1.4f,.01f,2},
        {TEXT("bloom"),TEXT("Bloom"),TEXT("Halo"),0,1.25f,.01f,2},
        {TEXT("contrast"),TEXT("Contrast"),TEXT("Contraste"),.75f,1.25f,.01f,2},
        {TEXT("vignette"),TEXT("Vignette"),TEXT("Vinheta"),0,.75f,.01f,2},
        {TEXT("distance"),TEXT("Arm length"),TEXT("Distância"),170,450,2,0},
        {TEXT("side"),TEXT("Shoulder"),TEXT("Ombro"),-88,88,1,0},
        {TEXT("height"),TEXT("Eye height"),TEXT("Altura"),107,211,1,0},
        {TEXT("sway"),TEXT("Walk motion"),TEXT("Balanço"),0,3,.05f,2},
        {TEXT("tilt"),TEXT("Tilt"),TEXT("Inclinação"),-14,6,.25f,2},
        {TEXT("runWide"),TEXT("Sprint FOV"),TEXT("Corrida"),0,12,.25f,2},
        {TEXT("lag"),TEXT("Response"),TEXT("Resposta"),3,20,.2f,1}
    };
    static_assert(UE_ARRAY_COUNT(Controls)==FLightStudy::Count);
    constexpr float DeskW=434.f,DeskH=647.f;
    constexpr float First=148.f,Cell=54.f,Slider=175.f,Range=163.f;
    static constexpr float Profiles[][FLightStudy::Count]={
        // Morning, low eastern sun seen through breaks in the porticoes.
        {23,155,29.8f,5060,.99f,2.71f,1.15f,13,1.57f,1.49f,.407f,.634f,.126f,.76f,
            -.65f,.81f,.77f,.934f,.372f,1.042f,.331f,304,67,152,.77f,-4,3.3f,6.7f},
        // Daylight from the south with a narrower penumbra.
        {32,-99,27,5220,.8f,2.73f,1.34f,13,1.75f,1.65f,.58f,.82f,.145f,.69f,
            -.59f,.8f,.73f,.957f,.39f,1.032f,.31f,304,67,152,.76f,-4,3.3f,6.7f},
        // Late light raking along the Mese.
        {14,-52,29,4210,1.37f,2.57f,1.21f,22,2.8f,1.95f,.5f,.72f,.153f,.81f,
            -.63f,.74f,.72f,.91f,.49f,1.048f,.365f,304,67,152,.82f,-4,3.3f,6.7f},
        // Neutral reference for comparisons with the earlier light settings.
        {35,-71,21.5f,5530,.5357f,3.38f,1.f,6.1f,1.78f,1.61f,.824f,1.27f,.114f,.5f,
            -.79f,1,1,1,.675f,1,.27f,288,62,150,0,0,0,7.9f},
        // Keep the stone and road edges readable in the gaps between
        // warm lights. Let shadows retain reflected light from the sky.
        {26,41,.426f,8750,1.62f,1.49f,1.22f,10,1.27f,1.29f,.083f,.126f,.196f,.55f,
            -1.24f,.71f,.663f,.861f,.467f,1.004f,.29f,304,67,152,.77f,-4,3.3f,6.7f}
    };
    constexpr int32 Night=UE_ARRAY_COUNT(Profiles)-1;
}
FLightStudy::FLightStudy(){Preset(0);Snapshot=Work;}
void FLightStudy::Preset(int32 Index)
{
    using namespace RegiaLight;
    if(Index<0||Index>=Night)Index=0;
    for(int32 I=0;I<Count;I++)
    {
        Work.Both[0].Field[I]=Profiles[Index][I];
        Work.Both[1].Field[I]=Profiles[Night][I];
    }
    bPending=true;bCompare=false;
}

bool FLightStudy::Store(const FString& File) const
{
    if(File.IsEmpty())return false;
    using namespace RegiaLight;
    const auto Root=MakeShared<FJsonObject>();
    Root->SetNumberField(TEXT("schema"),1);
    for(int32 I=0;I<2;I++)
    {
        const auto Stage=MakeShared<FJsonObject>();
        for(int32 J=0;J<Count;J++)Stage->SetNumberField(Controls[J].Key,Work.Both[I].Field[J]);
        Root->SetObjectField(I?TEXT("night"):TEXT("day"),Stage);
    }
    FString Text;
    const FString Temp=File+TEXT(".new");
    IFileManager::Get().MakeDirectory(*FPaths::GetPath(File),true);
    return FJsonSerializer::Serialize(Root,TJsonWriterFactory<>::Create(&Text))&&
        FFileHelper::SaveStringToFile(Text,*Temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)&&
        IFileManager::Get().Move(*File,*Temp,true,false,false,true);
}
bool FLightStudy::Restore(const FString& File)
{
    if(File.IsEmpty())return false;
    using namespace RegiaLight;
    const int64 Bytes=IFileManager::Get().FileSize(*File);
    if(Bytes<30||Bytes>8192)return false;
    FString Text;
    TSharedPtr<FJsonObject> Root;
    double Version=0;
    if(!FFileHelper::LoadFileToString(Text,*File)||!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text),Root)||
        !Root.IsValid()||!Root->TryGetNumberField(TEXT("schema"),Version)||Version!=1)return false;
    FPair Trial;
    for(int32 I=0;I<2;I++)
    {
        const TSharedPtr<FJsonObject>* Layer=nullptr;
        if(!Root->TryGetObjectField(I?TEXT("night"):TEXT("day"),Layer)||!Layer||!Layer->IsValid())return false;
        for(int32 J=0;J<Count;J++)
        {
            double Value;
            const auto& C=Controls[J];
            if(!(*Layer)->TryGetNumberField(C.Key,Value)||!FMath::IsFinite(Value)||Value<C.Lo-.000001||Value>C.Hi+.000001)return false;
            Trial.Both[I].Field[J]=float(Value);
        }
    }
    Work=Trial;bCompare=false;bPending=true;return true;
}
void ADistrictMode::SetDaylight(bool Evening)
{
    using S=FLightStudy;
    Study.bPending=true;
    if(Celestial.bActive){IlluminateSky();return;}
    for(TActorIterator<ADirectionalLight> It(GetWorld());It;++It)
    {
        It->SetActorRotation(FRotator(-LightValue(S::Elevation),LightValue(S::Azimuth),0.));
        auto* Sun=CastChecked<UDirectionalLightComponent>(It->GetLightComponent());
        Sun->SetLightSourceAngle(LightValue(S::Width));
        Sun->SetTemperature(LightValue(S::Heat));
        Sun->SetLightColor(FMath::Lerp(FLinearColor::White,FLinearColor(.52f,.71f,1.f),SkyDusk),false);
        Sun->SetIntensity(LightValue(S::Energy));
        Sun->SetIndirectLightingIntensity(LightValue(S::Bounce));
        Sun->SetVolumetricScatteringIntensity(LightValue(S::Beams));
    }
    for(TActorIterator<ASkyLight> It(GetWorld());It;++It)
    {
        auto* SkyLight=It->GetLightComponent();
        const float Blue=LightValue(S::SkyCool);
        SkyLight->SetLightColor(FMath::Lerp(FLinearColor(1.f,.92f,.82f),FLinearColor(.63f,.805f,1.f),Blue));
        SkyLight->SetIntensity(LightValue(S::Sky));
    }
    for(TActorIterator<AExponentialHeightFog> It(GetWorld());It;++It)
    {
        auto* Fog=It->GetComponent();
        Fog->SetFogInscatteringColor(FMath::Lerp(FLinearColor(.202f,.284f,.353f),FLinearColor(.0013f,.0022f,.0057f),SkyDusk));
        Fog->SetFogDensity(LightValue(S::Haze)*.001f);
        Fog->SetVolumetricFogExtinctionScale(LightValue(S::Air));
    }
}
void ADistrictMode::Grade(AVisitor* V,float Dt)
{
    using S=FLightStudy;
    auto& P=V->Sight->PostProcessSettings;
    P.AutoExposureBias=FMath::FInterpTo(P.AutoExposureBias,LightValue(S::Bias)+Preferences.Get(RegiaGuide::Brightness),Dt,4.5f);
    if(!Study.bPending)return;
    Study.bPending=false;
    P.bOverride_AutoExposureSpeedUp=P.bOverride_AutoExposureSpeedDown=true;
    const bool FastClock=Test==TEXT("SkyFilm")||(Celestial.bActive&&Celestial.Speed()>=30);
    P.AutoExposureSpeedUp=FastClock?12.f:4.5f;P.AutoExposureSpeedDown=FastClock?10.f:2.5f;
    P.bOverride_LocalExposureHighlightContrastScale=P.bOverride_LocalExposureShadowContrastScale=true;
    P.LocalExposureHighlightContrastScale=LightValue(S::Highlights);
    P.LocalExposureShadowContrastScale=LightValue(S::Shadows);
    P.bOverride_ColorSaturation=P.bOverride_ColorContrast=true;
    P.ColorSaturation=FVector4(1.f,1.f,1.f,LightValue(S::Chroma));
    P.ColorContrast=FVector4(1.f,1.f,1.f,LightValue(S::Contrast));
    P.bOverride_BloomIntensity=true;P.BloomIntensity=LightValue(S::Bloom);
    P.VignetteIntensity=LightValue(S::Edge);
}


#include "IronLight.inl"

bool ADistrictMode::TestStudy()
{
    if(RegiaInterface::IronActive())
        for(FIntPoint Size:{FIntPoint(640,360),FIntPoint(960,1080),FIntPoint(1024,768),
            FIntPoint(1366,768),FIntPoint(1920,1080),FIntPoint(2560,1080)})
            if(!RegiaLight::FDesk(Size.X,Size.Y).Valid())return false;
    using S=FLightStudy;
    const S::FPair Original=Study.Work;
    const FString File=LocalFile(TEXT("TestLight.json"));
    if(!Study.Store(File))return false;
    ++StudyChecks;
    Study.Preset(2);
    if(!Study.Restore(File))return false;
    for(int32 I=0;I<2;++I)for(int32 J=0;J<S::Count;++J)
    {
        if(!FMath::IsNearlyEqual(Study.Work.Both[I].Field[J],Original.Both[I].Field[J],.0001f))return false;
        ++StudyChecks;
    }
    Study.Work.Both[1].Field[S::Heat]=-900.f;
    if(!Study.Store(File))return false;
    Study.Work=Original;
    if(Study.Restore(File))return false;
    ++StudyChecks;
    Study.Snapshot=Original;Study.Preset(1);Study.bCompare=true;
    if(LightValue(S::Elevation)!=Original.Both[0].Field[S::Elevation])return false;
    ++StudyChecks;
    Study.bCompare=false;Study.Work=Original;
    SetLight(false);
    return Study.Store(File);
}
bool ADistrictMode::UseStudy(AVisitor* V,APlayerController* PC,float Dt)
{
    using namespace RegiaLight;
    auto Press=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if(Trade.Active())return false;
    auto& S=Study;
    const bool Iron=RegiaInterface::IronActive();
    if(Press(EKeys::F3)||(S.bOpen&&(Press(EKeys::Escape)||
        (Iron&&(Press(EKeys::RightMouseButton)||Press(EKeys::Gamepad_FaceButton_Right))))))
    {
        S.bOpen=!S.bOpen;
        bPhotograph=bOptions=bMap=bHelp=false;Intro=NoticeSeconds=0.f;
        S.Feedback=S.Repeat=0;
        V->bFocus=false;
        V->Sight->SetFieldOfView(Preferences.Get(RegiaGuide::Lens));
        V->GetCharacterMovement()->StopMovementImmediately();
        if(S.bOpen){S.Snapshot=S.Work;S.Grab=INDEX_NONE;}
        else if(S.bCompare){S.bCompare=false;SetLight(bNight);}
        SkyDesk();
        return true;
    }
    if(!S.bOpen)return false;
    S.Seconds=FMath::Max(0.f,S.Seconds-Dt);
    int32 W=1,H=1;
    PC->GetViewportSize(W,H);
    const float A=FMath::Max(.001f,FMath::Min(H/716.f,W/862.f));
    float X=0,Y=0;
    const bool Mouse=PC->GetMousePosition(X,Y);
    const bool Click=Mouse&&Press(EKeys::LeftMouseButton);
    const bool Held=Mouse&&PC->IsInputKeyDown(EKeys::LeftMouseButton);
    const FDesk Layout(W,H);
    const int32 Id=Iron&&Click?Layout.Hit(X,Y):INDEX_NONE;
    const float PositionX=X;
    X=(X-W*.026f)/A;Y=(Y-H*.5f)/A+DeskH*.5f;
    const bool Hit=!Iron&&Click&&X>=18&&X<DeskW-18;
    if(Id==FDesk::Close||(Hit&&Y<60&&X>372)){S.bOpen=false;S.bCompare=false;SetLight(bNight);SkyDesk();return true;}
    if(Press(EKeys::L)||Id==FDesk::Hour||(Hit&&Y<62&&X>220))SetLight(!bNight);
    if(Press(EKeys::Tab)||(Iron&&Press(EKeys::Gamepad_RightShoulder)))S.Page=(S.Page+1)%S.Pages;
    if(Iron&&Press(EKeys::Gamepad_LeftShoulder))S.Page=(S.Page+S.Pages-1)%S.Pages;
    if(Id>=FDesk::Page&&Id<FDesk::Row)S.Page=Id-FDesk::Page;
    if(Hit&&Y>70&&Y<119)S.Page=FMath::Clamp(int32((X-17)/100),0,S.Pages-1);
    if(Press(EKeys::Up)||(Iron&&Press(EKeys::Gamepad_DPad_Up)))S.Row=(S.Row+S.Rows-1)%S.Rows;
    if(Press(EKeys::Down)||(Iron&&Press(EKeys::Gamepad_DPad_Down)))S.Row=(S.Row+1)%S.Rows;
    const bool Action=Hit&&Y>=517&&Y<565;
    const int32 Button=Id>=FDesk::Button&&Id<FDesk::Hour?Id-FDesk::Button:
        Action?FMath::Clamp(int32((X-17)/100),0,3):INDEX_NONE;
    if(Press(EKeys::SpaceBar)||Button==0||(Iron&&Press(EKeys::Gamepad_FaceButton_Left)))
    {
        S.bCompare=!S.bCompare;S.Grab=INDEX_NONE;S.Seconds=0;
        SetLight(bNight);
    }
    if(Press(EKeys::One))S.Bank=1;
    if(Press(EKeys::Two))S.Bank=2;
    if(Press(EKeys::Three))S.Bank=3;
    if(Button==1)S.Bank=S.Bank%3+1;
    const FString File=LocalFile(*FString::Printf(TEXT("Lighting%d.json"),S.Bank));
    if(Press(EKeys::R))
    {
        S.Preset(0);SetLight(bNight);
        S.Feedback=4;S.Seconds=2.f;
    }
    if(Press(EKeys::A)){S.Snapshot=S.Work;S.bCompare=false;SetLight(bNight);S.Feedback=5;S.Seconds=2.f;}
    if(Press(EKeys::D)){S.Preset(1);SetLight(false);}
    if(Press(EKeys::G)){S.Preset(2);SetLight(false);}
    if(Press(EKeys::K)||Button==2)
    {
        const bool OK=!S.bCompare&&S.Store(File);
        S.Feedback=OK?1:(S.bCompare?6:Iron?-2:-1);S.Seconds=2.f;
    }
    if(Press(EKeys::J)||Button==3)
    {
        const bool OK=S.Restore(File);
        if(OK)SetLight(bNight);
        S.Feedback=OK?2:-1;S.Seconds=2.f;
    }
    if(!Held)S.Grab=INDEX_NONE;
    if(S.bCompare)return true;
    if(Id>=FDesk::Row&&Id<FDesk::Button)
    {
        S.Row=Id-FDesk::Row;
        const float Local=(PositionX-Layout.X)/Layout.K;
        if(Local>=FDesk::Start-6&&Local<=FDesk::Start+FDesk::Length+6)S.Grab=S.Row;
    }
    if(Hit&&Y>=First-Cell*.5f&&Y<First+Cell*(S.Rows-.5f))
    {
        S.Row=FMath::FloorToInt((Y-First)/Cell+.5f);
        if(X>=Slider-6&&X<=Slider+Range+6)S.Grab=S.Row;
    }
    if(S.Grab!=INDEX_NONE)S.Row=S.Grab;
    const int32 Index=S.Page*S.Rows+S.Row;
    const auto& C=Controls[Index];
    float& Value=S.Work.Both[int32(bNight)].Field[Index];
    const float Before=Value;
    int32 Step=Press(EKeys::MouseScrollUp)-Press(EKeys::MouseScrollDown);
    if(Iron)Step+=int32(Press(EKeys::Gamepad_DPad_Right))-int32(Press(EKeys::Gamepad_DPad_Left));
    const int32 Direction=int32(PC->IsInputKeyDown(EKeys::Right))-int32(PC->IsInputKeyDown(EKeys::Left));
    if(Direction==0)S.Repeat=0.f;
    else if((S.Repeat-=Dt)<=0)
    {
        S.Repeat=Press(EKeys::Right)||Press(EKeys::Left)?.3f:.064f;
        Step+=Direction;
    }
    Value+=C.Step*Step*(PC->IsInputKeyDown(EKeys::LeftShift)?5.f:1.f);
    if(S.Grab!=INDEX_NONE)
    {
        float T=Iron?Layout.Fraction(PositionX):FMath::Clamp((X-Slider)/Range,0.f,1.f);
        if(Index==FLightStudy::Energy)T=T*T*T;
        Value=C.Lo+FMath::RoundToFloat(T*(C.Hi-C.Lo)/C.Step)*C.Step;
    }
    Value=FMath::Clamp(Value,C.Lo,C.Hi);
    if(Value!=Before)
    {
        if(Index<FLightStudy::Bias)SetLight(bNight);
        S.bPending=true;
    }
    return true;
}

void ADistrictHUD::DrawStudy(ADistrictMode* Mode)
{
    using namespace RegiaLight;
    auto* Font=GEngine->GetMediumFont();
    if(!Font)return;
    if(RegiaInterface::IronActive())
    {
        float PX=-1,PY=-1;
        if(PlayerOwner)PlayerOwner->GetMousePosition(PX,PY);
        GradePanel(*this,*Canvas,*Mode,PX,PY);
        return;
    }
    const auto& S=Mode->Study;
    const bool PT=Mode->bPortuguese;
    const float W=Canvas->SizeX,H=Canvas->SizeY;
    const float A=FMath::Min(H/716.f,W/862.f),X=W*.026f,Y=(H-DeskH*A)*.5f;
    const FLinearColor Ink(.007f,.019f,.023f,.943f),Gold(.91f,.578f,.236f),Paper(.958f,.892f,.757f),Muted(.485f,.583f,.536f);
    const FLinearColor Track(.068f,.109f,.117f),Hot(.102f,.171f,.169f);
    auto Box=[&](float U,float V,float Dx,float Dy,FLinearColor C){DrawRect(C,X+U*A,Y+V*A,Dx*A,Dy*A);};
    auto Label=[&](const FString& Text,float U,float V,float Width,float MaxH,FLinearColor C,bool Centre=false)
    {
        float DX=0,DY=0;
        GetTextSize(Text,DX,DY,Font,1.f);
        const float K=FMath::Min(Width/FMath::Max(1.f,DX),MaxH/FMath::Max(1.f,DY));
        DrawText(Text,C,X+(U+(Centre?(Width-K*DX)*.5f:0.f))*A,Y+(V-.5f*K*DY)*A,Font,K*A,false);
    };
    Box(0,0,DeskW,DeskH,Ink);
    Box(0,0,DeskW,2,Gold);Box(19,64,DeskW-38,1,Track);
    Label(PT?TEXT("ESTUDO DE LUZ"):TEXT("LIGHT STUDY"),22,35,194,23,Paper);
    Label(Mode->bNight?(PT?TEXT("L   NOITE"):TEXT("L   NIGHT")):(PT?TEXT("L   DIA"):TEXT("L   DAY")),239,35,112,17,Gold,true);
    Label(TEXT("×"),384,33,28,23,Paper,true);
    const TCHAR* Titles[]={TEXT("Sun"),TEXT("Air & fire"),TEXT("Colour"),TEXT("Camera"),
        TEXT("Sol"),TEXT("Ar e fogo"),TEXT("Cor"),TEXT("Câmera")};
    for(int32 I=0;I<S.Pages;I++)
    {
        const float U=18+100*I;
        if(I==S.Page)Box(U,78,98,36,Hot);
        Label(Titles[I+4*PT],U+4,96,90,17,I==S.Page?Paper:Muted,true);
    }
    for(int32 I=0;I<S.Rows;I++)
    {
        const int32 Index=S.Page*S.Rows+I;
        const auto& C=Controls[Index];
        const float V=First+I*Cell;
        if(I==S.Row){Box(18,V-22,397,44,Track);Box(18,V-22,2,44,Gold);}
        const float Value=Mode->LightValue(FLightStudy::EField(Index));
        float T=FMath::Clamp((Value-C.Lo)/(C.Hi-C.Lo),0.f,1.f);
        if(Index==FLightStudy::Energy)T=FMath::Pow(T,1.f/3.f);
        Label(PT?C.LabelPT:C.Label,28,V,133,18,Paper);
        Box(Slider,V-1,Range,2,Muted);Box(Slider,V-1,T*Range,2,Gold);
        Box(Slider+T*Range-2,V-8,4,16,S.bCompare?Muted:Gold);
        Label(FString::Printf(TEXT("%.*f"),C.Precision,Value),348,V,62,17,Paper,true);
    }
    Box(18,503,397,1,Track);
    const FString Button[]={S.bCompare?(PT?TEXT("A  Antes"):TEXT("A  Before")):(PT?TEXT("B  Agora"):TEXT("B  Live")),
        FString::Printf(TEXT("%s %d"),PT?TEXT("Banco"):TEXT("Slot"),S.Bank),PT?TEXT("K  Salvar"):TEXT("K  Save"),PT?TEXT("J  Abrir"):TEXT("J  Load")};
    for(int32 I=0;I<4;I++)
    {
        const float U=18+100*I;
        Box(U,520,97,41,I==0?Hot:Track);
        Label(Button[I],U+4,540,89,17,I==0?Gold:Paper,true);
    }
    Label(PT?TEXT("Espaço  A/B    A  Fixar    R  Restaurar    F3  Fechar"):TEXT("Space  A/B    A  Set before    R  Reset    F3  Close"),21,587,392,16,Paper,true);
    FString Foot=PT?TEXT("Tab  Grupo     D  Meio-dia     G  Fim de tarde"):TEXT("Tab  Group     D  Midday     G  Late sun");
    if(S.Seconds>0)
    {
        if(S.Feedback==1)Foot=PT?TEXT("Ajustes salvos"):TEXT("Preset saved");
        if(S.Feedback==2)Foot=PT?TEXT("Ajustes carregados"):TEXT("Preset loaded");
        if(S.Feedback==4)Foot=PT?TEXT("Luz inicial"):TEXT("Default light restored");
        if(S.Feedback==5)Foot=PT?TEXT("Vista A fixada"):TEXT("Before updated");
        if(S.Feedback==6)Foot=PT?TEXT("Volte a B para salvar"):TEXT("Switch to B to save");
        if(S.Feedback<0)Foot=PT?TEXT("Banco vazio ou inacessível"):TEXT("Slot empty or unavailable");
    }
    Label(Foot,21,617,392,16,S.Seconds>0?Gold:Muted,true);
}

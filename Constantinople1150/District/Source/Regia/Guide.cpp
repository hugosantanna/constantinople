#include "DistrictMode.h"
#include "Passers.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "Engine/Texture2D.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "InputCoreTypes.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"

namespace RegiaGuide
{
    struct FDestination
    {
        double X,Y,Floor,Pitch,Yaw,PinX,PinY;
    };
    static constexpr FDestination Places[]={
        #include "Destinations.inl"
    };
    constexpr int32 PlaceCount=UE_ARRAY_COUNT(Places);
    static_assert(PlaceCount==10);
    enum EPage : uint8 { Map,MapPT,Help,HelpPT,Start,StartPT,Here,Options,OptionsPT,Values,Captions,Actions,PageCount };
    static_assert(SettingCount==7&&int32(ENotice::Count)==8);
}

bool ADistrictMode::FindLanding(AVisitor* V,const FVector& Base,bool Evening,FVector& Foot,double MaxRadius) const
{
    FCollisionQueryParams Params(SCENE_QUERY_STAT(WalkDestination),false,V);
    const auto* Shape=V->GetCapsuleComponent();
    const float Half=Shape->GetScaledCapsuleHalfHeight();
    const float Radius=Shape->GetScaledCapsuleRadius();
    // The residents keep walking while the guide is open. Reserve a little
    // space at the landing, including for people who are currently culled.
    for(int32 I=0;I<37;I++)
    {
        const double Angle=UE_DOUBLE_PI*(I-1)*.166666666666667;
        const double R=I==0?0.:MaxRadius*(1+(I-1)/12)/3.;
        if(I>0&&MaxRadius<=0.)break;
        FVector P=Base+FVector(R*FMath::Cos(Angle),R*FMath::Sin(Angle),0.);
        FHitResult Ground;
        if(!GetWorld()->LineTraceSingleByChannel(Ground,P+FVector(0,0,37),P-FVector(0,0,33),ECC_Visibility,Params))continue;
        if(FMath::Abs(Ground.ImpactPoint.Z-Base.Z)>14.||Ground.ImpactNormal.Z<.74)continue;
        P.Z=Ground.ImpactPoint.Z;
        if(Pedestrians.IsValid()&&!Pedestrians->LandingClear(P,Evening))continue;
        if(GetWorld()->OverlapBlockingTestByChannel(P+FVector(0,0,Half+3.),FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeCapsule(Radius+.5f,Half),Params))continue;
        // An occupied doorway must not push a returning visitor through
        // the back wall of a building. Check the segment at chest height.
        const FVector Above(0,0,Half+14.f);
        if(I>0&&GetWorld()->LineTraceTestByChannel(Base+Above,P+Above,ECC_Visibility,Params))continue;
        Foot=P;
        return true;
    }
    return false;
}
bool ADistrictMode::Visit(AVisitor* V,APlayerController* PC,int32 Index)
{
    if(Index<0||Index>=RegiaGuide::PlaceCount)return false;
    const auto& D=RegiaGuide::Places[Index];
    const FVector Base=FVector(D.X,D.Y,D.Floor)*100.;
    FVector Foot=Base;
    if(!FindLanding(V,Base,bNight,Foot,108.))
    {
        Notify(RegiaGuide::ENotice::Blocked);
        return false;
    }
    Go(V,PC,Foot+FVector(0,0,V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+3.),FRotator(D.Pitch,D.Yaw,0.));
    V->Sight->SetFieldOfView(Preferences.Get(RegiaGuide::Lens));
    MapIndex=Index;
    Intro=0;
    ArrivalFade=.69f;
    if(bTestTravel)
    {
        UE_LOG(LogTemp,Display,TEXT("REGIA travel %d offset %.1f cm"),Index+1,FVector::Dist2D(Foot,Base));
        if(Route.IsValidIndex(Leg))Route[Leg].Point=Foot;
    }
    return true;
}

void ADistrictMode::UpdateCursor(APlayerController* PC)
{
    const bool Show=bMap||bOptions;
    if(bCursorVisible==Show)return;
    bCursorVisible=Show;
    PC->SetShowMouseCursor(Show);
    bSkipMouse=true;
    if(Show)
    {
        PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        PreviousCursor=FVector2D(-1.,-1.);
    }
    else PC->SetInputMode(FInputModeGameOnly());
}

bool ADistrictMode::UseGuide(AVisitor* V,APlayerController* PC)
{
    auto Press=[PC](const FKey& K){return PC->WasInputKeyJustPressed(K);};
    if(Press(EKeys::Escape)||Press(EKeys::Gamepad_FaceButton_Right))
    {
        if(bMap||bHelp||bOptions){bMap=bHelp=bOptions=false;Intro=0;}
        else if(Press(EKeys::Escape))RequestEngineExit(TEXT("End of visit"));
        return true;
    }
    if(Press(EKeys::P)){bPortuguese=!bPortuguese;SavePreferences();}
    if(Press(EKeys::Tab)){bPhotograph=!bPhotograph;bMap=bHelp=bOptions=false;return true;}
    if(Press(EKeys::O)||Press(EKeys::F2)||Press(EKeys::Gamepad_FaceButton_Left))
    {
        bOptions=!bOptions;bMap=bHelp=bPhotograph=false;Intro=NoticeSeconds=0;
        if(bOptions)V->GetCharacterMovement()->StopMovementImmediately();
        return true;
    }
    const bool ByPad=Press(EKeys::Gamepad_Special_Left);
    if(Press(EKeys::M)||ByPad)
    {
        bMap=!bMap;bMapPad=ByPad;bOptions=bHelp=bPhotograph=false;Intro=NoticeSeconds=0;
        if(bMap)V->GetCharacterMovement()->StopMovementImmediately();
        return true;
    }
    if(Press(EKeys::H)||Press(EKeys::F1)||Press(EKeys::Gamepad_Special_Right))
    {
        bHelp=!bHelp;bMap=bOptions=bPhotograph=false;Intro=NoticeSeconds=0;
        if(bHelp)V->GetCharacterMovement()->StopMovementImmediately();
        return true;
    }
    int32 W=1,H=1;
    float MouseX=0.f,MouseY=0.f;
    const bool Cursor=bCursorVisible&&PC->GetMousePosition(MouseX,MouseY);
    const bool Click=Cursor&&Press(EKeys::LeftMouseButton);
    const FVector2D Now(MouseX,MouseY);
    const bool Hover=Cursor&&(Click||(PreviousCursor.X>=0.&&!PreviousCursor.Equals(Now,.5)));
    if(Cursor){PC->GetViewportSize(W,H);PreviousCursor=Now;}
    if(bOptions)
    {
        using namespace RegiaGuide;
        int32& Row=Preferences.Row;
        int32 Direction=0;
        const float K=FMath::Max(.01f,FMath::Min(W/884.f,H/1020.f));
        const float X=(MouseX-W*.05f)/K,Y=(MouseY-(H-910*K)*.5f)/K;
        const bool OnPanel=Cursor&&X>=60&&X<=710;
        if(OnPanel&&Y>=206&&Y<654&&Hover)
        {
            Row=FMath::Clamp(FMath::FloorToInt((Y-206)/64),0,int32(SettingCount)-1);
            if(Click&&X>=405)Direction=X<569?-1:1;
        }
        if(Press(EKeys::Up)||Press(EKeys::Gamepad_DPad_Up))Row=(Row+SettingCount-1)%SettingCount;
        if(Press(EKeys::Down)||Press(EKeys::Gamepad_DPad_Down))Row=(Row+1)%SettingCount;
        if(Press(EKeys::Right)||Press(EKeys::Gamepad_DPad_Right)||Press(EKeys::MouseScrollUp))Direction=1;
        if(Press(EKeys::Left)||Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::MouseScrollDown))Direction=-1;
        const bool Action=OnPanel&&Click&&Y>746&&Y<805;
        if(Press(EKeys::R)||Press(EKeys::Gamepad_FaceButton_Top)||(Action&&X<381))
        {
            Preferences=FPreferences();
            ApplyPreferences(V);
            if(SavePreferences())Notify(ENotice::Reset);
        }
        else if(Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom)||Action)bOptions=false;
        else if(Direction)
        {
            const int32 Was=Preferences.Values[Row];
            Preferences.Change(Direction);
            if(Was!=Preferences.Values[Row]){ApplyPreferences(V);SavePreferences();}
        }
        return true;
    }
    if(bMap)
    {
        int32 To=INDEX_NONE;
        static const FKey Main[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine,EKeys::Zero};
        static const FKey Num[]={EKeys::NumPadOne,EKeys::NumPadTwo,EKeys::NumPadThree,EKeys::NumPadFour,EKeys::NumPadFive,EKeys::NumPadSix,EKeys::NumPadSeven,EKeys::NumPadEight,EKeys::NumPadNine,EKeys::NumPadZero};
        constexpr int32 N=RegiaGuide::PlaceCount;
        if(Hover&&W>0&&H>0)
        {
            const float A=FMath::Min(W/2048.f,H/1152.f);
            const float U=(MouseX-W*.5f)/A+1024,VV=(MouseY-H*.5f)/A+576;
            int32 Candidate=INDEX_NONE;
            if(U>=50&&U<602&&VV>=304&&VV<844)Candidate=FMath::FloorToInt((VV-304)/54);
            for(int32 I=0;I<N;I++)
            {
                const auto& D=RegiaGuide::Places[I];
                if(FMath::Square(D.PinX-U)+FMath::Square(D.PinY-VV)<1024.)Candidate=I;
            }
            if(Candidate!=INDEX_NONE){bMapPad=true;MapIndex=Candidate;if(Click)To=Candidate;}
            if(Click&&VV>1034&&VV<1091)
            {
                if(U>51&&U<277)bMap=false;
                if(U>=277&&U<511){bPortuguese=!bPortuguese;SavePreferences();}
            }
        }
        for(int32 I=0;I<N;++I)if(Press(Main[I])||Press(Num[I]))To=I;
        if(Press(EKeys::Down)||Press(EKeys::Gamepad_DPad_Down)){bMapPad=true;MapIndex=(MapIndex+1)%N;}
        if(Press(EKeys::Up)||Press(EKeys::Gamepad_DPad_Up)){bMapPad=true;MapIndex=(MapIndex-1+N)%N;}
        if(Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom))To=MapIndex;
        if(To!=INDEX_NONE&&Visit(V,PC,To))bMap=false;
        return true;
    }
    if(Press(EKeys::F5)||Press(EKeys::Gamepad_DPad_Left))
    {
        bPhotograph=bHelp=false;SaveSpot(V,PC);return true;
    }
    if(Press(EKeys::F9)||Press(EKeys::Gamepad_DPad_Right))
    {
        bPhotograph=bHelp=false;RestoreSpot(V,PC);return true;
    }
    if(bHelp)return true;
    if(Press(EKeys::Gamepad_FaceButton_Top))SetLight(!bNight);
    return false;
}

void ADistrictHUD::BeginPlay()
{
    Super::BeginPlay();
    for(const TCHAR* Page:{TEXT("PlanEN"),TEXT("PlanPT"),TEXT("KeysEN"),TEXT("KeysPT"),
        TEXT("ArrivalEN"),TEXT("ArrivalPT"),TEXT("Visitor"),TEXT("OptionsEN"),TEXT("OptionsPT"),
        TEXT("SettingsValues"),TEXT("Messages"),TEXT("Actions")})
    {
        const FString Asset=FString::Printf(TEXT("/Game/Guide/%s.%s"),Page,Page);
        Papers.Add(LoadObject<UTexture2D>(nullptr,*Asset));
    }
    int32 Loaded=0;
    for(const auto& Page:Papers)Loaded+=IsValid(Page.Get())?1:0;
    UE_LOG(LogTemp,Display,TEXT("REGIA illustrated guide pages=%d"),Loaded);
}

bool ADistrictHUD::DrawGuide(ADistrictMode* Mode)
{
    using namespace RegiaGuide;
    if(Papers.Num()!=PageCount||Papers.Contains(nullptr))return false;
    const float W=Canvas->SizeX,H=Canvas->SizeY;
    const float K=FMath::Min(W/2048.f,H/1152.f);
    const float X=(W-2048.f*K)*.5f,Y=(H-1152.f*K)*.5f;
    auto Notice=[&]()
    {
        if(Mode->NoticeSeconds<=0.f)return;
        const int32 Index=int32(Mode->Message)*2+int32(Mode->bPortuguese);
        const float A=FMath::Min(W/800.f,H/1096.f);
        const float Alpha=FMath::Min(1.f,Mode->NoticeSeconds*3.6f);
        DrawTexture(Papers[Captions],(W-720*A)*.5f,H-97*A,720*A,76*A,0,Index/16.f,1,1.f/16,
                    FLinearColor(1,1,1,Alpha));
    };
    if(Mode->bOptions)
    {
        // Keep the view to the right visible during live adjustments.
        const float A=FMath::Min(W/884.f,H/1020.f);
        const float Left=W*.05f,Top=(H-910*A)*.5f;
        DrawTexture(Papers[Mode->bPortuguese?OptionsPT:Options],Left,Top,780*A,910*A,0,0,1,1);
        const int32 Row=Mode->Preferences.Row;
        DrawRect(FLinearColor(1.f,.71f,.3f,.13f),Left+50*A,Top+(210+64*Row)*A,677*A,56*A);
        DrawRect(FLinearColor(1.f,.71f,.3f),Left+51*A,Top+(217+64*Row)*A,4*A,42*A);
        for(int32 I=0;I<SettingCount;I++)
        {
            const auto Index=Mode->Preferences.Values[I];
            DrawTexture(Papers[Values],Left+477*A,Top+(210+64*I)*A,184*A,56*A,
                        Index/11.f,I/7.f,1.f/11,1.f/7);
        }
        Notice();
        return true;
    }
    if(Mode->bMap)
    {
        DrawRect(FLinearColor(.006f,.016f,.018f),0,0,W,H);
        DrawTexture(Papers[Mode->bPortuguese?MapPT:Map],X,Y,2048*K,1152*K,0,0,1,1);
        if(Mode->bMapPad)
        {
            DrawRect(FLinearColor(1.f,.82f,.37f),X+43*K,Y+(314+54*Mode->MapIndex)*K,6*K,34*K);
            const auto& Place=Places[Mode->MapIndex];
            DrawRect(FLinearColor(.095f,.23f,.215f),X+(Place.PinX-17)*K,Y+(Place.PinY+24)*K,34*K,5*K);
        }
        if(PlayerOwner&&PlayerOwner->GetPawn())
        {
            const auto P=PlayerOwner->GetPawn()->GetActorLocation();
            const float U=1623.f+float(P.X)*.0356f,V=380.f+float(P.Y)*.0356f;
            const float Angle=float(PlayerOwner->GetControlRotation().Yaw);
            DrawTexture(Papers[Here],X+(U-40)*K,Y+(V-40)*K,80*K,80*K,0,0,1,1,
                        FLinearColor::White,BLEND_Translucent,1.f,false,Angle,FVector2D(.5,.5));
        }
        Notice();
        return true;
    }
    if(Mode->bHelp)
    {
        DrawRect(FLinearColor(.002f,.009f,.012f,.51f),0,0,W,H);
        const float A=FMath::Min(W/1046.f,H/1040.f);
        DrawTexture(Papers[Mode->bPortuguese?HelpPT:Help],(W-986*A)*.5f,(H-956*A)*.5f,986*A,956*A,0,0,1,1);
    }
    else if(Mode->Intro>0&&Mode->NoticeSeconds<=0.f)
    {
        const float A=FMath::Min(H/1190.f,W/875.f);
        DrawTexture(Papers[Mode->bPortuguese?StartPT:Start],W*.03f,H-225*A,756*A,174*A,0,0,1,1,
            FLinearColor(1,1,1,FMath::Min(1.f,2.f*Mode->Intro)));
    }
    if(!Mode->bHelp&&Mode->NoticeSeconds<=0.f)
    {
        const auto& T=Mode->Trade;
        int32 Key=INDEX_NONE;
        if(T.State==ETrade::Waiting)Key=4;
        else if(T.State==ETrade::Approach||T.State==ETrade::Exchange)Key=5;
        else if(T.State==ETrade::Examine)Key=6;
        else if(!T.Active())
        {
            if(T.Reminder>0.f)Key=T.Miss>0.f?9:T.bBread?12:8;
            else if(T.bInReach)Key=T.bBread?7:T.Coins<=0?3:T.Coins-1;
        }
        if(Key!=INDEX_NONE)
        {
            const int32 I=14*(2*int32(T.bPad)+int32(Mode->bPortuguese))+Key;
            const float A=FMath::Min(W/1010.f,H/1012.f);
            DrawTexture(Papers[Actions],W*.5f-480*A,H-113*A,960*A,72*A,0,I/56.f,1,1.f/56);
        }
    }
    if(Mode->ArrivalFade>0)
    {
        const float T=FMath::Min(1.f,Mode->ArrivalFade*2.1f);
        DrawRect(FLinearColor(.006f,.014f,.017f,T*T*(3.f-2.f*T)),0,0,W,H);
    }
    Notice();
    return true;
}

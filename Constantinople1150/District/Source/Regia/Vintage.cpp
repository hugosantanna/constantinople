#include "Vintage.h"
#include "Acoustics.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "DistrictMode.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "RegiaProps.h"

namespace RegiaVintage
{
    constexpr double ThreadPitch=11.9; // cm per revolution
    constexpr float Stop=8.4f;
    constexpr float Pressed=3.97f;
    constexpr float Release=5.28f;
    static bool Busy(const ADistrictMode& M)
    {
        return M.bInspect||M.bFilm||M.bFreeze||M.bPhotograph||M.Yard||M.Conversation||
            M.bMap||M.bHelp||M.bOptions||M.Study.bOpen||M.GalataIndex>=0||M.Reading>=0||
            M.BelowHill()||M.Trade.Active();
    }
}

bool FVintner::Init(ADistrictMode& Mode)
{
    if(!Mode.IsFirstHill())return false;
    static const FName Tags[]={TEXT("VintageScrew"),TEXT("VintageBeam"),TEXT("VintagePlaten"),
                               TEXT("VintageFlow"),TEXT("VintageBowl")};
    static_assert(UE_ARRAY_COUNT(Tags)==Parts);
    for(TActorIterator<AActor> It(Mode.GetWorld());It;++It)
    {
        if(It->Tags.IsEmpty())continue;
        for(int32 I=0;I<Parts;++I)
        {
            if(!It->ActorHasTag(Tags[I]))continue;
            if(Mounted[I].IsValid())return false;
            Mounted[I]=*It;
            Rest[I]=It->GetActorTransform();
        }
    }
    for(const auto& Mount:Mounted)if(!Mount.IsValid())return false;
    Arm=FVector::Dist2D(Rest[Beam].GetLocation(),Rest[Screw].GetLocation());
    ShortArm=FVector::Dist2D(Rest[Beam].GetLocation(),Rest[Platen].GetLocation());
    if(Arm<600.||Arm>800.||ShortArm<200.||ShortArm>300.)return false;
    Thread=360.*Arm/RegiaVintage::ThreadPitch;
    auto* Spindle=Mounted[Screw].Get();
    auto* Bar=NewObject<UBoxComponent>(Spindle);
    Bar->SetupAttachment(Spindle->GetRootComponent());
    Bar->SetMobility(EComponentMobility::Movable);
    Bar->SetRelativeLocation(FVector(0.,0.,124.));
    Bar->SetBoxExtent(FVector(126.2,7.,7.5));
    Bar->SetGenerateOverlapEvents(false);
    Bar->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Bar->SetCollisionResponseToAllChannels(ECR_Ignore);
    for(auto Channel:{ECC_Pawn,ECC_Camera,ECC_Visibility})Bar->SetCollisionResponseToChannel(Channel,ECR_Block);
    Spindle->SetActorEnableCollision(true);
    Bar->RegisterComponent();
    Pose(0);
    UE_LOG(LogTemp,Display,TEXT("REGIA Mangana wine press %.1f cm beam, %.1f cm follower arm"),Arm,ShortArm);
    return true;
}

void FVintner::Pose(float Time)
{
    using namespace RegiaVintage;
    const auto Stroke=FMath::SmoothStep(0.f,Pressed,Time)-FMath::SmoothStep(Release,Stop,Time);
    const double Pitch=3.25*Stroke;
    const double Drop=FMath::Tan(FMath::DegreesToRadians(Pitch));
    const double Volume=bFull?1.-FMath::SmoothStep(0.f,1.42f,Time):0.;
    const double PressedOut=Volume+FMath::SmoothStep(1.66f,5.24f,Time);
    const double Head=23.3*PressedOut;
    const double Run=FMath::SmoothStep(1.49f,1.83f,Time)-FMath::SmoothStep(5.08f,5.37f,Time);
    const auto Turn=[this](EPart Part,const FRotator& Spin)
    {
        Mounted[Part]->SetActorRotation(Rest[Part].GetRotation()*Spin.Quaternion(),ETeleportType::TeleportPhysics);
    };
    Turn(Screw,FRotator(0.,-Thread*Drop,0.));
    Turn(Beam,FRotator(Pitch,0.,0.));
    Mounted[Platen]->SetActorLocation(Rest[Platen].GetLocation()-FVector(0.,0.,Drop*ShortArm));
    Mounted[Bowl]->SetActorLocation(Rest[Bowl].GetLocation()+FVector(0.,0.,Head));
    Mounted[Flow]->SetActorHiddenInGame(Run<.009);
    if(Run>.008)
    {
        const double Width=Run*(.88+.13*FMath::Sin(Time*21.));
        Mounted[Flow]->SetActorScale3D(FVector(Width,Width,(58.5-Head)/58.5));
    }
}

bool FVintner::CanReach(const ADistrictMode& Mode,const AVisitor& V)const
{
    if(RegiaVintage::Busy(Mode)||Mode.bFlying||Mode.ArrivalFade>0.f||
       (Mode.Market.IsValid()&&Mode.Market->Holding())||
       !V.GetCharacterMovement()->IsMovingOnGround())return false;
    const FVector Aim=Rest[Screw].GetLocation()+FVector(0.,0.,120.)-V.GetActorLocation();
    if(Aim.SizeSquared2D()>304.*304.||FMath::Abs(Aim.Z)>95.)return false;
    const auto Local=Rest[Screw].InverseTransformPosition(V.GetActorLocation());
    return Local.X>-201.&&Aim.GetSafeNormal2D().Dot(V.GetControlRotation().Vector().GetSafeNormal2D())>.59;
}

bool FVintner::Clear(const AVisitor& V)const
{
    const FVector Sep=V.GetActorLocation()-Rest[Screw].GetLocation();
    return FMath::Abs(Sep.Z-124.)>105.||Sep.Size2D()>129.+V.GetCapsuleComponent()->GetScaledCapsuleRadius();
}

bool FVintner::Action(const ADistrictMode& Mode,const AVisitor& V)
{
    if(!CanReach(Mode,V))return false;
    if(bWorking||!Clear(V))return true;
    bWorking=true;
    bWaiting=false;
    Clock=0.f;
    UE_LOG(LogTemp,Display,TEXT("REGIA vintage stroke started"));
    return true;
}

FString FVintner::Hint(const ADistrictMode& M,const AVisitor& V)const
{
    if(!CanReach(M,V))return {};
    if(bWaiting||!Clear(V))return M.bPortuguese?TEXT("Afaste-se da manivela"):TEXT("Step back from the handle");
    if(bWorking)return {};
    if(bFull)return M.bPortuguese?TEXT("Esvaziar a vasilha e prensar"):TEXT("Empty the bowl and press again");
    return M.bPortuguese?TEXT("Prensar as uvas"):TEXT("Press the grapes");
}

void FVintner::Tick(ADistrictMode& M,const AVisitor& V,float Dt)
{
    if(!bWorking||RegiaVintage::Busy(M)||Dt<=0.f)return;
    bWaiting=!Clear(V);
    if(bWaiting)return;
    for(const auto& Mount:Mounted)if(!Mount.IsValid()){bWorking=false;return;}
    const float Prev=Clock;
    Clock=FMath::Min(RegiaVintage::Stop,Clock+FMath::Min(.0667f,Dt));
    Pose(Clock);
    if(M.Acoustics)
        for(const float Hit:{.01f,1.33f,2.68f,5.38f,7.11f})
            if(Prev<Hit&&Clock>=Hit)
                M.Acoustics->Work(TEXT("GroveStaves"),Rest[Screw].GetLocation()+FVector(0.,0.,122.),.31f);
    if(Clock>=RegiaVintage::Stop)
    {
        bWorking=false;
        bFull=true;
        UE_LOG(LogTemp,Display,TEXT("REGIA vintage bowl full"));
    }
}

bool FVintner::CheckCycle()
{
    using namespace RegiaVintage;
    // Check the installed actors after actually driving them through two
    // full cycles. This catches bad pivots and mismatched tags on reimport.
    bool OK=true;
    for(int32 Cycle=0;Cycle<2;++Cycle)
    {
        bFull=Cycle>0;
        Pose(Pressed);
        const FVector Pivot=Rest[Beam].GetLocation();
        OK&=Mounted[Beam]->GetActorLocation().Equals(Pivot,.05)&&!Mounted[Flow]->IsHidden();
        const double Plunge=Rest[Platen].GetLocation().Z-Mounted[Platen]->GetActorLocation().Z;
        OK&=Plunge>14.9&&Plunge<15.3;
        const FVector Tip=Mounted[Beam]->GetActorTransform().TransformPosition(FVector(-Arm,0.,0.));
        OK&=Pivot.Z-Tip.Z>39.6&&Pivot.Z-Tip.Z<40.1;
        Pose(Stop);
        OK&=Mounted[Flow]->IsHidden()&&Mounted[Platen]->GetActorLocation().Equals(Rest[Platen].GetLocation(),.05);
        OK&=FMath::IsNearlyEqual(Mounted[Bowl]->GetActorLocation().Z-Rest[Bowl].GetLocation().Z,23.3,.05);
    }
    bFull=false;
    Pose(0.f);
    return OK;
}

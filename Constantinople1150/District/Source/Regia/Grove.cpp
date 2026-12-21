// The archived grove and the optional resident night study have separate clocks.
#include "DistrictMode.h"
#include "Acoustics.h"
#include "Components/CapsuleComponent.h"
#include "Components/LocalFogVolumeComponent.h"
#include "Components/BoxComponent.h"
#include "EngineUtils.h"
#include "Engine/LocalFogVolume.h"

namespace RegiaGrove
{
    #include "ManganaSite.inl"
    static const FVector Porch(22400.,-12300.,-1242.);
    // ArrivalVoyage::Landing uses Shore(19.84,41.54,-32.92) in metres.
    // FindLanding projects the deck datum to the physical surface.
    static const FVector Pier(46098.218,-42745.009,-3292.);
    static const FVector Approach=Porch+FVector(-40.,-927.,0.);
    static const FRotator PierFacing(-6.,167.2,0.);

    static float Smooth(float X)
    {
        X=FMath::Clamp(X,0.f,1.f);
        return X*X*(3.f-2.f*X);
    }
    static float Pulley(float Seconds)
    {
        const float Turn=Seconds/1.2f;
        const float Count=FMath::FloorToFloat(Turn);
        if(Count<12.f)return (Count+Smooth((Turn-Count)*2.f))/12.f;
        return 1.f-(Count-12.f+Smooth((Turn-Count)*2.f-1.f))*.1f;
    }
}

bool ADistrictMode::IsGroveReview() const
{
    return bInspect&&(Test==TEXT("GroveLoop")||Test==TEXT("GroveDusk")||
        Test==TEXT("CryptWalk")||Test==TEXT("CryptNight")||
        Test==TEXT("GroveFlight")||Test==TEXT("GroveHours"));
}

void ADistrictMode::PrepareGrove()
{
    // Story films, the resident loft and each explicit walking shortcut
    // stage their own arrival. Only the archived case defaults to the pier.
    bHippodromeStart=!bFilm&&bFirstHill&&(!bInspect||Test==TEXT("Racecourse"))&&
                      FParse::Param(FCommandLine::Get(),TEXT("Hippodrome"));
    const bool AllowEntry=!bFilm&&!bHippodromeStart&&!bSophiaStart&&!bGeorgeStart&&TourStart.IsEmpty()&&(!bInspect||IsGroveReview());
    bGrovePier=AllowEntry&&FParse::Param(FCommandLine::Get(),TEXT("ManganaPier"));
    bGroveStart=AllowEntry&&!bGrovePier&&(FParse::Param(FCommandLine::Get(),TEXT("ManganaGrove"))||
                 FParse::Param(FCommandLine::Get(),TEXT("GroveNight")));
    if(bFirstHill&&!bManganaHome&&!bInspect&&AllowEntry&&!bGroveStart)bGrovePier=true;
    static const FName PartTags[]={TEXT("GroveLatch"),TEXT("ManganaSling"),TEXT("ManganaCable"),
                              TEXT("BlachernaiSling"),TEXT("BlachernaiCable"),
                              TEXT("HillShutterL"),TEXT("HillShutterR"),TEXT("QuayBlind"),TEXT("QuayBar")};
    for(TActorIterator<AActor> It(GetWorld());It;++It)
    {
        auto* Part=*It;
        if(Part->Tags.IsEmpty())continue;
        for(uint8 Kind=0;Kind<UE_ARRAY_COUNT(PartTags);++Kind)
        {
            if(!Part->ActorHasTag(PartTags[Kind]))continue;
            auto& P=StreetParts.AddDefaulted_GetRef();
            P.Kind=Kind;
            P.Owner=Part;
            P.Origin=Part->GetActorTransform();
            if(Kind>=5)
            {
                ++HillShutters;
                const FVector At=P.Origin.TransformPosition(FVector(Kind==5?59.:Kind==6?-59.:0.,0.,0.));
                P.Lag=.17f*float(FMath::Abs(FMath::RoundToInt(At.X*.01+At.Y*.03))%17);
            }
            else if(Kind==0)
            {
                ++GroveDoors;
                const FVector At=P.Origin.GetLocation();
                P.Lag=float(FMath::Abs(FMath::RoundToInt(At.X+3.*At.Y))%13)*.085f;
                // Only the oak leaf moves. The masonry proxy remains fixed.
                auto* Block=NewObject<UBoxComponent>(Part);
                Block->SetupAttachment(Part->GetRootComponent());
                Block->SetMobility(EComponentMobility::Movable);
                Block->SetRelativeLocation(FVector(62.,0.,110.));
                Block->SetBoxExtent(FVector(61.,3.4,106.));
                Block->SetGenerateOverlapEvents(false);
                Block->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
                Block->SetCollisionResponseToAllChannels(ECR_Ignore);
                Block->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
                Block->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
                Part->SetActorEnableCollision(true);
                Block->RegisterComponent();
            }
            break;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA Mangana %d door leaves and %d hoist parts"),GroveDoors,StreetParts.Num()-GroveDoors-HillShutters);
    if(bFirstHill)UE_LOG(LogTemp,Display,TEXT("REGIA Cypress shutters %d"),HillShutters);
    if(!GroveDoors||GUsingNullRHI)return;
    // The volumes stop short of both main streets. Offset below the trunks
    // to keep close faces legible. Do not tint the global sky or skylight.
    TArray<FVector,TInlineAllocator<5>> Banks{FVector(0.,1670.,3980.),FVector(-760.,-2700.,3510.),FVector(420.,-7040.,3210.)};
    if(bFirstHill)
    {
        Banks.Emplace(95.,5390.,1740.);
        Banks.Emplace(45.,8100.,2290.);
    }
    for(const auto& Offset:Banks)
    {
        // GameMode is hidden (AInfo). A local fog actor owns a visible
        // component, so the renderer can actually register its scene proxy.
        auto* Volume=GetWorld()->SpawnActor<ALocalFogVolume>();
        if(!Volume)continue;
        auto* Fog=Volume->GetComponent();
        Fog->SetMobility(EComponentMobility::Movable);
        Fog->SetWorldLocation(RegiaGrove::Porch+FVector(Offset.X,Offset.Y,-148.));
        Fog->SetWorldScale3D(FVector(Offset.Z/ULocalFogVolumeComponent::GetBaseVolumeSize()));
        Fog->SetFogAlbedo(FLinearColor(.43f,.585f,.562f));
        Fog->SetFogPhaseG(.14f);
        Fog->SetHeightFogFalloff(1260.f);
        Fog->SetHeightFogOffset(.048f);
        Fog->SetFogStartDistance(115.f);
        GroveMist.Add(Fog);
    }
}

void ADistrictMode::StepGrove(float Delta,const FVector& Eye)
{
    using namespace RegiaGrove;
    // Close the last door just before the first stair climber is visible.
    // Reversing L midway reverses the same motion and never jumps a leaf.
    GroveCurfew=FMath::Clamp(GroveCurfew+(bNight?Delta:-Delta),0.f,8.f);
    // Keep sunset, latches and working shutters. No spectral actors or
    // their footstep sounds during an ordinary evening walk.
    const bool Haunt=bNight&&!bManganaHome&&!bHillTour;
    // A separate, optional night walk on the monastery rim. The ordinary
    // resident mode, recorded chapter and historical tours remain peaceful.
    const bool AfterLatch=bAbbeyVigil&&bNight&&GroveCurfew>=7.05f;
    VigilVeil=FMath::Clamp(VigilVeil+(AfterLatch?Delta:-Delta)*1.2f,0.f,1.f);
    if(AfterLatch)VigilDark+=Delta;
    else if(VigilVeil<=0.f)VigilDark=0.f;
    GroveVeil=FMath::Clamp(GroveVeil+(Haunt?Delta:-Delta)*1.2f,0.f,1.f);
    if(Haunt)
    {
        const bool Fast=Celestial.bActive&&!bInspect&&Celestial.Speed()>10.;
        GroveDark+=Delta*((Fast&&GroveDark>6.)?2.8f:1.f);
    }
    else if(GroveVeil<=0.f)GroveDark=0.f;
    if(!bNight)
    {
        CrewClock=FMath::Fmod(CrewClock+Delta,26.4f);
        PracticeClock=FMath::Fmod(PracticeClock+Delta,9.f);
    }
    // A sphere also reaches beneath the ground. Withdraw the street
    // haze on the staircase so it does not brighten the underground rooms.
    const float Above=Smooth(float((Eye.Z-Porch.Z+282.)/264.));
    const float Mist=Above*(.045f+.955f*Smooth(GroveCurfew/8.f));
    if(FMath::Abs(MistLevel-Mist)>.025f||(Mist!=MistLevel&&(Mist==0.f||Mist==1.f)))
    {
        for(auto& Item:GroveMist)if(auto* Fog=Item.Get())
        {
            Fog->SetRadialFogExtinction(.41f*Mist);
            Fog->SetHeightFogExtinction(1.07f*Mist);
            Fog->SetFogEmissive(FLinearColor(.027f,.087f,.105f)*Mist);
        }
        MistLevel=Mist;
    }
    GroveClosed=HillClosed=0;
    const float Lift=Pulley(CrewClock);
    for(auto& P:StreetParts)
    {
        auto* Part=P.Owner.Get();
        if(!Part)continue;
        if(P.Kind==0)
        {
            const float Shut=Smooth((GroveCurfew-5.03f-P.Lag)/.86f);
            if(Shut==1.f)++GroveClosed;
            if(Shut==1.f&&!P.bLatched)
            {
                P.bLatched=true;
                if(Delta>0.f&&Acoustics)
                    Acoustics->Work(TEXT("GroveLatch"),P.Origin.GetLocation()+FVector(0,0,111.),.68f);
            }
            if(Shut==0.f&&P.bLatched){P.bLatched=false;++GroveReopened;}
            FRotator Aim=P.Origin.Rotator();
            Aim.Yaw+=102.*(1.-Shut);
            if(!Aim.Equals(Part->GetActorRotation(),.012))
                Part->SetActorRotation(Aim,ETeleportType::TeleportPhysics);
        }
        else if(P.Kind>=5)
        {
            // Paired shutters close first. Reversal during curfew follows
            // the same arc, even when the sky clock is accelerated.
            const float Shut=Smooth((GroveCurfew-.49f-P.Lag)/1.29f);
            if(Shut==1.f)
            {
                ++HillClosed;
                P.bLatched=true;
            }
            if(Shut==0.f&&P.bLatched){P.bLatched=false;++HillReopened;}
            if(P.Kind>=7)
            {
                // An awning closes over the stock at dusk. Wind the cloth
                // onto its top spindle and keep the bottom rail rigid.
                if(P.Kind==7)
                {
                    FVector Size=P.Origin.GetScale3D();
                    Size.Z*=FMath::Max(.013f,Shut);
                    if(!Part->GetActorScale3D().Equals(Size,.0001))
                        Part->SetActorScale3D(Size);
                }
                else
                {
                    const FVector At=P.Origin.TransformPosition(FVector(0.,0.,-151.*Shut));
                    // The eased final step can be less than .01 cm. Let the
                    // weight settle against the spindle and the bottom stop.
                    if(!Part->GetActorLocation().Equals(At,.0001))
                        Part->SetActorLocation(At,false,nullptr,ETeleportType::TeleportPhysics);
                }
                continue;
            }
            FRotator Aim=P.Origin.Rotator();
            Aim.Yaw+=(P.Kind==5?149.:-149.)*(1.-Shut);
            if(!Aim.Equals(Part->GetActorRotation(),.012))
                Part->SetActorRotation(Aim,ETeleportType::TeleportPhysics);
        }
        else if(!bNight)
        {
            const double Height=(P.Kind<=2?5.36:7.31)*Lift;
            if(P.Kind%2)Part->SetActorLocation(P.Origin.GetLocation()+FVector(0.,0.,Height*100.));
            else Part->SetActorScale3D(P.Origin.GetScale3D()-FVector(0.,0.,Height));
        }
    }
    GrovePeak=FMath::Max(GrovePeak,GroveClosed);
    HillPeak=FMath::Max(HillPeak,HillClosed);
}

bool ADistrictMode::VisitHippodrome(AVisitor* V,APlayerController* PC)
{
    if(!bFirstHill)return false;
    // West track, beyond the open bay. Share the normal landing check.
    const FVector Base(-20900.,24200.,-33.);
    const FRotator Facing(1.5,83.,0.);
    if(bFlying)
    {
        FlyEye=Base+FVector(0.,0.,235.);
        FlyFacing=Facing;
        bSkipMouse=true;
    }
    else
    {
        FVector Foot;
        if(!FindLanding(V,Base,bNight,Foot,165.))return false;
        Go(V,PC,Foot+FVector(0.,0.,V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+3.),Facing);
    }
    bMap=false;
    Intro=0.f;
    ArrivalFade=.65f;
    return true;
}

bool ADistrictMode::StartGroveVisit(AVisitor* V,APlayerController* PC)
{
    if(!VisitGrove(V,PC,bGrovePier))return false;
    if(!bGrovePier)
    {
        // A direct launch at the grove has no previous walk to return to.
        GroveReturnSpot=RegiaGrove::Pier;
        GroveReturnAim=RegiaGrove::PierFacing;
    }
    if(bInspect)
    {
        const bool Midnight=FParse::Param(FCommandLine::Get(),TEXT("GroveNight"));
        const FVector At=bGrovePier?RegiaGrove::Pier:RegiaGrove::Approach;
        if(!Celestial.bActive||bNight!=Midnight||bLateNight!=Midnight||
           GroveClosed!=(Midnight?16:0)||bGroveReturn!=bGroveStart||
           FVector::Dist2D(V->Feet,At)>114.1||FMath::Abs(V->Feet.Z-At.Z)>9.)return false;
        const TCHAR* Entry=bGrovePier?TEXT("ManganaPier"):Midnight?TEXT("GroveNight"):TEXT("ManganaGrove");
        DiscoveryAudit+=FString::Printf(TEXT("groveEntry=%s\ngroveEntryShut=%d\n"),Entry,GroveClosed);
    }
    return true;
}

bool ADistrictMode::CheckGroveVisit(AVisitor* V,APlayerController* PC,const FVector& StartPoint)
{
    // The direct night shortcut has no previous visitor position. Exercise
    // its default pier return before testing the walker's own return point.
    if(bGroveStart&&(!bGroveReturn||!VisitGrove(V,PC,false,true)))return false;
    if(!bGroveStart&&!VisitGrove(V,PC,true))return false;
    if(bGroveReturn||FVector::Dist2D(V->Feet,StartPoint)>114.1)return false;
    const FVector From=V->Feet;
    const FRotator Aim=PC->GetControlRotation();
    if(!VisitGrove(V,PC)||!bGroveReturn||FVector::Dist2D(V->Feet,RegiaGrove::Approach)>114.1)return false;
    if(!VisitGrove(V,PC,false,bGroveReturn)||bGroveReturn)return false;
    return FVector::Dist2D(V->Feet,From)<.1&&FMath::Abs(V->Feet.Z-From.Z)<1.
        &&PC->GetControlRotation().Equals(Aim,.05);
}

bool ADistrictMode::VisitGrove(AVisitor* V,APlayerController* PC,bool Pier,bool Return)
{
    const FVector Base=Return?GroveReturnSpot:Pier?RegiaGrove::Pier:
        bManganaHome?RegiaGrove::VaultApproach:RegiaGrove::Approach;
    const FRotator Aim=Return?GroveReturnAim:Pier?RegiaGrove::PierFacing:
        FRotator(-1.,bManganaHome?RegiaGrove::VaultLook:88.,0.);
    FVector Foot;
    if(!FindLanding(V,Base,bNight,Foot,Return?186.:114.))return false;
    if(!Return&&!Pier)
    {
        GroveReturnSpot=V->Feet;
        GroveReturnAim=PC->GetControlRotation();
    }
    Go(V,PC,Foot+FVector(0.,0.,V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+3.),Aim);
    bGroveReturn=!Return&&!Pier;
    Intro=0.f;
    ArrivalFade=.46f;
    UE_LOG(LogTemp,Display,TEXT("REGIA Mangana visit %s %s"),Return?TEXT("back"):Pier?TEXT("quay"):TEXT("grove"),*Foot.ToString());
    return true;
}

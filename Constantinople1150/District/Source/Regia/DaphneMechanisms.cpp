#include "DaphneMechanisms.h"
#include "Acoustics.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "DistrictMode.h"
#include "HingedDoors.h"
#include "Engine/World.h"
#include "CollisionQueryParams.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace RegiaDaphne
{
    static FVector Feet(const AVisitor& V)
    {
        return V.GetActorLocation()-FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    }
}

void FDaphneMechanisms::FSlider::Bind(AActor& Part)
{
    Actor=&Part;
    Home=Part.GetActorLocation();
}

void FDaphneMechanisms::FSlider::Set(double NewHeight)
{
    if(NewHeight==Travel)return;
    if(auto* Part=Actor.Get())
    {
        if(Part->SetActorLocation(Home+FVector(0.,0.,NewHeight),false,nullptr,ETeleportType::TeleportPhysics))
            Travel=NewHeight;
    }
}

void FDaphneMechanisms::FSlider::Block(double HalfWidth,double Height)
{
    AActor* Part=Actor.Get();
    if(!Part)return;
    auto* Body=NewObject<UBoxComponent>(Part);
    Body->SetupAttachment(Part->GetRootComponent());
    Body->SetMobility(EComponentMobility::Movable);
    Body->SetRelativeLocation(FVector(0.,0.,Height*.5));
    Body->SetBoxExtent(FVector(9.,HalfWidth,Height*.5));
    Body->SetGenerateOverlapEvents(false);
    Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Body->SetCollisionResponseToAllChannels(ECR_Ignore);
    for(auto Channel:{ECC_Pawn,ECC_Camera,ECC_Visibility})Body->SetCollisionResponseToChannel(Channel,ECR_Block);
    Part->SetActorEnableCollision(true);
    Body->RegisterComponent();
}

void FDaphneMechanisms::Collect(AActor& Part)
{
    if(Part.ActorHasTag(TEXT("DaphneSeal")))Seal.Bind(Part);
    else if(Part.ActorHasTag(TEXT("DaphneGrille")))Gallery.Bind(Part);
    else if(Part.ActorHasTag(TEXT("ApolloGrille")))West.Bind(Part);
    else if(Part.ActorHasTag(TEXT("ApolloLyre")))Lyre=&Part;
    else if(Part.ActorHasTag(TEXT("ApolloLow")))Bowls[0]=&Part;
    else if(Part.ActorHasTag(TEXT("ApolloMid")))Bowls[1]=&Part;
    else if(Part.ActorHasTag(TEXT("ApolloHigh")))Bowls[2]=&Part;
    else if(Part.ActorHasTag(TEXT("HekateOne")))Fires[0]=&Part;
    else if(Part.ActorHasTag(TEXT("HekateTwo")))Fires[1]=&Part;
    else if(Part.ActorHasTag(TEXT("HekateThree")))Fires[2]=&Part;
}

void FDaphneMechanisms::Init()
{
    bGallery=Seal.Actor.IsValid()&&Gallery.Actor.IsValid();
    bSanctuary=West.Actor.IsValid()&&Lyre.IsValid();
    for(int32 I=0;I<3;++I)
    {
        bSanctuary=bSanctuary&&Bowls[I].IsValid()&&Fires[I].IsValid();
        if(auto* Fire=Fires[I].Get())
        {
            Fire->SetActorHiddenInGame(true);
            auto* Glow=NewObject<UPointLightComponent>(Fire,NAME_None,RF_Transient);
            Glow->SetupAttachment(Fire->GetRootComponent());
            Glow->SetMobility(EComponentMobility::Movable);
            Glow->SetRelativeLocation(FVector(0.,0.,22.));
            Glow->SetIntensityUnits(ELightUnits::Candelas);
            Glow->SetIntensity(19.f);
            Glow->SetAttenuationRadius(371.f);
            Glow->SetSourceRadius(13.f);
            Glow->SetLightColor(FLinearColor(1.f,.417f,.124f),false);
            Glow->SetCastShadows(false);
            Glow->SetIndirectLightingIntensity(0.f);
            Glow->SetVolumetricScatteringIntensity(.08f);
            Glow->SetVisibility(false);
            Glow->RegisterComponent();
            Glows[I]=Glow;
        }
    }
    // An older or incomplete map must never acquire an invisible barrier.
    if(bGallery)Gallery.Block(108.,287.);
    else Gallery.Set(301.);
    if(bSanctuary)West.Block(148.,301.);
    else West.Set(316.);
}

void FDaphneMechanisms::Tick(ADistrictMode& Mode,const AVisitor& V,float Dt)
{
    if(Dt<=0.f||(!bGallery&&!bSanctuary))return;
    if(bGallery&&!Sequence.bSeal&&!Mode.bFlying&&V.GetCharacterMovement()->IsMovingOnGround())
    {
        const FVector D=(RegiaDaphne::Feet(V)-Seal.Home)*.01;
        if(Sequence.PressSeal(D.X,D.Y,D.Z)&&Mode.Acoustics)
            Mode.Acoustics->Work(TEXT("GroveLatch"),Seal.Home,.8f);
    }
    const bool Answer=Sequence.Tick(Dt);
    if(bGallery&&Sequence.bSeal)
    {
        Seal.Set(-3.*Sequence.Plate());
        Gallery.Set(301.*Sequence.Gallery());
    }
    if(!bSanctuary)return;
    if(Answer&&Mode.Acoustics&&Lyre.IsValid())
        Mode.Acoustics->Temple(TEXT("ApolloChord"),Lyre->GetActorLocation()+FVector(0.,0.,190.),.70f);
    if(Sequence.bAnswer)West.Set(316.*Sequence.West());
}

int32 FDaphneMechanisms::Focus(const AVisitor& V)const
{
    if(!bSanctuary||Sequence.Notes>=3||!V.GetCharacterMovement()->IsMovingOnGround())return INDEX_NONE;
    const FVector Feet=RegiaDaphne::Feet(V);
    const FVector Facing=V.GetControlRotation().Vector().GetSafeNormal2D();
    double Best=201.*201.;
    int32 Result=INDEX_NONE;
    for(int32 I=0;I<3;++I)
    {
        if(!Bowls[I].IsValid())continue;
        const FVector To=Bowls[I]->GetActorLocation()-Feet;
        if(FMath::Abs(To.Z)>40.||To.SizeSquared2D()>=Best||To.GetSafeNormal2D().Dot(Facing)<.41)continue;
        Best=To.SizeSquared2D();
        Result=I;
    }
    return Result;
}

bool FDaphneMechanisms::Strike(ADistrictMode& Mode,const AVisitor& V)
{
    const int32 I=Focus(V);
    if(I==INDEX_NONE||!Sequence.Strike(I))return false;
    static const FName Cues[]={TEXT("ApolloLow"),TEXT("ApolloMid"),TEXT("ApolloHigh")};
    if(Mode.Acoustics)
        Mode.Acoustics->Temple(Cues[I],Bowls[I]->GetActorLocation()+FVector(0.,0.,97.),.58f);
    for(int32 J=0;J<3;++J)
    {
        if(auto* Fire=Fires[J].Get())Fire->SetActorHiddenInGame(J>=Sequence.Notes);
        if(auto* Glow=Glows[J].Get())Glow->SetVisibility(J<Sequence.Notes);
    }
    return true;
}

FString FDaphneMechanisms::Hint(const ADistrictMode& Mode,const AVisitor& V)const
{
    switch(Focus(V))
    {
        case 0:return Mode.bPortuguese?TEXT("Tocar a taça grave"):TEXT("Strike the low bowl");
        case 1:return Mode.bPortuguese?TEXT("Tocar a taça média"):TEXT("Strike the middle bowl");
        case 2:return Mode.bPortuguese?TEXT("Tocar a taça aguda"):TEXT("Strike the high bowl");
        default:return {};
    }
}

bool FDaphneMechanisms::Review(ADistrictMode& Mode,const AVisitor& V,const FString& Label)
{
    if(!Mode.bInspect||!bGallery||!bSanctuary||!Mode.GetWorld())return false;
    // Check the pawn channel at the actual doorway. Accepting a changed
    // timer alone could miss an unmoved actor or a stale blocking shape.
    const auto Passage=[&](const FSlider& Gate,double Height)
    {
        const auto* Part=Gate.Actor.Get();
        const FVector C=Gate.Home+FVector(0.,0.,97.);
        const FVector Reach(51.,0.,0.);
        if(!Part||!Part->GetActorLocation().Equals(Gate.Home+FVector(0.,0.,Height),.25))return false;
        FHitResult Hit;
        FCollisionQueryParams Query;
        Query.AddIgnoredActor(&V);
        const bool Blocked=Mode.GetWorld()->LineTraceSingleByChannel(Hit,C-Reach,C+Reach,ECC_Pawn,Query);
        return Height==0.?Blocked&&Hit.GetActor()==Part:!Blocked;
    };
    const auto Lit=[&](int32 Count)
    {
        for(int32 I=0;I<3;++I)
            if(!Fires[I].IsValid()||Fires[I]->IsHidden()!=(I>=Count)||
               !Glows[I].IsValid()||Glows[I]->IsVisible()!=(I<Count))return false;
        return true;
    };
    if(Label==TEXT("GatesClosed"))
    {
        // The package must contain all four cues even when the mixer is muted.
        if(!Mode.Acoustics||!Mode.Acoustics->HasTempleCues())
        {
            UE_LOG(LogTemp,Error,TEXT("REGIA missing Apollo bowl or kithara sound"));
            return false;
        }
        return !Sequence.bSeal&&!Sequence.Notes&&Lit(0)&&Passage(Gallery,0.)&&Passage(West,0.);
    }
    if(Label==TEXT("SealRaised"))
        return Sequence.bSeal&&Sequence.Plate()==1.&&FMath::Abs(Seal.Travel+3.)<.05&&
               Passage(Gallery,301.)&&Passage(West,0.);
    if(Label==TEXT("GateRaised")||Label==TEXT("WestLanding"))
        return Sequence.bAnswer&&Sequence.Notes==3&&Lit(3)&&Passage(West,316.);
    if(Label.StartsWith(TEXT("Strike")))
    {
        const int32 Note=Label==TEXT("StrikeLow")?0:Label==TEXT("StrikeMid")?1:Label==TEXT("StrikeHigh")?2:INDEX_NONE;
        // Use the normal interaction path. This also catches a competing door
        // taking focus, or a movement state that prevents the player from acting.
        if(Note==INDEX_NONE||Sequence.Notes!=Note||Focus(V)!=Note||!Mode.Hinges||
           Hint(Mode,V).IsEmpty()||Mode.Hinges->GetHint(Mode,V)!=Hint(Mode,V)||
           !Mode.Hinges->Action(Mode,V)||Sequence.Notes!=Note+1||!Lit(Note+1)||
           !Passage(West,0.))return false;
    }
    return true;
}

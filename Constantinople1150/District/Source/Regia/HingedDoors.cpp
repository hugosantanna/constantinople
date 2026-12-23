#include "HingedDoors.h"
#include "Acoustics.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "DistrictMode.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Passers.h"
#include "RegiaProps.h"

namespace RegiaHinge
{
    struct FMount
    {
        FName Tag;
        double Span,Depth,Height,Sill,Arc;
        float Seconds;
        bool bDomestic;
    };

    static FVector Feet(const AVisitor& V)
    {
        return V.GetActorLocation()-FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    }

    static bool Paused(const ADistrictMode& M,bool bReview=false)
    {
        return (M.bInspect&&!bReview)||M.bFilm||M.bFreeze||M.bPhotograph||M.Yard||M.Conversation||M.bMap||
               M.bHelp||M.bOptions||M.Study.bOpen||M.GalataIndex>=0||M.Reading>=0||M.BelowHill();
    }
}

void FRegiaDoors::Init(ADistrictMode& Mode)
{
    if(!Mode.IsFirstHill()||!Doors.IsEmpty())return;
    // Pin at the local origin, +X towards the latch. The depth is the
    // half-thickness including the projecting hardware. Paired doors are
    // exhibited open in the scene, domestic leaves are supplied closed.
    static const RegiaHinge::FMount Mounts[]={
        {TEXT("AbbeyLatch"),124.,10.7,223.,3.,110.,.92f,true},
        {TEXT("CellLatch"),124.,10.7,223.,3.,110.,1.06f,true},
        {TEXT("StreetLatch"),124.,10.7,223.,3.,110.,.97f,true},
        {TEXT("TackLatch"),136.3,17.2,256.8,1.2,-100.,1.02f,true},
        {TEXT("GeorgeNorth"),171.,20.1,314.,0.,-90.,1.58f,false},
        {TEXT("GeorgeSouth"),171.,20.1,314.,0.,90.,1.58f,false},
        {TEXT("BakeLeft"),93.7,11.1,237.1,0.,101.,.93f,false},
        {TEXT("BakeRight"),93.7,11.1,237.1,0.,-101.,.93f,false}
    };
    int32 Count=0;
    for(TActorIterator<AActor> It(Mode.GetWorld());It;++It)
    {
        AActor* Part=*It;
        if(Part->Tags.IsEmpty())continue;
        Daphne.Collect(*Part);
        for(const auto& Mount:Mounts)
        {
            if(!Part->ActorHasTag(Mount.Tag))continue;
            const FVector Pin=Part->GetActorLocation();
            const double Closed=Part->GetActorRotation().Yaw-(Mount.bDomestic?0.:Mount.Arc);
            const FVector Along=FRotator(0.,Closed,0.).Vector();
            const FVector Centre=Pin+Along*Mount.Span*(Mount.bDomestic?.5:1.);
            // Pair by the closed seam in world space, independent of actor
            // iteration order and the number of buildings using these tags.
            FDoor* Door=Mount.bDomestic?nullptr:Doors.FindByPredicate([&](const FDoor& D)
            {
                return !D.bDomestic&&D.Count==1&&D.Span==Mount.Span&&D.Along.Dot(Along)<-.999&&
                       D.Leaves[0].Arc==-Mount.Arc&&D.Centre.Equals(Centre,.25);
            });
            if(!Door)
            {
                Door=&Doors.AddDefaulted_GetRef();
                Door->Centre=Centre;
                Door->Along=Along;
                Door->Span=Mount.Span;
                Door->Depth=Mount.Depth;
                Door->Height=Mount.Height;
                Door->Sill=Mount.Sill;
                Door->Duration=Mount.Seconds;
                Door->bDomestic=Mount.bDomestic;
                Door->Stagger=.25f+.12f*float(FMath::Abs(FMath::RoundToInt(Pin.X+3.*Pin.Y))%17);
            }
            auto& Leaf=Door->Leaves[Door->Count++];
            Leaf.Part=Part;
            Leaf.Pin=Pin;
            Leaf.Closed=Closed;
            Leaf.Arc=Mount.Arc;
            ++Count;
            auto* Body=NewObject<UBoxComponent>(Part);
            Body->SetupAttachment(Part->GetRootComponent());
            Body->SetMobility(EComponentMobility::Movable);
            Body->SetRelativeLocation(FVector(Mount.Span*.5,0.,Mount.Sill+Mount.Height*.5));
            Body->SetBoxExtent(FVector(Mount.Span*.5,Mount.Depth,Mount.Height*.5));
            Body->SetGenerateOverlapEvents(false);
            Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            Body->SetCollisionResponseToAllChannels(ECR_Ignore);
            for(auto Channel:{ECC_Pawn,ECC_Camera,ECC_Visibility})Body->SetCollisionResponseToChannel(Channel,ECR_Block);
            Part->SetActorEnableCollision(true);
            Body->RegisterComponent();
            break;
        }
    }
    for(auto& Door:Doors)Door.Pose(1.f);
    const int32 Orphans=Doors.RemoveAll([](const FDoor& D){return !D.bDomestic&&D.Count!=2;});
    if(Orphans)UE_LOG(LogTemp,Warning,TEXT("REGIA %d unpaired door leaves held open"),Orphans);
    UE_LOG(LogTemp,Display,TEXT("REGIA First Hill %d interactive doors, %d leaves"),Doors.Num(),Count-Orphans);
    Daphne.Init();
    PrepareCheck(Mode);
}

void FRegiaDoors::FDoor::Pose(float Travel)
{
    Motion.Travel=Travel;
    for(int32 I=0;I<Count;++I)
        if(auto* Part=Leaves[I].Part.Get())
            Part->SetActorRotation(FRotator(0.,Leaves[I].Yaw(Travel),0.),ETeleportType::TeleportPhysics);
}

bool FRegiaDoors::FDoor::InPassage(const FVector& Feet)const
{
    const FVector D=Feet-Centre;
    const double Out=D.Dot(FVector(-Along.Y,Along.X,0.));
    return RegiaHinge::InPassage(D.Dot(Along),Out,D.Z,Span,Height);
}

bool FRegiaDoors::FDoor::Clear(const ADistrictMode& Mode,const AVisitor& V,float Next)const
{
    const auto* Crowd=Mode.Pedestrians.Get();
    const auto* Capsule=V.GetCapsuleComponent();
    const double Radius=Capsule->GetScaledCapsuleRadius()+Depth+2.;
    const FVector Feet=RegiaHinge::Feet(V);
    for(int32 I=0;I<Count;++I)
    {
        const FLeaf& Leaf=Leaves[I];
        const double Start=Leaf.Yaw(Motion.Travel),End=Leaf.Yaw(Next);
        const FVector Rel=Feet-Leaf.Pin;
        if(Rel.Z<Sill+Height&&Rel.Z+2.*Capsule->GetScaledCapsuleHalfHeight()>Sill)
        {
            const FVector A=Rel.RotateAngleAxis(-Start,FVector::UpVector);
            const FVector B=Rel.RotateAngleAxis(-End,FVector::UpVector);
            if(RegiaHinge::Swept(A.X,A.Y,B.X,B.Y,End-Start,Span,Radius))return false;
        }
        // Residents are animated meshes, outside the pawn collision system.
        // Sample the centre of each short swept section against their 74 cm
        // landing buffer. If either side is occupied the pair waits together.
        if(Crowd)
        {
            const FVector Axis=FRotator(0.,(Start+End)*.5,0.).Vector();
            const int32 Steps=FMath::CeilToInt(Span/48.);
            for(int32 J=0;J<Steps;++J)
                if(!Crowd->LandingClear(Leaf.Pin+Axis*((J+.5)*Span/Steps),Mode.bNight))return false;
        }
    }
    return true;
}

bool FRegiaDoors::ReviewDaphne(ADistrictMode& Mode,const AVisitor& V,const FString& Label)
{
    if(!Mode.bInspect)return false;
    if(Label==TEXT("GatesClosed"))bMechanismWalk=true;
    return bMechanismWalk&&Daphne.Review(Mode,V,Label);
}

void FRegiaDoors::Tick(ADistrictMode& Mode,AVisitor& V,float Dt)
{
    if(Check)CheckDoors(Mode,V,Dt);
    // Rehearse the real pressure seal and the timed response while
    // keeping the unrelated door rehearsal and house shutters untouched.
    if(Mode.bInspect&&bMechanismWalk)
    {
        if(!RegiaHinge::Paused(Mode,true))Daphne.Tick(Mode,V,Dt);
        return;
    }
    if(Dt<=0.f||RegiaHinge::Paused(Mode))return;
    const FVector Feet=RegiaHinge::Feet(V);
    Daphne.Tick(Mode,V,Dt);
    const float Step=FMath::Min(Dt,.06f);
    for(auto& Door:Doors)
    {
        auto& Motion=Door.Motion;
        if(Door.bDomestic)Motion.Curfew(Mode.bNight,Door.InPassage(Feet),Door.Stagger,Step);
        const float Next=Motion.Next(Step/Door.Duration);
        Motion.bWaiting=Next!=Motion.Travel&&!Door.Clear(Mode,V,Next);
        if(Motion.bWaiting||Next==Motion.Travel)continue;
        const bool Latch=Next==0.f||Motion.Travel==0.f;
        Door.Pose(Next);
        if(Latch&&Mode.Acoustics)Mode.Acoustics->Work(TEXT("GroveLatch"),Door.Centre+FVector(0.,0.,111.),.61f);
    }
}

bool FRegiaDoors::CanInteract(const ADistrictMode& Mode,const AVisitor& V)const
{
    return !Mode.bFlying&&Mode.ArrivalFade<=0.f&&!Mode.Trade.Active()&&!RegiaHinge::Paused(Mode,bMechanismWalk)&&
           !(Mode.Market.IsValid()&&Mode.Market->Holding())&&V.GetCharacterMovement()->IsMovingOnGround();
}

int32 FRegiaDoors::Focus(const ADistrictMode& Mode,const AVisitor& V)const
{
    const FVector Feet=RegiaHinge::Feet(V);
    const FVector Facing=V.GetControlRotation().Vector().GetSafeNormal2D();
    int32 Pick=INDEX_NONE;
    double Best=245.*245.;
    for(int32 I=0;I<Doors.Num();++I)
    {
        const auto& Door=Doors[I];
        if(Door.Motion.bBarred&&Door.Motion.Travel>0.f&&!Door.Motion.bWaiting)continue;
        const FVector To=Door.Centre-Feet;
        const double D=To.SizeSquared2D();
        if(D>=Best||FMath::Abs(To.Z)>68.||FMath::Abs(To.Dot(Door.Along))>Door.Span*Door.Count*.5+12.)continue;
        if(D>65.*65.&&To.GetSafeNormal2D().Dot(Facing)<.36)continue;
        Best=D;
        Pick=I;
    }
    return Pick;
}

bool FRegiaDoors::Action(ADistrictMode& Mode,const AVisitor& V)
{
    if(!CanInteract(Mode,V))return false;
    if(Daphne.Strike(Mode,V))return true;
    const int32 Index=Focus(Mode,V);
    if(Index==INDEX_NONE)return false;
    if(Check)RecordAction(Index);
    Doors[Index].Motion.Press();
    return true;
}

FString FRegiaDoors::GetHint(const ADistrictMode& Mode,const AVisitor& V)const
{
    if(!CanInteract(Mode,V))return {};
    const int32 Index=Focus(Mode,V);
    if(Index==INDEX_NONE)return Daphne.Hint(Mode,V);
    const auto& Motion=Doors[Index].Motion;
    if(Motion.bWaiting)return Mode.bPortuguese?TEXT("Deixe a passagem livre"):TEXT("Stand clear of the door");
    if(Motion.bBarred)return Mode.bPortuguese?TEXT("Trancada até o amanhecer"):TEXT("Barred until dawn");
    if(Motion.bOpen)return Mode.bPortuguese?TEXT("Fechar a porta"):TEXT("Close door");
    return Mode.bPortuguese?TEXT("Abrir a porta"):TEXT("Open door");
}

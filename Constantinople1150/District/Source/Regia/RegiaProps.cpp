#include "RegiaProps.h"
#include "DistrictMode.h"
#include "Acoustics.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/PhysicsHandleComponent.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "InputCoreTypes.h"

ARegiaProps::ARegiaProps()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Market")));
    Spray=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Spindrift"));
    Spray->SetupAttachment(RootComponent);
    Spray->SetMobility(EComponentMobility::Movable);
    Spray->SetCanEverAffectNavigation(false);
    Spray->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Spray->SetGenerateOverlapEvents(false);
    Spray->SetCastShadow(false);
    Spray->bAffectDistanceFieldLighting=false;
    Hand=CreateDefaultSubobject<UPhysicsHandleComponent>(TEXT("Grip"));
    Hand->SetInterpolationSpeed(18.f);
    Hand->SetLinearStiffness(2650.f);
    Hand->SetLinearDamping(102.f);
    Hand->SetAngularStiffness(1850.f);
    Hand->SetAngularDamping(86.f);
}

#if WITH_EDITOR
static FVector WarePoint(const TArray<TSharedPtr<FJsonValue>>& Values)
{
    check(Values.Num()==3);
    return FVector(Values[0]->AsNumber(),Values[1]->AsNumber(),Values[2]->AsNumber())*100.;
}
#endif

bool ARegiaProps::Stock(const TArray<UStaticMesh*>& Models,const FString& Manifest)
{
#if WITH_EDITOR
    TSharedPtr<FJsonObject> Book;
    if(!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Manifest),Book)||!Book.IsValid()||
        Book->GetIntegerField(TEXT("version"))!=1)return false;
    auto Dictionary=Book->GetObjectField(TEXT("types"));
    if(!Dictionary.IsValid())return false;
    TMap<FString,UStaticMesh*> Assets;
    for(auto* Mesh:Models)
    {
        if(!Mesh||!Mesh->GetBodySetup()||Mesh->GetBodySetup()->AggGeom.ConvexElems.IsEmpty())return false;
        Assets.Add(Mesh->GetName(),Mesh);
    }
    if(Assets.Num()!=Models.Num())return false;
    Modify();
    Types.Reset();
    Places.Reset();
    TMap<FString,int32> Lookup;
    TSet<FName> Seen;
    for(const auto& Pair:Dictionary->Values)
    {
        const auto& Entry=Pair.Value->AsObject();
        const FString Name=Entry->GetStringField(TEXT("mesh"));
        UStaticMesh* Model=nullptr;
        if(!Assets.RemoveAndCopyValue(Name,Model))return false;
        Lookup.Add(FString(*Pair.Key),Types.Num());
        FWareType& KindSpec=Types.AddDefaulted_GetRef();
        KindSpec.Key=FName(*Pair.Key);
        KindSpec.Mesh=Model;
        KindSpec.Mass=Entry->GetNumberField(TEXT("kg"));
        KindSpec.Centre=WarePoint(Entry->GetArrayField(TEXT("com")));
        KindSpec.Surface=FName(*Entry->GetStringField(TEXT("sound")));
        KindSpec.Lift=Entry->GetBoolField(TEXT("carry"));
        KindSpec.BreakSpeed=Entry->GetNumberField(TEXT("fracture"))*100.f;
        const TArray<TSharedPtr<FJsonValue>>* Parts=nullptr;
        if(Entry->TryGetArrayField(TEXT("pieces"),Parts))
        {
            double Total=0.;
            if(Parts->Num()>12||(Parts->Num()>0)!=(KindSpec.BreakSpeed>0.f))return false;
            for(const auto& Part:*Parts)
            {
                const auto& Details=Part->AsObject();
                UStaticMesh* Shard=nullptr;
                if(!Assets.RemoveAndCopyValue(Details->GetStringField(TEXT("mesh")),Shard))return false;
                FPotteryPiece& P=KindSpec.Pieces.AddDefaulted_GetRef();
                P.Mesh=Shard;
                P.Pivot=WarePoint(Details->GetArrayField(TEXT("at")));
                P.Fraction=Details->GetNumberField(TEXT("fraction"));
                if(P.Fraction<=0.f)return false;
                Total+=P.Fraction;
            }
            if(Parts->Num()&&FMath::Abs(Total-1.)>.0001)return false;
        }
        const auto& Bounds=Entry->GetArrayField(TEXT("bounds"));
        KindSpec.HalfSize=.5*(WarePoint(Bounds[1]->AsArray())-WarePoint(Bounds[0]->AsArray()));
        if(KindSpec.Mass<=0||KindSpec.HalfSize.GetMin()<=0.||(KindSpec.Lift&&KindSpec.Mass>15.f))return false;
    }
    for(const auto& Item:Book->GetArrayField(TEXT("places")))
    {
        const auto& Entry=Item->AsObject();
        const int32* Id=Lookup.Find(Entry->GetStringField(TEXT("kind")));
        const FName Label(*Entry->GetStringField(TEXT("id")));
        if(!Id||Label.IsNone()||Seen.Contains(Label))return false;
        Seen.Add(Label);
        FWarePlace& N=Places.AddDefaulted_GetRef();
        N.Id=Label;
        N.TypeIndex=*Id;
        N.Home=FTransform(FRotator(0.,Entry->GetNumberField(TEXT("yaw")),0.),WarePoint(Entry->GetArrayField(TEXT("at"))));
    }
    return !Places.IsEmpty()&&Assets.IsEmpty();
#else
    return false;
#endif
}

bool ARegiaProps::EquipShore(UStaticMesh* Drop,const TArray<FVector>& Breakers)
{
#if WITH_EDITOR
    if(!Drop||Breakers.IsEmpty()||Breakers.Num()>4096)return false;
    for(const FVector& P:Breakers)if(P.ContainsNaN()||P.Z<=0.||P.Z>6.)return false;
    Modify();
    Spray->Modify();
    Spray->SetStaticMesh(Drop);
    ShoreBreakers=Breakers;
    return true;
#else
    return false;
#endif
}

void ARegiaProps::BeginPlay()
{
    Super::BeginPlay();
    Harbour.Discover(GetWorld(),Spray,ShoreBreakers);
    Props.Reserve(Places.Num());
    State.SetNum(Places.Num());
    for(int32 Id=0;Id<Places.Num();++Id)
    {
        const auto& Spec=Kind(Id);
        auto* Body=NewObject<UStaticMeshComponent>(this,NAME_None,RF_Transient);
        Props.Add(Body);
        Index.Add(Body,Id);
        Body->SetMobility(EComponentMobility::Movable);
        Body->SetCanEverAffectNavigation(false);
        Body->SetGenerateOverlapEvents(false);
        Body->CanCharacterStepUpOn=ECB_No;
        Body->SetStaticMesh(Spec.Mesh);
        Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Body->SetCollisionObjectType(ECC_PhysicsBody);
        Body->SetCollisionResponseToAllChannels(ECR_Block);
        Body->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
        Body->SetWorldTransform(Places[Id].Home);
        Body->SetCullDistance(5900.f);
        Body->RegisterComponent();
        Body->OnComponentHit.AddDynamic(this,&ARegiaProps::Hit);
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA market %d definitions / %d instances"),Types.Num(),Props.Num());
}

void ARegiaProps::SetActive(int32 Id,bool bActive)
{
    auto& S=State[Id];
    auto* Body=Props[Id].Get();
    const auto& Def=Kind(Id);
    if(!bActive)
    {
        Body->SetSimulatePhysics(false);
        Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Body->SetWorldTransform(Places[Id].Home,false,nullptr,ETeleportType::TeleportPhysics);
        Body->SetVisibility(true);
        if(S.Broken)
            for(int32 Slot=0;Slot<Chips.Num();++Slot)
                if(Chips[Slot].Source==Id)ClearFragment(Slot);
        S=FWareState();
        ++Restored;
        return;
    }
    S.Active=true;
    S.ArmedAt=Now+.24;
    Body->SetVisibility(true);
    Body->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Body->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
    Body->SetMassOverrideInKg(NAME_None,Def.Mass);
    Body->SetNotifyRigidBodyCollision(true);
    Body->SetUseCCD(Def.HalfSize.GetMin()<12. || Def.Lift);
    Body->SetLinearDamping(.085f);
    Body->SetAngularDamping(Def.Surface==TEXT("cloth")?2.2f:.65f);
    Body->SetSimulatePhysics(true);
    Body->SetCenterOfMass(FVector::ZeroVector);
    const FVector Measured=Body->GetComponentTransform().InverseTransformPosition(Body->GetCenterOfMass());
    Body->SetCenterOfMass(Def.Centre-Measured);
    Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
    Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
    Body->PutRigidBodyToSleep();
}

void ARegiaProps::WakeArea(const FVector& Location)
{
    // Hysteresis keeps stacks intact near a boundary. A carried item may
    // travel far beyond its shop. Wait until both it and its home are far.
    for(int32 I=0;I<Props.Num();++I)
    {
        if(I==Held)continue;
        const double HomeD=FVector::DistSquared(Location,Places[I].Home.GetLocation());
        if(!State[I].Active)
        {
            if(HomeD<FMath::Square(1950.))SetActive(I,true);
            continue;
        }
        const FVector Here=Props[I]->GetComponentLocation();
        const double D=FVector::DistSquared(Location,Here);
        if((D>FMath::Square(4100.)&&HomeD>FMath::Square(4100.))||
             (Here.Z<Places[I].Home.GetLocation().Z-2300.&&Here.Z<Location.Z-920.&&
              !Harbour.NearWater(Here)))SetActive(I,false);
    }
}

const FWareType* ARegiaProps::Subject() const
{
    const int32 Id=Holding()?Held:Focus;
    return Id==INDEX_NONE?nullptr:&Kind(Id);
}

void ARegiaProps::Aim(AVisitor* Visitor,APlayerController* PC)
{
    Focus=INDEX_NONE;
    const FVector Eye=Visitor->GetActorLocation()+FVector(0.,0.,80.);
    // Use the actual optical centre in either camera mode. A second trace
    // from the eyes rules out reaching around a corner with the chase camera.
    FVector Start=Eye;
    FRotator Look=PC->GetControlRotation();
    if(PC->PlayerCameraManager)
    {
        const FVector Lens=PC->PlayerCameraManager->GetCameraLocation();
        if(FVector::DistSquared(Eye,Lens)<FMath::Square(430.))
        {
            Start=Lens;
            Look=PC->PlayerCameraManager->GetCameraRotation();
        }
    }
    FCollisionQueryParams Ray(SCENE_QUERY_STAT(CatchWare),false,Visitor);
    FHitResult Touch;
    const FVector End=Start+Look.Vector()*(FVector::Dist(Eye,Start)+278.);
    for(float R:{0.f,4.5f})
    {
        const bool Found=R==0.f?
            GetWorld()->LineTraceSingleByChannel(Touch,Start,End,ECC_Visibility,Ray):
            GetWorld()->SweepSingleByChannel(Touch,Start,End,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(R),Ray);
        if(!Found)continue;
        const auto* Id=Index.Find(Touch.GetComponent());
        if(!Id||!State[*Id].Active||State[*Id].Broken)continue;
        const FVector Delta=Touch.ImpactPoint-Eye;
        if(Delta.SizeSquared2D()>FMath::Square(190.)||Delta.SizeSquared()>FMath::Square(254.))continue;
        FHitResult Block;
        if(GetWorld()->LineTraceSingleByChannel(Block,Eye,Touch.ImpactPoint+Delta.GetSafeNormal()*2.,
            ECC_Visibility,Ray)&&Block.GetComponent()!=Touch.GetComponent())continue;
        Focus=*Id;
        return;
    }
}

bool ARegiaProps::Carried(FVector& Center,FVector& HalfSize,FRotator& Rotation) const
{
    if(!Props.IsValidIndex(Held)||!Props[Held])return false;
    const auto* Body=Props[Held].Get();
    const auto& Spec=Kind(Held);
    Center=Body->GetCenterOfMass();
    // Keep the hands on the vessel and off the projecting handle.
    // An oblong melon has a stem and an off-centre mass.
    if(Spec.Key==TEXT("Jug")||Spec.Key==TEXT("Melon"))
        Center=Body->GetComponentTransform().TransformPosition(FVector(0.,0.,Spec.Centre.Z));
    Rotation=Body->GetComponentRotation();
    HalfSize=Spec.HalfSize;
    if(Spec.Key==TEXT("Jug"))HalfSize.X=HalfSize.Y;
    if(Spec.Key==TEXT("Melon"))HalfSize.X=13.65;
    return !Center.ContainsNaN();
}

bool ARegiaProps::Use(AVisitor* Visitor,const FRotator& View)
{
    if(!HasFocus()||Holding())return false;
    auto* Body=Props[Focus].Get();
    auto& S=State[Focus];
    const auto& Def=Kind(Focus);
    Body->WakeRigidBody();
    if(!Def.Lift)
    {
        const FVector Away=(Body->GetCenterOfMass()-Visitor->GetActorLocation()).GetSafeNormal2D();
        Body->AddImpulse(Away*FMath::Min(Def.Mass*151.f,3450.f));
        ++Pushes;
        return true;
    }
    StartHold=Body->GetCenterOfMass();
    Grip=Body->GetComponentRotation();
    HandYaw=View.Yaw;
    Strain=0.f;
    // Aim just inside the radius of two bent arms. Leave room between
    // the tunic and the near edge of larger baskets.
    Reach=FMath::Clamp(44.+Def.HalfSize.GetMin()*.32,44.,51.);
    Body->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
    Hand->GrabComponentAtLocationWithRotation(Body,NAME_None,StartHold,Grip);
    if(Hand->GetGrabbedComponent()!=Body)
    {
        Body->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        return false;
    }
    Held=Focus;
    Focus=INDEX_NONE;
    S.Separated=false;
    ++Grabs;
    return true;
}

void ARegiaProps::Follow(AVisitor* Visitor,const FRotator& View,float Dt)
{
    auto* Body=Props[Held].Get();
    const auto& Def=Kind(Held);
    FRotator YawOnly(0.,View.Yaw,0.);
    const FVector Ahead=YawOnly.Vector();
    const FVector Eye=Visitor->GetActorLocation()+FVector(0.,0.,80.);
    const double Pitch=FMath::DegreesToRadians(FMath::Clamp(FRotator::NormalizeAxis(View.Pitch),-58.,65.));
    const double Out=Reach+2.*FMath::Sin(Pitch);
    const double Lift=FMath::Clamp(33.*FMath::Sin(Pitch),-21.,17.);
    FVector Target=Eye+Ahead*Out+FVector(0.,0.,Lift-32.);
    const FVector Delta=Target-Eye;
    const double Radius=FMath::Clamp(Def.HalfSize.GetMin()*.82,3.,21.);
    FHitResult Barrier;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(CarryWare),false,Visitor);
    Params.AddIgnoredComponent(Body);
    // Keep Chaos in charge of the body. Shorten the moving target at a
    // wall. Never teleport the body across a door or through its neighbours.
    if(GetWorld()->SweepSingleByChannel(Barrier,Eye,Target,FQuat::Identity,ECC_Visibility,
        FCollisionShape::MakeSphere(Radius),Params))
        Target=Eye+Delta.GetSafeNormal()*FMath::Max(0.,double(Barrier.Distance)-2.);
    const FVector Actual=Body->GetCenterOfMass();
    const double Gap=FVector::Dist(Actual,Target);
    const double Distance=FVector::Dist(Actual,Eye);
    if(Gap>94.||FVector::Dist2D(Target,Eye)<33.)Strain+=FMath::Min(.06f,Dt);
    else Strain=FMath::Max(0.f,Strain-2.f*Dt);
    if(Distance>362.||Strain>.49f||Hand->GetGrabbedComponent()!=Body)
    {
        Drop();
        return;
    }
    FRotator Rot=Grip;
    Rot.Yaw+=FMath::FindDeltaAngleDegrees(double(HandYaw),View.Yaw);
    StartHold=FMath::VInterpConstantTo(StartHold,Target,FMath::Min(Dt,.055f),425.f);
    Hand->SetTargetLocationAndRotation(StartHold,Rot);
}

void ARegiaProps::Release(FVector Direction)
{
    if(!Holding())return;
    const bool Launch=!Direction.IsNearlyZero();
    auto* Body=Props[Held].Get();
    auto& S=State[Held];
    Hand->ReleaseComponent();
    const FVector Drift=Player.IsValid()?Player->GetVelocity().GetClampedToMaxSize(290.):FVector::ZeroVector;
    const float Speed=FMath::Clamp(955.f/FMath::Sqrt(1.f+.21f*Kind(Held).Mass),355.f,930.f);
    const FVector Velocity=Launch?Drift*.45+Direction*Speed:Drift*.52+Body->GetPhysicsLinearVelocity().GetClampedToMaxSize(115.);
    Body->SetPhysicsLinearVelocity(Velocity);
    Body->SetPhysicsAngularVelocityInRadians(Launch?FVector::CrossProduct(Direction,FVector::UpVector)*4.1:FVector::ZeroVector);
    S.Previous=Velocity;
    S.Released=Now;
    S.ArmedAt=Now;
    S.LastContact=Now-.18;
    if(Launch)++Throws;else ++Drops;
    Held=INDEX_NONE;
}

void ARegiaProps::Drop()
{
    Release(FVector::ZeroVector);
}

bool ARegiaProps::Input(AVisitor* Visitor,APlayerController* PC)
{
    auto Press=[PC](const FKey& K){return PC->WasInputKeyJustPressed(K);};
    const bool PadUse=Press(EKeys::Gamepad_FaceButton_Bottom);
    const bool PressUse=Press(EKeys::E)||PadUse;
    if(PressUse)bPad=PadUse;
    if(Holding())
    {
        const bool PadToss=Press(EKeys::Gamepad_RightTrigger);
        if(PadToss||Press(EKeys::LeftMouseButton))
        {
            bPad=PadToss;
            Release(PC->GetControlRotation().Vector());
            return true;
        }
        if(PressUse||Press(EKeys::Escape)||Press(EKeys::Gamepad_FaceButton_Right))
        {
            Drop();
            return true;
        }
        return false;
    }
    return PressUse&&Use(Visitor,PC->GetControlRotation());
}

void ARegiaProps::Hit(UPrimitiveComponent* Self,AActor* Other,UPrimitiveComponent* Obstacle,
    FVector Impulse,const FHitResult& Contact)
{
    const auto* Id=Index.Find(Self);
    if(!Id||*Id==Held||!Obstacle||Other==Player.Get()||Impulse.IsNearlyZero())return;
    const auto& S=State[*Id];
    if(!S.Active||S.Broken||Now<S.ArmedAt)return;
    const auto* OtherId=Index.Find(Obstacle);
    const FVector Relative=S.Previous-(OtherId?State[*OtherId].Previous:Obstacle->GetComponentVelocity());
    const double Incoming=FMath::Abs(FVector::DotProduct(Relative,Contact.ImpactNormal));
    const double DeltaV=Impulse.Size()/Kind(*Id).Mass;
    const double Speed=FMath::Max(FMath::Min(Incoming,DeltaV*2.),FMath::Min(DeltaV*.81,1470.));
    if(Speed<46.||Contacts.Num()>=128)return;
    // Physics is dispatching notifications here. Consume once on the next
    // world tick, after finding each body's strongest normal impact.
    for(auto& Pending:Contacts)
    {
        if(Pending.Item!=*Id)continue;
        if(Pending.Speed<Speed)Pending=FContact{*Id,Contact.ImpactPoint,Contact.ImpactNormal,float(Speed)};
        return;
    }
    Contacts.Add(FContact{*Id,Contact.ImpactPoint,Contact.ImpactNormal,float(Speed)});
}

void ARegiaProps::Impacts()
{
    for(const auto& HitInfo:Contacts)
    {
        const int32 Id=HitInfo.Item;
        auto& S=State[Id];
        if(!S.Active||S.Broken||Held==Id)continue;
        const auto& Def=Kind(Id);
        const bool Breaks=Def.BreakSpeed>0.f&&HitInfo.Speed>=Def.BreakSpeed;
        if(!Breaks&&(Now-S.LastContact<.115||Now<NoSoundUntil))continue;
        S.LastContact=Now;
        NoSoundUntil=Now+.038;
        const FName Cue=Breaks?FName(TEXT("ClayBreak")):
            FName(*FString::Printf(TEXT("Tap_%s"),*Def.Surface.ToString()));
        const bool Submerged=S.Immersion.Wet&&S.Immersion.SurfaceOffsetCm<-30.f;
        if(!Submerged&&District.IsValid()&&District->Acoustics)
            District->Acoustics->Work(Cue,HitInfo.Point,Breaks?.91f:FMath::Clamp(HitInfo.Speed/688.f,.13f,.78f));
        ++Taps;
        if(Breaks)
        {
            S.Broken=true;
            ++Smashes;
            auto* Body=Props[Id].Get();
            Body->SetSimulatePhysics(false);
            Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Body->SetVisibility(false);
            Fracture(HitInfo);
        }
    }
    Contacts.Reset();
}

void ARegiaProps::Update(ADistrictMode* WorldMode,AVisitor* Visitor,APlayerController* PC,float Dt)
{
    if(Props.IsEmpty())return;
    District=WorldMode;
    Player=Visitor;
    Now+=Dt;
    Impacts();
    CheckSupport();
    const FVector Centre=Visitor->GetActorLocation();
    Harbour.Advance(GetWorld(),Centre,Dt);
    if(Now>=NextScan)
    {
        WakeArea(Centre);
        NextScan=Now+.21;
    }
    const bool Free=!WorldMode->bFlying&&!WorldMode->bMap&&!WorldMode->bOptions&&
        !WorldMode->bHelp&&!WorldMode->Study.bOpen&&WorldMode->Reading<0&&!WorldMode->Trade.Active();
    if(!Free&&Holding())Drop();
    Focus=INDEX_NONE;
    bClose=false;
    if(Holding())Follow(Visitor,PC->GetControlRotation(),Dt);
    else if(Free&&WorldMode->Nearby<0&&!WorldMode->Trade.bInReach)Aim(Visitor,PC);
    for(int32 I=0;I<Props.Num();++I)
    {
        auto& S=State[I];
        if(!S.Active||S.Broken||S.Immersion.Sunken)continue;
        auto* Body=Props[I].Get();
        const auto& Spec=Kind(I);
        if(I!=Held&&Harbour.Immerse(Body,Spec.Surface,Spec.Key,Spec.Mass,Dt,S.Immersion))
        {
            if(WorldMode->Acoustics)
                WorldMode->Acoustics->Work(TEXT("WaterEntry"),Body->Bounds.Origin,
                    FMath::Clamp(.17f+.001f*float(S.Previous.Size())*FMath::Sqrt(Spec.Mass),.21f,.94f));
        }
        if(S.Immersion.Sunken)continue;
        if(!bClose&&Free&&Held==INDEX_NONE&&WorldMode->Nearby<0&&!WorldMode->Trade.bInReach&&
            FVector::DistSquared(Body->Bounds.Origin,Centre)<FMath::Square(227.))bClose=true;
        if(!S.Separated&&I!=Held&&Now>S.Released+.125)
        {
            // Don't restore pawn collisions while the body intersects us.
            const FVector Delta=Body->Bounds.Origin-Centre;
            if(Delta.Size2D()>34.+Body->Bounds.SphereRadius||FMath::Abs(Delta.Z)>91.+Body->Bounds.BoxExtent.Z)
            {
                Body->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
                S.Separated=true;
            }
        }
        S.Previous=Body->IsAnyRigidBodyAwake()?Body->GetPhysicsLinearVelocity():FVector::ZeroVector;
    }
}

FString ARegiaProps::Summary() const
{
    int32 ActiveCount=0,AwakeCount=0;
    for(int32 I=0;I<Props.Num();++I)if(State[I].Active&&!State[I].Broken)
    {
        ++ActiveCount;
        if(Props[I]->IsAnyRigidBodyAwake())++AwakeCount;
    }
    return FString::Printf(TEXT("types=%d\nplacements=%d\nactiveBodies=%d\nawakeBodies=%d\ngrabs=%d\ndrops=%d\nthrows=%d\npushes=%d\nsmashes=%d\ntaps=%d\nreturns=%d\npieces=%d\npeakPieces=%d\n"),
        Types.Num(),Props.Num(),ActiveCount,AwakeCount,Grabs,Drops,Throws,Pushes,Smashes,Taps,Restored,FragmentCount(),PeakFragments)+Harbour.Report();
}

void ARegiaProps::EndPlay(const EEndPlayReason::Type Reason)
{
    if(Hand&&Holding())Hand->ReleaseComponent();
    Held=INDEX_NONE;
    Super::EndPlay(Reason);
}

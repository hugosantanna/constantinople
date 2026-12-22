#include "Riding.h"
#include "DistrictMode.h"
#include "CryptResident.h"
#include "Acoustics.h"
#include "HarbourWater.h"
#include "Passers.h"
#include "RegiaProps.h"
#include "Yard.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Misc/CommandLine.h"

namespace RegiaRide
{
static FVector SideVector(double Facing)
{
    return FRotator(0.,Facing-90.,0.).Vector();
}
static FVector Ahead(double Facing)
{
    return FRotator(0.,Facing,0.).Vector();
}
static float Ease(float T)
{
    T=FMath::Clamp(T,0.f,1.f);
    return T*T*(3.f-2.f*T);
}
}

bool FRide::Begin(ADistrictMode& M,AVisitor& V,APlayerController& PC,bool AtPier,bool AtArena)
{
    APassers* Cast=M.Pedestrians.Get();
    if(!Cast||!Cast->HasVisitor()||!Cast->Models.IsValidIndex(Cast->Traveller.Costume))return false;
    auto* Model=Cast->Models[Cast->Traveller.Costume].Get();
    if(!Model||!Data.Decode(Cast->RidingData,Model->GetRefSkeleton()))return false;
    if(Data.bHorse)
    {
        if(AtPier||AtArena||!M.GetWorld()->GetMapName().EndsWith(TEXT("GalataWalk"))||
           !Animal.BindHorse(Cast->GalataHorse.Get()))return false;
    }
    else if(M.GetWorld()->GetMapName().EndsWith(TEXT("GalataWalk"))||
            !Animal.Bind(Cast->Models,true))return false;
    Rider=&V;
    Trial=AtArena;
    FromQuay=AtPier;
    FirstCrossing=FromQuay&&M.CryptHome&&M.CryptHome->Run&&M.CryptHome->Run->Read().Revision==0;
    Following=AtPier||AtArena;
    const bool Woods=Galata()&&FParse::Param(FCommandLine::Get(),TEXT("GalataWoods"));
    Progress=Woods?475.:(AtPier||Galata())?Data.Mount:0.;
    Foot=Following||Galata()?Course().At(Progress):Data.Stall;
    Yaw=Following||Galata()?Course().Heading(Progress):Data.StallYaw;
    if(!Surface(Foot))return false;
    if(Galata())
    {
        if(!ReturnToHorse(M,V,PC))return false;
        M.Intro=M.HourNotice=0.f;
    }
    else if(Following)
    {
        const FVector Base=AtPier?FArrivalVoyage::Landing():Foot-RegiaRide::Ahead(Yaw)*169.+RegiaRide::SideVector(Yaw)*81.;
        if(!SetDown(M,V,PC,Base,Yaw))return false;
        M.Intro=M.HourNotice=0.f;
        if(AtPier&&Boat.Begin(*Cast))
        {
            State=EPart::Voyage;
            Boat.SetTime(0.f,M.Market.IsValid()?&M.Market->Harbour:nullptr);
        }
        else Instruction=9.f;
    }
    // Leave the animal solid to pedestrians on foot. The mounted shape
    // is swept separately, including the raised head and the rider.
    for(auto& Slot:Space)
    {
        auto* Shell=NewObject<UCapsuleComponent>(Cast);
        Shell->InitCapsuleSize(Galata()?36.f:33.f,Galata()?66.f:54.f);
        Shell->SetGenerateOverlapEvents(false);
        Shell->SetCanEverAffectNavigation(false);
        Shell->SetCollisionObjectType(ECC_WorldDynamic);
        Shell->SetCollisionResponseToAllChannels(ECR_Ignore);
        Shell->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Shell->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Shell->SetWorldLocation(Foot);
        Shell->RegisterComponent();
        Slot=Shell;
    }
    Update(M,V,0.f);
    PrepareTest(M);
    UE_LOG(LogTemp,Display,TEXT("REGIA riding %s, home %.2f m, arena %.2f m, joints %d"),
        Galata()?TEXT("Galata bay horse"):Trial?TEXT("Hippodrome"):AtPier?TEXT("landing"):TEXT("stable"),
        Data.Home.Length()*.01,Galata()?0.:Data.Trial.Length()*.01,Data.Indices.Num());
    return true;
}

bool FRide::ReturnToHorse(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    if(!Galata()||Driving())return false;
    // Spawn in reach of the stirrup, with the horse just right of centre.
    // R returns a pedestrian to the parked horse without moving the horse.
    for(const double Back:{151.,75.,0.})for(const double Sign:{1.,-1.})
    {
        const FVector P=Foot-RegiaRide::Ahead(Yaw)*Back+RegiaRide::SideVector(Yaw)*(Sign*94.);
        if(SetDown(M,V,PC,P,Yaw+Sign*(Back>100.?12.:Back>0.?34.:71.)))
        {
            Instruction=6.f;
            return true;
        }
    }
    return false;
}

bool FRide::SetDown(ADistrictMode& M,AVisitor& V,APlayerController& PC,const FVector& Point,double Facing)
{
    FVector Ground;
    if(!M.FindLanding(&V,Point,M.bNight,Ground,96.))return false;
    const double Half=V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    M.Go(&V,&PC,Ground+FVector(0.,0.,Half+3.),FRotator(-9.,Facing,0.));
    V.bShoulder=V.bBody=true;
    V.bFocus=false;
    M.bSkipMouse=true;
    return true;
}

bool FRide::Allowed(const ADistrictMode& M,const AVisitor& V)const
{
    return !M.Yard&&!M.Conversation&&!M.bFlying&&!M.BelowHill()&&!M.bMap&&!M.bOptions&&!M.bHelp&&
        !M.bPhotograph&&!M.Study.bOpen&&M.GalataIndex<0&&M.Reading<0&&!M.Trade.Active()&&
        (!M.Market.IsValid()||!M.Market->Holding())&&M.RelicView<=.05f&&
        V.GetCharacterMovement()->IsMovingOnGround();
}

bool FRide::StepAside(ADistrictMode& M,AVisitor& V,bool Boarding)
{
    using namespace RegiaRide;
    const FVector Left=SideVector(Yaw);
    const FVector Wanted=Boarding?V.Feet-Foot:Complete&&!Trial&&!Galata()?Data.Door-Foot:Left*Side;
    const int Preferred=(Wanted|Left)>=0.?1:-1;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(RideAside),false,&V);
    for(int Sign:{Preferred,-Preferred})
    {
        const FVector P=Foot+Left*(Data.Offset*Sign)-Ahead(Yaw)*3.8;
        FVector Safe;
        if(!M.FindLanding(&V,P,M.bNight,Safe,0.))continue;
        // Do not cross a wall or swing the off leg into a lintel. The
        // counterpart is tested independently on narrow quays and alleys.
        UWorld* World=V.GetWorld();
        const FVector H(0.,0.,123.);
        if(World->SweepTestByChannel(Foot+H,Safe+H,FQuat::Identity,ECC_Visibility,
            FCollisionShape::MakeCapsule(29.f,83.f),Query))continue;
        if(Boarding&&World->SweepTestByChannel(V.Feet+H,Safe+H,FQuat::Identity,ECC_Visibility,
            FCollisionShape::MakeCapsule(26.f,68.f),Query))continue;
        const FVector Behind=Foot-Ahead(Yaw)*(Galata()?74.:52.)+FVector(0.,0.,Galata()?177.:138.);
        if(World->SweepTestByChannel(Behind+Left*54.,Behind-Left*54.,FQuat::Identity,ECC_Visibility,
            FCollisionShape::MakeSphere(27.f),Query))continue;
        Side=Sign;
        Step=Safe;
        return true;
    }
    Obstruction=2.35f;
    return false;
}

bool FRide::Board(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    if(!StepAside(M,V,true))return false;
    Start=V.Feet;
    FirstYaw=V.Yaw;
    Approach=FMath::Clamp(float(FVector::Dist2D(Start,Step)/193.),.24f,1.24f);
    WasShoulder=V.bShoulder;
    WasBody=V.bBody;
    V.bBody=V.bShoulder=true;
    V.bResetCamera=V.bFocus=false;
    V.GetCharacterMovement()->StopMovementImmediately();
    V.GetCharacterMovement()->DisableMovement();
    V.SetActorEnableCollision(false);
    SeatKey=Weight=Age=Instruction=Obstruction=Arrival=0.f;
    Speed=0.;
    State=EPart::Up;
    StopRequested=Reining=false;
    CameraYaw=PC.GetControlRotation().Yaw;
    Orbit=OrbitWait=Pitch=0.;
    Arm=306.f;
    CameraReady=false;
    V.Arm=Arm;
    M.bSkipMouse=true;
    UE_LOG(LogTemp,Display,TEXT("REGIA mounting on %s at %.2f m"),Side>0?TEXT("left"):TEXT("right"),Progress*.01);
    return true;
}

void FRide::Stand(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    V.bShoulder=WasShoulder;
    V.bBody=WasBody;
    const double Angle=Complete&&!Trial&&!Galata()?(Data.Door-Step).Rotation().Yaw:Yaw-48.*Side;
    M.Go(&V,&PC,Step+FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+3.),
         FRotator(-9.,Angle,0.));
    V.SetActorEnableCollision(true);
    V.GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    M.bSkipMouse=true;
    V.Walking=V.Running=0.f;
    State=EPart::Foot;
    Ready=StopRequested=false;
    SeatKey=Weight=Age=0.f;
    Instruction=Complete?5.f:1.6f;
    UE_LOG(LogTemp,Display,TEXT("REGIA dismounted at %s"),*Step.ToString());
}

void FRide::Transition(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt)
{
    using namespace RegiaRide;
    const bool Up=State==EPart::Up;
    const float Align=.26f;
    const float Phase=Up?Age-Approach:Data.Seconds+Align-Age;
    Weight=Ease(Phase/Align);
    SeatKey=FMath::Clamp((Phase-Align)/Data.Seconds,0.f,1.f);
    const float Walk=Up?Ease(Age/Approach):1.f;
    const FVector P=FMath::Lerp(Start,Step,double(Walk));
    V.Feet=FMath::Lerp(P,Foot,double(Weight));
    V.Yaw=float(FMath::Lerp(double(FirstYaw),Yaw,double(Walk)));
    if(Up&&Age<Approach)
    {
        V.Yaw=float(FirstYaw+FMath::FindDeltaAngleDegrees(double(FirstYaw),Yaw)*Walk);
        V.Walking=FMath::Sin(UE_PI*Walk)*FMath::Min(1.f,Approach*2.);
        V.Gait=FMath::Frac(V.Gait+Dt*1.48f);
    }
    else
    {
        V.Walking=0.f;
        V.Yaw=float(Yaw);
    }
    V.Running=0.f;
    if(Up&&SeatKey>=1.f)
    {
        State=EPart::Ride;
        Age=0.f;
        Instruction=7.f;
        Cruise=Following&&!Complete&&!Trial&&!Galata();
    }
    if(!Up&&Phase<=0.f)Stand(M,V,PC);
}

bool FRide::Tick(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt)
{
    if(Check&&Test(M,V,PC,Dt))return true;
    if(M.bInBackground||M.bFreeze||M.Yard)return Driving();
    Dt=FMath::Min(Dt,.1f);
    Age+=Dt;
    Obstruction=FMath::Max(0.f,Obstruction-Dt);
    Instruction=FMath::Max(0.f,Instruction-Dt);
    Arrival=FMath::Max(0.f,Arrival-Dt);
    WelcomeHome=FMath::Max(0.f,WelcomeHome-Dt);
    if(Driving()&&PC.WasInputKeyJustPressed(EKeys::F12))M.Photograph();
    const bool Pad=PC.WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom);
    const bool Use=Pad||PC.WasInputKeyJustPressed(EKeys::E);
    if(Use)UsingPad=Pad;
    if(OnBoat())
    {
        if(Age>.55f&&(Use||PC.WasInputKeyJustPressed(EKeys::SpaceBar)))Age=Boat.Duration;
        const float T=FMath::Min(Age,Boat.Duration);
        Boat.SetTime(T,M.Market.IsValid()?&M.Market->Harbour:nullptr);
        if(auto* Props=M.Market.Get())Props->Harbour.ArrivalWake(T,Dt);
        Update(M,V,Dt);
        if(T>=Boat.Duration)
        {
            if(auto* Props=M.Market.Get())Props->Harbour.Moor(MoveTemp(Boat));
            else Boat.Release();
            State=EPart::Foot;
            Age=0.f;
            Instruction=10.f;
            M.bSkipMouse=true;
            M.ArrivalFade=.31f;
            V.bResetCamera=true;
            if(PC.PlayerCameraManager)PC.PlayerCameraManager->SetGameCameraCutThisFrame();
            UE_LOG(LogTemp,Display,TEXT("REGIA landing at %s"),*V.Feet.ToString());
        }
        return true;
    }
    if(State==EPart::Foot)
    {
        Free=Allowed(M,V);
        // Reach the street door on foot or enter the loft. Riding past the
        // building, flying overhead and quitting at sea never spend the arrival.
        if(FirstCrossing&&M.CryptHome&&M.CryptHome->Run&&Free)
        {
            const bool Here=(FMath::Abs(Data.Door.Z-V.Feet.Z)<90.&&
                FVector::DistSquared2D(Data.Door,V.Feet)<465.*465.)||FCryptResident::AtHome(V);
            if(Here&&!AtBakery)
            {
                SaveBlocked=!M.CryptHome->Run->ArriveHome();
                WelcomeHome=SaveBlocked?7.f:5.f;
                FirstCrossing=SaveBlocked;
            }
            AtBakery=Here;
        }
        Ready=Free&&FMath::Abs(V.Feet.Z-Foot.Z)<57.&&FVector::DistSquared2D(V.Feet,Foot)<235.*235.;
        if(!Ready||!Use)
        {
            Update(M,V,Dt);
            return false;
        }
        if(!Board(M,V,PC))return true;
    }
    if(State==EPart::Up||State==EPart::Down)Transition(M,V,PC,Dt);
    else if(State==EPart::Ride)
    {
        if(Use)StopRequested=true;
        Drive(M,V,PC,Dt);
        if(StopRequested&&Speed<.1)
        {
            StopRequested=false;
            if(StepAside(M,V,false))
            {
                State=EPart::Down;
                Age=0.f;
            }
        }
    }
    if(InSaddle())
    {
        V.Breath=FMath::Frac(V.Breath+Dt/5.8f);
        V.SetActorLocation(V.Feet+FVector(0.,0.,90.),false,nullptr,ETeleportType::TeleportPhysics);
        Look(M,PC,Dt);
        M.Last=V.GetActorLocation();
    }
    Update(M,V,Dt);
    return true;
}

void FRide::Update(ADistrictMode& M,AVisitor& V,float Dt)
{
    auto* Cast=M.Pedestrians.Get();
    if(!Cast)return;
    const float Range=float(FVector::Dist(V.Feet,Foot));
    const bool Visible=Range<8900.f&&!M.BelowHill();
    const bool Solid=Range<1700.f&&!InSaddle()&&Visible;
    for(int32 I=0;I<2;++I)if(auto* Shell=Space[I].Get())
    {
        if(Solid)Shell->SetWorldLocation(Foot+RegiaRide::Ahead(Yaw)*
            (Galata()?(I?48.:-44.):(I?31.:-31.))+FVector(0.,0.,Galata()?96.:69.));
        const auto Mode=Solid?ECollisionEnabled::QueryOnly:ECollisionEnabled::NoCollision;
        if(Shell->GetCollisionEnabled()!=Mode)Shell->SetCollisionEnabled(Mode);
    }
    Tack.Hands=RegiaRide::Ease((SeatKey-.7f)/.3f);
    const double TrotGoal=Galata()?(Speed-208.)/148.:(Speed-188.)/130.;
    Tack.Trot=FMath::FInterpConstantTo(Tack.Trot,FMath::Clamp(TrotGoal,0.,1.),Dt,2.2);
    if(Galata())Tack.Canter=FMath::FInterpConstantTo(Tack.Canter,FMath::Clamp((Speed-475.)/188.,0.,1.),Dt,1.95);
    const auto& Motion=Animal.Pose();
    bool Air[4];
    for(int I=0;I<4;++I)Air[I]=Motion.bMoving&&!Motion.Feet[I].bLocked;
    Animal.Tick(*Cast,Foot,0.f,1.f,Foot,float(Yaw),false,Visible,Dt,Range,&Tack);
    // Strike sounds are tied to contacts, including the paired feet in a
    // trot. Count neither the spawn nor the idle reset as a hoof fall.
    if(State==EPart::Ride&&M.Acoustics&&Motion.bMoving)
        for(int I=0;I<4;++I)
            if(Air[I]&&Motion.Feet[I].bLocked)
            {
                const auto P=Motion.Feet[I].Plant;
                M.Acoustics->Hoof(FVector(P.X,P.Y,P.Z),I,float(Tack.Trot),Strikes++);
            }
}

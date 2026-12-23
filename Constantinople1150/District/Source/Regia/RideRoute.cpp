#include "Riding.h"
#include "DistrictMode.h"
#include "Passers.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

bool FRide::Surface(FVector& Point,double Rise)const
{
    const auto* V=Rider.Get();
    if(!V)return false;
    const FVector Delta(0.,0.,Rise);
    FHitResult Hit;
    if(!V->GetWorld()->LineTraceSingleByObjectType(Hit,Point+Delta,Point-Delta,
        FCollisionObjectQueryParams(ECC_WorldStatic),
        FCollisionQueryParams(SCENE_QUERY_STAT(RidingSurface),false,V))||
        Hit.ImpactNormal.Z<.83)return false;
    Point.Z=Hit.ImpactPoint.Z;
    return true;
}

bool FRide::Advance(FVector Goal,double Angle)
{
    auto* V=Rider.Get();
    if(!V||!Surface(Goal)||FMath::Abs(Goal.Z-Foot.Z)>17.)return false;
    const auto* World=V->GetWorld();
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(RidingClearance),false,V);
    const FVector Front=FRotator(0.,Angle,0.).Vector();
    const FVector Prev=FRotator(0.,Yaw,0.).Vector();
    const FVector Across=FVector::CrossProduct(FVector::UpVector,Front);
    // Do not bridge a gap on the jetty, even when the centre line remains
    // solid. Stop on the last safe pose before any of the hooves leaves it.
    for(double X:{-1.,1.})for(double Y:{-1.,1.})
    {
        FVector Toe=Goal+Front*(X*(Galata()?69.:53.))+Across*(Y*24.);
        if(!Surface(Toe,27.)||FMath::Abs(Toe.Z-Goal.Z)>24.)return false;
    }
    struct FBody {double X,H;float Radius,Half;};
    const FBody Parts[]={{0.,Galata()?144.:121.,44.f,Galata()?124.f:101.f},
        {Galata()?104.:62.,Galata()?132.:97.,32.f,Galata()?81.f:76.f},
        {Galata()?-54.:-39.,Galata()?99.:80.,33.f,Galata()?67.f:54.f}};
    for(const auto& P:Parts)
    {
        const FVector Above(0.,0.,P.H);
        if(World->SweepTestByChannel(Foot+Prev*P.X+Above,Goal+Front*P.X+Above,FQuat::Identity,
           ECC_Visibility,FCollisionShape::MakeCapsule(P.Radius,P.Half),Query))return false;
    }
    Foot=Goal;
    Yaw=FRotator::NormalizeAxis(Angle);
    return true;
}

void FRide::Pass(const FNeighbour& N,const FVector& Dir,float& SideOffset,float& Wanted,float& Priority) const
{
    // Reserve the standing animal too. A visitor can leave it at the pier
    // while the ordinary quay circuit continues behind their back.
    const FVector Gap=Foot-N.Base;
    if(Gap.SizeSquared2D()>780.*780.||FMath::Abs(Gap.Z)>132.||N.Pause>0.f)return;
    const FVector AdvanceDir=FRotator(0.,Yaw,0.).Vector();
    const FVector Across(-Dir.Y,Dir.X,0.);
    const FVector Relative=AdvanceDir*Speed-Dir*FMath::Max(74.f,N.Speed);
    const double Lead=FMath::Clamp(-(Gap|Relative)/FMath::Max(Relative.SizeSquared2D(),1.),0.,1.35);
    const FVector Closest=Gap+Relative*Lead;
    if(Closest.SizeSquared2D()>199.*199.)return;
    const double Lateral=Across|Closest;
    const float Here=float(N.Offset|Across);
    const float Sign=FMath::Abs(Here)>17.f&&FMath::Abs(Lateral)<24.?FMath::Sign(Here):(Lateral>=0.?-1.f:1.f);
    const double Alignment=FMath::Abs(Dir|AdvanceDir);
    const double Need=94.+(1.-Alignment)*33.;
    SideOffset=Sign*float(FMath::Clamp(Need+Sign*Lateral,0.,double(N.Clearance)));
    Priority=164.f;
    const double Ahead=Gap|Dir;
    if(Ahead>29.&&FMath::Abs((Gap|Across)-Here)<69.)
        Wanted*=float(FMath::Clamp((Ahead-111.)/103.,0.,1.));
}

double FRide::Traffic(ADistrictMode& M,double Limit,float Dt)
{
    const auto* Crowd=M.Pedestrians.Get();
    if(!Crowd||Limit<1.)return Limit;
    const FVector Direction=FRotator(0.,Yaw,0.).Vector();
    const FVector Right(-Direction.Y,Direction.X,0.);
    const double FreeSpeed=Limit;
    for(const auto& N:Crowd->Neighbours)
    {
        if(N.bAway||(M.bNight&&N.bDay))continue;
        const FVector Offset=N.Footprint()-Foot;
        const double Along=Offset|Direction;
        if(Along<34.||Along>557.||FMath::Abs(Offset.Z)>142.)continue;
        const double Width=FMath::Abs(Offset|Right);
        if(Width>72.+N.ExtraRadius())continue;
        const double Clear=FMath::Max(0.,Along-125.-N.ExtraRadius());
        Limit=FMath::Min(Limit,FMath::Sqrt(736.*Clear));
    }
    Wait=Limit<1.&&FreeSpeed>5.?Wait+Dt:0.f;
    return Limit;
}

void FRide::Drive(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt)
{
    const auto& Road=Course();
    auto Held=[&](const FKey& Key){return PC.IsInputKeyDown(Key)?1.:0.;};
    auto Press=[&](const FKey& Key){return PC.WasInputKeyJustPressed(Key);};
    const double PadX=PC.GetInputAnalogKeyState(EKeys::Gamepad_LeftX);
    const double PadY=PC.GetInputAnalogKeyState(EKeys::Gamepad_LeftY);
    const double Steer=FMath::Clamp(Held(EKeys::D)-Held(EKeys::A)+(FMath::Abs(PadX)>.24?PadX:0.),-1.,1.);
    const double Forward=FMath::Clamp(Held(EKeys::W)-Held(EKeys::S)+(FMath::Abs(PadY)>.18?PadY:0.),-1.,1.);
    const bool Fast=Held(EKeys::LeftShift)||Held(EKeys::Gamepad_LeftShoulder);
    const bool Brake=Forward<-.1||Held(EKeys::SpaceBar)||Held(EKeys::Gamepad_FaceButton_Right)||StopRequested;
    if(FMath::Abs(PadY)+FMath::Abs(PadX)>.27||Held(EKeys::Gamepad_LeftShoulder))UsingPad=true;
    if(Held(EKeys::W)||Held(EKeys::S)||Held(EKeys::D)||Held(EKeys::A)||Held(EKeys::LeftShift))UsingPad=false;
    if(Brake)Cruise=false;
    if(FMath::Abs(Steer)>.01&&Following)
    {
        Following=Cruise=false;
        Instruction=5.f;
    }
    if((Press(EKeys::F)||Press(EKeys::Gamepad_FaceButton_Left))&&!Complete&&!StopRequested)
    {
        if(Following)
        {
            Cruise=!Cruise;
            if(!Cruise)Speed=FMath::Min(Speed,174.);
        }
        else
        {
            // Pick up the route at the nearest station. Walk back onto its
            // line under the same clearance checks. Never snap through a wall.
            const double At=Road.Nearest(Foot);
            if(FVector::Dist(Foot,Road.At(At))<520.)
            {
                Progress=At;
                Following=Cruise=true;
            }
            else Obstruction=2.f;
        }
        Instruction=4.f;
    }
    if(Forward<=.1)Reining=false;
    const bool Finish=Reining||(Following&&Progress>=Road.Length()-.5);
    const double Demand=Brake||Finish?0.:Cruise?1.:FMath::Max(0.,Forward);
    const bool Walk=Galata()&&(Held(EKeys::LeftControl)||Held(EKeys::Gamepad_RightShoulder));
    const double Desired=Galata()?(Walk?164.:Fast?718.:367.):(Fast?519.:Following?324.:209.);
    const double Goal=Traffic(M,Demand*(Following?FMath::Min(Desired,Road.Limit(Progress,Galata()?718.:519.)):Desired),Dt);
    // Substeps keep ledge checks deterministic at slower frame rates.
    const int32 Steps=FMath::Max(1,FMath::CeilToInt(Dt*60.f));
    const double Part=Dt/Steps;
    const double Previous=Yaw;
    for(int32 I=0;I<Steps;++I)
    {
        Speed=FMath::FInterpConstantTo(Speed,Goal,Part,Brake?590.:Goal<Speed?395.:226.);
        const double Distance=Speed*Part;
        double Facing=Yaw,Travel=Progress;
        FVector Target=Foot;
        if(Following&&Distance>.0001)
        {
            const FVector Line=Road.At(Progress);
            const double Gap=FVector::Dist2D(Line,Foot);
            const double Error=FMath::FindDeltaAngleDegrees(Yaw,Road.Heading(Progress));
            if(Gap>1.||FMath::Abs(Error)>17.)
            {
                const double Aim=Gap>1.?(Line-Foot).Rotation().Yaw:Road.Heading(Progress);
                const double Turn=FMath::FindDeltaAngleDegrees(Yaw,Aim);
                Facing+=FMath::Clamp(Turn,-99.*Part,99.*Part);
                Speed=FMath::Min(Speed,135.);
                if(Gap>1.&&FMath::Abs(Turn)<14.)
                    Target+=(Line-Foot).GetSafeNormal2D()*FMath::Min(Gap,Speed*Part);
            }
            else
            {
                Travel=FMath::Min(Progress+Distance,Road.Length());
                Target=Road.At(Travel);
                Facing=Road.Heading(Travel);
            }
        }
        else if(!Following)
        {
            Facing+=Steer*Part*FMath::Lerp(105.,60.,FMath::Clamp(Speed/519.,0.,1.));
            Target+=FRotator(0.,Facing,0.).Vector()*Distance;
        }
        if(Distance<.0001&&Facing==Yaw)break;
        // The Z in a course sample is a survey datum. Reprobe from the
        // preceding footprint so a short slope transition is never a step.
        Target.Z=Foot.Z;
        if(!Advance(Target,Facing))
        {
            Speed=0.;
            Cruise=false;
            Obstruction=1.68f;
            break;
        }
        Progress=Travel;
        if(Following&&Progress>=Road.Length()-.5)
        {
            Complete=Reining=true;
            Cruise=Following=false;
            Speed=0.;
            Arrival=8.f;
            Instruction=0.f;
            UE_LOG(LogTemp,Display,TEXT("REGIA ride reached %s after %.3f s"),Galata()?TEXT("Galata quay"):Trial?TEXT("GateLane"):TEXT("bakery"),Age);
            break;
        }
    }
    if(Complete&&FVector::Dist2D(Foot,Road.Stops.Last())>280.)
    {
        Complete=false;
        Arrival=0.f;
    }
    const double Change=FMath::FindDeltaAngleDegrees(Previous,Yaw);
    Tack.TurnInput=FMath::FInterpTo(Tack.TurnInput,FMath::Clamp(Change/FMath::Max(.001,Dt*88.),-1.,1.),Dt,6.);
    V.Feet=Foot;
    V.Yaw=float(Yaw);
    V.Running=V.Walking=0.f;
}

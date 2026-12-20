#include "YardUndeadMotion.h"
#include "YardCreature.h"

void FUndeadMotion::Begin(FCritterPose& P,FVector At,double Yaw,double Step,double& Gait,bool Cut)
{
    if(Cut)
    {
        *this=FUndeadMotion{};
        Direction=FVector(P.Forward,P.Strafe,0.);
        Response=P.Hit;
        Gait=0.;
    }
    const double Advance=(At-Root).Size2D();
    Repeat=!Cut&&P.Dt<=0.;
    Root=At;
    Heading=Yaw;
    Time=P.Time;
    Stationary=(P.Action=="idle"||P.Action=="move"||P.Action=="block")&&P.Speed<13.&&P.Move<.24;
    if(Time-LiftAt>=.143)Lifting=INDEX_NONE;
    if(!Cut&&!Repeat)
    {
        // Keep the direction while the stride settles. Speed drops to zero
        // on commitment even though a raised foot still has to come down.
        if(P.Speed>2.)
        {
            const FVector Aim(P.Forward,P.Strafe,0.);
            Direction=FMath::Lerp(Direction,Aim,1.-FMath::Exp(-24.*P.Dt));
        }
        // Integrate actual travel after collision, including a shortened
        // pole lunge. A sidestep takes less time to cover a shorter step.
        const double Distance=FMath::Min(Advance,730.*P.Dt);
        const double Length=Cycle(Step,Direction.Y)*FMath::Clamp(P.Move,.39,1.);
        Gait=FMath::Fmod(Gait+Distance*YardForge::Tau/Length,YardForge::Tau);
        // A second blow during recovery adds pressure instead of resetting
        // the already loaded shoulder to neutral for one frame.
        Response=FMath::Lerp(Response,P.Hit,1.-FMath::Exp(-(P.Hit>Response?39.:29.)*P.Dt));
    }
    P.Hit=Response;
    P.Forward=Direction.X;
    P.Strafe=Direction.Y;
}

void FUndeadMotion::Plant(bool Right,double Lift,double Fall,FVector& Ankle,double& Yaw)
{
    const int32 Index=Right?1:0;
    auto& Foot=Boots[Index];
    const FQuat Facing(FVector::UpVector,FMath::DegreesToRadians(Heading));
    const FVector Target=Root+Facing.RotateVector(Ankle);
    const double Bearing=Yaw+Heading;
    if(!Foot.Held)
    {
        Foot.At=Target;
        Foot.Yaw=Bearing;
        Foot.Held=true;
    }
    const double Angle=FMath::FindDeltaAngleDegrees(Bearing,Foot.Yaw);
    FVector Error=Foot.At-Target;
    Error.Z=0.;
    // A turn on the spot has no travelled stride. Step one foot round at
    // a time instead of dragging both toes through the same arc.
    if(Stationary&&!Repeat&&Lifting==INDEX_NONE&&(Error.SizeSquared()>19.36||FMath::Abs(Angle)>15.))
    {
        Lifting=Index;
        LiftAt=Time;
        Starting=Foot;
    }
    if(Lifting==Index)
    {
        const double Phase=(Time-LiftAt)/.143;
        const double Pivot=FMath::Square(FMath::Sin(Phase*UE_DOUBLE_PI))*(1.-Fall);
        Ankle.Z+=3.84*Pivot;
        const double Shift=FMath::SmoothStep(.0,1.,Phase);
        Foot.At=FMath::Lerp(Starting.At,Target,Shift);
        Foot.Yaw=Starting.Yaw+FMath::FindDeltaAngleDegrees(Starting.Yaw,Bearing)*Shift;
    }
    else if(!Repeat)
    {
        // Limit correction when a blow shoves the root past the support
        // polygon. The sole releases as the knee lifts, never on a timer
        // during hit pause. Floor height comes from the actual boot shape.
        const double Grip=(1.-FMath::SmoothStep(.015,.38,Lift))*(1.-FMath::SmoothStep(.0,.17,Fall));
        Foot.At=Target+Error.GetClampedToMaxSize(13.)*Grip;
        Foot.Yaw=Bearing+FMath::Clamp(Angle,-23.,23.)*Grip;
    }
    const FVector Local=Facing.Inverse().RotateVector(Foot.At-Root);
    Ankle.X=Local.X;
    Ankle.Y=Local.Y;
    Yaw=FMath::FindDeltaAngleDegrees(Heading,Foot.Yaw);
}

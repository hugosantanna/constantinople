#include "DistrictMode.h"
#include "Passers.h"
#include "Acoustics.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"

void AVisitor::CalcCamera(float Dt,FMinimalViewInfo& Out)
{
    Sight->GetCameraView(Dt,Out);
    const auto* Mode=GetWorld()->GetAuthGameMode<ADistrictMode>();
    if(!Mode)return;
    auto* Crowd=Mode->Pedestrians.Get();
    const auto& T=Mode->Trade;
    const FRotator R=GetControlRotation().GetNormalized();
    const FVector Eye=GetActorLocation()+FVector(0.,0.,80.);
    Out.Rotation=R;
    Out.Location=Eye;
    if(!Crowd||!Crowd->HasVisitor())return;
    // One continuous sweep covers the shoulder offset as well as the
    // extension. The proxy never sits behind a wall, even on a turn.
    const FRotator Flat(0.,R.Yaw,0.);
    const FVector Across=FRotationMatrix(Flat).GetUnitAxis(EAxis::Y);
    const bool Far=bShoulder&&!bFocus;
    const double Close=FMath::Clamp(double(T.Close),0.,1.);
    const double Reach=Far?288.+12.*Running:0.;
    const FVector Origin=Eye-FVector(0.,0.,Far?20.:0.);
    const FVector Offset=-R.Vector()*Reach+Across*(Far?62.:0.)+FVector(0.,0.,Far?2.:0.);
    FVector Goal=Origin+Offset;
    // Bring the lens beside the head to see the two hands at the counter.
    // After delivery the same shot follows the bread up towards the light.
    if(Close>.0)
    {
        const double S=T.Grip;
        const double H=FMath::DegreesToRadians(double(Yaw));
        const FVector Forward(FMath::Cos(H),FMath::Sin(H),0.);
        const FVector Side(-Forward.Y,Forward.X,0.);
        const FVector Station=Feet+FVector(0.,0.,169.+1.75*S)+Forward*(8.+5.5*S)+Side*(39.-37.*S);
        const FVector Subject=Feet+FVector(0.,0.,132.-4.2*S)+Forward*(77.-32.7*S);
        Goal=FMath::Lerp(Goal,Station,Close);
        Out.Rotation=FQuat::Slerp(R.Quaternion(),(Subject-Station).Rotation().Quaternion(),Close).Rotator();
    }
    const FVector Ray=Goal-Origin;
    const double Length=Ray.Size();
    double Free=Length;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(VisitorCamera),false,this);
    Params.AddIgnoredActor(Crowd);
    FHitResult Hit;
    if(Length>1.&&GetWorld()->SweepSingleByChannel(Hit,Origin,Goal,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(Close>.0?11.5f:21.5f),Params))
    {
        Free=FMath::Max(0.,double(Hit.Distance)-1.);
        if(Far&&Close==0.)++Obstructions;
    }
    // Test the sightline to the centre as well. A column that misses the
    // target ray can still be immediately in front of the lens.
    if(Far&&Close<.01&&Length>1.)
    {
        const FVector ViewEnd=Origin+Ray*(Free/Length);
        for(double Sign:{-1.,1.})
        {
            FHitResult Edge;
            const FVector Probe=ViewEnd+Across*(Sign*29.);
            if(GetWorld()->SweepSingleByChannel(Edge,Origin,Probe,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(13.),Params))
                Free=FMath::Min(Free,FMath::Max(0.,double(Edge.Distance)-5.));
        }
    }
    // Retract immediately. Let the camera recover gently beyond the door.
    if(bResetCamera||Close>.0||Free<Arm)Arm=Free;
    else Arm=FMath::FInterpTo(Arm,float(Free),FMath::Min(.1f,Dt),7.9f);
    if(Far&&Close==0.)ShortestArm=FMath::Min(ShortestArm,double(Arm));
    Out.Location=Origin+Ray.GetSafeNormal()*Arm;
    if(!Far&&Close==0.)Out.Location=Eye;
    const bool Near=Arm<(bBody?93.f:113.f);
    if(Far&&Near&&Close==0.)Out.Location=FMath::Lerp(Eye,Out.Location,FMath::SmoothStep(10.,125.,double(Arm)));
    bBody=(Far&&!Near)||(Close>.24&&Arm>21.)||T.Grip>.05f;
    Crowd->ShowTraveller(bBody);
    bResetCamera=false;
}
void AVisitor::PoseVisitor(ADistrictMode* Mode,float Dt,float Delta,bool Grounded)
{
    const auto* Crowd=Mode->Pedestrians.Get();
    const auto& T=Mode->Trade;
    Feet=GetActorLocation()-FVector(0.,0.,GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2.05f);
    const float Speed=Delta/FMath::Max(.0001f,Dt);
    const float Want=Grounded&&Speed>2.5f?FMath::Clamp(Speed/92.f,0.f,1.f):0.f;
    Walking=FMath::FInterpConstantTo(Walking,Want,Dt,6.f);
    Running=FMath::FInterpConstantTo(Running,FMath::SmoothStep(212.f,365.f,Speed),Dt,5.2f);
    Breath=FMath::Frac(Breath+Dt/5.8f);
    auto Velocity=GetVelocity();
    const float Aim=GetControlRotation().Yaw;
    float Target=Yaw;
    if(!bShoulder||bFocus||bResetCamera)Target=Aim;
    else if(Velocity.SizeSquared2D()>49.)Target=Velocity.Rotation().Yaw;
    if(T.Selling()||T.State==ETrade::Waiting)Target=T.Facing.Yaw;
    if(bResetCamera||!bShoulder||T.State==ETrade::Exchange)Yaw=Target;
    else Yaw+=FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw,Target),-489.f*Dt,489.f*Dt);
    if(!Grounded||Delta<.01f||Delta>=64.f)return;
    const float Walk=Crowd?Crowd->WalkingStride():136.5f;
    const float Stride=Walk*FMath::Lerp(1.f,2.54f/1.38f,Running);
    const float Before=Gait;
    Gait=FMath::Frac(Before+Delta/Stride);
    // Exactly one cue as each boot meets the ground. The same phase drives
    // the walk and run, even in eye view or during a change in pace.
    if((Gait<Before||((Before<.5f)&&(Gait>=.5f)))&&Speed>14.f)
        Mode->RecordFootstep(this,Speed);
}
void ADistrictMode::RecordFootstep(AVisitor* V,float Speed)
{
    Acoustics->Foot(V->GetActorLocation(),Speed,StepCount++);
}

float APassers::WalkingStride() const
{
    return HasVisitor()?Rigs[Traveller.Costume].Stride:136.5f;
}
void APassers::ShowTraveller(bool Show)
{
    if(auto* Body=Traveller.Body.Get())
    {
        if(bVisitorVisible!=Show)Body->SetVisibility(Show);
        bVisitorVisible=Show;
    }
}

void APassers::PlayVisitor(AVisitor* Pawn,ADistrictMode* Mode,float Dt)
{
    const auto& T=Mode->Trade;
    const bool Wanted=(Pawn->bShoulder&&!Pawn->bFocus)||T.Close>.0f;
    if(!Wanted){ShowTraveller(false);return;}
    const auto& Rig=Rigs[Traveller.Costume];
    Traveller.Location=Pawn->Feet;
    Traveller.Heading=Pawn->Yaw;
    if(!Traveller.Body.IsValid())
    {
        SpawnFigure(Traveller);
        bVisitorVisible=true;
        if(auto* Figure=Traveller.Body.Get())
        {
            Figure->SetForcedLOD(1);
            Figure->SetBoundsScale(1.63f);
            Figure->UpdateLODStatus();
        }
    }
    auto* Figure=Traveller.Body.Get();
    if(!Figure||Figure->BoneSpaceTransforms.Num()!=Rig.Joints)return;
    if(Pawn->bBody||T.Grip>.01f)ShowTraveller(true);
    FVector Base=Pawn->Feet;
    // Follow the actual counter datum through the handoff. Character
    // movement intentionally floats the capsule a few mm over the floor.
    if(T.Engage>.0f&&Neighbours.IsValidIndex(Seller))
    {
        const auto& N=Neighbours[Seller];
        Base.Z=FMath::Lerp(Base.Z,N.Base.Z,double(T.Engage));
        // The two rigs have a few mm of intentional bind-pose root offset.
        if(T.State==ETrade::Exchange||T.State==ETrade::Receive)
        {
            const auto& Other=Rigs[N.Costume];
            const FRotator CounterAxis(0.,N.Heading-90.,0.);
            const FRotator CustomerAxis(0.,Pawn->Yaw-90.,0.);
            Base=N.Base+N.Facing*121.+CounterAxis.RotateVector(FVector(Other.Idle.Frames[0].GetTranslation()))
                                      -CustomerAxis.RotateVector(FVector(Rig.Offer.Frames[0].GetTranslation()));
        }
    }
    const FTransform Carrier(FRotator(0.,Pawn->Yaw-90.,0.),Base);
    Figure->SetWorldTransform(Carrier);
    for(int32 I=0;I<Rig.Joints;++I)
    {
        FTransform3f Pose=Rig.Idle.At(Pawn->Breath,Rig.Joints,I);
        if(Pawn->Walking>.001f)
        {
            FTransform3f Gait=Rig.Walk.At(Pawn->Gait,Rig.Joints,I);
            if(Pawn->Running>.0f)Gait.BlendWith(Rig.Talk.At(Pawn->Gait,Rig.Joints,I),Pawn->Running);
            Pose.BlendWith(Gait,Pawn->Walking);
        }
        if(T.Engage>.0f)
        {
            const auto Offer=Rig.Offer.At(T.Phase,Rig.Joints,I);
            Pose.BlendWith(Offer,T.Engage);
        }
        if(T.Grip>0.f)
        {
            const float Key=(T.Tilt+1.f)*.5f*(1.f-1.f/float(Rig.Examine.Keys));
            auto Hold=Rig.Examine.At(Key,Rig.Joints,I);
            if(T.Hold!=0.f&&Rig.SetDown.Keys>1)
            {
                const float Carry=(1.f-T.Hold)*.5f*(1.f-1.f/float(Rig.SetDown.Keys));
                const auto Arms=Rig.SetDown.At(Carry,Rig.Joints,I);
                Hold.BlendWith(Arms,FMath::Clamp(FMath::Abs(T.Hold)*4.f,0.f,1.f));
            }
            Pose.BlendWith(Hold,T.Engage>0.f?T.Grip:FMath::Min(1.f,2.24f*T.Grip));
            if(I==Rig.Held)
            {
                if(T.Engage==0.f)Pose=Hold;
                const FQuat4f Spin(FVector3f::UpVector,FMath::DegreesToRadians(T.Turn));
                Pose.SetRotation(Pose.GetRotation()*Spin);
            }
        }
        if(I==Rig.Held)
        {
            if(!T.bBread||(T.Grip<=.03f&&T.Engage<=.03f))Pose.SetScale3D(FVector3f(.0001f));
            if(T.State==ETrade::Exchange&&T.Phase>.34f&&T.Phase<.409f&&Neighbours.IsValidIndex(Seller))
            {
                const auto& N=Neighbours[Seller];
                const auto& Other=Rigs[N.Costume];
                const FTransform Stall(FRotator(0.,N.Heading-90.,0.),N.Location);
                const auto WorldA=Stall.TransformPosition(FVector(Other.Idle.Frames[0].GetTranslation()+Other.Idle.At(N.Rest,Other.Joints,Other.Loaf).GetTranslation()));
                const auto WorldB=Carrier.TransformPosition(FVector(Rig.Offer.Frames[0].GetTranslation()+Pose.GetTranslation()));
                HandoffGap=FMath::Max(HandoffGap,float(FVector::Dist(WorldA,WorldB)));
            }
        }
        // The lens sits just ahead of the eyes while studying the loaf.
        // Cull the head locally to avoid seeing the inside of the face.
        if(I==Rig.Neck&&T.Grip>.79f)Pose.SetScale3D(FVector3f(.0001f));
        Figure->BoneSpaceTransforms[I]=FTransform(Pose);
    }
    Figure->RefreshBoneTransforms();
}

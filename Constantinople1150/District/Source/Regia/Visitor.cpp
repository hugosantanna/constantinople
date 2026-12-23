#include "DistrictMode.h"
#include "HillInterior.h"
#include "PauseMenu.h"
#include "Yard.h"
#include "Riding.h"
#include "Passers.h"
#include "StreetKit.h"
#include "WaterfrontSkin.h"
#include "RegiaProps.h"
#include "Acoustics.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "Engine/SkeletalMesh.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"

// The pawn capsule blocks feet. Keep the lens away from faces as well,
// including when a customer crosses behind the player in a tight space.
double APassers::ClearCamera(const FVector& Pivot,const FVector& Target,double MaxReach) const
{
    const FVector Axis=(Target-Pivot).GetSafeNormal();
    const double H=Axis.SizeSquared2D();
    if(H<.01)return MaxReach;
    for(const FNeighbour& N:Neighbours)
    {
        if(!N.bVisible||FVector::DistSquared2D(N.Location,Pivot)>FMath::Square(MaxReach+53.))continue;
        const FVector Delta=(N.bSeated?N.Location+N.Facing*10.:N.Location)-Pivot;
        const double At=(Delta.X*Axis.X+Delta.Y*Axis.Y)/H;
        if(At<=0.||At>MaxReach+48.)continue;
        const double Height=Axis.Z*At-Delta.Z;
        const double Top=N.bSeated?150.:N.Expression>=3?154.:194.;
        if(Height>Top*N.Scale||Height<-15.)continue;
        const double Width=N.bSeated&&Height<74.?67.:Height<(Top-52.)*N.Scale?36.:29.;
        const double Clear=FMath::Square(Width)-(Delta-Axis*At).SizeSquared2D();
        if(Clear>0.)MaxReach=FMath::Min(MaxReach,FMath::Max(0.,At-FMath::Sqrt(Clear/H)));
    }
    return MaxReach;
}

void AVisitor::CalcCamera(float Dt,FMinimalViewInfo& Out)
{
    Sight->GetCameraView(Dt,Out);
    const auto* Mode=GetWorld()->GetAuthGameMode<ADistrictMode>();
    if(!Mode)return;
    if(Mode->Ride&&Mode->Ride->Camera(Out))return;
    if(Mode->Yard&&Mode->Yard->Camera(Out))return;
    if(Mode->GalataIndex>=0)
    {
        Out.Location=Mode->GalataEye;
        Out.Rotation=Mode->GalataFacing;
        Out.FOV=Mode->GalataFov;
        return;
    }
    if(Mode->bFlying)
    {
        Out.Location=Mode->FlyEye;
        Out.Rotation=Mode->FlyFacing;
        Out.FOV=Mode->FlyFov;
        return;
    }
    auto* Crowd=Mode->Pedestrians.Get();
    const auto& T=Mode->Trade;
    const FRotator R=GetControlRotation().GetNormalized();
    const FVector Eye=GetActorLocation()+FVector(0.,0.,80.);
    Out.Rotation=R;
    Out.Location=Eye;
    if(!Crowd||!Crowd->HasVisitor())return;
    if(Mode->bInspect&&Mode->ReviewDirectory().EndsWith(TEXT("/TravellerStudy"))&&bShoulder)
    {
        // A fixed lens in the Tribunal. The route turns the actor in the
        // same light, then widens the view to the clasp, hem and boots.
        const bool Full=Out.FOV>64.f;
        const bool Coat=Out.FOV>37.f;
        const FVector Aim=Feet+FVector(3.,0.,Full?85.:Coat?137.:155.);
        const double Reach=Full?278.:Coat?154.:149.;
        Out.Location=Aim+FRotator(0.,4.,0.).Vector()*Reach+FVector(0.,0.,Full?41.:5.);
        Out.Rotation=(Aim-Out.Location).Rotation();
        Arm=float(Reach);
        bBody=true;
        bResetCamera=false;
        Crowd->ShowTraveller(true);
        return;
    }
    if(Mode->bInspect&&Mode->ReviewDirectory().EndsWith(TEXT("/TravellerStreet"))&&bShoulder)
    {
        // Review the same face at a longer focal length in direct morning
        // light, then step to conversational distance and back to the hem.
        const bool Full=Out.FOV>51.f;
        const bool Talk=Out.FOV>42.f&&!Full;
        const bool Waist=Out.FOV>28.f&&!Talk&&!Full;
        const double Reach=Full?389.:Talk?138.:Waist?271.:245.;
        const double Height=Full?86.:Talk?142.:Waist?132.:Out.FOV>21.f?149.:155.;
        const auto Facing=FRotator(0.,Yaw,0.).Vector();
        const FVector Aim=Feet+Facing*(Full?1.:7.)+FVector(0.,0.,Height);
        Out.Location=Aim+FRotator(0.,7.,0.).Vector()*Reach+FVector(0.,0.,Full?53.:Talk?16.:Waist?24.:4.);
        Out.Rotation=(Aim-Out.Location).Rotation();
        auto& Lens=Out.PostProcessSettings;
        Lens.bOverride_DepthOfFieldFstop=true;
        Lens.DepthOfFieldFstop=Full?5.6f:Talk?3.5f:Waist?4.5f:8.f;
        Lens.bOverride_DepthOfFieldFocalDistance=true;
        Lens.DepthOfFieldFocalDistance=float(Reach-6.);
        Out.PostProcessBlendWeight=1.f;
        Arm=float(Reach);
        bBody=true;
        bResetCamera=false;
        Crowd->ShowTraveller(true);
        return;
    }
    // One continuous sweep covers the shoulder offset as well as the
    // extension. The proxy never sits behind a wall, even on a turn.
    const FRotator Flat(0.,R.Yaw,0.);
    const FVector Across=FRotationMatrix(Flat).GetUnitAxis(EAxis::Y);
    const bool Far=bShoulder&&!bFocus;
    const double Close=FMath::Clamp(double(T.Close),0.,1.);
    using S=FLightStudy;
    const float Response=Mode->LightValue(S::PitchLag);
    const double CarryWeight=Far?FMath::SmoothStep(0.f,1.f,CarryView):0.;
    const double Reach=Far?FMath::Lerp(double(Mode->LightValue(S::Arm))+12.*Running,109.,CarryWeight):0.;
    const double SideGoal=Far?FMath::Lerp(double(Mode->LightValue(S::Across)),102.,CarryWeight):0.;
    const double Phase=Gait*UE_DOUBLE_TWO_PI;
    const double Swing=Mode->LightValue(S::Drift)*Walking*(.85+Running*.71);
    const double Up=Eye.Z+(Far?Mode->LightValue(S::Height)-170.:0.)+12.*CarryWeight;
    // Smooth out individual stair risers while leaving free look responsive.
    if(bResetCamera||!Far||Close>.01||FMath::Abs(SmoothHeight-Up)>44.)SmoothHeight=float(Up);
    else SmoothHeight=FMath::FInterpTo(SmoothHeight,float(Up),FMath::Min(.08f,Dt),13.f);
    const double Turn=FMath::Clamp((Arm-93.)/125.,0.,1.);
    const double Ease=bResetCamera?1.:Turn;
    const FVector Origin=Far?FVector(Eye.X,Eye.Y,SmoothHeight-.58*Swing*FMath::Cos(2.*Phase)):Eye;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(VisitorCamera),false,this);
    Params.AddIgnoredActor(Crowd);
    const FVector Stem=Origin-R.Vector()*Reach;
    auto Space=[&](const FVector& Aim,double Radius)
    {
        double Max=(Aim-Origin).Size();
        FHitResult Hit;
        if(Max>1.&&GetWorld()->SweepSingleByChannel(Hit,Origin,Aim,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(float(Radius)),Params))
            Max=FMath::Max(0.,double(Hit.Distance)-2.);
        if(Far&&Close<.02)Max=Crowd->ClearCamera(Origin,Aim,Max);
        return Max;
    };
    double Desired=SideGoal+Swing*1.3*FMath::Sin(Phase);
    if(Far&&Close==0.)
    {
        // Look ahead at the space beside the preferred shoulder. Reduce
        // the lateral distance first if a column covers just that side.
        const double Primary=Space(Stem+Across*Desired,29.);
        const double Centre=Primary<Reach-8.?Space(Stem,27.):0.;
        if(Centre>Primary+23.)
        {
            const double Half=Space(Stem+Across*(Desired*.5),26.);
            Desired*=Half>Centre-21.?.5:0.;
            ++WallSwitches;
        }
    }
    if(bResetCamera||!Far)Lateral=float(Desired);
    else Lateral=FMath::FInterpTo(Lateral,float(Desired),Dt,Response+3.5f);
    FVector Goal=Stem+Across*Lateral;
    if(Far)
    {
        Out.Rotation.Pitch+=Mode->LightValue(S::CameraTilt)*Ease;
        Out.FOV+=Mode->LightValue(S::RunWide)*Running;
    }
    // Bring the lens beside the head to see the two hands at the counter.
    // After delivery the same shot follows the bread up towards the light.
    if(Close>.0)
    {
        // Keep the same side of a post as we start a transaction. The
        // sweep radius shrinks for the close-up, but a suddenly unobstructed
        // ray must not send the lens backwards before it moves in.
        if(LastClose<=0.f)ApproachLength=Arm;
        if(Far&&ApproachLength>0.f)
            Goal=Origin+(Goal-Origin).GetClampedToMaxSize(ApproachLength);
        const double S=T.Grip;
        const double H=FMath::DegreesToRadians(double(Yaw));
        const FVector Forward(FMath::Cos(H),FMath::Sin(H),0.);
        const FVector Side(-Forward.Y,Forward.X,0.);
        const double Hello=T.LookUp();
        const double Trade=T.Selling()?(1.-S):0.;
        const FVector Station=Feet+FVector(0.,0.,169.+1.75*S)+Forward*(8.+5.5*S-5.*Trade)+Side*(39.-37.*S);
        const FVector Subject=Feet+FVector(0.,0.,132.-4.2*S+4.9*Trade+14.8*Hello)
            +Forward*(77.-32.7*S+3.4*Trade+20.5*Hello);
        Goal=FMath::Lerp(Goal,Station,Close);
        Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),(Subject-Station).Rotation().Quaternion(),Close).Rotator();
    }
    const FVector Ray=Goal-Origin;
    const double Length=Ray.Size();
    const double Free=Space(Goal,Close>.0?11.5:24.);
    if(Far&&Close==0.&&Free+.5<Length)++Obstructions;
    // A glancing hit shrinks the safe radius very suddenly. Follow two
    // future sight lines, including the pivot translation during the turn.
    // The short hard sweep always wins, including on a rapid reversal.
    double Want=Free;
    const bool CanLead=Far&&Close==0.&&Length>95.;
    if(CanLead)
    {
        FHitResult Ahead;
        if(GetWorld()->SweepSingleByChannel(Ahead,Origin,Goal,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(43.f),Params)
            &&!Ahead.bStartPenetrating)
            Want=FMath::Min(Free,FMath::Max(Free-55.,double(Ahead.Distance)));
        if(bHadReach&&!bResetCamera&&Dt>.0001f)
        {
            const FVector Slide=((Origin-PreviousPivot)/Dt).GetClampedToMaxSize(343.);
            const FVector Pan=((Ray-PreviousStem)/Dt).GetClampedToMaxSize(472.);
            if(Slide.SizeSquared()+Pan.SizeSquared()>196.)
            {
                for(const double Lead:{.112,.248})
                {
                    const FVector Start=Origin+Slide*Lead;
                    const FVector End=Start+(Ray+Pan*Lead).GetSafeNormal()*Length;
                    double Front=Crowd->ClearCamera(Start,End,Length);
                    if(GetWorld()->SweepSingleByChannel(Ahead,Start,End,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(30.f),Params)&&!Ahead.bStartPenetrating)
                        Front=FMath::Min(Front,double(Ahead.Distance));
                    Want=FMath::Min(Want,Front+Lead*166.);
                }
            }
        }
    }
    PreviousPivot=Origin;PreviousStem=Ray;bHadReach=CanLead;
    if(bResetCamera||Close>.0||!Far)Arm=float(Want);
    else
    {
        const float Interval=FMath::Min(.1f,Dt);
        const float Soft=FMath::FInterpTo(Arm,float(Want),Interval,Want<Arm?Response+7.3f:Response);
        Arm=FMath::Min(float(Free),FMath::Max(Arm-Interval*438.f,Soft));
    }
    if(Far&&Close==0.)
    {
        ++ChaseFrames;
        ShortestArm=FMath::Min(ShortestArm,double(Arm));
        if(!bResetCamera)
        {
            if(Mode->bInspect&&PreviousArm-Arm>16.f)
                UE_LOG(LogTemp,Display,TEXT("REGIA lens %.2f at %s yaw %.2f range %.2f to %.2f lateral %.2f hard %.2f"),GetWorld()->GetTimeSeconds(),*Origin.ToString(),R.Yaw,PreviousArm,Arm,Lateral,Free);
            CameraSnap=FMath::Max(CameraSnap,PreviousArm-Arm);
        }
    }
    PreviousArm=Arm;
    Out.Location=Origin+Ray.GetSafeNormal()*Arm;
    if(!Far&&Close==0.)Out.Location=Eye;
    const bool Near=Arm<(bBody?67.f:82.f);
    if(Far&&Close==0.)
    {
        const double Fraction=FMath::SmoothStep(4.,81.,double(Arm));
        if(Near)++EyeFrames;
        Out.Location=FMath::Lerp(Eye,Out.Location,Fraction);
        // Keep the hero's head out of the centre at arm's length.
        Out.Rotation.Yaw+=(SideGoal<0.?-1.:1.)*5.7*(1.-Turn)*Fraction;
    }
    if(!bResetCamera&&(LastClose>0.f||Close>0.))
    {
        const float Step=FVector::Dist(LastLens,Out.Location);
        if(Step>25.f&&Mode->bInspect)
            UE_LOG(LogTemp,Display,TEXT("REGIA counter camera step=%.2f phase=%d close=%.2f from=%.2f arm=%.1f"),Step,int(T.State),Close,LastClose,Arm);
        MaxEngageStep=FMath::Max(MaxEngageStep,Step);
    }
    LastClose=Close;
    LastLens=Out.Location;
    bBody=(Far&&!Near)||(Close>.24&&Arm>21.)||T.Grip>.05f;
    if(Mode->RelicView>0.f)
    {
        const float Blend=FMath::SmoothStep(0.f,1.f,Mode->RelicView);
        // A fixed view over the cloth avoids the hanging crowns. Frame the
        // relic left of the caption. Retain the user's own lens and aim.
        const FVector Station(3315.,28.,192.);
        FRotator Aim=(ADistrictMode::RelicFocus()-Station).Rotation();
        Aim.Yaw+=FMath::RadiansToDegrees(FMath::Atan(.265f*FMath::Tan(FMath::DegreesToRadians(34.f))));
        Out.Location=FMath::Lerp(Out.Location,Station,double(Blend));
        Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),Aim.Quaternion(),Blend).Rotator();
        Out.FOV=FMath::Lerp(Out.FOV,68.f,Blend);
        if(Blend>.04f)bBody=false;
    }
    if(CarryView>0.f&&!Mode->bFlying&&Close==0.&&Mode->RelicView<=0.f)
    {
        // Sit high enough above the wrists to see the rim of the vessel.
        // Clamp pitch as the player looks up to throw or down to drop.
        const double Bias=FMath::SmoothStep(0.f,1.f,CarryView);
        if(Far&&!Near)
        {
            const FVector Target=Feet+FRotator(0.,R.Yaw,0.).Vector()*52.+FVector(0.,0.,147.);
            const FRotator Framing=(Target-Out.Location).Rotation();
            Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),Framing.Quaternion(),.765*Bias).Rotator();
        }
        else
        {
            const double Pitch=FMath::Clamp(double(R.Pitch),-68.,65.);
            Out.Rotation.Pitch=FMath::Lerp(double(Out.Rotation.Pitch),-30.+Pitch*.423,Bias);
            bBody=true;
        }
    }
    // Frame the resident beyond the title column without moving the
    // camera through a wall or changing the player's aim or field of view.
    if(Mode->PauseMenu&&Mode->PauseMenu->Open&&Mode->PauseMenu->View.Opening&&Far&&!Near)
    {
        int32 Width=0,Height=0;
        if(auto* Local=Cast<APlayerController>(GetController()))Local->GetViewportSize(Width,Height);
        // The action column occupies more of a portrait viewport. Shift
        // the optical centre further so the shoulders clear the choices.
        const double Aspect=Height>0?double(Width)/Height:16./9.;
        Out.OffCenterProjectionOffset.X=-.64-FMath::Clamp((1.4-Aspect)*.92,0.,.48);
    }
    // The torch and the bread can keep the arms visible in eye view.
    // Cull the loose pieces on the same frame that the lens comes close.
    Crowd->ShowTraveller(bBody||Crowd->TorchInHand(),Far&&!Near&&T.Grip<=.01f);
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
    const bool HasWare=Mode->Market.IsValid()&&Mode->Market->Holding();
    CarryView=FMath::FInterpConstantTo(CarryView,HasWare?1.f:0.f,FMath::Min(.065f,Dt),HasWare?2.85f:2.57f);
    float Target=Yaw;
    if(!bShoulder||bFocus||bResetCamera)Target=Aim;
    else if(Velocity.SizeSquared2D()>49.)Target=Velocity.Rotation().Yaw;
    if(HasWare)Target=Aim;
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
void APassers::ShowTraveller(bool Show,bool OutfitView)
{
    if(StreetKit&&(!Show||!OutfitView))StreetKit->Hide();
    if(!Show&&Traveller.Portrait.IsValid())RemovePortrait(Traveller);
    if(auto* Body=Traveller.Body.Get())
    {
        if(bVisitorVisible!=Show)
        {
            Body->SetVisibility(Show);
            UWaterfrontSkin::Show(*Body,Show);
            if(TravellerBounce)TravellerBounce->SetVisibility(Show);
        }
        bVisitorVisible=Show;
    }
}

// A very broad portrait fill on a separate lighting channel. It adds diffuse
// return from the pavement to wool and leather without casting a travelling
// pool of light on the marble, the crowd or the volumetric fog.
void APassers::BounceOnWool(AVisitor* Pawn,ADistrictMode* Mode,float Dt)
{
    if(!TravellerBounce)return;
    const FVector X=FRotator(0.,Pawn->Yaw,0.).Vector();
    const FVector Y=FVector::CrossProduct(FVector::UpVector,X);
    FVector Where=Pawn->Feet-X*148.-Y*66.+FVector(0.,0.,161.);
    double Front=0.;
    if(TravellerLook.bRequested)
    {
        // The fill stays on the camera side during an orbit. Keep the
        // radius fixed so it cannot cross the face and flash on a turn.
        const auto* PC=Cast<APlayerController>(Pawn->GetController());
        if(PC&&PC->PlayerCameraManager)
        {
            const auto Eye=(PC->PlayerCameraManager->GetCameraLocation()-Pawn->Feet).GetSafeNormal2D();
            if(!Eye.IsNearlyZero())
            {
                const auto Side=FVector::CrossProduct(FVector::UpVector,Eye);
                Where=Pawn->Feet+Eye*148.+Side*66.+FVector(0.,0.,161.);
                Front=FMath::Max(0.,FVector::DotProduct(Eye,X));
            }
        }
    }
    const float Day=Mode->LightValue(FLightStudy::Energy);
    const float Target=Mode->bNight?.093f:FMath::Clamp(Day*float(.106+.042*Front),.14f,4.5f);
    BouncePower=FMath::FInterpTo(BouncePower,Target,Dt,5.8f);
    TravellerBounce->SetWorldLocation(Where);
    TravellerBounce->SetIntensity(BouncePower);
}
void APassers::PlayVisitor(AVisitor* Pawn,ADistrictMode* Mode,float Dt)
{
    const auto& T=Mode->Trade;
    const bool Held=Mode->Market.IsValid()&&Mode->Market->Carried(CarryCenter,CarryExtent,CarryFacing);
    if(Held)CarryKind=Mode->Market->Subject()->Key;
    CarryBlend=FMath::FInterpConstantTo(CarryBlend,Held?1.f:0.f,FMath::Min(.06f,Dt),Held?4.2f:4.8f);
    const bool Carry=CarryBlend>0.f&&T.Grip==0.f&&T.Engage==0.f&&!Mode->bFlying;
    if(Mode->Ride&&Mode->Ride->OnBoat())
    {
        Traveller.StreetMotion.Reset();
        Wool.ready=false;
        Extinguish(Traveller);
        ShowTraveller(false);
        return;
    }
    const bool Seated=Mode->Ride&&Mode->Ride->InSaddle();
    const bool Lit=!Seated&&TorchMesh&&Mode->WantsTorch()&&!Mode->AerialCrowd()&&!Held&&!Carry&&
        Mode->RelicView<=.05f&&!T.Active()&&T.Grip<=0.f&&T.Engage<=0.f;
    const bool ViewingStones=Lit&&Mode->RoomVisit&&Mode->RoomVisit->AtCarving(*Pawn);
    TorchAside=Lit?FMath::FInterpConstantTo(TorchAside,ViewingStones?1.f:0.f,Dt,2.95f):0.f;
    if(!Lit)Extinguish(Traveller);
    const bool Wanted=Mode->RelicView>.05f?false:Mode->bFlying?
        FVector::DistSquared(Mode->FlyEye,Pawn->GetActorLocation()+FVector(0,0,48.))>FMath::Square(78.):
        (Pawn->bShoulder&&!Pawn->bFocus)||T.Close>.0f||Carry||Lit;
    if(!Wanted){Wool.ready=false;ShowTraveller(false);return;}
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
            Figure->SetLightingChannels(true,true,false);
            TravellerBounce=NewObject<UPointLightComponent>(this);
            TravellerBounce->SetMobility(EComponentMobility::Movable);
            TravellerBounce->SetLightingChannels(false,true,false);
            TravellerBounce->SetCastShadows(false);
            TravellerBounce->SetIntensityUnits(ELightUnits::Candelas);
            TravellerBounce->SetAttenuationRadius(339.f);
            TravellerBounce->SetSourceRadius(57.f);
            TravellerBounce->SetSoftSourceRadius(92.f);
            TravellerBounce->SetSpecularScale(TravellerLook.bRequested?.162f:.057f);
            TravellerBounce->SetIndirectLightingIntensity(0.f);
            TravellerBounce->SetVolumetricScatteringIntensity(0.f);
            TravellerBounce->SetLightColor(FLinearColor(.824f,.894f,1.f),false);
            TravellerBounce->SetIntensity(0.f);
            TravellerBounce->RegisterComponent();
            Figure->UpdateLODStatus();
        }
    }
    auto* Figure=Traveller.Body.Get();
    if(!Figure||Figure->BoneSpaceTransforms.Num()!=Rig.Joints)
    {
        if(StreetKit)StreetKit->Hide();
        return;
    }
    if(Mode->bFlying||Pawn->bBody||T.Grip>.01f||Carry||Lit)ShowTraveller(true);
    BounceOnWool(Pawn,Mode,Dt);
    FVector Base=Pawn->Feet;
    // Follow the actual counter datum through the handoff. Character
    // movement intentionally floats the capsule a few mm over the floor.
    if(T.Engage>.0f&&Neighbours.IsValidIndex(Seller))
    {
        const auto& N=Neighbours[Seller];
        Base.Z=FMath::Lerp(Base.Z,N.Base.Z,double(T.Engage));
        // Both prop tracks already subtract their own bind root. Meet
        // at the same positions as the two baskets, in centimetres.
        if(T.State==ETrade::Exchange||T.State==ETrade::Receive)
            Base=N.Base+N.Facing*121.;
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
                const float SetDownTime=(1.f-T.Hold)*.5f*(1.f-1.f/float(Rig.SetDown.Keys));
                const auto Arms=Rig.SetDown.At(SetDownTime,Rig.Joints,I);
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
    if(!Seated&&!bStudy&&Pawn->bShoulder&&Pawn->bBody&&!Pawn->bFocus&&!Mode->bFlying&&!Lit&&!Carry&&!Held&&
       !T.Active()&&T.Close<=0.f&&T.Grip<=0.f&&T.Engage<=0.f&&Pawn->GetCharacterMovement()->IsMovingOnGround())
    {
        const auto Aim=Pawn->GetControlRotation().GetNormalized();
        const float Delta=FMath::FindDeltaAngleDegrees(Pawn->Yaw,float(Aim.Yaw));
        const float Attend=1.f-FMath::SmoothStep(76.f,132.f,FMath::Abs(Delta));
        const float Look=FMath::Clamp(Delta,-55.f,55.f)*Attend;
        const float Pitch=FMath::Clamp(float(Aim.Pitch),-29.f,25.f)*Attend;
        Traveller.StreetMotion.Pose(Figure->BoneSpaceTransforms,Carrier,Time,Pawn->Yaw,
                                   Pawn->Gait,Pawn->Walking,Pawn->Running,1.f,Look,Pitch);
    }
    else Traveller.StreetMotion.Reset();
    if(Carry)PoseCarry(Figure,Rig,Carrier,Pawn,Held);
    if(Lit)
    {
        Traveller.Walk=Pawn->Gait;
        Traveller.WalkAlpha=Pawn->Walking;
        CarryTorch(Traveller,true,Dt);
        if(!Pawn->bShoulder||Pawn->bFocus||Pawn->Arm<82.f)
            Figure->BoneSpaceTransforms[Rig.Neck].SetScale3D(FVector(.0001));
    }
    if(Seated)Mode->Ride->Seat(*Figure);
    Drape(Figure,Carrier,Rig,Dt,Pawn->Running);
    Figure->RefreshBoneTransforms();
    const bool bFreeHand=!Seated&&!Lit&&!Held&&!Carry&&!T.Active()&&T.Grip<=0.f&&T.Engage<=0.f;
    UWaterfrontSkin::Fit(*Figure,Seated?0.f:Pawn->Walking*(1.f-T.Engage),bFreeHand);
    if(TravellerLook.bRequested)
    {
        // Eye view can keep both arms active. Honour the same neck cull
        // used by the torch and meal poses, including camera transitions.
        const bool Head=bVisitorVisible&&Figure->BoneSpaceTransforms.IsValidIndex(Rig.Neck)&&
            Figure->BoneSpaceTransforms[Rig.Neck].GetScale3D().Z>.5;
        const float Range=Mode->bFlying?float(FVector::Dist(Mode->FlyEye,Figure->GetSocketLocation(TEXT("head")))):
            Pawn->Arm;
        PortraitRange(Traveller,Head,Range,Range);
        if(Traveller.Portrait.IsValid())PosePortrait(Traveller);
    }
    // Read the final pose, including the visitor's carry and torch adjustments.
    // A normal walk with no selected identity keeps the original silhouette.
    if(Mode->StreetGear.IsEmpty())
    {
        if(StreetKit){StreetKit->Release();StreetKit.Reset();}
    }
    else if(!GUsingNullRHI&&bVisitorVisible&&!Mode->bFlying&&Pawn->bShoulder&&!Pawn->bFocus&&
        Pawn->Arm>=(Lit?82.f:67.f)&&T.Grip<=.01f)
    {
        if(!StreetKit)StreetKit=MakeShared<FStreetKit>();
        StreetKit->Fit(*this,*Figure,Mode->StreetGear,Pawn->Arm);
    }
    else if(StreetKit)StreetKit->Hide();
}

// Carry the actor's previous motion through a local metric cloth grid.
// Collision uses the current blended skeleton, including the loaf exchange.
void APassers::Drape(UPoseableMeshComponent* Figure,const FTransform& Carrier,
                    const FRegiaRig& Rig,float Dt,float Run)
{
    using namespace RegiaCloth;
    if(Rig.WoolStart==INDEX_NONE)return;
    const auto& Skeleton=Models[Traveller.Costume]->GetRefSkeleton();
    const auto& Local=Figure->BoneSpaceTransforms;
    TArray<FTransform,TInlineAllocator<256>> Joints;
    Joints.AddUninitialized(Rig.Joints);
    Joints[0]=Local[0];
    for(int32 I=1;I<Rig.Joints;++I)
        Joints[I]=Local[I]*Joints[Skeleton.GetParentIndex(I)];
    auto Vector=[](FVector V){return Point{float(V.X),float(V.Y),float(V.Z)};};
    Point Target[Count],BodyParts[Anchors];
    for(int32 I=0;I<Count;++I)Target[I]=Vector(Joints[Rig.WoolStart+I].GetTranslation());
    for(int32 I=0;I<Anchors;++I)BodyParts[I]=Vector(Joints[Rig.WoolAnchors[I]].GetTranslation());
    const Point Shift=Vector(Carrier.InverseTransformPosition(WoolLast.GetTranslation()));
    const float Angle=FMath::DegreesToRadians(float(FMath::FindDeltaAngleDegrees(Carrier.Rotator().Yaw,WoolLast.Rotator().Yaw)));
    const FVector Roof=Carrier.GetLocation()+FVector(0,0,148.);
    if(Time>=NextRoofTest||!Wool.ready||Shift.Size2()>6400.f)
    {
        NextRoofTest=Time+.187f;
        bWoolOutside=!GetWorld()->LineTraceTestByChannel(Roof,Roof+FVector(0,0,8400.),ECC_Visibility,
            FCollisionQueryParams(SCENE_QUERY_STAT(MantleRoof),false,this));
    }
    const float Wind=FMath::Clamp(.52f+.31f*FMath::Sin(Time*1.51f)+.22f*FMath::Sin(Time*2.37f),0.f,1.f);
    const Point Gust=bWoolOutside?Vector(Carrier.InverseTransformVectorNoScale(FVector(84.,-59.,12.)*Wind)):Point{};
    // The yard rig pitches the rear folds independently of the legs.
    // Leave the street traveller's authored drape and other rigs alone.
    Point Hem[3];
    bool HasHem=Figure!=Traveller.Body.Get();
    if(HasHem)
    {
        static const FName Folds[]={TEXT("fold_3"),TEXT("fold_4"),TEXT("fold_5")};
        // Wayfarer hem centres in fold space, in centimetres. Set the
        // contact points just inside the lining in the carrier basis.
        const FVector Ends[]={{17.,-13.,-47.},{0.,-20.,-47.},{-17.,-13.,-47.}};
        for(int32 I=0;I<3;++I)
        {
            const int32 B=Skeleton.FindBoneIndex(Folds[I]);
            if(!Joints.IsValidIndex(B)){HasHem=false;break;}
            Hem[I]=Vector(Joints[B].TransformPosition(Ends[I])+FVector(0.,2.5,0.));
        }
    }
    Wool.Step(Target,BodyParts,Shift,Angle,Dt,Run,Gust,HasHem?Hem:nullptr);
    WoolLast=Carrier;
    ++WoolFrames;
    const auto* District=HasHem?nullptr:GetWorld()->GetAuthGameMode<ADistrictMode>();
    const FRide* Trip=District&&District->Ride&&District->Ride->InSaddle()?District->Ride.Get():nullptr;
    for(int32 I=0;I<Count;++I)
    {
        const Point P=Wool.pos[I];
        const int32 B=Rig.WoolStart+I;
        const FTransform& Parent=Joints[Skeleton.GetParentIndex(B)];
        const FVector Position(P.x,P.y,P.z);
        Figure->BoneSpaceTransforms[B].SetTranslation(Parent.InverseTransformPosition(
            Trip?Trip->Fold(Position,I):Position));
        WoolExcursion=FMath::Max(WoolExcursion,std::sqrt((P-Target[I]).Size2()));
    }
}

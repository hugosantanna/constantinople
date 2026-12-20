#include "HarbourWater.h"
#include "ArrivalVoyage.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace Strait
{
    struct FWave {double X,Y,K,Omega,Amplitude,Phase;};
    struct FPin {double X,Y,Z;};
    struct FBoatDesign {double Length,Beam,Draft,Mass; FPin Eye[2];};
    #include "TideModel.inl"
    static_assert(UE_ARRAY_COUNT(Craft)==4);

    FVector2D Coordinates(const FVector& P)
    {
        const double X=P.X*.01-OriginX,Y=P.Y*.01-OriginY;
        return {X*CosYaw+Y*SinYaw,Y*CosYaw-X*SinYaw};
    }

    FVector Eye(int32 I,int32 J)
    {
        const auto& E=Craft[I].Eye[J];
        return FVector(E.X,E.Y,E.Z)*100.;
    }

    // Effective density relative to brackish water. Unsealed pottery
    // floods, wicker and dry timber retain displacement, bronze sinks.
    double Density(FName Surface,FName Key,double Seconds)
    {
        if(Surface==TEXT("wood"))return Key==TEXT("Bucket")?.62:.516;
        if(Surface==TEXT("wicker"))return .32;
        if(Surface==TEXT("food"))return Key==TEXT("Fish")?1.066:Key==TEXT("Melon")?.884:.527;
        if(Surface==TEXT("clay"))return 1.28+.63*FMath::Min(Seconds,1.);
        if(Surface==TEXT("metal"))return 4.91;
        return .832+.571*FMath::Min(.384*Seconds,1.);
    }
}

void FHarbourWater::Discover(UWorld* World,UInstancedStaticMeshComponent* Spray,const TArray<FVector>& Breakers)
{
    for(TActorIterator<AStaticMeshActor> It(World);It;++It)
    {
        auto* Part=It->GetStaticMeshComponent();
        if(!Part||!Part->GetStaticMesh())continue;
        if(It->ActorHasTag(TEXT("StraitWater")))
        {
            Sea=Part->CreateDynamicMaterialInstance(0);
            Basin.Open(Sea.Get(),Spray,Breakers,FVector2D(Strait::OriginX,Strait::OriginY),
                FVector2D(Strait::CosYaw,Strait::SinYaw));
            continue;
        }
        if(Part->Mobility!=EComponentMobility::Movable)continue;
        for(int32 I=0;I<UE_ARRAY_COUNT(Boats);++I)
        {
            auto& B=Boats[I];
            if(It->ActorHasTag(FName(*FString::Printf(TEXT("Berth%d"),I))))
            {
                B.Hull=Part;
                B.Home=Part->GetComponentTransform();
                It->SetActorEnableCollision(true);
                Part->SetCanEverAffectNavigation(false);
                Part->SetGenerateOverlapEvents(false);
                Part->SetCollisionObjectType(ECC_PhysicsBody);
                Part->SetCollisionResponseToAllChannels(ECR_Ignore);
                Part->SetCollisionResponseToChannel(ECC_PhysicsBody,ECR_Block);
                Part->SetCollisionResponseToChannel(ECC_WorldStatic,ECR_Block);
                Part->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
            }
            for(int32 J=0;J<2;++J)
                if(It->ActorHasTag(FName(*FString::Printf(TEXT("PierLine%d_%d"),I,J))))
                    B.Lines[J]=Part;
        }
    }
}

bool FHarbourWater::NearWater(const FVector& At) const
{
    if(At.Z>Strait::Sea*100.+470.)return false;
    const FVector2D P=Strait::Coordinates(At);
    return FMath::Abs(P.X)<68.&&P.Y>29.48&&P.Y<126.;
}

FHarbourWater::FSample FHarbourWater::SurfaceAt(const FVector& At) const
{
    const FVector2D Target(At.X*.01,At.Y*.01);
    const FVector2D UV=Strait::Coordinates(At);
    const double Attenuation=FMath::Clamp((92.-FMath::Max(FMath::Abs(UV.X),FMath::Abs(UV.Y-44.)))/54.,0.,1.)*
        (.463+.537*FMath::Clamp((UV.Y-20.)/47.,0.,1.));
    // Solve for the undisplaced horizontal point. Evaluating the wave
    // directly at the displaced XY overestimates the trough on steep faces.
    FVector2D Chart=Target;
    FSample Result;
    for(int32 Step=0;Step<3;++Step)
    {
        FVector2D Push(0.,0.);
        Result.Height=Strait::Sea*100.;
        Result.Flow=FVector(-Strait::CosYaw*15.,-Strait::SinYaw*15.,0.);
        for(const auto& W:Strait::Waves)
        {
            const double Angle=(W.X*Chart.X+W.Y*Chart.Y)*W.K-Seconds*W.Omega+W.Phase;
            const double S=FMath::Sin(Angle)*W.Amplitude*Attenuation;
            const double C=FMath::Cos(Angle)*W.Amplitude*Attenuation;
            Push+=FVector2D(W.X,W.Y)*(.36*C);
            if(Step!=2)continue;
            Result.Height+=100.*S;
            Result.Flow+=FVector(.36*W.X*S,.36*W.Y*S,-C)*(100.*W.Omega);
        }
        if(Step!=2)Chart=Target-Push;
    }
    const FVector2D Local=Basin.Sample(UV);
    Result.Height+=100.*Local.X;
    Result.Flow.Z+=100.*Local.Y;
    return Result;
}

double FHarbourWater::Level(const FVector& P) const
{
    return SurfaceAt(P).Height;
}

bool FHarbourWater::Immerse(UStaticMeshComponent* Body,FName Surface,FName Kind,
                           float Mass,float Dt,FImmersion& State)
{
    const FVector At=Body->Bounds.Origin;
    if(!InBasin||!NearWater(At)||Dt<=0.f)
    {
        if(State.Wet)Body->SetAngularDamping(Surface==TEXT("cloth")?2.2f:.65f);
        State.Wet=false;
        return false;
    }
    if(State.Sunken)return false;
    const FSample Water=SurfaceAt(At);
    State.SurfaceOffsetCm=float(At.Z-Water.Height);
    const double Radius=FMath::Max(Body->Bounds.BoxExtent.Z,2.5);
    const double Depth=Water.Height-At.Z;
    const double Fraction=FMath::Clamp(.5+.5*Depth/Radius,0.,1.);
    const double Wet=Fraction*Fraction*(3.-2.*Fraction);
    if(Wet<=0.)
    {
        if(State.Wet)Body->SetAngularDamping(Surface==TEXT("cloth")?2.2f:.65f);
        State.Wet=false;
        return false;
    }
    // Orbital velocities fall off beneath the wave zone. A heavy object
    // that has settled on the gravel should stay asleep there.
    const double Transmission=FMath::Exp(-FMath::Max(0.,Depth-Radius)*.016);
    const FVector Delta=Water.Flow*Transmission-Body->GetPhysicsLinearVelocity();
    const double Speed=FMath::Max(Delta.Z,.25*Delta.Size());
    const bool Strike=!State.Wet&&Seconds-State.LastEntry>.72&&Speed>55.;
    if(Strike)
    {
        const double Energy=FMath::Sqrt(Mass)*Speed;
        Basin.Splash(Strait::Coordinates(At),FVector(At.X,At.Y,Water.Height),Body->GetPhysicsLinearVelocity(),
            FMath::Clamp(Energy*.00134,.144,1.67));
        ++WakeSignals;
        State.LastEntry=Seconds;
        State.Entered=true;
        ++Entries;
    }
    if(!State.Wet)Body->SetAngularDamping(3.46f);
    State.Wet=true;
    State.WetSeconds+=Dt*Wet;
    if(Depth>545.)
    {
        // Beyond visibility. Keep lost items away until the shop resets.
        Body->SetSimulatePhysics(false);
        Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Body->SetVisibility(false);
        State.Sunken=true;
        ++Sunken;
        return Strike;
    }
    // Archimedes force in cm/kg/s. Project drag onto the local water
    // velocity, with an exponential cap for frame-rate independence.
    const double Ratio=Strait::Density(Surface,Kind,State.WetSeconds);
    if(Ratio>1.&&Depth>Radius&&!Body->IsAnyRigidBodyAwake())return Strike;
    const double Gravity=FMath::Abs(Body->GetWorld()->GetGravityZ());
    auto Acceleration=[=](double Portion,const FVector& Slip)
    {
        const double Rate=Portion*(4.7+FMath::Min(10.,Slip.Size()*.013));
        return Slip*((1.-FMath::Exp(-Rate*Dt))/Dt)+FVector(0.,0.,Gravity*Portion/Ratio);
    };
    if(Ratio<1.&&Depth<Radius*1.8)
    {
        // The stock pivots sit on the counter. Use the displacement
        // envelope in local space so a tipped basket has a different
        // waterplane. The rope bail above a bucket encloses only air.
        const FTransform Frame=Body->GetComponentTransform();
        const auto Bounds=Body->GetStaticMesh()->GetBounds();
        FVector Extent=Bounds.BoxExtent;
        FVector Centre=Bounds.Origin;
        if(Kind==TEXT("Bucket"))Centre.Z=Extent.Z=15.;
        const FVector Half=Extent*.5;
        const FVector Vertical=Frame.InverseTransformVectorNoScale(FVector::UpVector).GetAbs();
        const double Reach=FMath::Max(1.4,FVector::DotProduct(Vertical,Half*Frame.GetScale3D().GetAbs()));
        for(int32 K=0;K<8;++K)
        {
            const FVector Offset(K&1?Half.X:-Half.X,K&2?Half.Y:-Half.Y,K&4?Half.Z:-Half.Z);
            const FVector Probe=Frame.TransformPosition(Centre+Offset);
            const auto Liquid=SurfaceAt(Probe);
            const double H=Liquid.Height-Probe.Z;
            const double Fill=FMath::Clamp(.5+.5*H/Reach,0.,1.);
            if(Fill<=0.)continue;
            const FVector Slip=Liquid.Flow*Transmission-Body->GetPhysicsLinearVelocityAtPoint(Probe);
            // Applying each share off centre allows the water to turn the
            // ware. The eight shares sum to full displacement when covered.
            Body->AddForceAtLocation(Acceleration(Fill,Slip)*(Mass*.125),Probe);
        }
        if(State.WetSeconds>1.25f)
        {
            if(State.RidingSamples++==0)
            {
                State.AfloatAt=At;
                State.LowWaterCm=State.HighWaterCm=At.Z;
            }
            State.LowWaterCm=FMath::Min(State.LowWaterCm,At.Z);
            State.HighWaterCm=FMath::Max(State.HighWaterCm,At.Z);
            State.AngularSpeed=FMath::Max(State.AngularSpeed,Body->GetPhysicsAngularVelocityInDegrees().Length());
            State.TravelCm=FMath::Max(State.TravelCm,FVector::Dist2D(State.AfloatAt,At));
        }
    }
    else Body->AddForce(Acceleration(Wet,Delta)*Mass);
    // Momentum opposite to buoyancy and drag excites much smaller waves
    // as the bucket bobs. Limit the reaction from tiny, fast bodies.
    if(!Strike&&Depth<Radius*1.4&&Seconds-State.LastEntry>.21)
        Basin.Disturb(Strait::Coordinates(At),FMath::Clamp(Radius*.022,.31,.73),
            FMath::Clamp(-Delta.Z*Mass*.0032,-.62,.62)*Dt,0.);
    return Strike;
}

void FHarbourWater::MoveLines(int32 Index,const FTransform& Pose)
{
    auto& B=Boats[Index];
    for(int32 J=0;J<2;++J)
    {
        auto* Line=B.Lines[J].Get();
        if(!Line)continue;
        const FVector Grip=Strait::Eye(Index,J);
        const FVector A=Line->GetComponentLocation();
        const FVector Before=B.Home.TransformPosition(Grip)-A;
        const FVector Now=Pose.TransformPosition(Grip)-A;
        // The origin is the fixed post. Rotate the curve as a whole and
        // take up the small difference in span along its catenary.
        const FQuat Swing=FQuat::FindBetweenVectors(Before,Now);
        const double Scale=Now.Length()/Before.Length();
        Line->SetWorldTransform(FTransform(Swing,A,FVector(Scale)));
        const FVector Tip=Line->GetComponentTransform().TransformPosition(Before);
        B.LineError=FMath::Max(B.LineError,FVector::Dist(Tip,A+Now));
    }
}

void FHarbourWater::AdvanceBoat(int32 Index,bool InRange,float Dt)
{
    auto& B=Boats[Index];
    auto* Hull=B.Hull.Get();
    if(!Hull)return;
    const auto& Design=Strait::Craft[Index];
    if(!InRange)
    {
        if(!B.Active)return;
        Hull->SetSimulatePhysics(false);
        Hull->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Hull->SetWorldTransform(B.Home,false,nullptr,ETeleportType::TeleportPhysics);
        MoveLines(Index,B.Home);
        B.Active=false;
        return;
    }
    if(!B.Active)
    {
        Hull->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
        Hull->SetMassOverrideInKg(NAME_None,float(Design.Mass));
        Hull->SetLinearDamping(.164f);
        Hull->SetAngularDamping(.647f);
        Hull->SetSimulatePhysics(true);
        Hull->SetCenterOfMass(FVector::ZeroVector);
        const FVector Centre=B.Home.InverseTransformPosition(Hull->GetCenterOfMass());
        Hull->SetCenterOfMass(FVector(0.,0.,-Design.Draft*36.)-Centre);
        Hull->SetPhysicsLinearVelocity(FVector::ZeroVector);
        Hull->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
        B.Active=Hull->IsSimulatingPhysics();
        if(!B.Active)return;
    }
    const FTransform Pose=Hull->GetComponentTransform();
    const FVector Offset=Pose.GetLocation()-B.Home.GetLocation();
    const double Vertical=Pose.GetUnitAxis(EAxis::Z).Z;
    if(Pose.ContainsNaN()||Offset.SizeSquared()>FMath::Square(198.)||Vertical<.5)
    {
        ++B.Recoveries;
        AdvanceBoat(Index,false,Dt);
        return;
    }
    const double G=FMath::Abs(Hull->GetWorld()->GetGravityZ());
    // Six columns of water displace the weight of the loaded boat at
    // design draft. Pressure acts off-centre, producing roll and pitch.
    // A mooring spring at each quarter opposes drift without dictating Z.
    for(int32 Row=-1;Row<=1;++Row)
    {
        const double Arm=Row*Design.Length*33.;
        const double Span=Design.Beam*(Row==0?36.:28.);
        for(int32 Side:{-1,1})
        {
            const FVector Local(Arm,Span*Side,0.);
            const FVector At=Pose.TransformPosition(Local);
            const auto Sample=SurfaceAt(At);
            FVector Velocity=Hull->GetPhysicsLinearVelocityAtPoint(At);
            const double Draft=Design.Draft*100.;
            const double Load=FMath::Clamp(1.+(Sample.Height-At.Z)/Draft,0.,2.41);
            const double Damper=(Sample.Flow.Z-Velocity.Z)*FMath::Min(4.54,.57/FMath::Max(.001,double(Dt)));
            FVector Force(0.,0.,FMath::Max(0.,G*Load+Damper));
            if(Row!=0)
            {
                const FVector Home=B.Home.TransformPosition(Local);
                Force+=(Home-At).GetSafeNormal2D()*(FVector::Dist2D(Home,At)*3.12);
                Force+=FVector(Sample.Flow.X*.32-Velocity.X,Sample.Flow.Y*.32-Velocity.Y,0.)*2.57;
            }
            Hull->AddForceAtLocation(Force*(Design.Mass/6.),At);
            const double Drive=FMath::Clamp((Velocity.Z-Sample.Flow.Z)*.011,-.29,.29);
            Basin.Disturb(Strait::Coordinates(At),.887,Drive*Dt,0.);
        }
    }
    MoveLines(Index,Pose);
    ++B.Samples;
    B.Rise=FMath::Max(B.Rise,Offset.Z);
    B.Fall=FMath::Min(B.Fall,Offset.Z);
    B.Drift=FMath::Max(B.Drift,Offset.Size2D());
    B.Tilt=FMath::Max(B.Tilt,FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Vertical,-1.,1.))));
    B.PeakSpeed=FMath::Max(B.PeakSpeed,Hull->GetPhysicsLinearVelocity().Size());
}

void FHarbourWater::Moor(FArrivalVoyage&& Skiff)
{
    if(Moored)Moored->Release();
    Moored=MakeShared<FArrivalVoyage>(MoveTemp(Skiff));
    Moored->SetTime(FArrivalVoyage::Duration,this);
    Moored->TieUp();
}

bool FHarbourWater::HasPassengerSkiff() const
{
    return Moored&&Moored->AtBerth();
}

void FHarbourWater::Advance(UWorld* World,const FVector& Listener,float Dt)
{
    Seconds=World->GetTimeSeconds();
    const FVector2D L=Strait::Coordinates(Listener);
    InBasin=FMath::Abs(L.X)<111.&&L.Y>-17.&&L.Y<148.;
    Basin.Advance(InBasin,Dt,[this](const FVector& Where){return Level(Where);});
    if(InBasin&&Moored)Moored->SetTime(FArrivalVoyage::Duration,this);
    for(int32 I=0;I<UE_ARRAY_COUNT(Boats);++I)
    {
        auto& B=Boats[I];
        if(!B.Hull.IsValid()||Dt<=0.f)continue;
        if(!B.Active&&!InBasin)continue;
        const double DistSq=FVector::DistSquared(Listener,B.Home.GetLocation());
        AdvanceBoat(I,DistSq<FMath::Square(B.Active?10200.:9300.),Dt);
    }
}

bool FHarbourWater::BoatsReady() const
{
    for(const auto& B:Boats)
    {
        if(!B.Active||!B.Hull.IsValid()||!B.Hull->IsSimulatingPhysics()||
           !B.Lines[0].IsValid()||!B.Lines[1].IsValid()||B.Samples<24||B.Recoveries||
           B.Rise-B.Fall<.48||B.Tilt<.02||B.Tilt>18.||B.Drift>74.||B.LineError>.5)return false;
    }
    return true;
}

FString FHarbourWater::Report() const
{
    FString Out=FString::Printf(TEXT("waterEntries=%d\nsunken=%d\nripples=%d\n"),Entries,Sunken,WakeSignals);
    for(int32 I=0;I<UE_ARRAY_COUNT(Boats);++I)
    {
        const auto& B=Boats[I];
        Out+=FString::Printf(TEXT("boat%d=samples %d, heave %.2f cm, tilt %.2f deg, drift %.2f cm, eye error %.4f cm, peak speed %.2f cm/s, recoveries %d\n"),
            I,B.Samples,B.Rise-B.Fall,B.Tilt,B.Drift,B.LineError,B.PeakSpeed,B.Recoveries);
    }
    return Out+Basin.Report();
}

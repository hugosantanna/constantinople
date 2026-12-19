#include "ArrivalVoyage.h"
#include "HarbourWater.h"
#include "Camera/CameraTypes.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"

namespace ArrivalWater
{
    // Use the same shore frame and waterline as FHarbourWater and the boat
    // loft in Tools/ships.py. Shore coordinates are metres, UE uses cm.
    struct FWave {double X,Y,K,Omega,Amplitude,Phase;};
    struct FPin {double X,Y,Z;};
    struct FBoatDesign {double Length,Beam,Draft,Mass; FPin Eye[2];};
    #include "TideModel.inl"

    static FVector Shore(double U,double V,double Z)
    {
        return FVector(OriginX+U*CosYaw-V*SinYaw,OriginY+U*SinYaw+V*CosYaw,Z)*100.;
    }

    static double InwardYaw()
    {
        return FMath::RadiansToDegrees(FMath::Atan2(-CosYaw,SinYaw));
    }

    // Eastern spur, from Tools/wharf.py. The last 31 cm between the
    // carved stem and the planks allow the boat to pitch in the swell.
    constexpr double Deck=-32.92;
    constexpr double MoorU=20.4,MoorV=47.43,Travel=82.-MoorV,Drift=MoorU-16.3;
    struct FPassage
    {
        FVector2D Centre,Heading;
        double Speed,Stroke;
    };

    static FPassage Course(double T)
    {
        // Integrate a smooth reduction in speed. This keeps the opening
        // moving at a steady pace and reaches zero before the question.
        constexpr double Cruise=7.,Brake=10.4;
        const double Q=FMath::Clamp((T-Cruise)/Brake,0.,1.);
        const double Run=FMath::Min(T,Cruise)+Brake*(Q-Q*Q*Q+.5*Q*Q*Q*Q);
        const double Remaining=1.-Run/(Cruise+.5*Brake);
        const double Speed=1.-Q*Q*(3.-2.*Q);
        // Six pulls, two seconds apart. Match the stroke of the unseen
        // rower astern and lose the small surge as the oars are shipped.
        const double Sweep=FMath::Fmod(T+1.42,2.);
        const double Stroke=T<11.4&&Sweep<.79?
            FMath::Square(FMath::Sin(Sweep*UE_DOUBLE_PI/.79))*Speed:0.;
        const double Surge=.047*Speed*FMath::Sin((T-.975)*UE_DOUBLE_PI)*
            (1.-FMath::SmoothStep(10.6,11.9,T));
        const double Check=.046*FMath::SmoothStep(16.24,17.18,T)*(1.-FMath::SmoothStep(17.18,18.,T));
        const FVector2D Centre(MoorU-Drift*Remaining*Remaining,MoorV+Travel*Remaining-Surge-Check);
        const FVector2D Heading=FVector2D(2.*Drift*Remaining,-Travel).GetSafeNormal();
        return {Centre,Heading,Speed,Stroke};
    }

    static FTransform Afloat(const FPassage& Path,const FHarbourWater* Water)
    {
        const auto& Design=Craft[1]; // Berth1, MarketSkiff0
        const double Yaw=InwardYaw()+FMath::RadiansToDegrees(FMath::Atan2(Path.Heading.X,-Path.Heading.Y));
        const FRotator Level(0.,Yaw,0.);
        FVector Centre=Shore(Path.Centre.X,Path.Centre.Y,Sea);
        // The six support points coincide with the moored craft solver.
        // Fit a plane to them to let the skiff ride the actual water while
        // the horizontal course remains reproducible during cuts and skips.
        double Z=0.,PX=0.,PY=0.,XX=0.,YY=0.;
        for(int32 Row=-1;Row<=1;++Row)for(int32 Side:{-1,1})
        {
            const double X=Row*Design.Length*33.,Y=Side*Design.Beam*(Row?28.:36.);
            const FVector Probe=Centre+Level.RotateVector(FVector(X,Y,0.));
            const double H=Water?Water->Level(Probe)-Centre.Z:0.;
            Z+=H;PX+=X*H;PY+=Y*H;XX+=X*X;YY+=Y*Y;
        }
        Centre.Z+=Z/6.;
        const double Pitch=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan(PX/XX)),-6.,6.)+.21*Path.Stroke;
        const double Roll=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan(-PY/YY)),-8.,8.);
        return FTransform(FRotator(Pitch,Yaw,Roll),Centre);
    }
    // The cooked PierLine2_0 pivots at a fixed post. Its far cap centre,
    // in centimetres, comes from Tools/ships.py secure() and the grip in
    // TideModel. Reuse the continuous hemp UVs and the actual bowed cable.
    const FVector Cord(136.25858,154.41385,-140.52421);

    static FVector Stem(int32 End)
    {
        // Two turns below the brass cap on MarketSkiff0's raked stem.
        return End?FVector(289.25,0.,129.4):FVector(291.29,0.,136.6);
    }

    static FTransform Bridle(const FTransform& Boat,int32 End)
    {
        // Outer piles and their rope wraps, from Tools/wharf.py.
        const FVector Post=End?Shore(22.816,44.666,Deck+1.255):Shore(17.984,44.666,Deck+1.098);
        const FVector Span=Boat.TransformPosition(Stem(End))-Post;
        // A falling stem takes up slack. Scale the vertical sag first,
        // then solve the horizontal stretch to put the eye on the stem.
        const double Ease=FMath::Clamp(1.05+.011*((End?272.:262.)-Span.Size()),.875,1.225);
        const double Reach=FMath::Sqrt(FMath::Max(.01,
            (Span.SizeSquared()-FMath::Square(Cord.Z*Ease))/Cord.SizeSquared2D()));
        const FVector Scale(Reach,Reach,Ease);
        // Match yaw and elevation independently so the sag stays down.
        const auto Swing=Span.ToOrientationQuat()*(Cord*Scale).ToOrientationQuat().Inverse();
        return FTransform(Swing,Post,Scale);
    }

    static UStaticMeshComponent* CopySurface(AActor& Owner,UStaticMeshComponent* Source)
    {
        auto* Part=NewObject<UStaticMeshComponent>(&Owner);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetCanEverAffectNavigation(false);
        Part->SetGenerateOverlapEvents(false);
        Part->SetStaticMesh(Source->GetStaticMesh());
        for(int32 I=0;I<Source->GetNumMaterials();++I)
            Part->SetMaterial(I,Source->GetMaterial(I));
        Part->SetCastShadow(true);
        return Part;
    }
}

// Keep the wake in the same local wave field as the pier posts and the
// moored craft. Drive is integrated in seconds, and a skip to shore cannot
// inject the accumulated energy of a whole crossing into one grid cell.
void FHarbourWater::ArrivalWake(float Elapsed,float Dt)
{
    if(!InBasin||!(Dt>0.f)||!(Elapsed>=0.f&&Elapsed<17.4f))return;
    const auto Path=ArrivalWater::Course(Elapsed);
    const FVector2D Across(-Path.Heading.Y,Path.Heading.X);
    const double Step=FMath::Min(.067,double(Dt));
    const double Pressure=Step*Path.Speed*Path.Speed;
    for(double Side:{-1.,1.})
    {
        const auto Beam=Across*Side;
        Basin.Disturb(Path.Centre+Path.Heading*1.83+Beam*.54,.84,-2.26*Pressure,.73*Pressure);
        Basin.Disturb(Path.Centre-Path.Heading*1.96+Beam*.76,.97,.91*Pressure,.36*Pressure);
        if(Path.Stroke>0.)
            Basin.Disturb(Path.Centre-Path.Heading*.68+Beam*1.96,.68,-1.21*Step*Path.Stroke,Step*Path.Stroke);
    }
}

struct FArrivalRig
{
    TWeakObjectPtr<UStaticMeshComponent> Hull;
    TWeakObjectPtr<UStaticMeshComponent> Lines[2];
    bool Tied=false;
    void MoveLines(const FTransform& Boat)
    {
        for(int32 I=0;I<2;++I)if(auto* Line=Lines[I].Get())
            Line->SetWorldTransform(ArrivalWater::Bridle(Boat,I));
    }
    FVector Eye=FVector::ZeroVector;
    FRotator Look=FRotator::ZeroRotator;
    float Lens=77.f;
};

bool FArrivalVoyage::Begin(AActor& Owner)
{
    Release();
    UWorld* World=Owner.GetWorld();
    if(!World)return false;
    // Borrow only the cooked asset and its finishes. Do not touch the
    // original boat's rigid body, mooring lines, transform or ownership.
    UStaticMeshComponent* Source=nullptr;
    UStaticMeshComponent* Cord=nullptr;
    for(TActorIterator<AStaticMeshActor> It(World);It;++It)
    {
        auto* Part=It->GetStaticMeshComponent();
        if(!Part||!Part->GetStaticMesh())continue;
        if(It->ActorHasTag(TEXT("Berth1")))Source=Part;
        if(It->ActorHasTag(TEXT("PierLine2_0")))Cord=Part;
        if(Source&&Cord)break;
    }
    if(!Source)
    {
        UE_LOG(LogTemp,Warning,TEXT("REGIA arrival could not find the Berth1 skiff"));
        return false;
    }
    auto* Hull=ArrivalWater::CopySurface(Owner,Source);
    Rig=MakeShared<FArrivalRig>();
    Rig->Hull=Hull;
    SetTime(0.f);
    Hull->RegisterComponent();
    // Register both lines once, before play. At landing they need only
    // visibility and a transform. A missing rope cannot block the voyage.
    if(Cord)
    {
        const auto Berth=ArrivalWater::Afloat(ArrivalWater::Course(Duration),nullptr);
        for(int32 I=0;I<2;++I)
        {
            auto* Line=ArrivalWater::CopySurface(Owner,Cord);
            Rig->Lines[I]=Line;
            Line->SetVisibility(false);
            Line->SetWorldTransform(ArrivalWater::Bridle(Berth,I));
            Line->RegisterComponent();
        }
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA arrival skiff %s entering Mangana"),*Source->GetStaticMesh()->GetName());
    return true;
}

void FArrivalVoyage::TieUp()
{
    if(!Rig||Rig->Tied||!Rig->Hull.IsValid())return;
    Rig->Tied=true;
    Rig->MoveLines(Rig->Hull->GetComponentTransform());
    for(auto& Line:Rig->Lines)if(Line.IsValid())Line->SetVisibility(true);
}

bool FArrivalVoyage::AtBerth() const
{
    if(!Rig||!Rig->Tied||!Rig->Hull.IsValid())return false;
    const auto* Hull=Rig->Hull.Get();
    const auto Target=ArrivalWater::Afloat(ArrivalWater::Course(Duration),nullptr).GetLocation();
    if(!Hull->IsRegistered()||!Hull->IsVisible()||FVector::Dist2D(Hull->GetComponentLocation(),Target)>1.)return false;
    for(const auto& Line:Rig->Lines)
        if(!Line.IsValid()||!Line->IsRegistered()||!Line->IsVisible())return false;
    return true;
}

void FArrivalVoyage::SetTime(float Seconds,const FHarbourWater* Surface)
{
    if(!Rig)return;
    auto* Hull=Rig->Hull.Get();
    if(!Hull)return;
    const double T=FMath::Clamp(double(Seconds),0.,double(Duration));
    const auto Boat=ArrivalWater::Afloat(ArrivalWater::Course(T),Surface);
    Hull->SetWorldTransform(Boat);
    if(Rig->Tied){Rig->MoveLines(Boat);return;}
    // The passenger sits aft of the centre thwart, then rises and steps
    // to the stem. Compensate roll with the neck, retain the actual deck
    // height and a little motion of the horizon instead of a rigid lens.
    const double Rise=FMath::SmoothStep(11.65,14.27,T);
    const double Walk=FMath::SmoothStep(12.10,16.48,T);
    const double Step=FMath::Sin(Walk*2.*UE_DOUBLE_PI);
    const FVector Foot(-105.+279.*Walk,-10.-15.*Walk+3.4*Step,0.);
    const FVector OnDeck=Boat.TransformPosition(Foot);
    const FRotator Trim=Boat.Rotator();
    Rig->Eye=OnDeck+FVector(0.,0.,158.+55.7*Rise-2.5*Step*Step);
    // Let the freighter pass on the left, pick up the gate, then the
    // reader. Interpolate the shortest yaw arc across the map's 180 line.
    const double Glance=FMath::SmoothStep(2.,8.,T);
    const double Turn=FMath::SmoothStep(9.,15.75,T);
    const double Inward=ArrivalWater::InwardYaw();
    const double Yaw=Inward-13.+15.*Glance;
    const double Pitch=2.-6.*Glance+.14*Trim.Pitch;
    const FVector Chest=Clerk()+FRotator(0.,ClerkYaw(),0.).RotateVector(FVector(9.,0.,130.));
    const FRotator Aim=(Chest-Rig->Eye).Rotation();
    Rig->Look=FRotator(FMath::Lerp(Pitch,Aim.Pitch,Turn),
        Yaw+Turn*FMath::FindDeltaAngleDegrees(Yaw,Aim.Yaw),(.105-.07*Turn)*Trim.Roll);
    Rig->Lens=float(77.-27.*FMath::SmoothStep(11.,17.,T));
}

void FArrivalVoyage::Camera(FMinimalViewInfo& Out) const
{
    if(!Rig){PreviewCamera(Out);return;}
    Out.Location=Rig->Eye;
    Out.Rotation=Rig->Look;
    Out.FOV=Rig->Lens;
}

void FArrivalVoyage::Release()
{
    if(Rig)
    {
        for(auto& Line:Rig->Lines)if(Line.IsValid())Line->DestroyComponent();
        if(auto* Hull=Rig->Hull.Get())Hull->DestroyComponent();
    }
    Rig.Reset();
}

FVector FArrivalVoyage::Clerk(){return ArrivalWater::Shore(19.84,43.43,ArrivalWater::Deck);}
float FArrivalVoyage::ClerkYaw(){return float(ArrivalWater::InwardYaw()-180.);}
FVector FArrivalVoyage::Landing(){return ArrivalWater::Shore(19.84,41.54,ArrivalWater::Deck);}
FVector FArrivalVoyage::Preview(){return ArrivalWater::Shore(19.68,41.70,ArrivalWater::Deck);}

static FVector ArrivalPortraitEye()
{
    return ArrivalWater::Shore(22.80,46.50,ArrivalWater::Deck+2.41);
}

float FArrivalVoyage::PreviewYaw()
{
    return float((ArrivalPortraitEye()-Preview()).Rotation().Yaw)-8.f;
}

void FArrivalVoyage::PreviewCamera(FMinimalViewInfo& Out)
{
    // Look over the rail between the two posts. Offset the bearing to
    // keep the two quay patrols clear of the player's silhouette. Match
    // the visitor camera's vertical framing at the 16:9 reference ratio.
    Out.Location=ArrivalPortraitEye();
    const FVector Axis=Preview()+FVector(0.,0.,82.)-Out.Location;
    Out.Rotation=Axis.Rotation();
    Out.FOV=float(2.*FMath::RadiansToDegrees(FMath::Atan(149.*(16./9.)/Axis.Size())));
}

// The player can turn the longest pole across the whole portrait window.
// Aim toward its tip first. Widen only once the torso would leave the other
// edge. Fixed menu-pose landmarks avoid following breathing or sampling a
// previous frame's weapon socket after the player changes their answer.
void FArrivalVoyage::PreviewCamera(FMinimalViewInfo& Out,FName Weapon,float ActorYaw,float Aspect)
{
    PreviewCamera(Out);
    FVector Mark(0.,0.,82.);
    if(Weapon=="spear")Mark=FVector(-48.4,183.7,164.9);
    else if(Weapon=="longsword"||Weapon=="froststaff"||Weapon=="staff")Mark=FVector(-51.8,133.,166.);
    else if(Weapon=="sword"||Weapon=="emberblade")Mark=FVector(-35.,110.2,162.2);
    const FVector Tip=Preview()+FRotator(0.,ActorYaw-90.,0.).RotateVector(Mark)-Out.Location;
    const FVector Ahead=Out.Rotation.Vector();
    const FVector Right=FVector::CrossProduct(FVector::UpVector,Ahead).GetSafeNormal();
    const double Azimuth=FMath::Atan2(FVector::DotProduct(Right,Tip),FVector::DotProduct(Ahead,Tip));

    // ArrivalDraw uses a 900-unit high canvas with letterboxing below
    // 1240 units of width. Leave a 20-unit safety margin at both ends.
    const double Width=FMath::Clamp(900.*Aspect,1240.,1800.);
    const double Sheet=FMath::Clamp(Width*.253,342.,425.);
    const double Scale=FMath::Min(1.,900.*Aspect/1240.);
    const double Gap=FMath::Max(20.,(.5*Width-32.-Sheet)*Scale-20.);
    const double Slope=FMath::Tan(FMath::DegreesToRadians(.5*Out.FOV));
    const double Body=FMath::DegreesToRadians(6.85);
    const double Limit=FMath::Max(Body,FMath::Atan(Gap*Slope/800.));
    auto Excess=[](double A,double Ease)
    {
        // Round the start of each correction to keep the turn continuous.
        if(A>=Ease)return A;
        return FMath::Square(FMath::Max(0.,A+Ease))/(4.*Ease);
    };
    const double Over=Excess(FMath::Abs(Azimuth)-Limit,FMath::DegreesToRadians(2.));
    const double Widen=.5*Excess(Over-(Limit-Body),FMath::DegreesToRadians(1.));
    const double Pan=FMath::Sign(Azimuth)*FMath::Max(0.,Over-Widen);
    Out.Rotation=(Ahead*FMath::Cos(Pan)+Right*FMath::Sin(Pan)).Rotation();
    Out.FOV=float(2.*FMath::RadiansToDegrees(FMath::Atan(800.*FMath::Tan(Limit+Widen)/Gap)));
}

// Exercise the route and the portrait projection in -YardFilm=Check before
// opening a renderer. TestArrival separately checks the live skiff, clerk,
// input, teleport, wardrobe and actual floor under a player capsule.
bool FArrivalVoyage::Verify(FString& Report)
{
    auto Fail=[&](const TCHAR* Detail)
    {
        Report+=FString::Printf(TEXT("FAILED voyage %s\n"),Detail);
        return false;
    };
    const FVector Edge=ArrivalWater::Shore(20.4,44.12,ArrivalWater::Deck);
    const FVector Outward=FRotator(0.,ClerkYaw(),0.).Vector();
    FHarbourWater Surface;
    FVector Previous=FVector::ZeroVector;
    double Distance=0.,Clearance=10000.;
    int32 Pulls=0;
    bool Stroke=false;
    constexpr int32 Hz=120;
    const int32 End=FMath::RoundToInt(Duration*Hz);
    for(int32 I=0;I<=End;++I)
    {
        const auto Path=ArrivalWater::Course(double(I)/Hz);
        const auto Boat=ArrivalWater::Afloat(Path,&Surface);
        const FVector Here=Boat.GetLocation();
        if(Boat.ContainsNaN()||Path.Speed<-.0001||Path.Speed>1.0001)return Fail(TEXT("invalid pose or speed"));
        if(I)
        {
            const double Span=FVector::Dist2D(Previous,Here);
            if(Span*Hz>315.)return Fail(TEXT("discontinuous steering"));
            Distance+=Span;
        }
        if(Path.Stroke>.001&&!Stroke)++Pulls;
        Stroke=Path.Stroke>.001;
        const FVector Stem=Boat.TransformPosition(FVector(300.,0.,150.));
        Clearance=FMath::Min(Clearance,FVector::DotProduct(Stem-Edge,Outward));
        Previous=Here;
    }
    if(Pulls!=6||Distance<3480.||Distance>3510.||Clearance<15.)return Fail(TEXT("course or berth clearance"));
    const auto Skip=ArrivalWater::Afloat(ArrivalWater::Course(Duration),nullptr);
    if(FVector::Dist2D(Previous,Skip.GetLocation())>.01||FVector::DotProduct(Skip.GetUnitAxis(EAxis::X),Outward)>-.999||
       FVector::Dist2D(Landing(),Clerk())<150.)return Fail(TEXT("skip or landing orientation"));

    for(int32 EndIndex=0;EndIndex<2;++EndIndex)
    {
        const auto Cable=ArrivalWater::Bridle(Skip,EndIndex);
        const auto Knot=Skip.TransformPosition(ArrivalWater::Stem(EndIndex));
        const auto EndPoint=Cable.TransformPosition(ArrivalWater::Cord);
        if(Cable.ContainsNaN()||FVector::Dist(Knot,EndPoint)>.1||
            Cable.GetScale3D().GetMin()<.8||Cable.GetScale3D().GetMax()>1.3)
            return Fail(TEXT("mooring or cable length"));
    }

    // Endpoints sampled from the six equipped poses in the starting row.
    // The side-on lance and the small gap at 4:3 are the limiting cases.
    struct FMark {FName Id;FVector End;};
    const FMark Marks[]={
        {"sword",{-34.8,109.,161.4}},{"longsword",{-50.7,130.7,164.8}},
        {"bow",{48.8,31.3,160.1}},{"spear",{-48.4,183.7,164.9}},
        {"froststaff",{-51.7,132.8,166.2}},{"emberblade",{-34.9,110.1,162.2}}
    };
    FMinimalViewInfo View;
    int32 Views=0;
    for(float Aspect:{4.f/3.f,16.f/9.f})for(const auto& Item:Marks)
    {
        const double HalfOpening=Aspect<1.5f?238.:363.;
        float Prior=0.f;
        for(int32 Angle=-180;Angle<=180;Angle+=5)
        {
            const float Yaw=PreviewYaw()+Angle;
            PreviewCamera(View,Item.Id,Yaw,Aspect);
            if(!(View.FOV>=45.f&&View.FOV<=84.f)||(Prior>0.f&&FMath::Abs(View.FOV-Prior)>8.f))
                return Fail(TEXT("portrait zoom"));
            Prior=View.FOV;
            const FRotator Body(0.,Yaw-90.,0.);
            const FVector Forward=View.Rotation.Vector();
            const FVector Right=FVector::CrossProduct(FVector::UpVector,Forward).GetSafeNormal();
            const FVector Up=FVector::CrossProduct(Forward,Right);
            const double Focal=800./FMath::Tan(FMath::DegreesToRadians(View.FOV*.5));
            for(const auto& Probe:{Item.End,FVector(0.,0.,172.),FVector(0.,0.,0.),FVector(31.,58.,112.)})
            {
                const FVector Ray=Preview()+Body.RotateVector(Probe)-View.Location;
                const double Depth=FVector::DotProduct(Ray,Forward);
                if(!(Depth>0.&&FMath::Abs(Focal*FVector::DotProduct(Ray,Right)/Depth)<HalfOpening&&
                    FMath::Abs(Focal*FVector::DotProduct(Ray,Up)/Depth)<330.))
                    return Fail(TEXT("portrait hidden by the register"));
            }
            ++Views;
        }
    }
    Report+=FString::Printf(TEXT("PASS voyage pulls=%d metres=%.2f stemCm=%.1f portraits=%d\n"),
        Pulls,Distance*.01,Clearance,Views);
    return true;
}

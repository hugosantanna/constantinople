#include "BoukoleonFleet.h"
#include "BoukoleonCourse.h"
#include "EastSeabirds.h"
#include "DistrictMode.h"
#include "Passers.h"
#include "Components/PointLightComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace Boukoleon
{
    constexpr int32 Count=UE_ARRAY_COUNT(Boats),People=UE_ARRAY_COUNT(Seats);
    struct FCraft
    {
        TWeakObjectPtr<UStaticMeshComponent> Hull,Foam;
        TWeakObjectPtr<UPointLightComponent> Lamp;
    };
    struct FHand
    {
        TWeakObjectPtr<UPoseableMeshComponent> Body;
        int32 Costume=INDEX_NONE,Level=INDEX_NONE;
        double Next=0.;
    };

    FVector District(double X,double Y,double Z)
    {
        const double A=FMath::DegreesToRadians(Yaw);
        const double C=FMath::Cos(A),S=FMath::Sin(A);
        return FVector(OriginX+C*X-S*Y,OriginY+S*X+C*Y,Sea+Z)*100.;
    }

    void Illuminate(FCraft& Ship,const FPassage& Plan,bool Lit,float Power)
    {
        auto* Body=Ship.Hull.Get();
        if(!Body)return;
        auto* Lamp=Ship.Lamp.Get();
        if(Lit&&!Lamp)
        {
            Lamp=NewObject<UPointLightComponent>(Body->GetOwner(),NAME_None,RF_Transient);
            Lamp->SetMobility(EComponentMobility::Movable);
            Lamp->SetupAttachment(Body);
            Lamp->SetRelativeLocation(FVector(Plan.LampX,Plan.LampY,Plan.LampZ-.085)*100.);
            Lamp->SetCastShadows(false);
            Lamp->SetLightColor(FLinearColor(1.f,.457f,.171f),false);
            Lamp->SetIntensityUnits(ELightUnits::Candelas);
            Lamp->SetAttenuationRadius(372.f);
            Lamp->SetSourceRadius(12.f);
            Lamp->SetIndirectLightingIntensity(0.f);
            Lamp->SetVolumetricScatteringIntensity(0.f);
            Lamp->SetIntensity(Power);
            Lamp->RegisterComponent();
            Ship.Lamp=Lamp;
        }
        if(!Lamp)return;
        if(Lamp->IsVisible()!=Lit)Lamp->SetVisibility(Lit);
        if(Lit)Lamp->SetIntensity(Power);
    }

    // The carrier is tied hard to two shore bollards. The other vessels
    // pitch very slightly, together with their crew, around their waterline.
    // A planar sea outside the Mangana tide field needs a level wake.
    void Sail(FCraft& Ship,int32 I,const FVector& Eye,double Travel,double Seconds,float Dusk,bool Inspect)
    {
        auto* Hull=Ship.Hull.Get();
        if(!Hull)return;
        const auto& Plan=Boats[I];
        const auto Sample=Course(Plan,Travel);
        const FVector Centre=District(Sample.X,Sample.Y,0.);
        const double Range=FVector::Dist(Eye,Centre);
        const double Phase=I*1.94+Sample.X*.023+Seconds*1.56;
        if(Plan.Marks||Plan.Drift)
        {
            const FVector Offset(0.,0.,2.8*FMath::Sin(Phase)+.83*FMath::Sin(Phase*1.73));
            FRotator Bow(.42*FMath::Cos(Phase*.86),Yaw+Sample.Heading,.65*FMath::Sin(Phase*.77));
            Hull->SetWorldLocationAndRotation(Centre+Offset,Bow);
        }
        if(auto* Wake=Ship.Foam.Get())
        {
            const bool Moving=Sample.Speed>.11;
            if(Moving)
            {
                const double Strength=FMath::Clamp(Sample.Speed*.49,.091,1.);
                const double Spread=.75+.25*Strength;
                const FRotator Flat(0.,Yaw+Sample.Heading,0.);
                Wake->SetWorldTransform(FTransform(Flat,Centre,FVector(Strength,Spread,1.)));
            }
            if(Wake->IsVisible()!=Moving)Wake->SetVisibility(Moving);
        }
        Illuminate(Ship,Plan,(Range<8340.||Inspect)&&Dusk>.04f,
                   Dusk*float(9.33+.46*FMath::Sin(Phase*5.46)));
    }
}

struct FBoukoleonWatch
{
    FEastSeabirds Gulls;
    Boukoleon::FCraft Fleet[Boukoleon::Count];
    Boukoleon::FHand Crew[Boukoleon::People];
    TWeakObjectPtr<APassers> Cast;
    double Travel=0.,Seconds=0.;
    int32 Proof=INDEX_NONE;
    bool bAway=false;
};

bool UBoukoleonFleet::DoesSupportWorldType(EWorldType::Type Type) const
{
    return Type==EWorldType::Game||Type==EWorldType::PIE;
}

TStatId UBoukoleonFleet::GetStatId() const
{
    RETURN_QUICK_DECLARE_CYCLE_STAT(UBoukoleonFleet,STATGROUP_Tickables);
}

void UBoukoleonFleet::OnWorldBeginPlay(UWorld& InWorld)
{
    Super::OnWorldBeginPlay(InWorld);
    const bool Check=FParse::Param(FCommandLine::Get(),TEXT("BoukoleonTest"));
    TMap<FName,int32> Hulls,Trails;
    for(int32 I=0;I<Boukoleon::Count;++I)
    {
        const auto& Plan=Boukoleon::Boats[I];
        Hulls.Add(FName(Plan.Name),I);
        if(Plan.Marks)Trails.Add(FName(*(FString(Plan.Name)+TEXT("Foam"))),I);
    }
    FEastSeabirds Birds;
    int32 Found=0,Wakes=0;
    for(TActorIterator<AStaticMeshActor> It(&InWorld);It;++It)
    {
        for(const FName& Tag:It->Tags)
        {
            const auto* Hull=Hulls.Find(Tag);
            const auto* Trail=Trails.Find(Tag);
            if(!Hull&&!Trail){Birds.Bind(Tag,It->GetStaticMeshComponent());continue;}
            auto* Part=It->GetStaticMeshComponent();
            if(!Part||!Part->GetStaticMesh())continue;
            if(!Watch)Watch=MakeShared<FBoukoleonWatch>();
            if(Hull)
            {
                Watch->Fleet[*Hull].Hull=Part;
                ++Found;
            }
            else
            {
                Watch->Fleet[*Trail].Foam=Part;
                ++Wakes;
            }
        }
    }
    if(!Watch)
    {
        if(Check)UE_LOG(LogTemp,Error,TEXT("REGIA BoukoleonTest FAIL missing hulls"));
        return;
    }
    Watch->Gulls=Birds;
    if(Check)UE_LOG(LogTemp,Display,TEXT("REGIA EastSeabirds complete=%d"),int32(Watch->Gulls.Complete()));
    for(TActorIterator<APassers> It(&InWorld);It;++It){Watch->Cast=*It;break;}
    if(Found!=Hulls.Num()||Wakes!=Trails.Num()||!Watch->Cast.IsValid())
        UE_LOG(LogTemp,Warning,TEXT("REGIA incomplete Boukoleon harbour %d hulls %d wakes"),Found,Wakes);
    if(Check)Watch->Proof=0;
}

void UBoukoleonFleet::ReleaseCrew()
{
    for(auto& Hand:Watch->Crew)
    {
        if(auto* Body=Hand.Body.Get())Body->DestroyComponent();
        Hand.Body.Reset();
        Hand.Level=INDEX_NONE;
        Hand.Next=0.;
    }
}

void UBoukoleonFleet::OnWorldEndPlay(UWorld& InWorld)
{
    if(Watch)
    {
        ReleaseCrew();
        for(auto& Ship:Watch->Fleet)
            if(auto* Lamp=Ship.Lamp.Get())Lamp->DestroyComponent();
        Watch.Reset();
    }
    Super::OnWorldEndPlay(InWorld);
}


void UBoukoleonFleet::SeatCrew(const FVector& Eye,double Travel,double Seconds,bool Inspect)
{
    auto* Cast=Watch->Cast.Get();
    if(!Cast||!Cast->HasActorBegunPlay()||Cast->Rigs.IsEmpty())return;
    for(int32 I=0;I<Boukoleon::People;++I)
    {
        auto& Hand=Watch->Crew[I];
        const auto& Seat=Boukoleon::Seats[I];
        const auto& Ship=Watch->Fleet[Seat.Boat];
        const auto* Hull=Ship.Hull.Get();
        if(!Hull)continue;
        const FTransform Aboard(FRotator(0.,Seat.Yaw,0.),
            FVector(Seat.X,Seat.Y,Boukoleon::Boats[Seat.Boat].Deck)*100.);
        const FTransform Place=Aboard*Hull->GetComponentTransform();
        const double Range=FVector::Dist(Eye,Place.GetLocation());
        auto* Body=Hand.Body.Get();
        if(!Inspect&&Range>17600.)
        {
            if(Body&&Body->IsVisible())Body->SetVisibility(false);
            if(Body&&Range>24100.)
            {
                Body->DestroyComponent();
                Hand.Body.Reset();
                Hand.Level=INDEX_NONE;
            }
            continue;
        }

        if(Hand.Costume==INDEX_NONE)
        {
            Hand.Costume=Cast->Models.IndexOfByPredicate([&Seat](const TObjectPtr<USkeletalMesh>& Model)
            {
                return Model&&Model->GetName().StartsWith(Seat.Prefix);
            });
            if(Hand.Costume==INDEX_NONE)
            {
                UE_LOG(LogTemp,Warning,TEXT("REGIA missing Boukoleon crew model %s"),Seat.Prefix);
                Hand.Costume=-2;
            }
        }
        if(!Cast->Rigs.IsValidIndex(Hand.Costume))continue;
        const auto& Rig=Cast->Rigs[Hand.Costume];
        if(Rig.Idle.Keys<2||Rig.Talk.Keys<2)continue;
        if(!Body)
        {
            // Use a visitor to the existing cast library. No street NPC,
            // work route, collision shell or additional animation file.
            FNeighbour Person;
            Person.Costume=Hand.Costume;
            Person.Location=Place.GetTranslation();
            Person.Heading=float(Place.GetRotation().Rotator().Yaw+90.);
            Cast->SpawnFigure(Person);
            Body=Person.Body.Get();
            if(!Body)continue;
            Hand.Body=Body;
            Body->SetBoundsScale(Seat.Rowing?1.55f:1.18f);
        }
        const bool WasVisible=Body->IsVisible();
        Body->SetWorldTransform(Place);
        const int32 Level=Range<920.?0:Range<2100.?1:Range<4420.?2:3;
        if(!Inspect&&WasVisible&&Level==Hand.Level&&Seconds<Hand.Next)continue;
        if(Level!=Hand.Level)
        {
            Body->SetCastShadow(Level<=2);
            Body->SetForcedLOD(Level+1);
            Body->UpdateLODStatus();
            Hand.Level=Level;
        }
        if(Body->BoneSpaceTransforms.Num()!=Rig.Joints)
        {
            Body->SetVisibility(false);
            continue;
        }
        constexpr double Periods[]={0.,1./30.,1./18.,1./10.};
        Hand.Next=Seconds+Periods[Level];
        const auto Motion=Seat.Rowing?Boukoleon::Stroke(Boukoleon::Boats[Seat.Boat],Travel,Seat.Phase):
            Boukoleon::FStroke{FMath::Frac(Seconds/Rig.Idle.Duration+Seat.Phase),0.};
        const float Phase=float(Motion.Phase);
        const float Rest=float(FMath::Frac(Seconds/Rig.Talk.Duration+Seat.Phase));
        const float EaseOff=float(Motion.Rest);
        for(int32 J=0;J<Rig.Joints;++J)
        {
            auto Pose=Rig.Idle.At(Phase,Rig.Joints,J);
            if(EaseOff>0.f)Pose.BlendWith(Rig.Talk.At(Rest,Rig.Joints,J),EaseOff);
            Body->BoneSpaceTransforms[J]=FTransform(Pose);
        }
        Body->RefreshBoneTransforms();
        if(!WasVisible)Body->SetVisibility(true);
    }
}

void UBoukoleonFleet::Tick(float DeltaTime)
{
    Super::Tick(DeltaTime);
    if(!Watch||DeltaTime<=0.f)return;
    const auto* Mode=GetWorld()->GetAuthGameMode<ADistrictMode>();
    auto* Controller=GetWorld()->GetFirstPlayerController();
    if(!Controller)return;
    FVector Eye;
    FRotator Direction;
    Controller->GetPlayerViewPoint(Eye,Direction);
    const double Rate=Mode&&Mode->bLateNight?.45:Mode&&Mode->bNight?.72:1.;
    Watch->Travel+=DeltaTime*Rate;
    Watch->Seconds+=DeltaTime;
    Watch->Gulls.Tick(Mode,Eye,Watch->Seconds);
    double Travel=Watch->Travel;
    float Dusk=Mode?FMath::Max(Mode->SkyDusk,Mode->bNight?1.f:0.f):0.f;

    // Optional deterministic smoke test. Sample the same actors under the
    // same tick function, including an excursion beyond the culling range.
    // Never move the actual camera, player or world clock.
    constexpr double ProofTimes[]={0.,24.,49.,55.,91.,124.,204.,205.,206.};
    const int32 Proof=Watch->Proof;
    const bool Inspect=Proof!=INDEX_NONE;
    if(Inspect)
    {
        if(Watch->Cast.IsValid()&&!Watch->Cast->HasActorBegunPlay())return;
        Travel=ProofTimes[Proof];
        Dusk=Proof>=3&&Proof<=5?1.f:0.f;
        Eye=Boukoleon::District(0.,Proof==7?2000.:33.,3.);
    }
    const bool Away=FVector::DistSquared(Eye,Boukoleon::District(0.,0.,0.))>FMath::Square(130000.);
    if(Away)
    {
        if(!Watch->bAway)
        {
            ReleaseCrew();
            for(auto& Ship:Watch->Fleet)
                if(auto* Lamp=Ship.Lamp.Get())Lamp->SetVisibility(false);
        }
        Watch->bAway=true;
        if(!Inspect)return;
    }
    else
    {
        Watch->bAway=false;
        for(int32 I=0;I<Boukoleon::Count;++I)
            Boukoleon::Sail(Watch->Fleet[I],I,Eye,Travel,Watch->Seconds,Dusk,Inspect);
        SeatCrew(Eye,Travel,Watch->Seconds,Inspect);
    }
    if(!Inspect)return;
    int32 Bodies=0,Lamps=0,Trails=0,Hulls=0;
    double Error=0.;
    for(const auto& Hand:Watch->Crew)
        if(Hand.Body.IsValid()&&Hand.Body->IsVisible())++Bodies;
    for(int32 I=0;I<Boukoleon::Count;++I)
    {
        const auto& Ship=Watch->Fleet[I];
        const auto Sample=Boukoleon::Course(Boukoleon::Boats[I],Travel);
        if(auto* Hull=Ship.Hull.Get())
        {
            ++Hulls;
            const FVector Target=Boukoleon::District(Sample.X,Sample.Y,0.);
            Error=FMath::Max(Error,FVector::Dist2D(Hull->GetComponentLocation(),Target));
        }
        if(Ship.Lamp.IsValid()&&Ship.Lamp->IsVisible())++Lamps;
        if(Ship.Foam.IsValid()&&Ship.Foam->IsVisible())++Trails;
    }
    const bool Passed=Hulls==Boukoleon::Count&&Bodies==(Away?0:Boukoleon::People)&&
        Lamps==(Dusk>0.f?Boukoleon::Count:0)&&
        (Away||(Error<.05&&Trails==((Proof==2||Proof==3)?3:4)));
    UE_LOG(LogTemp,Display,TEXT("REGIA BoukoleonTest %s sample=%d t=%.1f ships=%d crew=%d lit=%d wakes=%d xyCm=%.4f"),
        Passed?TEXT("PASS"):TEXT("FAIL"),Proof,Travel,Hulls,Bodies,Lamps,Trails,Away?0.:Error);
    if(++Watch->Proof==int32(UE_ARRAY_COUNT(ProofTimes)))Watch->Proof=INDEX_NONE;
}

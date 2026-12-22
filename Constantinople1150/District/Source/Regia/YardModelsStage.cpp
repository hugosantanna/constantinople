#include "YardModels.h"
#include "WaterfrontSkin.h"
#include "YardModelsView.h"
#include "Misc/CommandLine.h"
#include "YardArms.h"
#include "YardCreature.h"
#include "YardForge.h"
#include "Passers.h"
#include "Camera/CameraTypes.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "ProceduralMeshComponent.h"

namespace RegiaModelLight
{
    void Sweep(UProceduralMeshComponent& Mesh)
    {
        // One continuous neutral floor and curved wall. Face the open side
        // towards the lens as it orbits, independently of the actor's yaw.
        YardForge::FBench B;
        B.Grid(YardForge::EFinish::Cloth,61,77,false,[](int32 I,int32 J)->YardForge::FPoint
        {
            const double U=J/38.-1.;
            const double Y=U*(470.+6100.*FMath::Pow(U*U,4.));
            const double A=FMath::Clamp((I-20.)/18.,0.,1.)*.5*UE_DOUBLE_PI;
            const double High=FMath::Max(0.,(20.-I)/20.);
            const double Low=FMath::Max(0.,(I-38.)/22.);
            const double Z=190.*(1.-FMath::Sin(A))+High*(275.+5600.*High*High*High)-1.6;
            const double X=195.+190.*FMath::Cos(A)-Low*(665.+4800.*Low*Low*Low);
            const double Wall=FMath::Square(Y/317.)+FMath::Square((Z-116.)/245.);
            const double Deck=FMath::Square(Y/216.)+FMath::Square(X/224.);
            return {{X,Y,Z},0x606269,.14+.71*FMath::Exp(-1.65*Wall)+.31*FMath::Exp(-Deck)};
        });
        B.Apply(Mesh);
    }

    struct FLight
    {
        FVector Offset;
        TWeakObjectPtr<URectLightComponent> Lamp;
        float Power,PortraitPower;
    };

    // A body solve samples the preceding ankle transforms. Creature feet,
    // clothing, outgoing poses and planted boots also retain history.
    // Cache them together, without retaining any mesh or material instances.
    struct FMoment
    {
        FYardMotionHistory Figure;
        RegiaCloth::Mantle Cloth;
        FTransform Last=FTransform::Identity;
        TArray<FTransform> Bones;
        FCritterTransition Transition;
        FUndeadMotion Motion;
        double Walk=0.,Gait=0.,Brace=0.,Time=-1.;
    };

    const FRegiaTrack& Track(const FRegiaRig& Rig,FName Id)
    {
        if(Id=="walk")return Rig.Walk;
        if(Id=="talk"||Id=="run")return Rig.Talk;
        if(Id=="offer")return Rig.Offer;
        if(Id=="setdown")return Rig.SetDown;
        if(Id=="examine")return Rig.Examine;
        if(Id=="work")return Rig.Work;
        if(Id=="fetch")return Rig.Fetch;
        return Rig.Idle;
    }
}

struct FYardModelStage
{
    TWeakObjectPtr<APassers> Home;
    TWeakObjectPtr<UProceduralMeshComponent> Wall;
    TWeakObjectPtr<UPoseableMeshComponent> Resident;
    TArray<RegiaModelLight::FLight> Lights;
    TArray<RegiaModelLight::FMoment> History;
    int32 Take=INDEX_NONE,Costume=INDEX_NONE;
    TArray<FVector> Silhouette,InHand;
    FVector Palm=FVector::ZeroVector;
    FVector ProbeEye=FVector::ZeroVector;
    float ProbeLens=0.f;
    bool bWaterfrontBody=false;

    // Use each live section in its posed orientation. BoundsScale on the
    // traveller is a culling allowance, not the extent of this silhouette.
    void Include(UMeshComponent& Piece,bool Held=false)
    {
        if(!Piece.IsVisible())return;
        const auto& World=Piece.GetComponentTransform();
        const auto AddBox=[&](const FBox& Box)
        {
            if(!Box.IsValid)return;
            for(int32 J=0;J<8;++J)
            {
                const FVector Corner(J&1?Box.Min.X:Box.Max.X,J&2?Box.Min.Y:Box.Max.Y,J&4?Box.Min.Z:Box.Max.Z);
                const FVector Point=World.TransformPosition(Corner);
                Silhouette.Add(Point);
                if(Held)InHand.Add(Point);
            }
        };
        if(auto* Static=Cast<UStaticMeshComponent>(&Piece))
        {
            if(const UStaticMesh* Blade=Static->GetStaticMesh())AddBox(Blade->GetBoundingBox());
            return;
        }
        auto* Made=CastChecked<UProceduralMeshComponent>(&Piece);
        for(int32 I=0;I<Made->GetNumSections();++I)
        {
            const auto* Section=Made->GetProcMeshSection(I);
            if(Section&&Section->bSectionVisible)AddBox(Section->SectionLocalBox);
        }
    }

    void Person(UPoseableMeshComponent& Body,FVector Head)
    {
        Silhouette.Add(Head+FVector(0.,0.,17.));
        for(const FName Joint:{FName("hand_r"),FName("hand_l"),FName("foot_r"),FName("foot_l")})
        {
            const int32 Bone=Body.GetBoneIndex(Joint);
            if(Bone!=INDEX_NONE)Silhouette.Add(Body.GetBoneTransform(Bone).GetLocation()-FVector(0.,0.,9.));
        }
    }

    ~FYardModelStage()
    {
        for(auto& Entry:Lights)if(auto* Lamp=Entry.Lamp.Get())Lamp->DestroyComponent();
        if(auto* Surface=Wall.Get())Surface->DestroyComponent();
        if(auto* Body=Resident.Get())
        {
            UWaterfrontSkin::Release(*Body);
            Body->DestroyComponent();
        }
    }

    void Prepare(APassers& Cast,FYardModels& Desk)
    {
        Home=&Cast;
        auto* Surface=NewObject<UProceduralMeshComponent>(&Cast,NAME_None,RF_Transient);
        Surface->SetMobility(EComponentMobility::Movable);
        Surface->SetGenerateOverlapEvents(false);
        Surface->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Surface->SetCanEverAffectNavigation(false);
        Surface->SetCastShadow(false);
        Surface->SetAffectDynamicIndirectLighting(false);
        Surface->SetLightingChannels(false,true,true);
        Surface->SetWorldLocation(Desk.Test.Centre);
        Surface->RegisterComponent();
        RegiaModelLight::Sweep(*Surface);
        Wall=Surface;
        const auto Add=[&](FVector Offset,float W,float H,float Power,float PortraitPower,FLinearColor Colour,bool Shadow,bool Wash)
        {
            auto* Lamp=NewObject<URectLightComponent>(&Cast,NAME_None,RF_Transient);
            Lamp->SetMobility(EComponentMobility::Movable);
            Lamp->SetLightingChannels(false,!Wash,Wash);
            Lamp->SetIntensityUnits(ELightUnits::Candelas);
            Lamp->SetIntensity(Power);
            Lamp->SetAttenuationRadius(Wash?1150.f:784.f);
            Lamp->SetSourceWidth(W);Lamp->SetSourceHeight(H);
            Lamp->SetLightColor(Colour,false);
            Lamp->SetCastShadows(Shadow);
            Lamp->SetIndirectLightingIntensity(0.f);
            Lamp->SetVolumetricScatteringIntensity(0.f);
            Lamp->SetWorldLocationAndRotation(Desk.Test.Centre+Offset,(-Offset).Rotation());
            Lamp->RegisterComponent();
            Lights.Add({Offset,Lamp,Power,PortraitPower});
        };
        // Avoid clipping the red channel on the lighter resident faces.
        Add({233.,-176.,241.},181.f,178.f,72.f,55.f,{.93f,.89f,.83f},true,false);
        Add({142.,226.,64.},148.f,229.f,28.f,15.f,{.67f,.81f,1.f},false,false);
        Add({-208.,57.,132.},69.f,217.f,51.f,2.3f,{.79f,.88f,1.f},false,false);
        Add({281.,0.,88.},301.f,297.f,31.f,31.f,{.86f,.91f,1.f},false,true);
        Discover(Cast,Desk);
    }

    void Light(const FYardModels& Desk)
    {
        const FVector Feet=Desk.Neighbour()?Desk.Test.Centre:Desk.Samples[Desk.Frame].Body.Feet;
        const FRotator Bearing(0.,Desk.Test.View.Yaw,0.);
        if(auto* Sweep=Wall.Get())Sweep->SetWorldLocationAndRotation(Feet,Bearing);
        // Keep the three subject lights fixed between named views. The
        // fourth lamp washes only the moving backdrop.
        const bool Fixed=RegiaModelView::Current(Desk)!=INDEX_NONE;
        for(auto& Entry:Lights)if(auto* Lamp=Entry.Lamp.Get())
        {
            // The back light shines straight through individual strands at
            // the front camera. Keep a soft edge and the same backdrop
            // while inspecting this portrait. Restore the rig on exit.
            const bool Portrait=bWaterfrontBody&&Desk.Focus==2&&Lamp->LightingChannels.bChannel1;
            Lamp->SetIntensity(Portrait?Entry.PortraitPower:Entry.Power);
            Lamp->SetSpecularScale(Portrait?.48f:1.f);
            const auto R=Fixed&&Lamp->LightingChannels.bChannel1?Entry.Offset:
                FRotator(0.,Bearing.Yaw+180.,0.).RotateVector(Entry.Offset);
            Lamp->SetWorldLocationAndRotation(Feet+FVector(0.,0.,102.)+R,(-R).Rotation());
        }
    }

    void Discover(APassers& Cast,FYardModels& Desk)
    {
        // Read the actual cooked cast. Some maps have fewer roles and only
        // some occupations have offer/fetch/work tracks. Never list a
        // placeholder or pose a neighbour already walking in the district.
        if(Desk.Subjects.ContainsByPredicate([](const FYardModels::FSubject& S){return S.Costume!=INDEX_NONE;}))return;
        TArray<FYardModels::FSubject> Locals;
        for(int32 I=0;I<Cast.Models.Num();++I)
        {
            if(!Cast.Models[I]||!Cast.Rigs.IsValidIndex(I))continue;
            const bool Hero=I==Cast.Traveller.Costume;
            const auto& Rig=Cast.Rigs[I];
            const auto Name=Cast.Models[I]->GetName();
            if(!Name.StartsWith(TEXT("P_"))||Rig.Joints<=0||Rig.Head==INDEX_NONE)continue;
            FString Role=Name.Mid(2);
            int32 Under=0;
            if(Role.FindChar(TEXT('_'),Under))Role.LeftInline(Under);
            if(Role.IsEmpty())continue;
            const auto Id=Hero?FName("wayfarer"):FName(*(TEXT("city-")+Role.ToLower()));
            if(Locals.ContainsByPredicate([&](const FYardModels::FSubject& S){return S.Id==Id;}))continue;
            struct FIdentity {const TCHAR* Role;const TCHAR* EN;const TCHAR* PT;};
            static const FIdentity Names[]={
                {TEXT("Cloth"),TEXT("Anna"),TEXT("Anna")},{TEXT("Clerk"),TEXT("Leontios"),TEXT("Leôncio")},
                {TEXT("Reader"),TEXT("Kosmas"),TEXT("Cosme")},{TEXT("Spinner"),TEXT("Thekla"),TEXT("Tecla")},
                {TEXT("Tavern"),TEXT("Andreas"),TEXT("André")},{TEXT("Cook"),TEXT("Kassia"),TEXT("Cássia")},
                {TEXT("Carver"),TEXT("Stephanos"),TEXT("Estêvão")},{TEXT("Gardener"),TEXT("Petros"),TEXT("Pedro")},
                {TEXT("CourtyardElder"),TEXT("Niketas"),TEXT("Nicetas")},{TEXT("CourtyardGuest"),TEXT("Irene"),TEXT("Irene")},
                {TEXT("LintelReader"),TEXT("Loukas"),TEXT("Lucas")},{TEXT("LintelDyeworker"),TEXT("Damianos"),TEXT("Damião")},
                {TEXT("BreadSeller"),TEXT("Bread seller"),TEXT("Vendedor de pão")},
                {TEXT("BreadBuyer"),TEXT("Bread buyer"),TEXT("Freguês da padaria")},
                {TEXT("PalaceGuard"),TEXT("Palace guard"),TEXT("Guarda do palácio")},
                {TEXT("WatchCaptain"),TEXT("Watch captain"),TEXT("Capitão da guarda")}
            };
            FString EN=Role,PT=Role;
            for(const auto& Match:Names)if(Role==Match.Role){EN=Match.EN;PT=Match.PT;break;}
            if(Hero){EN=TEXT("Wayfarer");PT=TEXT("Viajante");}
            FYardModels::FSubject Subject{{Id,EN,PT},FYardModels::ERole::Resident,Id,I};
            const auto Add=[&](FName Key,const TCHAR* English,const TCHAR* Local)
            {
                const auto& T=RegiaModelLight::Track(Rig,Key);
                if(T.Keys>=2&&T.Duration>0&&T.Frames.Num()>=Rig.Joints*T.Keys)
                    Subject.Tracks.Add({Key,English,Local,FMath::RoundToInt(T.Duration*FYardModels::Hz)});
            };
            Add("idle",TEXT("Idle"),TEXT("Repouso"));
            Add("walk",TEXT("Walk"),TEXT("Caminhada"));
            // The second track on the playable rig is the running gait.
            if(Hero)Add("run",TEXT("Run"),TEXT("Corrida"));
            else Add("talk",TEXT("Talk"),TEXT("Conversa"));
            Add("work",TEXT("Work"),TEXT("Trabalho"));
            Add("fetch",TEXT("Fetch"),TEXT("Buscar"));
            Add("offer",TEXT("Offer"),TEXT("Oferecer"));
            Add("examine",TEXT("Inspect"),TEXT("Examinar"));
            Add("setdown",TEXT("Set down"),TEXT("Pousar"));
            if(!Subject.Tracks.IsEmpty())Locals.Add(MoveTemp(Subject));
        }
        Locals.Sort([](const FYardModels::FSubject& A,const FYardModels::FSubject& B){return A.Id.LexicalLess(B.Id);});
        Desk.Subjects.Append(Locals);
    }

    void Street(APassers& Cast,FYardModels& Desk)
    {
        const int32 Index=Desk.Actor().Costume;
        if(!Cast.Rigs.IsValidIndex(Index))return;
        if(Costume!=Index||!Resident.IsValid())
        {
            if(auto* Previous=Resident.Get())
            {
                UWaterfrontSkin::Release(*Previous);
                Previous->DestroyComponent();
            }
            Costume=Index;
            FNeighbour N;
            N.Costume=Index;N.Location=Desk.Test.Centre;N.Heading=0.f;
            Cast.SpawnFigure(N);
            Resident=N.Body;
            if(auto* Actor=Resident.Get())
            {
                Actor->SetForcedLOD(1);Actor->SetBoundsScale(1.65f);
                Actor->SetLightingChannels(false,true,false);Actor->UpdateLODStatus();
            }
        }
        auto* Body=Resident.Get();
        const auto& R=Cast.Rigs[Index];
        if(!Body||Body->BoneSpaceTransforms.Num()!=R.Joints)return;
        const auto& T=RegiaModelLight::Track(R,Desk.Motion());
        const float Phase=float(Desk.Frame)/Desk.Samples.Num();
        Body->SetVisibility(true);
        Body->SetWorldTransform(FTransform(FRotator(0.,-90.,0.),Desk.Test.Centre));
        for(int32 J=0;J<R.Joints;++J)
        {
            auto Local=T.At(Phase,R.Joints,J);
            if(J==R.Held||J==R.BasketLoad)Local.SetScale3D(FVector3f(.0001f));
            Body->BoneSpaceTransforms[J]=FTransform(Local);
        }
        Body->RefreshBoneTransforms();
        if(Index==Cast.Traveller.Costume)
        {
            const bool bGait=&T==&R.Walk||&T==&R.Talk;
            UWaterfrontSkin::Fit(*Body,bGait?1.f:0.f,bGait||&T==&R.Idle);
            bWaterfrontBody=UWaterfrontSkin::StudioLighting(*Body,double(Desk.Frame)/FYardModels::Hz);
        }
        Desk.Head=Body->GetBoneTransform(R.Head).GetLocation();
        if(Body->DoesSocketExist("globe_l")&&Body->DoesSocketExist("globe_r"))
            Desk.Head=(Body->GetSocketLocation("globe_l")+Body->GetSocketLocation("globe_r"))*.5;
        Person(*Body,Desk.Head);
        Desk.Detail=Body->DoesSocketExist("hand_r")?Body->GetSocketLocation("hand_r"):
            Desk.Test.Centre+FVector(0.,0.,115.);
        Desk.Parts=R.Joints;
        Desk.Mesh=Cast.Models[Index]->GetName();
        Desk.Ready=true;
    }

    static void Restore(const RegiaModelLight::FMoment& M,APassers& Cast,FYardArms& Arms,const FYardModels& Desk)
    {
        if(Desk.Person())
        {
            auto& Fig=Arms.Figures[Desk.Side];
            static_cast<FYardMotionHistory&>(Fig)=M.Figure;
            if(Desk.Side==0){Cast.Wool=M.Cloth;Cast.WoolLast=M.Last;}
            if(M.Bones.Num()&&Fig.Body.IsValid()&&Fig.Body->BoneSpaceTransforms.Num()==M.Bones.Num())
                Fig.Body->BoneSpaceTransforms=M.Bones;
        }
        else if(auto* C=Arms.Creature.Get())
        {
            C->Motion=M.Motion;C->Transition=M.Transition;
            C->LastTime=M.Time;C->Walk=M.Walk;C->Gait=M.Gait;C->Brace=M.Brace;
        }
    }

    void Save(APassers& Cast,const FYardArms& Arms,const FYardModels& Desk)
    {
        auto& M=History.AddDefaulted_GetRef();
        if(Desk.Person())
        {
            const auto& Fig=Arms.Figures[Desk.Side];
            M.Figure=Fig;
            if(Desk.Side==0){M.Cloth=Cast.Wool;M.Last=Cast.WoolLast;}
            if(Desk.Test.Vault&&Fig.Body.IsValid())M.Bones=Fig.Body->BoneSpaceTransforms;
        }
        else if(const auto* C=Arms.Creature.Get())
        {
            M.Motion=C->Motion;M.Transition=C->Transition;
            M.Time=C->LastTime;M.Walk=C->Walk;M.Gait=C->Gait;M.Brace=C->Brace;
        }
    }

    void Pose(APassers& Cast,FYardArms& Arms,FYardModels& Desk)
    {
        // Seed material and motion history on a regular 30 Hz grid. For
        // 120 Hz inspection also solve the exact intermediate sample from
        // its preceding anchor. Skipping ahead, stepping backwards and
        // replaying a clip all arrive with identical filter inputs.
        constexpr int32 Stride=4;
        const int32 Target=Desk.Frame,Anchor=Target/Stride;
        const auto Solve=[&](int32 At,int32 Elapsed)
        {
            Desk.Apply(At);
            // Drape uses the street wind clock. The gallery has its own
            // clock and no roofs. Do not advance the world between samples.
            const TGuardValue<float> Clock(Cast.Time,Desk.Test.Clock);
            const TGuardValue<float> Roof(Cast.NextRoofTest,10000.f);
            const TGuardValue<bool> Outside(Cast.bWoolOutside,true);
            Arms.Update(Cast,Desk.Test,float(Elapsed)/FYardModels::Hz,FVector::ZeroVector,{},Desk.Side);
        };
        int32 LastSolved=INDEX_NONE;
        if(History.IsEmpty())
        {
            Restore({},Cast,Arms,Desk);
            Solve(0,0);
            Save(Cast,Arms,Desk);
            LastSolved=0;
        }
        if(History.Num()<=Anchor)
        {
            Restore(History.Last(),Cast,Arms,Desk);
            while(History.Num()<=Anchor)
            {
                LastSolved=History.Num()*Stride;
                Solve(LastSolved,Stride);
                Save(Cast,Arms,Desk);
            }
        }
        if(LastSolved!=Target)
        {
            if(Target==0){Restore({},Cast,Arms,Desk);Solve(0,0);}
            else
            {
                const int32 Prev=(Target-1)/Stride;
                Restore(History[Prev],Cast,Arms,Desk);
                Solve(Target,Target-Prev*Stride);
            }
        }
        const auto& Fig=Arms.Figures[Desk.Side];
        if(Desk.Person())
        {
            if(!Fig.Body.IsValid()||!Fig.Body->IsVisible()||!Cast.Models.IsValidIndex(Fig.Costume))return;
            bWaterfrontBody=UWaterfrontSkin::StudioLighting(*Fig.Body.Get(),double(Desk.Frame)/FYardModels::Hz);
            for(const auto& Pair:Fig.Pieces)if(auto* Piece=Pair.Value.Mesh.Get())
            {
                Piece->SetLightingChannels(false,true,false);
                Include(*Piece,Pair.Key=="weapon"||Pair.Key=="missile");
            }
            Desk.Parts=Fig.Body->BoneSpaceTransforms.Num();
            Desk.Mesh=Cast.Models[Fig.Costume]->GetName();
            Desk.Detail=Arms.Socket(Desk.Side,"haft");
            Desk.Support=Arms.Socket(Desk.Side,YardForge::Bow(Desk.Held())?"right":"left");
            Desk.Head=Arms.Socket(Desk.Side,"eyes");
            Person(*Fig.Body.Get(),Desk.Head);
            InHand.Add(Desk.Detail);
            Palm=Arms.Socket(Desk.Side,YardForge::Bow(Desk.Held())?"left":"right");
            InHand.Add(Palm);
            if(YardForge::TwoHands(Desk.Held())||YardForge::Launcher(Desk.Held()))InHand.Add(Desk.Support);
            const auto* Equipped=Fig.Pieces.Find("weapon");
            Desk.Ready=Equipped&&Equipped->Id==Desk.Held()&&Equipped->Mesh.IsValid()&&
                Equipped->Mesh->IsVisible()&&Arms.CreatureParts()==0;
        }
        else if(auto* C=Arms.Creature.Get())
        {
            for(const auto& Pair:C->Pieces)if(auto* Piece=Pair.Value.Get())
            {
                Piece->SetLightingChannels(false,true,false);
                Include(*Piece);
            }
            Desk.Parts=C->Count();
            Desk.Mesh=C->Species.ToString();
            Desk.Head=Arms.Socket(1,"head");
            Desk.Detail=Arms.Socket(1,"hand");
            if(C->Species=="lion")Desk.Detail=Arms.Socket(1,"pawR");
            if(C->Species=="keeper")Desk.Detail=Arms.Socket(1,"bell");
            if(C->Species=="archer")Desk.Detail=Arms.Socket(1,"left");
            const auto Expected=Desk.Actor().Role==FYardModels::ERole::Dead?Desk.Actor().Id:Desk.Actor().Rig;
            Desk.Ready=C->Species==Expected&&Desk.Parts>8;
        }
    }
};

void FYardModels::Render(APassers& Cast,FYard& Live)
{
    if(!Live.Arms)return;
    if(!Stage||Stage->Home.Get()!=&Cast)
    {
        const bool First=!Stage.IsValid();
        Stage=MakeShared<FYardModelStage>();
        Stage->Prepare(Cast,*this);
        FString Address;
        if(First&&!Live.Playback&&FParse::Value(FCommandLine::Get(),TEXT("RegiaPose="),Address)&&!OpenPose(Address))
        {
            Playing=false;
            Select(0,"cleave");
            PoseError=8.f;
        }
        Ready=false;
    }
    if(Stage->Take!=Take)
    {
        Stage->Take=Take;
        Stage->History.Reset();
        if(auto* Body=Stage->Resident.Get())
        {
            Body->SetVisibility(false);
            UWaterfrontSkin::Show(*Body,false);
        }
        if(Neighbour())Live.Arms->Release();
        Ready=false;
    }
    if(!Ready||Posed!=Frame)
    {
        Ready=false;
        Head=Detail=Support=FVector::ZeroVector;
        Stage->bWaterfrontBody=false;
        Stage->Silhouette.Reset();Stage->InHand.Reset();
        Mesh.Reset();Parts=0;
        if(Neighbour()){Cast.ShowTraveller(false);Stage->Street(Cast,*this);}
        else Stage->Pose(Cast,*Live.Arms,*this);
        const auto At=Neighbour()?Test.Centre:Samples[Frame].Body.Feet;
        Ready&=Parts>0&&!Head.ContainsNaN()&&FVector::Dist(Head,At)<500.;
        if(Detail.ContainsNaN()||FVector::Dist(Detail,At)>500.)Detail=At+FVector(0.,0.,110.);
        Rendered=Ready?Actor().Id:NAME_None;
        Posed=Ready?Frame:INDEX_NONE;
    }
    Aim(Live);
    Stage->Light(*this);
    if(Cut)
    {
        auto* PC=Cast.GetWorld()->GetFirstPlayerController();
        if(PC&&PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        Cut=false;
    }
}

void FYardModels::ResetView()
{
    Orbit=Person()?(YardForge::TwoHands(Held())?65.f:50.f):34.f;
    Pitch=8.f;Zoom=1.f;Focus=0;Cut=true;
}

void FYardModels::Aim(FYard& Live)
{
    const auto& F=Samples[Frame].Body;
    const FVector Root=Neighbour()?Test.Centre:F.Feet;
    const auto Id=Actor().Role==ERole::Dead?Actor().Id:Actor().Rig;
    const bool Fall=Motion()=="down"||Motion()=="sleep"||Motion()=="rise";
    const bool WeaponArc=Motion()=="light"||Motion()=="heavy"||Motion()=="chain"||Motion()=="cleave";
    const bool Pole=Held()=="spear"||Held()=="staff"||Held()=="froststaff"||Held()=="longsword";
    const bool Reach=Person()&&(Pole||YardForge::Bow(Held()));
    const bool Wide=Id=="gryphon"||Id=="lion"||Id=="basilisk"||Id=="hound";
    const bool Tall=Id=="keeper"||Id=="sentinel"||Id=="ferryman";
    const double Z=Id=="gryphon"?135.:Id=="hound"?65.:Id=="lion"||Id=="keeper"?115.:
        Reach||Id=="basilisk"?108.:Tall?102.:91.;
    const double Margin=Id=="gryphon"?219.:Id=="lion"?214.:Id=="keeper"?202.:Id=="basilisk"?186.:
        Tall?170.:Wide?146.:Reach?194.:WeaponArc?178.:154.;
    const double Width=Id=="gryphon"?245.:Wide?175.:Tall?160.:WeaponArc&&Pole?198.:Motion()=="roll"||Fall?151.:125.;
    FVector Pivot=Root+FVector(0.,0.,Z);
    if(Fall&&Ready)Pivot.Z=Root.Z+FMath::Clamp((Head.Z-Root.Z)*.56,50.,Z);
    if(Motion()=="roll"&&F.Action.Kind=="dodge")
    {
        // Follow the tuck without chasing the head round the somersault.
        const double P=F.Action.Progress;
        const double Tuck=FMath::SmoothStep(.07,.32,P)*(1.-FMath::SmoothStep(.69,.94,P));
        Pivot.Z=Root.Z+FMath::Lerp(Z,56.,Tuck);
    }
    if(Focus&&Ready)Pivot=Focus==2?Head:Focus==3?Support:Detail;
    const bool Grip=Focus==1&&Person();
    // With the controls hidden, a longsword study can use the space
    // normally reserved for the title and playhead. Fit the blade below.
    const bool CleanBlade=Live.Cinematic&&Person()&&Held()=="longsword"&&(!Focus||Grip);
    double Radius=Focus?(Focus==2?39.:52.):FMath::Max(Margin,Width/Aspect);
    if(CleanBlade)Radius=Grip?44.:116.;
    const double Distance=Focus?(Grip?512.:410.):815.;
    const double Bearing=BossSequence()?180.:0.;
    const FVector Back=FRotator(Pitch,Bearing+Orbit,0.).Vector();
    Live.View=Test.View=(-Back).Rotation();
    const FRotationMatrix Basis(Test.View);
    const auto Up=Basis.GetUnitAxis(EAxis::Z);
    const auto Right=Basis.GetUnitAxis(EAxis::Y);

    const bool Hands=Focus==RegiaModelView::BothHands&&Stage&&Ready&&Posed==Frame&&Person();
    const double Framing=CleanBlade||(Hands&&Live.Cinematic)?0.:.118;
    if(Hands)
    {
        // The blade can travel outside this view. Keep the palm centres
        // and knuckles in the clear area above the timeline. A sphere
        // around the pair keeps the lens stable when the wrists turn.
        Pivot=(Stage->Palm+Support)*.5;
        const double HandRadius=FVector::Distance(Stage->Palm,Support)*.5+9.;
        const double Room=FMath::Min(.83*Aspect,Live.Cinematic?.82:.54);
        Radius=HandRadius/(Room*FMath::Max(.5,1.-HandRadius/Distance));
    }
    if(Stage&&Ready&&Posed==Frame&&(!Focus||Grip))
    {
        const auto& Points=Grip?Stage->InHand:Stage->Silhouette;
        if(Grip&&!Points.IsEmpty())
        {
            FBox Box(ForceInit);
            for(const auto& P:Points)Box+=P;
            Pivot=Box.GetCenter();
        }
        // The launcher, weapons and boss plates can extend well beyond
        // the body at contact. Intersect the allowed camera shifts in
        // perspective, leaving both the top bar and the timeline clear.
        // Keep the take's resting lens and aim whenever they already fit.
        const double Above=CleanBlade?.89:.69,Below=CleanBlade?.89:.46;
        double Low=-1.e9,High=1.e9,Nearest=1.,WidthNeeded=0.;
        for(const auto& P:Points)
        {
            const auto D=P-Pivot;
            const double Depth=FMath::Max(.01,1.-FVector::DotProduct(D,Back)/Distance);
            Nearest=FMath::Min(Nearest,Depth);
            WidthNeeded=FMath::Max(WidthNeeded,FMath::Abs(FVector::DotProduct(D,Right))/(.88*Aspect*Depth));
            const double Y=FVector::DotProduct(D,Up);
            Low=FMath::Max(Low,Y-Above*Radius*Depth);
            High=FMath::Min(High,Y+Below*Radius*Depth);
        }
        // Every corner gains at least Nearest times the extra radius.
        const double Extra=FMath::Max3(0.,WidthNeeded-Radius,(Low-High)/((Above+Below)*Nearest));
        Radius+=Extra;
        Low-=Above*Extra*Nearest;
        High+=Below*Extra*Nearest;
        const double Offset=FMath::Clamp(-Radius*Framing,Low,FMath::Max(Low,High));
        Pivot+=Up*(Offset+Radius*Framing);
        // Start on the whole drawn item. As the user magnifies it, draw
        // the grip back to the centre instead of cropping away the hand.
        if(Grip)Pivot=FMath::Lerp(Pivot,Detail,FMath::Clamp((double(Zoom)-1.)/1.4,0.,1.));
    }
    Radius/=Zoom;
    Live.Eye=Test.Eye=Pivot+Back*Distance-Up*(Radius*Framing);
    Live.Lens=Test.Lens=float(FMath::RadiansToDegrees(2.*FMath::Atan(Radius*Aspect/Distance)));
}

bool FYardModels::CheckFrame(bool RepeatView)
{
    if(!Stage||!Ready||Posed!=Frame||Test.Lens<=0.f)return false;
    // Independent projection through the actual final camera. Require
    // the correct actor's original geometry even after a backwards seek.
    const double Slope=FMath::Tan(FMath::DegreesToRadians(.5*Test.Lens));
    const auto Visible=[&](const FVector& Point)
    {
        const FVector View=Test.View.UnrotateVector(Point-Test.Eye);
        const double HalfWidth=View.X*Slope;
        const double Height=View.Z*Aspect;
        return View.X>10.&&FMath::Abs(View.Y)<.89*HalfWidth&&
            Height>-.47*HalfWidth&&Height<.70*HalfWidth;
    };
    if(Focus>=3)
    {
        if(!Person()||!Visible(Support))return false;
        if(Focus==RegiaModelView::BothHands&&!Visible(Stage->Palm))return false;
    }
    else
    {
        const auto& Points=Focus==1?Stage->InHand:Stage->Silhouette;
        if(Points.IsEmpty()||(Focus==1&&Points.Num()<8))return false;
        for(const auto& Point:Points)if(!Visible(Point))return false;
    }
    if(RepeatView)return Stage->ProbeEye.Equals(Test.Eye,.025)&&FMath::Abs(Stage->ProbeLens-Test.Lens)<.005f;
    Stage->ProbeEye=Test.Eye;
    Stage->ProbeLens=Test.Lens;
    return true;
}

bool FYardModels::Camera(FMinimalViewInfo& Out)const
{
    Out.Location=Test.Eye;Out.Rotation=Test.View;Out.FOV=Test.Lens;
    Out.AspectRatio=Aspect;
    Out.AspectRatioAxisConstraint=EAspectRatioAxisConstraint::AspectRatio_MaintainXFOV;
    Out.bConstrainAspectRatio=false;
    Out.PostProcessBlendWeight=1.f;
    auto& Grade=Out.PostProcessSettings;
    Grade.bOverride_AutoExposureMethod=true;Grade.AutoExposureMethod=AEM_Manual;
    Grade.bOverride_AutoExposureApplyPhysicalCameraExposure=true;Grade.AutoExposureApplyPhysicalCameraExposure=false;
    Grade.bOverride_AutoExposureBias=true;
    Grade.AutoExposureBias=Stage&&Stage->bWaterfrontBody&&Focus==2?-1.62f:-.97f;
    Grade.bOverride_LocalExposureHighlightContrastScale=true;
    Grade.bOverride_LocalExposureShadowContrastScale=true;
    Grade.LocalExposureHighlightContrastScale=Grade.LocalExposureShadowContrastScale=1.f;
    Grade.bOverride_ColorSaturation=Grade.bOverride_ColorContrast=true;
    Grade.ColorSaturation=Grade.ColorContrast=FVector4(1.,1.,1.,1.);
    Grade.bOverride_BloomIntensity=Grade.bOverride_VignetteIntensity=Grade.bOverride_MotionBlurAmount=true;
    Grade.BloomIntensity=.135f;Grade.VignetteIntensity=.22f;Grade.MotionBlurAmount=0.f;
    return true;
}

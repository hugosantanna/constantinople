#include "YardArms.h"
#include "WaterfrontSkin.h"
#include "Yard.h"
#include "YardMenu.h"
#include "InterfaceStyle.h"
#include "YardForge.h"
#include "YardCreature.h"
#include "Delve.h"
#include "Passers.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Math/RotationMatrix.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

// The colour parameter multiplies hand-dyed vertex colours in linear
// light. Keep the weave, roughness, deep lining and metallic hems intact.
static FLinearColor MantleDye(FName Torso,FName Weapon)
{
    if(Torso=="leather")return YardForge::Launcher(Weapon)?
        FLinearColor(.195f,2.22f,3.55f):FLinearColor(.194f,1.56f,4.19f);
    if(Torso=="robe")return FLinearColor(.315f,1.09f,6.13f);
    if(Torso=="linen")return FLinearColor(1.28f,2.57f,1.85f);
    if(Torso=="lamellar")return FLinearColor(.135f,.76f,1.95f);
    if(Torso=="mail"&&YardForge::TwoHands(Weapon))return FLinearColor(.62f,.68f,2.51f);
    return FLinearColor::White;
}

void FYardMantle::Fit(UPoseableMeshComponent& Body,FName Torso,FName Weapon)
{
    const FLinearColor Wanted=MantleDye(Torso,Weapon);
    if(Wanted==Dye)return;
    if(auto* Skin=UWaterfrontSkin::Find(Body))
    {
        Skin->SetPigment(Wanted);
        Dye=Wanted;
        return;
    }
    auto* Instance=Cloth.Get();
    if(!Instance)
    {
        for(int32 Index=0;Index<Body.GetNumMaterials();++Index)
        {
            auto* Source=Body.GetMaterial(Index);
            if(!Source||Source->GetFName()!="MI_MadderWool")continue;
            Instance=UMaterialInstanceDynamic::Create(Source,&Body);
            if(!Instance)return;
            Slot=Index;
            Original=Source;
            Cloth=Instance;
            Body.SetMaterial(Slot,Instance);
            break;
        }
    }
    if(!Instance)return;
    Instance->SetVectorParameterValue(TEXT("Pigment"),Wanted);
    Dye=Wanted;
}

void FYardMantle::Restore(UPoseableMeshComponent& Body)
{
    if(Dye!=FLinearColor::White)
        if(auto* Skin=UWaterfrontSkin::Find(Body))Skin->SetPigment(FLinearColor::White);
    if(Slot!=INDEX_NONE&&Cloth.IsValid()&&Body.GetMaterial(Slot)==Cloth.Get())
        Body.SetMaterial(Slot,Original.Get());
    *this=FYardMantle{};
}

struct FYardReturnPose
{
    FYardMotionHistory Motion[2];
    RegiaCloth::Mantle Wool;
    FTransform Last=FTransform::Identity;
};

bool FYardArms::Start(APassers& Cast,FYardFigure& Figure,const FYardFighter& Fighter)
{
    if(Figure.Body.IsValid())return true;
    if(!Cast.HasVisitor())return false;
    Figure.Costume=Cast.Traveller.Costume;
    if(Fighter.Side==1)
    {
        // Match a role, not the generated content hash or a particular
        // slot in a street census. Use another standing adult if absent.
        for(const TCHAR* Name:{TEXT("P_Tavern_"),TEXT("P_BreadBuyer_"),TEXT("P_Clerk_")})
        {
            const int32 Index=Cast.Models.IndexOfByPredicate([&](const TObjectPtr<USkeletalMesh>& Model)
            {return Model&&Model->GetName().StartsWith(Name);});
            if(Index!=INDEX_NONE){Figure.Costume=Index;break;}
        }
    }
    if(!Cast.Rigs.IsValidIndex(Figure.Costume))return false;
    FNeighbour Double;
    Double.Costume=Figure.Costume;
    Double.Location=Fighter.Feet;
    Double.Heading=Fighter.Yaw;
    Cast.SpawnFigure(Double);
    Figure.Mantle=FYardMantle{};
    Figure.Body=Double.Body;
    auto* Body=Figure.Body.Get();
    if(!Body)return false;
    Body->SetBoundsScale(1.9f);
    Body->SetForcedLOD(1);
    Body->SetLightingChannels(true,true,false);
    Body->UpdateLODStatus();
    // Restrict the broad reflected key to the two contestants. It never
    // illuminates the square or a passing resident.
    auto* Key=NewObject<UPointLightComponent>(&Cast);
    Key->SetMobility(EComponentMobility::Movable);
    Key->SetLightingChannels(false,true,false);
    Key->SetCastShadows(false);
    Key->SetIntensityUnits(ELightUnits::Candelas);
    Key->SetIntensity(.75f);
    Key->SetAttenuationRadius(338.f);
    Key->SetSourceRadius(62.f);
    Key->SetSoftSourceRadius(87.f);
    Key->SetSpecularScale(.18f);
    Key->SetIndirectLightingIntensity(0.f);
    Key->SetVolumetricScatteringIntensity(0.f);
    Key->SetLightColor(FLinearColor(.98f,.869f,.754f),false);
    Key->RegisterComponent();
    Figure.Fill=Key;
    return true;
}

void FYardArms::Dress(APassers& Cast,FYardFigure& Figure,const FYardFighter& Fighter,bool WornOnly)
{
    auto* Body=Figure.Body.Get();
    if(!Body)return;
    const auto Gear=[&](FName Slot,FName Id,const FTransform& World,bool Visible=true)
    {
        auto& Part=Figure.Pieces.FindOrAdd(Slot);
        auto* Mesh=Part.Mesh.Get();
        if(Id.IsNone()||!Visible)
        {
            if(Mesh)Mesh->SetVisibility(false);
            return;
        }
        if(!Mesh||Part.Id!=Id)
        {
            Mesh=YardForge::Equip(Cast,Mesh,Id);
            if(!Mesh->IsRegistered())
            {
                Mesh->SetLightingChannels(true,true,false);
                Mesh->SetWorldTransform(World);
                Mesh->RegisterComponent();
            }
            Part.Mesh=Mesh;
            Part.Id=Id;
            Part.Draw=0.f;
        }
        if(Slot=="weapon"&&YardForge::Launcher(Id)&&(Figure.Seek?float(Figure.Draw)!=Part.Draw:FMath::Abs(Figure.Draw-Part.Draw)>.0005))
        {
            YardForge::Draw(*CastChecked<UProceduralMeshComponent>(Mesh),Id,Figure.Draw);
            Part.Draw=float(Figure.Draw);
        }
        Mesh->SetVisibility(true);
        Mesh->SetWorldTransform(World);
    };
    const FName Weapon=Fighter.Weapon();
    const FName Cover=YardForge::Launcher(Weapon)||YardForge::TwoHands(Weapon)?NAME_None:Fighter.Shield();
    // Leave both hands free to hold the loaf, pottery or torch in the streets.
    const auto& Act=Fighter.Action;
    const bool Bottle=Act.Kind=="drink"&&Act.Progress>=.157f&&Act.Progress<.869f;
    Gear("flask",Act.Spell,YardForge::Bow(Weapon)?Figure.Right:Figure.Left,Bottle);
    const bool Cross=Weapon=="crossbow";
    const FName Dart=Cross?FName("bolt"):FName("arrow");
    const auto Nock=YardForge::Nock(Weapon,Figure.Draw);
    FTransform Shaft(FQuat(FVector::ForwardVector,-UE_DOUBLE_PI*.5),
        Nock+FVector(0.,YardForge::Length(Dart),0.));
    // During the return stroke, carry the arrow under the drawing fingers.
    // Roll the split nock around the serving before settling onto the rest.
    const double Reload=Act.Progress;
    const bool Carry=!WornOnly&&YardForge::Bow(Weapon)&&Act.Kind=="reload"&&Reload>.24&&Reload<.89;
    if(Carry)
    {
        // Invert the drawing hand offset used by Archery in YardPose.
        const auto Seat=Figure.Weapon.InverseTransformPosition(Figure.Right.GetLocation())+FVector(1.33,-.23,.73);
        auto Tail=FMath::Lerp(Seat,Nock,FMath::SmoothStep(.79,.89,Reload));
        Tail.Y+=.84*FMath::SmoothStep(.745,.812,Reload)*(1.-FMath::SmoothStep(.824,.89,Reload));
        const double Lift=1.-FMath::SmoothStep(.48,.89,Reload);
        const double Rise=(Nock.Z-Tail.Z+1.37*Lift)/FMath::Max(10.,-Tail.Y);
        const FVector Axis=FVector(-.126*Lift,1.,Rise).GetSafeNormal();
        Shaft=FTransform(FQuat::FindBetweenNormals(FVector::RightVector,Axis)*Shaft.GetRotation(),
            Tail+Axis*YardForge::Length(Dart));
    }
    Gear("missile",Dart,Shaft*Figure.Weapon,Figure.Nocked||Carry);

    auto Joint=[&](FName Name){return Body->GetBoneTransform(Body->GetBoneIndex(Name));};
    const auto Chest=Joint("spine_03");
    if(YardForge::Launcher(Weapon))
    {
        auto Mount=YardForge::CaseMount(WornOnly);
        if(WornOnly)
        {
            // The arms swing through the combat mount on a long stride.
            // Sling the case across the shoulders. Let its shoe settle
            // inward as the four folds of wool beneath it draw in.
            auto Space=[&](FName Name,double Limit)
            {
                const int32 Bone=Body->GetBoneIndex(Name);
                if(Bone==INDEX_NONE)return 0.;
                return Limit+Chest.InverseTransformPosition(Body->GetBoneTransform(Bone).GetTranslation()).Y;
            };
            const double Back=FMath::Min(Space("wool_06_06",25.),Space("wool_07_08",26.));
            const double Hem=FMath::Min(Space("wool_08_09",29.),Space("wool_09_09",31.));
            const double Settle=FMath::Clamp(.02*FMath::Min(Back,Hem),0.,.22);
            Mount.SetRotation(FQuat(FVector::ForwardVector,Settle)*Mount.GetRotation());
            const FName Pack=Cross?FName("boltpack"):Weapon=="longbow"?FName("longpack"):FName("bowpack");
            Gear("quiver",Pack,Mount*Chest,!Figure.TightCamera);
        }
        else
        {
            if(Figure.VaultPlayer&&!Fighter.Menu&&Act.Kind=="dodge")
            {
                // The belt loop pivots. Let the case trail out along the
                // roll axis instead of pinning its fletching under the hip.
                const double U=FMath::SmoothStep(.11,.39,double(Act.Progress))-
                    FMath::SmoothStep(.73,.967,double(Act.Progress));
                const FVector Pivot(-20.,-4.,0.);
                const auto Swing=FQuat(FVector::UpVector,-60.*U*UE_DOUBLE_PI/180.)*
                    FQuat(FVector::ForwardVector,-34.*U*UE_DOUBLE_PI/180.);
                Mount=Mount*FTransform(Swing,Pivot-Swing.RotateVector(Pivot));
            }
            Gear("quiver",Cross?FName("boltcase"):FName("bowcase"),Mount*Joint("pelvis"));
        }
    }
    else Gear("quiver",NAME_None,FTransform::Identity);
    auto Frame=[&](FName Start,FName End)
    {
        const FVector Origin=Joint(Start).GetTranslation();
        const FVector Axis=Joint(End).GetTranslation()-Origin;
        const auto Rotation=FRotationMatrix::MakeFromZY(Axis,Chest.GetRotation().GetAxisY()).ToQuat();
        return FTransform(Rotation,Origin);
    };
    if(WornOnly&&!YardForge::Launcher(Weapon)&&!YardForge::TwoHands(Weapon))
    {
        // The sling pivots under the collar. Follow the wool behind the
        // satchel as it lifts in a turn, with less weight on the hem.
        auto Depth=[&](FName Name)
        {
            const int32 Bone=Body->GetBoneIndex(Name);
            if(Bone==INDEX_NONE)return 30.;
            return -Chest.InverseTransformPosition(Body->GetBoneTransform(Bone).GetTranslation()).Y;
        };
        const double Tilt=.75*Depth("wool_07_02")+.075*Depth("wool_09_06")+1.4;
        const double Swing=FMath::DegreesToRadians(FMath::Clamp(Tilt,12.,26.));
        const FQuat Hinge=FQuat(FVector::ForwardVector,-Swing)*FQuat(FVector::UpVector,UE_DOUBLE_PI);
        const FVector Pin(-6.,-18.7,30.);
        const auto ShoulderShield=FTransform(Hinge,Pin-Hinge.RotateVector(FVector(0.,-3.,28.)))*Chest;
        const FName Slung=Cover=="kite"?FName("slingkite"):Cover=="roundshield"?FName("slinground"):
            Cover=="buckler"?FName("slingbuckler"):NAME_None;
        Gear("shield",Slung,ShoulderShield,!Figure.TightCamera);
        const FName Bundled=Weapon=="sword"?FName("sheathsword"):Weapon=="emberblade"?FName("sheathfire"):
            Weapon=="axe"?FName("slingaxe"):Weapon=="mace"?FName("slingmace"):NAME_None;
        Gear("weapon",Bundled,ShoulderShield,!Figure.TightCamera);
    }
    else
    {
        Gear("shield",Cover,Figure.Shield,!WornOnly);
        Gear("weapon",Weapon,Figure.Weapon,!WornOnly);
    }
    const FName Head=UWaterfrontSkin::Find(*Body)?NAME_None:Fighter.Gear.FindRef("head");
    const auto Torso=Fighter.Gear.FindRef("torso");
    const auto Hands=Fighter.Gear.FindRef("hands");
    const auto Legs=Fighter.Gear.FindRef("legs");
    const auto Boots=Fighter.Gear.FindRef("feet");
    if(Fighter.Side==0)Figure.Mantle.Fit(*Body,Torso,Weapon);
    Gear("head",Head,Joint("head"));
    Gear("torso",Torso,Chest);
    Gear("hands_r",Hands,Frame("hand_r","lowerarm_r"));
    Gear("hands_l",Hands,Frame("hand_l","lowerarm_l"));
    auto Knee=[&](FName Foot,FName Calf)
    {
        return FTransform(Frame(Foot,Calf).GetRotation(),Joint(Calf).GetTranslation());
    };
    Gear("legs_r",Legs,Knee("foot_r","calf_r"));
    Gear("legs_l",Legs,Knee("foot_l","calf_l"));
    Gear("feet_r",Boots,Frame("foot_r","calf_r"));
    Gear("feet_l",Boots,Frame("foot_l","calf_l"));
    // The hand, foot and toe have their own rotations. Keep the palm
    // and sole on the skinned resident and hide stale pieces on unequip.
    const FName RightHand=Hands=="wraps"?FName("wrap_r"):Hands=="gloves"?FName("mail_r"):NAME_None;
    const FName LeftHand=Hands=="wraps"?FName("wrap_l"):Hands=="gloves"?FName("mail_l"):NAME_None;
    const FName Vamp=Boots=="boots"?FName("boot_vamp"):Boots=="greaves"?FName("plate_vamp"):
                     Boots=="sandals"?FName("lace_vamp"):NAME_None;
    const FName Toe=Boots=="boots"?FName("boot_toe"):Boots=="greaves"?FName("plate_toe"):
                    Boots=="sandals"?FName("lace_toe"):NAME_None;
    Gear("backhand_r",RightHand,Joint("hand_r"));
    Gear("backhand_l",LeftHand,Joint("hand_l"));
    Gear("instep_r",Vamp,Joint("foot_r"));
    Gear("instep_l",Vamp,Joint("foot_l"));
    Gear("toe_r",Toe,Joint("ball_r"));
    Gear("toe_l",Toe,Joint("ball_l"));
    // The coat stands proud of the tunic. Without it, bring the pendant
    // back to the breast and shorten the return of the cord at the neck.
    const bool Tunic=Torso.IsNone();
    const double Pendant=Tunic?(Fighter.Side==0?18.86:20.76):23.3;
    const double ReturnDepth=Tunic?(Fighter.Side==0?.76:.774):1.;
    Gear("charm",Fighter.Gear.FindRef("charm"),
         FTransform(FQuat::Identity,FVector(0.,Pendant,14.1),FVector(1.,ReturnDepth,1.))*Chest);

    if(WornOnly)return;
    const bool Launcher=YardForge::Launcher(Weapon);
    FVector LocalTip(0.,0.,YardForge::Length(Weapon));
    if(Weapon=="axe")LocalTip.Y=19.;
    if(Launcher)LocalTip=Cross?FVector(0.,42.,3.11):FVector(-2.13,10.,5.36);
    const FVector Tip=Figure.Weapon.TransformPosition(LocalTip);
    Figure.Sockets.Add("haft",Figure.Weapon.GetLocation());
    Figure.Sockets.Add("tip",Tip);
    Figure.Sockets.Add("muzzle",Launcher?Figure.Weapon.TransformPosition(Nock+FVector(0.,YardForge::Length(Dart),0.)):Tip);
    Figure.Sockets.Add("hand",YardForge::Bow(Weapon)?Figure.Right.GetLocation():Figure.Left.GetLocation());
    Figure.Sockets.Add("right",Figure.Right.GetLocation());
    Figure.Sockets.Add("left",Figure.Left.GetLocation());
    Figure.Sockets.Add("nock",Figure.Weapon.TransformPosition(Nock));
    Figure.Sockets.Add("shield",Cover.IsNone()?Figure.Left.GetLocation():
        Figure.Shield.TransformPosition(FVector(0.,Cover=="buckler"?17.5:20.2,0.)));
    Figure.Sockets.Add("chest",Chest.TransformPosition(FVector(0.,11.,10.)));
    Figure.Sockets.Add("eyes",Joint("head").TransformPosition(FVector(0.,10.,1.8)));
    if(Figure.VaultPlayer)
    {
        Figure.Sockets.Add("blade_y",Figure.Weapon.TransformPosition(FVector(0.,30.,0.)));
        Figure.Sockets.Add("pelvis",Joint("pelvis").GetLocation());
        Figure.Sockets.Add("shoulder_l",Joint("upperarm_l").GetLocation());
        Figure.Sockets.Add("shoulder_r",Joint("upperarm_r").GetLocation());
        Figure.Sockets.Add("elbow_r",Joint("lowerarm_r").GetLocation());
        Figure.Sockets.Add("elbow_l",Joint("lowerarm_l").GetLocation());
    }
    if(Figure.Footwork.Beat!=INDEX_NONE)
    {
        Figure.Sockets.Add("ankle_l",Joint("foot_l").GetLocation());
        Figure.Sockets.Add("ankle_r",Joint("foot_r").GetLocation());
        Figure.Sockets.Add("toe_l",Joint("ball_l").GetLocation());
        Figure.Sockets.Add("toe_r",Joint("ball_r").GetLocation());
    }
    if(Fighter.Menu)
    {
        // Callouts follow visible surfaces under the orbit camera. The
        // traveller faces the viewer, so his right arm is on screen left.
        auto Mark=[&](FName Slot,const FTransform& FrameAt,FVector At)
        {
            Figure.Sockets.Add(Slot,FrameAt.TransformPosition(At));
        };
        Mark("uiHead",Joint("head"),FVector(-6.,6.5,11.3));
        Mark("uiTorso",Chest,FVector(-12.8,18.6,9.3));
        Mark("uiCharm",Chest,FVector(0.,Pendant+.7*ReturnDepth,14.1));
        Mark("uiHands",Frame("hand_l","lowerarm_l"),FVector(0.,6.,10.));
        Mark("uiHandsR",Frame("hand_r","lowerarm_r"),FVector(0.,6.,10.));
        Mark("uiLegs",Knee("foot_r","calf_r"),FVector(0.,7.3,-3.7));
        Mark("uiFeet",Frame("foot_l","calf_l"),FVector(0.,6.7,18.1));
        const auto At=Cross?FVector(0.,29.5,3.11):YardForge::Bow(Weapon)?
            FVector(0.,-4.6,36.9):FVector(0.,Weapon=="axe"?7.3:0.,LocalTip.Z*(Weapon=="spear"?.57:.73));
        Mark("uiWeapon",Figure.Weapon,At);
    }
}

void FYardArms::Update(APassers& Cast,const FYard& Game,float Dt,const FVector& StrikeSeat,TOptional<FQuat> StrikeGuard,int32 OnlySide)
{
    if(!Game.Active()){Release();return;}
    if(Home.Get()!=&Cast)
    {
        Release();
        Home=&Cast;
        Cast.Wool.ready=false;
    }
    // The review reuses the live meshes. Never let a scrub advance the
    // paused fighter's step, interpolate its shield or pull on its cloak.
    if(Game.TestOnly&&!ReturnPose)
    {
        ReturnPose=MakeShared<FYardReturnPose>();
        for(int32 I=0;I<2;++I)ReturnPose->Motion[I]=Figures[I];
        ReturnPose->Wool=Cast.Wool;
        ReturnPose->Last=Cast.WoolLast;
    }
    else if(!Game.TestOnly&&ReturnPose)
    {
        for(int32 I=0;I<2;++I)static_cast<FYardMotionHistory&>(Figures[I])=ReturnPose->Motion[I];
        Cast.Wool=ReturnPose->Wool;
        Cast.WoolLast=ReturnPose->Last;
        Cast.NextRoofTest=0.f;
        ReturnPose.Reset();
    }
    Cast.ShowTraveller(false);
    const bool Preview=Game.HuntPreview();
    const bool Live=Game.Hunting()&&!Game.Fighters[0].Menu&&!Game.Fighters[1].Creature.IsNone();
    if(!Preview&&!Live&&Creature){Creature->Release();Creature.Reset();}
    for(int32 Side=0;Side<2;++Side)
    {
        auto& Figure=Figures[Side];
        const auto& Fighter=Game.Fighters[Side];
        const bool Excluded=OnlySide!=INDEX_NONE&&OnlySide!=Side;
        const bool Hide=Excluded||Game.ChapterInsert||(Side==1&&(Game.Vault||Game.Fighters[0].Menu||Game.Page=="chapter"));
        const bool Monster=(Side==0&&Preview)||(Side==1&&Live);
        if(Hide||Monster)
        {
            if(auto* Body=Figure.Body.Get())
            {
                Body->SetVisibility(false);
                UWaterfrontSkin::Show(*Body,false);
            }
            if(auto* Key=Figure.Fill.Get())Key->SetVisibility(false);
            for(auto& Pair:Figure.Pieces)if(auto* Mesh=Pair.Value.Mesh.Get())Mesh->SetVisibility(false);
            if(Monster&&!Excluded)
            {
                if(!Creature)Creature=MakeShared<FYardCreature>();
                Creature->Update(Cast,Preview?Game.Profile.Quarry:Fighter.Creature,Fighter,
                    Preview?210.:Game.Range,Dt,Figure.Sockets);
            }
            continue;
        }
        if(!Start(Cast,Figure,Fighter))continue;
        auto* Body=Figure.Body.Get();
        const bool Fitting=Fighter.Menu&&Side==0&&Game.Page=="menu"&&Game.Menu&&RegiaInterface::IronActive();
        const FName Part=Fitting&&Game.Tab=="gear"?Game.Menu->PreviewPart(Game):NAME_None;
        const float OpenArm=Part=="torso"||Part=="legs"||Part=="hands"||Part=="charm"?1.f:0.f;
        Figure.DisplayArm=!Fitting||Dt<=0.f?OpenArm:
            FMath::FInterpConstantTo(Figure.DisplayArm,OpenArm,Dt,5.5f);
        Figure.VaultPlayer=Side==0&&Game.Vault.IsValid();
        Figure.StrikeSeat=Figure.VaultPlayer?StrikeSeat:FVector::ZeroVector;
        Figure.StrikeGuard=Figure.VaultPlayer?StrikeGuard:TOptional<FQuat>{};
        Figure.Footwork=Figure.VaultPlayer?Game.Vault->Read().Footwork:FDelveStride{};
        const double Facing=Figure.VaultPlayer?Figure.Footwork.Turn.Facing:Fighter.Yaw;
        const FTransform Carrier(FRotator(0.,Facing-90.,0.),Fighter.Feet);
        Body->SetVisibility(true);
        Body->SetWorldTransform(Carrier);
        if(auto* Key=Figure.Fill.Get())
        {
            Key->SetVisibility(true);
            // Lift the face under a helmet. Channel 1 illuminates the
            // fittings without washing out the paving behind the subject.
            Key->SetWorldLocation(Carrier.TransformPosition(Fitting?FVector(-48.,123.,157.):FVector(81.,132.,174.)));
            Key->SetIntensity(Fitting?42.f:Fighter.Menu?8.f:1.7f);
        }
        const auto& Rig=Cast.Rigs[Figure.Costume];
        if(Body->BoneSpaceTransforms.Num()!=Rig.Joints)continue;
        // Match reactions to the authoritative hit, including a successful
        // parry that has already replaced the attacker's action with stagger.
        const auto& Other=Game.Fighters[1-Side];
        Figure.Seek=Game.TestOnly&&!Game.Vault&&Dt<=0.f;
        if(Figure.Seek)Figure.CheckedGap=0.;
        Figure.Gap=FVector::Dist2D(Fighter.Feet,Other.Feet);
        Figure.HasGuard=Other.Guarding;
        Figure.OtherWeapon=Other.Weapon();
        Figure.OpposingCreature=Other.Creature;
        Figure.OpposingGuard=FMath::Clamp(Other.GuardTime*12.,0.,1.);
        Figure.OpposingShield=Other.Shield();
        Figure.Turned=false;
        Figure.GuardImpact=Figure.BladeImpact=-1.;
        for(const auto& Event:Game.Events)
        {
            const double Age=Game.Clock-Event.Clock;
            if(Age<0.||Age>.73||(Event.Kind!="parry"&&Event.Kind!="block"))continue;
            if(Event.Target==Side){Figure.GuardImpact=Age;continue;}
            if(Event.Actor!=Side||!Event.Spell.IsNone()||Event.Weapon!=Fighter.Weapon())continue;
            const bool Parry=Event.Kind=="parry"&&Fighter.Action.Kind=="stagger";
            const bool Block=Event.Kind=="block"&&Event.Action==Fighter.Action.Kind&&Fighter.Action.Fired;
            if(!(Parry||Block)||Age>Fighter.Action.Elapsed+.025)continue;
            Figure.Turned=Parry;
            Figure.BladeImpact=Age;
            Figure.BindKind=Event.Action;
            Figure.OpposingShield=Event.Shield;
        }
        // The Vault keeps a separate event history. Feed the native shield
        // give and two-handed deflection without replaying a Yard event.
        if(Side==0&&Game.Vault)
            if(const auto* Stop=Game.Vault->Read().LastCatch())
                Figure.GuardImpact=Game.Clock-Stop->Time;
        if(Figure.BladeImpact<0.)Figure.CheckedGap=0.;
        else if(Figure.CheckedGap<=0.)Figure.CheckedGap=Figure.Gap;
        Pose(Figure,Fighter,*Cast.Models[Figure.Costume],Rig,Dt);
        if(Figure.VaultPlayer&&!Fighter.Menu&&Fighter.Action.Kind=="dodge")Cast.Wool.ready=false;
        else if(Side==0)Cast.Drape(Body,Carrier,Rig,Dt,Figure.Run);
        Body->RefreshBoneTransforms();
        if(Side==0)UWaterfrontSkin::Fit(*Body);
        Dress(Cast,Figure,Fighter);
    }
}

void FYardArms::TraceResident(bool Visible)
{
    // These are the same components driven by Pose and Dress. Nothing in
    // the street, the monster rigs or the luminous trails writes this mask.
    auto& Figure=Figures[0];
    if(auto* Body=Figure.Body.Get())
    {
        Body->SetRenderCustomDepth(Visible);
        if(auto* Skin=UWaterfrontSkin::Find(*Body))Skin->SetOutline(Visible);
    }
    for(auto& Pair:Figure.Pieces)
        if(auto* Mesh=Pair.Value.Mesh.Get())Mesh->SetRenderCustomDepth(Visible&&Mesh->IsVisible());
}

FVector FYardArms::Socket(int32 Side,FName Slot) const
{
    return Side>=0&&Side<2?Figures[Side].Sockets.FindRef(Slot):FVector::ZeroVector;
}

void FYardArms::CheckLongsword(int32 Side,FString& Report,int32 StrikeFrame) const
{
    const auto* Weapon=Figures[Side].Pieces.Find("weapon");
    const auto* Part=Weapon?Cast<UStaticMeshComponent>(Weapon->Mesh.Get()):nullptr;
    const UStaticMesh* Blade=Part?Part->GetStaticMesh().Get():nullptr;
    if(!Blade||!Part->IsRegistered()||!Part->IsVisible()||Blade->GetFName()!="SM_Rosette_Regia"||
       !Part->GetMaterial(0)||Part->GetMaterial(0)->GetFName()!="M_Rosette"||
       Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision||Blade->GetNumLODs()!=3)
    {
        Report+=TEXT("FAILED native longsword, material, visibility, collision or LODs\n");
        return;
    }
    // Compare the component that actually draws with the rig and the
    // combat sweep. A gesture can temporarily release either hand.
    const auto Gap=[&](FName Model,FName Rig)
    {
        return FVector::Distance(Part->GetSocketLocation(Model),Socket(Side,Rig));
    };
    const double Haft=Gap("Grip_R","haft"),Tip=Gap("Tip","tip");
    const double Lead=Gap("Grip_R","right"),Rear=Gap("Grip_L","left");
    const bool Strike=StrikeFrame!=INDEX_NONE;
    const bool Fits=Haft<.05&&Tip<.05&&(!Strike||(Lead<.05&&Rear<.05));
    Report+=FString::Printf(TEXT("%s SM_Rosette_Regia M_Rosette lods=3 side=%d haft_cm=%.3f tip_cm=%.3f right_cm=%.3f left_cm=%.3f"),
        Fits?(Strike?TEXT("grip"):TEXT("PASS")):TEXT("FAILED"),Side,Haft,Tip,Lead,Rear);
    if(Strike)Report.Appendf(TEXT(" frame=%d"),StrikeFrame);
    Report+=TEXT("\n");
}

int32 FYardArms::CreatureParts() const
{
    return Creature?Creature->Count():0;
}

void FYardArms::Release()
{
    if(Creature){Creature->Release();Creature.Reset();}
    for(auto& Figure:Figures)
    {
        for(auto& Pair:Figure.Pieces)if(auto* Mesh=Pair.Value.Mesh.Get())Mesh->DestroyComponent();
        if(auto* Body=Figure.Body.Get())
        {
            UWaterfrontSkin::Release(*Body);
            Body->DestroyComponent();
        }
        if(auto* Key=Figure.Fill.Get())Key->DestroyComponent();
        Figure=FYardFigure();
    }
    if(auto* Cast=Home.Get())Cast->Wool.ready=false;
    ReturnPose.Reset();
    Home.Reset();
}

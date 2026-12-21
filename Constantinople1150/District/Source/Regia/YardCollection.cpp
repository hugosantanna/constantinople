#include "YardCollection.h"
#include "InterfaceStyle.h"
#include "YardForge.h"
#include "YardForgeTools.h"
#include "Camera/CameraTypes.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/RectLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GameFramework/PlayerController.h"
#include "ProceduralMeshComponent.h"
#include "StaticMeshResources.h"

const TArray<FName>& FYardCollection::Items()
{
    // Stable order for captures. Keep the inventory order ahead of the
    // consumables, ammunition and cases that have no inventory slots.
    static const TArray<FName> Catalogue={
        "sword","axe","longsword","mace","staff","spear","bow","longbow",
        "crossbow","emberblade","froststaff","buckler","roundshield","kite",
        "hood","helm","ridge","linen","leather","mail","lamellar","robe",
        "wraps","bracers","gloves","hose","chausses","scales","sandals","boots","greaves",
        "sun","wave","owl","balance","knot","fare",
        "red","blue","green","arrow","bolt","bowcase","boltcase"
    };
    return Catalogue;
}

namespace RegiaCollection
{
    // Look along +X. The isolated stage sits well above the highest roof.
    // A fixed position and lens keep the lights and metal reflections steady.
    static const FVector Focus(0.,0.,48000.);
    constexpr double Distance=520.,HalfHeight=.173;
    struct FAngle
    {
        double Face,Dip,Slant;
    };

    static FAngle Portrait(FName Id)
    {
        // Camera left is the hilt. Long pieces use the full diagonal.
        if(Id=="sword"||Id=="longsword"||Id=="emberblade")return {13.,-4.,-48.};
        if(Id=="spear"||Id=="staff"||Id=="arrow"||Id=="bolt")
            return {Id=="arrow"?81.:11.,-3.,-54.};
        if(Id=="axe")return {14.,-6.,-32.};
        if(Id=="mace"||Id=="froststaff")return {17.,-7.,-43.};
        if(Id=="crossbow")return {-37.,-45.,2.};
        if(YardForge::Bow(Id))return {14.,-5.,-37.};
        if(Id=="bowcase"||Id=="boltcase")return {21.,-9.,-21.};
        if(Id=="sun"||Id=="wave"||Id=="owl"||Id=="balance"||Id=="knot"||Id=="fare")
            return {96.,-4.,0.};
        if(Id=="roundshield"||Id=="buckler"||Id=="kite")return {105.,-6.,0.};
        if(Id=="hood"||Id=="helm"||Id=="ridge")return {116.,-7.,0.};
        if(Id=="boots"||Id=="greaves"||Id=="sandals")return {132.,-12.,0.};
        if(Id=="gloves"||Id=="wraps")return {112.,-8.,-11.};
        if(Id=="linen"||Id=="leather"||Id=="mail"||Id=="lamellar"||Id=="robe")
            return {102.,-5.,0.};
        return {108.,-11.,0.};
    }

    // The necklace and the shaft can be several times longer than the
    // detail a player wants to examine. These points use the same model
    // coordinates as the fitted gear. Only the full-length view is centred
    // on the bounding box.
    static FVector DetailAt(FName Id,const FBox& Bounds)
    {
        const auto At=[&](double Fraction)
        {
            auto Point=Bounds.GetCenter();
            Point.Z=FMath::Lerp(Bounds.Min.Z,Bounds.Max.Z,Fraction);
            return Point;
        };
        if(Id=="sun"||Id=="wave"||Id=="owl"||Id=="balance"||Id=="knot"||Id=="fare")
            return FVector::ZeroVector;
        if(Id=="sword"||Id=="longsword"||Id=="emberblade")return FVector(0.,0.,7.6);
        if(Id=="axe")return At(.86);
        if(Id=="mace")return At(.866);
        if(Id=="spear"||Id=="staff"||Id=="froststaff")return At(.877);
        if(Id=="bolt"||Id=="arrow")return At(.914);
        if(Id=="bowcase"||Id=="boltcase")return At(.825);
        if(YardForge::Bow(Id))return FVector(0.,0.,4.5);
        if(Id=="crossbow")return FVector(0.,4.,1.6);
        if(Id=="red"||Id=="green"||Id=="blue")return At(.204);
        return Bounds.GetCenter();
    }

    static void Cut(AActor* Owner)
    {
        if(!Owner||!Owner->GetWorld())return;
        auto* PC=Owner->GetWorld()->GetFirstPlayerController();
        if(PC&&PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }

    static UProceduralMeshComponent* Backdrop(AActor& Owner)
    {
        auto* Part=NewObject<UProceduralMeshComponent>(&Owner,NAME_None,RF_Transient);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetCanEverAffectNavigation(false);
        Part->SetAffectDynamicIndirectLighting(false);
        Part->SetCastShadow(false);
        Part->SetLightingChannels(false,true,false);
        Part->SetWorldLocation(Focus);
        Part->RegisterComponent();
        return Part;
    }

    static URectLightComponent* Card(AActor& Owner,FVector Location,double Width,double Height,
                                    float Power,FLinearColor Colour,bool Key=false,bool Backdrop=false)
    {
        auto* Light=NewObject<URectLightComponent>(&Owner,NAME_None,RF_Transient);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetLightingChannels(false,Backdrop,!Backdrop);
        Light->SetIntensityUnits(ELightUnits::Candelas);
        Light->SetIntensity(Power);
        Light->SetAttenuationRadius(Backdrop?900.f:495.f);
        Light->SetSourceWidth(float(Width));
        Light->SetSourceHeight(float(Height));
        Light->SetLightColor(Colour,false);
        Light->SetCastShadows(Key);
        Light->SetIndirectLightingIntensity(0.f);
        Light->SetVolumetricScatteringIntensity(0.f);
        Light->SetWorldLocationAndRotation(Focus+Location,(-Location).Rotation());
        Light->RegisterComponent();
        return Light;
    }

    static void Backing(UProceduralMeshComponent& Paper)
    {
        // A softly lit falloff behind the object. The last bands extend
        // beyond an ultrawide viewport, even at the smallest zoom.
        YardForge::FBench B;
        const uint32 Dye=RegiaInterface::IronActive()?0x646564:RegiaInterface::FolioActive()?0x525d8b:0x4b707c;
        auto Span=[](double T){return T*(255.+1800.*FMath::Pow(T*T,4.));};
        B.Grid(YardForge::EFinish::Cloth,49,65,false,[&](int32 I,int32 J)->YardForge::FPoint
        {
            const double Y=Span(J/32.-1.);
            const double Z=Span(1.-I/24.);
            const double D=FMath::Square((Y+14.)/154.)+FMath::Square((Z-9.)/103.);
            return {{238.,Y,Z},Dye,.078+.92*FMath::Exp(-1.51*D)};
        });
        B.Apply(Paper);
    }
}

struct FYardCollectionStage
{
    TWeakObjectPtr<AActor> Host;
    TWeakObjectPtr<UMeshComponent> Piece;
    TWeakObjectPtr<UProceduralMeshComponent> Paper;
    TArray<TWeakObjectPtr<URectLightComponent>> Lights;
    FName Current;
    RegiaCollection::FAngle Profile{};
    FVector Detail=FVector::ZeroVector,Pan=FVector::ZeroVector;
    FBox Local{ForceInit};
    int32 Faces=0;
    double Outer=0.,Rim=0.;
    float Aspect=16.f/9.f;
    float Zoom=1.f;
    static constexpr int32 Bands=64;
    double Radius[Bands]{};

    void SetUp(AActor& Owner)
    {
        using namespace RegiaCollection;
        Host=&Owner;
        Paper=Backdrop(Owner);
        Backing(*Paper.Get());

        // A broad warm key, cool fill and two narrow reflection strips.
        // Only the key casts shadows. The paper has an independent light.
        Lights.Add(Card(Owner,{-173.,-118.,122.},145.,181.,32.f,{1.f,.892f,.766f},true));
        Lights.Add(Card(Owner,{-170.,155.,22.},98.,216.,13.f,{.63f,.805f,1.f}));
        Lights.Add(Card(Owner,{91.,128.,98.},38.,185.,25.f,{.65f,.852f,1.f}));
        Lights.Add(Card(Owner,{60.,-148.,13.},24.,152.,19.f,{1.f,.724f,.449f}));
        Lights.Add(Card(Owner,{-92.,0.,0.},258.,247.,22.f,{.808f,.935f,1.f},false,true));
    }

    ~FYardCollectionStage()
    {
        for(auto& Light:Lights)if(auto* L=Light.Get())L->DestroyComponent();
        if(auto* M=Piece.Get())M->DestroyComponent();
        if(auto* P=Paper.Get())P->DestroyComponent();
    }

    bool Load(FName Id)
    {
        auto* Mesh=YardForge::Equip(*Host.Get(),Piece.Get(),FYardCollection::Exhibit(Id));
        Piece=Mesh;
        Mesh->SetVisibility(false);
        if(!Mesh->IsRegistered())
        {
            Mesh->SetAffectDynamicIndirectLighting(false);
            Mesh->SetLightingChannels(false,false,true);
            Mesh->SetWorldLocation(RegiaCollection::Focus);
            Mesh->RegisterComponent();
        }
        Current=NAME_None;
        Faces=0;
        Local.Init();
        // Read only positions to frame the actual blade. The renderer
        // keeps the original static mesh, tangents, material and LODs.
        TArray<FVector> Points;
        if(auto* Static=Cast<UStaticMeshComponent>(Mesh))
        {
            const UStaticMesh* Blade=Static->GetStaticMesh();
            const auto* Data=Blade?Blade->GetRenderData():nullptr;
            if(!Data||Data->LODResources.IsEmpty()||!Blade->bAllowCPUAccess)return false;
            const auto& Lod=Data->LODResources[0];
            const auto& Buffer=Lod.VertexBuffers.PositionVertexBuffer;
            if(!Buffer.GetVertexData())return false;
            Faces=Lod.GetNumTriangles();
            Points.Reserve(Buffer.GetNumVertices());
            for(uint32 I=0;I<Buffer.GetNumVertices();++I)Points.Emplace(Buffer.VertexPosition(I));
        }
        else
        {
            auto* Made=CastChecked<UProceduralMeshComponent>(Mesh);
            for(int32 I=0;I<Made->GetNumSections();++I)
            {
                const auto* S=Made->GetProcMeshSection(I);
                if(!S||!S->bSectionVisible||S->ProcIndexBuffer.Num()%3)return false;
                Faces+=S->ProcIndexBuffer.Num()/3;
                for(const auto& V:S->ProcVertexBuffer)Points.Add(V.Position);
            }
        }
        for(const auto& Point:Points)
        {
            if(Point.ContainsNaN())return false;
            Local+=Point;
        }
        if(!Faces||!Local.IsValid||Local.GetSize().Z<.01)return false;

        // Enclose the mesh in a stack of short coaxial cylinders. Compute
        // once per selection from the actual triangles, including strings,
        // bosses and buckles. Their envelope is invariant under rotation.
        for(auto& R:Radius)R=0.;
        Outer=0.;
        const auto Centre=Local.GetCenter();
        const double Rate=Bands/Local.GetSize().Z;
        for(const auto& Point:Points)
        {
            const int32 J=FMath::Clamp(int32((Point.Z-Local.Min.Z)*Rate),0,Bands-1);
            Radius[J]=FMath::Max(Radius[J],FVector::DistSquared2D(Point,Centre));
            Outer=FMath::Max(Outer,FVector::DistSquared(Point,Centre));
        }
        for(auto& R:Radius)R=FMath::Sqrt(R);
        Outer=FMath::Sqrt(Outer);
        Current=Id;
        Profile=RegiaCollection::Portrait(Id);
        Detail=RegiaCollection::DetailAt(Id,Local)-Centre;
        const bool Open=Id=="linen"||Id=="leather"||Id=="mail"||Id=="lamellar"||
            Id=="robe"||Id=="bracers"||Id=="hose"||Id=="chausses"||Id=="scales";
        Rim=Open?.83*FMath::Min(Local.GetExtent().X,Local.GetExtent().Y):0.;
        RegiaCollection::Cut(Host.Get());
        return true;
    }

    double Fit(const FQuat& Slant) const
    {
        // Project the extreme point of each band onto each padded frustum
        // plane. A point is inside if Scale * (Y / tan(FOV/2) - X) <= D.
        // The four inequalities include the depth of the near edge of a rim.
        using namespace RegiaCollection;
        const double Side=1./(.65*HalfHeight*Aspect),Top=1./(.729*HalfHeight);
        const double H=Local.GetExtent().Z;
        double Limit=0.;
        for(const auto& P:{FVector(-1.,Side,0.),FVector(-1.,-Side,0.),
                           FVector(-1.,0.,Top),FVector(-1.,0.,-Top)})
        {
            const auto N=Slant.UnrotateVector(P);
            const double Axis=N.Size2D();
            for(int32 I=0;I<Bands;++I)
            {
                const double Edge=H*(2.*(I+(N.Z>0.?1.:0.))/Bands-1.);
                Limit=FMath::Max(Limit,Radius[I]*Axis+Edge*N.Z);
            }
        }
        // A pole turned end-on still has to fit inside the studio, clear
        // of the rear light cards and the paper behind the piece.
        return FMath::Min(Distance/Limit,129./Outer);
    }

    void Pose(float Yaw,float Tilt)
    {
        using namespace RegiaCollection;
        constexpr double Rad=UE_DOUBLE_PI/180.;
        const FQuat Slant=FQuat(FVector::ForwardVector,Profile.Slant*Rad)*
            FQuat(FVector::RightVector,(Profile.Dip+Tilt)*Rad);
        const FQuat Rotation=Slant*FQuat(FVector::UpVector,(Profile.Face+Yaw)*Rad);
        const double Scale=Fit(Slant);
        const auto Position=Focus-Rotation.RotateVector(Local.GetCenter()*Scale);
        // Slide the camera laterally during the first octave of zoom. The
        // work stays fixed under the soft boxes as its detail comes forward.
        // Through an open cuff at high magnification, centre on the near
        // rim instead of empty air. Its offset stays steady while spinning.
        auto Aim=Rotation.RotateVector(Detail);
        if(Rim>0.)Aim-=Slant.GetAxisX()*(Rim*FMath::SmoothStep(32.,72.,FMath::Abs(double(Tilt))));
        Pan=Aim*(Scale*FMath::SmoothStep(1.,1.94,double(Zoom)));
        Pan.X=0.;
        Piece->SetWorldTransform(FTransform(Rotation,Position,FVector(Scale)));
        Piece->SetVisibility(true);
    }
};

FName FYardCollection::Exhibit(FName Id)
{
    // On the skeleton the rig supplies the moving hand and foot.
    // At the bench join the matching fingertips or sole to the cuff
    // while keeping the real inventory key for labels and interaction.
    return Id=="wraps"?FName("showwraps"):Id=="gloves"?FName("showgloves"):
        Id=="boots"?FName("showboots"):Id=="greaves"?FName("showgreaves"):
        Id=="sandals"?FName("showsandals"):Id;
}

FQuat FYardCollection::Facing(FName Id)
{
    const auto A=RegiaCollection::Portrait(Id);
    return FQuat(FVector::ForwardVector,FMath::DegreesToRadians(A.Slant))*
        FQuat(FVector::RightVector,FMath::DegreesToRadians(A.Dip))*
        FQuat(FVector::UpVector,FMath::DegreesToRadians(A.Face));
}

bool FYardCollection::Show(AActor& Owner,FName Id,float Yaw,float Zoom,float Aspect,float Tilt)
{
    if(!Owner.GetWorld()||!Items().Contains(Id)||!FMath::IsFinite(Aspect)||!FMath::IsFinite(Yaw)||
        !FMath::IsFinite(Zoom)||!FMath::IsFinite(Tilt)||Aspect<=0.f||Zoom<=0.f)
    {
        Release();
        return false;
    }
    if(!Stage||Stage->Host.Get()!=&Owner||!Stage->Piece.IsValid()||!Stage->Paper.IsValid())
    {
        Stage=MakeShared<FYardCollectionStage>();
        Stage->SetUp(Owner);
    }
    if(Stage->Current!=Id&&!Stage->Load(Id))
    {
        Release();
        return false;
    }
    Stage->Aspect=FMath::Clamp(Aspect,.25f,6.f);
    Stage->Zoom=FMath::Clamp(Zoom,.56f,3.5f);
    Stage->Pose(FMath::Fmod(Yaw,360.f),FMath::Clamp(Tilt,-79.f,79.f));
    return true;
}

bool FYardCollection::Camera(FMinimalViewInfo& Out) const
{
    if(!Stage||Stage->Current.IsNone()||!Stage->Piece.IsValid()||!Stage->Paper.IsValid())return false;
    using namespace RegiaCollection;
    Out.Location=Focus+Stage->Pan-FVector(Distance,0.,0.);
    Out.Rotation=FRotator::ZeroRotator;
    Out.AspectRatio=Stage->Aspect;
    Out.AspectRatioAxisConstraint=EAspectRatioAxisConstraint::AspectRatio_MaintainXFOV;
    Out.bConstrainAspectRatio=false;
    Out.FOV=float(2.*FMath::RadiansToDegrees(FMath::Atan(HalfHeight*Stage->Aspect/Stage->Zoom)));

    // Only this view uses locked exposure. Changes to street brightness,
    // time of day and the F3 lighting controls remain on the visitor.
    Out.PostProcessBlendWeight=1.f;
    auto& Grade=Out.PostProcessSettings;
    Grade.bOverride_AutoExposureMethod=true;
    Grade.AutoExposureMethod=AEM_Manual;
    Grade.bOverride_AutoExposureApplyPhysicalCameraExposure=true;
    Grade.AutoExposureApplyPhysicalCameraExposure=false;
    Grade.bOverride_AutoExposureBias=true;
    Grade.AutoExposureBias=-.72f;
    Grade.bOverride_LocalExposureHighlightContrastScale=true;
    Grade.bOverride_LocalExposureShadowContrastScale=true;
    Grade.LocalExposureHighlightContrastScale=Grade.LocalExposureShadowContrastScale=1.f;
    Grade.bOverride_ColorSaturation=Grade.bOverride_ColorContrast=true;
    Grade.ColorSaturation=Grade.ColorContrast=FVector4(1.,1.,1.,1.);
    Grade.bOverride_BloomIntensity=Grade.bOverride_VignetteIntensity=true;
    Grade.BloomIntensity=.165f;
    Grade.VignetteIntensity=.16f;
    return true;
}

int32 FYardCollection::Triangles() const
{
    return Stage?Stage->Faces:0;
}

FVector FYardCollection::Extent() const
{
    return Stage?Stage->Local.GetExtent():FVector::ZeroVector;
}

void FYardCollection::Release()
{
    if(Stage)RegiaCollection::Cut(Stage->Host.Get());
    Stage.Reset();
}

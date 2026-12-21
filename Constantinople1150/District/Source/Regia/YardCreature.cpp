#include "YardCreature.h"
#include "CryptDead.h"
#include "Yard.h"
#include "Passers.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/PointLightComponent.h"

void FYardCreature::Part(FName Name,const FTransform& Local,TFunctionRef<void(YardForge::FBench&)> Build)
{
    const FTransform World=Local*Root;
    if(!ensure(!World.ContainsNaN()))return;
    auto& Piece=Pieces.FindOrAdd(Name);
    auto* Mesh=Piece.Get();
    if(!Mesh)
    {
        if(!Owner.IsValid())return;
        Mesh=NewObject<UProceduralMeshComponent>(Owner.Get());
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetLightingChannels(true,true,false);
        Mesh->SetCastShadow(true);
        Mesh->SetWorldTransform(World);
        Mesh->RegisterComponent();
        YardForge::FBench Bench;
        Build(Bench);
        Bench.Apply(*Mesh);
        Piece=Mesh;
    }
    else Mesh->SetWorldTransform(World);
}

void FYardCreature::Socket(FName Name,FVector Local)
{
    if(Markers)Markers->Add(Name,Root.TransformPosition(Local));
}

void FYardCreature::FrostTint(bool Active)
{
    if(Iced==Active)return;
    Iced=Active;
    // Each procedural piece has its own MID. Keep the original vertex
    // tints and the individual lamp/eye glows, including a hound's fire.
    for(auto& Pair:Pieces)if(auto* M=Pair.Value.Get())
    {
        for(int32 J=0;J<M->GetNumMaterials();++J)
        {
            auto* Mat=Cast<UMaterialInstanceDynamic>(M->GetMaterial(J));
            if(!Mat)continue;
            Mat->SetVectorParameterValue(TEXT("Pigment"),Active?
                FLinearColor(.28f,2.25f,4.5f):FLinearColor::White);
            if(!Active)continue;
            FLinearColor Colour;
            if(Mat->GetVectorParameterValue(FHashedMaterialParameterInfo(TEXT("Glow")),Colour))
            {
                WarmGlow.Add(Mat,Colour);
                Mat->SetVectorParameterValue(TEXT("Glow"),FLinearColor(.096f,1.32f,2.48f));
            }
        }
    }
    if(!Active)
    {
        for(const auto& Pair:WarmGlow)if(auto* Mat=Pair.Key.Get())
            Mat->SetVectorParameterValue(TEXT("Glow"),Pair.Value);
        WarmGlow.Reset();
    }
}

void FYardCreature::Release()
{
    for(auto& Pair:Pieces)if(auto* M=Pair.Value.Get())M->DestroyComponent();
    if(auto* Key=Fill.Get())Key->DestroyComponent();
    Pieces.Reset();Owner.Reset();Fill.Reset();Markers=nullptr;
    WarmGlow.Reset();Iced=false;
    Motion=FUndeadMotion{};
    Transition=FCritterTransition{};
    Species=NAME_None;LastTime=-1.;Walk=Gait=Brace=0.;
}

void FCritterTransition::Step(FCritterPose& P,bool WholeBody,bool Cut)
{
    // The second toll can follow another cast or a slam before the
    // Keeper's chain has settled. The action name alone misses a recast.
    const bool Changed=Last.Action!=P.Action||P.Progress+.0001<Last.Progress;
    if(Cut||Changed)
    {
        const bool Striking=Last.Action=="heavy"||Last.Action=="light"||
            (WholeBody&&(Last.Action=="cast"||Last.Action=="draw"));
        const bool Interrupt=P.Action=="stagger"||P.Action=="down"||P.Action=="hit"||
            (WholeBody&&P.Action=="cast");
        Active=!Cut&&Striking&&Interrupt&&!P.Returning();
        if(Active)From=Last;
    }
    Last=P;
    if(!Active)return;
    const double Age=P.Time-From.Time;
    const double Span=WholeBody?.178:.145;
    if(Age<0.||Age>=Span){Active=false;return;}
    P.Carry=1.-FMath::SmoothStep(0.,Span,Age);
    if(!WholeBody)
    {
        P.Leaving=From.Action;
        P.Before=From.Before;P.After=From.After;
        P.Stop=From.Stop;
        P.Gap=FMath::Lerp(P.Gap,From.Gap,P.Carry);
        P.Hit*=1.-P.Carry;
    }
}

void FYardCreature::Update(APassers& Cast,FName Which,const FYardFighter& F,double Range,float Dt,
    TMap<FName,FVector>& Output,const FCritterStop& Stop,FCritterReaction Reaction)
{
    // This is a visual override only. Cache by the individual skin so a
    // chapter transition cannot reuse pieces of the ferryman or another dead.
    const FName Skin=F.ChapterSkin.IsNone()?Which:F.ChapterSkin;
    const bool Crypt=Skin=="cryptdead"||Skin=="cryptdead1"||Skin=="cryptdead2";
    if(Crypt)Which=Skin;
    if(Owner.Get()!=&Cast||Species!=Which)
    {
        Release();
        Owner=&Cast;
        Species=Which;
    }
    const auto& X=F.Action;
    FCritterPose P;
    P.Stop=Stop;
    P.Action=X.Kind;P.Spell=X.Spell;
    P.Time=F.Clock;P.Gap=Range;
    P.HP=FMath::Clamp(double(F.HP)/FMath::Max(1.f,F.Stats.HP),0.,1.);
    P.Progress=FMath::Clamp(double(X.Progress),0.,1.);
    P.Duration=X.Duration;
    P.Draw=FMath::Clamp(double(F.Draw),0.,1.);
    P.Awaken=F.AwakenedAt<0.f?0.f:FMath::Clamp(F.Clock-F.AwakenedAt,0.f,1.f);
    if(X.Contact>0.f&&X.Duration>0.f)P.Impact=FMath::Clamp(double(X.Contact)/X.Duration,.001,.999);
    P.Before=FMath::Min(1.,P.Progress/P.Impact);
    P.After=FMath::Max(0.,(P.Progress-P.Impact)/(1.-P.Impact));
    // Keep the contact pose for the first instant of an interrupted
    // stroke. The stagger still owns actual progress and movement.
    if(P.Returning())
    {
        P.Before=1.;
        P.After=FMath::Clamp(Stop.Age/.225,0.,1.);
    }
    P.Down=X.Kind=="down"?FMath::SmoothStep(0.,.87,P.Progress):0.;
    P.Hit=F.Menu?0.:(1.-FMath::SmoothStep(.02,.35,P.Time-F.LastHurt))*(1.-P.Down);
    P.Speed=F.Speed;
    const bool Upright=Which=="keeper"||Which=="sentinel"||Which=="ferryman"||Which=="archer";
    const bool Coiled=Which=="basilisk";
    const bool Plants=Upright||Coiled;
    const bool Seek=Plants&&(P.Time-LastTime>.16||(Dt<=0.f&&P.Time!=LastTime)||
        (F.Feet-Motion.Root).Size2D()>99.);
    const bool Cut=LastTime<0.||LastTime>P.Time||Seek;
    P.Dt=(Cut||Dt<=0.f)?0.:FMath::Clamp(P.Time-LastTime,0.,.1);
    LastTime=P.Time;
    const double Travel=FMath::Clamp(P.Speed/155.,0.,1.);
    const double Gain=Cut?1.:1.-FMath::Exp(-16.*P.Dt);
    Walk+=Gain*(Travel-Walk);
    Brace+=Gain*((F.Guarding?1.:0.)-Brace);
    if(Cut)Gait=0.;
    const double Step=Crypt?96.:Which=="gryphon"?164.:Which=="sentinel"||Which=="keeper"?142.:
        Which=="hound"?132.:Which=="lion"?178.:128.;
    P.Move=Walk;P.Guard=Brace;
    P.Forward=FMath::Clamp(F.Forward/FMath::Max(P.Speed,1.),-1.,1.);
    P.Strafe=FMath::Clamp(F.Strafe/FMath::Max(P.Speed,1.),-1.,1.);
    if(Plants)
    {
        Motion.Begin(P,F.Feet,F.Yaw,Step,Gait,Cut);
    }
    else Gait=FMath::Fmod(Gait+FMath::Min(410.,P.Speed)*P.Dt*YardForge::Tau/Step,YardForge::Tau);
    P.Stride=Gait;
    if(Plants||Which=="hound"||Which=="gryphon"||Which=="lion")
        Transition.Step(P,Coiled||Which=="keeper"||Which=="archer",Cut);

    // Never cache a transient bend in the outgoing pose or a weapon bind.
    if(P.Stop.Stroke.IsNone())P.Reaction=Reaction;
    Root=FTransform(FRotator(0.,F.Yaw,0.),F.Feet);
    Output.Reset();Markers=&Output;
    if(Crypt)
        FCryptDead::Pose(*this,P,Which=="cryptdead2"?2:Which=="cryptdead1"?1:0);
    else if(Which=="ferryman")YardCreatures::Ferryman(*this,P);
    else if(Which=="sentinel")YardCreatures::Sentinel(*this,P);
    else if(Which=="gryphon")YardCreatures::Gryphon(*this,P);
    else if(Which=="basilisk")YardCreatures::Basilisk(*this,P);
    else if(Which=="archer")YardCreatures::Archer(*this,P);
    else if(Which=="hound")YardCreatures::Hound(*this,P);
    else if(Which=="keeper")YardCreatures::Keeper(*this,P);
    else if(Which=="lion")YardCreatures::Lion(*this,P);
    Markers=nullptr;
    // Preserve the existing spell, arrow, spark and HUD attachment contract.
    auto Alias=[&](FName Name,FName From)
    {
        const FVector At=Output.Contains(From)?Output.FindChecked(From):F.Feet+FVector(0.,0.,116.);
        if(!Output.Contains(Name))Output.Add(Name,At);
    };
    Alias("chest","head");Alias("eyes","head");Alias("hand","chest");Alias("tip","weapon");
    Alias("left","hand");Alias("right","hand");Alias("shield","chest");Alias("muzzle","tip");Alias("nock","hand");
    auto* Key=Fill.Get();
    if(!Key)
    {
        Key=NewObject<UPointLightComponent>(&Cast);
        Key->SetMobility(EComponentMobility::Movable);
        Key->SetLightingChannels(false,true,false);
        Key->SetCastShadows(false);
        Key->SetIntensityUnits(ELightUnits::Candelas);
        Key->SetAttenuationRadius(360.f);
        Key->SetSourceRadius(61.f);Key->SetSoftSourceRadius(80.f);
        Key->SetSpecularScale(.22f);
        Key->SetIndirectLightingIntensity(0.f);
        Key->SetLightColor(Which=="hound"||Which=="keeper"?FLinearColor(1.f,.79f,.59f):
            Which=="basilisk"?FLinearColor(1.f,.61f,.38f):
            Which=="gryphon"?FLinearColor(1.f,.82f,.60f):FLinearColor(.62f,.83f,1.f),false);
        Key->RegisterComponent();Fill=Key;
    }
    // Bring the fill around to the viewer's side on the dark kiln glaze.
    const bool Kiln=Which=="hound";
    const bool Guardian=Which=="keeper"||Which=="lion";
    Key->SetWorldLocation(Root.TransformPosition(Kiln?FVector(159.,113.,179.):
        Guardian?FVector(163.,92.,219.):FVector(124.,-74.,205.)));
    Key->SetIntensity(Kiln?(F.Menu?26.f:6.f):Guardian?(F.Menu?17.f:5.f):F.Menu?9.f:2.8f);
}

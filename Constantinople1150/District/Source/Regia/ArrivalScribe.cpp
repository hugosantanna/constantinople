#include "ArrivalScribe.h"
#include "ArrivalVoyage.h"
#include "Passers.h"
#include "YardForgeTools.h"
#include "Components/PointLightComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "ProceduralMeshComponent.h"

namespace QuayScribe
{
using namespace YardForge;

static FQuat X(double Degrees){return FQuat(FVector::ForwardVector,FMath::DegreesToRadians(Degrees));}
static FQuat Y(double Degrees){return FQuat(FVector::RightVector,FMath::DegreesToRadians(Degrees));}
static FQuat Z(double Degrees){return FQuat(FVector::UpVector,FMath::DegreesToRadians(Degrees));}
static double Ease(double T,double A,double B){return FMath::SmoothStep(A,B,T);}

static UProceduralMeshComponent* Accessory(APassers& Owner,FBench& B)
{
    auto* Mesh=NewObject<UProceduralMeshComponent>(&Owner);
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetLightingChannels(true,false,true);
    Mesh->SetCastShadow(true);
    Mesh->SetVisibility(false);
    Mesh->RegisterComponent();
    B.Apply(*Mesh);
    return Mesh;
}

// Local coordinates are centimetres from the wrist in the writing plane.
// The left thumb rests on the close lip. Keep the cord clear of the fingers.
static const FVector Knot(-10.68,21.43,2.47);
static constexpr uint32 Thread=0x244e78,LightThread=0x4e89ac;
static UProceduralMeshComponent* Ledger(APassers& Owner)
{
    FBench B;
    struct FLip {double Inset,H;uint32 Colour;};
    static constexpr FLip Rings[]={
        {6.73,2.62,0x814528},{4.,2.62,0x955a34},{1.72,2.62,0xa86439},
        {.29,2.62,0x9a5a32},{.06,2.73,0xb97d49},{0.,2.98,0x754124},
        {0.,3.79,0x874926},{.21,4.04,0xbd8246},{1.21,4.04,0x9f6735},
        {1.42,3.83,0x66371b},{1.42,3.71,0x412519}};
    auto Corner=[](int32 I,double Inset,double H)
    {
        const double Angle=((I/6)+(I%6)*.2)*.25*Tau;
        const double U=I<6||I>=18?1.:-1.,V=I<12?1.:-1.;
        const double R=FMath::Max(.006,.69-.31*Inset);
        return FVector(-4.4+U*(9.7-Inset-R)+R*FMath::Cos(Angle),
                       14.35+V*(6.75-Inset-R)+R*FMath::Sin(Angle),H);
    };
    B.Grid(EFinish::Timber,UE_ARRAY_COUNT(Rings),24,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& R=Rings[I];
        return {Corner(J,R.Inset,R.H),R.Colour,.915+.084*FMath::Cos(4.73*I+.68*J)};
    });
    B.Grid(EFinish::Leather,6,24,true,[&](int32 I,int32 J)->FPoint
    {
        return {Corner(J,1.407+1.064*I,3.74),0x4b3025,.91+.063*FMath::Cos(6.*J+.34*I)};
    });
    // Close the centre of each rounded sheet with a short planar strip.
    for(int32 I=0;I<2;++I)
        B.Grid(I?EFinish::Leather:EFinish::Timber,2,2,false,[I](int32 J,int32 K)->FPoint
        {
            return {{-7.4+K*6.,14.35+(J-.5)*(I?.09:-.09),I?3.74:2.62},I?0x4b3025u:0x814528u};
        });
    // Copper corner tacks and a stylus nested into the upper margin.
    for(double U:{-13.12,4.32})for(double V:{8.55,20.15})
    {
        B.Stud({U,V,4.02},{.32,.32,.105},Brass,EFinish::Metal,8);
        B.Stud({U,V,2.61},{.3,.3,.12},Bronze,EFinish::Metal,8);
    }
    B.Rod({{-9.54,20.46,4.24},{-8.2,20.46,4.24},{1.02,20.46,4.24},{2.83,20.46,4.24},{3.1,20.46,4.24}},
          0.,Brass,EFinish::Metal,8,{.022,.165,.19,.36,.096});
    for(double U:{-6.45,1.03})
        B.Rod({{U,19.92,3.93},{U,20.11,4.34},{U,20.54,4.5},{U,20.83,4.32},{U,21.03,3.95}},
              .144,Dark,EFinish::Leather,6);
    // The Blue Knot starts here. The clerk keeps the folded linen under
    // the register's two cords, with a fleck of crust in the second knot.
    // Small ridges flatten against the ties and curl at the exposed fold.
    auto Linen=[](double S,double T)
    {
        const double U=FMath::Abs(S);
        const double X0=-10.68+3.36*S+.114*S*FMath::Sin(9.*T+.8);
        const double Y0=9.19+10.17*T+.164*S+.083*FMath::Sin(11.*S);
        const double Fold=1.-.40*FMath::Exp(-21.*S*S)+U*(.065*FMath::Cos(17.*T+5.*S)+.076*FMath::Cos(20.*S));
        const double Edge=(1.-Ease(U,.87,1.))*Ease(T,0.,.08)*(1.-Ease(T,.92,1.));
        return FVector(X0,Y0,2.637-Edge*(Fold+.052*FMath::Sin(5.9*S-12.*T)));
    };
    B.Grid(EFinish::Cloth,17,15,false,[&](int32 I,int32 J)->FPoint
    {
        const double S=I/8.-1.,T=J/14.;
        return {Linen(S,T),I==2||I==14?0xb48a5dU:0xe7cc98U,
                .89+.075*FMath::Sin(2.76*I)+.032*FMath::Cos(1.71*J+I)};
    });
    // A rolled hem and loose ends break the straight edge of the tablet.
    TArray<FVector> Hem;
    for(int32 I=0;I<=12;++I)Hem.Add(Linen(-.868,.08+.07*I)-FVector(0.,0.,.017));
    B.Rod(Hem,.112,Flax,EFinish::Cloth,6);
    for(int32 I=0;I<7;++I)
    {
        const auto A=Linen(-.866,.144+.046*I+(I>2?.328:0.));
        const double Fray=.57+.31*FMath::Sin(I*3.8);
        B.Rod({A,A+FVector(-.36,.038,-.09),A+FVector(-Fray,-.081,-.17-.23*Fray)},
              0.,Flax,EFinish::Cloth,5,{.079,.054,.024});
        const double T=.108+.123*I;
        const auto Stitch=FVector(0.,0.,.061);
        B.Rod({Linen(.62,T)-Stitch,Linen(.64,T+.066)-Stitch},.062,0x986944,EFinish::Cloth,5);
    }
    for(double V:{12.63,15.94})
    {
        const FVector O(-10.68,V,1.62);
        for(double S:{-1.,1.})
            B.Rod({O+FVector(S*.23,-.83,.18),O+FVector(S*.56,-.34,-.11),
                   O+FVector(S*.42,.21,-.36-S*.23),O+FVector(-S*.34,.39,-.39-S*.23),
                   O+FVector(-S*.55,.02,.12),O+FVector(-S*.25,-.59,-.08)},
                  .199,S>0.?Thread:LightThread,EFinish::Cloth,7);
    }
    B.Stud({-11.43,15.78,1.39},{.51,.235,.213},0xc98438,EFinish::Timber,7);
    B.Stud({-11.74,15.87,1.33},{.27,.194,.188},0xffda86,EFinish::Timber,6);
    for(double U:{-10.91,-10.45})
    {
        for(double Side:{-1.,1.})
        {
            TArray<FVector> Cord;
            for(int32 I=0;I<=42;++I)
            {
                const double T=I/42.,A=Side*Tau*6.*T;
                const double V=7.56+13.64*T;
                const double H=2.39-.59*Ease(V,8.56,9.91)*(1.-Ease(V,18.64,20.02));
                Cord.Add({U+Side*.097*FMath::Cos(A),V,H+.097*FMath::Sin(A)});
            }
            B.Rod(Cord,.12,Side<0.?Thread:LightThread,EFinish::Cloth,5);
        }
        B.Rod({{U,7.55,2.40},{U,7.36,2.78},{U,7.39,3.84},{U,7.72,4.24},
               {U,20.97,4.24},{U,21.29,3.94},{U,21.36,2.75},Knot},
              .212,Thread,EFinish::Cloth,7);
    }
    B.Stud(Knot,{.71,.53,.52},Thread,EFinish::Cloth,9);
    return Accessory(Owner,B);
}

static UProceduralMeshComponent* Seal(APassers& Owner)
{
    FBench B;
    for(double S:{-1.,1.})
    {
        TArray<FVector> Line;
        for(int32 I=0;I<=28;++I)
        {
            const double A=I*Tau/12.;
            Line.Add({S*.14*FMath::Cos(A),S*.14*FMath::Sin(A),-.178*I});
        }
        B.Rod(Line,.137,S>0.?Thread:LightThread,EFinish::Cloth,5);
    }
    B.Band(-4.65,.39,.73,Brass,EFinish::Metal,10);
    B.Stud({0.,0.,-6.13},{1.42,.37,1.40},Bronze,EFinish::Metal,14);
    B.Stud({0.,.28,-6.13},{1.15,.236,1.15},Brass,EFinish::Metal,12);
    B.Rod({{-.69,.46,-6.22},{0.,.53,-5.54},{.69,.46,-6.22},{0.,.53,-6.94},{-.69,.46,-6.22}},
          .092,Dark,EFinish::Metal,5);
    return Accessory(Owner,B);
}

// A grip built from bone directions, not bind-pose Euler angles. The elbow
// and wrist travel on their own bone lengths. The palm and tablet then share
// a single frame even while the shoulders are moving through an answer.
struct FGrip
{
    int32 Upper=INDEX_NONE,Fore=INDEX_NONE,Wrist=INDEX_NONE;
    int32 Other=INDEX_NONE,ElbowR=INDEX_NONE,HandR=INDEX_NONE;
    TArray<int32,TInlineAllocator<8>> HeadChain;
    int32 Tips[12]{},Thumb[3]{},Eyes[2]{},Lids[2]{};
    FQuat ArmBase=FQuat::Identity,ForeBase=FQuat::Identity,Palm=FQuat::Identity;
    bool Fit(UPoseableMeshComponent& Body,const FRegiaRig& Rig)
    {
        auto Find=[&](FName Key){return Body.GetBoneIndex(Key);};
        Upper=Find("upperarm_l");Fore=Find("lowerarm_l");Wrist=Find("hand_l");Other=Find("upperarm_r");
        ElbowR=Find("lowerarm_r");HandR=Find("hand_r");
        Eyes[0]=Find("globe_l");Eyes[1]=Find("globe_r");Lids[0]=Find("lid_l");Lids[1]=Find("lid_r");
        if(Upper<0||Fore<0||Wrist<0||Other<0||ElbowR<0||HandR<0||Rig.Head<0||Rig.Neck<0)return false;
        for(int32 I=Rig.Head;I!=INDEX_NONE;I=Find(Body.GetParentBone(Body.GetBoneName(I))))
            HeadChain.Add(I);
        static const FName Parts[]={"index_01_l","index_02_l","index_03_l","middle_01_l",
            "middle_02_l","middle_03_l","pinky_01_l","pinky_02_l","pinky_03_l",
            "ring_01_l","ring_02_l","ring_03_l"};
        for(int32 I=0;I<12;++I)if((Tips[I]=Find(Parts[I]))<0)return false;
        Thumb[0]=Find("thumb_01_l");Thumb[1]=Find("thumb_02_l");Thumb[2]=Find("thumb_03_l");
        for(int32 I:Thumb)if(I<0)return false;
        auto Offset=[&](int32 Bone){return FVector(Rig.Idle.Frames[Bone].GetTranslation());};
        const FVector A=Offset(Fore),B=Offset(Wrist),Axis=FVector::CrossProduct(A,B);
        const FVector Span=Offset(Tips[0])-Offset(Tips[6]),Finger=Offset(Tips[3]);
        const FVector Normal=FVector::CrossProduct(Span,Finger);
        if(Axis.IsNearlyZero()||Normal.IsNearlyZero())return false;
        ArmBase=FRotationMatrix::MakeFromXZ(A,Axis).ToQuat().Inverse();
        ForeBase=FRotationMatrix::MakeFromXZ(B,Axis).ToQuat().Inverse();
        Palm=Z(90.)*FRotationMatrix::MakeFromXZ(Finger,Normal).ToQuat().Inverse();
        return true;
    }

    void Hold(UPoseableMeshComponent& Body,double Raise,double Accent,double Tap) const
    {
        auto& P=Body.BoneSpaceTransforms;
        const FVector U(6.7,4.+Raise,-22.5),L(-11.+5.*Raise,20.,6.8-7.5*Raise+2.6*Accent-1.9*Tap);
        const FVector Axis=FVector::CrossProduct(U,L);
        const auto Arm=FRotationMatrix::MakeFromXZ(U,Axis).ToQuat()*ArmBase;
        const auto Elbow=FRotationMatrix::MakeFromXZ(L,Axis).ToQuat()*ForeBase;
        const auto Board=Z(12.+3.*Raise)*X(24.-9.*Raise+3.*Accent-4.4*Tap);
        P[Upper].SetRotation(Arm);
        P[Fore].SetRotation(Arm.Inverse()*Elbow);
        P[Wrist].SetRotation(Elbow.Inverse()*Board*Palm);
        auto Bend=[&](FQuat Q){return Palm.Inverse()*Q*Palm;};
        const auto Rest=Bend(X(-9.));
        for(int32 I:Tips)P[I].SetRotation(Rest);
        P[Thumb[0]].SetRotation(Bend(X(7.)*Y(-8.)));
        P[Thumb[1]].SetRotation(Bend(Z(40.)));
        P[Thumb[2]].SetRotation(Bend(Z(22.)*X(-25.)));
        P[Other].SetRotation(X(17.*Accent)*P[Other].GetRotation());
        // Supinate around the forearm, leaving the wrist on its arc.
        const FQuat Turn(P[HandR].GetTranslation().GetSafeNormal(),FMath::DegreesToRadians(-43.*Accent));
        P[ElbowR].SetRotation(P[ElbowR].GetRotation()*Turn);
    }
};
} // namespace QuayScribe

struct FArrivalClerk
{
    TWeakObjectPtr<APassers> Home;
    TWeakObjectPtr<UPoseableMeshComponent> Body;
    TWeakObjectPtr<UProceduralMeshComponent> Tablet,Token;
    TWeakObjectPtr<UPointLightComponent> Fill;
    QuayScribe::FGrip Grip;
    int32 Costume=INDEX_NONE;
    double Clock=0.,Line=0.,Seen=0.,Yaw=-15.,Pitch=-31.,Swing=0.,Velocity=0.;
    bool WasSpeaking=false,WasVisible=false,First=true,Greeting=false;

    // The visitor approaches from below the landing. Start scanning the
    // water with the eyes, then turn the neck. Keep the cast's eyelids,
    // weight shift and the slight sideways inclination of the head.
    void Animate(const FRegiaRig& Rig,UPoseableMeshComponent& Figure,double Dt,
                 const FVector& Eye,bool Speaking)
    {
        using namespace QuayScribe;
        Clock+=Dt;
        const bool Acquire=Speaking&&!WasSpeaking&&Seen<.94;
        if(Speaking&&!WasSpeaking)
        {
            Line=0.;
            Greeting=First;
            First=false;
        }
        WasSpeaking=Speaking;
        Line+=Dt;
        const double Near=1.-Ease(Eye.Size2D(),510.,1030.);
        // At a camera cut the passenger is already under the reader's eyes.
        // During a continuous approach the pupils still move ahead of the chin.
        Seen=Acquire?Near:FMath::Lerp(Seen,Near,1.-FMath::Exp(-7.2*Dt));
        const double Say=Speaking?Ease(Line,.04,.43)*(1.-Ease(Line,2.74,3.68)):0.;
        // Raise the offered hand for the question. Answer the visitor with
        // a smaller motion and a deeper nod after the register closes.
        const double Accent=Say*Ease(Line,.28,1.07)*(1.-Ease(Line,1.74,2.7))*(Greeting?1.:.52);
        const double Tap=Say*Ease(Line,.04,.29)*(1.-Ease(Line,.29,.62));
        double Nod=Say*(4.6*Ease(Line,.58,.88)*(1.-Ease(Line,.88,1.41))-
            2.5*Ease(Line,1.56,1.83)*(1.-Ease(Line,1.85,2.44)));
        if(!Greeting)Nod=.54*Nod-7.*Say*Ease(Line,.19,.44)*(1.-Ease(Line,.44,.91));
        auto& P=Figure.BoneSpaceTransforms;
        const float Rest=FMath::Frac(.124f+float(Clock)/Rig.Idle.Duration);
        const float Word=FMath::Frac(.968f+float(Line)*1.22f/Rig.Talk.Duration);
        for(int32 I=0;I<Rig.Joints;++I)
        {
            auto Bone=Rig.Idle.At(Rest,Rig.Joints,I);
            if(Say>0.&&I>1&&I<=Rig.Head)
            {
                const double Curl=I>Grip.HandR&&I<Rig.Neck?1.-.54*Accent:1.;
                Bone.BlendWith(Rig.Talk.At(Word,Rig.Joints,I),float(Say*Curl*(Greeting?1.:.66)));
            }
            P[I]=FTransform(Bone);
        }
        Grip.Hold(Figure,Seen,Accent,Tap);
        const FVector ToEye=Eye-FVector(1.4,10.4,160.4);
        const double Look=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(-ToEye.X,ToEye.Y)),-34.,34.);
        const double Lift=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(ToEye.Z,ToEye.Size2D())),-34.,16.);
        const double Catch=Acquire?1.:1.-FMath::Exp(-9.2*Dt);
        Yaw=FMath::Lerp(Yaw,FMath::Lerp(-15.,Look,Seen),Catch);
        Pitch=FMath::Lerp(Pitch,FMath::Lerp(-31.,Lift,Seen),Catch);
        for(int32 I:{Rig.Neck,Rig.Head})
        {
            const double W=I==Rig.Head?.63:.37;
            const auto Base=FQuat::Slerp(FQuat::Identity,P[I].GetRotation(),.34);
            P[I].SetRotation(Z(Yaw*W)*X((Pitch+Nod)*W)*Y(3.1*Accent*W)*Base);
        }
        const double Dart=FMath::Clamp(FMath::Lerp(-15.,Look,Near)-Yaw,-8.,8.);
        const double Tilt=FMath::Clamp(FMath::Lerp(-37.,Lift,Near)-Pitch-Nod,-9.,9.);
        // Both pupils follow the passenger through the swell. Work from
        // this frame's local chain before refreshing the whole skeleton.
        FTransform Head=FTransform::Identity;
        for(int32 I:Grip.HeadChain)Head=Head*P[I];
        const FVector Local=Head.InverseTransformPosition(Eye);
        const double Contact=.735*FMath::Clamp((Seen-.6)*2.5,0.,1.);
        for(int32 I:Grip.Eyes)if(I>=0)
        {
            const FVector D=Local-P[I].GetTranslation();
            const auto Aim=Z(FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(-D.X,D.Y)),-10.,10.))*
                X(FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(D.Z,D.Size2D())),-10.,10.));
            const auto Scan=Z(Dart)*X(Tilt)*FQuat::Slerp(FQuat::Identity,P[I].GetRotation(),.34);
            P[I].SetRotation(FQuat::Slerp(Scan,Aim,Contact));
        }
        // Open the upper lids slightly as he asks the question, then
        // blink once at the change of thought. Give the resident's own
        // idle eyelid track back as the line trails off.
        if(Speaking&&Line<2.72)
        {
            const double T=Line-(Greeting?1.66:.91);
            const double Blink=Ease(T,-.068,0.)*(1.-Ease(T,.015,.122));
            const double Delivery=1.-Ease(Line,2.24,2.72);
            for(int32 I:Grip.Lids)if(I>=0)
            {
                const double Open=1.4+Accent*(I==Grip.Lids[0]?2.2:1.3);
                const auto Lid=X(FMath::Lerp(Open,-33.,Blink));
                P[I].SetRotation(FQuat::Slerp(P[I].GetRotation(),Lid,Delivery));
            }
        }
        Figure.RefreshBoneTransforms();
    }

    void Hang(UPoseableMeshComponent& Figure,double Dt)
    {
        const auto Hand=Figure.GetBoneTransform(Grip.Wrist);
        const FTransform Board(Hand.GetRotation()*Grip.Palm.Inverse(),Hand.GetLocation());
        Tablet->SetWorldTransform(Board);
        const auto Base=Figure.GetComponentQuat();
        const FVector At=Board.TransformPosition(QuayScribe::Knot);
        // A short hanging stamp lags the motion of the tablet. Integrate
        // the 6.1 cm pendulum in steps no larger than one combat tick.
        const double Forward=Base.UnrotateVector(At-Figure.GetComponentLocation()).Y;
        if(WasVisible&&Dt>1.e-5)
        {
            const double Speed=FMath::Clamp((Forward-LastPosition)/Dt,-35.,35.);
            Velocity=FMath::Clamp(Velocity-(Speed-LastSpeed)/6.13,-4.,4.);
            LastSpeed=Speed;
            const int32 Steps=FMath::Max(1,FMath::CeilToInt(Dt*120.));
            const double Step=Dt/Steps;
            for(int32 I=0;I<Steps;++I)
            {
                Velocity-=Step*(160.*FMath::Sin(Swing)+6.5*Velocity);
                Swing=FMath::Clamp(Swing+Velocity*Step,-.42,.42);
            }
        }
        else if(!WasVisible)Swing=Velocity=LastSpeed=0.;
        LastPosition=Forward;
        Token->SetWorldTransform(FTransform(Base*FQuat(FVector::ForwardVector,Swing),At));
    }
    double LastPosition=0.,LastSpeed=0.;
};

bool FArrivalScribe::Begin(APassers& Cast)
{
    Release();
    int32 Choice=INDEX_NONE;
    // The clerk who counts the moorings already walks behind this berth.
    // Prefer a different member of the local ensemble for the new part.
    for(const TCHAR* Prefix:{TEXT("P_Reader_"),TEXT("P_Clerk_"),TEXT("P_Guest_")})
    {
        Choice=Cast.Models.IndexOfByPredicate([&](const TObjectPtr<USkeletalMesh>& Model)
        {
            return Model&&Model->GetName().StartsWith(Prefix);
        });
        if(Choice!=INDEX_NONE)break;
    }
    if(!Cast.Rigs.IsValidIndex(Choice))return false;
    const auto& Rig=Cast.Rigs[Choice];
    if(Rig.Idle.Keys<2||Rig.Talk.Keys<2)return false;
    FNeighbour N;
    N.Costume=Choice;
    N.Location=FArrivalVoyage::Clerk();
    N.Heading=FArrivalVoyage::ClerkYaw();
    Cast.SpawnFigure(N);
    auto* Body=N.Body.Get();
    if(!Body)return false;
    Clerk=MakeShared<FArrivalClerk>();
    Clerk->Home=&Cast;
    Clerk->Body=Body;
    Clerk->Costume=Choice;
    if(Body->BoneSpaceTransforms.Num()!=Rig.Joints||!Clerk->Grip.Fit(*Body,Rig))
    {
        Release();
        return false;
    }
    Body->SetVisibility(false);
    Body->SetBoundsScale(1.4f);
    Body->SetForcedLOD(1);
    Body->SetLightingChannels(true,false,true);
    Body->UpdateLODStatus();
    Clerk->Tablet=QuayScribe::Ledger(Cast);
    Clerk->Token=QuayScribe::Seal(Cast);

    // Low, broad reflection from the water. The return reaches under
    // the writing board and the brow while the sun lights the forehead.
    // Leave the masonry and the rest of the cast in district light.
    auto* Light=NewObject<UPointLightComponent>(&Cast);
    Light->SetMobility(EComponentMobility::Movable);
    Light->SetLightingChannels(false,false,true);
    Light->SetVisibility(false);
    Light->SetCastShadows(false);
    Light->SetIntensityUnits(ELightUnits::Candelas);
    Light->SetIntensity(9.15f);
    Light->SetAttenuationRadius(255.f);
    Light->SetSourceRadius(55.f);
    Light->SetSoftSourceRadius(86.f);
    Light->SetSpecularScale(.19f);
    Light->SetIndirectLightingIntensity(0.f);
    Light->SetVolumetricScatteringIntensity(0.f);
    Light->SetLightColor(FLinearColor(.79f,.90f,1.f),false);
    Light->SetWorldLocation(Body->GetComponentTransform().TransformPosition(FVector(-51.,137.,99.)));
    Light->RegisterComponent();
    Clerk->Fill=Light;
    return Ready();
}

bool FArrivalScribe::Ready() const
{
    return Clerk&&Clerk->Home.IsValid()&&Clerk->Body.IsValid()&&Clerk->Tablet.IsValid()&&
        Clerk->Token.IsValid()&&Clerk->Fill.IsValid();
}

void FArrivalScribe::Tick(float Dt,const FVector& Eye,bool Speaking,bool Visible)
{
    if(!Ready())return;
    auto& C=*Clerk;
    auto* Body=C.Body.Get();
    if(Visible)
    {
        const auto& Rigs=C.Home->Rigs;
        if(!Rigs.IsValidIndex(C.Costume)||Body->BoneSpaceTransforms.Num()!=Rigs[C.Costume].Joints)
        {
            Release();
            return;
        }
        const double Step=FMath::Clamp(double(Dt),0.,.1);
        C.Animate(Rigs[C.Costume],*Body,Step,Body->GetComponentTransform().InverseTransformPosition(Eye),Speaking);
        C.Hang(*Body,Step);
    }
    else C.WasSpeaking=false;
    if(C.WasVisible!=Visible)
    {
        Body->SetVisibility(Visible);
        C.Tablet->SetVisibility(Visible);
        C.Token->SetVisibility(Visible);
        C.Fill->SetVisibility(Visible);
        C.WasVisible=Visible;
    }
}

void FArrivalScribe::Release()
{
    if(!Clerk)return;
    if(auto* Light=Clerk->Fill.Get())Light->DestroyComponent();
    if(auto* Token=Clerk->Token.Get())Token->DestroyComponent();
    if(auto* Board=Clerk->Tablet.Get())Board->DestroyComponent();
    if(auto* Figure=Clerk->Body.Get())Figure->DestroyComponent();
    Clerk.Reset();
}

// RecordArrival samples the displayed components after their most recent
// pose. The hand test uses joints on opposite sides of the board, allowing
// space for the pads of the fingers and the thickness of the wood.
bool FArrivalScribe::Inspect(const FVector& Eye,bool Visible,FString& Notes) const
{
    if(!Ready())return false;
    const auto& C=*Clerk;
    const auto* Body=C.Body.Get();
    if(C.WasVisible!=Visible||Body->IsVisible()!=Visible||C.Fill->IsVisible()!=Visible||
       C.Tablet->IsVisible()!=Visible||C.Token->IsVisible()!=Visible)return false;
    if(!Visible)return true;
    if(C.Tablet->GetNumSections()<3||C.Token->GetNumSections()<2)return false;
    const auto& Board=C.Tablet->GetComponentTransform();
    auto Joint=[&](int32 I){return Board.InverseTransformPosition(Body->GetBoneTransform(I).GetLocation());};
    const auto Index=Joint(C.Grip.Tips[2]),Thumb=Joint(C.Grip.Thumb[2]);
    const double Gap=FVector::Dist(QuayScribe::Knot,Board.InverseTransformPosition(C.Token->GetComponentLocation()));
    double Angle=0.;
    for(int32 I:C.Grip.Eyes)
    {
        if(I==INDEX_NONE)return false;
        const auto Globe=Body->GetBoneTransform(I);
        const FVector Ray=(Eye-Globe.GetLocation()).GetSafeNormal();
        const double Dot=FVector::DotProduct(Globe.GetRotation().GetAxisY(),Ray);
        Angle=FMath::Max(Angle,FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Dot,-1.,1.))));
    }
    Notes+=FString::Printf(TEXT("reader gazeDeg=%.2f indexZ=%.2f thumbZ=%.2f tieCm=%.3f\n"),Angle,Index.Z,Thumb.Z,Gap);
    return Angle<12.&&Gap<.35&&
        Index.X>-1.&&Index.X<5.3&&Index.Y>10.&&Index.Y<20.&&Index.Z>-.5&&Index.Z<2.62&&
        Thumb.X>0.&&Thumb.X<5.7&&Thumb.Y>6.5&&Thumb.Y<12.&&Thumb.Z>4.&&Thumb.Z<7.;
}

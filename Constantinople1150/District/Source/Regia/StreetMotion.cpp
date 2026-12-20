#include "StreetMotion.h"
#include "ReferenceSkeleton.h"

namespace RegiaStreetMotion
{
// Validate this compact chain once. Leave an unfamiliar costume untouched.
enum : int32
{
    Root=0,Hips=1,Low=2,Mid=3,High=4,LeftShoulder=5,RightShoulder=24,Neck=43,Head=44,
    LeftLeg=45,RightLeg=49
};

static void Rotate(FTransform& Joint,double Pitch,double Bank,double Yaw)
{
    // In the packed tracks +Y is forward, +X is the character's left.
    const FQuat Q=FRotator(-Bank, Yaw, -Pitch).Quaternion();
    Joint.SetRotation((Q*Joint.GetRotation()).GetNormalized());
}

// Re-aim the two long bones in the authored knee plane. Preserve every
// segment length and the original foot rotation, including heel-to-toe roll.
static void Reach(TArray<FTransform>& Local,int32 Leg,const FTransform& Parent,
                  const FTransform& Hip,const FTransform& Knee,const FTransform& Boot,
                  const FVector& Shift,const FVector& Goal)
{
    const FVector A=Hip.GetTranslation()+Shift;
    const FVector U=Knee.GetTranslation()-Hip.GetTranslation();
    const FVector L=Boot.GetTranslation()-Knee.GetTranslation();
    const FVector Axis=Goal-A;
    const double Thigh=U.Size(),Shin=L.Size(),Length=Axis.Size();
    if(Length<1.||Thigh<1.||Shin<1.)return;
    const FVector D=Axis/Length;
    // Retain some of the original knee bend when the pin is out of reach.
    const double Limit=FMath::Lerp((U+L).Size(),Thigh+Shin,.69);
    const double Range=FMath::Clamp(Length,FMath::Abs(Thigh-Shin)+.001,FMath::Min(Limit,Thigh+Shin-.001));
    const double Along=(Range*Range+Thigh*Thigh-Shin*Shin)/(2.*Range);
    FVector Bend=FVector::VectorPlaneProject(U,(U+L).GetSafeNormal());
    if(Bend.SizeSquared()<.04)Bend=FVector(Leg==LeftLeg?.15:-.15,1.,0.);
    Bend=FVector::VectorPlaneProject(Bend,D).GetSafeNormal();
    const FVector NewU=D*Along+Bend*FMath::Sqrt(FMath::Max(0.,Thigh*Thigh-Along*Along));
    const FVector NewL=D*Range-NewU;
    const FQuat H=(FQuat::FindBetweenVectors(U,NewU)*Hip.GetRotation()).GetNormalized();
    const FQuat K=(FQuat::FindBetweenVectors(L,NewL)*Knee.GetRotation()).GetNormalized();
    Local[Leg].SetRotation(Parent.GetRotation().Inverse()*H);
    Local[Leg+1].SetRotation(H.Inverse()*K);
    Local[Leg+2].SetRotation(K.Inverse()*Boot.GetRotation());
}
}

void FStreetMotion::Bind(const FReferenceSkeleton& Bones,const TArray<FTransform3f>& Idle,float Seed)
{
    using namespace RegiaStreetMotion;
    Bound=false;
    struct FLink {int32 I,Parent;const TCHAR* Name;};
    static constexpr FLink Links[]={
        {Root,-1,TEXT("Root")},{Hips,Root,TEXT("pelvis")},
        {Low,Hips,TEXT("spine_01")},{Mid,Low,TEXT("spine_02")},{High,Mid,TEXT("spine_03")},
        {LeftShoulder,High,TEXT("clavicle_l")},{LeftShoulder+1,LeftShoulder,TEXT("upperarm_l")},
        {RightShoulder,High,TEXT("clavicle_r")},{RightShoulder+1,RightShoulder,TEXT("upperarm_r")},
        {Neck,High,TEXT("neck_01")},{Head,Neck,TEXT("head")},
        {LeftLeg,Hips,TEXT("thigh_l")},{LeftLeg+1,LeftLeg,TEXT("calf_l")},{LeftLeg+2,LeftLeg+1,TEXT("foot_l")},
        {RightLeg,Hips,TEXT("thigh_r")},{RightLeg+1,RightLeg,TEXT("calf_r")},{RightLeg+2,RightLeg+1,TEXT("foot_r")}
    };
    if(Bones.GetNum()<=RightLeg+2||Idle.Num()<Bones.GetNum())return;
    for(const auto& L:Links)
        if(Bones.GetParentIndex(L.I)!=L.Parent||Bones.GetBoneName(L.I)!=FName(L.Name))return;
    for(int32 I=0;I<2;++I)
    {
        const int32 Leg=I?RightLeg:LeftLeg;
        const auto Foot=Idle[Leg+2]*Idle[Leg+1]*Idle[Leg]*Idle[Hips]*Idle[Root];
        Sole[I].RestZ=Foot.GetTranslation().Z;
    }
    Offset=FMath::Frac(Seed)*2.f*PI;
    Accent=FMath::Sin(Offset);
    Bound=true;
    Reset();
}

void FStreetMotion::Pose(TArray<FTransform>& Local,const FTransform& Carrier,float Now,float Heading,
                         float Phase,float Walk,float Run,float Weight,float Look,float Pitch)
{
    using namespace RegiaStreetMotion;
    if(!Bound||Weight<=.001f||Local.Num()<=RightLeg+2){Reset();return;}
    const FVector Here=Carrier.GetTranslation();
    const float Dt=Now-Stamp;
    const float Travel=float(FVector::Dist2D(Here,Previous));
    if(Stamp<0.f||Dt<0.f||Dt>.16f||Travel>Dt*620.f+9.f)
    {
        Sole[0].Planted=Sole[1].Planted=false;
        Turn=Drive=Glance=Tilt=0.f;
        Speed=-1.f;
    }
    else if(Dt>.0001f)
    {
        const float Pace=Travel/Dt;
        const float Blend=1.f-FMath::Exp(-11.f*Dt);
        const float Curvature=FMath::FindDeltaAngleDegrees(Facing,Heading)/(234.f*Dt);
        Turn+=Blend*(FMath::Clamp(Curvature,-1.f,1.f)-Turn);
        if(Speed>=0.f)Drive+=Blend*(FMath::Clamp((Pace-Speed)/(750.f*Dt),-1.f,1.f)-Drive);
        Glance+=Blend*(Look-Glance);
        Tilt+=Blend*(Pitch-Tilt);
        Speed=Pace;
    }
    Previous=Here;Facing=Heading;Stamp=Now;

    // A change of direction leads at the chest and trails in the hands.
    // Slow weight transfers and breathing have independent, stable phases.
    const float Step=FMath::Sin(2.f*PI*Phase-.21f);
    float Sway,Breath;
    FMath::SinCos(&Sway,&Breath,Offset+Now*(.81f+.14f*Accent));
    Breath=FMath::Sin(Now*(1.41f-.09f*Accent)+Offset)+.24f*Breath;
    const float Rest=(1.f-Walk)*Weight,Beat=Walk*Weight;
    const float Lean=Turn*Weight*(.35f+Walk*(.65f+.8f*Run));
    const float Forward=Drive*Weight;
    const float Rock=(.87f+.17f*Accent)*Rest*Sway;
    // Add the weight between heel strikes. Leave the authored landing intact.
    const float Load=FMath::Square(FMath::Sin(2.f*PI*Phase));
    const FVector WeightShift(Rock+Load*(.31f*Beat*Step-.78f*Lean),.28f*Rest*Breath+Load*.58f*Forward,
        -.19f*Rest*(1.f-.55f*Breath)-Beat*(.27f+.24f*Run)*Load);
    const FTransform Pelvis=Local[Hips]*Local[Root];
    Local[Hips].AddToTranslation(WeightShift);

    for(int32 I=0;I<2;++I)
    {
        const int32 Leg=I?RightLeg:LeftLeg;
        auto& Plant=Sole[I];
        const float P=FMath::Frac(Phase+.5f*I);
        const float Toe=1.f-FMath::SmoothStep(.41f-.24f*Run,.58f-.263f*Run,P);
        const bool Hold=Toe>.001f&&Walk>.025f;
        if(!Hold)Plant.Planted=false;
        if(!Hold&&Walk>.999f)continue;
        const FTransform Hip=Local[Leg]*Pelvis;
        const FTransform Knee=Local[Leg+1]*Hip;
        const FTransform Boot=Local[Leg+2]*Knee;
        const FVector Foot=Boot.GetTranslation();
        FVector Goal=Foot+WeightShift*(Walk*(1.f-Toe));
        if(Hold)
        {
            // Hold XY through stance, then let toe-off release the pin.
            // Stairs still follow the engine's current floor height.
            const FVector World=Carrier.TransformPosition(Foot);
            if(!Plant.Planted){Plant.Spot=FVector2D(World);Plant.Planted=true;}
            const FVector Pin(Plant.Spot.X,Plant.Spot.Y,World.Z);
            const FVector Error=Carrier.InverseTransformVector(Pin-World).GetClampedToMaxSize(7.-2.2*Run);
            Plant.Spot=FVector2D(Carrier.TransformPosition(Foot+Error));
            Goal+=Error*(Weight*Toe*FMath::SmoothStep(.035f,.55f,Walk));
            const float Flat=1.f-FMath::SmoothStep(.006f,.073f,float(FMath::Abs(Boot.GetUnitAxis(EAxis::Y).Z)));
            Goal.Z+=FMath::Clamp(Plant.RestZ-Foot.Z,-1.5,1.)*Flat*Toe*Beat;
        }
        Reach(Local,Leg,Pelvis,Hip,Knee,Boot,WeightShift,Goal);
    }

    const float Pendulum=Beat*Step*(1.f+.24f*Accent);
    const float Expand=Rest*Breath;
    const float Twist=3.4f*Turn*Weight+Glance*.16f*Weight;
    const float Dip=-3.6f*Forward-.53f*Expand-.55f*Run*Beat;
    const float Bank=-3.1f*Lean-.72f*Rock;
    Rotate(Local[Low],.55f*Dip,.57f*Bank,.42f*Twist);
    Rotate(Local[High],.45f*Dip,.43f*Bank,.58f*Twist-1.15f*Pendulum);
    Rotate(Local[Neck],-.63f*Dip+Tilt*.36f*Weight,-.64f*Bank,.55f*Twist+Glance*.26f*Weight);
    for(int32 I=0;I<2;++I)
    {
        const int32 Shoulder=I?RightShoulder:LeftShoulder;
        const float S=I?-1.f:1.f;
        const float Swing=-(2.8f+Run*1.6f)*Pendulum*S+1.6f*Forward;
        Rotate(Local[Shoulder],-.52f*Expand,.73f*S*Expand,.91f*Pendulum-1.48f*Lean);
        Rotate(Local[Shoulder+1],Swing+1.64f*S*Rock,-.84f*S*Beat,.51f*S*Expand);
    }
}

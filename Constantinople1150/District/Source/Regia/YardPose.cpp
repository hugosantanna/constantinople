#include "YardArms.h"
#include "Yard.h"
#include "YardForge.h"
#include "YardStrokes.h"
#include "Passers.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Math/RotationMatrix.h"
#include "ReferenceSkeleton.h"

namespace YardMotion
{
constexpr double Rad=UE_DOUBLE_PI/180.;
inline FQuat X(double Angle){return FQuat(FVector::ForwardVector,Angle*Rad);}
inline FQuat Y(double Angle){return FQuat(FVector::RightVector,Angle*Rad);}
inline FQuat Z(double Angle){return FQuat(FVector::UpVector,Angle*Rad);}
inline double Ease(double T)
{
    const double U=FMath::Clamp(T,0.,1.);
    return U*U*(3.-2.*U);
}
inline double Ramp(double T,double A,double B){return Ease((T-A)/(B-A));}
inline double Beat(double T,double A,double B,double C,double D){return Ramp(T,A,B)-Ramp(T,C,D);}
inline FQuat Blend(const FQuat& A,const FQuat& B,double T){return FQuat::Slerp(A,B,T).GetNormalized();}

struct FGrip
{
    FVector At;
    FQuat Turn;
    double Roll;
    double Close;
    void Towards(const FGrip& B,double U)
    {
        At+=(B.At-At)*U;
        Turn=Blend(Turn,B.Turn,U);
        Roll+=(B.Roll-Roll)*U;
        Close+=(B.Close-Close)*U;
    }
};

// These are the rotations of the actual fifteen right-hand phalanges in
// the two resident meshes, fitted around a 33.9 mm wrapped handle. Each
// row is [X,Y,Z,W]. Reflect in the sagittal plane for the trailing hand.
static const double HandPose[2][15][4]={
    {
        {-.33599,.01195,.09331,.93716},{-.00225,-.05539,-.28639,.95651},{.11568,-.22266,-.47897,.84121},
        {-.24897,-.20098,-.10017,.94212},{-.04913,-.20494,-.32818,.92081},{.11764,-.19192,-.33064,.91652},
        {-.06425,-.29472,-.11067,.94698},{-.04150,-.24870,-.12436,.95967},{.00955,-.13770,-.06330,.98840},
        {-.15797,-.25715,-.09962,.94815},{-.07880,-.30447,-.28535,.90535},{.06227,-.09851,-.05750,.99152},
        {-.15675,.14221,-.03694,.97665},{-.12416,.20005,-.17300,.95637},{-.07062,-.04258,.07305,.99391}
    },{
        {-.34628,-.00675,.07083,.93543},{.01102,-.04610,-.26824,.96219},{.12222,-.22582,-.47533,.84150},
        {-.24952,-.21471,-.11205,.93760},{-.04075,-.19183,-.31046,.93014},{.11321,-.19483,-.32956,.91685},
        {-.06497,-.29808,-.11317,.94558},{-.03785,-.25202,-.12720,.95858},{.01197,-.13658,-.06150,.98865},
        {-.15727,-.25883,-.10113,.94765},{-.07573,-.30664,-.28851,.90388},{.06259,-.09685,-.05568,.99177},
        {-.15677,.14110,-.03675,.97681},{-.11450,.19695,-.18550,.95587},{-.07543,-.04139,.09048,.99217}
    }
};

struct FSolve
{
    const FReferenceSkeleton& Bones;
    UPoseableMeshComponent& Mesh;
    bool Larger;
    double Scale;

    int32 Id(FName Name)const{return Bones.FindBoneIndex(Name);}
    FTransform& Local(int32 J){return Mesh.BoneSpaceTransforms[J];}
    const FTransform& Rest(int32 J)const{return Bones.GetRefBonePose()[J];}
    int32 Parent(int32 J)const{return Bones.GetParentIndex(J);}
    FTransform Current(int32 J)
    {
        FTransform Result=Local(J);
        while((J=Parent(J))>=0)Result*=Local(J);
        return Result;
    }
    void Rotate(FName Name,const FQuat& R)
    {
        const int32 J=Id(Name);
        if(J!=INDEX_NONE)Local(J).SetRotation(R.GetNormalized());
    }
    void Position(FName Name,FVector Delta)
    {
        const int32 J=Id(Name);
        if(J!=INDEX_NONE)Local(J).SetTranslation(Rest(J).GetTranslation()+Delta);
    }
    static FQuat Basis(const FVector& D,const FVector& Normal)
    {
        return FRotationMatrix::MakeFromXZ(D,Normal).ToQuat();
    }
    // The body never stretches to meet a point. Project onto the two-link
    // reach interval first, then locate the elbow or knee on its circle.
    void Chain(int32 Base,int32 Mid,int32 End,const FVector& Goal,const FVector& Pole,
               const FQuat& EndRotation,double Twist=0.,bool IsLeg=false)
    {
        const auto Prev=Current(Parent(Base));
        const FVector Start=Prev.TransformPosition(Rest(Base).GetTranslation());
        const FVector U=Rest(Mid).GetTranslation(),V=Rest(End).GetTranslation();
        const double A=U.Size(),B=V.Size();
        FVector D=(Goal-Start).GetSafeNormal(1.e-9,FVector::RightVector);
        const double Reach=FMath::Clamp(FVector::Dist(Goal,Start),FMath::Abs(A-B)+.12,A+B-.06);
        const double Along=(Reach*Reach+A*A-B*B)/(2.*Reach);
        FVector Side=FVector::VectorPlaneProject(Pole,D).GetSafeNormal(1.e-7,FVector::DownVector);
        if(!IsLeg)Side=FQuat(D,Twist*Rad).RotateVector(Side);
        const FVector Upper=D*Along+Side*FMath::Sqrt(FMath::Max(0.,A*A-Along*Along));
        const FVector Lower=D*Reach-Upper;
        FQuat R0,R1;
        if(IsLeg)
        {
            R0=FQuat::FindBetweenNormals(U.GetSafeNormal(),Upper.GetSafeNormal());
            R1=FQuat::FindBetweenNormals(V.GetSafeNormal(),Lower.GetSafeNormal());
            R0=FQuat(Upper.GetSafeNormal(),-Twist*Rad)*R0;
            R1=FQuat(Lower.GetSafeNormal(),-Twist*Rad)*R1;
        }
        else
        {
            const FVector Source=FVector::CrossProduct(U,V).GetSafeNormal();
            const FVector Target=FVector::CrossProduct(Upper,Lower).GetSafeNormal();
            R0=Basis(Upper,Target)*Basis(U,Source).Inverse();
            R1=Basis(Lower,Target)*Basis(V,Source).Inverse();
        }
        Local(Base).SetRotation((Prev.GetRotation().Inverse()*R0).GetNormalized());
        Local(Mid).SetRotation((R0.Inverse()*R1).GetNormalized());
        Local(End).SetRotation((R1.Inverse()*EndRotation).GetNormalized());
    }

    FTransform Contact(bool Left)const
    {
        const double G=Left?1.:-1.;
        if(Larger)return FTransform(FQuat(-.54740,-.281455*G,-.215356*G,.758128).GetNormalized(),
            FVector(.83409*G,6.64238,-7.2617));
        return FTransform(FQuat(-.547316,-.283395*G,-.2138*G,.757906).GetNormalized(),
            FVector(1.00979*G,6.53909,-7.34338));
    }
    // Both hands must be reachable before either IK chain is solved. Apply
    // each reach correction to the complete object for a rigid two-hand hold.
    FVector Limit(const FGrip& Grip,bool Left)
    {
        const int32 Wrist=Id(Left?TEXT("hand_l"):TEXT("hand_r"));
        const int32 Lower=Parent(Wrist),Upper=Parent(Lower);
        const FVector Start=Current(Upper).GetLocation();
        const FTransform Hand=Contact(Left).Inverse()*FTransform(Grip.Turn,Grip.At);
        const double Span=Rest(Wrist).GetTranslation().Size()+Rest(Lower).GetTranslation().Size()-.092;
        const FVector Delta=Hand.GetLocation()-Start;
        return Delta.GetClampedToMaxSize(Span)-Delta;
    }
    FTransform Arm(FGrip Grip,bool Left,bool LooseString,double Pull=0.)
    {
        const int32 Wrist=Id(Left?TEXT("hand_l"):TEXT("hand_r"));
        const int32 Lower=Parent(Wrist),Upper=Parent(Lower);
        const double G=Left?1.:-1.;
        const FTransform Hand=Contact(Left).Inverse()*FTransform(Grip.Turn,Grip.At);
        Chain(Upper,Lower,Wrist,Hand.GetTranslation(),LooseString?FMath::Lerp(FVector(-1.31,.08,-1.13),FVector(-1.1,-.76,1.14),Pull):
            FVector(.72*G,-.68,-.91),Hand.GetRotation(),Grip.Roll);
        for(int32 I=0;I<15;++I)
        {
            const auto& Q=HandPose[Larger?1:0][I];
            const FQuat Curl=FQuat(Q[0],-G*Q[1],-G*Q[2],Q[3]).GetNormalized();
            double Closed=Grip.Close;
            if(LooseString&&I<6)Closed*=.83;
            if(LooseString&&I>=12)Closed*=.67;
            Local(Wrist+1+I).SetRotation(Blend(FQuat::Identity,Curl,Closed));
        }
        return Contact(Left)*Current(Wrist);
    }

    void Legs(const FYardFigure& Figure,const FYardFighter& Fighter,double Down)
    {
        const double Weight=Figure.Walk*(1.-Down);
        const double Run=Figure.Run;
        const double Span=FMath::Lerp(127.,213.,Run)*Scale;
        const FVector Move=Mesh.GetComponentTransform().InverseTransformVectorNoScale(Fighter.Velocity).GetSafeNormal2D();
        for(bool Left:{true,false})
        {
            const double G=Left?1.:-1.;
            const double Phase=FMath::Frac(Figure.Gait+(Left?0.:.5));
            const int32 Foot=Id(Left?TEXT("foot_l"):TEXT("foot_r"));
            const int32 Calf=Parent(Foot),Thigh=Parent(Calf);
            const double Support=FMath::Lerp(.58,.345,Run);
            const double Swing=Ramp(Phase,Support,1.);
            const double Travel=Weight*(Support*.46-Phase+Swing)*Span;
            const double Heel=(Ramp(Phase,.79,.964)-Ramp(Phase,.964,1.))*8.;
            const double Toe=Beat(Phase,Support-.17,Support,Support+.04,Support+.31)*(26.+Run*23.);
            const double Lift=Weight*((4.8+Run*14.)*FMath::Square(
                FMath::Sin(UE_DOUBLE_PI*FMath::Clamp((Phase-Support)/(1.-Support),0.,1.)))+
                12.1*FMath::Sin(Rad*Toe)+5.9*FMath::Sin(Rad*Heel));
            const double Pitch=Weight*(Heel-Toe)-(Left?0.:43.)*Down;
            const double Turn=-G*(8.-Weight*4.)+Weight*FMath::Clamp(-Move.X*21.,-21.,21.);
            const double Spread=(16.48-Weight*6.9)*G;
            FVector Ankle(Spread*Scale,15.8*(1.-Weight)*Scale*G,
                          (8.22*Scale)+Lift);
            Ankle+=Move*Travel;
            // Keep the leading knee open in a lateral shuffle. A reversed
            // forward walk would cross the feet during the weight change.
            Ankle.X=G*FMath::Max(6.55,Ankle.X*G);
            Ankle.X+=G*Weight*5.7*FMath::Abs(Move.X);
            if(Left)Ankle.Y+=Down*11.;
            else
            {
                Ankle.Z+=Down*7.9;
                Ankle.Y-=Down*27.;
            }
            Chain(Thigh,Calf,Foot,Ankle,FVector(.15*G,1.,0.),Z(Turn)*X(Pitch),Turn,true);
            Rotate(Left?TEXT("ball_l"):TEXT("ball_r"),X(FMath::Max(0.,-Pitch)*.80));
        }
    }
};

struct FActing
{
    FStroke Stroke=Free;
    double Guard=0.,Blow=0.,Hit=0.,Down=0.,Duck=0.,Bash=0.,Charge=0.,Send=0.,Drink=0.,Step=0.;
    double Tilt=0.,Look=0.,Arrow=0.,Loose=0.,Reload=0.,Aim=0.;
    bool Linked=false,Launcher=false,Bow=false,Cross=false;
};

static FActing Plan(FYardFigure& Figure,const FYardFighter& F,float Dt)
{
    FActing P;
    const auto& A=F.Action;
    const FName Id=F.Weapon();
    P.Linked=YardForge::TwoHands(Id);
    P.Bow=YardForge::Bow(Id);
    P.Cross=Id=="crossbow";
    P.Launcher=P.Bow||P.Cross;
    const bool Strong=A.Kind=="heavy";
    const bool Attack=Strong||A.Kind=="light";
    const double T=FMath::Clamp(double(A.Progress),0.,1.);
    const double Time=A.Elapsed,Contact=FMath::Max(.001,double(A.Contact));
    const double Before=FMath::Clamp(Time/Contact,0.,1.);
    const double After=FMath::Clamp((Time-Contact)/FMath::Max(.001,A.Duration-Contact),0.,1.);
    const double Pulse=FMath::Sin(F.Clock*2.54+.65*F.Side);
    const double Rate=F.Menu?0.:F.Velocity.Size2D();
    const float Advance=FMath::Clamp(Dt,0.f,.08f);
    Figure.Walk=FMath::FInterpConstantTo(Figure.Walk,Rate>10.?1.f:0.f,Advance,8.f);
    Figure.Run=FMath::FInterpTo(Figure.Run,float(Ramp(Rate,155.,340.)),Advance,12.f);
    Figure.Gait=FMath::Frac(Figure.Gait+float(Advance*Rate/(127.+86.*Figure.Run)));
    Figure.Guard=FMath::FInterpConstantTo(Figure.Guard,F.Guarding||A.Kind=="block"?1.f:0.f,Advance,10.4f);
    P.Guard=Ease(Figure.Guard);
    P.Bash=A.Kind=="bash"?Ease(Before)*(1.-Ramp(After,.02,.78)):0.;
    P.Hit=A.Kind=="hit"||A.Kind=="stagger"?Beat(T,0.,.19,.44,1.):0.;
    P.Down=A.Kind=="down"||(F.HP<=0.f&&!F.Menu)?Ramp(Time,0.,.64):0.;
    P.Duck=A.Kind=="dodge"?Beat(T,.01,.28,.56,1.):0.;
    P.Drink=A.Kind=="drink"?Beat(T,.08,.45,.63,.96):0.;
    if(A.Kind=="cast")
    {
        P.Charge=Ramp(Before,0.,.48)*(1.-Ramp(After,.02,.95));
        P.Send=Ramp(Before,.56,1.)*(1.-Ramp(After,.24,.93));
    }
    P.Stroke=P.Linked?Pair:Free;
    if(Attack&&!P.Launcher)
    {
        P.Blow=Beat(T,.0,.22,.63,1.);
        P.Step=Ramp(Before,.52,1.)*(1.-Ramp(After,.16,.88));
        const double Light=.32*Before+.4*After,Heavy=.6*Before+.63*After;
        if(Id=="spear")
        {
            P.Stroke=Sample(Thrust,Light);
            if(Strong){P.Stroke.Grip.Y+=2.9*P.Step;P.Stroke.Lean+=4.6*P.Step;}
        }
        else if(P.Linked)P.Stroke=Strong?Sample(Hammer,Heavy):Sample(Sweep,Light);
        else P.Stroke=Strong?Sample(Hard,Heavy):Sample(Quick,Light);
        if(Id=="axe"||Id=="mace")
        {
            const double Load=Beat(Before,.03,.43,.65,.96);
            P.Stroke.Pitch+=Load*18.;
            P.Stroke.Grip.Z+=Load*4.9;
            if(Id=="axe")
            {
                const double Bite=Ramp(Before,.68,.977)*(1.-Ramp(After,.011,.47));
                P.Stroke.Pitch+=Bite*(Strong?12.8:9.9);
                P.Stroke.Bearing-=Bite*(Strong?-.4:4.2);
            }
            P.Stroke.Lean+=Ramp(After,0.,.21)*(1.-Ramp(After,.31,.84))*4.3;
        }
    }
    auto& S=P.Stroke;
    const FStroke Stop=P.Linked?FStroke{0.,{-16.,58.1,130.1},-67.,41.,-92.,4.,-36.,-31.,-6.,9.,{0.,1.6,-9.7}}:
        FStroke{0.,{-23.,46.5,118.9},69.,37.,51.,12.,0.,0.,-3.,8.,{-1.7,1.6,-7.8}};
    if(!P.Launcher)
    {
        if(F.Shield().IsNone()||P.Linked)S=Mix(S,Stop,P.Guard);
        else S=Mix(S,{0.,{-31.,32.,121.},-18.,61.,-14.,6.,0.,0.,-2.,11.,{-1.7,.8,-8.7}},FMath::Max(P.Guard,P.Bash));
        if(P.Bash&&F.Shield().IsNone())
        {
            S.Grip.Y+=10.*P.Bash;
            S.Pitch+=13.*P.Bash;
        }
    }
    if(P.Launcher)
    {
        const bool Loading=A.Kind=="reload";
        P.Reload=Loading?(P.Cross?Beat(T,.01,.22,.74,.97):Beat(T,.01,.28,.59,.99)):0.;
        if(P.Cross)
        {
            P.Arrow=Loading?Ramp(T,.23,.668):F.Reload?0.:1.;
            if(Attack)P.Arrow=1.-Ramp(Time,Contact,Contact+.039);
            P.Aim=Attack?Ease(Before)*(1.-Ramp(After,.21,1.)):0.;
            Figure.Nocked=Loading?T>.79:Attack?Time<Contact:!F.Reload;
        }
        else
        {
            const double Pull=FMath::Clamp(double(F.Draw),0.,1.);
            const bool Held=A.Kind=="draw";
            const double Draw=Held?Pull:Attack?FMath::Lerp(Pull,1.,Ease(Before)):0.;
            P.Loose=Attack?Ramp(Time,Contact,Contact+.045):0.;
            P.Arrow=Draw*(1.-P.Loose);
            P.Aim=Held?Ramp(Pull,0.,.83):Attack?
                FMath::Max(Ramp(Pull,0.,.83),Ramp(Before,0.,.77))*(1.-Ramp(After,.22,1.)):0.;
            Figure.Nocked=Loading?T>.54:Attack?Time<Contact:!F.Reload;
        }
        S.Yaw=P.Bow?FMath::Lerp(12.,48.,P.Aim):FMath::Lerp(13.,21.,P.Aim);
        S.Lean=4.+3.*P.Aim+P.Reload*16.;
    }
    else Figure.Nocked=false;
    Figure.Draw=P.Arrow;
    const double Gait=Figure.Gait*2.*UE_DOUBLE_PI;
    const double Moving=Figure.Walk;
    const double Sway=Moving*FMath::Sin(Gait),Bounce=Moving*FMath::Cos(2.*Gait-.275);
    const double Calm=(1.-P.Blow)*(1.-P.Down)*(1.-P.Aim);
    S.Grip+=FVector(.76*Pulse+1.94*Sway,-1.52*Sway+.7*Pulse,1.06*Pulse-2.33*Bounce)*Calm;
    S.Pitch+=Calm*(1.75*Pulse+3.86*Sway);
    S.Bearing+=Calm*(1.4*Pulse-4.2*Sway);
    S.Hips+=FVector(2.26*Sway+.51*Pulse,.7*Pulse,-2.17*Bounce+.47*Pulse)*Calm;
    S.Yaw+=Calm*(1.3*Pulse-6.*Sway);
    S.Lean+=Calm*(1.26*Pulse+4.26*Figure.Run);
    P.Tilt=-11.*P.Duck+7.8*P.Hit+Figure.Run*1.65*Sway;
    const double Stagger=A.Kind=="stagger"?1.4:1.;
    S.Lean+=18.*P.Duck-17.*P.Hit*Stagger+24.*P.Down+5.*P.Bash-6.*P.Drink;
    S.Yaw+=24.*P.Hit*Stagger+10.*P.Duck;
    S.Hips+=FVector(-8.9*P.Duck-4.4*P.Hit,-9.*P.Duck-6.*P.Hit+3.6*P.Bash,-16.7*P.Duck-4.9*P.Hit);
    S.Hips.Z-=43.*P.Down;
    S.Hips.Y-=7.1*P.Down;
    S.Grip+=FVector(-11.*P.Duck-8.*P.Hit,-9.*P.Duck-10.*P.Hit,-19.*P.Duck-2.*P.Hit);
    S.Grip+=FVector(-12.,-6.,-64.)*P.Down;
    S.Pitch+=13.*P.Hit-41.*P.Down;
    if(F.Menu)
    {
        S.Bearing=P.Linked?(Id=="spear"?-15.6:-26.2):-5.;
        S.Pitch=P.Linked?(Id=="spear"?22.:32.):37.;
        S.Grip.X-=P.Linked?3.6:3.4;
        S.Grip.Z-=P.Linked?18.4:6.1;
    }
    return P;
}
// Apply the authored curve to the native resident skeleton. The pelvis turns
// first, followed by ribs and shoulders. The neck compensates to keep the
// opponent in sight. The mantle is solved by APassers after both wrists.
static void BodyAction(FSolve& K,const FActing& P,const FYardFigure& Figure,const FYardFighter& Fighter)
{
    const auto& S=P.Stroke;
    const FVector Hip=S.Hips*K.Scale;
    K.Rotate("pelvis",Z(.34*S.Yaw)*Y(P.Tilt*.48)*X(-S.Lean*.11));
    K.Position("pelvis",Hip);
    auto Spine=[&](FName Name,double Weight)
    {
        K.Rotate(Name,Z(.66*S.Yaw*Weight)*Y(P.Tilt*.52*Weight)*X(-S.Lean*.89*Weight));
    };
    Spine("spine_01",.214);
    Spine("spine_02",.297);
    Spine("spine_03",.489);
    const double Upper=Ramp(S.Grip.Z,131.,168.);
    const double Reach=Ramp(S.Grip.Y,35.,66.);
    if(P.Linked)
    {
        K.Rotate("clavicle_r",Z(-7.)*Y(5.));
        K.Rotate("clavicle_l",Z(7.)*Y(-5.));
    }
    else
    {
        K.Rotate("clavicle_r",Z(3.*P.Blow-8.2*Reach)*Y(9.2*Reach+12.1*Upper+4.7*P.Aim));
        K.Rotate("clavicle_l",Z(4.+7.*P.Aim+5.*P.Guard+6.2*P.Send)*Y(-4.-4.*P.Bash-7.8*P.Send));
    }
    const double Yaw=-S.Yaw+3.*P.Hit;
    const double Pitch=-2.1+S.Lean-3.4*P.Blow+7.6*P.Hit-48.*P.Down-11.*P.Reload+9.6*P.Drink;
    K.Rotate("neck_01",Z(.38*Yaw)*X(.41*Pitch)*Y(-.31*P.Tilt));
    K.Rotate("head",Z(.62*Yaw)*X(.59*Pitch)*Y(-.41*P.Tilt));
    const double Phase=FMath::Frac(Fighter.Clock*.273+.391*Fighter.Side);
    const double Blink=FMath::Max(Beat(Phase,.44,.458,.471,.508),.8*P.Hit);
    K.Rotate("lid_l",X(-32.*Blink));
    K.Rotate("lid_r",X(-31.*Blink));
    K.Rotate("globe_l",Z(.71)*X(-1.43));
    K.Rotate("globe_r",Z(-.71)*X(-1.43));
    K.Position("chin",FVector(0.,-.123,-.41)*(.12+.51*P.Hit+.38*P.Blow));
    K.Position("brow_l",FVector(0.,0.,-.082-.13*P.Guard-.098*P.Blow));
    K.Position("brow_r",FVector(0.,0.,-.126-.09*P.Guard-.063*P.Blow));
    K.Legs(Figure,Fighter,P.Down);
    const double Swing=FMath::Cos(Figure.Gait*2.*UE_DOUBLE_PI-.181)*Figure.Walk;
    for(int32 I=0;I<8;++I)
    {
        const double A=I*UE_DOUBLE_PI*.25,Side=FMath::Sin(A),Front=FMath::Cos(A);
        const double F=Side*(8.+16.*Swing)+Front*(2.1+17.*FMath::Abs(Swing)+13.*P.Down);
        K.Rotate(FName(*FString::Printf(TEXT("fold_%d"),I)),X(F)*Y(.39*P.Tilt+2.6*Swing));
    }
}

static void Adjust(FSolve& K,FGrip& Right,FGrip& Left)
{
    for(int32 I=0;I<6;++I)
    {
        const FVector R=K.Limit(Right,false);
        Right.At+=R;Left.At+=R;
        const FVector L=K.Limit(Left,true);
        Right.At+=L;Left.At+=L;
        if(R.SizeSquared()+L.SizeSquared()<.00001)break;
    }
}

static void Archery(const FSolve& K,const FActing& P,const FYardFighter& F,
                    FGrip& Right,FGrip& Left,FQuat& Weapon)
{
    const double T=P.Aim;
    const double Lift=P.Reload;
    const double Guard=FMath::Max(P.Guard,P.Bash);
    const double Low=64.*P.Down+17.*P.Duck+6.*P.Hit;
    const double Bounce=FMath::Sin(2.4*F.Clock+F.Side)*.6*(1.-T);
    if(P.Cross)
    {
        Weapon=Z(-14.*(1.-T)-12.*Lift)*X(-17.*(1.-T)+9.*Lift+8.*Guard+Bounce)*Y(-17.*Lift);
        Right={FVector(-21.+4.*T,42.+5.*Guard-4.*Lift,115.+20.4*T-Low-7.*Lift+Bounce)*K.Scale,
               Weapon*X(-78.)*Z(-21.),33.,1.};
        Left={Right.At+Weapon.RotateVector(FVector(0.,13.6,0.)),
              Weapon*X(-89.)*Z(121.),8.,1.};
        if(Lift>0.)
        {
            const auto At=Right.At+Weapon.RotateVector(YardForge::Nock(F.Weapon(),P.Arrow)+FVector(3.6,0.,.7));
            Left.Towards({At,Weapon*Y(-80.)*Z(31.),-12.,.88},Lift);
            // Bring the free wrist around the stock and under the cocked cord.
            const double Arc=FMath::Square(FMath::Sin(UE_DOUBLE_PI*Lift));
            Left.At+=Weapon.RotateVector(P.Arrow>.6?FVector(12.,-14.,-1.):FVector(14.,0.,2.3))*Arc;
            Left.Close-=.36*Arc;
        }
        return;
    }
    const double Draw=P.Arrow+P.Loose*T;
    // Left fist pushes the bow forward as the right elbow is drawn back.
    // The right thumb follows the actual centre of the moving bowstring.
    Weapon=F.Menu?Z(-24.)*X(-5.+Bounce)*Y(37.):
        Z(13.*(1.-T)-11.*Lift)*X(-8.*(1.-T)+16.*Lift+Bounce)*Y(14.-10.*T+31.*Lift+14.*Guard);
    Left={FVector(F.Menu?14.:-4.6-13.9*T,49.4+22.3*T,117.4+30.9*T-14.*Lift+Bounce-Low-(F.Menu?10.:0.))*K.Scale,
          Weapon*Z(-18.),-37.-18.*T,1.};
    const auto Nock=Left.At+Weapon.RotateVector(YardForge::Nock(F.Weapon(),Draw));
    Right={Nock+Weapon.RotateVector(FVector(-1.33,.23,-.73)),Weapon*Y(8.)*Z(21.),
           2.-5.*T,.94};
    const double Fly=P.Loose*T;
    if(Fly>0.)
    {
        const auto Release=Right.At;
        Right.Towards({Release+FVector(-5.4,-4.1,1.7),Weapon*Y(-14.)*Z(28.),57.,.22},Fly);
    }
    const double Fetch=F.Action.Kind=="reload"?1.-Ramp(F.Action.Progress,.09,.89):P.Loose*(1.-T);
    if(Fetch>0.)Right.Towards({FVector(-28.,16.,103.)*K.Scale,Y(14.)*Z(-26.),-5.,.48},Fetch);
}

static void Actions(FSolve& K,const FActing& P,FYardFigure& Figure,const FYardFighter& F)
{
    const auto& S=P.Stroke;
    FQuat Shaft=Z(-S.Bearing)*X(S.Pitch-90.);
    FGrip Right{S.Grip*K.Scale,Shaft*Z(S.Roll),S.Swivel,1.};
    const double Stop=FMath::Max(P.Guard,P.Bash);
    const double Counter=Beat(F.Action.Progress,.23,.45,.57,.89)*P.Blow;
    const double Low=58.*P.Down+15.*P.Duck;
    FGrip Left{FVector(13.7+14.*Counter+6.*P.Hit,34.8-11.2*Counter+9.*Stop,119.6-10.*Counter+8.*Stop-Low)*K.Scale,
        X(-19.)*Y(-7.)*Z(-23.-11.*Counter),-17.,.67};
    const bool Covered=!F.Shield().IsNone()&&!P.Linked&&!P.Launcher;
    FQuat Object=Right.Turn;
    if(P.Launcher)Archery(K,P,F,Right,Left,Object);
    else if(P.Linked)
    {
        Left={Right.At-Shaft.GetAxisZ()*25.5,Shaft*Z(S.RearRoll),S.RearSwivel,1.};
        Object=Right.Turn;
    }
    else if(Covered)
    {
        // Pull the shield outside the cut, then meet the attack ahead of
        // the chest. Bashing adds reach without snapping the elbow straight.
        const double Span=F.Shield()=="buckler"?1.:5.;
        const double Side=18.+Span+(13.1+Span)*Counter-15.8*Stop+8.*P.Hit;
        const double Reach=39.7+10.1*Stop+11.4*P.Bash-13.9*Counter-8.*P.Hit;
        const double Height=111.2+12.*Stop-10.6*Counter-3.*P.Hit-Low;
        Left={FVector(Side,Reach,Height)*K.Scale,
            Z(-24.+17.*Stop-31.*Counter)*X(6.4-10.8*P.Bash)*Y(-8.+14.*Stop),-21.-12.*Stop,1.};
    }
    if(P.Charge>0.)
    {
        const double T=P.Send;
        const bool Mend=F.Action.Spell=="mend",Storm=F.Action.Spell=="storm";
        const FVector Target=Mend?FVector(4.,30.,132.):Storm?FVector(6.,33.,172.):FVector(4.,66.,130.);
        const auto Palm=FGrip{FMath::Lerp(FVector(22.,35.,109.),Target,T)*K.Scale,
            X(-14.-32.*T)*Y(-24.+16.*T)*Z(-41.),-17.-9.*T,.18};
        if(P.Bow)Right.Towards({FVector(-Palm.At.X,Palm.At.Y,Palm.At.Z),X(-32.)*Z(23.),21.,.19},P.Charge);
        else
        {
            Left.Towards(Palm,P.Charge);
            if(!P.Cross)Right.Towards({FVector(-31.,36.,124.)*K.Scale,
                Z(9.)*X(-18.-21.*T)*Z(-17.),17.,1.},P.Charge);
        }
    }
    if(P.Drink>0.)
    {
        if(P.Bow)Right.Towards({FVector(-7.,22.,151.)*K.Scale,X(-74.)*Z(-23.),42.,1.},P.Drink);
        else Left.Towards({FVector(7.,22.,151.)*K.Scale,X(-74.)*Z(23.),-43.,1.},P.Drink);
    }
    if((P.Linked||P.Launcher)&&P.Charge<.001&&P.Drink<.001&&(P.Cross||P.Reload<.001))
        Adjust(K,Right,Left);
    else
    {
        Right.At+=K.Limit(Right,false);
        Left.At+=K.Limit(Left,true);
    }
    const FTransform Lead=K.Arm(Right,false,P.Bow,P.Aim),Rear=K.Arm(Left,true,false);
    const auto& World=K.Mesh.GetComponentTransform();
    Figure.Left=Rear*World;
    Figure.Right=Lead*World;
    Figure.Shield=Figure.Left;
    if(P.Launcher)Figure.Weapon=FTransform(Object,(P.Bow?Rear:Lead).GetTranslation())*World;
    else
    {
        // Roll the cutting edge into its path. This rotation is about the
        // handle only, so it never separates the hand from the shaft.
        const double Angle=F.Menu&&!P.Linked?-79.:P.Linked?18.:F.Action.Kind=="heavy"?14.:36.;
        Figure.Weapon=FTransform(Lead.GetRotation()*Z(-Angle),Lead.GetLocation())*World;
    }
}
}

void FYardArms::Pose(FYardFigure& Figure,const FYardFighter& Fighter,
                     USkeletalMesh& Model,const FRegiaRig& Rig,float Dt)
{
    using namespace YardMotion;
    auto* Mesh=Figure.Body.Get();
    if(!Mesh)return;
    const auto& Bones=Model.GetRefSkeleton();
    const bool Larger=Model.GetName().StartsWith(TEXT("P_Tavern_"));
    FSolve K{Bones,*Mesh,Larger,(Larger?177.:171.2)/173.1};
    // Every frame starts from the reference offsets. No accumulated changes
    // or baked station motion can migrate to the next take.
    for(int32 I=0;I<Rig.Joints;++I)K.Local(I)=K.Rest(I);
    if(Rig.Held!=INDEX_NONE)K.Local(Rig.Held).SetScale3D(FVector(.0001));
    const auto P=Plan(Figure,Fighter,Dt);
    BodyAction(K,P,Figure,Fighter);
    Actions(K,P,Figure,Fighter);
}

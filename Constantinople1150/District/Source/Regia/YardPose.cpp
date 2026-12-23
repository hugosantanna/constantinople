#include "YardArms.h"
#include "Yard.h"
#include "YardForge.h"
#include "YardStrokes.h"
#include "DelveGesture.h"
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
    double Forearm=0.;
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

// A 450 ms dodge accelerates independently of walking velocity. Match
// the integral of the 120 Hz controller's sine pulse, including its
// first (zero-speed) tick, and shorten the foot swing near both plants.
struct FSlip
{
    FVector Axis;
    double Time=0.,Distance=0.,Drop=0.,Drive=0.;
    double Total=644.*.9/UE_DOUBLE_PI;
    bool Vault=false;
    FSlip(const FYardFighter& F,const FTransform& Body,const FDelveStride& Move)
    {
        Axis=Body.InverseTransformVectorNoScale(F.Action.Heading).GetSafeNormal2D();
        Time=F.Action.Elapsed;
        const double U=FMath::Clamp((Time-1./240.)/.45,0.,1.);
        Distance=644.*.45/UE_DOUBLE_PI*(1.-FMath::Cos(UE_DOUBLE_PI*U));
        if(Move.Beat==FDelveStride::Evade)
        {
            Vault=true;
            // Re-time the open, flight and landing to the vault's shorter
            // evade. Use the actual travel if a wall clipped that flight.
            Time=.45*F.Action.Progress;
            Distance=Move.Travel;
            // A wall can erase the entire remaining forecast in a tick.
            // Scale the open stride by the fraction already accepted,
            // bringing the feet in over the rest of the flight.
            const double Next=FMath::Min(1.,double(F.Action.Progress)+1./(120.*FDelveStride::EvadeTime));
            const double Ahead=FDelveStride::EvadeLeft(float(Next));
            const double Expected=FMath::Max(.001,FDelveStride::EvadeLeft(0.f)-Ahead);
            Total=Distance+Ahead*FMath::Clamp(Distance/Expected,0.,1.);
            // Finish the landing before the idle stance takes over.
            Drop=9.8*Beat(Time,0.,.068,.074,.191)-2.4*Beat(Time,.085,.202,.233,.34)
                +9.6*Beat(Time,.235,.328,.347,.45);
            Drive=3.7*Beat(Time,0.,.069,.083,.19)-4.3*Beat(Time,.262,.345,.358,.45);
            return;
        }
        Drop=11.4*Beat(Time,0.,.057,.066,.195)-3.6*Beat(Time,.077,.218,.231,.37)
            +14.6*Beat(Time,.25,.391,.414,.51);
        // Counter the sine pulse with a small weight transfer, leaving
        // both arms free to balance the landing.
        Drive=3.7*Beat(Time,0.,.069,.083,.19)-4.3*Beat(Time,.262,.371,.396,.51);
    }
    void Foot(double Side,FVector& Ankle,double& Pitch) const
    {
        // The Vault carrier can turn through 180 degrees in flight.
        // Keep the same landing leg instead of swapping at mid-step.
        const double Lead=Vault?(Side>0.?1.:0.):Ramp(Side*(Axis.X+.87*Axis.Y),-.35,.35);
        const double Depart=.084-.046*Lead,Land=.407-.047*Lead;
        const double T=FMath::Clamp((Time-Depart)/(Land-Depart),0.,1.);
        const double Arc=FMath::Square(FMath::Sin(UE_DOUBLE_PI*T));
        FVector Shift=Axis*(Total*Ease(T)-Distance);
        if(Vault&&Side*Shift.X<0.)
        {
            // When turning into a backward evade, draw the lifted
            // foot back under its hip once it has left the floor.
            const double Room=FMath::Max(.01,Side*Ankle.X-6.);
            Shift.X*=FMath::Lerp(1.,Room/(Room+FMath::Abs(Shift.X)),0.44*Ramp(T,0.,0.3));
        }
        Ankle+=Shift;
        if(Vault&&Lead>0.)Ankle.Z+=3.2*FMath::Abs(Axis.X)*Beat(Time,.039,.098,.119,.213);
        const double Roll=-18.*(1.-Lead)+6.*Lead+(17.*Lead-9.)*Axis.Y;
        Pitch+=Roll*Arc;
        Ankle.Z+=(16.+11.*(1.-Lead)+.19*FMath::Abs(Roll))*Arc;
    }
};

// The controller integrates a half-sine lunge on the ground in addition
// to walking. Keep the feet in world space during that push, then gather
// the rear foot. Measure the real travel when another body or the wall
// shortens a step. Only the unswept portion uses the forecast distance.
struct FFooting
{
    FVector Axis=FVector::ZeroVector;
    double Cycle=0.;
    double Moving=0.,Travel=0.,Remaining=0.,Phase=0.,Firm=0.;

    static FFooting Measure(FYardFigure& Figure,const FYardFighter& Fighter)
    {
        FFooting F;
        const auto& A=Fighter.Action;
        const bool HeavyStride=A.Kind=="heavy";
        if((HeavyStride||A.Kind=="light"||A.Kind=="bash")&&!YardForge::Launcher(Fighter.Weapon())&&A.Contact>0.f)
        {
            const double Push=HeavyStride?48.:22.;
            const double Before=FMath::Clamp(double(A.Elapsed)/A.Contact,0.,1.);
            const double After=FMath::Clamp((A.Elapsed-A.Contact)/FMath::Max(.001,double(A.Duration-A.Contact)),0.,1.);
            const double Ideal=.5*Push*(1.-FMath::Cos(UE_DOUBLE_PI*Before));
            const double Elapsed=A.Elapsed-Figure.PreviousTime;
            const auto Heading=A.Heading.GetSafeNormal2D();
            if(A.Kind!=Figure.PreviousStrike||Elapsed<0.||Elapsed>.17)Figure.Stride=Ideal;
            else if(Figure.PreviousPhase<1.&&Elapsed>0.)
            {
                const FVector Moved=Fighter.Feet-Figure.PreviousFooting-Fighter.Velocity*Elapsed;
                Figure.Stride=FMath::Clamp(Figure.Stride+FVector::DotProduct(Moved,Heading),0.,Push);
            }
            F.Axis=Figure.Body.Get()->GetComponentTransform().InverseTransformVectorNoScale(Heading);
            F.Travel=Figure.Stride;
            F.Remaining=(Push-Ideal)*(1.-Ramp(Ideal-F.Travel,.09*Push,.22*Push));
            if(Figure.Footwork.Beat!=INDEX_NONE)
            {
                // In the vault Velocity already includes the lunge. Subtracting
                // it again would effectively glue both feet to the pelvis.
                F.Travel=Figure.Footwork.Travel;
                F.Remaining=Figure.Footwork.Remaining;
            }
            F.Phase=Before+After;
            F.Moving=(F.Travel+F.Remaining)/48.;
            F.Firm=Beat(F.Phase,0.,.22,1.43,2.);
        }
        else if(Figure.Turned&&Figure.BladeImpact>=0.)
        {
            F.Axis=FVector::RightVector;
            F.Travel=Figure.Stride;
            F.Moving=F.Travel/48.;
            F.Phase=1.+FMath::Clamp(Figure.BladeImpact/.54,0.,1.);
            F.Firm=1.-Ramp(F.Phase,1.44,2.);
        }
        Figure.PreviousStrike=A.Kind;
        Figure.PreviousFooting=Fighter.Feet;
        Figure.PreviousTime=A.Elapsed;
        Figure.PreviousPhase=F.Phase;
        return F;
    }
};

struct FSolve
{
    const FReferenceSkeleton& Bones;
    UPoseableMeshComponent& Mesh;
    bool Larger;
    double Scale;
    double Working=0.,Braced=0.;
    FTransform PreviousAnkle[2]{};
    double MaxAdvance=-1.,CatchUp=0.;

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
               const FQuat& EndRotation,double Twist=0.,bool IsLeg=false,double Forearm=0.)
    {
        const auto Prev=Current(Parent(Base));
        const FVector Start=Prev.TransformPosition(Rest(Base).GetTranslation());
        const FVector U=Rest(Mid).GetTranslation(),V=Rest(End).GetTranslation();
        const double A=U.Size(),B=V.Size();
        FVector D=(Goal-Start).GetSafeNormal(1.e-9,FVector::RightVector);
        const double Reach=FMath::Clamp(FVector::Dist(Goal,Start),FMath::Abs(A-B)+.12,A+B-.06);
        const double Along=(Reach*Reach+A*A-B*B)/(2.*Reach);
        FVector Side=FVector::VectorPlaneProject(Pole,D).GetSafeNormal(1.e-7,FVector::DownVector);
        if(Braced>0.&&Forearm!=0.)
        {
            // A short overhead catch can turn the arm along its own
            // pole. Transport the resting elbow around the shoulder
            // instead of flipping across the hand when that happens.
            const auto Resting=FVector(Pole.X<0.?-.45:.65,0.,-1.25).GetSafeNormal();
            const auto Bend=FQuat::FindBetweenNormals(FVector::RightVector,D).RotateVector(Resting);
            Side=FMath::Lerp(Side,Bend,Braced).GetSafeNormal(1.e-7,Bend);
        }
        if(!IsLeg)Side=FQuat(D,Twist*Rad).RotateVector(Side);
        if(Forearm!=0.)
        {
            // Aim the forearm into the knuckles. Move around the existing
            // elbow circle so neither the wrist nor the grip can drift.
            const FVector Palm=EndRotation.RotateVector(V.GetSafeNormal());
            const double Alignment=FVector::DotProduct(FVector::CrossProduct(Palm,Side),D);
            const double Yield=.74-.44*FVector::DotProduct(D,Palm);
            Side=FQuat(D,Alignment*Yield*Working).RotateVector(Side);
        }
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
            // Share pronation with the sleeve instead of taking the
            // entire turn at the wrist. Both bone axes stay fixed.
            if(Forearm!=0.)
            {
                const double Share=Forearm*Rad*Working;
                const double Match=FVector::DotProduct(Upper.GetSafeNormal(),Lower.GetSafeNormal());
                R0=R0*FQuat(U.GetSafeNormal(),Share*.35*Match);
                R1=R1*FQuat(V.GetSafeNormal(),Share);
            }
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
        if(Working<=0.)return Delta.GetClampedToMaxSize(Span)-Delta;
        // A weapon in motion needs room to bend in both directions.
        // Convert elbow flexion to a shoulder-to-wrist interval before
        // seating either hand, keeping the shared shaft rigid.
        const double A=Rest(Lower).GetTranslation().Size(),B=Rest(Wrist).GetTranslation().Size();
        const double Far=FMath::Sqrt(A*A+B*B+2.*A*B*FMath::Cos(21.*Rad));
        const double Near=FMath::Sqrt(A*A+B*B+2.*A*B*FMath::Cos(144.*Rad));
        const double Reach=FMath::Clamp(Delta.Size(),FMath::Lerp(FMath::Abs(A-B)+.12,Near,Working),
            FMath::Lerp(Span,Far,Working));
        return Delta.GetSafeNormal(1.e-9,FVector::RightVector)*Reach-Delta;
    }
    FTransform Arm(FGrip Grip,bool Left,bool LooseString,double Pull=0.)
    {
        const int32 Wrist=Id(Left?TEXT("hand_l"):TEXT("hand_r"));
        const int32 Lower=Parent(Wrist),Upper=Parent(Lower);
        const double G=Left?1.:-1.;
        const FTransform Hand=Contact(Left).Inverse()*FTransform(Grip.Turn,Grip.At);
        Chain(Upper,Lower,Wrist,Hand.GetTranslation(),LooseString?FMath::Lerp(FVector(-1.31,.08,-1.13),FVector(-1.1,-.76,1.14),Pull):
            FVector(.72*G,-.68,-.91),Hand.GetRotation(),Grip.Roll,false,Grip.Forearm);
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

    // Shorter lateral steps prevent crossed knees. During support the
    // ankle travels back at the accepted speed and rolls about the toe.
    void Traverse(FYardFigure& Figure,bool Left,double Weight,double Run,double Phase,const FFooting& Step,
                  FVector& Ankle,double& Pitch,double& Turn) const
    {
        const double G=Left?1.:-1.;
        const auto& Axis=Step.Axis;
        const double Gather=FMath::Max(0.,1.-Axis.SizeSquared2D());
        const double Side=FMath::Min(1.,FMath::Abs(Axis.X)+.8*Gather);
        const double Support=FMath::Lerp(60.,32.,Side)*Scale/Step.Cycle;
        const double Swing=FMath::Clamp((Phase-Support)/(1.-Support),0.,1.);
        const double Smooth=FMath::Lerp(.22,.14,Side);
        // Ease briefly at each end of the swing so that changing
        // support does not send the ankle beyond its reach.
        const double Reach=Swing<Smooth?Swing*Swing/(2.*Smooth):
            Swing>1.-Smooth?1.-Smooth-FMath::Square(1.-Swing)/(2.*Smooth):Swing-.5*Smooth;
        const double Travel=(.5*Support-Phase+Reach/(1.-Smooth))*Step.Cycle;
        const double Roll=Beat(Phase,Support*.52,Support,Support+.04,Support+.31);
        Pitch=-Weight*Roll*(12.+FMath::Max(0.,Axis.Y)*(13.+Run*20.));
        Turn=-G*(8.-Weight*4.)-Weight*Axis.X*14.;
        Ankle=FVector(G*Scale*FMath::Lerp(16.48,9.6+14.*Side,Weight),
                      G*Scale*FMath::Lerp(15.8,6.*Side,Weight),8.22*Scale);
        Ankle+=Axis*(Travel*Weight);
        Ankle.X=G*FMath::Max(5.,Ankle.X*G);
        const auto Pivot=Rest(Id(Left?TEXT("ball_l"):TEXT("ball_r"))).GetTranslation();
        Ankle+=Z(Turn).RotateVector(Pivot-X(Pitch).RotateVector(Pivot));
        Ankle.Z+=Weight*((6.3+10.7*Run)*(1.-.14*Side)*FMath::Sin(UE_DOUBLE_PI*Swing)
            +3.9*Gather+(13.5+3.*G*Axis.X)*(1.-Weight));
        // Hold the planted toe through a pivot. Let the heel lift and
        // release the foot when the new heading puts it out of reach.
        const int32 I=Left?0:1;
        auto& Hold=Figure.ToeHold[I];
        const auto& World=Mesh.GetComponentTransform();
        const auto Toe=Ankle+Z(Turn).RotateVector(X(Pitch).RotateVector(Pivot));
        if(Swing>.24||Weight<.34||Figure.Footwork.Beat==FDelveStride::Evade)Figure.Planted[I]=false;
        else if(Swing<=0.&&!Figure.Planted[I])
        {
            Hold=World.TransformPosition(Toe);
            Figure.Planted[I]=true;
        }
        if(Figure.Planted[I])
        {
            auto Drift=World.InverseTransformPosition(Hold)-Toe+Axis*(Reach*Step.Cycle*Weight/(1.-Smooth));
            Drift.Z=0.;
            const double Fix=(1.-Ramp(Swing,0.,.24))*Ramp(Weight,.34,.98);
            Ankle+=Drift.GetClampedToMaxSize(11.5)*Fix;
            Ankle.Z+=4.2*Ramp(Drift.Size2D(),8.,21.)*Fix;
            Ankle.X=G*FMath::Max(5.,Ankle.X*G);
        }
    }
    // Walking and striking use different step lengths. Take the last
    // displayed feet as a starting point when these phases meet, and
    // finish the change well before a hit or projectile release.
    void ContinueStep(const FYardFigure& Figure,const FYardFighter& F,float Dt)
    {
        if(!Figure.VaultPlayer||F.Menu||Figure.Seek||Figure.Turned||F.HP<=0.f||
           Figure.PreviousTime<0.||Figure.GuardImpact>=0.||Figure.BladeImpact>=0.||
           (F.Feet-Figure.PreviousFooting).SizeSquared2D()>100.*100.)return;
        const auto& A=F.Action;
        const bool Walking=A.Kind=="idle"&&Figure.Footwork.Beat==INDEX_NONE;
        const bool Hurt=(A.Kind=="stagger"||A.Kind=="hit")&&Figure.Footwork.Beat==INDEX_NONE;
        // A lighter hit can still leave a foot in motion without
        // the shoulder recoil or a normal walking cycle to carry it.
        const bool Unsettled=Figure.Walk>0.f&&Figure.TravelGait<0.f;
        const bool Rising=A.Kind=="dodge"&&Figure.Footwork.Beat==FDelveStride::Evade&&
            (Figure.Footwork.Recoil>=0.f||Unsettled)&&A.Elapsed<.12f;
        if(Figure.Walk<=0.f&&!Hurt&&!Rising)return;
        const double Time=FMath::Clamp(double(Dt),0.,.08);
        // A broken stance interrupts the lunge. Keep the visible feet
        // through the recoil and meet the escape step before its apex.
        if(Rising)CatchUp=FMath::Min(1.,Time/(.12-A.Elapsed));
        else if(!Walking&&!Hurt)
        {
            if((A.Kind!="light"&&A.Kind!="heavy"&&A.Kind!="cast")||A.Fired||
                (Figure.PreviousStrike!="idle"&&
                 (Figure.PreviousStrike!=A.Kind||Figure.PreviousTime>A.Elapsed)))return;
            const double Left=FMath::Min(.142,.75*A.Contact)-A.Elapsed;
            if(Left<=0.)return;
            CatchUp=FMath::Min(1.,Time/Left);
        }
        MaxAdvance=Time*(Rising?910.:Hurt?740.:Walking?840.:FMath::Lerp(370.,830.,Ramp(A.Elapsed,0.,.052)));
        PreviousAnkle[0]=Current(Id("foot_l"));
        PreviousAnkle[1]=Current(Id("foot_r"));
    }
    void Legs(FYardFigure& Figure,const FYardFighter& Fighter,double Down,const FFooting& Step)
    {
        const bool Airborne=Figure.Footwork.Beat==FDelveStride::Evade&&Step.Cycle<=0.;
        const double Weight=Airborne?0.:Figure.Walk*(1.-Down)*(1.-Step.Firm);
        const double Run=Figure.Run;
        const double Span=FMath::Lerp(127.,213.,Run)*Scale;
        const FVector Move=Mesh.GetComponentTransform().InverseTransformVectorNoScale(Fighter.Velocity).GetSafeNormal2D();
        for(bool Left:{true,false})
        {
            const double G=Left?1.:-1.;
            const double Phase=FMath::Frac((Step.Cycle>0.?Figure.TravelGait:Figure.Gait)+(Left?0.:.5));
            const int32 Foot=Id(Left?TEXT("foot_l"):TEXT("foot_r"));
            const int32 Calf=Parent(Foot),Thigh=Parent(Calf);
            const double Spread=(16.48-Weight*6.9)*G;
            double Pitch,Turn;
            FVector Ankle;
            if(Step.Cycle>0.)Traverse(Figure,Left,Weight,Run,Phase,Step,Ankle,Pitch,Turn);
            else
            {
                const double Support=FMath::Lerp(.58,.345,Run);
                const double Swing=Ramp(Phase,Support,1.);
                const double Travel=Weight*(Support*.46-Phase+Swing)*Span;
                const double Heel=(Ramp(Phase,.79,.964)-Ramp(Phase,.964,1.))*8.;
                const double Toe=Beat(Phase,Support-.17,Support,Support+.04,Support+.31)*(26.+Run*23.);
                const double Lift=Weight*((4.8+Run*14.)*FMath::Square(
                    FMath::Sin(UE_DOUBLE_PI*FMath::Clamp((Phase-Support)/(1.-Support),0.,1.)))+
                    12.1*FMath::Sin(Rad*Toe)+5.9*FMath::Sin(Rad*Heel));
                Pitch=Weight*(Heel-Toe)-(Left?0.:43.)*Down;
                Turn=-G*(8.-Weight*4.)+Weight*FMath::Clamp(-Move.X*21.,-21.,21.);
                Ankle=FVector(Spread*Scale,15.8*(1.-Weight)*Scale*G,(8.22*Scale)+Lift);
                Ankle+=Move*Travel;
                // Keep the leading knee open in a lateral shuffle.
                Ankle.X=G*FMath::Max(6.55,Ankle.X*G);
                Ankle.X+=G*Weight*5.7*FMath::Abs(Move.X);
            }
            if(Left)Ankle.Y+=Down*11.;
            else
            {
                Ankle.Z+=Down*7.9;
                Ankle.Y-=Down*27.;
            }
            if(Step.Firm>0.)
            {
                // Plant the leading heel before gathering the rear leg.
                // A long lunge needs the rear knee to come through sooner.
                const double Push=FMath::Clamp(Step.Moving,0.,1.);
                const double U=Left?Ramp(Step.Phase,.075,.773):Ramp(Step.Phase,.981-.247*Push*Push,1.474);
                const double Arc=FMath::Square(FMath::Sin(UE_DOUBLE_PI*U));
                const double Roll=Left?0.:(18.+26.*Step.Moving)*Beat(Step.Phase,.17,.63,.89,1.34);
                Ankle+=Step.Axis*(U*Step.Remaining-(1.-U)*Step.Travel);
                Ankle.Z+=(Left?5.1+3.9*Step.Moving:4.2+6.4*Step.Moving)*Arc;
                Pitch+=Left?14.*Beat(U,.45,.74,.83,1.)-8.*Beat(U,0.,.24,.34,.6):0.;
                Pitch-=Roll;
                if(Left)Ankle.Z+=(.064*FMath::Abs(Pitch)+1.1*Beat(U,.57,.81,.87,1.))*Step.Firm;
                if(Roll>0.)
                {
                    // Roll about the ball and counter-rotate the toes.
                    const int32 Ball=Id("ball_r");
                    const auto Pivot=Rest(Ball).GetTranslation();
                    Ankle+=Z(Turn).RotateVector(Pivot-X(-Roll).RotateVector(Pivot));
                    Ankle.Z+=.579*FMath::Sin(Roll*Rad);
                }
            }
            if(Figure.VaultPlayer&&Fighter.Action.Kind!="dodge")
            {
                const auto& Redirect=Figure.Footwork.Turn;
                const int32 Side=Left?0:1;
                const double Offset=Redirect.Heel[Side]*(1.-Weight);
                // Swing the lifted foot around the supporting hip. The
                // accepted advance stays on the actual movement axis.
                const FVector RestStep(Spread*Scale,15.8*Scale*G,0.);
                Ankle+=Z(Offset).RotateVector(RestStep)-RestStep;
                Ankle.Z+=Redirect.Lift[Side]*(1.-Weight);
                Turn+=Offset;
            }
            if(!Figure.VaultPlayer&&Fighter.Action.Kind=="dodge")FSlip(Fighter,Mesh.GetComponentTransform(),Figure.Footwork).Foot(G,Ankle,Pitch);
            if(MaxAdvance>=0.)
            {
                const auto& Last=PreviousAnkle[Left?0:1];
                const double Gap=FVector::Dist(Ankle,Last.GetLocation());
                if(Gap>MaxAdvance)
                {
                    const double U=FMath::Max(CatchUp,MaxAdvance/Gap);
                    const auto Axis=Last.GetRotation().GetAxisY();
                    Ankle=FMath::Lerp(Last.GetLocation(),Ankle,U);
                    Pitch=FMath::Lerp(FMath::Atan2(Axis.Z,Axis.Size2D())/Rad,Pitch,U);
                    Turn=FMath::Lerp(FMath::Atan2(-Axis.X,Axis.Y)/Rad,Turn,U);
                }
            }
            Chain(Thigh,Calf,Foot,Ankle,FVector(.15*G,1.,0.),Z(Turn)*X(Pitch),Turn,true);
            Rotate(Left?TEXT("ball_l"):TEXT("ball_r"),X(FMath::Max(0.,-Pitch)*(.8+.2*Step.Firm)));
        }
    }
};

struct FActing
{
    FStroke Stroke=Free;
    double ShortGrip=0.;
    FFooting Footing;
    double Guard=0.,Blow=0.,Hit=0.,Down=0.,Duck=0.,Bash=0.,Charge=0.,Send=0.,Drink=0.,Sip=0.,Tip=0.,Step=0.;
    double Tilt=0.,Look=0.,Arrow=0.,Loose=0.,Reload=0.,Aim=0.;
    double Brace=0.,Shoulder=0.;
    double Delivery=-1.; // Vault wind-up 0..1, release to recovery 1..2
    double Coil=0.,Check=0.,Spread=0.,Outside=0.,Pivot=0.;
    bool Linked=false,Launcher=false,Bow=false,Cross=false,SlideHaft=false;
};

// A heavy cut catches the upper rim. A short cut strikes the near edge.
// In close quarters the bearer tucks the shield to leave room for the
// hands. The same curve gives the attacking guard its point of contact.
static double Tuck(double Gap)
{
    return Gap>0.?20.*(1.-Ramp(Gap,94.,146.)):0.;
}

// A landed cut checks at the outside of the upper sleeve. A miss can
// still pass clear through the arc. Height varies with the defender.
static void Brush(FActing& P,const FYardFigure& Figure,const FYardFighter& F,
                  bool Heavy,double Before,double After)
{
    if(Figure.Gap<=0.||((Figure.BladeImpact>=0.||Figure.HasGuard)&&!Figure.OpposingShield.IsNone()))return;
    const auto Id=F.Weapon();
    const bool Spear=Id=="spear",Hatchet=Id=="axe",Mace=Id=="mace";
    const bool High=Heavy&&!Spear;
    const double Gap=FMath::Max(94.,Figure.Gap-P.Footing.Remaining);
    const double Meter=YardForge::Length(Id)+82.;
    if(Gap>=Meter+19.)return;
    const double Inside=1.-Ramp(Gap,109.,134.);
    const double Rise=F.Side==0?4.6:0.;
    // Aim the axe beard or a mace flange at the exposed sleeve.
    // Draw the hand back. Let the wide axe swing a little farther out
    // when the elbow reaches full extension near the limit of the cut.
    const bool HeadCut=!Heavy&&(Hatchet||Mace)&&Figure.OpposingShield.IsNone()&&
        !Figure.HasGuard&&Figure.BladeImpact<0.;
    const double X0=High?-22.4:HeadCut&&Hatchet?-39.9-4.95*Ramp(Gap,125.,146.):-38.1;
    const double Y0=Gap-(High?10.:17.);
    const double Z0=(High?139.85:119.)+Rise;
    const double GripDepth=HeadCut?(Hatchet?58.:61.):24.;
    const double Hand=P.Linked?(Spear?73.:High?66.:71.):FMath::Clamp(Y0-GripDepth,HeadCut?16.:39.,69.);
    const double L=Y0-Hand;
    const double GripX=High?(P.Linked?4.:-18.):(P.Linked?-12.:-31.-5.4*Inside);
    const double DX=(X0-GripX)/L;
    const double DZ=High?.265:.045;
    auto Stroke=Spear?Sample(Thrust,.314):P.Linked?Sample(Hammer,.6):Sample(Hard,.6);
    const double Face=(Hatchet?14.76:Mace?4.25:0.)*Ramp(L,31.,57.);
    Stroke.Grip=FVector(GripX-(High?0.:.92*Face),Hand,Z0-DZ*L+(High?Face:0.));
    Stroke.Grip=Stroke.Grip*(F.Side==1?173.1/177.:173.1/171.2);
    Stroke.Bearing=FMath::Atan2(DX,1.)/Rad;
    Stroke.Pitch=FMath::Atan2(DZ,FMath::Sqrt(1.+DX*DX))/Rad;
    Stroke.Swivel=High?42.:47.;
    Stroke.Roll=P.Linked?(High?-46.:-33.):(High?1.:Hatchet?-38.:-12.);
    Stroke.RearRoll=High?23.:38.;
    Stroke.RearSwivel=High?-35.:-41.;
    Stroke.Lean=Spear?14.:High?11.:9.;
    Stroke.Yaw=High?-21.:-13.;
    if(P.Linked&&!Spear)
    {
        Stroke.Hips.Y=.55;
        Stroke.Lean=High?7.8:6.5;
        Stroke.Yaw=High?-21.:-24.;
    }
    const double Enter=Ramp(Before,Spear?.27:High?.744:.61,Spear?.64:High?.954:.91);
    const double Wait=Ramp(Before,Spear?.58:High?.86:.79,1.);
    const double Leave=Ramp(After,.012,.31);
    if(Spear)
    {
        Stroke.Grip+=FVector(-2.,-8.,-6.)*(1.-Wait+Leave);
        Stroke.Bearing-=8.*(1.-Wait+Leave);
    }
    else
    {
        Stroke.Grip+=FVector(-4.,P.Linked?0.:-7.,High?6.:-4.)*Leave;
        Stroke.Pitch+=(High?28.:7.)*(1.-Wait)+(High?29.:16.)*Leave;
        Stroke.Bearing-=(High?2.:21.)*(1.-Wait)+(High?12.:21.)*Leave;
    }
    // Too near to extend a two-hand weapon, lift the rear hand across the
    // brow and strike with the near half of the shaft.
    if(P.Linked)
    {
        const double Close=1.-Ramp(Gap,113.,148.);
        const double Span=Gap-67.2;
        const double Cross=FMath::Atan2(-28.9,Span)/Rad;
        const double HighArc=FMath::Atan2(-3.1,FMath::Sqrt(Span*Span+28.9*28.9))/Rad;
        auto Short=Sample(Hammer,.512);
        Short.Grip=FVector(6.55+11.16*Leave,57.67+5.32*Leave,143.43+Rise+3.88*Leave)*(F.Side==1?173.1/177.:173.1/171.2);
        Short.Bearing=Cross-7.*(1.-Wait)-24.*Leave;
        Short.Grip.Y-=3.6*(1.-Ramp(Gap,94.,121.))*(1.-Wait+Leave);
        Short.Pitch=HighArc+33.*(1.-Wait)+29.64*Leave;
        Short.RearSwivel=-91.4;
        Short.Swivel=54.7;
        Short.Roll=-74.2;
        Short.RearRoll=-86.;
        Stroke=Mix(Stroke,Short,Close);
        // Clear the rear cuff as we cross from a rising shoulder cut to
        // full extension. The ash staff has the longest counterweight.
        const bool Ash=Id=="staff"||Id=="froststaff";
        if(Ash)
        {
            const double Mid=Beat(Gap,111.,126.,130.,147.);
            Stroke.Grip.Y+=7.*Mid;
            Stroke.Grip.X+=2.3*Mid;
            Stroke.Grip.Z+=4.1*Mid;
            Stroke.RearSwivel-=12.*Mid;
            if(!High)
            {
                Stroke.RearRoll+=21.*Beat(Gap,113.,127.,129.,140.);
                Stroke.RearSwivel-=16.*Beat(Gap,115.,127.,130.,140.)-12.*Beat(Gap,132.,142.,152.,166.);
            }
        }
    }
    auto Return=Mix(Stroke,P.Linked?Pair:Free,Ramp(After,.25,.994));
    P.Stroke=Mix(P.Stroke,Return,Enter*(1.-Ramp(Gap,Meter,Meter+19.)));
}

// Aim along the near shoulder of the crouching kiln hound. The normal
// sleeve mark sits above its coat. Pull the axe beard back by its lateral
// offset and bring both grips down together for the longer weapons.
static void LowCut(FActing& P,const FYardFigure& Figure,const FYardFighter& F,
                   bool Heavy,double Before,double After)
{
    const auto Id=F.Weapon();
    const double Gap=FMath::Max(117.,Figure.Gap-P.Footing.Remaining);
    const double Full=YardForge::Length(Id)+82.;
    const double Aim=1.-Ramp(Gap,Full,Full+19.);
    if(Aim<=0.)return;
    const bool Axe=Id=="axe",Mace=Id=="mace",Spear=Id=="spear";
    const bool Overhead=Heavy&&!Spear;
    const double Height=Axe?(Overhead?17.:5.):Mace&&!Overhead?4.:.0;
    const double Offset=Axe?(Overhead?4.1:16.):Mace&&!Overhead?3.:.0;
    const double Near=1.-Ramp(Gap,117.,157.);
    const double X0=P.Linked?-9.-(Spear?4.85:3.18)*Near:Axe&&!Heavy?-38.:Overhead?-26.:-31.;
    const double Y0=P.Linked?71.2-2.1*Near:FMath::Clamp(Gap-(Axe||Mace?85.:75.),37.,63.);
    const double Reach=FMath::Max(26.,Gap-22.-Y0);
    const double DX=((-22.-Offset)-X0)/Reach;
    const double GripHeight=(Overhead?111.:106.)+.46*Height;
    const double DZ=((Overhead?96.:91.)+Height-GripHeight)/Reach;
    auto Cut=P.Linked?Sample(Sweep,.32):Sample(Quick,.32);
    const double Raise=1.-Ramp(Before,Overhead?.702:.584,1.);
    const double Leave=Ramp(After,.014,.287);
    const double Shorten=Raise+Leave;
    Cut.Grip=FVector(X0-(P.Linked?1.9:5.1)*Shorten,
                     Y0+(P.Linked?1.7:-5.6)*Shorten,
                     GripHeight+(Overhead?18.:8.1)*Raise+4.1*Leave)*(173.1/171.2);
    Cut.Bearing=FMath::Atan2(DX,1.)/Rad-(Spear?3.4:Overhead?7.21:18.)*Shorten;
    Cut.Pitch=FMath::Atan2(DZ,FMath::Sqrt(1.+DX*DX))/Rad+
              (Spear?5.1:Overhead?58.:21.)*Raise+(Spear?4.1:Overhead?26.:14.)*Leave;
    Cut.Roll=P.Linked?-38.:Overhead?1.:Axe?-38.:-12.;
    Cut.Swivel=P.Linked?49.:Overhead?42.:47.;
    Cut.RearRoll=29.;
    Cut.RearSwivel=-39.;
    Cut.Hips=FVector(.61,4.11,-11.3);
    Cut.Lean=Overhead?18.3:15.4;
    Cut.Yaw=Overhead?-21.:-16.;
    const double BlendIn=Ramp(Before,Spear?.644:Overhead?.54:.419,.938)*Aim;
    const auto Return=Mix(Cut,P.Linked?Pair:Free,Ramp(After,.192,.992));
    P.Stroke=Mix(P.Stroke,Return,BlendIn);
    // Keep the butt clear of the mail until it has swung outside the ribs.
    if(P.Linked)P.Stroke.Grip.Y+=4.31*BlendIn*Beat(After,.18,.41,.52,.807);
    P.Look=13.1*Aim*Beat(Before+After,.0,.38,1.49,1.98);
}

// A weapon-only guard crosses from the right side of the wearer to
// their left. Solve both arcs about the same spot, between the grip
// and tip. A shield catch uses the rim instead, in Intercept below.
static FVector Crossing(int32 Wearer,double Gap)
{
    return FVector(15.4,41.+3.2*Ramp(Gap,94.,166.),Wearer==1?149.1:144.6);
}

static FStroke Bar(const FYardFighter& F,const FYardFigure& Figure,bool Linked)
{
    const auto Mark=Crossing(F.Side,Figure.Gap);
    auto Stroke=Linked?Pair:Free;
    const double Reach=Linked?10.5:31.;
    const double Flex=Beat(Figure.GuardImpact,.006,.069,.094,.212);
    const double DX=Linked?.23:.147,DZ=Linked?1.74:.66;
    Stroke.Grip=(Mark-FVector(Reach,DX*Reach,DZ*Reach)+FVector(-2.6,-5.4,-3.2)*Flex)*
        (F.Side==1?173.1/177.:173.1/171.2);
    Stroke.Bearing=FMath::Atan2(1.,DX)/Rad;
    Stroke.Pitch=FMath::Atan2(DZ,FMath::Sqrt(1.+DX*DX))/Rad-5.*Flex;
    Stroke.Roll=Linked?-41.:31.;
    Stroke.Swivel=Linked?57.:18.;
    Stroke.RearSwivel=-92.;
    Stroke.RearRoll=39.;
    Stroke.Lean=7.-4.*Flex;
    Stroke.Yaw=4.-6.*Flex;
    Stroke.Hips=FVector(-1.8,-.7,-8.1-2.9*Flex);
    return Stroke;
}

static void CrossBlades(FActing& P,const FYardFigure& Figure,const FYardFighter& F,
                        bool Heavy,double Before,double After)
{
    const bool Met=Figure.BladeImpact>=0.;
    if((!Met&&!Figure.HasGuard)||!Figure.OpposingShield.IsNone()||YardForge::Launcher(Figure.OtherWeapon))return;
    const double Gap=Met?Figure.CheckedGap:FMath::Max(94.,Figure.Gap-P.Footing.Remaining);
    if(Gap<90.||Gap>YardForge::Length(F.Weapon())+92.)return;
    const auto C=Crossing(1-F.Side,Gap);
    const double Span=Gap-C.Y;
    // At shoulder height a straight cut lines up with the two-hand
    // guard in the visitor camera. Carry the elbow around the centre
    // instead, leaving space for the pommel ahead of the brow.
    const bool Wide=Heavy&&(F.Weapon()=="sword"||F.Weapon()=="emberblade")&&YardForge::TwoHands(Figure.OtherWeapon);
    const double Grip=FMath::Clamp(Span-24.,P.Linked||Wide?40.:31.,P.Linked?63.:61.);
    const double Length=Span-Grip;
    const double X0=P.Linked?-4.:Wide?FMath::Min(-9.,-C.X+.267*Length):-21.;
    const double DX=(-C.X-X0)/Length,DZ=Heavy?.405:.139;
    const bool HighBar=YardForge::TwoHands(Figure.OtherWeapon);
    const double LongReach=Ramp(Gap,128.,171.);
    const double Edge=HighBar?
        (P.Linked?6.22+.81*LongReach+(Heavy?.51*Ramp(Gap,94.,116.):0.):
         7.55-.39*Ramp(Gap,94.,138.)-.99*LongReach+(Heavy?0.:.76-.27*LongReach)):
        4.10+(P.Linked?0.:Heavy?.39:-.32)-.147*LongReach;
    auto Hit=P.Linked?Sample(Hammer,.54):Sample(Hard,.537);
    const double RollOff=Wide?2.69-1.43*Ramp(Gap,104.,165.):0.;
    Hit.Grip=FVector(X0,Grip,C.Z+Edge-RollOff-DZ*Length)*(F.Side==1?173.1/177.:173.1/171.2);
    Hit.Bearing=FMath::Atan2(DX,1.)/Rad;
    Hit.Pitch=FMath::Atan2(DZ,FMath::Sqrt(1.+DX*DX))/Rad;
    Hit.Roll=P.Linked?-57.:Heavy?-18.:-21.;
    Hit.Swivel=P.Linked?27.:Heavy?41.:64.;
    Hit.RearRoll=-43.;
    Hit.RearSwivel=-73.;
    Hit.Yaw=-11.;
    Hit.Lean=8.;
    if(!Met)
    {
        const double Wind=1.-Ramp(Before,.807,1.);
        Hit.Pitch+=(Heavy?36.:13.)*Wind;
        Hit.Bearing-=(Heavy?5.:31.)*Wind;
        const double Rise=Ramp(Before,Heavy?.739:.605,.953)*Figure.OpposingGuard;
        P.Stroke=Mix(P.Stroke,Hit,Rise);
        return;
    }
    auto Lifted=Hit;
    Lifted.Pitch+=42.;
    Lifted.Bearing-=27.;
    Lifted.Grip+=FVector(-4.,P.Linked?5.:-9.,6.);
    Lifted.Yaw+=15.;
    Lifted.Lean-=8.;
    const double T=Figure.BladeImpact;
    const double Release=Figure.Turned?Ramp(T,.141,.60):Ramp(After,.242,.98);
    P.Stroke=Mix(Mix(Hit,Lifted,Ramp(T,.012,.135)),P.Linked?Pair:Free,Release);
    P.Blow=FMath::Max(P.Blow,1.-Ramp(T,.037,.143));
}

static void Intercept(FActing& P,const FYardFigure& Figure,const FYardFighter& Fighter,
                      bool Heavy,double Before,double After)
{
    const bool Met=Figure.BladeImpact>=0.;
    if((!Met&&!Figure.HasGuard)||Figure.OpposingShield.IsNone())return;
    const double Gap=Met?Figure.CheckedGap:Figure.Gap-P.Footing.Remaining;
    if(Gap<=0.||Gap>YardForge::Length(Fighter.Weapon())+95.)return;
    const auto Shield=Figure.OpposingShield;
    const bool Small=Shield=="buckler",Round=Shield=="roundshield";
    const double Lift=Fighter.Side==0?4.:0.;
    const double Back=Tuck(Gap);
    const double Span=Gap-55.+Back-.42*Lift;
    const double H=Small?143.4:Round?158.:155.5;
    const double Edge=Small?-24.8:Round?-43.3:-39.9;
    const double GripY=FMath::Clamp(Span-18.,38.,55.);
    const double Pull=Span-GripY;
    const double DX=Heavy?-.315:-.248,DZ=Heavy?.764:.091;
    auto Bind=P.Linked?Sample(Hammer,.545):Sample(Hard,.537);
    Bind.Grip=FVector((Heavy?-7.:Edge-2.17+.012*(Pull-18.))-DX*Pull,GripY,(Heavy?H+(P.Linked?1.15-.016*(Pull-18.):1.61):121.)+Lift-DZ*Pull);
    Bind.Grip=Bind.Grip*(Fighter.Side==1?173.1/177.:173.1/171.2);
    Bind.Bearing=FMath::Atan2(DX,1.)/Rad;
    Bind.Pitch=FMath::Atan2(DZ,FMath::Sqrt(1.+DX*DX))/Rad;
    Bind.Swivel=Heavy?24.:27.;
    Bind.Roll=P.Linked?Heavy?-54.:-41.:Heavy?1.:-21.;
    Bind.RearRoll=Heavy?11.:27.;
    Bind.RearSwivel=Heavy?-29.:-39.;
    Bind.Lean=Heavy?9.:6.;
    Bind.Yaw=Heavy?-14.:5.;
    if(!Met)
    {
        const double Weight=Ramp(Before,Heavy?.721:.64,Heavy&&Gap<109.?.887:.967);
        if(Heavy)Bind.Pitch+=19.*(1.-Ramp(Before,.84,1.));
        else Bind.Bearing-=21.*(1.-Ramp(Before,.78,1.));
        P.Stroke=Mix(P.Stroke,Bind,Weight);
        return;
    }
    // Keep the hands on the grip at the turn. Then let the blade spring
    // up and out as the wearer yields the shoulder and gathers the feet.
    auto Rebound=Bind;
    Rebound.Grip+=Heavy?FVector(-8.,-10.,13.):FVector(1.,-7.,7.);
    Rebound.Bearing-=Heavy?11.:22.;
    Rebound.Pitch+=Heavy?33.:29.;
    Rebound.Lean-=8.;
    Rebound.Yaw+=13.;
    const double Age=Figure.BladeImpact;
    const double Recover=Figure.Turned?Ramp(Age,.17,.63):Ramp(After,.27,.97);
    P.Stroke=Mix(Mix(Bind,Rebound,Ramp(Age,.008,.144)),P.Linked?Pair:Free,Recover);
}

// Check with the boss or brace the staff between both fists. Leave
// enough room for a second shield and its forearm at the minimum gap.
// The free shoulder winds back first and the feet supply the push.
static void Shove(FActing& P,const FYardFigure& Figure,const FYardFighter& F)
{
    const double Age=F.Action.Elapsed,At=F.Action.Contact;
    const double Gap=FMath::Max(94.,Figure.Gap-P.Footing.Remaining);
    const double Load=Beat(Age,0.,At*.36,At+.131,At+.396);
    const double Press=Ramp(Age,.32*At,At)*(1.-Ramp(Age,At+.019,At+.265));
    const double Extend=Beat(Age,At,At+.069,At+.085,At+.223);
    const bool Met=Figure.BladeImpact>=0.;
    const double Distance=Met?Figure.CheckedGap:Gap;
    const double Body=(F.Side==1?177.:171.2)/173.1;
    const double Other=(F.Side==1?171.2:177.)/173.1;
    const bool Small=F.Shield()=="buckler",OppSmall=Figure.OpposingShield=="buckler";
    const bool Large=F.Side==1;
    const bool Blade=F.Weapon()=="longsword";
    const bool Screen=!Figure.OpposingShield.IsNone();
    const double Toward=FMath::Clamp((Distance-94.)/43.,0.,1.);
    const double Brace=Met?1.:Figure.HasGuard?Figure.OpposingGuard:0.;
    const double Front=Distance-(49.8-Tuck(Distance))*Other;
    double Caught=0.;
    if(P.Linked)
    {
        const bool High=YardForge::TwoHands(Figure.OtherWeapon);
        const double Edge=Blade?(OppSmall?1.53:.28):(OppSmall?.22:.34);
        Caught=Screen?Front-22.+(OppSmall?2.7:0.)+Edge:
            Distance-(High?45.2:51.93)-3.2*Ramp(Distance,94.,166.);
    }
    else if(Screen)
    {
        const bool Round=Figure.OpposingShield=="roundshield";
        // Projected separation of the grips at first touch. The other
        // curved boss sits lower on the shorter of the two wearers.
        const double Buttons=Small?
            (Large?(OppSmall?29.46:Round?31.76:31.56):(OppSmall?29.35:Round?32.53:32.18)):
            (Large?(OppSmall?32.28:34.55):(OppSmall?31.79:Round?34.89:34.67));
        Caught=Front-Buttons;
        if(F.Shield()=="kite")Caught+=Large?(OppSmall?.47:.27):OppSmall?.11:0.;
    }
    else
    {
        const double HighBar=YardForge::TwoHands(Figure.OtherWeapon)?1.:0.;
        Caught=Distance-56.8-10.*HighBar+(Small?.91+2.73*HighBar:0.)
            -3.2*Ramp(Distance,94.,166.)-(HighBar?(Large?.59:0.):6.3);
    }
    // Without a raised guard, stop against the opponent's forward
    // knuckles. At the closest mark roll the boss outside the hand.
    const double Hand=Large?(Small?72.3:76.2):(Small?70.5:73.1);
    const double Exposed=Distance-(Blade?53.:P.Linked?45.:Hand);
    P.Outside=(1.-Brace)*FMath::Clamp((100.-Distance)/6.,0.,1.);
    const double Floor=Large?27.-2.4*Ramp(Distance,97.,100.):27.;
    const double Forward=FMath::Clamp(FMath::Lerp(Exposed,Caught,Brace),Floor,76.);
    P.Check=Forward+6.4*Extend;
    P.Coil=Load;
    P.Bash=Press;
    auto Pull=P.Linked?Pair:Free;
    Pull.Grip=P.Linked?FVector(-16.,37.,118.):FVector(-28.,37.,121.);
    Pull.Yaw=-10.;
    Pull.Lean=-1.;
    Pull.Hips=FVector(-3.4,-2.,-9.1);
    Pull.Bearing=P.Linked?-71.:-28.;
    Pull.Pitch=P.Linked?36.:58.;
    auto Thrusting=Pull;
    Thrusting.Hips=FVector(3.4,.9+3.1*Toward,-11.6);
    Thrusting.Lean=-1.+6.6*Toward;
    Thrusting.Yaw=P.Linked?3.:11.;
    if(P.Linked)
    {
        const double Reach=Ramp(Forward,54.,70.);
        Thrusting.Hips.Y+=2.1*Reach;
        Thrusting.Lean+=8.9*Reach;
        const double Rise=Large?122.6:127.;
        Thrusting.Grip=FVector(Blade?-19.7:-23.,P.Check,Rise+(Blade?5.8:4.9))*(1./Body);
        P.Spread=Blade?0.:15.*Press;
        Thrusting.Bearing=Blade?-88.2:-89.;
        Thrusting.Pitch=Blade?32.3:18.;
        Thrusting.Roll=Blade?16.2:-84.;
        Thrusting.RearRoll=Blade?-23.:-18.;
        Thrusting.Swivel=Blade?72.5:21.;
        Thrusting.RearSwivel=Blade?-50.7:-33.;
    }
    else
    {
        Thrusting.Grip=FVector(-33.,25.,113.);
        Thrusting.Bearing=-38.;
        Thrusting.Pitch=62.;
        Thrusting.Roll=-13.;
    }
    P.Stroke=Mix(Mix(P.Stroke,Pull,Load),Thrusting,Press);
}

// The pelvis starts the turn. The rib cage and wrist catch up as the
// forward heel lands. Leave a quiet interval around every authored bind
// so shakes and recovery never pull the blade off the contact mark.
static void Transfer(FActing& P,const FYardFigure& Figure,const FYardFighter& F,double Before,double After)
{
    if(F.Menu||P.Launcher)return;
    auto& S=P.Stroke;
    const auto Kind=F.Action.Kind;
    if(Kind=="light"||Kind=="heavy")
    {
        const bool Heavy=Kind=="heavy";
        const double Mass=Heavy?1.:.58;
        const double Load=Beat(Before,.0,.374,.51,.81)*Mass;
        const double Drive=Beat(Before,.37,.68,.78,.958)*Mass;
        const double Carry=Beat(After,.097,.211,.251,.688)*Mass;
        const double Settle=Beat(After,.246,.55,.66,.99)*Mass;
        const double Follow=Figure.BladeImpact>=0.?-.51:1.;
        P.Pivot=4.3*Load-6.2*Drive+2.4*Settle;
        P.Tilt+=2.6*Load-2.41*Drive-2.8*Carry+1.45*Settle;
        S.Hips+=FVector(-1.37*Load+1.68*Drive+1.53*Carry,
                        -1.45*Load+1.72*Drive+2.61*Carry*Follow-.87*Settle,
                        -1.72*Load-1.13*Drive-3.58*Carry+.57*Settle);
        S.Lean+=-2.13*Load+1.94*Drive+4.8*Carry*Follow-1.68*Settle;
        S.Yaw+=2.4*Load-2.16*Drive-5.75*Carry*Follow+1.31*Settle;
        // An overhead stroke follows through low. A quick cut travels
        // farther across the body. Both hands of a staff share the motion.
        const double ArmWeight=F.Weapon()=="spear"?.23:P.Linked?.55:1.;
        S.Grip+=FVector(-1.57*Load+(Heavy?2.21:6.4)*Carry*Follow,
                        -1.72*Load-1.03*Settle,
                         2.21*Load-(Heavy?5.91:3.27)*Carry*Follow+1.67*Settle)*ArmWeight;
        S.Pitch+=(3.8*Load-(Heavy?7.8:4.1)*Carry*Follow+2.3*Settle)*ArmWeight;
        S.Bearing+=(-3.2*Load+(Heavy?4.1:13.7)*Carry*Follow-2.5*Settle)*ArmWeight;
        S.Roll+=(-4.3*Load+5.17*Drive-4.8*Carry*Follow)*ArmWeight;
    }
    if(Figure.GuardImpact<0.||P.Guard<=0.||P.Linked||F.Shield().IsNone()||
       (Kind!="block"&&Kind!="idle"&&Kind!="move"))return;
    // The rim gives first. The shoulder then carries the load diagonally
    // down through the opposite hip. A buckler needs less of the body.
    const double Age=Figure.GuardImpact;
    const double Mass=P.Guard*(F.Shield()=="buckler"?.64:1.);
    const double Brace=Beat(Age,.007,.093,.111,.267)*Mass;
    const double Return=Beat(Age,.112,.201,.218,.341)*Mass;
    S.Hips+=FVector(-1.71*Brace,-2.46*Brace+.64*Return,-2.91*Brace+.49*Return);
    S.Yaw+=-6.71*Brace+2.11*Return;
    S.Lean+=-4.65*Brace+1.84*Return;
    P.Pivot+=1.47*Brace;
    P.Tilt+=3.71*Brace-1.34*Return;
    S.Grip+=FVector(-1.83*Brace,-2.31*Brace,2.34*Brace-.74*Return);
    S.Pitch+=5.37*Brace-2.21*Return;
}

#include "YardSwing.inl"

// Transfer pressure between the planted feet. Let the pelvis lead the
// shoulder, leaving the grip and the line of aim quiet during a held shot.
static void VaultDelivery(FActing& P,const FYardFighter& F)
{
    const double T=P.Delivery;
    auto& S=P.Stroke;
    if(F.Action.Kind=="reload")
    {
        const double Haul=Beat(T,.23,.64,.67,.97);
        S.Hips+=FVector(3.,4.,-7.8)*P.Reload+FVector(-4.,-6.,3.)*Haul;
        S.Yaw+=14.*P.Reload-9.*Haul;
        S.Lean-=7.*Haul;
        P.Tilt+=4.*P.Reload-6.*Haul;
        P.Pivot+=5.*P.Reload-8.*Haul;
        return;
    }
    const double Load=Beat(T,0.,.35,.42,.89);
    const double Follow=Beat(T,1.,1.24,1.31,1.86);
    if(F.Action.Kind=="cast")
    {
        // The bow occupies the left hand. Mirror the drive through the
        // opposite shoulder when the spell leaves the right palm.
        const double Side=P.Bow?-1.:1.;
        const bool Mend=F.Action.Spell=="mend",Storm=F.Action.Spell=="storm";
        const double Reach=P.Send*(Mend?.27:Storm?.62:1.);
        S.Hips+=FVector(Side*(2.8*Load-1.9*Reach),-3.1*Load+4.8*Reach+1.85*Follow,
                        -5.*Load+(Storm?2.1:-2.7)*Reach-2.4*Follow);
        S.Yaw+=Side*(-13.*Load+17.*Reach+3.4*Follow);
        S.Lean+=3.4*Load+(Storm?-8.:6.2)*Reach+3.8*Follow;
        P.Tilt+=Side*(3.9*Load-4.2*Reach+1.7*Follow);
        P.Pivot+=Side*(-4.1*Load+4.6*Reach-1.9*Follow);
        P.Look+=(Mend?13.:Storm?-11.:1.4)*P.Send;
        return;
    }
    const double Press=P.Aim,DrawWeight=P.Cross&&F.Action.Kind=="light"?.38:1.;
    S.Hips+=FVector(-2.8,-3.4,-4.2)*(Load*DrawWeight)+FVector(1.2,2.1,-1.2)*Press+
        (P.Cross?FVector(-1.2,-1.9,-1.2):FVector(1.7,2.3,-2.1))*Follow;
    S.Yaw+=DrawWeight*(6.8*Load+3.1*Press)+(P.Cross?-4.8:5.1)*Follow;
    S.Lean+=DrawWeight*(4.7*Load+(P.Cross?2.4:-1.8)*Press)+(P.Cross?-2.75:1.4)*Follow;
    P.Pivot+=DrawWeight*(5.4*Load-2.3*Press)+1.8*Follow;
    P.Tilt+=DrawWeight*(3.1*Load-1.45*Press)+2.2*Follow;
}

static FActing Plan(FYardFigure& Figure,const FYardFighter& F,float Dt)
{
    FActing P;
    // In the rehearsal desk any pose may immediately follow any other.
    // Seed filters from this sample. Ordinary pauses retain their history.
    if(Figure.Seek)
    {
        Figure.PreviousStrike=NAME_None;
        Figure.PreviousTime=-1.;
        Figure.Stride=Figure.Turned?(Figure.BindKind=="heavy"?48.:22.):0.;
        const double Speed=F.Menu?0.:F.Velocity.Size2D();
        Figure.Walk=Speed>10.?1.f:0.f;
        Figure.Run=float(Ramp(Speed,155.,340.));
        Figure.Gait=float(FMath::Frac(F.Clock*Speed/(127.+86.*Figure.Run)));
        Figure.Guard=(F.Guarding||F.Action.Kind=="block")?1.f:0.f;
    }
    if(Figure.TravelGait>=0.f&&(F.Feet-Figure.PreviousFooting).SizeSquared2D()>100.*100.)
        Figure.TravelGait=-1.f;
    P.Footing=FFooting::Measure(Figure,F);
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
    // A Vault evade has its own foot path. Its burst speed must not
    // schedule a running step on the first frame after landing.
    const bool Evading=Figure.VaultPlayer&&Figure.Footwork.Beat==FDelveStride::Evade&&A.Kind=="dodge";
    const double Rate=F.Menu||Evading?0.:F.Velocity.Size2D();
    const float Advance=FMath::Clamp(Dt,0.f,.08f);
    Figure.Walk=FMath::FInterpConstantTo(Figure.Walk,Rate>10.?1.f:0.f,Advance,8.f);
    Figure.Run=FMath::FInterpTo(Figure.Run,float(Ramp(Rate,155.,340.)),Advance,12.f);
    const float StartGait=Figure.Gait;
    Figure.Gait=FMath::Frac(Figure.Gait+float(Advance*Rate/(127.+86.*Figure.Run)));
    // A moving dodge takes off from the last step. Release it as Walk
    // fades to zero, before landing takes over.
    const bool PushOff=Evading&&Figure.TravelGait>=0.f&&A.Elapsed<.14f;
    const bool FreeStep=A.Kind=="idle"&&Figure.Footwork.Beat==INDEX_NONE&&
        (Rate>10.||Figure.TravelGait>=0.f)&&Figure.BladeImpact<0.&&Figure.GuardImpact<0.;
    if(Figure.VaultPlayer&&!F.Menu&&!Figure.Seek&&!Figure.Turned&&F.HP>0.f&&
       (FreeStep||PushOff)&&Figure.Walk>0.f)
    {
        // Keep the last world-space direction while the stance settles.
        // An abrupt reversal gathers the feet before the new push.
        const auto Goal=F.Velocity.GetSafeNormal2D();
        if(Figure.TravelGait<0.f)
        {
            Figure.TravelAxis=Goal;
            Figure.TravelGait=StartGait;
            Figure.Planted[0]=Figure.Planted[1]=false;
        }
        else if(Rate>10.)Figure.TravelAxis+=(Goal-Figure.TravelAxis).GetClampedToMaxSize(Advance*14.);
        P.Footing.Axis=Figure.Body.Get()->GetComponentTransform().InverseTransformVectorNoScale(Figure.TravelAxis);
        const double Side=FMath::Abs(P.Footing.Axis.X);
        if(Rate>10.)
            Figure.TravelCycle=float(FMath::Max(FMath::Lerp(127.+86.*Figure.Run,78.+63.*Figure.Run,Side),Rate*.34));
        P.Footing.Cycle=Figure.TravelCycle;
        Figure.TravelGait=FMath::Frac(Figure.TravelGait+float(Advance*Rate/P.Footing.Cycle));
    }
    else Figure.TravelGait=-1.f;
    Figure.Guard=FMath::FInterpConstantTo(Figure.Guard,F.Guarding||A.Kind=="block"?1.f:0.f,Advance,10.4f);
    P.Guard=Ease(Figure.Guard);
    if(Figure.GuardImpact>=0.&&(F.Guarding||A.Kind=="idle"||A.Kind=="move"))
        P.Guard=FMath::Max(P.Guard,1.-Ramp(Figure.GuardImpact,.05,.171));
    P.Bash=A.Kind=="bash"?Ease(Before)*(1.-Ramp(After,.02,.78)):0.;
    const bool Rising=A.Kind=="dodge"&&Figure.Footwork.Recoil>=0.f;
    // Start from the struck pose. Let the hips lead into the step and
    // unwind the shoulders during the first planted foot's push.
    const double RecoilPhase=Rising?FMath::Min(1.,Figure.Footwork.Recoil+Time/.28):T;
    P.Hit=A.Kind=="hit"||A.Kind=="stagger"||Rising?Beat(RecoilPhase,0.,.19,.44,1.):0.;
    P.Down=A.Kind=="down"||(F.HP<=0.f&&!F.Menu)?Ramp(Time,0.,.64):0.;
    P.Duck=!Figure.VaultPlayer&&A.Kind=="dodge"?Beat(T,.01,.28,.56,1.):0.;
    if(A.Kind=="drink")
    {
        P.Drink=Beat(T,.0,.161,.865,1.);
        P.Sip=Beat(T,.187,.495,.637,.846);
        P.Tip=Beat(T,.45,.566,.622,.724);
    }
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
    if(Attack&&!P.Launcher)
    {
        if(F.Side==0&&!F.Menu&&Figure.OpposingCreature=="hound"&&Figure.Gap>0.&&
           !Figure.HasGuard&&Figure.BladeImpact<0.)
            LowCut(P,Figure,F,Strong,Before,After);
        else Brush(P,Figure,F,Strong,Before,After);
    }
    if((Attack||Figure.Turned)&&!P.Launcher)
    {
        const bool Force=Figure.Turned?Figure.BindKind=="heavy":Strong;
        Intercept(P,Figure,F,Force,Before,After);
        CrossBlades(P,Figure,F,Force,Before,After);
    }
    auto& S=P.Stroke;
    const FStroke Stop=Bar(F,Figure,P.Linked);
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
    if(A.Kind=="bash"&&!P.Launcher&&(P.Linked||!F.Shield().IsNone()))Shove(P,Figure,F);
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
    if(Figure.VaultPlayer&&!F.Menu)
    {
        if(A.Kind=="cast")
        {
            P.Delivery=Before+After;
            P.Charge=Beat(P.Delivery,0.,.67,1.18,2.);
            P.Send=Beat(P.Delivery,.31,1.,1.23,1.98);
        }
        else if(P.Cross&&A.Kind=="reload")
        {
            P.Delivery=T;
            P.Reload=Beat(T,0.,.23,.668,1.);
            S.Lean=4.+16.*P.Reload;
        }
        else if(P.Launcher&&Attack)
        {
            // Held shots freeze half a simulation tick before contact.
            // Use the live draw once, then follow the authoritative release.
            P.Delivery=FMath::Max(Before,FMath::Clamp(double(F.Draw),0.,1.))+After;
            P.Aim=Beat(P.Delivery,0.,P.Cross?1.:.84,1.13,1.98);
            if(P.Bow)P.Arrow=Ramp(P.Delivery,.06,1.)*(1.-P.Loose);
            S.Yaw=P.Bow?FMath::Lerp(12.,48.,P.Aim):FMath::Lerp(13.,21.,P.Aim);
            S.Lean=4.+3.*P.Aim;
        }
    }
    if(P.Bow&&(P.Charge>.07||P.Drink>.07))Figure.Nocked=false;
    Figure.Draw=P.Arrow;
    const double Gait=(P.Footing.Cycle>0.?Figure.TravelGait:Figure.Gait)*2.*UE_DOUBLE_PI;
    const double Moving=Figure.Walk;
    const double Sway=Moving*FMath::Sin(Gait),Bounce=Moving*FMath::Cos(2.*Gait-.275);
    const double Calm=(1.-P.Coil)*(1.-P.Blow)*(1.-P.Down)*(1.-P.Aim)*(1.-(P.Linked||F.Shield().IsNone()?P.Guard:0.));
    S.Grip+=FVector(.76*Pulse+1.94*Sway,-1.52*Sway+.7*Pulse,1.06*Pulse-2.33*Bounce)*Calm;
    S.Pitch+=Calm*(1.75*Pulse+3.86*Sway);
    S.Bearing+=Calm*(1.4*Pulse-4.2*Sway);
    S.Hips+=FVector(2.26*Sway+.51*Pulse,.7*Pulse,-2.17*Bounce+.47*Pulse)*Calm;
    S.Yaw+=Calm*(1.3*Pulse-6.*Sway);
    S.Lean+=Calm*(1.26*Pulse+4.26*Figure.Run);
    P.Tilt=-11.*P.Duck+7.8*P.Hit+Figure.Run*1.65*Sway;
    const double Stagger=A.Kind=="stagger"||Rising?1.4:1.;
    S.Lean+=18.*P.Duck-17.*P.Hit*Stagger+24.*P.Down+5.*P.Bash-6.*P.Sip;
    S.Yaw+=24.*P.Hit*Stagger+10.*P.Duck;
    S.Hips+=FVector(-8.9*P.Duck-4.4*P.Hit,-9.*P.Duck-6.*P.Hit+3.6*P.Bash,-16.7*P.Duck-4.9*P.Hit);
    S.Hips.Z-=43.*P.Down+2.7*P.Footing.Moving*Beat(P.Footing.Phase,.34,.62,.81,.98);
    S.Hips.Y-=7.1*P.Down;
    S.Grip+=FVector(-11.*P.Duck-8.*P.Hit,-9.*P.Duck-10.*P.Hit,-19.*P.Duck-2.*P.Hit);
    S.Grip+=FVector(-12.,-6.,-64.)*P.Down;
    S.Pitch+=13.*P.Hit-41.*P.Down;
    if(!Figure.VaultPlayer&&A.Kind=="dodge")
    {
        const FSlip Slip(F,Figure.Body.Get()->GetComponentTransform(),Figure.Footwork);
        // The pelvis dips under load before both feet leave the ground.
        // The leading shoulder checks first over the landing foot.
        S.Hips+=FVector(8.9,9.,16.7)*P.Duck+Slip.Axis*Slip.Drive;
        S.Hips.Z-=Slip.Drop;
        P.Tilt+=P.Duck*(11.+11.8*Slip.Axis.X);
        S.Yaw-=P.Duck*(10.+13.2*Slip.Axis.X);
        S.Lean+=P.Duck*(-9.+7.*Slip.Axis.Y);
        S.Grip+=Slip.Axis*(.6*Slip.Drive);
        S.Grip.Z+=19.*P.Duck-Slip.Drop;
    }
    // Keep the inner hook of an axe away from a nearby opponent's
    // head as the arm returns to the resting guard.
    if(Id=="axe"&&!F.Menu&&Figure.Gap>0.)
    {
        const double Clear=(1.-Ramp(Figure.Gap,113.,145.))*(1.-P.Guard)*(1.-P.Bash);
        const double Ready=Attack?1.-Beat(Before+After,.06,.35,1.32,1.71):1.;
        S.Bearing-=Clear*Ready*21.;
        S.Grip.X-=Clear*Ready*2.7;
    }
    if(P.Delivery>=0.)VaultDelivery(P,F);
    Transfer(P,Figure,F,Before,After);
    // A fast one-handed finisher can have just four frames before
    // contact. Lift from the parry sooner and give the descending
    // stroke the time saved. Leave the previous pose on that curve.
    // The offset and its slope are zero at both ends.
    double Wind=Before;
    ReadGuard(P,Figure,F);
    if(Figure.VaultPlayer&&!P.Linked&&Figure.Footwork.Beat==FDelveStride::Finish&&A.Kind=="light")
    {
        const double Mid=4.*Before*(1.-Before);
        Wind+=.10*(1.-Ramp(Contact,.122,.197))*Mid*Mid;
    }
    else if(Figure.Withdrawal.WatchGuard)
    {
        // Give a short returning stroke room to turn onto a late block.
        const double Mid=4.*Before*(1.-Before);
        const double Near=1.-Ramp(Figure.Gap-Figure.Footwork.Remaining,89.,116.);
        Wind+=.115*Near*(1.-Ramp(Contact,.155,.26))*Mid*Mid;
    }
    VaultCuts(P,Figure,F,Wind,After);
    Withdraw(P,Figure,F,Wind);
    if(Figure.VaultPlayer)P.Pivot+=Figure.Footwork.Turn.Waist*(1.-P.Down);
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
static void BodyAction(FSolve& K,const FActing& P,FYardFigure& Figure,const FYardFighter& Fighter)
{
    const auto& S=P.Stroke;
    const FVector Hip=S.Hips*K.Scale;
    K.Rotate("pelvis",Z(.34*S.Yaw+P.Pivot)*Y(P.Tilt*.48)*X(-S.Lean*.11));
    K.Position("pelvis",Hip);
    auto Spine=[&](FName Name,double Weight)
    {
        K.Rotate(Name,Z((.66*S.Yaw-P.Pivot)*Weight)*Y(P.Tilt*.52*Weight)*X(-S.Lean*.89*Weight));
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
    if(FMath::Abs(P.Shoulder)>.001)
    {
        K.Rotate("clavicle_r",Y(P.Shoulder));
        K.Rotate("clavicle_l",Y(-.47*P.Shoulder));
    }
    // Turn the chin into the crook of the raised arm. Keep the hand
    // on the lip while the vessel tips above the horizontal.
    const double Yaw=-S.Yaw+3.*P.Hit+29.*P.Sip;
    const double Pitch=-2.1-P.Look+S.Lean-3.4*P.Blow+7.6*P.Hit-48.*P.Down-11.*P.Reload+8.1*P.Sip+5.5*P.Tip;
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
    K.Legs(Figure,Fighter,P.Down,P.Footing);
    // Follow the two knees in pelvis space. A phase-only approximation
    // exposes a thigh whenever the wearer holds a leading leg still.
    const auto Inv=K.Current(K.Id("pelvis")).GetRotation().Inverse();
    auto Raise=[&](bool Left,double& Open,double& Swing)
    {
        const FVector Calf=K.Current(K.Id(Left?"calf_l":"calf_r")).GetTranslation();
        const FVector Thigh=K.Current(K.Id(Left?"thigh_l":"thigh_r")).GetTranslation();
        const FVector Local=Inv.RotateVector(Calf-Thigh);
        const FVector Foot=K.Current(K.Id(Left?"foot_l":"foot_r")).GetTranslation();
        const FVector Lower=Inv.RotateVector(Calf-Foot);
        Swing=FMath::Clamp(FMath::Atan2(Lower.Y,Lower.Z)/Rad,0.,103.);
        Open=FMath::Atan2(Left?Local.X:-Local.X,FMath::Sqrt(Local.Y*Local.Y+Local.Z*Local.Z))/Rad;
        return FMath::Atan2(Local.Y,-Local.Z)/Rad;
    };
    double LW,RW,LS,RS;
    const double L=Raise(true,LW,LS),R=Raise(false,RW,RS);
    const double Front=FMath::Max(L,R),Back=FMath::Min(L,R);
    for(int32 I=0;I<8;++I)
    {
        const double A=I*UE_DOUBLE_PI*.25,Side=FMath::Sin(A),Fore=FMath::Cos(A);
        const double Base=Side>0.?L:R;
        const double Flex=I==4?FMath::Max(LS,RS):Side>0.?LS:RS;
        const double SweepOut=FMath::Clamp((Flex-12.)*.34,0.,27.);
        const double FoldPitch=I==0?Front-4.:I==4?Back-6.-SweepOut:
            Fore>.25?.74*Base+.26*Front-2.5:Fore<-.25?.72*Base+.28*Back-6.-SweepOut:Base-4.;
        const double W=FMath::Clamp((Side>0.?LW:RW)+1.5,4.,32.);
        const auto Joint=FName(*FString::Printf(TEXT("fold_%d"),I));
        K.Rotate(Joint,X(FoldPitch)*Y(-W*Side));
        double Gather=0.;
        if(!Figure.VaultPlayer&&Fighter.Action.Kind=="dodge"&&I>=4&&I<=6)
        {
            const FSlip Slip(Fighter,K.Mesh.GetComponentTransform(),Figure.Footwork);
            Gather=Beat(Slip.Time,.226,.307,.367,.433)*FMath::Max(Slip.Axis.Y,0.);
        }
        K.Position(Joint,FVector(Side*(1.19+.58*P.Down+1.5*Gather),Fore*(.43+2.*Gather),
            (I>=3&&I<=5?SweepOut*.31:0.)+6.2*Gather));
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
                    FGrip& Right,FGrip& Left,FQuat& Weapon,bool Vault)
{
    const double T=P.Aim;
    const double Lift=P.Reload;
    const double Guard=FMath::Max(P.Guard,P.Bash);
    // Rest the bow or stock below the seal in the equipment view.
    const double Low=64.*P.Down+17.*P.Duck+6.*P.Hit+(F.Menu?10.:0.);
    const double Bounce=FMath::Sin(2.4*F.Clock+F.Side)*.6*(1.-T);
    const double Phase=F.Action.Kind=="cast"?-1.:P.Delivery;
    if(P.Cross)
    {
        const double Kick=Beat(Phase,1.,1.18,1.22,1.67);
        const double Pad=Phase>=0.?T:0.;
        const double Haul=F.Action.Kind=="reload"?Beat(Phase,.23,.64,.67,.97):0.;
        Weapon=Z(-14.*(1.-T)-12.*Lift)*X(-17.*(1.-T)+9.*Lift+8.*Guard+Bounce)*Y(-17.*Lift);
        if(Kick>0.)Weapon=Weapon*X(3.6*Kick)*Y(2.4*Kick);
        Right={FVector(-21.+4.*T,42.+5.*Guard-4.*Lift,115.+20.4*T-Low-7.*Lift+Bounce)*K.Scale,
               Weapon*X(-78.)*Z(-21.),33.,1.};
        // Keep a bend in the support elbow while winding or freeing
        // the palm. An overextended stock snaps the shoulder back on return.
        if(Vault)Right.At+=FVector(4.,-7.8,5.3)*(K.Scale*(1.-T)*(1.-Lift));
        if(Phase>=0.)Right.At+=FVector(3.*Pad-2.*Haul,-6.*Pad-2.4*Kick-5.*Lift,
            (F.Action.Kind=="light"?-11.:2.1)*Pad+1.4*Kick+3.*Haul)*K.Scale;
        Left={Right.At+Weapon.RotateVector(FVector(0.,13.6,0.)),
              Weapon*X(-89.)*Z(121.),8.,1.};
        if(Lift>0.)
        {
            const auto At=Right.At+Weapon.RotateVector(YardForge::Nock(F.Weapon(),P.Arrow)+FVector(3.6,0.,.7));
            Left.Towards({At,Weapon*Y(-80.)*Z(31.),-12.,.88},Lift);
            // Bring the free wrist around the stock and under the cocked cord.
            const double Arc=FMath::Square(FMath::Sin(UE_DOUBLE_PI*Lift));
            const auto Reach=P.Arrow>.6?FVector(12.,Phase>=0.?-5.:-14.,-1.):FVector(14.,0.,2.3);
            Left.At+=Weapon.RotateVector(Reach)*Arc;
            Left.Close-=.36*Arc;
        }
        return;
    }
    const double Draw=P.Arrow+P.Loose*T;
    // Left fist pushes the bow forward as the right elbow is drawn back.
    // The right thumb follows the actual centre of the moving bowstring.
    Weapon=F.Menu?Z(-24.)*X(-5.+Bounce)*Y(37.):
        Z(13.*(1.-T)-11.*Lift)*X(6.7*(1.-T)+6.7*Lift+Bounce)*Y(14.-10.*T+5.5*Lift+14.*Guard);
    const double Rise=Beat(Phase,.04,.47,.56,.98);
    const double Settle=Beat(Phase,1.09,1.43,1.51,1.98);
    if(Phase>=0.)Weapon=Weapon*X(4.*Rise-6.5*Settle)*Y(8.*Rise-9.*Settle);
    Left={FVector(F.Menu?14.:-4.6-13.9*T,53.3+18.4*T,117.4+30.9*T-14.*Lift+Bounce-Low-(F.Menu?10.:0.))*K.Scale,
          Weapon*Z(-18.),-37.-18.*T,1.};
    if(Phase>=0.)Left.At+=FVector(-.73*T-1.1*Rise,-1.2*T+2.6*Rise,5.4*Rise-1.5*T-4.*Settle)*K.Scale;
    const auto Nock=Left.At+Weapon.RotateVector(YardForge::Nock(F.Weapon(),Draw));
    Right={Nock+Weapon.RotateVector(FVector(-1.33,.23,-.73)),Weapon*Y(8.)*Z(21.),
           2.-5.*T,.94};
    if(Phase>=0.)
    {
        // Continue along the cheek as the fingers open. Vault bows have
        // no reload action. Circle back to the serving before the next draw.
        const double Slip=Beat(Phase,1.,1.2,1.26,1.82);
        Right.At+=FVector(-2.9*Slip-6.2*Settle,-4.7*Slip+7.6*Settle,1.6*Slip-2.8*Settle)*K.Scale;
        Right.Turn=Right.Turn*Y(-12.*Slip)*Z(-6.*Settle);
        Right.Roll+=5.*Slip;
        Right.Close-=.74*Beat(Phase,1.,1.12,1.49,1.94);
        return;
    }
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
    if(P.Launcher)Archery(K,P,F,Right,Left,Object,Figure.VaultPlayer&&!F.Menu);
    else if(P.Linked)
    {
        Left={Right.At-Shaft.GetAxisZ()*(YardForge::TwoHandSpacing+P.Spread),Shaft*Z(S.RearRoll),S.RearSwivel,1.};
        Object=Right.Turn;
    }
    else if(Covered)
    {
        // Pull the shield outside the cut, then meet the attack ahead of
        // the chest. Bashing adds reach without snapping the elbow straight.
        const double Span=F.Shield()=="buckler"?1.:5.;
        const double Open=F.Menu?0.:(1.-Stop)*(1.-Counter);
        const double Side=18.+7.*Open+Span+(13.1+Span)*Counter-15.8*Stop+8.*P.Hit;
        const double Rock=Beat(Figure.GuardImpact,.0,.069,.088,.231);
        // A tucked shield has less room to recoil before its upper rim
        // reaches the helmet. Let the knees take the rest of the load.
        const double Give=Rock*(1.-.033*Tuck(Figure.Gap));
        const double Reach=39.7-7.*Open+10.1*Stop+11.4*P.Bash-13.9*Counter-8.*P.Hit-
            P.Guard*(Tuck(Figure.Gap)+7.4*Give);
        const double Height=111.2-18.*Open+12.*Stop-10.6*Counter-3.*P.Hit-Low;
        Left={FVector(Side,Reach,Height)*K.Scale,
            Z(-24.-23.*Open+17.*Stop-31.*Counter+5.*Rock)*X(6.4-10.8*P.Bash+9.*Give)*Y(-8.+14.*Stop),-21.-12.*Stop,1.};
        // The same palm anchors the shield in both views. Ease the elbow
        // outward while fitting clothing so the front of the coat is legible.
        if(F.Menu&&Figure.DisplayArm>0.f)
        {
            Left.Towards({FVector(39.+Span,25.,94.)*K.Scale,
                Z(-68.)*X(4.)*Y(-7.),-19.,1.},Figure.DisplayArm);
        }
        if(!F.Menu&&Figure.GuardImpact>0.&&P.Guard>0.&&
           (F.Action.Kind=="block"||F.Action.Kind=="idle"||F.Action.Kind=="move"))
        {
            const double Turn=Beat(Figure.GuardImpact,.021,.097,.113,.231)*P.Guard;
            Left.At+=FVector(2.54,0.,-2.04)*(Turn*K.Scale);
            Left.Turn=Z(-4.85*Turn)*Left.Turn*Y(3.61*Turn);
            Left.Roll+=5.1*Turn;
        }
        if(FMath::Abs(P.Brace)>.001)
        {
            Left.At+=FVector(-.32*P.Brace,P.Brace,.27*P.Brace)*K.Scale;
            Left.Turn=Z(.68*P.Brace)*Left.Turn;
        }
        if(P.Coil>0.)
        {
            Left.Towards({FVector(26.,33.,111.)*K.Scale,
                Z(-23.)*X(13.)*Y(-14.),-29.,1.},P.Coil);
            // At clinch distance roll the long point outside the lead
            // knee, catching a lowered hand instead of the chest.
            const bool Small=F.Shield()=="buckler";
            const double SideGrip=(2.2+Span+(K.Larger?15.6:12.)*P.Outside)*K.Scale;
            const double Depth=P.Check-(Small?2.5:4.12)*P.Outside;
            const double Angle=-7.-(Small?10.5:K.Larger?4.1:1.4)*P.Outside;
            Left.Towards({FVector(SideGrip,Depth,123.2*K.Scale),
                Z(Angle)*X(3.)*Y(F.Shield()=="kite"?-34.:6.),-33.,1.},P.Bash);
        }
    }
    const FGrip ShieldHold=Left;
    if(P.Charge>0.)
    {
        const double T=P.Send;
        const bool Mend=F.Action.Spell=="mend",Storm=F.Action.Spell=="storm";
        const FVector Target=Mend?FVector(4.,30.,132.):Storm?FVector(6.,33.,172.):FVector(4.,66.,130.);
        auto Palm=FGrip{FMath::Lerp(FVector(22.,35.,109.),Target,T)*K.Scale,
            X(-14.-32.*T)*Y(-24.+16.*T)*Z(-41.),-17.-9.*T,.18};
        if(P.Delivery>=0.)
        {
            const bool Ward=F.Action.Spell=="ward",Spark=F.Action.Spell=="spark";
            const double Side=P.Bow?-1.:1.,Reach=Beat(P.Delivery,.18,.64,.68,1.);
            const double Carry=Beat(P.Delivery,1.,1.31,1.4,1.92);
            const bool Frost=F.Action.Spell=="frost";
            const FVector End=Mend?FVector(4.,33.,132.):Storm?FVector(13.,35.,177.):
                Ward?FVector(12.,48.,148.):Spark?FVector(5.,61.,125.):
                Frost?FVector(9.,63.,128.):FVector(6.,65.,135.);
            Palm.At=(FMath::Lerp(FVector(20.,32.,113.),End,T)+
                FVector(9.*Reach+(Frost?-6.:5.)*Carry,4.*Reach+(Storm?16.:3.)*Carry,
                        (Frost?13.:6.)*Reach+(Storm?-8.:Mend||Frost?-4.:3.)*Carry))*K.Scale;
            Palm.At.X*=Side;
            Palm.Turn=X(-12.-(Ward?49.:Mend?12.:31.)*T+11.*Carry)*
                Y(Side*(-29.+26.*T+19.*Carry))*Z(Side*(-42.+19.*Reach-8.*T));
            Palm.Roll=Side*(-15.-7.*T+9.*Carry);
            Palm.Close=.53-(Mend?.24:.46)*Ramp(P.Delivery,.48,1.);
        }
        if(P.Bow)
        {
            if(P.Delivery>=0.)Right.Towards(Palm,P.Charge);
            else Right.Towards({FVector(-Palm.At.X,Palm.At.Y,Palm.At.Z),X(-32.)*Z(23.),21.,.19},P.Charge);
            Object=Blend(Object,Z(-21.)*X(11.)*Y(-19.),P.Charge);
            Left.Towards({FVector(P.Delivery>=0.?24.:32.,46.,112.)*K.Scale,Object*Z(-18.),-26.,1.},P.Charge);
        }
        else
        {
            Left.Towards(Palm,P.Charge);
            if(P.Cross&&P.Delivery>=0.)
            {
                Object=Blend(Object,Z(14.)*X(-25.),P.Charge);
                Right.At+=FVector(-7.,-3.,-3.)*(K.Scale*P.Charge);
                Right.Turn=Object*X(-78.)*Z(-21.);
            }
            if(!P.Cross)Right.Towards({FVector(-31.,36.,124.)*K.Scale,
                Z(9.)*X(-18.-21.*T)*Z(-17.),17.,1.},P.Charge);
        }
    }
    if(P.Drink>0.)
    {
        // Keep the tip on the lower lip through the nod. The archer has
        // the bow in his left hand. All other characters use the left to sip.
        const double G=P.Bow?-1.:1.;
        const auto Mouth=K.Current(K.Id("head")).TransformPosition(K.Larger?
            FVector(.44*G,11.66,-3.44):FVector(.53*G,11.36,-3.26));
        const auto Tilt=Z(29.*P.Sip-13.*G)*X(75.+27.*P.Tip)*Z(24.*G);
        const auto Palm=Mouth-Tilt.RotateVector(FVector(0.,0.,7.6));
        FGrip Raise{FVector(24.*G,28.,102.)*K.Scale,Z(6.*G)*X(6.),-23.*G,1.};
        Raise.Towards({Palm,Tilt,-44.*G,1.},P.Sip);
        const double Arc=FMath::Square(FMath::Sin(UE_DOUBLE_PI*P.Sip));
        Raise.At+=FVector(5.3*G,12.,1.5)*Arc;
        // Keep the neck of the flask away from the beard until the lip seats.
        const double Clear=Beat(F.Action.Progress,.352,.46,.477,.495);
        Raise.At+=Tilt.RotateVector(FVector(0.,0.,-.49*Clear));
        if(P.Bow)
        {
            Right.Towards(Raise,P.Drink);
            Object=Blend(Object,Z(-21.)*X(11.)*Y(-19.),P.Drink);
            Left.Towards({FVector(32.,46.,112.)*K.Scale,Object*Z(-18.),-26.,1.},P.Drink);
        }
        else
        {
            Left.Towards(Raise,P.Drink);
            const auto Away=P.Cross?Z(21.)*X(-24.):Z(16.)*X(-34.)*Z(-19.);
            Right.Towards({FVector(-34.,37.,117.)*K.Scale,P.Cross?Away*X(-78.)*Z(-21.):Away,
                           22.,1.},P.Drink);
            if(P.Cross)Object=Blend(Object,Away,P.Drink);
        }
    }
    if(P.Bow&&(P.Charge>0.||P.Drink>0.))
    {
        const double Shift=FMath::Max(P.Charge,P.Drink);
        Left.At.Y+=8.9*FMath::Square(FMath::Sin(UE_DOUBLE_PI*Shift));
    }
    // Solve the palm farther up the same haft and put the butt back
    // behind the hand once its actual reach is known.
    Right.At+=Shaft.GetAxisZ()*P.ShortGrip;
    if((P.Linked||P.Launcher)&&P.Charge<.001&&P.Drink<.001&&(P.Cross||P.Reload<.001))
        Adjust(K,Right,Left);
    else
    {
        Right.At+=K.Limit(Right,false);
        Left.At+=K.Limit(Left,true);
    }
    // Only an active vault cut rolls the palms around the handle. Work
    // in each grip frame after both reach constraints. Positive Y points
    // through the knuckles and Z lies along the rigid shaft.
    double LeadRoll=0.;
    if(K.Working>0.)
    {
        auto Settle=[&](FGrip& Grip,bool Rear)
        {
            const FVector Arm=Grip.At-K.Current(K.Id(Rear?TEXT("upperarm_l"):TEXT("upperarm_r"))).GetLocation();
            const FVector V=Grip.Turn.Inverse().RotateVector(Arm.GetSafeNormal());
            const double Reach=Arm.Size();
            const double Across=Ramp(.65-V.Y,0.,1.);
            double Turn=0.;
            if(Rear)
            {
                // Continue over the top on a close return. The positive
                // denominator keeps the roll continuous beyond half a turn.
                const double Arc=FMath::Atan2(-V.Y,.13+.5*(FMath::Sqrt(.025+V.X*V.X)-V.X))/Rad;
                const double Inside=Ramp(-V.Y,-.51,.44);
                const double Hook=111.*(1.-Ramp(Reach,14.,31.))+35.*Ramp(V.X,0.,.64);
                Turn=(103.+Arc+Inside*Hook)*(1.-.40*Ramp(Reach,44.,58.));
                // Keep some purchase on the pommel through the catch.
                Turn=FMath::Lerp(Turn,102.,(F.Action.Kind=="light"?.9:.4)*K.Braced);
            }
            else if(!P.Linked)
            {
                // Start the return before the hilt crosses the chest. Keep
                // some roll at short reach when the hand faces back at us.
                const double Cross=Beat(Reach,22.,32.,37.,46.);
                const double Close=.60*Ramp(-V.Y,.50,.96);
                Turn=((125.-11.*Cross)*Ramp(-V.Y,-.12-.43*Cross,.97)-58.*Ramp(V.X,-.18,.78))*
                    FMath::Lerp(Close,1.,Ramp(Reach,16.,34.));
            }
            Grip.Forearm=Rear?34.:P.Linked?-28.-34.*Across:-23.;
            if(P.Linked)Grip.Roll+=K.Working*(Rear?40.:-38.*Ramp(Reach,24.,43.))*Across;
            Grip.Turn=Grip.Turn*Z(Turn*K.Working);
            return Turn*K.Working;
        };
        LeadRoll=Settle(Right,false);
        if(P.Linked)
        {
            Settle(Left,true);
            Adjust(K,Right,Left);
        }
        else Right.At+=K.Limit(Right,false);
    }
    const FTransform Lead=K.Arm(Right,false,P.Bow&&P.Drink<.005,P.Aim),Rear=K.Arm(Left,true,false);
    const auto& World=K.Mesh.GetComponentTransform();
    Figure.Left=Rear*World;
    Figure.Right=Lead*World;
    Figure.Shield=Figure.Left;
    if(Covered&&P.Drink+P.Charge>0.)
    {
        // Free the grip but keep the shield suspended by its arm strap.
        const auto Elbow=K.Current(K.Id("lowerarm_l")).GetLocation();
        const auto Wrist=K.Current(K.Id("hand_l")).GetLocation();
        const auto Rest=FMath::Lerp(Elbow,Wrist,.28)+FVector(13.2,1.6,-4.);
        const double Carry=FMath::Max(P.Drink,P.Charge);
        // Let the cuff pass the wrapped grip while the hand slips free.
        // Settle back on the same grip and strap at both endpoints.
        const auto Turn=Blend(ShieldHold.Turn,Z(-78.)*X(-4.)*Y(11.),Carry);
        const auto Lift=Turn.GetAxisY()*(5.2*Carry*(1.-Carry));
        Figure.Shield=FTransform(Turn,FMath::Lerp(ShieldHold.At,Rest,Carry)+Lift)*World;
    }
    if(P.Launcher)Figure.Weapon=FTransform(Object,(P.Bow?Rear:Lead).GetTranslation())*World;
    else
    {
        // Roll the cutting edge into its path. This rotation is about the
        // handle only, so it never separates the hand from the shaft.
        // A successful parry changes the action to stagger on this frame.
        // Keep the sampled attack edge on the quillon through the recoil.
        const bool Heavy=Figure.Turned?Figure.BindKind=="heavy":F.Action.Kind=="heavy";
        // Idle and a one-hand heavy differ by 22 degrees around the
        // handle. Turn the edge with the fingers through load and release.
        const double Cut=Figure.Turned?1.-Ramp(Figure.BladeImpact,.13,.49):P.Blow;
        const double Angle=F.Menu&&!P.Linked?-79.:P.Linked?18.:36.-(Heavy?22.*Cut:0.);
        // Cancel only the palm roll to keep the authored cutting edge.
        const auto Rotation=Lead.GetRotation()*Z(-Angle-LeadRoll);
        Figure.Weapon=FTransform(Rotation,Lead.GetLocation()-Rotation.GetAxisZ()*P.ShortGrip)*World;
    }
}
#include "DelveTumble.inl"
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
    K.ContinueStep(Figure,Fighter,Dt);
    // Every frame starts from the reference offsets. No accumulated changes
    // or baked station motion can migrate to the next take.
    for(int32 I=0;I<Rig.Joints;++I)K.Local(I)=K.Rest(I);
    if(Rig.Held!=INDEX_NONE)K.Local(Rig.Held).SetScale3D(FVector(.0001));
    const auto P=Plan(Figure,Fighter,Dt);
    BodyAction(K,P,Figure,Fighter);
    if(Figure.VaultPlayer&&!Fighter.Menu&&!P.Launcher)K.Working=Ramp(P.Blow,0.,.57);
    if(Figure.Withdrawal.WatchGuard||
       (P.Linked&&Fighter.Weapon()!="spear"&&Fighter.Action.Kind=="heavy"&&Figure.OpposingCreature=="sentinel"))
        K.Braced=K.Working;
    Actions(K,P,Figure,Fighter);
    if(Figure.VaultPlayer&&!Fighter.Menu&&Fighter.Action.Kind=="dodge")Tumble(K,P,Figure,Fighter);
}

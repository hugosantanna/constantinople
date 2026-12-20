#include "CryptDead.h"
#include "Math/RotationMatrix.h"

// The attendant starts folded over his knees. The eyes lift first, then
// weight comes over the front shoe and the trailing hand clears the stones.
// All positions are relative to the feet in local centimetres.
namespace RegiaCryptMotion
{
using Vec=FVector;
using Rot=FQuat;
using Joint=FTransform;
using Part=ECryptPart;
constexpr double Degree=UE_DOUBLE_PI/180.;
static const Vec X(1.,0.,0.),Y(0.,1.,0.),Z(0.,0.,1.);

static double Ease(double T,double Start,double End)
{
    const double A=FMath::Clamp((T-Start)/(End-Start),0.,1.);
    return A*A*(3.-2.*A);
}

static Rot Tilt(double Lean,double Yaw=0.,double Roll=0.)
{
    return Rot(Z,Degree*Yaw)*Rot(Y,Degree*Lean)*Rot(X,Degree*Roll);
}

// Bend toward the pole in the plane through the two known endpoints.
// The caller limits reach and lowers the hips before solving the knees.
static Vec Bend(Vec Start,Vec End,Vec Pole,double A,double B)
{
    const Vec Ray=End-Start;
    const double D=FMath::Max(1.,Ray.Size());
    const Vec Axis=Ray/D;
    const double Along=(D*D+A*A-B*B)/(2.*D);
    const double Height=FMath::Sqrt(FMath::Max(0.,A*A-Along*Along));
    return Start+Axis*Along+Vec::VectorPlaneProject(Pole,Axis).GetSafeNormal(1.e-9,Y)*Height;
}

static Joint Bone(Vec Start,Vec End,Vec Across)
{
    const Vec D=End-Start;
    return Joint(FRotationMatrix::MakeFromZX(D,Vec::CrossProduct(D,Across)).ToQuat(),Start);
}

static void Pose(FYardCreature& C,const FCritterPose& P,int32 Variant)
{
    const auto Piece=[&](FName Name,Part Id,const Joint& At)
    {
        C.Part(Name,At,[Id,Variant](YardForge::FBench& B){FCryptDead::Build(B,Id,Variant);});
    };
    const double Wake=P.Action=="sleep"?0.:P.Action=="rise"?P.Progress:1.;
    const double Down=P.Down>0.?P.Down:P.Action=="down"?P.Progress:0.;
    const double Awake=Ease(Wake,.03,.31);
    const double Stand=Ease(Wake,.23,.83);
    const double Brace=Ease(Wake,.12,.36)*(1.-Ease(Wake,.44,.89));
    const double Buckle=Ease(Down,.04,.69);
    const double Fall=Ease(Down,.33,.92);
    const double Alive=Awake*(1.-Ease(Down,.02,.46));
    const double Clock=P.Time+Variant*2.49;
    const double Drift=FMath::Sin(Clock*1.73)*Alive;
    const double Twitch=FMath::Sin(Clock*2.33+.74)*Alive;
    const double List=Variant==1?-1.:1.;
    const double Limp=Variant==2?1.:FMath::Clamp(1.-P.HP,0.,1.);
    const double Move=Ease(P.Move,0.,.42)*Stand*Alive;
    const double Step=FMath::Sin(P.Stride)*Move;
    const double Load=FMath::Cos(P.Stride)*Move;
    const double Scuff=Move*FMath::Cos(2.*P.Stride);
    const double Hit=Alive*FMath::Max(P.Hit,P.Action=="stagger"?FMath::Sin(UE_DOUBLE_PI*P.Progress):0.);
    const double Dodge=P.Action=="dodge"?Alive*FMath::Sin(UE_DOUBLE_PI*P.Progress):0.;
    const double Slip=P.Strafe<0.?-Dodge:Dodge;
    const bool Bash=P.Action=="bash",Heavy=P.Action=="heavy"||P.Action=="cast";
    const double Attack=Bash||Heavy||P.Action=="light"?Alive:0.;
    const double Side=Bash?-List:List;
    const double Wind=Attack*Ease(P.Before,.02,.52)*(1.-Ease(P.Before,.51,.99));
    const double Reach=Attack*Ease(P.Before,.51,1.)*(1.-Ease(P.After,.05,.67));
    const double Follow=Attack*Ease(P.After,.04,.36)*(1.-Ease(P.After,.4,1.));
    const double Guard=P.Guard*Alive*(1.-FMath::Max(Wind,Reach));
    const double Far=Ease(P.Gap,83.,121.);

    // A longer stance and lower lift make one leg scuff while its mate
    // steps over it. The hips can sway without disturbing a planted shoe.
    // Phase follows actual distance, one 96 cm cycle in YardCreature.cpp.
    const Vec Travel=Vec(P.Forward,P.Strafe,0.).GetSafeNormal(1.e-8,X);
    const double StepOut=Attack*(1.-Move)*Ease(P.Before,.24,.93)*(1.-Ease(P.After,.29,.87));
    Vec Ankles[2];
    for(int32 I=0;I<2;++I)
    {
        const double S=I?1.:-1.;
        const bool Drag=S==List;
        const double Planted=Drag?.6:.55;
        const double Phase=FMath::Frac(1.+P.Stride/YardForge::Tau+Planted*.5+(I?0.:.5));
        const double Swing=FMath::Max(0.,(Phase-Planted)/(1.-Planted));
        const double Run=96.*Move*(Planted*.5-Phase+Ease(Swing,0.,1.));
        const double Lift=Move*FMath::Square(FMath::Sin(UE_DOUBLE_PI*Swing));
        const double Advance=I?0.:StepOut;
        const double Flex=Lift*(Drag?4.:8.)*FMath::Cos(UE_DOUBLE_PI*Swing);
        Vec At(-S*(11.5-10.5*Move)+Advance*(9.+9.*Far),
               S*(13.+Move*FMath::Abs(Travel.Y)*10.),
               8.+Lift*(Drag?3.6:8.7)+20.*Advance*(1.-Advance));
        At+=Travel*Run;
        // The heels kick out as the sacrum lands. One knee stays bent.
        At=FMath::Lerp(At,Vec(I?42.:54.,I?27.:-18.,8.),Ease(Down,.21,.82));
        const double ToeUp=(I?28.:49.)*Ease(Down,.42,.95);
        At.Z+=8.*(FMath::Cos(ToeUp*Degree)-1.)+7.2*FMath::Sin(ToeUp*Degree);
        Ankles[I]=At;
        Piece(I?"cryptShoeR":"cryptShoeL",I?Part::ShoeR:Part::ShoeL,
              Joint(Tilt(Flex-ToeUp,S*(11.+Fall*(I?36.:12.))),At));
    }

    Vec Centre(-4.+1.4*Drift-5.*Wind+(8.+7.*Far)*Reach+4.*Follow-5.*Hit-6.*Guard,
               1.6*Twitch+3.8*Load+Slip*6.+Side*(2.*Wind-3.*Reach),
               86.+1.1*Drift-3.*Limp-5.1*Move+2.2*Scuff-5.*Wind-6.*Reach-5.*Follow-
               3.3*Hit-8.*Dodge-4.*Guard);
    Centre=FMath::Lerp(Vec(-21.+11.*Brace,-2.-2.*Brace,39.+2.*Brace),Centre,Stand);
    Centre=FMath::Lerp(Centre,Vec(-27.,2.*List,16.7),Buckle);
    const double Yaw=Alive*(4.+1.9*Twitch)+6.*Step+Side*(7.*Wind-10.*Reach-6.*Follow);
    const Joint Waist(Tilt(0.,Yaw,1.5*Load),Centre);
    for(int32 I=0;I<2;++I)
    {
        const Vec Root=Waist.GetRotation().RotateVector(Vec(0.,I?9.:-9.,0.));
        const Vec D=Ankles[I]-Centre-Root;
        const double Height=FMath::Sqrt(FMath::Max(0.,84.7*84.7-D.X*D.X-D.Y*D.Y));
        Centre.Z=FMath::Min(Centre.Z,Ankles[I].Z+Height-Root.Z);
    }
    const Joint Pelvis(Waist.GetRotation(),Centre);
    const Joint Belt(Waist.GetRotation()*Tilt(-37.*Buckle),Centre);
    Piece("cryptBelt",Part::Belt,Belt);
    const double Hunch=17.+4.*Limp+1.9*Twitch+3.8*Move+2.2*Step-20.*Hit+
        (Heavy?-13.:-6.)*Wind+(11.+10.*Far)*Reach+13.*Follow+8.*Dodge+4.*Guard;
    const double Lean=FMath::Lerp(FMath::Lerp(61.-10.*Brace,Hunch,Stand)+8.*Buckle,-92.5,Fall);
    const double Twist=Alive*(List*6.+Drift*2.)-7.*Step+Side*((Heavy?12.:25.)*Wind-
        (Heavy?4.:24.)*Reach-30.*Follow+14.*Hit);
    const double Cant=Alive*List*(-4.-Limp*2.)+4.*Load+13.*Slip+List*9.*Hit+Side*(7.*Wind-5.*Follow);
    const Joint Body(Tilt(Lean,Twist,Cant),Centre);
    Piece("cryptBody",Part::Body,Body);
    C.Socket("chest",Body.TransformPosition({5.,0.,41.}));
    const Vec Skull=Body.TransformPosition({5.,0.,72.});
    const double Chin=7.+2.1*Drift+6.*Limp+1.8*Scuff-5.*Wind+4.*Reach+15.*Follow-31.*Hit;
    const Rot Gaze=Tilt(FMath::Lerp(FMath::Lerp(83.,Chin,Awake),-91.,Fall),
        FMath::Lerp(3.1*Twitch-7.*Side*Wind+9.*Side*Follow-18.*List*Hit,17.*List,Fall),
        FMath::Lerp(List*(6.+2.1*Drift-8.*Brace)+3.*Step+16.*Hit,12.*List,Fall));
    const Joint Face(Gaze,Skull);
    const double Open=FMath::Clamp(Alive*(3.+Limp*3.)+2.2*Twitch+7.*Brace+5.*Wind+12.*Reach+
        7.*Follow+9.*Hit+9.*Buckle,0.,18.);
    Piece("cryptFace",Part::Face,Face);
    Piece("cryptJaw",Part::Jaw,Joint(Gaze*Tilt(Open),Skull));
    C.Socket("head",Skull);
    C.Socket("eyes",Face.TransformPosition({8.5,0.,.75}));

    const double Pendulum=10.*Step+2.4*Drift-12.*Reach+16.*Follow+11.*Hit;
    Piece("cryptKeys",Part::Keys,Joint(Tilt(FMath::Lerp(-30.+Pendulum-40.*(1.-Stand),-91.,Buckle),
          Yaw,-8.+3.*Load),Belt.TransformPosition({10.,-13.,3.})));

    for(int32 I=0;I<2;++I)
    {
        const double S=I?1.:-1.;
        const Vec Hip=Pelvis.TransformPosition({0.,S*9.,0.});
        const Vec Foot=Ankles[I];
        const Vec Knee=Bend(Hip,Foot,Vec(1.,.24*S,Buckle),43.,42.);
        Piece(I?"cryptThighR":"cryptThighL",I?Part::ThighR:Part::ThighL,Bone(Hip,Knee,Y));
        Piece(I?"cryptShinR":"cryptShinL",I?Part::ShinR:Part::ShinL,Bone(Knee,Foot,Y));
        const double Drape=FMath::Atan2(Hip.X-Knee.X,Hip.Z-Knee.Z)/Degree;
        const double Fold=FMath::Lerp(.87*Drape+Step*S*2.,-93.,Buckle);
        Piece(I?"cryptSkirtR":"cryptSkirtL",I?Part::ShroudR:Part::ShroudL,
              Joint(Tilt(Fold,Yaw,2.5*S+1.3*Load),Centre,
              Vec(1.-.22*Buckle,1.,1.-.14*(1.-Stand)-.17*Buckle)));

        // One hand feels ahead while the other hangs. The leading arm
        // changes for the shove. A heavy grab brings both hands together.
        const bool Lead=S==List,Strike=S==Side||Heavy;
        const Vec Shoulder=Body.TransformPosition({0.,S*19.,54.});
        const double Drag=S*(11.*Step+3.*Load);
        Vec Wrist=Shoulder+Vec((Lead?33.:14.)+2.*Twitch+Drag+8.*Move,
              S*(8.+1.2*Drift),-(Lead?39.:54.)+2.*Drift+6.*Move+Drag*.42);
        double Pitch=(Lead?-36.:-64.)+3.*Twitch+Drag*.55+15.*Move;
        double Sweep=S*(Lead?-11.:9.),Turn=Lead?39.:58.;
        auto Guide=[&](double T,Vec Target,double Angle,double Heading,double Roll)
        {
            Wrist=FMath::Lerp(Wrist,Target,T);
            Pitch=FMath::Lerp(Pitch,Angle,T);
            Sweep=FMath::Lerp(Sweep,Heading,T);
            Turn=FMath::Lerp(Turn,Roll,T);
        };
        Guide(Guard,{42.,S*15.,130.+S*7.},26.,-S*43.,43.);
        Guide(Dodge,Shoulder+Vec(4.,S*23.,-47.),-70.,S*6.,50.);
        if(Strike)
        {
            const double Gap=FMath::Clamp(P.Gap>0.?P.Gap:110.,82.,124.);
            const double Height=Heavy?116.+S*6.:Bash?98.:122.;
            // Hold the windup until the accelerating stroke replaces it.
            // The hand continues across the target after the contact frame.
            const double Draw=Attack*Ease(P.Before,.02,.52)*(1.-Ease(P.After,.0,.32));
            Guide(Draw,Heavy?Vec(30.,S*46.,157.):Bash?Vec(36.,S*27.,98.):Vec(8.,S*58.,139.),
                 Heavy?25.:Bash?-14.:7.,S*(Heavy?-16.:10.),54.);
            Guide(Reach,{Gap-16.,S*(Heavy?15.:6.),Height},Heavy?-8.:-3.,-S*17.,Heavy?53.:14.);
            Guide(Follow,{69.,S*(Heavy?9.:-19.),Heavy?86.:94.},-30.,-S*46.,31.);
        }
        else
        {
            Guide(Wind,Shoulder+Vec(37.,S*9.,-25.),-28.,-S*16.,38.);
            Guide(Reach,Shoulder+Vec(-17.,S*24.,-46.),-69.,S*4.,65.);
        }
        Guide(Hit,Shoulder+Vec(9.,S*32.,-38.),-33.,S*25.,56.);
        const double Rest=1.-Ease(Wake,I?.19:.34,I?.76:.85);
        Guide(Rest,I?Vec(21.,32.,21.):Vec(34.,-28.,9.),I?-44.:-6.,S*13.,I?42.:4.);
        Guide(Buckle,{21.,S*46.,45.},-43.,S*12.,51.);
        Guide(Fall,{I?-33.:-41.,S*(I?51.:61.),6.8},0.,S*18.,27.);
        Wrist=Shoulder+(Wrist-Shoulder).GetClampedToMaxSize(59.5);
        const Vec Pole=FMath::Lerp(Vec(-.79,S*1.03,-.73),Vec(-.55,S,.13),Fall);
        const Vec Elbow=Bend(Shoulder,Wrist,Pole,32.,28.);
        const Vec Across=Vec::CrossProduct(Wrist-Shoulder,Pole).GetSafeNormal(1.e-9,Y);
        Piece(I?"cryptSleeveR":"cryptSleeveL",I?Part::SleeveR:Part::SleeveL,Bone(Shoulder,Elbow,Across));
        Piece(I?"cryptForearmR":"cryptForearmL",I?Part::ForearmR:Part::ForearmL,Bone(Elbow,Wrist,Across));
        Rot Curl=Tilt(90.-Pitch,Sweep)*Tilt(0.,180.-S*Turn);
        // A glancing blow can send the forearm sideways on recovery.
        // Follow the ulna there instead of letting the wrist fold back.
        const Vec Ulna=(Wrist-Elbow).GetSafeNormal();
        const Vec Fingers=Curl.GetAxisZ();
        const double Flexion=Vec::DotProduct(Fingers,Ulna);
        if(Flexion<.5)
        {
            const Vec Safe=FMath::Lerp(Fingers,Ulna,.48*Ease(.5-Flexion,0.,.73)).GetSafeNormal();
            Curl=Rot::FindBetweenNormals(Fingers,Safe)*Curl;
        }
        const Joint Hand(Curl,Wrist);
        Piece(I?"cryptHandR":"cryptHandL",I?Part::HandR:Part::HandL,Hand);
        const Vec Palm=Hand.TransformPosition({0.,0.,6.});
        C.Socket(I?"right":"left",Palm);
        if(S==Side)
        {
            C.Socket("hand",Palm);
            C.Socket("weapon",Wrist);
            C.Socket("tip",Hand.TransformPosition({-3.3,0.,17.}));
        }
        else C.Socket("shield",Palm);
    }
}
}

void FCryptDead::Pose(FYardCreature& C,const FCritterPose& P,int32 Variant)
{
    RegiaCryptMotion::Pose(C,P,Variant);
}

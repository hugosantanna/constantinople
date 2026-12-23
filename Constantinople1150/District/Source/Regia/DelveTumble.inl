// Included by YardPose.cpp inside YardMotion. The action owns the trajectory.
// A separate unrolled frame keeps the limb solves away from the inversion.
static double RollCurve(double T,const double (&Keys)[21])
{
    const double Mark=FMath::Clamp(T,0.,1.)*20.;
    const int32 I=FMath::Min(19,int32(Mark));
    const double U=Mark-I,A=Keys[I],B=Keys[I+1];
    const double M=I?.5*(B-Keys[I-1]):0.;
    const double N=I<19?.5*(Keys[I+2]-A):0.;
    return A+(B-A)*Ease(U)+U*(1.-U)*((1.-U)*M-U*N);
}

static void Tumble(FSolve& K,const FActing& P,FYardFigure& Figure,const FYardFighter& Fighter)
{
    const auto& World=K.Mesh.GetComponentTransform();
    const double T=FMath::Clamp(double(Fighter.Action.Progress),0.,1.);
    if(T<=0.||T>=1.)return;
    auto Elbow=[&](int32 Arm)
    {
        const auto From=K.Current(Arm).GetLocation();
        const auto D=(K.Current(Arm+2).GetLocation()-From).GetSafeNormal();
        return FVector::VectorPlaneProject(K.Current(Arm+1).GetLocation()-From,D).GetSafeNormal();
    };
    const int32 Strong=K.Id("upperarm_r"),FreeArm=K.Id("upperarm_l");
    const auto OldR=Elbow(Strong),OldL=Elbow(FreeArm);
    const auto Axis=World.InverseTransformVectorNoScale(Fighter.Action.Heading).GetSafeNormal2D();
    const auto Bearing=Z(FMath::Atan2(-Axis.X,Axis.Y)/Rad*Ramp(T,.055,.345));
    const double Set=Beat(T,0.,.205,.77,1.);
    const double Fold=Beat(T,.028,.285,.60,.96);
    const double Reach=Beat(T,.0,.238,.69,.99);
    const double Side=Beat(T,.135,.326,.39,.565);
    const double Back=Beat(T,.38,.554,.647,.805);
    // Five-percent control marks. Push from the trailing toe at 0.2,
    // take the right shoulder at 0.35, cross the back and catch the left heel.
    const double Turn=RollCurve(T,{0.,0.,1.,4.,12.,31.,67.,108.,147.,181.,207.,229.,249.,274.,297.,318.,335.,349.,356.,359.,360.});
    const double Height=RollCurve(T,{87.,82.,68.,54.,48.,55.,51.,51.8,55.,42.,30.6,25.4,20.,19.,25.,32.,43.,61.,76.,85.,87.});
    const double Forward=RollCurve(T,{0.,-3.,-8.,-11.,-11.,-14.,-19.,-20.,-22.,-14.,-6.,2.,6.,5.,-3.,-12.,-8.,-1.,4.,2.,0.});
    const double Flex=RollCurve(T,{0.,5.,18.,33.,42.,48.,55.,61.,66.,68.,67.,64.,59.,56.,54.,53.,51.,41.,22.,6.,0.});
    const auto Spin=Bearing*X(-Turn);
    const int32 Pelvis=K.Id("pelvis");
    const auto Hip=K.Local(Pelvis).GetTranslation();
    const double LeftToGo=FDelveStride::EvadeLeft(Fighter.Action.Progress);
    const double Lost=FDelveStride::EvadeLeft(0.f)-LeftToGo-Figure.Footwork.Travel;
    const double Gather=Ramp(Lost,0.,49.);
    const double Pull=16.*Gather*Beat(T,.51,.647,.72,.888);
    const auto HipOffset=Bearing.RotateVector(FVector(5.*Side-4.*Back,Forward-Pull,Height)*K.Scale);
    const auto Centre=FMath::Lerp(Hip,HipOffset,Beat(T,0.,.087,.926,1.));
    // Push out of the accepted walking stride or stagger. Sample the
    // actual boot solves before changing the hip frame for the tumble.
    const double FromStep=(P.Footing.Cycle>0.||Figure.Walk>0.f||Figure.Footwork.Recoil>=0.f)?
        1.-Ramp(T,0.,.153):0.;
    FTransform PriorBoot[2];
    FQuat PriorToe[2];
    if(FromStep>0.)for(int32 I=0;I<2;++I)
    {
        const int32 Ankle=K.Id(I?"foot_r":"foot_l");
        PriorBoot[I]=K.Current(Ankle);
        PriorToe[I]=K.Local(Ankle+1).GetRotation();
    }
    auto Aim=[&](int32 Bone,FQuat Q,double W)
    {
        auto& Joint=K.Local(Bone);
        Joint.SetRotation(Blend(Joint.GetRotation(),Q,W));
    };
    Aim(Pelvis,FQuat::Identity,Set);
    const auto Torso=X(-Flex)*Y(37.*Side-14.*Back)*Z(-37.*Side+13.*Back);
    FQuat Previous=FQuat::Identity;
    for(int32 I=1;I<=3;++I)
    {
        const auto Target=Blend(FQuat::Identity,Torso,I==1?.28:I==2?.62:1.);
        Aim(Pelvis+I,Previous.Inverse()*Target,Beat(T,0.,.12,.86,1.));
        Previous=Target;
    }
    Aim(K.Id("neck_01"),Y(17.*Side)*X(-41.*Fold-9.*Side),Set);
    Aim(K.Id("head"),Z(24.*Side)*Y(13.*Side)*X(-40.*Fold-5.*Side),Set);
    for(int32 I=0;I<2;++I)
    {
        const double S=I?-1.:1.;
        const int32 Thigh=K.Id(I?"thigh_r":"thigh_l");
        const double Up=RollCurve(T,{0.,16.,39.,59.,66.,72.,84.,99.,108.,115.,117.,118.,114.,106.,93.,80.,67.,51.,34.,17.,0.});
        const double Bend=RollCurve(T,{0.,28.,69.,98.,109.,114.,125.,132.,135.,137.,136.,133.,127.,125.,122.,121.,106.,89.,65.,35.,0.});
        const double Step=RollCurve(T,{0.,16.,23.,24.,25.,24.,20.,15.,11.,6.,1.,-7.,-15.,-21.,-22.,-23.,-20.,-15.,-7.,-1.,0.});
        const double Toe=RollCurve(T,{0.,12.,25.,27.,16.,-7.,-27.,-33.,-34.,-35.,-30.,-21.,-7.,3.,16.,28.,30.,28.,23.,12.,0.});
        const double Flexion=Beat(T,0.,.122,.87,1.);
        Aim(Thigh,Z(-S*(18.-8.*Fold))*Y(-7.*S)*X(Up+Step*S),Flexion);
        Aim(Thigh+1,X(-Bend-.29*S*Step),Flexion);
        Aim(Thigh+2,X(Toe-.54*S*Step+39.*Beat(T,.172,.24,.255,.394)),Flexion);
        Aim(Thigh+3,X(8.*Beat(T,.16,.24,.26,.38)),Flexion);
        Aim(K.Id(I?"clavicle_r":"clavicle_l"),Z(S*12.)*Y(-4.*S+(I?45.*Side:0.)),Set);
    }

    const auto RestWeapon=Figure.Weapon*World.Inverse();
    const auto StartRight=Figure.Right*World.Inverse();
    const auto StartLeft=Figure.Left*World.Inverse();
    const bool Covered=!P.Linked&&!P.Launcher&&!Fighter.Shield().IsNone();
    const auto Across=P.Cross?X(63.)*Z(-86.):P.Bow?Y(90.)*Z(9.):Y(-90.)*Z(-14.);
    const auto Shaft=Blend(RestWeapon.GetRotation(),Across,Reach);
    auto Grip=[&](bool Left,FVector Offset,FQuat End)
    {
        const auto& Start=Left?StartLeft:StartRight;
        return FGrip{FMath::Lerp(Start.GetLocation(),Hip+Offset*K.Scale,Reach),
                     Blend(Start.GetRotation(),End,Reach),0.,1.};
    };
    // Let the long axis of a blade or bow travel across the roll. The
    // offhand kite turns its long end outwards before the hip arrives.
    const auto Handle=P.Linked?FVector(-13.,28.,-2.):P.Cross?FVector(-14.,13.,2.):FVector(-32.,23.,3.);
    const auto Board=Z(-74.)*X(-28.)*Y(-83.+134.*Beat(T,.33,.588,.806,.97));
    FGrip Right=Grip(false,Handle,X(-46.)*Z(-4.));
    FGrip Left=Grip(true,P.Bow?FVector(3.,41.,1.):FVector(44.,18.-9.*Side+13.*Back,2.-6.*Side),
                    Covered?Board:Y(38.)*Z(-34.));
    if(!P.Bow)Right.Turn=Shaft*(RestWeapon.GetRotation().Inverse()*StartRight.GetRotation());
    if(P.Linked||P.Launcher)
    {
        const auto Relative=StartLeft*RestWeapon.Inverse();
        if(!P.Bow)Left.At=Right.At+Shaft.RotateVector(Relative.GetLocation());
        Left.Turn=Shaft*Relative.GetRotation();
    }
    const double Roll=P.Cross?-55.:(P.Bow||P.Linked)?50.:27.;
    Right.Turn=Right.Turn*Z(Roll*(P.Bow?Ramp(Reach,0.,.82):Reach));
    if(P.Cross||P.Linked||P.Bow)
    {
        Left.Turn=Left.Turn*Z((P.Cross?-160.:P.Bow?-30.:-45.)*(P.Bow?Ramp(Reach,.29,1.):Reach));
        if(!P.Bow)Adjust(K,Right,Left);
    }
    const auto ShieldTurn=Left.Turn;
    if(Covered)Left.Turn=Left.Turn*Z(42.*Reach);
    auto DrawIn=[&](int32 Arm,bool Other,const FVector& Prior,const FGrip& Target)
    {
        const auto Hand=K.Contact(Other).Inverse()*FTransform(Target.Turn,Target.At);
        const auto Steady=P.Cross||(P.Bow&&Other)||(P.Linked&&!Other)?FVector(Other?.41:-.41,-.62,.45):
            P.Bow?FVector(-.32,-.99,-.38):P.Linked?FVector(.38,-.75,-.18):FVector(Other?.24:-.38,-1.,.09);
        const auto Pole=FMath::Lerp(Prior,Steady,Reach);
        K.Chain(Arm,Arm+1,Arm+2,Hand.GetLocation(),Pole,Hand.GetRotation());
    };
    DrawIn(Strong,false,OldR,Right);
    DrawIn(FreeArm,true,OldL,Left);
    if(P.Bow)
    {
        // The free drawing hand follows the forearm as it comes off
        // the string. Its fingers keep their existing light curl.
        const auto Hand=K.Current(Strong+2),Forearm=K.Current(Strong+1);
        const auto Palm=K.Rest(Strong+2).GetTranslation().GetSafeNormal();
        const auto Relax=FQuat::FindBetweenNormals(Hand.TransformVectorNoScale(Palm),
            Forearm.TransformVectorNoScale(Palm));
        Aim(Strong+2,Forearm.GetRotation().Inverse()*Relax*Hand.GetRotation(),
            .67*Beat(T,0.,.16,.84,1.));
    }
    K.Local(Pelvis).SetRotation((Spin*K.Local(Pelvis).GetRotation()).GetNormalized());
    K.Local(Pelvis).SetTranslation(Centre);
    // Use the accepted displacement at the push. The returning foot tracks
    // the remaining travel instead of racing the capsule on landing.
    for(int32 I=0;I<2;++I)
    {
        const double S=I?-1.:1.;
        const int32 J=K.Id(I?"thigh_r":"thigh_l");
        const double Plant=1.-Ramp(T,I?.194:.206,I?.304:.314)+Ramp(T,I?.727:.603,I?.845:.722);
        if(Plant<=.0001)continue;
        const double Pitch=-(I?42.*Ramp(T,.065,.209):29.*Ramp(T,.159,.256))*(1.-Ramp(T,.27,.36))
            +(I?-22.:10.)*Beat(T,.658,.726,.757,.86);
        const double Yaw=-S*8.;
        // Fold the knee after toe-off even when a wall stops the push.
        // On landing, gather the returning heel as the path shortens.
        const double Advance=T<.5?-Figure.Footwork.Travel-Lost*Ramp(T,.198,.266):
            FMath::Min(49.,LeftToGo)*(1.-Gather);
        const auto FootQ=Z(Yaw)*X(Pitch);
        const auto Ball=K.Rest(J+3).GetTranslation();
        const auto Pivot=Pitch<0.?Ball:FVector(0.,-6.,-7.);
        auto Point=FVector(16.48*S,15.8*S,8.22)*K.Scale+FVector(0.,Advance,0.);
        Point+=Z(Yaw).RotateVector(Pivot)-FootQ.RotateVector(Pivot);
        // A reversing boot needs room to turn underneath the hip.
        Point.Z+=.031*FMath::Abs(Pitch)+Beat(T,.198,.247,.275,.311)*(9.2+7.*FMath::Abs(Axis.X));
        Point.Z+=I?2.2*Beat(T,.732,.784,.809,.841):7.2*Beat(T,.60,.656,.675,.727);
        FQuat Old[4];
        for(int32 H=0;H<4;++H)Old[H]=K.Local(J+H).GetRotation();
        auto Goal=Bearing.RotateVector(Point);
        auto Sole=Bearing*FootQ;
        if(FromStep>0.)
        {
            Goal=FMath::Lerp(Goal,PriorBoot[I].GetLocation(),FromStep);
            Sole=Blend(Sole,PriorBoot[I].GetRotation(),FromStep);
        }
        K.Chain(J,J+1,J+2,Goal,Bearing.RotateVector(FVector(.23*S,1.,0.)),Sole,Yaw,true);
        K.Local(J+3).SetRotation(X(FMath::Max(0.,-Pitch)));
        if(FromStep>0.)Aim(J+3,PriorToe[I],FromStep);
        const double Lock=Plant*Beat(T,0.,.009,.990,1.);
        for(int32 H=0;H<4;++H)Aim(J+H,Old[H],1.-Lock);
    }
    // Keep the tunic over the knees while the mantle draws up on the back.
    const int32 FirstFold=K.Id("fold_0");
    for(int32 I=0;FirstFold!=INDEX_NONE&&I<8;++I)
    {
        const double A=I*UE_DOUBLE_PI*.25,Sideways=FMath::Sin(A),Front=FMath::Cos(A);
        const int32 J=FirstFold+I;
        const auto Thigh=K.Local(K.Id(Sideways>0.?"thigh_l":"thigh_r")).GetRotation();
        const auto Knee=Thigh.RotateVector(FVector::DownVector);
        const double Raise=FMath::Atan2(Knee.Y,-Knee.Z)/Rad;
        const double Hem=FMath::Lerp(Raise*.25,Raise*.94,FMath::Clamp(.6+Front*.63,0.,1.));
        Aim(J,X(Hem)*Y(-27.*Sideways),Set);
        auto& Panel=K.Local(J);
        Panel.SetScale3D(FVector(1.,1.,1.-.27*Set));
        const auto Shift=FVector(3.*Sideways,0.,2.)*Set;
        Panel.SetTranslation(Panel.GetTranslation()+Shift);
    }
    const int32 Wool=K.Id("wool_00_00");
    if(Wool!=INDEX_NONE&&K.Id("wool_12_12")==Wool+168)
    {
        const auto Waist=K.Current(Pelvis),Ribs=K.Current(Pelvis+3);
        for(int32 I=0;I<169;++I)
        {
            const int32 J=Wool+I;
            const double Row=I/13,Sideways=((I%13)-6.)/6.;
            const int32 Parent=K.Parent(J);
            const auto Base=Parent==Pelvis?Waist:Parent==Pelvis+3?Ribs:K.Local(Parent)*Waist;
            const auto Old=Base.TransformPosition(K.Rest(J).GetTranslation());
            const auto Held=Waist.TransformPosition(FVector(20.*Sideways,-15.+6.*Sideways*Sideways,
                17.-(Row-6.)*4.6));
            auto Goal=FMath::Lerp(Old,Held,Ramp(Row,3.,9.)*Set);
            const double Bias=Ramp(Row,0.,2.)*(1.-Ramp(Row,3.,5.));
            const double Pocket=Beat(Row,5.,7.,10.,12.)*(1.-Ramp(Sideways,-.18,.21));
            Goal.Z=FMath::Max(4.5+10.5*Bias+26.2*Pocket,Goal.Z);
            K.Local(J).SetTranslation(Base.InverseTransformPosition(Goal));
        }
    }
    const auto Lead=K.Contact(false)*K.Current(K.Id("hand_r"));
    const auto Rear=K.Contact(true)*K.Current(K.Id("hand_l"));
    Figure.Right=Lead*World;Figure.Left=Rear*World;
    Figure.Shield=Covered?FTransform((Spin*ShieldTurn).GetNormalized(),Rear.GetLocation())*World:Figure.Left;
    const auto Rotation=(Spin*Shaft).GetNormalized();
    Figure.Weapon=FTransform(Rotation,(P.Bow?Rear:Lead).GetLocation()-Rotation.GetAxisZ()*P.ShortGrip)*World;
    Figure.Nocked=false;
}

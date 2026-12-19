#include "YardForge.h"
#include "YardForgeTools.h"

namespace YardForge
{
FVector Nock(FName Id,double Amount)
{
    if(Id=="crossbow")return FVector(0.,31.8-30.1*Amount,3.11);
    return FVector(-2.13,-17.35-(Id=="longbow"?42.7:40.9)*Amount,5.36);
}

// The free arrow and the reserve shafts carry the same barred fletching.
// Spares point down into the case. The two low vanes of a bolt clear the
// guide rails, the cock feather of a loose arrow turns away from the grip.
static void Flight(FBench& B,bool Bolt,FVector Tail,FQuat Axis,bool Spare)
{
    const double R=Bolt?.58:.421;
    const int32 Vanes=Bolt?2:3;
    for(int32 I=0;I<Vanes;++I)
    {
        auto Edge=[&](double T,double D)
        {
            const double A=I*Tau/Vanes+(T-.5)*(Bolt?.047:.149)+(Bolt?0.:UE_DOUBLE_PI);
            const double Form=Bolt?1.42-.95*T:.15+1.35*FMath::Sin((.333+.666*T)*UE_DOUBLE_PI);
            const double F=R-.027+D*Form;
            return Tail+Axis.RotateVector({F*FMath::Cos(A),F*FMath::Sin(A),2.19+(Bolt?6.8:10.8)*T+(.52+.29*T)*D});
        };
        const int32 Steps=Spare?7:15;
        B.Grid(EFinish::Cloth,Steps+1,Spare?2:4,false,[&](int32 J,int32 K)->FPoint
        {
            const bool Bar=Spare?J==2:J==3||J==5||J==11;
            const uint32 C=Bar?(I?0x624834u:0x552021u):I?0xeee1c5u:0xb9442bu;
            const double T=double(J)/Steps,D=Spare?double(K):K/3.;
            return {Edge(T,D),K||Spare?C:Flax,.78+.24*D};
        });
        if(!Spare)B.Rod({Edge(.0,.034),Edge(.47,.034),Edge(1.,.034)},.083,Flax,EFinish::Cloth,5);
    }
}

void Projectile(FBench& B,FName Id)
{
    const bool Bolt=Id=="bolt";
    const double H=Length(Id),R=Bolt?.58:.421;
    // A flat heel for the thick serving of the crossbow. The bowstring
    // seats between the two horn cheeks of the split nock.
    const double Heel=-H+(Bolt?0.:.64);
    B.Turn({{Heel,.05,Dark},{Heel,R-.06,Dark},{Heel+.16,R,Dark},{-H+1.3,R,Flax},
            {H-8.,R,Wood},{H-6.56,R-.07,Dark}},EFinish::Timber,12);
    if(!Bolt)for(double Side:{-1.,1.})
    {
        B.Rod({{Side*.28,0.,-H+.91},{Side*.31,0.,-H+.46},{Side*.33,0.,-H+.13},
              {Side*.33,0.,-H}},0.,Flax,EFinish::Enamel,8,{.16,.13,.115,.03});
    }
    B.Band(-H+1.64,R+.064,.89,Blue,EFinish::Cloth,12);
    B.Band(-H+(Bolt?9.19:13.21),R+.063,.53,Wine,EFinish::Cloth,12);
    B.Band(H-7.82,R+.068,1.12,Wine,EFinish::Cloth,12);
    Flight(B,Bolt,FVector(0.,0.,-H),FQuat::Identity,false);
    // The socket overlaps the timber. A raised rib ends in the leaf point.
    // The crossbow takes a narrow lozenge with four much steeper faces.
    B.Turn({{H-7.22,R-.03,Iron},{H-7.22,R+.12,Bright},{H-6.98,R+.12,Steel},
            {H-6.66,R+.045,Iron},{H-5.42,.42,Iron},{H-4.89,.32,Steel}},EFinish::Metal,12);
    constexpr double Reach[]={5.37,4.65,4.18,3.52,1.79,.0};
    constexpr double Span[]={.44,.73,1.32,1.45,.88,.018};
    constexpr double Spine[]={.48,.47,.47,.46,.36,.015};
    constexpr double Spike[]={.48,.69,.87,.82,.61,.019};
    constexpr double X[]={0.,-.19,-.87,-1.,-.87,-.19,0.,.19,.87,1.,.87,.19};
    constexpr double Y[]={1.,.58,.23,.0,-.23,-.58,-1.,-.58,-.23,.0,.23,.58};
    B.Grid(EFinish::Metal,6,12,true,[&](int32 I,int32 J)->FPoint
    {
        const double Depth=Bolt?FMath::Sign(Y[J])*(1.-FMath::Abs(X[J])):Y[J];
        const int32 Facet=J%3;
        return {{X[J]*(Bolt?Spike[I]:Span[I]),Depth*(Bolt?Spike[I]:Spine[I]),H-Reach[I]},
                !Facet?Bright:Facet==(J/3%2?2:1)?Iron:Steel};
    });
}

FTransform CaseMount(bool Slung)
{
    if(Slung)
    {
        const auto TravelAxis=FVector(-.5,.3,.8).GetSafeNormal();
        const auto Tilt=FQuat::FindBetweenNormals(FVector::UpVector,TravelAxis);
        const auto Twist=FQuat(FVector::UpVector,FMath::DegreesToRadians(111.));
        return FTransform(Tilt*Twist,FVector(-12.,-31.5,26.));
    }
    // Carry at a forward rake beyond the satchel. The reserve vanes sit
    // below the moving cuff while the hand reaches for the next shaft.
    const FVector Axis=FVector(.305,.834,.46).GetSafeNormal();
    return FTransform(FQuat::FindBetweenNormals(FVector::UpVector,Axis),FVector(-32.6,-6.45,.5));
}

// A stitched leather case with a separate shoe and two belt hangers.
// The case is a reusable part. Only the visible ends of the spares are
// built, with their points concealed below the dark lining.
void Quiver(FBench& B,bool Bolts,bool Slung)
{
    const double L=Bolts?33.6:59.6;
    const uint32 Hide=Bolts?0x5d3025u:0x804026u,Face=Bolts?0x314450u:0x702729u;
    constexpr int32 Count=24;
    auto Shell=[&](double A,double Z,double Extra=0.)
    {
        const double T=FMath::Clamp(-Z/L,0.,1.);
        const double X=4.63-.96*T+Extra,Y=6.62-2.17*T+Extra;
        return FVector(-FMath::Sin(A)*X,FMath::Cos(A)*Y,Z);
    };
    B.Grid(EFinish::Leather,10,Count,true,[&](int32 I,int32 J)->FPoint
    {
        const double Z[]={-L,-L,-L+.71,-L*.63,-L*.33,-4.9,-.33,.0,-.17,-7.7};
        constexpr double Off[]={0.,-.38,.0,.0,.0,.0,.0,-.26,-.54,-.62};
        const auto P=I==0?FVector(-.064*FMath::Sin(J*Tau/Count),.064*FMath::Cos(J*Tau/Count),-L):
            Shell(J*Tau/Count,Z[I],Off[I]);
        return {P,I>=8?Ebony:J>=2&&J<=10?Face:Hide,.94+.06*FMath::Cos(2.*J+.63*I)};
    });
    B.Turn({{-7.97,4.36,Ebony,6.19},{-7.8,4.36,Ebony,6.19},{-7.8,.025,Ebony}},
        EFinish::Leather,Count);
    auto Band=[&](double Centre,double W,uint32 C,EFinish Mat)
    {
        B.Grid(Mat,4,Count,true,[&](int32 I,int32 J)->FPoint
        {
            constexpr double Off[]={-.04,.247,.247,-.04};
            constexpr double Z[]={-.5,-.35,.35,.5};
            return {Shell(J*Tau/Count,Centre+W*Z[I],Off[I]),I==1&&Mat==EFinish::Metal?Gilt:C};
        });
    };
    Band(-L+1.03,1.95,Bronze,EFinish::Metal);
    Band(-L+2.97,1.42,Dark,EFinish::Leather);
    Band(-L+4.14,.62,Brass,EFinish::Metal);
    Band(-8.49,1.87,Dark,EFinish::Leather);
    Band(-6.97,.63,Brass,EFinish::Metal);
    Band(-1.41,2.43,Dark,EFinish::Leather);
    Band(-.42,.7,Brass,EFinish::Metal);
    // A long, raised seam on both leading edges. The short laces tell
    // the outside of the case from the hanger side at a glance.
    for(double Sign:{-1.,1.})
    {
        const double A=(.25+.157*Sign)*Tau;
        B.Rod({Shell(A,-L+3.51,.05),Shell(A,-8.,.05),Shell(A,-1.,.05)},.14,Dark,EFinish::Leather,6);
        for(int32 J=0;J<(Bolts?5:9);++J)
        {
            const double Z=-11.4-J*4.65;
            B.Rod({Shell(A-.075,Z-.24,.08),Shell(A,Z,.21),Shell(A+.075,Z+.24,.08)},
                .078,0xd2aa73,EFinish::Cloth,5);
        }
        // Two flat leather hangers rise over the tunic, turn around the
        // belt and tuck back under their own riveted folds.
        const auto A0=Shell(Tau*(.75+.105*Sign),-3.82,.1);
        // Turn the two belt loops onto the upper back for travel.
        const auto Inv=Slung?
            FTransform(FQuat(FVector::UpVector,UE_DOUBLE_PI*.5),FVector(-11.,4.,5.))*CaseMount(true).Inverse():
            CaseMount().Inverse();
        const double Attach=Sign*4.8-1.1;
        const FVector Path[]={A0,Inv.TransformPosition({-25.,Attach-2.44,7.94}),
            Inv.TransformPosition({-20.06,Attach,13.94}),Inv.TransformPosition({-18.79,Attach,16.63}),
            Inv.TransformPosition({-17.46,Attach,16.94}),Inv.TransformPosition({-15.41,Attach,16.31}),
            Inv.TransformPosition({-15.12,Attach,13.4}),Inv.TransformPosition({-17.86,Attach,11.93}),
            Inv.TransformPosition({-20.82,Attach-.64,12.59})};
        const auto Wide=Inv.GetRotation().GetAxisY();
        B.Grid(EFinish::Leather,UE_ARRAY_COUNT(Path),8,true,[&](int32 I,int32 J)->FPoint
        {
            constexpr int32 Last=UE_ARRAY_COUNT(Path)-1;
            const auto T=Path[FMath::Min(I+1,Last)]-Path[FMath::Max(I-1,0)];
            const auto Normal=FVector::CrossProduct(T,Wide).GetSafeNormal();
            const double Angle=Tau*J/8.;
            return {Path[I]+Wide*(1.21*FMath::Cos(Angle))+Normal*(.31*FMath::Sin(Angle)),J%4?Hide:Dark};
        });
        B.Pin(A0,.47,Brass,EFinish::Metal,6);
        B.Pin(Path[2],.52,Brass,EFinish::Metal,6);
    }
    // Paired leaves cut in the dyed front, with a fluted brass finial.
    const double Middle=Bolts?-18.5:-25.7;
    const double Span=Bolts?7.26:12.73;
    for(double Sign:{-1.,1.})
    {
        TArray<FVector> Leaf;
        for(int32 I=0;I<=12;++I)
        {
            const double T=I/12.;
            const double A=.25*Tau+Sign*.489*FMath::Sin(T*UE_DOUBLE_PI);
            Leaf.Add(Shell(A,Middle+(2.*T-1.)*Span,.13));
        }
        B.Rod(Leaf,.124,Brass,EFinish::Metal,5);
        for(double Y:{-.43,.0,.43})
        {
            const double H=Middle+Span*Y;
            B.Rod({Shell(.25*Tau,H-.16*Span,.16),Shell(.25*Tau+Sign*.136,H,.12),
                   Shell(.25*Tau+Sign*.259,H+.16*Span,.12)},0.,Gilt,EFinish::Metal,6,{.062,.246,.041});
        }
    }
    B.Rod({Shell(.25*Tau,Middle-Span,.1),Shell(.25*Tau,Middle+Span,.1)},.13,Brass);
    for(int32 J=0;J<12;++J)B.Pin(Shell(J*Tau/12.,-4.15,.03),.35,Brass,EFinish::Metal,6);
    for(int32 I=0;I<5;++I)
    {
        const double X=I==0?0.:I%2?-1.92:1.92,Y=I==0?0.:I<3?3.52:-3.52;
        const FVector Heel(X*1.16,Y*1.17,(Bolts?12.44:19.6)-.56*((I*3)%5));
        const FVector Foot(X*.84,Y*.83,-8.16);
        const FVector Ray=(Foot-Heel).GetSafeNormal();
        const FQuat Axis=FQuat::FindBetweenNormals(FVector::UpVector,Ray)*FQuat(FVector::UpVector,1.09*I);
        B.Rod({Foot,Heel+Ray*1.28,Heel+Ray*.063,Heel},0.,Wood,EFinish::Timber,7,
              {Bolts?.58:.421,Bolts?.58:.421,Bolts?.52:.38,.039});
        B.Rod({Heel+Ray*1.12,Heel+Ray*2.08},Bolts?.64:.5,Blue,EFinish::Cloth,7);
        Flight(B,Bolts,Heel,Axis,true);
    }
}

static void Stock(FBench& B)
{
    // The stock passes through both palms, narrowing at the tiller grip.
    // Raised guide rails keep the bolt clear of the serving and nut.
    constexpr double Long[]={-21.,-20.1,-18.,-13.,-8.,-5.,4.2,6.,15.,23.,32.,39.,41.,41.12};
    constexpr double Width[]={.2,2.1,2.2,1.73,1.7,1.55,1.56,2.24,2.11,1.72,1.78,2.31,2.12,.18};
    constexpr double Deep[]={.2,3.9,3.83,2.52,1.66,1.65,1.69,2.23,2.17,1.65,1.79,2.12,2.21,.18};
    B.Grid(EFinish::Timber,UE_ARRAY_COUNT(Long),24,true,[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/24.;
        const double X=FMath::Sin(A),Z=FMath::Cos(A);
        const double Drop=I<3?2.55:I==3?1.36:0.;
        const double Grain=.93+.08*FMath::Cos(9.*A+I*.26)+.045*FMath::Sin(4.*A+I*.39);
        return {{Width[I]*FMath::Sign(X)*FMath::Sqrt(FMath::Abs(X)),Long[I],
                 Deep[I]*FMath::Sign(Z)*FMath::Sqrt(FMath::Abs(Z))-Drop},I==3?0x9c512du:0x874326u,Grain};
    });
    // Brass heel plate and a horn bed let light catch the stock even when
    // the visitor's hands conceal the pawl and the trigger.
    B.Grid(EFinish::Metal,4,24,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double Scale[]={.027,.89,1.,1.};
        constexpr double At[]={-21.13,-20.86,-20.51,-19.81};
        const double X=FMath::Sin(J*Tau/24.),Z=FMath::Cos(J*Tau/24.);
        return {{2.185*Scale[I]*FMath::Sign(X)*FMath::Sqrt(FMath::Abs(X)),At[I],
                 3.98*Scale[I]*FMath::Sign(Z)*FMath::Sqrt(FMath::Abs(Z))-2.55},I==2?Gilt:Bronze};
    });
    B.Grid(EFinish::Timber,4,10,true,[&](int32 I,int32 J)->FPoint
    {
        constexpr double W[]={.85,1.02,1.02,.95},D[]={.0,.91,39.52,40.96};
        const double X=FMath::Sin(J*Tau/10.),Z=FMath::Cos(J*Tau/10.);
        return {{1.49*W[I]*FMath::Sign(X)*FMath::Sqrt(FMath::Abs(X)),D[I],
                 1.79-.047*I+.6*FMath::Sign(Z)*FMath::Sqrt(FMath::Abs(Z))},J==0?Ebony:Dark};
    });
    for(double Sign:{-1.,1.})
    {
        // Let the guides open around the socket and forged head.
        B.Rod({{Sign*.746,.53,2.13},{Sign*.746,1.16,2.39},{Sign*.746,36.8,2.39},
              {Sign*.820,38.45,2.39},{Sign*.820,40.1,2.39},{Sign*.820,41.,2.16}},
            .41,Brass,EFinish::Metal,8);
        B.Rod({{Sign*1.39,-3.6,.81},{Sign*1.44,-.2,.93},{Sign*1.41,4.9,.62}},
            0.,Bronze,EFinish::Metal,8,{.36,.64,.35});
        B.Stud({Sign*1.53,.28,1.18},{.48,1.57,1.42},Iron);
        B.Stud({Sign*1.95,.28,1.18},{.19,.96,.96},Brass);
        B.Stud({Sign*2.05,.28,1.18},{.28,.53,.53},Steel);
        B.Rod({{Sign*2.312,.02,1.12},{Sign*2.312,.54,1.24}},.064,Iron);
        // Two horn teeth catch the cord, leaving the bolt channel open.
        B.Rod({{Sign*.82,.24,1.9},{Sign*.82,.55,2.49},{Sign*.82,.97,3.36},{Sign*.82,.91,3.89}},
            0.,Flax,EFinish::Timber,8,{.51,.54,.41,.21});
        B.Rod({{Sign*1.66,-8.,-.49},{Sign*1.74,-13.,-.02},{Sign*2.18,-18.,-1.63},
            {Sign*2.08,-20.1,-2.38}},.118,Brass);
        B.Rod({{Sign*1.75,-12.9,-.12},{Sign*1.9,-14.95,-1.96},
            {Sign*2.14,-17.1,-2.42},{Sign*2.08,-19.8,-2.4}},.121,Bronze);
        B.Stud({Sign*2.16,-18.,-2.08},{.23,.77,.77},Brass);
        B.Pin({Sign*2.26,-18.,-2.08},.31,Wine,EFinish::Enamel);
        B.Rod({{Sign*2.14,6.11,1.1},{Sign*2.08,14.,1.2},
               {Sign*1.71,23.,.82},{Sign*1.75,32.,.52}},.146,Flax,EFinish::Timber,6);
        for(double T:{.0,.5,1.})
        {
            const double Y=23.+5.92*T,X=Sign*(1.725+.031*T);
            B.Stud({X,Y,-.14},{.18,.52,.52},Bronze,EFinish::Metal,7);
            B.Pin({X+Sign*.12,Y,-.14},.23,Brass,EFinish::Metal,6);
        }
        B.Stud({Sign*2.18,38.97,-.7},{.51,1.26,1.14},Bronze);
        B.Pin({Sign*2.52,38.97,-.7},.47,Steel);
    }
    B.Rod({{0.,-3.1,-1.24},{0.,-6.4,-4.89},{0.,-12.8,-5.4},{0.,-14.4,-4.72}},
        .56,Iron);
    B.Rod({{-2.1,38.,-.7},{-4.7,43.,-.95},{-5.3,50.,-1.72},{-3.8,52.4,-2.},
           {3.8,52.4,-2.},{5.3,50.,-1.72},{4.7,43.,-.95},{2.1,38.,-.7}},.55,Iron);
    B.Rod({{-3.44,52.4,-2.},{-3.14,52.38,-2.02},{3.14,52.38,-2.02},{3.44,52.4,-2.}},
        0.,Dark,EFinish::Leather,8,{.58,.7,.7,.58});
    for(int32 I=0;I<8;++I)
    {
        const double X=-2.92+.835*I;
        B.Rod({{X-.09,52.4,-2.},{X+.09,52.4,-2.}},.742,Bronze,EFinish::Metal,7);
    }
    for(int32 I=0;I<6;++I)
    {
        const double Y=34.1+I*.68;
        B.Rod({{-3.69,37.15,1.62},{-3.09,Y,-1.52},{-2.53,Y,-2.33},{0.,Y,-2.87},
              {2.53,Y,-2.33},{3.09,Y,-1.52},{3.69,37.15,1.62}},
              .325,I==0||I==5?Russet:Flax,EFinish::Cloth,6);
    }
}

// A slack, unloaded launcher, lashed into the two loops on its case. The
// whole rig moves on the same hinge. Nothing is re-meshed as the cloak lifts.
void TravelStock(FBench& B,FName Weapon)
{
    const bool Bolts=Weapon=="crossbow",Long=Weapon=="longbow";
    LauncherStock(B,Weapon);
    Spring(B,Weapon,0.);

    // Fit in chest space first. The tiller runs along Y and points down,
    // with the prod below the satchel. Both hand bows run along Z.
    const FVector Grip=Bolts?FVector(-4.75,-46.5,8.75):Long?FVector(6.,-50.,6.):FVector(9.,-52.,-6.);
    const FQuat Lean(FVector::RightVector,FMath::DegreesToRadians(Bolts?150.:Long?13.:16.));
    const FQuat Tip(FVector::ForwardVector,FMath::DegreesToRadians(Bolts?11.25:Long?-8.5:-11.));
    const FQuat Turn(FVector::UpVector,FMath::DegreesToRadians(Bolts?75.25:Long?90.:96.));
    FQuat Orientation=Lean*Tip*Turn;
    if(Bolts)Orientation=Orientation*FQuat(.5,.5,.5,.5);
    const auto Rest=FTransform(Orientation,Grip)*CaseMount(true).Inverse();
    for(auto& Part:B.Sections)
    {
        for(auto& Point:Part.Points)Point=Rest.TransformPosition(Point);
        for(auto& Normal:Part.Normals)Normal=Rest.GetRotation().RotateVector(Normal);
    }
    Quiver(B,Bolts,true);

    // Run the two ends of each broad keeper under the hide. The straps
    // turn over the wrap, clear of the string, with a brass fastening.
    const auto Axis=Bolts?Rest.GetRotation().GetAxisY():Rest.GetRotation().GetAxisZ();
    auto Keeper=[&](double Offset,double Radius)
    {
        const FVector Centre=Rest.GetTranslation()+Axis*Offset;
        const FVector Root(0.,0.,Centre.Z);
        const FVector Side=FVector::CrossProduct(Centre-Root,Axis).GetSafeNormal();
        const FVector Out=FVector::CrossProduct(Axis,Side);
        constexpr int32 Steps=12;
        B.Grid(EFinish::Leather,Steps+3,8,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=UE_DOUBLE_PI*FMath::Clamp(I-1,0,Steps)/Steps;
            const auto Radial=Side*FMath::Cos(A)+Out*FMath::Sin(A);
            const auto P=(I==0||I==Steps+2)?Root+Radial*(Radius*.67):Centre+Radial*Radius;
            const double Angle=Tau*J/8.;
            return {P+Axis*(1.05*FMath::Cos(Angle))+Radial*(.26*FMath::Sin(Angle)),J%4?Dark:Russet};
        });
        B.Pin(Centre+Out*(Radius+.17),.42,Brass,EFinish::Metal,7);
    };
    Keeper(Bolts?-7.4:-4.45,Bolts?2.31:1.91);
    Keeper(Bolts?6.8:1.85,Bolts?3.08:1.91);
}

void LauncherStock(FBench& B,FName Id)
{
    if(Id=="crossbow"){Stock(B);return;}
    const bool Long=Id=="longbow";
    const uint32 C=Long?Wood:0x642a1b;
    B.Turn({{-11.86,1.76,C},{-7.24,1.75,C},{-6.93,1.39,C},{4.08,1.39,C},{4.47,1.51,C},
            {6.36,1.49,C},{11.86,1.76,C}},EFinish::Timber);
    B.Wrap(-6.97,4.51,1.61,Long?Dark:Wine,Long?0x8e5535:0xcd7644,12);
    B.Band(-7.14,1.93,.86,Bronze);
    B.Band(-7.49,1.98,.18,Gilt);
    B.Band(4.48,1.77,.61,Brass);
    // A rounded rest under the shaft at X=-2.13. Keep the serving over
    // bare horn so a fully drawn arrow clears both upper grip collars.
    B.Stud({-1.82,0.,4.61},{.89,1.17,.35},Long?Flax:Bronze,Long?EFinish::Timber:EFinish::Metal);
    for(double Sign:{-1.,1.})
    {
        const double Start=Sign*10.96;
        const double W=Long?1.91:2.16;
        B.Turn({{Start-1.91,1.83,Bronze},{Start-1.73,W,Brass,1.94},
                {Start-1.37,W,Wine,1.91},{Start+1.37,W,Long?Dark:Wine,1.91},
                {Start+1.73,W,Brass,1.94},{Start+1.91,1.79,Bronze}},EFinish::Metal,20);
        for(int32 J=0;J<8;++J)
        {
            const double A=J*Tau/8.;
            const FVector P(W*FMath::Cos(A),1.9*FMath::Sin(A),Start);
            B.Stud(P,{.226,.226,.67},Long?Flax:Brass,EFinish::Metal,5);
        }
    }
}

// A limb is a chain of constant-length slices. Solve one curvature
// coefficient against the length of its own half of the cord. The arrow
// crosses above the grip, so the upper and lower halves need separate
// solves. The string rests against the curved back until the draw lifts it.
struct FLimb
{
    static constexpr int32 Slices=22;
    FVector Centre[Slices+1],Cord[Slices+1];
    double Rest[Slices],Flex[Slices],Lengths[Slices+1];
    const bool Cross,Long;
    const double Sign;
    const int32 Count;
    double Total=0.;
    int32 First=0;

    FLimb(bool Crossbow,bool Longbow,double Side)
        :Cross(Crossbow),Long(Longbow),Sign(Side),Count(Crossbow?14:Slices)
    {
        Centre[0]=Cross?FVector(Sign*1.13,36.9,1.1):FVector(0.,0.,Sign*11.64);
        for(int32 I=0;I<Count;++I)
        {
            const double T=(I+.5)/Count;
            Rest[I]=Cross?-.193*T:Long?-.02-.36*T:
                -.51*FMath::Sin(T*UE_DOUBLE_PI)+1.16*FMath::Pow(T,5.)-.04;
            Flex[I]=T*(1.56-.56*T);
        }
    }

    double Curve(double Bend,const FVector& N)
    {
        const double Segment=(Cross?35.3:Long?75.8:60.)/Count;
        double Slope=1000.;
        First=Count;
        for(int32 I=0;I<Count;++I)
        {
            const double Angle=Rest[I]-Bend*Flex[I];
            const double Extend=Sign*Segment*FMath::Cos(Angle),Sweep=Segment*FMath::Sin(Angle);
            Centre[I+1]=Centre[I]+(Cross?FVector(Extend,Sweep,1.6/Count):FVector(0.,Sweep,Extend));
            const double T=double(I+1)/Count;
            const double Depth=Cross?.55:Long?1.57-.79*T:1.36-.79*T;
            Cord[I+1]=Centre[I+1]+FVector(0.,-Depth,Cross?.41:0.);
            if(!Cross&&!Long&&I+1>Count/2)
            {
                const auto D=Cord[I+1]-N;
                const double AngleToNock=D.Y/FMath::Abs(D.Z);
                if(AngleToNock<Slope){First=I+1;Slope=AngleToNock;}
            }
        }
        Cord[0]=N;
        Total=Lengths[First]=FVector::Dist(Cord[First],N);
        for(int32 I=First+1;I<=Count;++I)
        {
            Total+=FVector::Dist(Cord[I],Cord[I-1]);
            Lengths[I]=Total;
        }
        return Total;
    }

    void Tension(const FVector& Brace,const FVector& Pulled)
    {
        const double Length=Curve(0.,Brace);
        if(FVector::Dist(Brace,Pulled)<.00001)return;
        double Lower=0.,Upper=1.12;
        for(int32 I=0;I<16;++I)
        {
            const double Bend=(Lower+Upper)*.5;
            if(Curve(Bend,Pulled)>Length)Lower=Bend;
            else Upper=Bend;
        }
    }

    FVector Thread(double T)const
    {
        const double At=T*Total;
        if(At<=Lengths[First])return FMath::Lerp(Cord[0],Cord[First],At/Lengths[First]);
        for(int32 I=First+1;I<=Count;++I)
            if(At<Lengths[I])return FMath::Lerp(Cord[I-1],Cord[I],
                (At-Lengths[I-1])/(Lengths[I]-Lengths[I-1]));
        return Cord[Count];
    }

    FVector Surface(double T,double Side,double Height)const
    {
        const int32 Slice=FMath::Min(int32(T*Count),Count-1);
        const auto Point=FMath::Lerp(Centre[Slice],Centre[Slice+1],T*Count-Slice);
        if(Cross)return Point+FVector(0.,Height*(1.04-.64*T),Side*(1.93-1.31*T));
        return Point+FVector(Side*((Long?1.64:2.01)-1.22*T),Height*((Long?1.48:1.26)-.79*T),0.);
    }
};

// Both limbs and the serving share one updateable section. The nock is also
// queried by the archer's hand and the visible practice arrow. The section
// always has identical topology, including when the fingers release it.
void Spring(FBench& B,FName Id,double Amount)
{
    const bool Cross=Id=="crossbow",Long=Id=="longbow";
    const auto N=Nock(Id,Amount);
    for(double Sign:{-1.,1.})
    {
        FLimb R(Cross,Long,Sign);
        R.Tension(Nock(Id,0.),N);
        const int32 Steps=R.Count;
        B.Grid(EFinish::Spring,Steps+1,16,true,[&](int32 I,int32 J)->FPoint
        {
            const double A=J*Tau/16.,T=double(I)/Steps;
            // The prod bends on X, the hand bows bend on Z. Swap the
            // winding at the stock so both pairs of normals point out.
            const double Side=(Cross?Sign:-Sign)*FMath::Sin(A),Face=FMath::Cos(A);
            const int32 Edge=FMath::Min(J,16-J);
            const uint32 Core=Cross?(Edge==4?Bright:Edge==3||Edge==5?Steel:0x545f6a):
                Long?(Edge<=2?0xe1ba7a:Edge==3?0x87552c:0xb0763c):
                Edge<3?0x461f1a:Edge==3||Edge==5?0x9b4a2c:Edge==4?0xf0c379:0x542218;
            const uint32 C=I==1||I==Steps-3?Brass:I==2||I==Steps-4?(Long?Dark:Wine):
                I>Steps-3?Ebony:Core;
            return {R.Surface(T,Side,Face),C,.96+.047*FMath::Cos(.76*I+J)};
        });
        // The string loop seats in the waist of a horn tip. Follow the
        // tangent of the last segment on release and at full draw.
        const FVector Tip=R.Centre[Steps];
        const auto Tangent=(Tip-R.Centre[Steps-1]).GetSafeNormal();
        const auto Across=Cross?FVector(0.,0.,Sign):FVector(-Sign,0.,0.);
        const auto Face=FVector::CrossProduct(Across,Tangent);
        B.Grid(EFinish::Spring,8,12,true,[&](int32 I,int32 J)->FPoint
        {
            constexpr double T[]={.06,.19,.64,.82,1.,1.,1.,1.};
            constexpr double Wall[]={1.036,1.29,1.25,1.34,1.05,.83,.55,.036};
            constexpr double End[]={0.,0.,0.,0.,0.,.43,.97,1.36};
            const double A=J*Tau/12.;
            const double U=Wall[I]*FMath::Sin(A),V=Wall[I]*FMath::Cos(A);
            const auto P=I<5?R.Surface((Steps-1.+T[I])/Steps,(Cross?Sign:-Sign)*U,V):
                Tip+Tangent*End[I]+Across*U+Face*V;
            return {P,I==1?Bronze:Long?Flax:Cross?Steel:0xecd1a0u};
        });
        TArray<FVector> Thread;
        Thread.Add(N);
        Thread.Add(R.Thread(.57));
        for(int32 I=0;I<=14;++I)Thread.Add(R.Thread(.65+.025*I));
        B.Rod(Thread,Cross?.217:.115,Flax,EFinish::Spring,6);
        B.Rod({N,R.Thread(.079)},Cross?.263:.175,Dark,EFinish::Spring,6);
        B.Rod({R.Thread(.046),R.Thread(.061),R.Thread(.067)},Cross?.291:.202,
              Long?Bronze:Wine,EFinish::Spring,6);
        B.Rod({R.Thread(.943),R.Thread(.97),R.Thread(1.)},Cross?.313:.201,Russet,EFinish::Spring,6);
        TArray<FVector> Knot;
        Knot.Add(R.Thread(.968));
        for(int32 I=0;I<=10;++I)
        {
            const double A=Tau*I/10.;
            Knot.Add(R.Surface(1.,FMath::Sin(A)*1.19,-FMath::Cos(A)*(Cross?1.49:1.18)));
        }
        B.Rod(Knot,Cross?.191:.144,Russet,EFinish::Spring,5);
        for(double T:{.119,.171,.809,.867})
        {
            TArray<FVector> Lashing;
            for(int32 I=0;I<=12;++I)
            {
                const double A=Tau*I/12.;
                Lashing.Add(R.Surface(T,FMath::Sin(A)*1.014,FMath::Cos(A)*1.014));
            }
            B.Rod(Lashing,.154,T>.5?Flax:Brass,EFinish::Spring,5);
        }
    }
}
}

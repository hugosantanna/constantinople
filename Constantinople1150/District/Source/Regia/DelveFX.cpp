#include "DelveFX.h"
#include "Delve.h"
#include "DelveGround.h"
#include "DelveTrail.h"
#include "DelveSweep.h"
#include "DelveSurface.h"
#include "Passers.h"
#include "YardArms.h"
#include "YardForge.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "RHI.h"

namespace RegiaDelveFX
{
constexpr double Tau=2.*UE_DOUBLE_PI;
const FVector Up(0.,0.,1.);
enum EInk : uint8 { Foot,Wash,Veil,Scarlet,Honey,Tide,Flint,Iris,Mint,Ripple,Inks };
struct FPaint
{
    int32 Quads;
    FLinearColor Dye;
    float Opacity,Power;
};
// Two-sided district glass for the three translucent layers. The remaining
// sections share the yard's emissive shell, with a separate hue per section.
// Reserve up to 36 spans per sweep layer without displacing existing effects.
static const FPaint Paint[Inks]={
    {248,{.004f,.003f,.005f},.24f,0.f},
    {324,{.82f,.046f,.009f},.21f,0.f},
    {140,{.15f,.73f,.9f},.24f,0.f},
    {688,{1.f,.048f,.014f},1.f,4.f},
    {570,{1.f,.397f,.048f},1.f,6.4f},
    {550,{.035f,.69f,1.f},1.f,3.35f},
    {402,{.86f,.93f,1.f},1.f,9.1f},
    {550,{.44f,.23f,1.f},1.f,5.1f},
    {112,{.08f,1.f,.43f},1.f,3.85f},
    {348,{.22f,.63f,.69f},1.f,.65f}};

static double Unit(double X){return FMath::Clamp(X,0.,1.);}
static FVector Forward(FVector D)
{
    D.Z=0.;
    return D.GetSafeNormal(1.e-8,FVector::ForwardVector);
}
static FVector Side(FVector D){return FVector::CrossProduct(Up,D);}
static FVector Radial(double A){return {FMath::Cos(A),FMath::Sin(A),0.};}
static EInk Element(FName Type,EInk Plain)
{
    if(Type=="shock"||Type=="spark"||Type=="storm")return Iris;
    if(Type=="fire"||Type=="flame")return Honey;
    if(Type=="frost"||Type=="ward")return Tide;
    if(Type=="heal"||Type=="mend")return Mint;
    return Plain;
}

struct FFlash
{
    FVector At=FVector::ZeroVector;
    EInk Ink=Honey;
    float Power=0.f;
};

struct FBrush
{
    TArray<FVector> Vertices[Inks];
    FVector Origin=FVector::ZeroVector;
    int32 Plan=0;
    FFlash Flash[2];
    FDelveSweep Stroke;
    int32 ShardSerial=INDEX_NONE;
    float ShardTime=0.f;
    FVector ShardVelocity=FVector::ZeroVector;
    TArray<FDelveTrail> Opponents;

    void Begin(FVector Centre)
    {
        Origin=Centre;
        for(auto& V:Vertices)V.Reset();
        for(auto& F:Flash)F.Power=0.f;
    }
    void Shine(FVector P,EInk Ink,double Energy)
    {
        if(Energy<.07)return;
        int32 K=Flash[0].Power<Flash[1].Power?0:1;
        for(int32 I=0;I<2;++I)
            if(Flash[I].Power>0.f&&(Flash[I].At-P).SizeSquared()<4900.)K=I;
        if(Energy>Flash[K].Power)Flash[K]={P,Ink,float(Energy)};
    }
    void Quad(EInk Ink,FVector A,FVector B,FVector C,FVector D)
    {
        auto& V=Vertices[Ink];
        if(V.Num()>=4*Paint[Ink].Quads)return;
        V.Add(A-Origin);V.Add(B-Origin);V.Add(C-Origin);V.Add(D-Origin);
    }
    // A narrow lozenge seen from two planes. Unlike a flat sprite it keeps
    // its point when the sword or projectile travels towards the camera.
    void Chip(EInk Ink,FVector A,FVector B,double R)
    {
        if(R<.045||(B-A).SizeSquared()<.03)return;
        const FVector D=(B-A).GetSafeNormal();
        const FVector U=FVector::CrossProduct(D,FMath::Abs(D.Z)>.94?FVector::RightVector:Up).GetSafeNormal();
        const FVector W=FVector::CrossProduct(U,D);
        const FVector C=FMath::Lerp(A,B,.64);
        Quad(Ink,A,C+U*R,B,C-U*R);
        Quad(Ink,A,C+W*R,B,C-W*R);
    }
    void Line(EInk Ink,FVector A,FVector B,double Width)
    {
        const FVector R=Side(Forward(B-A))*(.5*Width);
        Quad(Ink,A-R,B-R,B+R,A+R);
    }
    void Tooth(EInk Ink,FVector P,FVector D,double Size)
    {
        const FVector W=Side(D)*(.47*Size);
        Quad(Ink,P,P-D*Size+W,P-D*(.63*Size),P-D*Size-W);
    }
    void Arc(EInk Ink,FVector C,FVector X,FVector Y,double R,double Width,double A,double B,int32 N)
    {
        if(R<.1||Width<.055||B-A<.001)return;
        const double Inside=FMath::Max(.025,R-Width);
        auto Ray=[&](double T){return X*FMath::Cos(T)+Y*FMath::Sin(T);};
        FVector D=Ray(A);
        for(int32 J=1;J<=N;++J)
        {
            const FVector E=Ray(A+(B-A)*J/N);
            Quad(Ink,C+D*Inside,C+D*R,C+E*R,C+E*Inside);
            D=E;
        }
    }
    void Circle(EInk Ink,FVector C,double R,double Width,int32 N=32)
    {
        Arc(Ink,C,FVector::ForwardVector,FVector::RightVector,R,Width,0.,Tau,N);
    }
    void Ground(FVector P,double Radius,FVector Aim,bool Selected)
    {
        const FVector D=Forward(Aim),R=Side(D);
        for(double S:{1.,.62})
            Arc(Foot,P+Up*(1.08-S*.42),D*.84,R,Radius*S,Radius,0.,Tau,12);
        if(!Selected)return;
        const FVector C=P+Up*2.75;
        for(int32 I=0;I<4;++I)
        {
            const double A=I*Tau/4.;
            Arc(Honey,C,D,R,Radius+12.,3.15,A+.19,A+Tau/4.-.19,9);
            const FVector Out=D*FMath::Cos(A)+R*FMath::Sin(A);
            Tooth(Honey,C+Out*(Radius+5.),-Out,13.);
        }
    }
    void Destination(FVector P,FVector Delta,double Clock)
    {
        if(Delta.Size2D()<32.)return;
        const FVector C=P+Up*2.55,D=Forward(Delta),R=Side(D);
        const double Size=17.5+1.75*FMath::Cos(6.*Clock);
        for(double S:{-1.,1.})
        {
            Line(Tide,C+D*Size,C+R*(S*Size*.77),2.8);
            Line(Tide,C-D*Size,C+R*(S*Size*.77),2.8);
        }
        Tooth(Flint,C+D*5.,D,11.);
    }
    // A sector or corridor traces its outside edge in short chords. Where a
    // chord would cut across the curved face of a pier, trim just that span.
    double ClipSpan(FVector A,FVector B,FVector U,FVector V,float Pad)const
    {
        if(DelveGround::Clear(Origin,A+U,B+V,Pad,Plan))return 1.;
        double Lo=0.,Hi=1.;
        for(int32 I=0;I<5;++I)
        {
            const double Mid=.5*(Lo+Hi);
            if(DelveGround::Clear(Origin,A+U*Mid,B+V*Mid,Pad,Plan))Lo=Mid;
            else Hi=Mid;
        }
        return Lo;
    }
    bool Corridor(FVector P,FVector D,double Range,double W,double Width,FVector Feet)
    {
        constexpr float Shaft=FDelve::ArrowSize,Margin=Shaft+FDelve::HeroSize;
        const FVector End=P+D*Range,R=Side(D);
        const float Wall=DelveGround::WallTime(Origin,P,End,Shaft,Plan);
        const float Hit=DelveGround::BodyTime(P,End,Feet,Margin);
        const double Travel=Range*Unit(Wall);
        // Measure sideways from the actual flight line, including in narrow
        // gaps where the arrow clears a pier but the hero cannot follow it.
        const int32 N=1+int32(Travel/52.);
        FVector Last=P,L=P,H=P;
        for(int32 I=0;I<=N;++I)
        {
            const FVector C=P+D*(Travel*I/N);
            const FVector X=R*Margin;
            const FVector A=-X*Unit(DelveGround::WallTime(Origin,C,C-X,3,Plan));
            const FVector B=X*Unit(DelveGround::WallTime(Origin,C,C+X,3,Plan));
            if(I>0)
            {
                const double U=ClipSpan(Last,C,L,A,2.6f),V=ClipSpan(Last,C,H,B,2.6f);
                Quad(Wash,Last+L*U,C+A*U,C+B*V,Last+H*V);
                Line(Scarlet,Last+L*U,C+A*U,Width);
                Line(Scarlet,Last+H*V,C+B*V,Width);
            }
            Last=C;L=A;H=B;
        }
        for(double S:{-1.,1.})
        {
            const FVector A=P+R*(9.*S);
            Line(Scarlet,A,A+D*Travel,1.95);
        }
        for(int32 I=0;I<4;++I)
        {
            const double T=FMath::Frac(W+I*.25);
            if(T*Travel>25.)Tooth(Honey,P+D*(Travel*T)+Up*.11,D,20.);
        }
        return Hit<=1.f&&Hit<Wall;
    }

    // Both tolls originate in one spot. Draw only the annulus for the echo,
    // including on release. No wash or expanding shock over the safe core.
    void Band(FVector Source,double Inner,double Outer,double Progress,double Age=-1.)
    {
        const bool Released=Age>=0.;
        if(Age>.39||Inner<1.||Outer<=Inner)return;
        const double Fade=Released?Unit(1.-Age/.39):1.;
        const double W=Unit(Progress),Width=(2.8+2.1*W*W)*Fade;
        const double Front=Inner+(Outer-Inner)*(.035+.93*W);
        const FVector P=Source+Up*2.19;
        constexpr int32 Steps=72;
        FVector Last(1,0,0);
        double Limit=0.;
        for(int32 I=0;I<=Steps;++I)
        {
            const FVector D=Radial(Tau*I/Steps);
            const double Far=Outer*Unit(DelveGround::WallTime(Origin,P,P+D*Outer,2,Plan));
            if(I&&Limit>Inner&&Far>Inner)
            {
                const double Clip=ClipSpan(P,P,Last*Limit,D*Far,.12f);
                const double X=Limit*Clip,Y=Far*Clip;
                const double Edge=FMath::Min(X,Y);
                if(Edge>Inner+Width)
                {
                    const FVector InA=P+Last*Inner,InB=P+D*Inner;
                    const FVector OutA=P+Last*X,OutB=P+D*Y;
                    if(Released)
                    {
                        const double M=Inner+(.8-.72*Fade)*(Edge-Inner);
                        const FVector A=P+Last*M,B=P+D*M;
                        Quad(Iris,A,A+Last*Width*1.85,B+D*Width*1.85,B);
                        if(I%3==0)Chip(I%2?Honey:Flint,A,A+Up*(52.*Fade)+Last*(7.*Fade),3.2*Fade);
                    }
                    else
                    {
                        Quad(Wash,InA,OutA,OutB,InB);
                        Quad(Tide,InA,InA+Last*Width,InB+D*Width,InB);
                        Quad(Scarlet,OutA-Last*Width,OutA,OutB,OutB-D*Width);
                        if(Front<Edge-Width)
                        {
                            const FVector A=P+Last*Front+Up*.34,B=P+D*Front+Up*.34;
                            Quad(W>.81?Honey:Scarlet,A-Last*Width,A,B,B-D*Width);
                        }
                        if(I%6==0&&Y>Inner+46.)Tooth(Scarlet,InB+D*37.+Up*.53,D,17.);
                    }
                }
            }
            Last=D;Limit=Far;
        }
    }

    // The scarlet edge and its fill stop at exactly the same cover used by
    // Resolve. Advance only the inner tracer, never the outside boundary.
    bool Danger(const FDelveEnemy& E,FVector Feet)
    {
        if(E.Threat.IsNone()||E.Reach<1.f)return false;
        const double W=Unit(E.Warning),Range=E.Reach;
        if(E.Threat=="echo")
        {
            Band(E.Target,E.Inner,E.Reach,W);
            return FDelve::InField(Origin,E,Feet,Plan);
        }
        const bool Storm=E.Threat=="storm";
        const FVector Source=Storm?E.Target:E.Body->Feet;
        const FVector P=Source+Up*(1.54+.036*(E.Id%9));
        const FVector D=Forward(E.Aim),R=Side(D);
        const double Width=2.75+2.25*W*W;
        if(E.Threat=="arrow")return Corridor(P,D,Range,W,Width,Feet);
        const float Pad=Storm?2.f:3.f;
        const double A=Storm?UE_DOUBLE_PI:FMath::Clamp(double(E.HalfAngle),.5,180.)*Tau/360.;
        const bool Disc=A>UE_DOUBLE_PI-.001;
        const int32 N=Disc?34:8+int32(A*8.);
        const double Front=(Range-Width-1.)*(.17+.81*W);
        const FVector Edge=P+Up*.13,Sweep=P+Up*.29;
        FVector Last=D;
        double Limit=Range;
        for(int32 I=0;I<=N;++I)
        {
            const double T=A*(2.*I/N-1.);
            const FVector Dir=D*FMath::Cos(T)+R*FMath::Sin(T);
            const double Far=Range*Unit(DelveGround::WallTime(Origin,P,P+Dir*Range,Pad,Plan));
            if(I>0)
            {
                const double K=ClipSpan(P,P,Last*Limit,Dir*Far,.1f);
                const double X=Limit*K,Y=Far*K;
                Quad(Wash,P+Last*.025,P+Last*X,P+Dir*Y,P+Dir*.025);
                Quad(Scarlet,Edge+Last*(X-Width),Edge+Last*X,Edge+Dir*Y,Edge+Dir*(Y-Width));
                if(Front<FMath::Min(X,Y)-Width)
                {
                    const double Back=Front-1.75-1.52*W;
                    Quad(W>.82?Honey:Scarlet,Sweep+Last*Back,Sweep+Last*Front,Sweep+Dir*Front,Sweep+Dir*Back);
                }
            }
            if(!Disc&&(I==0||I==N))Line(Scarlet,P,P+Dir*Far,Width*.75);
            Last=Dir;Limit=Far;
        }
        const int32 Teeth=Disc?8:E.Threat=="lunge"?1:3;
        for(int32 I=0;I<Teeth;++I)
        {
            const double T=A*(2.*(I+.5)/Teeth-1.);
            const FVector Dir=D*FMath::Cos(T)+R*FMath::Sin(T);
            const FVector End=P+Up*.44+Dir*(Range-Width-2.);
            if(DelveGround::Clear(Origin,P,End,10,Plan))
                Tooth(W>.82?Honey:Scarlet,End,Dir,FMath::Min(Range*.17,11.+W*9.));
        }
        if(Storm)for(int32 I=0;I<4;++I)
        {
            const FVector Out=Radial(Tau*.25*I+.56*W);
            const FVector A0=P+Out*(Range*.31)+Up*.53;
            if(DelveGround::Clear(Origin,P,A0,3,Plan))Chip(Iris,A0,A0-Out*(.22*Range),1.45+W);
        }
        if(Storm)return FDelve::InField(Origin,E,Feet,Plan);
        const bool Overlap=FDelve::InArc(Source,E.Aim,Feet,FDelve::HeroSize,E.Reach,E.HalfAngle);
        return Overlap&&DelveGround::Clear(Origin,Source,Feet,Pad,Plan);
    }

    // The outer edge stays on the hero's collider. Bright inward beats show
    // overlap even if the hero's centre has already stepped outside a sector.
    void Footprint(FVector Feet,bool Overlap,double Warning,double Clock)
    {
        const double Pulse=.5+.5*FMath::Cos(Clock*14.);
        const FVector C=Feet+Up*3.33;
        Circle(Overlap?Flint:Tide,C,FDelve::HeroSize,Overlap?2.65+1.84*Pulse+Warning:1.85,28);
        if(!Overlap)return;
        for(int32 I=0;I<4;++I)
        {
            const double A=I*Tau/4.;
            Arc(Scarlet,C+Up*.19,FVector::ForwardVector,FVector::RightVector,
                FDelve::HeroSize-5.,1.5+2.32*Pulse,A-.36,A+.36,5);
        }
    }

    void Sight(const FDelveSight& Path,const FYardFighter& Hero)
    {
        const FVector Floor=Up*3.5,P=Hero.Feet+Floor;
        const FVector D=Forward(Path.Tip-Hero.Feet);
        const double Distance=FVector::Dist2D(Hero.Feet,Path.Tip);
        const bool Full=Hero.Draw>=1.f;
        // Reserve bright marks for body intersections. Use the same cold
        // hue as the movement cursor so a path never reads as enemy fire.
        const auto Ink=Full?Tide:Ripple;
        const double Width=1.85+1.1*Hero.Draw;
        for(double At=44.;At+2.<Distance;At+=60.)
            Line(Ink,P+D*At,P+D*FMath::Min(Distance,At+34.),Width);
        if(Distance>58.)Tooth(Ink,P+D*Distance,D,17.);
        for(int32 Index=0;Index<Path.Hits.Num();++Index)
        {
            const FVector Spot=Path.Hits[Index]+Floor+Up;
            const bool Shield=Path.Shield&&Index==Path.Hits.Num()-1;
            if(Shield)
            {
                const auto R=Side(D);
                Line(Honey,Spot-R*22.,Spot+R*22.,5.);
                for(double SideSign:{-1.,1.})
                    Line(Honey,Spot+R*22.*SideSign,Spot-D*11.+R*16.*SideSign,3.2);
            }
            else Circle(Full?Flint:Tide,Spot,12.,3.1,12);
        }
    }
    void Missile(const FYardShot& S,const FDelveView& V)
    {
        FVector P=S.Position;
        const FVector D=S.Velocity.GetSafeNormal(1.e-8,FVector::ForwardVector);
        const FVector R=Side(Forward(D)),Z=FVector::CrossProduct(D,R);
        const EInk Team=S.Owner==0?Tide:Scarlet;
        double Tail=FMath::Min(86.,S.Velocity.Size()*FMath::Min(.081f,S.Age));
        double Exposed=172.;
        // The simulation sweeps from the resident's centre. Reveal only
        // what has cleared the string or casting palm. Ease the transverse
        // offset away without moving the leading point ahead of that sweep.
        const auto& Motion=V.Game->Fighters[0].Action;
        const bool Shaft=S.Spell.IsNone();
        if(!S.Owner&&S.Distance<142.f&&S.Passed.IsEmpty()&&V.Game->Arms&&Motion.Fired&&
           (Shaft?(Motion.Kind=="light"||Motion.Kind=="heavy"):(Motion.Kind=="cast"&&Motion.Spell==S.Spell)))
        {
            const FVector Seat=V.Game->Arms->Socket(0,Shaft?"nock":"hand");
            const FVector Sideways=FVector::VectorPlaneProject(Seat-P,D);
            const double Blend=1.-FMath::SmoothStep(36.,142.,double(S.Distance));
            const FVector Start=P+Sideways*Blend;
            if(Sideways.SizeSquared()<71.*71.&&DelveGround::Clear(Origin,P,Start,2.,Plan)&&
               DelveGround::Clear(Origin,Seat,Start,2.,Plan))
            {
                Exposed=FVector::DotProduct(P-Seat,D);
                if(Exposed<=.5)
                {
                    if(!Shaft)Shine(Seat,Element(S.Spell,Team),3.);
                    return;
                }
                P=Start;
                Tail=FMath::Min(Tail,Exposed);
            }
        }
        if(Shaft)
        {
            const bool Bolt=S.Weapon=="crossbow"||S.Weapon=="bolt";
            const double H=YardForge::Length(Bolt?"bolt":"arrow");
            // The swept position is the leading end. Use the authored
            // half-length twice so the tip cannot pierce a wall early.
            const double Length=FMath::Min(2.*H,Exposed);
            const FVector Nock=P-D*Length,Tip=P;
            const double TrailLength=FMath::Min(Tail,FMath::Max(0.,FMath::Min(Exposed,double(S.Distance))-2.*H));

            const bool Piercing=S.Kind=="piercing",Breach=S.Kind=="breach";
            Chip(Team,Nock,Tip,Breach?3.12:2.12);
            Chip(Flint,Tip-D*FMath::Min(Length,Breach?18.:13.),Tip,Breach?6.:4.12);
            if(Piercing&&Length>=32.)
            {
                // The centre line continues through the first two targets.
                const double Strength=1.-.23*S.Passed.Num();
                Chip(Flint,Nock-D*TrailLength,Tip-D*12.,1.42*Strength);
                for(double A:{-1.,1.})
                    Chip(Team,Tip-D*32.+R*(A*7.*Strength),Tip-D*12.,1.54);
            }
            if(Breach&&Length>=18.)
                for(double A:{-1.,1.})
                    Chip(Honey,Tip-D*18.+R*(A*5.),Tip-D*12.,2.41);
            if(Length>=16.)for(double A:{-1.,1.})
                Quad(Team,Nock,Nock+R*(A*5.),Nock+D*10.+R*(A*3.5),Nock+D*16.);
            if(TrailLength>1.)Chip(Team,Nock-D*TrailLength,Nock,1.73);
            return;
        }
        const EInk Ink=Element(S.Spell,Team);
        const double Size=FMath::Clamp(double(S.Radius),6.,14.);
        Chip(Ink,P-D*FMath::Min(Exposed,Size+Tail*.74),P+D*Size,Size);
        Chip(Flint,P-D*FMath::Min(Exposed,Size*.67),P+D*(Size*1.33),Size*.59);
        // Hostile projectiles split into a forked tail. Friendly missiles
        // carry a single winding tracer with a blue-white spear point.
        const int32 Count=S.Owner==0?1:2;
        for(int32 I=0;I<Count;++I)
        {
            const double A=S.Owner==0?S.Age*14.:I*UE_DOUBLE_PI;
            const FVector Out=R*FMath::Cos(A)+Z*FMath::Sin(A);
            const FVector A0=P-D*(.38*Tail)+Out*(Size*1.41);
            Chip(Team,A0-D*(.59*Tail)+Out*Size,A0,2.21);
            Chip(Team,A0,P+Out*(Size*.71),2.79);
        }
        Shine(P,Ink,3.4);
    }

    // The scarlet edge still belongs to the posed enemy, independent of
    // the resident's optional sweep. Danger sectors use the simulation.
    void Ribbon(const FDelveView& V,const FDelveTrail& Path)
    {
        if(Path.Points.Num()<2)return;
        const bool Fang=Path.Weapon=="hound";
        const bool Point=Path.Weapon=="spear"||Path.Weapon=="ferryman";
        const EInk Dye=Scarlet;
        const double Blade=Fang?3.8:Point?6.:Path.Heavy?20.:13.;
        const double FlashWidth=Fang?1.5:Path.Heavy?3.7:2.42;
        for(int32 I=1;I<Path.Points.Num();++I)
        {
            const auto& A=Path.Points[I-1];
            const auto& B=Path.Points[I];
            const double Prev=Unit(1.-(V.Clock-A.At)/Path.Life);
            const double Now=Unit(1.-(V.Clock-B.At)/Path.Life);
            const double Travel=FVector::Distance(A.Tip,B.Tip);
            const double Power=Unit(Travel/(FMath::Max(.001f,B.At-A.At)*545.));
            if(Power<.08||Travel<.14)continue;
            const FVector Start=A.Tip-A.Axis*(Blade*Prev*Power);
            const FVector End=B.Tip-B.Axis*(Blade*Now*Power);
            const FVector U=A.Tip-A.Axis*(FlashWidth*Prev*Power);
            const FVector W=B.Tip-B.Axis*(FlashWidth*Now*Power);
            if(!DelveGround::Clear(Origin,Start,End,1,Plan))continue;
            Quad(Veil,A.Tip,B.Tip,End,Start);
            Quad(Dye,A.Tip,B.Tip,W,U);
            Chip(Now>.82&&!Fang?Flint:Dye,A.Tip,B.Tip,Power*Now*(Fang?1.12:Point?2.1:1.41));
        }
    }

    void Weapons(const FDelveView& V,const FYardFighter& Hero,TConstArrayView<FDelveJoints> Joints)
    {
        const auto Id=Hero.Weapon();
        const bool Fire=Id=="emberblade",Cold=Id=="froststaff";
        const EInk Colours[]={Fire?Wash:Veil,Fire?Honey:Cold?Iris:Tide,Fire?Honey:Cold?Tide:Ripple,Flint,Scarlet};
        Stroke.Draw(V,Hero,V.Trails,[&](FDelveSweep::ELayer Band,const FVector& A,
            const FVector& B,const FVector& C,const FVector& D)
        {
            Quad(Colours[Band],A,B,C,D);
        });
        if(V.Phase!=EDelvePhase::Fight){Opponents.Reset();return;}
        Opponents.SetNum(Joints.Num());
        for(const auto& E:V.Enemies)
        {
            if(!Joints.IsValidIndex(E.Id-1))continue;
            auto& Path=Opponents[E.Id-1];
            const auto& J=Joints[E.Id-1];
            if(!E.Body||E.Body->HP<=0||J.Held||E.Body->Creature=="archer")
            {
                Path.Points.Reset();
                continue;
            }
            Path.Sample(*E.Body,V.Clock,V.Centre,J.Handle,J.Tip,Plan);
            Ribbon(V,Path);
        }
    }

    void Dodge(const FDelvePulse& E,double Age,const FDelveRoll& Roll)
    {
        if(Roll.Serial!=E.Serial)return;
        const FVector D=Forward(E.Direction),R=Side(D);
        // Toe sheds grit, shoulder brushes across the flags, opposite
        // boot takes the weight. Keep the tuck and red warnings exposed.
        for(int32 I=0;I<Roll.Count;++I)
        {
            const bool Shoulder=I==1;
            const double T=(Age-Roll.Beats[I]*FDelveStride::EvadeTime)/(Shoulder?.24:.19);
            if(T<0.||T>=1.)continue;
            const double F=FMath::Square(1.-T),Size=Shoulder?1.23:I==0?.73:1.;
            const FVector Base=Roll.At[I]+Up*1.9+R*(I==0?-8.:I==1?-4.:9.);
            for(double S:{-1.,1.})
            {
                const FVector Skid=Base+R*(S*(8.+T*17.));
                const double Sweep=Size*(13.+T*53.);
                const FVector End=Skid-D*Sweep+R*(S*9.)+Up*(8.*T);
                Chip(Veil,Skid+D*7.,End,Size*F*6.);
                Chip(Ripple,Skid,End,Size*F*1.35);
                for(int32 J=0;J<3;++J)
                {
                    const double Seed=4.57*J+2.19*I+S;
                    const FVector Kick=R*(S*(18.+11.*J))-D*(27.+18.*FMath::Sin(Seed));
                    const FVector Grit=Base+R*(S*10.)+Kick*(T*Size)+
                        Up*((8.+5.*FMath::Cos(Seed))*4.*T*(1.-T));
                    Chip(J==0?Honey:Ripple,Grit,Grit-Kick*(F*.27),Size*F*(J==0?.86:1.44));
                }
            }
        }
    }
    void Cast(const FDelvePulse& E,double Age)
    {
        if(Age>.38)return;
        const double T=Age/.38,F=1.-T;
        const EInk Ink=Element(E.Type,E.Actor==0?Tide:Scarlet);
        const FVector C=E.At+Up*(36.+T*92.)+Forward(E.Direction)*(26.*T);
        for(int32 I=0;I<3;++I)
        {
            const double A=Tau*I/3.+T*3.4;
            Arc(Ink,C,FVector::ForwardVector,FVector::RightVector,12.+44.*F,3.*F,A,A+1.21,7);
            const FVector P=C+Radial(A+1.21)*(12.+44.*F);
            Chip(Flint,P,P+Up*(17.*F),1.6*F);
        }
        Shine(C,Ink,F*4.);
    }

    void Wave(const FDelvePulse& E,double Age)
    {
        if(E.Type=="echo"){Band(E.At,E.Inner,E.Reach,1.,Age);return;}
        const bool Bell=E.Kind=="ring";
        const double T=Age/(Bell?.79:.49);
        if(T>=1.||E.Reach<1.f)return;
        const double Fade=Unit((1.-T)*1.65),R=E.Reach*(1.-(1.-T)*(1.-T));
        const FVector P=E.At+Up*3.8;
        const EInk Ink=Bell?Honey:Element(E.Type,E.Actor==0?Tide:Scarlet);
        if(Bell||Plan==0)Circle(Ink,P,R,(Bell?4.:6.)*Fade,40);
        else
        {
            const double Inner=FMath::Max(.025,R-6.*Fade);
            FVector D=Radial(0.);
            bool Visible=DelveGround::Clear(Origin,P,P+D*R,2,Plan);
            for(int32 J=1;J<=40;++J)
            {
                const FVector Next=Radial(Tau*J/40.);
                const bool Clear=DelveGround::Clear(Origin,P,P+Next*R,2,Plan);
                if(Clear&&Visible)Quad(Ink,P+D*Inner,P+D*R,P+Next*R,P+Next*Inner);
                D=Next;
                Visible=Clear;
            }
        }
        if(Bell)
        {
            Circle(Honey,P+Up*(4.+T*21.),R*.82,1.43*Fade);
            Circle(Flint,P+Up*(7.+T*37.),R*.66,1.06*Fade);
        }
        for(int32 J=0;J<(Bell?12:17);++J)
        {
            const double A=Tau*J/(Bell?12.:17.)+E.Serial*.15;
            const FVector D=Radial(A);
            const double H=(Bell?17.:53.)*(.73+.28*FMath::Sin(31.7*J))*Fade;
            const FVector Start=P+D*R;
            if(!Bell&&Plan!=0&&!DelveGround::Clear(Origin,P,Start,2,Plan))continue;
            Chip(J%3?Ink:Flint,Start,Start+Up*H-D*(H*.35),Fade*(Bell?1.75:3.44));
        }
        Shine(P+Up*35.,Ink,6.34*Fade*Fade);
    }


    void Vital(const FDelvePulse& E,double Age)
    {
        if(Age>=.66)return;
        const double T=Age/.66,F=Unit((1.-T)*2.8);
        const FVector C=E.At+Up*(169.*T-75.);
        const double R=62.-T*13.;
        for(int32 I=0;I<3;++I)
        {
            const double A=I*Tau/3.+T*2.72;
            Arc(Mint,C,FVector::ForwardVector,FVector::RightVector,R,3.57*F,A,A+1.56,9);
            const FVector P=C+Radial(A+1.56)*R;
            Chip(Mint,P-Up*17.,P+Up*17.,3.1*F);
            Chip(Flint,P-Radial(A)*11.,P+Radial(A)*11.,2.2*F);
        }
        Shine(C,Mint,3.2*F);
    }
    // On the leading heavy hit throw a short fan of chips along the
    // incoming edge. Save the direction at contact, before the two hands
    // carry the blade down or draw it back from a board.
    void Shavings(const FDelveView& V,const FYardFighter& Hero)
    {
        const int32 Lead=V.Footwork.LeadPulse;
        const bool Heavy=Hero.Action.Kind=="heavy";
        if(V.Trails<2||Lead==INDEX_NONE||(!Heavy&&Hero.Action.Kind!="light")||!Hero.Action.Fired)
        {
            ShardSerial=INDEX_NONE;
            return;
        }
        const auto* E=V.Pulses.FindByPredicate([Lead](const FDelvePulse& P){return P.Serial==Lead;});
        if(!E||E->Actor||E->Target<=0||!E->CatchPoint.IsSet()||
           (E->Kind!="hit"&&E->Kind!="crit"&&E->Kind!="guard"))return;
        // The edge of a quick counter has a shorter fan than a cleave.
        // Use its measured velocity without adding light to normal jabs.
        if(!Heavy&&E->Kind!="crit")return;
        const double Age=double(V.Clock)-E->Time;
        if(Age<0.||Age>=.168)return;
        const auto P=E->CatchPoint.GetValue();
        if(ShardSerial!=Lead||ShardTime!=E->Time)
        {
            ShardSerial=Lead;
            ShardTime=E->Time;
            ShardVelocity=Age<.061?Stroke.VelocityAt(P):FVector::ZeroVector;
        }
        const double Force=FMath::SmoothStep(82.,680.,ShardVelocity.Size());
        if(Force<.04)return;
        const auto Axis=ShardVelocity.GetSafeNormal();
        const auto Tangent=FVector::CrossProduct(Axis,FMath::Abs(Axis.Z)<.92?Up:Forward(E->Direction)).GetSafeNormal();
        const auto Away=FVector::CrossProduct(Tangent,Axis);
        const bool Stop=E->Kind=="guard";
        const auto Push=Forward(E->Direction)*(Stop?-.51:.32);
        const auto Ink=Stop?Tide:Element(E->Type,Honey);
        for(int32 I=0;I<(Heavy?7:5);++I)
        {
            const double A=I*2.39996+Lead*1.17;
            const double H=.5+.5*FMath::Sin(I*8.13+Lead*.45);
            const double Life=(Heavy?1.:.81)*(.094+.074*H);
            if(Age>=Life)continue;
            const double Fade=Force*(1.-FMath::Square(Age/Life));
            const auto Spray=Tangent*FMath::Cos(A)+Away*FMath::Sin(A);
            // Part of a downward burst skims off the armour. Let the
            // hotter fragments clear the silhouette before they cool.
            const double Lift=.24+FMath::Max(0.,-Axis.Z)*(I%2?.91:.28);
            const auto D=(Axis*.84+Spray*(.56+.67*H)+Push+Up*Lift).GetSafeNormal();
            const auto Speed=D*((802.+H*322.)*(.55+.45*Force)*(Heavy?1.:.89));
            // A bright sliver at first contact separates into individual
            // sparks. Let the initial glint travel with the head of each chip.
            const double T=Age+.043;
            auto At=[&](double U){return P+Speed*U-Up*(490.*U*U);};
            const auto Head=At(T),Tail=At(FMath::Max(0.,T-(.041+.027*H)*Fade));
            if(Head.Z<Origin.Z+3.||!DelveGround::Clear(Origin,P,Head,3.f,Plan))continue;
            Chip(Ink,Tail,FMath::Lerp(Tail,Head,.84),3.9*Fade);
            Chip(Flint,FMath::Lerp(Tail,Head,.51),Head,2.2*Fade);
        }
    }

    void Clash(const FDelvePulse& E,double Age)
    {
        const bool Parry=E.Kind=="parry",Stop=E.Kind=="guard",Break=E.Kind=="break";
        const bool Crit=E.Kind=="crit",Kill=E.Kind=="kill",Iron=E.Kind=="iron";
        const bool Strong=Parry||Crit||Break;
        // The first flash holds through hit pause. Leave the rim and
        // the travelling sparks visible as the point comes back out.
        const bool Fleck=Crit&&E.SecondaryMelee;
        const bool Blade=Crit&&E.Actor==0&&(E.CatchPoint.IsSet()||Fleck);
        const double Glare=Parry?1.-FMath::SmoothStep(.019,.114,Age):
            Blade?1.-FMath::SmoothStep(.023,.149,Age):1.;
        const double T=Age/(Strong?.44:Kill?.53:Iron?.37:.32);
        if(T>=1.)return;
        const double F=Unit((1.-T)*1.49),Burst=Unit(1.-T*2.2);
        const FVector P=E.CatchPoint.IsSet()?E.CatchPoint.GetValue():E.At;
        const FVector D=Forward(E.Direction),R=Side(D);
        const EInk Ink=Parry?Tide:Stop?Flint:Break?Scarlet:Crit||Iron?Honey:
            Element(E.Type,E.Actor==0?Honey:Scarlet);
        if(E.Kind=="evade")
        {
            for(int32 I=0;I<3;++I)
            {
                const FVector C=P+R*((I-1)*24.)+Up*(I*12.-16.);
                Chip(Tide,C-D*(62.-T*48.),C+D*(T*53.),F*1.44);
            }
            return;
        }
        if(Stop||Parry||Break)
        {
            const double Radius=(Parry?36.:29.)+T*(Break?48.:12.);
            const FVector X=D*.51+Up*.86;
            // The shield turns up into the down-looking camera. Broken
            // guards separate along the same eight seams as the intact ring.
            for(int32 J=0;J<8;++J)
            {
                const double A=Tau*J/8.+T*.38;
                const FVector Drift=Break?(X*FMath::Cos(A)+R*FMath::Sin(A))*(J%2?22.*T:4.*T):FVector::ZeroVector;
                Arc(Ink,P+Drift,R,X,Radius,4.*F,A,A+(Break?.44:.716),4);
            }
            if(Parry&&Glare>.02)Arc(Flint,P,R,X,Radius+8.,1.9*F*Glare,0.,Tau,32);
        }
        if((Crit||Parry||Break)&&Glare>.02)
        {
            const FVector Wing=(R+Up*.71).GetSafeNormal(),Cut=(D-Up*.39).GetSafeNormal();
            const FVector C=P+Up*(Crit&&!Blade?34.:0.);
            const double Span=Glare*(Fleck?48.*F:Blade?65.*F:Crit?110.*F:70.*Burst);
            Chip(Flint,C-Wing*Span,C+Wing*Span,F*Glare*5.45);
            Chip(Ink,C-Cut*(.85*Span),C+Cut*(.85*Span),F*Glare*4.12);
            if(Crit&&!Fleck)for(double S:{-1.,1.})
            {
                const FVector Ray=(R*S+Up*.26).GetSafeNormal();
                Chip(Honey,C+Ray*28.,C+Ray*(28.+Span*.61),F*Glare*4.94);
            }
        }
        // Deterministic ballistic flecks. The same time is visible on a
        // paused game or scrub. Gravity also turns their tapered tails.
        const int32 N=Fleck?9:Strong?17:Kill?13:Iron?5:8;
        for(int32 I=0;I<N;++I)
        {
            const double A=2.39996*I+E.Serial*1.41;
            const double H=.5+.5*FMath::Sin(9.27*I+.11*E.Serial);
            const double Speed=(Strong?367.:251.)*(.52+H*.63);
            const FVector Velocity=(Radial(A)+Up*(.32+H*.67)+D*(Stop||Parry?-.54:.21))*Speed;
            const FVector Tip=P+Radial(A)*17.+Velocity*Age-Up*(490.*Age*Age);
            if(Tip.Z<Origin.Z+2.)continue;
            const FVector Tail=Tip-(Velocity-Up*(980.*Age))*(F*(Strong?.076:.052));
            Chip(I%3?Ink:Flint,Tail,Tip,F*(Strong?2.71:2.03)*(Parry?.52+.48*Glare:1.));
        }
        if(!Iron&&!Stop&&!Parry&&!Break)
        {
            const EInk Magic=Element(E.Type,Foot);
            if(Magic==Iris)
            {
                FVector Last=P+Up*217.;
                for(int32 I=1;I<=7;++I)
                {
                    const double S=I==7?0.:FMath::Sin(E.Serial+I*4.11)*22.;
                    const FVector Next=P+Up*((7-I)*31.)+R*S+D*(S*.43);
                    Chip(Iris,Last,Next,4.68*F);
                    Chip(Flint,Last+D*2.,Next+D*2.,1.64*Burst);
                    Last=Next;
                }
            }
            else if(Magic==Tide||Magic==Honey)
            {
                for(int32 I=0;I<7;++I)
                {
                    const FVector Dir=Radial(Tau*I/7.+E.Serial);
                    const FVector A=P+Dir*(17.+T*44.)+Up*(T*24.-17.);
                    if(Magic==Tide)
                        Chip(Tide,A,A+Dir*(36.*F)+Up*(F*(I%2?25.:52.)),4.33*F);
                    else
                    {
                        const FVector B=A+Up*25.+Side(Dir)*(8.*F);
                        Chip(Scarlet,A,B,4.1*F);
                        Chip(Honey,B,B+Up*(29.*F)-Side(Dir)*(11.*F),2.78*F);
                    }
                }
            }
        }
        Shine(P,Ink,(Strong?8.3:Iron?1.4:4.5)*F*F);
    }

    void Wake(const FYardFighter& Body,double Clock)
    {
        if(Body.Speed<32.f)return;
        const auto Local=Body.Feet-Origin;
        const int32 SideIndex=Local.Y<0?0:1;
        const double Bank=DelveWater::Radius-FVector::Dist2D(Local,DelveWater::Axis(Local,SideIndex));
        if(Bank<6.)return;
        const FVector D=Forward(Body.Velocity),R=Side(D);
        const FVector C=Body.Feet+Up*1.44;
        for(int32 J=0;J<2;++J)
        {
            const double Phase=FMath::Frac(Clock*2.37+J*.5);
            const double Rad=FMath::Min(Bank,7.+42.*Phase);
            Arc(Ripple,C,D,R,Rad,2.5*(1.-Phase),1.21,5.07,9);
        }
    }

    void Rills(const FDelveView& V)
    {
        using namespace DelveWater;
        const double Clock=V.Clock;
        for(int32 I=0;I<2;++I)
        {
            const double Y=Lane(I);
            // Broken reflections run down the channel even at rest. They
            // are deliberately dimmer than a charged edge or a warning.
            for(int32 J=0;J<26;++J)
            {
                const double T=FMath::Frac(.54*Clock+J*.389+I*.32);
                const double X=From+24.+J*48.-(T-.5)*28.;
                const double A=J*2.4+I*3.32;
                const FVector Mid=Origin+FVector(X,Y+32.*FMath::Sin(A+T*.52),.94);
                const double Length=(9.+5.*FMath::Sin(Clock+A))*FMath::Sin(T*UE_DOUBLE_PI);
                const double Spin=FMath::Cos(A+T);
                const FVector Wing(Length*Spin*.84,Length,0.);
                Line(Ripple,Mid-Wing,Mid+Wing,.5+Length*.067);
                Line(Ripple,Mid-Wing*.58-FVector(4.,0.,0.),Mid+Wing*.39-FVector(4.,0.,0.),.8);
            }
            for(const auto& C:V.Currents)if(C.Live[I])
            {
                const double Age=Clock-C.Start;
                const double Decay=Unit((Lifetime-Age)*3.);
                const double Start=C.Entry[I].X;
                const double Span=FMath::Max(0.,Age)*Speed;
                const double Low=FMath::Max(From-Radius,Start-Span);
                const double High=FMath::Min(To+Radius,Start+Span);
                if(High<=Low)continue;
                // Fixed world knots. Only the ends extend when the front advances.
                // Prior segments flicker in place instead of stretching and popping.
                if(Decay<.02)continue;
                constexpr double Pitch=21.;
                const int32 First=FMath::FloorToInt(Low/Pitch)+1;
                const int32 End=FMath::CeilToInt(High/Pitch);
                FVector Last=Origin;
                for(int32 J=First-1;J<=End;++J)
                {
                    const double X=J<First?Low:J==End?High:J*Pitch;
                    const double R=Width(X)*.95;
                    const double Wave=.32*FMath::Sin(.024*X+11.*Age)+
                        .29*FMath::Cos(.194*X-24.*Age)+.18*FMath::Sin(.341*X+6.*Age);
                    const FVector P=Origin+FVector(X,Y+R*Wave,2.15+3.*FMath::Abs(Wave));
                    if(J>=First)
                    {
                        const double Charge=.5+.5*FMath::Sin(.063*X+18.*Age);
                        const double Size=Decay*(.66+.34*Charge);
                        Line(Iris,Last,P,4.46*Size);
                        if(Charge>.24)Line(Flint,Last+Up*.8,P+Up*.8,1.78*Size);
                        if(FMath::Abs(J)%4==2)
                        {
                            const double Sign=Wave>0.?-1.:1.;
                            const double BX=FMath::Clamp(X+(X<Start?35.:-35.),Low,High);
                            const FVector Fork=Origin+FVector(BX,Y+Sign*.94*Width(BX),2.09);
                            const auto Knot=FMath::Lerp(P,Fork,.41)+FVector(0.,Sign*9.,3.*Charge);
                            Line(Iris,P,Knot,3.3*Size);
                            Line(Iris,Knot,Fork,2.4*Size);
                            Chip(Flint,Knot,Knot+FVector(-6.,3.*Sign,6.+28.*Charge),2.02*Size);
                        }
                    }
                    Last=P;
                }
                for(const double Tip:{Low,High})
                {
                    const double Half=Width(Tip);
                    if(Half<2.)continue;
                    const double Dir=Tip<Start?1.:-1.;
                    const FVector Point=Origin+FVector(Tip,Y,3.1);
                    for(double S:{-1.,1.})
                    {
                        const double Back=FMath::Clamp(Tip+Dir*(29.+S*12.),Low,High);
                        const FVector Fringe=Origin+FVector(Back,Y+.86*S*Width(Back),4.08);
                        const auto Crook=FMath::Lerp(Point,Fringe,.36)+FVector(0,S*8.,3.);
                        Line(Flint,Point,Crook,3.9*Decay);
                        Line(Iris,Crook,Fringe,3.6*Decay);
                        Chip(Flint,Crook,Crook+Up*(19.+S*9.),2.6*Decay);
                    }
                    Shine(Point+Up*25.,Iris,9.*Decay);
                }
            }
        }
        Wake(V.Game->Fighters[0],Clock);
        for(const auto& E:V.Enemies)if(E.Body&&E.Body->HP>0.f)Wake(*E.Body,Clock);
    }

    void Smoulder(const FDelveEnemy& E,const FDelveJoints& J,double Clock,float Time)
    {
        const double Heat=Unit(Time*4.2);
        const FVector Drag=-E.Body->Velocity*.135;
        for(int32 I=0;I<9;++I)
        {
            // A handful of small tongues continually detach and rise.
            // Track the actual joints as they turn, recoil and stride.
            const double Seed=I*2.418+E.Id*1.977;
            const double Age=FMath::Frac(Clock*(1.84+.23*FMath::Cos(Seed))+Seed*.37);
            const double Life=Heat*FMath::Sin(Age*UE_DOUBLE_PI);
            const FVector Joint=I==0?J.Left:I==1?J.Right:I==2?J.Head:J.Chest;
            const auto Sideways=Side(E.Body->Facing());
            const auto Root=Joint+Radial(Seed)*(I<=2?12.:22.)+Drag*Age+
                Up*(2.+28.*Age)+Sideways*(FMath::Sin(17.*Clock+Seed)*3.4);
            const auto Flick=Root+Up*(28.*Life)+Drag*(Age*.28)+Sideways*(6.*FMath::Cos(21.*Clock+I));
            Chip(Scarlet,Root-Up*3.,Flick,6.35*Life);
            Chip(Honey,Root-Up*3.4,FMath::Lerp(Root,Flick,.66),4.13*Life);
            if(I%2==0)Chip(Honey,Flick+Up*(22.*Age),Flick+Up*(22.*Age+7.),1.67*Life);
        }
        Shine(J.Chest+Up*21.,Honey,Heat*(2.1+.71*FMath::Sin(Clock*24.+E.Id)));
    }

    void Flare(const FDelvePulse& E,double Age)
    {
        // The bright core stays at the consumed brand. Cinders travel
        // only down the two clear paths used by the combat simulation.
        const bool Path=E.Kind=="cinder";
        const double Life=Path?.32:.36;
        if(Age>=Life)return;
        const double T=Unit(Age/Life),Fade=1.-T;
        const double Fuel=.41+.59*Unit(E.Amount/20.);
        if(Path)
        {
            const FVector Delta=E.Direction*E.Reach;
            const auto Across=Side(E.Direction.GetSafeNormal2D());
            // Lift the filament over an intervening hound. Both ends stay
            // on the bodies that received the blow, even during hit stop.
            const double Height=FMath::Clamp(Delta.Size2D()*.43,68.,105.);
            const double Curl=E.Serial%2?23.:-23.;
            auto At=[&](double U)
            {
                const double Bend=4.*U*(1.-U);
                return E.At+Delta*U+Up*(Bend*Height)+
                    Across*(Bend*(Curl+3.*FMath::Sin(E.Serial+T*6.+U*7.)));
            };
            for(int32 I=0;I<9;++I)
            {
                const double Tail=T*T*.92;
                const double U=Tail+(1.-Tail)*I/9.;
                const double V=Tail+(1.-Tail)*(I+1)/9.;
                Chip(Scarlet,At(U),At(V),5.2*Fade*Fuel);
                Chip(Honey,At(U),At(V),3.2*Fade*Fuel);
                if(!(I%2))
                {
                    const auto Root=At(U)+Up*(28.*T)+Across*(T*21.*FMath::Cos(I*2.));
                    Chip(Honey,Root,Root+Up*6.,1.63*Fade);
                }
            }
            return;
        }
        Shine(E.At,Honey,5.4*Fade*Fade*Fuel);
        for(int32 I=0;I<16;++I)
        {
            const double Seed=I*2.39996+E.Serial*.351;
            const FVector Along=Radial(Seed);
            const double Range=39.+23.*FMath::Cos(Seed*7.);
            const FVector Velocity=Along*Range+Up*(42.+40.*FMath::Sin(Seed*4.));
            const FVector Tip=E.At+Velocity*(1.-Fade*Fade)-Up*(31.*T*T);
            const FVector Root=Tip-Velocity*(.34*Fade);
            Chip(Scarlet,Root,Tip,5.2*Fade*Fuel);
            Chip(Honey,Root,Tip,3.6*Fade*Fuel);
        }
    }

    void Rime(const FDelveEnemy& E,const FDelveJoints& J,double Clock)
    {
        const auto F=E.Body->Facing();
        const auto R=Side(F);
        const double T=Unit((.9-E.Frozen)*8.);
        const double Strength=(.51+.49*T)*(.75+.25*Unit(E.Frozen*7.));
        // Angled facets grow out of the held joints. The camera can see
        // the glazed face, fingers and weapon through the translucent planes.
        for(int32 I=0;I<14;++I)
        {
            const double Seed=2.40*I+1.62*E.Id;
            const double Radius=I<6?22.:13.;
            const FVector Anchor=I<6?J.Chest:I<10?J.Head:I<12?J.Left:J.Right;
            const auto Angle=Radial(Seed);
            const auto Base=Anchor+Angle*Radius*.68;
            const auto Crest=Base+Angle*(Radius*Strength)+Up*(18.+11.*FMath::Sin(Seed))*Strength;
            const auto Edge=Side(Angle)*(.53*Radius);
            Quad(Veil,Base-Edge,Crest,Base+Edge,Base-Up*17.);
            Chip(Tide,Base,Crest,1.9*Strength);
            if(FMath::Sin(Clock*19.+Seed)>.56)Chip(Flint,Crest-Edge*.51,Crest+Edge*.34,1.37);
        }
        const auto Floor=E.Body->Feet+Up*2.56;
        for(int32 I=0;I<10;++I)
        {
            const auto Out=F*FMath::Cos(Tau*I/10.)+R*FMath::Sin(Tau*I/10.);
            const auto Root=Floor+Out*(.68*E.Radius);
            const auto Tip=Root+(Up*(22.+9.*FMath::Cos(3.*I))+Out*13.)*Strength;
            Chip(Veil,Root,Tip,12.*Strength);
            Chip(Tide,Root+Out*3.,Tip,2.22*Strength);
        }
        Shine(J.Chest+Up*34.,Tide,5.5+5.4*(1.-T));
    }

    void Splinters(const FDelvePulse& E,double Age)
    {
        const bool Blow=E.Kind=="shatter";
        const double Life=Blow?.475:.34;
        if(Age>=Life)return;
        const double F=1.-Age/Life;
        const double Force=Blow?1.:.49;
        for(int32 I=0;I<(Blow?22:12);++I)
        {
            const double A=I*2.388+E.Serial;
            const FVector D=Radial(A);
            const double Lift=Force*(103.+151.*FMath::Cos(A*3.31));
            const auto P=E.At+D*(13.+Force*Age*(215.+82.*FMath::Sin(I*5.2)))+
                Up*((Lift-490.*Age)*Age+30.*FMath::Sin(A*2.91));
            if(P.Z<Origin.Z+8.)continue;
            const auto Spike=(D*FMath::Cos(23.*Age+A)+Up*FMath::Sin(23.*Age+A))*12.*F;
            Chip(I%3==2?Flint:Tide,P-Spike,P+Spike,F*(I%3==2?1.61:3.01));
        }
        Shine(E.At,Tide,Force*F*F*13.);
    }

    void Draw(const FDelveView& V,TConstArrayView<FDelveJoints> Joints)
    {
        Plan=V.Room.Layout;
        Begin(V.Centre);
        const auto& Hero=V.Game->Fighters[0];
        const bool Active=V.Phase==EDelvePhase::Fight;
        double Warning=-1.;
        Ground(Hero.Feet,38.,Hero.Facing(),false);
        for(const auto& E:V.Enemies)
        {
            if(!E.Body||E.Body->HP<=0.f)continue;
            Ground(E.Body->Feet,E.Radius,E.Body->Facing(),Active&&E.Id==V.Focus);
            if(Active&&Danger(E,Hero.Feet))Warning=FMath::Max(Warning,Unit(E.Warning));
        }
        if(Active)Footprint(Hero.Feet,Warning>=0.,Warning,V.Clock);
        if(Active)for(const auto& Path:V.Sights)Sight(Path,Hero);
        Weapons(V,Hero,Joints);
        if(Active&&V.Moving)Destination(V.Destination,V.Destination-Hero.Feet,V.Clock);
        for(const auto& S:V.Game->Shots)Missile(S,V);
        Rills(V);
        if(Active)for(const auto& E:V.Enemies)
        {
            if(!E.Body||E.Body->HP<=0||!Joints.IsValidIndex(E.Id-1))continue;
            const auto& J=Joints[E.Id-1];
            if(E.Frozen>0)Rime(E,J,V.Clock);
            else if(const float Burn=E.Body->Effects.FindRef("burn");Burn>0)
                Smoulder(E,J,V.Clock,Burn);
        }
        // Reserve the beginning of each section for live hazards and weapons
        // before adding ornamental sparks from the most recent contacts.
        for(int32 Pass=0;Pass<2;++Pass)for(int32 I=V.Pulses.Num()-1;I>=0;--I)
        {
            const auto& E=V.Pulses[I];
            const double Age=double(V.Clock)-E.Time;
            if(Age<0.||Age>.8)continue;
            const FName K=E.Kind;
            if(Pass==0)
            {
                if(K=="dodge")Dodge(E,Age,V.Roll);
                else if(K=="landing"||K=="ring")Wave(E,Age);
                else if(K=="thaw"||K=="shatter")Splinters(E,Age);
                else if(K=="flare"||K=="cinder")Flare(E,Age);
                else if(K=="arc"&&Age<.26)
                {
                    const double F=1.-Age/.26;
                    const auto P=E.At+Up*1.88;
                    Circle(Iris,P,49.-42.*F,4.3*F,21);
                    for(int32 J=0;J<4;++J)
                    {
                        const auto Base=P+Radial(1.57*J+E.Serial)*37.;
                        Chip(Flint,Base,Base+Up*(68.*F),3.33*F);
                    }
                    Shine(P+Up*29.,Iris,3.7*F);
                }
                else if(K=="cast")Cast(E,Age);
            }
            else if(K=="heal")Vital(E,Age);
            else if(K=="hit"||K=="crit"||K=="parry"||K=="guard"||K=="break"||
                    K=="kill"||K=="evade"||K=="iron")Clash(E,Age);
        }
        Shavings(V,Hero);
    }
};
}

struct FDelveBatch
{
    TWeakObjectPtr<UProceduralMeshComponent> Mesh;
    TWeakObjectPtr<UPointLightComponent> Lights[2];
    RegiaDelveFX::FBrush Brush;
    FDelveSurface Surface;

    void Create(APassers& Cast,FVector Centre)
    {
        using namespace RegiaDelveFX;
        auto* M=NewObject<UProceduralMeshComponent>(&Cast,NAME_None,RF_Transient);
        Mesh=M;
        M->SetMobility(EComponentMobility::Movable);
        M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        M->SetCanEverAffectNavigation(false);
        M->SetGenerateOverlapEvents(false);
        M->SetCastShadow(false);
        M->SetWorldLocation(Centre);
        auto* Shell=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Minerals/M_Stone_Glow_Shell.M_Stone_Glow_Shell"));
        auto* Glass=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Minerals/M_Stone_Shell_Glass.M_Stone_Shell_Glass"));
        const TArray<FVector> Normals;
        const TArray<FVector2D> UV;
        const TArray<FColor> Colours;
        const TArray<FProcMeshTangent> Tangents;
        TArray<int32> Faces;
        for(int32 I=0;I<Inks;++I)
        {
            const auto& Ink=Paint[I];
            Faces.Reset();
            Faces.Reserve(Ink.Quads*6);
            for(int32 J=0;J<Ink.Quads*4;J+=4)Faces.Append({J,J+1,J+2,J+2,J+3,J});
            auto& Points=Brush.Vertices[I];
            Points.SetNumZeroed(Ink.Quads*4);
            M->CreateMeshSection(I,Points,Faces,Normals,UV,Colours,Tangents,false);
            M->SetMeshSectionVisible(I,false);
            if(auto* Source=Ink.Power>0.f?Shell:Glass)
            {
                auto* Mat=UMaterialInstanceDynamic::Create(Source,M);
                Mat->SetVectorParameterValue(TEXT("Pigment"),Ink.Dye);
                Mat->SetScalarParameterValue(TEXT("Roughness"),.89f);
                if(Ink.Power>0.f)Mat->SetVectorParameterValue(TEXT("Glow"),Ink.Dye*Ink.Power);
                else Mat->SetScalarParameterValue(TEXT("Clarity"),Ink.Opacity);
                M->SetMaterial(I,Mat);
            }
        }
        Surface.Create(*M,Inks,Glass);
        M->RegisterComponent();
        for(auto& Light:Lights)
        {
            auto* L=NewObject<UPointLightComponent>(&Cast,NAME_None,RF_Transient);
            Light=L;
            L->SetMobility(EComponentMobility::Movable);
            L->SetIntensityUnits(ELightUnits::Candelas);
            L->SetCastShadows(false);
            L->SetAttenuationRadius(206.f);
            L->SetSourceRadius(18.f);
            L->SetIndirectLightingIntensity(0.f);
            L->SetVolumetricScatteringIntensity(0.f);
            L->SetVisibility(false);
            L->RegisterComponent();
        }
    }

    void Upload(UProceduralMeshComponent& M)
    {
        using namespace RegiaDelveFX;
        const TArray<FVector> Normals;
        const TArray<FVector2D> UV;
        const TArray<FColor> Colours;
        const TArray<FProcMeshTangent> Tangents;
        if(!M.GetComponentLocation().Equals(Brush.Origin,.01))M.SetWorldLocation(Brush.Origin);
        for(int32 I=0;I<Inks;++I)
        {
            auto& Points=Brush.Vertices[I];
            const bool Show=!Points.IsEmpty()&&M.GetMaterial(I)!=nullptr;
            if(M.IsMeshSectionVisible(I)!=Show)M.SetMeshSectionVisible(I,Show);
            if(!Show)continue;
            Points.SetNumZeroed(Paint[I].Quads*4,EAllowShrinking::No);
            M.UpdateMeshSection(I,Points,Normals,UV,Colours,Tangents);
        }
        for(int32 I=0;I<2;++I)if(auto* L=Lights[I].Get())
        {
            const auto& F=Brush.Flash[I];
            if(F.Power>0.f)
            {
                L->SetWorldLocation(F.At);
                L->SetLightColor(Paint[F.Ink].Dye,false);
                L->SetIntensity(F.Power);
            }
            if(L->IsVisible()!=(F.Power>0.f))L->SetVisibility(F.Power>0.f);
        }
    }
};

void FDelveFX::Update(APassers& Cast,const FDelveView& V,TConstArrayView<FDelveJoints> Joints)
{
    if(!V.Game||GUsingNullRHI){Release();return;}
    if(!Batch||!Batch->Mesh.IsValid()||Batch->Mesh->GetOwner()!=&Cast)
    {
        Release();
        Batch=MakeShared<FDelveBatch>();
        Batch->Create(Cast,V.Centre);
    }
    Batch->Brush.Draw(V,Joints);
    if(auto* M=Batch->Mesh.Get())
    {
        Batch->Surface.Draw(*M,RegiaDelveFX::Inks,V);
        Batch->Upload(*M);
    }
}

void FDelveFX::Release()
{
    if(!Batch)return;
    if(auto* M=Batch->Mesh.Get())M->DestroyComponent();
    for(auto& Weak:Batch->Lights)if(auto* L=Weak.Get())L->DestroyComponent();
    Batch.Reset();
}

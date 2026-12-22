// Original First Hill pack animal. This small solver has no UObject or world
// dependency so that the same poses can be checked against the exported mesh.
#pragma once
#include <cmath>

namespace RegiaPack
{
constexpr int Withers=1, Neck=2, Poll=3, Ears=4, Lids=6, Dock=8, Switch=9;
constexpr int Saddle=10, Catch=11, Legs=12, Line=32, Points=49;
constexpr double Turn=6.283185307179586, Stride=104., Stance=.64;

inline double Limit(double X,double A,double B) { return X<A?A:(X>B?B:X); }
inline double Unit(double X) { return Limit(X,0.,1.); }
inline double Cycle(double X) { return X-std::floor(X); }

// The reference file stores centimetres. Terrain hit locations and settled
// hooves live in world space. Animation stays in component space, +Y forward.
struct V
{
    double X=0.,Y=0.,Z=0.;
    V operator+(V B) const { return {X+B.X,Y+B.Y,Z+B.Z}; }
    V operator-(V B) const { return {X-B.X,Y-B.Y,Z-B.Z}; }
    V operator*(double T) const { return {X*T,Y*T,Z*T}; }
    double Dot(V B) const { return X*B.X+Y*B.Y+Z*B.Z; }
    V Cross(V B) const { return {Y*B.Z-Z*B.Y,Z*B.X-X*B.Z,X*B.Y-Y*B.X}; }
    double Size() const { return std::sqrt(Dot(*this)); }
    V Normal() const { const double D=Size(); return D<1.e-6?V{}:*this*(1./D); }
};
constexpr V Right{1,0,0}, Front{0,1,0}, Up{0,0,1};

struct Q
{
    V Axis{};
    double W=1.;
    Q operator*(Q B) const
    {
        return {B.Axis*W + Axis*B.W + Axis.Cross(B.Axis), W*B.W - Axis.Dot(B.Axis)};
    }
    V Apply(V B) const { return B+Axis.Cross(B*W+Axis.Cross(B))*2.; }
    static Q Arc(V A,V B)
    {
        A=A.Normal();
        B=B.Normal();
        const V X=A.Cross(B);
        const double T=1.+A.Dot(B);
        if(T<1.e-8)return {A.Cross(std::abs(A.X)<.7?Right:Up).Normal(),0.};
        const double K=1./std::sqrt(X.Dot(X)+T*T);
        return {X*K,T*K};
    }
    static Q TurnAbout(V A,double T) { return {A*std::sin(T*.5),std::cos(T*.5)}; }
};

struct Joint
{
    V P{};
    Q Rotation{};
    double Scale=1.;
};

struct Contact
{
    V Position{};
    V Normal=Up;
};

struct Hoof
{
    V Plant{};
    V Local{},Start{};
    double Lift=0.,Raised=0.,Delay=0.;
    bool bLocked=true;
};

struct Frame
{
    V Feet{};
    double Yaw=0.;
    V Local(V World) const { return Q::TurnAbout(Up,-Yaw).Apply(World-Feet); }
    V World(V LocalPoint) const { return Q::TurnAbout(Up,Yaw).Apply(LocalPoint)+Feet; }
};

struct Motion
{
    V Bind[Points]{};
    Joint Pose[Points]{};
    Hoof Feet[4]{};
    Frame Last{};
    double Clock=0., Phase=0., Walking=0., Curve=0.;
    double Stopped=1.,Departure=0.;
    // Zero for the laden walk. The visitor's lighter mount can lengthen
    // into a diagonal two-beat trot without resetting any planted foot.
    bool bHorse=false;
    double Trot=0.,Canter=0.;
    double StrideCm() const { return bHorse?155.+82.*Trot+92.*Canter:Stride+74.*Trot; }
    double ContactFraction() const { return bHorse?Stance-.225*Trot-.145*Canter:Stance-.233*Trot; }
    double Offset(int I) const
    {
        // LH, LF, RH, RF. Move from four beats to diagonal pairs, then
        // separate the trailing hind and leading fore around the central pair.
        const double WalkTrot=I*.25+((I&1)?.25*Trot:0.);
        return !bHorse?WalkTrot:WalkTrot+Canter*(I==1?-.26:I==2?.26:0.);
    }
    bool bReady=false,bMoving=false;

    V Map(int Bone,V P) const { return Pose[Bone].P+Pose[Bone].Rotation.Apply(P-Bind[Bone]); }

    // Intersect two bone-length spheres in the vertical flexion plane.
    // Fore elbows point back, knees forward. Stifle and hock do the opposite.
    static V Hinge(V A,V B,double Length,double Reach,double Sign)
    {
        const V D=B-A;
        const double Dist=D.Size();
        if(Dist<1.e-5)return A;
        const V Axis=D*(1./Dist);
        const V Pole=Axis.Cross(Right).Normal();
        const double Along=Limit((Length*Length+Dist*Dist-Reach*Reach)/(2.*Dist),-Length,Length);
        const double Out=std::sqrt(std::abs(Length*Length-Along*Along));
        return A+Axis*Along+Pole*(Out*Sign);
    }

    void Limb(int I,V Sole,V Normal,double Swing)
    {
        const bool bFore=(I&1)!=0;
        const int First=Legs+I*5;
        const V* R=Bind+First;
        const Q Shoe=Q::Arc(Up,Normal)*Q::TurnAbout(Right,-.24*Swing);
        const double Upper=(R[1]-R[0]).Size();
        const double Middle=(R[2]-R[1]).Size();
        const double Lower=(R[3]-R[2]).Size();
        V Ends[5]={Map(Withers,R[0]),{},{},Shoe.Apply(R[3]-R[4])+Sole,Sole};
        // Scapula and pelvis travel slightly with the stride. Preserve the
        // planted hoof even at maximum extension on an abrupt paving change.
        Ends[0].Y+=(Sole.Y-R[4].Y)*(bFore?.21:.095);
        const V Span=Ends[3]-Ends[0];
        const double Total=Upper+Middle+Lower;
        if(Span.Size()>Total-.08)Ends[0]=Ends[3]-Span.Normal()*(Total-.08);
        const double Fold=(Total-(Ends[3]-Ends[0]).Size())/(Total-(R[3]-R[0]).Size());
        const double Radius=Middle+Lower-(Middle+Lower-(R[3]-R[1]).Size())*Fold;
        const double Sign=bFore?1.:-1.;
        Ends[1]=Hinge(Ends[0],Ends[3],Upper,Radius,Sign);
        Ends[2]=Hinge(Ends[1],Ends[3],Middle,Lower,-Sign);
        for(int J=0;J<4;++J)
            Pose[First+J]={Ends[J],Q::Arc(R[J+1]-R[J],Ends[J+1]-Ends[J])};
        Pose[First+4]={Sole,Shoe};
    }

    void Harness(V Hand,bool bLoaded)
    {
        const double Beat=Phase*Turn;
        const double Look=Limit(-std::atan2(Hand.X-29.,Hand.Y-62.),-.48,.48);
        const double Nod=.039*Walking*std::sin(2.*Beat+.83)+.021*std::sin(1.7*Clock);
        const Q NeckRot=Pose[Withers].Rotation*Q::TurnAbout(Up,.42*Look)*Q::TurnAbout(Right,Nod);
        Pose[Neck]={Map(Withers,Bind[Neck]),NeckRot};
        const Q Head=NeckRot*Q::TurnAbout(Up,.40*Look+.024*std::sin(Clock*1.38))*
            Q::TurnAbout(Right,.78*Nod-.033*(1.-Walking));
        Pose[Poll]={Map(Neck,Bind[Poll]),Head};
        for(int J=0;J<2;++J)
        {
            const double T=Clock+J*2.31;
            const double Flick=std::pow(Unit(std::sin(1.17*T)),24.);
            const double Angle=(.11*std::sin(1.7*T)+.57*Flick)*(J?1.:-1.);
            const Q Ear=Head*Q::TurnAbout(Up,Angle)*Q::TurnAbout(Right,.07*std::cos(1.8*T)+.32*Flick)*
                Q::TurnAbout(Front,Angle*.54);
            Pose[Ears+J]={Map(Poll,Bind[Ears+J]),Ear};
            const double Blink=std::pow(Unit(std::cos(1.88*Clock+1.13)),130.);
            Pose[Lids+J]={Map(Poll,Bind[Lids+J]+V{(J?-.42:.42)*Blink,0.,-2.04*Blink}),Head};
        }
        const double Swat=std::pow(Unit(std::sin(.87*Clock)),7.)*std::sin(6.2*Clock);
        const Q Spine=Pose[Withers].Rotation;
        const Q Tail=Spine*Q::TurnAbout(Front,.19*Swat+.065*std::sin(Beat)*Walking);
        Pose[Dock]={Map(Withers,Bind[Dock]),Tail};
        Pose[Switch]={Map(Dock,Bind[Switch]),Tail*Q::TurnAbout(Front,.36*Swat+.083*std::sin(Clock*2.7))};
        Pose[Saddle]={Map(Withers,Bind[Saddle]),Spine*Q::TurnAbout(Front,(bLoaded?.014:.027)*std::sin(Beat)*Walking)};
        Pose[Catch]=Pose[Saddle];
        // Collapse the fish into the saddle padding. The wicker remains.
        if(!bLoaded)Pose[Catch].Scale=.0001;
        const V Start=Map(Poll,Bind[Line]);
        const V Span=Hand-Start;
        const double Sag=Limit(8.+(158.-Span.Size())*.24,3.,29.);
        const double Side=3.1+.92*std::sin(3.1*Clock)+Limit(-Span.X*.078,0.,11.);
        for(int J=Line;J<Points;++J)
        {
            const double T=double(J-Line)/(Points-Line-1);
            const V Offset=V{Side*(1.-T),2.*(1.-T),-Sag};
            const V P=Start+Span*T+Offset*(4.*T*(1.-T));
            const V Tangent=Span+Offset*(4.-8.*T)-V{Side,2.,0.}*(4.*T*(1.-T));
            Pose[J]={P,Q::Arc(Front,Tangent)};
        }
    }

    // Plant in world space and leave a motionless hoof there until it
    // actually lifts. The first stride is shorter since all four hooves
    // start under the body. At a stop, finish the airborne steps and only
    // then square up the supporting legs, one small step at a time.
    void Advance(Frame Now,double Seconds)
    {
        const V Delta=Now.Feet-Last.Feet;
        const double Distance=std::hypot(Delta.X,Delta.Y);
        const double Rotation=std::remainder(Now.Yaw-Last.Yaw,Turn);
        const double Turned=std::abs(Rotation);
        if(!bReady||Distance>75.||Turned>1.5||std::abs(Delta.Z)>60.)
        {
            Walking=Curve=0.;
            bMoving=false;
            Stopped=1.;
            for(int I=0;I<4;++I)
            {
                Feet[I]=Hoof{};
                Feet[I].Plant=Now.World(Bind[Legs+I*5+4]);
            }
        }
        else if(Seconds>0.)
        {
            const double Arc=Turned>1.e-7?Distance*(Turned*.5)/std::sin(Turned*.5):Distance;
            const double Travel=Arc>Turned*38.?Arc:Turned*38.;
            Curve+=((Travel>.001?Limit(Rotation/Travel,-.006,.006):0.)-Curve)*Unit(Seconds*10.);
            Walking+=(Unit(Travel/(Seconds*35.))-Walking)*Unit(Seconds*6.);
            if(Walking<.001)Walking=0.;
            if(Travel>.4*Seconds)
            {
                if(!bMoving)
                {
                    Phase=.125;
                    Departure=0.;
                    bMoving=true;
                }
                // Ease from short steps to a full walk. Shorten the arc on
                // bends so the trailing toe clears the leading heel.
                const double Step=Travel*(1.+12.*std::abs(Curve))/StrideCm();
                const double First=std::exp(-3.*Departure);
                Departure+=Step;
                Phase=Cycle(Phase+Step+.1875*(First-std::exp(-3.*Departure)));
            }
            else
            {
                if(bMoving)
                {
                    bMoving=false;
                    Stopped=0.;
                    for(int I=0;I<4;++I)
                    {
                        Hoof& H=Feet[I];
                        H.Delay=H.bLocked?.21+.132*Cycle(Phase-Offset(I))*4.:0.;
                        H.Start=H.Local;
                        H.Raised=H.Lift;
                    }
                }
                Stopped+=Seconds;
            }
        }
        Last=Now;
        Clock+=Seconds;
        bReady=true;
    }

    V HoofTarget(int I,Frame Now)
    {
        Hoof& H=Feet[I];
        const V Rest=Bind[Legs+I*5+4];
        V Target=Rest;
        if(!bMoving)
        {
            const double U=Unit((Stopped-H.Delay)/.2);
            const double Blend=U*U*(3.-2.*U);
            Target=H.Start*(1.-Blend)+Rest*Blend;
            const double Reach=Limit((H.Start-Rest).Size()*.024,0.,.49);
            H.Lift=(1.-Blend)*H.Raised+Reach*std::pow(std::sin(U*Turn*.5),2.);
            H.Plant=Now.World(Target);
            H.bLocked=true;
        }
        else
        {
            // LH, LF, RH, RF touch down in succession. A 64 percent stance
            // keeps at least two feet down throughout the walk.
            const double Step=Cycle(Phase-Offset(I)+1.e-10);
            const double Hold=ContactFraction();
            const bool bStance=Step<Hold;
            const double Gain=1./(1.+.5625*std::exp(-3.*Departure));
            const double Lead=Limit(.42+Departure*1.8,.42,1.);
            const double Length=StrideCm()/(1.+12.*std::abs(Curve));
            Target.Y+=Length*(Lead*Hold*.5+Gain*(bStance?-Step:1.-Step));
            // Mid-arc placement keeps the forefeet out of the hindfeet's
            // tracks during tight turns.
            Target.X-=Curve*Rest.Y*(Target.Y-Rest.Y);
            if(bStance)
            {
                if(!H.bLocked)H.Plant=Now.World(Target);
                H.bLocked=true;
                H.Lift=0.;
                Target=Now.Local(H.Plant);
                Target.X=Rest.X+Limit(Target.X-Rest.X,-18.,18.);
                const double Span=bHorse?53.:45.;
                Target.Y=Rest.Y+Limit(Target.Y-Rest.Y,-Span,Span);
            }
            else
            {
                const double Span=I==1&&Departure<.09375?.125:1.-Hold;
                const double U=Unit(1.-(1.-Step)/Span);
                const double Blend=U*U*(3.-2.*U);
                Target=Now.Local(H.Plant)*(1.-Blend)+Target*Blend;
                H.Lift=(Span<.2?.43:1.)*std::pow(std::sin(U*Turn*.5),2.);
                H.bLocked=false;
            }
        }
        Target.Z=0.;
        H.Local=Target;
        return Target;
    }

    template<class Surface>
    void Solve(Frame Now,V Hand,bool bLoaded,double Seconds,const Surface& Ground)
    {
        Advance(Now,Seconds);
        V P[4], N[4];
        double Swing[4]{};
        for(int I=0;I<4;++I)
        {
            const V Target=HoofTarget(I,Now);
            Swing[I]=Feet[I].Lift;
            const Contact Hit=Ground(Now.World(Target));
            P[I]=Now.Local(Hit.Position);
            N[I]=Q::TurnAbout(Up,-Now.Yaw).Apply(Hit.Normal);
        }
        // Estimate the local bearing surface from the four support samples.
        // The trunk follows a slope even when two of the hooves are lifted.
        const V Across=(P[0]+P[1])-(P[2]+P[3]);
        const V Along=(P[1]+P[3])-(P[0]+P[2]);
        V Normal=Across.Cross(Along).Normal();
        if(Normal.Z<.92)Normal=Up;
        const V Centre=(P[0]+P[1]+P[2]+P[3])*.25;
        const double Base=Limit(Centre.Dot(Normal)/Normal.Z,-16.,16.);
        const double Beat=Phase*Turn;
        const double Paired=(1.08+1.64*Trot)*std::cos(2.*Beat-.27);
        const double Bob=Walking*(Paired*(1.-Canter)+Canter*4.5*std::cos(Beat+.50)-.77)+.27*std::sin(2.1*Clock);
        const Q Body=Q::Arc(Up,Normal)*Q::TurnAbout(Front,.017*std::sin(Beat)*Walking);
        Pose[Withers]={Bind[Withers]+V{.91*Walking*std::sin(Beat),0.,Base+Bob-(bLoaded?.68:0.)},Body};
        for(int I=0;I<4;++I)
            Limb(I,P[I]+Up*(Swing[I]*(((I&1)?11.:9.4)+2.25*Trot)),N[I],Swing[I]);
        Harness(Now.Local(Hand),bLoaded);
    }
};
}

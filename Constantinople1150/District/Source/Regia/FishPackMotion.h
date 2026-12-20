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
    V Recovery{};
    bool bLocked=false;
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
    bool bReady=false;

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

    template<class Surface>
    void Solve(Frame Now,V Hand,bool bLoaded,double Seconds,const Surface& Ground)
    {
        const V Delta=Now.Feet-Last.Feet;
        const double Distance=std::hypot(Delta.X,Delta.Y);
        const double Rotation=std::remainder(Now.Yaw-Last.Yaw,Turn);
        const double Turned=std::abs(Rotation);
        if(!bReady||Distance>75.||Turned>1.5||std::abs(Delta.Z)>60.)
        {
            Walking=0.;
            Curve=0.;
            for(Hoof& H:Feet)H=Hoof{};
        }
        else if(Seconds>0.)
        {
            // Convert a chord between two route samples back to arc length.
            const double Arc=Turned>1.e-7?Distance*(Turned*.5)/std::sin(Turned*.5):Distance;
            const double Travel=Arc>Turned*38.?Arc:Turned*38.;
            Curve+=((Travel>.001?Limit(Rotation/Travel,-.006,.006):0.)-Curve)*Unit(Seconds*10.);
            Phase=Cycle(Phase+Travel/Stride);
            Walking+=(Unit(Travel/(Seconds*35.))-Walking)*Unit(Seconds*6.);
            if(Walking<.001)Walking=0.;
        }
        Last=Now;
        Clock+=Seconds;
        bReady=true;
        V P[4], N[4];
        double Swing[4]{};
        for(int I=0;I<4;++I)
        {
            // LH, LF, RH, RF touch down in succession. More than half
            // the cycle is in contact so there is never a flight phase.
            const double Step=Cycle(Phase-I*.25+1.e-10);
            const double U=Unit((Step-Stance)/(1.-Stance));
            const double Blend=U*U*(3.-2.*U);
            const bool bStance=Step<Stance;
            const V Rest=Bind[Legs+I*5+4];
            V Target=Rest;
            Target.Y+=Stride*Walking*(bStance?Stance*.5-Step:Stance*(Blend-.5));
            // In a turn the forefeet trace a different arc to the hindfeet.
            // Aim for the centre of each arc before fixing the world contact.
            Target.X-=Curve*Rest.Y*(Target.Y-Rest.Y);
            Swing[I]=Walking*std::pow(std::sin(U*Turn*.5),2.);
            Hoof& H=Feet[I];
            if(bStance&&Walking>.95)
            {
                if(!H.bLocked)H.Plant=Now.World(Target);
                H.bLocked=true;
                const V Residual=Now.Local(H.Plant)-Target;
                Target.X+=Limit(Residual.X,-12.,12.);
                Target.Y+=Limit(Residual.Y,-11.,11.);
            }
            else
            {
                if(H.bLocked&&!bStance)
                {
                    H.Recovery=Now.Local(H.Plant)-Rest;
                    H.Recovery.X-=Curve*Rest.Y*Stride*Stance*.5;
                    H.Recovery.Y+=Stride*(Stance*.5+U*(1.-Stance));
                }
                H.bLocked=false;
                if(!bStance)
                {
                    Target.X+=Limit(H.Recovery.X,-12.,12.)*(1.-Blend)*Walking;
                    Target.Y+=Limit(H.Recovery.Y,-11.,11.)*(1.-Blend)*Walking;
                }
                else H.Recovery={};
            }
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
        const double Bob=Walking*(1.08*std::cos(2.*Beat-.27)-.77)+.27*std::sin(2.1*Clock);
        const Q Body=Q::Arc(Up,Normal)*Q::TurnAbout(Front,.017*std::sin(Beat)*Walking);
        Pose[Withers]={Bind[Withers]+V{.91*Walking*std::sin(Beat),0.,Base+Bob-(bLoaded?.68:0.)},Body};
        for(int I=0;I<4;++I)
            Limb(I,P[I]+Up*(Swing[I]*((I&1)?11.:9.4)),N[I],Swing[I]);
        Harness(Now.Local(Hand),bLoaded);
    }
};
}

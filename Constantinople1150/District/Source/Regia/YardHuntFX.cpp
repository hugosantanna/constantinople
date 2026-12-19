#include "YardHuntFX.h"
#include "Yard.h"
#include "YardArms.h"

namespace YardHuntFX
{
namespace
{
constexpr double Tau=2.*UE_DOUBLE_PI;
const FVector Up(0.,0.,1.);

double Envelope(double T,double In,double Full,double Hold,double Out)
{
    return FMath::SmoothStep(In,Full,T)*(1.-FMath::SmoothStep(Hold,Out,T));
}

// Read the solved pose each time. History would drift on a scrub, a paused
// bout or a new portrait. No random stream is shared with the fighter AI.
struct FSigns
{
    const FYardArms& Rig;
    FStroke Stroke;
    FLight Light;
    int32 Side;
    FVector Front,Right;
    double T,Wind,Pull;
    bool Heavy,Casting,Rest;

    FVector At(FName Name) const {return Rig.Socket(Side,Name);}

    void Guardian(const FYardFighter& A,bool Keeper) const
    {
        const FVector Source=At(Keeper?"lantern":"muzzle");
        const FName Tint=Keeper?FName("gold"):FName("frost");
        const double Since=A.AwakenedAt<0.f?2.:T-A.AwakenedAt;
        const double Flare=Envelope(Since,.0,.12,.42,.99);
        const double Heat=Flare*.67+Wind*.84+(Keeper?.16:0.);
        if(Heat>.005)Light(Side,Tint,Source+Front*5.,float(Heat));
        if(Since>=0.&&Since<1.)
        {
            // Start each crest at its corresponding strike in the audio.
            const FVector Root=At(Keeper?"corona":"sun");
            for(int32 I=0;I<6;++I)
            {
                const double Age=Since-(Keeper?.091:.06)-.057*I;
                if(Age<0.||Age>.61)continue;
                const double Angle=Tau/6.*I+Tau/12.;
                const FVector Ray=Right*FMath::Cos(Angle)+Up*FMath::Sin(Angle);
                const FVector P=Root+Ray*(20.+83.*Age)+Front*6.-Up*Age*Age*88.;
                const double Glow=Envelope(Age,0.,.065,.20,.61);
                Stroke(Tint,P,P+Ray*(6.+5.*Glow),Glow);
                Stroke("gold",P+Right*2.,P+Up*6.,Glow*.54);
            }
        }
        // A hush travels in rings around the lip. Rime trails from the
        // lifted paw. Both disappear on impact, interruption or a dodge.
        if(Heavy&&Wind>.01)
        {
            const FVector Tip=At(Keeper?"bell":"tip");
            for(int32 I=0;I<12;++I)
            {
                const double Arc=Tau*(I/12.+.26*T);
                if(Keeper)
                {
                    const double Radius=22.+5.*Pull;
                    auto Ring=[&](double Angle)
                    {
                        return Tip+(Front*FMath::Cos(Angle)+Right*FMath::Sin(Angle))*Radius;
                    };
                    Stroke("gold",Ring(Arc),Ring(Arc+.38),.84*Wind);
                }
                else
                {
                    const double U=FMath::Frac(T*(2.6+.071*I)+.45*I);
                    const FVector A0=Tip+Right*(FMath::Cos(Arc)*15.)+Up*(FMath::Sin(Arc)*12.)-
                        Front*(U*24.)-Up*(U*U*18.);
                    Stroke("frost",A0,A0+Front*5.+Up*U*4.,.86*Wind*(1.-U));
                }
            }
        }
    }

    void Ferryman() const
    {
        const FVector Hook=At("barb");
        if(Rest)
        {
            // Two drops, the smaller one following the first. A free fall
            // over a quarter second is short enough for the idle hand.
            for(int32 I=0;I<2;++I)
            {
                const double Age=FMath::Frac(T*.6+.2-I*.078)/.6;
                if(Age>.276)continue;
                const double Size=(I?.44:.72)*Envelope(Age,0.,.042,.16,.276);
                const FVector P=Hook-Up*(.64+490.*Age*Age);
                Stroke("frost",P+Up*(.72+13.*Age),P,Size);
            }
        }
        if(!Heavy||Wind<=0.)return;
        // The slack disappears as the pole comes forward. End the tell
        // before the return lip reaches the target so the hit stays clear.
        const FVector Grip=At("hand");
        const FVector Axis=(Hook-Grip).GetSafeNormal();
        const FVector Across=FVector::CrossProduct(Axis,Up).GetSafeNormal(1.e-7,Right);
        const FVector Depth=FVector::CrossProduct(Across,Axis);
        const double Sag=6.+19.*(1.-Pull);
        auto Line=[&](double U)
        {
            return FMath::Lerp(Grip,Hook,U)-Up*(4.*U*(1.-U)*Sag);
        };
        for(int32 I=0;I<5;++I)
        {
            const FVector A=Line(I*.2),B=Line((I+1)*.2);
            const FVector C=(A+B)*.5;
            const FVector Edge=(I%2?Depth:Across)*FMath::Min(2.2,FVector::Dist(A,B)*.23);
            for(double S:{-1.,1.})
            {
                Stroke("frost",A,C+Edge*S,.44*Wind);
                Stroke("frost",C+Edge*S,B,.44*Wind);
            }
        }
        Light(Side,"frost",Hook+Up*5.,float(.57*Wind));
    }

    void Sentinel() const
    {
        // The head socket lies inside the moving blue brazier flame.
        const FVector Crown=At("head");
        const double Heat=.90+.08*FMath::Sin(T*12.2)+.05*FMath::Sin(T*19.43);
        Light(Side,"frost",Crown+Front*7.,float(.38*Heat+.66*Wind));
        for(int32 I=0;I<5;++I)
        {
            const double Age=FMath::Frac(T*(.84+.061*I)+I*.617);
            const double A=I*2.4+T*1.62+Age*1.4;
            const FVector Drift=Front*FMath::Sin(A)+Right*FMath::Cos(A);
            const FVector P=Crown+Drift*(6.+Age*9.)+Up*(Age*(32.+9.*Wind)-2.);
            const double Width=(.43+.27*Wind)*Envelope(Age,.03,.31,.58,1.);
            Stroke("frost",P,P+Up*(1.8+Age*2.8)+Drift*.91,Width);
        }
        if(Wind<=0.)return;
        // Draw cinders in toward the striking mace. Ward preparation
        // points at the shield boss instead of promising a heavy blow.
        const FVector Goal=At(Heavy?"weapon":"shield");
        for(int32 I=0;I<8;++I)
        {
            const double U=FMath::Frac(T*1.71+I*.382);
            const double A=Tau*I/8.+U*.57;
            const FVector Off=Right*FMath::Sin(A)+Up*FMath::Cos(A);
            const FVector P=Goal+Off*((Heavy?13.:16.)+18.*(1.-U))+Front*6.;
            Stroke("frost",P,P-Off*(3.+4.*U),Wind*.64*Envelope(U,0.,.23,.71,1.));
        }
    }

    void Gryphon() const
    {
        // Three distinct gold wakes on the striking foot. Their curl is
        // short and upward so it never promises a longer reach.
        if(Heavy&&Wind>0.)
        {
            Light(Side,"gold",At("tip")+Front*3.,float(.32*Wind));
            for(int32 I=-1;I<=1;++I)
            {
                const FVector P=At(I<0?"clawL":I>0?"clawR":"tip");
                const FVector Sweep=Right*(2.8*I+FMath::Sin(T*19.+I));
                const FVector Bend=P+Sweep*.41+Up*6.+Front*(4.+Pull);
                const FVector End=P+Sweep+Up*(11.+3.*Pull+FMath::Sin(T*21.+I))+Front*3.;
                Stroke("gold",P,Bend,Wind*.92);
                Stroke("gold",Bend,End,Wind*.59);
            }
        }
        for(double S:{-1.,1.})
        {
            const FVector Pin=At(S>0.?"flightR":"flightL");
            const FVector Cuff=At(S>0.?"cuffR":"cuffL");
            // Flakes of gold leaf leave the leading edge on a downstroke.
            // The long pauses between glints leave the idle pattern intact.
            for(int32 I=0;I<4;++I)
            {
                const double U=FMath::Frac(T*(Heavy?1.9:.41)+I*.383+.24*S+1.);
                const double Fade=Heavy?Wind*Envelope(U,.0,.22,.56,1.):
                    Rest&&I==0?.52*Envelope(U,.10,.16,.19,.27):0.;
                if(Fade<=0.)continue;
                const double Age=Heavy?U:(U-.10)*5.;
                const double Along=.13+I*.24;
                const FVector P=FMath::Lerp(Cuff,Pin,Along)+Front*(9.+2.*Age)
                    +Right*S*(3.+Age*13.)+Up*(11.*FMath::Sin(UE_DOUBLE_PI*Along)-Age*Age*(Heavy?26.:8.));
                const FVector Axis=Front*FMath::Cos(T*7.+I)+Up*FMath::Sin(T*7.+I);
                Stroke("gold",P-Axis*1.93,P+Axis*1.93,Fade*1.24);
            }
            // Keep lightning on the wings. The existing storm ring owns
            // the ground and always describes the actual danger area.
            if(!Casting||Wind<=0.)continue;
            FVector From=Cuff;
            for(int32 I=1;I<=8;++I)
            {
                const double U=I/8.;
                const double Wave=FMath::Sin(UE_DOUBLE_PI*U);
                const double Jag=(I%2?1.:-1.)*(5.+2.6*FMath::Sin(T*21.+I+S));
                const FVector To=FMath::Lerp(Cuff,Pin,U)+
                    (Front*11.+Right*(S*Jag*.6)+Up*(17.+Jag))*Wave;
                Stroke("storm",From,To,Wind*(.76-U*.29));
                From=To;
            }
        }
    }

    void Archer(const FYardFighter& A) const
    {
        const auto& X=A.Action;
        if(X.Fired||(X.Kind!="draw"&&X.Kind!="heavy"))return;
        // A gold glint marks a short pull. The shaft conducts only after
        // the same threshold FYard::Act uses for a full bow release.
        const bool Charged=X.Kind=="heavy"||A.Draw>.86f;
        const double U=X.Kind=="draw"?double(A.Draw):FMath::Max(double(A.Draw),Pull);
        if(U<.14)return;
        const FVector Point=At("muzzle"),Tail=At("nock");
        const FName Tint=Charged?"shock":"gold";
        Light(Side,Tint,Point,float(Charged?1.63:.42*U));
        for(int32 I=0;I<4;++I)
        {
            const double Phase=T*4.9+I*.25*Tau;
            const FVector Normal=Right*FMath::Cos(Phase)+Up*FMath::Sin(Phase);
            Stroke(Tint,Point+Normal*1.3,Point+Normal*(Charged?8.2:3.9)*U,.53*U);
        }
        if(!Charged)return;
        FVector Past=Tail;
        for(int32 I=1;I<=9;++I)
        {
            const double V=I/9.;
            const double Ripple=FMath::Sin(V*UE_DOUBLE_PI)*3.2;
            const FVector AtShaft=FMath::Lerp(Tail,Point,V)+Ripple*(
                Right*FMath::Cos(39.*T+3.*I)+Up*FMath::Sin(31.*T+3.7*I));
            Stroke(Tint,Past,AtShaft,.50);Past=AtShaft;
        }
    }

    void Hound(bool Fed) const
    {
        const FVector Jaw=At("muzzle"),Collar=At("chest");
        // Flecks travel inward before a draining bite. After a meal the
        // heat escapes upward until a fire cast spends the stolen mana.
        if(Heavy&&Wind>0.)
        {
            for(int32 I=0;I<8;++I)
            {
                const double U=FMath::Frac(T*2.8+I*.467);
                const double A=Tau*I/8.+T*1.7;
                const FVector Ray=Front*21.+(Right*FMath::Cos(A)+Up*FMath::Sin(A))*13.;
                Stroke("blue",Jaw+Ray*(1.-U),Jaw+Ray*(.78-U),Wind*.95);
            }
            Light(Side,"blue",Jaw,float(Wind*1.56));
        }
        else if(Fed&&!Casting)
        {
            Light(Side,"fire",Collar+Front*7.,float(.72+.18*FMath::Cos(8.*T)));
            for(int32 I=0;I<6;++I)
            {
                const double U=FMath::Frac(T*(1.21+.063*I)+I*.43);
                const FVector P=Collar+Right*((I%2?-1.:1.)*(15.+U*6.))-Front*U*9.+Up*(U*30.);
                Stroke(I%3?"fire":"gold",P,P+Up*(1.3+U*2.2),.68*Envelope(U,.04,.19,.42,.96));
            }
        }
    }

    void Basilisk() const
    {
        const FVector Mouth=At("muzzle");
        const FVector Tongue=(Mouth-At("head")+Up*7.).GetSafeNormal(1.e-7,Front);
        const double Breath=Rest?.38*Envelope(FMath::Frac(T*.37),.14,.28,.33,.54):0.;
        const double Heat=FMath::Max(Breath,Wind);
        if(Heat<=0.)return;
        Light(Side,"fire",Mouth-Tongue*8.,float(Heat*1.16));
        // A pair of short ember jets under the fangs gives a crouched
        // bite a different outline from the central fireball wind-up.
        for(int32 I=0;I<(Rest?4:10);++I)
        {
            const double U=FMath::Frac(T*(2.27+.047*I)+.281*I);
            const double S=I%2?1.:-1.;
            const double D=Heavy?32.:Casting?14.:21.;
            const FVector P=Mouth+Right*(S*(6.+U*(2.+I)))+Tongue*(D*U-3.)+
                Up*(U*(3.+1.4*I)+U*U*(Rest?7.:-13.));
            const FVector Dir=Tongue*3.8+Right*S+Up*(1.1+U*(Rest?2.:-1.9));
            Stroke(I%3?"fire":"gold",P,P+Dir,Heat*.87*Envelope(U,.0,.18,.62,1.));
        }
    }
};
}

void Draw(const FYard& G,FStroke Stroke,FLight Light)
{
    if(!G.Hunting()||!G.Arms||G.Arms->CreatureParts()==0)return;
    const bool Portrait=G.HuntPreview();
    if(!Portrait&&G.Page=="menu")return;
    const int32 Side=Portrait?0:1;
    const auto& A=G.Fighters[Side];
    const auto& X=A.Action;
    // Ordinary risen have no ferryman hook socket.
    if(!A.ChapterSkin.IsNone()||A.HP<=0.f||X.Kind=="down")return;
    const bool Heavy=!Portrait&&X.Kind=="heavy",Cast=!Portrait&&X.Kind=="cast";
    const double U=(Heavy||Cast)&&!X.Fired&&X.Contact>0.f?double(X.Elapsed)/X.Contact:0.;
    const double Wind=Envelope(U,.03,.50,.73,.995);
    const FVector Front=A.Facing();
    const FSigns F{*G.Arms,Stroke,Light,Side,Front,FVector::CrossProduct(Up,Front),
        A.Clock,Wind,FMath::SmoothStep(.05,.74,U),Heavy,Cast,Portrait||X.Kind=="idle"};
    const FName Id=Portrait?G.Profile.Quarry:A.Creature;
    if(Id=="ferryman")F.Ferryman();
    else if(Id=="sentinel")F.Sentinel();
    else if(Id=="gryphon")F.Gryphon();
    else if(Id=="basilisk")F.Basilisk();
    else if(Id=="archer"&&!Portrait)F.Archer(A);
    else if(Id=="hound")F.Hound(!Portrait&&A.Mana>=G.Spells.FindChecked("flame").Cost);
    else if(Id=="keeper"||Id=="lion")F.Guardian(A,Id=="keeper");
}
}

#include "YardCreature.h"

// An invented guardian of the palace pavement. Distinct courses of glass
// follow the barbs of the large wing feathers. The undecorated undersides,
// fur and bare talons still read when the guardian folds or turns away.
namespace YardGryphon
{
using namespace YardForge;
using F=EFinish;
constexpr uint32 Grout=0x1b242f,Ink=0x151b27,Lapis=0x204584,Cobalt=0x365fa1,
    Lake=0x367e92,Opal=0x82bfc1,Pale=0xb3d4d4,Sky=0x5c95b8,
    Gold=0xdca34f,Honey=0xf2c97c,Leaf=0xf5df9e,Tarnish=0x765139,
    Bone=0xf0dfbf,Cream=0xffefd1,Ash=0x9f9380,Buff=0xc9ae80,
    Sand=0xc58d53,Fawn=0xaa6b3c,Brindle=0x865335,Mane=0x57362b,Shadow=0x35252a;
constexpr double Degree=UE_DOUBLE_PI/180.;
static double Sn(double T){return FMath::Sin(T);}
static double Cs(double T){return FMath::Cos(T);}
static double Ease(double T,double A=0.,double B=1.){return FMath::SmoothStep(A,B,T);}
static double Window(double T,double A,double B,double D,double E)
{
    return Ease(T,A,B)*(1.-Ease(T,D,E));
}

static FQuat Tilt(double Pitch,double Yaw=0.,double Roll=0.)
{
    return FQuat(FVector::UpVector,Yaw*Degree)*FQuat(FVector::RightVector,-Pitch*Degree)*
           FQuat(FVector::ForwardVector,Roll*Degree);
}

// The limbs and the neck grow along local X. Align the transverse seam to
// the creature's left and right so there is no roll when a limb bends.
static FTransform Link(FVector A,FVector B,double Rest)
{
    const FVector D=(B-A).GetSafeNormal(1.e-10,FVector::ForwardVector);
    const FVector N=FVector::CrossProduct(D,FVector::RightVector).GetSafeNormal(1.e-10,FVector::UpVector);
    const FQuat Q=FRotationMatrix::MakeFromXZ(D,N).ToQuat();
    return FTransform(Q,A,FVector(FVector::Dist(A,B)/Rest,1.,1.));
}

struct FCourse
{
    double X,Z,HalfWidth,HalfHeight;
    uint32 Dye;
    double Crest=0.;
};
static void Loft(FBench& B,const TArray<FCourse>& Path,F Finish=F::Leather,int32 Steps=16)
{
    B.Grid(Finish,Path.Num(),Steps,true,[&](int32 I,int32 J)->FPoint
    {
        const FCourse& R=Path[I];
        const double A=Tau*J/Steps,S=Sn(A),Y=Cs(A);
        const double Ridge=R.Crest*Y*Y*(S+.24);
        const double Glaze=.965+.14*S+.045*Cs(7.*A+.86*I);
        return {{R.X,Y*(R.HalfWidth+Ridge),R.Z+R.HalfHeight*S},R.Dye,Glaze};
    });
}

// Closed almond section with a raised shaft and a narrow leading vane.
// Large flight feathers get their own individual enamel and gilt tesserae.
// Clipping a few cells at the tip leaves the bare dark stone visible.
static void Plume(FBench& B,FVector Root,FVector Tip,FVector Face,double Width,
                  uint32 Base,uint32 End,double Bow=0.,int32 Mosaic=-1)
{
    const bool Set=Mosaic>=0;
    const FVector D=(Tip-Root).GetSafeNormal();
    const FVector Across=FVector::CrossProduct(Face,D).GetSafeNormal(1.e-9,FVector::RightVector);
    const FVector Out=FVector::CrossProduct(D,Across).GetSafeNormal();
    const auto Span=[&](double U)
    {
        const double Belly=FMath::Max(.0,Sn(UE_DOUBLE_PI*U));
        return Width*(.006+.19*(1.-U)+.84*FMath::Sqrt(Belly))*(.74+.46*U);
    };
    const auto Mid=[&](double U)
    {
        return Root+(Tip-Root)*U+Out*(Bow*4.*U*(1.-U));
    };
    const double H=Set?.16:.168;
    constexpr int32 M=8;
    const int32 Rows=Set?12:6;
    B.Grid(Set?F::Enamel:F::Cloth,Rows,M,true,[&](int32 I,int32 J)->FPoint
    {
        const double U=double(I)/(Rows-1),V=Tau*J/M;
        const double W=Span(U),T=Sn(V);
        const double R=(J==2?.096:0.)+H*T;
        const bool Fleck=Set&&I==Rows-4;
        const uint32 Pigment=Fleck?Honey:U>.72?End:Base;
        const double Barbs=Set?1.:1.+.14*Cs(Tip.Y+Tip.X+Tip.Z)*Cs(V)+.04*Sn(8.*U+V);
        const double Edge=Set?1.:(J%4==0?.68:J==2?1.04:.91)+.08*Cs(Root.X*3.+I*1.41);
        return {Mid(U)+Across*(W*Cs(V)*Barbs)+Out*(W*R),J==2&&I<Rows-1&&Set?Gold:Pigment,
            (.94+.088*T+.045*Sn(I*2.3+V))*Edge};
    });
    if(!Set)return;
    for(int32 Side:{-1,1})for(int32 I=0;I<9;++I)
    {
        const int32 Seed=I*61+Mosaic*19+Side*7+23;
        if((Seed%31==0&&I>4)||(Seed%13==0&&I==8))continue;
        const auto Dye=[&](int32 J)
        {
            constexpr uint32 Glass[]={Lapis,Cobalt,Sky,Lake,Lapis,Cobalt};
            if(I==6||I==2)return Seed%3==0?Leaf:Gold;
            if(I==7)return Seed%2?Opal:Pale;
            if(I==8)return Ink;
            return Glass[(Seed+J)%6];
        };
        // Faces running down the negative side need the opposite order.
        B.Grid((I==6||I==2)?F::Metal:F::Enamel,3,3,false,[&](int32 R,int32 J)->FPoint
        {
            const double V=.107+.34*(Side>0?J:2-J),U=.075+.091*I+.039*R+.068*V;
            const double W=Span(U),Relief=.045+.012*Cs(Seed*1.3)+.019*(R==1);
            const double Z=W*(H*FMath::Sqrt(1.-V*V)+.069*(1.-V)+Relief);
            return {Mid(U)+Across*(V*W*Side)+Out*Z,Dye(J),.97+.096*Cs(Seed*.78)};
        });
    }
}

// A gold-rimmed almond cabochon in a sunken bed. Axis is along the
// creature's profile. The eye remains dark along its waterline.
static void Jewel(FBench& B,FVector At,FVector Normal,double R,uint32 Dye,bool Eye=false)
{
    const FVector N=Normal.GetSafeNormal();
    const FVector U=FVector::CrossProduct(FVector::UpVector,N).GetSafeNormal();
    const FVector V=FVector::CrossProduct(N,U);
    constexpr double Radius[]={1.2,1.08,.94,.84,.8,.725,.665,.594,.407,.22,.016};
    constexpr double Height[]={-.31,.048,.22,.17,.046,.091,.206,.303,.376,.407,.419};
    constexpr int32 Steps=24;
    const auto Lens=[&](int32 I,int32 J)->FPoint
    {
        const double A=J*Tau/Steps;
        const double Shape=Eye?.75:1.;
        const FVector P=At+N*(R*Height[I])+(U*Cs(A)+V*(Sn(A)*Shape))*(R*Radius[I]);
        uint32 Colour=I<2?Shadow:I<4?Honey:I<6?Ink:Dye;
        if(Eye&&I>=8)Colour=Ink;
        return {P,Colour,.86+.18*Sn(A)};
    };
    B.Grid(F::Metal,6,Steps,true,Lens);
    B.Grid(F::Enamel,6,Steps,true,[&](int32 I,int32 J){return Lens(I+5,J);});
    if(Eye)
    {
        B.Grid(F::Ember,2,Steps,true,[&](int32 I,int32 J)->FPoint
        {
            FPoint P=Lens(I+6,J);
            P.At+=N*.053;P.Dye=I==0?0xad702c:0xfdc869;
            return P;
        });
        B.Pin(At+N*(R*.403)+V*(R*.13)+U*(R*.132),R*.104,Cream,F::Enamel);
    }
}

static void Body(FBench& B)
{
    // The great mass is low on the sternum and tucks back into the flank.
    // A separate, higher ridge supports the movable scapulae and wings.
    Loft(B,{
        {-89,1,.3,.4,Mane},{-86,1,12,17,Brindle},{-78,1,23,28,Fawn},
        {-65,2,29,32,Sand,2},{-55,3,30,33,Sand,3},{-40,3,28,29,Fawn},
        {-26,5,25,27,Fawn},{-11,3,28,31,Sand,2},{3,2,31,34,Sand,3},
        {17,3,34,39,Fawn,4},{32,4,36,42,Brindle,4},{44,5,33,42,Mane,3},
        {56,8,26,35,Shadow},{63,9,17,24,Ash},{68,12,5,13,Buff},{68.4,13,.2,.2,Buff}
    },F::Leather,36);
    // Broken courses of smalti, widening with each rib across the back.
    for(int32 I=0;I<10;++I)
    {
        const double X=-70.+9.*I;
        const double Top=I<=2?35.:I<=5?32.:32.+(I-5)*2.55;
        B.Grid(F::Metal,3,5,false,[&](int32 R,int32 J)->FPoint
        {
            const double D=(J-2)*2.55;
            return {{X+R*4.+.23*Cs(3.*I),D,Top+.3+2.*Sn(.5*UE_DOUBLE_PI*R)-.06*D*D},
                I%4==0?Leaf:Gold,.87+.14*Cs(I+J*2.)};
        });
    }
    for(double S:{-1.,1.})
    {
        for(int32 I=0;I<5;++I)
        {
            const double X=-32.+10.*I,Y=26.1+I*1.55;
            Plume(B,{X+8.,Y*S,12.},{X-12.,(Y-1.6)*S,-1.},{0,S,.32},3.6,Fawn,Brindle,1.7);
        }
        for(int32 I=0;I<9;++I)
        {
            const double A=I*.253-1.04,Y=Sn(A),Z=Cs(A);
            const FVector Root(43.+11.*Z,(21.+9.*Y)*S,23.+14.*Z);
            const FVector Tip(5.-16.*Z,(24.+7.*Y)*S,-12.+19.*Z+I*.2);
            Plume(B,Root,Tip,{.18,S,.45},7.6,I%3==0?Lapis:Ink,I%3==1?Gold:Lake,6.9);
        }
    }
    // Sternum. The four feather layers point downward and backward.
    for(int32 Band=0;Band<4;++Band)for(int32 I=-4;I<=4;++I)
    {
        const double A=I*.33+(Band%2?.077:0.),X=Cs(A),Y=Sn(A);
        const double Z=17.-Band*9.;
        const FVector Face(X,Y,-.15);
        const FVector Root(34.+29.*X,30.*Y,Z+9.);
        const FVector Tip(24.+(29.-Band*1.25)*X,32.*Y,Z-21.-4.*X);
        Plume(B,Root,Tip,Face,7.1,Band<2?Bone:Buff,Band%2==0?Ash:Buff,4.9);
    }
}

static void Ruff(FBench& B)
{
    Loft(B,{{-18,0,17,19,Ink},{0,0,30,30,Shadow},{18,0,27,27,Ash},
            {32,0,24,23,Buff},{45,0,19,21,Bone},{53,0,13,15,Cream}},F::Cloth,22);
    for(int32 Row=0;Row<3;++Row)for(int32 I=0;I<16;++I)
    {
        const double A=Tau*(I+.5*(Row%2))/16.;
        const FVector Face(0,Cs(A),Sn(A)),T(0,-Sn(A),Cs(A));
        const double Rad=21.+4.5*Row;
        const double Tuft=Cs(I*5.63+Row*1.22);
        const FVector Root=FVector(44.-13.*Row,0,0)+Face*(Rad+Tuft*.38);
        const FVector Tip=Root+FVector(-30.-4.*Tuft,0,0)+Face*(11.-1.66*Row)+T*(2.62*Sn(I*1.4));
        const bool Crest=Sn(A)>.61;
        Plume(B,Root,Tip,Face,6.51+.48*Row,Crest?Pale:Cream,Row==2?(Crest?Cobalt:Ash):Buff,3.3);
        if(Row<2)
            Plume(B,Root+T*2.44+Face*.91,Tip+T*2.72+Face*1.64+FVector(-1.67,0.,0.),
                  Face,2.54,Bone,Buff,3.7);
    }
    // A tessellated collar and pendant at the front of the throat.
    constexpr int32 N=32;
    for(int32 I=0;I<N;++I)
    {
        B.Grid(I%4==0?F::Metal:F::Enamel,4,4,false,[&](int32 L,int32 K)->FPoint
        {
            const double A=Tau*(I+.03+.312*K)/N;
            const double X=8.+L*3.,R=38.-L*.94+(L==1||L==2?.3:0.);
            return {{X,Cs(A)*R,Sn(A)*R},I%4==0?Gold:(I%2==0?Lapis:Lake)};
        });
    }
    for(double X:{7.4,17.6})
    {
        TArray<FVector> Path;
        for(int32 I=0;I<=N;++I)
        {
            const double A=Tau*I/N,R=X<10?38.:35.18;
            Path.Emplace(X,Cs(A)*R,Sn(A)*R);
        }
        B.Rod(Path,1.01,Honey,F::Metal,7);
    }
    for(double S:{-1.,1.})
    {
        TArray<FVector> Strand;
        for(int32 I=0;I<=10;++I)
        {
            const double A=I*.175;
            const FVector At(8.81+3.4*A,38.04*S*Sn(A),-38.04*Cs(A));
            Strand.Add(At);
            if(I>=2&&I<9)B.Pin(At,1.36,I%2?Leaf:Gold,F::Metal,6);
        }
        B.Rod(Strand,.83,Honey,F::Metal,6);
    }
    B.Stud({12.,0.,-38.8},{9.57,10.,5.71},Tarnish,F::Metal,12);
    Jewel(B,{12.8,0,-43.46},{.51,0,-.86},8.3,Lapis);
}

// The upper bill turns through a right angle. Its cross sections are
// perpendicular to the arch so the dark hook keeps its thickness even
// when seen against the pale lower mandible.
static void Bill(FBench& B)
{
    constexpr FCourse Path[]={
        {10.,1.,10.,10.,Tarnish},{16.,.9,13.9,11.4,Honey},{21.,1.1,14.,10.5,Gold},
        {26.,.3,13.2,9.5,Honey},{32.,-.62,11.5,8.2,Gold},{37.,-2.7,8.1,6.9,Gold},
            {40.,-5.8,5.9,5.1,Tarnish},{40.5,-10.,3.9,3.4,Mane},{39.4,-13.8,2.2,1.9,Ink},
        {36.5,-17.1,.16,.23,Ink}
    };
    constexpr int32 N=UE_ARRAY_COUNT(Path);
    B.Grid(F::Enamel,N,22,true,[&](int32 I,int32 J)->FPoint
    {
        const auto& P=Path[I];
        const auto& A=Path[I>0?I-1:I];
        const auto& D=Path[I<N-1?I+1:I];
        const FVector Axis=FVector(A.Z-D.Z,0,D.X-A.X).GetSafeNormal();
        const double T=Tau*J/22.,Y=Cs(T),Z=Sn(T);
        const double Peak=Z>0?.78+.14*Z:1.;
        return {FVector(P.X,P.HalfWidth*Y*(1.-.22*Z),P.Z)+Axis*(P.HalfHeight*Z*Peak),
            Z<-.53?Mane:P.Dye,1.+Z*.142};
    });
    for(double S:{-1.,1.})
    {
        B.Stud({24.6,12.13*S,3.95},{4.2,1.56,2.62},Honey,F::Enamel,10);
        B.Stud({24.8,13.22*S,4.1},{3.04,1.17,1.47},Shadow,F::Leather,9);
        B.Rod({{10,14.*S,-6.6},{21.,13.8*S,-6.2},{29.8,11.4*S,-6.4},{35.3,8.7*S,-7.46}},
              .53,Tarnish,F::Metal,5);
    }
}

static void Jaw(FBench& B)
{
    // Hinge at the corner of the mouth, eight centimetres below the eye.
    Loft(B,{{-7.,-1.,5,2,Shadow},{0,-.3,11,5,Tarnish},{8.,-.8,12.2,4.9,Sand},
            {15.,-.91,10.7,4.35,Gold},{22.,-.8,7.5,3.82,Honey},{28.,.3,3.81,2.63,Gold},
            {30.,1.2,.37,.33,Tarnish}},F::Enamel,18);
    Loft(B,{{2,2.3,9.9,1.3,Shadow},{11.,2.55,10.32,1.5,0x582c2a},
            {17.,2.4,9.32,1.54,0x883b32},{25.3,1.92,5.3,1.1,Shadow}},F::Leather,14);
    B.Stud({11.,0.,3.32},{11.,4.8,1.21},0xa65341,F::Leather,10);
    for(double S:{-1.,1.})
    {
        Plume(B,{-5.,6.*S,-1.7},{-11.,12.5*S,-15.2},{.55,S,-.5},5.8,Bone,Buff,2.);
    }
}

static void Head(FBench& B)
{
    Loft(B,{{-30.,-.74,3.3,3.9,Ash},{-25.,-1.,13.7,16.8,Buff},
            {-18.,.5,19.8,20.,Bone},{-8.,1.,22.8,23.7,Bone},{0.,1.2,22.6,23.05,Cream},
            {11.,1.7,19.2,19.2,Cream},{17.52,2.4,13.9,13.84,Bone},
            {21.,3.,9.3,10.8,Buff},{24.,2.68,.6,.54,Ash}},F::Cloth,26);
    for(double S:{-1.,1.})
    {
        // Scalloped cheek and ear tufts. These run back across the neck
        // instead of pivoting with the bill when the mandible opens.
        for(int32 I=0;I<7;++I)
        {
            const double H=9.-I*3.2;
            const FVector Base(10.-.31*I,(18.2-.22*I)*S,H);
            const FVector End(-29.+I*2.2,(25.3-.82*I)*S,H-6.-I*2.07);
            Plume(B,Base,End,{.16,S,-.11},5.8,I<2?Bone:Cream,I<4?Ash:Buff,5.);
        }
        Plume(B,{12.,16.6*S,7.86},{-20.,24.48*S,2.4},{.44,S,.17},5.08,Ink,Cobalt,3.9);
        Plume(B,{13.,17.18*S,.62},{-18.4,25.9*S,-10.6},{.21,S,-.39},3.26,Tarnish,Buff,2.68);
        for(int32 I=0;I<4;++I)
        {
            Plume(B,{-7.+I,12.1*S,10.4-I*1.6},{-34.+5.3*I,(26.-2.06*I)*S,30.+5.6*I},
                  {.54,S,.52},6.45,I%2?Ink:Lapis,I==3?Honey:Sky,4.);
        }
        // Recess the screen-side half of the eye under an angular brow.
        const FVector Rim(.68,S,.17),Socket(10.9,17.9*S,5.19);
        Jewel(B,Socket,Rim,5.81,Gold,true);
        B.Rod({{19.,12.*S,7.18},{15.,16.88*S,8.4},{10.,20.54*S,10.8},
               {4.,21.98*S,12.07},{-8.1,23.1*S,14.61},{-21.,23.*S,17.}},
              1.,Bone,F::Cloth,9,{1.1,2.11,3.17,3.28,2.5,.08});
        B.Rod({{18.,13.92*S,7.12},{15.,17.92*S,7.5},{9.76,21.91*S,10.02},
               {3.32,23.34*S,11.15},{-5.1,24.7*S,13.}},
              .65,Tarnish,F::Metal,6);
        // A gilded fillet and a few separated feathers along the occiput.
        for(int32 I=0;I<3;++I)
            Plume(B,{11.-I*1.4,(4.75+4.64*I)*S,18.81-1.6*I},
                  {-31.+I*3.,(8.88+6.*I)*S,20.4-I*2.61},
                  {0.,(.43+I*.31)*S,1.},6.13,Bone,Ash,5.1);
        B.Rod({{17.8,0,15.61},{12.4,11.1*S,16.53},{4.45,17.3*S,16.41},
               {-5.66,18.9*S,17.62},{-18.5,18.22*S,16.96}},1.11,Gold,F::Metal,7);
    }
    for(int32 I=0;I<4;++I)
        Plume(B,{17.-I*3.1,0.,15.},{-11.-I*8.,0.,35.-I*2.71},{.71,0.,1.},
              4.7,Lapis,I?Cobalt:Gold,4.1);
    Jewel(B,{16.6,0.,15.7},{.76,0.,.64},4.58,Lapis);
    Bill(B);
}

static void Lid(FBench& B,double S)
{
    // Pivot about the same polar centre as the enamel eye. A small bony
    // eyelid occludes the iris briefly during a blink or permanently at rest.
    const FVector N=FVector(.68,S,.17).GetSafeNormal();
    const FVector T=FVector::CrossProduct(FVector::UpVector,N).GetSafeNormal();
    const FVector V=FVector::CrossProduct(N,T);
    B.Grid(F::Cloth,6,13,false,[&](int32 I,int32 J)->FPoint
    {
        const double A=(J-6)*.191,Alpha=I*.167;
        const double H=Cs(A);
        return {T*(6.75*Sn(A))+V*((4.57-8.34*Alpha)*H)+N*(2.98*H-.14-2.85*FMath::Square(Alpha*2.-1.)),
            I==5?Tarnish:I>2?Buff:Bone};
    });
}

// Wing bones extend from the shoulder to the elbow and back to the
// carpal bend. The short secondaries cover the moving joint on both sides.
static void WingRoot(FBench& B,double S)
{
    B.Rod({{0,0,0},{-18.,7.*S,15.},{-39.,10.*S,26.},{-33.,14.*S,36.},
           {-18.,17.*S,51.},{-11.,18.*S,58.}},
          1.,Ink,F::Leather,12,{13.7,13.8,9.,8.9,9.3,4.2});
    for(int32 I=0;I<9;++I)
    {
        const double U=I/8.;
        Plume(B,{-1.-17.*U,(5.+8.*U)*S,9.+43.*U},
              {-41.-48.*U,(9.+6.*U)*S,-20.+51.*U},{.04,S,-.29},8.51,
              I%3==1?Cobalt:Lapis,I%3==0?Honey:Sky,4.8);
    }
    for(int32 I=0;I<7;++I)
    {
        const double U=I/6.;
        Plume(B,{4.-19.*U,(9.+11.*U)*S,4.+44.*U},
              {-22.-24.*U,(19.+6.*U)*S,-12.+43.*U},{.23,S,-.17},6.24,
              I%2?Lake:Opal,Gold,3.8);
    }
    for(int32 I=0;I<6;++I)
    {
        const double U=I/5.;
        Plume(B,{5.-18.*U,(-4.+13.*U)*S,4.+42.*U},
              {-29.-22.*U,(-8.+11.*U)*S,-7.+47.*U},{.23,-S,.19},7.65,Bone,Gold,3.);
    }
    // The proximal edge faces the visitor on the ground. A double rank
    // of overlapping short coverts wraps the joint when the wing rises.
    B.Rod({{4.,2.*S,5.},{.67,6.8*S,19.},{-6.,10.6*S,32.},{-17.5,17.*S,53.}},
          1.,Lapis,F::Cloth,8,{6.1,6.4,6.4,6.9});
    for(int32 I=0;I<7;++I)
    {
        const double U=I/6.,X=8.8-20.6*U;
        Plume(B,{X-3.42,(12.+10.4*U)*S,14.6+38.8*U},
              {X+6.8,(-4.+15.3*U)*S,.78+39.6*U},
              {1.,.3*S,.23},5.03,I%2?Sky:Cobalt,Gold,4.66);
        Plume(B,{X,(-3.7+16.6*U)*S,12.+40.*U},
              {X+1.51,(8.8+12.1*U)*S,1.6+39.*U},
              {1.,-.23*S,.23},4.83,I%2?Lapis:Cobalt,Opal,3.17);
    }
    B.Rod({{12.,2.*S,1.},{10.42,5.*S,13.},{6.24,7.9*S,24.},
           {1.65,11.92*S,36.},{-4.7,15.4*S,46.},{-12.6,16.6*S,54.}},
          1.,Honey,F::Metal,6,{.26,1.13,1.06,1.18,1.48,.97});
    Jewel(B,{-10.,18.22*S,20.},{.77,S,.47},7.42,Lapis);
}

static void WingFan(FBench& B,double S)
{
    // Separate flights make the silhouette legible at a distance. Their
    // overlap and rake decrease towards the soft trailing edge.
    constexpr double Sweep[]={-80.,-101.,-116.,-127.,-136.,-140.,-137.,-129.,-115.,-101.,-87.};
    constexpr double Rise[]={87.,79.,67.,53.,38.,22.,6.,-9.,-22.,-33.,-41.};
    for(int32 I=0;I<11;++I)
    {
        const double U=I/10.;
        const FVector A(8.-39.*U,(-3.55+U*3.2)*S,19.-28.*U);
        const FVector D(Sweep[I],(7.3-17.*U-4.4*Sn(I*.84))*S,Rise[I]);
        Plume(B,A,D,{.28,S,.24},11.-1.2*U,Grout,I%4?Cobalt:Lapis,5.8-I*.59,I);
        // An ivory line on the inner faces, visible in the raised salute.
        Plume(B,A+FVector(0,-1.42*S,0),D+FVector(.41,-.39*S,0),{-.1,-S,.18},
              5.3,Lapis,Opal,-1.71+I*.43);
    }
    B.Rod({{-15.,0,-8.},{0,0,0},{9.,1.4*S,14.},{4.,2.3*S,25.},
           {-21.,2.5*S,38.},{-45.,2.89*S,48.}},1.,Ink,F::Leather,11,{9.1,11.,10.,8.4,5.6,2.});
    for(int32 I=0;I<11;++I)
    {
        const double U=I/10.;
        const FVector Base(6.-22.*U,(6.-1.6*U)*S,20.-29.*U);
        const FVector Tip(-35.-32.*Sn(U*2.34),(12.1-11.68*U)*S,58.-91.*U);
        Plume(B,Base,Tip,{.36,S,.24},8.,I%2?Lake:Cobalt,I%2?Honey:Opal,4.);
        Plume(B,Base-FVector(0,12.*S,0),Tip-FVector(0,16.*S,0),{.02,-S,.18},7.6,Bone,Buff,4.);
    }
    for(int32 I=0;I<6;++I)
    {
        const double U=I/5.;
        Plume(B,{9.-8.*U,8.*S,19.-21.*U},{-12.-28.*Sn(U*1.72),15.2*S,42.-54.*U},
              {.43,S,.11},8.42,Ink,Sky,3.8,13+I);
    }
    // Leading crescent and thumb feathers, with a gold continuous outer edge.
    for(int32 I=0;I<4;++I)
        Plume(B,{9.,2.*S,5.+I*1.8},{-31.+13.*I,7.*S,62.-6.23*I},{.85,S,.19},
              6.2,I%2?Lapis:Lake,I==3?Gold:Opal,4.);
    for(double Side:{-1.,1.})
    {
        B.Rod({{0,0,-4.},{10.,Side*6.4,6.},{15.,Side*7.3,21.},{6.5,Side*7.9,32.},
               {-9.,Side*7.43,41.},{-32.,Side*7.8,58.},{-55.,Side*7.4,67.}},
              1.,Honey,F::Metal,7,{1.6,2.31,2.44,2.88,2.1,1.39,.063});
        for(int32 I=0;I<5;++I)
            B.Pin({10.-6.7*I,Side*8.6,26.+5.8*I},1.31,Gold,F::Metal,6);
    }
    B.Rod({{-2.,0.,-5.},{10.,0.,7.},{15.,0.,19.},{9.,0.,29.},{-8.,0.,42.}},
          1.,Lapis,F::Cloth,9,{10.1,10.2,8.1,7.6,4.2});
    for(int32 I=0;I<5;++I)
    {
        const double U=I/4.;
        Plume(B,{16.6-17.*U*U,-5.1*S,6.2+33.*U},
              {24.1-18.*U*U,6.7*S,17.8+29.*U},{1.,0.,.27},5.88,
              I%2?Cobalt:Lake,Gold,3.7);
    }
    Jewel(B,{18.66,3.1*S,7.6},{1.,.32*S,-.51},7.82,Opal);
    Jewel(B,{4.,10.*S,17.6},{.76,S,.32},7.97,Lake);
}

static void TailPiece(FBench& B,int32 I)
{
    const double R=5.49-I*.46;
    Loft(B,{{-2.,0,R*.76,R*.72,Fawn},{.4,0,R,R,Brindle},
            {5.6,0,R*1.05,R*1.01,Sand},{15.,0,R-.37,R-.34,Fawn},
            {20.,0,R-.56,R-.51,Brindle},{22.,0,R*.63,R*.67,Brindle}},F::Leather,10);
    if(I==1||I==5)
    {
        Loft(B,{{9.4,0,R,R,Tarnish},{10.,0,R+.5,R+.5,Gold},
                {12.,0,R+.58,R+.58,Honey},{12.6,0,R,R,Tarnish}},F::Metal,12);
    }
    if(I!=6)return;
    Loft(B,{{7.,0,1.,1.,Shadow},{14.,0,5.9,5.6,Brindle},
            {21.,0,7.9,7.,Mane},{31.,0,6.,6.2,Shadow},{47.,.4,.26,.21,Shadow}},F::Leather,11);
    for(int32 J=0;J<9;++J)
    {
        const double A=Tau*J/9.;
        const FVector N(0.,Cs(A),Sn(A));
        const FVector Base=FVector(11.,0.,0.)+N*3.3;
        const FVector Tip=FVector(46.+4.*Sn(J*1.94),0.,1.)+N*(2.7+Cs(4.*J)*2.);
        Plume(B,Base,Tip,N,3.8,J%3?Mane:Brindle,J%3?Ink:Lapis,5.1);
    }
}

// The forelegs retain a bird's scutes and opposed rear toe. The hind legs
// show the longer exposed hock and padded toes of the lion.
static void Shoulder(FBench& B,double S)
{
    Loft(B,{{-18.,-1.,2.,2.,Mane},{-13.,0.,12.,13.6,Shadow},{0.,0.,16.8,20.6,Cobalt},
            {15.,.4,17.2,20.,Ink},{29.,1.,14.,15.,Lapis},{41.,0.,9.6,11.,Ink},
            {53.,0.,8.7,9.,Buff},{60.,-1.,5.,6.4,Ash},{61.,0.,.7,.74,Ash}},F::Cloth,15);
    for(int32 I=0;I<7;++I)
    {
        const double A=(I-3)*.51;
        const FVector N(0.,S*Cs(A),Sn(A));
        Plume(B,FVector(6.,0,0)+N*15.6,FVector(42.+5.*Cs(A),0,2.)+N*10.,N,6.8,Bone,Buff,3.);
        Plume(B,FVector(-6.,0,0)+N*12.,FVector(29.+6.*Cs(A),0,2.)+N*16.,N,6.5,Lapis,I%3==0?Gold:Lake,4.2);
    }
}

static void Arm(FBench& B)
{
    Loft(B,{{-7.,0.,1.5,1.6,Tarnish},{0.,0.,9.9,10.8,Buff},{8.,-1.4,9.75,10.2,Bone},
            {17.,-.82,7.5,8.88,Gold},{32.,.45,6.2,6.8,Sand},{43.,1.31,5.9,6.6,Tarnish},
            {53.,1.22,7.5,7.9,Sand},{59.,0.,4.4,4.9,Fawn},{60.,0.,1.3,1.2,Brindle}},F::Leather,13);
    // Independent slightly overhanging scales protect the top of the foot.
    for(int32 I=0;I<9;++I)
    {
        B.Grid(F::Leather,4,8,false,[&](int32 J,int32 K)->FPoint
        {
            const double T=.21+(K/7.)*2.72;
            const double R=7.81-1.9*Sn(I*UE_DOUBLE_PI/8.)+.66*(J%3!=0);
            return {{17.+4.1*I+1.52*J+1.11*Sn(T),R*Cs(T),1.17+R*Sn(T)},
                J==3?Brindle:(I%3?Sand:Gold)};
        });
    }
    Loft(B,{{9.,-1.,8.,9.,Tarnish},{10.,-1.,10.9,11.,Gold},
            {12.,-1.,10.98,11.1,Honey},{13.,-1.,9.6,10.,Brindle}},F::Metal,14);
}

static void Talon(FBench& B)
{
    B.Stud({.4,0.,-1.7},{12.,10.86,8.7},Sand,F::Leather,12);
    for(int32 I=-1;I<=1;++I)
    {
        const double Offset=I*6.1,D=I==0?0.:3.;
        B.Rod({{0,Offset*.64,.6},{7.,Offset,-4.68},{13.3-D,Offset*1.44,-4.4},
               {18.-D,Offset*1.77,-5.91},{21.-D,Offset*1.91,-6.3}},1.,Gold,F::Leather,9,{5.7,6.1,5.26,4.1,3.1});
        B.Rod({{18.-D,Offset*1.77,-5.7},{20.-D,Offset*1.91,-5.11},
               {24.2-D,Offset*2.,-5.64},{27.5-D,Offset*2.14,-7.38},
               {29.-D,Offset*2.23,-9.47},{29.44-D,Offset*2.27,-12.56}},
              1.,Grout,F::Enamel,8,{3.1,3.53,3.,2.14,1.24,.13});
        for(int32 K=0;K<3;++K)
        {
            const double X=10.+3.51*K-D;
            const double Y=Offset*(1.19+.28*K);
            B.Stud({X,Y,.45-K*.61},{1.34,3.64,1.55},K==2?Tarnish:Sand,F::Leather,6);
        }
    }
    B.Rod({{-3.,0.,2.82},{-9.,0.,-1.41},{-13.6,0.,-2.81}},1.,Gold,F::Leather,9,{6.,4.21,2.8});
    B.Rod({{-11.,0.,-1.41},{-15.,0.,-3.13},{-18.,0.,-6.4},{-19.71,0.,-10.4}},
          1.,Ink,F::Enamel,8,{3.,2.6,1.6,.16});
}

static void Haunch(FBench& B,double S)
{
    const TArray<FCourse> Fur={{-23.,-.8,.7,.7,Brindle},{-18.,-1.7,12.5,15.,Fawn},{-8.,.4,18.,23.,Sand},
            {6.,.6,18.78,25.,Fawn},{17.,-1.7,17.,25.7,Fawn},{31.,1.,14.,18.,Sand},
            {43.,1.,10.3,12.,Buff},{49.,0.,8.,8.,Ash},{56.,0.,1.,1.,Mane}};
    Loft(B,Fur,F::Leather,18);
    // A few broken rosettes remain in the ochre field.
    for(int32 I=0;I<3;++I)
    {
        const double X=-3.+I*9.24;
        const double Z=-.33+.3*I;
        for(int32 J=0;J<6;++J)
        {
            const double A=Tau*J/6.+.51*I;
            B.Grid(F::Leather,2,4,false,[&](int32 L,int32 K)->FPoint
            {
                const double U=A+K*.23;
                const double R=2.7+1.3*L+.49*Sn(4.4*U);
                const double At=X+R*Cs(U),V=Z+.056*R*Sn(U);
                int32 Q=1;
                while(Fur[Q].X<At)++Q;
                const FCourse& H=Fur[Q-1];
                const FCourse& T=Fur[Q];
                const double Fuzz=(At-H.X)/(T.X-H.X);
                const double Width=FMath::Lerp(H.HalfWidth,T.HalfWidth,Fuzz)+.19;
                const double Height=FMath::Lerp(H.HalfHeight,T.HalfHeight,Fuzz)+.19;
                return {{At,S*Width*Cs(V),FMath::Lerp(H.Z,T.Z,Fuzz)+Height*Sn(V)},
                    J%3?Brindle:Mane};
            });
        }
    }
}

static void Calf(FBench& B)
{
    Loft(B,{{-7.,0.,3.,3.,Mane},{0.,0.,10.,11.,Sand},{14.,1.,12.,14.,Fawn},
            {27.,1.5,9.4,11.,Brindle},{38.,.5,6.8,8.7,Sand},{48.,-.7,6.7,6.9,Ash},
            {53.,-.3,4.5,5.,Brindle},{57.,0.,.8,.8,Brindle}},F::Leather,14);
}
static void Hock(FBench& B)
{
    Loft(B,{{-7.,0.,2.,2.,Brindle},{-2.,0.,6.1,6.5,Fawn},{5.,-.64,6.45,6.92,Sand},
            {19.,0.,5.61,6.,Buff},{31.,.5,6.4,7.,Bone},{37.,0.,6.2,6.3,Buff},
            {42.,0.,2.,2.,Mane}},F::Leather,12);
}
static void Pad(FBench& B)
{
    B.Stud({1.,0.,-.7},{11.86,10.71,8.7},Buff,F::Leather,11);
    for(int32 I=0;I<4;++I)
    {
        const double Y=(I-1.5)*5.51;
        const double X=14.8-.32*Y*Y/6.;
        B.Stud({X,Y,-3.68},{8.44,4.35,6.42},Bone,F::Leather,8);
        B.Rod({{X+5.,Y,-4.7},{X+8.21,Y,-6.41},{X+9.38,Y,-8.44}},1.,Mane,F::Leather,6,{1.41,1.36,.19});
    }
}

struct FBeat
{
    double T,Live,Down,Walk,Step,Breath,Rest,Guard,Stun,Evade,Flare;
    double Heavy,Strike,Cast,Shove,Draw,Throw,Drop,Leap,Settle,Sweep,Rear;
    double Duck,Stretch,Roll,Stride,Drive,Bank,Check;
    FTransform Spine;

    explicit FBeat(const FCritterPose& P)
    {
        T=P.Time;
        Down=FMath::Clamp(P.Down,0.,1.);
        Live=1.-Down;
        Step=P.Stride;
        Breath=Sn(T*2.56+.78*Sn(.83*T))*Live;
        Rest=Sn(1.12*T+.33*Sn(1.93*T))*Live;
        Heavy=P.SwingKind()=="heavy"?Live*P.StrokeWeight():0.;
        Strike=P.SwingKind()=="light"?Live*P.StrokeWeight():Heavy;
        Cast=P.Action=="cast"?Live:0.;
        Shove=P.Action=="bash"?Live:0.;
        Guard=P.Guard*Live;
        Stun=FMath::Max(P.Hit,P.Action=="stagger"?(1.-Ease(P.Progress,.12,1.))*(1.-P.Carry):0.)*Live;
        Evade=P.Action=="dodge"?Window(P.Progress,0.,.33,.52,1.)*Live:0.;
        const double Gesture=Strike+Cast+Shove;
        Draw=Gesture*Window(P.Before,0.,.46,.49,.88);
        Throw=Gesture*Ease(P.Before,.5,.98)*(1.-Ease(P.After,.04,.55));
        Drop=Gesture*Window(P.After,.0,.23,.28,.81);
        // A short planted rake pivots over the left forefoot. For a
        // pounce drive through the hips, flare the wings over the apex
        // and catch on the free forefoot before the talon comes home.
        Drive=Heavy*Window(P.Before,.37,.628,.64,.89);
        Leap=Heavy*Window(P.Before+P.After,.465,.753,.765,1.126)+Evade;
        Settle=Heavy*Window(P.After,.045,.22,.242,.56)+Down*Window(Down,.62,.82,.84,1.);
        Check=Strike*Window(P.After,.25,.503,.52,.94);
        Bank=Strike*(.84*Draw-.61*Throw-.43*Drop+.25*Check);
        Sweep=Strike*Ease(P.Before,.038,.591)*(1.-Ease(P.After,.19,.87));
        Rear=Cast*Ease(P.Before,.07,.66)*(1.-Ease(P.After,.0,.67));
        Flare=FMath::Clamp(.48*Draw+.36*Throw+.58*Leap+.62*Rear+.16*Guard+.24*Stun,0.,1.);
        const double Ground=(1.-Sweep)*(1.-.78*Rear)*(1.-Evade)*Live;
        Walk=P.Move*Ground;
        Stride=Ease(P.Move,0.,.34)*Ground;
        // Compression before takeoff, then a second, shorter compression
        // as both shoulders absorb the landing.
        Duck=.67*Guard+.56*Draw+.45*Drop+.71*Settle+.42*Evade;
        const double Room=P.Gap>1.?FMath::Clamp((P.Gap-126.)/54.,-.38,1.):1.;
        Stretch=Throw*Room;
        Roll=3.5*Sn(Step)*Walk+4.8*Sweep-5.5*Draw-7.1*Stun-12.6*Down-5.8*Bank;
        const double Nod=-(4.74+.86*Strike)*Duck+6.3*Sweep+7.2*Leap+6.7*Rear-2.16*Walk*Cs(2.*Step)-
                         3.2*Down+4.6*Drive-4.7*Settle*Heavy+2.1*Check;
        Spine=FTransform(Tilt(Nod,1.12*Rest+5.1*Sweep-8.1*Draw-5.2*Bank,Roll),
            FVector(19.6*Stretch-15.3*Draw-8.1*Stun-7.*Guard-5.*Evade-1.7*Down+3.8*Drive-3.2*Check,
                    3.2*Walk*Sn(Step)-6.1*Sweep+11.4*Down-5.6*Bank,
                    104.+1.2*Breath-3.4*Walk*Cs(2.*Step-1.61)-(14.7+1.4*Strike)*Duck+20.4*Leap+
                    4.1*Rear-59.*Down+3.6*Check));
    }
};

static FVector Joint(FVector Root,FVector End,double A,double B,double Bend,double S)
{
    // Bend toward the back at the elbow and forward at the stifle. Keep
    // a little flex even at maximum reach. The broad ends hide the seam.
    const double L=FMath::Clamp(FVector::Dist(Root,End),FMath::Abs(A-B)+.01,A+B-.35);
    const FVector D=(End-Root).GetSafeNormal(1.e-10,FVector::DownVector);
    const double Along=(L*L+A*A-B*B)/(2.*L);
    const double Arch=FMath::Sqrt(FMath::Max(0.,A*A-Along*Along));
    const FVector Pole=FVector(D.Z*Bend,.135*S,-D.X*Bend);
    const FVector N=FVector::VectorPlaneProject(Pole,D).GetSafeNormal(1.e-9,FVector::RightVector*S);
    return Root+D*Along+N*Arch;
}

static FVector Pace(const FCritterPose& P,const FBeat& M,bool Front,double S)
{
    // One cycle covers 164 cm. During stance the foot goes backward at
    // ground speed. The opposite fore and hind feet share most of a beat.
    const double Phase=M.Step/Tau+(S>0.?0.:.5)+(Front?0.:.437);
    const double U=Phase-FMath::FloorToDouble(Phase);
    // Cut support time when stepping across. The return arc starts
    // and ends at stance velocity in both axes, including a backstep.
    const double Side=P.Strafe*P.Strafe;
    const double Support=.438-.175*Side;
    const double Fly=FMath::Max(0.,(U-Support)/(1.-Support));
    const double Push=164.*(.5*Support-U+Ease(Fly));
    const double Up=.5-.5*Cs(Tau*Fly);
    // The long rear-facing talon needs a clear lane as the hind toes
    // swing forward underneath the flank. Keep the offset constant
    // throughout support to preserve ground speed.
    const double Set=(Front?9.6-5.4*S:-9.6+5.31*S)*(1.-Side);
    return FVector(Set+Push*P.Forward,Push*P.Strafe+S*(4.*Up+(Front?21.6:22.3)*Side),
                   (Front?20.4:15.3)*Up*(.62+.38*P.Move))*M.Stride;
}

static void Legs(FYardCreature& C,const FCritterPose& P,const FBeat& M,double S)
{
    const bool Right=S>0.;
    const double D=M.Down;
    // Front. The striking hand follows a high outside arc on the way up
    // and checks at the other fighter's near shoulder on the way down.
    const FVector Advance=Pace(P,M,true,S);
    const FVector A=M.Spine.TransformPosition({34.+.37*Advance.X+4.1*M.Throw,
        S*23.5+.22*Advance.Y,2.-3.7*M.Settle+3.*S*M.Bank});
    const double Kneel=Window(D,.02,.23,.26,.58);
    const double Slide=Ease(D,.033,.561);
    FVector Paw=FVector(49.+S*5.4+20.*Slide,27.4*S+9.42*S*Slide,
                        12.78+16.*M.Leap+7.5*Kneel)+Advance;
    double Pitch=Advance.Z*.031*FMath::Clamp(Advance.X,-19.,17.),Yaw=5.35*S,Roll=0.;
    if(Right)
    {
        const double Power=M.Heavy;
        const double Lift=Window(P.Before,.11,.65,.68,.966)*M.Strike;
        const double Reach=M.Throw*M.Strike;
        const double Follow=M.Drop*M.Strike;
        Pitch+=(18.+13.*Lift-34.*Follow)*M.Sweep;
        Yaw+=(-17.62*Reach+26.6*Lift-18.8*Follow)*M.Sweep;
        Roll=-26.*Lift+11.2*Reach+13.*Follow;
        // Keep the metacarpus forward of the shoulder through the rise.
        // Pulling it inward forces the elbow to flip at the top of a rake.
        const FVector Wind(67.+14.3*Lift,31.+29.4*Lift,76.+53.2*Lift+21.*Power);
        const double GoalX=FMath::Clamp(P.Gap>1.?P.Gap-18.:174.,84.,174.);
        // Rake across the mark while the shoulder checks against the
        // opposite wing. Pass is zero at the authored claw contact.
        const double Phase=(P.Before-1.)*.57+P.After*.43;
        const double Pass=Phase*(1.-Ease(FMath::Abs(Phase),0.,.093));
        const FVector Aim=FVector(GoalX,8.9,116.+8.*Power)+
            FVector(55.,-175.+58.*Power,-82.-102.*Power)*Pass;
        const FVector Palm=Aim-Tilt(Pitch,Yaw,Roll).RotateVector({29.44,0,-12.56});
        const FVector Strike=FMath::Lerp(Wind,Palm,Reach);
        const FVector Low(75.+23.*M.Stretch,-6.7,54.-20.*Power);
        Paw=FMath::Lerp(Paw,FMath::Lerp(Strike,Low,Follow),M.Sweep);
    }
    else
    {
        const double Lead=M.Heavy*Ease(P.Before,.43,.88)*(1.-Ease(P.After,.32,.84));
        const double Reset=M.Heavy*Window(P.After,.32,.55,.56,.84);
        Paw+=FVector(21.*Lead+11.2*M.Rear,-5.4*Lead,
            18.9*M.Leap+11.6*M.Rear+13.1*Reset+6.*M.Drive);
        Pitch-=15.*M.Leap+9.7*Reset;
    }
    const double Fold=Ease(D,.36,.8);
    const FVector Elbow=FMath::Lerp(Joint(A,Paw,54.,53.,1.,S),FVector(17.6+4.7*S,39.*S,16.2),Fold);
    const FTransform Foot(Tilt(Pitch,Yaw,Roll),Paw);
    C.Part(Right?"RightScapula":"LeftScapula",Link(A,Elbow,54.),[S](FBench& B){Shoulder(B,S);});
    C.Part(Right?"RightUlna":"LeftUlna",Link(Elbow,Paw,53.),Arm);
    C.Part(Right?"RightFoot":"LeftFoot",Foot,Talon);
    C.Socket(Right?"right":"left",Paw);
    if(Right)
    {
        C.Socket("hand",Paw);
        C.Socket("weapon",Foot.TransformPosition({16.,0.,-6.1}));
        C.Socket("tip",Foot.TransformPosition({29.44,0.,-12.56}));
        C.Socket("clawL",Foot.TransformPosition({26.44,-6.1*2.27,-12.56}));
        C.Socket("clawR",Foot.TransformPosition({26.44, 6.1*2.27,-12.56}));
    }
    // Rear. The hock sits above and behind the weight-bearing pads.
    const FVector Step=Pace(P,M,false,S);
    const FVector Hip=M.Spine.TransformPosition({-57.+.18*Step.X-3.4*M.Drive,
        S*19.3+.14*Step.Y,1.-3.2*M.Draw+2.5*M.Settle});
    const double Kick=M.Heavy*Window(P.Before+P.After,.51+.023*S,.852,.87,1.247-.041*S);
    const FVector Pads=FVector(-62.-5.31*S-13.6*Kick+14.*Slide,(22.8+19.*Slide+2.9*Kick)*S,
                               10.49+21.4*Kick+11.6*M.Evade+8.6*Kneel)+Step;
    const FVector Heel=Pads+FVector(-18.-Step.X*.21-6.*M.Draw-12.8*D,-1.42*S,
                                   32.-6.9*M.Duck-15.1*D-4.3*M.Leap+3.1*M.Drive);
    const FVector Folded(-35.4,34.1*S,21.4+FMath::Max(.0,Hip.Z-52.)*.82);
    const FVector Knee=FMath::Lerp(Joint(Hip,Heel,45.,46.,-1.,S),Folded,Fold);
    C.Part(Right?"RightThigh":"LeftThigh",Link(Hip,Knee,45.),[S](FBench& B){Haunch(B,S);});
    C.Part(Right?"RightCalf":"LeftCalf",Link(Knee,Heel,46.),Calf);
    C.Part(Right?"RightHock":"LeftHock",Link(Heel,Pads,36.),Hock);
    const double Curl=Step.Z*.037*FMath::Clamp(Step.X,-19.,17.)-19.1*Kick;
    C.Part(Right?"RightPad":"LeftPad",FTransform(Tilt(Curl,S*(5.+18.*D)),Pads),Pad);
}

static void Wings(FYardCreature& C,const FCritterPose& P,const FBeat& M,double S)
{
    const bool Right=S>0.;
    const double D=M.Down;
    const double Beat=Sn(M.T*3.62-.16*S)*M.Live;
    const double Trail=Sn(M.T*3.62-.69-.16*S)*M.Live;
    const double Lift=Window(P.Before,.28,.67,.75,1.)*(M.Strike+M.Cast);
    const double Fold=Ease(D,.12,.97);
    // The short rake answers with the far wing. The heavy downstroke
    // drives takeoff. The primaries trail the wrist on both reversals.
    const double Phase=P.Before+P.After;
    const double Dive=M.Strike*Window(Phase,.71-.21*M.Heavy,.977-.137*M.Heavy,
        1.07-.18*M.Heavy,1.63-.16*M.Heavy);
    const double TrailBeat=M.Strike*Window(Phase,.79-.18*M.Heavy,1.06-.105*M.Heavy,
        1.17-.17*M.Heavy,1.79-.14*M.Heavy);
    const double Flex=TrailBeat-Dive;
    const double Counter=S*M.Bank;
    const double Fan=19.+13.*M.Flare+15.*M.Guard+13.*M.Rear+11.*Lift+2.21*Beat;
    const double Spread=23.+2.67*M.Breath+2.3*Beat+42.*Dive+17.*M.Guard+
                        26.*M.Evade-14.*Lift+8.*M.Rear+39.*Fold+8.1*Counter-8.*M.Check;
    const double Pitch=-7.+3.17*Beat+3.43*M.Walk*Sn(2.*M.Step)+12.*Dive-
                       11.*Lift+7.6*M.Stun-3.8*S*M.Sweep+3.2*Fold+5.3*M.Drive-5.8*M.Settle;
    const FVector Root=M.Spine.TransformPosition({24.,21.7*S,22.});
    const FQuat Q=Tilt(Pitch,-S*Fan,-S*Spread);
    const FTransform Base(Q,Root);
    const double Drag=6.*M.Walk*Sn(M.Step-.28)+6.4*Trail+9.1*M.Stun;
    const FTransform Bend(Tilt(1.8+4.1*TrailBeat+Drag*.47+9.*Fold+8.1*Flex,
                               -S*(16.+12.*M.Flare+7.*M.Guard-6.4*Flex),
                               S*(3.2*M.Rest+5.5*Trail+2.4*M.Guard-26.*Fold-24.*Flex)),{-18.,17.*S,51.});
    C.Part(Right?"RightFold":"LeftFold",Base,[S](FBench& B){WingRoot(B,S);});
    C.Part(Right?"RightFlight":"LeftFlight",Bend*Base,[S](FBench& B){WingFan(B,S);});
    C.Socket(Right?"cuffR":"cuffL",(Bend*Base).TransformPosition({14.,7.*S,22.}));
    C.Socket(Right?"flightR":"flightL",(Bend*Base).TransformPosition({-80.,7.3*S,87.}));
}

static void Tail(FYardCreature& C,const FBeat& M)
{
    static const FName Names[]={"SwitchI","SwitchII","SwitchIII","SwitchIV","SwitchV","SwitchVI","SwitchVII"};
    FVector At=M.Spine.TransformPosition({-79.,0.,12.});
    for(int32 I=0;I<7;++I)
    {
        const double U=I/6.,W=M.T*2.47-3.12*U;
        const double Wave=Sn(W)*M.Live,Trail=Sn(W+1.1)*M.Live;
        const double Curl=-32.-21.*Sn(UE_DOUBLE_PI*U)+87.*U*U+16.*Wave+
                          17.3*M.Flare+12.1*M.Walk*Sn(M.Step-U*2.)-21.4*M.Leap+13.7*M.Settle*U;
        const double Yaw=186.+12.1*M.Rest+49.*Wave*U-39.*M.Sweep+27.*M.Guard+82.*U*M.Down;
        double Pitch=FMath::Lerp(Curl,-18.+24.*U,M.Down);
        // The tuft can brush the ground. Limit its trajectory before it
        // would pass beneath the paving, even through a low collapse.
        const double TailLength=I==6?49.:20.;
        const double Safety=I==6?12.4:6.7;
        const double Limit=FMath::Atan2(Safety-At.Z,TailLength)/Degree;
        Pitch=FMath::Max(Pitch,Limit);
        const FTransform Piece(Tilt(Pitch,Yaw,4.*Trail),At);
        C.Part(Names[I],Piece,[I](FBench& B){TailPiece(B,I);});
        At=Piece.TransformPosition({20.,0.,0.});
    }
}
}

void YardCreatures::Gryphon(FYardCreature& C,const FCritterPose& P)
{
    using namespace YardGryphon;
    const FBeat M(P);
    const double D=M.Down;
    const double Beat=Sn(2.*M.Step+.8)*M.Walk;
    const double Chant=M.Cast*M.Throw;
    const double Bash=M.Shove*M.Throw;
    const double Low=Ease(D,.16,.97);
    const FVector Breast=M.Spine.TransformPosition({39.,0.,12.});
    const FVector Brow=M.Spine.TransformPosition({
        65.+3.1*M.Breath-8.*M.Draw+9.*M.Throw+15.*Bash+30.*Low,
        2.1*M.Rest-7.12*M.Sweep-6.4*M.Stun+22.*Low,
        55.+1.76*M.Breath+2.2*Beat-19.*M.Guard+11.*M.Stun+6.*M.Rear-18.*Bash-52.*Low});
    const double Yaw=3.61*Sn(M.T*1.62)*M.Live+4.62*M.Rest+9.1*M.Draw-19.3*M.Stun+17.1*Low;
    const double Pitch=-10.+3.21*M.Breath+3.6*Beat+6.1*M.Sweep+18.4*M.Draw+14.6*M.Stun-
                       4.1*M.Guard+22.*M.Rear-24.6*Chant+3.7*Low;
    const double Roll=4.7*M.Rest+3.11*Sn(M.T*2.2)*M.Live+9.3*M.Stun-53.*Low;
    const FTransform Skull(Tilt(Pitch,Yaw,Roll),Brow);
    const double Gape=.31+.61*M.Breath+12.*M.Stun+16.*M.Draw+9.7*M.Sweep+
                      19.*M.Rear+9.*Chant+4.6*M.Walk+5.7*Low;
    const FTransform Mandible=FTransform(Tilt(-Gape),{7.,0.,-10.2})*Skull;
    C.Part("Barrel",M.Spine,Body);
    C.Part("Ruff",Link(Breast,Brow,52.),Ruff);
    C.Part("Crown",Skull,Head);
    C.Part("Bill",Mandible,Jaw);
    C.Socket("head",Brow);
    C.Socket("eyes",Skull.TransformPosition({12.6,0.,5.31}));
    C.Socket("chest",Breast);
    C.Socket("shield",M.Spine.TransformPosition({64.,0.,21.}));
    C.Socket("muzzle",Skull.TransformPosition({41.,0.,-11.}));
    const double Blink=M.T-3.41*FMath::FloorToDouble(M.T/3.41);
    const double Shut=FMath::Max(Ease(D,.2,.69),Window(Blink,2.76,2.84,2.87,2.949));
    for(double S:{-1.,1.})
    {
        const FTransform Eye(Tilt(0.),FVector(10.9,17.9*S,5.19)+FVector(-3.,-4.11*S,5.31)*(1.-Shut));
        C.Part(S>0.?"RightLid":"LeftLid",Eye*Skull,[S](FBench& B){Lid(B,S);});
        Legs(C,P,M,S);
        Wings(C,P,M,S);
    }
    Tail(C,M);
}

#include "ChapelGate.h"
#include "ChapelStonework.h"
#include "ChapelGround.inl"
#include "Components/PointLightComponent.h"

namespace TheklaGate
{
    using namespace TheklaStone;

    // An imagined parish church at the end of the Upper Lykos lane. The
    // stepped gable follows the trussed nave and two narrow side aisles.
    struct FExterior : FStonework
    {
        void Body();
        void Portal();
        void Roof();
        void Sanctuary();
        void Opening(FVector Foot,FVector U,FVector Out,double Radius,double Height);
        void Cover(FVector From,FVector To,int32 Rows);
    };

    void FExterior::Opening(FVector Foot,FVector U,FVector Out,double Radius,double Height)
    {
        const FVector Head=Foot+Z*Height,Side=U*Radius;
        Slab(Window,Foot-Side,Foot+Side,Head+Side,Head-Side,Out*3.);
        Drum(Window,Head,Head+Out*2.7,Radius,Radius,24);
        const double Edge=Radius*.37;
        for(int32 K:{-1,1})
        {
            const FVector Jamb=Foot+U*(K*(Radius+Edge*.5));
            Rail(Chalk,Jamb,Jamb+Z*Height,Edge,Edge);
            const FVector Pin=Foot+Side*(K*.33)+Out*4.;
            Rail(Brass,Pin,Pin+Z*(Height+Radius*.94),1.95,2.1);
        }
        for(int32 K=1;K<=3;++K)
        {
            const FVector Bar=Foot+Z*(Height*K/3.)+Out*5.;
            Rail(Iron,Bar-Side,Bar+Side,2.7,2.7);
        }
        Ring(Arch,Head+Out*2.,U,Z,Radius,Edge+3.,17.,13,HalfTurn,true);
        Ring(Chalk,Head+Out*10.,U,Z,Radius-1.,3.,5.,16,HalfTurn);
        const FVector Ledge=Foot-Z*4.,End=Side*1.63;
        Rail(Chalk,Ledge-End,Ledge+End,23.,9.);
    }

    void FExterior::Body()
    {
        // The surveyed grade changes by less than 6 cm over this plot.
        // A buried footing and a 2 cm sill keep both corners seated.
        Box(Brick,{550,0,177},1000,792,367);
        Box(Chalk,{550,0,18},1034,820,60,.77);
        Box(Chalk,{550,0,50},1042,829,11);
        Box(Wash,{550,0,413},1004,442,284);
        for(int32 S:{-1,1})
        {
            const FVector Out=Y*S;
            for(double H:{87.,245.,289.,318.})
                Box(Chalk,{550,S*397.,H},1003,11.,H==318.?14.:7.,.87);
            Box(Beam,{550,S*408.,334},1046,31,15,.76);
            Box(Brick,{550,S*220.,539},1004,12,26);
            Box(Chalk,{550,S*223.,523},1013,10,8);
            for(int32 I=0;I<=5;++I)
            {
                const double P=70.+192.*I;
                Box(Brick,{P,S*403.,191},39.,28.,278.,.85);
                Box(Chalk,{P,S*404.,66},47.,32.,24.);
                Box(Chalk,{P,S*404.,228},48.,32.,17.);
                Box(Chalk,{P,S*404.,319},44.,31.,15.);
                if(I==5)continue;
                const double Bay=P+96.;
                const FVector Spring(Bay,S*405.,225.);
                Ring(Arch,Spring,X,Z,76.,20.,26.,21,HalfTurn,true);
                Ring(Chalk,Spring+Out*12.,X,Z,74.,5.,7.,22,HalfTurn);
                Opening({Bay,S*406.,115},X,Out,24.,107.);
                for(int32 K:{-1,1})
                    Opening({Bay+K*31.,S*229.,454},X,Out,15.,46.);
            }
            // The shallow side wings sit back from the main west portal.
            const FVector Centre(42,S*308.,216.);
            Box(Wash,{49,S*307.,183},11,162,250,.81);
            Ring(Arch,Centre,Y,Z,74.,19.,21.,21,HalfTurn,true);
            for(int32 K:{-1,1})
                Box(Chalk,{40,S*308.+K*82.,135},21,17,164,.88);
            Opening({35,S*308.,116.},Y,-X,25.,95.);
            Box(Brick,{36,S*307.,313},20,174,25);
            Box(Chalk,{33,S*307.,331},30,185,12);
            Box(Brick,{41,S*206.,283},29,34,466);
            for(double H:{66.,236.,392.,524.})
                Box(Chalk,{34,S*206.,H},34,42,16);
            const FVector E(550.+S*502.,0,549.);
            Face(Wash,E-Y*221.,E+Y*221.,E+Z*132.,E+Z*132.,X*S);
            Box(Chalk,E-Z*9.,21,461,13.);
        }
        for(int32 K=-1;K<=1;++K)
            Opening({39,K*76.,416},Y,-X,21.,K?62.:81.);
        const FVector Seal(42,0,592.);
        Drum(Blue,Seal+X*7.,Seal-X*4.,37.,37.,28);
        Ring(Arch,Seal,Y,Z,36.,12.,21.,19,Turn,true);
        Ring(Gilt,Seal-X*7.,Y,Z,32.,4.,6.,24);
        Cross(Seal-X*6.,Y,Z,-X,25.,Gold);
    }

    void FExterior::Portal()
    {
        Box(White,{29,0,-4},58,337,12);
        Box(Dark,{39,0,120},21,235,236);
        for(int32 I=0;I<14;++I)
            Box(Door,{27,-104.+I*16.,120},9.,15.7,235.,Grain.FRandRange(.68f,.96f));
        const FVector Lintel(30,0,238.);
        // A transom with a sunburst of hammered bronze behind the cross.
        Box(Chalk,Lintel,29,295,13);
        for(int32 I=0;I<24;++I)
        {
            auto Ray=[&](int32 K)
            {
                const double A=HalfTurn*K/24.;
                return Y*FMath::Cos(A)+Z*FMath::Sin(A);
            };
            const FVector A=Ray(I),B=Ray(I+1);
            Face(Blue,Lintel,Lintel+A*114.,Lintel+B*114.,Lintel+B*114.,-X);
            if(I%2)Rail(Brass,Lintel-X*4.+A*83.,Lintel-X*4.+A*114.,3.,4.);
        }
        Ring(Arch,Lintel,Y,Z,112.,38.,41.,31,HalfTurn,true);
        Ring(White,Lintel-X*17.,Y,Z,108.,6.,13.,32,HalfTurn);
        Ring(Chalk,Lintel-X*13.,Y,Z,149.,9.,14.,36,HalfTurn);
        Ring(Red,Lintel-X*19.,Y,Z,143.,6.,8.,32,HalfTurn);
        const FVector Halo(24,0,291.);
        Ring(Gold,Halo,Y,Z,41.,4.,6.,28);
        Cross(Halo-X*2.,Y,Z,-X,34.,Gold);
        for(int32 S:{-1,1})
        {
            const FVector Base(27,S*132.,0);
            Box(White,Base+Z*16.,43,47,31);
            Box(White,Base+Z*225.,46,48,14);
            Drum(Red,Base+Z*31.,Base+Z*217.,17.,14.,16);
            for(double H:{30.,208.})
                Drum(Brass,Base+Z*H,Base+Z*(H+9.),19.,19.,16);
            for(double H:{24.,102.,207.})
            {
                Box(Iron,{20,S*59.,H},6,101,9);
                for(int32 K=0;K<5;++K)
                {
                    const FVector Pin(17,S*(16.+21.*K),H);
                    Drum(Brass,Pin,Pin-X*2.6,3.,1.7,8);
                }
            }
            const FVector Pull(23,S*31.,119.);
            Drum(Brass,Pull,Pull-X*6.,13.,10.,16);
            Drum(Gilt,Pull-X*6.,Pull-X*13.,6.,4.4,10);
            Ring(Brass,Pull-X*12.-Z*9.,Y,Z,9.,3.,4.,20);
            const FVector Plaque(20,S*56.,162.);
            Drum(Green,Plaque+X*4.,Plaque,31.,31.,24);
            Ring(Brass,Plaque,Y,Z,28.,4.,6.,24);
            Cross(Plaque-X*2.,Y,Z,-X,22.,Gilt);
            const FVector Bowl(15,S*204.,161.);
            Rail(Brass,Bowl+X*28.-Z*35.,Bowl-Z*8.,7.,7.);
            Drum(Brass,Bowl-Z*15.,Bowl,4.,12.,12);
            Drum(Gilt,Bowl,Bowl+Z*3.,12.6,12.6,12);
            Drum(Flame,Bowl+Z*3.,Bowl+Z*10.,2.,4.,8);
            Drum(Flame,Bowl+Z*10.,Bowl+Z*22.+Y*1.7,4.,.25,8);
            for(int32 K:{-1,1})Drum(Iron,Bowl+Y*(K*11.),Bowl+Y*(K*11.)+Z*30.,.95,.95,6);
            Drum(Brass,Bowl+Z*29.,Bowl+Z*41.,13.4,2.5,12);
        }
    }

    void FExterior::Cover(FVector From,FVector To,int32 Rows)
    {
        // Each course overlaps the one below. The barrel covers reach the
        // edge, leaving dark clay mouths just above the eaves.
        for(int32 K=0;K<Rows;++K)
        {
            const FVector A=FMath::Lerp(From,To,double(K)/Rows)+Z*2.;
            const FVector B=FMath::Lerp(From,To,(K+1.)/Rows);
            Slab(Clay,A+X*18.,A+X*1082.,B+X*1082.,B+X*18.,-Z*11.,Grain.FRandRange(.71f,.99f));
        }
        const FVector Along=(To-From).GetSafeNormal();
        for(int32 I=0;I<=48;++I)
        {
            const FVector Shift=X*(22.+22.*I)+Z*1.7;
            const FVector Mouth=From+Shift-Along*4.;
            Drum(Clay,Mouth,To+Shift,5.6,5.1,8,Grain.FRandRange(.68f,1.f));
            Drum(Dark,Mouth-Along*.27,Mouth,3.7,3.7,8);
        }
        for(double P:{26.,1074.})
            Rail(Beam,From+X*P-Z*15.,To+X*P-Z*15.,17.,21.);
    }

    void FExterior::Roof()
    {
        for(int32 S:{-1,1})
        {
            Cover({0,S*429.,352},{0,S*206.,450},9);
            Cover({0,S*248.,552},{0,0,691},10);
            Box(Beam,{550,S*224.,553},1047,32,25,.73);
            for(int32 End:{-1,1})
            {
                const FVector P(550.+End*500.,S*216.,350);
                Face(Brick,P,P+Y*(183.*S),P+Z*97.,P+Z*97.,X*End);
                const FVector R(550.+End*501.,0,674.);
                Rail(Chalk,R,R+FVector(0,S*222.,-121.),19.,23.);
            }
        }
        for(int32 I=0;I<23;++I)
        {
            const FVector A(17.+46.*I,0,692.);
            Drum(Clay,A,A+X*47.,12.,10.,10,Grain.FRandRange(.73f,1.f));
        }
        // Small bronze ridge cross with the same flared arms as the conch.
        Box(Brass,{82,0,717},10,10,47.);
        Cross({79,0,769},Y,Z,-X,43.,Brass);
    }

    void FExterior::Sanctuary()
    {
        const FVector O(1038,0,0);
        const auto Ray=[](int32 I)
        {
            const double A=HalfTurn*(I/14.-.5);
            return X*FMath::Cos(A)+Y*FMath::Sin(A);
        };
        for(int32 I=0;I<14;++I)
        {
            const FVector U=Ray(I),V=Ray(I+1);
            auto Course=[&](EFinish M,double Height,double Top,double Radius)
            {
                const FVector P=O+U*Radius,Q=O+V*Radius;
                Face(M,P+Z*Height,Q+Z*Height,Q+Z*Top,P+Z*Top,U+V);
            };
            Course(Brick,-9.,347.,137.);
            Course(Chalk,-11.,39.,142.);
            for(double H:{51.,230.,276.,315.})Course(Chalk,H,H+11.,138.);
            const FVector A=O+U*151.+Z*343.,B=O+V*151.+Z*343.,Top=O+Z*452.;
            Face(Clay,A,B,Top,Top,U+V+Z,.84);
            Drum(Clay,A,Top,4.8,3.,7);
            Rail(Beam,A-Z*6.,B-Z*6.,15.,16.);
        }
        for(int32 I:{3,7,11})
        {
            const FVector D=Ray(I);
            Opening(O+D*139.+Z*117.,Z^D,D,18.,84.);
        }
    }
}

bool FChapelGate::Begin(AActor& Owner,const FVector& Foot)
{
    using namespace TheklaGate;
    Release();
    if(!Owner.GetWorld()||Foot.ContainsNaN())return false;
    UProceduralMeshComponent* Mesh=FStonework::Prepare(Owner,Foot);
    Fabric=Mesh;
    FExterior B;
    B.Body();
    B.Portal();
    B.Roof();
    B.Sanctuary();
    TheklaGround::FPath Approach(B,Foot);
    Approach.Soil();
    Approach.Paving();
    Approach.Banks();
    Approach.Offerings();
    if(!B.Install(*Mesh)||!B.Glass||!Approach.Install(*Mesh)){Release();return false;}
    Windows=B.Glass;
    Mesh->RegisterComponent();
    if(!Mesh->IsRegistered()){Release();return false;}
    for(int32 I=0;I<2;++I)
    {
        auto* Lamp=NewObject<UPointLightComponent>(&Owner,NAME_None,RF_Transient);
        Lamp->SetMobility(EComponentMobility::Movable);
        Lamp->SetIntensityUnits(ELightUnits::Candelas);
        Lamp->SetAttenuationRadius(331.f);
        Lamp->SetSourceRadius(23.f);
        Lamp->SetCastShadows(false);
        Lamp->SetIndirectLightingIntensity(0.f);
        Lamp->SetVolumetricScatteringIntensity(.15f);
        Lamp->SetLightColor(FLinearColor(1.f,.48f,.144f),false);
        Lamp->SetWorldLocation(Foot+FVector(-28.,I?204.:-204.,176.));
        Lamp->SetIntensity(8.f);
        Lamp->RegisterComponent();
        Lanterns[I]=Lamp;
    }
    Tick(0.f,0.f,false);
    return true;
}

void FChapelGate::Tick(float Dt,float Dusk,bool Cured)
{
    Clock+=Dt;
    Warmth=FMath::FInterpTo(Warmth,Cured?1.f:0.f,Dt,2.f);
    const float Night=FMath::Clamp(Dusk,0.f,1.f);
    if(auto* Glass=Windows.Get())
    {
        const FLinearColor Glow=FMath::Lerp(FLinearColor(.097f,.233f,.325f),FLinearColor(.79f,.384f,.122f),Warmth);
        Glass->SetVectorParameterValue(TEXT("Glow"),Glow*(.58f+Night*.79f));
    }
    for(int32 I=0;I<2;++I)
        if(auto* Lamp=Lanterns[I].Get())
            Lamp->SetIntensity((8.f+4.f*Night+3.f*Warmth)*(1.f+.052f*FMath::Sin(8.9f*Clock+I*3.1f)));
}

void FChapelGate::Release()
{
    for(auto& Weak:Lanterns)
    {
        if(auto* Lamp=Weak.Get())Lamp->DestroyComponent();
        Weak.Reset();
    }
    // The lane and garden sections share the gate component.
    if(auto* Mesh=Fabric.Get())Mesh->DestroyComponent();
    Fabric.Reset();
    Windows.Reset();
    Clock=Warmth=0.f;
}

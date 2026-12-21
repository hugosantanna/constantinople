// Fictional chambers below Mangana. Included inside RegiaDelveHall.
// The room seed drives wear and offerings only. Combat supplies the plan.

void FStonework::InlaidWalk(double Start,double End)
{
    // Leave the middle of the aisle plain for the warning shapes. These
    // two narrow bands run just inside the bronze lips of the watercourses.
    Paving(Start,End,-146.,146.,4);
    const double Length=End-Start;
    const int32 Bays=FMath::RoundToInt(Length/79.);
    const double Pitch=Length/Bays;
    for(double S:{-1.,1.})
    {
        const FPanel Band({(Start+End)*.5,S*175.,0.},X*S,-Y*S);
        Tile(Band.Move(0.,0.,-1.07),Stone,Style->Field,Length-1.,57.);
        for(double Edge:{-25.,25.})
            Tile(Band.Move(0.,Edge,-.42),Marble,Style->Vein,Length-1.,5.);
        for(int32 I=0;I<Bays;++I)
        {
            const auto F=Band.Move((I+.5-Bays*.5)*Pitch,0.,-.27);
            if(Chamber->Theme==Veins)
            {
                const auto Wave=F.Move(0.,-13.);
                Arc(Wave,Marble,Style->Vein,25.,31.,0.,Pi,14);
                Arc(Wave,Marble,Teal,12.,19.,0.,Pi,10);
            }
            else if(Chamber->Theme==Hearth)
            {
                for(int32 J=-2;J<=2;++J)
                    if(Damage.FRand()>.24f)
                        Tile(F.Move(J*14.,J%2?7.:-7.),Marble,J%2?Style->Vein:Ash,13.,17.);
            }
            else if(Chamber->Theme==Leathers)
            {
                for(double K:{-1.,1.})
                {
                    const auto Hex=F.Move(K*18.,0.);
                    Arc(Hex,Marble,K<0.?Ash:Style->Vein,0.,17.,0.,Tau,6);
                    Arc(Hex.Move(0.,0.,.13),Marble,Style->Field,9.,11.,0.,Tau,6);
                }
            }
            else
            {
                const uint32 Hue=I%2?Style->Vein:Ash;
                Quad(Marble,Hue,Z,F.P(-34.,0.),F.P(0.,20.),F.P(34.,0.),F.P(0.,-20.));
                Arc(F.Move(0.,0.,.19),Marble,Style->Field,0.,12.,Pi*.25,Tau,4);
            }
        }
    }
}

void FStonework::Roundel()
{
    if(Chamber->Theme==Watchers&&!Chamber->Boss&&!Chamber->Treasure)
    {
        Garland();
        return;
    }
    const FPanel F({0.,0.,0.},Y,X);
    Tile(F.Move(0.,0.,-1.26),Marble,Ash,406.,406.);
    Arc(F.Move(0.,0.,-1.03),Stone,Style->Field,0.,193.,0.,Tau,80);
    Arc(F.Move(0.,0.,-.84),Marble,Style->Vein,184.,190.,0.,Tau,80);
    Arc(F.Move(0.,0.,-.84),Marble,Style->Vein,146.,151.,0.,Tau,80);
    for(int32 I=0;I<48;++I)
    {
        if(Damage.FRand()<(Chamber->Theme==Hearth?.28f:.06f))continue;
        const double A=Tau*I/48.;
        const uint32 Hue=I%3?(I%2?Teal:Slate):Chamber->Treasure?Ochre:Style->Vein;
        Arc(F.Move(0.,0.,-.65),Marble,Hue,155.,180.,A+.007,Tau/48.-.014,2);
    }
    // Curved wave crests in the cistern. The other courts use cut stone
    // rays, some stripped out of their beds in the ruined court.
    const int32 Rays=Chamber->Theme==Hearth?16:8;
    for(int32 I=0;I<Rays;++I)
    {
        const double A=Tau*I/Rays;
        if(Chamber->Theme==Veins)
        {
            auto Crest=[&](double T,double R)
            {
                return F.At+F.Ray(A+T*.91)*((1.-T)*72.+T*134.+R*20.*FMath::Sin(Pi*T))-Z*.48;
            };
            for(int32 J=0;J<12;++J)
            {
                const double T=(J+.02)/12.,U=(J+.96)/12.;
                Quad(Marble,I%2?Style->Vein:Ash,Z,Crest(T,-1.),Crest(U,-1.),Crest(U,1.),Crest(T,1.));
            }
        }
        else
        {
            if(Chamber->Theme==Hearth&&Damage.FRand()<.24f)continue;
            const auto Panel=FPanel(F.At-Z*.48,F.Ray(A-Pi*.5),F.Ray(A));
            const double Width=Rays==16?14.:29.;
            const FVector Tip=Panel.P(0.,I%2?114.:141.),Root=Panel.P(0.,43.);
            Face(Marble,Style->Vein,Z,Root,Panel.P(Width,82.),Tip);
            Face(Marble,I%2?Teal:Ash,Z,Root,Panel.P(-Width,82.),Tip);
        }
    }
    // A ring of spearheads for the Keeper, gold lozenges for the hoard.
    if(Chamber->Boss||Chamber->Treasure)
    {
        for(int32 I=0;I<8;++I)
        {
            const double A=Tau*(I+.5)/8.;
            const FPanel Emblem(F.At-Z*.39,F.Ray(A-Pi*.5),F.Ray(A));
            Quad(Marble,Chamber->Boss?Wine:Ochre,Z,Emblem.P(-10.,67.),Emblem.P(0.,56.),
                Emblem.P(10.,67.),Emblem.P(0.,Chamber->Boss?103.:80.));
        }
    }
    Arc(F.Move(0.,0.,-.36),Marble,Chamber->Boss?Wine:Slate,0.,54.);
    Arc(F.Move(0.,0.,-.19),Marble,Chamber->Treasure?Ochre:Style->Vein,44.,53.);
    Arc(F.Move(0.,0.,-.1),Marble,Chamber->Treasure?Ochre:Ash,0.,32.,0.,Tau,Chamber->Boss?8:4);
    for(int32 I=0;I<4;++I)
    {
        const auto Corner=F.Move((I%2?1.:-1.)*161.,(I/2?1.:-1.)*161.,-.46);
        Arc(Corner,Marble,Style->Field,0.,35.,0.,Tau,4);
        Arc(Corner.Move(0.,0.,.2),Marble,Style->Vein,0.,18.,0.,Tau,4);
    }
}

void FStonework::CofferMark(const FPanel& F)
{
    // The slab spans the same 270 cm bay as the other two landings.
    // The gold lock sits over the interaction centre, slightly further in.
    const FPanel Bay({945.,0.,-1.16},Y,X);
    Tile(Bay,Stone,Slate,268.,268.);
    for(double S:{-1.,1.})
    {
        Tile(Bay.Move(S*124.,0.,.48),Stone,Ash,18.,266.);
        Tile(Bay.Move(0.,S*124.,.48),Stone,Ash,228.,18.);
    }
    constexpr uint32 Gold=0xfcd684;
    Arc(F.Move(0.,0.,-.94),Marble,0x684467,0.,97.,0.,Tau,4);
    Arc(F.Move(0.,0.,-.66),Marble,Gold,87.,97.,0.,Tau,4);
    Arc(F.Move(0.,0.,-.58),Marble,0xbe94c5,79.,82.,0.,Tau,4);
    Tile(F.Move(0.,-11.,-.37),Marble,Gold,76.,31.);
    Tile(F.Move(0.,16.,-.37),Marble,Gold,76.,16.);
    for(double S:{-1.,1.})Tile(F.Move(S*23.,-1.,-.21),Marble,0xa05b43,7.,48.);
    Arc(F.Move(0.,3.,-.14),Marble,0x4e354f,0.,13.,0.,Tau,4);
    Arc(F.Move(0.,3.,-.05),Marble,Gold,0.,6.,0.,Tau,4);
}

void FStonework::CofferDoor(const FPanel& F)
{
    Portal(F,76.,149.);
    Box(F.Move(0.,10.,74.),Marble,Pearl,151.,20.,103.);
    Box(F.Move(0.,56.,74.),Oak,0xcfb4ac,132.,72.,74.);
    Box(F.Move(0.,26.,74.),Bronze,White,137.,9.,80.);
    Box(F.Move(0.,85.,74.),Gilt,White,137.,8.,80.);
    Box(F.Move(0.,91.,74.),Ember,White,131.,3.,75.);
    // Barrel lid with two beaten straps, capped at each end.
    const FVector Axis=F.P(0.,93.,74.);
    const FPanel End(Axis,F.N);
    for(int32 I=0;I<16;++I)
    {
        const FVector P=End.Ray(Pi*I/16.),Q=End.Ray(Pi*(I+1)/16.);
        auto Hoop=[&](EFinish M,double R,double Offset,double Width)
        {
            const FVector A=Axis+F.U*(Offset-Width*.5),B=A+F.U*Width;
            Quad(M,White,P+Q,A+P*R,B+P*R,B+Q*R,A+Q*R);
        };
        Hoop(Oak,37.,0.,132.);
        for(double S:{-1.,1.})Hoop(Gilt,38.,45.*S,12.);
    }
    for(double S:{-1.,1.})
    {
        Arc({Axis+F.U*(S*66.),-F.N*S},Oak,Pearl,0.,37.,0.,Pi,16);
        Box(F.Move(45.*S,60.,112.),Gilt,White,12.,66.,5.);
        for(double H:{38.,71.})Tube(Bronze,Pearl,F.P(45.*S,H,114.),F.P(45.*S,H,118.),4.,3.,8);
    }
    const auto Lock=F.Move(0.,80.,115.);
    Arc(Lock,Gilt,White,0.,27.,0.,Tau,4);
    Arc(Lock.Move(0.,0.,1.),Marble,0x563651,0.,19.,0.,Tau,4);
    Arc(Lock.Move(0.,0.,2.),Ember,White,0.,9.,0.,Tau,4);
    const auto Seal=F.Move(0.,172.,4.);
    Arc(Seal,Marble,0x754876,0.,44.,0.,Tau,4);
    Arc(Seal.Move(0.,0.,2.),Gilt,White,31.,44.,0.,Tau,4);
    Arc(Seal.Move(0.,0.,3.),Ember,White,0.,14.,0.,Tau,4);
}

void FStonework::Chapel(const FPanel& F,int32 Bay)
{
    // Every bay stays on the gallery side of the last plait. Even along
    // the low diagonal camera the eye can see past the lamp to the paving.
    if(Chamber->Theme==Hearth)
    {
        // Missing voussoirs expose the uneven brick core. Keep the loose
        // blocks on the gallery shelf, outside the steering rectangle.
        for(int32 I=-3;I<=3;++I)
        {
            const double Rise=Dice(46.,98.)+FMath::Abs(I)*36.;
            const double D=Dice(17.,39.);
            Box(F.Move(49.*I,Rise*.5,D),Brick,I%2?Ash:Slate,48.,Rise,2.*D+2.);
            Box(F.Move(49.*I,Rise+7.,D),Clay,Pearl,47.,13.,2.*D+6.);
        }
        for(double S:{-1.,1.})
        {
            const double A=S*Dice(.16,.36);
            const FPanel Fallen(F.P(123.*S,26.,101.),F.Ray(A),F.Ray(A+Pi*.5));
            Box(Fallen,Marble,0xa3998b,106.,41.,54.);
            Box(Fallen.Move(32.*S,0.),Stone,Pearl,12.,49.,60.);
        }
        const FVector Foot=F.P(0.,0.,81.);
        Tube(Stone,Slate,Foot-Z*6.,Foot+Z*19.,50.,47.,8);
        Tube(Bronze,Pearl,Foot+Z*19.,Foot+Z*72.,32.,19.,8);
        Tube(Gilt,Ash,Foot+Z*67.,Foot+Z*74.,26.,28.,8);
        Tube(Bronze,White,Foot+Z*74.,Foot+Z*104.,23.,49.,12);
        Tube(Gilt,White,Foot+Z*102.,Foot+Z*109.,50.,51.,12);
        const bool Spent=Bay!=0&&Damage.FRand()<.41f;
        Tube(Spent?Stone:Ember,Spent?Shadow:White,Foot+Z*109.,Foot+Z*111.,43.,42.,12);
        if(!Spent)for(int32 I=-2;I<=2;++I)
        {
            const auto Root=Foot+F.U*(I*15.)+Z*110.;
            const auto Bend=Root+Z*Dice(17.,32.)-F.U*6.;
            Tube(Ember,White,Root,Bend,9.,6.,6);
            Tube(Ember,White,Bend,Bend+Z*Dice(11.,31.)+F.U*11.,6.,.37,6);
        }
        return;
    }
    if(Chamber->Theme==Veins)
    {
        Portal(F,127.,114.);
        // A barred conduit feeds a raised catch basin. Only the existing
        // floor gutters have a moving surface and carry lightning.
        for(int32 I=-4;I<=4;++I)
        {
            const double U=I*25.;
            const double H=113.+FMath::Sqrt(124.*124.-U*U);
            Box(F.Move(U,H*.5,8.),Bronze,Teal,6.,H,9.);
        }
        for(double H:{79.,159.})Box(F.Move(0.,H,15.),Bronze,Ash,233.,8.,9.);
        Arc(F.Move(0.,116.,21.),Marble,Style->Field,0.,54.);
        Arc(F.Move(0.,116.,22.),Bronze,Pearl,41.,51.);
        Tube(Bronze,Ash,F.P(0.,116.,20.),F.P(0.,116.,52.),24.,20.,16);
        Tube(Gilt,Pearl,F.P(0.,116.,50.),F.P(0.,116.,56.),23.,23.,16);
        const bool Dry=Bay!=0&&Damage.FRand()<.34f;
        Arc(F.Move(0.,116.,57.),Dry?Bronze:Stone,Dry?Teal:Shadow,0.,18.,0.,Tau,16);
        Box(F.Move(0.,15.,74.),Marble,Teal,250.,42.,108.);
        Box(F.Move(0.,42.,121.),Stone,Pearl,250.,16.,16.);
        for(double S:{-1.,1.})Box(F.Move(117.*S,42.,66.),Stone,Ash,16.,16.,92.);
        const FPanel Pool(F.P(0.,37.,67.),F.U,-F.N);
        if(Dry)
        {
            Box(F.Move(0.,116.,61.),Bronze,White,42.,8.,7.);
            for(int32 I=0;I<7;++I)
            {
                const auto Chip=Pool.P(Dice(-95.,95.),Dice(-34.,34.),-1.);
                Tube(Stone,I%2?Ash:Slate,Chip,Chip+Z*Dice(3.,8.),12.,7.,5);
            }
            return;
        }
        Tile(Pool,Marble,0x427681,219.,93.);
        for(double R:{14.,28.})Arc(Pool.Move(0.,-12.,.38),Marble,0x9badb1,R,R+2.4,0.,Tau,20);
        // Aim the spout down at the lip. The first bend must be wider
        // than the jet or its inside faces fold back through the throat.
        auto Jet=[&](double T)
        {
            const FVector Tangent=(F.N*(28.+92.*T)+Z*22.).GetSafeNormal();
            return FPanel(F.P(0.,111.-28.*T-46.*T*T,57.+22.*T),F.U,Tangent);
        };
        for(int32 I=0;I<8;++I)
        {
            const auto P=Jet(I/8.),Q=Jet((I+1)/8.);
            const double R=9.-I*.47,S=R-.47;
            for(int32 J=0;J<8;++J)
            {
                const double A=Tau*J/8.,B=Tau*(J+1)/8.;
                Quad(Marble,J%3?0x74abb2:0xa6d0cf,P.Ray(A)+P.Ray(B),
                    P.At+P.Ray(A)*R,P.At+P.Ray(B)*R,Q.At+Q.Ray(B)*S,Q.At+Q.Ray(A)*S);
            }
        }
        return;
    }
    if(Chamber->Theme==Leathers)
    {
        Portal(F,119.,115.);
        // A red marble shrine in a pale colonnade. The inlaid face and
        // its pitched canopy are both visible from above.
        const uint32 Red=Style->Field;
        Box(F.Move(0.,9.,72.),Marble,Pearl,221.,30.,107.);
        Box(F.Move(0.,33.,73.),Marble,Red,206.,18.,101.);
        for(double S:{-1.,1.})
        {
            const FVector Shaft=F.P(80.*S,42.,75.);
            Tube(Marble,Pearl,Shaft,Shaft+Z*11.,24.,19.,16);
            Tube(Marble,Red,Shaft+Z*11.,Shaft+Z*141.,17.,14.,16);
            Tube(Gilt,White,Shaft+Z*141.,Shaft+Z*147.,16.,16.,16);
            Tube(Marble,Pearl,Shaft+Z*147.,Shaft+Z*167.,16.,26.,12);
            const FPanel Eave(F.P(S*54.,238.,73.),F.Ray(-S*.38),F.Ray(Pi*.5-S*.38));
            Box(Eave,Marble,Red,120.,15.,85.);
            Box(Eave.Move(0.,0.,43.),Gilt,White,119.,5.,4.);
        }
        Box(F.Move(0.,214.,73.),Marble,Pearl,218.,10.,103.);
        Box(F.Move(0.,116.,43.),Marble,Red,101.,148.,38.);
        const auto Cross=F.Move(0.,125.,63.);
        Arc(Cross,Gilt,White,36.,42.);
        Tile(Cross.Move(0.,-9.,1.),Marble,Pearl,15.,114.);
        Tile(Cross.Move(0.,0.,1.3),Marble,Pearl,77.,15.);
        Arc(Cross.Move(0.,0.,2.),Gilt,White,0.,17.,0.,Tau,4);
        return;
    }
    if(Bay%2)
    {
        Burial(F,Damage.FRand()>.27f,2);
        return;
    }
    // The hanging oil lamps in the votive gallery alternate with tombs.
    Portal(F,111.,116.);
    Box(F.Move(0.,17.,69.),Marble,0xb7aa99,218.,46.,99.);
    Box(F.Move(0.,45.,69.),Marble,Pearl,225.,10.,107.);
    Box(F.Move(0.,248.,48.),Bronze,Pearl,17.,12.,94.);
    const FVector Lamp=F.P(0.,135.,80.);
    for(double S:{-1.,1.})Tube(Gilt,Pearl,F.P(0.,245.,80.),Lamp+F.U*(S*45.),2.,2.,6);
    Tube(Bronze,Pearl,Lamp-Z*31.,Lamp,11.,47.,18);
    Tube(Gilt,White,Lamp,Lamp+Z*6.,48.,48.,18);
    Tube(Ember,White,Lamp+Z*6.,Lamp+Z*16.,33.,25.,16);
    for(int32 I=-5;I<=5;++I)
    {
        if(I&&Damage.FRand()<.23f)continue;
        const FVector Foot=F.P(I*17.,50.,I%2?71.:97.);
        const FVector Wick=Foot+Z*Dice(15.,44.);
        Tube(Marble,Pearl,Foot,Wick,5.,4.5,8);
        Tube(Ember,White,Wick,Wick+Z*10.+F.U*2.,2.8,.28,6);
    }
}

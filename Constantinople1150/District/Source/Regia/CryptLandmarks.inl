// Original, fictional reliefs after Hugo's Daphne1150 rooms 3, 8, 9 and
// 12 (Undercroft 1150, adapted in DaphneExpeditions.md). No palace anchors
// or collision actors. F is the wall face in chamber-local centimetres.
void FStonework::Landmark(const FPanel& F,int32 Place)
{
    // A separate stream lets us repair a prop without moving the cracks,
    // extinguishing a neighbouring lamp or changing any encounter roll.
    const FRandomStream Saved=Damage;
    Damage.Initialize(int32(Chamber->Seed^(0x9e3779b9u*uint32(Place+1))));
    switch(Chamber->Theme)
    {
    case Watchers: Watch(F,Place);break;
    case Veins: Assay(F,Place);break;
    case Hearth: Smithy(F,Place);break;
    case Leathers: Tannery(F,Place);break;
    }
    Damage=Saved;
}

void FStonework::Watch(const FPanel& F,int32 Place)
{
    if(Place==1)
    {
        // Iron bier under a bronze wreath. Two trestles carry the weight,
        // three straps run up both slopes of the folded lid.
        Portal(F,115.,124.);
        const auto Wreath=F.Move(0.,164.,9.);
        Arc(Wreath,Bronze,Pearl,48.,58.);
        for(int32 I=0;I<12;++I)
            Arc({Wreath.At+Wreath.Ray(I*Pi/6.)*53.+F.N*2.,F.U},Gilt,Pearl,0.,7.,0.,Tau,4);
        for(double S:{-1.,1.})
        {
            Box(F.Move(76.*S,12.,68.),Oak,Pearl,23.,36.,94.);
            Box(F.Move(76.*S,27.,68.),Bronze,Ash,28.,9.,97.);
        }
        Box(F.Move(0.,53.,68.),Bronze,Slate,216.,45.,80.);
        Box(F.Move(0.,76.,68.),Bronze,Pearl,224.,7.,87.);
        for(double S:{-1.,1.})
        {
            auto Roof=[&](double XPos,double Out){return F.P(XPos,99.-Out*.45,68.+S*Out);};
            Quad(Bronze,Ash,Z,Roof(-112.,0.),Roof(112.,0.),Roof(112.,43.5),Roof(-112.,43.5));
            Face(Bronze,Slate,F.U*S,F.P(S*112.,79.,25.),F.P(S*112.,79.,111.),F.P(S*112.,99.,68.));
            for(double U:{-85.,0.,85.})
                Quad(Gilt,Ash,Z,Roof(U-4.,0.)+Z,Roof(U+4.,0.)+Z,Roof(U+4.,43.)+Z,Roof(U-4.,43.)+Z);
            const auto Handle=F.Move(S*27.,51.,110.);
            Tube(Gilt,Ash,Handle.At-F.N*3.,Handle.At+F.N*5.,10.,8.);
            Arc(Handle.Move(0.,-6.,6.),Bronze,Pearl,9.,13.,0.,Tau,14);
        }
        for(double U:{-85.,0.,85.})Box(F.Move(U,55.,109.),Gilt,Ash,8.,50.,6.);
        // One folded end of the pall still falls over the head of the bier.
        for(double U:{-73.,-61.,-49.})
        {
            const uint32 Dye=U==-61.?Wine:0x783f43;
            const double Rise=U==-61.?2.:0.;
            const FVector Crown=F.P(U,101.+Rise,68.),Fold=F.P(U,81.+Rise,113.);
            const FVector Ends=F.P(U,35.+Rise,116.);
            const FVector Width=F.U*5.9;
            Quad(Marble,Dye,Z,Crown-Width,Crown+Width,Fold+Width,Fold-Width);
            Quad(Marble,Dye,F.N,Fold-Width,Fold+Width,Ends+Width,Ends-Width);
            Tube(Gilt,Pearl,Ends-Width,Ends+Width,1.7,1.7,6);
        }
        return;
    }

    // Three stone witnesses. A staff, an offering and a tablet distinguish
    // their hands even when the camera is too far away to read their faces.
    Portal(F,89.,151.);
    Box(F.Move(0.,7.,66.),Stone,Slate,174.,26.,114.);
    Box(F.Move(0.,24.,66.),Marble,Pearl,151.,10.,101.);
    Tube(Bronze,Teal,F.P(0.,193.,1.),F.P(0.,193.,43.),33.,31.,24);
    Arc(F.Move(0.,193.,44.),Gilt,Pearl,25.,30.,0.,Tau,24);
    struct FCut { double Height,Width,Depth; };
    const FCut Shape[]={{34.,34.,23.},{42.,37.,24.},{74.,31.,22.},{101.,24.,19.},
        {117.,22.,17.},{142.,27.,21.},{159.,31.,22.},{169.,26.,16.},{175.,12.,11.},
        {181.,10.,10.},{185.,12.,14.},{197.,15.,16.},{207.,14.,15.},{214.,9.,10.},{216.,1.,1.}};
    auto Carve=[&](int32 Row,double Angle)
    {
        const auto& Cut=Shape[Row];
        const double Fold=Row<8?2.5*FMath::Sin(10.*Angle+.37*Row+Place):0.;
        const double Lean=Row<5?(Place==2?-1.:1.)*(5.-Row):0.;
        return F.P(Lean+(Cut.Width+Fold)*FMath::Sin(Angle),Cut.Height,
                   62.+(Cut.Depth+Fold)*FMath::Cos(Angle));
    };
    for(int32 Row=0;Row+1<int32(UE_ARRAY_COUNT(Shape));++Row)
    for(int32 I=0;I<24;++I)
    {
        const double A=Tau*I/24.,B=Tau*(I+1)/24.;
        const auto Out=F.U*FMath::Sin(A)+F.N*FMath::Cos(A);
        const uint32 Hue=Row>=12?0xaaa399:Row==3?0xb3a990:Row<4?0xc2b8a6:Pearl;
        Quad(Marble,Hue,Out,Carve(Row,A),Carve(Row,B),Carve(Row+1,B),Carve(Row+1,A));
        if(Row==13)Face(Marble,Hue,Z,Carve(14,A),Carve(14,B),F.P(0.,216.,62.));
    }
    const FVector Nose=F.P(0.,193.,85.);
    Face(Marble,0xaba397,-Z,Nose,F.P(-4.,191.,76.),F.P(4.,191.,76.));
    Tube(Stone,Slate,F.P(-4.,187.,76.),F.P(4.,187.,76.),.8,.8,6);
    for(double S:{-1.,1.})
    {
        Face(Marble,Pearl,F.N,Nose,F.P(S*4.,191.,76.),F.P(0.,202.,77.));
        Tube(Stone,Slate,F.P(S*3.,197.,78.),F.P(S*10.,198.,75.),1.,.65,6);
        Tube(Marble,Pearl,F.P(S*2.,200.,77.),F.P(S*12.,200.,72.),2.,1.2,6);
        Box(F.Move(S*14.,34.,72.),Marble,0xc1b39e,15.,11.,40.);
        const FVector Elbow=F.P(S*32.,126.,69.);
        const auto Palm=F.P(S*(Place==0?36.:16.),Place==3?137.:127.,97.);
        Tube(Marble,Pearl,F.P(S*25.,162.,61.),Elbow,13.,10.,10);
        Tube(Marble,0xcac1b2,Elbow,Palm,11.,7.,10);
        Tube(Marble,Pearl,Palm-F.N*3.,Palm+F.N*8.,7.,5.,8);
    }
    for(double H:{0.,7.})
    {
        const auto Lapel=F.P(1.,148.+H,85.);
        Tube(Marble,0xd4c8ae,F.P(-23.,159.+H,73.),Lapel,5.,4.,8);
        Tube(Marble,0xd4c8ae,Lapel,F.P(22.,156.+H,75.),4.,5.,8);
    }
    Tube(Gilt,Pearl,F.P(19.,155.,74.),F.P(19.,155.,84.),7.,5.,10);
    if(Place==0)
    {
        Tube(Bronze,Pearl,F.P(-37.,29.,99.),F.P(-37.,208.,99.),3.6,3.6,8);
        Arc(F.Move(-37.,214.,99.),Gilt,White,7.,11.,0.,Tau,16);
    }
    else if(Place==2)
    {
        Tube(Marble,Ash,F.P(0.,128.,96.),F.P(0.,141.,96.),11.,25.,12);
        Tube(Gilt,Pearl,F.P(0.,140.,96.),F.P(0.,144.,96.),25.,26.,12);
        Arc({F.P(0.,144.5,96.),F.U,-F.N},Marble,Slate,0.,21.,0.,Tau,12);
    }
    else
    {
        Box(F.Move(0.,139.,95.),Bronze,Pearl,35.,47.,8.);
        Tile(F.Move(0.,139.,100.),Marble,Ash,28.,39.);
        for(double H:{132.,139.,146.})Tile(F.Move(0.,H,101.),Stone,Slate,18.,2.);
    }
}

void FStonework::Assay(const FPanel& F,int32 Place)
{
    // The blue is reflective stone. No glow or water material on the ore.
    auto Crystal=[&](FVector Base,FVector Axis,double R)
    {
        FVector U,V;
        Axis.GetSafeNormal().FindBestAxisVectors(U,V);
        const FPanel Cut(Base,U,V);
        constexpr uint32 Hues[]={0x2f608e,0x5299cb,0x295eae,0x78b4d0,0x406da1};
        const FVector Rim=Base+Axis*.69;
        for(int32 I=0;I<5;++I)
        {
            const FVector A=Cut.Ray(I*Tau/5.)*R,B=Cut.Ray((I+1)*Tau/5.)*R;
            Quad(Marble,Hues[I],A+B,Base+A,Base+B,Rim+B*.86,Rim+A*.86);
            Face(Marble,I%2?0xa6cbe1:0x579ae1,Axis,Rim+A*.86,Rim+B*.86,Base+Axis);
        }
    };
    const double S=Damage.FRand()<.5f?-1.:1.;
    Box(F.Move(0.,132.,5.),Stone,0x697273,321.,270.,14.);
    struct FVein { double U,H,Radius; };
    auto Seam=[&](const FVein* Path,int32 N)
    {
        for(int32 J=0;J+1<N;++J)
        {
            const auto A=Path[J],B=Path[J+1];
            auto Edge=[&](FVein P,double Offset)
            {
                return F.P(S*P.U,P.H+Offset*P.Radius,13.+(Offset==0.?P.Radius*.68:0.));
            };
            for(double K:{-1.,1.})
            {
                Quad(Stone,Slate,F.N,Edge(A,K*1.4),Edge(B,K*1.4),Edge(B,K),Edge(A,K));
                Quad(Marble,K<0.?0x344e74:0x487fad,F.N,Edge(A,K),Edge(B,K),Edge(B,0.),Edge(A,0.));
            }
            if(A.Radius<9.)continue;
            for(int32 I=-1;I<=1;++I)
                Crystal(F.P(S*A.U+A.Radius*I*.63,A.H,16.),
                    F.N*Dice(30.,53.)+F.U*(I*18.)+Z*Dice(-8.,25.),Dice(6.,12.));
        }
    };
    const FVein Main[]={{-159.,116.,2.},{-138.,151.,6.},{-102.,182.,21.},{-61.,162.,8.},
        {-34.,171.,5.},{-11.,212.,19.},{21.,184.,11.},{52.,170.,13.},{89.,187.,8.},
        {112.,142.,7.},{127.,129.,24.},{159.,108.,2.}};
    const FVein Fork[]={{-102.,182.,10.},{-66.,218.,13.},{-77.,264.,1.}};
    const FVein Spur[]={{52.,170.,9.},{98.,232.,14.},{147.,262.,1.}};
    Seam(Main,UE_ARRAY_COUNT(Main));
    Seam(Fork,UE_ARRAY_COUNT(Fork));
    if(Place!=1)Seam(Spur,UE_ARRAY_COUNT(Spur));
    if(Place%2)
    {
        // An unworked ledge opposite the assay bench.
        for(int32 I=-4;I<=4;++I)
        {
            const FVector At=F.P(I*31.,-6.,Dice(53.,84.));
            const double H=Dice(21.,46.);
            Tube(Stone,I%2?Ash:Slate,At,At+Z*H,32.,23.,6);
            Crystal(At+Z*(H-3.),F.U*Dice(-15.,15.)+F.N*12.+Z*Dice(27.,73.),Dice(10.,19.));
        }
        return;
    }
    for(double K:{-1.,1.})
    {
        for(double L:{-1.,1.})
            Tube(Oak,Pearl,F.P(K*77.,-6.,74.+L*33.),F.P(K*69.,82.,74.+L*23.),7.,6.,7);
        Box(F.Move(0.,69.,74.+K*24.),Oak,Ash,154.,16.,8.);
    }
    for(double K:{-1.,1.})Box(F.Move(K*75.,22.,74.),Oak,Pearl,9.,11.,65.);
    Box(F.Move(0.,23.,74.),Oak,Pearl,159.,11.,9.);
    for(int32 I=-1;I<=1;++I)Box(F.Move(0.,85.,74.+I*27.),Oak,I?Pearl:White,186.,8.,26.);
    for(int32 I=-1;I<=1;++I)
    {
        const FVector At=F.P(I*59.,89.,I?62.:90.);
        if(I==1)
        {
            Tube(Stone,Slate,At,At+Z*24.,13.,20.,12);
            Tube(Gilt,Ash,At+Z*19.,At+Z*22.,20.,20.,12);
            Tube(Marble,0x36568e,At+Z*24.,At+Z*25.,15.,14.,12);
            Tube(Marble,Pearl,At+Z*21.,At+Z*47.+F.U*21.,6.,4.,9);
            continue;
        }
        Tube(Bronze,Pearl,At,At+Z*9.,15.,25.,14);
        Tube(Gilt,Ash,At+Z*9.,At+Z*12.,25.,26.,14);
        Tube(Stone,Slate,At+Z*12.,At+Z*13.,21.,20.,14);
        for(int32 J=-1;J<=1;++J)
            Crystal(At+Z*12.+F.U*(J*9.),F.U*(J*6.)+Z*Dice(9.,22.),6.);
    }
    for(int32 J=-2;J<=2;++J)
        Crystal(F.P(-57.+J*11.,89.,103.),F.N*4.+Z*Dice(4.,12.),4.8);
    const FVector Seat=F.P(127.*S,44.,86.);
    for(int32 I=0;I<3;++I)
    {
        const auto Leg=F.U*FMath::Cos(I*Tau/3.)+F.N*FMath::Sin(I*Tau/3.);
        Tube(Oak,Ash,Seat+Leg*24.-Z*50.,Seat+Leg*14.,4.,3.,7);
    }
    Tube(Oak,Pearl,Seat,Seat+Z*7.,23.,24.,14);
}

void FStonework::Smithy(const FPanel& F,int32 Place)
{
    constexpr uint32 Iron=0x838794,Coal=0x37363e;
    if(Place%2==0)
    {
        // One jamb has lost its upper courses. Leave the surviving bricks
        // of the fire arch cantilevered over a bed of ash and clinker.
        Box(F.Move(0.,109.,10.),Brick,Coal,293.,228.,24.);
        Box(F.Move(0.,24.,75.),Stone,Slate,286.,60.,103.);
        for(double S:{-1.,1.})
        {
            const int32 Rows=S<0.?5:2;
            for(int32 J=0;J<Rows;++J)
                Box(F.Move(S*107.,66.+J*25.,73.),Clay,J%2?Ash:Pearl,58.,24.,Dice(86.,106.));
            Box(F.Move(S*107.,85.+(Rows-1)*25.,72.),Stone,Ash,67.,13.,110.);
        }
        const auto Spring=F.Move(0.,190.,24.);
        for(int32 J=0;J<5;++J)
        {
            const double A=Pi-J*.179;
            const FVector P=Spring.Ray(A-.005),Q=Spring.Ray(A-.174);
            const FVector T=F.N*(94.-7.*J),L=Spring.At;
            const FVector B=L+P*76.,C=L+P*112.,D=L+Q*112.,E=L+Q*76.;
            Quad(Clay,J%2?Ash:Pearl,F.N,B+T,C+T,D+T,E+T);
            Quad(Stone,Slate,-P-Q,B,E,E+T,B+T);
            Quad(Brick,Ash,P+Q,C,D,D+T,C+T);
            Quad(Clay,Slate,P-Q,B,C,C+T,B+T);
            Quad(Clay,Ash,Q-P,E,D,D+T,E+T);
        }
        for(int32 J=0;J<31;++J)
        {
            const auto CoalAt=F.P(Dice(-65.,65.),54.,Dice(37.,102.));
            const bool Hot=Place==0&&J%5==0;
            Tube(Hot?Ember:Stone,Hot?White:J%3?Coal:Slate,CoalAt,
                CoalAt+Z*Dice(6.,21.)+F.U*5.,Dice(8.,14.),6.,6);
        }
        // Two arms of the tongs meet on a rivet at the front of the bed.
        const auto Hinge=F.P(23.,60.,114.);
        for(double K:{-1.,1.})
        {
            Tube(Bronze,Iron,F.P(-42.,58.,114.+K*8.),Hinge,2.4,2.,6);
            Tube(Bronze,Iron,Hinge,F.P(49.,58.,114.-K*6.),2.,3.,6);
        }
        Tube(Gilt,Pearl,Hinge-Z*5.,Hinge+Z*5.,4.,4.,8);
        return;
    }

    // The silhouette of the horn and the waist reads above the stump
    // from the two oblique bearings. A hammer lies across the working face.
    Box(F.Move(0.,132.,9.),Brick,Slate,287.,271.,20.);
    Box(F.Move(0.,187.,29.),Oak,Pearl,264.,18.,22.);
    for(int32 J=-2;J<=2;++J)
    {
        const double U=J*51.;
        Tube(Bronze,Pearl,F.P(U,187.,37.),F.P(U,187.,60.),5.,5.,8);
        if(J%2)
        {
            const auto Pivot=F.P(U,116.,49.);
            for(double S:{-1.,1.})
            {
                Tube(Bronze,Ash,F.P(U+S*11.,193.,49.),Pivot,2.5,3.,7);
                Tube(Bronze,Iron,Pivot,F.P(U-S*12.,93.,49.),4.,2.,7);
            }
            Tube(Gilt,Pearl,Pivot-F.N*5.,Pivot+F.N*5.,5.,4.,8);
        }
        else
        {
            const FVector Root=F.P(U,180.,53.);
            Tube(Oak,Ochre,Root,Root+F.U*Dice(-14.,14.)-Z*Dice(62.,102.),4.,3.,8);
            Box(F.Move(U,175.,53.),Bronze,Iron,32.,16.,15.);
            Box(F.Move(U-12.,175.,53.),Bronze,Pearl,8.,20.,19.);
        }
    }
    const FVector Block=F.P(-28.,0.,88.);
    Tube(Oak,Pearl,Block-Z*6.,Block+Z*55.,38.,30.,13);
    for(double H:{7.,43.})
        Tube(Bronze,Ash,Block+Z*H,Block+Z*(H+6.),H<10.?39.:33.,H<10.?38.:32.,13);
    Box({Block+Z*60.,F.U},Bronze,Iron,59.,10.,39.);
    Tube(Bronze,Iron,Block+Z*65.,Block+Z*77.,26.,14.,8);
    Tube(Bronze,Iron,Block+Z*77.,Block+Z*89.,14.,28.,8);
    Box({Block+Z*95.,F.U},Bronze,Pearl,76.,13.,31.);
    Tube(Bronze,Ash,Block+F.U*35.+Z*94.,Block+F.U*78.+Z*99.,10.,1.,10);
    Tube(Oak,Pearl,Block-F.U*29.+Z*105.,Block+F.U*18.+Z*105.,3.5,3.,8);
    Box({Block+F.U*14.+Z*107.,F.U},Bronze,Iron,11.,11.,28.);
    for(int32 J=0;J<5;++J)
    {
        const auto Bar=F.P(84.+11.*J,-6.,82.);
        Tube(Bronze,J%2?Iron:Ash,Bar,Bar-F.N*39.+Z*Dice(98.,159.),5.,4.,6);
    }
}

void FStonework::Tannery(const FPanel& F,int32 Place)
{
    // Damp plaster and hexagonal tiles extend only as far as the rack.
    Box(F.Move(0.,127.,4.),Stone,0xb8b6a0,324.,266.,16.);
    Box(F.Move(0.,-1.,68.),Stone,Slate,318.,8.,118.);
    double Stain=47.;
    for(int32 I=-8;I<8;++I)
    {
        const double U=20.*I,H=Dice(28.,108.);
        Quad(Stone,I%2?0x697468:0x73817b,F.N,F.P(U,0.,13.),F.P(U+20.,0.,13.),
             F.P(U+20.,H,13.),F.P(U,Stain,13.));
        Stain=H;
    }
    for(int32 I=-7;I<=7;++I)
    for(int32 J=-2;J<2;++J)
    {
        const FPanel TileTop(F.P(18.*I,3.35,65.+(J+(I%2?.5:1.))*20.8),F.U,-F.N);
        Arc(TileTop,Marble,(J+I)%3?Ash:Teal,0.,11.6,0.,Tau,6);
    }
    for(double S:{-1.,1.})
    {
        Box(F.Move(S*145.,117.,46.),Oak,Ash,16.,234.,22.);
        Box(F.Move(S*145.,16.,46.),Bronze,Pearl,20.,11.,26.);
    }
    Box(F.Move(0.,219.,51.),Oak,Pearl,316.,21.,26.);
    const bool Shelf=Place%2!=0;
    if(Shelf)
    {
        Box(F.Move(0.,51.,81.),Oak,Pearl,291.,11.,76.);
        for(double S:{-1.,1.})
        {
            Box(F.Move(S*129.,27.,103.),Oak,Ash,11.,52.,13.);
            for(int32 J=0;J<2;++J)
            {
                const auto Roll=F.Move(S*63.,69.,63.+J*28.);
                Tube(Stone,J?0xb16b49:0x794538,Roll.P(-48.,0.),Roll.P(48.,0.),13.,13.,12);
                for(double K:{-1.,1.})Tube(Bronze,Teal,Roll.P(27.*K,0.),Roll.P(32.*K,0.),14.,14.,12);
            }
        }
    }
    constexpr uint32 Skins[]={0xb77853,0x874438,0xce925b,0x9f6343};
    for(int32 I=-1;I<=1;++I)
    {
        const auto Hide=F.Move(91.*I,197.,72.);
        const double Length=Shelf?Dice(76.,96.):Dice(130.,161.);
        const double Twist=Dice(0.,Tau);
        const uint32 Hue=Skins[Damage.RandRange(0,3)];
        for(double S:{-1.,1.})
        {
            Tube(Bronze,Ash,Hide.P(S*13.,22.,-14.),Hide.P(S*13.,22.,7.),3.,3.,7);
            Tube(Bronze,Teal,Hide.P(S*13.,22.,7.),Hide.P(S*13.,-6.,7.),2.,2.,7);
            Tube(Bronze,Pearl,Hide.P(S*13.,-6.,7.),Hide.P(S*13.,-6.,-4.),3.,3.,7);
        }
        // A scalloped outline and a few long folds. The turned edges have
        // thickness, so an oblique view sees the cut and the darker back.
        constexpr double Width[]={19.,26.,42.,34.,31.,33.,39.,35.,27.};
        auto Skin=[&](int32 Row,int32 Col)
        {
            const double T=Row*.125,U=Col*.2-1.;
            const double Fold=FMath::Cos(8.*U+Twist+T*1.9);
            return Hide.P(U*Width[Row]+1.2*T*Fold,-T*Length+T*T*(1.2*Fold+2.5*U*U),
                T*(11.+5.*U)+Fold*(1.5+4.2*T));
        };
        const FVector Back=F.N*1.8;
        for(int32 J=0;J<8;++J)
        for(int32 K=0;K<10;++K)
        {
            const auto A=Skin(J,K),B=Skin(J,K+1),C=Skin(J+1,K+1),D=Skin(J+1,K);
            Quad(Stone,Hue,F.N,A,B,C,D);
            Quad(Stone,0x754335,-F.N,A-Back,B-Back,C-Back,D-Back);
            if(!K)Quad(Stone,Ochre,-F.U,A,D,D-Back,A-Back);
            if(K==9)Quad(Stone,Ochre,F.U,B,C,C-Back,B-Back);
            if(!J)Quad(Stone,Ash,Z,A,B,B-Back,A-Back);
            if(J==7)Quad(Stone,Ochre,-Z,D,C,C-Back,D-Back);
        }
    }
}

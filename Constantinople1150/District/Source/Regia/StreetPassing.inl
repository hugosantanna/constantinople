// Short paths around queues and stationary visitors. Height bytes cover the
// local set of occupied parcels. Empty cells include the swept wall margin
// from bounds.topology. Ground is in cm, with 0 reserved for obstructions.
bool APassers::FindPassingRoute(FNeighbour& N,const FVector& Walker,bool Evening)
{
    if(Floors.IsEmpty()||!N.Home.Resident()||N.Pause>0.f)return false;
    constexpr int32 Radius=32,Span=2*Radius+1,Count=Span*Span;
    const int32 Mid=Radius*Span+Radius;
    const FStreetFloor* Floor=nullptr;
    int32 CX=0,CY=0;
    for(const FStreetFloor& F:Floors)
    {
        const double U=(N.Location.X-F.X)/F.Step,V=(N.Location.Y-F.Y)/F.Step;
        if(U<0.||V<0.||U>=F.Width||V>=F.Height)continue;
        CX=FMath::RoundToInt(U);
        CY=FMath::RoundToInt(V);
        if(CX<Radius||CY<Radius||CX+Radius>=F.Width||CY+Radius>=F.Height)continue;
        const uint8 Cell=Visits[F.Offset+CY*F.Width+CX];
        if(!Cell||FMath::Abs((int32(Cell)-152)*.5+F.Datum-N.Location.Z)>21.)continue;
        Floor=&F;
        break;
    }
    if(!Floor)return false;
    const float FloorStep=Floor->Step;
    int32 Prev[Count],Queue[Count];
    uint8 Level[Count];
    for(int32 Y=0;Y<Span;++Y)
    {
        int32 K=Floor->Offset+(CY+Y-Radius)*Floor->Width+CX-Radius;
        for(int32 X=0;X<Span;++X)
        {
            Level[Y*Span+X]=Visits[K+X];
            Prev[Y*Span+X]=INDEX_NONE;
        }
    }
    const FVector Corner(Floor->X+(CX-Radius)*FloorStep,Floor->Y+(CY-Radius)*FloorStep,Floor->Datum);
    auto Exclude=[&](const FVector& P,float Size)
    {
        const FVector Local=P-Corner;
        const int32 X0=FMath::RoundToInt(Local.X/FloorStep);
        const int32 Y0=FMath::RoundToInt(Local.Y/FloorStep);
        const int32 Steps=FMath::CeilToInt(Size/FloorStep)+1;
        for(int32 Y=FMath::Max(0,Y0-Steps);Y<=FMath::Min(Span-1,Y0+Steps);Y++)
        for(int32 X=FMath::Max(0,X0-Steps);X<=FMath::Min(Span-1,X0+Steps);X++)
            if(FMath::Square(X*FloorStep-Local.X)+FMath::Square(Y*FloorStep-Local.Y)<FMath::Square(Size))
                Level[Y*Span+X]=0;
    };
    const uint8 Ground=Level[Mid];
    if(!Ground)return false;
    constexpr double PersonalSpace=62.;
    const bool WalkerNear=FMath::Abs(N.Location.Z-Walker.Z)<173.;
    const bool Crowded=WalkerNear&&FVector::DistSquared2D(N.Location,Walker)<FMath::Square(PersonalSpace);
    if(WalkerNear)
    {
        // The visitor can approach closer than the planner's 62 cm
        // buffer. At a narrow door that can leave the origin as an
        // island. Preserve one outward step on surveyed floor so a
        // neighbour can back away without walking through the visitor.
        constexpr int32 Step[]={-1,1,-Span,Span};
        const uint8 Adjacent[]={Level[Mid-1],Level[Mid+1],Level[Mid-Span],Level[Mid+Span]};
        Exclude(Walker,PersonalSpace);
        if(Crowded)
        {
            for(int32 I=0;I<UE_ARRAY_COUNT(Step);++I)
            {
                const int32 K=Mid+Step[I];
                const FVector P=Corner+FVector((K%Span)*FloorStep,(K/Span)*FloorStep,0.);
                if((P.X-N.Location.X)*(N.Location.X-Walker.X)+(P.Y-N.Location.Y)*(N.Location.Y-Walker.Y)>0.)
                    Level[K]=Adjacent[I];
            }
        }
    }
    for(const auto& Person:Neighbours)
        if(&Person!=&N&&!Person.bAway&&!(Evening&&Person.bDay)&&FMath::Abs(N.Location.Z-Person.Location.Z)<140.f
            &&FVector::DistSquared2D(N.Location,Person.Location)<FMath::Square(545.))Exclude(Person.Footprint(),52.f+Person.ExtraRadius());
    Level[Mid]=Ground;
    Prev[Mid]=Mid;
    int32 End=1;
    Queue[0]=Mid;
    for(int32 J=0;J<End;++J)
    {
        int32 K=Queue[J];
        if(K%Span==0||K%Span==Span-1||K<Span||K>=Count-Span)continue;
        for(int32 DY=-1;DY<=1;DY++)
        for(int32 DX=-1;DX<=1;DX++)
        {
            const int32 NextCell=K+DX+DY*Span;
            if(Prev[NextCell]!=INDEX_NONE||!Level[NextCell]||FMath::Abs(int32(Level[NextCell])-int32(Level[K]))>40)continue;
            if(DX&&DY&&(!Level[K+DX]||!Level[K+DY*Span]))continue;
            Prev[NextCell]=K;
            Queue[End++]=NextCell;
        }
    }
    // Resume at the farthest reachable sample within this patch. Do not
    // shortcut a visit, reverse through an errand or skip anyone's home.
    int32 Target=INDEX_NONE,Goal=INDEX_NONE;
    N.Yielding=false;
    int32 At=N.Next;
    for(int32 I=0;I<8;++I)
    {
        const FVector Offset=N.Course[At]-Corner;
        const int32 X=FMath::RoundToInt(Offset.X/FloorStep);
        const int32 Y=FMath::RoundToInt(Offset.Y/FloorStep);
        if(X<1||Y<1||X>=Span-1||Y>=Span-1)break;
        const int32 Cell=Y*Span+X;
        if(Prev[Cell]!=INDEX_NONE&&Cell!=Mid&&FMath::Abs((int32(Level[Cell])-152)*.5-Offset.Z)<20.
            &&(!Crowded||FVector::DistSquared2D(N.Course[At],Walker)>=FMath::Square(PersonalSpace)))
        {
            Target=At;
            Goal=Cell;
        }
        if(N.Wait[At]>0.f)break;
        At=(At+N.Home.Step+N.Course.Num())%N.Course.Num();
    }
    // Stopped nose to nose in a narrow passage. Yield to the walker
    // already in it by backing to a wider place on the same leg. No
    // retreat can cross a task, even during a dusk change of direction.
    if(Target==INDEX_NONE&&N.Stuck>1.38f)
    {
        int32 Back=N.Next;
        const int32 Num=N.Course.Num();
        const FVector Onward=(N.Course[Back]-N.Base).GetSafeNormal2D();
        for(int32 I=0;I<6;++I)
        {
            Back=(Back+Num-N.Home.Step)%Num;
            if(N.Wait[Back]>0.f)break;
            const FVector Offset=N.Course[Back]-Corner;
            const int32 X=FMath::RoundToInt(Offset.X/FloorStep);
            const int32 Y=FMath::RoundToInt(Offset.Y/FloorStep);
            if(X<1||Y<1||X>=Span-1||Y>=Span-1)break;
            const int32 Cell=Y*Span+X;
            const FVector Vector=N.Course[Back]-N.Location;
            if(Prev[Cell]!=INDEX_NONE&&Vector.Dot(Onward)<-41.&&FMath::Abs((int32(Level[Cell])-152)*.5-Offset.Z)<20.
                &&(!Crowded||FVector::DistSquared2D(N.Course[Back],Walker)>=FMath::Square(PersonalSpace)))
            {
                Target=Back;
                Goal=Cell;
                if(Vector.Size2D()>135.&&N.Margins[Back]>42.f)break;
            }
        }
        if(Target!=INDEX_NONE)N.Yielding=true;
    }
    if(Target==INDEX_NONE)return false;
    auto Place=[&](int32 K)
    {
        return Corner+FVector((K%Span)*FloorStep,(K/Span)*FloorStep,(int32(Level[K])-152)*.5);
    };
    N.Bypass.Reset();
    N.Bypass.Add(N.Course[Target]);
    // Collapse straight runs. Short diagonal connections at a corner
    // retain both adjacent ground tests.
    for(int32 Cell=Goal;Prev[Cell]!=Mid;Cell=Prev[Cell])
    {
        const int32 K=Prev[Cell];
        if((Cell-K)!=(K-Prev[K]))N.Bypass.Add(Place(K));
    }
    N.Rejoin=Target;
    N.BlockedTime=0.f;
    return true;
}

void APassers::FollowPassingRoute(FNeighbour& N,const FVector& Walker,bool Evening,float Dt)
{
    const auto& Rig=Rigs[N.Costume];
    N.Stuck+=Dt;
    N.MaxStuck=FMath::Max(N.MaxStuck,N.Stuck);
    const FVector Target=N.Bypass.Last();
    const FVector To=Target-N.Location;
    const float Length=To.Size2D();
    const FVector Dir=To.GetSafeNormal2D();
    float Turn=FMath::FindDeltaAngleDegrees(N.Heading,float(Dir.Rotation().Yaw));
    N.Heading+=FMath::Clamp(Turn,-208.f*Dt,208.f*Dt);
    N.Facing=Dir;
    const float Pace=Rig.Stride*N.Motion*N.Scale/Rig.Walk.Duration;
    const float Wanted=Pace*FMath::Clamp((140.f-FMath::Abs(Turn))/101.f,0.f,1.f);
    N.Speed=FMath::FInterpConstantTo(N.Speed,Wanted,Dt,297.f);
    const float Step=FMath::Min(Length,N.Speed*Dt);
    const bool Reached=Length<Step+.025f;
    const FVector P=Reached?Target:(N.Location+To*(Step/Length));
    auto Obstructed=[&](const FVector& O,double Size)
    {
        if(FMath::Abs(O.Z-P.Z)>168.)return false;
        return FVector::DistSquared2D(P,O)<FMath::Min(Size*Size,FVector::DistSquared2D(N.Location,O));
    };
    bool Waiting=Obstructed(Walker,56.);
    if(!Waiting)
    for(const auto& Other:Neighbours)
    {
        if(&N==&Other||Other.bAway||(Evening&&Other.bDay))continue;
        if(Obstructed(Other.Footprint(),48.+Other.ExtraRadius())){Waiting=true;break;}
    }
    if(Waiting)
    {
        N.Speed=0.f;
        N.BlockedTime+=Dt;
        if(N.BlockedTime>.24f&&Time>=N.RetryAt)
        {
            N.RetryAt=Time+.19f+float(N.Home.Seed%13)*.012f;
            FindPassingRoute(N,Walker,Evening);
        }
    }
    else
    {
        N.Progress+=Step;
        N.Location=N.Last=P;
        N.Walk=FMath::Frac(N.Walk+Step/(Rig.Stride*N.Scale));
        if(Step>Dt*12.f)N.Stuck=0.f;
        N.BlockedTime=0.f;
        if(Reached)
        {
            N.Bypass.Pop(EAllowShrinking::No);
            if(N.Bypass.Num()==0)
            {
                N.Base=N.Location;
                N.Offset=N.Detour=FVector::ZeroVector;
                N.Pause=N.Wait[N.Rejoin];
                N.Next=N.Rejoin;
                N.Rejoin=INDEX_NONE;
                N.Halt=N.Until=0.f;
                if(N.Pause>0.f)N.Speed=0.f;
                if(N.Yielding){N.Yielding=false;N.Pause=.51f+float(N.Home.Seed%18)*.05f;}
                Arrive(N);
            }
        }
    }
    N.WalkAlpha=FMath::FInterpConstantTo(N.WalkAlpha,N.Speed>3.f?1.f:0.f,Dt,5.f);
}

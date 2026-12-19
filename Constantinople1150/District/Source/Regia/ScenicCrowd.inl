// Independent presentation for non-playable quarter roads and forum courses.
// The ordinary roster remains authoritative for collision, voices, activities,
// greetings, tasks, torches and proximity. No scenic slot enters Neighbours.
struct FRegiaScenic
{
    static constexpr int32 Capacity=64;
    static constexpr int32 Home=4,Outbreak=8;
    struct FPerson
    {
        int32 Lane=0,Costume=0,Flags=0,Slot=INDEX_NONE;
        float Offset=0.f,Phase=0.f,Scale=1.f;
    };
    struct FPoint
    {
        FVector3f Site=FVector3f::ZeroVector;
        float Run=0.f,Heading=0.f,Bearing=0.f;
    };
    struct FCircuit
    {
        TArray<FPoint> Path;
        FVector Centre=FVector::ZeroVector;
        double Radius=0.;
        int32 First=0,Count=0,Square=0,Role=0;
        float Speed=0.f,DoorYaw=0.f;

        // The closing point is appended when reading the level. Phase is a
        // function of city time alone, regardless of previous culling.
        FVector At(const FPerson& P,double Clock,float* Heading=nullptr) const
        {
            if(Path.Num()==1)
            {
                if(Heading)*Heading=Path[0].Heading;
                return FVector(Path[0].Site);
            }
            const double Total=Path.Last().Run;
            const float Run=float(FMath::Fmod(Clock*Speed+P.Offset*Total,Total));
            int32 A=0,B=Path.Num()-1;
            while(B-A>1)
            {
                const int32 Middle=(A+B)/2;
                if(Path[Middle].Run<=Run)A=Middle;
                else B=Middle;
            }
            const auto& U=Path[A];
            const auto& V=Path[B];
            const float Blend=(Run-U.Run)/(V.Run-U.Run);
            if(Heading)
            {
                // Only turn within half a stride of a bend. A long compressed
                // straight must not inherit the heading of its end arcs.
                const float Ease=FMath::Min(52.f,.5f*(V.Run-U.Run));
                const float Before=FMath::Max(0.f,1.f-(Run-U.Run)/Ease);
                const float After=FMath::Max(0.f,1.f-(V.Run-Run)/Ease);
                *Heading=U.Bearing+Before*FMath::FindDeltaAngleDegrees(U.Bearing,U.Heading)
                                   +After*FMath::FindDeltaAngleDegrees(U.Bearing,V.Heading);
            }
            return FVector(FMath::Lerp(U.Site,V.Site,Blend));
        }
    };
    struct FSlot
    {
        FNeighbour Figure;
        int32 Person=INDEX_NONE;
        double Updated=-1.,NextStep=0.;
        float Dissolve=0.f;
        bool bKeep=false;
    };
    struct FChoice { int32 Person; float Score; };
    struct FGroup
    {
        int32 From=0,End=0;
        FVector Centre=FVector::ZeroVector;
        double Radius=0.;
    };
    TArray<FGroup> Groups;
    TArray<FCircuit> Lanes;
    TArray<FPerson> People;
    TArray<FSlot> Pool;
    TArray<FChoice> Choices;
    double Clock=0.,NextQuery=0.;
    FVector LastEye=FVector::ZeroVector,LastAim=FVector::ZeroVector;
    float LastFov=0.f;
    bool bNight=false,bAerial=false;
    int32 NightCount=0,Queries=0,Cursor=0,Selected=0;
    int32 Count=0,Peak=0,Moving=0,Rendered=0,PeakRendered=0,PeakChoices=0;
    int32 Entries=0,Changes=0,Poses=0,Frames=0,PeakNight=0,PeakMoving=0;
    int32 MarketPeaks[4]={};
    double Travel=0.,Cost=0.,MaxCost=0.;
    FVector Crypt=FVector::ZeroVector;
    float Reach=0.f,Front=0.f,LastFront=0.f;
    double DuskAt=0.;
    bool bHoming=false,bClosing=false;
    int32 DayCount=0,Houses=0,Dead=0,GoingHome=0,Roaming=0;
    int32 PeakDead=0,PeakHomes=0,Arrived=0,WrongHour=0;

    // The final normal-speed circuit ends on its first point, directly in
    // front of the measured house door. Its arrival time is independent of
    // whether the camera saw the start of the return.
    double HomeTime(const FCircuit& Lane,const FPerson& P) const
    {
        const double Start=DuskAt+P.Phase*8.;
        const double Length=Lane.Path.Last().Run;
        double Run=FMath::Fmod(Start*Lane.Speed+P.Offset*Length,Length);
        if(Run<0.)Run+=Length;
        return Start+(Length-Run)/Lane.Speed;
    }
    // The source guards leave the crypt before the front reaches the roads.
    // A short screen-door transition uses the same clock in both directions.
    float Exposure(const FVector& Site,float Phase) const
    {
        if(Front>=1.f)return 1.f;
        const float Delay=.955f*float(FVector::Dist2D(Site,Crypt))/Reach+.018f*Phase;
        const float T=FMath::Clamp((Front-Delay)*48.f,0.f,1.f);
        return T*T*(3.f-2.f*T);
    }

    bool Read(TArray<uint8>& Source,int32 ModelCount)
    {
        FMemoryReader Input(Source);
        int32 Version=0,Number=0;
        Input<<Version<<Number;
        if(Input.IsError()||(Version!=115091&&Version!=115092)||Number<1||Number>16384)return false;
        if(Version==115092)
        {
            float X=0.f,Y=0.f;
            Input<<X<<Y<<Reach;
            if(Input.IsError()||!FMath::IsFinite(X)||!FMath::IsFinite(Y)||!(Reach>0.f&&Reach<1000000.f))
                return false;
            Crypt=FVector(X,Y,0.);
        }
        Lanes.Reserve(Number);
        FBox GroupBox(ForceInit);
        for(int32 I=0;I<Number;++I)
        {
            auto& Lane=Lanes.AddDefaulted_GetRef();
            int32 Num=0;
            float Facing=0.f;
            Input<<Num<<Lane.Count<<Lane.Square<<Lane.Speed<<Facing;
            if(Input.IsError()||Lane.Square<0||Lane.Square>4||Lane.Count<1||Lane.Count>1024||
               People.Num()+Lane.Count>100000||Num<1||Num>16384||!FMath::IsFinite(Facing)||
               (Num==1?(Lane.Speed!=0.f||Lane.Count!=1):(Num<3||!(Lane.Speed>40.f&&Lane.Speed<200.f)))||
               Input.TotalSize()-Input.Tell()<int64(12)*Num+int64(20)*Lane.Count)return false;
            FBox Box(ForceInit);
            Lane.Path.Reserve(Num+1);
            for(int32 K=0;K<Num;++K)
            {
                auto& Pt=Lane.Path.AddDefaulted_GetRef();
                Input<<Pt.Site.X<<Pt.Site.Y<<Pt.Site.Z;
                if(Input.IsError()||Pt.Site.ContainsNaN()||Pt.Site.GetAbsMax()>1000000.f)return false;
                Box+=FVector(Pt.Site);
            }
            Lane.Centre=Box.GetCenter();
            Lane.Radius=Box.GetExtent().Size();
            Lane.DoorYaw=Facing;
            // Frontage walks are packed in block order. Reject whole groups
            // before evaluating any individual, including in the inner city.
            GroupBox+=Box.GetCenter()-Box.GetExtent();
            GroupBox+=Box.GetCenter()+Box.GetExtent();
            if((I+1)%32==0||I+1==Number)
            {
                auto& Group=Groups.AddDefaulted_GetRef();
                Group.From=I-I%32;
                Group.End=I+1;
                Group.Centre=GroupBox.GetCenter();
                Group.Radius=GroupBox.GetExtent().Size();
                GroupBox=FBox(ForceInit);
            }
            if(Num==1)Lane.Path[0].Heading=Facing;
            else
            {
                float Run=0.f;
                for(int32 K=0;K<Num;++K)
                {
                    auto& Pt=Lane.Path[K];
                    const FVector3f In=Pt.Site-Lane.Path[(K+Num-1)%Num].Site;
                    const FVector3f Out=Lane.Path[(K+1)%Num].Site-Pt.Site;
                    const float Step=Out.Size2D();
                    if(Step<.05f||Run+Step<=Run)return false;
                    const FVector3f Tangent=In.GetSafeNormal2D()+Out.GetSafeNormal2D();
                    Pt.Heading=FMath::RadiansToDegrees(FMath::Atan2(Tangent.Y,Tangent.X));
                    Pt.Bearing=FMath::RadiansToDegrees(FMath::Atan2(Out.Y,Out.X));
                    Pt.Run=Run;
                    Run+=Step;
                }
                FPoint End=Lane.Path[0];
                End.Run=Run;
                Lane.Path.Add(End);
            }
            Lane.First=People.Num();
            for(int32 K=0;K<Lane.Count;++K)
            {
                auto& P=People.AddDefaulted_GetRef();
                P.Lane=I;
                Input<<P.Costume<<P.Flags<<P.Offset<<P.Phase<<P.Scale;
                if(Input.IsError()||P.Costume<0||P.Costume>=ModelCount||P.Flags<0||
                   (P.Flags>3&&(Version!=115092||(P.Flags!=Home&&P.Flags!=(Outbreak|1))))||
                   !(P.Scale>.8f&&P.Scale<1.2f&&P.Phase>=0.f&&P.Phase<=1.f&&P.Offset>=0.f&&P.Offset<=1.f))
                    return false;
                const int32 Role=P.Flags&(Home|Outbreak);
                if(K==0)Lane.Role=Role;
                if(Role!=Lane.Role||(Role&&(Lane.Square||Num<3)))return false;
                if(Role==Home&&(Lane.Count!=1||Lane.Path.Last().Run/Lane.Speed>41.f))return false;
                if(Role==Home)++Houses;
                if(Role==Outbreak)++Dead;
                else ++DayCount;
                NightCount+=P.Flags&1;
            }
        }
        Pool.Reserve(Capacity);
        return Input.AtEnd()&&!Input.IsError();
    }

    void Select(const FVector& Eye,const FRotator& View,float Fov,float Aspect,
                int32 Regular,bool Aerial,bool Evening)
    {
        const FRotationMatrix Axes(View);
        const FVector Aim=Axes.GetScaledAxis(EAxis::X);
        if(Clock<NextQuery&&Evening==bNight&&Aerial==bAerial&&FMath::Abs(Front-LastFront)<.006f&&
           FMath::Abs(Fov-LastFov)<2.f&&
           FVector::DistSquared(Eye,LastEye)<FMath::Square(430.)&&Aim.Dot(LastAim)>.997)return;
        LastEye=Eye;
        LastAim=Aim;
        LastFov=Fov;
        LastFront=Front;
        bNight=Evening;
        bAerial=Aerial;
        ++Queries;
        NextQuery=Clock+.091;
        // Padded view edges and longer exit thresholds let peripheral people
        // arrive before a fast turn and reduce replacements at the boundary.
        const FVector Across=Axes.GetScaledAxis(EAxis::Y);
        const FVector Up=Axes.GetScaledAxis(EAxis::Z);
        const double H=FMath::Tan(FMath::DegreesToRadians(.5*FMath::Clamp(double(Fov),12.,139.)));
        const double V=H/FMath::Max(1.,double(Aspect));
        const double Range=(Aerial?32000.:15800.)*FMath::Clamp(.91/H,.87,1.58);
        Choices.Reset();
        for(const auto& Group:Groups)
        {
          if(FVector::DistSquared(Group.Centre,Eye)>FMath::Square(Range*1.12+Group.Radius+200.))continue;
          for(int32 J=Group.From;J<Group.End;++J)
          {
            const auto& Lane=Lanes[J];
            if((Lane.Role==Home&&(Evening||bClosing))||(Lane.Role==Outbreak&&(!Evening||Front<=0.f)))continue;
            const FVector Mid=Lane.Centre-Eye;
            if(Mid.SizeSquared()>FMath::Square(Range*1.12+Lane.Radius+200.)||
               Aim.Dot(Mid)<-Lane.Radius-2300.)continue;
            for(int32 K=Lane.First;K<Lane.First+Lane.Count;++K)
            {
                const auto& P=People[K];
                if(Evening&&!(P.Flags&1))continue;
                if(Lane.Role==Home&&bHoming&&Clock>=HomeTime(Lane,P))
                {
                    if(P.Slot!=INDEX_NONE)++Arrived;
                    continue;
                }
                const bool Retain=P.Slot!=INDEX_NONE;
                const FVector Site=Lane.At(P,Clock);
                if(Lane.Role==Outbreak&&Exposure(Site,P.Phase)<=0.f)continue;
                const FVector Delta=Site+FVector(0.,0.,98.*P.Scale)-Eye;
                const double R2=Delta.SizeSquared();
                if(R2>FMath::Square(Retain?Range*1.12:Range))continue;
                const double Forward=Delta.Dot(Aim);
                const double Right=FMath::Abs(Delta.Dot(Across)),High=FMath::Abs(Delta.Dot(Up));
                const double Extra=FMath::Max(Right-Forward*H,High-Forward*V);
                const double Dist=FMath::Sqrt(R2);
                if(Dist>1950.&&(Forward<0.||Extra>160.+Forward*(Retain?.23:.12)))continue;
                const double Edge=Extra>100.&&Dist>1950.?4600.:0.;
                const double Score=Dist+(Dist-Forward)*.58+Edge-(Retain?1270.:0.)-(Lane.Square?860.:0.);
                Choices.Add(FChoice{K,float(Score)});
            }
          }
        }
        const int32 Limit=FMath::Max(Aerial?24:12,(Aerial?Capacity:36)-FMath::Max(0,Regular-36));
        PeakChoices=FMath::Max(PeakChoices,Choices.Num());
        Selected=FMath::Min(Limit,Choices.Num());
        Choices.Sort([](const FChoice& A,const FChoice& B){
            return A.Score==B.Score?A.Person<B.Person:A.Score<B.Score;
        });
        for(auto& Slot:Pool)Slot.bKeep=false;
        for(int32 K=0;K<Selected;++K)
        {
            const int32 Index=People[Choices[K].Person].Slot;
            if(Index!=INDEX_NONE)Pool[Index].bKeep=true;
        }
        for(auto& Slot:Pool)
        {
            if(Slot.Person==INDEX_NONE||Slot.bKeep)continue;
            People[Slot.Person].Slot=INDEX_NONE;
            Slot.Person=INDEX_NONE;
            if(auto* Body=Slot.Figure.Body.Get())Body->SetVisibility(false);
            Slot.Figure.bVisible=false;
        }
        Cursor=0;
    }

    // Reuse a compatible costume before rebinding a mesh. New components and
    // mesh changes are bounded per frame, even after a cross-city teleport.
    void Assign()
    {
        int32 ChangesLeft=4;
        for(;Cursor<Selected;++Cursor)
        {
            const int32 Id=Choices[Cursor].Person;
            auto& P=People[Id];
            if(P.Slot!=INDEX_NONE)continue;
            int32 Free=INDEX_NONE;
            for(int32 I=0;I<Pool.Num();++I)
            {
                if(Pool[I].Person!=INDEX_NONE)continue;
                Free=I;
                if(Pool[I].Figure.Costume==P.Costume)break;
            }
            if(Free==INDEX_NONE||Pool[Free].Figure.Costume!=P.Costume)
            {
                if(ChangesLeft<=0)break;
                --ChangesLeft;
            }
            if(Free==INDEX_NONE)
            {
                if(Pool.Num()>=Capacity)break;
                Free=Pool.AddDefaulted();
            }
            auto& Slot=Pool[Free];
            P.Slot=Free;
            Slot.Person=Id;
            Slot.Updated=-1.;
            Slot.NextStep=0.;
            auto& N=Slot.Figure;
            if(auto* Body=N.Body.Get();Body&&N.Costume!=P.Costume)
            {
                ++Changes;
                N.Requested=INDEX_NONE;
            }
            N.Costume=P.Costume;
            N.Scale=P.Scale;
            N.Expression=(P.Flags&2)?1:0;
            N.WalkAlpha=Lanes[P.Lane].Speed>0.f?1.f:0.f;
            N.NextPose=-1.f;
            ++Entries;
        }
    }
};

int32 APassers::CastScenic(const FString& Courses)
{
#if WITH_EDITOR
    TArray<uint8> Bytes;
    FRegiaScenic CheckData;
    if(!FFileHelper::LoadFileToArray(Bytes,*Courses)||!CheckData.Read(Bytes,Models.Num()))return 0;
    ScenicCourses=MoveTemp(Bytes);
    MarkPackageDirty();
    return CheckData.DayCount;
#else
    return 0;
#endif
}

void APassers::StartScenic()
{
    if(ScenicCourses.IsEmpty()||FParse::Param(FCommandLine::Get(),TEXT("NoScenicCrowd")))return;
    auto Streets=MakeShared<FRegiaScenic>();
    if(!Streets->Read(ScenicCourses,Models.Num()))
    {
        UE_LOG(LogTemp,Error,TEXT("REGIA ignored invalid scenic courses"));
        return;
    }
    Scenic=Streets;
    UE_LOG(LogTemp,Display,TEXT("REGIA scenic circuits=%d people=%d night=%d pool=%d"),
        Streets->Lanes.Num(),Streets->DayCount,Streets->NightCount,FRegiaScenic::Capacity);
}

void APassers::TickScenic(ADistrictMode* Mode,APlayerController* PC,const FVector& Eye,float Fov,
                          int32 Regular,float Dt,bool Aerial,bool Evening)
{
    auto& S=*Scenic;
    const double Started=bAudit?FPlatformTime::Seconds():0.;
    S.Clock+=Dt;
    S.Front=Mode?FMath::Clamp(Mode->LykosSpread,0.f,1.f):0.f;
    // The return starts 56 s before dusk. The longest path and stagger
    // finish before the outward-folded shutters swing through street space
    // at second 716. Enforce this cutoff on a sky jump or fast-forward too.
    const bool Return=Mode&&!Evening&&Mode->HourSeconds>=664.f;
    const bool Closing=Return&&Mode->HourSeconds>=716.f;
    if(Return&&!S.bHoming)S.DuskAt=S.Clock-(Mode->HourSeconds-664.);
    if(Return!=S.bHoming||Closing!=S.bClosing)S.NextQuery=0.;
    S.bHoming=Return;
    S.bClosing=Closing;
    const auto* Camera=PC->PlayerCameraManager.Get();
    const bool Flying=Mode&&Mode->bFlying;
    const FRotator View=Flying?Mode->FlyFacing:(Camera?Camera->GetCameraRotation():PC->GetControlRotation());
    const FVector Origin=(Flying||!Camera)?Eye:Camera->GetCameraLocation();
    int32 Width=0,Height=0;
    PC->GetViewportSize(Width,Height);
    if(Flying)Fov=Mode->FlyFov;
    const float Lens=FMath::Clamp(FMath::Tan(FMath::DegreesToRadians(.5f*Fov))/.869f,.29f,1.27f);
    S.Select(Origin,View,Fov,Height>0?float(Width)/Height:1.778f,Regular,Aerial,Evening);
    S.Assign();
    S.Count=S.Moving=S.Rendered=0;
    S.GoingHome=S.Roaming=0;
    int32 Markets[4]={};
    for(auto& Slot:S.Pool)
    {
        if(Slot.Person==INDEX_NONE)continue;
        const auto& P=S.People[Slot.Person];
        const auto& Lane=S.Lanes[P.Lane];
        auto& N=Slot.Figure;
        const auto& Rig=Rigs[N.Costume];
        auto* Body=N.Body.Get();
        const bool Enter=!N.bVisible||!Body;
        const bool Walking=Lane.Speed>0.f;
        const bool Resident=Lane.Role==FRegiaScenic::Home;
        const bool Creature=Lane.Role==FRegiaScenic::Outbreak;
        if(Resident)++S.GoingHome;
        if(Creature)++S.Roaming;
        if((Resident&&Evening)||(Creature&&!Evening))++S.WrongHour;
        const bool Step=Enter||(Walking&&S.Clock>=Slot.NextStep&&S.Clock>Slot.Updated);
        if(Step)
        {
            const FVector Previous=N.Location;
            N.Location=Lane.At(P,S.Clock,&N.Heading);
            if(Resident&&S.bHoming)
            {
                const float Turn=FMath::Clamp(float(1.-(S.HomeTime(Lane,P)-S.Clock)*1.8),0.f,1.f);
                N.Heading+=Turn*FMath::FindDeltaAngleDegrees(N.Heading,Lane.DoorYaw);
            }
            if(!Enter)S.Travel+=FVector::Dist2D(Previous,N.Location);
            Slot.Updated=S.Clock;
        }
        const float Range=float(FVector::Dist(Origin,N.Location));
        const float Distance=Range*Lens/N.Scale;
        if(Enter)
        {
            if(!Body)
            {
                SpawnFigure(N);
                Body=N.Body.Get();
                N.bNoShadow=false;
            }
            else
            {
                if(Body->GetSkinnedAsset()!=Models[N.Costume].Get())
                    Body->SetSkinnedAssetAndUpdate(Models[N.Costume]);
                Body->SetWorldTransform(FTransform(FRotator(0.,N.Heading-90.,0.),N.Location,FVector(N.Scale)),
                                        false,nullptr,ETeleportType::TeleportPhysics);
            }
        }
        else if(Step)Body->SetWorldLocationAndRotation(N.Location,FRotator(0.,N.Heading-90.,0.));
        const float Dissolve=Creature?1.f-S.Exposure(N.Location,P.Phase):0.f;
        if(Slot.Dissolve!=Dissolve&&(Enter||Dissolve==0.f||Dissolve==1.f||
           FMath::Abs(Slot.Dissolve-Dissolve)>.025f))
        {
            // Custom primitive data 0 is reserved on Lykos costumes. Zero
            // leaves the crypt's own actors and reused slots fully opaque.
            Body->SetCustomPrimitiveDataFloat(0,Dissolve);
            Slot.Dissolve=Dissolve;
        }
        if(Step)Slot.NextStep=S.Clock+(Distance<4600.f?0.:Distance<10800.f?.041:.078);
        const bool Shadow=Range<(N.bNoShadow?2600.f:3100.f);
        if(N.bNoShadow==Shadow)
        {
            Body->SetCastShadow(Shadow);
            N.bNoShadow=!Shadow;
        }
        const int32 Lod=Distance<(N.Requested==0?600.f:530.f)?0:
                        Distance<(N.Requested==1?1230.f:1090.f)?1:
                        Distance<(N.Requested==2?2700.f:2390.f)?2:3;
        if(Enter||N.Requested!=Lod||(Dt>0.f&&Time>=N.NextPose))
        {
            if(Enter||N.Requested!=Lod)Body->SetForcedLOD(Lod+1);
            N.Requested=Lod;
            Body->UpdateLODStatus();
            // Distance travelled drives the cycle across both the loop seam
            // and a later re-entry. Idle customers have no walking phase.
            N.Walk=float(FMath::Frac(S.Clock*Lane.Speed/(Rig.Stride*N.Scale)+P.Phase));
            const float Duration=N.Expression?Rig.Talk.Duration:Rig.Idle.Duration;
            N.Rest=float(FMath::Frac(S.Clock/Duration+P.Phase));
            N.LookYaw=0.f;
            N.LookPitch=0.f;
            if(Distance<2800.f)
            {
                const float Look=float(S.Clock)*(.63f+.29f*P.Phase)+P.Phase*31.f;
                N.LookYaw=(Walking?7.f:12.f)*FMath::Sin(Look)*FMath::Cos(.37f*Look);
                N.LookPitch=Walking?0.f:-5.f+4.f*FMath::Sin(.54f*Look);
            }
            Pose(N,Distance);
            if(Distance>11500.f)N.NextPose=FMath::Max(N.NextPose,Time+.175f);
            if(Enter)
            {
                Body->ClearMotionVector();
                Body->SetVisibility(true);
                N.bVisible=true;
            }
            ++S.Poses;
        }
        ++S.Count;
        if(Walking)++S.Moving;
        if(Lane.Square)++Markets[Lane.Square-1];
        if(bAudit&&Body->WasRecentlyRendered(.23f))++S.Rendered;
    }
    ++S.Frames;
    S.Peak=FMath::Max(S.Peak,S.Count);
    S.PeakHomes=FMath::Max(S.PeakHomes,S.GoingHome);
    S.PeakDead=FMath::Max(S.PeakDead,S.Roaming);
    S.PeakMoving=FMath::Max(S.PeakMoving,S.Moving);
    if(Evening)S.PeakNight=FMath::Max(S.PeakNight,S.Count);
    for(int32 I=0;I<4;++I)S.MarketPeaks[I]=FMath::Max(S.MarketPeaks[I],Markets[I]);
    if(bAudit)
    {
        S.PeakRendered=FMath::Max(S.PeakRendered,S.Rendered);
        const double Cost=(FPlatformTime::Seconds()-Started)*1000.;
        S.Cost+=Cost;
        S.MaxCost=FMath::Max(S.MaxCost,Cost);
    }
}

FString APassers::ScenicReport() const
{
    if(!Scenic)return TEXT("scenicPeople=0\n");
    const auto& S=*Scenic;
    return FString::Printf(TEXT("scenicPeople=%d\nscenicNight=%d\nscenicCourses=%d\nscenicPool=%d\nscenicEntries=%d\nscenicRebinds=%d\n"),
            S.DayCount,S.NightCount,S.Lanes.Num(),S.Pool.Num(),S.Entries,S.Changes)+
        FString::Printf(TEXT("lykosHomes=%d\nlykosDead=%d\nlykosDayPeak=%d\nlykosDeadPeak=%d\nlykosArrivals=%d\nlykosWrongHour=%d\n"),
            S.Houses,S.Dead,S.PeakHomes,S.PeakDead,S.Arrived,S.WrongHour)+
        FString::Printf(TEXT("scenicQueries=%d\nscenicChoicesPeak=%d\nscenicSubmitted=%d\nscenicPeak=%d\nscenicNightPeak=%d\n"),
            S.Queries,S.PeakChoices,S.Count,S.Peak,S.PeakNight)+
        FString::Printf(TEXT("scenicMoving=%d\nscenicMovingPeak=%d\nscenicTravelM=%.2f\nscenicPoses=%d\n"),
            S.Moving,S.PeakMoving,S.Travel*.01,S.Poses)+
        FString::Printf(TEXT("scenicConstantinePeak=%d\nscenicTheodosiusPeak=%d\nscenicBousPeak=%d\nscenicArcadiusPeak=%d\n"),
            S.MarketPeaks[0],S.MarketPeaks[1],S.MarketPeaks[2],S.MarketPeaks[3])+
        FString::Printf(TEXT("scenicRecentPeak=%d\nscenicAvgMs=%.4f\nscenicMaxMs=%.4f\n"),
            bAudit?S.PeakRendered:-1,bAudit&&S.Frames?S.Cost/S.Frames:-1.,bAudit?S.MaxCost:-1.);
}

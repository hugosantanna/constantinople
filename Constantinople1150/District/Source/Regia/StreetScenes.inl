// Included by Passers.cpp. The animations and routes still use the normal
// resident rigs, distance levels, lighting, culling and footfall pipeline.
namespace RegiaStreet
{
    struct FAgoraTake { const TCHAR* Cue; float Length; const char* Envelope; };
    struct FAgoraLine { int32 Speaker; const TCHAR* En; const TCHAR* Pt; FAgoraTake English,Portuguese; };
    #include "AgoraLines.inl"

    static float Envelope(const FAgoraTake& Take,float Seconds)
    {
        if(Seconds<0.f||Seconds>=Take.Length)return 0.f;
        const int32 Count=FCStringAnsi::Strlen(Take.Envelope);
        const float Sample=Seconds*25.f;
        const int32 I=FMath::Clamp(FMath::FloorToInt(Sample),0,Count-1);
        const int32 J=FMath::Min(I+1,Count-1);
        return FMath::Lerp(float(Take.Envelope[I]-'A'),float(Take.Envelope[J]-'A'),Sample-I)/25.f;
    }

    // Closed route for the fisherman. The animal is sampled at its own
    // position on the path so it rounds the same turns and height breaks.
    static FVector OnRoute(const FNeighbour& N,float At)
    {
        const float Length=N.Lengths.Last();
        if(At<0.f)At+=Length;
        if(At>Length)At-=Length;
        int32 A=0,B=N.Course.Num()-1;
        while(B>A+1)
        {
            const int32 Mid=(A+B)/2;
            if(N.Lengths[Mid]<At)A=Mid;
            else B=Mid;
        }
        const double T=FMath::Clamp((At-N.Lengths[A])/(N.Lengths[B]-N.Lengths[A]),0.f,1.f);
        return FMath::Lerp(N.Course[A],N.Course[B],T);
    }
    static float Tangent(const FNeighbour& N,float At,float Gap)
    {
        return (OnRoute(N,At+Gap)-OnRoute(N,At-Gap)).Rotation().Yaw;
    }

    static void Follow(FNeighbour& N,float Along,bool Reverse,float Dt)
    {
        int32 B=FMath::Clamp(N.Next,1,N.Course.Num()-1);
        while(B<N.Course.Num()-1&&N.Lengths[B]<Along)++B;
        while(B>1&&N.Lengths[B-1]>Along)--B;
        N.Next=B;
        const FVector Span=N.Course[B]-N.Course[B-1];
        const float Alpha=FMath::Clamp((Along-N.Lengths[B-1])/(N.Lengths[B]-N.Lengths[B-1]),0.f,1.f);
        N.Last=N.Location;
        N.Location=N.Base=N.Course[B-1]+Span*Alpha;
        const float Aim=(Reverse?-Span:Span).Rotation().Yaw;
        N.Heading=FMath::FixedTurn(N.Heading,Aim,Dt*251.f);
        N.Facing=FRotator(0.,N.Heading,0.).Vector();
    }
}

void APassers::StreetScene(ADistrictMode* Mode,const FVector& Eye,float Dt)
{
    using namespace RegiaStreet;
    const FVector Centre(-4400.,10644.,95.);
    const bool Listen=!Mode->bNight&&FVector::DistSquared(Eye,Centre)<FMath::Square(bListening?1330.:1070.);
    if(Listen!=bListening||bAgoraPT!=Mode->bPortuguese)
    {
        if(auto* Clip=AgoraAudio.Get())Clip->FadeOut(.16f,0.f);
        AgoraAudio.Reset();
        if(!Listen&&bListening&&AgoraCount>0)AgoraLine=AgoraLine<FirstCup?FirstCup:0;
        bListening=Listen;
        bAgoraPT=Mode->bPortuguese;
        AgoraTime=-.29f;
    }
    if(bListening&&Dt>0.f)
    {
        const auto& Line=AgoraLines[AgoraLine];
        const auto& Take=bAgoraPT?Line.Portuguese:Line.English;
        const float Old=AgoraTime;
        AgoraTime+=Dt;
        if(Old<0.f&&AgoraTime>=0.f)
        {
            const FVector Source=Line.Speaker==0?FVector(-4536.,10636.,120.):FVector(-4261.,10652.,128.);
            if(Mode->Acoustics)AgoraAudio=Mode->Acoustics->Say(FName(Take.Cue),Source);
            ++AgoraCount;
        }
        if(AgoraTime>Take.Length+.08f)
        {
            AgoraLine=(AgoraLine+1)%UE_ARRAY_COUNT(AgoraLines);
            AgoraTime=(AgoraLine==0||AgoraLine==FirstCup)?-2.71f:-.217f;
        }
    }
    const float Now=Mode->PracticeClock;
    if(!Mode->bNight&&Mode->Acoustics&&FVector::DistSquared(Eye,FVector(5323.,16950.,90.))<FMath::Square(835.))
    {
        for(float Instant:{1.225f,2.7f,3.55f,5.95f,6.9f})
            if(LastParry<Instant&&Now>=Instant)
            {
                ++PracticeHits;
                Mode->Acoustics->Work(TEXT("GroveStaves"),FVector(5323.,16950.,98.),.83f);
            }
    }
    LastParry=Now;
}

bool APassers::AgoraCaption(FString& Label,FString& Answer,bool PT,bool& Pad) const
{
    using namespace RegiaStreet;
    if(!bListening||AgoraTime<0.f)return false;
    const auto& Speech=AgoraLines[AgoraLine];
    Label=Speech.Speaker==0?(PT?TEXT("Monge"):TEXT("Monk")):(PT?TEXT("Mestre"):TEXT("Teacher"));
    Answer=PT?Speech.Pt:Speech.En;
    Pad=false;
    return true;
}

void APassers::StreetPose(FNeighbour& N,ADistrictMode* Mode,const FVector& Walker,float Dt)
{
    using namespace RegiaStreet;
    const auto& Rig=Rigs[N.Costume];
    const auto Performance=N.Part;
    if(Performance>=EStreetRole::Driver&&Performance!=EStreetRole::Vigil)
    {
        N.bAway=Mode->bNight||!RegiaShifts::OnDuty(Performance,Mode->Celestial.Week);
        if(N.bAway)return;
        if(Performance==EStreetRole::Fruit||Performance==EStreetRole::Catch)
        {
            if(Dt>0.f)Move(N,Walker,false,FMath::Min(.098f,Dt));
            const bool Picking=N.Next==1&&N.Pause>N.Wait[0]*.5f;
            const bool SettingDown=N.Next==N.Drop+1&&N.Pause>N.Wait[N.Drop]*.57f;
            N.bLoaded=SettingDown||(!Picking&&N.Next>0&&N.Next<=N.Drop);
            return;
        }
        if(Performance==EStreetRole::Wine||Performance==EStreetRole::Driver)
        {
            const bool Lead=Performance==EStreetRole::Driver;
            const double Seconds=Mode->HourSeconds+(Mode->Celestial.bActive?Mode->Celestial.Pending:0.);
            const auto Job=RegiaShifts::Delivery(Seconds,N.Lengths[N.Drop],N.Lengths.Last(),N.Wait[0],N.Wait[N.Drop]);
            const float At=float(Job.Along);
            N.bLoaded=Job.Loaded;
            if(Lead)
            {
                N.Last=N.Location;
                N.Location=N.Base=OnRoute(N,At);
                N.Heading=Tangent(N,At,25.f);
                N.Facing=FRotator(0.,N.Heading,0.).Vector();
                PackFeet=OnRoute(N,At-220.f);
                PackYaw=Tangent(N,At-220.f,46.f);
            }
            else
            {
                const bool Jump=FMath::Abs(N.Progress-At)>180.f;
                Follow(N,At,false,Jump?1.f:Dt);
            }
            N.Walk=FMath::Frac(.21f+At/(Rig.Stride*N.Scale));
            N.WalkAlpha=FMath::FInterpConstantTo(N.WalkAlpha,Job.Moving?1.f:0.f,Dt,4.5f);
            N.Progress=At;
        }
    }

    N.Rest=FMath::Frac(N.Rest+Dt*N.Motion/Rig.Idle.Duration);
    if(Performance==EStreetRole::Home)
    {
        // The final 1.38 m are inside the shaded entrance. The last resident
        // clears the outer jamb before the earliest closing animation.
        using RegiaPorch::EFacing;
        const int32 Junction=int32(N.Wait[0]);
        const float End=N.Lengths.Last();
        const bool Day=!Mode->bNight&&Mode->GroveCurfew<=0.f;
        if(Day)N.Home.Elapsed+=Dt;
        const auto Pose=RegiaPorch::Locate(N.Home.Elapsed,N.Pause,N.Lengths[Junction],
                                          End,Mode->GroveCurfew,Mode->bNight);
        N.bAway=Pose.Distance>=End;
        const float Previous=N.Heading;
        Follow(N,Pose.Distance,Pose.Face==EFacing::Back,Dt);
        const bool Working=Pose.Face==EFacing::Work;
        const bool Watching=Pose.Face==EFacing::Street;
        if(Working||Watching||Pose.Face==EFacing::IntoDoor||Pose.Face==EFacing::OutOfDoor)
        {
            const bool Out=Watching||Pose.Face==EFacing::OutOfDoor;
            const FVector Inward=N.Course.Last()-N.Course[Junction];
            float Yaw=(Out?-Inward:Inward).Rotation().Yaw;
            if(Watching)Yaw+=34.f*FMath::Sin(17.3f*N.Pause);
            if(Working)Yaw+=FMath::Sign(FMath::FindDeltaAngleDegrees(Yaw,
                float((N.Course[0]-N.Course[Junction]).Rotation().Yaw)))*23.f;
            N.Heading=FMath::FixedTurn(Previous,Yaw,Dt*(Working||Watching?212.f:322.f));
            N.Facing=FRotator(0.,N.Heading,0.).Vector();
        }
        const float Travel=FVector::Dist(N.Location,N.Last);
        N.Walk=FMath::Frac(N.Walk+Travel/(N.Scale*Rig.Stride));
        N.Progress+=Travel;
        N.WalkAlpha=FMath::FInterpConstantTo(N.WalkAlpha,Travel>.001f?1.f:0.f,Dt,6.f);
        float Look=0.f,Pitch=0.f;
        if(Day&&(Working||Watching))
        {
            // Count complete outward and return trips at the actual marks.
            if(Working&&FVector::DistSquared(N.Location,N.Course[0])<1.)
            {
                if(N.Home.Duty==2)++N.Home.Trips;
                N.Home.Duty=1;
            }
            if(Watching&&N.Home.Duty==1&&FVector::DistSquared(N.Location,N.Course[Junction])<1.)
                N.Home.Duty=2;
            Look=FMath::Sin(Time*.68f+N.Pause*7.2f)*(Working?8.f:18.f);
            Pitch=FMath::Cos(Time*.49f+N.Pause*2.f)*4.f-(Working?10.f:0.f);
            // A brief glance as a visitor passes. Never track a visitor
            // behind a wall or in the burial rooms below the street.
            const FVector Delta=Walker-N.Location;
            const float Turn=FMath::FindDeltaAngleDegrees(N.Heading,float(Delta.Rotation().Yaw));
            if(FMath::Abs(Delta.Z)<176.&&Delta.SizeSquared2D()<FMath::Square(532.)&&FMath::Abs(Turn)<84.f)
            {
                N.LookTime+=Dt;
                if(N.LookTime<1.21f+N.Pause)
                {
                    Look=FMath::Clamp(Turn*.84f,-41.f,41.f);
                    Pitch=FMath::Clamp(float((Delta+FVector(0.,0.,80.-156.*N.Scale)).Rotation().Pitch),-11.f,13.f);
                }
            }
            else N.LookTime=0.f;
        }
        else N.LookTime=0.f;
        N.LookYaw=FMath::FInterpTo(N.LookYaw,Look,Dt,5.61f);
        N.LookPitch=FMath::FInterpTo(N.LookPitch,Pitch,Dt,5.27f);
        return;
    }
    if(N.Spectral())
    {
        const bool Vigil=Performance==EStreetRole::Vigil;
        const float Age=(Vigil?Mode->VigilDark:Mode->GroveDark)-N.Pause;
        const float Veil=Vigil?Mode->VigilVeil:Mode->GroveVeil;
        N.bAway=Age<=0.f||Veil<=0.f;
        N.Fade=1.f-Veil*FMath::SmoothStep(0.f,.81f,Age);
        if(N.bAway)return;
        const float Start=N.Lengths[int32(N.Wait[0])];
        const float Length=N.Lengths.Last()-Start;
        const float Path=Age*Rig.Stride*N.Scale*N.Motion/Rig.Walk.Duration;
        const float Ping=FMath::Fmod(FMath::Max(0.f,Path-Start),2.f*Length);
        const bool Back=Ping>Length;
        const float Along=Path<Start?Path:Start+(Back?2.f*Length-Ping:Ping);
        Follow(N,Along,Back,Dt);
        N.Walk=FMath::Frac(.26f+Path/(Rig.Stride*N.Scale));
        N.WalkAlpha=1.f;
        N.Progress=Path;
        return;
    }
    if(Performance==EStreetRole::Drill)N.Rest=Mode->PracticeClock/9.f;
    if(Performance==EStreetRole::Hoist)N.Rest=FMath::Frac(Mode->CrewClock/2.4f);
    if(N.Debater()||Performance==EStreetRole::Listener)
    {
        const auto& Line=AgoraLines[AgoraLine];
        const auto& Take=bAgoraPT?Line.Portuguese:Line.English;
        const bool Speaking=N.Debater()&&bListening&&AgoraTime>=0.f&&
                         Line.Speaker==(Performance==EStreetRole::Tutor?1:0);
        if(N.Debater())
        {
            N.Home.Clock=FMath::Frac(N.Home.Clock+Dt/Rig.Talk.Duration);
            N.Home.Blend=FMath::FInterpConstantTo(N.Home.Blend,Speaking?1.f:0.f,Dt,3.7f);
            N.Jaw=FMath::FInterpTo(N.Jaw,Speaking?Envelope(Take,AgoraTime):0.f,Dt,24.f);
        }
        const bool Elder=Performance==EStreetRole::Tutor||(!N.Debater()&&Line.Speaker==0);
        const FVector Target=Elder?FVector(-4536.,10636.,121.):FVector(-4261.,10652.,130.);
        const float Look=(Target-N.Location).Rotation().Yaw;
        const float Goal=FMath::Clamp(FMath::FindDeltaAngleDegrees(N.Heading,Look),-36.f,36.f);
        N.LookYaw=FMath::FInterpTo(N.LookYaw,Goal,Dt,3.2f);
        N.LookPitch=Speaking?0.f:2.4f*FMath::Cos(N.Rest*UE_TWO_PI);
    }
}

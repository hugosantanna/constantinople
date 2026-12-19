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

void APassers::StreetPose(FNeighbour& N,ADistrictMode* Mode,float Dt)
{
    using namespace RegiaStreet;
    const auto& Rig=Rigs[N.Costume];
    const auto Performance=N.Part;
    N.Rest=FMath::Frac(N.Rest+Dt*N.Motion/Rig.Idle.Duration);
    if(Performance==EStreetRole::Home)
    {
        // The final 1.38 m are inside the shaded entrance. The last resident
        // clears the outer jamb before the earliest closing animation.
        const float End=N.Lengths.Last();
        const float Along=FMath::Clamp(Mode->GroveCurfew-N.Pause-.37f,0.f,4.f)*136.f;
        const bool Inside=Along>=End;
        N.bAway=Inside;
        Follow(N,FMath::Min(Along,End),!Mode->bNight||Mode->GroveCurfew<=N.Pause,Dt);
        const float Travel=FVector::Dist(N.Location,N.Last);
        N.Walk=FMath::Frac(N.Walk+Travel/(N.Scale*Rig.Stride));
        N.Progress+=Travel;
        N.WalkAlpha=FMath::FInterpConstantTo(N.WalkAlpha,Travel>.001f?1.f:0.f,Dt,6.f);
        if(Along==0.f)
        {
            N.LookYaw=FMath::Sin(Time*.68f+N.Pause*7.2f)*18.f;
            N.LookPitch=FMath::Cos(Time*.49f+N.Pause*2.f)*4.f;
        }
        else N.LookYaw=N.LookPitch=0.f;
        return;
    }
    if(N.Spectral())
    {
        const float Age=Mode->GroveDark-N.Pause;
        N.bAway=Age<=0.f||Mode->GroveVeil<=0.f;
        N.Fade=1.f-Mode->GroveVeil*FMath::SmoothStep(0.f,.81f,Age);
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

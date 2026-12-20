// The three paths use the same closed circuit but start at different
// stations. GameRed, GameBlue and GameYellow use expression codes 3..5.
// The person with the turn catches the next player, taps their sleeve
// and waits for them to take the lead. All distances are centimetres.
void APassers::SquarePlay(const FVector& Walker,bool Evening,float Dt)
{
    if(Evening||Dt<=0.f)return;
    for(auto& Game:Games)Chase(Game,Walker,Dt);
}

void APassers::Chase(FTagGame& Game,const FVector& Walker,float Dt)
{
    FNeighbour* Group[]={&Neighbours[Game.First],&Neighbours[Game.First+1],&Neighbours[Game.First+2]};
    const bool Well=Game.First==Games[0].First;
    int32& Pursuer=Game.Pursuer;
    int32& Handovers=Game.Handovers;
    float& NextChase=Game.NextChase;
    const int32 Substeps=FMath::Clamp(FMath::CeilToInt(Dt*48.f),1,6);
    const float Slice=FMath::Min(.12f,Dt)/Substeps;
    for(int32 Sub=0;Sub<Substeps;++Sub)
    {
        const float Now=Time-(Substeps-Sub-1)*Slice;
        for(int32 I=0;I<3;++I)
        {
            FNeighbour& N=*Group[I];
            const FNeighbour& Ahead=*Group[(I+1)%3];
            const FNeighbour& Behind=*Group[(I+2)%3];
            const FRegiaRig& Rig=Rigs[N.Costume];
            const bool Chasing=I==Pursuer&&Now>=NextChase;
            const bool Followed=(I+2)%3==Pursuer&&Now>=NextChase;
            const int32 Count=N.Course.Num();
            const auto Direction=(N.Course[N.Next]-N.Base).GetSafeNormal2D();
            const auto Across=FVector(-Direction.Y,Direction.X,0.);
            const auto Separation=Ahead.Location-N.Location;
            const float Gap=Separation.Size2D();
            const float Forward=Separation.Dot(Direction);
            const float Lateral=Separation.Dot(Across);
            const bool InFront=Forward>0.f&&Gap<297.f&&FMath::Abs(Lateral)<100.f;
            const float Corner=FMath::Clamp(float(1.-Direction.Dot(
                (N.Course[(N.Next+2)%Count]-N.Course[N.Next]).GetSafeNormal2D()))*6.f,0.f,1.f);
            const float Breath=FMath::Sin(1.519f*Now+2.38f*I);
            float Pace=Chasing?262.f+24.f*Breath:Followed?161.f+29.f*Breath:143.f+26.f*Breath;
            Pace*=1.f-.246f*Corner;
            // A quick feint and a glance over the shoulder when the
            // previous player closes in. Allow room between the others.
            float Side=(Followed?23.f:14.f)*FMath::Sin(.981f*Now+.78f*I);
            if(Chasing&&InFront)
            {
                const float Reach=FMath::Clamp((274.f-Gap)/128.f,0.f,1.f);
                Side+=Reach*(FMath::Clamp(float((Ahead.Location-N.Base).Dot(Across)),-29.f,29.f)-Side);
            }
            const bool AvoidEye=FMath::Abs(Walker.Z-N.Location.Z)<156.&&
                FVector::DistSquared2D(Walker,N.Location)<FMath::Square(306.);
            auto Avoid=[&](const FVector& Site,float Margin)
            {
                // Compare against the nearest point *on the upcoming
                // curve*. A tangent alone would switch sides at a bend.
                float Nearest=Margin+36.f;
                float Delta=0.f, Width=0.f;
                float Along=FVector::Dist2D(N.Base,N.Course[N.Next]);
                for(int32 J=-3;J<12;++J)
                {
                    const int32 K=(N.Next+J+Count)%Count;
                    const auto& A=N.Course[K];
                    const auto Edge=N.Course[(K+1)%Count]-A;
                    const auto Tangent=Edge.GetSafeNormal2D();
                    const float Length=Edge.Size2D();
                    if(J<0)Along=FVector::Dist2D(N.Base,A)*-1.f;
                    else if(!J)Along=FVector::Dist2D(N.Base,A);
                    const float Fraction=FMath::Clamp(float(Tangent.Dot(Site-A)),0.f,Length);
                    const FVector Diff=Site-(A+Tangent*Fraction);
                    const float Separation2D=Diff.Size2D();
                    if(Separation2D<Nearest)
                    {
                        Nearest=Separation2D;
                        Delta=Along+Fraction;
                        Width=Diff.Dot(FVector(-Tangent.Y,Tangent.X,0.));
                    }
                    Along+=Length;
                }
                if(Nearest>=Margin+35.f)return;
                // A player may have been heading across the path
                // when the visitor entered. Finish going round the side
                // we already occupy if switching sides would collide.
                const float Crossing=N.Offset.Dot(Across);
                const bool Commit=FMath::Abs(Width)<10.f&&FMath::Abs(Crossing)>28.f
                    &&Delta<64.f;
                const float Pass=Commit?(Crossing>0.f?1.f:-1.f):(Width<-.3f?1.f:-1.f);
                const float Goal=FMath::Clamp(Width+Pass*(Margin+16.f),-70.f,70.f);
                const float Factor=FMath::Clamp((Delta+82.f)/39.f,0.f,1.f)*
                                   FMath::Clamp((282.f-Delta)/166.f,0.f,1.f);
                Side+=(Goal-Side)*Factor;
                if(Delta>0.f&&FMath::Abs(Width-N.Offset.Dot(Across))<Margin+7.f)
                    Pace=FMath::Min(Pace,FMath::Max(5.f,(Delta-38.f)*1.73f));
            };
            if(AvoidEye)Avoid(Walker,57.f);
            for(const auto& Person:Neighbours)
            {
                if(Person.bAway||Person.Expression>=3||FMath::Abs(Person.Location.Z-N.Location.Z)>153.)continue;
                if(FVector::DistSquared2D(Person.Location,N.Location)>FMath::Square(307.))continue;
                Avoid(Person.Location,49.f);
            }
            if(InFront)
            {
                // Leave extra room while the lead player passes
                // someone on the inside of a bend.
                const bool Squeeze=Ahead.Offset.SizeSquared2D()>FMath::Square(32.)
                    &&FVector::DistSquared2D(Walker,Ahead.Location)<FMath::Square(186.);
                const float Want=Squeeze?179.f:Chasing?57.f:146.f;
                Pace=FMath::Min(Pace,FMath::Max(0.f,Ahead.Speed+(Gap-Want)*2.3f));
            }
            if(N.Pause>0.f)
            {
                N.Pause=FMath::Max(0.f,N.Pause-Slice);
                Pace=0.f;
            }
            N.Speed=FMath::FInterpConstantTo(N.Speed,Pace,Slice,Pace>N.Speed?336.f:487.f);
            // Integrate over as many short samples as necessary to keep
            // stride length independent of the frame rate at the bends.
            const float Advance=Slice*N.Speed;
            float Left=Advance;
            FVector Base=N.Base;
            int32 Next=N.Next;
            for(int32 J=0;J<Count&&Left>0.f;++J)
            {
                const FVector To=N.Course[Next]-Base;
                const float Len=To.Size2D();
                if(Len>Left+.001f){Base=Base+To*(Left/Len);break;}
                Left-=Len;
                Base=N.Course[Next];
                Next=(Next+1)%Count;
            }
            // A runner can leave the worn strip to pass the visitor.
            // The ring is surveyed to allow this on both sides.
            FVector Offset=FMath::VInterpConstantTo(N.Offset,Across*Side,Slice,133.f);
            auto Paved=[&](const FVector& B,const FVector& O)
            {
                FVector P=B+O;
                if(!Well)return P;
                // Track points on the front straight lie on the low
                // pavement. Their opposite numbers are on the raised strip.
                const auto& R=*Group[0];
                const FVector Edge=(R.Course[1]-R.Course[0]).GetSafeNormal2D();
                const double S=(P-R.Course[0]).Dot(FVector(-Edge.Y,Edge.X,0.));
                // B.Z carries the two raised gravel repairs along the
                // front straight. Preserve that height on the stone and
                // ease down if a player steps across the road edge.
                const double BaseS=(B-R.Course[0]).Dot(FVector(-Edge.Y,Edge.X,0.));
                const double Repair=BaseS<19.?FMath::Max(0.,B.Z-R.Course[0].Z):0.;
                const double U=FMath::Clamp((S-43.)/17.,0.,1.);
                const double Border=FMath::Max(0.,1.-FMath::Abs(S-65.)/15.);
                const double Apron=FMath::Clamp((S+16.)/12.,0.,1.);
                P.Z=R.Course[0].Z+FMath::Max(Repair*Apron,3.4*U*U*(3.-2.*U))+1.9*Border;
                return P;
            };
            auto CanStep=[&](const FVector& Target)
            {
                const auto Clear=[&](const FVector& Other,double Margin)
                {
                    const double D=FVector::DistSquared2D(Target,Other);
                    return D>=FMath::Square(Margin)||D>=FVector::DistSquared2D(N.Location,Other);
                };
                if(AvoidEye&&!Clear(Walker,56.))return false;
                for(const auto& Other:Neighbours)
                {
                    if(&N==&Other||Other.bAway||FMath::Abs(Other.Location.Z-Target.Z)>142.)continue;
                    if(!Clear(Other.Location,48.))return false;
                }
                return true;
            };
            FVector Position=Paved(Base,Offset);
            // Two runners can meet on the inside of a bend when the
            // visitor stands on the chalk line. Let the leading player
            // take the longer arc rather than halting both at once.
            if(!CanStep(Position)&&Advance>0.f)
            {
                const float Limit=Slice*164.f;
                bool Found=false;
                for(int32 K=0;K<12;++K)
                {
                    const double TrySide=K%2?1.:-1.;
                    const double SideStep=TrySide*Limit*(K/2+1)/6.;
                    const auto Try=N.Offset+Across*SideStep;
                    if(Try.SizeSquared2D()>FMath::Square(70.))continue;
                    const auto Outside=Paved(Base,Try);
                    if(CanStep(Outside))
                    {
                        Offset=Try;Position=Outside;Found=true;break;
                    }
                }
                if(!Found&&N.BlockedTime>.15f)
                {
                    // Swing past the shoulder of a stationary pursuer.
                    const auto Away=(N.Location-Behind.Location).GetSafeNormal2D();
                    const auto Shift=(N.Offset+Away*Limit).GetClampedToMaxSize(70.);
                    if(CanStep(Paved(Base,Shift)))
                    {
                        Offset=Shift;Position=Paved(Base,Shift);
                    }
                }
            }
            if(CanStep(Position))
            {
                N.Base=Base;
                N.Next=Next;
                N.Offset=Offset;
                N.Progress+=Advance;
                N.BlockedTime=0.f;
            }
            else
            {
                N.Speed=0.f;
                N.BlockedTime+=Slice;
                const FVector Aside=Paved(N.Base,Offset);
                if(CanStep(Aside)){Position=Aside;N.Offset=Offset;}
                else Position=N.Location;
            }
            const auto Travel=Position-N.Location;
            const float Moved=Travel.Size2D();
            N.Location=N.Last=Position;
            N.Rest=FMath::Frac(N.Rest+Slice/Rig.Idle.Duration);
            // On the final step, shorten both strides so a runner's
            // forward shoe clears the other player's trailing heel.
            const float OtherGap=FVector::Dist2D(Behind.Location,Position);
            const float Close=FMath::Clamp((113.f-FMath::Min(Gap,OtherGap))/28.f,0.f,1.f);
            N.ShortStep=FMath::FInterpConstantTo(N.ShortStep,Close,Slice,7.f);
            const float Stride=Rig.Stride*N.Scale*(1.f-.46f*N.ShortStep);
            N.Walk=FMath::Frac(N.Walk+Moved/Stride);
            N.WalkAlpha=FMath::FInterpConstantTo(N.WalkAlpha,FMath::Clamp(Moved/(Slice*83.f),0.f,1.f),Slice,6.f);
            const auto Tangent=(N.Course[(N.Next+1)%Count]-N.Base).GetSafeNormal2D();
            const float Aim=Tangent.Rotation().Yaw;
            const float Yaw=FMath::FindDeltaAngleDegrees(N.Heading,Aim);
            N.Heading+=FMath::Clamp(Yaw,-252.f*Slice,252.f*Slice);
            N.Facing=FRotator(0.,N.Heading,0.).Vector();
            float Look=Chasing&&InFront?FMath::Clamp(FMath::FindDeltaAngleDegrees(N.Heading,float(Separation.Rotation().Yaw)),-36.f,36.f):0.f;
            if(Followed&&FVector::DistSquared2D(Behind.Location,N.Location)<FMath::Square(257.)&&Breath>-.22f)
                Look=-42.f;
            N.LookYaw=FMath::FInterpTo(N.LookYaw,Look,Slice,6.f);
            N.LookPitch=FMath::FInterpTo(N.LookPitch,Chasing?-3.f:1.8f*Breath,Slice,5.f);
            auto& H=N.Home;
            const auto RoadAhead=(Ahead.Course[(Ahead.Next+1)%Ahead.Course.Num()]-Ahead.Base).GetSafeNormal2D();
            if(Chasing&&InFront&&Gap<76.f&&FMath::Abs(Lateral)<20.f&&Corner<.45f
                &&RoadAhead.Dot(Direction)>.965)
            {
                H.Clock=FMath::Min(.5f,H.Clock+Slice/Rig.Talk.Duration);
                if(H.Clock>=.48f&&Gap<60.f&&FMath::Abs(Lateral)<12.f)
                {
                    ++Handovers;
                    Pursuer=(I+1)%3;
                    N.Pause=.78f+.117f*(Handovers%4);
                    NextChase=Now+.659f;
                    if(bAudit&&Well)UE_LOG(LogTemp,Display,TEXT("REGIA tag %d to %d at %.2fs %.1f cm"),I,Pursuer,Now,Gap);
                }
            }
            else if(H.Clock>0.f)
            {
                H.Clock+=Slice/Rig.Talk.Duration;
                if(H.Clock>=1.f)H.Clock=0.f;
            }
            H.Blend=FMath::FInterpConstantTo(H.Blend,H.Clock>0.f&&H.Clock<.78f?1.f:0.f,Slice,7.f);
        }
    }
}

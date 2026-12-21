// End the first cut across the body. If another attack is actually held,
// that is the next wind-up. Use the same release pose on either side of
// the seam instead of snapping through the idle guard every 380 ms.
static FStroke ReadyFor(int32 Number,bool Linked,bool Spear)
{
    FStroke S=Linked?Pair:Free;
    if(Spear)
    {
        S.Grip=FVector(-19.,43.,Number==FDelveStride::Finish?138.:116.);
        S.Bearing=-15.;S.Pitch=17.;S.Yaw=8.;S.Lean=7.;
    }
    else if(Number==FDelveStride::Reverse)
    {
        S.Grip=Linked?FVector(12.,48.,118.):FVector(4.,49.,115.);
        S.Pitch=Linked?10.:17.;S.Bearing=Linked?52.:68.;
        S.Yaw=-26.;S.Lean=12.;S.Swivel=54.;
        S.Roll=Linked?-27.:-2.;S.RearSwivel=-31.;S.RearRoll=18.;
        S.Hips=FVector(2.6,3.4,-8.5);
    }
    else if(Number==FDelveStride::Finish)
    {
        S.Grip=Linked?FVector(-22.,33.,136.):FVector(-35.,21.,143.);
        S.Pitch=76.;S.Bearing=-32.;S.Yaw=15.;S.Lean=3.;S.Swivel=12.;
        S.Hips=FVector(-2.8,-1.1,-7.2);
    }
    else
    {
        S.Grip=Linked?FVector(-19.,46.,125.):FVector(-32.,37.,119.);
        S.Bearing=Linked?-54.:-23.;S.Pitch=42.;S.Yaw=6.;S.Lean=7.;
    }
    return S;
}

// Hermite arc with one shared tangent at the instant the edge meets
// the target. Avoid easing to a dead stop on both sides of the hit.
// A defender can reflect the blade only once the guard has resolved.
static FStroke StrikeArc(const FStroke& Load,const FStroke& Contact,const FStroke& Follow,
                         double Phase,double In,double Out,bool Blocked,double Force)
{
    const bool Depart=Phase>0.;
    const double U=FMath::Clamp(Depart?Phase:1.+Phase,0.,1.);
    FStroke S=Depart?Mix(Contact,Follow,Ease(U)):Mix(Load,Contact,Ease(U));
    const double Tangent=(Depart?U*(1.-U)*(1.-U)*Out:U*U*(U-1.)*In)/(In+Out);
    const double Carry=(Blocked&&Depart?.11:1.)*Tangent;
    S.Grip+=(Follow.Grip-Load.Grip)*Carry;
    // Accelerate the free edge through the shared tangent without
    // pulling the hand off its authored path or altering a catch.
    const double Edge=Carry*(1.+.35*Force);
    S.Bearing+=(Follow.Bearing-Load.Bearing)*Edge;
    S.Pitch+=(Follow.Pitch-Load.Pitch)*Edge;
    S.Swivel+=(Follow.Swivel-Load.Swivel)*Carry;
    return S;
}

// At a point-blank block, the shield can be nearer than an extended
// arm. Fold the grip and catch it across the blade. For a weapon with
// a striking head, put the head on the board and work back to the fist.
static void CatchShield(FStroke& Bind,const FVector& Goal,const FQuat& FaceToPlayer,FName Id,bool Heavy)
{
    const bool Long=YardForge::TwoHands(Id);
    const auto Raised=[&](FStroke Touch)
    {
        // A point alone allows the tip to pierce the timber. Lay the
        // edge across the upper relief, beyond the projecting boss.
        // In board space +X faces the attacker. The margin allows for
        // the metal either side of the sword's centre line.
        const auto Normal=FaceToPlayer.RotateVector(FVector(.9778,.1174,.1737).GetSafeNormal());
        const auto Edge=FaceToPlayer.RotateVector(FVector(-.17715,.90595,.38455).GetSafeNormal());
        const FVector Strike=Goal+Normal*1.70;
        const double Catch=FMath::Clamp(33.-.34*(Goal.Y-35.),22.,37.);
        Touch.Grip=Strike-Edge*Catch;
        Touch.Bearing=FMath::Atan2(Edge.X,Edge.Y)/Rad;
        Touch.Pitch=FMath::Atan2(Edge.Z,Edge.Size2D())/Rad;
        return Touch;
    };
    const double Distance=FMath::Max(Goal.Y,18.);
    const FVector Aim(FMath::Clamp(Goal.X,-53.,41.),Distance,FMath::Clamp(Goal.Z,86.,159.));
    const bool Head=Id=="mace"||Id=="axe";
    // A two-handed overhead needs space behind the leading fist for
    // the other hand. Let the edge take the contact above the grip.
    const bool High=Long&&Heavy&&Id!="spear";
    const double Pull=High?12.:Long?26.:43.-32.*Ramp(Distance,46.,103.);
    const double Side=Long?FMath::Clamp(Aim.X+Pull,-19.,11.):FMath::Clamp(Aim.X-Pull,-57.,-16.);
    const double Reach=FMath::Clamp(Distance-(High?16.:Long?13.:21.),Long?29.:16.,Long?60.:52.);
    FVector Grip(Side,Reach,Aim.Z-(High?9.:Long?10.:5.));
    if(Head)Grip=FVector(-46.,7.+.11*Distance,124.);
    FVector Face=FVector::ZeroVector;
    const bool Axe=Id=="axe";
    // Rotate the axe beard with the fist as the shaft converges.
    for(int32 Pass=0;Pass<(Axe?3:1);++Pass)
    {
        const auto Span=Aim-Grip-Face;
        Bind.Bearing=FMath::Clamp(FMath::Atan2(Span.X,FMath::Max(3.,Span.Y))/Rad,-87.,87.);
        Bind.Pitch=FMath::Clamp(FMath::Atan2(Span.Z,Span.Size2D())/Rad,-28.,29.);
        if(Axe)
        {
            const auto Pose=Z(-Bind.Bearing)*X(Bind.Pitch-90.)*Z(Bind.Roll-(Heavy?14.:36.));
            Face=Pose.GetAxisY()*19.;
        }
    }
    if(Head)
    {
        const auto Axis=Z(-Bind.Bearing)*X(Bind.Pitch-90.);
        Grip=Aim-Axis.GetAxisZ()*YardForge::Length(Id)-Face;
    }
    Bind.Grip=Grip;
    if(Id=="sword"||Id=="emberblade")
        Bind=Mix(Bind,Raised(Bind),1.-Ramp(Distance,40.,70.));
}

// Use the pose the opponent is showing now. A sword crosses the near
// surface of the chest on the way through. A mace or axe needs the head
// of the weapon there. Pull the hand back in a clinch, never grow the
// weapon to account for reach allowed by the damage sector.
static void SeatEdge(FStroke& Bind,const FYardFigure& Figure,const FYardFighter& F,bool Reverse,bool Drop,double Close)
{
    const auto& Goal=Figure.StrikeSeat;
    if(Figure.StrikeGuard.IsSet()&&Goal.Y>8.&&Goal.Z>80.)
    {
        CatchShield(Bind,Goal,Figure.StrikeGuard.GetValue(),F.Weapon(),F.Action.Kind=="heavy");
        return;
    }
    if(Goal.Y<17.||Goal.Z<34.||Goal.Z>231.)return;
    const auto Id=F.Weapon();
    const bool Axe=Id=="axe",Mace=Id=="mace",Spear=Id=="spear",Long=YardForge::TwoHands(Id);
    const double Low=1.-Ramp(Goal.Z,88.,119.);
    const double Reach=FMath::Clamp(Goal.Y,43.,205.);
    const double Tight=1.-Ramp(Reach,73.,121.);
    const double Side=Reverse&&!Drop?1.:-1.;
    const double Limit=FMath::Min(65.,Reach*.5);
    const double X0=FMath::Clamp(Goal.X,-Limit,Limit);
    const double Z0=FMath::Clamp(Goal.Z,74.,158.);
    const double Face=Spear?0.:Drop?4.:(Axe||Mace)?2.+5.*Ramp(Reach,65.,95.):7.;
    const double Hand=Long?(Spear?44.:43.):Axe||Mace?62.:47.;
    const double Lateral=Long?FMath::Lerp(-8.,-3.,Tight):FMath::Lerp(-25.,-17.,Tight);
    const double Forward=FMath::Clamp(Reach-Hand,Long?38.:26.,Spear?72.:Long?68.:Axe||Mace?78.:65.);
    const double Z0Grip=FMath::Clamp(Z0+(Drop?10.:Spear?0.:-5.)+18.*Low,99.,Drop?147.:136.);
    FVector Grip(Lateral+.19*X0,Forward,Z0Grip-7.*Close);
    // An axe has an offset edge. Its beard and the hand rotate together.
    const FVector Target(X0+Side*Face,Reach-4.,Z0+(Drop?2.:-1.));
    const double U=Ramp(Goal.Y,17.,51.)*(1.-Ramp(FMath::Abs(Goal.X)-Limit,0.,40.));
    const auto SetAxis=[&](FVector Aim)
    {
        Aim.Y=FMath::Max(14.,Aim.Y);
        Bind.Bearing=FMath::Clamp(FMath::Atan2(Aim.X,Aim.Y)/Rad,-62.,62.);
        Bind.Pitch=FMath::Clamp(FMath::Atan2(Aim.Z,Aim.Size2D())/Rad,-49.,34.);
    };
    const auto Original=Bind;
    SetAxis(Target-Grip);
    if(Axe)
    {
        const auto Pose=Z(-Bind.Bearing)*X(Bind.Pitch-90.)*Z(Bind.Roll-(F.Action.Kind=="heavy"?14.:36.));
        const auto FaceOffset=Pose.GetAxisY()*19.;
        Grip=Grip-FaceOffset*.32;
        SetAxis(Target-Grip-FaceOffset);
    }
    Bind.Grip=Grip;
    Bind=Mix(Original,Bind,U);
}

static bool SameCut(const FYardFigure& Figure,const FYardFighter& F)
{
    const auto& H=Figure.Withdrawal;
    const double Dt=F.Clock-H.Clock;
    return !Figure.Seek&&H.Clock>=0.&&H.Cutting&&H.Kind==F.Action.Kind&&H.Weapon==F.Weapon()&&
        H.Progress<=F.Action.Progress&&Dt>=0.&&Dt<.16&&FVector::Dist(F.Feet,H.Root)<120.;
}

static void ReadGuard(const FActing& P,FYardFigure& Figure,const FYardFighter& F)
{
    auto& H=Figure.Withdrawal;
    if(!Figure.VaultPlayer||F.Menu||!P.Linked||F.Weapon()=="spear"||F.Action.Kind!="light"||
       Figure.Footwork.Beat!=FDelveStride::Reverse||Figure.OpposingCreature!="sentinel")
        H.WatchGuard=false;
    // A raised shield already gives us the line to take. Commit to that
    // wind-up for the whole cut, even if the guard subsequently drops.
    else if(!SameCut(Figure,F))H.WatchGuard=!Figure.StrikeGuard.IsSet();
}

// The solver above supplies the target height and reach. Keep that
// bind and fit the neighbouring poses around it in the contact clock.
static void VaultCuts(FActing& P,FYardFigure& Figure,const FYardFighter& F,double Before,double After)
{
    const auto& Foot=Figure.Footwork;
    if(!Figure.VaultPlayer||F.Menu||P.Launcher)return;
    const bool Heavy=F.Action.Kind=="heavy";
    const int32 Number=Foot.Beat;
    if(Number<0||Number>FDelveStride::Heavy||(!Heavy&&F.Action.Kind!="light"))return;
    const auto Id=F.Weapon();
    const bool Linked=P.Linked,Spear=Id=="spear",Axe=Id=="axe",Mace=Id=="mace";
    const bool Staff=Id=="staff"||Id=="froststaff";
    const bool Finish=Number==FDelveStride::Finish,Reverse=Number==FDelveStride::Reverse;
    const bool Drop=!Spear&&(Heavy||Finish);
    const auto Shape=Spear?DelveGesture::Drive:Drop?DelveGesture::Drop:
        Reverse?(Linked?DelveGesture::Across:DelveGesture::Back):
        (Linked?DelveGesture::Sweep:DelveGesture::Cut);
    const bool Low=Figure.OpposingCreature=="hound";
    const auto& A=F.Action;
    const double Phase=Before+After;
    const double Mass=Heavy?1.:Finish?.95:Mace?.88:Axe?.81:Linked?.74:.62;
    // Carry the same two-handed wind-up whether or not the Sentinel
    // has raised the shield yet. The board only decides the bind.
    const double Offset=A.Elapsed-A.Contact;
    const bool Overhead=Linked&&Heavy&&!Spear;
    const bool ReturnCut=Figure.Withdrawal.WatchGuard;
    const bool WindOver=(Overhead||ReturnCut)&&Offset<0.;
    const bool OpenCut=!Spear&&!Foot.Deflected&&(WindOver||!Figure.StrikeGuard.IsSet());
    const double Extra=OpenCut?(Offset<0.?1.:Ramp(Offset,.016,.090)):0.;
    const double Gather=(Spear?.458:Heavy?.591:Finish?.469:Mace?.412:Axe?.387:.34)-
        Extra*(Heavy?.066:Finish?.047:.015);
    const double Set=(Heavy?.436:Finish?.407:Mace?.33:Spear?.24:.373)+.052*Extra;
    const double Cut=FMath::Clamp((Before-Gather)/(1.-Gather),0.,1.);
    // Give the first drawn guard its actual bind at common frame rates.
    // Compress just the outgoing curve. The next queued stroke keeps
    // the same entrance time and recovery.
    const double Brace=A.Fired&&Figure.StrikeGuard.IsSet()?
        FMath::Min(.28,.016/FMath::Max(.001,(A.Duration-A.Contact)*Set)):0.;
    const double Tail=FMath::Clamp((After/Set-Brace)/(1.-Brace),0.,1.);
    const double EaseIn=Ramp(Before,0.,Gather);
    const double EaseOut=Ramp(After,Set,1.);
    const double Weight=EaseIn*(1.-EaseOut);
    const double Aligned=Before<Gather?.45*Before/Gather:After<=0.?.45+.55*Cut:
        After<Set?1.+.32*Tail:1.32+.68*(After-Set)/(1.-Set);
    const auto Body=DelveGesture::Read(Shape,Aligned);
    const auto Wind=DelveGesture::Read(Shape,.45);
    const auto Exit=DelveGesture::Read(Shape,1.32);
    const auto Home=Linked?Pair:Free;
    auto& S=P.Stroke;
    FActing At=P;
    At.Stroke=Spear?Sample(Thrust,.32):Linked?(Heavy?Sample(Hammer,.6):Sample(Sweep,.32)):
        (Heavy?Sample(Hard,.6):Sample(Quick,.32));
    if(Low&&Figure.Gap>0.&&!Figure.HasGuard)
        LowCut(At,Figure,F,Heavy,1.,0.);
    else Brush(At,Figure,F,Heavy,1.,0.);
    auto Bind=At.Stroke;
    if(!Spear&&!Drop)
    {
        Bind.Bearing+=Linked?8.:4.;
        Bind.Grip.X+=1.9;
    }
    // Judge room from the opponent's feet. A shield can move half
    // a metre in front of the chest without either fighter stepping.
    const double Close=Overhead&&Figure.OpposingCreature=="sentinel"?
        1.-Ramp(Figure.Gap-Foot.Remaining,111.,167.):0.;
    SeatEdge(Bind,Figure,F,Reverse,Drop,Close);
    const bool HeadFirst=Heavy&&(Axe||Mace)&&Figure.OpposingCreature=="sentinel";
    if(Drop&&(Axe||Mace)&&Figure.StrikeGuard.IsSet())
    {
        // In a clinch a full-length grip would put the fist beyond
        // the elbow's reach. Measure from the loaded shoulder in the
        // common rig, then slide along the wood during the lift.
        const FVector Shoulder(-10.,23.,120.);
        const double Slide=FMath::Clamp(.98*(Bind.Grip-Shoulder).Size()-34.,0.,28.);
        P.ShortGrip=Slide*Beat(Phase,.09,.78,1.08,1.71);
    }
    else if(HeadFirst&&Offset<0.)
    {
        // The board can come up in the last step. Carry the hand
        // low and close on approach, then reach through an open guard.
        const double Tight=1.-Ramp(Figure.Gap-Foot.Remaining,101.,129.);
        P.ShortGrip=20.*Tight*Ramp(Phase,.14,.77);
        Bind.Grip+=FVector(-17.25,-20.25,-15.75)*(Tight*Ramp(-Offset,.002,.048));
    }
    else if(!Drop&&(Axe||Mace)&&!Figure.StrikeGuard.IsSet())
    {
        // At close range the head can pass behind the body. Run the
        // handle through the palm, keeping the edge on the same line.
        const auto& Goal=Figure.StrikeSeat;
        const auto Rotation=Z(-Bind.Bearing)*X(Bind.Pitch-90.)*Z(Bind.Roll-36.);
        const auto Axis=Rotation.GetAxisZ();
        const auto Edge=Bind.Grip+Axis*YardForge::Length(Id)+(Axe?Rotation.GetAxisY()*19.:FVector::ZeroVector);
        const double Depth=FVector::DotProduct(Edge-Goal,Axis);
        const double OnLine=Ramp(Goal.Y,17.,45.)*(1.-Ramp(FMath::Abs(Goal.X)-Goal.Y*.5,0.,25.));
        const double Slide=FMath::Clamp(Depth-4.,0.,24.)*OnLine;
        P.SlideHaft=true;
        P.ShortGrip=Slide*Beat(Phase,.04,.74,1.08,1.73);
    }
    if(Overhead||HeadFirst||ReturnCut)
    {
        // Reach the moving shield at contact. When it drops, an overhead
        // has 35 ms to follow through. A quick return has to clear the
        // board and meet the body on the same beat.
        auto& H=Figure.Withdrawal;
        const double Dt=F.Clock-H.Clock;
        const bool Shield=Figure.StrikeGuard.IsSet();
        const double Left=(Shield||ReturnCut?0.:.035)-Offset;
        const bool Same=SameCut(Figure,F);
        H.TrackingShield=Shield||(Same&&H.TrackingShield&&Left>0.);
        if(Same&&H.TrackingShield&&Left>0.)
        {
            const double Span=FMath::Clamp(Dt+Left,.001,.095);
            Bind=Mix(H.Predicted,Bind,FMath::Min(1.,Dt/Span));
        }
        H.Predicted=Bind;
    }
    // In close quarters start turning across the shield side before
    // it rises. Sweep back onto the chest if the guard stays open.
    const double Inside=ReturnCut?1.-Ramp(Figure.Gap-Foot.Remaining,88.,125.):0.;
    if(Inside>0.&&!Figure.StrikeGuard.IsSet()&&Offset<0.)
    {
        const double Near=Inside*Ramp(-Offset,0.,.084);
        Bind.Bearing-=38.*Near;
        Bind.Grip.X-=7.*Near;
    }
    FStroke Load=Home,Follow=Home;
    if(Spear)
    {
        const double Height=Finish?20.:Reverse?-11.:0.;
        Load=Sample(Thrust,.192);
        Load.Grip=FVector(-26.,Heavy?34.:41.,114.+Height);
        Load.Pitch=Heavy?2.:7.-Height*.29;Load.Bearing=Reverse?-4.:-10.;
        Follow=Bind;
        Follow.Grip+=FVector(-4.,-8.,Low?-5.:Reverse?6.:-3.);
        Follow.Bearing+=Reverse?-6.:4.;
    }
    else if(Drop)
    {
        Load=Linked?Sample(Hammer,.435):Sample(Hard,.404);
        Load.Grip+=FVector(Linked?-2.:Axe?4.:-5.,-5.,-1.);
        Load.Pitch=Mace?118.:Linked?105.:110.;
        Load.Bearing=Finish?-19.:Axe?-32.:Linked?-42.:-12.;
        Follow=Linked?Sample(Hammer,.766):Sample(Hard,.745);
        Follow.Grip=FVector(Linked?16.:Axe?-4.:-14.,Linked?56.:53.,Low?82.:88.);
        Follow.Pitch=Linked?-29.:Axe?-34.:Mace?-42.:-38.;
        Follow.Bearing=Linked?15.:Axe?43.:22.;
        Follow.Roll=Linked?-29.:Mace?1.:-6.;
    }
    else
    {
        const double Width=Staff?83.:Linked?89.:Axe?76.:Mace?66.:91.;
        Load=Linked?Sample(Sweep,.146):Sample(Quick,.142);
        Load.Grip=Linked?FVector(-31.,37.,133.):FVector(-46.,17.,Mace?147.:137.);
        Load.Bearing=-Width;Load.Pitch=Staff?23.:Axe?53.:Mace?66.:29.;
        Follow=Linked?Sample(Sweep,.423):Sample(Quick,.417);
        Follow.Grip=Linked?FVector(21.,51.,104.):FVector(13.,48.,Low?96.:106.);
        Follow.Pitch=Staff?-7.:Axe?-23.:Mace?-18.:-9.;
        Follow.Bearing=Width-4.;
        if(Reverse)
        {
            const FStroke Right=Load;
            Load=ReadyFor(Number,Linked,false);
            Load.Grip=Linked?FVector(15.,48.,125.):FVector(8.,46.,122.);
            Load.Bearing=Width-7.;Load.Pitch=Linked?9.:13.;
            Follow=Right;
            Follow.Grip=Linked?FVector(-30.,40.,138.):FVector(-43.,26.,143.);
            Follow.Bearing=-Width+8.;Follow.Pitch=Linked?34.:47.;
            Follow.Swivel=19.;
        }
    }
    // Preserve recorded hand travel without forcing a second hand off a
    // rigid shaft. The arm IK below enforces the actual reach interval.
    const double GripWeight=Spear?.14:Drop?.22:Linked?.31:.36;
    Load.Grip+=(Wind.Wrist-Load.Grip)*GripWeight;
    Follow.Grip+=(Exit.Wrist-Follow.Grip)*GripWeight;
    if(!Spear&&Linked)
    {
        Load.Grip.Y=FMath::Max(Load.Grip.Y,Drop?25.:36.);
        Follow.Grip.Y=FMath::Max(Follow.Grip.Y,40.);
    }
    // Keep the flat approach on a linked sweep and the full rebound
    // on a resolved block.
    // The first visible sample arrives just past the hit. Preserve the
    // live edge and spark there, then open the rest of the arc smoothly.
    const double Force=Foot.Deflected||(Linked&&!WindOver&&Figure.StrikeGuard.IsSet())?0.:
        OpenCut?(Offset<0.?1.:Ramp(Offset,.016,.075)):
        Offset<0.?Ramp(-Offset,0.,.039):Ramp(Offset,.016,.064);
    const double Floor=Low?1.:Figure.StrikeSeat.Y>17.?1.-Ramp(Figure.StrikeSeat.Z,75.,116.):0.;
    if(Force>0.)
    {
        const auto Drawn=Load,Released=Follow;
        // Stay on line for a thrust. Take a heavy edge back over
        // the shoulder and turn it across the leading knee.
        if(Spear)
        {
            Load.Grip+=FVector(-5.,-11.,-3.);
            Load.Pitch-=5.;
            Follow.Grip+=FVector(3.,13.,0.);
        }
        else if(Drop)
        {
            Load.Grip+=FVector(Linked?-12.:-8.,Linked?-4.:-12.,6.);
            Load.Bearing=Linked?8.:14.;
            Load.Pitch=(Mace?138.:Axe?129.:Linked?134.:132.)-(Finish?7.:0.);
            Follow.Grip+=FVector(Linked?7.:9.,4.,0.);
            Follow.Bearing=Linked?49.:Axe?67.:57.;
            Follow.Pitch=Linked?-43.:Axe?-49.:Mace?-55.:-50.;
            Follow.Pitch+=(Linked?15.:6.)*Floor;
        }
        else if(Reverse)
        {
            Load.Grip+=FVector(8.,6.,4.);
            Load.Bearing=Linked?102.:Axe?96.:100.;
            Follow.Grip+=FVector(-8.,-10.,1.);
            Follow.Bearing=Staff?-96.:Mace?-98.:-105.;
            Follow.Pitch-=9.;
        }
        else
        {
            Load.Grip+=FVector(Linked?-8.:-15.,Linked?-5.:-18.,3.);
            Load.Bearing=Staff?-106.:Linked?-116.:Axe?-112.:Mace?-104.:-117.;
            Load.Pitch-=Axe?16.:Mace?12.:9.;
            Follow.Grip+=FVector(6.,5.,-3.);
            Follow.Bearing=Staff?101.:Linked?105.:Axe?105.:Mace?100.:106.;
            Follow.Pitch-=7.;
        }
        // The faster pickup spends more of the wind-up blending out
        // of guard. Reach back to keep the same sweep at full load.
        if(OpenCut)
        {
            if(Drop)Load.Pitch+=Finish||Linked?10.:4.;
            else Load.Bearing+=Reverse?6.:-8.;
        }
        Load=Mix(Drawn,Load,Force);
        Follow=Mix(Released,Follow,Force);
    }
    if(Foot.Contacts>0&&!Spear)
    {
        const double Drag=Foot.Contacts>1?.05:Mace?.27:Axe?.22:.10;
        Follow=Mix(Follow,Bind,Drag);
    }
    if(Foot.Deflected)
    {
        Follow=Bind;
        Follow.Grip+=FVector(Reverse?4.:-5.,-18.,10.);
        Follow.Pitch+=Spear?10.:32.;
        Follow.Bearing+=Spear?-5.:Reverse?17.:-19.;
    }
    const auto Travel=StrikeArc(Load,Bind,Follow,After>0.?Tail:Cut-1.,
        A.Contact*(1.-Gather),(A.Duration-A.Contact)*Set,Foot.Deflected,Force);
    auto From=Home,To=Home;
    if(!A.Fired&&Foot.Blend>0.f)From=Mix(From,ReadyFor(Number,Linked,Spear),Foot.Blend);
    if(Foot.Prepare>=0&&A.Fired)
        To=Mix(To,ReadyFor(Foot.Prepare,Linked,Spear),Foot.Blend);
    // Match the relaxed hand (including breath) on the unlinked ends.
    const double Link=Foot.Blend;
    if(Before<Gather)From=Mix(From,S,(1.-Link)*(1.-Ramp(Before,0.,.18)));
    if(After>Set)To=Mix(To,S,(1.-Link)*Ramp(After,.81,1.));
    S=Mix(Mix(From,Travel,EaseIn),To,EaseOut);
    if(Figure.StrikeGuard.IsSet()&&(Id=="sword"||Id=="emberblade")&&Before<1.)
    {
        // Keep the hand out of the rising shield in a crowded return.
        const double Tight=1.-Ramp(Figure.StrikeSeat.Y,40.,70.);
        S.Grip+=Figure.StrikeGuard.GetValue().RotateVector(FVector::ForwardVector)*
            (Tight*Beat(Before,.04,.42,.63,1.)*22.);
    }
    const double LoadLeg=Beat(Phase,.0,.29,.47,.86);
    const double Drive=Beat(Phase,.38,.93,1.1,1.78);
    const double Carry=Beat(Phase,.88,1.21,1.34,1.87);
    const double Spring=Beat(Phase,1.26,1.70,1.75,2.);
    const double Check=Foot.Deflected?Beat(After,.0,.19,.24,.76):0.;
    const double Point=Spear?1.:0.;
    const double Side=Reverse?-1.:1.;
    const double Cross=Drop?.56:Spear?.29:1.;
    const double Depth=(Low?2.4:0.)+1.6*Mass;
    FVector WeightShift=Body.Hips;
    WeightShift.X=Cross*(WeightShift.X+.31*Body.Shift)+Side*(-2.1*LoadLeg+3.6*Carry);
    WeightShift.Y+=-(2.4+2.9*Mass)*LoadLeg+(4.4+1.5*Mass+2.1*Point)*Drive+2.1*Carry-4.6*Check;
    const double Lunge=(Axe||Mace)?Drive*Ramp(Figure.StrikeSeat.Y,108.,146.):0.;
    WeightShift.Y+=Lunge*5.;
    WeightShift.Z-=Mass*(4.1*LoadLeg+2.2*Drive+5.8*Carry)+Depth*Drive-1.4*Spring;
    S.Hips+=(WeightShift-S.Hips)*Weight;
    // The pelvis leads, the ribs continue across the bind and the wrist
    // recoils on a shield. Keep the head looking at the chosen enemy.
    const double Twist=Drop?Body.Twist*.65+22.*LoadLeg-16.*Drive-24.*Carry:
        Spear?Body.Twist*.48+19.*LoadLeg-19.*Drive-7.*Carry:
        Body.Twist*.98+Side*(5.*LoadLeg-6.*Carry);
    const double Lean=FMath::Clamp(Body.Lean*(Drop?.68:.32)+4.-5.*LoadLeg+
        (Low?10.:5.)*Drive+4.4*Carry+5.*Point*Drive+3.*Lunge-8.*Check,-6.,29.);
    S.Yaw+=(Twist+Side*9.*Check-S.Yaw)*Weight;
    S.Lean+=(Lean-S.Lean)*Weight;
    const double Hip=Body.Pivot*.86+Side*(4.*LoadLeg-9.*Drive-3.*Carry);
    P.Pivot=FMath::Lerp(P.Pivot,Hip-.34*S.Yaw,Weight);
    P.Tilt=FMath::Lerp(P.Tilt,.48*Body.Tilt+Side*(4.8*LoadLeg-5.6*Carry+3.2*Check),Weight);
    P.Brace=FMath::Clamp((Body.Brace*.64+6.*LoadLeg-4.*Carry)*Weight,-12.,11.);
    P.Shoulder=FMath::Clamp((Body.Elbow-28.)*.26,-5.,8.)*Weight;
    S.Swivel+=FMath::Clamp((Body.Elbow-29.)*.48,-12.,14.)*Weight*(1.-Drive);
    if(!Spear&&Linked&&Staff)S.Grip.Y+=2.6*(LoadLeg+Carry);
    if(!Drop&&!Linked&&(Axe||Mace||Id=="sword")&&
       Figure.StrikeSeat.Y>100.&&!Figure.StrikeGuard.IsSet())
    {
        // When the opponent steps out, drive off the trailing leg.
        // Bring the hip and chest forward within the existing arm limits.
        const auto& Goal=Figure.StrikeSeat;
        const double Line=1.-Ramp(FMath::Abs(Goal.X),.33*Goal.Y,.72*Goal.Y);
        const double Beyond=Goal.Size2D()-YardForge::Length(Id);
        const double Reach=Ramp(Beyond,70.,98.)*Line;
        const double Extend=Reach*Beat(Phase,.24,.947,1.10,1.84);
        S.Hips.Y+=11.*Extend;
        S.Hips.Z-=2.4*Extend;
        S.Lean+=16.*Extend;
        S.Grip.Y+=25.*Extend;
        S.Grip.X+=FMath::Clamp(Goal.X*.24,-12.,12.)*Extend;
        S.Grip.Z+=3.6*Extend;
    }
    if(Inside>0.)
    {
        // Leave space for the second hand as the butt crosses the belt.
        const double Settle=Inside*Beat(Phase,.29,.85,1.34,1.93);
        S.Hips.Y-=15.*Settle;
        S.Lean-=7.*Settle;
    }
    if(Close>0.)
    {
        // Take the weight on the back leg as the arms fold. On a
        // rebound, keep the pommel in front of the face.
        const double Brake=Beat(Phase,.39,.755,1.44,1.91)*Close;
        S.Hips.Y-=18.*Brake;
        S.Lean-=10.*Brake;
        if(Foot.Deflected)S.Grip.Y+=12.*Beat(After,.058,.23,.45,.81)*Close;
    }
    // Give the trailing hand room beside the ribs as the blade comes
    // round. On a short descending cut let the leading hand pass outside
    // the shoulder. Return to the solved bind before the first hit.
    const bool OpenPair=Linked&&!Spear&&Number==FDelveStride::Open;
    const bool CloseFinish=!Linked&&Finish;
    if((OpenPair||CloseFinish)&&!Low&&Figure.OpposingCreature!="sentinel"&&!Figure.StrikeGuard.IsSet()&&Phase<1.)
    {
        const double Gap=Figure.Gap-Foot.Remaining;
        const double Room=Ramp(Gap,59.,88.)*(1.-Ramp(Gap,100.,131.))*(Staff?.66:1.);
        const double Belt=Beat(Phase,.12,.63,.777,1.)*Room;
        const double Pull=Beat(Phase,.21,.63,.763,1.)*Room;
        S.Hips.X+=(OpenPair?7.:5.)*Belt;
        S.Grip+=(OpenPair?FVector(-12.,-7.,-6.):FVector(-11.,-10.,-9.))*Pull;
        if(CloseFinish)S.Roll+=22.*Belt;
    }
    if(Force<=0.)return;
    // Sink onto the trailing leg, let the belt unwind first and carry
    // the ribs over the leading knee. Keep the live contact pose intact.
    const double Lead=Drop||Spear?1.:Side;
    const double WindUp=EaseIn*(1.-Ramp(Cut,.05,.93))*Force;
    const double Plant=Ramp(Before,0.,Gather*.86)*(1.-Ramp(Cut,0.,.72))*Force;
    const double LeadOut=Reverse&&!Drop&&!Spear?.37:.12;
    const double SweepOut=Beat(After,Set*LeadOut,Set*.96,Set*1.03,1.)*Force;
    const double Push=Beat(After,Set*LeadOut*.83,Set*.83,Set*.91,.88)*Force;
    const double Turn=Lead*((Spear?23.:Drop?43.:32.)*WindUp-(Spear?12.:Drop?23.:19.)*SweepOut);
    S.Yaw+=Turn;
    P.Pivot+=Lead*((Drop?21.:Spear?11.:13.)*Plant-(Drop?15.:Spear?6.:10.)*Push)-.34*Turn;
    S.Hips+=FVector(Lead*((Drop?-4.8:-2.2)*Plant+(Drop?3.8:2.6)*Push),
        -(Drop?10.:6.)*Plant+(Drop?7.:4.4)*Push,-3.7*Plant-3.1*Push);
    S.Lean+=-(Drop?9.:3.)*WindUp+(Drop?5.:4.)*SweepOut;
    P.Tilt+=Lead*(4.9*WindUp-4.4*SweepOut);
    P.Shoulder+=3.8*WindUp-3.2*SweepOut;
    // On an open heavy, let the hips lead the edge out over the knee.
    // Start after first visible contact. Leave the point and shield binds alone.
    if(Heavy&&OpenCut&&Offset>0.)
    {
        const double Arc=Beat(After,.058,.465,.508,.975)*Force;
        const double Belt=Beat(After,.041,.343,.43,.88)*Force;
        const double Pull=Arc*(Mace?.67:Axe?.78:Staff?.88:1.);
        const bool Covered=!Linked&&!F.Shield().IsNone();
        S.Bearing+=(Covered?18.:Linked?41.:32.)*Pull;
        S.Pitch+=(Linked?10.:Covered?3.:6.)*Pull;
        S.Grip+=FVector(Linked?10.:Covered?0.:6.,Covered?5.:-8.,3.)*Pull;
        if(Covered)P.Brace-=3.5*Arc;
        S.Hips+=FVector(3.,2.,-1.)*Belt;
        const double Ribs=15.*Arc;
        S.Yaw-=Ribs;
        P.Pivot+=.34*Ribs-10.*Belt;
        P.Tilt-=2.3*Arc;
    }
    if(!Linked&&!Drop)
        S.Grip.Y+=(Reverse?5.:8.)*Beat(After,0.,Set*.47,Set*.61,Set*1.3)*Force;
    if(!Linked&&!F.Shield().IsNone())
    {
        const double Clear=Reverse&&!Drop?Beat(Before,.12,.51,.72,1.):Beat(After,.03,.36,.82,1.);
        P.Brace-=5.8*Clear*Force;
        S.Grip.Z+=(3.+Floor*3.)*Clear*Force;
    }
}

static FStroke CounterTurn(FStroke Held,double Counter,double Limit)
{
    Held.Grip=Z(Counter).RotateVector(Held.Grip);
    Held.Hips=Z(Counter).RotateVector(Held.Hips);
    Held.Bearing-=Counter;
    Held.Yaw=FMath::Clamp(Held.Yaw+Counter,-Limit,Limit);
    return Held;
}

static void CarryBody(FActing& P,const FUpperBody& From,double Torso,double Arm)
{
    P.Tilt=FMath::Lerp(From.Tilt,P.Tilt,Torso);
    P.Pivot=FMath::Lerp(From.Pivot,P.Pivot,Torso);
    P.Shoulder=FMath::Lerp(From.Shoulder,P.Shoulder,Arm);
    P.Spread=FMath::Lerp(From.Spread,P.Spread,Arm);
    P.Brace=FMath::Lerp(From.Brace,P.Brace,Torso);
    P.Blow=FMath::Lerp(From.Blow,P.Blow,Arm);
}

// A shield, hit or dodge can cancel a cut after it has already landed.
// Start that response immediately. Let the sword hand finish its path
// from the last visible grip instead of teleporting to a waiting guard.
static void Withdraw(FActing& P,FYardFigure& Figure,const FYardFighter& F,double Before)
{
    auto& History=Figure.Withdrawal;
    if(!Figure.VaultPlayer||F.Menu||P.Launcher||Figure.Seek)
    {
        History.Clock=-1.;
        return;
    }
    const double Clock=F.Clock,Elapsed=Clock-History.Clock;
    const double Facing=Figure.Footwork.Turn.Facing;
    const auto& A=F.Action;
    const bool Cutting=A.Kind=="light"||A.Kind=="heavy";
    const bool Same=History.Clock>=0.&&Elapsed>=0.&&Elapsed<.16&&
        F.Weapon()==History.Weapon&&FVector::Dist(F.Feet,History.Root)<120.;
    if(!Same){History.Length=0.;History.Pickup=false;}
    else if(Cutting&&!A.Fired&&Figure.Footwork.Blend<.2&&
        (!History.Cutting||A.Progress+.3<History.Progress))
    {
        History.From=History.Last;
        History.Original=History.Facing;
        History.Pickup=true;
        History.Length=0.;
    }
    // A held cut finishes at the next wind-up. If the player changes
    // orders on that last tick, carry the loaded hands through the
    // transition just as we would on an earlier interruption.
    else if(History.Cutting&&(History.Progress<.97||History.Prepared)&&
        (!Cutting||(A.Kind!=History.Kind&&History.Progress<.85)))
    {
        History.From=History.Last;
        History.Original=History.Facing;
        History.Started=History.Clock;
        History.Pickup=false;
        History.Length=A.Kind=="dodge"?.157:.174;
    }
    // Leave the visible guard or dodging pose without snapping through
    // idle. Give a long shaft more of the available wind-up. During a
    // large redirect lift the edge and turn first through the hips.
    if(History.Pickup)
    {
        const double Turn=FMath::Clamp(double(FMath::FindDeltaAngleDegrees(
            float(Facing),float(History.Original))),-63.,63.);
        const double Twist=Ramp(FMath::Abs(Turn),8.,57.);
        const double Span=F.Weapon()=="spear"?.86:P.Linked?.69+.16*Twist:.55+.19*Twist;
        const double T=Cutting&&!A.Fired&&A.Contact>0.?FMath::Clamp(Before/Span,0.,1.):1.;
        if(T>=1.)History.Pickup=false;
        else
        {
            const auto& From=History.From;
            const double U=T+.13*(T-Ease(T));
            const double Counter=Turn*(P.Linked?.08:.26);
            P.Stroke=Mix(CounterTurn(From.Stroke,Counter,68.),P.Stroke,U);
            P.Stroke.Pitch+=FMath::Clamp(72.-P.Stroke.Pitch,0.,P.Linked?14.:28.)*Twist*4.*U*(1.-U);
            CarryBody(P,From,U,U);
        }
    }
    if(History.Length>0.)
    {
        // Counter the root turn while the arm comes back across the body.
        // Limit the twist at the shoulder and hand the next wind-up its
        // full pose well before it may reach another enemy.
        const double T=FMath::Clamp((Clock-History.Started)/History.Length,0.,1.);
        double U=T+.27*(Ease(T)-T);
        if(P.Linked&&F.Guarding)
        {
            // The shaft is the guard. Reach its braced pose on the
            // first actual catch, even when the defence started late.
            if(Figure.GuardImpact>=0.&&Figure.GuardImpact<.06)U=1.;
            else if(P.Guard<.999)P.Stroke=Mix(P.Stroke,Bar(F,Figure,true),.67);
        }
        if(Cutting)U=FMath::Max(U,Ramp(A.Elapsed,0.,.65*A.Contact));
        if(U>=1.)History.Length=0.;
        else
        {
            const auto& From=History.From;
            const double Counter=.42*FMath::Clamp(double(FMath::FindDeltaAngleDegrees(
                float(Facing),float(History.Original))),-43.,43.);
            const auto Held=CounterTurn(From.Stroke,Counter,74.);
            const auto Hips=FMath::Lerp(Held.Hips,P.Stroke.Hips,A.Kind=="dodge"?Ramp(T,0.,.58):T);
            // Keep the tip above the shield while returning a long
            // shaft across the body. Both hands stay on one rigid axis.
            const double Lift=Ramp(FMath::Abs(Held.Bearing-P.Stroke.Bearing),34.,108.);
            P.Stroke=Mix(Held,P.Stroke,U);
            P.Stroke.Pitch+=FMath::Clamp(76.-P.Stroke.Pitch,0.,P.Linked?31.:17.)*
                Lift*4.*U*(1.-U);
            P.Stroke.Hips=Hips;
            CarryBody(P,From,T,U);
        }
    }
    // A board can drop or an attack can turn into a roll in one tick.
    // Keep the hand on the haft through that change and during hit pause.
    const double Travel=Same?Elapsed*165.:0.;
    const double PreviousGrip=Same?History.ShortGrip:0.;
    P.ShortGrip=History.ShortGrip=FMath::Clamp(P.ShortGrip,PreviousGrip-Travel,PreviousGrip+Travel);
    History.Last={P.Stroke,P.Tilt,P.Pivot,P.Brace,P.Shoulder,P.Spread,P.Blow};
    // Save the palm path before sliding the haft. Otherwise a block or
    // quick follow-up would apply this offset twice on the next pickup.
    const double PreviousHaft=Same?History.HaftTravel:0.;
    History.HaftTravel=FMath::Clamp(P.SlideHaft?P.ShortGrip:0.,PreviousHaft-Travel,PreviousHaft+Travel);
    if(History.HaftTravel>0.)
        P.Stroke.Grip-=(Z(-P.Stroke.Bearing)*X(P.Stroke.Pitch-90.)).GetAxisZ()*History.HaftTravel;
    History.Facing=Facing;
    History.Clock=Clock;
    History.Weapon=F.Weapon();
    History.Root=F.Feet;
    History.Kind=A.Kind;
    History.Progress=A.Progress;
    History.Prepared=Cutting&&A.Fired&&Figure.Footwork.Prepare>=0&&Figure.Footwork.Blend>0.;
    History.Cutting=Cutting;
}

#include "Delve.h"
#include "DelveGround.h"

void FDelve::Cancel(bool KeepLanding)
{
    // Closing an overlay or returning to the window is never a release.
    auto& Hero=G.Fighters[0];
    if(Drawing&&Hero.Action.Kind=="heavy"&&!Hero.Action.Fired)
    {
        Hero.Action=FYardAction{};
        Hero.Draw=0;
    }
    Drawing=ReleaseDraw=false;V.Sights.Reset();
    if(!KeepLanding)SightAge=FlightTime=0;
    else FlightTime=FMath::Max(FlightTime,.28f);
    Keys=FDelveInput{};
    DodgeDirection=FVector::ZeroVector;
    Ground=Repeat=Follow=false;
    V.Moving=V.Pointer=false;V.Focus=Chase=INDEX_NONE;
    Queue=NAME_None;Buffer=0;
    G.Fighters[0].Guarding=false;G.Fighters[0].GuardTime=0;
}

void FDelve::Suspend()
{
    if(Withdraw>0){Withdraw=Message=0;V.Notice.Reset();}
    WaitLight|=Keys.Hold;WaitHeavy|=Keys.HeavyHeld;WaitGuard|=Keys.Block;
    Cancel();G.Fraction=VisualStep=0;
}

void FDelve::Listen(FDelveInput Frame)
{
    if(V.Phase!=EDelvePhase::Fight&&V.Phase!=EDelvePhase::Offer)return;
    // Suppress only stale holds. New controls, including a fresh press
    // of the same button after a release in the menu, work straight away.
    if(!Frame.Hold||Frame.Press=="light")WaitLight=false;
    if(!Frame.HeavyHeld||Frame.Press=="heavy")WaitHeavy=false;
    if(!Frame.Block||Frame.GuardPressed)WaitGuard=false;
    if(WaitLight)Frame.Hold=false;
    if(WaitHeavy)Frame.HeavyHeld=false;
    if(WaitGuard)Frame.Block=false;
    // A release can fall between two simulation steps or in hit stop.
    if(Drawing&&!Frame.HeavyHeld)ReleaseDraw=true;
    Keys=Frame;
    Keys.Move.Z=Keys.Stick.Z=0;
    Keys.Move=Keys.Move.GetClampedToMaxSize(1.);
    V.Pointer=Frame.Pointer&&!Frame.Pad;
    V.Cursor=Frame.Cursor;
    const auto& H=G.Fighters[0];
    const bool Manual=!Keys.Move.IsNearlyZero();
    const bool Free=Keys.Plant||Manual||Frame.Pad;
    const bool Tap=Frame.Press=="light";
    const int32 Hover=Pick();
    if(Free)
    {
        if(Manual&&Follow&&!Frame.Hold&&(Queue=="light"||Queue=="heavy"))Queue=NAME_None;
        Ground=Follow=false;
        Chase=INDEX_NONE;
    }
    if(!Frame.Hold)
    {
        Repeat=false;
        // A single tap may still need to close the distance. Releasing
        // after contact must not pursue a retreating target indefinitely.
        if(Queue!="light"&&Queue!="heavy"){Follow=false;Chase=INDEX_NONE;}
    }
    if(Tap)
    {
        Ground=Follow=Repeat=false;Chase=INDEX_NONE;
        if(!Free&&V.Pointer&&(Hover==INDEX_NONE||V.Phase==EDelvePhase::Offer))
        {
            Ground=true;
            Queue=NAME_None;Buffer=0;
        }
        else if(V.Phase==EDelvePhase::Fight)
        {
            // Pick can still supply a fallback heading when the mouse ray
            // misses the floor. Only a real click on a body starts pursuit.
            Chase=Free||!V.Pointer?INDEX_NONE:Hover;
            Repeat=true;Follow=Chase!=INDEX_NONE;
        }
    }
    if(Ground&&(Frame.Hold||Tap)&&V.Pointer)
        V.Destination=DelveGround::Constrain(V.Centre,V.Cursor,HeroSize,V.Room.Layout);
    if(V.Phase!=EDelvePhase::Fight)return;
    if(Repeat&&Frame.Hold&&V.Pointer&&Hover!=INDEX_NONE&&!Free&&!Frame.Block&&
        (Queue.IsNone()||Queue=="light"))
    {
        Chase=Hover;Follow=true;
    }
    if(!Frame.Press.IsNone()&&!(Tap&&Ground))
    {
        Queue=Frame.Press;
        DodgeDirection=Queue=="dodge"?Keys.Move.GetSafeNormal2D():FVector::ZeroVector;
        Buffer=.21f;
        // One deliberate beat after a landed melee strike. A slow weapon
        // can have more than 210 ms of recovery left. Keep the latest tap
        // until the first free step without advancing the attack clock.
        const auto& A=H.Action;
        // Catch one attack request as the shoulder leaves the ground.
        // Spend it at the end of the roll. Do not cancel the landing.
        if((Tap||Queue=="heavy")&&A.Kind=="dodge"&&A.Progress>=.55f)
            Buffer=FMath::Max(Buffer,A.Duration-A.Elapsed+2*FixedStep);
        if((Tap||Queue=="heavy")&&!Ranged(H.Weapon())&&A.Fired&&
            (A.Kind=="light"||A.Kind=="heavy")&&PoseTarget!=INDEX_NONE)
            Buffer=FMath::Max(Buffer,A.Duration-A.Elapsed+2*FixedStep);
        if(!Tap)
        {
            Follow=Ground=false;Chase=INDEX_NONE;
            if(Frame.Press=="heavy"&&!Free&&V.Pointer&&!Ranged(H.Weapon())&&Hover!=INDEX_NONE)
            {
                Chase=Hover;Follow=true;
            }
        }
    }
    if(Frame.Block)
    {
        Follow=Ground=false;Chase=INDEX_NONE;
        // A parry opens a brief overlap between the counter and guard buttons.
        if(H.CounterTime<=0&&(Queue=="light"||Queue=="heavy"))Queue=NAME_None;
    }
}

int32 FDelve::Pick(bool* DirectShot) const
{
    if(DirectShot)*DirectShot=false;
    // A click can land anywhere from a creature's feet to its head.
    // Intersect the vertical silhouette, then favour the closest projected
    // centre. The camera ray works unchanged at all three inclinations.
    const auto& H=G.Fighters[0];
    const bool Mouse=V.Pointer&&Keys.Ray.Z<-.01;
    const bool Directed=!Keys.Stick.IsNearlyZero();
    const FVector Stick=(Directed?Keys.Stick:Keys.Move).GetSafeNormal2D();
    const bool Shaft=!Mouse&&Directed&&Ranged(H.Weapon())&&!Keys.Block&&
        !G.Spells.Contains(Keys.Press)&&!G.Spells.Contains(Queue);
    if(Shaft)
    {
        // A precise stick line takes precedence over proximity. Use the
        // actual missile width, range and ordering against stone and bodies.
        FYardShot Shot;
        Shot.Owner=0;Shot.Position=H.Feet;Shot.Radius=HeroArrowSize;
        int32 First;
        FirstImpact(Shot,H.Feet+Stick*H.Stats.Reach,First);
        if(First>0)
        {
            if(DirectShot)*DirectShot=true;
            return First;
        }
        if(Tune.Aim<=0)return INDEX_NONE;
    }
    float Best=MAX_flt;
    int32 Id=INDEX_NONE;
    for(const auto& E:Foes)
    {
        const auto& F=E.Body;
        if(F.HP<=0)continue;
        const FVector Delta=F.Feet-H.Feet;
        const float Range=Delta.Size2D();
        float Score;
        if(Mouse)
        {
            const FVector Offset=Keys.Cursor-F.Feet;
            const FVector Slope=Keys.Ray/Keys.Ray.Z;
            const double Height=FMath::Clamp(-FVector::DotProduct(Offset,Slope.GetSafeNormal2D())/
                FMath::Max(.001,Slope.Size2D()),0.,double(E.Info.Height));
            const float Miss=(Offset+Slope*Height).Size2D();
            if(Miss>E.Info.Radius+.17f*Tune.Aim)continue;
            Score=Miss+.053f*FMath::Abs(float(Height)-E.Info.Height*.48f)+Range*.009f;
        }
        else
        {
            const float Alignment=FVector::DotProduct(Delta.GetSafeNormal2D(),Stick);
            if(Shaft&&Range>H.Stats.Reach+E.Info.Radius+HeroArrowSize)continue;
            if(Directed&&Alignment<1.f-(Shaft?.00025f:.0029f)*Tune.Aim)continue;
            if(!DelveGround::Clear(V.Centre,H.Feet,F.Feet,Shaft?HeroArrowSize:3.f,V.Room.Layout))continue;
            Score=Range-(Directed?775.f:110.f)*Alignment;
        }
        if(Score<Best){Best=Score;Id=E.Info.Id;}
    }
    return Id;
}

FVector FDelve::GuardHeading() const
{
    // Raising the shield must not widen the target cone and turn
    // a deliberately placed guard towards another creature.
    return !V.Pointer&&!Keys.Stick.IsNearlyZero()?Keys.Stick.GetSafeNormal2D():V.Aim;
}

void FDelve::Aim()
{
    auto& H=G.Fighters[0];
    if(Follow&&!Find(Chase))
    {
        Chase=INDEX_NONE;Follow=false;
        if(Repeat&&Keys.Hold)
        {
            // Continue against a nearby neighbour after a kill, without
            // charging across the room towards something off screen.
            float Best=Ranged(H.Weapon())?820.f:335.f;
            for(const auto& E:Foes)if(E.Body.HP>0)
            {
                const float Gap=FVector::Dist2D(H.Feet,E.Body.Feet);
                if(Gap<Best&&DelveGround::Clear(V.Centre,H.Feet,E.Body.Feet,5,V.Room.Layout))
                {Best=Gap;Chase=E.Info.Id;Follow=true;}
            }
            Repeat=Follow;
        }
        else if(Queue=="light"||Queue=="heavy")Queue=NAME_None;
    }
    const auto* Prior=Keys.KeepAim?Find(V.Focus):nullptr;
    const bool Visible=Prior&&DelveGround::Clear(V.Centre,H.Feet,Prior->Body.Feet,3,V.Room.Layout);
    bool DirectShot=false;
    V.Focus=Follow?Chase:Visible?V.Focus:Pick(&DirectShot);
    auto* Target=Find(V.Focus);
    if(DirectShot)FocusPoint=H.Feet+Keys.Stick.GetSafeNormal2D()*H.Stats.Reach;
    else if(Target)FocusPoint=Target->Body.Feet;
    else if(V.Pointer)FocusPoint=V.Cursor;
    else
    {
        const FVector Heading=Keys.Stick.IsNearlyZero()?Keys.Move:Keys.Stick;
        FocusPoint=H.Feet+(Heading.IsNearlyZero()?H.Facing():Heading.GetSafeNormal2D())*455;
    }
    // Bias a near miss in the direction of the player's attack. Keep
    // movement clicks literal, including clicks beyond an enemy.
    if(Tune.Aim>0&&!Target&&V.Pointer&&!Ground&&(!Queue.IsNone()||Repeat||Keys.Block))
    {
        const FVector Direction=(FocusPoint-H.Feet).GetSafeNormal2D();
        const bool Shot=Ranged(H.Weapon())||G.Spells.Contains(Queue);
        float Best=1.f-(Shot?.0003f:.0014f)*Tune.Aim;
        for(auto& E:Foes)if(E.Body.HP>0)
        {
            const auto Relative=E.Body.Feet-H.Feet;
            if(Relative.Size2D()>(Shot?1050:H.Stats.Reach+110))continue;
            const float Dot=FVector::DotProduct(Direction,Relative.GetSafeNormal2D());
            if(Dot>Best&&DelveGround::Clear(V.Centre,H.Feet,E.Body.Feet,4,V.Room.Layout))
            {
                Best=Dot;V.Focus=E.Info.Id;FocusPoint=E.Body.Feet;
            }
        }
    }
    V.Aim=(FocusPoint-H.Feet).GetSafeNormal2D();
    if(V.Aim.IsNearlyZero())V.Aim=H.Facing();
    if(Keys.Block)V.Aim=GuardHeading();
}

void FDelve::Move(FYardFighter& F,const FVector& Velocity,float Radius,float Dt)
{
    const FVector Last=F.Feet;
    F.Feet=DelveGround::Move(V.Centre,Last,(Velocity+F.Impulse)*Dt,Radius,V.Room.Layout);
    F.Impulse*=FMath::Exp(-14.f*Dt);
    F.Velocity=(F.Feet-Last)/Dt;
    F.Speed=F.Velocity.Size2D();
    const FVector Facing=F.Facing();
    F.Forward=FVector::DotProduct(F.Velocity,Facing);
    F.Strafe=FVector::DotProduct(F.Velocity,FVector(-Facing.Y,Facing.X,0));
}

void FDelve::Space()
{
    auto& H=G.Fighters[0];
    // Keep commitment to a dodge. The roll can pass a body, never a pier.
    for(int32 Pass=0;Pass<2;++Pass)
    {
        for(int32 I=0;I<Foes.Num();++I)
        {
            auto& A=Foes[I];
            if(A.Body.HP<=0)continue;
            auto Separate=[&](FYardFighter& Body,float Radius,float Ratio,bool Locked)
            {
                // Keep the held pose rooted where it was hit. Other bodies
                // continue to slide around it until the ice breaks.
                if(A.Info.Frozen>0&&Locked)return;
                if(A.Info.Frozen>0)Ratio=0.f;
                if(Locked)Ratio=1.f;
                const auto Between=A.Body.Feet-Body.Feet;
                const double Distance=Between.Size2D();
                const double Overlap=A.Info.Radius+Radius+6.-Distance;
                if(Overlap<=0)return;
                const FVector Axis=Distance>.01?Between/Distance:FVector(0.,I%2?1.:-1.,0.);
                if(Ratio>0)A.Body.Feet=DelveGround::Move(V.Centre,A.Body.Feet,Axis*(Ratio*Overlap),A.Info.Radius,V.Room.Layout);
                if(Ratio<1)Body.Feet=DelveGround::Move(V.Centre,Body.Feet,-Axis*((1.f-Ratio)*Overlap),Radius,V.Room.Layout);
            };
            if(H.HP>0&&H.Action.Kind!="dodge")Separate(H,HeroSize,A.Info.Boss?.43f:.77f,false);
            for(int32 J=0;J<I;++J)if(Foes[J].Body.HP>0)
                Separate(Foes[J].Body,Foes[J].Info.Radius,.5f,Foes[J].Info.Frozen>0);
        }
    }
}

bool FDelve::InArc(const FVector& From,const FVector& Direction,const FVector& At,
    float Radius,float Reach,float HalfAngle)
{
    const FVector Delta=At-From;
    const double Distance=Delta.Size2D();
    if(Distance>Reach+Radius)return false;
    if(HalfAngle>=180||Distance<.01)return true;
    const double Along=FVector::DotProduct(Direction,Delta);
    const double Radians=FMath::DegreesToRadians(double(HalfAngle));
    if(Along>=Distance*FMath::Cos(Radians))return true;
    const double Across=FMath::Abs(Delta.X*Direction.Y-Delta.Y*Direction.X);
    // Check the rounded corners, not an unbounded angle enlarged by radius.
    const double T=FMath::Clamp(Along*FMath::Cos(Radians)+Across*FMath::Sin(Radians),0.,double(Reach));
    return FMath::Square(Along-FMath::Cos(Radians)*T)+FMath::Square(Across-FMath::Sin(Radians)*T)
        <=double(Radius)*Radius;
}

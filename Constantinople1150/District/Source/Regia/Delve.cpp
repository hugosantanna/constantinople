#include "Delve.h"
#include "DelveGround.h"
#include "YardHunt.h"

namespace DelveKits
{
    struct FKit {FName Weapon,Build;};
    static const FKit Rack[]={
        {"sword","warden"},{"axe","warden"},{"longsword","breaker"},{"mace","warden"},
        {"staff","lancer"},{"spear","lancer"},{"bow","scout"},{"longbow","scout"},
        {"crossbow","scout"},{"emberblade","duelist"},{"froststaff","sage"}
    };
    static int32 Index(FName Id)
    {
        for(int32 I=0;I<UE_ARRAY_COUNT(Rack);++I)if(Rack[I].Weapon==Id)return I;
        return 0;
    }
}

FDelve::FDelve(FYard& Yard) : G(Yard) {}

EDelveMode FDelve::Option(const FString& Text)
{
    if(Text.Equals(TEXT("Pack"),ESearchCase::IgnoreCase))return EDelveMode::Pack;
    if(Text.Equals(TEXT("Solo"),ESearchCase::IgnoreCase))return EDelveMode::Solo;
    return EDelveMode::Passage;
}

void FDelve::Begin(EDelveMode Mode,FName Weapon,bool CloseView,TSharedPtr<FCryptRun> Expedition)
{
    Run=MoveTemp(Expedition);
    Tune.Expedition=Run.IsValid();
    if(Run)Tune.Focus=FDelveTuning::FirstDisplay;
    RankPower=RankGuard=RankRecovery=1.f;
    if(Run)
    {
        check(Run->Away()&&!Run->Secured());
        Mode=EDelveMode::Passage;
        const auto& Home=Run->Read();
        Weapon=CryptLoot::Weapon(Home.Equipped);
        RankPower=CryptLoot::Power(Home);
        RankGuard=CryptLoot::GuardCost(Home);
        RankRecovery=CryptLoot::Recovery(Home);
    }
    G.Init();
    G.SaveEnabled=false;G.ProfileFile.Reset();
    G.Centre=FVector(0,0,-27600);
    G.Menu.Reset();G.Page="arena";G.Phase="fight";
    G.GalleryRequest=NAME_None;
    G.Eye=FVector::ZeroVector;
    // Match the five wheel ticks and left diagonal of the roll and cleave
    // recording. The player keeps control, including the normal F2 and zoom.
    if(CloseView)
    {
        Tune.TrackAction=2;
        Zoom=FMath::Min(1.f,StandardZoom+5.f*ZoomStep);
    }
    Reset(Mode,Weapon);
    Present();
    Viewpoint(0,16.f/9.f);
}

void FDelve::Reset(EDelveMode Mode,FName Weapon,const FCryptRoom* Next)
{
    using namespace DelveKits;
    const FKit& Kit=Rack[Index(Weapon)];
    G.Profile.Locked=false;G.Profile.Mode="duel";
    G.Profile.Owned.AddUnique(Kit.Weapon);
    const bool Built=G.Trial(G.Profile,"build",Kit.Build)&&G.Trial(G.Profile,"equip",Kit.Weapon);
    if(!Built)G.Trial(G.Profile,"build","warden");
    G.Clock=G.Fraction=G.Range=G.FightSeconds=0;
    G.Events.Reset();G.Shots.Reset();
    V=FDelveView{};
    RouteOpen=false;
    Withdraw=0;
    if(Run)
    {
        V.Expedition=true;
        V.Pack=Run->Start();
        V.Room=Next?*Next:CryptLayout::Make(Run->Seed(),1,0,int32(V.Pack.TreasureEntry));
    }
    V.Game=&G;V.Centre=G.Centre;V.Mode=Mode;V.Zoom=Zoom;
    V.Numbers=Tune.Digits;
    V.Trails=Tune.Trails;
    V.Compact=Tune.Compact!=0;FrameLift=0;
    V.PT=G.Portuguese;V.Pad=G.UsingPad;
    V.Pulses.Reserve(80);
    Foes.Reset(8);
    PoseTarget=INDEX_NONE;
    G.Fighters[0]=FYardFighter{};
    G.Fighters[1]=FYardFighter{};
    auto& H=G.Fighters[0];
    static_cast<FYardProfile&>(H)=G.Profile;
    H.Stats=G.Attributes(H);
    H.Feet=V.Centre+CryptLayout::Arrival();
    V.Footwork.Turn.Facing=H.Yaw;
    H.HP=H.Stats.HP;H.Mana=H.Stats.Mana;H.Stamina=H.Stats.Stamina;
    H.LastHurt=H.LastEffort=H.LastSpell=-10.f;
    if(V.Expedition)PopulateCrypt(V.Room);
    else if(Mode==EDelveMode::Solo)Spawn("keeper",335,0,.72f,true);
    else
    {
        // Pair a low, fast body with taller slow targets. The first two
        // converge in time for a cleave. The archer can be flanked on either side.
        Spawn("hound",87,-88,.55f);
        Spawn("hound",135,95,.83f);
        Spawn("sentinel",256,-135,1.22f);
        Spawn("ferryman",395,160,1.72f);
        Spawn("archer",635,-225,1.43f);
        if(Mode==EDelveMode::Pack)
        {
            Spawn("sentinel",-220,-710,2.28f);
            Spawn("hound",-94,720,1.8f);
            Spawn("archer",690,332,3.4f);
        }
    }
    Cancel();
    Counter=Finisher=Stalled=WaitLight=WaitHeavy=WaitGuard=false;
    Slow=Shake=Message=StunGate=VisualStep=0;
    Pivot=H.Feet+FVector(130,0,70);
    LookAhead=FVector::ZeroVector;
}

void FDelve::Spawn(FName Kind,double X,double Y,float Grace,bool Boss)
{
    const auto* Q=YardHunt::Find(Kind);
    check(Q);
    auto& E=Foes.AddDefaulted_GetRef();
    auto& F=E.Body;
    YardHunt::Prepare(F,*Q,"regular");
    F.Side=1;
    F.Feet=V.Centre+FVector(X,Y,0);
    F.Yaw=(G.Fighters[0].Feet-F.Feet).Rotation().Yaw;
    F.LastHurt=-5;
    auto& S=F.Stats;
    const bool Dog=Kind=="hound",Bow=Kind=="archer",Iron=Kind=="sentinel";
    S.HP=Boss?(V.Mode==EDelveMode::Solo?638.f:522.f):Dog?56.f:Bow?69.f:Iron?115.f:94.f;
    S.Damage*=Boss?1.24f:Dog?.46f:Bow?.52f:.72f;
    S.Poise=Boss?178.f:Iron?85.f:Dog?32.f:52.f;
    S.Move*=Boss?1.14f:Dog?1.08f:1.05f;
    F.HP=S.HP;F.Mana=S.Mana;F.Stamina=S.Stamina;
    E.Info.Id=Foes.Num();E.Info.Boss=Boss;
    E.Info.Height=Boss?234:Dog?109:Iron?205:190;
    E.Info.Radius=Boss?54:Dog?39:Iron?45:37;
    E.Recovery=Grace;
    ++V.Alive;V.Boss|=Boss;
}

void FDelve::Start()
{
    if(V.Expedition&&V.Phase!=EDelvePhase::Ready)
    {
        if(V.Phase==EDelvePhase::Offer)ChooseDoor();
        else if(V.Phase==EDelvePhase::Won||V.Phase==EDelvePhase::Fallen)G.Leave();
        return;
    }
    if(V.Phase==EDelvePhase::Offer)
    {
        if(V.Near==1)
        {
            Pulse("escape",NAME_None,0,0,G.Fighters[0].Feet);
            End(EDelvePhase::Won);
        }
        else if(V.Near==2)
        {
            V.Phase=EDelvePhase::Fight;V.Near=0;
            Cancel();
            // Ring from within arm's reach of the bell. A fresh adversary
            // enters from across the room. Every cost of the first fight stands.
            Spawn("keeper",285,120,1.22f,true);
            Pulse("ring",NAME_None,0,0,V.Centre+FVector(945,320,0),0,FVector::ForwardVector,455);
            Hint(TEXT("The Keeper wakes"),TEXT("A Guardiã desperta"),1.6f);
        }
        else Hint(TEXT("Walk to the stairs or the bell"),TEXT("Vá até a escada ou o sino"));
        return;
    }
    if(V.Phase==EDelvePhase::Fight)return;
    if(V.Phase!=EDelvePhase::Ready)Reset(V.Mode,G.Fighters[0].Weapon());
    Cancel();V.Phase=EDelvePhase::Fight;
}

void FDelve::End(EDelvePhase Result)
{
    // The last hit may also end the fight. Give it the same time in
    // frame as a hit on the first target.
    Cancel(Result!=EDelvePhase::Fallen&&FlightTime>0);V.Phase=Result;V.Focus=INDEX_NONE;
    V.Currents.Reset();
    V.Notice.Reset();Withdraw=Message=0;
    G.Shots.Reset();
    auto& H=G.Fighters[0];
    H.Guarding=false;
    if(V.Expedition)
    {
        if(Result==EDelvePhase::Offer)
        {
            if(CryptLoot::Collect(V.Pack,V.Room.Seed,V.Room.Depth,V.Room.Index,V.Room.Boss,V.Room.Treasure,&V.Found))
            {
                Pulse("iron",NAME_None,0,0,H.Feet,V.Found.Iron);
            }
            else
            {
                UE_LOG(LogTemp,Error,TEXT("REGIA crypt refused out-of-order claim at %d/%d"),V.Room.Depth,V.Room.Index);
                V.SaveFailed=true;
            }
        }
    }
    else if(Result==EDelvePhase::Fallen)V.Iron=0;
    else if(Result==EDelvePhase::Offer)
    {
        V.Iron=1;
        Pulse("iron",NAME_None,0,0,H.Feet,1);
    }
    else if(V.Mode==EDelveMode::Passage&&V.Boss)
    {
        V.Iron=2;
        Pulse("iron",NAME_None,0,0,H.Feet,2);
    }
    for(auto& E:Foes)
    {
        E.Info.Threat=NAME_None;
        if(E.Info.Frozen>0)E.Body.Action=FYardAction{};
        E.Info.Frozen=0;
    }
}

void FDelve::Hint(const TCHAR* EN,const TCHAR* PT,float For)
{
    Withdraw=0;
    V.Notice=G.Portuguese?PT:EN;Message=For;
}

void FDelve::Pulse(FName Kind,FName Type,int32 Actor,int32 Target,const FVector& At,
    float Amount,FVector Direction,float Reach,float HalfAngle,float Inner)
{
    auto& P=V.Pulses.AddDefaulted_GetRef();
    P.Serial=++Serial;P.Time=G.Clock;P.Kind=Kind;P.Type=Type;P.Actor=Actor;P.Target=Target;
    P.At=At;P.Amount=Amount;P.Direction=Direction;P.Reach=Reach;P.HalfAngle=HalfAngle;P.Inner=Inner;
}

void FDelve::Impact(float Seconds,float Kick)
{
    // Simultaneous victims of a sweep share a single brief pause.
    Slow=FMath::Max(Slow,Seconds*Tune.Stop*.01f);
    Shake=FMath::Max(Shake,Kick*Tune.Shake*.01f);
}

FDelveFoe* FDelve::Find(int32 Id)
{
    return Foes.IsValidIndex(Id-1)&&Foes[Id-1].Body.HP>0?&Foes[Id-1]:nullptr;
}

void FDelve::Play(const FDelveInput& Frame,float Dt,float Aspect)
{
    using namespace DelveKits;
    V.Pad=G.UsingPad=Frame.Pad;V.PT=G.Portuguese;
    if(V.Expedition&&!Tune.Open&&V.Phase!=EDelvePhase::Won&&V.Phase!=EDelvePhase::Fallen)
    {
        if(Frame.Mode)
        {
            WaitLight|=Frame.Hold;WaitHeavy|=Frame.HeavyHeld;WaitGuard|=Frame.Block;
            Suspend();RouteOpen=!RouteOpen;V.Help=false;V.Hover=NAME_None;
            return;
        }
        if(RouteOpen)
        {
            // Keep the fixed clock, threats, projectiles and satchel frozen.
            // Holding a button over the map must not queue a strike on close.
            WaitLight|=Frame.Hold;WaitHeavy|=Frame.HeavyHeld;WaitGuard|=Frame.Block;
            if(!Frame.Adjust&&!Frame.Help)return;
            CloseOverlay();
        }
    }
    if((Frame.Adjust||Frame.Help)&&Withdraw>0){Withdraw=Message=0;V.Notice.Reset();}
    if(Frame.Adjust)
    {
        Cancel();VisualStep=0;Tune.Open=!Tune.Open;V.Help=false;
        return;
    }
    if(Tune.Open)
    {
        VisualStep=0;
        const float Before=Tune.Bearing();
        Tune.Change(Frame.Row,Frame.Nudge,Frame.PickRow,Frame.Default);
        V.Numbers=Tune.Digits;
        V.Trails=Tune.Trails;
        V.Compact=Tune.Compact!=0;
        // Show the chosen side while paused. The next input already
        // has the right axes and the mouse ray starts in this view.
        if(Before!=Tune.Bearing())Viewpoint(0.f,Aspect);
        return;
    }
    if(Frame.Help){V.Help=!V.Help;Cancel();}
    VisualStep=0;
    if(!V.Help)
    {
        if(Frame.Camera)Camera=(Camera+1)%3;
        Zoom=FMath::Clamp(Zoom+ZoomStep*Frame.Wheel,0.f,1.f);
        if(!V.Expedition&&V.Phase!=EDelvePhase::Fight&&V.Phase!=EDelvePhase::Offer&&(Frame.Weapon||Frame.Mode))
        {
            const int32 Count=UE_ARRAY_COUNT(Rack);
            const int32 IndexNext=(Index(G.Fighters[0].Weapon())+Frame.Weapon+Count)%Count;
            Reset(EDelveMode((int32(V.Mode)+Frame.Mode+3)%3),Rack[IndexNext].Weapon);
            V.Phase=EDelvePhase::Ready;
        }
        if(Frame.Go)Start();
        if(!Frame.Help)Listen(Frame);
        // Discard long window stalls. Input is sampled even during hit stop
        // and retained until the simulation can service it.
        G.Fraction+=FMath::Clamp(Dt,0.f,.125f);
        while(G.Fraction+1.e-7f>=FixedStep)
        {
            G.Fraction-=FixedStep;
            if(Slow>0){Slow-=FixedStep;continue;}
            Step(FixedStep);VisualStep+=FixedStep;
        }
        Viewpoint(VisualStep,Aspect);
    }
    Present();
    Audio(Dt);
}

bool FDelve::CloseOverlay()
{
    if(!V.Help&&!Tune.Open&&!RouteOpen)return false;
    RouteOpen=V.Help=Tune.Open=false;
    Suspend();
    return true;
}

void FDelve::Step(float Dt)
{
    G.Clock+=Dt;
    V.Clock=G.Clock;
    if(Message>0&&(Message-=Dt)<=0)V.Notice.Reset();
    if(V.ComboTime>0&&(V.ComboTime=FMath::Max(0.f,V.ComboTime-Dt))==0)V.Combo=0;
    V.Pulses.RemoveAll([&](const FDelvePulse& P){return P.Time<V.Clock-1.25f;});
    auto& H=G.Fighters[0];
    H.Clock=G.Clock;
    for(auto& E:Foes)E.Body.Clock=G.Clock;
    if(V.Phase==EDelvePhase::Ready)return;
    if(V.Phase==EDelvePhase::Fight||V.Phase==EDelvePhase::Offer)
    {
        Aim();
        const auto Before=H.Feet;
        Player(Dt);
        if(V.Phase==EDelvePhase::Fight)
        {
            V.Elapsed+=Dt;
            G.FightSeconds=V.Elapsed;
            Arrows(Dt);
            if(H.HP>0&&!V.Currents.IsEmpty())Water();
            for(auto& E:Foes)if(E.Body.HP>0&&H.HP>0)Brain(E,Dt);
            Space();
            if(H.HP<=0)End(EDelvePhase::Fallen);
            else if(V.Alive<=0)End(V.Expedition||(V.Mode==EDelveMode::Passage&&!V.Boss)?EDelvePhase::Offer:EDelvePhase::Won);
        }
        if(V.Footwork.Beat!=INDEX_NONE)
        {
            const auto& A=H.Action;
            if(A.Kind=="light"||A.Kind=="heavy"||A.Kind=="dodge")
                V.Footwork.Land(FVector::DotProduct(A.Heading,H.Feet-Before)-WalkAdvance,StepAdvance,StepLeft);
            else V.Footwork.Begin(INDEX_NONE);
        }
        {
            const auto& A=H.Action;
            auto& Stepper=V.Footwork;
            const bool Strike=A.Kind=="light"||A.Kind=="heavy";
            const bool Melee=Strike&&!Ranged(H.Weapon());
            const bool Chain=Melee&&A.Fired&&A.Kind=="light"&&
                (Queue=="light"||(Repeat&&Keys.Hold&&Queue.IsNone()))&&!Keys.Block;
            const float Return=A.Elapsed-A.Contact;
            float Goal=H.Yaw;
            if(Melee&&A.Fired&&Return>.048f&&V.Focus!=INDEX_NONE&&V.Focus!=PoseTarget&&
                (Chain||Queue=="heavy"||Keys.Hold))
            {
                // Only turn after the edge has left the victim. Keep the
                // last part for the next step in case the order changes.
                const float Next=float(V.Aim.Rotation().Yaw);
                const float Lead=FMath::SmoothStep(.048f,.194f,Return);
                Goal+=FMath::Clamp(FMath::FindDeltaAngleDegrees(Goal,Next),-104.f,104.f)*Lead;
            }
            if(Melee&&A.Fired)
            {
                if(Chain)Stepper.Prepare=FDelveSequence::Steps(H);
                Stepper.Blend=FMath::FInterpConstantTo(Stepper.Blend,Chain?1.f:0.f,Dt,13.f);
                if(Stepper.Blend<=0.f)Stepper.Prepare=INDEX_NONE;
            }
            const bool Plant=A.Kind!="dodge"&&H.HP>0;
            const float Deadline=(Strike||A.Kind=="cast")&&!A.Fired?A.Contact-A.Elapsed:0.f;
            Stepper.Turn.Track(Goal,Deadline,Dt,Plant);
        }
        if(V.Phase==EDelvePhase::Offer)
        {
            const FVector Local=H.Feet-V.Centre;
            V.Near=0;
            const double Radius=V.Expedition?153.:180.;
            for(int32 I=1;I<=(V.Expedition?3:2);++I)
            {
                // The lit floor emblem and the arch behind it are one door.
                auto Mark=CryptLayout::Station(I);
                if(V.Expedition)Mark.X=FMath::Max(Mark.X,Local.X);
                if(FVector::Dist2D(Local,Mark)<Radius){V.Near=I;break;}
            }
        }
    }
    else
    {
        H.Velocity=FVector::ZeroVector;H.Speed=0;
        Advance(H,Dt);
        for(auto& E:Foes)if(E.Body.HP>0)
        {
            E.Body.Speed=0;E.Body.Velocity=FVector::ZeroVector;Advance(E.Body,Dt);
        }
    }
    for(auto& E:Foes)if(E.Body.HP<=0)Advance(E.Body,Dt);
}

void FDelve::Present()
{
    Sight();
    ReadParry();
    const auto& PlayerBody=G.Fighters[0];
    V.CanRecover=V.Phase==EDelvePhase::Fight&&PlayerBody.HP>0&&PlayerBody.Action.Kind=="stagger"&&
        V.Evade<=0&&PlayerBody.Stamina>=EvadeCost();
    V.RollQueued=V.CanRecover&&Queue=="dodge"&&Buffer>0;
    V.Enemies.Reset(Foes.Num());
    auto& Other=G.Fighters[1];
    const FYardFighter* Nearest=nullptr;
    G.Range=MAX_flt;
    for(auto& E:Foes)
    {
        const auto& B=E.Body;
        E.Info.Body=&B;
        E.Info.Primed=CanShatter(E);
        E.Info.Lit=CanFlare(E);
        V.Enemies.Add(E.Info);
        if(B.HP<=0)continue;
        const float Gap=FVector::Dist2D(B.Feet,G.Fighters[0].Feet);
        if(Gap<G.Range){Nearest=&B;G.Range=Gap;}
    }
    // A close hound behind the player must not bend a cut aimed at a tall
    // creature in front. Keep the struck body for the follow-through even
    // when it dies on contact and aim assist immediately acquires a new foe.
    const auto& Hero=G.Fighters[0];
    const auto& A=Hero.Action;
    if((A.Kind=="light"||A.Kind=="heavy")&&!Ranged(Hero.Weapon()))
    {
        Nearest=nullptr;
        if(Foes.IsValidIndex(PoseTarget-1))
        {
            const auto& Intended=Foes[PoseTarget-1].Body;
            const auto Delta=Intended.Feet-Hero.Feet;
            if(A.Fired||((Intended.HP>0)&&FVector::DotProduct(A.Heading,Delta)>0&&
                DelveGround::Clear(V.Centre,Hero.Feet,Intended.Feet,3,V.Room.Layout)))
                Nearest=&Intended;
        }
    }
    else if(const auto* Stop=V.LastCatch())
    {
        // Give the arm solver the attacker who actually met the guard.
        // An arrow may have travelled from the far end of the chamber.
        if(auto* Enemy=Find(Stop->Actor);Enemy&&Enemy->Body.Creature!="archer")Nearest=&Enemy->Body;
    }
    // This root belongs to the arm solver only. It has no second model.
    if(Nearest)
    {
        Other.Creature=Nearest->Creature;Other.Feet=Nearest->Feet;
        Other.Yaw=Nearest->Yaw;Other.HP=Nearest->HP;Other.Action=Nearest->Action;
    }
    else
    {
        Other.Creature=NAME_None;Other.HP=0;Other.Feet=G.Fighters[0].Feet+V.Aim*500;
        G.Range=500;
    }
}

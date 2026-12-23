#include "Delve.h"
#include "DelveGround.h"
#include "CryptStore.h"
#include "CryptRoute.h"
#include "DelveGesture.h"
#include "DelveSound.h"
#include "DelveTrail.h"
#include "DelveSweep.h"
#include "DelveSurface.h"
#include "DelveHUD.h"
#include "InterfaceStyle.h"
#include "DelveMarks.h"
#include "YardCreature.h"

bool FDelve::Verify(FString& Report)
{
    bool Pass=DelveGround::Verify(Report);
    if(!CryptLoot::Verify(Report))Pass=false;
    if(!CryptStore::Verify(Report))Pass=false;
    if(!CryptRoute::Verify(Report))Pass=false;
    if(!FCryptRun::Verify(Report))Pass=false;
    if(!CryptThreats::Verify(Report))Pass=false;
    if(!VerifyExpedition(Report))Pass=false;
    if(!FDelveTrail::Verify(Report))Pass=false;
    if(!FDelveSweep::Verify(Report))Pass=false;
    if(!DelveMarks::Verify(Report))Pass=false;
    if(!FDelveSurface::Verify(Report))Pass=false;
    if(!FDelveSound::Verify(Report))Pass=false;
    int32 Count=0;
    auto Expect=[&](bool Good,FString What)
    {
        ++Count;
        if(!Good){Pass=false;Report+=TEXT("FAILED vault ")+What+TEXT("\n");}
    };
    Expect(YardCreatures::CheckKeeperGuard(Report),TEXT("the Keeper's bell meets and leaves a raised guard"));
    // Run through every interval, including both duplicated end tangents.
    // Use anatomical limits in resident units, independent of the trainer.
    for(int32 Shape=0;Shape<DelveGesture::Count;++Shape)
    {
        const auto Move=static_cast<DelveGesture::EMove>(Shape);
        bool Valid=true;
        auto Prior=DelveGesture::Read(Move,-1.);
        for(int32 I=0;I<=201;++I)
        {
            const auto S=DelveGesture::Read(Move,.01*I);
            Valid&=FVector::Dist(Prior.Wrist,S.Wrist)<5.&&FVector::Dist(Prior.Hips,S.Hips)<2.&&
                S.Wrist.Z>65.&&S.Wrist.Z<184.&&S.Wrist.Y>0.&&
                FMath::Abs(S.Twist)<65.&&FMath::Abs(S.Pivot)<41.&&FMath::Abs(S.Lean)<40.&&
                FMath::Abs(S.Tilt)<30.&&FMath::Abs(S.Shift)<14.&&FMath::Abs(S.Brace)<18.&&
                S.Elbow>0.&&S.Elbow<83.;
            Prior=S;
        }
        Expect(Valid,FString::Printf(TEXT("bound motion curve %d on every segment"),Shape));
    }
    for(float Heading:{-179.f,-154.f,154.f,179.f})
    for(float Deadline:{.092f,.145f,.381f})
    {
        FDelveTurn Redirect;
        bool Support=true,Up=false;
        for(float Left=Deadline;Left>0.f;Left-=FixedStep)
        {
            const auto Previous=Redirect.Facing;
            Redirect.Track(Heading,Left,FixedStep,true);
            Support&=FMath::Abs(FMath::FindDeltaAngleDegrees(Redirect.Facing,Previous))<19.f&&
                Redirect.Lift[0]*Redirect.Lift[1]==0.f;
            Up|=Redirect.Lift[0]+Redirect.Lift[1]>2.f;
        }
        Expect(Support&&Up&&FMath::Abs(FMath::FindDeltaAngleDegrees(Redirect.Facing,Heading))<.01f,
            TEXT("heel steps under the turn and the edge meets its deadline"));
        const auto Held=Redirect;
        Redirect.Track(0.f,0.f,0.f,false);
        Expect(Held.Facing==Redirect.Facing&&Held.Step==Redirect.Step&&Held.Air==Redirect.Air&&
            Held.Lift[0]==Redirect.Lift[0]&&Held.Lift[1]==Redirect.Lift[1],
            TEXT("hit pause holds the entire pivot"));
        Redirect.Track(-Heading,0.f,FixedStep,false);
        Expect(Redirect.Air==INDEX_NONE&&Redirect.Lift[0]+Redirect.Lift[1]==0.f&&
            Redirect.Waist==0.f&&FMath::Abs(FMath::FindDeltaAngleDegrees(Held.Facing,Redirect.Facing))<6.1f,
            TEXT("crossing the angle seam in a dodge releases the planted heel"));
    }
    {
        FCritterTransition Arm;
        FCritterPose Swing;
        Swing.Action="heavy";Swing.Progress=.78;Swing.Before=1.;Swing.After=.32;Swing.Time=4.;
        Arm.Step(Swing,false,true);
        FCritterPose Reel;
        Reel.Action="stagger";Reel.Time=4.+1./30.;
        Arm.Step(Reel,false,false);
        Expect(Reel.Action=="stagger"&&Reel.SwingKind()=="heavy"&&Reel.Carry>.8&&Reel.After==.32,
            TEXT("stagger still holds the departing mace"));
        const double Weight=Reel.Carry;
        Reel=FCritterPose{};Reel.Action="stagger";Reel.Time=4.+1./30.;
        Arm.Step(Reel,false,false);
        Expect(Reel.Carry==Weight,TEXT("hit pause holds the returning arm"));
        Reel=FCritterPose{};Reel.Action="stagger";Reel.Time=4.16;
        Arm.Step(Reel,false,false);
        Expect(!Arm.Active&&Reel.Carry==0&&Reel.SwingKind()=="stagger",TEXT("ordinary recovery returns to the reel"));
        Swing.Action="cast";
        Arm.Step(Swing,true,true);
        FCritterPose Again;
        Again.Action="cast";Again.Time=4.02;
        Arm.Step(Again,true,false);
        Expect(Again.Carry>.9&&Arm.From.Progress==.78&&Again.Before==0.,
            TEXT("a second toll lifts out of the first even on a recast"));
        Again=FCritterPose{};Again.Action="down";Again.Time=.02;
        Arm.Step(Again,true,true);
        Expect(!Arm.Active&&Again.Carry==0.,TEXT("a new run has no old motion"));
    }
    {
        auto Room=MakeUnique<FYard>();
        Room->TestOnly=true;
        FDelve Near(*Room);
        Near.Begin(EDelveMode::Solo,"longsword",true);
        Expect(Room->View.Yaw==22.&&FMath::IsNearlyEqual(Near.V.Zoom,.975f,1.e-6f),
            TEXT("close view opens on the left at five wheel steps"));
        Expect(Near.V.Phase==EDelvePhase::Ready&&Near.V.Alive==1&&Room->Fighters[0].Weapon()=="longsword"&&
            !Room->SaveEnabled&&Near.V.Trails==2,TEXT("close view starts with the duel waiting and full trails"));
        FDelveInput Away;Away.Wheel=-1;
        Near.Play(Away,1.f/30);
        Expect(Near.V.Zoom<.975f&&Near.V.Phase==EDelvePhase::Ready&&Near.V.Damage==0,
            TEXT("wheel still works before entry with no scripted combat"));
        FDelveInput Fight;Fight.Go=true;
        Near.Play(Fight,1.f/30);
        Expect(Near.V.Phase==EDelvePhase::Fight&&Near.V.Elapsed>0.f&&Near.Tune.TrackAction==2,
            TEXT("only start the close duel on player input"));
    }
    FYard Game;
    Game.TestOnly=true;
    FDelve D(Game);
    D.Begin(EDelveMode::Passage,"sword");
    auto& H=Game.Fighters[0];auto& V=D.V;
    Expect(Game.View.Yaw==0.&&V.Zoom==.45f&&D.Tune.TrackAction==1,TEXT("standard view stays independent"));
    Expect(!Game.SaveEnabled&&Game.ProfileFile.IsEmpty()&&H.Weapon()=="sword"&&H.Shield()=="kite"
        &&V.Alive==5&&V.Phase==EDelvePhase::Ready,TEXT("isolated starter"));
    FDelveInput Input;
    const FName Weapons[]={"sword","axe","longsword","mace","staff","spear","bow","longbow",
        "crossbow","emberblade","froststaff"};
    Input.Weapon=1;
    for(int32 I=0;I<UE_ARRAY_COUNT(Weapons);++I)
    {
        Expect(H.Weapon()==Weapons[I]&&H.HP==H.Stats.HP&&H.Spells.Num()==3&&H.Mana>0&&H.Stamina>0&&
            (Game.Items.FindChecked(H.Weapon()).Hands==1||H.Shield().IsNone()),
            FString::Printf(TEXT("loadout %s"),*Weapons[I].ToString()));
        D.Play(Input,1.f/60);
    }
    Expect(H.Weapon()=="sword",TEXT("weapon rack wraps"));
    Expect(DelveHUD::Pick(V,1160,760,244,614)=="go"&&DelveHUD::Pick(V,1160,760,414,377)=="next"
        &&DelveHUD::Pick(V,1160,760,-1,100).IsNone(),TEXT("desktop controls share the painted regions"));
    V.Help=true;
    Expect(DelveHUD::Pick(V,1160,760,244,614).IsNone(),TEXT("help consumes clicks"));
    V.Help=false;
    FDelveInput Panel;Panel.Adjust=true;D.Play(Panel,1.f/30);
    const float At=Game.Clock;
    FDelveInput Modify;Modify.Nudge=1;D.Play(Modify,1.f/30);
    Expect(D.Tune.Open&&D.Tune.Speed==105&&At==Game.Clock,TEXT("adjust while frozen"));
    Modify.PickRow=7;Modify.Nudge=-1;D.Play(Modify,1.f/30);
    Expect(V.Numbers==1&&D.Tune.Focus==7,TEXT("critical number preference"));
    const auto Less=D.Tune.Pick(810,760,401,487);
    const auto More=D.Tune.Pick(1620,1520,1462,1054);
    Expect(Less.Row==8&&Less.Side==-1&&More.Row==9&&More.Side==1&&
        D.Tune.Pick(810,760,109,673).Row==FDelveTuning::Reset&&
        D.Tune.Pick(810,760,660,673).Row==FDelveTuning::Done,TEXT("new rows and footer scale with the panel"));
    Modify.PickRow=8;D.Play(Modify,1.f/30);
    Expect(!V.Compact&&D.Tune.Focus==8&&At==Game.Clock,TEXT("detailed combat HUD without advancing time"));
    Modify.PickRow=9;D.Play(Modify,1.f/30);
    Expect(D.Tune.TrackAction==0&&D.Tune.Focus==9&&At==Game.Clock,TEXT("choose fixed player framing"));
    Modify.Nudge=1;
    for(int32 Look:{1,2,3})
    {
        D.Play(Modify,1.f/30);
        const float Bearing=Look==2?22.f:Look==3?-22.f:0.f;
        const FRotator Plane(0.,Bearing,0.);
        FDelveInput Screen;
        Screen.Move=FVector::ForwardVector;
        Screen.Stick=.67*FVector::RightVector;
        const FVector Mouse(123.,-456.,10.);
        const FVector AimRay=Mouse.GetSafeNormal();
        Screen.Cursor=Mouse;Screen.Ray=AimRay;
        Screen.FromView(D.Tune.Bearing());
        Expect(D.Tune.TrackAction==Look&&Game.View.Yaw==Bearing&&At==Game.Clock&&
            Screen.Move.Equals(Plane.Vector(),.00001)&&
            Screen.Stick.Equals(Plane.RotateVector(.67*FVector::RightVector),.00001)&&
            Screen.Cursor==Mouse&&Screen.Ray==AimRay,TEXT("only live screen axes turn with a paused diagonal"));
    }
    Modify.Nudge=-1;
    Modify.PickRow=D.Tune.Pick(810,760,401,567).Row;
    D.Play(Modify,1.f/30);
    Expect(D.Tune.Focus==10&&D.Tune.Outline==70&&At==Game.Clock,TEXT("tune the outline over a paused fight"));
    for(int32 I=0;I<9;++I)D.Play(Modify,1.f/30);
    Expect(!D.Tune.Outline,TEXT("outline can be disabled"));
    const auto TrailDown=D.Tune.Pick(810,760,401,607);
    const auto TrailUp=D.Tune.Pick(1620,1520,1462,1214);
    Expect(TrailDown.Row==11&&TrailDown.Side==-1&&TrailUp.Row==11&&TrailUp.Side==1&&
        D.Tune.Pick(810,760,401,637).Row==INDEX_NONE&&D.Tune.Trails==2,
        TEXT("weapon trails start full and stay clear of the footer"));
    FDelveInput Arcs;
    Arcs.Pad=true;Arcs.Row=1;Arcs.Nudge=-1;D.Play(Arcs,1.f/30);
    Expect(V.Pad&&D.Tune.Focus==11&&D.Tune.Trails==1&&V.Trails==1,TEXT("D-pad selects soft weapon trails"));
    Arcs.Row=0;D.Play(Arcs,1.f/30);D.Play(Arcs,1.f/30);
    Expect(D.Tune.Trails==0&&V.Trails==0,TEXT("weapon trails stop at off"));
    Arcs.Pad=false;Arcs.Row=1;Arcs.Nudge=0;D.Play(Arcs,1.f/30);
    Expect(!V.Pad&&D.Tune.Focus==0,TEXT("down wraps from trails to attack speed"));
    Arcs.Row=-1;Arcs.Nudge=1;D.Play(Arcs,1.f/30);
    Expect(D.Tune.Focus==11&&D.Tune.Trails==1&&!D.Tune.Outline&&At==Game.Clock,
        TEXT("keyboard returns to trails without changing outline or time"));
    Modify.Default=true;D.Play(Modify,1.f/30);
    Expect(D.Tune.Speed==100&&V.Numbers==2&&V.Compact&&D.Tune.TrackAction==1&&
        Game.View.Yaw==0.&&D.Tune.Outline==80&&D.Tune.Trails==2&&D.CloseOverlay(),
        TEXT("restore session defaults"));
    V.Phase=EDelvePhase::Fight;
    if(RegiaInterface::IronActive())
    {
        Expect(DelveHUD::VerifyIronRail(V,Report),TEXT("compact action strip follows actual hit regions"));
        V.Compact=false;
        Expect(DelveHUD::VerifyIronRail(V,Report),TEXT("detailed action strip follows actual hit regions"));
    }
    else
    {
        Expect(DelveHUD::Pick(V,1160,760,161,707)=="slot1"&&DelveHUD::Pick(V,1160,760,329,707)=="slot3"&&
            DelveHUD::Pick(V,1160,760,410,707)=="red"&&DelveHUD::Pick(V,1160,760,1076,721)=="help"&&
            DelveHUD::Pick(V,1160,760,246,648).IsNone(),TEXT("compact shortcuts leave the old upper strip free for aiming"));
        Expect(DelveHUD::Pick(V,756,1000,245,946)=="slot2"&&DelveHUD::Pick(V,756,1000,410,946)=="red"&&
            DelveHUD::Pick(V,756,1000,662,960)=="help",TEXT("narrow view separates combat buttons"));
        V.Compact=false;
        Expect(DelveHUD::Pick(V,1160,760,249,660)=="slot1"&&DelveHUD::Pick(V,1160,760,988,686)=="red"&&
            DelveHUD::Pick(V,1160,760,817,725)=="help",TEXT("detailed button positions are preserved"));
    }
    // Each fixture manipulates placement and timing only. Outcomes go
    // through the live resolver, including cover and stamina.
    auto Setup=[&](FName Weapon)
    {
        D.Reset(EDelveMode::Solo,Weapon);
        D.Start();D.Foes.Reset();V.Alive=0;V.Boss=false;
        H.Feet=V.Centre;V.Aim=FVector::ForwardVector;
    };
    auto StartCut=[&](bool Heavy)
    {
        const bool Started=D.Request(Heavy?"heavy":"light");
        Expect(Started,TEXT("attack admitted"));
        if(Started)D.Contact();
    };
    auto Events=[&](FName Kind)
    {
        int32 Number=0;
        for(auto& P:V.Pulses)Number+=P.Kind==Kind;
        return Number;
    };
    const auto BrokeBoard=[&]()
    {
        return V.Pulses.ContainsByPredicate([&](const FDelvePulse& P){
            return P.Serial==V.Footwork.LeadPulse&&P.BrokeGuard;});
    };
    Setup("bow");
    D.Spawn("sentinel",513,0,2);D.Spawn("hound",-211,132,1);
    V.Focus=1;D.Keys.KeepAim=true;D.Aim();
    Expect(V.Focus==1&&D.FocusPoint==D.Foes[0].Body.Feet,TEXT("hover keeps a distant spell target"));
    D.Foes[0].Body.HP=0;D.Aim();
    Expect(V.Focus==2,TEXT("hover releases a fallen target"));
    Setup("sword");
    D.Spawn("sentinel",-116,0,2);
    StartCut(false);
    Expect(!V.Footwork.Contacts&&!V.Footwork.Deflected&&Events("swing")==1,
        TEXT("a missed swing carries through"));
    for(int32 Guarded:{0,1})
    {
        Setup("sword");
        D.Spawn("sentinel",122,14,2);
        D.Spawn("sentinel",124,-14,2);
        V.Focus=1;
        D.Foes[Guarded].Body.Guarding=true;
        StartCut(false);
        Expect(V.Footwork.Contacts==2&&Events("guard")==1&&V.Footwork.Deflected==(Guarded==0),
            TEXT("only the committed target can reflect a cut"));
        Expect(!BrokeBoard(),TEXT("a standing guard does not register as a breach"));
        auto& Uncovered=D.Foes[1-Guarded];
        // Rendering can first see the contact slightly late. The blade
        // and flash have to agree through every copy of that frame.
        V.Clock=.014f;
        Expect(D.Receive(Uncovered).Shift(1.).IsNearlyZero()&&
            D.Receive(Uncovered).Shift(1.).IsNearlyZero(),TEXT("hit pause preserves the posed body"));
        V.Clock=.105f;
        const auto Reaction=D.Receive(Uncovered);
        const auto Shoulder=Reaction.Bend(FQuat::Identity,8.).RotateVector(FVector::UpVector);
        const auto Axis=FRotator(0.,Uncovered.Body.Yaw,0.).RotateVector(Shoulder);
        Expect(FVector::DotProduct(Axis,(Uncovered.Body.Feet-H.Feet).GetSafeNormal2D())>.038&&
            D.Receive(D.Foes[Guarded]).Shift(1.).IsNearlyZero(),
            TEXT("a cut loads only the exposed spine, away from the player"));
        Uncovered.Info.Frozen=.2f;
        Expect(D.Receive(Uncovered).Shift(1.).IsNearlyZero(),TEXT("a frozen rig owns its pose"));
        Uncovered.Info.Frozen=0;
        Uncovered.Body.Action.Contact=.19f;
        Expect(D.Receive(Uncovered).Shift(1.).Size()<Reaction.Shift(1.).Size(),
            TEXT("an imminent enemy contact takes priority"));
        Uncovered.Body.Action.Contact=0;V.Clock=.34f;
        Expect(D.Receive(Uncovered).Shift(1.).IsNearlyZero(),TEXT("the spine returns to the active motion"));
    }
    Setup("axe");D.Spawn("sentinel",125,0,1);
    D.Foes[0].Body.Guarding=true;
    StartCut(true);
    Expect(V.Footwork.Contacts==1&&!V.Footwork.Deflected&&Events("break")==1,
        TEXT("the axe follows the shaft through a broken guard"));
    Expect(BrokeBoard(),TEXT("a broken board is the first point of contact for the axe"));
    Setup("longsword");D.Spawn("sentinel",102,0,1);
    D.Foes[0].Body.Guarding=true;
    D.Foes[0].Body.Poise=D.Foes[0].Body.Stats.Poise-1.f;
    D.Foes[0].Body.HP=1.f;
    StartCut(false);
    Expect(BrokeBoard()&&!V.Footwork.Deflected&&Events("kill")==1&&Events("break")==0,
        TEXT("a lethal guard break keeps the board contact without a second damage pulse"));
    Setup("longsword");D.Spawn("sentinel",102,0,1);
    D.Foes[0].Body.Poise=D.Foes[0].Body.Stats.Poise-1.f;
    StartCut(false);
    Expect(!BrokeBoard()&&Events("stagger")==1,TEXT("an unguarded stagger keeps the body contact"));
    Setup("longsword");
    for(double Side:{-120.,0.,120.})D.Spawn("hound",109,Side,1);
    D.Spawn("hound",-115,0,1);D.Spawn("ferryman",317,0,1);
    StartCut(true);
    Expect(V.Combo==3&&Events("swing")==1&&D.Foes[3].Body.HP==D.Foes[3].Body.Stats.HP&&
        D.Foes[4].Body.HP==D.Foes[4].Body.Stats.HP,TEXT("cleave sector, range and one event per body"));
    Expect(FDelveSequence::Steps(H)==0,TEXT("a heavy cleave scores hits without building a light sequence"));
    int32 Others=0;
    for(const auto& P:V.Pulses)if(P.SecondaryMelee&&P.Serial!=V.Footwork.LeadPulse)++Others;
    Expect(Others==2,TEXT("three bodies get one leading cut and two smaller contacts"));
    Setup("longsword");
    for(double Side:{-67.,67.})D.Spawn("sentinel",152,Side,1);
    StartCut(false);
    Expect(FDelveSequence::Steps(H)==1&&V.Combo==2,TEXT("one light on two bodies fills one diamond"));
    StartCut(false);
    Expect(FDelveSequence::Steps(H)==2&&!D.Finisher,TEXT("two lights prepare the next swing"));
    StartCut(false);
    Expect(D.Finisher&&!FDelveSequence::Steps(H),TEXT("the third light spends both diamonds"));
    Expect(V.Pulses.ContainsByPredicate([&](const FDelvePulse& P){
        return P.Kind=="crit"&&P.Serial==V.Footwork.LeadPulse&&!P.SecondaryMelee;})&&
        V.Pulses.ContainsByPredicate([&](const FDelvePulse& P){
        return P.Kind=="crit"&&P.Serial>V.Footwork.LeadPulse&&P.SecondaryMelee;}),
        TEXT("the second critical spark leaves the leading weapon visible"));
    H.Chain=2;H.Combo=0;
    Expect(!FDelveSequence::Steps(H),TEXT("a timed out chain cannot offer a finisher"));
    for(FName Tool:{FName("sword"),FName("emberblade"),FName("froststaff")})
    {
        const float Price=FDelveSequence::EnchantCost(Game.Items.FindChecked(Tool));
        Expect(Price==(Tool=="sword"?0.f:Tool=="emberblade"?8.f:9.f),TEXT("mana shown on the weapon per connection"));
    }
    Setup("spear");
    D.Spawn("ferryman",116,0,1);D.Spawn("sentinel",208,0,1);
    V.Focus=2;StartCut(false);
    Expect(V.Combo==1&&D.Foes[0].Body.HP==D.Foes[0].Body.Stats.HP&&
        D.Foes[1].Body.HP<D.Foes[1].Body.Stats.HP,TEXT("single thrust on selected target"));
    // Two stationary hounds fit one mace arc. Only a light's primary
    // target receives damage. Move the cursor or stick at different
    // points on either side of the steering cutoff with feet planted.
    for(bool Stick:{false,true})for(int32 Case=0;Case<3;++Case)
    {
        Setup("mace");
        D.Spawn("hound",145,-40,3);D.Spawn("hound",145,40,3);
        auto PointAt=[&](int32 Which,bool Press)
        {
            FDelveInput AimAt;
            if(Press)AimAt.Press="light";
            AimAt.Pad=Stick;AimAt.Pointer=!Stick;AimAt.Plant=true;
            AimAt.Cursor=D.Foes[Which].Body.Feet;
            if(Stick)AimAt.Stick=(AimAt.Cursor-H.Feet).GetSafeNormal2D();
            D.Listen(AimAt);D.Aim();D.Player(FixedStep);
        };
        PointAt(0,true);
        Expect(H.Action.Kind=="light"&&D.PoseTarget==1,TEXT("planted mace starts on the chosen body"));
        const float AtContact=H.Action.Contact;
        const bool Early=Case==0,Fled=Case==2;
        for(int32 I=0;I<90&&H.Action.Elapsed<AtContact*(Early?.1f:.88f);++I)PointAt(0,false);
        if(Fled)D.Foes[0].Body.Feet.X+=260.;
        PointAt(1,false);
        Expect(V.Focus==2&&D.PoseTarget==(Early?2:1),TEXT("the wrist accepts only an early change of target"));
        for(int32 I=0;I<90&&!H.Action.Fired;++I)PointAt(1,false);
        const int32 HitIndex=Early||Fled?1:0;
        const auto* Lead=V.Pulses.FindByPredicate([&](const FDelvePulse& P){return P.Serial==V.Footwork.LeadPulse;});
        Expect(Lead&&Lead->Actor==0&&Lead->Target==HitIndex+1&&(Lead->Kind=="hit"||Lead->Kind=="crit")&&
            !Lead->CatchPoint.IsSet()&&!Lead->StopLocal.IsSet(),TEXT("the leading strike identifies one event without inventing a pose"));
        Expect(D.PoseTarget==HitIndex+1&&V.Combo==1&&
            D.Foes[HitIndex].Body.HP<D.Foes[HitIndex].Body.Stats.HP&&
            D.Foes[1-HitIndex].Body.HP==D.Foes[1-HitIndex].Body.Stats.HP,
            Early?TEXT("early correction lands on the second hound"):Fled?
            TEXT("a departing target yields to one still inside the arc"):TEXT("a late aim change cannot steal contact"));
    }
    Setup("longsword");
    D.Spawn("hound",-84,0,1);D.Spawn("sentinel",143,0,1);
    V.Focus=2;
    D.Request("light");D.Present();
    Expect(Game.Fighters[1].Creature=="sentinel",TEXT("the front target sets arm height instead of a rear hound"));
    D.Foes[1].Body.HP=1;H.Action.Fired=true;D.Contact();D.Present();
    Expect(Game.Fighters[1].Creature=="sentinel"&&Game.Fighters[1].HP==0&&V.Alive==1,
        TEXT("a killing blow finishes at the struck height"));
    Setup("spear");
    H.Feet+=FVector(-126,440,0);D.Spawn("hound",129,440,1);
    StartCut(true);
    Expect(!V.Combo&&Events("swing")==1,TEXT("pillar blocks spear"));
    D.Launch(0,"crossbow",NAME_None,H.Feet+FVector(0,0,106),V.Aim,3000,78);
    D.Arrows(.105f);
    Expect(!V.Combo&&Game.Shots.IsEmpty(),TEXT("pillar intercepts swept bolt"));
    Setup("bow");
    D.Spawn("hound",347,0,1);D.Spawn("archer",191,0,1);
    D.Launch(0,"bow",NAME_None,H.Feet+FVector(0,0,106),V.Aim,3750,42);
    D.Arrows(.125f);
    Expect(V.Combo==1&&D.Foes[0].Body.HP==D.Foes[0].Body.Stats.HP&&
        D.Foes[1].Body.HP<D.Foes[1].Body.Stats.HP&&Game.Shots.IsEmpty(),TEXT("nearest impact in a long step"));
    Setup("bow");
    D.Spawn("hound",215,0,1);StartCut(true);
    Expect(Game.Shots.Num()==5&&Game.Shots[0].Velocity.Y<0&&Game.Shots[4].Velocity.Y>0,TEXT("recurve volley"));
    // Ranged weapon skills. Use unsorted spawn order and both a whole
    // flight and small steps. Even a living target can be crossed only once.
    TArray<float> LongDamage;
    for(bool Whole:{true,false})
    {
        Setup("longbow");
        for(double X:{395.,135.,491.,265.})D.Spawn("sentinel",X,0,2);
        StartCut(true);
        Expect(Game.Shots.Num()==1&&Game.Shots[0].Kind=="piercing",TEXT("one piercing longbow arrow"));
        if(Whole)D.Arrows(.32f);
        else for(int32 N=0;N<40;++N)D.Arrows(FixedStep);
        const auto Loss=[&](int32 Index){const auto& F=D.Foes[Index].Body;return F.Stats.HP-F.HP;};
        Expect(Game.Shots.IsEmpty()&&V.Combo==3&&Loss(1)>Loss(3)&&Loss(3)>Loss(0)&&Loss(0)>0&&Loss(2)==0,
            TEXT("three in distance order, declining power and no fourth impact"));
        for(int32 N=0;N<4;++N)
            if(Whole)LongDamage.Add(Loss(N));
            else Expect(LongDamage[N]==Loss(N),TEXT("piercing flight agrees across subdivisions"));
    }
    Setup("longbow");
    D.Spawn("sentinel",162,0,2);D.Spawn("sentinel",162,0,2);
    StartCut(true);D.Arrows(.086f);
    Expect(V.Combo==2&&Game.Shots.Num()==1&&Game.Shots[0].Passed.Num()==2,
        TEXT("overlapping targets are each struck once"));
    D.Arrows(.012f);
    Expect(V.Combo==2,TEXT("a passing shaft does not hit a body again on the next step"));
    Setup("longbow");
    H.Feet+=FVector(-390,440,0);
    D.Spawn("sentinel",-220,440,2);D.Spawn("sentinel",203,440,2);
    StartCut(true);D.Arrows(.4f);
    Expect(V.Combo==1&&Game.Shots.IsEmpty()&&D.Foes[1].Body.HP==D.Foes[1].Body.Stats.HP,
        TEXT("stone stops a piercing arrow after a hit in the same step"));
    for(bool Cross:{false,true})
    {
        Setup(Cross?"crossbow":"longbow");
        D.Spawn("sentinel",210,0,1);D.Spawn("hound",356,0,1);
        auto& Shield=D.Foes[0].Body;
        Shield.Guarding=true;
        StartCut(true);
        Expect(Game.Shots.Num()==1&&H.Reload==Cross,TEXT("only the windlass must reload"));
        D.Arrows(.3f);
        Expect(Game.Shots.IsEmpty()&&V.Combo==1&&D.Foes[1].Body.HP==D.Foes[1].Body.Stats.HP,
            TEXT("a raised shield protects the second target"));
        if(Cross)
        {
            Expect(Events("break")==1&&Shield.Action.Kind=="stagger"&&!D.Request("light"),
                TEXT("windlass breaks a guard and cannot fire again while unloaded"));
        }
        else Expect(Events("guard")==1&&Shield.Guarding,TEXT("the longbow cannot pierce a braced shield"));
    }
    Setup("longbow");
    D.Spawn("sentinel",150,0,2);D.Spawn("sentinel",300,0,2);
    StartCut(false);D.Arrows(.25f);
    Expect(Game.Shots.IsEmpty()&&V.Combo==1,TEXT("a quick longbow shot still stops on the first target"));
    // Hold through the launch clock, turn, release and cancel through
    // the same control frames as live play. A sight never resolves a hit.
    auto Raise=[&]()
    {
        FDelveInput RaiseKeys;
        RaiseKeys.Pad=RaiseKeys.HeavyHeld=true;RaiseKeys.Stick=FVector::ForwardVector;
        RaiseKeys.Press="heavy";D.Play(RaiseKeys,FixedStep);RaiseKeys.Press=NAME_None;
        return RaiseKeys;
    };
    for(const FName Weapon:{FName("bow"),FName("longbow"),FName("crossbow")})
    for(int32 Rate:{15,30,60,144})
    {
        // The archer plants its feet for the last 660 ms before an attack.
        Setup(Weapon);D.Spawn("archer",615,0,.64f);
        auto Hold=Raise();
        const auto Cost=H.Stats.Cost*1.2f;
        const int32 ShotsExpected=Weapon=="bow"?5:1;
        for(int32 Tick=0;Tick<Rate;++Tick)D.Play(Hold,1.f/Rate);
        Expect(H.Action.Kind=="heavy"&&!H.Action.Fired&&H.Draw==1&&V.Sights.Num()==ShotsExpected&&
            V.Sights[ShotsExpected/2].Hits.Num()==1&&V.Combo==0&&Game.Shots.IsEmpty()&&!H.Reload&&
            FMath::IsNearlyEqual(H.Stamina,H.Stats.Stamina-Cost,.01f),
            TEXT("keeping a shot drawn costs once and previews without firing or loading"));
        Hold.Stick=FVector::RightVector;Hold.Move=-FVector::ForwardVector;
        for(int32 Tick=0;Tick<3;++Tick)D.Play(Hold,.1f);
        Expect(H.Feet.X<V.Centre.X-30&&H.Action.Heading.Y>.999&&V.Sights.Num()==ShotsExpected&&
            V.Sights[ShotsExpected/2].Hits.IsEmpty(),TEXT("strafe and re-aim a drawn shot without a stale prediction"));
        Hold.HeavyHeld=false;Hold.Move=FVector::ZeroVector;
        D.Play(Hold,FixedStep);
        Expect(Events("shot")==ShotsExpected&&Game.Shots.Num()==ShotsExpected&&H.Action.Fired&&
            Game.Shots[ShotsExpected/2].Velocity.GetSafeNormal2D().Y>.999&&V.Sights.IsEmpty()&&
            H.Reload==(Weapon=="crossbow"),TEXT("release fires once on the next step on the new heading"));
        D.Play(Hold,.12f);
        Expect(Events("shot")==ShotsExpected,TEXT("one release cannot repeat"));
    }
    for(int32 Stop=0;Stop<5;++Stop)
    {
        Setup("crossbow");D.Spawn("archer",630,0,4);
        auto Held=Raise();
        for(int32 I=0;I<5;++I)D.Play(Held,.1f);
        Held.HeavyHeld=Stop==1;
        if(Stop==0)Held.Block=true;
        if(Stop==1){Held.Press="dodge";Held.Move=FVector::RightVector;}
        if(Stop==2)D.Suspend();
        if(Stop==3)Held.Help=true;
        if(Stop==4)Held.Adjust=true;
        D.Play(Held,FixedStep);
        Expect(!D.Drawing&&!H.Reload&&V.Sights.IsEmpty()&&(Stop!=0||H.Guarding)&&
            (Stop!=1||H.Action.Kind=="dodge"),TEXT("guard, evade and overlays safely lower the weapon"));
        if(Stop>=3)D.CloseOverlay();
        for(int32 I=0;I<9;++I)D.Play(FDelveInput{},.1f);
        Expect(Events("shot")==0&&!H.Reload&&Game.Shots.IsEmpty(),TEXT("no delayed shot after cancellation"));
    }
    for(bool Exhausted:{true,false})
    {
        Setup("crossbow");D.Spawn("archer",630,0,4);
        auto Held=Raise();
        for(int32 N=0;N<5;++N)D.Play(Held,.1f);
        if(Exhausted)H.Stamina=0;else V.Evade=.51f;
        Held.HeavyHeld=false;Held.Press="dodge";
        D.Play(Held,FixedStep);
        Expect(!D.Drawing&&H.Reload&&Events("shot")==1&&!Events("dodge"),
            TEXT("a rejected roll cannot delay a deliberate release"));
    }
    Setup("crossbow");D.Spawn("archer",630,0,4);
    {
        auto Held=Raise();
        for(int32 I=0;I<72;++I)D.Play(Held,1.f/144);
        Held.HeavyHeld=false;D.Play(Held,1.f/144);
        Held.Press="heavy";Held.HeavyHeld=true;D.Play(Held,1.f/144);
        Expect(H.Reload&&Events("shot")==1,TEXT("a release between steps survives a rapid second press"));
    }
    Setup("longbow");D.Spawn("archer",638,0,4);
    {
        auto Held=Raise();D.Play(Held,.125f);D.Suspend();
        Held.Block=true;D.Play(Held,FixedStep);
        Expect(H.Guarding&&!D.Keys.HeavyHeld,TEXT("new guard works through a stale held draw on resume"));
        D.Suspend();Held.Press="dodge";D.Play(Held,FixedStep);
        Expect(Events("dodge")==1&&!D.Keys.Block,TEXT("resume allows dodge before an old guard is released"));
    }
    Setup("sword");D.Spawn("sentinel",170,0,4);
    {
        FDelveInput Held;
        D.Suspend();Held.Block=true;D.Play(Held,FixedStep);
        Expect(H.Guarding,TEXT("fresh guard on first resumed step"));
        D.Suspend();Held.GuardPressed=true;D.Play(Held,FixedStep);
        Expect(H.Guarding,TEXT("guard repressed after release in menu"));
    }
    Setup("longbow");D.Spawn("archer",615,0,4);
    {
        const auto Assist=D.Tune.Aim;
        D.Tune.Aim=0;
        auto Hold=Raise();
        Expect(V.Sights.Num()==1&&V.Sights[0].Hits.Num()==1,TEXT("initial stick line crosses the archer"));
        for(int32 I=0;I<10;++I)D.Play(Hold,.1f);
        Expect(V.Sights.Num()==1&&V.Sights[0].Hits.IsEmpty()&&
            FMath::Abs(D.Foes[0].Body.Feet.Y-H.Feet.Y)>D.Foes[0].Info.Radius+HeroArrowSize,
            TEXT("sidestepping out of the lane removes an archer from the sight"));
        Hold.HeavyHeld=false;D.Play(Hold,FixedStep);D.Arrows(.51f);
        Expect(V.Combo==0,TEXT("a dodged preview does not grant a homing hit"));
        D.Tune.Aim=Assist;
    }
    Setup("longbow");D.Spawn("archer",615,0,.64f);
    {
        auto Hold=Raise();
        for(int32 I=0;I<5;++I)D.Play(Hold,.12f);
        // Place the bodies after drawing. Sentinels will otherwise close
        // distance, spread out and brace themselves while the string pulls.
        D.Foes.Reset();V.Alive=0;
        for(double X:{475.,155.,635.,315.})D.Spawn("sentinel",X,0,4);
        D.Present();
        Expect(V.Sights.Num()==1&&V.Sights[0].Hits.Num()==3&&
            V.Sights[0].Tip.X<H.Feet.X+475,TEXT("sight ends at the third body in distance order"));
        auto& Shield=D.Foes[3].Body;
        Shield.Guarding=true;Shield.Yaw=180;D.Present();
        Expect(V.Sights.Num()==1&&V.Sights[0].Hits.Num()==2&&V.Sights[0].Shield,
            TEXT("an intervening guard ends the piercing sight"));
        Shield.Yaw=0;D.Present();
        Expect(V.Sights.Num()==1&&!V.Sights[0].Shield&&V.Sights[0].Hits.Num()==3,
            TEXT("a turned shield leaves the lane open"));
        D.Foes[0].Body.HP=D.Foes[2].Body.HP=0;
        H.Feet=V.Centre+FVector(-390,440,0);
        D.Foes[1].Body.Feet=V.Centre+FVector(-220,440,0);
        Shield.Feet=V.Centre+FVector(203,440,0);
        D.Present();
        Expect(V.Sights.Num()==1&&V.Sights[0].Hits.Num()==1&&
            FMath::Abs(V.Sights[0].Tip.X-V.Centre.X+85+HeroArrowSize)<.01,
            TEXT("the sight stops at the pillar with shaft clearance"));
        Hold.HeavyHeld=false;D.Play(Hold,FixedStep);
        D.Arrows(.43f);
        Expect(V.Combo==1&&Shield.HP==Shield.Stats.HP&&Game.Shots.IsEmpty(),
            TEXT("the released shot agrees with the covered target preview"));
    }
    Setup("sword");
    D.Spawn("ferryman",130,0,1);
    H.Guarding=true;H.GuardTime=.09f;H.GuardWindow=.17f;
    D.Hint(TEXT("Keeper"),TEXT("Guardiã"),1.f);
    D.Hurt(D.Foes[0],"pierce",42,true);
    Expect(V.Notice==(Game.Portuguese?TEXT("Guardiã"):TEXT("Keeper")),
        TEXT("the riposte key leaves boss warnings in place"));
    Expect(Events("parry")==1&&H.HP==H.Stats.HP&&H.CounterTime>0&&
        D.Foes[0].Body.Action.Kind=="stagger",TEXT("timed parry opens a riposte"));
    Expect(V.Wounds.IsEmpty(),TEXT("a parried blow leaves no wound"));
    Expect(V.LastCatch()&&V.LastCatch()->Actor==1&&V.LastCatch()->Kind=="parry"&&
        !V.LastCatch()->CatchPoint.IsSet(),TEXT("headless parry feeds the grip without inventing a joint"));
    StartCut(false);
    Expect(Events("crit")==1&&H.CounterTime==0,TEXT("counter is consumed once"));
    Setup("sword");
    D.Spawn("ferryman",130,0,1);
    H.Guarding=true;H.GuardTime=.9f;H.GuardWindow=.17f;
    D.Hurt(D.Foes[0],"pierce",36,false);
    const float Chip=H.Stats.HP-H.HP;
    Expect(Events("guard")==1&&H.Stamina<H.Stats.Stamina&&Chip>0,TEXT("guard pays stamina and chip damage"));
    using EOpening=FDelveWound::EOpening;
    Expect(V.Wounds.Num()==1&&V.Wounds[0].Opening==EOpening::Chip&&V.Wounds[0].Loss==Chip,
        TEXT("a partly blocked hit records only the health lost"));
    Expect(V.LastCatch()&&V.LastCatch()->Kind=="guard",TEXT("a block drives guard recoil"));
    V.Clock+=.245f;
    Expect(!V.LastCatch(),TEXT("guard displacement settles after the strike"));
    V.Clock=Game.Clock;
    H.Yaw=180.f;D.Hurt(D.Foes[0],"pierce",36,false);
    Expect(Events("hit")==1&&H.Stats.HP-H.HP>2.f*Chip,TEXT("a flanking hit bypasses guard"));
    Expect(V.Wounds.Num()==2&&V.Wounds.Last().Opening==EOpening::Flank,TEXT("the final blow knows guard direction"));
    {
        Setup("sword");D.Spawn("keeper",122,0,8,true);
        auto& Bell=D.Foes[0];
        H.Yaw=0;H.Guarding=true;H.GuardWindow=.15f;H.GuardTime=.4f;H.Stamina=1;
        D.Hurt(Bell,"crush",6,true,false,FVector::ZeroVector,"slam");
        Expect(V.Wounds.Num()==1&&V.Wounds.Last().Opening==EOpening::Drained,
            TEXT("a broken guard records the stamina shortfall"));
        H.Invulnerable=.1f;
        D.Hurt(Bell,"shock",6,true,true,FVector::ZeroVector,"echo");
        Expect(V.Wounds.Num()==1,TEXT("an evaded return leaves no wound"));
        H.Invulnerable=0;
        D.Hurt(Bell,"shock",6,true,true,FVector::ZeroVector,"storm");
        H.Guarding=true;
        D.Hurt(Bell,"shock",6,true,true,FVector::ZeroVector,"echo");
        Expect(V.Wounds.Num()==3&&V.Wounds[1].Opening==EOpening::Storm&&V.Wounds[2].Opening==EOpening::Echo,
            TEXT("the storm and its return call for different footwork"));
        H.Guarding=false;H.HP=3.f;
        H.Action=FYardAction{};H.Action.Kind="heavy";
        D.Hurt(Bell,"crush",500,true,false,FVector::ZeroVector,"slam");
        Expect(H.HP==0&&H.Action.Kind=="down"&&V.Wounds.Num()==3&&V.Wounds[0].Opening==EOpening::Storm&&
            V.Wounds.Last().Opening==EOpening::Windup&&V.Wounds.Last().Loss==3.f&&
            V.Wounds.Last().Stroke=="slam"&&V.Wounds.Last().Creature=="keeper",
            TEXT("the third row keeps the committed swing and actual health before death"));
        D.End(EDelvePhase::Fallen);D.Start();
        Expect(V.Wounds.IsEmpty(),TEXT("a retry starts without the last attempt's blows"));
    }
    // Treat the prompt as a contract. Wait for the first valid frame,
    // then press the normal guard control and hold through actual contact.
    for(const FName Weapon:{FName("sword"),FName("longsword"),FName("emberblade")})
    for(int32 Wind:{70,100,160})
    for(const FName Kind:{FName("cut"),FName("slam"),FName("lunge")})
    {
        Setup(Weapon);D.Tune.Wind=Wind;
        const bool Jump=Kind=="lunge";
        D.Spawn(Jump?"hound":"sentinel",Jump?247:114,0,2);
        D.Warn(D.Foes[0],Kind);
        FDelveInput Watch;
        Watch.Pad=true;Watch.Stick=FVector::ForwardVector;
        bool Early=false,Timely=false,Locked=false;
        for(int32 Tick=0;Tick<225&&!D.Foes[0].Info.Threat.IsNone();++Tick)
        {
            const auto& Cue=V.Parry;
            if(Cue.Source==1)
            {
                if(!Cue.Open())Early=true;
                else if(Cue.Raised)Locked=true;
                else
                {
                    Timely=Cue.Arrival<=D.GuardWindow()&&Cue.Arrival>D.GuardWindow()-FixedStep-.0001f;
                    Watch.Block=true;
                }
            }
            D.Play(Watch,FixedStep);
        }
        Expect(Early&&Timely&&Locked&&Events("parry")==1&&V.Parry.Source==INDEX_NONE&&H.HP==H.Stats.HP,
            FString::Printf(TEXT("green parry follows %s against %s at %d percent"),*Weapon.ToString(),*Kind.ToString(),Wind));
    }
    D.Tune.Wind=100;
    Setup("sword");D.Spawn("sentinel",130,0,3);
    {
        auto& Source=D.Foes[0];
        auto& Swing=Source.Body.Action;
        D.Warn(Source,"slam");Swing.Elapsed=Swing.Contact-.09f;
        D.Present();
        Expect(V.Parry.Open()&&!H.Guarding,TEXT("valid parry cue does not guard for the player"));
        H.GuardDelay=.12f;D.Present();
        Expect(V.Parry.Source==INDEX_NONE,TEXT("guard lockout cannot claim an open parry"));
        H.GuardDelay=0;V.Aim=-FVector::ForwardVector;H.Yaw=180;D.Present();
        Expect(V.Parry.Source==INDEX_NONE,TEXT("no key behind a turned shield"));
        V.Aim=FVector::ForwardVector;H.Yaw=0;
        D.Request("light");D.Present();
        Expect(V.Parry.Source==INDEX_NONE,TEXT("an uninterruptible swing hides the guard key"));
        H.Action=FYardAction{};
        H.Feet+=FVector(0,465,0);D.Present();
        Expect(V.Parry.Source==INDEX_NONE,TEXT("sidestepping the arc hides the guard key"));
        H.Feet=V.Centre;
        for(const FName Ring:{FName("storm"),FName("echo")})
        {
            D.Warn(Source,Ring);Swing.Elapsed=Swing.Contact-.08f;D.Present();
            Expect(V.Parry.Source==INDEX_NONE,TEXT("the bell cannot be parried"));
        }
    }
    Setup("sword");D.Spawn("archer",-560,0,3);
    {
        // The archer has moved behind us. The shaft still approaches from
        // the front. A parry on the advertised frame must catch that shaft.
        D.Launch(1,"bow",NAME_None,H.Feet+FVector(157,0,108),-V.Aim,885,14,ArrowSize);
        D.Present();
        Expect(V.Parry.Source==1&&V.Parry.Open(),TEXT("read the shaft direction instead of the archer"));
        FDelveInput Defend;Defend.Pad=Defend.Block=true;Defend.Stick=FVector::ForwardVector;
        D.Play(Defend,.12f);D.Play(Defend,.04f);
        Expect(Events("parry")==1&&V.Parry.Source==INDEX_NONE,TEXT("incoming arrow cue matches swept contact"));
    }
    Setup("longbow");
    D.Spawn("hound",160,140,3);D.Spawn("archer",600,0,3);
    {
        const FVector From(.5,-.8660254038,0);
        D.Launch(2,"bow",NAME_None,H.Feet+From*123,-From,885,14,ArrowSize);
        FDelveInput Stick;
        Stick.Pad=true;Stick.Stick=FVector::ForwardVector;
        D.Play(Stick,FixedStep);
        Expect(V.Parry.Open()&&V.Focus==2,TEXT("sideways arrow reaches the aimed guard"));
        Stick.Block=true;D.Play(Stick,.1f);
        Expect(Events("parry")==1&&V.Aim.X>.999&&H.HP==H.Stats.HP,
            TEXT("holding guard preserves stick direction beside a flanking hound"));
    }
    Setup("sword");
    D.Spawn("archer",570,0,1);
    {
        const FVector Source=V.Centre+FVector(605,0,108);
        const FVector Heading=-FVector::ForwardVector;
        auto Danger=[&](float Offset,float Range)
        {
            return Incoming(V.Centre,Source,Heading,Range,ArrowSize,V.Centre+FVector(0,Offset,0));
        };
        Expect(Danger(43,ArcherRange)&&!Danger(45,ArcherRange)&&!Danger(0,560)&&Danger(0,562),
            TEXT("archer cue uses the arrow radius and remaining flight"));
        Expect(!Incoming(V.Centre,Source,-Heading,ArcherRange,ArrowSize,H.Feet)&&
            !Incoming(V.Centre,Source+FVector(0,440,0),Heading,ArcherRange,ArrowSize,V.Centre+FVector(-180,440,0)),
            TEXT("arrows moving away or stopping at a pillar do not signal danger"));
    }
    Expect(D.Request("dodge"),TEXT("fresh evade"));
    D.Hurt(D.Foes[0],"pierce",20,false);
    Expect(Events("evade")==1&&H.HP==H.Stats.HP&&!D.Request("dodge"),TEXT("roll avoids damage and cannot repeat immediately"));
    // Reproduce an arrow buckling the knees a quarter second before
    // an overhead blow. Compare a choice, a missed window and a cost.
    for(int32 Case=0;Case<6;++Case)
    {
        Setup("sword");
        D.Spawn("archer",625,0,8);D.Spawn("sentinel",123,0,8);
        H.Poise=H.Stats.Poise;
        H.LastEffort=Game.Clock;
        if(Case==2)H.Stamina=D.EvadeCost()-1.f;
        if(Case==3)V.Evade=.51f;
        D.Hurt(D.Foes[0],"pierce",10,false,false,-FVector::ForwardVector,"arrow");
        D.Present();
        const float Life=H.HP,Reserve=H.Stamina;
        Expect(H.Action.Kind=="stagger"&&V.CanRecover==(Case!=2&&Case!=3)&&V.Parry.Source==INDEX_NONE,
            TEXT("offer recovery only during a payable recoil"));
        FDelveInput Escape;
        Escape.Move=FVector::RightVector;
        Escape.Press="dodge";Escape.Pad=Case==1;
        if(Case!=4)
        {
            D.Play(Escape,FixedStep);
            if(Case==5)D.Suspend();
        }
        for(int32 J=0;J<15;++J)D.Play({},FixedStep);
        Expect(H.Action.Kind=="stagger"&&!H.Invulnerable&&!Events("dodge")&&V.RollQueued==(Case<2),
            TEXT("hit stop and the first recoil frames cannot be skipped"));
        for(int32 J=0;J<10;++J)D.Play({},FixedStep);
        const bool Early=Case<2;
        Expect((H.Action.Kind=="dodge")==Early&&Events("dodge")==int32(Early)&&!V.RollQueued&&
            (!Early||(H.Action.Heading.Y>.99f&&V.Evade>0&&V.Footwork.Recoil>=.44f&&V.Footwork.Recoil<.5f&&
                H.Stamina==Reserve-D.EvadeCost()&&
                V.Pulses.ContainsByPredicate([](const auto& P){return P.Kind=="dodge"&&P.Type=="recover";}))),
            TEXT("one buffered direction carries through an affordable recovery roll"));
        D.Hurt(D.Foes[1],"crush",500,true,false,FVector::ZeroVector,"slam");
        Expect((Early&&H.HP==Life&&Events("evade")==1)||(!Early&&H.HP==0&&
            V.Wounds.Last().Opening==(Case>=4?EOpening::Escape:EOpening::Stagger)),
            TEXT("the next blow is escapable without changing its damage or automating a roll"));
    }
    // A long bite or thrust must pay the distance with the body before
    // damage. Repeat at both ends of the warning slider, including misses.
    for(bool Dog:{true,false})for(int32 Wind:{70,100,160})
    {
        Setup("sword");D.Tune.Wind=Wind;
        D.Spawn(Dog?"hound":"ferryman",Dog?259:311,0,0);
        auto& E=D.Foes[0];auto& F=E.Body;
        const auto From=F.Feet;
        D.Warn(E,"lunge");
        const float Limit=E.Info.Reach;
        bool Early=false,Extended=false;
        for(int32 I=0;I<150&&!E.Info.Threat.IsNone();++I)
        {
            D.Brain(E,FixedStep);
            const float Travel=FVector::DotProduct(F.Feet-From,E.Info.Aim);
            if(Travel+E.Info.Reach>Limit+.01f)Extended=true;
            if(F.Action.Elapsed<F.Action.Contact*.47f&&Travel>.01f)Early=true;
        }
        const auto Land=F.Feet;
        Expect(!Early&&!Extended&&FVector::Dist2D(Land,From)>112&&
            FVector::Dist2D(Land,H.Feet)<(Dog?143:172)&&Events("hit")==1,
            FString::Printf(TEXT("%s closes before contact with fixed front at %d"),*F.Creature.ToString(),Wind));
        for(int32 I=0;I<18;++I)D.Brain(E,FixedStep);
        Expect(FVector::Dist2D(F.Feet,Land)<.01&&Events("hit")==1,TEXT("no second dash after contact"));
    }
    D.Tune.Wind=100;
    // A back rank must not change sides because the resident turned to
    // guard. The two shield bearers should settle on separate approaches.
    {
        FVector FacingRight[2]{};
        for(int32 TrialYaw:{0,180})
        {
            Setup("sword");
            H.Yaw=TrialYaw;
            D.Spawn("sentinel",163,49,2);D.Spawn("sentinel",163,-49,2);
            for(int32 J=0;J<100;++J)
            {
                for(auto& E:D.Foes)D.Brain(E,FixedStep);
                D.Space();
            }
            for(int32 I=0;I<2;++I)
            {
                const auto Where=D.Foes[I].Body.Feet;
                if(!TrialYaw)FacingRight[I]=Where;
                const float Gap=FVector::Dist2D(H.Feet,Where);
                Expect(Where.Equals(FacingRight[I],.02)&&Where.X>H.Feet.X&&
                    Gap>=121.f&&Gap<=148.f&&D.Foes[I].Body.Guarding,
                    TEXT("shield holds a useful distance when the resident turns"));
            }
            Expect(FacingRight[0].Y-FacingRight[1].Y>134.,
                TEXT("two waiting sentinels do not stand shoulder to shoulder"));
        }
    }
    Setup("sword");
    D.Spawn("hound",103,0,1);
    {
        auto& E=D.Foes[0];E.Pattern=1;
        for(int32 I=0;I<52;++I)D.Brain(E,FixedStep);
        Expect(E.Body.Feet.X-H.Feet.X>198&&E.Info.Threat.IsNone(),
            TEXT("hound makes room after a bite"));
        for(int32 I=0;I<83&&E.Info.Threat.IsNone();++I)D.Brain(E,FixedStep);
        Expect(!E.Info.Threat.IsNone(),TEXT("hound returns to the fight"));
    }
    for(int32 I=0;I<4;++I)
    {
        Setup("sword");
        const bool Pier=I==3;
        if(Pier)H.Feet=V.Centre+FVector(-149,440,0);
        D.Spawn("ferryman",Pier?149:277,Pier?440:0,0);
        auto& E=D.Foes[0];
        D.Warn(E,"lunge");
        const auto Commit=E.Info.Aim;
        for(int32 J=0;J<37;++J)D.Brain(E,FixedStep);
        if(I==0)H.Feet+=FVector(0,140,0);
        if(I==1)H.Feet+=FVector(-90,0,0);
        if(I==2){H.Guarding=true;H.GuardTime=.08f;H.GuardWindow=.17f;}
        for(int32 J=0;J<56;++J)D.Brain(E,FixedStep);
        Expect(E.Info.Aim==Commit&&Events("swing")==1&&H.HP==H.Stats.HP&&
            (I!=2||Events("parry")==1)&&(!Pier||E.Body.Feet.X>=V.Centre.X+121.9),
            I==0?TEXT("sidestep clears the announced thrust"):I==1?TEXT("withdrawal cannot extend a thrust"):
            I==2?TEXT("parry still meets the moving ferryman"):TEXT("stone arrests the rush and blocks the tip"));
    }
    Setup("sword");
    {
        // The sentinel starts first. Halfway through the pose a bite
        // would land on the same frame. Keep the second tell in reserve.
        D.Spawn("sentinel",125,0,0);D.Spawn("hound",0,111,0);
        auto& Front=D.Foes[0];auto& Rear=D.Foes[1];
        D.Warn(Front,"slam");
        Front.Body.Action.Elapsed=.4f;
        D.Brain(Rear,FixedStep);
        Expect(Rear.Info.Threat.IsNone(),TEXT("a bite cannot overtake a slower swing"));
        Front.Body.Action.Elapsed=.68f;
        D.Brain(Rear,FixedStep);
        Expect(Rear.Info.Threat=="cut",TEXT("a second warning can overlap once hits are distinct"));
    }
    for(bool Blocked:{false,true})
    {
        Setup("sword");
        if(Blocked)H.Feet=V.Centre+FVector(-215,440,0);
        D.Spawn("hound",Blocked?-215:0,Blocked?553:113,0);
        D.Spawn("archer",600,0,4);
        auto& E=D.Foes[0];
        D.Launch(2,"bow",NAME_None,H.Feet+FVector(428,0,108),-V.Aim,885,14,ArrowSize);
        D.Brain(E,FixedStep);
        Expect(E.Info.Threat.IsNone()!=Blocked,
            TEXT("a shaft heading for stone does not reserve the next contact"));
        if(!Blocked)
        {
            H.Feet+=FVector(0,48,0);
            D.Brain(E,FixedStep);
            Expect(E.Info.Threat=="cut",TEXT("stepping out of a shot opens a new attack"));
        }
    }
    Setup("sword");
    D.Spawn("hound",139,0,3);
    FDelveInput Light;Light.Press="light";Light.Plant=true;Light.Stick=V.Aim;
    D.Play(Light,.075f);
    FDelveInput Dodge;Dodge.Press="dodge";Dodge.Move=FVector::RightVector;
    D.Play(Dodge,.025f);
    Expect(H.Action.Kind=="light"&&D.Queue=="dodge",TEXT("dodge retained before contact"));
    Dodge.Press=NAME_None;Dodge.Move=FVector::ZeroVector;Dodge.Stick=FVector::ForwardVector;
    D.Play(Dodge,.125f);D.Play(Dodge,.05f);
    Expect(Events("swing")==1&&Events("dodge")==1&&H.Action.Kind=="dodge"&&H.Feet.Y>0,
        TEXT("recovery cancel after contact"));
    Expect(FVector::DotProduct(H.Action.Heading,FVector::RightVector)>.99,
        TEXT("sideways dodge retains direction after the movement key is released"));
    Setup("longsword");D.Spawn("archer",670,0,2);
    {
        FDelveInput Tap;Tap.Pad=true;Tap.Stick=V.Aim;Tap.Press="light";
        D.Play(Tap,FixedStep);Tap.Press=NAME_None;
        for(int32 J=0;J<60&&!H.Action.Fired;++J)D.Play(Tap,FixedStep);
        const double Distance=FVector::Dist2D(H.Feet,V.Centre);
        Report+=FString::Printf(TEXT("vault stride beat=%d actual=%.4f rig=%.4f left=%.4f fired=%d kind=%s\n"),
            V.Footwork.Beat,Distance,V.Footwork.Travel,V.Footwork.Remaining,int32(H.Action.Fired),*H.Action.Kind.ToString());
        Expect(H.Action.Fired&&V.Footwork.Beat==FDelveStride::Open&&V.Footwork.Travel>28.f&&
            V.Footwork.Remaining==0&&FMath::Abs(V.Footwork.Travel-Distance)<.03,
            TEXT("gamepad lunge drives the stride once"));
        Setup("longsword");D.Spawn("archer",670,0,2);
        FDelveInput Miss;Miss.Press="light";
        D.Play(Miss,FixedStep);
        Expect(H.Action.Kind=="light"&&!D.Follow&&D.Chase==INDEX_NONE,
            TEXT("a missing pointer ray cannot start a chase"));
        Setup("longsword");D.Spawn("archer",670,0,2);
        Tap.Pad=false;Tap.Stick=FVector::ZeroVector;Tap.Plant=true;Tap.Press="heavy";
        D.Play(Tap,FixedStep);Tap.Press=NAME_None;
        for(int32 J=0;J<45;++J)D.Play(Tap,FixedStep);
        Expect(V.Footwork.Beat==FDelveStride::Heavy&&V.Footwork.Travel==0&&V.Footwork.Remaining==0&&
            H.Feet==V.Centre,TEXT("planted heavy has no imaginary travel"));
        Setup("longsword");D.Spawn("archer",670,0,2);
        Tap.Move=V.Aim;Tap.Plant=false;Tap.Press="dodge";D.Play(Tap,FixedStep);Tap.Press=NAME_None;
        const int32 Ticks=FMath::CeilToInt(FDelveStride::EvadeTime/FixedStep);
        float Fastest=0,Toe=0,Landing=0,PeakAt=0;
        for(int32 J=1;J<Ticks;++J)
        {
            const float Travel=V.Footwork.Travel;
            D.Play(Tap,FixedStep);
            const float Speed=(V.Footwork.Travel-Travel)/FixedStep;
            if(J==1)Toe=Speed;
            if(Speed>Fastest){Fastest=Speed;PeakAt=H.Action.Progress;}
            Landing=Speed;
            Expect(V.Footwork.Travel>=Travel&&FMath::Abs(V.Footwork.Travel+V.Footwork.Remaining-255.f)<.04f,
                TEXT("roll uses the distance left on the floor without sliding back"));
        }
        Expect(PeakAt>.45f&&PeakAt<.55f&&Fastest>4.f*Toe&&Fastest>4.f*Landing&&
            H.Invulnerable<=0&&V.Evade>0,TEXT("roll gathers at the shoulder and exposes the landing"));
        Expect(V.Footwork.Beat==FDelveStride::Evade&&FMath::Abs(V.Footwork.Travel-255.f)<.04f&&V.Footwork.Remaining==0&&
            FMath::Abs(V.Footwork.Travel-FVector::Dist2D(H.Feet,V.Centre))<.03,
            TEXT("both feet land at the end of the roll"));
        Expect(V.Roll.Count==3&&V.Roll.Serial!=INDEX_NONE,TEXT("the toe, shoulder and sole mark the floor"));
        for(int32 K=0;K<V.Roll.Count;++K)
        {
            const float Along=FDelveStride::EvadeDistance-FDelveStride::EvadeLeft(V.Roll.Beats[K]);
            Expect(FMath::Abs(FVector::Dist2D(V.Roll.At[K],V.Centre)-Along)<.09,
                TEXT("a scuff remains at its point of contact after landing"));
        }
        D.Play(Tap,FixedStep);
        Expect(H.Action.Kind=="idle"&&V.Footwork.Beat==INDEX_NONE,TEXT("stride ends on the same step as the evade"));
    }
    for(int32 Hz:{15,30,60,120,144,240})
    {
        Setup("sword");D.Spawn("archer",770,0,6);
        FDelveInput Tap;Tap.Pad=true;Tap.Move=FVector::RightVector;Tap.Press="dodge";
        const FVector Start=H.Feet;
        D.Play(Tap,1.f/Hz);
        Tap.Move=FVector::ZeroVector;Tap.Plant=true;
        bool Queued=false,StillRolling=false;
        // A tap at 144 or 240 Hz can precede the first simulation tick.
        // Release the stick immediately and require the queued heading.
        for(int32 T=1;T<Hz&&(D.Queue=="dodge"||H.Action.Kind=="dodge");++T)
        {
            const bool Arm=!Queued&&H.Action.Kind=="dodge"&&H.Action.Progress>.56f;
            Tap.Press=Arm?FName("light"):NAME_None;
            D.Play(Tap,1.f/Hz);
            if(Arm){Queued=true;StillRolling=H.Action.Kind=="dodge";}
        }
        Expect(Queued&&StillRolling&&H.Action.Kind=="light"&&V.Evade>0.f&&
            FMath::Abs(H.Feet.Y-Start.Y-255.)<.1,
            FString::Printf(TEXT("one buffered return cut after landing at %d Hz, %s, moved %.2f"),
                Hz,*H.Action.Kind.ToString(),H.Feet.Y-Start.Y));
    }
    Setup("sword");
    D.Spawn("hound",319,0,1);D.Spawn("hound",347,111,1);D.Spawn("sentinel",416,-180,1);
    const float Cost=Game.Spells.FindChecked("spark").Cost;
    D.FocusPoint=V.Centre+FVector(319,0,0);
    Expect(D.Request("spark"),TEXT("start spell"));
    D.Contact();
    Expect(H.Mana==H.Stats.Mana-Cost&&!D.Request("spark"),TEXT("charge on release and respect spell cooldown"));
    D.Arrows(.22f);
    Expect(V.Combo==3&&V.Damage>0&&Game.Shots.IsEmpty(),TEXT("conducted spark"));
    H.HP-=88;D.Request("red");D.Contact();
    Expect(V.Flasks==1&&H.HP==H.Stats.HP-30&&!D.Request("red"),TEXT("flask pool and cooldown"));
    Setup("froststaff");
    D.Spawn("keeper",191,0,0,true);D.Spawn("hound",327,-40,1);
    D.FocusPoint=V.Centre+FVector(187,0,0);
    Expect(D.Request("storm"),TEXT("aimed storm"));
    D.Contact();
    Expect(V.Combo==2&&Events("landing")==1,TEXT("area spell"));
    Expect(V.Currents.Num()==1&&Events("current")==2,TEXT("a centred storm touches both separate channels"));
    {
        using namespace DelveWater;
        Expect(Wet(FVector(To+Radius,Lane(1),0),1)&&!Wet(FVector(To+Radius+.1,Lane(1),0),1)&&
            Width(To)==Radius&&Width(To+Radius)==0&&
            !Wet(FVector(From-Radius,Lane(0)+Radius,0),0),TEXT("wet capsule ends match the drawn drains"));
        Expect(Wet(FVector(0,Lane(0)+Radius,0),0)&&!Wet(FVector(0,Lane(0)+Radius+.1,0),0)&&
            !Wet(FVector::ZeroVector,0)&&!Wet(FVector::ZeroVector,1),TEXT("dry middle and exact waterline"));
        Setup("froststaff");
        D.Spawn("sentinel",224,Lane(0),4);
        D.Spawn("ferryman",-440,Lane(0),4);
        D.Spawn("ferryman",-440,Lane(1),4);
        D.Spawn("ferryman",-231,-67,4);
        D.FocusPoint=V.Centre+FVector(224,Lane(0),0);
        Expect(D.Request("storm"),TEXT("cast on the left watercourse"));
        D.Contact();
        const float ManaAfter=H.Mana,DirectHP=D.Foes[0].Body.HP;
        auto Flow=[&](float Age){V.Clock=Game.Clock=Age;D.Water();};
        Flow(.15f);
        Expect(V.Combo==1&&V.Currents.Num()==1&&Events("current")==1&&Events("arc")==0&&DirectHP>0,
            TEXT("water does not hit ahead of the advancing spark"));
        Flow(.41f);
        Expect(V.Combo==2&&D.Foes[0].Body.HP==DirectHP&&Events("arc")==1&&
            D.Foes[1].Body.HP<D.Foes[1].Body.Stats.HP&&D.Foes[2].Body.HP==D.Foes[2].Body.Stats.HP&&
            D.Foes[3].Body.HP==D.Foes[3].Body.Stats.HP,TEXT("dry gap, other side and direct victim are protected"));
        D.Foes[3].Body.Feet.Y=V.Centre.Y+Lane(0);
        Flow(.64f);Flow(.65f);
        D.Foes[3].Body.Feet.Y=V.Centre.Y;Flow(.67f);
        D.Foes[3].Body.Feet.Y=V.Centre.Y+Lane(0);Flow(.72f);
        Expect(V.Combo==3&&Events("arc")==2&&H.Mana==ManaAfter&&
            ManaAfter==H.Stats.Mana-Game.Spells.FindChecked("storm").Cost,
            TEXT("a late arrival takes one jolt even on re-entry, with one mana debit"));
        D.Foes[2].Body.Feet.Y=V.Centre.Y+Lane(0);
        Flow(Lifetime);
        Expect(V.Currents.IsEmpty()&&V.Combo==3,TEXT("electricity expires on the boundary"));
        D.Conduct(FDelveCurrent{},V.Centre+FVector(0,-568,0),268,23);
        Expect(V.Currents.IsEmpty(),TEXT("a pier blocks the connection from outside the channel"));
        Setup("bow");
        H.Feet=V.Centre+FVector(-510,Lane(1),0);
        D.Spawn("sentinel",0,Lane(1),4);D.Spawn("sentinel",201,Lane(1),4);
        D.Spawn("sentinel",584,Lane(1),4);
        Expect(D.Request("spark"),TEXT("aim a bolt down a channel"));
        D.Contact();D.Arrows(.36f);
        Expect(V.Combo==2&&V.Currents.Num()==1&&Events("arc")==0,TEXT("wet direct and chained victims"));
        Flow(.42f);
        Expect(V.Combo==3&&Events("arc")==1&&D.Foes[2].Body.HP<D.Foes[2].Body.Stats.HP,
            TEXT("current extends past the chain without repeating its hits"));
        D.End(EDelvePhase::Offer);
        Expect(V.Currents.IsEmpty(),TEXT("carry no charged ground into the next fight"));
        Setup("bow");D.Spawn("sentinel",200,0,4);D.Spawn("hound",200,Lane(1),4);
        D.Request("spark");D.Contact();D.Arrows(.21f);
        Expect(V.Combo==2&&V.Currents.IsEmpty(),TEXT("only a wet primary impact charges the water"));
    }
    Setup("emberblade");
    D.Spawn("ferryman",147,0,3);StartCut(false);
    Expect(D.Foes[0].Body.Effects.FindRef("burn")>0&&H.Mana==H.Stats.Mana-8,TEXT("fire on contact"));
    {
        auto& Burning=D.Foes[0];
        const float Health=Burning.Body.HP;
        for(int32 J=0;J<80;++J)D.Brain(Burning,FixedStep);
        Expect(Burning.Body.HP==Health,TEXT("fire leaves time before the first tick"));
        for(int32 J=0;J<4;++J)D.Brain(Burning,FixedStep);
        Expect(Burning.Body.HP<Health&&V.Combo==1,TEXT("fire tick does not inflate a combo"));
        for(int32 J=0;J<406;++J)D.Brain(Burning,FixedStep);
        const float After=Burning.Body.HP;
        for(int32 J=0;J<110;++J)D.Brain(Burning,FixedStep);
        Expect(After>0&&Burning.Body.HP==After&&Burning.Body.Effects.FindRef("burn")==0,
            TEXT("no smouldering after the last tick"));
    }
    // Spend the burn, including when the light used up the last mana.
    // One primary and one other body are already inside the sword arc.
    Setup("emberblade");
    D.Spawn("sentinel",144,0,2);
    D.Spawn("sentinel",136,-108,2);
    D.Spawn("archer",244,39,2);
    D.Spawn("archer",253,-79,2);
    D.Spawn("archer",332,55,2);
    H.Mana=8;V.Focus=1;StartCut(false);
    {
        auto& Lead=D.Foes[0];
        Expect(Lead.Heat()==5&&H.Mana==0&&Events("flare")==0,TEXT("five burn ticks from one enchantment"));
        H.Action=FYardAction{};
        D.Present();
        Expect(V.Enemies[0].Lit&&D.CanFlare(Lead),TEXT("a hot target offers a link at zero mana"));
        const float Reserve=H.Stamina;
        H.Stamina=0;
        Expect(!D.CanFlare(Lead),TEXT("flare still needs heavy stamina"));
        H.Stamina=Reserve;
        Lead.Body.HP=1;
        const int32 Score=V.Combo;
        const float SecondaryBurn=D.Foes[1].Body.Effects.FindRef("burn");
        StartCut(true);
        Expect(!Lead.Heat()&&Lead.Body.HP==0&&Events("flare")==1&&Events("cinder")==2&&
            V.Combo==Score+4&&H.Mana==0&&H.Stamina<Reserve,TEXT("one lethal release plus two cinders"));
        auto HurtAt=[&](int32 I){return D.Foes[I].Body.HP<D.Foes[I].Body.Stats.HP;};
        Expect(HurtAt(2)&&HurtAt(3)&&!HurtAt(4)&&D.Foes[2].Heat()==0&&D.Foes[3].Heat()==0&&
            D.Foes[1].Body.Effects.FindRef("burn")==SecondaryBurn,TEXT("closest two beyond the blade, no repeated fire"));
        int32 HeatGiven=0;
        for(const auto& Mark:V.Pulses)if(Mark.Kind=="flare")HeatGiven=FMath::RoundToInt(Mark.Amount);
        Expect(HeatGiven==20,TEXT("a fresh release spends only the stored heat"));
        // Renew seven steps before the next tick. A continuous estimate
        // would count a sixth tick on the same step that ends the burn.
        auto& Burnt=D.Foes[1];
        Burnt.Burn=.054f;
        Burnt.Body.Effects.Add("burn",4.01f);
        Expect(Burnt.Heat()==5,TEXT("the expiry step cannot pay out a sixth tick"));
        Burnt.Burn=.048f;
        Expect(Burnt.Heat()==6,TEXT("a real tick just before expiry still pays out"));
    }
    Setup("emberblade");
    H.Feet+=FVector(-249,520,0);
    D.Spawn("archer",-96,520,2);
    D.Spawn("archer",96,520,2); // 192 cm, but across a pillar
    D.Spawn("archer",-96,820,2); // last centimetre of reach
    D.Spawn("archer",-96,894,2);
    Expect(FDelveFoe::Cinder(195.f)==.8f&&FDelveFoe::Cinder(250.f)<.8f&&
        FDelveFoe::Cinder(250.f)>.5f&&FDelveFoe::Cinder(300.f)==.5f&&FDelveFoe::Cinder(301.f)==0.f,
        TEXT("cinders fade across the outer metre and end at three"));
    V.Focus=1;
    StartCut(false);H.Action=FYardAction{};
    {
        auto& Lead=D.Foes[0];
        const float Mana=H.Mana;
        const float Life=Lead.Body.Effects.FindRef("burn");
        Lead.Body.Effects.Add("burn",Lead.Burn-.001f);
        Expect(!Lead.Heat()&&!D.CanFlare(Lead),TEXT("no prompt after the last ember"));
        Lead.Body.Effects.Add("burn",Life);
        Lead.Info.Frozen=.75f;
        Expect(!D.CanFlare(Lead)&&D.CanShatter(Lead),TEXT("shatter wins on a frozen body"));
        Lead.Info.Frozen=0;
        StartCut(true);
        Expect(Events("flare")==1&&Events("cinder")==1&&H.Mana==Mana&&
            D.Foes[1].Body.HP==D.Foes[1].Body.Stats.HP&&D.Foes[2].Body.HP<D.Foes[2].Body.Stats.HP&&
            D.Foes[3].Body.HP==D.Foes[3].Body.Stats.HP,TEXT("cinders respect solid stone, range and mana"));
    }
    Setup("froststaff");
    D.Spawn("sentinel",174,0,1);D.Spawn("archer",195,115,3);
    {
        auto& Front=D.Foes[0];
        auto& Near=D.Foes[1];
        D.Warn(Front,"cut");
        D.Brain(Front,.21f);
        const float Held=Front.Body.Action.Progress;
        const auto Foot=Front.Body.Feet;
        Expect(D.Request("frost"),TEXT("hoarfrost available"));
        D.Contact();D.Arrows(.21f);
        Expect(Front.Info.Frozen>.89f&&Front.Info.Threat.IsNone()&&Events("ice")==1,
            TEXT("a direct shard stops the wind-up"));
        Expect(Near.Body.Effects.FindRef("frost")>0&&Near.Info.Frozen==0&&V.Combo==2,
            TEXT("splash chills but never locks"));
        H.Feet=Foot-FVector(30,0,0);Near.Body.Feet=Foot+FVector(36,0,0);
        D.Space();
        Expect(Front.Body.Feet==Foot&&FVector::Dist2D(H.Feet,Foot)>70&&
            FVector::Dist2D(Near.Body.Feet,Foot)>70,TEXT("frozen target stays planted through contact"));
        for(int32 J=0;J<98;++J)D.Brain(Front,FixedStep);
        Expect(Front.Body.Action.Progress==Held&&Events("swing")==0&&Front.Info.Frozen>0,
            TEXT("frozen pose never completes the pending swing"));
        for(int32 J=0;J<10;++J)D.Brain(Front,FixedStep);
        Expect(Front.Info.Frozen==0&&Events("thaw")==1&&Front.Body.Action.Kind=="idle"&&
            H.HP==H.Stats.HP&&Front.Recovery>.3f,TEXT("thaw discards a spent attack and grants a reprieve"));
        D.Hit(Front,"frost",2,1,0,V.Aim,false,EHit::Shard);
        Expect(Front.Info.Frozen==0&&Events("ice")==1,TEXT("no immediate re-freeze"));
        for(int32 J=0;J<281;++J)D.Brain(Front,FixedStep);
        D.Hit(Front,"frost",2,1,0,V.Aim,false,EHit::Shard);
        Expect(Front.Info.Frozen>0&&Events("ice")==2,TEXT("frost immunity expires"));
    }
    Setup("froststaff");D.Spawn("sentinel",149,0,1);
    {
        auto& Iron=D.Foes[0];
        D.Hit(Iron,"frost",2,1,0,V.Aim);
        Expect(Iron.Info.Frozen==0,TEXT("first staff tap chills"));
        D.Hit(Iron,"frost",2,1,0,V.Aim);
        Expect(Iron.Info.Frozen>0&&Events("ice")==1,TEXT("second staff tap locks a chilled enemy"));
        D.Hit(Iron,"frost",3,1,2,V.Aim);
        Expect(Iron.Info.Frozen>0&&Events("shatter")==0,TEXT("a tap leaves the follow-up window open"));
        H.Mana=35;
        StartCut(true);
        Expect(Iron.Info.Frozen==0&&Events("shatter")==1&&Events("crit")==1&&H.Mana==32,
            TEXT("a heavy shatters once and returns six mana after the staff cost"));
    }
    Setup("froststaff");D.Spawn("keeper",163,0,0,true);
    D.Hit(D.Foes[0],"frost",10,1,0,V.Aim,false,EHit::Shard);
    Expect(D.Foes[0].Info.Frozen==0&&D.Foes[0].Body.Effects.FindRef("frost")>0,
        TEXT("the Keeper can be slowed but never frozen"));
    Setup("froststaff");D.Spawn("hound",155,0,0);
    D.Hit(D.Foes[0],"frost",1,1,0,V.Aim,false,EHit::Shard);
    D.Hit(D.Foes[0],"cut",300,1,0,V.Aim);
    Expect(D.Foes[0].Info.Frozen==0&&D.Foes[0].Body.Action.Kind=="down"&&
        Events("shatter")==0&&Events("thaw")==1&&Events("kill")==1,
        TEXT("ordinary defeat releases the held pose without a shatter reward"));
    Setup("froststaff");D.Spawn("sentinel",161,0,1);
    {
        auto& Front=D.Foes[0];
        Front.Body.Effects.Add("frost",3.f);
        FDelveInput Tap;Tap.Pointer=true;Tap.Cursor=Front.Body.Feet;
        Tap.Ray=-FVector::UpVector;Tap.Press="light";
        D.Play(Tap,FixedStep);
        Tap.Press=NAME_None;
        for(int32 J=0;J<65&&!H.Action.Fired;++J)D.Play(Tap,FixedStep);
        Expect(Front.Info.Frozen>0&&V.Enemies[0].Primed&&D.Pilot(false).Press=="heavy",
            TEXT("light contact opens the heavy prompt before recovery"));
        const float Full=Front.Info.Frozen,Reserve=H.Stamina;
        H.Stamina=1;
        Expect(!D.CanShatter(Front),TEXT("no shatter prompt without stamina"));
        H.Stamina=Reserve;Front.Info.Frozen=.29f;
        Expect(!D.CanShatter(Front),TEXT("hide shatter before a late wind-up"));
        Front.Info.Frozen=Full;
        Tap.Press="heavy";D.Play(Tap,FixedStep);Tap.Press=NAME_None;
        Expect(H.Action.Kind=="light"&&H.Action.Fired,TEXT("keep visible contact through hit stop"));
        for(int32 J=0;J<17;++J)D.Play(Tap,FixedStep);
        Expect(H.Action.Kind=="heavy"&&!H.Action.Fired&&!V.Enemies[0].Primed,
            TEXT("one buffered heavy cancels the light recovery"));
        for(int32 J=0;J<56;++J)D.Play(Tap,FixedStep);
        Expect(Events("shatter")==1&&Front.Info.Frozen==0&&Events("thaw")==0,
            TEXT("single press during hit stop lands a real shatter"));
    }
    Setup("sword");
    D.Spawn("keeper",170,0,0,true);
    auto& Keeper=D.Foes[0];
    D.Warn(Keeper,"storm");
    auto Mark=Keeper.Info.Target;
    H.Feet+=FVector(0,310,0);
    D.Resolve(Keeper);
    Expect(H.HP==H.Stats.HP&&Keeper.Info.Target==Mark&&Events("landing")==1,TEXT("step out of a locked storm"));
    Keeper.Body.HP=Keeper.Body.Stats.HP*.46f;
    D.Brain(Keeper,FixedStep);D.Brain(Keeper,FixedStep);
    Expect(Keeper.Body.AwakenedAt>=0&&Events("ring")==1,TEXT("guardian awakens once"));
    // The second toll keeps the first impact point. Only the annulus hits,
    // including a character whose footprint just touches the marked edge.
    Setup("sword");D.Spawn("keeper",170,0,0,true);
    auto& Bell=D.Foes[0];
    Bell.Body.AwakenedAt=0;
    D.Warn(Bell,"storm");
    const FVector Locked=Bell.Info.Target;
    H.Feet=Locked+FVector(-308,0,0);
    for(int32 I=0;I<170&&Bell.Info.Threat!="echo";++I)D.Brain(Bell,FixedStep);
    Expect(Bell.Info.Threat=="echo"&&Bell.Info.Target==Locked&&H.HP==H.Stats.HP&&
        Bell.Info.Inner>HeroSize&&Bell.Info.Reach>Bell.Info.Inner+2*HeroSize,
        TEXT("a missed awakened storm leaves one delayed echo at the original impact"));
    auto InRing=[&](double X){return InField(V.Centre,Bell.Info,Locked+FVector(X,0,0));};
    Expect(!InRing(0)&&!InRing(Bell.Info.Inner-HeroSize-1)&&InRing(Bell.Info.Inner-HeroSize)&&
        InRing(Bell.Info.Reach+HeroSize)&&!InRing(Bell.Info.Reach+HeroSize+1),
        TEXT("second toll respects both edges of the resident footprint"));
    FDelveEnemy Shade=Bell.Info;Shade.Target=Locked+FVector(-160,440,0);
    Expect(!InField(V.Centre,Shade,Locked+FVector(160,440,0))&&
        InField(V.Centre,Shade,Locked+FVector(-160,760,0)),TEXT("column casts a shadow in the echo"));
    H.Guarding=true;H.GuardWindow=.2f;
    for(int32 I=0;I<155;++I)D.Brain(Bell,FixedStep);
    Expect(Events("hit")==1&&Events("parry")==0&&Events("landing")==2&&
        Bell.Info.Threat.IsNone()&&Bell.EchoDelay<=0&&H.HP<H.Stats.HP,
        TEXT("an echo bypasses a shield and never repeats itself"));
    auto Second=[&](bool Parry)
    {
        Setup("sword");D.Spawn("keeper",149,0,0,true);
        auto& E=D.Foes[0];E.Body.AwakenedAt=0;
        D.Warn(E,"slam");
        H.Guarding=Parry;H.GuardWindow=.17f;H.GuardTime=.045f;
        if(!Parry)H.Feet=V.Centre+FVector(560,0,0);
        for(int32 I=0;I<117;++I)D.Brain(E,FixedStep);
    };
    Second(true);
    Expect(Events("parry")==1&&Events("tell")==1&&D.Foes[0].EchoDelay<=0&&
        D.Foes[0].Body.Action.Kind=="stagger",TEXT("a timed parry silences the second toll"));
    Second(false);
    Expect(D.Foes[0].Info.Threat=="echo"&&Events("tell")==2,TEXT("a missed slam still rings twice"));
    H.Feet=D.Foes[0].Info.Target+FVector(0,-309,0);
    D.Hit(D.Foes[0],"crush",37,1,220,V.Aim);
    for(int32 I=0;I<138;++I)D.Brain(D.Foes[0],FixedStep);
    Expect(Events("stagger")==1&&Events("break")==0&&Events("landing")==1&&H.HP==H.Stats.HP,
        TEXT("poise break cancels a pending ring"));
    Setup("axe");D.Spawn("sentinel",146,0,1);
    D.Foes[0].Body.Guarding=true;
    D.Hit(D.Foes[0],"cut",30,0,48,V.Aim);
    Expect(Events("break")==1&&Events("stagger")==0&&D.Foes[0].Body.Action.Kind=="stagger",
        TEXT("axe breaks a braced shield"));
    // The weapon, distance and facing are real. The sentinel holds guard
    // for the opening contact so the first blow lands on a full shield.
    for(FName Tool:{FName("axe"),FName("mace")})
    for(bool Brace:{false,true})
    {
        Setup(Tool);
        D.Spawn("sentinel",132,0,2);
        auto& Iron=D.Foes[0].Body;
        Iron.Guarding=Brace;
        if(!Brace)Iron.Poise=Iron.Stats.Poise-8;
        V.Focus=1;StartCut(true);
        const bool Split=Brace&&Tool=="axe";
        const float Pause=Iron.Action.Duration;
        const float NextLight=H.Action.Duration-H.Action.Contact+D.AttackTime(false,false)*.384f;
        Expect(Events("break")==int32(Brace)&&Events("stagger")==int32(!Brace)&&
            Iron.Action.Kind=="stagger"&&!Iron.Guarding&&Iron.HP>0,TEXT("a heavy hit on a braced or open sentinel"));
        Expect(Split?Pause>=NextLight+.11f&&Pause<=.94f:FMath::IsNearlyEqual(Pause,.56f),
            TEXT("only splitting a shield with the axe buys a longer opening"));
    }
    Setup("froststaff");D.Spawn("hound",166,0,1);
    D.Hit(D.Foes[0],"shock",22,1,65,V.Aim);
    Expect(Events("stagger")==1&&Events("break")==0&&D.Foes[0].Body.Action.Kind=="stagger",
        TEXT("an unguarded stagger cannot claim a shield break"));
    Second(false);
    H.Feet=V.Centre;
    const int32 Toll=FMath::CeilToInt(D.Foes[0].Body.Action.Contact/FixedStep);
    for(int32 I=0;I<Toll+3;++I)D.Brain(D.Foes[0],FixedStep);
    Expect(Events("landing")==2&&H.HP==H.Stats.HP,TEXT("stepping into the quiet centre avoids the toll"));
    D.Reset(EDelveMode::Passage,"sword");
    FDelveInput Go;Go.Go=true;D.Play(Go,1.f/60);
    const auto Treasure=[&]()
    {
        for(auto& E:D.Foes)if(E.Body.HP>0)D.Hit(E,"fire",2200.f,1,0,V.Aim);
        for(int32 I=0;I<7;++I)D.Play({},1.f/60);
    };
    const auto Walk=[&](double Y)
    {
        FDelveInput Click;
        Click.Pointer=true;Click.Cursor=V.Centre+FVector(945,Y,0);Click.Press="light";
        D.Play(Click,1.f/60);
        Click.Press=NAME_None;
        for(int32 I=0;I<420&&!V.Near;++I)D.Play(Click,1.f/60);
    };
    Treasure();
    Expect(V.Iron==1&&V.Phase==EDelvePhase::Offer&&Game.Shots.IsEmpty(),TEXT("first group offers a choice"));
    D.Play(Go,1.f/60);
    Expect(V.Phase==EDelvePhase::Offer&&V.Near==0,TEXT("no remote exit"));
    Walk(-320);
    Expect(V.Near==1,TEXT("walk to stairs"));
    D.Play(Go,1.f/60);
    Expect(V.Phase==EDelvePhase::Won&&V.Iron==1&&!V.Boss,TEXT("secure one iron"));
    D.Play(Go,1.f/60);
    Expect(V.Kills==0&&V.Iron==0&&V.Damage==0&&V.Flasks==2&&V.Alive==5,TEXT("retry cleanly"));
    Treasure();Walk(320);
    Expect(V.Near==2,TEXT("walk to bell"));
    H.HP=67;V.Flasks=1;
    // Inspect the transition itself, then advance the normal regeneration
    // clock. This fixture walked to the bell without taking a recent hit.
    D.Play(Go,0);
    Expect(V.Boss&&V.Alive==1&&V.Phase==EDelvePhase::Fight&&V.Iron==1&&H.HP==67&&V.Flasks==1,
        TEXT("risk iron without refreshing supplies"));
    D.Play({},1.f/60);
    Expect(H.HP>67.f&&H.HP<67.05f&&V.Flasks==1,TEXT("only passive regeneration after the bell"));
    Treasure();
    Expect(V.Iron==2&&V.Kills==6&&V.Phase==EDelvePhase::Won,TEXT("double the haul"));
    D.Play(Go,1.f/60);Treasure();Walk(320);D.Play(Go,1.f/60);
    D.Hurt(D.Foes.Last(),"crush",2000,true);
    for(int32 I=0;I<5;++I)D.Play({},1.f/60);
    Expect(V.Iron==0&&H.HP==0&&V.Phase==EDelvePhase::Fallen,TEXT("stake is lost on defeat"));

    Setup("sword");
    D.Spawn("archer",-385,0,2);
    FDelveInput Guard;Guard.Block=true;Guard.Pad=true;Guard.Stick=FVector::ForwardVector;
    D.Play(Guard,.066f);
    V.Evade=.38f;Guard.Press="dodge";
    D.Play(Guard,.034f);
    Expect(H.Guarding&&H.Action.Kind=="idle"&&D.Queue=="dodge",TEXT("failed roll keeps guard"));
    D.Launch(1,"bow",NAME_None,H.Feet+FVector(122,0,106),-FVector::ForwardVector,1250,48,10);
    D.Arrows(.12f);
    Expect(Events("parry")==1&&H.HP==H.Stats.HP,TEXT("arrow parry uses flight direction after archer moves"));
    Setup("sword");
    D.Spawn("sentinel",112,0,2);
    FDelveInput Mouse;Mouse.Pointer=true;Mouse.Cursor=D.Foes[0].Body.Feet;
    Mouse.Press="light";Mouse.Hold=true;
    D.Play(Mouse,1.f/30);
    Mouse.Press=NAME_None;Mouse.Hold=false;
    D.Play(Mouse,1.f/30);
    Expect(!D.Repeat&&!D.Follow&&D.Chase==INDEX_NONE,TEXT("release stops pursuit after swing starts"));
    Setup("sword");
    D.Spawn("sentinel",421,0,2);
    Mouse.Press="light";Mouse.Cursor=D.Foes[0].Body.Feet;
    D.Play(Mouse,1.f/30);Mouse.Press=NAME_None;D.Play(Mouse,1.f/30);
    Expect(D.Follow&&D.Queue=="light"&&H.Feet.X>V.Centre.X,TEXT("released tap still approaches foe"));
    Mouse.Move=FVector::RightVector;D.Play(Mouse,1.f/30);
    Expect(!D.Follow&&D.Queue.IsNone()&&H.Velocity.Y>0,TEXT("manual move cancels pending pursuit"));
    Setup("sword");
    D.Spawn("sentinel",130,0,4);
    FDelveInput Trigger;Trigger.Pad=Trigger.Plant=Trigger.Hold=true;Trigger.Press="light";
    D.Play(Trigger,1.f/30);Trigger.Press=NAME_None;
    for(int32 I=1;I<=24;++I)
    {
        Trigger.Block=I>=6&&I<=14;
        D.Play(Trigger,1.f/30);
    }
    Expect(Events("swing")>=2,TEXT("trigger held across block resumes striking"));
    // A landed light hit offers one intentional follow-up. Measure it on
    // the simulation clock so impact pauses cannot disguise a faster combo.
    for(int32 Rate:{30,60,144})
    for(int32 FollowUp=0;FollowUp<7;++FollowUp)
    {
        Setup("longsword");
        const bool Miss=FollowUp==2,Replace=FollowUp==6;
        D.Spawn("keeper",Miss?699:141,0,4,true);
        auto& Enemy=D.Foes[0];
        Action(Enemy.Body,"stagger",3.f,0,Enemy.Body.Facing());
        FDelveInput Tap;
        Tap.Pad=Tap.Plant=true;
        Tap.Stick=FVector::ForwardVector;
        Tap.Press="light";
        const float Cycle=D.AttackTime(false,false);
        const float Extra=(D.AttackTime(true,false)*.51f-Cycle*.384f);
        int32 Swings=0,After=INDEX_NONE;
        float FirstAt=-1,Interval=0;
        bool SecondHeavy=false;
        for(int32 Tick=0;Tick<Rate*2;++Tick)
        {
            if(Tick==After)Tap.Press="light";
            if(After>=0&&Tick==After+1)
            {
                if(FollowUp==1)Tap.Block=true;
                if(FollowUp==3)Tap.Press="dodge";
                if(FollowUp==4)D.Suspend();
                if(FollowUp==5){H.Poise=999;D.Hurt(Enemy,"crush",3,true);}
                if(Replace)Tap.Press="heavy";
            }
            const int32 Before=D.Serial;
            D.Play(Tap,1.f/Rate);
            Tap.Press=NAME_None;
            for(const auto& BeatEvent:V.Pulses)if(BeatEvent.Serial>Before&&!BeatEvent.Actor&&BeatEvent.Kind=="swing")
            {
                ++Swings;
                if(Swings==1){FirstAt=BeatEvent.Time;After=Tick+1;}
                else {Interval=BeatEvent.Time-FirstAt;SecondHeavy=BeatEvent.Amount>=2;}
            }
        }
        const bool Link=FollowUp==0||Replace;
        Expect(Link?Swings==2&&SecondHeavy==Replace&&
            FMath::Abs(Interval-Cycle-(Replace?Extra:0.f))<2*FixedStep:Swings==1,
            FString::Printf(TEXT("one contact tap or its cancel at %d Hz case %d swings %d interval %.3f"),
                Rate,FollowUp,Swings,Interval));
    }
    Setup("sword");
    D.Spawn("sentinel",125,0,3);
    {
        FDelveInput Both;Both.Plant=Both.Hold=Both.Block=Both.Pad=true;
        Both.Stick=FVector::ForwardVector;Both.Press="light";
        D.Play(Both,FixedStep);Both.Press=NAME_None;
        for(int32 I=0;I<9;++I)D.Play(Both,1.f/30);
        H.Stamina=1;
        D.Hurt(D.Foes[0],"crush",27,true);
        Expect(Events("break")==1&&D.Repeat,TEXT("guard breaks during a held strike"));
        for(int32 I=0;I<16;++I)D.Play(Both,1.f/30);
        Expect(H.Guarding&&H.Action.Kind=="idle"&&Events("swing")==0,
            TEXT("holding guard through a break suppresses trigger repeat"));
        Both.Block=false;
        D.Play(Both,1.f/30);
        Expect(!H.Guarding&&H.Action.Kind=="light",TEXT("release guard after a break resumes held trigger"));
    }
    for(bool Remain:{false,true})
    {
        Setup("sword");
        D.Spawn("sentinel",140,0,3);
        FDelveInput Riposte;Riposte.Pad=Riposte.Block=true;Riposte.Stick=FVector::ForwardVector;
        D.Play(Riposte,1.f/30);
        D.Hurt(D.Foes[0],"crush",27,true);
        Riposte.Press="heavy";D.Play(Riposte,FixedStep);Riposte.Press=NAME_None;
        Expect(V.Parry.Reply(H)==FDelveParry::EReply::Lower,TEXT("a guarded counter asks to lower the shield"));
        auto Next=V.Parry;
        Next.Source=3;
        Expect(Next.Reply(H)==FDelveParry::EReply::None,TEXT("an incoming blow keeps the warning"));
        if(Remain)for(int32 I=0;I<11;++I)D.Play(Riposte,1.f/30);
        Riposte.Block=false;D.Play(Riposte,.125f);
        Expect(V.Parry.Reply(H)==(Remain?FDelveParry::EReply::Strike:FDelveParry::EReply::None),
            Remain?TEXT("unused counter becomes available on release"):TEXT("spent counter loses the prompt"));
        Expect(Events("parry")==1&&(Remain?H.Action.Kind=="idle":
            H.Action.Kind=="heavy"&&D.Counter&&H.CounterTime==0),
            Remain?TEXT("a counter expires while the guard stays up"):TEXT("guard release spends one buffered counter"));
    }
    Setup("longbow");
    D.Spawn("hound",160,140,3);D.Spawn("archer",600,0,3);
    {
        FDelveInput StickAim;StickAim.Pad=true;StickAim.Stick=FVector::ForwardVector;StickAim.Press="heavy";
        D.Play(StickAim,FixedStep);
        Expect(V.Focus==2&&H.Action.Kind=="heavy"&&H.Action.Heading.X>.999,
            TEXT("a body under the aimed shaft outranks a nearby hound to one side"));
        StickAim.Press=NAME_None;
        D.Foes[1].Body.Feet=H.Feet+FVector(600,22,0);
        D.Listen(StickAim);D.Aim();
        Expect(V.Focus==2&&V.Aim.X>.99999,TEXT("an off-centre intersection preserves stick direction"));
        const auto Assist=D.Tune.Aim;
        D.Tune.Aim=100;
        D.Foes[1].Body.Feet=H.Feet+FVector(600,103,0);
        D.Aim();
        Expect(V.Focus==2&&V.Aim.Y>.15,TEXT("ranged assistance covers a narrow miss"));
        D.Tune.Aim=0;D.Aim();
        Expect(V.Focus==INDEX_NONE&&V.Aim.X>.99999,TEXT("zero assistance leaves a missed shot alone"));
        D.Tune.Aim=Assist;
        D.Foes[0].Body.HP=0;H.Feet=V.Centre+FVector(-260,440,0);
        D.Foes[1].Body.Feet=V.Centre+FVector(260,440,0);
        D.Aim();
        Expect(V.Focus==INDEX_NONE,TEXT("no stick target behind a pillar"));
    }
    Setup("crossbow");
    D.Spawn("archer",711,0,3);
    {
        FDelveInput Reload;
        H.Reload=true;
        D.Play(Reload,.125f);
        Expect(H.Action.Kind=="reload",TEXT("empty crossbow starts to wind"));
        Reload.Block=true;D.Play(Reload,FixedStep);
        Expect(H.Action.Kind=="idle"&&H.Guarding&&H.Reload,TEXT("guard interrupts winding without loading a bolt"));
        Reload.Block=false;D.Play(Reload,FixedStep);
        Expect(H.Action.Kind=="reload"&&H.Action.Elapsed==0&&H.Reload,TEXT("winding restarts on guard release"));
    }
    Setup("emberblade");
    D.Spawn("hound",142,0,4);Game.Clock=5;
    D.Hit(D.Foes[0],"fire",170,1,0,V.Aim,false,EHit::Burn);
    Expect(D.Foes[0].Body.LastHurt==Game.Clock&&D.Foes[0].Body.Action.Kind=="down",
        TEXT("fatal burn keeps defeat pose"));

    D.Reset(EDelveMode::Pack,"longsword");D.Play(Go,1.f/60);
    FDelveInput Assist;Assist.Help=true;D.Play(Assist,1.f/60);
    const float PauseTime=V.Clock;
    D.Play(Light,.09f);
    Expect(V.Help&&V.Clock==PauseTime&&H.Action.Kind=="idle",TEXT("help freezes the fight"));
    D.Play(Assist,1.f/60);
    D.Play(Light,.04f);D.Suspend();
    Expect(D.Queue.IsNone()&&!D.Repeat&&!D.Follow&&!D.Ground,TEXT("pause clears queued and held input"));
    for(int32 I=0;I<1600&&V.Phase==EDelvePhase::Fight;++I)D.Play({},1.f/30);
    Expect(V.Phase==EDelvePhase::Fallen&&V.Alive>0,TEXT("active opponents defeat an idle fighter"));

    // Identical held input must land the same attacks regardless of render rate.
    auto RateTest=[&](int32 Rate)
    {
        D.Reset(EDelveMode::Solo,"sword");
        D.Start();
        auto& Boss=D.Foes[0];Boss.Body.Feet=H.Feet+FVector(134,0,0);
        FDelveInput Held;Held.Pad=Held.Plant=Held.Hold=true;
        for(int32 I=0;I<Rate*4;++I)
        {
            Held.Press=I==0?FName("light"):NAME_None;
            D.Play(Held,1.f/Rate);
        }
        return FVector(V.Damage,H.HP,V.BestCombo);
    };
    const auto Reference=RateTest(30);
    Expect(Reference.X>0&&Reference.Z>1&&Reference.Equals(RateTest(60),.01)&&Reference.Equals(RateTest(144),.01),
        TEXT("fixed step 30, 60 and 144 Hz"));
    for(int32 I=0;I<3;++I)
    {
        const FVector Initial=Game.Eye;
        FDelveInput Switch;Switch.Camera=true;Switch.Wheel=1;
        D.Play(Switch,1.f/60);
        for(int32 J=0;J<28;++J)D.Play({},1.f/60,21.f/9.f);
        const FVector Axis=Game.View.Vector();
        Expect(!Game.Eye.ContainsNaN()&&FVector::Dist(Initial,Game.Eye)>50&&Axis.Z<-.5&&Axis.X>0&&
            Game.Lens>57&&Game.Lens<104&&Game.Eye.Z>V.Centre.Z+490,TEXT("camera inclination and zoom"));
    }
    // Abrupt retargeting at close range must not pan the whole room.
    for(int32 Rate:{30,60,144})
    {
        Setup("sword");D.Spawn("hound",123,0,3);D.Spawn("hound",-123,0,3);
        D.Camera=0;D.Pitch=54;D.Zoom=V.Zoom=.45f;
        const auto Feet=H.Feet;
        const float Dt=1.f/Rate;
        for(int32 I=0;I<Rate;++I)D.Viewpoint(Dt,16.f/9);
        const FVector Lead=D.Pivot;
        V.Aim=-FVector::ForwardVector;
        D.Viewpoint(Dt,16.f/9);
        Expect(FVector::Dist(Lead,D.Pivot)<6.&&D.LookAhead.Size2D()<27.&&H.Feet==Feet,
            TEXT("a turn in a pack starts smoothly without moving the resident"));
        for(int32 I=0;I<Rate;++I)D.Viewpoint(Dt,16.f/9);
        Expect(D.Pivot.X<Feet.X-24.&&D.Pivot.X>Feet.X-27.,TEXT("close framing settles behind a reversed aim"));
        D.Tune.TrackAction=0;
        for(int32 I=0;I<Rate;++I)D.Viewpoint(Dt,16.f/9);
        const auto Still=D.Pivot;
        V.Aim=FVector::ForwardVector;
        for(int32 I=0;I<Rate;++I)D.Viewpoint(Dt,16.f/9);
        Expect(D.LookAhead.IsNearlyZero()&&FVector::Dist(Still,D.Pivot)<.02&&FVector::Dist2D(Feet,D.Pivot)<.02,
            TEXT("player camera keeps aim independent of the room centre"));
        D.Tune.TrackAction=1;
    }
    // Isolate contact motion from normal tracking at a fixed viewpoint.
    {
        const int32 SavedShake=D.Tune.Shake;
        D.Tune.Shake=150;
        D.Reset(EDelveMode::Solo,"sword");D.Start();
        D.Foes[0].Body.Feet=H.Feet+FVector(126,0,0);
        V.Aim=FVector::ForwardVector;
        D.Viewpoint(0,16.f/9);
        const auto RestEye=Game.Eye;
        const auto StillView=Game.View;
        const auto HomePivot=D.Pivot;
        const auto CameraRay=(D.Foes[0].Body.Feet+FVector(0,0,118)-RestEye).GetSafeNormal();
        auto FloorAt=[&](FVector EyeAt)
        {
            return EyeAt+CameraRay*((V.Centre.Z-EyeAt.Z)/CameraRay.Z);
        };
        V.Pointer=true;D.Keys.Ray=CameraRay;D.Keys.Cursor=FloorAt(RestEye);
        const bool ReadyToHit=D.Request("heavy")&&Advance(H,H.Action.Contact);
        if(ReadyToHit)D.Contact();
        D.Viewpoint(0,16.f/9);
        const auto HeldEye=Game.Eye;
        D.Viewpoint(0,16.f/9);
        Expect(ReadyToHit&&V.Footwork.LeadPulse!=INDEX_NONE&&Game.Eye.Equals(HeldEye,.0001)&&
            !HeldEye.Equals(RestEye,.05),TEXT("one steady recoil during melee hit pause"));
        V.Clock=Game.Clock=.025f;
        D.Viewpoint(0,16.f/9);
        const auto PeakEye=Game.Eye;
        Expect(FVector::Dist(PeakEye,RestEye)>FVector::Dist(HeldEye,RestEye)&&
            FVector::Dist(PeakEye,RestEye)<=9.001&&FloorAt(PeakEye).Equals(D.Keys.Cursor,.001)&&
            D.Pick()==D.Foes[0].Info.Id&&Game.View.Equals(StillView)&&HomePivot.Equals(D.Pivot,.001),
            TEXT("melee pressure leaves the floor ray, defender, bearing and pivot in place"));
        D.Tune.Shake=0;D.Viewpoint(0,16.f/9);
        Expect(Game.Eye.Equals(RestEye,.001),TEXT("zero camera shake cancels a live contact"));
        V.Pointer=false;D.Tune.Shake=150;D.Viewpoint(0,16.f/9);
        Expect(FVector::DotProduct(RestEye-Game.Eye,StillView.Vector())>0.,
            TEXT("a melee contact opens the view for the controller"));
        D.Tune.TrackAction=0;D.Viewpoint(0,16.f/9);
        Expect(Game.Eye.Equals(RestEye,.001),TEXT("the Player camera stays steady on contact"));
        D.Tune.TrackAction=1;
        D.Foes[0].Info.Threat="storm";D.Viewpoint(0,16.f/9);
        Expect(Game.Eye.Equals(RestEye,.001),TEXT("a storm keeps its warning ring clear"));
        D.Foes[0].Info.Threat="echo";D.Viewpoint(0,16.f/9);
        Expect(Game.Eye.Equals(RestEye,.001),TEXT("an echo keeps its warning ring clear"));
        D.Foes[0].Info.Threat=NAME_None;
        V.Clock=Game.Clock=.15f;D.Viewpoint(0,16.f/9);
        Expect(Game.Eye.Equals(RestEye,.001),TEXT("the camera returns without a second kick"));
        const bool DidRoll=D.Request("dodge");
        D.Shake=9.f;D.Viewpoint(0,16.f/9);
        Expect(DidRoll&&Game.Eye.Equals(RestEye,.001)&&D.Shake==0.f,TEXT("a roll clears residual shake"));
        D.Tune.Shake=SavedShake;
    }
    // Project the two bodies, including the Keeper's crown. Check how
    // much vertical space is left for interface and floor markings.
    for(int32 Look:{1,2,3})
    for(float Aspect:{4.f/3,16.f/9,21.f/9})
    for(int32 Angle=0;Angle<3;++Angle)
    for(float AtZoom:{0.f,.45f,1.f})
    for(int32 Side:{-1,1})
    {
        D.Zoom=AtZoom;D.Tune.TrackAction=Look;
        D.Reset(EDelveMode::Solo,"bow");D.Start();D.Camera=Angle;
        if(Side<0)Swap(H.Feet,D.Foes[0].Body.Feet);
        for(int32 N=0;N<80;++N)D.Viewpoint(1.f/30,Aspect);
        const auto UpAxis=Game.View.RotateVector(FVector::UpVector);
        const auto Ahead=Game.View.Vector();
        auto Fits=[&](FVector Spot,double Low=.115,double High=.87)
        {
            const auto To=Spot-Game.Eye;
            const double Depth=FVector::DotProduct(To,Ahead);
            const double Tangent=FMath::Tan(FMath::DegreesToRadians(.5*Game.Lens));
            const double Y=.5-.5*Aspect*FVector::DotProduct(To,UpAxis)/(Depth*Tangent);
            const double X=.5+.5*FVector::DotProduct(To,Game.View.RotateVector(FVector::RightVector))/(Depth*Tangent);
            return Depth>0&&Y>Low&&Y<High&&X>.02&&X<.98;
        };
        const auto& Guardian=D.Foes[0];
        Expect(Fits(H.Feet)&&Fits(H.Feet+FVector(0,0,192))&&Fits(Guardian.Body.Feet)&&
            Fits(Guardian.Body.Feet+FVector(0,0,Guardian.Info.Height+26)),
            FString::Printf(TEXT("ranged duel clear of HUD pitch=%d aspect=%.2f zoom=%.2f side=%d view=%d"),
                Angle,Aspect,AtZoom,Side,Look));
        const auto Edge=H.Feet+FVector(-188.*Side,0.,0.);
        Expect(Fits(Edge,.02,.99),FString::Printf(TEXT("storm escape visible pitch=%d aspect=%.2f zoom=%.2f side=%d view=%d"),
            Angle,Aspect,AtZoom,Side,Look));
    }
    // With a diagonal at the far corner, the room stops following the
    // pair before the hero can. Check a close bind at both ends of the
    // room, including a turn to face away from the Keeper.
    for(int32 Look:{1,2,3})
    for(float Aspect:{4.f/3,16.f/9,21.f/9})
    for(int32 Angle=0;Angle<3;++Angle)
    for(int32 LongSide:{-1,1})
    for(int32 Wall:{-1,1})
    {
        D.Zoom=1.f;D.Tune.TrackAction=Look;
        D.Reset(EDelveMode::Solo,"sword");D.Start();D.Camera=Angle;
        H.Feet=V.Centre+FVector(1136.*LongSide,886.*Wall,0.);
        auto& Warden=D.Foes[0];
        Warden.Body.Feet=H.Feet-FVector(98.*LongSide,34.*Wall,0.);
        V.Aim=FVector(LongSide,Wall,0.).GetSafeNormal2D();
        for(int32 N=0;N<60;++N)D.Viewpoint(1.f/30,Aspect);
        const double HalfHeight=FMath::Tan(FMath::DegreesToRadians(.5*Game.Lens))/Aspect;
        auto BelowBanner=[&](FVector At,double Height)
        {
            for(double HeightAt:{0.,Height})
            {
                const auto VPos=Game.View.UnrotateVector(At+FVector(0,0,HeightAt)-Game.Eye);
                if(VPos.X<=0.)return false;
                const double Y=.5-.5*VPos.Z/(HalfHeight*VPos.X);
                if(Y<.13||Y>.86)return false;
            }
            return true;
        };
        // A ray through the chest has a different floor intersection
        // at each bearing. It must still identify the same defender.
        const auto Ray=(Warden.Body.Feet+FVector(0,0,118)-Game.Eye).GetSafeNormal();
        D.Keys.Ray=Ray;V.Pointer=true;
        D.Keys.Cursor=Game.Eye+Ray*((V.Centre.Z-Game.Eye.Z)/Ray.Z);
        Expect(BelowBanner(H.Feet,192)&&BelowBanner(Warden.Body.Feet,Warden.Info.Height+26)&&
            D.Pick()==Warden.Info.Id,
            FString::Printf(TEXT("corner shield, crown and click pitch=%d aspect=%.2f xy=%d,%d view=%d"),
                Angle,Aspect,LongSide,Wall,Look));
    }
    // The shallow diagonal used to crop a playable escape behind the
    // resident at this end of the aisle. Check both storm diameters,
    // including the larger one available to the awakened Keeper.
    for(int32 Look:{1,2,3})
    for(float Aspect:{4.f/3,16.f/9,21.f/9})
    for(int32 Angle=0;Angle<3;++Angle)
    for(double Side:{-1.,1.})
    for(double Distance:{188.,224.})
    {
        D.Zoom=1.f;D.Tune.TrackAction=Look;
        D.Reset(EDelveMode::Solo,"sword");D.Start();D.Camera=Angle;
        H.Feet=V.Centre+FVector(-690.,850.*Side,0.);
        D.Foes[0].Body.Feet=H.Feet+FVector(Distance>200.?335.:385.,0.,0.);
        V.Aim=FVector::ForwardVector;
        for(int32 N=0;N<60;++N)D.Viewpoint(1.f/30,Aspect);
        const auto FarEdge=Game.View.UnrotateVector(H.Feet+FVector(-Distance,0.,2.)-Game.Eye);
        const double Width=FarEdge.X*FMath::Tan(FMath::DegreesToRadians(.5*Game.Lens));
        Expect(Width>0.&&FMath::Abs(FarEdge.Z)*Aspect<.96*Width&&FMath::Abs(FarEdge.Y)<.96*Width,
            FString::Printf(TEXT("aisle escape pitch=%d aspect=%.2f side=%.0f reach=%.0f view=%d"),
                Angle,Aspect,Side,Distance,Look));
    }
    // Follow a charged longbow without losing the player or the far
    // contact. Test both ends of the line as the camera eases into place.
    for(int32 Look:{1,2,3})
    for(float Aspect:{4.f/3,16.f/9,21.f/9})
    for(int32 Angle=0;Angle<3;++Angle)
    for(float AtZoom:{0.f,.45f,1.f})
    for(int32 Side:{-1,1})
    {
        D.Zoom=AtZoom;D.Camera=Angle;D.Tune.TrackAction=Look;
        Setup("longbow");
        const double Range=AtZoom==1.f?810.:1080.;
        const double Half=Side*Range*.5;
        H.Feet=V.Centre-FVector(Half,0,0);
        D.Spawn("archer",Half,0,3);
        auto& FarArcher=D.Foes[0].Body;
        Action(FarArcher,"stagger",3.f,0,FarArcher.Facing());
        FDelveInput Hold;
        Hold.Pad=true;Hold.Stick=FVector(Side,0,0);
        V.Aim=Hold.Stick;
        for(int32 N=0;N<50;++N)D.Viewpoint(1.f/30,Aspect);
        double LowHero=1,HighHero=0,LowTarget=1,HighTarget=0;
        auto Visible=[&](FVector Base)
        {
            for(double Top:{0.,210.})
            {
                const auto To=Base+FVector(0,0,Top)-Game.Eye;
                const double Depth=FVector::DotProduct(To,Game.View.Vector());
                const double Up=FVector::DotProduct(To,Game.View.RotateVector(FVector::UpVector));
                const double Y=.5-.5*Aspect*Up/(Depth*FMath::Tan(FMath::DegreesToRadians(.5*Game.Lens)));
                if(Base.Equals(H.Feet)){LowHero=FMath::Min(LowHero,Y);HighHero=FMath::Max(HighHero,Y);}
                else {LowTarget=FMath::Min(LowTarget,Y);HighTarget=FMath::Max(HighTarget,Y);}
                const double X=.5+.5*FVector::DotProduct(To,Game.View.RotateVector(FVector::RightVector))/
                    (Depth*FMath::Tan(FMath::DegreesToRadians(.5*Game.Lens)));
                if(Depth<=0||Y<.08||Y>.875||X<.04||X>.96)return false;
            }
            return true;
        };
        Hold.Press="heavy";Hold.HeavyHeld=true;
        bool InFrame=true;
        for(int32 N=0;N<30;++N)
        {
            D.Play(Hold,1.f/30,Aspect);
            Hold.Press=NAME_None;
            InFrame&=Visible(H.Feet);
        }
        const bool Charged=Visible(FarArcher.Feet)&&H.Draw==1.f;
        Hold.HeavyHeld=false;
        for(int32 N=0;N<20&&!V.Combo;++N)
        {
            D.Play(Hold,1.f/30,Aspect);
            InFrame&=Visible(H.Feet)&&Visible(FarArcher.Feet);
        }
        Expect(Charged&&InFrame&&V.Combo==1,
            FString::Printf(TEXT("held longbow %d/%.2f/%.2f/%d view=%d hero=%.3f..%.3f target=%.3f..%.3f charge=%d hits=%d phase=%d"),
                Angle,Aspect,AtZoom,Side,Look,LowHero,HighHero,LowTarget,HighTarget,int32(Charged),V.Combo,int32(V.Phase)));
    }
    D.Camera=0;D.Zoom=.45f;
    Setup("longbow");D.Spawn("archer",608,0,.61f);
    D.Tune.TrackAction=0;
    {
        auto Hold=Raise();
        for(int32 I=0;I<30;++I)D.Play(Hold,1.f/30);
        Expect(!V.Sights.IsEmpty()&&D.SightAge==0&&D.FrameLift==0&&
            FVector::Dist2D(D.Pivot,H.Feet)<89,TEXT("player camera keeps the sight without tracking the lane"));
    }
    D.Tune.TrackAction=1;
    // Play the same simple policy with every kit. Record incomplete or
    // lost runs too. A policy's win rate is a balance diagnostic.
    int32 Runs=0,Won=0;
    // Feed the same policy older information by holding its inputs in a
    // FIFO. One sample is one 30 Hz frame, including impact pauses. This
    // probes forgiveness, not the speed of the hardware or a human player.
    for(int32 Delay:{0,4,8})
    for(auto Mode:{EDelveMode::Passage,EDelveMode::Pack,EDelveMode::Solo})
    for(auto Weapon:Weapons)
    {
        D.Reset(Mode,Weapon);D.Play(Go,1.f/30);
        bool Bounded=true;
        FDelveOrders Controller;
        Controller.Pending.SetNum(Delay);
        float Loss=0;
        int32 Contacts=0,Last=0,Swings=0,Spells=0,Parries=0;
        int32 Frames=0,Pressured=0,MaxClose=0,Consecutive=0,Longest=0,Pairs=0;
        int32 LastDamage=INDEX_NONE;
        for(int32 I=0;I<1350&&V.Phase!=EDelvePhase::Won&&V.Phase!=EDelvePhase::Fallen;++I)
        {
            D.Play(Controller.Submit(D.Pilot(false)),1.f/30);
            auto Safe=[&](const FYardFighter& Body,float Radius)
            {
                const auto P=DelveGround::Constrain(V.Centre,Body.Feet,Radius);
                return Body.Feet.Equals(P,.02)&&Body.HP>=0&&Body.HP<=Body.Stats.HP&&
                    Body.Stamina>=0&&Body.Mana>=0&&Body.Stamina<=Body.Stats.Stamina&&Body.Mana<=Body.Stats.Mana;
            };
            Bounded&=Safe(H,HeroSize);
            int32 Nearby=0;
            for(const auto& E:D.Foes)
            {
                Bounded&=Safe(E.Body,E.Info.Radius);
                if(E.Body.HP>0&&FVector::DistSquared2D(H.Feet,E.Body.Feet)<135.*135.)++Nearby;
            }
            // Count actual controller frames including hit pause, excluding
            // time at the bell. This is crowding, not a pixel visibility test.
            if(V.Phase==EDelvePhase::Fight)
            {
                ++Frames;
                MaxClose=FMath::Max(MaxClose,Nearby);
                Consecutive=Nearby>=3?Consecutive+1:0;
                Pressured+=Nearby>=3;
                Longest=FMath::Max(Longest,Consecutive);
            }
            else Consecutive=0;
            for(const auto& P:V.Pulses)if(P.Serial>Last)
            {
                Last=P.Serial;
                if(P.Kind=="flare")
                {
                    // Sample the first two additional lines of fire after
                    // the step. Exclude direct victims, including the ones
                    // the sweep killed, and keep each cinder victim once.
                    TArray<float,TInlineAllocator<8>> Clear;
                    int32 Spread=0;
                    for(const auto& E:D.Foes)
                    {
                        bool Blade=false,Spark=false;
                        for(const auto& Q:V.Pulses)
                        {
                            if(Q.Time!=P.Time||Q.Target!=E.Info.Id||Q.Actor)continue;
                            if(Q.Serial<P.Serial&&(Q.Kind=="hit"||Q.Kind=="crit"||Q.Kind=="guard"))Blade=true;
                            if(Q.Serial>P.Serial&&Q.Kind=="cinder")Spark=true;
                        }
                        Spread+=Spark;
                        Bounded&=!(Blade&&Spark);
                        if(!Blade&&(E.Body.HP>0||Spark)&&DelveGround::Clear(V.Centre,P.At,E.Body.Feet,6))
                            Clear.Add(float(FVector::Dist2D(P.At,E.Body.Feet)));
                    }
                    Clear.Sort();
                    Bounded&=Spread<=2;
                    Report+=FString::Printf(TEXT("flare mode=%d delay=%d step=%d fuel=%.0f spread=%d near=%.0f next=%.0f\n"),
                        int32(Mode),Delay,I,P.Amount,Spread,Clear.Num()?Clear[0]:-1.f,Clear.Num()>1?Clear[1]:-1.f);
                }
                Contacts+=!P.Actor&&(P.Kind=="hit"||P.Kind=="crit"||P.Kind=="guard");
                Swings+=!P.Actor&&(P.Kind=="swing"||P.Kind=="shot");
                Spells+=!P.Actor&&P.Kind=="cast";
                Parries+=P.Kind=="parry";
                if(P.Actor&&!P.Target&&(P.Kind=="hit"||P.Kind=="guard"))
                {
                    Loss+=P.Amount;
                    Pairs+=LastDamage!=INDEX_NONE&&I-LastDamage<=6;
                    LastDamage=I;
                }
            }
        }
        const auto Id=Weapon.ToString();
        const auto Trial=FString::Printf(TEXT("mode=%d weapon=%s"),int32(Mode),*Id);
        if(!Delay){++Runs;Won+=V.Phase==EDelvePhase::Won;}
        Expect(Bounded&&V.Damage>0&&Contacts&&Swings&&V.Kills+V.Alive==D.Foes.Num(),
            FString::Printf(TEXT("%s delay=%d"),*Trial,Delay));
        Report+=FString::Printf(TEXT("vault %s %s phase=%d hp=%.0f time=%.2f damage=%.0f hits=%d kills=%d chain=%d parries=%d attacks=%d casts=%d frames=%d taken=%.0f ")
            TEXT("combat=%d packed=%d streak=%d peak=%d pairs=%d\n"),
            Delay?TEXT("delayed"):TEXT("run"),*Trial,int32(V.Phase),H.HP,V.Elapsed,V.Damage,
            Contacts,V.Kills,V.BestCombo,Parries,Swings,Spells,Delay,Loss,Frames,Pressured,Longest,MaxClose,Pairs);
    }
    Report+=FString::Printf(TEXT("Bell Vault checks=%d pass=%d live=%d won=%d\n"),Count,int32(Pass),Runs,Won);
    return Pass;
}

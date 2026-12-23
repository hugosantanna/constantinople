#include "Delve.h"
#include "DelveHall.h"
#include "DelveHUD.h"
#include "CryptMap.h"
#include "DelveMarks.h"
#include "DelveSound.h"
#include "DelveFX.h"
#include "YardCreature.h"
#include "YardForge.h"
#include "YardArms.h"
#include "YardAudio.h"
#include "Passers.h"
#include "DistrictMode.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/App.h"
#include "Camera/CameraTypes.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/StrongObjectPtr.h"

struct FDelveStage
{
    FDelveHall Hall;
    FDelveSound Sound;
    FDelveFX FX;
    DelveMarks::FHistory Marks;
    TArray<FYardCreature> Creatures;
    TArray<FDelveJoints> Joints;
    TMap<FName,FVector> Sockets;
    bool Failed=false;
    TArray<TWeakObjectPtr<UDirectionalLightComponent>> Outside;
    TStrongObjectPtr<UMaterialInstanceDynamic> Silhouette;

    static FCritterStop Meet(FYard& Game,FDelveView& View,const FDelveFoe& Enemy)
    {
        const auto& F=Enemy.Body;
        if(!Game.Arms||F.Creature=="archer"||F.HP<=0)return {};
        const auto& H=Game.Fighters[0];
        const auto& A=F.Action;
        FDelvePulse* Hit=nullptr;
        for(int32 Index=View.Pulses.Num()-1;Index>=0;--Index)
        {
            auto& P=View.Pulses[Index];
            if(View.Clock-P.Time>.24f)break;
            if(P.Actor==Enemy.Info.Id&&P.Caught()){Hit=&P;break;}
        }
        if(!Hit&&(!H.Guarding||A.Fired||A.Contact-A.Elapsed>.19f||
            Enemy.Info.Threat.IsNone()||FVector::DotProduct(H.Facing(),F.Feet-H.Feet)<=0.))return {};
        const auto Stroke=Hit?Hit->InterruptedStroke:A.Kind;
        if(Stroke!="heavy"&&Stroke!="light")return {};
        const auto Local=[&]()
        {
            const auto Mark=!H.Shield().IsNone()?Game.Arms->Socket(0,"shield"):
                FMath::Lerp(Game.Arms->Socket(0,"haft"),Game.Arms->Socket(0,"tip"),.22);
            return FRotator(0,F.Yaw,0).UnrotateVector(Mark-F.Feet);
        };
        // Freeze the target in the attacker's frame on contact. Its centre
        // of mass can retreat while the resident starts a different action.
        const auto At=Hit&&Hit->StopLocal.IsSet()?Hit->StopLocal.GetValue():Local();
        if(At.ContainsNaN()||At.X<24||At.X>217||FMath::Abs(At.Y)>76||At.Z<73||At.Z>190)return {};
        if(Hit)Hit->StopLocal=At;
        return {Stroke,At,Hit?View.Clock-Hit->Time:A.Elapsed-A.Contact,Hit&&Hit->Kind=="parry"};
    }

    void Shelter(UWorld* World)
    {
        // The camera looks through the missing ceiling. Sun and moon
        // otherwise project roofs and street furniture onto the floor.
        auto Cover=[&](UDirectionalLightComponent* Source)
        {
            if(!Source||!Source->IsVisible())return;
            Outside.Emplace(Source);
            Source->SetVisibility(false);
        };
        for(TActorIterator<ADirectionalLight> It(World);It;++It)
            Cover(::Cast<UDirectionalLightComponent>(It->GetLightComponent()));
        if(auto* Mode=World->GetAuthGameMode<ADistrictMode>())Cover(Mode->Celestial.Lunar.Get());
    }
};

FCritterReaction FDelve::Receive(const FDelveFoe& E)
{
    const auto& F=E.Body;
    const auto& A=F.Action;
    if(F.HP<=0||F.Guarding||E.Info.Frozen>0||A.Kind=="stagger"||V.Clock-F.LastHurt>.32f)return {};
    for(int32 I=V.Pulses.Num()-1;I>=0;--I)
    {
        auto& P=V.Pulses[I];
        if(P.Time<F.LastHurt)break;
        if(P.Target!=E.Info.Id||P.MeleeLoad<=0.f)continue;
        // Preserve the first displayed contact and every held copy.
        if(P.FirstShown<0.f)P.FirstShown=V.Clock;
        const double Age=V.Clock-P.Time,FirstFrame=P.FirstShown-P.Time;
        if(Age<=FirstFrame||FirstFrame>.12)return {};
        const double Peak=E.Info.Boss?.119:F.Creature=="hound"?.07:.093;
        const double Top=FMath::Max(Peak,FirstFrame+.055);
        const double Settle=FMath::Min(.32,Top+.139+.05*P.MeleeLoad);
        double Load=P.MeleeLoad*FMath::SmoothStep(FirstFrame,Top,Age)*(1.-FMath::SmoothStep(Top,Settle,Age));
        // Yield to the enemy's own contact, including a loaded bow.
        if(A.Contact>0)
        {
            const double Until=A.Contact-A.Elapsed;
            Load*=FMath::SmoothStep(.1,.285,FMath::Abs(Until));
            if(Until>0.)Load*=1.-.43*FMath::SmoothStep(0.,.088,double(A.Elapsed));
        }
        const FVector Local=FRotator(0.,F.Yaw,0.).UnrotateVector(P.Direction);
        return {float(Local.X*Load),float(Local.Y*Load)};
    }
    return {};
}

void FDelve::Input(APlayerController& PC,FDelveInput& Frame)
{
    auto Held=[&](FKey K){return PC.IsInputKeyDown(K);};
    auto Press=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    auto Axis=[&](FKey Y,FKey X)
    {
        FVector Stick(PC.GetInputAnalogKeyState(Y),PC.GetInputAnalogKeyState(X),0);
        const double Extent=Stick.Size2D();
        return Extent<.21?FVector::ZeroVector:Stick.GetSafeNormal2D()*FMath::Min(1.,(Extent-.21)/.79);
    };
    Frame.Move=Axis(EKeys::Gamepad_LeftY,EKeys::Gamepad_LeftX);
    Frame.Stick=Axis(EKeys::Gamepad_RightY,EKeys::Gamepad_RightX);
    if(!Frame.Move.IsNearlyZero()||!Frame.Stick.IsNearlyZero())G.UsingPad=true;
    for(const FKey& Key:{EKeys::Gamepad_FaceButton_Top,EKeys::Gamepad_FaceButton_Bottom,EKeys::Gamepad_FaceButton_Left,
        EKeys::Gamepad_LeftTrigger,EKeys::Gamepad_RightTrigger,EKeys::Gamepad_LeftShoulder,EKeys::Gamepad_RightShoulder,
        EKeys::Gamepad_RightThumbstick,EKeys::Gamepad_Special_Left,EKeys::Gamepad_DPad_Left,EKeys::Gamepad_DPad_Up,
        EKeys::Gamepad_DPad_Right,EKeys::Gamepad_DPad_Down})
        if(Press(Key))G.UsingPad=true;
    const FVector Keyboard(int32(Held(EKeys::W))-int32(Held(EKeys::S)),int32(Held(EKeys::D))-int32(Held(EKeys::A)),0);
    if(!Keyboard.IsNearlyZero()){G.UsingPad=false;Frame.Move=Keyboard.GetSafeNormal2D();}
    Frame.FromView(Tune.Bearing());
    for(const FKey& Key:{EKeys::LeftMouseButton,EKeys::RightMouseButton,EKeys::SpaceBar,EKeys::Q,EKeys::R,
        EKeys::One,EKeys::Two,EKeys::Three,EKeys::F,EKeys::Enter,EKeys::Left,EKeys::Right,EKeys::Tab,
        EKeys::F1,EKeys::P,EKeys::C,EKeys::M,EKeys::MouseScrollUp,EKeys::MouseScrollDown})
        if(Press(Key))G.UsingPad=false;
    float X=0,Y=0;
    const bool HasMouse=PC.GetMousePosition(X,Y);
    if(HasMouse)
    {
        const FVector2D Pixel(X,Y);
        if(LastPixel.X>=0&&FVector2D::DistSquared(LastPixel,Pixel)>9)G.UsingPad=false;
        LastPixel=Pixel;
        FVector RayStart;
        if(PC.DeprojectScreenPositionToWorld(X,Y,RayStart,Frame.Ray)&&Frame.Ray.Z<-.025)
        {
            Frame.Cursor=RayStart+Frame.Ray*((V.Centre.Z-RayStart.Z)/Frame.Ray.Z);
            Frame.Pointer=true;
        }
    }
    Frame.Pad=G.UsingPad;
    Frame.Wheel=int32(Press(EKeys::MouseScrollUp))-int32(Press(EKeys::MouseScrollDown));
    Frame.Adjust=Press(EKeys::F2)||Press(EKeys::Gamepad_LeftThumbstick);
    if(Frame.Adjust){Frame.Pad=G.UsingPad=Press(EKeys::Gamepad_LeftThumbstick);return;}
    int32 Width=0,Height=0;
    PC.GetViewportSize(Width,Height);
    V.Hover=NAME_None;
    if(Tune.Open)
    {
        if(Press(EKeys::Up)||Press(EKeys::Down))Frame.Pad=G.UsingPad=false;
        Frame.Row=int32(Press(EKeys::Down)||Press(EKeys::Gamepad_DPad_Down))-
            int32(Press(EKeys::Up)||Press(EKeys::Gamepad_DPad_Up));
        Frame.Nudge=int32(Press(EKeys::Right)||Press(EKeys::Gamepad_DPad_Right))-
            int32(Press(EKeys::Left)||Press(EKeys::Gamepad_DPad_Left))+Frame.Wheel;
        Frame.Default=Press(EKeys::R)||Press(EKeys::Gamepad_FaceButton_Left);
        Frame.Adjust=Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Right);
        if(HasMouse&&!Frame.Pad)
        {
            const bool Click=Press(EKeys::LeftMouseButton);
            const auto Point=Tune.Pick(Width,Height,X,Y);
            if(Click||Frame.Wheel)
            {
                if(Click)MouseCaptured=true;
                if(Point.Row==FDelveTuning::Done)Frame.Adjust=Click;
                else if(Point.Row==FDelveTuning::Reset)Frame.Default=Click;
                else if(Point.Row>=0){Frame.PickRow=Point.Row;if(Click)Frame.Nudge=Point.Side;}
            }
        }
        if(Press(EKeys::P))G.Portuguese=!G.Portuguese;
        return;
    }
    if(!Held(EKeys::LeftMouseButton))MouseCaptured=false;
    if(RouteOpen)
    {
        Frame.Mode=Press(EKeys::Tab)||Press(EKeys::Gamepad_DPad_Down)||Press(EKeys::Gamepad_FaceButton_Right)?1:0;
        Frame.Help=Press(EKeys::F1)||Press(EKeys::Gamepad_Special_Left);
        Frame.Hold=Held(EKeys::LeftMouseButton)||Held(EKeys::Gamepad_RightTrigger);
        Frame.HeavyHeld=Held(EKeys::RightMouseButton)||Held(EKeys::Gamepad_RightShoulder);
        Frame.Block=Held(EKeys::Q)||Held(EKeys::Gamepad_LeftTrigger);
        if(Press(EKeys::P))G.Portuguese=!G.Portuguese;
        return;
    }
    if(HasMouse&&!Frame.Pad)V.Hover=DelveHUD::Pick(V,Width,Height,X,Y);
    Frame.Camera=Press(EKeys::C)||Press(EKeys::Gamepad_RightThumbstick);
    Frame.Help=Press(EKeys::F1)||Press(EKeys::Gamepad_Special_Left);
    Frame.Go=Press(EKeys::F)||Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Top);
    Frame.Weapon=int32(Press(EKeys::Right)||Press(EKeys::Gamepad_RightShoulder))-
        int32(Press(EKeys::Left)||Press(EKeys::Gamepad_LeftShoulder));
    Frame.Mode=Press(EKeys::Tab)||Press(EKeys::Gamepad_DPad_Down)?1:0;
    Frame.Hold=Held(EKeys::LeftMouseButton)||Held(EKeys::Gamepad_RightTrigger);
    Frame.HeavyHeld=Held(EKeys::RightMouseButton)||Held(EKeys::Gamepad_RightShoulder);
    Frame.Block=Held(EKeys::Q)||Held(EKeys::Gamepad_LeftTrigger);
    Frame.GuardPressed=Press(EKeys::Q)||Press(EKeys::Gamepad_LeftTrigger);
    Frame.Plant=Held(EKeys::LeftShift)||Held(EKeys::RightShift)||(V.Expedition&&Held(EKeys::Gamepad_LeftShoulder));
    const auto& H=G.Fighters[0];
    if(Press(EKeys::SpaceBar)||Press(EKeys::Gamepad_FaceButton_Bottom))Frame.Press="dodge";
    else if(Press(EKeys::R)||Press(EKeys::Gamepad_FaceButton_Left))Frame.Press="red";
    else if(Press(EKeys::One)||Press(EKeys::Gamepad_DPad_Left))Frame.Press=H.Spells[0];
    else if(Press(EKeys::Two)||Press(EKeys::Gamepad_DPad_Up))Frame.Press=H.Spells[1];
    else if(Press(EKeys::Three)||Press(EKeys::Gamepad_DPad_Right))Frame.Press=H.Spells[2];
    else if(Press(EKeys::RightMouseButton)||Press(EKeys::Gamepad_RightShoulder))Frame.Press="heavy";
    else if(Press(EKeys::LeftMouseButton)||Press(EKeys::Gamepad_RightTrigger))Frame.Press="light";
    if(Press(EKeys::LeftMouseButton)&&!V.Hover.IsNone())
    {
        MouseCaptured=true;
        const auto Key=V.Hover;
        Frame.Press=NAME_None;
        if(Key=="previous")Frame.Weapon=-1;
        else if(Key=="next")Frame.Weapon=1;
        else if(Key=="mode")Frame.Mode=1;
        else if(Key=="go")Frame.Go=true;
        else if(Key=="help")Frame.Help=true;
        else if(Key=="lang")G.Portuguese=!G.Portuguese;
        else if(Key=="city"&&CheckWithdrawal())G.Leave();
        else if(Key=="red")Frame.Press="red";
        else if(Key=="slot1"||Key=="slot2"||Key=="slot3")
            Frame.Press=H.Spells[Key=="slot1"?0:Key=="slot2"?1:2];
    }
    if(MouseCaptured||(!Frame.Hold&&V.Phase==EDelvePhase::Fight&&!V.Hover.IsNone()))
    {
        // Preserve the target while the pointer travels across the bar,
        // before the press. A drag that began on the floor stays a drag.
        Frame.Hold=false;
        Frame.Pointer=false;Frame.KeepAim=true;
    }
    if(Press(EKeys::P))G.Portuguese=!G.Portuguese;
    if(Press(EKeys::M))
    {
        G.Sound=!G.Sound;
        if(!G.Sound&&G.Audio)G.Audio->Release();
    }
}

void FDelve::Tick(APlayerController& PC,float Dt,float Aspect)
{
    if(!G.TestOnly&&!FApp::HasFocus())
    {
        if(!Stalled)
        {
            Suspend();Stalled=true;
            if(G.Audio)G.Audio->Release();
            if(V.Phase==EDelvePhase::Fight&&!RouteOpen&&!Tune.Open)V.Help=true;
        }
        return;
    }
    Stalled=false;
    Withdraw=FMath::Max(0.f,Withdraw-Dt);
    if(PC.WasInputKeyJustPressed(EKeys::B)||PC.WasInputKeyJustPressed(EKeys::F6))
    {
        if(V.Expedition&&CloseOverlay())return;
        if(CheckWithdrawal())G.Leave();
        return;
    }
    FDelveInput Frame;
    if(!G.Pending)Input(PC,Frame);
    else Frame.Pad=G.UsingPad;
    G.Pending=false;
    // Keep GameAndUI active even when the gamepad hides the pointer.
    // A physical mouse movement can then take over without a capture click.
    if(!G.Cursor)
    {
        PC.SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        G.Cursor=true;
    }
    if(PC.bShowMouseCursor==Frame.Pad)PC.SetShowMouseCursor(!Frame.Pad);
    Play(Frame,Dt,Aspect);
}

void FDelve::Viewpoint(float Dt,float Aspect)
{
    const auto& H=G.Fighters[0];
    const float Gain=1.f-FMath::Exp(-9.f*Dt);
    Pitch=FMath::Lerp(Pitch,Camera==1?41.f:Camera==2?66.f:54.f,Gain);
    V.Zoom=FMath::Lerp(V.Zoom,Zoom,Gain);
    const bool Adaptive=Tune.TrackAction&&V.Phase==EDelvePhase::Fight;
    const FRotator Planar(0.,Tune.Bearing(),0.);
    const FVector Forward=Planar.Vector(),Right=Planar.RotateVector(FVector::RightVector);
    const auto Back=[&](FVector Pair,double Fraction,double Level)
    {
        return FVector(0,0,Level)-Forward*(Fraction*FMath::Abs(FVector::DotProduct(Pair,Forward)));
    };
    if(Adaptive)
    {
        // A swing can transfer focus from one shoulder to the other. Keep
        // the room steady at arm's length. Steer the eye further ahead
        // again when the way opens up. Body movement stays independent.
        double Free=1.;
        if(!Ranged(H.Weapon()))
            for(const auto& E:Foes)if(E.Body.HP>0)
                Free=FMath::Min(Free,FMath::SmoothStep(155.,385.,FVector::Dist2D(E.Body.Feet,H.Feet)));
        const auto Lead=V.Aim*FMath::Lerp(26.,85.,Free)+
            H.Velocity.GetClampedToMaxSize(510.)*FMath::Lerp(.046,.133,Free);
        LookAhead=FMath::Lerp(LookAhead,Lead.GetClampedToMaxSize(130.),1.-FMath::Exp(-9.*Dt));
    }
    else LookAhead=FVector::ZeroVector;
    FVector Desired=H.Feet+FVector(0,0,75);
    if(V.Phase==EDelvePhase::Ready)Desired+=FVector(135,0,0);
    else if(V.Phase==EDelvePhase::Offer)Desired+=FVector(122,0,0);
    else Desired+=LookAhead;
    // Ease toward the space between the fighters as the duel opens up.
    // The selected pitch stays under player control, even during a dash.
    const FDelveFoe* Boss=nullptr;
    float Weight=0;
    if(Adaptive&&V.Boss)
        for(const auto& E:Foes)if(E.Info.Boss&&E.Body.HP>0)
        {
            Boss=&E;
            const FVector Span=E.Body.Feet-H.Feet;
            Weight=FMath::SmoothStep(176.f,530.f,float(Span.Size2D()));
            // Perspective enlarges the body nearest the lens. Shift toward
            // it to leave room for a dodge cue at ground level on either side.
            const FVector Pair=Span.GetClampedToMaxSize(1090.);
            const FVector Mid=H.Feet+Pair*.5+Back(Pair,.04,96.);
            Desired=FMath::Lerp(Desired,Mid,double(Weight));
            break;
        }
    // Frame a deliberate draw down the line of fire, even while the
    // first body crosses the reticle. Tracking that body instead would
    // drag a stationary mouse off the line and oscillate between targets.
    if(!Tune.TrackAction||(!Adaptive&&FlightTime<=0)||V.Boss||H.Action.Kind=="dodge"||H.Guarding)
        SightAge=FlightTime=0;
    else if((Drawing||SightAge>.10f)&&H.Action.Kind=="heavy"&&!H.Action.Fired)
    {
        SightAge+=Dt;FlightTime=0;
        const double Range=H.Weapon()=="longbow"?1080.:H.Weapon()=="crossbow"?950.:835.;
        const double Span=Range*(1.-.25*FMath::SmoothStep(.57,1.,double(V.Zoom)));
        SightEnd=H.Feet+H.Action.Heading*Span;
    }
    else if(FlightTime>0)FlightTime=FMath::Max(0.f,FlightTime-Dt);
    else SightAge=0;
    const bool Lane=SightAge>.10f;
    FVector LaneEnd=SightEnd;
    if(Lane)
    {
        Weight=FMath::SmoothStep(.10f,.42f,SightAge);
        const FVector Pair=(SightEnd-H.Feet).GetClampedToMaxSize(1140.);
        LaneEnd=H.Feet+Pair;
        const auto Mid=H.Feet+Pair*.5+Back(Pair,.066,95.);
        Desired=FMath::Lerp(Desired,Mid,double(Weight));
    }
    // Respect the cutaway. Limit the centre, not movement or aim.
    const FVector Local=Desired-V.Centre;
    Desired=V.Centre+FVector(FMath::Clamp(Local.X,-956.,886.),FMath::Clamp(Local.Y,-683.,683.),Local.Z);
    const float Pan=1.f-FMath::Exp(-(Lane?9.f:13.f)*Dt);
    auto Shift=(Desired-Pivot)*Pan;
    if(Lane)Shift=Shift.GetClampedToMaxSize(1490.*Dt);
    Pivot=G.Eye.IsNearlyZero()?Desired:Pivot+Shift;
    const FRotator PreviousView=G.View;
    G.View=FRotator(-Pitch,Tune.Bearing(),0.);
    const double Manual=FMath::Lerp(1930.,1125.,double(V.Zoom));
    const float Widen=FMath::Clamp(Aspect/(16.f/9.f),1.f,1.54f);
    G.Lens=FMath::RadiansToDegrees(2.f*FMath::Atan(FMath::Tan(FMath::DegreesToRadians(28.5f))*Widen));
    double Arm=Manual;
    double Escape=0.;
    if(Boss||(Lane&&Weight>0.f))
    {
        // Find the arm length that keeps heads and feet clear of the HUD
        // under perspective. Respect the near zoom with a bounded correction.
        const double TanX=FMath::Tan(FMath::DegreesToRadians(.5*G.Lens));
        const double TanY=TanX/FMath::Max(double(Aspect),.5);
        const FVector Up=G.View.RotateVector(FVector::UpVector);
        const FVector Axis=G.View.Vector();
        auto Fit=[&](FVector At)
        {
            const FVector Delta=At-Desired;
            const double Vertical=FVector::DotProduct(Delta,Up);
            const double Side=FMath::Abs(FVector::DotProduct(Delta,Right))/(.82*TanX);
            const double Limit=Lane?(Vertical>0?.775:.675):(Vertical>0?.678:.595);
            const double Rise=FMath::Abs(Vertical)/(Limit*TanY);
            Arm=FMath::Max(Arm,FMath::Max(Side,Rise)-FVector::DotProduct(Delta,Axis));
        };
        for(const auto Offset:{0.,192.})Fit(H.Feet+FVector(0,0,Offset));
        if(Lane)
        {
            Fit(LaneEnd);Fit(LaneEnd+FVector(0,0,210));
        }
        else
        {
            Fit(Boss->Body.Feet);Fit(Boss->Body.Feet+FVector(0,0,Boss->Info.Height+26));
            // Reserve space for the raised bell and the low sweep.
            // Keep the reserve independent of the animation so the
            // camera does not bounce on each blow.
            const auto Base=Boss->Body.Feet;
            const double Extent=115.*(1.-FMath::SmoothStep(265.,510.,FVector::Dist2D(H.Feet,Base)));
            auto Bell=[&](double Reach,double Level,double Limit)
            {
                const auto Delta=Base+Forward*Reach+FVector(0,0,Level)-Desired;
                const double Height=FMath::Abs(FVector::DotProduct(Delta,Up))/(Limit*TanY);
                Arm=FMath::Max(Arm,Height-FVector::DotProduct(Delta,Axis));
            };
            if(Extent>0.)
            {
                Bell(Extent,260.,V.Compact?.78:.70);
                Bell(-Extent*(V.Compact?1.:165./115.),86.,V.Compact?.74:.63);
            }
            // Keep a continuous escape margin at the resident's feet.
            // The first wave reaches 188 cm, the awakened wave reaches 224.
            // Both vertical extrema lie on the planar forward diameter.
            const FVector Floor=H.Feet+FVector(0.,0.,2.)-Desired;
            const double Across=1./(.95*TanX);
            const double Along=FVector::DotProduct(Forward,Axis);
            Escape=FMath::Abs(FVector::DotProduct(Floor,Right))*Across-
                FVector::DotProduct(Floor,Axis)+224.*FMath::Sqrt(Across*Across+Along*Along);
            for(double EdgeDistance:{-224.,224.})
            {
                const auto At=Floor+Forward*EdgeDistance;
                Escape=FMath::Max(Escape,FMath::Abs(FVector::DotProduct(At,Up))/(.93*TanY)-FVector::DotProduct(At,Axis));
            }
        }
    }
    // At the nearest zoom a constant additive limit would crop a tall
    // adversary. Constrain the total length instead. The limit opens
    // slightly at wider settings, then gives way to manual zoom up close.
    // Widen the limit as a duel opens to the reach of a longbow.
    // Beyond the sight range, leave the camera with the resident.
    const double Duel=Boss?FMath::SmoothStep(V.Compact?795.:640.,1060.,FVector::Dist2D(H.Feet,Boss->Body.Feet)):0.;
    const double Bound=Lane?FMath::Lerp(2600.,2180.,double(V.Zoom)):
        FMath::Lerp(FMath::Lerp(2160.,1960.,double(V.Zoom)),V.Compact?2440.:2600.,Duel);
    // In a corner the room can stop panning even when two bodies are
    // touching. Keep the crown below the banner there too. The sight
    // uses its own gradual blend as the resident raises the bow.
    const double Framed=FMath::Max(FMath::Min(Arm,Bound),FMath::Min(Escape,2600.));
    const float Lift=(Boss?1.f:Weight)*float(Framed-Manual);
    FrameLift=FMath::Lerp(FrameLift,Lift,1.f-FMath::Exp(-(Lift>FrameLift?8.5f:4.7f)*Dt));
    Arm=Manual+FrameLift;
    G.Eye=Pivot-G.View.Vector()*Arm;
    if(Tune.Shake<=0||H.Action.Kind=="dodge"){Shake=0.f;return;}

    // One impulse per landed swing, even across a pack. The fixed clock
    // holds its first pressure during hit stop. Leave the framing state
    // untouched so the return has no accumulated drift.
    const auto& Stride=V.Footwork;
    const auto* Touch=Stride.LeadPulse==INDEX_NONE?nullptr:
        V.Pulses.FindByPredicate([&](const FDelvePulse& P){return P.Serial==Stride.LeadPulse;});
    if(Touch)
    {
        const double Age=V.Clock-Touch->Time;
        const double Span=FMath::Clamp(double(H.Action.Duration-H.Action.Contact-FixedStep),.060,.142);
        if(Age<Span)
        {
            Shake=0.f;
            // Keep Player framing still and leave the outer warning ring untouched.
            if(!Tune.TrackAction||(Boss&&(Boss->Info.Threat=="storm"||Boss->Info.Threat=="echo")))return;
            const double Press=(.38+.62*FMath::SmoothStep(0.,.025,Age))*(1.-FMath::SmoothStep(.025,Span,Age));
            const double Depth=Stride.Beat==FDelveStride::Heavy?6.:Stride.Beat==FDelveStride::Finish?5.:
                Stride.Beat==FDelveStride::Reverse?3.6:3.;
            double Stroke=Press*Depth*(Stride.Deflected?.68:1.)*(.01*Tune.Shake)*FMath::Min(1.,Arm/1500.);
            FVector Line=(G.View.Vector()+Touch->Direction*.14).GetSafeNormal();
            if(V.Pointer)
            {
                // Retreat along this pixel's ray. Even if the pitch changed
                // since input, the floor point under the pixel stays fixed.
                const auto Ray=PreviousView.UnrotateVector(Keys.Ray);
                if(Ray.X<=0.)return;
                const double Edge=FMath::Max(FMath::Abs(Ray.Y),FMath::Abs(Ray.Z)*Aspect)/
                    (Ray.X*FMath::Tan(FMath::DegreesToRadians(.5*G.Lens)));
                Stroke*=1.-FMath::SmoothStep(.40,.80,Edge);
                Line=G.View.RotateVector(Ray);
            }
            G.Eye-=Line*Stroke;
            return;
        }
    }
    Shake*=FMath::Exp(-19.f*Dt);
    G.Eye+=FVector(FMath::Cos(V.Clock*81.),FMath::Sin(V.Clock*93.),.33*FMath::Sin(V.Clock*53.))*Shake;
}

void FDelve::Audio(float Dt)
{
    if(!G.Audio||!G.Stage.IsValid())return;
    if(!Stage)Stage=MakeShared<FDelveStage>();
    Stage->Sound.Update(G.Stage.Get(),G,V,Dt);
}

void FDelve::Outline(FMinimalViewInfo& Out)const
{
    if(!Stage||!Stage->Silhouette||!Tune.Outline||V.Phase!=EDelvePhase::Fight)return;
    const auto& Resident=G.Fighters[0];
    const FVector Facing=Out.Rotation.UnrotateVector(Resident.Facing());
    const FVector2D Screen=FVector2D(Facing.Y,-Facing.Z).GetSafeNormal();
    const double Depth=FVector::DotProduct(Resident.Feet+FVector(0,0,94)-Out.Location,Out.Rotation.Vector());
    auto* Post=Stage->Silhouette.Get();
    Post->SetVectorParameterValue(TEXT("VaultHeading"),FLinearColor(Screen.X,Screen.Y,Depth,1.f));
    Post->SetScalarParameterValue(TEXT("VaultOpacity"),Tune.Outline*.01f);
    Out.PostProcessSettings.AddBlendable(Post,1.f);
}

void FDelve::Pose(APassers& Cast,float Dt)
{
    if(!Stage)Stage=MakeShared<FDelveStage>();
    auto& Set=*Stage;
    if(Set.Failed)return;
    if(!Set.Hall.Ready())
    {
        if(!Set.Hall.Begin(Cast,V.Centre,V.Expedition?&V.Room:nullptr))
        {
            Set.Failed=true;
            UE_LOG(LogTemp,Error,TEXT("REGIA Bell Vault could not build the cutaway hall"));
            G.Leave();
            return;
        }
        Set.Shelter(Cast.GetWorld());
        if(FApp::CanEverRender())
        {
            auto* Parent=LoadObject<UMaterialInterface>(nullptr,
                TEXT("/Game/Guide/M_VaultOutline.M_VaultOutline"),nullptr,LOAD_NoWarn);
            if(Parent)Set.Silhouette.Reset(UMaterialInstanceDynamic::Create(Parent,&Cast));
            if(!Set.Silhouette)
                UE_LOG(LogTemp,Warning,TEXT("REGIA vault outline missing. Reimport the city to refresh the guide materials."));
        }
    }
    const float Motion=FMath::Min(VisualStep,Dt);
    Set.Hall.Update(G.Clock,V.Phase==EDelvePhase::Offer,V.Boss,V.Phase==EDelvePhase::Won);
    const auto& Resident=G.Fighters[0];
    const auto& Stroke=Resident.Action;
    const bool Striking=G.Arms&&(Stroke.Kind=="light"||Stroke.Kind=="heavy")&&
        !Ranged(Resident.Weapon())&&Foes.IsValidIndex(PoseTarget-1)&&!G.Fighters[1].Creature.IsNone();
    const auto PoseResident=[&](const FVector& Seat,TOptional<FQuat> Braced)
    {
        G.Arms->Update(Cast,G,Motion,Seat,Braced);
        G.Arms->TraceResident(Set.Silhouette&&Tune.Outline&&V.Phase==EDelvePhase::Fight);
    };
    // A defender supplies the guard. An attacker needs the victim's
    // pose first. Neither uses a socket left over from the previous tick.
    if(G.Arms&&!Striking)PoseResident(FVector::ZeroVector,{});
    TOptional<FVector> GuardPoint;
    TOptional<FQuat> Board;
    FVector GuardAxes[4]{};
    FDelvePulse* Landed=Striking&&Stroke.Fired?V.Pulses.FindByPredicate([&](const FDelvePulse& P){
        return P.Serial==V.Footwork.LeadPulse&&P.Actor==0&&P.Target==PoseTarget;}):nullptr;
    // A shield which buckles under the stroke is still in its path.
    // Only a successful block reverses the direction of the edge.
    const bool BoardContact=V.Footwork.Deflected||(Landed&&Landed->BrokeGuard);
    while(Set.Creatures.Num()>Foes.Num())
    {
        Set.Creatures.Last().Release();
        Set.Creatures.Pop();
    }
    Set.Creatures.SetNum(Foes.Num());
    Set.Joints.SetNum(Foes.Num());
    for(int32 I=0;I<Foes.Num();++I)
    {
        auto& C=Set.Creatures[I];
        const auto& F=Foes[I].Body;
        auto& J=Set.Joints[I];
        if(F.HP<=0&&G.Clock-F.LastHurt>1.52f){C.Release();J.Held=false;continue;}
        const bool Frozen=Foes[I].Info.Frozen>0;
        if(Frozen&&J.Held&&C.Count())continue;
        C.Update(Cast,F.Creature,F,FVector::Dist2D(F.Feet,G.Fighters[0].Feet),Motion,Set.Sockets,
            Ranged(G.Fighters[0].Weapon())?FCritterStop{}:FDelveStage::Meet(G,V,Foes[I]),
            Receive(Foes[I]));
        C.FrostTint(Frozen);
        J={Set.Sockets.FindChecked("chest"),Set.Sockets.FindChecked("eyes"),
            Set.Sockets.FindChecked("left"),Set.Sockets.FindChecked("right"),
            Set.Sockets.FindChecked(F.Creature=="hound"?"eyes":F.Creature=="keeper"?"weapon":"hand"),
            Set.Sockets.FindChecked("tip"),Frozen};
        if(Striking&&I==PoseTarget-1&&(Stroke.Fired?BoardContact:F.Guarding))
        {
            const auto Id=Resident.Weapon();
            const auto Slot=Id=="mace"||Id=="axe"?"block_head":YardForge::TwoHands(Id)?"block_pair":"block_edge";
            const auto* Block=Set.Sockets.Find(Slot);
            // An enchanted blow or a back strike can bypass the board.
            // Once fired, follow the result even as the shield drops.
            const float Cost=FDelveSequence::EnchantCost(G.Items.FindChecked(Id));
            const bool Bypass=(Cost>0&&Resident.Mana>=Cost)||
                (Id=="emberblade"&&Stroke.Kind=="heavy"&&Foes[I].Heat()>0)||
                FVector::DotProduct((F.Feet-Resident.Feet).GetSafeNormal2D(),F.Facing())>=-.28;
            if((Stroke.Fired||!Bypass)&&Block)
            {
                GuardPoint=*Block;
                GuardAxes[0]=Set.Sockets.FindChecked("board");
                GuardAxes[1]=Set.Sockets.FindChecked("board_x");
                GuardAxes[2]=Set.Sockets.FindChecked("board_y");
                GuardAxes[3]=Set.Sockets.FindChecked("board_z");
                const auto Face=FRotationMatrix::MakeFromXY(GuardAxes[1]-GuardAxes[0],GuardAxes[2]-GuardAxes[0]);
                Board=FRotator(0.,Resident.Yaw-90.,0.).Quaternion().Inverse()*Face.ToQuat();
            }
        }
    }
    if(Striking)
    {
        // Work in the heading the stroke will reach. Subtract just the
        // unspent lunge, then keep the bind fixed as the victim recoils.
        const FVector Mark=GuardPoint.IsSet()?GuardPoint.GetValue():Set.Joints[PoseTarget-1].Chest;
        FVector Seat=FRotator(0.,Resident.Yaw-90.,0.).UnrotateVector(Mark-Resident.Feet);
        Seat.Y-=V.Footwork.Remaining;
        if(Seat.ContainsNaN())Seat=FVector::ZeroVector;
        if(Landed)
        {
            if(!Landed->StopLocal.IsSet())
            {
                Landed->StopLocal=Seat;
                Landed->StopBoard=Board;
            }
            Seat=Landed->StopLocal.GetValue();
            Board=Landed->StopBoard;
        }
        PoseResident(Seat,Board);
        if(Landed&&!Landed->CatchPoint.IsSet())
        {
            const auto Haft=G.Arms->Socket(0,"haft"),Tip=G.Arms->Socket(0,"tip");
            const auto Id=Resident.Weapon();
            const auto Point=(Id=="mace"||Id=="axe")?Tip:FMath::ClosestPointOnSegment(Mark,Haft,Tip);
            // Keep the burst on the body on a glancing hit. The real
            // combat point remains authoritative for audio and damage.
            if(!Point.ContainsNaN()&&FVector::DistSquared(Point,Mark)<44.*44.&&
                FVector::DistSquared(Mark,Landed->At)<135.*135.)
                Landed->CatchPoint=Mark+(Point-Mark).GetClampedToMaxSize(18.);
            else Landed->CatchPoint=Landed->At;
        }
    }
    // Pin the flash where the two posed weapons meet. Re-evaluating it
    // through recovery would drag the spark into the next attack.
    if(G.Arms)for(auto& P:V.Pulses)
    {
        if(!P.Caught()||P.CatchPoint.IsSet()||!Set.Joints.IsValidIndex(P.Actor-1))continue;
        const auto& H=G.Fighters[0];
        const auto Near=[&](const FVector& Point)
        {
            return !Point.ContainsNaN()&&FVector::DistSquared(Point,P.At)<220.*220.;
        };
        FVector Catch=P.At;
        if(!H.Shield().IsNone())
        {
            const auto Boss=G.Arms->Socket(0,"shield");
            if(Near(Boss))Catch=Boss;
        }
        else if(!Ranged(H.Weapon()))
        {
            const auto Haft=G.Arms->Socket(0,"haft"),Tip=G.Arms->Socket(0,"tip");
            const auto& J=Set.Joints[P.Actor-1];
            const bool Arrow=Foes[P.Actor-1].Body.Creature=="archer";
            const auto From=Arrow?P.At-P.Direction*130.:J.Handle;
            const auto To=Arrow?P.At:J.Tip;
            if(Near(Haft)&&Near(Tip)&&Near(To))
            {
                FVector Guard,IncomingPoint;
                FMath::SegmentDistToSegmentSafe(FMath::Lerp(Haft,Tip,.12),Tip,From,To,Guard,IncomingPoint);
                // Keep even a distant pole or a recoiling jaw close to the blade.
                Catch=Guard+((IncomingPoint-Guard)*.5).GetClampedToMaxSize(11.);
            }
        }
        P.CatchPoint=Catch;
    }
    Set.FX.Update(Cast,V,Set.Joints);
    Set.Marks.Frame=JointFrame;
    if(JointFrame>=0&&G.Arms)
    {
        const auto& H=G.Fighters[0];
        const auto& A=H.Action;
        auto Point=[&](FVector At)
        {
            const auto Delta=At-V.Centre;
            JointRows.Appendf(TEXT(" %.2f %.2f %.2f"),Delta.X,Delta.Y,Delta.Z);
        };
        // Record intervening poses too. A hit-only trace misses abrupt
        // changes on the first sample of a turn or a recovery.
        JointRows.Appendf(TEXT("motion %d"),JointFrame);
        Point(H.Feet);Point(G.Arms->Socket(0,"haft"));Point(G.Arms->Socket(0,"tip"));
        Point(G.Arms->Socket(0,"pelvis"));Point(G.Arms->Socket(0,"shoulder_l"));
        Point(G.Arms->Socket(0,"shoulder_r"));Point(G.Arms->Socket(0,"elbow_r"));
        JointRows+=TEXT("\n");
        if(const auto* Stop=V.LastCatch();Stop&&Stop->CatchPoint.IsSet()&&Set.Joints.IsValidIndex(Stop->Actor-1))
        {
            const auto& J=Set.Joints[Stop->Actor-1];
            JointRows.Appendf(TEXT("guardPose %d %d %d %.4f %s"),JointFrame,Stop->Serial,Stop->Actor,
                V.Clock-Stop->Time,*H.Shield().ToString());
            Point(H.Feet);Point(G.Arms->Socket(0,"chest"));Point(G.Arms->Socket(0,"eyes"));
            Point(G.Arms->Socket(0,"haft"));Point(G.Arms->Socket(0,"tip"));Point(G.Arms->Socket(0,"shield"));
            Point(J.Handle);Point(J.Tip);Point(Stop->At);Point(Stop->CatchPoint.GetValue());
            JointRows+=TEXT("\n");
        }
        if((A.Kind=="light"||A.Kind=="heavy")&&!Ranged(H.Weapon()))
        {
            // JointFrame is set only for a rendered rehearsal. Read the
            // actual mesh after the pose has reached both hands this tick.
            if(H.Weapon()=="longsword")G.Arms->CheckLongsword(0,JointRows,JointFrame);
            const bool Tracked=Foes.IsValidIndex(PoseTarget-1);
            if(YardForge::TwoHands(H.Weapon()))
            {
                JointRows.Appendf(TEXT("support %d"),JointFrame);
                Point(G.Arms->Socket(0,"elbow_l"));
                JointRows+=TEXT("\n");
            }
            JointRows.Appendf(TEXT("blade %d %s %s %.4f %.4f %.4f %d"),
                JointFrame,*H.Weapon().ToString(),*A.Kind.ToString(),A.Elapsed,A.Contact,A.Duration,
                Tracked?PoseTarget:0);
            Point(H.Feet);Point(G.Arms->Socket(0,"haft"));Point(G.Arms->Socket(0,"tip"));
            Point(G.Arms->Socket(0,"left"));Point(G.Arms->Socket(0,"right"));
            if(Tracked)
            {
                const auto& E=Foes[PoseTarget-1];
                JointRows.Appendf(TEXT(" %.1f %.1f"),E.Info.Radius,E.Info.Height);
                Point(E.Body.Feet);Point(Set.Joints[PoseTarget-1].Chest);Point(Set.Joints[PoseTarget-1].Head);
            }
            JointRows+=TEXT("\n");
            if(GuardPoint.IsSet())
            {
                // Pose proof only. Axes end 30 cm from the grip. A
                // separate weapon Y records roll around the blade.
                JointRows.Appendf(TEXT("board %d %d %d"),JointFrame,Landed?Landed->Serial:INDEX_NONE,PoseTarget);
                for(const auto& Axis:GuardAxes)Point(Axis);
                Point(G.Arms->Socket(0,"blade_y"));
                JointRows+=TEXT("\n");
            }
            if(Landed&&Landed->CatchPoint.IsSet())
            {
                // The moving joint and the fixed spark have different
                // lifetimes. Record both against the resolved strike.
                JointRows.Appendf(TEXT("edge %d %d %d %s"),JointFrame,Landed->Serial,Landed->Target,
                    !GuardPoint.IsSet()?TEXT("chest"):Landed->BrokeGuard?TEXT("breach"):TEXT("shield"));
                Point(GuardPoint.IsSet()?GuardPoint.GetValue():Set.Joints[PoseTarget-1].Chest);
                Point(Landed->CatchPoint.GetValue());
                JointRows+=TEXT("\n");
            }
        }
        for(const auto& E:Foes)
        {
            const auto& F=E.Body;
            const auto& Swing=F.Action;
            const auto& J=Set.Joints[E.Info.Id-1];
            if(F.HP>0&&F.Creature!="archer"&&Swing.Contact>0&&
                (Swing.Kind=="light"||Swing.Kind=="heavy"))
            {
                JointRows.Appendf(TEXT("incoming %d %d %s %s %.4f %.4f %.4f %.1f %.1f %.1f %.1f"),
                    JointFrame,E.Info.Id,*F.Creature.ToString(),*Swing.Kind.ToString(),
                    Swing.Elapsed,Swing.Contact,Swing.Duration,HeroSize,E.Info.Radius,E.Info.Reach,E.Info.HalfAngle);
                Point(F.Feet);Point(J.Handle);Point(J.Tip);
                Point(H.Feet);Point(G.Arms->Socket(0,"chest"));Point(G.Arms->Socket(0,"eyes"));
                JointRows+=TEXT("\n");
            }
            const float Burn=E.Body.Effects.FindRef("burn");
            if((Burn<=0&&E.Info.Frozen<=0)||E.Body.HP<=0||V.Phase!=EDelvePhase::Fight)continue;
            JointRows.Appendf(TEXT("status %d %d %.4f %.4f"),JointFrame,E.Info.Id,E.Info.Frozen,Burn);
            Point(E.Body.Feet);Point(J.Chest);Point(J.Head);Point(J.Left);Point(J.Right);
            JointRows+=TEXT("\n");
        }
        if(V.Footwork.Beat!=INDEX_NONE&&(A.Kind=="light"||A.Kind=="heavy"||A.Kind=="dodge"))
        {
            JointRows.Appendf(TEXT("stride %d %d %.4f %.2f %.2f"),JointFrame,V.Footwork.Beat,
                A.Progress,V.Footwork.Travel,V.Footwork.Remaining);
            Point(H.Feet);Point(G.Arms->Socket(0,"ankle_l"));Point(G.Arms->Socket(0,"ankle_r"));
            Point(G.Arms->Socket(0,"toe_l"));Point(G.Arms->Socket(0,"toe_r"));
            JointRows+=TEXT("\n");
        }
        JointFrame=INDEX_NONE;
    }
}

void FDelve::AppendRehearsal(FString& Report) const
{
    Report+=JointRows;
    if(Stage)Report+=Stage->Marks.Rows;
}

void FDelve::Draw(AHUD& Hud,UCanvas& Canvas) const
{
    if(RouteOpen){CryptMap::Draw(Hud,Canvas,V);return;}
    if(Tune.Open){Tune.Draw(Hud,Canvas,V);return;}
    if(Stage)DelveMarks::Draw(Hud,Canvas,V,Stage->Marks);
    DelveHUD::Draw(Hud,Canvas,V);
}

void FDelve::Release()
{
    if(Stage)
    {
        if(G.Arms)G.Arms->TraceResident(false);
        for(auto& C:Stage->Creatures)C.Release();
        for(auto& Source:Stage->Outside)if(Source.IsValid())Source->SetVisibility(true);
        Stage->FX.Release();Stage->Hall.Release();Stage->Sound.Release();Stage.Reset();
    }
}

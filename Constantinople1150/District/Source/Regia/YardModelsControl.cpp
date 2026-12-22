#include "YardModelsUI.h"
#include "YardModelsView.h"
#include "YardShowcase.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "CoreGlobals.h"

int32 FYardModels::Count()const
{
    if(Panel==EPanel::Actors)return Subjects.Num();
    if(Panel==EPanel::Motions)return Clips.Num();
    if(Panel==EPanel::Weapons)return Weapons.Num();
    return Panel==EPanel::Quit?2:0;
}

FYardModels::FChoice FYardModels::Entry(int32 Index)const
{
    if(Panel==EPanel::Actors)
    {
        FChoice Item=Subjects[Index];
        if(Subjects[Index].Role==ERole::Awake){Item.EN+=TEXT("   II");Item.PT+=TEXT("   II");}
        return Item;
    }
    return Panel==EPanel::Weapons?Weapons[Index]:Clips[Index];
}

void FYardModels::Open(EPanel Page)
{
    Panel=Page;
    Row=Page==EPanel::Actors?Subject:Page==EPanel::Motions?Clip:Page==EPanel::Weapons?Weapon:0;
    Drag=Hover=INDEX_NONE;
    RepeatKey=0;Repeat=0.f;
}

void FYardModels::Suspend()
{
    Playing=false;
    LastPointer=FVector2D(-1.,-1.);
    Drag=Hover=INDEX_NONE;
    RepeatKey=0;Repeat=0.f;
}

void FYardModels::Choose(FYard& Live,APlayerController& PC,int32 Command)
{
    namespace UI=RegiaModelUI;
    if(Command==UI::Dismiss||Command==UI::Cancel){Open(EPanel::None);return;}
    if(Command==UI::Language){Live.Portuguese=!Live.Portuguese;return;}
    if(Command==UI::Confirm&&Panel==EPanel::Quit)
    {
        if(!Live.Playback)RequestEngineExit(TEXT("Regia model review closed"));
        return;
    }
    if(Panel!=EPanel::None)
    {
        if((Command==UI::PrevPage||Command==UI::NextPage)&&Count()>8)
        {
            const int32 Pages=(Count()+7)/8;
            const int32 Page=(Row/8+Pages+(Command==UI::NextPage?1:-1))%Pages;
            Row=FMath::Min(Page*8+Row%8,Count()-1);
            return;
        }
        if(Command>=UI::FirstRow&&Command<UI::EndRows)
        {
            const int32 To=Row/8*8+Command-UI::FirstRow;
            if(To>=Count())return;
            if(Panel==EPanel::Actors)Select(To,Motion());
            if(Panel==EPanel::Motions)Play(To);
            if(Panel==EPanel::Weapons)Refit(To);
            Open(EPanel::None);
        }
        return;
    }
    if(Command==UI::Actors)Open(EPanel::Actors);
    if(Command==UI::Motions)Open(EPanel::Motions);
    if(Command==UI::Weapons&&Person())Open(EPanel::Weapons);
    if(Command==UI::Help)Open(EPanel::Help);
    if(Command==UI::Leave)Open(EPanel::Quit);
    if(Command==UI::PrevActor||Command==UI::NextActor)
        Select((Subject+Subjects.Num()+(Command==UI::NextActor?1:-1))%Subjects.Num(),Motion());
    if(Command==UI::PrevClip||Command==UI::NextClip)
        Play((Clip+Clips.Num()+(Command==UI::NextClip?1:-1))%Clips.Num());
    if((Command==UI::SwapLeft||Command==UI::SwapRight)&&Weapons.Num()>1)
        Refit((Weapon+Weapons.Num()+(Command==UI::SwapRight?1:-1))%Weapons.Num());
    if(Command==UI::Play)Playing=!Playing;
    if(Command==UI::Speed)Speed=(Speed+1)%4;
    if(Command==UI::Previous||Command==UI::Next)
    {
        Playing=false;
        Seek(Frame+(Command==UI::Next?1:-1));
    }
    if(Command==UI::Replay){Playing=true;Seek(0);}
    if(Command==UI::Reset)ResetView();
    if(Command==UI::Angle||Command==UI::AngleBack)RegiaModelView::Turn(*this,Command==UI::Angle?1:-1);
    if(Command==UI::Detail)
    {
        const int32 Kept=RegiaModelView::Current(*this);
        Focus=(Focus+1)%(Person()?RegiaModelView::FocusCount:3);
        Zoom=1.f;Cut=true;
        if(Kept!=INDEX_NONE)RegiaModelView::Apply(*this,Kept);
    }
    if(Command==UI::Objects)
    {
        // Borrow the existing 44-piece gallery. Ignore the first input so
        // the very same press cannot immediately close its new view.
        Live.Gallery=MakeShared<FYardShowcase>();
        Live.Gallery->Start(Held().IsNone()?FName("sword"):Held());
        if(!Live.Gallery->Place(Live,PC))
        {
            Live.Gallery->Collection.Release();
            Live.Gallery.Reset();
            Aim(Live);
        }
        Drag=Hover=INDEX_NONE;
    }
}

void FYardModels::Tick(FYard& Live,APlayerController& PC,float Dt)
{
    namespace UI=RegiaModelUI;
    int32 SX=0,SY=0;
    PC.GetViewportSize(SX,SY);
    if(SX<2||SY<2)return;
    Aspect=FMath::Clamp(float(SX)/SY,.25f,5.f);
    Dt=FMath::Clamp(Dt,0.f,.1f);
    PoseError=FMath::Max(0.f,PoseError-Dt);
    if(Live.Gallery)
    {
        if(Live.Gallery->Tick(Live,PC,Dt))return;
        Live.Gallery->Collection.Release();
        Live.Gallery.Reset();
        LastPointer=FVector2D(-1.,-1.);
        Cut=true;Aim(Live);
        return;
    }

    const UI::FLayout Board(SX,SY,*this);
    const auto Press=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    const auto Down=[&](FKey K){return PC.IsInputKeyDown(K);};
    const auto Stick=[&](FKey K)
    {
        const float V=PC.GetInputAnalogKeyState(K);
        return FMath::Abs(V)<.22f?0.f:V;
    };
    const float Turn=Stick(EKeys::Gamepad_RightX),Tilt=Stick(EKeys::Gamepad_RightY);
    const float Push=Stick(EKeys::Gamepad_RightTriggerAxis)-Stick(EKeys::Gamepad_LeftTriggerAxis);
    // One flick per push. Up and down change the weapon, sideways the angle.
    const float FlickX=Stick(EKeys::Gamepad_LeftX),FlickY=Stick(EKeys::Gamepad_LeftY);
    const bool Sideways=FMath::Abs(FlickX)>FMath::Abs(FlickY);
    const int32 Gear=Sideways?0:FMath::RoundToInt(FlickY),Step=Sideways?FMath::RoundToInt(FlickX):0;
    const int32 Flick=Gear+2*Step;
    const bool Swap=Gear&&Flick!=StickWeapon,Turned=Step&&Flick!=StickWeapon;
    StickWeapon=Flick;
    const bool Pad=Turn||Tilt||Push||Swap||Turned||
        Press(EKeys::Gamepad_DPad_Up)||Press(EKeys::Gamepad_DPad_Down)||
        Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::Gamepad_DPad_Right)||
        Press(EKeys::Gamepad_LeftShoulder)||Press(EKeys::Gamepad_RightShoulder)||
        Press(EKeys::Gamepad_RightThumbstick)||Press(EKeys::Gamepad_LeftThumbstick)||
        Press(EKeys::Gamepad_FaceButton_Top)||Press(EKeys::Gamepad_FaceButton_Bottom)||
        Press(EKeys::Gamepad_FaceButton_Left)||Press(EKeys::Gamepad_FaceButton_Right)||
        Press(EKeys::Gamepad_Special_Left)||Press(EKeys::Gamepad_Special_Right);

    float X=0,Y=0;
    const bool Walk=Live.Playback&&!Live.SaveEnabled&&WalkPointer.X>=0.;
    const bool Mouse=Walk||(!Live.Playback&&PC.GetMousePosition(X,Y));
    if(Walk){X=float(WalkPointer.X);Y=float(WalkPointer.Y);}
    const FVector2D Here(X,Y),Delta=Mouse&&LastPointer.X>=0.?Here-LastPointer:FVector2D::ZeroVector;
    LastPointer=Mouse?Here:FVector2D(-1.,-1.);
    const int32 Wheel=int32(Press(EKeys::MouseScrollUp))-int32(Press(EKeys::MouseScrollDown));
    const bool Click=Press(EKeys::LeftMouseButton);
    if(Pad)Live.UsingPad=true;
    else if(Click||Wheel||Press(EKeys::RightMouseButton)||Delta.SizeSquared()>1.)Live.UsingPad=false;
    else for(const auto& K:{EKeys::Left,EKeys::Right,EKeys::Up,EKeys::Down,EKeys::Tab,EKeys::Escape,EKeys::Enter,
            EKeys::Home,EKeys::SpaceBar,EKeys::Comma,EKeys::Period,EKeys::One,EKeys::F1,EKeys::F8,EKeys::M,EKeys::P,
            EKeys::W,EKeys::A,EKeys::S,EKeys::D,EKeys::F,EKeys::R,EKeys::Q,EKeys::E,EKeys::V,EKeys::C,EKeys::LeftBracket,EKeys::RightBracket})
        if(Press(K)){Live.UsingPad=false;break;}
    if(!Live.Playback&&PC.bShowMouseCursor==Live.UsingPad)PC.SetShowMouseCursor(!Live.UsingPad);
    Hover=!Live.UsingPad&&Mouse?Board.Pick(X,Y):INDEX_NONE;
    const int32 Hit=Click?Hover:INDEX_NONE;
    const bool Back=Press(EKeys::Escape)||Press(EKeys::RightMouseButton)||Press(EKeys::Gamepad_FaceButton_Right);
    const bool Guide=Press(EKeys::F1)||Press(EKeys::Gamepad_Special_Right);
    const bool Accept=Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom);
    const bool Left=Press(EKeys::Left)||Press(EKeys::Gamepad_DPad_Left);
    const bool Right=Press(EKeys::Right)||Press(EKeys::Gamepad_DPad_Right);
    const bool Up=Press(EKeys::Up)||Press(EKeys::Gamepad_DPad_Up);
    const bool Downward=Press(EKeys::Down)||Press(EKeys::Gamepad_DPad_Down);
    const bool Language=Press(EKeys::P)||Press(EKeys::Gamepad_LeftThumbstick);
    if(Panel!=EPanel::None)
    {
        if(Back||Guide||Hit==UI::Dismiss||Press(EKeys::Tab)){Open(EPanel::None);return;}
        if(Language){Choose(Live,PC,UI::Language);return;}
        if(Panel==EPanel::Help)
        {
            if(Accept)Open(EPanel::None);
            return;
        }
        if(Hit!=INDEX_NONE){Choose(Live,PC,Hit);return;}
        if(Panel==EPanel::Quit)
        {
            if(Left||Right)Row=1-Row;
            if(Accept)Choose(Live,PC,Row==0?UI::Cancel:UI::Confirm);
            return;
        }
        const int32 Jump=int32(Downward)-int32(Up)-Wheel;
        if(Jump)Row=(Row+Jump+Count())%Count();
        if(Left||Press(EKeys::PageUp)||Press(EKeys::Gamepad_LeftShoulder))Choose(Live,PC,UI::PrevPage);
        if(Right||Press(EKeys::PageDown)||Press(EKeys::Gamepad_RightShoulder))Choose(Live,PC,UI::NextPage);
        if(Accept)Choose(Live,PC,UI::FirstRow+Row%8);
        return;
    }

    const int32 WasTake=Take;
    const bool WasPlaying=Playing;
    if(Click)Drag=Hover==INDEX_NONE?UI::Orbit:Hover;
    else if(!Down(EKeys::LeftMouseButton))Drag=INDEX_NONE;
    if(Drag==UI::Timeline&&Mouse)
    {
        Playing=false;
        Seek(Board.Scrub(X,Last()));
    }
    const int32 Key=int32(Down(EKeys::Period)||Down(EKeys::Gamepad_RightShoulder))-
        int32(Down(EKeys::Comma)||Down(EKeys::Gamepad_LeftShoulder));
    const bool Tapped=Press(EKeys::Comma)||Press(EKeys::Period)||Press(EKeys::Gamepad_LeftShoulder)||Press(EKeys::Gamepad_RightShoulder);
    if(RepeatKey!=Key){RepeatKey=Key;Repeat=.31f;}
    else Repeat-=Dt;
    int32 Button=Hit;
    if(Back)Button=UI::Leave;
    else if(Guide)Button=UI::Help;
    else if(Language)Button=UI::Language;
    else if(Press(EKeys::Tab))Button=UI::Actors;
    else if(Press(EKeys::M))Button=UI::Motions;
    else if(Press(EKeys::One))Button=UI::Weapons;
    else if(Left||Right)Button=Right?UI::NextActor:UI::PrevActor;
    else if(Up||Downward)Button=Downward?UI::NextClip:UI::PrevClip;
    else if(Press(EKeys::F8)||Press(EKeys::Gamepad_Special_Left))Button=UI::Objects;
    else if(Press(EKeys::Q)||Press(EKeys::E)||Swap)Button=Press(EKeys::Q)||Gear<0?UI::SwapLeft:UI::SwapRight;
    else if(Press(EKeys::SpaceBar)||Accept)Button=UI::Play;
    else if(Press(EKeys::V)||Press(EKeys::Gamepad_FaceButton_Top))Button=UI::Speed;
    else if(Press(EKeys::Home)||Press(EKeys::Gamepad_FaceButton_Left))Button=UI::Replay;
    else if(Press(EKeys::F)||Press(EKeys::Gamepad_RightThumbstick))Button=UI::Detail;
    else if(Press(EKeys::R))Button=UI::Reset;
    else if(Press(EKeys::C)||Turned)
        Button=Step<0||Down(EKeys::LeftShift)||Down(EKeys::RightShift)?UI::AngleBack:UI::Angle;
    else if(Tapped||(Key&&Repeat<=0))
    {
        Button=Key>0||Press(EKeys::Period)||Press(EKeys::Gamepad_RightShoulder)?UI::Next:UI::Previous;
        if(!Tapped)Repeat=.044f;
    }
    if(Button!=INDEX_NONE)Choose(Live,PC,Button);
    if(Panel!=EPanel::None||Live.Gallery)return;
    const bool Dragging=Mouse&&Drag==UI::Orbit&&!Click;
    Orbit=FMath::UnwindDegrees(Orbit+Dt*108.f*(Turn+float(Down(EKeys::D))-float(Down(EKeys::A)))+
        (Dragging?float(Delta.X)*.32f:0.f));
    Pitch=FMath::Clamp(Pitch+Dt*68.f*(Tilt+float(Down(EKeys::W))-float(Down(EKeys::S)))-
        (Dragging?float(Delta.Y)*.24f:0.f),0.f,61.f);
    const float Keys=float(Down(EKeys::RightBracket))-float(Down(EKeys::LeftBracket));
    Zoom=FMath::Clamp(Zoom*FMath::Exp(float(Wheel)*.122f+(Push+Keys)*Dt),.58f,3.5f);
    if(Playing&&WasPlaying&&Take==WasTake&&Button!=UI::Replay)
    {
        Fraction+=float(Hz)*Rate()*Dt;
        const int32 Advance=FMath::FloorToInt(Fraction);
        Fraction-=Advance;
        if(Frame+Advance>Last())Cut=true;
        Frame=(Frame+Advance)%Samples.Num();
    }
    Aim(Live);
}

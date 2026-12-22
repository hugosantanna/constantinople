#include "YardShowcase.h"
#include "Yard.h"
#include "FolioTurntable.h"
#include "InterfaceStyle.h"
#include "YardAudio.h"
#include "Camera/CameraTypes.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "InputCoreTypes.h"
#include "Misc/CommandLine.h"

void FYardShowcase::Start(FName Item)
{
    Index=FMath::Max(0,Collection.Items().IndexOfByKey(Item));
    LastPointer=WalkPointer=FVector2D(-1.,-1.);
    ButtonHeld=false;Hover=INDEX_NONE;
    ResetView();
}

void FYardShowcase::ResetView()
{
    Yaw=Tilt=0.f;Zoom=1.f;AutoTurn=false;
    LastX=LastY=-1.f;
}

bool FYardShowcase::Place(FYard& Game,APlayerController& PC)
{
    int32 W=0,H=0;
    PC.GetViewportSize(W,H);
    APawn* Owner=PC.GetPawn();
    FMinimalViewInfo View;
    if(!Owner||!Collection.Items().IsValidIndex(Index)||
       !Collection.Show(*Owner,Collection.Items()[Index],Yaw,Zoom,W>0&&H>0?float(W)/H:16.f/9.f,Tilt)||
       !Collection.Camera(View))return false;
    Game.Eye=View.Location;Game.View=View.Rotation;Game.Lens=View.FOV;
    return true;
}

bool FYardShowcase::Tick(FYard& Game,APlayerController& PC,float Dt)
{
    auto Press=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    auto Down=[&](FKey K){return PC.IsInputKeyDown(K)?1.f:0.f;};
    auto Stick=[&](FKey K)
    {
        const float V=PC.GetInputAnalogKeyState(K);
        if(FMath::Abs(V)<.16f)return 0.f;
        Game.UsingPad=true;
        return V;
    };
    if(Press(EKeys::Escape)||Press(EKeys::RightMouseButton)||Press(EKeys::F8)||
        Press(EKeys::Gamepad_FaceButton_Right)||Press(EKeys::Gamepad_Special_Right))return false;
    const bool Prev=Press(EKeys::Gamepad_DPad_Left),Next=Press(EKeys::Gamepad_DPad_Right);
    const bool Rotate=Press(EKeys::Gamepad_FaceButton_Bottom),Reset=Press(EKeys::Gamepad_FaceButton_Top);
    const bool Folio=RegiaInterface::FolioActive();
    const bool Inspect=Folio&&Press(EKeys::Gamepad_RightThumbstick);
    const bool Translate=Folio&&Press(EKeys::Gamepad_FaceButton_Left);
    const bool PadInput=Prev||Next||Rotate||Reset||Inspect||Translate;
    if(PadInput)Game.UsingPad=true;
    float PX=0.f,PY=0.f;
    const bool Probe=Folio&&!Game.SaveEnabled&&WalkPointer.X>=0.;
    const bool Mouse=Probe||PC.GetMousePosition(PX,PY);
    if(Probe){PX=float(WalkPointer.X);PY=float(WalkPointer.Y);}
    const bool Moved=Mouse&&LastPointer.X>=0.&&FVector2D::DistSquared(LastPointer,FVector2D(PX,PY))>1.;
    if(Mouse)LastPointer=FVector2D(PX,PY);
    const bool Click=Press(EKeys::LeftMouseButton);
    if(Folio&&(Click||Press(EKeys::F)||Press(EKeys::P)||(!PadInput&&Moved)))Game.UsingPad=false;
    int32 SX=0,SY=0;
    if(Folio)PC.GetViewportSize(SX,SY);
    Hover=Folio&&!Game.UsingPad&&Mouse?FolioTurntable::FLayout(SX,SY).Pick(PX,PY):INDEX_NONE;
    const int32 Hit=Click?Hover:INDEX_NONE;
    if(Hit==FolioTurntable::Back)return false;
    if(Click)ButtonHeld=Hit!=INDEX_NONE;
    else if(!Down(EKeys::LeftMouseButton))ButtonHeld=false;
    const bool Up=Press(EKeys::MouseScrollUp),Lower=Press(EKeys::MouseScrollDown);
    if(Up||Lower||Press(EKeys::R)||Press(EKeys::SpaceBar)||Press(EKeys::Left)||Press(EKeys::Right)||
        Down(EKeys::LeftMouseButton)||Down(EKeys::A)||Down(EKeys::D)||Down(EKeys::W)||Down(EKeys::S))Game.UsingPad=false;
    if(Translate||Press(EKeys::P)||Hit==FolioTurntable::Language)Game.Portuguese=!Game.Portuguese;
    const int32 Delta=int32(Next||Press(EKeys::Right)||Hit==FolioTurntable::Next)-
        int32(Prev||Press(EKeys::Left)||Hit==FolioTurntable::Previous);
    if(Delta)
    {
        const int32 Count=Collection.Items().Num();
        for(int32 Try=0;Try<Count;++Try)
        {
            Index=(Index+Delta+Count)%Count;
            const FName Id=Collection.Items()[Index];
            const auto* Piece=Game.Items.Find(Id);
            if(!Piece||Piece->Price>=0||Game.Profile.Owned.Contains(Id)||Game.Models||
               FParse::Param(FCommandLine::Get(),TEXT("YardGallery")))break;
        }
        const bool Turning=AutoTurn;
        ResetView();
        AutoTurn=Turning;
    }
    if(Rotate||Press(EKeys::SpaceBar)||Hit==FolioTurntable::Spin)AutoTurn=!AutoTurn;
    if(Inspect||(Folio&&Press(EKeys::F))||Hit==FolioTurntable::Detail)Zoom=Zoom>1.15f?1.f:2.2f;
    const float Y=Stick(EKeys::Gamepad_RightY)+Down(EKeys::W)-Down(EKeys::S);
    const float X=Stick(EKeys::Gamepad_RightX)+Down(EKeys::D)-Down(EKeys::A);
    const float Push=Stick(EKeys::Gamepad_RightTriggerAxis)-Stick(EKeys::Gamepad_LeftTriggerAxis);
    if(X||Y)AutoTurn=false;
    Yaw+=Dt*(AutoTurn?32.f:X*112.f);
    Tilt+=Dt*Y*76.f;
    // A press begun on a control never turns into a model drag.
    if(!ButtonHeld&&Down(EKeys::LeftMouseButton)&&Mouse)
    {
        if(LastX>=0.f&&LastY>=0.f)
        {
            Yaw+=(PX-LastX)*.35f;Tilt+=(LastY-PY)*.24f;AutoTurn=false;
        }
        LastX=PX;LastY=PY;
    }
    else LastX=LastY=-1.f;
    Zoom=FMath::Clamp(Zoom*FMath::Exp((float(Up)-float(Lower))*.123f+Push*Dt),.56f,3.5f);
    Yaw=FMath::UnwindDegrees(Yaw);Tilt=FMath::Clamp(Tilt,-79.f,79.f);
    if(Reset||Press(EKeys::R)||Hit==FolioTurntable::Reset)ResetView();
    const bool Shown=Place(Game,PC);
    if(Game.Audio)Game.Audio->TryOn(Game,Shown?Collection.Items()[Index]:NAME_None,true);
    return Shown;
}

void FYardShowcase::Record(FYard& Game,APlayerController& PC,int32 Frame,FString& Log)
{
    constexpr int32 Span=24;
    const int32 F=FMath::Max(0,Frame),Count=Collection.Items().Num();
    Index=F/Span;
    const int32 InItem=F%Span;
    // Two twelve-frame halves ease onto the front and reverse. Starting
    // with the same face every time makes sheets directly comparable.
    const float U=float(InItem%12)/12.f;
    Yaw=180.f*((InItem>=12?1.f:0.f)+U*U*(3.f-2.f*U));
    const bool Good=Place(Game,PC)&&!Game.SaveEnabled&&Collection.Triangles()>0&&
        !Collection.Extent().ContainsNaN()&&Collection.Extent().GetMax()>1.f;
    if(!Good&&!Log.Contains(TEXT("FAILED turntable")))
        Log+=FString::Printf(TEXT("FAILED turntable mesh frame=%d\n"),Frame);
    if(Frame>=0&&InItem==0&&Index<Count)
    {
        const auto Id=Collection.Items()[Index];
        Log+=FString::Printf(TEXT("piece %d %s triangles=%d extent=%s\n"),Index,*Id.ToString(),
            Collection.Triangles(),*Collection.Extent().ToString());
    }
    if(Frame==Count*Span-1&&Good&&!Log.Contains(TEXT("FAILED")))
        Log+=FString::Printf(TEXT("PASS turntable %d\n"),Count);
}

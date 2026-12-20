#include "StreetTalk.h"
#include "DistrictMode.h"
#include "YardJournal.h"
#include "ChapterRun.h"
#include "Passers.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

namespace
{
void TalkCursor(APlayerController& PC,bool Show)
{
    if(PC.bShowMouseCursor==Show)return;
    PC.SetShowMouseCursor(Show);
    if(Show)PC.SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
        .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
    else PC.SetInputMode(FInputModeGameOnly());
}
}

bool ADistrictMode::SpeakTo(FName Who,AVisitor& Visitor,APlayerController& PC,bool Pad)
{
    if(!Journal||!Chapter||Conversation||!FStreetTalk::Knows(Who))return false;
    if(Who=="seller"&&Pedestrians.IsValid())Pedestrians->EndGreeting();
    Conversation=MakeShared<FStreetTalk>();
    auto& T=*Conversation;
    T.Who=Who;
    T.View.Pad=Pad;
    T.Carrying=Trade.bBread;
    T.Coins=Trade.Coins;
    T.Ending=Chapter->State.Choice;
    T.Compose(*Journal,bPortuguese);
    Intro=Journal->Flash=0.f;
    Visitor.GetCharacterMovement()->StopMovementImmediately();
    TalkCursor(PC,!Pad&&!bFilm);
    bSkipMouse=true;
    return true;
}

void ADistrictMode::Converse(AVisitor& Visitor,APlayerController& PC,float Dt)
{
    using EResult=FStreetTalk::EResult;
    const bool Before=bPortuguese;
    const EResult Result=Conversation->Handle(PC,*Journal,bPortuguese);
    if(Before!=bPortuguese&&!bFilm)SavePreferences();
    const bool Pad=Conversation->View.Pad;
    if(Result==EResult::Listening)
    {
        TalkCursor(PC,!Pad&&!bFilm);
        return;
    }
    Conversation.Reset();
    if(Pedestrians.IsValid())Pedestrians->EndGreeting();
    Chapter->Pad=Pad;
    bSkipMouse=true;
    if(Result==EResult::Journal)
    {
        Journal->Open=true;
        Journal->Confirm=false;
        Journal->Focus=0;
        Journal->Pad=Pad;
        Journal->Flash=0.f;
        Journal->Compose(bPortuguese);
    }
    TalkCursor(PC,Journal->Open&&!Journal->Choices.IsEmpty()&&!Pad&&!bFilm);
    if(Result==EResult::Bread)
    {
        FRegiaInput Order;
        Order.Use=true;
        Order.Pad=Pad;
        Deal(&Visitor,&PC,Dt,Order);
    }
}

FStreetTalk::EResult FStreetTalk::Handle(APlayerController& PC,FYardJournal& Journal,bool& PT)
{
    auto Press=[&PC](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    if(Press(EKeys::Escape)||Press(EKeys::RightMouseButton)||Press(EKeys::Gamepad_FaceButton_Right))
    {
        View.Pad=Press(EKeys::Gamepad_FaceButton_Right);
        return EResult::Leave;
    }
    if(Press(EKeys::P))
    {
        PT=!PT;
        Journal.Compose(PT);
        Compose(Journal,PT);
        Pointer=FVector2D(-1.,-1.);
        return EResult::Listening;
    }
    const bool Click=Press(EKeys::LeftMouseButton);
    float X=0.f,Y=0.f;
    if(PC.GetMousePosition(X,Y))
    {
        const FVector2D Now(X,Y);
        if(Click||(Pointer.X>=0.&&!Pointer.Equals(Now,.5)))
        {
            int32 W=0,H=0;
            PC.GetViewportSize(W,H);
            const int32 Hit=View.ChoiceAt(X,Y,W,H);
            if(Replies.IsValidIndex(Hit))
            {
                View.Focus=Hit;
                View.Pad=false;
            }
            if(Click)return Choose(Journal,Hit);
        }
        Pointer=Now;
    }
    if(Click)return EResult::Listening;
    static const FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four};
    for(int32 I=0;I<UE_ARRAY_COUNT(Keys);++I)if(Press(Keys[I]))
    {
        View.Pad=false;
        return Choose(Journal,I);
    }
    const bool PadUp=Press(EKeys::Gamepad_DPad_Up)||Press(EKeys::Gamepad_DPad_Left);
    const bool PadDown=Press(EKeys::Gamepad_DPad_Down)||Press(EKeys::Gamepad_DPad_Right);
    const bool Up=PadUp||Press(EKeys::Up)||Press(EKeys::Left)||Press(EKeys::MouseScrollUp);
    const bool Down=PadDown||Press(EKeys::Down)||Press(EKeys::Right)||Press(EKeys::MouseScrollDown);
    if((Up||Down)&&!Replies.IsEmpty())
    {
        View.Pad=PadUp||PadDown;
        View.Focus=(View.Focus+(Down?1:-1)+Replies.Num())%Replies.Num();
    }
    else if(Press(EKeys::Enter)||Press(EKeys::E)||Press(EKeys::Gamepad_FaceButton_Bottom))
    {
        View.Pad=Press(EKeys::Gamepad_FaceButton_Bottom);
        return Choose(Journal,View.Focus);
    }
    return EResult::Listening;
}

FStreetTalk::EResult FStreetTalk::Choose(FYardJournal& J,int32 Index)
{
    if(!Replies.IsValidIndex(Index))return EResult::Listening;
    const auto Pick=Replies[Index];
    if(Pick==EReply::Leave)return EResult::Leave;
    if(Pick==EReply::Journal)return EResult::Journal;
    if(Pick==EReply::Bread)return EResult::Bread;
    if(Who=="Anna"||Who=="Leontios")
    {
        if(Pick==EReply::TakeNote&&J.Stage==0)J.Choose(View.PT);
        if((Pick==EReply::Thread&&J.Stage==1)||(Pick==EReply::Seal&&J.Stage==4))
            J.Hear(Who.ToString(),View.PT);
    }
    Topic=Pick;
    View.Focus=0;
    Pointer=FVector2D(-1.,-1.);
    Compose(J,View.PT);
    return EResult::Listening;
}

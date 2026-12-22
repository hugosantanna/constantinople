#include "PauseMenu.h"
#include "InterfaceStyle.h"
#include "Delve.h"
#include "Arrival.h"
#include "ChapterRun.h"
#include "CryptResident.h"
#include "DistrictMode.h"
#include "YardJournal.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "InputCoreTypes.h"

namespace RegiaPause
{
    static void Cursor(APlayerController& PC,bool Visible)
    {
        PC.SetShowMouseCursor(Visible);
        if(Visible)
            PC.SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
                .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        else PC.SetInputMode(FInputModeGameOnly());
    }

    static int32 Closest(const RegiaGuide::FPreferences& Pref,int32 Key,float Wanted)
    {
        auto Option=Pref;
        float Error=MAX_flt;
        int32 Result=0;
        for(int32 I=0;I<Option.Count(Key);++I)
        {
            Option.Values[Key]=I;
            const float E=FMath::Abs(Option.Get(Key)-Wanted);
            if(E<Error){Error=E;Result=I;}
        }
        return Result;
    }

    static int32 Rows(int32 Page)
    {
        switch(Page){case 0:return 5;case 1:return 7;case 2:return 1;default:return 2;}
    }

    static int32 MouseAt(float Fraction)
    {
        return 25+5*FMath::RoundToInt(55.f*FMath::Clamp(Fraction,0.f,1.f));
    }
}

void FRegiaPause::Pull(const ADistrictMode& Mode)
{
    const auto& Pref=Mode.Preferences;
    View.Mouse=Pref.MousePercent;
    View.Invert=Pref.InvertMouse;
    View.Stick=FMath::RoundToInt(Pref.Get(RegiaGuide::Speed)*100.f);
    View.Volume=FMath::RoundToInt(Pref.Get(RegiaGuide::Volume)*100.f);
    View.Lens=FMath::RoundToInt(Pref.Get(RegiaGuide::Lens));
}

void FRegiaPause::Commit(ADistrictMode& Mode)
{
    if(!Dirty)return;
    View.SaveError=!Mode.SavePreferences();
    Dirty=View.SaveError;
    View.Pending=false;
    View.Saved=!Dirty;
}

void FRegiaPause::Change(ADistrictMode& Mode,AVisitor& Visitor,int32 Delta,float Fraction)
{
    auto& Pref=Mode.Preferences;
    const auto Before=Pref;
    const int32 Keys[]={RegiaGuide::Speed,RegiaGuide::Volume,RegiaGuide::Lens};
    if(View.Row==0)
        Pref.MousePercent=Fraction>=0.f?RegiaPause::MouseAt(Fraction):FMath::Clamp(Pref.MousePercent+Delta*5,25,300);
    else if(View.Row==1)Pref.InvertMouse=!Pref.InvertMouse;
    else if(View.Row>=2&&View.Row<=4)
    {
        const int32 Key=Keys[View.Row-2];
        const float Low[]={.4f,0.f,65.f},High[]={2.2f,1.f,103.f};
        Pref.Values[Key]=Fraction>=0.f?
            RegiaPause::Closest(Pref,Key,FMath::Lerp(Low[View.Row-2],High[View.Row-2],Fraction)):
            FMath::Clamp(Pref.Values[Key]+Delta,0,Pref.Count(Key)-1);
    }
    else if(View.Row==5)
    {
        const RegiaGuide::FPreferences Defaults;
        Pref.MousePercent=Defaults.MousePercent;
        Pref.InvertMouse=Defaults.InvertMouse;
        for(const int32 Key:Keys)Pref.Values[Key]=Defaults.Values[Key];
    }
    else return;
    bool Changed=Before.InvertMouse!=Pref.InvertMouse||Before.MousePercent!=Pref.MousePercent;
    for(const int32 Key:Keys)Changed|=Before.Values[Key]!=Pref.Values[Key];
    if(!Changed)return;
    if(Before.Values[RegiaGuide::Volume]!=Pref.Values[RegiaGuide::Volume]||
       Before.Values[RegiaGuide::Lens]!=Pref.Values[RegiaGuide::Lens])Mode.ApplyPreferences(&Visitor);
    Dirty=true;View.Pending=Dragging;View.Saved=false;
    Pull(Mode);
    if(!Dragging)Commit(Mode);
}

void FRegiaPause::Navigate(int32 Move)
{
    const int32 Rows=RegiaPause::Rows(View.Page);
    do View.Row=(View.Row+Move+Rows)%Rows;
    while(Move!=0&&View.Page==0&&View.Row==3&&!View.CanLeave&&!View.Opening);
}

void FRegiaPause::Close(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC,bool Leave)
{
    Commit(Mode);
    if(PausedWorld&&PC.IsPaused()&&!PC.SetPause(false))return;
    if(View.Opening&&PC.PlayerCameraManager)PC.PlayerCameraManager->SetGameCameraCutThisFrame();
    PausedWorld=Open=Dragging=false;
    AwaitRelease=true;
    RegiaPause::Cursor(PC,PreviousCursor);
    // The city pause layer may have installed GameOnly for a controller.
    // Reinstall the vault's shared mouse and stick mode on the next tick.
    if(Mode.Yard&&Mode.Yard->Vault)Mode.Yard->Cursor=false;
    Mode.bSkipMouse=true;
    // Consume the click or face button that dismissed the overlay. The
    // underlying conversation or fighter must never see it as an action.
    PC.FlushPressedKeys();
    if(!Leave||!View.CanLeave)return;
    if(Mode.Chapter&&Mode.Chapter->Active)Mode.Chapter->Return(Mode,Visitor,PC);
    else if(Mode.Yard)Mode.Yard->Leave();
}

bool FRegiaPause::Handle(ADistrictMode& Mode,AVisitor& Visitor,APlayerController& PC)
{
    auto Press=[&](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    const bool Menu=Press(EKeys::Gamepad_Special_Right);
    const bool Esc=Press(EKeys::Escape);
    // When the world switches tick groups the same player input update can
    // be observed on both sides of the pause. Consume one physical press.
    if(AwaitRelease)
    {
        if(Esc||Menu||PC.IsInputKeyDown(EKeys::Escape)||PC.IsInputKeyDown(EKeys::Gamepad_Special_Right))return true;
        AwaitRelease=false;
    }
    if(!Open)
    {
        const bool Opening=StartAtHome;
        if(Mode.bInBackground)return StartAtHome;
        if(!Esc&&!Menu&&!Opening)return false;
        if(Esc&&Mode.Yard&&Mode.Yard->Vault&&Mode.Yard->Vault->CloseOverlay())
        {
            AwaitRelease=true;PC.FlushPressedKeys();
            return true;
        }
        // Give an open subview one Back press before opening the pause screen.
        const bool InChapter=Mode.Chapter&&Mode.Chapter->Active;
        if(InChapter&&Mode.bMap)return false;
        const bool Landing=Mode.Arrival&&!Mode.Arrival->Complete;
        if(!InChapter&&!Landing&&(Mode.bOptions||Mode.bMap||Mode.bHelp||Mode.Study.bOpen||Mode.Trade.Active()||
           Mode.GalataIndex>=0||Mode.Reading!=INDEX_NONE||(Mode.Journal&&Mode.Journal->Open)||
           (Mode.Chapter&&Mode.Chapter->Book.Open)||
           (Mode.Yard&&(Mode.Yard->Gallery||Mode.Yard->Review||Mode.Yard->Page!="arena"))))
            return false;
        View=FRegiaPauseView{};
        View.SaveError=Dirty;
        View.Pad=Menu;View.PT=Mode.Yard?Mode.Yard->Portuguese:Mode.bPortuguese;
        View.MilionWalk=Mode.IsMilionWalk()&&!Mode.Yard&&!Mode.BelowHill();
        if(Mode.Yard&&!Landing)Mode.Yard->Input[0]=FYardIntent{};
        if(Mode.Yard&&Mode.Yard->Vault)Mode.Yard->Vault->Suspend();
        View.Chapter=InChapter;
        View.FirstHill=Mode.IsFirstHill();View.Cistern=Mode.BelowHill();
        View.SetChest(Mode.CryptHome.IsValid()&&!Mode.Yard&&!View.Cistern,
            Mode.CryptHome&&Mode.CryptHome->Run.IsValid());
        if(Mode.Yard&&Mode.Yard->Vault)
        {
            const auto& State=Mode.Yard->Vault->Read();
            View.Expedition=State.Expedition;
            View.Palace=State.Pack.PalaceSeed!=0;
            View.Banked=State.Phase==EDelvePhase::Won;
        }
        View.CanLeave=InChapter||(!Landing&&Mode.Yard.IsValid());
        StartAtHome=false;
        View.Opening=Opening;
        if(Opening&&View.HasChest)
        {
            const auto& Resident=Mode.CryptHome->Run->Read();
            View.HomeWeapon=Resident.Equipped;
            View.HomeRank=Resident.Ranks[Resident.Equipped];
            View.BestFloor=Resident.BestFloor;
            View.Returns=Resident.Returns;
        }
        if(Opening)View.Scene=View.PT?TEXT("Sob Dafne"):TEXT("Beneath Daphne");
        else if(Landing)View.Scene=View.PT?TEXT("Porto de Mangana"):TEXT("Mangana Harbour");
        else if(InChapter&&Mode.Chapter->Outside)View.Scene=View.PT?TEXT("Alto vale do Lico"):TEXT("Upper Lykos Valley");
        else if(InChapter&&Mode.Chapter->Under)View.Scene=View.PT?TEXT("Cripta de Santa Tecla"):TEXT("Saint Thekla’s crypt");
        else if(InChapter)View.Scene=View.PT?TEXT("Santa Tecla"):TEXT("Saint Thekla’s");
        else if(View.Palace)View.Scene=View.PT?TEXT("Sob Dafne"):TEXT("Beneath Daphne");
        else if(Mode.Yard&&Mode.Yard->Vault)View.Scene=View.PT?TEXT("A cripta do sino"):TEXT("The Bell Vault");
        else if(Mode.Yard)View.Scene=View.PT?TEXT("Pátio de Bronze"):TEXT("The Bronze Yard");
        else if(View.Cistern)View.Scene=View.PT?TEXT("Cisterna da Basílica"):TEXT("Basilica Cistern");
        else View.Scene=View.PT?TEXT("Ruas da cidade"):TEXT("City streets");
        PreviousCursor=PC.bShowMouseCursor;
        Pull(Mode);
        Dragging=false;
        LastMouse=FVector2D(-1.,-1.);
        PausedWorld=PC.SetPause(true);
        Open=true;
        AwaitRelease=true;
        RegiaPause::Cursor(PC,!Menu);
        return true;
    }
    if(Mode.bInBackground)return true;
    const bool PadBack=Press(EKeys::Gamepad_FaceButton_Right);
    const bool PadAccept=Press(EKeys::Gamepad_FaceButton_Bottom);
    const int32 PadX=int32(Press(EKeys::Gamepad_DPad_Right))-int32(Press(EKeys::Gamepad_DPad_Left));
    const int32 PadY=int32(Press(EKeys::Gamepad_DPad_Down))-int32(Press(EKeys::Gamepad_DPad_Up));
    const bool Enter=Press(EKeys::Enter);
    const int32 Horizontal=PadX+int32(Press(EKeys::Right))-int32(Press(EKeys::Left));
    const int32 Vertical=PadY+int32(Press(EKeys::Down))-int32(Press(EKeys::Up));
    const int32 Wheel=int32(Press(EKeys::MouseScrollUp))-int32(Press(EKeys::MouseScrollDown));
    const bool Click=Press(EKeys::LeftMouseButton);
    float X=0,Y=0,Part=-1.f;
    const bool Replaying=Mode.bFilm&&Mode.FilmShot=="TestOpening";
    bool HasMouse=!Replaying&&PC.GetMousePosition(X,Y);
    if(Replaying&&WalkButton!=INDEX_NONE)
    {
        int32 SX=0,SY=0;
        PC.GetViewportSize(SX,SY);
        const auto Target=View.ButtonPoint(SX,SY,WalkButton);
        X=Target.X;Y=Target.Y;HasMouse=true;
    }
    const bool Moved=HasMouse&&LastMouse.X>=0.&&FVector2D::DistSquared(LastMouse,FVector2D(X,Y))>1.;
    if(HasMouse)LastMouse=FVector2D(X,Y);
    if(PadBack||PadAccept||PadX||PadY||Menu)View.Pad=true;
    else if(Click||Enter||Horizontal||Vertical||Wheel||Moved)View.Pad=false;
    if(PC.bShowMouseCursor==View.Pad)RegiaPause::Cursor(PC,!View.Pad);

    auto Page=[&](int32 Number,int32 Focus=0)
    {
        Commit(Mode);
        View.Page=Number;View.Row=Focus;Dragging=false;
    };
    if(Esc||PadBack||Menu||Press(EKeys::RightMouseButton))
    {
        if(View.Page==0&&View.Opening)Page(3);
        else if(View.Page==0)Close(Mode,Visitor,PC);
        else Page(0,View.Page==3?4:View.Page==4?3:View.Page);
        return true;
    }
    int32 W=0,H=0;
    PC.GetViewportSize(W,H);
    const int32 Hit=HasMouse&&W>0&&H>0?View.Hit(W,H,X,Y,Part):INDEX_NONE;
    if(Dragging)
    {
        if(!PC.IsInputKeyDown(EKeys::LeftMouseButton)||!HasMouse||View.Pad)
        {
            Dragging=false;Commit(Mode);
        }
        else if(W>0&&H>0)Change(Mode,Visitor,0,View.FractionForDrag(W,H,X,DragRow));
        return true;
    }
    if(RegiaInterface::FolioActive()&&View.Page==1)
    {
        const bool Shoulder=Press(EKeys::Gamepad_LeftShoulder)||Press(EKeys::Gamepad_RightShoulder);
        if(Shoulder||Press(EKeys::Tab))
        {
            View.Pad=Shoulder;
            if(PC.bShowMouseCursor==Shoulder)RegiaPause::Cursor(PC,!Shoulder);
            View.Row=View.Row<3?3:0;
            return true;
        }
    }
    if(Hit!=INDEX_NONE&&(Click||Moved||Wheel)&&!View.Pad)View.Row=Hit;
    if(Vertical)Navigate(Vertical>0?1:-1);
    const bool Adjust=View.Page==1&&View.Row<5;
    if(Wheel||Horizontal)
    {
        const int32 Direction=(Wheel?Wheel:Horizontal)>0?1:-1;
        if(Adjust)Change(Mode,Visitor,Direction,-1.f);
        else if(Wheel)Navigate(-Direction);
        else if(View.Page==3||View.Page==4)View.Row=1-View.Row;
        else if(View.Page==1&&View.Row>=5)View.Row=View.Row==5?6:5;
        return true;
    }
    if(Click&&Hit!=INDEX_NONE&&Adjust&&Part>=0.f&&View.Row!=1)
    {
        Dragging=true;DragRow=View.Row;
        Change(Mode,Visitor,0,Part);
        return true;
    }
    if(View.Opening&&View.Page==0&&(Press(EKeys::P)||
        (View.Row==3&&(Enter||PadAccept||(Click&&Hit==3)))))
    {
        Mode.bPortuguese=View.PT=!View.PT;
        View.Scene=View.PT?TEXT("Sob Dafne"):TEXT("Beneath Daphne");
        if(!Mode.bFilm){Dirty=true;Commit(Mode);}
        return true;
    }
    if(!(Enter||PadAccept||(Click&&Hit!=INDEX_NONE)))return true;
    if(View.Page==0)
    {
        if(View.Row==0)Close(Mode,Visitor,PC);
        else if(View.Row==3&&View.CanLeave)Page(4);
        else if(View.Row==4)Page(3);
        else if(View.Row==1||View.Row==2)Page(View.Row);
    }
    else if(View.Page==1)
    {
        if(View.Row==6)Page(0,1);
        else if(!Click||View.Row==1||View.Row==5)Change(Mode,Visitor,1,-1.f);
    }
    else if(View.Page==2)Page(0,2);
    else if(View.Row==0)Page(0,View.Page==3?4:3);
    else if(View.Page==4)Close(Mode,Visitor,PC,true);
    else if(View.Page==3)
    {
        Commit(Mode);
        if(!Mode.bFilm)RequestEngineExit(TEXT("Confirmed from pause menu"));
    }
    return true;
}

bool FRegiaPause::Verify(FString& Notes)
{
    bool OK=FRegiaPauseView::VerifyTargets(Notes);
    FRegiaPause Test;
    for(bool Resident:{false,true})for(bool Available:{false,true})
    {
        Test.View.SetChest(Resident,Available);
        OK&=Test.View.HasChest==(Resident&&Available)&&Test.View.ChestUnavailable==(Resident&&!Available);
    }
    Test.View.SetChest(false,false);
    Test.Navigate(-1);OK&=Test.View.Row==4;
    Test.Navigate(-1);OK&=Test.View.Row==2;
    Test.Navigate(1);OK&=Test.View.Row==4;
    Test.View.CanLeave=true;
    Test.Navigate(-1);OK&=Test.View.Row==3;
    Test.View.Page=1;
    Test.View.Row=0;
    Test.Navigate(-1);OK&=Test.View.Row==6;
    Test.Navigate(1);OK&=Test.View.Row==0;
    for(int32 I=0;I<=55;++I)OK&=RegiaPause::MouseAt(I/55.f)==25+I*5;
    OK&=RegiaPause::MouseAt(-2.f)==25&&RegiaPause::MouseAt(2.f)==300;
    RegiaGuide::FPreferences Control;
    Control.MousePercent=175;
    Control.InvertMouse=true;
    OK&=Control.VerticalMouseScale()==-1.75f&&Control.MouseScale()==1.75f&&Control.Get(RegiaGuide::Speed)==1.f;
    for(int32 K:{int32(RegiaGuide::Lens),int32(RegiaGuide::Speed),int32(RegiaGuide::Volume)})
        for(int32 I=0;I<Control.Count(K);++I)
        {
            Control.Values[K]=I;
            OK&=RegiaPause::Closest(Control,K,Control.Get(K))==I;
        }
    Notes+=OK?TEXT("PASS pause settings and navigation\n"):TEXT("FAILED pause settings and navigation\n");
    return OK;
}

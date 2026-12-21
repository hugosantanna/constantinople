#include "YardStudio.h"
#include "YardHunt.h"
#include "IronStudio.h"
#include "InterfaceStyle.h"
#include "GameFramework/PlayerController.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonSerializer.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

FString FYardReview::Export()const
{
    auto J=MakeShared<FJsonObject>();
    J->SetNumberField(TEXT("version"),1);
    J->SetStringField(TEXT("weapon"),Base.Gear.FindRef("weapon").ToString());
    J->SetStringField(TEXT("trainer"),Base.Trainer.ToString());
    if(Base.Mode=="hunt")J->SetStringField(TEXT("quarry"),Base.Quarry.ToString());
    J->SetNumberField(TEXT("site"),Test.Site);
    J->SetNumberField(TEXT("frame"),Frame);
    J->SetNumberField(TEXT("framesPerSecond"),120);
    J->SetNumberField(TEXT("targetHP"),Test.Fighters[1].HP);
    J->SetNumberField(TEXT("visitorStamina"),Test.Fighters[0].Stamina);
    J->SetNumberField(TEXT("visitorMana"),Test.Fighters[0].Mana);
    J->SetStringField(TEXT("pose"),Test.Fighters[0].Action.Kind.ToString());
    for(int32 I=0;I<Count;++I)J->SetNumberField(Options[I].Name,Values[I]);
    FString Result;
    FJsonSerializer::Serialize(J,TJsonWriterFactory<>::Create(&Result));
    return Result;
}

bool FYardReview::Read(const FString& Json)
{
    TSharedPtr<FJsonObject> J;
    double Version=0,At=0;
    if(Json.Len()>8192||!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json),J)||
       !J.IsValid()||!J->TryGetNumberField(TEXT("version"),Version)||Version!=1.||
       !J->TryGetNumberField(TEXT("frame"),At)||!FMath::IsFinite(At)||At<0||At>LastFrame||
       At!=FMath::FloorToDouble(At))return false;
    float Candidate[Count];
    for(int32 I=0;I<Count;++I)
    {
        double N=0;
        const auto& S=Options[I];
        if(!J->TryGetNumberField(S.Name,N)||!FMath::IsFinite(N)||N<S.Low||N>S.High||
           N!=FMath::FloorToDouble(N)||FMath::Abs(FMath::Fmod(float(N)-S.Low,S.Step))>.0001f)return false;
        Candidate[I]=float(N);
    }
    // A preset holds sliders, never a save game. It can be replayed against
    // another weapon without trusting any equipment IDs from disk.
    for(int32 I=0;I<Count;++I)Values[I]=Candidate[I];
    Playing=false;Rewind=true;Fraction=0;
    Seek(int32(At));
    return true;
}

void FYardReview::File(bool Saving)
{
    auto& IO=IFileManager::Get();
    const FString& Path=StudyFile;
    FString Data;
    bool OK=false;
    if(Saving&&!Path.IsEmpty())
    {
        const FString Temp=Path+TEXT(".new");
        OK=IO.MakeDirectory(*FPaths::GetPath(Path),true)&&
           FFileHelper::SaveStringToFile(Export(),*Temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)&&
           (!IO.FileExists(*Path)||IO.Copy(*(Path+TEXT(".bak")),*Path)==COPY_OK)&&
           IO.Move(*Path,*Temp,true);
    }
    else if(!Path.IsEmpty())OK=IO.FileSize(*Path)>0&&IO.FileSize(*Path)<=8192&&FFileHelper::LoadFileToString(Data,*Path)&&Read(Data);
    FileError=!OK;
    if(OK)Message=Saving?(Test.Portuguese?TEXT("Estudo salvo"):TEXT("Study saved")):
        (Test.Portuguese?TEXT("Estudo aplicado"):TEXT("Study loaded"));
    else Message=Test.Portuguese?TEXT("Confira YardStudy.json"):TEXT("Check YardStudy.json");
    FlashTime=2.4f;
}

void FYardReview::IronInput(APlayerController& PC,bool Fast)
{
    namespace UI=IronStudio;
    const auto Press=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    const bool Pad=Press(EKeys::Gamepad_DPad_Up)||Press(EKeys::Gamepad_DPad_Down)||
        Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::Gamepad_DPad_Right)||
        Press(EKeys::Gamepad_RightShoulder)||Press(EKeys::Gamepad_LeftShoulder)||
        Press(EKeys::Gamepad_FaceButton_Bottom)||Press(EKeys::Gamepad_FaceButton_Left)||
        Press(EKeys::Gamepad_FaceButton_Top)||Press(EKeys::Gamepad_LeftThumbstick)||
        Press(EKeys::Gamepad_RightThumbstick)||Press(EKeys::Gamepad_RightTrigger)||
        Press(EKeys::Gamepad_Special_Right)||Press(EKeys::Gamepad_Special_Left);
    const bool Key=Press(EKeys::Up)||Press(EKeys::Down)||Press(EKeys::Left)||Press(EKeys::Right)||
        Press(EKeys::SpaceBar)||Press(EKeys::Tab)||Press(EKeys::R)||Press(EKeys::S)||Press(EKeys::L)||
        Press(EKeys::J)||Press(EKeys::Home)||Press(EKeys::Comma)||Press(EKeys::Period);
    int32 SX=0,SY=0;
    PC.GetViewportSize(SX,SY);
    const UI::FLayout Layout(SX,SY);
    float X=0,Y=0;
    const bool Probe=WalkPointer.X>=0.&&!Test.SaveEnabled;
    const bool Mouse=Probe||(!Test.Playback&&PC.GetMousePosition(X,Y));
    if(Probe){X=float(WalkPointer.X);Y=float(WalkPointer.Y);}
    const FVector2D Here(X,Y);
    const bool Moved=Mouse&&LastPointer.X>=0.&&FVector2D::DistSquared(LastPointer,Here)>1.;
    LastPointer=Mouse?Here:FVector2D(-1.,-1.);
    const int32 Wheel=int32(Press(EKeys::MouseScrollUp))-int32(Press(EKeys::MouseScrollDown));
    const bool Click=Press(EKeys::LeftMouseButton);
    if(Pad)Test.UsingPad=true;
    else if(Key||Click||Wheel||Moved)Test.UsingPad=false;
    if(!Test.Playback&&PC.bShowMouseCursor==Test.UsingPad)PC.SetShowMouseCursor(!Test.UsingPad);

    // Keyboard focus survives a stationary pointer. Only a press or scroll
    // selects a row. Dragging can continue outside the original track.
    if(!Mouse||Pad||Key||(!Click&&!PC.IsInputKeyDown(EKeys::LeftMouseButton)))Drag=INDEX_NONE;
    const bool Point=Mouse&&!Pad&&!Key&&!Test.UsingPad&&
        (Probe||Click||Moved||Wheel||Hover!=INDEX_NONE||Drag!=INDEX_NONE);
    Hover=Point?Layout.Pick(X,Y):INDEX_NONE;
    const int32 Hit=Click?Hover:INDEX_NONE;
    if(Press(EKeys::RightMouseButton)||Hit==UI::Back){ExitRequested=true;return;}
    if(Hit>=0&&Hit<Count)Selected=Hit;
    if(Hit==UI::Timeline||Hit==UI::Value)Drag=Hit;

    if(Drag==UI::Timeline)
    {
        Playing=false;Fraction=0;
        const int32 To=FMath::RoundToInt(Layout.Unit(UI::Timeline,X)*LastFrame);
        if(Frame!=To)Seek(To);
    }
    else if(Drag==UI::Value)
    {
        const auto& S=Options[Selected];
        const float Desired=S.Low+Layout.Unit(UI::Value,X)*(S.High-S.Low);
        Cycle(Selected,FMath::RoundToInt((Desired-Values[Selected])/S.Step));
    }
    else if(Wheel&&Hover==UI::Timeline)
    {
        Playing=false;Fraction=0;Seek(Frame+Wheel*(Fast?12:1));
    }
    else if(Hit==UI::Less||Hit==UI::More||
            (Wheel&&((Hover>=0&&Hover<Count)||(Hover>=UI::Less&&Hover<=UI::More))))
    {
        if(Hover>=0&&Hover<Count)Selected=Hover;
        const int32 Steps=Hit==UI::Less?-1:Hit==UI::More?1:Wheel;
        Cycle(Selected,Steps*(Fast&&Selected>Reply?5:1));
    }
    else if((Hit==UI::BankA&&Second)||(Hit==UI::BankB&&!Second))Swap();
    else if(Hit==UI::Reset||Press(EKeys::Gamepad_FaceButton_Top)){Defaults();Seek(Frame);}
    else if((Hit==UI::Save||Press(EKeys::Gamepad_Special_Left))&&!StudyFile.IsEmpty())File(true);
    else if((Hit==UI::Load||Press(EKeys::Gamepad_Special_Right))&&!StudyFile.IsEmpty())File(false);
    else if(Hit==UI::Play)Playing=!Playing;
    else if(Hit==UI::Beginning||Hit==UI::Previous||Hit==UI::Next||Press(EKeys::Gamepad_LeftThumbstick))
    {
        Playing=false;Fraction=0;
        Seek(Hit==UI::Previous||Hit==UI::Next?Frame+(Hit==UI::Next?1:-1)*(Fast?12:1):0);
    }
    else if(Hit==UI::Contact||Press(EKeys::J)||Press(EKeys::Gamepad_RightThumbstick))NextContact();
}

void FYardReview::Tick(APlayerController& PC,float Dt,float Aspect,bool Background)
{
    FlashTime=FMath::Max(0.f,FlashTime-Dt);
    PoseDt=0;
    if(Background){Playing=false;Hover=Drag=INDEX_NONE;return;}
    auto Press=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    const bool Iron=RegiaInterface::IronActive();
    const bool Shift=PC.IsInputKeyDown(EKeys::LeftShift)||PC.IsInputKeyDown(EKeys::RightShift)||
        (Iron&&PC.IsInputKeyDown(EKeys::Gamepad_RightTrigger));
    if(Iron){IronInput(PC,Shift);if(ExitRequested)return;}
    if(Press(EKeys::SpaceBar)||Press(EKeys::Gamepad_FaceButton_Bottom))Playing=!Playing;
    if(Press(EKeys::Tab)||Press(EKeys::Gamepad_FaceButton_Left))Swap();
    if(Press(EKeys::R)){Defaults();Seek(Frame);}
    if(Press(EKeys::S)&&(!Iron||!StudyFile.IsEmpty()))File(true);
    if(Press(EKeys::L)&&(!Iron||!StudyFile.IsEmpty()))File(false);
    if(Press(EKeys::Up)||Press(EKeys::Gamepad_DPad_Up))Selected=(Selected+Count-1)%Count;
    if(Press(EKeys::Down)||Press(EKeys::Gamepad_DPad_Down))Selected=(Selected+1)%Count;
    const int32 Amount=Shift&&Selected>Reply?5:1;
    if(Press(EKeys::Left)||Press(EKeys::Gamepad_DPad_Left))Cycle(Selected,-Amount);
    if(Press(EKeys::Right)||Press(EKeys::Gamepad_DPad_Right))Cycle(Selected,Amount);
    const bool Back=Press(EKeys::Comma)||Press(EKeys::Gamepad_LeftShoulder);
    const bool Ahead=Press(EKeys::Period)||Press(EKeys::Gamepad_RightShoulder);
    if(Ahead||Back||Press(EKeys::Home))
    {
        Playing=false;Fraction=0;
        Seek(Press(EKeys::Home)?0:Frame+(Ahead?1:-1)*(Shift?12:1));
    }
    if(Playing)
    {
        Fraction+=FMath::Clamp(Dt,0.f,.1f)*1.2f*Values[Tempo];
        const int32 Extra=FMath::FloorToInt(Fraction);
        Fraction-=Extra;
        if(Extra>0)Seek((Frame+Extra)%(LastFrame+1));
    }
    Aim(Aspect);
}

bool FYardReview::Verify(FString& Report)
{
    if(RegiaInterface::IronActive())
    {
        // Pick against a freshly sized board. Small viewports must expose
        // all controls and allow every tick / step without rounding drift.
        const FIntPoint Sizes[]={{960,1080},{960,720},{1024,768},{1280,720},{1280,800},
            {1366,768},{1440,900},{1600,900},{1920,1080},{1920,1200},{2560,1080},{2560,1440},{3440,1440}};
        for(const auto& Size:Sizes)
        {
            const IronStudio::FLayout L(Size.X,Size.Y);
            for(int32 Id=0;Id<IronStudio::ActionCount;++Id)
            {
                const auto B=L.Box(Id);
                if(B.X<0||B.Y<0||B.X+B.W>L.W||B.Y+B.H>L.H||
                   L.Pick(B.CX()*L.K,B.CY()*L.K)!=Id)return false;
            }
            for(int32 I=0;I<=LastFrame;++I)
            {
                const float X=L.Position(IronStudio::Timeline,float(I)/LastFrame)*L.K;
                if(FMath::RoundToInt(L.Unit(IronStudio::Timeline,X)*LastFrame)!=I)return false;
            }
            for(const auto& S:Options)for(float V=S.Low;V<=S.High;V+=S.Step)
            {
                const float X=L.Position(IronStudio::Value,(V-S.Low)/(S.High-S.Low))*L.K;
                const float RoundTrip=S.Low+L.Unit(IronStudio::Value,X)*(S.High-S.Low);
                if(!FMath::IsNearlyEqual(V,RoundTrip,.001f))return false;
            }
        }
        Report+=TEXT("Study controls, tick scrub and slider steps passed at 13 sizes.\n");
    }
    FYard Live;
    Live.SaveEnabled=false;Live.Sound=false;Live.Init();Live.SetSite(0);Live.Fight();
    const float Original=Live.Fighters[0].Stamina;
    const int32 Coins=Live.Profile.Coins;
    FYardReview R;R.Start(Live);R.Seek(149);
    const float Struck=R.Test.Fighters[1].HP;
    Report+=FString::Printf(TEXT("Study target %.2f / %.2f at %d\n"),Struck,R.Test.Fighters[1].Stats.HP,R.Frame);
    if(Struck>=R.Test.Fighters[1].Stats.HP||R.Test.SaveEnabled||R.Test.Sound)return false;
    if(RegiaInterface::IronActive())
    {
        if(R.Contacts.IsEmpty())return false;
        const int32 HitAt=R.Contacts[0].Frame;
        R.Seek(0);R.NextContact();
        if(R.Frame!=HitAt||R.Playing||R.Contacts.IsEmpty()||R.Contacts.Last().Frame!=HitAt)return false;
        Report+=FString::Printf(TEXT("Study jumped to first contact F%03d.\n"),HitAt);
    }
    R.Seek(12);R.Seek(149);
    if(R.Test.Fighters[1].HP!=Struck)return false;
    R.Cycle(Pierce,7);
    Report+=FString::Printf(TEXT("Study target after pierce %.2f\n"),R.Test.Fighters[1].HP);
    if(R.Test.Fighters[1].HP>=Struck)return false;
    const FString Evidence=R.Export();
    R.Swap();
    if(R.Test.Fighters[1].HP!=Struck||!R.Read(Evidence)||R.Playing||R.Frame!=149||R.Values[Pierce]!=35)return false;
    Report+=TEXT("Study rewound and loaded from JSON.\n");
    if(R.Read(TEXT("{}"))||R.Values[Pierce]!=35)return false;
    for(int32 I=0;I<8;++I)
    {
        R.Values[Move]=float(I);
        R.Values[Reply]=float(I%5);
        R.Rewind=true;R.Seek(LastFrame);R.Aim(4.f/3.f);
        if(R.Test.Eye.ContainsNaN()||R.Test.Fighters[0].Feet.ContainsNaN())return false;
    }
    if(Live.Profile.Coins!=Coins||Live.Fighters[0].Stamina!=Original||Live.Clock!=0||Live.Wins!=0)return false;
    for(const auto& Q:YardHunt::All())
    {
        Live.Profile.Mode="hunt";Live.Profile.Quarry=Q.Id;
        Live.Fight();R.Start(Live);R.Seek(37);
        const auto& Foe=R.Test.Fighters[1];
        auto Rejected=[&](const TCHAR* Step)
        {
            Report+=FString::Printf(TEXT("Study failed on %s during %s at tick %d, action %s, mana %.2f.\n"),
                *Q.Id.ToString(),Step,R.Frame,*Foe.Action.Kind.ToString(),Foe.Mana);
            return false;
        };
        if(!R.Test.Hunting()||Foe.Creature!=Q.Id||Foe.Action.Kind!="heavy")return Rejected(TEXT("heavy"));
        R.Cycle(Reply,-1);
        if(Foe.Action.Spell!=Q.Spell||!R.Export().Contains(TEXT("\"quarry\"")))return Rejected(TEXT("spell"));
        R.Cycle(Reply,-1);
        if(Foe.Action.Kind!="light"||Live.Fighters[1].Action.Kind!="idle")return Rejected(TEXT("light"));
        R.Cycle(Reply,3);
        if(Q.Id=="hound"&&(Foe.Mana>=R.Test.Spells.FindChecked(Q.Spell).Cost||Live.Fighters[1].Mana!=17.f))
            return Rejected(TEXT("restore cold kiln"));
        R.Seek(LastFrame);
        if(R.Test.AICycle==0||Live.Clock!=0||!Live.Seals.IsEmpty())return Rejected(TEXT("AI isolation"));
    }
    Report+=TEXT("Combat study: damage, penetration, A/B, rewind, presets, hunt responses and live isolation passed.\n");
    return true;
}

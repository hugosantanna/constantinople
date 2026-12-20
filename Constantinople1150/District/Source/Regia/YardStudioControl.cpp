#include "YardStudio.h"
#include "YardHunt.h"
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
    const FString Folder=FolderOverride.IsEmpty()?FPaths::ProjectSavedDir()/TEXT("HagiaSophia"):FolderOverride;
    const FString Path=Folder/TEXT("YardStudy.json");
    FString Data;
    bool OK=false;
    if(Saving)
    {
        const FString Temp=Path+TEXT(".new");
        OK=IO.MakeDirectory(*Folder,true)&&
           FFileHelper::SaveStringToFile(Export(),*Temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)&&
           (!IO.FileExists(*Path)||IO.Copy(*(Path+TEXT(".bak")),*Path)==COPY_OK)&&
           IO.Move(*Path,*Temp,true);
    }
    else OK=IO.FileSize(*Path)>0&&IO.FileSize(*Path)<=8192&&FFileHelper::LoadFileToString(Data,*Path)&&Read(Data);
    if(OK)Message=Saving?(Test.Portuguese?TEXT("Estudo salvo"):TEXT("Study saved")):
        (Test.Portuguese?TEXT("Estudo aplicado"):TEXT("Study loaded"));
    else Message=Test.Portuguese?TEXT("Confira YardStudy.json"):TEXT("Check YardStudy.json");
    FlashTime=2.4f;
}

void FYardReview::Tick(APlayerController& PC,float Dt,float Aspect,bool Background)
{
    FlashTime=FMath::Max(0.f,FlashTime-Dt);
    PoseDt=0;
    if(Background){Playing=false;return;}
    auto Press=[&](FKey K){return PC.WasInputKeyJustPressed(K);};
    const bool Shift=PC.IsInputKeyDown(EKeys::LeftShift)||PC.IsInputKeyDown(EKeys::RightShift);
    if(Press(EKeys::SpaceBar)||Press(EKeys::Gamepad_FaceButton_Bottom))Playing=!Playing;
    if(Press(EKeys::Tab)||Press(EKeys::Gamepad_FaceButton_Left))Swap();
    if(Press(EKeys::R)){Defaults();Seek(Frame);}
    if(Press(EKeys::S))File(true);
    if(Press(EKeys::L))File(false);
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
    FYard Live;
    Live.SaveEnabled=false;Live.Sound=false;Live.Init();Live.SetSite(0);Live.Fight();
    const float Original=Live.Fighters[0].Stamina;
    const int32 Coins=Live.Profile.Coins;
    FYardReview R;R.Start(Live);R.Seek(149);
    const float Struck=R.Test.Fighters[1].HP;
    Report+=FString::Printf(TEXT("Study target %.2f / %.2f at %d\n"),Struck,R.Test.Fighters[1].Stats.HP,R.Frame);
    if(Struck>=R.Test.Fighters[1].Stats.HP||R.Test.SaveEnabled||R.Test.Sound)return false;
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

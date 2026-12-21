#include "CryptResident.h"
#include "CryptStore.h"
#include "DistrictMode.h"
#include "YardMenuArt.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

namespace RegiaResidentSite
{
    #include "ManganaSite.inl"
    static FVector Feet(const AVisitor& V)
    {
        return V.GetActorLocation()-FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    }
}

FCryptResident::FCryptResident()
{
    Session=CryptStore::Lease();
    if(!Session){Tell(EMessage::Busy);return;}
    FCryptProfile Home;
    const auto Result=CryptStore::Load(Home);
    if(Result==CryptStore::ELoad::Failed)
    {
        Tell(EMessage::Unavailable);
        return;
    }
    if(Result==CryptStore::ELoad::Recovered)Tell(EMessage::Restored);
    Run=MakeShared<FCryptRun>(Home,&CryptStore::Save);
}

bool FCryptResident::AtHome(const AVisitor& V)
{
    const FVector Feet=RegiaResidentSite::Feet(V);
    return FVector::Dist2D(Feet,RegiaResidentSite::Loft)<285.&&
        FMath::Abs(Feet.Z-RegiaResidentSite::Loft.Z)<42.&&V.GetCharacterMovement()->IsMovingOnGround();
}

void FCryptResident::Tell(EMessage Kind)
{
    Message=Kind;
    Remaining=Kind==EMessage::WriteFailure||Kind==EMessage::Restored?10.f:5.f;
}

FString FCryptResident::Notice(bool PT)const
{
    switch(Message)
    {
    case EMessage::Restored:
        return PT?TEXT("Baú recuperado da cópia anterior."):TEXT("Chest restored from the previous save.");
    case EMessage::Busy:
        return PT?TEXT("Perfil em uso ou sem acesso para gravar."):TEXT("Profile already open or unavailable for writing.");
    case EMessage::Unavailable:
        return PT?TEXT("Baú ilegível. Os arquivos foram preservados."):TEXT("Chest unavailable. Existing saves were preserved.");
    case EMessage::WriteFailure:
        return PT?TEXT("Falha ao salvar. Nada mudou. Tente de novo."):TEXT("Save failed. Nothing changed. Try again.");
    case EMessage::Lost:
        return PT?TEXT("De volta sem saque. Seu baú está a salvo."):TEXT("Returned empty-handed. Your chest is safe.");
    case EMessage::Secured:
        return PT?TEXT("Saque guardado. Abra o baú para melhorar suas armas."):
            TEXT("Loot stored. Open the chest to improve your weapons.");
    case EMessage::Equipped:
        return PT?TEXT("Arma equipada para a próxima descida."):TEXT("Equipped for your next descent.");
    case EMessage::Improved:
        return PT?TEXT("Arma forjada. Melhoria salva."):TEXT("Weapon forged. Upgrade saved.");
    default:return FString();
    }
}

bool FCryptResident::Depart()
{
    if(!Run)return false;
    if(Run->Depart())
    {
        Tell(EMessage::None);
        return true;
    }
    Tell(EMessage::WriteFailure);
    return false;
}

void FCryptResident::Return(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    if(!Run||!Run->Away())return;
    Tell(Run->Secured()?EMessage::Secured:EMessage::Lost);
    Run->Return();
    if(!M.StartAtHome(&V,&PC))M.Notify(RegiaGuide::ENotice::Blocked);
}

bool FCryptResident::Handle(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt)
{
    if(!Run||M.Yard||M.bInBackground)return Chest.Open;
    if(Remaining>0&&(Remaining-=Dt)<=0)Message=EMessage::None;
    const auto Press=[&](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    if(!Chest.Open)
    {
        // Walking all the way back from the south wing also completes the
        // shortcut. Y from the loft should head back out on the next trip.
        if(M.bGroveReturn&&!M.BelowHill()&&!M.bFlying&&AtHome(V))M.bGroveReturn=false;
        if((!Press(EKeys::I)&&!Press(EKeys::Gamepad_DPad_Up))||!AtHome(V)||
            M.bOptions||M.bMap||M.bHelp||M.bFlying||M.bPhotograph||M.BelowHill()||M.Study.bOpen||
            M.GalataIndex>=0||M.Reading>=0||M.Trade.Active()||M.ArrivalFade>0||M.Conversation)return false;
        Chest.Show(Run->Read());
        Chest.Pad=Press(EKeys::Gamepad_DPad_Up);
        PC.SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        PC.SetShowMouseCursor(!Chest.Pad);
        PC.FlushPressedKeys();
        M.Intro=0;
        M.bSkipMouse=true;
        V.GetCharacterMovement()->StopMovementImmediately();
        return true;
    }
    if(Press(EKeys::P))
    {
        M.bPortuguese=!M.bPortuguese;
        if(!M.bFilm)M.SavePreferences();
    }
    using Command=ECryptChestCommand;
    const auto Action=Press(EKeys::I)?Command::Close:Chest.Tick(PC,Run->Read(),M.bPortuguese);
    if(Action==Command::Close)
    {
        Chest.Close();
        PC.SetShowMouseCursor(false);
        PC.SetInputMode(FInputModeGameOnly());
        PC.FlushPressedKeys();
        M.bCursorVisible=false;M.bSkipMouse=true;
    }
    else if(Action==Command::Equip||Action==Command::Improve)
    {
        const bool Improve=Action==Command::Improve;
        if(!Run->Change(Chest.Selected,Improve))Tell(EMessage::WriteFailure);
        else Tell(Improve?EMessage::Improved:EMessage::Equipped);
    }
    return true;
}

void FCryptResident::Draw(AHUD& Hud,UCanvas& Canvas,bool PT)
{
    if(Run)Chest.Draw(Hud,Canvas,Run->Read(),PT,Notice(PT));
}

void FCryptResident::Guide(AHUD& Hud,UCanvas& Canvas,const AVisitor& V,bool PT,bool Home,bool Ready)
{
    using namespace RegiaYardUI;
    if(Canvas.SizeX<2||Canvas.SizeY<2||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return;
    const float K=FMath::Min(Canvas.SizeX/940.f,Canvas.SizeY/870.f);
    const float X=Canvas.SizeX/K*.5f-305,Y=Canvas.SizeY/K-180;
    FPaint P(Hud,Canvas,K,0,0);
    P.UseGuideType();P.FineLines=true;
    const auto T=[&](const TCHAR* EN,const TCHAR* BR){return PT?BR:EN;};
    const auto Delta=RegiaResidentSite::VaultStep-RegiaResidentSite::Feet(V);
    const int32 Metres=FMath::Max(1,FMath::RoundToInt(Delta.Size2D()*.01));
    const bool Prompt=Ready||Home;
    P.Plate(X,Y,610,89,Prompt?Gold:Brass,Fade(Ink,.94f),12);
    if(Prompt)
    {
        P.Diamond(X+45,Y+44,22,Brass);
        P.Diamond(X+45,Y+44,18,Ink);
        P.Diamond(X+45,Y+44,8,Gold);
    }
    else
    {
        // The bearing is a straight line to the landing, not a path through walls.
        const auto Ray=FRotator(0,V.GetControlRotation().Yaw,0).UnrotateVector(Delta).GetSafeNormal2D();
        const float DX=Ray.Y,DY=-Ray.X;
        const float CX=X+45,CY=Y+44;
        for(float Side:{-1.f,1.f})
            P.Line(CX+17*DX,CY+17*DY,CX-12*DX+14*Side*DY,CY-12*DY-14*Side*DX,Gold,3);
        P.Line(CX+16*DX,CY+16*DY,CX-20*DX,CY-20*DY,Gold,3);
    }
    P.Label(Home?T(TEXT("Home chest"),TEXT("Baú de casa")):T(TEXT("The Bell Vault"),TEXT("A cripta do sino")),
        X+88,Y+27,25,Ivory,300);
    const FString Use=Home?T(TEXT("I / D-pad up"),TEXT("I / Direcional cima")):
        Ready?TEXT("E / A"):FString::Printf(TEXT("%d m"),Metres);
    if(Run)P.End(Use,X+583,Y+27,22,Gold,198);
    FString Hint=Home?T(TEXT("Y    Travel to the crypt steps"),TEXT("Y    Viajar até a escada da cripta")):
        Ready?T(TEXT("Descend with your equipped weapon"),TEXT("Descer com a arma equipada")):
        T(TEXT("Walk to the door under St George’s south wing"),TEXT("Vá até a porta sob a ala sul de São Jorge"));
    if(Home&&Run)
    {
        const auto& H=Run->Read();
        P.End(CryptLoot::Label(H.Equipped,PT),X+583,Y+61,19,Light,226);
    }
    if(!Run)Hint=T(TEXT("Reopen the game once the profile is available."),TEXT("Reabra o jogo quando o perfil estiver disponível."));
    P.Label(Hint,X+88,Y+61,19,Mist,Home&&Run?300:486);
    if(Message!=EMessage::None)
    {
        const bool Error=Message==EMessage::WriteFailure||!Run;
        P.Plate(X,Y-50,610,42,Error?Down:Brass,Fade(Ink,.95f),7);
        P.Mid(Notice(PT),X+305,Y-29,20,Error?Down:Light,572);
    }
    P.Flush();
}

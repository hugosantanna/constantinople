#include "CryptResident.h"
#include "CryptStore.h"
#include "CryptRoute.h"
#include "DaphneVisit.h"
#include "DaphneSound.h"
#include "Acoustics.h"
#include "RegiaProps.h"
#include "DistrictMode.h"
#include "YardMenuArt.h"
#include "Folio.h"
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
    static bool ByChest(const AVisitor& V)
    {
        const auto Delta=CryptRoute::Chest()-Feet(V);
        return FMath::Abs(Delta.Z)<42.&&Delta.Size2D()<143.;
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
    Palace=MakeShared<FDaphneVisit>();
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
        if(Chest.Open)
        {
            if(Chest.NewWeapons)return PT?TEXT("Arma nova no baú. Selecione e aperte Equipar."):
                TEXT("New weapon stored. Select it and press Equip.");
            return PT?TEXT("Saque guardado. Escolha uma arma para ver as opções."):
                TEXT("Loot stored. Select a weapon to see your options.");
        }
        if(Chest.NewWeapons)return PT?TEXT("Nova arma no baú. Abra para equipar."):
            TEXT("New weapon stored. Open your chest to equip it.");
        return PT?TEXT("Saque guardado. Abra o baú para melhorar suas armas."):
            TEXT("Loot stored. Open the chest to improve your weapons.");
    case EMessage::Equipped:
        return PT?TEXT("Arma equipada para a próxima descida."):TEXT("Equipped for your next descent.");
    case EMessage::Improved:
        return PT?TEXT("Arma forjada. Melhoria salva."):TEXT("Weapon forged. Upgrade saved.");
    default:return FString();
    }
}

bool FCryptResident::MenuOpen()const
{
    return Chest.Open||(Palace&&Palace->Open);
}

bool FCryptResident::PalaceDoor(const ADistrictMode& M,const AVisitor& V)const
{
    return Palace&&Palace->AtDoor(V)&&FDaphneVisit::Free(M);
}

bool FCryptResident::Depart(bool FromPalace)
{
    if(!Run||(FromPalace&&(!Palace||Palace->Winch.Choice<0)))return false;
    if(Run->Depart(FromPalace?Palace->Winch.Seed:0,FromPalace&&Palace->Winch.Choice==1))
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
    Chest.NewWeapons=Run->Secured()?Run->Start().FoundMask:0;
    Tell(Run->Secured()?EMessage::Secured:EMessage::Lost);
    const bool Workshop=Palace&&Run->Start().PalaceSeed!=0;
    const bool Secured=Run->Secured();
    Run->Return();
    if(Workshop)
    {
        if(Palace->Travel(M,V,PC,FDaphneVisit::EStop::Workshop))
        {
            DaphneSound::Play(M.Acoustics,V.GetActorLocation(),
                Secured?DaphneSound::ECue::Return:DaphneSound::ECue::Retreat);
            return;
        }
        Palace->Stage=FDaphneVisit::EStage::Idle;
    }
    if(!M.StartAtHome(&V,&PC))M.Notify(RegiaGuide::ENotice::Blocked);
}

bool FCryptResident::Handle(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt)
{
    if(!Run||M.Yard||M.bInBackground)return MenuOpen();
    if(Remaining>0&&(Remaining-=Dt)<=0)Message=EMessage::None;
    const auto Press=[&](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    if(!Chest.Open)
    {
        if(Palace&&Palace->Handle(M,V,PC,Run->Read().Serial))return true;
        // Walking all the way back from the south wing also completes the
        // shortcut. Y from the loft should head back out on the next trip.
        if(M.bGroveReturn&&!M.BelowHill()&&!M.bFlying&&AtHome(V))M.bGroveReturn=false;
        const bool Use=(Press(EKeys::E)||Press(EKeys::Gamepad_FaceButton_Bottom))&&
            RegiaResidentSite::ByChest(V)&&!M.ByBed(V);
        if((!Use&&!Press(EKeys::I)&&!Press(EKeys::Gamepad_DPad_Up))||!AtHome(V)||
            (M.Market.IsValid()&&M.Market->Holding())||
            M.bOptions||M.bMap||M.bHelp||M.bFlying||M.bPhotograph||M.BelowHill()||M.Study.bOpen||
            M.GalataIndex>=0||M.Reading>=0||M.Trade.Active()||M.ArrivalFade>0||M.Conversation)return false;
        Chest.Show(Run->Read());
        Chest.Pad=Press(EKeys::Gamepad_DPad_Up)||Press(EKeys::Gamepad_FaceButton_Bottom);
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
        else
        {
            Chest.NewWeapons&=~(1u<<Chest.Selected);
            Tell(Improve?EMessage::Improved:EMessage::Equipped);
        }
    }
    return true;
}

void FCryptResident::Draw(AHUD& Hud,UCanvas& Canvas,bool PT)
{
    if(Palace&&Palace->Open){Palace->Draw(Hud,Canvas,PT);return;}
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
    const auto Feet=RegiaResidentSite::Feet(V);
    auto Step=CryptRoute::Guide(Feet,PT);
    FString Destination=T(TEXT("The Bell Vault"),TEXT("A cripta do sino"));
    const bool UnderPalace=Palace&&!Home&&!Ready&&Palace->Guide(Feet,PT,Step.Target,Step.Metres,Ready,
        Destination,Step.Hint);
    if(UnderPalace)Step.Nearby=true;
    if(!Home&&!Ready&&!Step.Nearby)return;
    const auto Delta=Step.Target-Feet;
    const int32 Metres=FMath::Max(1,Step.Metres);
    const bool ByChest=Home&&RegiaResidentSite::ByChest(V);
    const bool Prompt=Ready||ByChest||!Step.Nearby;
    if(Folio::Iron())
    {
        // Keep the centre clear while walking. Only the on-site prompts
        // show the interaction key. The arrow follows the current staircase.
        const float Span=Home?484.f:510.f;
        const float Left=22,Right=Left+Span-20,Wide=Span-40;
        const float Height=Home&&Run?159.f:89.f;
        const float Top=Canvas.SizeY/K-Height-24;
        const auto Shade=Fade(Ink,.78f);
        P.Gradient(Left,Top,Span,Height,Fade(Ink,.97f),Shade,true);
        P.Rect(Left,Top,2,Height,Prompt?Gold:Folio::Ruling);
        if(Home&&Run)
        {
            const FName Weapon=CryptLoot::Weapon(Run->Read().Equipped);
            FMark(P,Left+44,Top+34,51).Item(Weapon);
            P.Label(T(TEXT("EQUIPPED"),TEXT("EM USO")),Left+83,Top+19,15,Gold,Wide-80);
            P.Label(CryptLoot::Label(Run->Read().Equipped,PT),Left+83,Top+45,24,Ivory,Wide-80);
            P.Rect(Left+20,Top+64,Wide,1,Folio::Ruling);
            const auto Row=[&](int32 I,const TCHAR* Label,const TCHAR* Keys)
            {
                P.Label(Label,Left+21,Top+82+29*I,19,Ivory,Wide*.52f);
                P.End(Keys,Right,Top+82+29*I,18,Mist,Wide*.47f);
            };
            Row(0,T(TEXT("Home chest"),TEXT("Baú de casa")),ByChest?TEXT("E   /   A"):
                T(TEXT("I   /   D-pad up"),TEXT("I   /   Direcional cima")));
            Row(1,T(TEXT("The Bell Vault"),TEXT("Cripta do sino")),T(TEXT("Y   /   View then RB"),TEXT("Y   /   View e RB")));
            Row(2,T(TEXT("Palace of Daphne"),TEXT("Palácio de Dafne")),
                T(TEXT("J   /   RB + D-pad up"),TEXT("J   /   RB + Direcional cima")));
        }
        else if(Run)
        {
            const float CX=Left+40,CY=Top+45;
            if(!Prompt)
            {
                const auto Ray=FRotator(0,V.GetControlRotation().Yaw,0).UnrotateVector(Delta).GetSafeNormal2D();
                const float DX=Ray.Y,DY=-Ray.X;
                for(float Side:{-1.f,1.f})
                    P.Line(CX+16*DX,CY+16*DY,CX-8*DX+11*Side*DY,CY-8*DY-11*Side*DX,Gold,3);
                P.Line(CX+16*DX,CY+16*DY,CX-17*DX,CY-17*DY,Gold,3);
            }
            else P.Diamond(CX,CY,7,Gold);
            P.Label(Destination,Left+78,Top+28,26,Ivory,Span-196);
            P.End(Ready?FString(TEXT("E   /   A")):FString::Printf(TEXT("%d m"),Metres),Right,Top+28,20,Gold,86);
            const FString Cue=UnderPalace?Step.Hint:Ready?
                T(TEXT("Descend with your equipped weapon"),TEXT("Desça com a arma equipada")):Step.Hint;
            P.Label(Cue,Left+78,Top+60,19,Mist,Span-98);
        }
        else
        {
            Folio::TextBlock(P,T(TEXT("Reopen the game once the profile is available."),
                TEXT("Reabra o jogo quando o perfil estiver disponível.")),Left+20,Top+7,Wide,75,20,Ivory);
        }
        if(Message!=EMessage::None)
        {
            const bool Warn=Message==EMessage::WriteFailure||!Run;
            P.Gradient(Left,Top-74,Span,68,Fade(Ink,.97f),Shade,true);
            P.Rect(Left,Top-74,2,68,Warn?Down:Gold);
            Folio::TextBlock(P,Notice(PT),Left+20,Top-72,Wide,64,20,Warn?Down:Ivory);
        }
        P.Flush();
        return;
    }
    P.Plate(X,Y,610,Home&&Run?117:89,Prompt?Gold:Brass,Fade(Ink,.94f),12);
    if(Prompt)
    {
        P.Diamond(X+45,Y+44,22,Brass);
        P.Diamond(X+45,Y+44,18,Ink);
        P.Diamond(X+45,Y+44,8,Gold);
    }
    else
    {
        // Point along the surveyed walk, including both flights of stairs.
        const auto Ray=FRotator(0,V.GetControlRotation().Yaw,0).UnrotateVector(Delta).GetSafeNormal2D();
        const float DX=Ray.Y,DY=-Ray.X;
        const float CX=X+45,CY=Y+44;
        for(float Side:{-1.f,1.f})
            P.Line(CX+17*DX,CY+17*DY,CX-12*DX+14*Side*DY,CY-12*DY-14*Side*DX,Gold,3);
        P.Line(CX+16*DX,CY+16*DY,CX-20*DX,CY-20*DY,Gold,3);
    }
    P.Label(Home?T(TEXT("Home chest"),TEXT("Baú de casa")):*Destination,
        X+88,Y+27,25,Ivory,300);
    const FString Use=ByChest?TEXT("E / A"):Home?T(TEXT("I / D-pad up"),TEXT("I / Direcional cima")):
        Ready?TEXT("E / A"):FString::Printf(TEXT("%d m"),Metres);
    if(Run)P.End(Use,X+583,Y+27,22,Gold,198);
    FString Hint=UnderPalace?Step.Hint:
        Home?T(TEXT("Bell Vault   ·   Key Y  /  View then RB"),TEXT("Cripta   ·   Tecla Y  /  View e RB")):
        Ready?T(TEXT("Descend with your equipped weapon"),TEXT("Descer com a arma equipada")):Step.Hint;
    if(Home&&Run)
    {
        const auto& H=Run->Read();
        P.End(CryptLoot::Label(H.Equipped,PT),X+583,Y+61,19,Light,196);
        P.Label(T(TEXT("Daphne   ·   Key J  /  Hold RB + D-pad up"),
            TEXT("Dafne   ·   Tecla J  /  Segure RB + Direcional cima")),X+88,Y+91,19,Mist,490);
    }
    if(!Run)Hint=T(TEXT("Reopen the game once the profile is available."),TEXT("Reabra o jogo quando o perfil estiver disponível."));
    P.Label(Hint,X+88,Y+61,19,Mist,Home&&Run?333:486);
    if(Message!=EMessage::None)
    {
        const bool Error=Message==EMessage::WriteFailure||!Run;
        P.Plate(X,Y-50,610,42,Error?Down:Brass,Fade(Ink,.95f),7);
        P.Mid(Notice(PT),X+305,Y-29,20,Error?Down:Light,572);
    }
    P.Flush();
}

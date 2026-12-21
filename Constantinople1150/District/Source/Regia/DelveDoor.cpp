#include "DelveDoor.h"
#include "CryptResident.h"
#include "Delve.h"
#include "DelveHUD.h"
#include "DistrictMode.h"
#include "PauseMenu.h"
#include "Misc/CommandLine.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

namespace RegiaVaultDoor
{
    #include "ManganaSite.inl"
    static FVector LandingOffset(const FVector& Foot)
    {
        // Positive local Y points into the doorway. Use the same bearing
        // as the vault model and the shortcut from the resident's loft.
        return FRotator(0.,VaultLook-90.,0.).UnrotateVector(Foot-VaultStep);
    }
    static FVector Feet(const AVisitor& V){return V.GetActorLocation()-FVector(0.,0.,90.);}
}

bool FDelveDoor::Here(const ADistrictMode& M,const AVisitor& V)
{
    using namespace RegiaVaultDoor;
    if(!M.bManganaHome||M.bInspect||M.Yard||M.bPhotograph||M.bFlying||M.BelowHill()||
        M.bMap||M.bOptions||M.bHelp||M.Study.bOpen||M.GalataIndex>=0||M.Conversation||
        M.Reading>=0||M.Trade.Active()||M.ArrivalFade>0||!V.GetCharacterMovement()->IsMovingOnGround())return false;
    const FVector D=LandingOffset(Feet(V));
    // Use only the inside landing. Exclude both side walls, the roof
    // and the rear path so a blind interaction cannot bypass the walk.
    return FMath::Abs(D.Z)<68.&&FMath::Abs(D.X)<153.&&D.Y>=-243.&&D.Y<=91.;
}

void FDelveDoor::Guide(const ADistrictMode& M,const AVisitor& V,AHUD& Owner,UCanvas& Canvas)
{
    using namespace RegiaVaultDoor;
    if(!M.bManganaHome||M.bInspect||M.bSignsHidden||M.bPhotograph||M.bFlying||M.BelowHill()||
        M.bMap||M.bOptions||M.bHelp||M.Study.bOpen||M.GalataIndex>=0||M.Reading>=0||M.Trade.Active()||
        M.ArrivalFade>0||M.NoticeSeconds>0)return;
    const FVector Foot=Feet(V);
    const bool Home=FVector::Dist(Foot,Loft)<285.&&FMath::Abs(Foot.Z-Loft.Z)<42.&&!M.bGroveReturn;
    const FVector Delta=LandingOffset(Foot);
    if(M.CryptHome)
    {
        if(!Home&&Delta.Size2D()>19000.)return;
        M.CryptHome->Guide(Owner,Canvas,V,M.bPortuguese,FCryptResident::AtHome(V),Here(M,V));
        return;
    }
    if(!Home&&(Delta.Y>95.||Delta.Size2D()>1310.||FMath::Abs(Delta.Z)>150.))return;
    DelveHUD::Door(Owner,Canvas,M.bPortuguese,Home,FMath::Max(1,FMath::RoundToInt(Delta.Size2D()*.01)),Here(M,V));
}

void FDelveDoor::Rehearse(ADistrictMode& M,AVisitor& V,APlayerController& PC)
{
    using namespace RegiaVaultDoor;
    const int32 F=M.FilmFrame;
    const bool Dusk=FParse::Param(FCommandLine::Get(),TEXT("YardNight"));
    if(F==-110)M.SetLight(Dusk);
    if(F<0)return;
    const auto Key=[&](int32 Frame,FKey K,int32 Length=1)
    {
        if(F==Frame||F==Frame+Length)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(K,F==Frame?IE_Pressed:IE_Released,F==Frame?1.f:0.f));
    };
    const auto Check=[&](int32 Frame,bool OK,const TCHAR* What)
    {
        if(F!=Frame)return;
        M.FilmNotes+=FString::Printf(TEXT("%s %d door %s (%.1f %.1f %.1f)\n"),
            OK?TEXT("PASS"):TEXT("FAILED"),F,What,Feet(V).X,Feet(V).Y,Feet(V).Z);
    };
    const auto* G=M.Yard.Get();
    const auto* View=G&&G->Vault?&G->Vault->Read():nullptr;
    const bool Alone=!M.Journal&&!M.Arrival&&!M.Chapter&&M.StreetGear.IsEmpty()&&!M.SessionOutfit;
    RegiaWeek::FWeek Expected;
    int32 FirstDay;
    if(FParse::Value(FCommandLine::Get(),TEXT("Weekday="),FirstDay))Expected.Restore(FirstDay);
    Check(0,M.bManganaHome&&Alone&&!M.ByBed(V)&&M.bNight==Dusk&&FVector::Dist(Feet(V),Loft)<15.&&
        PC.GetControlRotation().Equals(FRotator(-7.,Look,0.),.2)&&!Here(M,V),TEXT("resident loft"));
    Key(4,EKeys::Y);
    Check(19,M.bGroveReturn&&!Here(M,V)&&FVector::Dist2D(Feet(V),VaultStep)<1050.,TEXT("undercroft approach"));
    Key(21,EKeys::LeftShift,50);Key(21,EKeys::W,50);
    Check(78,Here(M,V)&&!M.ByBed(V)&&!G,TEXT("vault landing on foot"));
    Key(80,EKeys::E);
    bool CameraReady=true;
    if(F==85||F==202)
    {
        const bool Close=FParse::Param(FCommandLine::Get(),TEXT("VaultCloseView"));
        CameraReady=View&&G->View.Yaw==(Close?22.:0.)&&FMath::IsNearlyEqual(View->Zoom,Close?.975f:.45f,1.e-6f);
        if(View)M.FilmNotes+=FString::Printf(TEXT("door camera %d yaw=%.1f zoom=%.3f\n"),F,G->View.Yaw,View->Zoom);
    }
    Check(85,View&&View->Phase==EDelvePhase::Ready&&View->Alive==5&&!G->Playback&&!G->SaveEnabled&&
        G->ProfileFile.IsEmpty()&&G->Seals.IsEmpty()&&Alone&&CameraReady,TEXT("isolated practice"));
    Key(87,EKeys::Right);Key(90,EKeys::Right);Key(94,EKeys::Gamepad_RightThumbstick);
    Check(101,View&&View->Pad&&G->Fighters[0].Weapon()=="longsword"&&G->View.Pitch>-51.,TEXT("weapon and view"));
    Key(102,EKeys::F2);Key(105,EKeys::Escape);
    Check(110,View&&!M.PauseMenu->Open&&!View->Help,TEXT("back to briefing"));
    // Close the distance before planting for the cleave. From the initial
    // mark a stationary longsword falls short of both approaching hounds.
    Key(111,EKeys::F);Key(112,EKeys::W,19);Key(115,EKeys::One);
    Check(124,View&&View->Phase==EDelvePhase::Fight&&G->Fighters[0].Mana<G->Fighters[0].Stats.Mana,TEXT("spell cost"));
    Key(131,EKeys::LeftShift,17);Key(132,EKeys::LeftMouseButton,14);
    Key(151,EKeys::SpaceBar);
    if(F==158&&View)M.FilmNotes+=FString::Printf(TEXT("door contact damage=%.1f dodge=%.3f active=%s\n"),
        View->Damage,View->Evade,*G->Fighters[0].Action.Kind.ToString());
    Check(158,View&&View->Evade>0&&View->Damage>0,TEXT("contact and dodge"));
    Key(162,EKeys::Escape);
    Check(168,View&&M.PauseMenu->Open&&M.PauseMenu->View.CanLeave&&M.PauseMenu->View.FirstHill,TEXT("pause"));
    Key(171,EKeys::Escape);
    Check(180,View&&!M.PauseMenu->Open&&G->Cursor&&PC.bShowMouseCursor&&
        FVector::Dist(G->Park,V.GetActorLocation())<3.&&G->OldNight==M.bNight&&
        (G->OldSkySeconds<0.||FMath::Abs(G->OldSkySeconds-M.Celestial.Frame.Seconds)<.01),TEXT("resume at anchor"));
    Key(184,EKeys::B);
    Check(191,Here(M,V)&&!G&&!PC.bShowMouseCursor&&PC.GetControlRotation().Equals(FRotator(-1.,VaultLook,0.),.2)&&
        Alone&&M.bNight==Dusk,TEXT("street camera and position"));
    Key(195,EKeys::Gamepad_FaceButton_Bottom);
    Check(202,View&&View->Pad&&!PC.bShowMouseCursor&&View->Phase==EDelvePhase::Ready&&View->Damage==0&&
        CameraReady,
        TEXT("gamepad descent and fresh run"));
    Key(207,EKeys::B);
    Key(210,EKeys::M);
    Check(213,!G&&M.bMap&&!Here(M,V)&&M.bManganaHome&&Alone,TEXT("resident map at the vault landing"));
    Key(214,EKeys::M);
    Key(218,EKeys::Y);
    Check(235,!G&&Alone&&!M.bGroveReturn&&!PC.bShowMouseCursor&&M.Celestial.Week.Day==Expected.Day&&
        FVector::Dist(Feet(V),Loft)<16.&&
        M.bNight==Dusk&&PC.GetControlRotation().Equals(FRotator(-7.,Look,0.),.2),TEXT("return home"));
    // Follow the loft wall to the bed. These are the same keys as at the
    // vault. A test take has a fixed sky but uses the actual street week.
    if(M.FilmLength>=360)
    {
        Key(241,EKeys::S,22);Key(241,EKeys::A,22);
        Check(270,Alone&&!G&&M.ByBed(V)&&!Here(M,V)&&M.Celestial.Week.Day==Expected.Day,
            TEXT("bed takes priority over the vault shortcut"));
        Key(275,EKeys::E);
        Expected.Advance();
        Check(280,!G&&Alone&&!M.bNight&&!M.ByBed(V)&&M.ArrivalFade>0&&M.Celestial.Week.Day==Expected.Day,
            TEXT("sleep until the next morning"));
        Check(310,!G&&M.ByBed(V)&&M.ArrivalFade==0&&M.Celestial.Week.Day==Expected.Day,
            TEXT("wake by the bed on one new day"));
        Key(314,EKeys::Gamepad_FaceButton_Bottom);
        Expected.Advance();
        Check(350,!G&&Alone&&M.ByBed(V)&&!Here(M,V)&&!M.bNight&&M.Celestial.Week.Day==Expected.Day,
            TEXT("gamepad sleep advances once and stays in the loft"));
    }
    if(F==M.FilmLength-1)
        M.FilmNotes+=M.FilmNotes.Contains(TEXT("FAILED"))?TEXT("FAILED vault doorstep\n"):TEXT("PASS vault doorstep\n");
}

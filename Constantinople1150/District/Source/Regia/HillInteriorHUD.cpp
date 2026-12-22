#include "HillInterior.h"
#include "DistrictMode.h"
#include "YardMenuPaint.h"
#include "CityPrompt.h"
#include "Engine/LevelStreamingDynamic.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

namespace
{
    #include "BasilicaSite.inl"
}

static void IronCrossing(RegiaYardUI::FPaint& P,float W,const FString& Title,const FString& Aim,
    const FVector& Delta,double Yaw,int32 State,float North,float South,bool PT,bool Exit,bool Reading)
{
    using namespace RegiaYardUI;
    // Two independent diamonds show the pulls. The bar beneath each one
    // follows the leaf itself until the player can walk over the bridge.
    constexpr float Width=428;
    const float X=W-Width-29;
    const bool Guide=!Exit&&!Reading;
    Folio::Stone(P,X,26,Width,Guide?168.f:126.f,.917f);
    P.Label(Title,X+21,55,24,Gold,313);
    for(int32 I=0;I<2;++I)
    {
        const float U=X+348+45*I;
        P.Diamond(U,52,9,Fade(Ivory,.68f));
        P.Diamond(U,52,7,(State&(1<<I))?Gold:Ink);
        P.Rect(U-15,70,30,2,Edge);
        P.Rect(U-15,70,(I?South:North)*30.f,2,Azure);
    }
    const float Angle=FMath::DegreesToRadians(float(Delta.Rotation().Yaw-Yaw)-90.f);
    const float U=X+Width-35,V=111;
    for(float Sign:{-1.f,1.f})
        P.Line(U+12*FMath::Cos(Angle),V+12*FMath::Sin(Angle),U+12*FMath::Cos(Angle+Sign*2.45f),
               V+12*FMath::Sin(Angle+Sign*2.45f),Light,2.5f);
    Folio::TextBlock(P,Aim,X+21,83,279,54,22,Ivory);
    P.End(FString::Printf(TEXT("%d m"),FMath::RoundToInt32(Delta.Size2D()*.01)),U-23,V,20,Mist,62);
    if(Guide)
    {
        P.Rect(X+21,142,Width-42,1,Edge);
        P.Label(PT?TEXT("R  /  View    Voltar à entrada"):TEXT("R  /  View    Back to the stairs"),
            X+21,166,19,Mist,Width-42);
    }
}

bool FHillInterior::Draw(ADistrictMode& M,AHUD& H,UCanvas& Canvas)const
{
    using namespace RegiaYardUI;
    auto* V=Cast<AVisitor>(UGameplayStatics::GetPlayerPawn(&M,0));
    if(!V)return false;
    const EUse Action=Near(*V);
    if(!Busy()&&!Below()&&Action==EUse::None&&!Error)return false;
    const bool Iron=Folio::Iron();
    const float K=Iron?FMath::Min(Canvas.SizeY/900.f,Canvas.SizeX/1060.f):
        FMath::Min(Canvas.SizeY/960.f,Canvas.SizeX/1250.f);
    if(K<.01f)return false;
    FPaint P(H,Canvas,K,0,0);
    P.UseGuideType();
    P.FineLines=true;
    const float W=Canvas.SizeX/K,T=Canvas.SizeY/K,C=W*.5f;
    const bool PT=M.bPortuguese;
    const FTint Water=PanelTint(0x8bd2c6,Azure),DeepBlue=Fade(PanelTint(0x071b20,Slate),.925f);
    const FString Title=PT?TEXT("Cisterna da Basílica"):TEXT("Basilica Cistern");
    if(Busy())
    {
        if(Iron)
        {
            P.Rect(0,0,W,T,Fade(Ink,.985f));
            P.Mid(Phase==EPhase::Loading?(PT?TEXT("PRIMEIRA COLINA"):TEXT("FIRST HILL")):
                (PT?TEXT("CONSTANTINOPLA   ·   1150"):TEXT("CONSTANTINOPLE   ·   1150")),C,T*.5f-67,20,Gold,780);
            P.Mid(Phase==EPhase::Loading?Title:(PT?TEXT("De volta à Mese"):TEXT("Returning to the Mese")),
                C,T*.5f-17,45,Ivory,780);
            P.Rule(C-207,T*.5f+34,414,Edge);
            if(Phase==EPhase::Loading)
                P.Mid(PT?TEXT("Backspace  /  B    Voltar"):TEXT("Backspace  /  B    Turn back"),C,T*.5f+72,21,Mist);
            P.Flush();return true;
        }
        P.Rect(0,0,W,T,Fade(PanelTint(0x031014,Ink),.986f));
        P.FlowerRule(C-180,T*.5f-46,360);
        P.Mid(Phase==EPhase::Loading?Title:(PT?TEXT("De volta à Mese"):TEXT("Returning to the Mese")),
              C,T*.5f-21,37,Gold,780);
        if(Phase==EPhase::Loading)
            P.Mid(PT?TEXT("Backspace  /  B    Voltar"):TEXT("Backspace  /  B    Turn back"),C,T*.5f+42,21,Ivory);
        P.Flush();return true;
    }
    if(Below())
    {
        const bool Both=Lift[0]>=1.f&&Lift[1]>=1.f;
        const bool Done=Both&&Read;
        const bool Home=Action==EUse::Exit;
        FString Aim;
        FVector Target=Landing;
        if(!Both)
        {
            const bool North=!(Mask&1)&&((Mask&2)||FVector::DistSquared2D(V->GetActorLocation(),NorthWheel)<
                                                      FVector::DistSquared2D(V->GetActorLocation(),SouthWheel));
            Target=Mask==3?Gap:(North?NorthWheel:SouthWheel);
            Aim=Mask==3?(PT?TEXT("A ponte está baixando"):TEXT("The bridge is lowering")):
                (PT?TEXT("Gire os dois guinchos"):TEXT("Turn the two winches"));
        }
        else if(!Done)
        {
            Aim=PT?TEXT("Examine as cabeças de Medusa"):TEXT("Examine the Medusa heads");
            Target=Heads;
        }
        else Aim=PT?TEXT("Volte pela escada"):TEXT("Return to the stairs");
        if(Iron)
        {
            IronCrossing(P,W,Title,Aim,Target-V->GetActorLocation(),V->GetControlRotation().Yaw,
                Mask,Lift[0],Lift[1],PT,Home,Description>0.f);
            if(Description>0.f)
            {
                RegiaStreetUI::Strip(P,C-359,T-314,718,178);
                P.Mid(PT?TEXT("Duas pedras reaproveitadas"):TEXT("Two reused stones"),C,T-272,32,Gold,665);
                Folio::TextBlock(P,PT?
                    TEXT("Uma cabeça está de lado. A outra está de cabeça para baixo. Não se sabe de onde vieram nem por que foram colocadas assim."):
                    TEXT("One head rests on its side. The other is upside down. Their origin and the reason for their placement remain uncertain."),
                    C-326,T-237,652,83,23,Ivory,.5f);
            }
        }
        else
        {
            // The two diamonds refer to independent leaves of the crossing.
            P.Gradient(26,24,487,97,DeepBlue,Fade(DeepBlue,.58f),true);
            P.Rect(26,24,3,97,Water);
            P.Label(Title,48,34,28,Gold,305);
            for(int32 I=0;I<2;++I)
            {
                P.Diamond(376+27*I,53,10,Water);
                P.Diamond(376+27*I,53,7,(Mask&(1<<I))?Gold:Ink);
            }
            const FVector Dir=Target-V->GetActorLocation();
            P.Label(Aim,48,76,22,Ivory,328);
            P.End(FString::Printf(TEXT("%d m"),FMath::RoundToInt32(Dir.Size2D()*.01)),458,76,21,Water,74);
            const float A=FMath::DegreesToRadians(float(Dir.Rotation().Yaw-V->GetControlRotation().Yaw)-90.f);
            for(float Sign:{-1.f,1.f})
                P.Line(485+10*FMath::Cos(A),89+10*FMath::Sin(A),485+11*FMath::Cos(A+Sign*2.45f),
                       89+11*FMath::Sin(A+Sign*2.45f),Gold,2.7f);
            if(!Home&&!Description)
                P.End(PT?TEXT("R  /  View    Voltar à entrada"):TEXT("R  /  View    Back to the stairs"),W-40,T-45,19,Ivory,389);
            if(Description>0.f)
            {
                P.Rect(C-384,T-242,768,115,DeepBlue);
                P.Rule(C-384,T-242,768,Gold);
                P.Mid(PT?TEXT("Duas pedras reaproveitadas"):TEXT("Two reused stones"),C,T-235,26,Gold,675);
                P.Mid(PT?TEXT("Uma cabeça está de lado. A outra está de cabeça para baixo."):
                         TEXT("One head rests on its side. The other is upside down."),C,T-194,22,Ivory,710);
                P.Mid(PT?TEXT("Não se sabe de onde vieram nem por que foram colocadas assim."):
                         TEXT("Their origin and the reason for their placement remain uncertain."),C,T-164,21,Ivory,719);
            }
        }
    }
    FString Prompt;
    if(Error)Prompt=PT?TEXT("Passagem bloqueada. Tente novamente."):TEXT("Passage blocked. Try again.");
    else if(Action==EUse::Door)Prompt=PT?TEXT("Entrar na Cisterna da Basílica"):TEXT("Enter the Basilica Cistern");
    else if(Action==EUse::Exit)Prompt=PT?TEXT("Sair para a Mese"):TEXT("Return to the Mese");
    else if(Action==EUse::North||Action==EUse::South)Prompt=PT?TEXT("Girar o guincho"):TEXT("Turn the winch");
    else if(Action==EUse::Carving)Prompt=Description>0.f?(PT?TEXT("Fechar"):TEXT("Close")):(PT?TEXT("Examinar a pedra"):TEXT("Examine the stone"));
    if(!Prompt.IsEmpty()&&Iron)
    {
        P.Flush();
        RegiaStreetUI::Prompt(H,Canvas,{Error?TEXT(""):TEXT("E / A"),Prompt,Error?Down:Ivory});
    }
    else if(!Prompt.IsEmpty())
    {
        const float Y=T-109;
        P.Rect(C-257,Y,514,61,DeepBlue);
        P.Rule(C-257,Y,514,Gold);
        if(!Error)
        {
            P.Label(TEXT("E  /  A"),C-234,Y+16,22,Gold,84);
            P.Rect(C-148,Y+14,1,33,Brass);
        }
        P.Mid(Prompt,C+(Error?0:50),Y+15,23,Ivory,Error?460:368);
    }
    if(Slip>0.f)P.Rect(0,0,W,T,Pigment(0x082e35,FMath::Min(1.f,Slip*3.f)));
    P.Flush();
    return true;
}

// Inspections call the same doorway and mechanisms as native input. Only
// the intentional fall and the optional fixed views move the pawn directly.
bool FHillInterior::Review(ADistrictMode& M,AVisitor& V,APlayerController& PC,const FWaypoint& W)
{
    if(W.Label.StartsWith(TEXT("UseDoor")))
        return !Room.IsValid()&&Near(V)==EUse::Door&&Use(M,V,PC)&&Phase==EPhase::Loading;
    if(W.Label.StartsWith(TEXT("UseExit")))
        return Below()&&CheckClock==M.bNight&&Near(V)==EUse::Exit&&Use(M,V,PC)&&Phase==EPhase::Leaving;
    if(W.Label==TEXT("Rings"))return Phase==EPhase::Street&&Near(V)==EUse::Door;
    if(W.Label==TEXT("AtWheel"))return Below()&&Mask==0&&Near(V)==EUse::North;
    if(W.Label==TEXT("SecondWheel"))return Below()&&Mask==1&&Near(V)==EUse::South;
    if(W.Label==TEXT("AtHeads"))
        return Below()&&Mask==3&&Lift[0]>=1.f&&Lift[1]>=1.f&&!Read&&Near(V)==EUse::Carving;
    if(W.Label.StartsWith(TEXT("UseNorth"))||W.Label.StartsWith(TEXT("UseSouth")))
    {
        const bool North=W.Label.StartsWith(TEXT("UseNorth"));
        return Near(V)==(North?EUse::North:EUse::South)&&Use(M,V,PC)&&!Use(M,V,PC);
    }
    if(W.Label==TEXT("UseStone"))
        return Mask==3&&Lift[0]>=1.f&&Lift[1]>=1.f&&Near(V)==EUse::Carving&&Use(M,V,PC)&&Read;
    if(W.Label.StartsWith(TEXT("Street")))
        return Phase==EPhase::Street&&!Room.IsValid()&&M.TorchChoice==StreetTorch&&
            FVector::Dist2D(Threshold,V.GetActorLocation())<63.;
    if(W.Label==TEXT("Drop"))
    {
        if(!Below())return false;
        V.SetActorLocation(StepFoot+FVector(0.,236.,35.),false,nullptr,ETeleportType::TeleportPhysics);
    }
    if(W.Label==TEXT("Dry"))return Below()&&Recoveries==1;
    if(W.Label==TEXT("ViewHeads"))return Below();
    return true;
}

bool FHillInterior::Passed(const FString& Test)const
{
    if(Visits!=Releases||Visits<1||Room.IsValid()||Phase!=EPhase::Street)return false;
    if(Test==TEXT("CisternReturn"))return Visits==2&&Recoveries==1;
    return Read&&Mask==3&&Recoveries==0;
}

FString FHillInterior::Report()const
{
    return FString::Printf(TEXT("reservoirVisits=%d\nreservoirUnloads=%d\nwinches=%d\ncarvings=%d\nrecoveries=%d\n"),
        Visits,Releases,Mask,Read?1:0,Recoveries);
}

#include "Riding.h"
#include "CityPrompt.h"
#include "DistrictMode.h"
#include "Components/PoseableMeshComponent.h"
#include "Camera/CameraTypes.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

static float RideEase(float A)
{
    A=FMath::Clamp(A,0.f,1.f);
    return A*A*(3.f-2.f*A);
}

void FRide::Seat(UPoseableMeshComponent& Figure) const
{
    Data.Apply(Figure,Side,SeatKey,Weight);
    const auto& Motion=Animal.Pose();
    const auto& Q=Motion.Pose[RegiaPack::Saddle].Rotation;
    const auto Shift=Motion.Map(RegiaPack::Saddle,{});
    FTransform Load(FQuat(Q.Axis.X,Q.Axis.Y,Q.Axis.Z,Q.W),FVector(Shift.X,Shift.Y,Shift.Z));
    auto& Local=Figure.BoneSpaceTransforms;
    Local[0].BlendWith(Load,double(Weight)*RideEase(SeatKey*1.62f));
    // Let the spine absorb the roll of the saddle, without disturbing
    // stirrup contact or changing the traveller's blink and facial tracks.
    if(SeatKey>.98f&&Local.Num()>4)
    {
        const double Swing=FMath::Sin(Motion.Phase*RegiaPack::Turn)*Motion.Walking;
        const double Lean=.029*Swing-.056*Tack.TurnInput;
        const double Rise=.021*Tack.Trot*FMath::Cos(2.*Motion.Phase*RegiaPack::Turn);
        Local[2].ConcatenateRotation(FQuat(FVector(0.,1.,0.),Lean)*FQuat(FVector(1.,0.,0.),Rise));
    }
}

FVector FRide::Fold(FVector P,int32 Index) const
{
    // Auxiliary contact over the blue tunic, the cantle and croup. Blend
    // this out before the traveller's feet leave the stirrups. The hanging
    // edge remains free beyond the animal's outline.
    const int32 Row=Index/13;
    if(Row<6||SeatKey<.32f)return P;
    const double Strength=RideEase((SeatKey-.32f)*2.2f)*RideEase((Row-5)*.51f);
    const double Lift=Galata()?40.:0.;
    const double Centre=FMath::Clamp(((Galata()?38.:33.)-FMath::Abs(P.X))*.067,0.,1.);
    const double Back=FMath::Clamp((P.Z-113.-Lift)*.08,0.,1.);
    const double Outside=-20.-Centre*11.-FMath::Clamp((148.+Lift-P.Z)*.33,0.,11.);
    if(P.Y>Outside)P.Y=FMath::Lerp(P.Y,Outside,Strength*Back);
    const double Height=109.+Lift-FMath::Max(0.,-P.Y-44.)*.63-FMath::Square(P.X)*.018;
    if(P.Z<Height)P.Z=FMath::Lerp(P.Z,Height,Strength*Centre);
    return P;
}

void FRide::Look(ADistrictMode& M,APlayerController& PC,float Dt)
{
    auto* V=Rider.Get();
    if(!V)return;
    float X=0.f,Y=0.f;
    PC.GetInputMouseDelta(X,Y);
    if(M.bSkipMouse){X=Y=0.f;M.bSkipMouse=false;}
    auto Held=[&](FKey K){return PC.IsInputKeyDown(K)?1.f:0.f;};
    const double LookRate=M.Preferences.Get(RegiaGuide::Speed)*Dt;
    const double DX=X*.135*M.Preferences.MouseScale()+LookRate*94.*
        (PC.GetInputAnalogKeyState(EKeys::Gamepad_RightX)+Held(EKeys::Right)-Held(EKeys::Left));
    const double DY=Y*.124*M.Preferences.VerticalMouseScale()+LookRate*71.*
        (PC.GetInputAnalogKeyState(EKeys::Gamepad_RightY)+Held(EKeys::Up)-Held(EKeys::Down));
    if(FMath::Abs(DX)+FMath::Abs(DY)>.006)
    {
        OrbitWait=2.35f;
        Orbit=FRotator::NormalizeAxis(Orbit+DX);
        Pitch=FMath::Clamp(Pitch+DY,-36.,18.);
    }
    else if(OrbitWait>0.f)OrbitWait-=Dt;
    else if(Speed>1.)
    {
        Orbit=FMath::FInterpTo(Orbit,0.,Dt,3.25);
        Pitch=FMath::FInterpTo(Pitch,0.,Dt,2.2);
    }
    const bool Mounting=State!=EPart::Ride;
    const double About=Mounting?Side*48.*(1.-RideEase(SeatKey)):0.;
    const double Door=Complete&&!Trial&&!Galata()&&Arrival>0.f?
        FMath::FindDeltaAngleDegrees(Yaw,(Data.Door-Foot).Rotation().Yaw)*.64:0.;
    const double Goal=Yaw+Orbit+About+Door;
    CameraYaw+=FMath::FindDeltaAngleDegrees(CameraYaw,Goal)*FMath::Min(1.,Dt*(Mounting?4.1:6.8));
    const double Lift=FMath::Clamp(Speed/451.,0.,1.);
    const FRotator Frame(-10.-Lift*2.2+Pitch,CameraYaw,0.);
    const FVector Right=FRotator(0.,CameraYaw+90.,0.).Vector();
    const FVector Anchor=FMath::Lerp(Foot,V->Feet,.47)+FVector(0.,0.,Galata()?165.+38.*SeatKey:145.+13.*SeatKey);
    const FVector Pivot=Anchor+Right*(Mounting?16.:37.);
    const float Reach=float((Galata()?362.:312.)+96.*SeatKey+Lift*51.);
    const FVector Wish=Pivot-Frame.Vector()*Reach;
    FHitResult Hit;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(RidingCamera),false,V);
    const bool Wall=V->GetWorld()->SweepSingleByChannel(Hit,Anchor,Wish,FQuat::Identity,
        ECC_Camera,FCollisionShape::MakeSphere(17.f),Query);
    const float Permit=Wall?FMath::Max(0.f,float(Hit.Time*Reach-4.)):Reach;
    Arm=Permit<Arm||!CameraReady?Permit:FMath::FInterpTo(Arm,Permit,Dt,5.f);
    Eye=FMath::Lerp(Anchor,Wish,double(Arm/Reach));
    ViewAngle=Frame;
    V->Arm=Arm;
    CameraReady=true;
    PC.SetControlRotation(ViewAngle);
}

bool FRide::Camera(FMinimalViewInfo& View)const
{
    if(OnBoat()){Boat.Camera(View);return true;}
    if(!InSaddle()||!CameraReady)return false;
    View.Location=Eye;
    View.Rotation=ViewAngle;
    View.FOV=float(74.+5.*FMath::Clamp(Speed/519.,0.,1.));
    return true;
}

bool FRide::Draw(const ADistrictMode& M,ADistrictHUD& Hud,UCanvas& Canvas) const
{
    if(M.bMap||M.bHelp||M.bOptions||M.bFlying||M.bSignsHidden||M.Yard||M.Conversation||M.bPhotograph)
        return Driving();
    const bool PT=M.bPortuguese;
    auto Text=[&](const TCHAR* English,const TCHAR* Portuguese){return FString(PT?Portuguese:English);};
    const bool Pad=UsingPad;
    const FString Use=Pad?TEXT("A"):TEXT("E");
    const FString Follow=Pad?TEXT("X"):TEXT("F");
    const FString Brake=Pad?TEXT("B"):TEXT("S");
    const FString Trot=Pad?TEXT("LB"):TEXT("Shift");
    FString Place,Info;
    if(OnBoat())
    {
        Place=Text(TEXT("Mangana  ·  East landing"),TEXT("Mangana  ·  Cais leste"));
        if(Age>1.2f&&Age<6.7f)
            Info=Text(TEXT("E / A   Skip crossing"),TEXT("E / A   Pular travessia"));
        else return true;
    }
    else if(State==EPart::Foot)
    {
        if(!Free)return false;
        if(Obstruction>0.f)
            Info=Text(TEXT("Leave room beside the saddle"),TEXT("Deixe espaço ao lado da sela"));
        else if(WelcomeHome>0.f)
        {
            Place=Text(TEXT("Vines Lane  ·  The bakery"),TEXT("Rua das Vinhas  ·  A padaria"));
            Info=SaveBlocked?
                Text(TEXT("Could not save. Leave the doorway and return to retry."),
                     TEXT("Falha ao salvar. Afaste-se da entrada e volte para tentar de novo.")):
                Text(TEXT("Your room and chest are upstairs."),TEXT("Seu quarto e seu baú ficam no andar de cima."));
        }
        else if(Complete&&!Galata()&&Instruction>0.f)
            Place=Trial?Text(TEXT("Hippodrome  ·  Finish"),TEXT("Hipódromo  ·  Chegada")):
                        Text(TEXT("Home  ·  The bakery"),TEXT("Casa  ·  A padaria"));
        else if(Ready)
        {
            Place=Galata()?Text(TEXT("Bay horse"),TEXT("Cavalo castanho")):
                Text(TEXT("Saddled donkey"),TEXT("Jumento selado"));
            Info=Text(TEXT("E / A   Mount"),TEXT("E / A   Montar"));
            if(Following&&!Trial&&!Galata())Info+=Text(TEXT(" and ride home"),TEXT(" e ir para casa"));
        }
        else if(FromQuay&&Following&&Instruction>0.f)
        {
            Place=FirstCrossing?Text(TEXT("The family bakery"),TEXT("A padaria da família")):
                Text(TEXT("The ride home"),TEXT("A caminho de casa"));
            Info=FirstCrossing?
                Text(TEXT("Follow the gold dots on the map or ride the grey donkey"),
                     TEXT("Siga os pontos dourados no mapa ou monte no jumento cinzento")):
                Text(TEXT("Approach the grey donkey"),TEXT("Aproxime-se do jumento cinzento"));
        }
        else return false;
    }
    else if(State==EPart::Ride)
    {
        if(Obstruction>0.f)
            Info=Text(TEXT("Path blocked  ·  Turn or lead clear"),TEXT("Passagem bloqueada  ·  Mude de direção"));
        else if(Complete)
        {
            Place=Trial?Text(TEXT("Hippodrome  ·  Finish"),TEXT("Hipódromo  ·  Chegada")):
                        Text(TEXT("Home  ·  The bakery"),TEXT("Casa  ·  A padaria"));
            if(Galata())Place=Text(TEXT("Galata quay"),TEXT("Cais de Gálata"));
            Info=Use+Text(TEXT("   Dismount"),TEXT("   Desmontar"));
        }
        else
        {
            if(Following)
            {
                Place=Galata()?Text(TEXT("Galata quay"),TEXT("Cais de Gálata")):
                      Trial?Text(TEXT("Hippodrome"),TEXT("Hipódromo")):Text(TEXT("The bakery"),TEXT("A padaria"));
                Place+=FString::Printf(TEXT("   ·   %d m"),FMath::CeilToInt32((Course().Length()-Progress)*.01));
            }
            if(Instruction>0.f||Speed<1.)
            {
                if(!Cruise)
                    Info=(Pad?Text(TEXT("Left stick"),TEXT("Analógico")):TEXT("W"))+
                         Text(TEXT("   Ride    "),TEXT("   Cavalgar    "));
                else Info=Brake+Text(TEXT("   Stop    "),TEXT("   Parar    "));
                if(Cruise)
                    Info+=(Pad?Text(TEXT("Left stick"),TEXT("Analógico")):FString(TEXT("A / D")))+
                        Text(TEXT("   Steer    "),TEXT("   Virar    "));
                else if(Following||(!Complete&&Instruction>0.f))
                    Info+=Follow+Text(TEXT("   Follow road    "),TEXT("   Seguir rota    "));
                if(Galata())
                {
                    if(!Cruise)Info=Pad?Text(TEXT("Stick   Steer    RB   Walk    "),TEXT("Analógico   Guiar    RB   Andar    ")):
                        Text(TEXT("WASD   Ride    Ctrl   Walk    "),TEXT("WASD   Cavalgar    Ctrl   Andar    "));
                    if(!Cruise)Info+=Follow+Text(TEXT("   To quay    "),TEXT("   Até o cais    "));
                }
                Info+=Trot+(Galata()?Text(TEXT("   Canter    "),TEXT("   Galope    ")):Text(TEXT("   Trot    "),TEXT("   Trotar    ")))+Use+
                    Text(TEXT("   Dismount"),TEXT("   Desmontar"));
            }
        }
    }
    if(Info.IsEmpty()&&Place.IsEmpty())return Driving();
    const float X=Canvas.SizeX*.5f,Y=float(Canvas.SizeY);
    const float Unit=FMath::Min(Canvas.SizeX/1366.f,Y/768.f);
    if(Unit<=0.f)return Driving();
    auto* Font=GEngine->GetMediumFont();
    if(!Font)return Driving();
    if(RegiaYardUI::Folio::Iron())
    {
        using namespace RegiaYardUI;
        const float K=FMath::Min(Canvas.SizeY/880.f,Canvas.SizeX/1130.f);
        if(K<=0)return Driving();
        FPaint P(Hud,Canvas,K,0,0);
        P.UseGuideType();
        const float Mid=Canvas.SizeX/(2*K),Bottom=Canvas.SizeY/K;
        const bool Route=State==EPart::Ride&&Following&&Course().Length()>0;
        if(!Place.IsEmpty())
        {
            const float Width=FMath::Clamp(P.Measure(Place,26)+58,325.f,542.f);
            RegiaStreetUI::Strip(P,Mid-Width*.5f,32,Width,Route?70.f:58.f);
            P.Mid(Place,Mid,61,26,Ivory,Width-28);
            if(Route)
            {
                const float Done=FMath::Clamp(float(Progress/Course().Length()),0.f,1.f);
                P.Rect(Mid-Width*.5f+16,91,Width-32,3,Edge);
                P.Rect(Mid-Width*.5f+16,91,(Width-32)*Done,3,Gold);
            }
        }
        if(!Info.IsEmpty())
        {
            const bool Blocked=Obstruction>0.f&&!OnBoat();
            const float Width=FMath::Clamp(P.Measure(Info,22)+48,266.f,991.f);
            const float Base=Bottom-(Driving()?82.f:169.f);
            RegiaStreetUI::Strip(P,Mid-Width*.5f,Base-27,Width,54);
            P.Mid(Info,Mid,Base,22,Blocked?Down:Ivory,Width-28);
        }
        P.Flush();
        return Driving();
    }
    auto Band=[&](const FString& Line,float Bottom,float Size,bool Accent)
    {
        if(Line.IsEmpty())return;
        float W=0.f,H=0.f;
        Hud.GetTextSize(Line,W,H,Font,1.f);
        const float Scale=Unit*FMath::Min(Size,1060.f/FMath::Max(1.f,W));
        W*=Scale;H*=Scale;
        const float Left=X-W*.5f,Top=Y-Unit*Bottom-H;
        Hud.DrawRect(FLinearColor(.006f,.016f,.022f,.88f),Left-18.f*Unit,Top-9.f*Unit,W+36.f*Unit,H+18.f*Unit);
        if(Accent)Hud.DrawRect(FLinearColor(.79f,.44f,.13f),Left-18.f*Unit,Top-9.f*Unit,2.5f*Unit,H+18.f*Unit);
        Hud.DrawText(Line,Accent?FLinearColor(1.f,.753f,.374f):FLinearColor(.966f,.92f,.844f),Left,Top,Font,Scale);
    };
    Band(Place,Info.IsEmpty()?53.f:100.f,1.29f,true);
    Band(Info,53.f,1.2f,false);
    return Driving()||(State==EPart::Foot&&WelcomeHome>0.f);
}

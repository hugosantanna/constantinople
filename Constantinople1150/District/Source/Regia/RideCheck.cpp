// Exercise the same traveller, skiff, keys, terrain sweeps and rig as a
// resident. Only arm in a clean unattended run with the Yard save disabled.
#include "Riding.h"
#include "DistrictMode.h"
#include "CryptResident.h"
#include "HarbourWater.h"
#include "Passers.h"
#include "RegiaProps.h"
#include "Components/CapsuleComponent.h"
#include "CoreGlobals.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace RideStart
{
    #include "ManganaSite.inl"
}

struct FRide::FCheck
{
    FString Folder;
    TArray<FString> Shots;
    FKey Button;
    int32 Part=0,Shot=0;
    float Total=0,Elapsed=0,Settle=0,Block=0;
    double Origin=0.,Metres=0.,Travel=0.,Along=0.,Peak=0.,Error=0.,Rest=0.;
    bool FootOnly=false,Fast=false,Pad=false,Stable=false,Manual=false,Game=false,SawBoat=false;
    bool Forward=false,Throttle=false,Captured=false,Mounted=false,CheckedMap=false;
    int32 Samples=0;

    void Photo(const TCHAR* Name)
    {
        if(GUsingNullRHI||!FParse::Param(FCommandLine::Get(),TEXT("RidePhotos"))||
           FScreenshotRequest::IsScreenshotRequested())return;
        const FString ShotName=Folder/(FString(Name)+TEXT(".png"));
        if(Shots.Contains(ShotName))return;
        FScreenshotRequest::RequestScreenshot(ShotName,true,false,false);
        Shots.Add(ShotName);
    }
};

bool FRide::PrepareTest(const ADistrictMode& M)
{
    const auto* Args=FCommandLine::Get();
    if(!FParse::Param(Args,TEXT("RideCheck")))return false;
    if(M.bFilm||M.bInspect||!FApp::IsUnattended()||!FParse::Param(Args,TEXT("NoYardSave"))||
       !(GUsingNullRHI||FParse::Param(Args,TEXT("RenderOffscreen"))))return false;
    auto& P=*(Check=MakeShared<FCheck>());
    P.Stable=!Galata()&&!Trial&&!FromQuay;
    P.Game=FParse::Param(Args,TEXT("FirstHillGame"));
    P.Pad=Trial||FParse::Param(Args,TEXT("RidePad"));
    P.FootOnly=FromQuay&&FParse::Param(Args,TEXT("WalkHome"));
    P.Fast=Trial||FParse::Param(Args,TEXT("RideFast"));
    P.Manual=(Trial||Galata())&&FParse::Param(Args,TEXT("RideSteer"));
    const FString Label=Galata()?(P.Manual?TEXT("GalataSteer"):FParse::Param(Args,TEXT("GalataWoods"))?
        TEXT("GalataWoods"):TEXT("GalataHorse")):P.FootOnly?(P.Fast?TEXT("RunToBakery"):TEXT("WalkToBakery")):P.Stable?TEXT("StableRide"):
        Trial?(P.Manual?TEXT("SteerRide"):TEXT("TrialRide")):(P.Fast?TEXT("FastRide"):TEXT("RideHome"));
    P.Folder=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("DistrictReview")/Label);
    IFileManager::Get().MakeDirectory(*P.Folder,true);
    return true;
}

bool FRide::Test(ADistrictMode& M,AVisitor& V,APlayerController& PC,float Dt)
{
    FCheck& P=*Check;
    const auto* Resident=P.Game&&M.CryptHome?M.CryptHome->Run.Get():nullptr;
    P.Total+=Dt;
    P.Elapsed+=Dt;
    auto Key=[&](FKey Button,bool Pressed)
    {
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(Button,Pressed?IE_Pressed:IE_Released,Pressed?1.f:0.f));
    };
    if(P.Button.IsValid()){Key(P.Button,false);P.Button=FKey();}
    auto Tap=[&](FKey Button)
    {
        P.Button=Button;
        Key(Button,true);
    };
    auto Leg=[&](int32 Part)
    {
        P.Elapsed=0.f;
        P.Part=Part;
    };
    auto Finish=[&](bool Passed,const TCHAR* Detail)
    {
        FString Result=FString::Printf(
            TEXT("passed=%d\nmessage=%s\npart=%d\nelapsed=%.3f\ntravelSec=%.3f\nmetres=%.3f\npeakMps=%.3f\n")
            TEXT("station=%.3f\nfoot=%s\nvisitor=%s\ncontacts=%d\nsamples=%d\nshots=%d\nworstGapCm=%.3f\n"),
            int32(Passed),Detail,P.Part,P.Total,P.Travel,P.Metres,P.Peak*.01,Progress*.01,*Foot.ToString(),
            *V.Feet.ToString(),Strikes,P.Samples,P.Shots.Num(),P.Error);
        if(Resident)Result+=FString::Printf(
            TEXT("firstHillGame=1\narrivedByBoat=%d\nresidentRevision=%llu\nserial=%d\n"),
            int32(P.SawBoat),static_cast<unsigned long long>(Resident->Read().Revision),Resident->Read().Serial);
        FFileHelper::SaveStringToFile(Result,*(P.Folder/TEXT("result.txt")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        UE_LOG(LogTemp,Display,TEXT("REGIA RideCheck %s"),*Result);
        RequestEngineExit(TEXT("RideCheck complete"));
        return true;
    };
    if(P.Total>(Galata()?720.f:490.f)||(P.Part!=3&&P.Part!=7&&P.Elapsed>29.f))return Finish(false,TEXT("timeout"));
    if(M.Journal||M.Chapter||M.Yard)return Finish(false,TEXT("unexpected story state"));
    if(P.Game)
    {
        if(!Resident||Resident->Away())return Finish(false,TEXT("resident unavailable"));
        FCryptProfile Expected;
        if(P.Stable)Expected.Revision=1;
        // Only feet at home can create the first save. Nothing on the boat
        // or in the saddle should advance the resident or open a run.
        if((P.Part<4||OnBoat()||InSaddle())&&!(Resident->Read()==Expected))
            return Finish(false,TEXT("resident changed during travel"));
    }
    const FKey Use=P.Pad?EKeys::Gamepad_FaceButton_Bottom:EKeys::E;
    const FKey SpeedKey=P.Pad?EKeys::Gamepad_LeftShoulder:EKeys::LeftShift;
    if(P.Part==0)
    {
        if(OnBoat())
        {
            P.SawBoat=true;
            if(Age>2.f)P.Photo(TEXT("01_BySea"));
            if(Age>15.f)P.Photo(TEXT("02_Arrival"));
            if((P.Fast||P.FootOnly)&&Age>1.f&&Age<1.12f)Tap(EKeys::SpaceBar);
            return false;
        }
        if(P.Elapsed<.45f||(FromQuay&&Age<.9f))return false;
        if(FromQuay&&(!M.Market.IsValid()||!M.Market->Harbour.HasPassengerSkiff()||
           FVector::Dist2D(V.Feet,FArrivalVoyage::Landing())>116.))
            return Finish(false,TEXT("arrival boat, berth or landing failed"));
        if(Galata())
        {
            if(!M.Pedestrians.IsValid()||!Animal.Pose().bHorse)return Finish(false,TEXT("missing Galata horse rig"));
            if(M.bInBackground||M.bFreeze)return Finish(false,TEXT("ride paused while testing"));
            if(!Free)return Finish(false,TEXT("visitor unavailable for riding"));
            if(!Ready)return Finish(false,TEXT("horse out of reach at Galata start"));
        }
        if(P.Stable)
        {
            const FVector Front=FRotator(0.,Yaw,0.).Vector();
            // The visitor appears in the loft, 2.35 m from the bed.
            // The sleep prompt is only active within arm's reach.
            if(!M.bManganaHome||!V.GetCharacterMovement()->IsMovingOnGround()||
               FVector::Dist(V.Feet,RideStart::Loft)>8.)
                return Finish(false,TEXT("wrong upstairs spawn"));
            P.Photo(TEXT("01_Upstairs"));
            if(P.Elapsed<1.1f)return false;
            if(!SetDown(M,V,PC,Foot+Front*174.,Yaw+180.))
                return Finish(false,TEXT("missing stable ground"));
        }
        Leg(1);
        return false;
    }
    if(P.Part==1)
    {
        if(P.Elapsed<.71f)return false;
        P.Photo(TEXT("03_Approach"));
        if(P.Game&&FromQuay&&!P.CheckedMap&&!GUsingNullRHI)
        {
            if(P.Elapsed<1.3f)return false;
            Tap(P.Pad?EKeys::Gamepad_Special_Left:EKeys::M);
            Leg(8);
            return false;
        }
        if(P.FootOnly)
        {
            P.Origin=FVector::Dist2D(V.Feet,Data.Home.Stops[0]);
            Key(EKeys::W,true);
            if(P.Fast)Key(SpeedKey,true);
            Leg(7);
            return false;
        }
        if(Ready)
        {
            if(P.Forward)Key(EKeys::W,false);
            Tap(Use);
            Leg(2);
        }
        else if(!P.Forward)
        {
            P.Forward=true;
            Key(EKeys::W,true);
        }
        return false;
    }
    if(P.Part==8)
    {
        if(P.Elapsed<.55f)return false;
        if(!M.bMap||!WayHome())return Finish(false,TEXT("arrival map unavailable"));
        P.Photo(TEXT("03_WayHome"));
        if(P.Elapsed<1.2f)return false;
        Tap(P.Pad?EKeys::Gamepad_Special_Left:EKeys::M);
        Leg(9);
        return false;
    }
    if(P.Part==9)
    {
        if(P.Elapsed<.5f)return false;
        if(M.bMap)return Finish(false,TEXT("arrival map still open"));
        P.CheckedMap=true;
        Leg(1);
        return false;
    }
    if(P.Part==2)
    {
        if(InSaddle())P.Mounted=true;
        if(State==EPart::Up&&SeatKey>.24f)P.Photo(TEXT("04_Iron"));
        if(State==EPart::Up&&SeatKey>.65f)P.Photo(TEXT("05_Mount"));
        if(State==EPart::Ride)
        {
            if(!P.Mounted||!M.Pedestrians.IsValid()||FVector::Dist2D(Foot,V.Feet)>2.)
                return Finish(false,TEXT("mounted pose"));
            P.Origin=Progress;
            if(P.Fast)Key(SpeedKey,true);
            if(Galata())
            {
                if(P.Manual)Key(EKeys::W,true);
                else Tap(P.Pad?EKeys::Gamepad_FaceButton_Left:EKeys::F);
            }
            else if(Trial)Tap(EKeys::Gamepad_FaceButton_Left);
            if(P.Stable)Key(EKeys::W,true);
            Leg(3);
        }
        return false;
    }
    if(P.Part==3)
    {
        if(!InSaddle()||V.GetActorEnableCollision())return Finish(false,TEXT("mounted pawn lost"));
        ++P.Samples;
        P.Peak=FMath::Max(P.Peak,Speed);
        if(P.Elapsed>1.1f)P.Photo(TEXT("06_Riding"));
        if(P.Stable)
        {
            if(FVector::Dist2D(Foot,Data.Stall)>461.)
            {
                Key(EKeys::W,false);
                Tap(Use);
                Leg(4);
            }
            if(P.Elapsed>10.)return Finish(false,TEXT("cannot exit the stable"));
            return false;
        }
        if(P.Manual)
        {
            if(P.Elapsed>3.f&&P.Part==3&&!P.Captured)
            {
                P.Captured=true;
                Key(EKeys::D,true);
            }
            if(P.Elapsed>3.2f&&P.Captured&&!P.Throttle)
            {
                P.Throttle=true;
                Key(EKeys::D,false);
                if(Following)return Finish(false,TEXT("manual steering rejected"));
                if(Galata())Key(EKeys::W,false);
                Tap(EKeys::Gamepad_FaceButton_Right);
            }
            if(P.Elapsed>4.5f&&P.Throttle)
            {
                P.Metres=FVector::Dist2D(Foot,Galata()?Course().At(P.Origin):Data.Trial.Stops[0])*.01;
                P.Travel=P.Elapsed;
                if(P.Metres<2.)return Finish(false,TEXT("no forward travel"));
                Tap(Use);
                Leg(4);
            }
            return false;
        }
        if(Galata())
        {
            if(Progress>45000.)P.Photo(TEXT("07_Fork"));
            if(Progress>69800.)P.Photo(TEXT("08_GoldenHorn"));
            if(Progress>89000.)P.Photo(TEXT("09_Hill"));
            if(Progress>106600.)P.Photo(TEXT("10_Descent"));
            if(Progress>120700.)P.Photo(TEXT("11_Quay"));
        }
        else
        {
            if(Progress>1670.)P.Photo(TEXT("07_Turn"));
            if(Progress>4160.)P.Photo(TEXT("08_Ramp"));
            if(Progress>5100.)P.Photo(TEXT("09_Gate"));
            if(Progress>10400.)P.Photo(TEXT("10_Road"));
            if(Progress>16850.)P.Photo(TEXT("11_Terrace"));
            if(Progress>19550.)P.Photo(TEXT("12_Bend"));
            if(Progress>23030.)P.Photo(TEXT("13_Stable"));
            if(Trial&&Progress>40700.)P.Photo(TEXT("14_South"));
            if(Trial&&Progress>68500.)P.Photo(TEXT("15_Spina"));
        }
        P.Error=FMath::Max(P.Error,FVector::Dist2D(Course().At(Progress),Foot));
        if(!Complete)
        {
            P.Block=Speed<.01?P.Block+Dt:0.f;
            if(P.Block>3.f)return Finish(false,TEXT("course obstructed"));
            return false;
        }
        P.Metres=(Progress-P.Origin)*.01;
        P.Travel=P.Elapsed;
        if(P.Error>1.||Speed>.01||P.Metres<(Galata()?680.:Trial?890.:240.)||Strikes<P.Metres*.5)
            return Finish(false,TEXT("travel or contacts"));
        if(P.Fast)Key(SpeedKey,false);
        Leg(4);
        return false;
    }
    if(P.Part==4)
    {
        if(!P.Manual&&!P.Stable)
        {
            if(P.Elapsed>.82f)P.Photo(TEXT("16_Stop"));
            if(P.Elapsed>1.47f)
            {
                Tap(Use);
                Leg(5);
            }
        }
        else Leg(5);
        return false;
    }
    if(P.Part==5)
    {
        if(State==EPart::Down&&SeatKey<.58f)P.Photo(TEXT("17_Alight"));
        if(State==EPart::Foot&&V.GetCharacterMovement()->IsMovingOnGround()&&V.GetActorEnableCollision())
        {
            if(FVector::Dist2D(Foot,V.Feet)<60.||FVector::Dist2D(Foot,V.Feet)>145.)
                return Finish(false,TEXT("unsafe dismount"));
            if(!Trial&&!P.Stable&&!(Galata()&&P.Manual)&&FVector::Dist2D(Data.Door,V.Feet)>588.)
                return Finish(false,TEXT("wrong side of bakery"));
            Leg(6);
        }
        return false;
    }
    if(P.Part==7)
    {
        // The skiff and saddle are still there. Feed actual forward input
        // and steer past the waiting donkey using the ordinary walk camera.
        const double Mark=Data.Home.Nearest(V.Feet);
        if(P.Game&&Mark>3000.)P.Photo(TEXT("08_OnFootRamp"));
        if(P.Game&&Mark>15900.)P.Photo(TEXT("11_OnFootLane"));
        P.Peak=FMath::Max(P.Peak,double(V.GetVelocity().Size2D()));
        P.Metres+=FVector::Dist2D(V.Feet,Start)*.01*(P.Samples>0?1.:0.);
        Start=V.Feet;
        ++P.Samples;
        const FVector Door=Data.Door;
        const double Left=Data.Home.Length()-Mark;
        const double Near=FVector::Dist2D(Door,V.Feet);
        if((Left<125.&&P.Along>Data.Home.Length()-350.)||P.Along>=Data.Home.Length())
            P.Along=Data.Home.Length();
        else P.Along=Mark;
        if(Near<107.)
        {
            P.Travel=P.Elapsed;
            Key(EKeys::W,false);
            if(P.Fast)Key(SpeedKey,false);
            Leg(6);
            return false;
        }
        const double Target=FMath::Min(Mark+(P.Fast?181.:101.),Data.Home.Length());
        FVector Aim=P.Along>=Data.Home.Length()?Door:Data.Home.At(Target);
        if(Target<970.)
        {
            // Take the extra width only once the pier widens. Cutting
            // left immediately runs into the guard rope at the berth.
            const double Across=114.*FMath::SmoothStep(110.,408.,Target)*
                                (1.-FMath::SmoothStep(740.,970.,Target));
            Aim+=FRotator(0.,Data.Home.Heading(Target)-90.,0.).Vector()*Across;
        }
        PC.SetControlRotation(FRotator(-8.,(Aim-V.Feet).Rotation().Yaw,0.));
        P.Block=V.GetVelocity().Size2D()<4.?P.Block+Dt:0.f;
        if(P.Elapsed>221.f||P.Block>5.f)return Finish(false,TEXT("on foot approach blocked"));
        return false;
    }
    if(P.Part==6)
    {
        if(P.Elapsed>.67f)P.Photo(TEXT("18_OnFoot"));
        if(P.Elapsed>1.47f&&!FScreenshotRequest::IsScreenshotRequested())
        {
            if(P.FootOnly&&P.Metres<236.)return Finish(false,TEXT("walking distance"));
            if(Resident)
            {
                FCryptProfile Expected;
                Expected.Revision=1;
                if(P.SawBoat!=FromQuay||WayHome()||!(Resident->Read()==Expected))
                    return Finish(false,TEXT("expected a single arrival without spending a run"));
            }
            return Finish(true,TEXT("complete"));
        }
    }
    return false;
}

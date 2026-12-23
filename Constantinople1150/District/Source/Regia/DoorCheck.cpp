// -FirstHill -ManganaHome -CheckDoors -NoYardSave -unattended
// Drive the actual street input on successive ticks. No inspection route,
// save slots or substitute actors. Check geometry with the visitor's capsule.
#include "HingedDoors.h"
#include "Components/CapsuleComponent.h"
#include "CoreGlobals.h"
#include "DistrictMode.h"
#include "FirstHillFrontages.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"

namespace RegiaDoorCheck
{
    // Shipping may omit UE_LOG. Keep the same result convention as the
    // inspection routes, even though this test drives normal player input.
    static void SaveDoorResult(bool Passed,int32 Number,int32 Received,int32 Sent,const TCHAR* Description)
    {
        const FString Folder=FPaths::ProjectSavedDir()/TEXT("DistrictReview/CheckDoors");
        IFileManager::Get().MakeDirectory(*Folder,true);
        const FString Data=FString::Printf(TEXT("passed=%d\nstep=%d\nreceived=%d\nsent=%d\nmessage=%s\n"),
            int32(Passed),Number,Received,Sent,Description);
        FFileHelper::SaveStringToFile(Data,*(Folder/TEXT("result.txt")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    }

    enum EEntrance {Church,Shop,Home,Cell,Street,Tack};
    enum ECue {Close,ClosePad,Open,OpenPad,Obstruct,Resume,Shelter,WalkOut,Barred,Dawn};
    struct FStep
    {
        EEntrance Entrance;
        double Stand;
        ECue Cue;
        const TCHAR* Name;
    };
    // Positive distances face the door from the side it swings towards.
    static constexpr FStep Steps[]={
        {Church,-128.,Close,TEXT("bronze shut from outside")},
        {Church,74.,Obstruct,TEXT("bronze held against visitor on opening")},
        {Church,192.,Resume,TEXT("both leaves free again")},
        {Shop,-109.,ClosePad,TEXT("bakery shut from inside")},
        {Shop,180.,Open,TEXT("bakery open from street")},
        {Home,195.,Close,TEXT("one household shut")},
        {Home,-112.,OpenPad,TEXT("one household open from inside")},
        {Home,-112.,Shelter,TEXT("dusk with one household occupied")},
        {Home,0.,WalkOut,TEXT("visitor walked out and the last door shut")},
        {Home,46.,Barred,TEXT("barred under street contact")},
        {Home,195.,Dawn,TEXT("all doors reopened at dawn")},
        {Cell,193.,ClosePad,TEXT("close a cell from the gallery")},
        {Cell,-117.,Open,TEXT("open the cell from inside")},
        {Cell,-117.,Shelter,TEXT("leave an exit for the late reader")},
        {Cell,0.,WalkOut,TEXT("cross the sill before curfew latches")},
        {Cell,47.,Barred,TEXT("barred on the gallery side")},
        {Cell,193.,Dawn,TEXT("open the cells at dawn")},
        {Street,181.,Close,TEXT("close the ground-floor workshop")},
        {Street,-112.,OpenPad,TEXT("reopen the workshop from behind the door")},
        {Tack,-134.,Close,TEXT("shut the tack room from the court")},
        {Tack,-134.,OpenPad,TEXT("open the tack room into the stable")}
    };
}

struct FRegiaDoors::FCheck
{
    int32 Actors[6]={INDEX_NONE,INDEX_NONE,INDEX_NONE,INDEX_NONE,INDEX_NONE,INDEX_NONE};
    int32 Step=0,Frames=0,HoldFrames=0,Sent=0,Received=0,Target=INDEX_NONE;
    float Time=0.f,Stopped=-1.f;
    FKey Held;
    bool bStarted=false,bSent=false,bTravel=false;
};

void FRegiaDoors::PrepareCheck(const ADistrictMode& M)
{
    if(M.bInspect||M.bFilm||!FParse::Param(FCommandLine::Get(),TEXT("CheckDoors")))return;
    Check=MakeShared<FCheck>();
    UE_LOG(LogTemp,Display,TEXT("REGIA CheckDoors armed"));
}

void FRegiaDoors::RecordAction(int32 Index)
{
    ++Check->Received;
    Check->Target=Index;
}

void FRegiaDoors::CheckDoors(ADistrictMode& M,AVisitor& V,float Dt)
{
    using namespace RegiaDoorCheck;
    FCheck& P=*Check;
    const FStep& Step=Steps[P.Step];
    auto* PC=Cast<APlayerController>(V.GetController());
    auto Key=[&](const FKey& K,bool Press)
    {
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Press?IE_Pressed:IE_Released,Press?1.f:0.f));
        P.Held=Press?K:FKey();
    };
    auto Fail=[&](const TCHAR* Why)
    {
        if(PC&&P.Held.IsValid())Key(P.Held,false);
        UE_LOG(LogTemp,Error,TEXT("REGIA FAILED CheckDoors step %d (%s), %s, inputs %d/%d, visitor %s"),
            P.Step+1,Step.Name,Why,P.Received,P.Sent,*V.GetActorLocation().ToString());
        SaveDoorResult(false,P.Step+1,P.Received,P.Sent,Why);
        Check.Reset();
        RequestEngineExit(TEXT("CheckDoors failed"));
    };
    if(!PC)return Fail(TEXT("missing controller"));
    P.Time+=FMath::Max(.001f,Dt);
    if(P.Time>9.f)return Fail(TEXT("timeout"));
    if(!P.bStarted)
    {
        if(!V.GetCharacterMovement()->IsMovingOnGround()||M.ArrivalFade>0.f)return;
        if(Doors.Num()!=FirstHillFrontages::Entrances)
            return Fail(*FString::Printf(TEXT("expected %d First Hill entrances, found %d"),
                FirstHillFrontages::Entrances,Doors.Num()));
        M.bHoldTime=true;
        M.SetStreetHour(false,false);
        int32 Homes=0,Cells=0,Shops=0,TackCount=0;
        for(int32 I=0;I<Doors.Num();++I)
        {
            const FDoor& D=Doors[I];
            if(D.Motion.Travel!=1.f||D.Count!=(D.bDomestic?1:2))return Fail(TEXT("unexpected initial pose"));
            for(int32 L=0;L<D.Count;++L)
                if(!D.Leaves[L].Part.IsValid())return Fail(TEXT("missing actor"));
            if(D.bDomestic)
            {
                if(D.Leaves[0].Part->ActorHasTag(TEXT("TackLatch")))
                {
                    ++TackCount;
                    P.Actors[Tack]=I;
                    continue;
                }
                if(D.Leaves[0].Part->ActorHasTag(TEXT("CellLatch")))
                {
                    ++Cells;
                    // Select the end cell away from the book room. The
                    // other five must remain independent during the test.
                    if(P.Actors[Cell]==INDEX_NONE||D.Centre.X>Doors[P.Actors[Cell]].Centre.X)P.Actors[Cell]=I;
                    continue;
                }
                if(D.Leaves[0].Part->ActorHasTag(TEXT("StreetLatch")))
                {
                    ++Shops;
                    // Use the eastmost sill. The occupied workrooms share
                    // leaves with the abbey lane but use independent actors.
                    if(P.Actors[Street]==INDEX_NONE||D.Centre.X>Doors[P.Actors[Street]].Centre.X)
                        P.Actors[Street]=I;
                    continue;
                }
                ++Homes;
                // The eastern cooper shares a mesh with a second property.
                // Test that its twin stays put when we work the latch.
                if(P.Actors[Home]==INDEX_NONE||D.Centre.X>Doors[P.Actors[Home]].Centre.X)P.Actors[Home]=I;
            }
            else
            {
                const AActor* A=D.Leaves[0].Part.Get();
                if(A->ActorHasTag(TEXT("GeorgeNorth"))||A->ActorHasTag(TEXT("GeorgeSouth")))P.Actors[Church]=I;
                if(A->ActorHasTag(TEXT("BakeLeft"))||A->ActorHasTag(TEXT("BakeRight")))P.Actors[Shop]=I;
            }
        }
        if(Homes!=FirstHillFrontages::AbbeyHomes||Cells!=FirstHillFrontages::MonasteryCells||
           TackCount!=FirstHillFrontages::TackRooms||P.Actors[Tack]<0||
           Shops!=FirstHillFrontages::StreetDoors||P.Actors[Church]<0||P.Actors[Shop]<0)
            return Fail(*FString::Printf(TEXT("wrong door tags, homes=%d cells=%d street=%d tack=%d church=%d bakery=%d"),
                Homes,Cells,Shops,TackCount,int32(P.Actors[Church]>=0),int32(P.Actors[Shop]>=0)));
        P.bStarted=true;
    }
    const int32 Target=P.Actors[Step.Entrance];
    const auto& D=Doors[Target];
    const auto& Run=D.Motion;
    const FVector Out=FVector(-D.Along.Y,D.Along.X,0.)*(D.Leaves[0].Arc>0.?1.:-1.);
    const auto* Capsule=V.GetCapsuleComponent();
    const double Half=Capsule->GetScaledCapsuleHalfHeight();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(FirstHillDoors),false,&V);
    auto Passable=[&](const FDoor& Gate,bool Opened)
    {
        // Trace the full body across the threshold. Check which object
        // blocked us, so an accidentally restored static wall also fails.
        const FVector Mid=Gate.Centre+FVector(0.,0.,Half+15.);
        const FVector Cross(-Gate.Along.Y*85.,Gate.Along.X*85.,0.);
        FHitResult Hit;
        const bool Blocked=M.GetWorld()->SweepSingleByChannel(Hit,Mid-Cross,Mid+Cross,FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(),Half),Query);
        if(Opened)return !Blocked;
        if(!Blocked)return false;
        for(int32 I=0;I<Gate.Count;++I)if(Hit.GetActor()==Gate.Leaves[I].Part.Get())return true;
        return false;
    };
    if(++P.Frames==1&&Step.Cue!=WalkOut)
    {
        // Project both the sloping west approach and the shop steps before
        // running the same landing validator as guide travel.
        const FVector At=D.Centre+Out*Step.Stand;
        FHitResult Ground;
        FVector Foot;
        if(!M.GetWorld()->LineTraceSingleByChannel(Ground,At+FVector(0.,0.,42.),At-FVector(0.,0.,68.),ECC_Visibility,Query)||
           !M.FindLanding(&V,Ground.ImpactPoint,M.bNight,Foot,0.))return Fail(TEXT("no safe landing"));
        M.Go(&V,PC,Foot+FVector(0.,0.,Half+3.),(Out*(Step.Stand>0.?-1.:1.)).Rotation());
        return;
    }
    if(P.Held.IsValid()&&P.Held!=EKeys::W)Key(P.Held,false);
    if(P.Frames<4||!V.GetCharacterMovement()->IsMovingOnGround())return;
    if(!P.bSent)
    {
        P.bSent=true;
        if(Step.Cue==Shelter)M.SetStreetHour(true,false);
        else if(Step.Cue==Dawn)M.SetStreetHour(false,false);
        else if(Step.Cue==WalkOut)Key(EKeys::W,true);
        else if(Step.Cue!=Resume)
        {
            if(Focus(M,V)!=Target||GetHint(M,V).IsEmpty())return Fail(TEXT("wrong prompt or target"));
            const bool Pad=Step.Cue==ClosePad||Step.Cue==OpenPad||Step.Cue==Obstruct;
            ++P.Sent;
            Key(Pad?EKeys::Gamepad_FaceButton_Bottom:EKeys::E,true);
        }
        return;
    }
    if(P.Received<P.Sent)return;
    if(P.Received!=P.Sent||P.Target!=Target)return Fail(TEXT("action reached wrong entrance"));
    if(Step.Cue==WalkOut&&P.Held.IsValid())
    {
        if((V.GetActorLocation()-D.Centre).Dot(Out)<177.)return;
        Key(EKeys::W,false);
        V.GetCharacterMovement()->StopMovementImmediately();
    }
    for(int32 I=0;I<D.Count;++I)
    {
        const auto& L=D.Leaves[I];
        const auto* Part=L.Part.Get();
        if(!Part||!Part->GetActorLocation().Equals(L.Pin,.25)||
           FMath::Abs(FMath::FindDeltaAngleDegrees(L.Yaw(Run.Travel),Part->GetActorRotation().Yaw))>.1)
            return Fail(TEXT("leaf lost its pivot or angle"));
    }
    P.bTravel|=Run.Travel>0.f&&Run.Travel<1.f;
    const bool Closed=Step.Cue==Close||Step.Cue==ClosePad||Step.Cue==WalkOut||Step.Cue==Barred;
    if(Step.Cue==Obstruct)
    {
        if(!Run.bWaiting||Run.Travel==0.f||Run.Travel==1.f)return;
        if(P.Stopped<0.f)P.Stopped=Run.Travel;
        if(P.Stopped!=Run.Travel)return Fail(TEXT("moved through visitor"));
        if(++P.HoldFrames<6)return;
    }
    else
    {
        if(Run.Travel!=(Closed?0.f:1.f))return;
        if(Step.Cue==Shelter&&(!M.bNight||!Run.bBarred||!Run.bOpen))return Fail(TEXT("unsafe at dusk"));
        if(Step.Cue==Dawn&&(M.bNight||Run.bBarred))return Fail(TEXT("still barred at dawn"));
        if(Step.Cue==Barred&&(!Run.bBarred||Run.bOpen))return Fail(TEXT("street unbarred the door"));
        if(Step.Cue!=Barred&&Step.Cue!=Shelter&&Step.Cue!=WalkOut&&!P.bTravel)
            return Fail(TEXT("skipped motion"));
        if(!Passable(D,!Closed))return Fail(TEXT("wrong capsule collision"));
    }
    if(Step.Entrance==Home||Step.Entrance==Cell)
    {
        for(const auto& Other:Doors)
        {
            if(&Other==&D)continue;
            const bool Shut=M.bNight&&Other.bDomestic;
            if(Other.Motion.bBarred!=Shut||Other.Motion.Travel!=(Shut?0.f:1.f))return;
            if(!Passable(Other,!Shut))return Fail(TEXT("another entrance blocked incorrectly"));
        }
    }
    UE_LOG(LogTemp,Display,TEXT("REGIA CheckDoors step %d %s"),P.Step+1,Step.Name);
    if(++P.Step==UE_ARRAY_COUNT(Steps))
    {
        int32 Leaves=0;
        for(const FDoor& Entry:Doors)Leaves+=Entry.Count;
        const FString Summary=FString::Printf(TEXT("%d entrances and %d leaves"),Doors.Num(),Leaves);
        UE_LOG(LogTemp,Display,TEXT("REGIA PASS CheckDoors %s, %d routed actions"),*Summary,P.Received);
        SaveDoorResult(true,P.Step,P.Received,P.Sent,*Summary);
        Check.Reset();
        RequestEngineExit(TEXT("CheckDoors passed"));
        return;
    }
    P.Frames=0;
    P.Time=0.f;
    P.bSent=P.bTravel=false;
}

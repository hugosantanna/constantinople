#include "DistrictMode.h"
#include "YardJournal.h"
#include "Passers.h"
#include "RegiaProps.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

// Film the installed Unreal district. Each named take has 120 frames of
// pre-roll at 30 Hz. Production routes provide the survey marks, while the
// shopkeeper, buyers, resident and pottery still run their normal game code.
void ADistrictMode::YardFilm(FName Shot,int32 Frame,AVisitor* V,APlayerController* PC)
{
    constexpr float Dt=1.f/30.f;
    const bool First=Frame==-120;
    const auto Ease=[Frame](int32 Start,int32 End)
    {
        return FMath::SmoothStep(double(Start),double(End),double(Frame));
    };
    if(First&&FilmShot!="TestCampaign")
    {
        bFlying=false;
        bPhotograph=Shot!="Map"&&Shot!="Well"&&Shot!="Reading";
        bMap=bOptions=bHelp=bSignsHidden=false;
        bSources=bMapPad=false;
        Intro=ArrivalFade=NoticeSeconds=FlightNotice=0.f;
        Reading=Nearby=INDEX_NONE;
        ProofTime=-1.f;
        ReadChecks=TradeCheck=0;
        V->bShoulder=Shot=="Market";
        V->bFocus=false;
        if(bNight)SetLight(false);
    }

    // Rail takes use the native flight camera. The player stays behind
    // the camera, out of the nave, the light path and resident traffic.
    auto Rail=[&](int32 Count,FVector Begin,FVector End,FRotator From,FRotator To,float Lens0,float Lens1)
    {
        const double U=FMath::Clamp(double(Frame)/(Count-1),0.,1.);
        const double F=.48*U+.52*U*U*(3.-2.*U);
        const FVector Eye=FMath::Lerp(Begin,End,F)*100.;
        bFlying=true;
        FlyVelocity=First?FVector::ZeroVector:(Eye-FlyEye)/Dt;
        FlyEye=Eye;
        FlyFacing=FQuat::Slerp(From.Quaternion(),To.Quaternion(),F).Rotator();
        FlyFov=FMath::Lerp(Lens0,Lens1,float(F));
    };
    if(Shot=="Arrival")
    {
        // Keep the cross below the upper safe edge and the dome on the
        // left third. The south roofs and sails lead the eye out to sea.
        Rail(180,{-111.,80.,47.},{-89.,87.,39.},{-6.4,-21.6,0.},{-1.9,-31.4,0.},57.f,53.f);
        return;
    }
    if(Shot=="Nave")
    {
        // The west path under the great dome, clear of the ambo.
        Rail(240,{-33.18,.056,1.72},{-15.8,.035,3.87},{13.,0.,0.},{42.5,0.,0.},94.f,99.f);
        return;
    }
    if(Shot=="Gold")
    {
        // DonorFlight in Tools/donors.py uses the survey point plus the
        // ordinary 1.699 m visitor eye offset. FlyEye needs the eye itself.
        Rail(150,{-44.3,34.295,7.931},{-43.20,33.72,8.075},{1.2,-82.,0.},{.6,-91.,0.},99.f,84.f);
        return;
    }
    if(Shot=="Senate")
    {
        // Track inside the cypress row before turning square to the porch.
        Rail(150,{25.17,104.15,3.35},{26.94,96.15,1.82},{15.,-31.,0.},{21.,-9.,0.},92.f,89.f);
        return;
    }
    if(Shot=="Chalke")
    {
        Rail(150,{39.21,111.2,1.55},{46.94,118.57,2.56},{19.,62.,0.},{29.,84.,0.},79.f,85.f);
        return;
    }
    if(Shot=="Triumph")
    {
        // Enter on the gate axis from Chalke / Inner. Tip up to the
        // Guards / Triumph study of the reconstructed dome mosaic.
        Rail(150,{47.813,127.848,1.428},{47.798,137.856,1.404},
            {16.,90.,0.},{88.9,90.,0.},86.f,68.f);
        return;
    }
    if(Shot=="Court")
    {
        // Cross the bronze threshold at walking height. The previous map
        // ended at y=154.034. Verify actual paving beyond that edge.
        Rail(120,{47.82,148.88,1.42},{48.96,156.36,1.47},
            {3.6,90.,0.},{6.1,99.,0.},76.f,92.f);
        if(Frame==119)
        {
            FHitResult Ground;
            const bool Paved=GetWorld()->LineTraceSingleByChannel(Ground,FlyEye,
                FlyEye-FVector(0.,0.,300.),ECC_Visibility,FCollisionQueryParams(NAME_None,true,V))&&
                FMath::Abs(Ground.ImpactPoint.Z+34.3)<4.;
            FilmNotes+=Paved?TEXT("PASS palace court\n"):TEXT("FAILED palace court\n");
        }
        return;
    }
    if(Shot=="Headland")
    {
        // HouseHours / Empty on the upper street, facing the unlatched
        // house between neighbours. The walking datum is 2.148 metres.
        // Use the same clock advances as two presses of L in the game.
        if(Frame==52||Frame==124)ChangeHour(false);
        if(Frame==0||Frame==52||Frame==124)
            FilmNotes+=FString::Printf(TEXT("REGIA film street frame=%d evening=%d late=%d\n"),
                Frame,int32(bNight),int32(bLateNight));
        Rail(180,{76.01,-180.76,3.848},{77.31,-184.026,3.994},
            {6.8,-9.5,0.},{6.2,11.,0.},92.f,88.f);
        return;
    }
    if(Shot=="Weaver")
    {
        // SouthLane_-15219_14989. The indigo cover and wool rack share
        // the weaver's wall. Move in below the upper pair of windows.
        Rail(105,{-150.64126,144.01497,1.43},{-151.93605,146.08688,1.22},
            {4.3999,96.7097,0.},{6.7494,70.1822,0.},82.f,76.f);
        return;
    }
    if(Shot=="Dusk")
    {
        // Make the actual change of lighting within a single moving take.
        if(Frame==62&&!bNight)SetLight(true);
        Rail(150,{-29.,2.,2.82},{-22.,.82,2.21},{21.,-3.,0.},{25.,-1.,0.},88.f,83.f);
        return;
    }
    if(Shot=="City")
    {
        // Pull back from the bronze rider at (-56.75,104.72), with the
        // church across the square. Keep the lower third free for credits.
        Rail(150,{-51.8,120.7,37.1},{-48.2,131.,43.4},{2.1,-87.8,0.},{-7.5,-88.9,0.},78.f,73.f);
        return;
    }
    if(Shot=="Balance"||Shot=="Knot")
    {
        // Two independent returns to the street. The journal's actual
        // settlement determines which sign is present in the world.
        if(Shot=="Balance")
            Rail(126,{-138.18184,130.75436,1.221},{-137.04912,131.41954,1.286},
                {-.304,45.286,0.},{3.405,51.893,0.},57.f,31.f);
        else
            Rail(126,{-175.16248,156.23936,1.203},{-176.19915,158.66337,1.219},
                {-2.422,97.317,0.},{6.586,86.025,0.},58.f,35.f);
        return;
    }

    auto Stand=[&](FVector Ground,double Pitch,double Yaw,float Lens)
    {
        Go(V,PC,Ground*100.+FVector(0.,0.,91.),FRotator(Pitch,Yaw,0.));
        V->Sight->SetFieldOfView(Lens);
    };
    if(Shot=="Map")
    {
        if(First)Stand({-145.067,122.17,-.451},3.,-5.,78.f);
        bMap=true;
        bMapPad=true;
        MapIndex=Frame<32?0:Frame<64?2:9;
        return;
    }
    auto* Crowd=Pedestrians.Get();
    auto* Goods=Market.Get();
    if(Shot=="Reading")
    {
        // The survey mark from PlaqueText / ReadSenate. Keep the same
        // sight and distance checks a visitor must pass before pressing E.
        if(First)Stand({29.472,94.566,-.34},-4.,-24.,Preferences.Get(RegiaGuide::Lens));
        const double U=Ease(-9,21);
        PC->SetControlRotation(FRotator(-4.-13.*U,-24.-9.*U,0.));
        FindSite(V,PC,Dt);
        // Store both observations with the capture. Shipping builds may
        // strip the diagnostic log even when the game opens the plaque.
        if(Frame>=21&&Reading<0&&Nearby>=0&&UsePlaque(V,true,false,false))
        {
            FilmNotes+=FString::Printf(TEXT("REGIA film read frame=%d plaque=%d\n"),Frame,Reading);
            UE_LOG(LogTemp,Display,TEXT("REGIA film read frame=%d plaque=%d"),Frame,Reading);
        }
        if(Frame==FilmLength-1)
        {
            FilmNotes+=FString::Printf(TEXT("REGIA film guide plaque=%d\n"),Reading);
            UE_LOG(LogTemp,Display,TEXT("REGIA film guide plaque=%d"),Reading);
        }
        return;
    }
    if(Shot=="Market")
    {
        if(First)Stand({-168.035,128.979,-.46},2.24,-25.55,79);
        const double T=Ease(-8,173);
        PC->SetControlRotation(FRotator(2.24-3.55*T,-25.55+19.8*T,0.));
        if(Frame>=-8)
        {
            const FVector Here=V->GetActorLocation();
            const FVector To=FVector(-15298.5,12607.1,-46.)-Here;
            const auto Direction=To.GetSafeNormal2D();
            V->GetCharacterMovement()->MaxWalkSpeed=182.f;
            V->AddMovementInput(Crowd?Crowd->Guide(Here,Direction):Direction,1,true);
        }
        if(Goods)Goods->Update(this,V,PC,Dt);
        return;
    }
    if(Shot=="Well")
    {
        // The Anna stop from Tools/square.py. Ask the live neighbour rather
        // than playing an isolated animation or drawing replacement text.
        const FVector Base(-128,116,-.46);
        const FVector StandAt=Base+FVector(-49.146,23.021,-.041).RotateAngleAxis(-16.15,FVector::UpVector);
        const FVector To=FVector(.216,1.789,-.21).RotateAngleAxis(-16.15,FVector::UpVector);
        if(First)Stand(StandAt,To.Rotation().Pitch,To.Rotation().Yaw,65);
        // In the continuous run only the travel mark is shared. Move handles E.
        if(FilmShot=="TestCampaign")return;
        // Leave the right half clear for the final entry. Keep the
        // ordinary greeting centred on the native well conversation.
        const double U=Ease(17,137);
        const FRotator Offset=FilmShot=="Journal"?FRotator(-1.55,14.45-.85*U,0.):FRotator(0.,2.8*U,0.);
        PC->SetControlRotation(To.Rotation()+Offset);
        V->Sight->SetFieldOfView(float(65.-7.*Ease(3,145)));
        // The review bypasses Move. Refresh the counter's distance here
        // too, so returning to the well releases the bakery interaction.
        FRegiaInput Keys;
        Deal(V,PC,Dt,Keys);
        if(Crowd)
        {
            Crowd->LookForNeighbour(V,PC,this);
            FName Who;
            if(Frame>=12&&!ReadChecks&&Crowd->Greet(false,&Who))
            {
                // This legacy staged proof handles just the spoken line.
                // TestCampaign exercises the real menu and player reply.
                if(Journal)Journal->Hear(Who.ToString(),bPortuguese);
                ++ReadChecks;
                UE_LOG(LogTemp,Display,TEXT("REGIA film well greeting frame=%d"),Frame);
            }
        }
        if(Frame==148)UE_LOG(LogTemp,Display,TEXT("REGIA film well replies=%d"),ReadChecks);
        return;
    }
    if(Shot=="Bakery")
    {
        if(First)Stand({-138.711,131.236,-.399},-11.037,55.214,79.f);
        if(FilmShot=="TestCampaign")return;
        FRegiaInput Keys;
        // Request the next place in the queue during the warm-up. The
        // seller still waits for the outgoing customer to reach the window.
        Keys.Use=Frame>=-58&&!Trade.Active()&&Trade.Orders==0&&Trade.bInReach;
        if(Trade.State==ETrade::Examine)
        {
            const float U=FMath::Clamp(Trade.Clock/1.61f,0.f,1.f);
            Keys.X=Dt*217.f*FMath::Sin(U*UE_PI);
            Keys.Y=Dt*91.f*FMath::Sin(U*2.f*UE_PI);
            Keys.Eat=Trade.Clock>1.81f;
        }
        const auto Before=Trade.State;
        const float LastPhase=Trade.Phase;
        const int32 Meals=Trade.Meals;
        Deal(V,PC,Dt,Keys);
        // Match the recorded seller's .775 coin crossing in Bakehouse.
        if(Before==ETrade::Exchange&&LastPhase<.775f&&Trade.Phase>=.775f)
            UE_LOG(LogTemp,Display,TEXT("REGIA film coin frame=%d"),Frame);
        if(Trade.Meals>Meals)UE_LOG(LogTemp,Display,TEXT("REGIA film bite frame=%d"),Frame);
        if(Trade.State!=Before||Frame==FilmLength-1)
            UE_LOG(LogTemp,Display,TEXT("REGIA film bakery frame=%d state=%d orders=%d coins=%d meals=%d"),
                Frame,int32(Trade.State),Trade.Orders,Trade.Coins,Trade.Meals);
        return;
    }
    if(Shot=="Pottery"&&Goods)
    {
        constexpr double Heading=73.85;
        if(First)Stand({-154.603119,129.678536,-.458},-32.972,Heading,74);
        Goods->Update(this,V,PC,Dt);
        const int32 Jug=Goods->Places.IndexOfByPredicate([](const FWarePlace& P){return P.Id=="Head_Jug";});
        if(!Goods->Props.IsValidIndex(Jug)||!Goods->Props[Jug])return;
        auto* Clay=Goods->Props[Jug].Get();
        if(TradeCheck==0)
        {
            const FVector Eye=V->GetActorLocation()+FVector(0.,0.,80.);
            PC->SetControlRotation((Clay->GetCenterOfMass()-Eye).Rotation());
            if(Frame>=17&&Goods->Focus==Jug&&Goods->Use(V,PC->GetControlRotation())&&Goods->Held==Jug)
            {
                TradeCheck=1;
                UE_LOG(LogTemp,Display,TEXT("REGIA film lifted the jug frame=%d"),Frame);
            }
        }
        else if(TradeCheck==1)
        {
            const auto Look=FRotator(-32.972+35.972*Ease(17,58),Heading,0.);
            PC->SetControlRotation(Look);
            if(Frame>=77)
            {
                Goods->Release(Look.Vector());
                TradeCheck=2;
                UE_LOG(LogTemp,Display,TEXT("REGIA film released the jug frame=%d"),Frame);
            }
        }
        else if(Goods->State.IsValidIndex(Jug)&&Goods->State[Jug].Broken)
        {
            if(TradeCheck==2)
            {
                TradeCheck=3;
                Wait=float(Frame);
                UE_LOG(LogTemp,Display,TEXT("REGIA film clay broke frame=%d pieces=%d"),Frame,Goods->FragmentCount());
            }
            // Stock on the trestle blocks the view down behind the board.
            // Cut to the floor on the actual fracture and follow the shards.
            if(Frame-Wait>4.f)
            {
                const FVector Axis=FRotator(0.,Heading,0.).Vector();
                const FVector Spot=Clay->GetComponentLocation();
                const FVector Low=FVector(Spot.X,Spot.Y,-39.8)-Axis*51.;
                const double U=Ease(int32(Wait+4.f),158);
                bFlying=true;
                FlyEye=Low-Axis*(58.-U*10.)+FVector(0.,0.,124.-7.*U);
                FlyFacing=(Low-FlyEye).Rotation();
                FlyFov=66.f;
            }
        }
        if(Frame==157)
            UE_LOG(LogTemp,Display,TEXT("REGIA film pottery state=%d smashes=%d"),TradeCheck,Goods->Smashes);
    }
}

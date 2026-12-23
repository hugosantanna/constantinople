#include "EastWater.h"
#include "Acoustics.h"
#include "Components/CapsuleComponent.h"
#include "DistrictMode.h"
#include "EastSounds.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Passers.h"
#include "RegiaProps.h"

bool FEastWater::Init(ADistrictMode& Mode)
{
    if(!Mode.IsFirstHill())return false;
    static const FName Tags[]={TEXT("EastBlade"),TEXT("EastSpindle"),TEXT("EastBoard"),
        TEXT("EastFeed"),TEXT("EastBranches"),TEXT("EastSpills"),TEXT("EastRills"),TEXT("EastGlints")};
    static_assert(UE_ARRAY_COUNT(Tags)==Parts);
    for(TActorIterator<AActor> It(Mode.GetWorld());It;++It)
    {
        if(It->Tags.IsEmpty())continue;
        for(int32 I=0;I<Parts;++I)
        {
            if(!It->ActorHasTag(Tags[I]))continue;
            if(Mounted[I].IsValid())return false;
            Mounted[I]=*It;
            Rest[I]=It->GetActorTransform();
            if(I>=Feed)It->SetActorHiddenInGame(true);
            break;
        }
    }
    for(const auto& Part:Mounted)if(!Part.IsValid())return false;
    return true;
}

bool FEastWater::BoardPressed(APassers* Crowd)
{
    if(!Crowd)return false;
    // The imported roster can be reordered when household and fishing
    // visits are packed. Bind by the board at the first stop instead.
    const FVector Origin=Rest[Board].GetLocation();
    if(Roster.Get()!=Crowd)
    {
        if(Crowd->Neighbours.IsEmpty())return false;
        Roster=Crowd;
        Gardener=Crowd->Neighbours.IndexOfByPredicate([&](const FNeighbour& N)
        {
            return N.bDay&&N.Course.Num()>1&&!N.Wait.IsEmpty()&&N.Course[0].Equals(Origin,.5);
        });
    }
    if(!Crowd->Neighbours.IsValidIndex(Gardener))return false;
    const FNeighbour& N=Crowd->Neighbours[Gardener];
    // Allow a footfall to settle. Leave the board before the turn away.
    return !N.bAway&&N.Next==1&&N.Pause>.58f&&N.Pause<N.Wait[0]-.34f&&
           FVector::DistSquared(N.Location,Origin)<FMath::Square(32.);
}

bool FEastWater::CanReach(const ADistrictMode& M,const AVisitor& V)const
{
    if(!Mounted[Spindle].IsValid()||(M.bInspect&&M.Test!=TEXT("SluiceWalk"))||M.bFilm||M.bFreeze||M.bPhotograph||
       M.bFlying||M.Yard||M.Conversation||M.bMap||M.bHelp||M.bOptions||M.Study.bOpen||
       M.GalataIndex>=0||M.Reading>=0||M.BelowHill()||M.Trade.Active()||M.ArrivalFade>0.f||
       (M.Market.IsValid()&&(M.Market->Holding()||M.Market->HasFocus()))||!V.GetCharacterMovement()->IsMovingOnGround())return false;
    const auto Feet=V.GetActorLocation()-FVector(0.,0.,V.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    const FVector Aim=Rest[Spindle].GetLocation()-Feet;
    return FMath::Abs(Feet.Z-Rest[Board].GetLocation().Z)<40.&&
           Aim.X>-42.&&Aim.Y>-73.&&Aim.SizeSquared2D()<FMath::Square(187.)&&
           Aim.GetSafeNormal2D().Dot(V.GetControlRotation().Vector().GetSafeNormal2D())>.57;
}

FString FEastWater::Hint(const ADistrictMode& M,const AVisitor& V)const
{
    if(!CanReach(M,V))return {};
    if(M.bNight)return M.bPortuguese?TEXT("Comporta fechada até o amanhecer"):TEXT("Sluice closed until dawn");
    if(bCalling)return M.bPortuguese?TEXT("Fechar a comporta"):TEXT("Close the sluice");
    return M.bPortuguese?TEXT("Regar os canteiros"):TEXT("Water the beds");
}

void FEastWater::Call(ADistrictMode& M,bool Open)
{
    if(Open==bCalling)return;
    bCalling=Open;
    if(M.Acoustics)
        M.Acoustics->Work(Open?TEXT("EastSluice"):TEXT("EastLatch"),Rest[Blade].GetLocation(),Open?.28f:.23f);
}

bool FEastWater::Action(ADistrictMode& M,const AVisitor& V)
{
    if(!CanReach(M,V))return false;
    if(M.bNight)return true;
    // Closing by hand overrides the current footfall until the worker
    // leaves. Opening by hand always has a finite cut-off, even if we walk away.
    bReleased=bAtBoard;
    Manual=bCalling?0.f:10.f;
    Call(M,!bCalling);
    return true;
}

// Five on-foot stops at the real handle. Observe the worker's treadle,
// interrupt this visit, reopen by hand, allow the timed run to drain,
// then verify the night latch. Use the same reach and action path as E.
bool FEastWater::Review(ADistrictMode& M,const AVisitor& V,int32 Stop)
{
    for(const auto& Part:Mounted)if(!Part.IsValid())return false;
    const double Rise=Mounted[Blade]->GetActorLocation().Z-Rest[Blade].GetLocation().Z;
    const bool Flowing=bCalling&&Wet>.999f&&FMath::Abs(Rise-22.08)<.02&&
                       !Mounted[Spills]->IsHidden()&&!Mounted[Rills]->IsHidden();
    const bool Empty=!bCalling&&Wet==0.f&&FMath::Abs(Rise)<.02&&
                     Mounted[Spills]->IsHidden()&&Mounted[Rills]->IsHidden();
    UE_LOG(LogTemp,Display,TEXT("REGIA sluice stop=%d foot=%d manual=%.2f lift=%.2f wet=%.2f night=%d"),
           Stop,int32(bAtBoard),Manual,Rise,Wet,int32(M.bNight));
    if(Hint(M,V).IsEmpty())return false;
    switch(Stop)
    {
    case 0:return bAtBoard&&Flowing&&Action(M,V)&&!bCalling&&bReleased;
    case 1:return Empty&&Action(M,V)&&bCalling&&Manual>9.99f;
    case 2:return Flowing&&Manual>0.f;
    case 3:return Empty&&Manual==0.f;
    case 4:return M.bNight&&Empty&&Action(M,V)&&Manual==0.f&&!bCalling;
    default:return false;
    }
}

void FEastWater::Tick(ADistrictMode& M,const AVisitor& V,float Dt)
{
    if(Dt<=0.f||M.bFreeze)return;
    const bool Nearby=FVector::DistSquared(M.ReviewPosition(&V),Rest[Board].GetLocation())<FMath::Square(8700.);
    // A manual stop only covers one visit. Watch for the worker leaving
    // even when the visitor has already gone back to the street.
    if(!Nearby&&!bReleased&&Wet==0.f&&Opening==0.f&&Reach==0.f&&Pour==0.f&&!bCalling)return;
    for(const auto& Part:Mounted)if(!Part.IsValid())
    {
        if(M.Acoustics)FEastSounds::SetGate(*M.Acoustics,0.f);
        return;
    }
    bAtBoard=(Nearby||bReleased)&&!M.bNight&&BoardPressed(M.Pedestrians.Get());
    if(!bAtBoard)bReleased=false;
    Manual=Nearby&&!M.bNight?FMath::Max(0.f,Manual-Dt):0.f;
    Call(M,Manual>0.f||(bAtBoard&&!bReleased));
    if(!bCalling&&Wet==0.f&&Opening==0.f&&Reach==0.f&&Pour==0.f)return;
    // The front advances through the fork, then down the two falls and
    // finally into the beds. Downstream ripples drain after the gate closes.
    const auto Run=[Dt](float& Fraction,bool On,float Seconds)
    {
        Fraction=FMath::FInterpConstantTo(Fraction,On?1.f:0.f,Dt,1.f/Seconds);
    };
    const float Before=Opening;
    Run(Opening,bCalling,.88f);
    Run(Reach,Opening>.29f,1.12f);
    Run(Pour,Reach>.986f,.32f);
    Run(Wet,Pour>.92f,1.17f);
    Phase=FMath::Fmod(Phase+Dt,12.f);
    Pose(Opening!=Before);
    if(M.Acoustics)FEastSounds::SetGate(*M.Acoustics,Opening);
}

void FEastWater::Pose(bool Turning)
{
    const float Lift=FMath::SmoothStep(0.f,1.f,Opening);
    const auto Move=[&](EPart Part,double Height)
    {
        Mounted[Part]->SetActorLocation(Rest[Part].GetLocation()+FVector(0.,0.,Height));
    };
    // 13.6 cm pitch radius and a 93 degree stroke drive 22.1 cm of rack.
    if(Turning)
    {
        Move(Blade,22.08*Lift);
        Move(Board,-2.25*Lift);
        const FRotator Turn(0.,0.,93.*Lift);
        Mounted[Spindle]->SetActorRotation(Rest[Spindle].GetRotation()*Turn.Quaternion());
    }
    const float Wave=FMath::Sin(Phase*4.f*UE_PI);
    auto Flow=[&](EPart Part,bool Visible,const FVector& Scale)
    {
        auto* P=Mounted[Part].Get();
        if(P->IsHidden()==Visible)P->SetActorHiddenInGame(!Visible);
        if(Visible)P->SetActorScale3D(Rest[Part].GetScale3D()*Scale);
    };
    Flow(Feed,Lift>.035f,FVector(.25+.75*Lift+.024*Wave,1.,1.));
    // Fill towards the plants, drain down into the clay. Retracting the
    // visible ends here would pull the water backwards up the channels.
    auto Channel=[&](EPart Part,float Level,float& Length,double Depth)
    {
        Length=Level>.01f?FMath::Max(Length,Level):0.f;
        Flow(Part,Length>0.f,Part==Branches?FVector(Length,1.,1.):FVector(1.,Length,1.));
        if(Length>0.f)Move(Part,Depth*(Level/Length-1.f));
    };
    Channel(Branches,Reach,BranchLength,8.2);
    Flow(Spills,Pour>.01f,FVector(1.,.79+.24*Pour+.032*Wave,Pour));
    if(Pour>.01f)Move(Spills,58.4*(1.f-Pour));
    Channel(Rills,Wet,BedLength,5.2);
    // A few glints drift along both parallel runnels. Fade before wrapping.
    const float Pulse=FMath::Frac(Phase*.5f);
    const float Crest=FMath::Sin(Pulse*UE_PI);
    Flow(Glints,Wet>.99f&&Crest>.08f,FVector(1.,Crest,1.));
    if(Wet>.99f)Mounted[Glints]->SetActorLocation(Rest[Glints].GetLocation()+FVector(0.,166.*Pulse,0.));
}

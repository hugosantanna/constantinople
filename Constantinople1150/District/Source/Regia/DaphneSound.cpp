#include "DaphneSound.h"
#include "Acoustics.h"
#include "Engine/World.h"

namespace DaphneSound
{
    // A held lever can otherwise stack contacts on adjacent input frames.
    // Keep the latch and route independent so a quick solution still speaks.
    // Use the world's unpaused clock even if the panel stops the city.
    static bool Accept(URegiaAcoustics* Sound,ECue Cue,double Now)
    {
        constexpr int32 Count=int32(ECue::Return)+1;
        const int32 Index=int32(Cue);
        if(Index>=Count||!FMath::IsFinite(Now))return false;
        static TWeakObjectPtr<URegiaAcoustics> Owner;
        static double Last=-1.,Next[Count]={};
        if(Owner.Get()!=Sound||Now<Last)
        {
            Owner=Sound;
            for(double& T:Next)T=Now;
        }
        Last=Now;
        if(Now<Next[Index])return false;
        if(Cue==ECue::Lift||Cue==ECue::Lower)
            Next[int32(ECue::Lift)]=Next[int32(ECue::Lower)]=Now+.118;
        else Next[Index]=Now+.24;
        return true;
    }

    void Play(URegiaAcoustics* Sound,const FVector& Position,ECue Cue,int32 Weight)
    {
        if(!IsValid(Sound)||!Sound->IsEnabled()||Position.ContainsNaN())return;
        const UWorld* World=Sound->GetWorld();
        if(!World||!Accept(Sound,Cue,World->GetRealTimeSeconds()))return;
        const float Load=(FMath::Clamp(Weight,2,7)-2)*.2f;
        // The player's grip stays close. The rope, oak vanes and iron
        // pawl answer from the drum. No temple notes or map discovery.
        switch(Cue)
        {
        case ECue::Engage:
            // Rope draws taut through the hand before the first turn.
            Sound->Windlass(TEXT("Peel1"),.117f,.822f);
            Sound->Work(TEXT("Tap_wicker"),Position,.105f);
            break;
        case ECue::Lift:
            Sound->Windlass(TEXT("Tap_wood"),.211f+.047f*Load,1.13f-.316f*Load);
            Sound->Work(TEXT("Tap_wicker"),Position,.097f);
            break;
        case ECue::Lower:
            Sound->Windlass(TEXT("Tap_wicker"),.187f+.025f*Load,.81f-.182f*Load);
            Sound->Work(TEXT("Tap_cloth"),Position,.141f);
            break;
        case ECue::Overload:
            Sound->Windlass(TEXT("GroveStaves"),.288f,.634f-.108f*Load);
            Sound->Work(TEXT("Tap_cloth"),Position,.17f);
            break;
        case ECue::Balanced:
            // A slower latch under the iron strike distinguishes the
            // counterweight stop from the gallery's pressure plate.
            Sound->Windlass(TEXT("GroveLatch"),.273f,.835f);
            Sound->Work(TEXT("Tap_metal"),Position,.179f);
            break;
        case ECue::Choose:
            Sound->Work(TEXT("GroveStaves"),Position,.214f);
            break;
        case ECue::Retreat:
            Sound->Work(TEXT("Tap_cloth"),Position,.201f);
            break;
        case ECue::Return:
            Sound->Windlass(TEXT("SmallChange"),.172f,.786f);
            Sound->Work(TEXT("Tap_cloth"),Position,.129f);
            break;
        }
    }
}

#pragma once
#include "CoreMinimal.h"
#include "Yard.h"
#include "DelveWater.h"
#include "DelveStride.h"
#include "CryptLayout.h"
#include "CryptLoot.h"

// Read-only view of a single fixed step. Distances are Unreal world cm.
// Actor 0 is the player. Enemies carry positive, stable IDs for this fight.
enum class EDelveMode : uint8 { Passage, Solo, Pack };
enum class EDelvePhase : uint8 { Ready, Fight, Offer, Won, Fallen };
struct FDelveEnemy
{
    const FYardFighter* Body=nullptr; // stable only for this draw
    int32 Id=0;
    float Radius=40.f,Height=190.f;
    float Frozen=0.f; // remaining time before the locked pose releases
    bool Primed=false; // a heavy requested now can connect while frozen
    bool Lit=false; // enough burn remains for the ember blade to release it
    bool Boss=false;
    // Incoming attack. Warning rises from 0 to 1 at contact.
    FName Threat; // cut, slam, lunge, arrow, storm, echo
    float Warning=0.f,Reach=0.f,HalfAngle=0.f; // degrees. storm uses Reach as radius
    float Inner=0.f; // dry centre of the Keeper's returning bell wave, in cm
    FVector Aim=FVector::ForwardVector,Target=FVector::ZeroVector;
};
struct FDelvePulse
{
    // hit, crit, parry, guard, evade, heal, break, kill, swing, dodge,
    // shot, cast, landing, ring, stagger, current, arc, ice, thaw, shatter,
    // flare, cinder, iron, escape.
    // A break means an actual guard failed. Stagger means lost balance.
    FName Kind,Type; // Type is the resolved damage type or spell
    FName ShotKind; // volley, piercing, breach at release. Empty for ordinary shots.
    int32 Actor=0,Target=0,Serial=0;
    float Time=0,Amount=0,Reach=0,HalfAngle=0,Inner=0;
    FVector At=FVector::ZeroVector,Direction=FVector::ForwardVector;
    // Set once by the articulated pose. The original combat point remains
    // unchanged for damage, audio, replays and the headless simulation.
    TOptional<FVector> CatchPoint;
    // A parry can replace the attack with a stagger before the first pose.
    FName InterruptedStroke;
    TOptional<FVector> StopLocal;
    // Store the orientation at the same instant. A moving defender
    // must not rotate a rebounding blade as the board withdraws.
    TOptional<FQuat> StopBoard;
    // A broken guard still takes the first contact on the board.
    // The hand continues through it instead of recoiling.
    bool BrokeGuard=false;
    // Other victims in a cleave share the same weapon sweep.
    bool SecondaryMelee=false;
    // Only a surviving, unbraced melee contact loads the receiving rig.
    float MeleeLoad=0.f,FirstShown=-1.f;
    bool Caught()const{return Actor>0&&Target==0&&(Kind=="guard"||Kind=="parry");}
};
// A projection of the next shot against the room as it stands now.
// A moving target can still step out of the way during flight.
struct FDelveSight
{
    FVector Tip=FVector::ZeroVector;
    TArray<FVector,TInlineAllocator<3>> Hits;
    bool Shield=false;
};

struct FDelveParry
{
    enum class EReply : uint8 { None, Lower, Strike };
    static constexpr float Lead=.375f,Counter=.96f;
    int32 Source=INDEX_NONE;
    float Arrival=0,Window=0;
    bool Raised=false;
    bool Open()const{return Source>0&&Arrival<=Window;}
    EReply Reply(const FYardFighter& Hero)const
    {
        // A second warning still has priority. A buffered counter only
        // starts after guard is released, including through hit pause.
        if(Source>0||Hero.CounterTime<=0||Hero.HP<=0||Hero.Reload||Hero.Action.Kind!="idle")
            return EReply::None;
        if(Hero.Guarding)return EReply::Lower;
        return EReply::Strike;
    }
};

// A light sequence belongs to the weapon, even when one sweep touches
// several bodies. The larger score at the top counts individual hits
// and spells on its own, longer timer.
struct FDelveSequence
{
    static constexpr float Melee=1.21f,Shot=1.85f;
    static int32 Steps(const FYardFighter& H)
    {
        return H.Combo>0.f?FMath::Clamp(H.Chain,0,2):0;
    }
    static float EnchantCost(const FYardItem& Item)
    {
        if(Item.Magic<=0)return 0.f;
        return Item.Id=="emberblade"?8.f:9.f;
    }
};

// Capture what actually went through, before a lethal hit changes the
// resident's stance. Only the last three wounds of this descent are kept.
struct FDelveWound
{
    enum class EOpening : uint8 { Open, Storm, Echo, Flank, Drained, Chip, Windup, Flask, Stagger, Escape };
    FName Creature,Stroke;
    float Time=0,Loss=0;
    EOpening Opening=EOpening::Open;
};

// Record real floor crossings on the fixed clock. The landing can be
// blocked by a pier, or cancelled by a received hit. Neither should
// leave a mark ahead of the body. These fade before the next roll.
struct FDelveRoll
{
    static constexpr float Beats[3]={.17f,.35f,.75f};
    int32 Serial=INDEX_NONE,Count=0;
    FVector At[3]{};
    void Track(FVector From,FVector To,float Progress,float Step)
    {
        if(Step<=0.f)return;
        while(Count<3&&Beats[Count]<=Progress+Step)
        {
            const float Time=FMath::Clamp((Beats[Count]-Progress)/Step,0.f,1.f);
            At[Count]=FMath::Lerp(From,To,Time);
            ++Count;
        }
    }
};

struct FDelveView
{
    EDelveMode Mode=EDelveMode::Passage;
    EDelvePhase Phase=EDelvePhase::Ready;
    const FYard* Game=nullptr; // hero = Game->Fighters[0]. Items, Spells, Builds, Shots.
    TArray<FDelveEnemy> Enemies;
    TArray<FDelveSight,TInlineAllocator<5>> Sights;
    FDelveParry Parry;
    bool CanRecover=false,RollQueued=false;
    TArray<FDelveWound,TInlineAllocator<3>> Wounds;
    TArray<FDelveCurrent> Currents;
    TArray<FDelvePulse> Pulses; // past 1.25 seconds, oldest first
    const FDelvePulse* LastCatch() const
    {
        for(int32 I=Pulses.Num()-1;I>=0;--I)
        {
            const auto& P=Pulses[I];
            if(Clock-P.Time>.24f)break;
            if(P.Caught())return &P;
        }
        return nullptr;
    }
    FVector Centre=FVector::ZeroVector,Aim=FVector::ForwardVector,Cursor=FVector::ZeroVector;
    FVector Destination=FVector::ZeroVector;
    FDelveStride Footwork;
    FDelveRoll Roll;
    bool Moving=false,Pointer=false,Pad=false,PT=false,Boss=false,Help=false;
    bool Compact=true;
    float Clock=0,Elapsed=0,Damage=0,BestHit=0,Zoom=0,ComboTime=0;
    float Evade=0,EvadeMax=.76f,Flask=0,FlaskMax=5.f;
    int32 Flasks=2,Focus=INDEX_NONE,Combo=0,BestCombo=0,Kills=0,Iron=0,Alive=0;
    int32 Near=0; // 1 exit, 2 bell, 3 treasure, 0 none
    bool Expedition=false,SaveFailed=false;
    FCryptRoom Room;
    FCryptSatchel Pack;
    FCryptLoot Found;
    FName Hover;
    int32 Numbers=2; // 0 off, 1 critical and incoming, 2 all
    int32 Trails=2; // 0 off, 1 soft, 2 full
    FString Notice;
};

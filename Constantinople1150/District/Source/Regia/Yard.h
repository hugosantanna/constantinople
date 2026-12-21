#pragma once
#include "CoreMinimal.h"
#include "Math/RandomStream.h"
#include "UObject/WeakObjectPtr.h"

class AVisitor;
class APlayerController;
class UWorld;
class ADistrictMode;
class APassers;
class AHUD;
class UCanvas;
struct FMinimalViewInfo;
struct FYardArms;
struct FYardMenu;
struct FYardJournal;
struct FYardAudio;
struct FYardEffects;
struct FYardReview;
struct FYardShowcase;
struct FYardModels;
struct FDelve;

// Native yard data. World distances, reaches and speeds use Unreal centimetres.
// Clocks are seconds. Pierce, block, resist and progress are unit fractions.
struct FYardItem
{
    FName Id,Slot,Family,Type,Element;
    FString EN,PT,DetailEN,DetailPT;
    int32 Hands=1,Price=0;
    float Damage=0,Pierce=0,Reach=0,Speed=0,Cost=0,Magic=0,Weight=0,Armor=0,Block=0;
    float Cooldown=0,Heal=0,Ward=0;
    FString Name(bool Portuguese)const{return Portuguese?PT:EN;}
    FString Description(bool Portuguese)const{return Portuguese?DetailPT:DetailEN;}
    bool PlainArmour()const{return Family=="armor"&&DetailEN.IsEmpty()&&DetailPT.IsEmpty();}
    float ManaOnHit()const{return Magic<=0.f?0.f:Id=="froststaff"?9.f:8.f;}
};
struct FYardTalent : FYardItem
{
    FName School,Parent;
    int32 Tier=1;
};
struct FYardBuild : FYardItem
{
    TMap<FName,FName> Gear;
    TArray<FName> Spells,Talents;
};
struct FYardProfile
{
    TMap<FName,FName> Gear;
    TArray<FName> Spells,Talents,Owned,Starter;
    TMap<FName,int32> Stock;
    int32 Coins=160,Points=5,Rounds=3;
    FName Build="warden",Trainer="breaker",Difficulty="regular",Mode="duel";
    FName Quarry="ferryman";
    bool Locked=false,Relay=false;
};
// Per-visit state only. A damaged or unwritable profile may still be used
// for this visit. Do not serialise this copy or read a stale file over it.
struct FYardVisit : FYardProfile
{
    TArray<FName> Seals;
    FName Origin;
    int32 Wins=0,Losses=0,Site=0;
    bool Crossed=false,Sound=true,ReadOnly=false;
};
struct FYardStats
{
    float HP=140,Stamina=110,Mana=85,HPRegen=1,StaminaRegen=18,ManaRegen=8;
    float Damage=0,Speed=0,Armor=0,Pierce=0,Reach=0,Block=0,Weight=0,Capacity=38,Move=342;
    float Resist=0,SpellPower=1,Poise=0,Cost=0,GuardCost=1;
};
struct FYardAction
{
    FName Kind="idle",Spell;
    float Elapsed=0,Duration=0,Contact=0,Progress=0;
    bool Fired=false;
    float Power=1;
    FVector Heading=FVector::ForwardVector,Target=FVector::ZeroVector;
};
struct FYardFighter : FYardProfile
{
    // Shared by the actual guard and its equipment comparison. GuardDelay
    // still suppresses the window when the player repeatedly taps guard.
    static float ParrySeconds(FName Item){return Item=="buckler"?.236f:Item=="kite"?.148f:.18f;}
    FName Creature;
    FName ChapterSkin;
    int32 Side=0;
    FVector Feet=FVector::ZeroVector,Velocity=FVector::ZeroVector;
    float Yaw=0,Speed=0,Strafe=0,Forward=0,Clock=0;
    float HP=0,Mana=0,Stamina=0;
    float AwakenedAt=-1.f;
    FYardStats Stats;
    FYardAction Action;
    TMap<FName,float> Effects,Cooldowns;
    bool Guarding=false,Menu=false;
    float LastHurt=0,LastEffort=0,LastSpell=0,GuardTime=0,GuardDelay=0,Poise=0,Combo=0;
    int32 Chain=0;
    bool Reload=false;
    float NextStep=0,Draw=0,Invulnerable=0,Foot=0,GuardWindow=0,CounterTime=0;
    FVector Impulse=FVector::ZeroVector;
    bool Has(FName Key)const{return Talents.Contains(Key);}
    FVector Facing()const{return FRotator(0,Yaw,0).Vector();}
    FName Weapon()const{return Gear.FindRef("weapon");}
    FName Shield()const{return Gear.FindRef("shield");}
};
struct FYardEvent
{
    FName Creature;
    FName VictimCreature;
    FName Kind,Action,Weapon,Shield,Spell,Material,Resource,Type;
    int32 Actor=0,Target=1,Seed=0;
    bool Critical=false;
    float Damage=0,Pan=0,Distance=0,Clock=0,Duration=0,Contact=0;
    FVector At=FVector::ZeroVector;
};
struct FYardShot
{
    int32 Owner=0;
    FName Weapon,Spell,Kind;
    FVector Position=FVector::ZeroVector,Velocity=FVector::ZeroVector;
    float Age=0,Power=1,Radius=6,Distance=0,Gravity=0;
    // A piercing shaft can leave two living bodies behind it. Keep the
    // ids on the projectile so simultaneous arrows remain independent.
    TArray<int32,TInlineAllocator<2>> Passed;
};

struct FYardIntent
{
    FName Press;
    bool Block=false,Hold=false;
    float Ahead=0,Right=0,Buffer=0;
    void Queue(FName Key){Press=Key;Buffer=.18f;}
};

// One set per fighter and fresh bout, retained between rounds and during
// inventory changes. The presentation event list only retains two seconds.
struct FYardRecord
{
    int32 Landed=0,Missed=0,Parried=0,Blocked=0,Broken=0,Exhausted=0,Deflected=0;
    float Damage=0,Healing=0;
};

struct FYard
{
    // Side 0 = visitor. Side 1 = trainer.
    FYardFighter Fighters[2];
    FYardProfile Profile;
    TMap<FName,FYardItem> Items,Spells,Slots,Difficulties;
    TMap<FName,FYardBuild> Builds;
    TMap<FName,FYardTalent> Talents;
    TArray<FYardEvent> Events;
    TArray<FYardShot> Shots;
    TArray<FName> Seals;
    bool Crossed=false;
    FYardIntent Input[2];
    FYardRecord Record[2];
    float FightSeconds=0;
    FYardFighter Kept[2];
    FYardProfile Match,NextBuild;
    int32 MatchSite=0,NextSite=0;
    bool HasNext=false;
    void ApplyNext();
    FName FromMenu;
    bool HasKept=false,SaveEnabled=true,TestOnly=false,Playback=false,Cinematic=false;
    bool ProfileReadOnly=false;
    bool ChapterCombat=false,ChapterInsert=false;
    bool ReturnRequested=false,Cursor=false,OldNight=false,OldLate=false,OldPhotograph=false;
    int8 OldTorchChoice=-1;
    float OldHourSeconds=0,OldSkyDusk=0;
    double OldSkySeconds=-1.;
    bool WasDrawing=false,Pending=false,UsingPad=false;
    // Remember the question for this bout only. The journal owns the answer.
    bool LeonTrial=false;
    enum class ELeonCue : uint8 { None, Trial, Admission, Well };
    ELeonCue LeonCue()const;
    float AIThink=0,AICommit=0,AIReact=0,AIShift=1,NextStrike=0,LastSeen=0,LookSide=1;
    int32 AICycle=0,Serial=0,Drill=0,Passes=0,Wins=0,Losses=0,WonCoins=0;
    float Fraction=0,CameraHit=0,Sequence=0,Watchdog=0;
    FVector Park=FVector::ZeroVector,Eye=FVector::ZeroVector;
    FRotator ParkLook=FRotator::ZeroRotator,View=FRotator::ZeroRotator;
    float Lens=60;
    TWeakObjectPtr<UWorld> Stage;
    FRandomStream Dice{115011};
    FName Page="off",Tab="gear",Phase="ready",Reason;
    FName FilmView;
    int32 FilmAwaken=-1;
    bool Portuguese=false,Sound=true,Ready=false;
    float Clock=0,Countdown=0,Range=0,PreviewYaw=0,PreviewZoom=1,Feedback=0;
    int32 Round=1,Score[2]={0,0},Winner=-1;
    int32 Site=0;
    // The identity in the landing register survives a later loadout change.
    FName Origin;
    void SetSite(int32 Index);
    void FillTrees();
    FVector Centre=FVector::ZeroVector;
    float Radius=680;
    FString Notice;
    bool Active()const{return Page!="off";}
    bool Hunting()const{return Profile.Mode=="hunt";}
    bool Crossing()const;
    int32 ContestLength()const;
    bool HuntPreview()const{return Page=="menu"&&Tab=="train"&&Hunting()&&Fighters[0].Build==Profile.Build;}
    FYardStats Attributes(const FYardProfile& P)const;
    bool Trial(FYardProfile& P,FName Type,FName Id=NAME_None,FName Slot=NAME_None,int32 Index=0)const;
    bool Change(FName Type,FName Id=NAME_None,FName Slot=NAME_None,int32 Index=0);
    void Preview(const FYardProfile& P);
    void Fight();
    void PrepareRound();
    void Advance(float Dt,bool Think=true);
    void Step(float Dt,bool Think);
    void Decide(float Dt);
    void Act(int32 Side,float Dt);
    void Strike(int32 Side);
    void Impact(int32 Side,FName Kind,FName Spell,float Power,float Flight=0);
    void StartAction(int32 Side,FName Kind,float Duration,float Contact=0,FName Spell=NAME_None,float Power=1);
    void Projectiles(float Dt);
    void Position(float Dt);
    void UpdateCamera(float Dt,float Aspect);
    void Control(APlayerController& PC);
    void CheckRound();
    void Settle();
    bool Verify(FString& Report);
    FString ProfileFile;
    void CloseMenu();
    void Leave();
    void OpenMenu(FName NewTab);
    void Init();
    void Start(ADistrictMode* Mode,AVisitor* V,APlayerController* PC);
    bool Tick(ADistrictMode* Mode,AVisitor* V,APlayerController* PC,float Dt);
    void ReturnToStreet(ADistrictMode* Mode,AVisitor* V,APlayerController* PC);
    void Draw(AHUD& HUD,UCanvas& Surface);
    void Pose(APassers& Cast,float Dt);
    bool Camera(FMinimalViewInfo& Out)const;
    void Release();
    void Save();
    void Load();
    TSharedPtr<FYardVisit> RememberVisit()const;
    void LoadVisitor(const FYardVisit* Session,const FYardJournal* Journal);
    void Event(FName Kind,int32 Side=0,float Damage=0,FName Type=NAME_None,bool Critical=false,FName Resource=NAME_None,
        FName Action=NAME_None,FName Spell=NAME_None,const FVector* EventOrigin=nullptr);
    TSharedPtr<FYardArms> Arms;
    TSharedPtr<FYardMenu> Menu;
    TSharedPtr<FYardAudio> Audio;
    TSharedPtr<FYardEffects> Visuals;
    TSharedPtr<FYardReview> Review;
    TSharedPtr<FYardShowcase> Gallery;
    TSharedPtr<FDelve> Vault;
    FName GalleryRequest;
    TSharedPtr<FYardModels> Models;
};

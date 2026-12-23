#pragma once
#include "DelveView.h"
#include "DelveTuning.h"
#include "CryptThreats.h"
#include "CryptRun.h"

// One frame of player intent. Native input, film and headless walks share
// the same movement, aim, latency and action queue. All positions are world cm.
struct FDelveInput
{
    FVector Move=FVector::ZeroVector,Stick=FVector::ZeroVector;
    FVector Cursor=FVector::ZeroVector,Ray=FVector::DownVector;
    FName Press;
    bool Pointer=false,Pad=false,Hold=false,HeavyHeld=false,Block=false,Plant=false,KeepAim=false;
    bool Go=false,Help=false,Camera=false,GuardPressed=false;
    bool Adjust=false,Default=false;
    int32 Row=0,Nudge=0,PickRow=INDEX_NONE;
    int32 Weapon=0,Mode=0,Wheel=0;

    // Convert screen-relative controls once. Mouse deprojection and
    // recorded world-space orders already include the view rotation.
    void FromView(float Yaw)
    {
        if(Yaw==0.f)return;
        const FRotator Plane(0.,Yaw,0.);
        Move=Plane.RotateVector(Move);
        Stick=Plane.RotateVector(Stick);
    }
};

// The control experiment and its film use one queue. Empty slots produce
// neutral frames at the start. Never delay the interactive controller.
struct FDelveOrders
{
    TArray<FDelveInput> Pending;
    int32 Index=0;
    int32 GuardAt=INDEX_NONE,AnswerAt=INDEX_NONE,Threat=INDEX_NONE;
    int32 RollAt=INDEX_NONE;

    FDelveInput Submit(FDelveInput Orders)
    {
        if(!Pending.IsEmpty())
        {
            Swap(Orders,Pending[Index]);
            Index=(Index+1)%Pending.Num();
        }
        return Orders;
    }
};

struct FDelveFoe
{
    FYardFighter Body;
    FDelveEnemy Info;
    int32 Pattern=0;
    float Recovery=0,Flinch=0,EchoDelay=0,Burn=0,FrostGate=0;
    static constexpr float FirstTick=.68f,TickSpan=.79f,TickHeat=4.f;
    static constexpr float FlareReach=300.f;
    static float Cinder(float Distance)
    {
        return Distance>FlareReach?0.f:FMath::Lerp(.80f,.50f,FMath::SmoothStep(195.f,FlareReach,Distance));
    }
    int32 Heat()const;
    FVector LungeEnd=FVector::ZeroVector;
    float RunUp=0;
};

struct FDelveStage;
struct FCritterReaction;

// The Bell Vault never mutates street gear, journal, seals or the practice
// purse. One instance belongs to one FYard. A run owns all rewards until exit.
struct FDelve
{
    explicit FDelve(FYard& Yard);
    void Begin(EDelveMode Mode,FName Weapon,bool CloseView=false,TSharedPtr<FCryptRun> Expedition=nullptr);
    void Tick(APlayerController& PC,float Dt,float Aspect);
    void Play(const FDelveInput& Frame,float Dt,float Aspect=16.f/9.f);
    void Rehearse(APlayerController& PC,FName Shot,int32 Frame,int32 Length,FString& Report);
    void AppendRehearsal(FString& Report) const;
    void Suspend();
    bool CloseOverlay();
    void Pose(APassers& Cast,float Dt);
    void Outline(FMinimalViewInfo& Out)const;
    void Draw(AHUD& Hud,UCanvas& Canvas) const;
    void Release();
    static bool Verify(FString& Report);
    static bool BalanceCrypt(FString& Report);
    const FDelveView& Read() const {return V;}
    static EDelveMode Option(const FString& Text);
    static constexpr float HeroSize=34.f;
    static constexpr float FixedStep=1.f/120.f;
    static constexpr float RecoveryStart=.15f;
    static constexpr float ArcherRange=1630.f,ArrowSize=10.f;
    // Does the line of flight intersect the resident before reaching cover?
    static bool Incoming(FVector Centre,FVector From,FVector Heading,float Reach,float Radius,FVector Feet,int32 Layout=0);
    static bool InArc(const FVector& From,const FVector& Direction,const FVector& At,
        float Radius,float Reach,float HalfAngle);
    static bool InField(FVector Centre,const FDelveEnemy& Field,FVector Feet,int32 Layout=0);

private:
    FYard& G;
    FDelveView V;
    TSharedPtr<FCryptRun> Run;
    bool RouteOpen=false;
    float Withdraw=0;
    float RankPower=1.f,RankGuard=1.f,RankRecovery=1.f;
    void PopulateCrypt(const FCryptRoom& Room);
    void ChooseDoor();
    void NewRoom(bool Treasure);
    bool CheckWithdrawal();
    static bool VerifyExpedition(FString& Report);
    friend bool CryptThreats::Verify(FString&);
    friend struct FYardModels;
    FDelveTuning Tune;
    TArray<FDelveFoe> Foes;
    TSharedPtr<FDelveStage> Stage;
    int32 JointFrame=INDEX_NONE;
    FString JointRows;
    FDelveOrders FilmOrders;
    FDelveInput Keys;
    FVector DodgeDirection=FVector::ZeroVector;
    FName Queue;
    int32 Chase=INDEX_NONE,PoseTarget=INDEX_NONE,Serial=0,Camera=0;
    bool Repeat=false,Ground=false,Stalled=false,MouseCaptured=false;
    bool WaitLight=false,WaitHeavy=false,WaitGuard=false,ReleaseDraw=false;
    bool Follow=false,Counter=false,Finisher=false,Drawing=false;
    float Buffer=0,Slow=0,Shake=0,Message=0,StunGate=0;
    static constexpr float StandardZoom=.45f,ZoomStep=.105f;
    float Pitch=54,Zoom=StandardZoom,VisualStep=0,FrameLift=0;
    float SightAge=0,FlightTime=0;
    FVector SightEnd=FVector::ZeroVector;
    float WalkAdvance=0,StepAdvance=0,StepLeft=0;
    FVector Pivot=FVector::ZeroVector,FocusPoint=FVector::ZeroVector;
    FVector LookAhead=FVector::ZeroVector;
    FVector2D LastPixel=FVector2D(-1,-1);

    void Reset(EDelveMode Mode,FName Weapon,const FCryptRoom* Next=nullptr);
    void Spawn(FName Kind,double X,double Y,float Grace,bool Boss=false);
    void Start();
    void End(EDelvePhase Result);
    void Step(float Dt);
    void Present();
    void Hint(const TCHAR* EN,const TCHAR* PT,float For=1.15f);
    void Pulse(FName Kind,FName Type,int32 Actor,int32 Target,const FVector& At,
        float Amount=0,FVector Direction=FVector::ForwardVector,float Reach=0,float HalfAngle=0,float Inner=0);
    void Impact(float Seconds,float Kick);
    void Viewpoint(float Dt,float Aspect);
    FCritterReaction Receive(const FDelveFoe& E);
    void Audio(float Dt);
    void Input(APlayerController& PC,FDelveInput& Frame);
    void Listen(FDelveInput Frame);
    // Only the optional commandlet sweep varies the player's input policy.
    enum class EPilot : uint8 { Baseline,NoKite,EarlyGuard };
    FDelveInput Pilot(bool ReturnHome,int32 Station=0,EPilot Policy=EPilot::Baseline) const;
    friend struct FCryptResident;
    void Cancel(bool KeepLanding=false);
    FDelveFoe* Find(int32 Id);
    int32 Pick(bool* DirectShot=nullptr) const;
    void Aim();
    FVector GuardHeading() const;
    float EvadeCost() const;
    void Player(float Dt);
    float AttackTime(bool Heavy,bool Fast) const;
    float GuardWindow() const;
    static bool Recovering(const FYardAction& Action,float Later=0);
    void ReadParry();
    bool CanShatter(const FDelveFoe& Enemy) const;
    bool CanFlare(const FDelveFoe& Enemy) const;
    bool CanLink(const FDelveFoe& Enemy,float Left) const;
    bool Request(FName Kind);
    void Contact();
    void Magic(FName Spell);
    void Conduct(FDelveCurrent&& Charge,FVector At,float Radius,float Power);
    void Water();
    static constexpr float HeroArrowSize=9.f;
    void Launch(int32 Owner,FName Weapon,FName Spell,const FVector& At,FVector Heading,
        float Speed,float Power,float Size=HeroArrowSize);
    float FirstImpact(const FYardShot& Shot,const FVector& Next,int32& Victim) const;
    void Sight();
    void Arrows(float Dt);
    bool InFlight(FYardShot& Shot,const FVector& Next);
    enum class EHit : uint8 { Ordinary, Heavy, Shard, Splash, Burn, Flare };
    // True only if a braced guard caught this blow and stayed intact.
    bool Hit(FDelveFoe& Enemy,FName Type,float Raw,float Pierce,float Force,const FVector& Direction,
        bool Critical=false,EHit Source=EHit::Ordinary);
    void Thaw(FDelveFoe& Enemy,bool Cracked);
    void Hurt(FDelveFoe& Source,FName Type,float Damage,bool Heavy,bool Circle=false,
        FVector HitDirection=FVector::ZeroVector,FName Stroke=NAME_None);
    void Brain(FDelveFoe& Enemy,float Dt);
    void Warn(FDelveFoe& Enemy,FName Kind);
    void LungeStep(FDelveFoe& Enemy,float Dt);
    void Resolve(FDelveFoe& Enemy);
    void Space();
    void Move(FYardFighter& F,const FVector& Velocity,float Radius,float Dt);
    static void Action(FYardFighter& F,FName Kind,float Duration,float Contact,FVector Heading);
    static bool Advance(FYardFighter& F,float Dt);
    static bool Ranged(FName Weapon);
};

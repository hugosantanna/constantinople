#include "YardStudio.h"
#include "YardArms.h"
#include "YardHunt.h"
#include "YardEffects.h"
#include "IronStudio.h"
#include "InterfaceStyle.h"
#include "Camera/CameraTypes.h"

const FYardReview::FSetting FYardReview::Options[Count]={
    {TEXT("action"),TEXT("Action"),TEXT("Ação"),0,7,1,1},
    {TEXT("response"),TEXT("Response"),TEXT("Resposta"),0,4,1,0},
    {TEXT("gapCm"),TEXT("Opening gap"),TEXT("Distância inicial"),105,800,5,155},
    {TEXT("damage"),TEXT("Weapon damage"),TEXT("Dano da arma"),25,250,5,100},
    {TEXT("piercing"),TEXT("Pierce bonus"),TEXT("Perfuração extra"),-50,75,5,0},
    {TEXT("speed"),TEXT("Weapon speed"),TEXT("Velocidade"),50,175,5,100},
    {TEXT("armor"),TEXT("Target armour"),TEXT("Armadura do alvo"),0,300,10,100},
    {TEXT("effort"),TEXT("Stamina cost"),TEXT("Custo de vigor"),20,200,5,100},
    {TEXT("magic"),TEXT("Spell power"),TEXT("Poder mágico"),25,250,5,100},
    {TEXT("tempo"),TEXT("Playback"),TEXT("Reprodução"),5,150,5,50},
    {TEXT("angle"),TEXT("Orbit"),TEXT("Órbita"),-180,180,5,-70},
    {TEXT("height"),TEXT("Eye height"),TEXT("Altura da câmera"),35,320,5,130},
    {TEXT("fov"),TEXT("Field of view"),TEXT("Campo de visão"),30,100,2,52},
    {TEXT("fill"),TEXT("Sky fill"),TEXT("Luz do céu"),0,220,5,100},
    {TEXT("flash"),TEXT("Impact light"),TEXT("Luz de impacto"),0,160,5,100}
};

void FYardReview::Start(const FYard& Live)
{
    Test.TestOnly=true;
    Test.SaveEnabled=Test.Sound=false;
    Test.Init();
    Test.Portuguese=Live.Portuguese;
    Test.Playback=Live.Playback;
    ExitRequested=FileError=false;
    Drag=Hover=INDEX_NONE;
    LastPointer=WalkPointer=FVector2D(-1.,-1.);
    Base=Live.Page=="menu"?Live.Profile:static_cast<const FYardProfile&>(Live.Fighters[0]);
    Base.Locked=false;
    Base.Mode=Live.Hunting()?"hunt":"duel";
    Base.Quarry=Live.Profile.Quarry;
    Base.Rounds=1;
    Test.SetSite(Live.Site);
    Defaults();
    for(int32 K=0;K<Count;++K)Compare[K]=Values[K];
    Seek(0);
}

void FYardReview::Defaults()
{
    for(int32 K=0;K<Count;++K)Values[K]=Options[K].Default;
    const FYardItem& W=Test.Items.FindChecked(Base.Gear.FindRef("weapon"));
    Values[Distance]=W.Family=="bow"?565.f:FMath::Clamp(5.f*FMath::RoundToFloat((W.Reach-18.f)/5.f),115.f,235.f);
    if(Base.Mode=="hunt")
    {
        Values[Move]=4; // The visitor guards while the new opponent strikes.
        Values[Reply]=3;
        if(Base.Quarry=="archer")Values[Distance]=565.f;
        Values[Distance]=FMath::Max(Values[Distance],YardHunt::Spacing(Base.Quarry));
        Values[Distance]=5.f*FMath::CeilToFloat(Values[Distance]*.2f);
    }
    Rewind=true;
}

void FYardReview::Swap()
{
    for(int32 K=0;K<Count;++K)::Swap(Compare[K],Values[K]);
    Second=!Second;
    Rewind=true;
    Seek(Frame);
}

void FYardReview::Cycle(int32 Row,int32 Steps)
{
    if(Row<0||Row>=Count||Steps==0)return;
    const FSetting& S=Options[Row];
    float Next=Values[Row]+Steps*S.Step;
    if(Row==Move||Row==Reply)
        Next=Next>S.High?S.Low:Next<S.Low?S.High:Next;
    Values[Row]=FMath::Clamp(Next,S.Low,S.High);
    if(Row<Tempo){Rewind=true;Seek(Frame);}
}

// Replay at the game clock with a fixed seed. A scrub always fires from the
// same chest-height launch point, independent of the last rendered skeleton.
void FYardReview::Seek(int32 To)
{
    To=FMath::Clamp(To,0,LastFrame);
    const bool Scrub=Rewind||To<Frame;
    if(Rewind||To<Frame)
    {
        Contacts.Reset();
        Test.Profile=Base;
        Test.Wins=Test.Losses=0;
        Test.Fight();
        Test.Phase="fight";Test.Countdown=0;
        FYardFighter& A=Test.Fighters[0];
        FYardFighter& B=Test.Fighters[1];
        A.Stats.Damage*=.01f*Values[Damage];
        A.Stats.Pierce=FMath::Clamp(A.Stats.Pierce+.01f*Values[Pierce],0.f,1.f);
        A.Stats.Speed*=.01f*Values[Rate];
        A.Stats.Cost*=.01f*Values[Effort];
        A.Stats.SpellPower*=.01f*Values[Power];
        B.Stats.Armor*=.01f*Values[Armor];
        // Only a directed spell rehearsal starts with the cost available.
        // Live AI still needs a successful bite to heat a cold kiln.
        if(Test.Hunting()&&int32(Values[Reply])==2&&B.Spells.Num())
            B.Mana=FMath::Max(B.Mana,Test.Spells.FindChecked(B.Spells[0]).Cost);
        Test.Range=Base.Mode=="hunt"?FMath::Max(Values[Distance],YardHunt::Spacing(Base.Quarry)):Values[Distance];
        const FVector Offset=A.Facing()*(.5f*Test.Range);
        A.Feet=Test.Centre-Offset;
        B.Feet=Test.Centre+Offset;
        Frame=0;
        Rewind=false;
    }
    const int32 Last=Frame;
    const bool Record=RegiaInterface::IronActive();
    while(Frame<To)
    {
        FYardIntent& A=Test.Input[0];
        FYardIntent& B=Test.Input[1];
        const int32 Action=int32(Values[Move]),React=int32(Values[Reply]);
        if(Frame==12)
        {
            const FName Keys[]={"light","heavy","bash","dodge","block"};
            if(Action!=4)A.Queue(Action<5?Keys[Action]:Base.Spells[Action-5]);
        }
        A.Block=Action==4&&Frame>=36&&Frame<174;
        if(Test.Hunting())
        {
            if(Frame==12&&React==1)B.Queue("light");
            if(Frame==12&&React==2)B.Queue(Test.Fighters[1].Spells[0]);
        }
        else B.Block=React==1||(React==2&&Frame>44&&Frame<142);
        if(React==3&&Frame==12)B.Queue("heavy");
        const int32 Serial=Test.Serial;
        Test.Advance(1.f/120.f,React==4);
        ++Frame;
        // Fight lights expire early. Retain exact ticks for all three seconds
        // without extending the lifetime of those effects or live events.
        if(Record&&Test.Serial!=Serial)
            for(const auto& E:Test.Events)
                if(E.Seed>Serial&&(E.Kind=="impact"||E.Kind=="block"||E.Kind=="parry"||
                    E.Kind=="break"||E.Kind=="miss"))
                    Contacts.Add(FContact{Frame,E.Actor,E.Kind,E.Damage});
    }
    PoseDt=Scrub?0.f:float(Frame-Last)/120.f;
}

void FYardReview::NextContact()
{
    Playing=false;
    Fraction=0;
    // Inspect this three-second simulation only. Seeking the same tick again
    // reconstructs its events, resources and pose from the same fixed seed.
    const int32 Here=Frame;
    Seek(LastFrame);
    int32 To=Here;
    if(Contacts.IsEmpty())
    {
        FileError=false;
        FlashTime=2.4f;
        Message=Test.Portuguese?TEXT("Sem contato neste ensaio"):TEXT("No contact in this take");
    }
    else
    {
        To=Contacts[0].Frame;
        for(const FContact& C:Contacts)if(C.Frame>Here){To=C.Frame;break;}
    }
    Seek(To);
}

bool FYardReview::Camera(FMinimalViewInfo& Out)const
{
    if(!Test.Camera(Out))return false;
    if(RegiaInterface::IronActive())
    {
        // Offset the optical centre instead of turning the camera away from
        // the duel. This also centres the action on tall or very wide screens.
        const IronStudio::FLayout Layout(ViewAspect,1.f);
        const auto Stage=Layout.Stage();
        Out.AspectRatio=ViewAspect;
        Out.AspectRatioAxisConstraint=EAspectRatioAxisConstraint::AspectRatio_MaintainXFOV;
        Out.bConstrainAspectRatio=false;
        Out.OffCenterProjectionOffset=FVector2D(1.-2.*Stage.CX()/Layout.W,2.*Stage.CY()/Layout.H-1.);
        Out.PostProcessSettings.bOverride_MotionBlurAmount=true;
        Out.PostProcessSettings.MotionBlurAmount=0.f;
    }
    return true;
}

void FYardReview::Aim(float Aspect)
{
    const FVector A=Test.Fighters[0].Feet,B=Test.Fighters[1].Feet;
    const bool Wings=Test.Fighters[1].Creature=="gryphon";
    const bool Hound=Test.Fighters[1].Creature=="hound";
    if(RegiaInterface::IronActive())
    {
        ViewAspect=FMath::Clamp(Aspect,.25f,6.f);
        const IronStudio::FLayout Layout(ViewAspect,1.f);
        const auto Stage=Layout.Stage();
        const bool Large=Test.Fighters[1].Creature=="keeper";
        const double Z=Wings?136.:Large?127.:Hound?96.:111.;
        const FVector Mid=(A+B)*.5+FVector(0,0,Z);
        const double Tall=Wings?412.:Large?382.:Test.Hunting()?340.:306.;
        const double Across=FVector::Dist2D(A,B)+(Wings?304.:Test.Hunting()?244.:202.);
        const double Window=FMath::Max(Tall*ViewAspect*Layout.H/Stage.H,Across*Layout.W/Stage.W);
        Test.Lens=Values[Lens];
        const double Orbit=Window/(2.*FMath::Tan(FMath::DegreesToRadians(.5*Test.Lens)));
        const FRotator Facing(0,(B-A).Rotation().Yaw+Values[Angle],0);
        Test.Eye=Mid-Facing.Vector()*Orbit+FVector(0,0,Values[Height]-Z);
        Test.View=(Mid-Test.Eye).Rotation();
        return;
    }
    const FVector Target=(A+B)*.5+FVector(0,0,Wings?123.:Hound?86.:97.);
    Test.Lens=Values[Lens];
    const double Span=FMath::Max((Wings?406.:Test.Hunting()?328.:298.)*FMath::Max(1.f,Aspect),FVector::Dist2D(A,B)+222.);
    const double Radius=Span/(2*FMath::Tan(FMath::DegreesToRadians(.5*Test.Lens)));
    const FRotator Heading(0,(B-A).Rotation().Yaw+Values[Angle],0);
    Test.Eye=Target-Heading.Vector()*Radius+FVector(0,0,Values[Height]-97.);
    Test.View=(Target-Test.Eye).Rotation();
    // Keep the subject in the uncovered three quarters of the image.
    Test.View.Yaw-=Test.Lens*.112f;
}

void FYardReview::Render(APassers& Cast,FYard& Live)
{
    if(!Live.Arms)return;
    Test.Arms=Live.Arms;
    Test.Arms->Update(Cast,Test,PoseDt);
    if(Live.Visuals)Live.Visuals->Update(Cast,Test,PoseDt,.01f*Values[Fill],.01f*Values[Flash]);
    Test.Arms.Reset();
}

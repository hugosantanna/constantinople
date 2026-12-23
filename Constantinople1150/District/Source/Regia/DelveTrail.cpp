#include "DelveTrail.h"
#include "DelveGround.h"
#include "Yard.h"
#include "YardForge.h"

void FDelveTrail::Sample(const FYardFighter& H,float Clock,FVector Centre,FVector Root,FVector Tip,int32 Layout)
{
    const auto& A=H.Action;
    const FName Id=H.Creature.IsNone()?H.Weapon():H.Creature;
    const bool Attacking=(A.Kind=="light"||A.Kind=="heavy")&&A.Contact>0.f;
    const bool Next=Attacking&&FMath::Abs(Clock-A.Elapsed-Start)>.002f;
    if(Id!=Weapon||Next||H.HP<=0||(!Points.IsEmpty()&&Clock<Points.Last().At))
    {
        Points.Reset();
        Weapon=Id;Start=Clock-A.Elapsed;
        Heavy=A.Kind=="heavy";Life=Id=="hound"?.074f:Heavy?.146f:.109f;
    }
    // Preserve the stroke on an impact pause. The advancing combat clock
    // erases the ribbon smoothly through a recovery cancel or interruption.
    int32 Gone=0;
    while(Gone<Points.Num()&&Clock-Points[Gone].At>=Life)++Gone;
    if(Gone)Points.RemoveAt(0,Gone,EAllowShrinking::No);
    if(!Attacking||H.HP<=0||Id=="archer"||YardForge::Launcher(Id)||Root.ContainsNaN()||Tip.ContainsNaN()||
        (!Points.IsEmpty()&&Clock<=Points.Last().At))return;
    const float Before=FMath::Min(.14f,A.Contact*.55f);
    const float After=FMath::Min(.135f,(A.Duration-A.Contact)*.39f);
    if(A.Elapsed<A.Contact-Before||A.Elapsed>A.Contact+After)return;
    if(FVector::DistSquared(H.Feet,Root)>FMath::Square(280.)||
        FVector::DistSquared(Root,Tip)>FMath::Square(285.)||
        !DelveGround::Clear(Centre,H.Feet,Root,2,Layout))return;
    const FVector Axis=(Tip-Root).GetSafeNormal();
    const double T=FMath::Clamp(double(DelveGround::WallTime(Centre,Root,Tip,3,Layout)),0.,1.);
    Tip=FMath::Lerp(Root,Tip,T);
    if(FVector::DistSquared(Root,Tip)<FMath::Square(Id=="hound"?7.:18.))return;
    if(!Points.IsEmpty()&&!DelveGround::Clear(Centre,Points.Last().Tip,Tip,1,Layout))
        Points.Reset();
    Points.Add(FSample{Tip,Axis,Clock});
}

bool FDelveTrail::Verify(FString& Report)
{
    FDelveTrail Trail;
    FYardFighter H;
    H.Gear.Add("weapon","longsword");
    H.HP=100;H.Feet=FVector::ZeroVector;
    H.Action.Kind="light";H.Action.Contact=.2f;H.Action.Duration=.54f;
    auto Add=[&](float At,float Elapsed,FVector Tip)
    {
        H.Action.Elapsed=Elapsed;
        Trail.Sample(H,At,FVector::ZeroVector,H.Feet+FVector(0,0,116),Tip);
    };
    int32 Checks=0;bool OK=true;
    auto Check=[&](bool Good){++Checks;OK&=Good;};
    const FVector Left(91,-84,132),Front(164,0,91),Right(88,94,78);
    Add(.02f,.02f,Left);
    Check(Trail.Points.IsEmpty());
    Add(.14f,.14f,Left);Add(.2f,.2f,Front);Add(.2f,.2f,Right);
    Check(Trail.Points.Num()==2&&Trail.Points.Last().Tip.Equals(Front));
    Add(.25f,.25f,Right);
    Check(Trail.Points.Num()==2&&Trail.Points[0].Tip.Equals(Front)&&Trail.Points.Last().Tip.Equals(Right));
    H.Action.Kind="dodge";Add(.39f,.01f,Left);
    Check(Trail.Points.IsEmpty());
    H.Action.Kind="heavy";
    H.Feet=FVector(-154,440,0);
    Add(.88f,.18f,FVector(110,440,92));
    Check(Trail.Points.Num()==1&&Trail.Points.Last().Tip.X<-85.&&Trail.Heavy);
    H.Gear.Add("weapon","longbow");Add(.91f,.21f,Left);
    Check(Trail.Points.IsEmpty());
    H.Gear.Add("weapon","spear");H.Feet=FVector::ZeroVector;
    Add(1.f,.17f,Front);Add(1.6f,.17f,Right);
    Check(Trail.Points.Num()==1&&Trail.Points[0].Tip.Equals(Right));
    H.Creature="hound";H.Action.Kind="light";
    Add(2.0f,.17f,FVector(13,0,110));Add(2.03f,.20f,FVector(21,0,109));
    Check(Trail.Points.Num()==2&&Trail.Weapon=="hound"&&Trail.Life<.08f);
    H.Creature="archer";Add(2.04f,.21f,Front);
    Check(Trail.Points.IsEmpty());
    H.Creature="keeper";Add(2.05f,.22f,Right);
    Check(Trail.Points.Num()==1&&Trail.Weapon=="keeper");
    H.HP=0;Add(2.06f,.23f,Left);
    Check(Trail.Points.IsEmpty());
    Report+=FString::Printf(TEXT("%s vault weapon trail checks=%d\n"),OK?TEXT("PASS"):TEXT("FAILED"),Checks);
    return OK;
}

#include "CryptRoute.h"

namespace CryptRoute
{
struct FStop {FVector At; double Left;};
#include "CryptRoute.inl"
static_assert(Vault9+1==UE_ARRAY_COUNT(Stops));

FVector Chest(){return LoftChest;}

static const TCHAR* Hint(int32 Next,bool PT)
{
    if(Next<=Runner)return PT?TEXT("Siga a passadeira até a escada"):TEXT("Follow the runner to the stairs");
    if(Next<=Head)return PT?TEXT("Contorne o corrimão"):TEXT("Go around the railing");
    if(Next<=Foot)return PT?TEXT("Desça até a padaria"):TEXT("Go downstairs to the bakery");
    if(Next<=Shop)return PT?TEXT("Contorne o balcão"):TEXT("Go around the counter");
    if(Next<=Door)return PT?TEXT("Saia pela porta da padaria"):TEXT("Leave through the bakery door");
    if(Next<=Street)return PT?TEXT("Vá até a rua e vire à esquerda"):TEXT("Walk to the lane and turn left");
    if(Next<=Bend)return PT?TEXT("Passe pelas casas até a curva"):TEXT("Pass the houses and reach the bend");
    if(Next<=Outlook)return PT?TEXT("Siga a curva à direita"):TEXT("Follow the bend to the right");
    if(Next<=CourtTurn)return PT?TEXT("Siga a mureta até o arco"):TEXT("Follow the parapet to the arch");
    if(Next<=Gate)return PT?TEXT("Vire à esquerda e passe pelo arco"):TEXT("Turn left through the arch");
    if(Next<=EastWalk)return PT?TEXT("Atravesse o pátio até o pomar"):TEXT("Cross the court to the orchard");
    if(Next<=Stair)return PT?TEXT("Vá até a entrada do pórtico"):TEXT("Walk to the porch entrance");
    if(Next<=Flight0)return PT?TEXT("Vire à direita e entre no pórtico"):TEXT("Turn right into the porch");
    if(Next<=Flight6)return PT?TEXT("Desça a escada sul"):TEXT("Descend the south stair");
    if(Next<=Vault2)return PT?TEXT("Siga pela galeria abobadada"):TEXT("Follow the vaulted gallery");
    if(Next<=Vault4)return PT?TEXT("Contorne a curva da galeria"):TEXT("Round the bend in the gallery");
    if(Next<=Vault6)return PT?TEXT("Suba a escada curta"):TEXT("Climb the short flight of steps");
    return PT?TEXT("Siga até a porta da cripta"):TEXT("Approach the vault door");
}

FStep Guide(FVector Feet,bool PT)
{
    // Project in plan so the individual treads cannot move the arrow
    // backwards. Use elevation to separate the loft, shop and undercroft.
    int32 Next=INDEX_NONE;
    double Best=0.,Gap=0.,Left=0.;
    FVector On=Feet;
    const auto Across=(Stops[Runner].At-Stops[Landing].At).GetSafeNormal2D();
    const auto Along=(Stops[Head].At-Stops[Landing].At).GetSafeNormal2D();
    const double SideOfRail=FVector::DotProduct(Feet-Stops[Landing].At,Across);
    const double PastEnd=FVector::DotProduct(Feet-Stops[Foot].At,Along);
    const bool Outside=Feet.Z<Stops[Shop].At.Z-18.;
    const bool BehindCounter=SideOfRail>85.&&PastEnd<0.&&
        FVector::DotProduct(Feet-Stops[Shop].At,Across)<0.&&FMath::Abs(Feet.Z-Stops[Shop].At.Z)<18.;
    for(int32 I=Runner;I<=Vault9;++I)
    {
        // The solid side of the flight separates it from the shop. Outside
        // the bakery, rejoin on the lane side of the sill.
        if(I>=Head&&I<=Turn&&FMath::Abs(SideOfRail)>85.)continue;
        if(I<=Door&&Outside)continue;
        if(I>Shop&&I<=Street&&BehindCounter)continue;
        const FVector A=Stops[I-1].At,D=Stops[I].At-A;
        const double T=FMath::Clamp(((Feet.X-A.X)*D.X+(Feet.Y-A.Y)*D.Y)/D.SizeSquared2D(),0.,1.);
        const FVector P=A+D*T;
        const double Height=FMath::Abs(Feet.Z-P.Z),Side=FVector::DistSquared2D(Feet,P);
        if(Height>90.||Side>1800.*1800.)continue;
        // Allow the measured 12.4 cm rise between the route and the treads
        // plus the small floor offset of the player's capsule.
        const double Score=Side+FMath::Square(4.*FMath::Max(0.,Height-16.));
        if(Next!=INDEX_NONE&&Score>Best)continue;
        Next=I;
        Best=Score;
        Gap=FMath::Sqrt(Side);
        Left=Stops[I].Left+(1.-T)*(Stops[I-1].Left-Stops[I].Left);
        On=P;
    }
    // Behind the building the nearest point would lead through the wall.
    if(Next==INDEX_NONE||(Outside&&Next<=Street&&FVector::DotProduct(Feet-Stops[Door].At,Across)<-34.))
        return {Feet,0,FString(),false};
    if(Next==Runner&&PastEnd>0.&&SideOfRail<130.)
    {
        // The far end of the loft wraps around the opening in the floor.
        const auto Corner=Feet+Across*FVector::DotProduct(Stops[Runner].At-Feet,Across);
        Gap=FVector::Dist2D(Feet,Corner)+FVector::Dist2D(Corner,On);
        On=Corner;
    }

    // Rejoin the walk first when off track. On it, look ahead only as far
    // as the next surveyed corner. Advance just before reaching a waypoint
    // so walking past it or returning from the Y shortcut needs no state.
    if(Next<Vault9&&FVector::DistSquared2D(Feet,Stops[Next].At)<18.*18.)
        On=Stops[Next++].At;
    const double Ahead=Next<=Apron?110.:(Next<=Stair?500.:220.);
    const FVector Target=Gap>FMath::Min(Ahead,160.)?Feet+(On-Feet).GetClampedToMaxSize(Ahead):
        On+(Stops[Next].At-On).GetClampedToMaxSize(Ahead);
    return {Target,int32(FMath::RoundToInt((Left+Gap)*.01)),Hint(Next,PT),true};
}

bool Verify(FString& Report)
{
    auto Fail=[&Report](const TCHAR* Why,int32 Stop)
    {
        Report+=FString::Printf(TEXT("FAILED crypt route (%s, stop %d)\n"),Why,Stop);
        return false;
    };
    // Visit every leg in both orders. Turning back along the walk must
    // recover the same distance, including on the stairs and at the sill.
    for(int32 Pass=0;Pass<2;++Pass)
    for(int32 Leg=1;Leg<=Vault9;++Leg)
    {
        const int32 I=Pass?Vault9-Leg+1:Leg;
        const auto& A=Stops[I-1];
        const auto& B=Stops[I];
        if(FMath::Abs(A.Left-B.Left-FVector::Dist(A.At,B.At))>.02)return Fail(TEXT("distance"),I);
        for(int32 J=0;J<=8;++J)
        {
            const double T=(Pass?8-J:J)*.125;
            const FVector At=A.At+(B.At-A.At)*T;
            const auto Step=Guide(At+FVector(0.,0.,Pass?14.:0.),Pass!=0);
            const double Left=A.Left+(B.Left-A.Left)*T;
            if(!Step.Nearby||Step.Hint.IsEmpty()||Step.Hint.Len()>=44||
               FMath::Abs(Step.Metres-Left*.01)>.501||FVector::Dist2D(At,Step.Target)>520.)
                return Fail(TEXT("guidance"),I);
        }
    }
    const auto Upstairs=Guide(Chest(),false);
    FVector Below=Chest();
    Below.Z=Stops[Shop].At.Z;
    const auto Downstairs=Guide(Below,false);
    if(!Upstairs.Nearby||FMath::Abs(Upstairs.Target.Z-Stops[Loft].At.Z)>.1||
       !Downstairs.Nearby||FMath::Abs(Downstairs.Target.Z-Below.Z)>20.)
        return Fail(TEXT("chest and shop"),Loft);
    const auto Shortcut=Guide(Stops[Vault8].At,false);
    const auto Lane=(Stops[Parapet].At-Stops[Outlook].At).GetSafeNormal2D();
    const FVector Side(Lane.Y,-Lane.X,0.);
    if(!Shortcut.Nearby||Shortcut.Metres!=9||
       !Guide(Stops[Parapet].At+Side*1799.,false).Nearby||Guide(Stops[Parapet].At+Side*1801.,false).Nearby)
        return Fail(TEXT("shortcut or off route"),Vault8);
    const auto PorchTurn=Guide(Stops[Stair].At+(Stops[Orchard].At-Stops[Stair].At)*.25,false);
    if(FVector::Dist2D(PorchTurn.Target,Stops[Stair].At)>.01||
       FVector::Dist2D(Guide(Stops[Parapet].At+Lane*150.,false).Target,
           Guide(Stops[Parapet].At,false).Target+Lane*150.)>.01)
        return Fail(TEXT("heading or porch jamb"),Stair);
    // Follow just the returned target all the way through the corners.
    FVector Here=Stops[Loft].At;
    for(int32 J=0;J<2000&&FVector::Dist(Here,Stops[Vault9].At)>1.;++J)
    {
        const auto Step=Guide(Here,false);
        if(!Step.Nearby)return Fail(TEXT("lost walk"),J);
        Here+=(Step.Target-Here).GetClampedToMaxSize(17.);
    }
    if(FVector::Dist(Here,Stops[Vault9].At)>1.)return Fail(TEXT("stalled"),Vault9);
    Report+=FString::Printf(TEXT("PASS crypt route, %d stops both ways, %d m from loft\n"),
        int32(UE_ARRAY_COUNT(Stops)),Guide(Stops[Loft].At,false).Metres);
    return true;
}
}

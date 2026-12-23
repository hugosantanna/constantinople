// Draw only while the resident's underground guide is active. Keep the
// same north and the same bend choices as the street chart and compass.
static bool DrawDaphneInset(AHUD& Hud,UCanvas& Canvas,const FCryptResident& Home,
    const AVisitor& Visitor,float Yaw,bool PT)
{
    using namespace RegiaYardUI;
    const auto* Visit=Home.Palace.Get();
    if(!Visit||!Home.Run||Home.MenuOpen()||Canvas.SizeX<2||Canvas.SizeY<2||
        !GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return false;
    const FVector Feet=Visitor.GetActorLocation()-FVector(0.,0.,Visitor.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    FVector Next;
    FString Name,Hint;
    int32 Metres;
    bool Ready;
    if(!Visit->Guide(Feet,PT,Next,Metres,Ready,Name,Hint))return false;
    const auto Goal=Visit->Destination();
    DaphneTrail::FPlan Plan;
    if(!DaphneTrail::Plan(Feet,Goal,Plan))return false;

    const bool Dark=Folio::Iron();
    const float W=Dark?302.f:336.f,H=Dark?216.f:243.f;
    const float K=FMath::Min(Canvas.SizeX/(Dark?1290.f:1440.f),Canvas.SizeY/960.f);
    FPaint P(Hud,Canvas,K,Canvas.SizeX-(W+20)*K,20*K);
    P.UseGuideType();
    P.FineLines=true;
    if(Dark)
    {
        P.Gradient(0,0,W,H,Fade(Ink,.94f),Fade(Ink,.77f));
        P.Label(PT?TEXT("Palácio de Dafne"):TEXT("Palace of Daphne"),14,23,22,Ivory,183);
        // The interaction prompt already spells out the use key. Here the
        // value is path length to the landmark, including turns and stairs.
        P.End(Ready?(PT?TEXT("Chegou"):TEXT("Arrived")):
            FString::Printf(TEXT("%d m"),FMath::Max(1,Metres)),W-14,23,20,Ready?Up:Gold,81);
        P.Rect(14,43,W-28,1,Fade(Edge,.8f));
    }
    else
    {
        P.Plate(0,0,W,H,Brass,Fade(Ink,.93f),11,1.5f);
        P.Label(PT?TEXT("Palácio de Dafne"):TEXT("Palace of Daphne"),17,23,24,Ivory,198);
        P.End(Ready?TEXT("E / A"):FString::Printf(TEXT("%d m"),FMath::Max(1,Metres)),W-17,23,21,Gold,83);
        P.Line(15,43,W-15,43,Edge,1);
    }

    const auto Sheet=[](const FVector& At){return ProjectHill(At.X*.01,At.Y*.01,true);};
    FBox2D Bounds(ForceInit);
    for(const auto& L:Plan.Passages){Bounds+=Sheet(L.A);Bounds+=Sheet(L.B);}
    Bounds+=Sheet(Feet);
    const auto Span=Bounds.GetSize();
    const double Zoom=FMath::Min((W-56.)/FMath::Max(1.,Span.X),(H-93.)/FMath::Max(1.,Span.Y));
    const auto Centre=Bounds.GetCenter();
    const auto At=[&](const FVector& V)
    {
        return FPoint(W*.5,(H+43.)*.5)+(Sheet(V)-Centre)*Zoom;
    };
    auto Stroke=[&](FPoint A,FPoint B,FTint Tint,float Width)
    {
        P.Line(float(A.X),float(A.Y),float(B.X),float(B.Y),Tint,Width);
    };
    auto Dot=[&](FPoint A,float R,FTint Tint){P.Disk(float(A.X),float(A.Y),R,Tint,Tint,12);};
    for(const auto& L:Plan.Passages)
    {
        const auto A=At(L.A),B=At(L.B);
        const double Height=(L.A.Z+L.B.Z)*.5;
        const FTint Tint=Mix(Slate,Smoke,FMath::Abs(Feet.Z-Height)>250. ? .26f : .7f);
        Stroke(A,B,Tint,8);
        Dot(A,4,Tint);
        Dot(B,4,Tint);
        if(FMath::Abs(L.B.Z-L.A.Z)>100.)
        {
            const auto Along=(B-A).GetSafeNormal();
            const FPoint Across(-Along.Y*6.,Along.X*6.);
            for(int32 I=1;I<5;++I)
            {
                const auto Step=A+(B-A)*(I*.2);
                Stroke(Step-Across,Step+Across,Smoke,1.4f);
            }
        }
    }
    for(const auto& L:Plan.Route)
    {
        const auto A=At(L.A),B=At(L.B);
        if(Dark)Stroke(A,B,Ink,7.f);
        Stroke(A,B,Gold,4);
        Dot(B,2,Gold);
    }

    const auto Finish=At(DaphneTrail::Point(Goal));
    const float X=float(Finish.X),Y=float(Finish.Y);
    if(Dark&&Ready)
    {
        // Leave the centre open when the player occupies the target.
        P.Arc(X,Y,18,0,360,Ink,5,28);
        P.Arc(X,Y,18,0,360,Up,2.5f,28);
    }
    else
    {
        P.Diamond(X,Y,Ready?21:13,Gold);
        P.Diamond(X,Y,Ready?17:10,Ink);
        if(!Ready)P.Diamond(X,Y,6,Light);
    }

    const auto Here=At(Feet);
    const auto Facing=(At(Feet+FRotator(0.,Yaw,0.).Vector()*100.)-Here).GetSafeNormal();
    const FPoint Side(-Facing.Y,Facing.X);
    for(int32 I=0;I<2;++I)
    {
        const double R=I?10.:14.;
        const auto Tip=Here+Facing*R,Back=Here-Facing*(R*.65);
        P.Tri(Tip,Back+Side*(R*.68),Back-Side*(R*.68),I?Azure:Ink);
    }
    P.Flush();
    return true;
}

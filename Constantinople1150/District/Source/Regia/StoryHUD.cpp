#include "StoryHUD.h"
#include "Folio.h"
#include "IronSpeech.inl"
#include "StoryGuide.h"
#include "ChapterRun.h"
#include "DistrictMode.h"
#include "Passers.h"
#include "YardMenuArt.h"
#include "CollisionQueryParams.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

namespace StoryHUD
{
using namespace RegiaYardUI;

namespace
{
struct FStoryTints
{
    const FTint Ground=PanelTint(0x071418,Ink);
    const FTint Enamel=PanelTint(0x10282b,Slate);
    const FTint Silk=PanelTint(0xc4d7d5,Mist);
    const FTint Thread=PanelTint(0x96d3fd,Azure);
    const FTint Gilt=PanelTint(0xffd267,Honey);
};
}

// A round seal identifies a person. A lozenge identifies a place or object.
// Draw the strokes directly so their shape survives the fallback font.
void Seal(FPaint& P,const FStoryGoal& Goal,float X,float Y,float Size)
{
    const FStoryTints Tints;
    const FTint Accent=Goal.Side?Tints.Thread:Gold;
    const FTint Ground=Tints.Ground,Gilt=Tints.Gilt;
    const FTint Enamel=Folio::On()?(Goal.Side?Pigment(0x134761):
        Goal.Return||Goal.Available?Pigment(0x802418):Folio::Lapis):Tints.Enamel;
    FMark M(P,X,Y,Size);
    if(Folio::Iron())
    {
        // One silhouette and one state mark must still read at minimap scale.
        // Circles belong to people, diamonds to destinations and evidence.
        if(Goal.Person)
        {
            M.Dot(50,50,49,Slate,Ground,24);
            M.Arc(50,50,42,0,360,Accent,4,24);
        }
        else
        {
            P.Diamond(X,Y,.52f*Size,Ground);
            P.Diamond(X,Y,.465f*Size,Accent);
            P.Diamond(X,Y,.405f*Size,Ground);
        }
        if(Goal.Return)
        {
            M.Arc(50,40,11,185,402,Light,7,16);
            M.L(58,47,50,55,Light,7);
            M.L(50,55,50,59,Light,7);
            M.Dot(50,69,4.7f,Light,Light,10);
        }
        else if(Goal.Available)
        {
            M.Q(44,28,56,28,53,57,47,57,Light,Accent);
            M.Dot(50,68,5,Light,Light,10);
        }
        else
        {
            M.Sun(50,50,22,Accent);
            M.Jewel(50,50,5,Light);
        }
        return;
    }
    M.Dot(50,52,60,Ground,Fade(Ground,0),20);
    if(Goal.Person)
    {
        M.Dot(50,50,46,Enamel,Ground,28);
        M.Arc(50,50,43,0,360,Accent,3.7f,28);
        M.Arc(50,50,36,200,340,Fade(Accent,.54f),2,14);
        M.Jewel(50,7,5,Light);
    }
    else
    {
        P.Diamond(X,Y,.49f*Size,Ground);
        P.Diamond(X,Y,.46f*Size,Accent);
        P.Diamond(X,Y,.41f*Size,Ground);
        P.Diamond(X,Y,.35f*Size,Enamel);
    }
    if(Goal.Return)
    {
        M.Arc(50,36,12,188,403,Gilt,8.5f,18);
        M.L(61,42,50,53,Gilt,8);
        M.L(50,51,50,60,Gilt,8);
        M.Jewel(50,70,6,Gilt);
    }
    else if(Goal.Available)
    {
        M.Q(43,26,57,26,53,58,47,58,Light,Gilt);
        M.Jewel(50,70,6.5f,Gilt);
    }
    else
    {
        M.Sun(50,50,24,Accent);
        M.Jewel(50,50,6,Light);
    }
}

namespace
{
struct FTracker final : FPaint,FStoryTints
{
    const FStoryGoal& Goal;
    const bool PT,Chapter;
    const float W,H;
    const FTint Accent;
    float CardBottom=0;

    FTracker(AHUD& Owner,UCanvas& Canvas,const FStoryGoal& Objective,bool Portuguese,bool MarkerOnly,float K):
        FPaint(Owner,Canvas,K,0,0),Goal(Objective),PT(Portuguese),Chapter(MarkerOnly),
        W(Canvas.SizeX/K),H(Canvas.SizeY/K),Accent(Goal.Side?Thread:Gold)
    {
        UseGuideType();
        FineLines=true;
    }

    // Keep complete words and balance the second line in either language.
    // Label also fits unbreakable words using the active typeface.
    struct FLines
    {
        FString First,Second;
        int32 Count()const{return First.IsEmpty()?0:Second.IsEmpty()?1:2;}
    };
    FLines Split(const FString& Text,float Width,float Size)const
    {
        if(Text.IsEmpty()||Measure(Text,Size)<=Width)return {Text,{}};
        const int32 Midpoint=Text.Len()/2;
        for(int32 Gap=0;Gap<=Midpoint;++Gap)
            for(const int32 At:{Midpoint+Gap,Midpoint-Gap})
                if(At>0&&At<Text.Len()-1&&Text[At]==' ')
                    return {Text.Left(At),Text.Mid(At+1)};
        return {Text,{}};
    }

    void Objective()
    {
        // Pair shortcuts with the words that follow them. Prefer a group
        // separator when two lines fit at full size.
        constexpr float X=24,Y=22,Max=384;
        const FLines Action=Split(Goal.Action,Max,22);
        FLines Hint=Split(Goal.Hint,Max,19);
        if(Hint.Count()==2)
        {
            float Best=Max;
            for(int32 I=1;I<Goal.Hint.Len()-1;++I)
            {
                if(Goal.Hint[I]!=TEXT('·'))continue;
                const FString A=Goal.Hint.Left(I).TrimEnd();
                const FString B=Goal.Hint.Mid(I+1).TrimStart();
                const float Longest=FMath::Max(Measure(A,19),Measure(B,19));
                if(Longest<=Best){Best=Longest;Hint={A,B};}
            }
        }
        const TCHAR* Kind=Goal.Side?(PT?TEXT("MISSÃO SECUNDÁRIA"):TEXT("SIDE QUEST")):
            (PT?TEXT("MISSÃO PRINCIPAL"):TEXT("MAIN QUEST"));
        FString State=Kind;
        if(Goal.Return)State+=PT?TEXT("   ·   VOLTAR"):TEXT("   ·   RETURN");
        else if(Goal.Available)State+=PT?TEXT("   ·   NOVA"):TEXT("   ·   NEW");
        float Width=FMath::Max(Measure(State,17),Measure(Goal.Title,30))+46;
        Width=FMath::Max(Width,FMath::Max(Measure(Action.First,22),Measure(Action.Second,22)));
        Width=FMath::Clamp(FMath::Max(Width,FMath::Max(Measure(Hint.First,19),Measure(Hint.Second,19))),229.f,Max);
        const float Body=Y+65,Tail=Body+Action.Count()*26+(Hint.Count()?5.f:0.f);
        CardBottom=Tail+Hint.Count()*22+20;
        IronSpeech::Tracker(*this,X,Y,Width,CardBottom-Y-20);
        Seal(*this,Goal,X+17,Y+28,37);
        Label(State,X+46,Y+10,17,Mist,Width-46);
        Label(Goal.Title,X+46,Y+38,30,Accent,Width-46);
        Label(Action.First,X,Body+13,22,Ivory,Width);
        Label(Action.Second,X,Body+39,22,Ivory,Width);
        Label(Hint.First,X,Tail+11,19,Silk,Width);
        Label(Hint.Second,X,Tail+33,19,Silk,Width);
    }

    void Card()
    {
        if(Folio::Iron()){Objective();return;}
        constexpr float X=26,Y=23,Width=428,Inset=20,TextWidth=Width-2*Inset;
        const auto Action=Split(Goal.Action,TextWidth,22);
        const auto Hint=Split(Goal.Hint,TextWidth,18);
        const float Lead=Action.Count()?8.f:0.f;
        const float Break=Hint.Count()?5.f:0.f;
        const float Tail=Y+74+Lead+25*Action.Count()+Break;
        const float Height=Tail-Y+21*Hint.Count()+11;
        CardBottom=Y+Height;
        if(Folio::On())
        {
            // A hanging ribbon identifies the active task. Keep the background
            // transparent beyond the words so the street remains readable.
            const FTint EdgeTint=Goal.Side?Thread:Folio::Foil;
            Gradient(X,Y,Width,Height,Fade(Folio::Indigo,.96f),Fade(Ink,.89f),true);
            Rect(X,Y,Width,1,EdgeTint);
            Rect(X,Y,3,Height,Goal.Side?Thread:Folio::Wax);
            Gradient(X,Y+Height,Width,1,EdgeTint,Fade(EdgeTint,0),true);
            Folio::Bookmark(*this,X+14,Y-6,43,78,Goal.Side?Folio::Lapis:Folio::Wax);
            Seal(*this,Goal,X+35.5f,Y+29,50);
            const float U=X+73,Room=Width-73-Inset;
            Label(Goal.Side?(PT?TEXT("MISSÃO SECUNDÁRIA"):TEXT("SIDE QUEST")):
                (PT?TEXT("MISSÃO PRINCIPAL"):TEXT("MAIN QUEST")),U,Y+19,17,EdgeTint,Room-104);
            if(Goal.Return||Goal.Available)
                End(Goal.Return?(PT?TEXT("VOLTAR"):TEXT("RETURN")):(PT?TEXT("NOVA"):TEXT("NEW")),
                    X+Width-Inset,Y+19,17,Light,100);
            Label(Goal.Title,U,Y+48,33,Ivory,Room);
            if(Action.Count()||Hint.Count())
                Gradient(X+Inset,Y+74,TextWidth,1,Fade(EdgeTint,.6f),Fade(EdgeTint,0),true);
            Label(Action.First,X+Inset,Y+74+Lead+12,22,Ivory,TextWidth);
            Label(Action.Second,X+Inset,Y+74+Lead+37,22,Ivory,TextWidth);
            Label(Hint.First,X+Inset,Tail+10,18,Silk,TextWidth);
            Label(Hint.Second,X+Inset,Tail+31,18,Silk,TextWidth);
            return;
        }
        Cut(X-1,Y+3,Width+2,Height+2,Fade(Ground,.23f),Fade(Ground,.48f),9);
        Cut(X,Y,Width,Height,Fade(Enamel,.95f),Fade(Ground,.91f),8);
        Line(X,Y+8,X,Y+Height-8,Accent,2.6f);
        Seal(*this,Goal,X+37,Y+37,51);
        const float U=X+74,Span=Width-74-Inset;
        const TCHAR* Kind=Goal.Side?(PT?TEXT("MISSÃO SECUNDÁRIA"):TEXT("SIDE QUEST")):
                                    (PT?TEXT("MISSÃO PRINCIPAL"):TEXT("MAIN QUEST"));
        Label(Kind,U,Y+20,16,Accent,Span-104);
        if(Goal.Return||Goal.Available)
            End(Goal.Return?(PT?TEXT("VOLTAR"):TEXT("RETURN")):(PT?TEXT("NOVA"):TEXT("NEW")),
                X+Width-Inset,Y+20,16,Gilt,100);
        Label(Goal.Title,U,Y+49,30,Ivory,Span);
        if(Action.Count()||Hint.Count())
        {
            Gradient(X+Inset,Y+74,TextWidth,1,Fade(Accent,.54f),Fade(Accent,.08f),true);
            Label(Action.First,X+Inset,Y+74+Lead+12,22,Ivory,TextWidth);
            Label(Action.Second,X+Inset,Y+74+Lead+37,22,Ivory,TextWidth);
            Label(Hint.First,X+Inset,Tail+10,18,Silk,TextWidth);
            Label(Hint.Second,X+Inset,Tail+31,18,Silk,TextWidth);
        }
    }

    FString Metres(double Cm)const
    {
        FString Range=Cm<995.?FString::Printf(TEXT("%.1f m"),Cm*.01):
                              FString::Printf(TEXT("%d m"),FMath::RoundToInt32(Cm*.01));
        if(PT)Range.ReplaceInline(TEXT("."),TEXT(","));
        return Range;
    }

    // A bearing remains useful when the destination is behind masonry or
    // outside the lens. Keep it in the clear strip between tracker and map.
    void Bearing(FPoint Direction,bool Behind,const FString& Range)
    {
        if(Direction.IsNearlyZero())Direction=FPoint(0,Behind?1:-1);
        Direction.Normalize();
        const FPoint Across(-Direction.Y,Direction.X);
        FString Caption=Range;
        if(Behind)Caption=FString(PT?TEXT("Atrás   ·   "):TEXT("Behind   ·   "))+Range;
        const bool Area=!Goal.Person&&(Goal.Available||Goal.Return);
        const float Tab=Area?36.f:0.f;
        const float Width=FMath::Min(153.f,Measure(Caption,19))+55+Tab;
        const float Desired=.5f*W+float(Direction.X)*145.f-.5f*Width;
        const float X=FMath::Clamp(Desired,Chapter?566.f:468.f,W-390.f-Width);
        constexpr float Y=42;
        if(Folio::Iron())
        {
            const auto Field=Fade(Ground,.88f),Clear=Fade(Ground,0);
            Gradient(X-8,Y-18,12,36,Clear,Field,true);
            Rect(X+4,Y-18,Width-8,36,Field);
            Gradient(X+Width-4,Y-18,12,36,Field,Clear,true);
        }
        else if(Folio::On())
        {
            Rect(X,Y-19,Width,38,Fade(Folio::Indigo,.93f));
            Rect(X,Y+18,Width,1,Accent);
            Diamond(X,Y,5,Accent);
        }
        else Cut(X,Y-19,Width,38,Fade(Enamel,.96f),Fade(Ground,.93f),6);
        const FPoint Centre(X+21,Y);
        const auto Tip=Centre+Direction*12,Notch=Centre-Direction*2;
        Tri(Tip,Centre-Direction*9-Across*9,Notch,Light);
        Tri(Tip,Notch,Centre-Direction*9+Across*9,Accent);
        if(Area)Seal(*this,Goal,X+54,Y,34);
        Label(Caption,X+43+Tab,Y,19,Ivory,Width-54-Tab);
    }

    bool ClearSpace(const ADistrictMode* Mode,float X,float Y,bool Small=false)const
    {
        // Y is the tip. The distance label occupies the top of the pin.
        const float Above=Small?48.f:90.f;
        if(X<58||X>W-58||Y<Above||Y>H-(Chapter?227.f:197.f))return false;
        if(Chapter)
        {
            if(X<610&&Y<253)return false; // CryptHUD heading
            if(Mode&&Mode->Chapter&&Mode->Chapter->NoticeTime>0&&FMath::Abs(Y-40-H*.2f)<81)return false;
        }
        else
        {
            if((X<510&&Y<CardBottom+Above)||(X>W-385&&Y<293+Above))return false;
            if(Mode&&Mode->Area>=0&&Mode->Nearby<0&&FMath::Abs(X-.5f*W)<515)
            {
                if(Mode->Titles.LandmarkAge<FVisitorTitles::End&&Y>H*.30f&&Y<H*.43f+83)return false;
                if(Mode->Titles.DistrictAge<FVisitorTitles::End&&Y>H*.13f&&Y<H*.25f+83)return false;
            }
            if(Mode&&(Mode->GlassNotice>0||Mode->HourNotice>0)&&Y<H*.094f+142)return false;
        }
        return true;
    }

    void Marker()
    {
        UWorld* World=Hud.GetWorld();
        auto* PC=Hud.GetOwningPlayerController();
        if(!World||!PC||Goal.Target.ContainsNaN())return;
        const auto* Mode=World->GetAuthGameMode<ADistrictMode>();
        const APawn* Pawn=PC->GetPawn();
        FVector Eye;
        FRotator Facing;
        PC->GetPlayerViewPoint(Eye,Facing);
        // ChapterRun parks the street pawn while the fighter explores.
        // Match the horizontal distances used by the actual interaction tests.
        const FVector From=Chapter&&Mode&&Mode->Yard?Mode->Yard->Fighters[0].Feet:
                           Pawn?Pawn->GetActorLocation():Eye;
        const FString Range=Metres(FVector::Dist2D(From,Goal.Target));
        const auto Local=Facing.UnrotateVector(Goal.Target-Eye);
        const auto Flat=FRotator(0,Facing.Yaw,0).UnrotateVector(Goal.Target-Eye);
        FPoint Direction(Flat.Y,-Flat.X);
        if(Local.X>1.)
        {
            const auto At=Hud.Project(Goal.Target);
            const float X=float(At.X)/Scale,Y=float(At.Y)/Scale;
            const bool Small=Goal.Person&&!Chapter&&!ClearSpace(Mode,X,Y);
            if(At.Z>0.&&ClearSpace(Mode,X,Y,Small))
            {
                // An elevated symbol can clear the top of a wall even while the
                // resident's face is hidden. Check both rays from the real lens.
                FCollisionQueryParams Query(SCENE_QUERY_STAT(StorySight),false,Pawn);
                if(Goal.Person&&Mode&&Mode->Pedestrians.IsValid())Query.AddIgnoredActor(Mode->Pedestrians.Get());
                if(!World->LineTraceTestByChannel(Eye,Goal.Target,ECC_Visibility,Query)&&
                   (!Goal.Person||!World->LineTraceTestByChannel(Eye,Goal.Target-FVector(0,0,33.),ECC_Visibility,Query)))
                {
                    if(Small)
                    {
                        Seal(*this,Goal,X,Y-23,41);
                        Diamond(X,Y-3,3.f,Accent,1.3f);
                        return;
                    }
                    const float Width=FMath::Clamp(Measure(Range,18)+20,54.f,103.f);
                    const float Size=Goal.Available||Goal.Return?49.f:39.f;
                    const float LabelY=Y-Size-16;
                    if(Folio::Iron())
                        Rect(X-.5f*Width,LabelY-13,Width,26,Fade(Ground,.9f));
                    else if(Folio::On())
                    {
                        Rect(X-.5f*Width,LabelY-13,Width,26,Folio::Indigo);
                        Folio::Border(*this,X-.5f*Width,LabelY-13,Width,26,Fade(Accent,.82f));
                    }
                    else Cut(X-.5f*Width,LabelY-13,Width,26,Fade(Enamel,.95f),Fade(Ground,.93f),5);
                    Mid(Range,X,LabelY,18,Ivory,Width-12);
                    Seal(*this,Goal,X,Y-.5f*Size-2,Size);
                    Diamond(X,Y-4,3.4f,Accent,1.3f);
                    return;
                }
            }
            else if(At.Z>0.&&(X<0||X>W||Y<0||Y>H))
                Direction=FPoint(X-.5f*W,Y-.5f*H);
        }
        Bearing(Direction,Flat.X<0.,Range);
    }
};
}

void Draw(AHUD& H,UCanvas& C,const FStoryGoal& Goal,bool PT,bool MarkerOnly)
{
    if(Goal.Title.IsEmpty()||(MarkerOnly&&!Goal.Spatial)||!GEngine||!GEngine->GetMediumFont()||
       !GWhiteTexture||C.SizeX<2||C.SizeY<2)return;
    const float K=Folio::Iron()?FMath::Min(C.SizeX/1270.f,C.SizeY/906.f):
        FMath::Min(C.SizeX/1380.f,C.SizeY/960.f);
    FTracker Tracker(H,C,Goal,PT,MarkerOnly,K);
    if(!MarkerOnly)Tracker.Card();
    if(Goal.Spatial)Tracker.Marker();
    Tracker.Flush();
}
}

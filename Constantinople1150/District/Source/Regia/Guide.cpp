#include "DistrictMode.h"
#include "HillBoundary.h"
#include "Riding.h"
#include "VisitorDistricts.h"
#include "VisitorPlaces.h"
#include "HillInterior.h"
#include "StoryGuide.h"
#include "StoryHUD.h"
#include "YardMenuPaint.h"
#include "Folio.h"
#include "CityPrompt.h"
#include "GalataPanel.h"
#include "CryptResident.h"
#include "DaphneVisit.h"
#include "HillHelp.h"
#include "RegiaProps.h"
#include "Acoustics.h"
#include "Passers.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "Engine/Texture2D.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "InputCoreTypes.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"
#include "InterfaceWalk.h"
#include "CityOptions.inl"

namespace RegiaGuide
{
    #include "MapProjection.inl"
    #include "HillMap.inl"
    namespace Resident
    {
        #include "ManganaSite.inl"
    }
    static FVector2D AbbeySheet(double X,double Y)
    {
        return FVector2D(AbbeySheetX+AbbeySheetScale*(HillCos*X-HillSin*Y),
                         AbbeySheetY+AbbeySheetScale*(HillSin*X+HillCos*Y));
    }
    static FVector2D ProjectHill(double X,double Y,bool Local)
    {
        const double K=Local?HillLocalScale:HillMapScale;
        return FVector2D((Local?HillLocalX:HillMapX)+(HillCos*X-HillSin*Y)*K,
                         (Local?HillLocalY:HillMapY)+(HillSin*X+HillCos*Y)*K);
    }
    // A quiet trail from the quay to the bakery. Sample by travelled
    // distance so a bend uses the same spacing as a straight street.
    static void WayHome(ADistrictHUD& Hud,const FRide& Ride,const FVector& Feet,
        float X,float Y,float Scale,float Unit,bool Local=false,float Left=0.f,float Top=0.f,float Span=0.f)
    {
        const auto* Road=Ride.WayHome();
        if(!Road)return;
        const double At=Road->Nearest(Feet);
        // Keep the whole route on M when exploring off the road. Near it,
        // clear the travelled portion so the small chart shows which way to go.
        const double Begin=FVector::DistSquared(Feet,Road->At(At))<900.*900.?At:0.;
        const double Step=Local?283.:695.;
        const FLinearColor Ink(.012f,.024f,.026f,.93f),Gold(1.f,.62f,.156f);
        for(double S=Road->Length();S>=Begin;S-=Step)
        {
            const FVector P=Road->At(S)*.01;
            const FVector2D Pin=ProjectHill(P.X,P.Y,Local)-FVector2D(Left,Top);
            const bool Home=S==Road->Length();
            const float Margin=(Home?10.f:4.f)*Unit;
            const float U=float(Pin.X)*Scale,V=float(Pin.Y)*Scale;
            if(Local&&(U<Margin||V<Margin||U>Span*Scale-Margin||V>Span*Scale-Margin))continue;
            const float D=(Home?8.f:2.33f)*Unit,T=D+1.56f*Unit;
            Hud.DrawRect(Ink,X+U-T,Y+V-T,T*2,T*2);
            Hud.DrawRect(Gold,X+U-D,Y+V-D,D*2,D*2);
            if(Home)Hud.DrawRect(Ink,X+U-D*.5f,Y+V-D*.5f,D,D);
        }
    }
    static bool HitVisit(int32 Index,float X,float Y,bool Home=false)
    {
        const auto& B=HillButtons[Index];
        const auto& P=HillVisits[Home&&Index==0?3:Index];
        return (X>=B[0]&&X<B[0]+B[2]&&Y>=B[1]&&Y<B[1]+B[3])||
               FMath::Square(X-P[0])+FMath::Square(Y-P[1])<27.f*27.f;
    }
    struct FDestination
    {
        double X,Y,Floor,Pitch,Yaw,PinX,PinY;
    };
    static constexpr FDestination Places[]={
        #include "Destinations.inl"
    };
    constexpr int32 PlaceCount=UE_ARRAY_COUNT(Places);
    static_assert(PlaceCount==11&&PlaceCount==UE_ARRAY_COUNT(HillPins));
    enum EPage : uint8 { Map,MapPT,Help,HelpPT,Start,StartPT,Here,Options,OptionsPT,Values,Captions,Actions,Overview,PlaceEN,PlacePT,ReadEN,ReadPT,AreaShade,SourcesEN,SourcesPT,GalataEN,GalataPT,CryptPlan,PageCount };
    // The first eight bilingual notices share the printed message atlas.
    static_assert(SettingCount==7&&int32(ENotice::GearTemporary)==8&&int32(ENotice::Count)==9);
}

namespace RegiaGuide::Districts
{
    using namespace RegiaYardUI;
    using RegiaAtlas::FRegion;

    static const FRegion* Current(const FVector& Metres,bool Hill)
    {
        // The printed atlas is north up. The district model uses church axes.
        return RegiaAtlas::Locate({HillCos*Metres.X-HillSin*Metres.Y,
                                   HillSin*Metres.X+HillCos*Metres.Y},Hill);
    }

    static void DrawPlan(AHUD& Hud,UCanvas& Canvas,const FVector& Metres,bool Hill,bool PT,
                         float K,float X,float Y)
    {
        if(K<=0)return;
        const FRegion* Region=Current(Metres,Hill);
        const FTint Colour=Region?Pigment(Region->Colour):Gold;
        FPaint P(Hud,Canvas,K,X,Y);
        P.UseGuideType();
        P.FineLines=true;
        // The wider city study uses an unrotated street detail for travel.
        // Only the First Hill plate fits the atlas contours in their entirety.
        if(Hill&&Region)
        {
            auto At=[](int32 I)
            {
                const auto& V=RegiaAtlas::Vertices[I];
                return FPoint(HillMapX+V.East*HillMapScale,HillMapY+V.South*HillMapScale);
            };
            for(const auto& Ring:RegiaAtlas::Outlines)
            {
                if(!Ring.Hill||&RegiaAtlas::Labels[Ring.Region]!=Region)continue;
                for(int32 I=Ring.FirstIndex;I<Ring.FirstIndex+Ring.IndexCount;I+=3)
                {
                    const auto* Indices=RegiaAtlas::Faces+I;
                    P.Tri(At(Indices[0]),At(Indices[1]),At(Indices[2]),Fade(Colour,.115f));
                }
                FPoint A=At(Ring.Start+Ring.Count-1);
                for(int32 I=0;I<Ring.Count;++I)
                {
                    const FPoint B=At(Ring.Start+I);
                    P.Line(A.X,A.Y,B.X,B.Y,Fade(Colour,.91f),2.4f);
                    A=B;
                }
            }
        }
        // Keep the printed title for standalone plates. The game uses the
        // space between the date and the rule for the live district name.
        P.Rect(47,111,558,Hill?89:102,Pigment(0x122224));
        P.Diamond(77,157,10,Colour,1.48f);
        P.Diamond(77,157,4,Ink,1.48f);
        P.Label(Region?Region->Name(PT):(PT?TEXT("Constantinopla"):TEXT("Constantinople")),
                102,155,57,Ivory,472);
        P.Flush();
    }

    // Use the same local faces as the plan. Keep a narrow, coloured rule
    // for district entries and the existing gold diamond for landmarks.
    static void Caption(AHUD& Hud,UCanvas& Canvas,const TCHAR* Text,float Mid,float Y,
                        float K,float Size,float Max,float Alpha)
    {
        if(K<=0)return;
        FPaint P(Hud,Canvas,K,Mid,Y);
        P.UseGuideType();
        P.Mid(Text,1,3,Size,Fade(Ink,.94f*Alpha),Max);
        P.Mid(Text,0,1,Size,Fade(Ink,.86f*Alpha),Max);
        P.Mid(Text,0,0,Size,Fade(Ivory,Alpha),Max);
        P.Flush();
    }
    static void Banner(AHUD& Hud,UCanvas& Canvas,const TCHAR* Text,uint32 Tint,
                       float Mid,float Y,float K,float Alpha)
    {
        if(K<=0)return;
        Caption(Hud,Canvas,Text,Mid,Y,K,56,790,Alpha);
        FPaint P(Hud,Canvas,K,Mid,Y);
        P.FineLines=true;
        const auto Colour=Pigment(Tint,Alpha);
        P.Rule(-175,42,350,Colour);
        P.Diamond(0,42,6,Colour,1.65f);
        P.Flush();
    }

    // Keep the neighbourhood chart at its original size and position.
    // A named landmark can appear independently below the chart.
    static void DrawName(AHUD& Hud,UCanvas& Canvas,const FRegion& Region,bool PT,float Mid,float A)
    {
        const FString Text=Region.Name(PT);
        const float MaxWidth=284*A,Middle=49*A;
        const auto Colour=Pigment(Region.Colour);
        Hud.DrawRect(Colour,Mid-105*A,74*A,210*A,2*A);
#if REGIA_YARD_FONTS
        if(const auto* Type=FGuideType::Get())
        {
            const float Size=Type->Points(29*A,false);
            const auto Dim=Type->Extent(Text,Size,false);
            const float Fit=FMath::Min(1.f,MaxWidth/FMath::Max(1.f,float(Dim.X)));
            Type->Draw(Canvas,Text,Ivory,FMath::RoundToFloat(Mid-.5f*float(Dim.X)*Fit),
                       FMath::RoundToFloat(Middle-.5f*float(Dim.Y)*Fit),Size,false,Fit);
            return;
        }
#endif
        if(auto* Font=GEngine->GetMediumFont())
        {
            float TW=0,TH=0;
            Hud.GetTextSize(Text,TW,TH,Font,1.f);
            const float Scale=FMath::Min(MaxWidth/FMath::Max(1.f,TW),30*A/FMath::Max(1.f,TH));
            Hud.DrawText(Text,Ivory,Mid-.5f*TW*Scale,Middle-.5f*TH*Scale,Font,Scale);
        }
    }
}

namespace RegiaGuide::QuestMap
{
    using namespace RegiaYardUI;

    static bool HasStop(const FStoryGoal& Goal)
    {
        return !Goal.Title.IsEmpty()&&Goal.Stop>=0&&Goal.Stop<PlaceCount;
    }

    static FPoint Project(const FVector& Cm,bool Hill)
    {
        if(Hill)return ProjectHill(Cm.X*.01,Cm.Y*.01,false);
        return {MapX+Cm.X*PixelsPerMetre*.01,MapY+Cm.Y*PixelsPerMetre*.01};
    }

    // The printed digits have leader lines on First Hill. Their centres
    // are authored independently of the walkable landing coordinates.
    static FPoint PinAt(int32 Stop,bool Hill)
    {
        if(Hill)return FPoint(HillPins[Stop][0],HillPins[Stop][1]);
        return FPoint(Places[Stop].PinX,Places[Stop].PinY);
    }

    // Two offsets per printed pin, keyed like Destinations.inl. Both clear
    // the other digits, place labels and scale in PlanEN and PlanPT. The
    // two options are at least 128 units apart so one clears the visitor.
    static FPoint Anchor(const FPoint& Player,int32 Stop,bool Hill)
    {
        static constexpr int8 Offsets[][4]={
            {38,57,-52,-47},{0,68,0,-68},{56,42,-6,-74},{68,0,-90,44},
            {0,68,-36,-60},{56,42,-52,-47},{38,57,-90,44},{38,57,-52,-47},
            {38,57,-52,-47},{38,57,-90,44},{56,42,-68,0}};
        static constexpr int8 HillOffsets[][4]={
            {42,58,-15,-70},{-42,58,48,-54},{-72,0,72,-8},{-72,0,58,-42},
            {-68,-22,38,62},{0,72,15,-70},{72,0,-58,-42},{72,0,-68,22},
            {0,72,0,-72},{-54,48,-8,-72},{72,0,-72,0}};
        static_assert(UE_ARRAY_COUNT(Offsets)==PlaceCount&&UE_ARRAY_COUNT(HillOffsets)==PlaceCount);
        const auto& A=Hill?HillOffsets[Stop]:Offsets[Stop];
        const FPoint Pin=PinAt(Stop,Hill);
        const FPoint First=Pin+FPoint(A[0],A[1]);
        if((Player-First).SizeSquared()>=64.*64.)return First;
        return Pin+FPoint(A[2],A[3]);
    }

    static FTint Accent(const FStoryGoal& Goal)
    {
        return Goal.Side?PanelTint(0x96d3fd,Azure):Gold;
    }

    static void Draw(AHUD& Hud,UCanvas& Canvas,const ADistrictMode& Mode,const FStoryGoal& Goal,
                     const FPoint& Player,float K,float X,float Y)
    {
        if(Goal.Title.IsEmpty()||K<=0)return;
        FPaint P(Hud,Canvas,K,X,Y);
        P.UseGuideType();
        P.FineLines=true;
        const bool PT=Mode.bPortuguese,Travel=HasStop(Goal),Hill=Mode.IsFirstHill();
        const FTint Rim=Accent(Goal);
        FString Prompt=PT?TEXT("M / View    Fechar mapa"):TEXT("M / View    Close map");
        if(Travel)
        {
            const float Row=329.f+49.f*Goal.Stop;
            if(!Folio::On())
            {
                P.Line(556,Row-14,556,Row+14,Brass,1.4f);
                StoryHUD::Seal(P,Goal,578,Row,34);
            }
            const FPoint Pin=PinAt(Goal.Stop,Hill),Mark=Anchor(Player,Goal.Stop,Hill);
            const FPoint Unit=(Mark-Pin).GetSafeNormal();
            const FPoint Start=Pin+Unit*(Hill?24.:21.),End=Mark-Unit*17.;
            P.Line(float(Start.X),float(Start.Y),float(End.X),float(End.Y),Ink,5);
            P.Line(float(Start.X),float(Start.Y),float(End.X),float(End.Y),Rim,2.2f);
            StoryHUD::Seal(P,Goal,float(Mark.X),float(Mark.Y),42);
            const FString Key=Goal.Stop==10?FString(TEXT("B")):FString::FromInt((Goal.Stop+1)%10);
            Prompt=FString(PT?TEXT("Ir   "):TEXT("Visit   "))+Key;
            if(Mode.bMapPad&&Mode.MapIndex==Goal.Stop)Prompt+=TEXT("  /  Enter  /  A");
        }
        else if(Goal.Spatial)
        {
            const FPoint Pin=Project(Goal.Target,Hill);
            if(Pin.X>680&&Pin.X<1460&&Pin.Y>(Hill?260.:64.)&&Pin.Y<1085&&(Pin-Player).SizeSquared()>64.*64.)
                StoryHUD::Seal(P,Goal,float(Pin.X),float(Pin.Y),38);
        }

        // Keep every shortcut visible. The old plan has water below the
        // Galata panel. First Hill has room beside the compass, above the
        // upper market label and west of the northern edge of the route.
        const float L=Hill?834.f:1518.f,Top=Hill?37.f:880.f;
        const float W=Hill?432.f:458.f,Height=Hill?188.f:232.f;
        P.Cut(L-3,Top-2,W+6,Height+7,Fade(Ink,.42f),Fade(Ink,.83f),14);
        if(Folio::Iron())
        {
            Folio::Stone(P,L,Top,W,Height,.98f);
            P.Rect(L+1,Top+10,2,Height-20,Goal.Side?Azure:Folio::Wax);
            const auto State=Goal.Available?(PT?TEXT("NOVA MISSÃO"):TEXT("NEW QUEST")):
                Goal.Return?(PT?TEXT("RETORNO"):TEXT("RETURN")):
                Goal.Side?(PT?TEXT("SECUNDÁRIA"):TEXT("SIDE QUEST")):(PT?TEXT("EM FOCO"):TEXT("TRACKED"));
            const float Body=Hill?84.f:100.f;
            P.Label(State,L+21,Top+(Hill?22.f:27.f),19,Rim,W*.44f);
            P.End(Prompt,L+W-20,Top+(Hill?22.f:27.f),20,Mist,W*.48f);
            P.Label(Goal.Title,L+20,Top+(Hill?52.f:61.f),Hill?30.f:34.f,Ivory,W-39);
            P.Rect(L+20,Top+Body-10,W-40,1,Edge);
            Folio::TextBlock(P,Goal.Action,L+20,Top+Body,W-40,Hill?48.f:58.f,Hill?22.f:25.f,Ivory,0,false);
            Folio::TextBlock(P,Goal.Hint,L+20,Top+Body+(Hill?49.f:60.f),W-40,Hill?44.f:57.f,Hill?20.f:22.f,Mist,0,false);
            P.Flush();
            return;
        }
        if(Folio::On())
        {
            P.Gradient(L,Top,W,Height,Folio::Indigo,Pigment(0x0a1123));
            Folio::Border(P,L,Top,W,Height,Folio::Foil,1.8f);
            P.Rect(L,Top,5,Height,Goal.Side?Azure:Folio::Wax);
        }
        else P.Plate(L,Top,W,Height,Brass,PanelTint(0x102326,Slate),12,1.6f);
        P.Gradient(L+12,Top+2,W-24,40,Fade(Rim,.09f),Fade(Rim,0));
        const float Heading=Top+(Hill?22.f:27.f);
        StoryHUD::Seal(P,Goal,L+29,Heading,34);
        const TCHAR* Label=Goal.Available?(PT?TEXT("NOVA MISSÃO"):TEXT("NEW QUEST")):
            Goal.Return?(PT?TEXT("RETORNO"):TEXT("RETURN")):
            Goal.Side?(PT?TEXT("MISSÃO SECUNDÁRIA"):TEXT("SIDE QUEST")):
            (PT?TEXT("MISSÃO ATUAL"):TEXT("CURRENT QUEST"));
        P.Label(Label,L+56,Heading,19,Rim,Hill?155.f:171.f);
        P.End(Prompt,L+W-20,Heading,20,Mist,Hill?189.f:205.f);
        P.Label(Goal.Title,L+20,Top+(Hill?52.f:65.f),Hill?31.f:33.f,Ivory,W-40);
        P.FlowerRule(L+16,Top+(Hill?75.f:92.f),W-32);
        P.Paragraph(Goal.Action,L+21,Top+(Hill?95.f:116.f),W-42,Hill?23.f:26.f,Ivory,2);
        P.Paragraph(Goal.Hint,L+21,Top+(Hill?146.f:177.f),W-42,Hill?20.f:22.f,Mist,2);
        P.Flush();
    }

    static void Bearing(AHUD& Hud,UCanvas& Canvas,const FStoryGoal& Goal,const FPoint& Player,
                        const FPoint& Delta,float X,float Y,float Scale)
    {
        if(Scale<=0||Delta.IsNearlyZero())return;
        const FPoint D=Delta.GetSafeNormal();
        // Clip one ray, rather than each coordinate independently. The
        // direction stays true when the objective lies outside the crop.
        auto Bound=[](double Start,double Direction)
        {
            if(FMath::Abs(Direction)<.00001)return 1.e8;
            return ((Direction<0?20.:182.)-Start)/Direction;
        };
        double Limit=FMath::Min(Bound(Player.X,D.X),Bound(Player.Y,D.Y));
        // The opaque north plaque occupies the first 43 x 53 units.
        if(D.X<0&&D.Y<0)
            Limit=FMath::Min(Limit,FMath::Max((63.-Player.X)/D.X,(73.-Player.Y)/D.Y));
        if(Limit<40.)return;
        const double Distance=Delta.Size();
        const FPoint Mark=Player+D*FMath::Clamp(Distance,40.,Limit);
        FPaint P(Hud,Canvas,Scale,X,Y);
        if(Distance>Limit)
        {
            const FPoint N(-D.Y,D.X);
            P.Tri(Mark+D*20.,Mark+D*9.+N*9.,Mark+D*9.-N*9.,Ink);
            P.Tri(Mark+D*18.,Mark+D*10.+N*6.,Mark+D*10.-N*6.,Accent(Goal));
        }
        StoryHUD::Seal(P,Goal,float(Mark.X),float(Mark.Y),26);
        P.Flush();
    }
}

#include "FolioMap.inl"
#include "IronGuide.inl"

// TestInterface calls this once. Exercise the real layout functions and
// affine inverses after each resize without visiting a stop or writing a save.
bool InterfaceWalk::VerifyFieldControls(FString& Notes)
{
    namespace Sheet=RegiaGuide::FieldMap;
    namespace Panel=RegiaGuide::CityOptions;
    if(!RegiaYardUI::Folio::On())return true;
    const FIntPoint Sizes[]={{640,360},{800,600},{960,1080},{1024,768},{1152,900},{1170,900},
        {1280,720},{1366,768},{1440,900},{1680,1050},{1920,1080},{2560,1080},{3840,2160}};
    int32 Checks=0,Misses=0;
    for(const auto Size:Sizes)
    {
        const float W=Size.X,H=Size.Y;
        auto Expect=[&](bool OK)
        {
            ++Checks;
            if(!OK&&++Misses<5)Notes+=FString::Printf(TEXT("field control %d missed at %dx%d\n"),Checks,Size.X,Size.Y);
        };
        for(int32 Kind=0;Kind<3;++Kind)
        {
            const Sheet::FPlan Plan(W,H,Kind>0,Kind>1);
            auto Match=[&](float X,float Y,int32 Id)
            {
                const float PX=Plan.X+Plan.K*X,PY=Plan.Y+Plan.K*Y;
                Expect(PX>=0&&PX<W&&PY>=0&&PY<H&&Plan.Pick(PX,PY)==Id);
            };
            auto Box=[&](Sheet::FBox B,int32 Id)
            {
                Match(B.X+B.W*.5f,B.MidY(),Id);
                Match(B.X+1,B.Y+1,Id);
                Match(B.X+B.W-1,B.Y+B.H-1,Id);
            };
            for(int32 I=0;I<RegiaGuide::PlaceCount;++I)
            {
                Box(Plan.Row(I),I);
                const auto Spot=RegiaGuide::QuestMap::PinAt(I,Plan.Hill);
                Match(Spot.X,Spot.Y,I);
            }
            Box(Plan.Footer(true),Sheet::Language);
            Box(Plan.Footer(false),Sheet::Close);
            for(int32 I=0;I<(Plan.Hill?3:2);++I)
            {
                Box(Plan.Visit(I),Sheet::Grove+I);
                const auto Spot=Plan.Special(I);
                if(Plan.Hill||!I)Match(Spot.X,Spot.Y,Sheet::Grove+I);
            }
            Expect(Plan.Pick(-1,-1)==INDEX_NONE&&Plan.Pick(W+1,H+1)==INDEX_NONE);
        }
        if(RegiaYardUI::Folio::Iron())
        {
            const RegiaGuide::Street::FHelp Help(W,H);
            for(int32 I=0;I<RegiaGuide::Street::FHelp::Count;++I)
            {
                const auto B=Help.Footer(I);
                for(float D:{.01f,.5f,.99f})
                {
                    const float X=Help.X+(B.X+D*B.W)*Help.K,Y=Help.Y+(B.Y+D*B.H)*Help.K;
                    Expect(X>=0&&X<W&&Y>=0&&Y<H&&Help.Pick(X,Y)==I);
                }
                Expect(Help.Pick(Help.X+(B.X+B.W+1)*Help.K,Help.Y+(B.Y+B.H*.5f)*Help.K)==INDEX_NONE);
            }
            const auto Figures=Help.Figures();
            for(float D:{.01f,.5f,.99f})
            {
                const float X=Help.X+(Figures.X+D*Figures.W)*Help.K,Y=Help.Y+(Figures.Y+D*Figures.H)*Help.K;
                Expect(Help.Pick(X,Y,true)==RegiaGuide::Street::FHelp::Glass&&Help.Pick(X,Y,false)==INDEX_NONE);
            }
            namespace Strip=RegiaGuide::Skyline;
            const Strip::FLayout Band(W,H);
            for(int32 I=0;I<Strip::Count;++I)
            {
                const auto B=Band.Box(I);
                for(float D:{.01f,.5f,.99f})
                {
                    const float X=(B.X+D*B.W)*Band.K,Y=(B.Y+D*B.H)*Band.K;
                    Expect(X>=0&&X<W&&Y>=0&&Y<H&&Band.Pick(X,Y,true)==I);
                    Expect(Band.Pick(X,Y,false)==(I==Strip::Lever?INDEX_NONE:I));
                }
                Expect(Band.Pick((B.X+B.W+1)*Band.K,(B.Y+B.H*.5f)*Band.K,true)==INDEX_NONE);
            }
        }
        const Panel::FLayout Layout(W,H);
        auto Check=[&](Panel::FBox B,int32 Id,int32 Step=0)
        {
            for(float D:{.04f,.5f,.96f})
            {
                const float X=Layout.L+Layout.K*(B.X+D*B.W);
                const float Y=Layout.T+Layout.K*(B.Y+D*B.H);
                const Panel::FControl Hit=Layout.Pick(X,Y);
                Expect(X>=0&&Y>=0&&X<W&&Y<H&&Hit.Id==Id&&Hit.Step==Step);
            }
        };
        for(int32 I=0;I<Panel::Rows;++I)
        {
            const auto B=Layout.Row(I);
            Check({B.X,B.Y,406,B.H},I);
            for(int32 D:{-1,1})Check(Layout.Arrow(I,D),I,D);
        }
        for(int32 I=0;I<3;++I)Check(Layout.Title(I),Panel::Camera+I);
        for(int32 N:{int32(Panel::Reset),int32(Panel::Close),int32(Panel::Language)})Check(Layout.Footer(N),N);
        Check(Layout.Track(),Panel::Gauge);
        for(int32 I=0;I<=55;++I)
            Expect(FMath::RoundToInt(Layout.Fraction(Layout.L+Layout.K*(64.f+651.f*I/55))*55)==I);
    }
    Notes+=FString::Printf(TEXT("Folio map and settings regions %d checks, %d missed\n"),Checks,Misses);
    return Misses==0;
}


bool ADistrictMode::FindLanding(AVisitor* V,const FVector& Base,bool Evening,FVector& Foot,double MaxRadius) const
{
    FCollisionQueryParams Params(SCENE_QUERY_STAT(WalkDestination),false,V);
    const auto* Shape=V->GetCapsuleComponent();
    const float Half=Shape->GetScaledCapsuleHalfHeight();
    const float Radius=Shape->GetScaledCapsuleRadius();
    // The residents keep walking while the guide is open. Reserve a little
    // space at the landing, including for people who are currently culled.
    for(int32 I=0;I<37;I++)
    {
        const double Angle=UE_DOUBLE_PI*(I-1)*.166666666666667;
        const double R=I==0?0.:MaxRadius*(1+(I-1)/12)/3.;
        if(I>0&&MaxRadius<=0.)break;
        FVector P=Base+FVector(R*FMath::Cos(Angle),R*FMath::Sin(Angle),0.);
        FHitResult Ground;
        if(!GetWorld()->LineTraceSingleByChannel(Ground,P+FVector(0,0,37),P-FVector(0,0,33),ECC_Visibility,Params))continue;
        if(FMath::Abs(Ground.ImpactPoint.Z-Base.Z)>14.||Ground.ImpactNormal.Z<.74)continue;
        P.Z=Ground.ImpactPoint.Z;
        if(bFirstHill&&!RegiaHill::WalkableExtent(P))continue;
        if(Pedestrians.IsValid()&&!Pedestrians->LandingClear(P,Evening))continue;
        if(GetWorld()->OverlapBlockingTestByChannel(P+FVector(0,0,Half+3.),FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeCapsule(Radius+.5f,Half),Params))continue;
        // An occupied doorway must not push a returning visitor through
        // the back wall of a building. Check the segment at chest height.
        const FVector Above(0,0,Half+14.f);
        if(I>0&&GetWorld()->LineTraceTestByChannel(Base+Above,P+Above,ECC_Visibility,Params))continue;
        Foot=P;
        return true;
    }
    return false;
}
bool ADistrictMode::Visit(AVisitor* V,APlayerController* PC,int32 Index)
{
    if(Index<0||Index>=RegiaGuide::PlaceCount)return false;
    const auto& D=RegiaGuide::Places[Index];
    const FVector Base=FVector(D.X,D.Y,D.Floor)*100.;
    if(bFlying)
    {
        FlyEye=Base+FVector(0.,0.,172.);
        FlyFacing=FRotator(D.Pitch,D.Yaw,0.);
        MapIndex=Index;
        Area=PendingArea=Nearby=INDEX_NONE;
        AreaDwell=0.f;
        Titles.Hide();
        bSkipMouse=true;
        return true;
    }
    FVector Foot=Base;
    if(!FindLanding(V,Base,bNight,Foot,108.))
    {
        Notify(RegiaGuide::ENotice::Blocked);
        return false;
    }
    Go(V,PC,Foot+FVector(0,0,V->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+3.),FRotator(D.Pitch,D.Yaw,0.));
    V->Sight->SetFieldOfView(Preferences.Get(RegiaGuide::Lens));
    MapIndex=Index;
    Intro=0;
    ArrivalFade=.69f;
    if(bTestTravel)
    {
        UE_LOG(LogTemp,Display,TEXT("REGIA travel %d offset %.1f cm"),Index+1,FVector::Dist2D(Foot,Base));
        if(Route.IsValidIndex(Leg))Route[Leg].Point=Foot;
    }
    return true;
}

void ADistrictMode::UpdateCursor(APlayerController* PC)
{
    const bool Show=bMap||bOptions||Study.bOpen||GalataIndex>=0||(bHelp&&RegiaInterface::IronActive());
    if(bCursorVisible==Show)return;
    bCursorVisible=Show;
    PC->SetShowMouseCursor(Show);
    bSkipMouse=true;
    if(Show)
    {
        PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        PreviousCursor=FVector2D(-1.,-1.);
    }
    else PC->SetInputMode(FInputModeGameOnly());
}

bool ADistrictMode::UseGuide(AVisitor* V,APlayerController* PC)
{
    auto Press=[PC](const FKey& K){return PC->WasInputKeyJustPressed(K);};
    using HelpPanel=RegiaGuide::Street::FHelp;
    const bool GuideOpen=bHelp&&RegiaInterface::IronActive();
    int32 HelpAction=INDEX_NONE;
    if(GuideOpen&&bCursorVisible&&Press(EKeys::LeftMouseButton))
    {
        float U=0,VPos=0;
        int32 SX=0,SY=0;
        PC->GetViewportSize(SX,SY);
        if(PC->GetMousePosition(U,VPos))HelpAction=HelpPanel(SX,SY).Pick(U,VPos,bSources);
        if(HelpAction==HelpPanel::Page){bSources=!bSources;return true;}
    }
    if(Press(EKeys::Escape)||Press(EKeys::Gamepad_FaceButton_Right)||HelpAction==HelpPanel::Close||
        (GuideOpen&&Press(EKeys::RightMouseButton))||
        (bMap&&RegiaYardUI::Folio::On()&&Press(EKeys::RightMouseButton)))
    {
        if(bMap||bHelp||bOptions){bMap=bHelp=bOptions=false;Intro=0;}
        return true;
    }
    if(Press(EKeys::P)||HelpAction==HelpPanel::Language){bPortuguese=!bPortuguese;SavePreferences();}
    if((Press(EKeys::K)||HelpAction==HelpPanel::Glass)&&!bMap&&!bOptions)
    {
        if(GlassSetting(!bShowInferred))
        {
            bHelp=false;
            Intro=NoticeSeconds=0.f;
        }
        return true;
    }
    if(Press(EKeys::F10)||(!Chapter&&Press(EKeys::Tab))){bPhotograph=!bPhotograph;bMap=bHelp=bOptions=false;return true;}
    if(Press(EKeys::O)||Press(EKeys::F2)||Press(EKeys::Gamepad_FaceButton_Left)||HelpAction==HelpPanel::Options)
    {
        bOptions=!bOptions;bMap=bHelp=bPhotograph=false;Intro=NoticeSeconds=0;
        if(bOptions)
        {
            bOptionsPad=Press(EKeys::Gamepad_FaceButton_Left);
            V->GetCharacterMovement()->StopMovementImmediately();
        }
        return true;
    }
    // A First Hill bookmark stores a street position. The temporary room
    // deliberately has no permanent destination in the street save.
    const bool ByPad=Press(EKeys::Gamepad_Special_Left);
    const bool TogglePlan=Press(EKeys::M)||ByPad;
    // Keep street travel blocked below. The settings panel owns the D-pad
    // and consumes it before the street bookmark handlers below.
    if(BelowHill()&&(TogglePlan||Press(EKeys::F5)||Press(EKeys::F9)||
        (!bOptions&&(Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::Gamepad_DPad_Right)))))return true;
    if(TogglePlan)
    {
        bMap=!bMap;bMapPad=ByPad;bOptions=bHelp=bPhotograph=false;Intro=NoticeSeconds=0;
        if(bMap)
        {
            V->GetCharacterMovement()->StopMovementImmediately();
            if(Chapter&&!bFlying)
            {
                const auto Goal=StoryGuide::Resolve(*this);
                if(RegiaGuide::QuestMap::HasStop(Goal))
                {
                    MapIndex=Goal.Stop;
                    bMapPad=true;
                    PreviousCursor=FVector2D(-1.,-1.);
                }
            }
        }
        return true;
    }
    if(Press(EKeys::F4)||(bHelp&&Press(EKeys::Gamepad_RightShoulder)))
    {
        bSources=!(bHelp&&bSources);
        bHelp=bSources||Press(EKeys::Gamepad_RightShoulder);
        bMap=bOptions=bPhotograph=false;Intro=NoticeSeconds=0;
        if(bHelp)V->GetCharacterMovement()->StopMovementImmediately();
        return true;
    }
    if(Press(EKeys::H)||Press(EKeys::F1)||Press(EKeys::Gamepad_Special_Right))
    {
        bHelp=!bHelp||bSources;bSources=false;bMap=bOptions=bPhotograph=false;Intro=NoticeSeconds=0;
        if(bHelp)V->GetCharacterMovement()->StopMovementImmediately();
        return true;
    }
    int32 W=1,H=1;
    float MouseX=0.f,MouseY=0.f;
    const bool Cursor=bCursorVisible&&PC->GetMousePosition(MouseX,MouseY);
    const bool Click=Cursor&&Press(EKeys::LeftMouseButton);
    const FVector2D Now(MouseX,MouseY);
    const bool Hover=Cursor&&(Click||(PreviousCursor.X>=0.&&!PreviousCursor.Equals(Now,.5)));
    if(Cursor){PC->GetViewportSize(W,H);PreviousCursor=Now;}
    if(bOptions)
    {
        using namespace RegiaGuide;
        if(RegiaYardUI::Folio::On())
        {
            namespace City=RegiaGuide::CityOptions;
            const City::FLayout Frame(W,H);
            const auto Point=Cursor?Frame.Pick(MouseX,MouseY):City::FControl{};
            const int32 Action=Click?Point.Id:INDEX_NONE;
            const bool Up=Press(EKeys::Gamepad_DPad_Up),Down=Press(EKeys::Gamepad_DPad_Down);
            const bool Left=Press(EKeys::Gamepad_DPad_Left),Right=Press(EKeys::Gamepad_DPad_Right);
            const bool LB=Press(EKeys::Gamepad_LeftShoulder),RB=Press(EKeys::Gamepad_RightShoulder);
            if(Up||Down||Left||Right||LB||RB||Press(EKeys::Gamepad_FaceButton_Top))bOptionsPad=true;
            else if(Hover||Press(EKeys::Up)||Press(EKeys::Down)||Press(EKeys::Left)||Press(EKeys::Right)||
                Press(EKeys::PageUp)||Press(EKeys::PageDown)||Press(EKeys::P)||Press(EKeys::R)||
                Press(EKeys::MouseScrollUp)||Press(EKeys::MouseScrollDown))bOptionsPad=false;
            if(Action==City::Close||Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom)||
               Press(EKeys::RightMouseButton)){bOptions=false;return true;}
            if(Action==City::Language)
            {
                bPortuguese=!bPortuguese;
                SavePreferences();
                return true;
            }
            if(Action==City::Reset||Press(EKeys::R)||Press(EKeys::Gamepad_FaceButton_Top))
            {
                Preferences=FPreferences();
                MouseOption=0;
                ApplyPreferences(V);
                if(SavePreferences())Notify(ENotice::Reset);
                return true;
            }
            if(Action>=City::Camera&&Action<=City::Sound)
                City::Focus(*this,City::Sections[Action-City::Camera]);
            else if(LB||RB||Press(EKeys::PageUp)||Press(EKeys::PageDown))
                City::Focus(*this,City::Sections[(City::Selected(*this)/4+(LB||Press(EKeys::PageUp)?2:1))%3]);
            else if(Up||Press(EKeys::Up))City::Focus(*this,City::Selected(*this)-1);
            else if(Down||Press(EKeys::Down))City::Focus(*this,City::Selected(*this)+1);
            // Moving to the shared slider crosses several rows. Keep the
            // selected control stable until the player commits to a new row.
            else if(Point.Id>=0&&Point.Id<City::Rows&&(RegiaYardUI::Folio::Iron()?
                (Click||Press(EKeys::MouseScrollUp)||Press(EKeys::MouseScrollDown)):Hover))
                City::Focus(*this,Point.Id);
            int32 Delta=Click?Point.Step:0;
            if(Action==City::Gauge)
            {
                const int32 Which=City::Order[City::Selected(*this)];
                Delta=FMath::RoundToInt(Frame.Fraction(MouseX)*(City::Count(Preferences,Which)-1))-
                    City::Position(Preferences,Which);
            }
            if(Right||Press(EKeys::Right)||Press(EKeys::MouseScrollUp))Delta=1;
            if(Left||Press(EKeys::Left)||Press(EKeys::MouseScrollDown))Delta=-1;
            if(Delta&&City::Adjust(*this,Delta))
            {
                if(Message==ENotice::Reset)NoticeSeconds=0;
                ApplyPreferences(V);
                SavePreferences();
            }
            return true;
        }
        int32& Row=Preferences.Row;
        int32 Direction=0;
        const float K=FMath::Max(.01f,FMath::Min(W/884.f,H/1020.f));
        const float X=(MouseX-W*.05f)/K,Y=(MouseY-(H-910*K)*.5f)/K;
        const bool OnPanel=Cursor&&X>=60&&X<=710;
        if(OnPanel&&Y>=206&&Y<654&&Hover)
        {
            Row=FMath::Clamp(FMath::FloorToInt((Y-206)/64),0,int32(SettingCount)-1);
            if(Click&&X>=405)Direction=X<569?-1:1;
        }
        if(Press(EKeys::Up)||Press(EKeys::Gamepad_DPad_Up))Row=(Row+SettingCount-1)%SettingCount;
        if(Press(EKeys::Down)||Press(EKeys::Gamepad_DPad_Down))Row=(Row+1)%SettingCount;
        if(Press(EKeys::Right)||Press(EKeys::Gamepad_DPad_Right)||Press(EKeys::MouseScrollUp))Direction=1;
        if(Press(EKeys::Left)||Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::MouseScrollDown))Direction=-1;
        const bool Action=OnPanel&&Click&&Y>746&&Y<805;
        if(Press(EKeys::R)||Press(EKeys::Gamepad_FaceButton_Top)||(Action&&X<381))
        {
            Preferences=FPreferences();
            ApplyPreferences(V);
            if(SavePreferences())Notify(ENotice::Reset);
        }
        else if(Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom)||Action)bOptions=false;
        else if(Direction)
        {
            const int32 Was=Preferences.Values[Row];
            Preferences.Change(Direction);
            if(Was!=Preferences.Values[Row]){ApplyPreferences(V);SavePreferences();}
        }
        return true;
    }
    if(bMap)
    {
        if(RoomVisit&&(Press(EKeys::C)||Press(EKeys::Gamepad_LeftShoulder)))
        {
            if(!RoomVisit->Approach(*this,*V,*PC))Notify(RegiaGuide::ENotice::Blocked);
            return true;
        }
        auto ToLandmark=[&]()
        {
            if(!bFirstHill)GalataView(V,PC,0);
            else if(!VisitHippodrome(V,PC))Notify(RegiaGuide::ENotice::Blocked);
        };
        if(Press(EKeys::G)||Press(EKeys::Gamepad_FaceButton_Top))
        {
            ToLandmark();
            return true;
        }
        auto ToGrove=[&]()
        {
            if(bFlying)
            {
                FlyEye=bManganaHome?RegiaGuide::Resident::VaultApproach+FVector(0.,0.,172.):
                    FVector(22360.,-13227.,-1070.);
                FlyFacing=FRotator(-1.,bManganaHome?RegiaGuide::Resident::VaultLook:88.,0.);
                bSkipMouse=true;
                bMap=false;
                return;
            }
            if(VisitGrove(V,PC,false,bGroveReturn))bMap=false;
            else Notify(RegiaGuide::ENotice::Blocked);
        };
        if(Press(EKeys::Y)||Press(EKeys::Gamepad_RightShoulder))
        {
            ToGrove();
            return true;
        }
        int32 To=INDEX_NONE;
        static const FKey Main[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine,EKeys::Zero,EKeys::B};
        static const FKey Num[]={EKeys::NumPadOne,EKeys::NumPadTwo,EKeys::NumPadThree,EKeys::NumPadFour,EKeys::NumPadFive,EKeys::NumPadSix,EKeys::NumPadSeven,EKeys::NumPadEight,EKeys::NumPadNine,EKeys::NumPadZero,EKeys::B};
        constexpr int32 N=RegiaGuide::PlaceCount;
        static_assert(UE_ARRAY_COUNT(Main)==N&&UE_ARRAY_COUNT(Num)==N);
        const bool Next=Press(EKeys::Down)||Press(EKeys::Gamepad_DPad_Down);
        const bool Prev=Press(EKeys::Up)||Press(EKeys::Gamepad_DPad_Up);
        const bool Select=Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom);
        if(Hover&&W>0&&H>0&&(Click||(!Next&&!Prev&&!Select)))
        {
            if(RegiaYardUI::Folio::On())
            {
                namespace Field=RegiaGuide::FieldMap;
                const Field::FPlan Plan(W,H,bFirstHill,bManganaHome);
                const int32 Hit=Plan.Pick(MouseX,MouseY);
                if(Click&&Hit==Field::Cistern&&RoomVisit)
                {
                    if(!RoomVisit->Approach(*this,*V,*PC))Notify(RegiaGuide::ENotice::Blocked);
                    return true;
                }
                if(Click&&Hit==Field::Grove){ToGrove();return true;}
                if(Click&&Hit==Field::Landmark){ToLandmark();return true;}
                if(Click&&Hit==Field::Close){bMap=false;return true;}
                if(Click&&Hit==Field::Language){bPortuguese=!bPortuguese;SavePreferences();return true;}
                int32 Candidate=Hit>=0&&Hit<N?Hit:INDEX_NONE;
                if(Hit==INDEX_NONE&&Chapter&&!bFlying)
                {
                    const auto Goal=StoryGuide::Resolve(*this);
                    if(RegiaGuide::QuestMap::HasStop(Goal))
                    {
                        const auto Player=RegiaGuide::QuestMap::Project(ReviewPosition(V),bFirstHill);
                        const auto Mark=RegiaGuide::QuestMap::Anchor(Player,Goal.Stop,bFirstHill);
                        const FVector2D Local((MouseX-Plan.X)/Plan.K,(MouseY-Plan.Y)/Plan.K);
                        if((Mark-Local).SizeSquared()<23.*23.)Candidate=Goal.Stop;
                    }
                }
                if(Candidate!=INDEX_NONE){bMapPad=true;MapIndex=Candidate;if(Click)To=Candidate;}
            }
            else
            {
                const float A=FMath::Min(W/2048.f,H/1152.f);
                const float U=(MouseX-W*.5f)/A+1024,VV=(MouseY-H*.5f)/A+576;
                const bool Grove=bFirstHill?RegiaGuide::HitVisit(0,U,VV,bManganaHome):
                    ((U>=1572&&U<1976&&VV>=463&&VV<641)||
                     FMath::Square(U-1452.f)+FMath::Square(VV-543.f)<576.f);
                if(Click&&RoomVisit&&RegiaGuide::HitVisit(2,U,VV))
                {
                    if(!RoomVisit->Approach(*this,*V,*PC))Notify(RegiaGuide::ENotice::Blocked);
                    return true;
                }
                if(Click&&Grove)
                {
                    ToGrove();
                    return true;
                }
                if(Click&&(bFirstHill?RegiaGuide::HitVisit(1,U,VV):(U>=1496&&U<1976&&VV>=666&&VV<864)))
                {
                    ToLandmark();
                    return true;
                }
                int32 Candidate=INDEX_NONE;
                if(U>=50&&U<602&&VV>=304&&VV<304+49*N)Candidate=FMath::FloorToInt((VV-304)/49);
                for(int32 I=0;I<N;I++)
                {
                    const auto Pin=RegiaGuide::QuestMap::PinAt(I,bFirstHill);
                    if((Pin-FVector2D(U,VV)).SizeSquared()<(bFirstHill?729.:1024.))Candidate=I;
                }
                if(Candidate==INDEX_NONE&&Chapter&&!bFlying)
                {
                    const auto Goal=StoryGuide::Resolve(*this);
                    if(RegiaGuide::QuestMap::HasStop(Goal))
                    {
                        const auto Player=RegiaGuide::QuestMap::Project(ReviewPosition(V),bFirstHill);
                        const auto Mark=RegiaGuide::QuestMap::Anchor(Player,Goal.Stop,bFirstHill);
                        if((Mark-FVector2D(U,VV)).SizeSquared()<23.*23.)Candidate=Goal.Stop;
                    }
                }
                if(Candidate!=INDEX_NONE){bMapPad=true;MapIndex=Candidate;if(Click)To=Candidate;}
                if(Click&&VV>1034&&VV<1091)
                {
                    if(U>51&&U<277)bMap=false;
                    if(U>=277&&U<511){bPortuguese=!bPortuguese;SavePreferences();}
                }
            }
        }
        for(int32 I=0;I<N;++I)if(Press(Main[I])||Press(Num[I]))To=I;
        if(Next){bMapPad=true;MapIndex=(MapIndex+1)%N;}
        if(Prev){bMapPad=true;MapIndex=(MapIndex-1+N)%N;}
        if(Select)To=MapIndex;
        if(To!=INDEX_NONE&&Visit(V,PC,To))bMap=false;
        return true;
    }
    if(bFlying)return bHelp;
    if(Press(EKeys::F5)||Press(EKeys::Gamepad_DPad_Left))
    {
        bPhotograph=bHelp=false;SaveSpot(V,PC);return true;
    }
    if(Press(EKeys::F9)||Press(EKeys::Gamepad_DPad_Right))
    {
        bPhotograph=bHelp=false;RestoreSpot(V,PC);return true;
    }
    if(bHelp)return true;
    if(Press(EKeys::Gamepad_FaceButton_Top))ChangeHour(PC->IsInputKeyDown(EKeys::Gamepad_LeftShoulder));
    return false;
}

void ADistrictHUD::BeginPlay()
{
    Super::BeginPlay();
    const bool Campaign=GetWorld()->GetMapName().EndsWith(TEXT("FirstHill"));
    for(const TCHAR* Page:{TEXT("PlanEN"),TEXT("PlanPT"),TEXT("KeysEN"),TEXT("KeysPT"),
        TEXT("ArrivalEN"),TEXT("ArrivalPT"),TEXT("Visitor"),TEXT("OptionsEN"),TEXT("OptionsPT"),
        TEXT("SettingsValues"),TEXT("Messages"),TEXT("Actions"),TEXT("Neighbourhood"),
        TEXT("PlaceEN"),TEXT("PlacePT"),TEXT("ReadEN"),TEXT("ReadPT"),TEXT("AreaShade"),
        TEXT("SourcesEN"),TEXT("SourcesPT"),TEXT("GalataEN"),TEXT("GalataPT"),TEXT("CryptPlan")})
    {
        const int32 I=Papers.Num();
        const bool HillPage=Campaign&&(I==RegiaGuide::Map||I==RegiaGuide::MapPT||
            I==RegiaGuide::Overview||I==RegiaGuide::PlaceEN||I==RegiaGuide::PlacePT);
        const FString Key=HillPage?FString(TEXT("FH"))+Page:FString(Page);
        const FString Asset=FString::Printf(TEXT("/Game/Guide/%s.%s"),*Key,*Key);
        Papers.Add(LoadObject<UTexture2D>(nullptr,*Asset));
    }
    if(Campaign)
    {
        for(const TCHAR* Sheet:{TEXT("FHResidentEN"),TEXT("FHResidentPT"),TEXT("FHManganaBelow")})
        {
            const FString Path=FString::Printf(TEXT("/Game/Guide/%s.%s"),Sheet,Sheet);
            AbbeyPlans.Add(LoadObject<UTexture2D>(nullptr,*Path));
        }
        ensureMsgf(!AbbeyPlans.Contains(nullptr),TEXT("Regenerate and import the First Hill plans"));
    }
    int32 Loaded=0;
    for(const auto& Page:Papers)Loaded+=IsValid(Page.Get())?1:0;
    UE_LOG(LogTemp,Display,TEXT("REGIA illustrated guide pages=%d"),Loaded);
}


void ADistrictHUD::DayName(const FLivingSky& Clock,float X,float MidY,float Height,float Width,float Alpha)
{
    auto* Face=GEngine->GetMediumFont();
    const FString Latin=Clock.Weekday(),Greek=FString::Printf(TEXT(" (%s)"),Clock.GreekDay());
    float L=0.f,H=0.f,G=0.f,B=0.f;
    GetTextSize(Latin,L,H,Face,1.f);
    GetTextSize(Greek,G,B,Face,.76f);
    const float S=FMath::Min(Height/FMath::Max(1.f,H),Width/FMath::Max(1.f,L+G));
    const bool Iron=RegiaInterface::IronActive();
    DrawText(Latin,Iron?RegiaYardUI::Fade(RegiaYardUI::Gold,Alpha):FLinearColor(1.f,.796f,.425f,Alpha),
             X,MidY-.5f*H*S,Face,S);
    DrawText(Greek,Iron?RegiaYardUI::Fade(RegiaYardUI::Mist,Alpha):FLinearColor(.768f,.862f,.834f,Alpha),
             X+L*S,MidY-.44f*B*S,Face,.76f*S);
}

void ADistrictHUD::WeekStrip(const FLivingSky& Clock,float X,float MidY,float Height,float Width,float Alpha)
{
    auto* Face=GEngine->GetMediumFont();
    const float Step=Width/float(RegiaWeek::Count);
    const int32 Today=(Clock.Week.Day+RegiaWeek::Count-RegiaWeek::Monday)%RegiaWeek::Count;
    for(int32 I=0;I<RegiaWeek::Count;++I)
    {
        const FString Name=Clock.DayMark(I);
        const bool RestPair=I>=RegiaWeek::Saturday-RegiaWeek::Monday;
        const float Mid=X+(float(I)+.5f)*Step;
        const FLinearColor Ink(.012f,.031f,.036f,Alpha);
        const FLinearColor Tint=RegiaInterface::IronActive()?RegiaYardUI::Fade(RestPair?RegiaYardUI::Gold:RegiaYardUI::Mist,Alpha):
            RestPair?FLinearColor(1.f,.695f,.24f,Alpha):FLinearColor(.72f,.862f,.843f,Alpha);
        float TW=0.f,TH=0.f;
        GetTextSize(Name,TW,TH,Face,1.f);
        const float S=FMath::Min(Height/FMath::Max(1.f,TH),Step*.72f/FMath::Max(1.f,TW));
        if(I==Today)DrawRect(Tint,Mid-.44f*Step,MidY-.58f*Height,.88f*Step,1.16f*Height);
        DrawText(Name,I==Today?Ink:Tint,Mid-TW*S*.5f,MidY-TH*S*.5f,Face,S);
        if(RestPair)DrawRect(Tint,Mid-.42f*Step,MidY+.67f*Height,.84f*Step,FMath::Max(1.f,.07f*Height));
    }
}

bool ADistrictHUD::DrawGuide(ADistrictMode* Mode,const FString& PrimaryAction)
{
    using namespace RegiaGuide;
    if(Papers.Num()!=PageCount||Papers.Contains(nullptr))return false;
    // Keep the printed maps intact. Only live focus, captions and backdrops
    // take the alternative colours chosen in the interface workshop.
    const bool Styled=RegiaInterface::Styled();
    const bool Iron=RegiaInterface::IronActive()&&GEngine&&GEngine->GetMediumFont()&&Canvas->SizeX>1&&Canvas->SizeY>1;
    float HoverX=-1,HoverY=-1;
    if(Iron&&(Mode->GalataIndex>=0||Mode->bHelp)&&PlayerOwner)PlayerOwner->GetMousePosition(HoverX,HoverY);
    const auto Accent=Styled?RegiaYardUI::Gold:FLinearColor(1.f,.71f,.3f);
    const auto Focus=Styled?RegiaYardUI::Light:FLinearColor(1.f,.82f,.37f);
    const float W=Canvas->SizeX,H=Canvas->SizeY;
    const float K=FMath::Min(W/2048.f,H/1152.f);
    const float X=(W-2048.f*K)*.5f,Y=(H-1152.f*K)*.5f;
    if(Mode->GalataIndex>=0)
    {
        if(Iron)
        {
            Street::Galata(*this,*Canvas,*Mode,HoverX,HoverY);
            return true;
        }
        // Two sets of notes, two control strips and the site attribution.
        const int32 I=Mode->bPortuguese?GalataPT:GalataEN;
        const int32 Early=Mode->bLaterTower?0:1;
        DrawTexture(Papers[I],W-750*K,37*K,704*K,252*K,
                    Early*.5f,Mode->GalataIndex*252.f/1564.f,.5f,252.f/1564.f);
        DrawTexture(Papers[I],W-750*K,292*K,704*K,46*K,0.f,1416.f/1564.f,.5f,46.f/1564.f);
        DrawTexture(Papers[I],W*.5f-704*K,H-110*K,1408*K,78*K,
                    0.f,(1260+Early*78)/1564.f,1.f,78.f/1564.f);
        if(Mode->bBarrierReady)
        {
            const float BX=W*.5f-352*K,BY=H-226*K;
            DrawTexture(Papers[I],BX,BY,704*K,102*K,Mode->bBarrierUp?.5f:0.f,
                        1462.f/1564.f,.5f,102.f/1564.f);
            DrawRect(FLinearColor(.056f,.076f,.075f,.94f),BX+18*K,BY+88*K,668*K,5*K);
            DrawRect(Styled?RegiaYardUI::Honey:FLinearColor(.94f,.56f,.18f,1.f),BX+18*K,BY+88*K,
                     668*K*float(Mode->BarrierPhase),5*K);
        }
        return true;
    }
    auto Notice=[&]()
    {
        if((Mode->GlassNotice>0.f||Mode->HourNotice>0.f)&&!Mode->bHelp&&!Mode->bMap&&!Mode->bOptions)
        {
            const float Fade=FMath::Min(1.f,FMath::Max(Mode->HourNotice,Mode->GlassNotice)*4.f);
            FString Caption=Mode->bShowInferred?
                (Mode->bPortuguese?TEXT("K    Mosaicos hipotéticos visíveis"):TEXT("K    Conjectural mosaics shown")):
                (Mode->bPortuguese?TEXT("K    Mosaicos hipotéticos ocultos"):TEXT("K    Conjectural mosaics hidden"));
            if(Mode->HourNotice>0.f&&Mode->Celestial.bActive)
                Caption=Mode->Celestial.Caption(Mode->bPortuguese,Mode->bHoldTime);
            else if(Mode->HourNotice>0.f)
            {
                const bool PT=Mode->bPortuguese;
                Caption=Mode->bLateNight?(PT?TEXT("Madrugada"):TEXT("Late night")):
                        Mode->bNight?(PT?TEXT("Anoitecer"):TEXT("Evening")):(PT?TEXT("Manhã"):TEXT("Morning"));
                Caption+=Mode->bHoldTime?(PT?TEXT("    ·    Tempo pausado"):TEXT("    ·    Time paused")):
                                         (PT?TEXT("    ·    Ciclo ativo"):TEXT("    ·    Day and night cycle"));
            }
            if(Mode->HourNotice>0.f&&Mode->Celestial.Week.Weekend())
            {
                const bool PT=Mode->bPortuguese;
                const bool Sunday=!Mode->Celestial.Week.ShoreCrew();
                Caption=(Sunday?(PT?TEXT("Domingo de descanso"):TEXT("Weekend · Rest day")):
                    (PT?TEXT("Fim de semana"):TEXT("Weekend")))+FString(TEXT("   ·   "))+Caption;
            }
            if(Iron)
            {
                namespace UI=RegiaYardUI;
                const bool ClockNotice=Mode->HourNotice>0.f;
                const float Unit=FMath::Min(W/1210.f,H/914.f);
                const float Top=Mode->bFlying?H-209.f*Unit:46*Unit;
                UI::FPaint Board(*this,*Canvas,Unit,W*.5f,Top);
                Board.UseGuideType();
                const float Span=FMath::Clamp(Board.Measure(Caption,21)+35.f,ClockNotice?610.f:221.f,811.f);
                const float Side=Span*.5f;
                RegiaStreetUI::Strip(Board,-Side,0,Span,ClockNotice?106.f:53.f,Fade);
                Board.Mid(Caption,0,ClockNotice?79.f:26.f,21,UI::Fade(UI::Ivory,Fade),Span-19);
                if(ClockNotice)Board.Rect(16-Side,52,Span-32,1,UI::Fade(UI::Edge,Fade));
                Board.Flush();
                if(ClockNotice)
                {
                    DayName(Mode->Celestial,W*.5f+(18-Side)*Unit,Top+27*Unit,25*Unit,(Side-28)*Unit,Fade);
                    WeekStrip(Mode->Celestial,W*.5f+12*Unit,Top+27*Unit,18*Unit,(Side-30)*Unit,Fade);
                }
            }
            else if(auto* Type=GEngine->GetMediumFont())
            {
                const bool ClockNotice=Mode->HourNotice>0.f;
                const float Base=ClockNotice?1.42f:1.62f;
                float Wide=0.f,High=0.f;
                GetTextSize(Caption,Wide,High,Type,Base);
                const float Unit=FMath::Min(K,(W*.95f)/FMath::Max(1.f,Wide+48.f));
                const float Panel=FMath::Max(Wide,ClockNotice?652.f:0.f);
                const float Left=(W-Panel*Unit)*.5f,Top=H*.086f;
                const float Extra=ClockNotice?57.f:0.f;
                DrawRect(Styled?RegiaYardUI::Fade(RegiaYardUI::Ink,.96f*Fade):FLinearColor(.008f,.018f,.021f,.96f*Fade),
                         Left-24.f*Unit,Top-13.f*Unit,(Panel+48.f)*Unit,(High+Extra+26.f)*Unit);
                if(ClockNotice)
                {
                    const auto& Clock=Mode->Celestial;
                    const float Centre=Top+19.f*Unit;
                    DayName(Clock,Left,Centre,38.f*Unit,Panel*.48f*Unit,Fade);
                    WeekStrip(Clock,Left+Panel*.52f*Unit,Centre,26.f*Unit,Panel*.48f*Unit,Fade);
                    DrawRect(FLinearColor(.51f,.56f,.45f,.35f*Fade),Left,Top+46.f*Unit,Panel*Unit,FMath::Max(1.f,Unit));
                }
                DrawText(Caption,Styled?RegiaYardUI::Fade(Focus,Fade):FLinearColor(1.f,.897f,.672f,Fade),
                         (W-Wide*Unit)*.5f,Top+Extra*Unit,Type,Base*Unit);
            }
        }
        if(Mode->NoticeSeconds<=0.f)return;
        const int32 Index=int32(Mode->Message)*2+int32(Mode->bPortuguese);
        const float A=FMath::Min(W/800.f,H/1096.f);
        const float Alpha=FMath::Min(1.f,Mode->NoticeSeconds*3.6f);
        if(Iron)
        {
            Street::Notice(*this,*Canvas,*Mode,Alpha);
            return;
        }
        if(Mode->Message==ENotice::GearTemporary)
        {
            using namespace RegiaYardUI;
            FPaint Panel(*this,*Canvas,A,(W-720*A)*.5f,H-97*A);
            Panel.UseGuideType();
            Panel.Rect(0,0,720,76,Fade(Ink,.97f*Alpha));
            Panel.Rect(0,0,4,76,Fade(Down,Alpha));
            Panel.Mid(Mode->bPortuguese?TEXT("Equipamento salvo só nesta sessão"):TEXT("Gear kept for this visit only"),
                      360,25,26,Fade(Light,Alpha),671);
            Panel.Mid(Mode->bPortuguese?TEXT("Alterações no pátio serão perdidas ao sair do jogo."):
                      TEXT("Changes in the yard will be lost when you quit the game."),
                      360,53,21,Fade(Ivory,Alpha),671);
            Panel.Flush();
            return;
        }
        DrawTexture(Papers[Captions],(W-720*A)*.5f,H-97*A,720*A,76*A,0,Index/16.f,1,1.f/16,
                    FLinearColor(1,1,1,Alpha));
    };
    if(Mode->bOptions)
    {
        if(RegiaYardUI::Folio::On()&&Canvas->SizeX>1&&Canvas->SizeY>1&&GEngine&&GEngine->GetMediumFont())
        {
            CityOptions::Draw(*this,*Canvas,*Mode);
            return true;
        }
        // Keep the view to the right visible during live adjustments.
        const float A=FMath::Min(W/884.f,H/1020.f);
        const float Left=W*.05f,Top=(H-910*A)*.5f;
        DrawTexture(Papers[Mode->bPortuguese?OptionsPT:Options],Left,Top,780*A,910*A,0,0,1,1);
        const int32 Row=Mode->Preferences.Row;
        DrawRect(RegiaYardUI::Fade(Accent,.13f),Left+50*A,Top+(210+64*Row)*A,677*A,56*A);
        DrawRect(Accent,Left+51*A,Top+(217+64*Row)*A,4*A,42*A);
        for(int32 I=0;I<SettingCount;I++)
        {
            const auto Index=Mode->Preferences.Values[I];
            DrawTexture(Papers[Values],Left+477*A,Top+(210+64*I)*A,184*A,56*A,
                        Index/11.f,I/7.f,1.f/11,1.f/7);
        }
        Notice();
        return true;
    }
    if(Mode->bMap)
    {
        DrawRect(Styled?RegiaYardUI::Ink:FLinearColor(.006f,.016f,.018f),0,0,W,H);
        const bool ResidentMap=Mode->IsManganaHome()&&AbbeyPlans.Num()==3&&!AbbeyPlans.Contains(nullptr);
        auto* Sheet=ResidentMap?AbbeyPlans[Mode->bPortuguese?1:0].Get():Papers[Mode->bPortuguese?MapPT:Map].Get();
        if(RegiaYardUI::Folio::On()&&GEngine&&GEngine->GetMediumFont()&&K>0)
        {
            using namespace RegiaYardUI;
            const FieldMap::FPlan Plan(W,H,Mode->IsFirstHill(),ResidentMap);
            const float Unit=Plan.K;
            // Crop just the old legend. Measured shorelines, routes and north
            // continue to come from the actual package's district survey.
            DrawTexture(Sheet,Plan.X+650*Unit,Plan.Y,1398*Unit,1152*Unit,650.f/2048,0,1398.f/2048,1);
            const FStoryGoal Goal=Mode->Chapter&&!Mode->bFlying?StoryGuide::Resolve(*Mode):FStoryGoal{};
            float PX=0,PY=0;
            const int32 Hot=PlayerOwner&&PlayerOwner->GetMousePosition(PX,PY)?Plan.Pick(PX,PY):INDEX_NONE;
            FPaint Plate(*this,*Canvas,Unit,Plan.X,Plan.Y);
            Plate.UseGuideType();
            FieldMap::Index(Plate,Plan,*Mode,Goal,Hot);
            FieldMap::Markers(Plate,Plan,*Mode,Hot);
            Plate.Flush();
            if(Plan.Hill)
            {
                const auto D=Plan.Date();
                DayName(Mode->Celestial,Plan.X+D.X*Unit,Plan.Y+D.MidY()*Unit,31*Unit,D.W*Unit,1.f);
            }
            if(PlayerOwner&&PlayerOwner->GetPawn())
            {
                const auto Player=QuestMap::Project(Mode->ReviewPosition(PlayerOwner->GetPawn()),Plan.Hill);
                if(!Goal.Title.IsEmpty())QuestMap::Draw(*this,*Canvas,*Mode,Goal,Player,Unit,Plan.X,Plan.Y);
                const float U=float(Player.X),V=float(Player.Y),R=Plan.Hill?28.f:40.f;
                const float Angle=float(Mode->bFlying?Mode->FlyFacing.Yaw:PlayerOwner->GetControlRotation().Yaw)+(Plan.Hill?33.5f:0.f);
                if(U>=650&&U<=2048&&V>=0&&V<=1152)
                    DrawTexture(Papers[Here],Plan.X+(U-R)*Unit,Plan.Y+(V-R)*Unit,2*R*Unit,2*R*Unit,
                        0,0,1,1,FLinearColor::White,BLEND_Translucent,1.f,false,Angle,FVector2D(.5,.5));
            }
            Notice();
            return true;
        }
        DrawTexture(Sheet,X,Y,2048*K,1152*K,0,0,1,1);
        const bool Hill=Mode->IsFirstHill();
        if(PlayerOwner&&PlayerOwner->GetPawn())
            Districts::DrawPlan(*this,*Canvas,Mode->ReviewPosition(PlayerOwner->GetPawn())*.01,
                                Hill,Mode->bPortuguese,K,X,Y);
        if(Hill&&GEngine&&GEngine->GetMediumFont())
        {
            // The First Hill legend reserves the band below its title.
            auto* Type=GEngine->GetMediumFont();
            const auto& Clock=Mode->Celestial;
            auto Legend=[&](const FString& Text,float Left,float Width,float Height,const FLinearColor& Tint)
            {
                float TW=0.f,TH=0.f;
                GetTextSize(Text,TW,TH,Type,1.f);
                const float S=FMath::Min(Width/FMath::Max(1.f,TW),Height/FMath::Max(1.f,TH));
                DrawText(Text,Tint,X+Left*K,Y+(238.f-.5f*TH*S)*K,Type,K*S);
            };
            DayName(Clock,X+68*K,Y+237*K,32*K,237*K,1.f);
            Legend(Clock.WorkToday(Mode->bPortuguese),323,251,26,Focus);
        }
        if(Mode->bMapPad)
        {
            DrawRect(Focus,X+43*K,Y+(312+49*Mode->MapIndex)*K,6*K,34*K);
            const auto Pin=QuestMap::PinAt(Mode->MapIndex,Hill);
            DrawRect(Hill?Focus:(Styled?RegiaYardUI::Slate:FLinearColor(.095f,.23f,.215f)),
                     X+(Pin.X-17)*K,Y+(Pin.Y+24)*K,34*K,5*K);
        }
        if(PlayerOwner&&PlayerOwner->GetPawn())
        {
            const auto Player=QuestMap::Project(Mode->ReviewPosition(PlayerOwner->GetPawn()),Hill);
            if(ResidentMap&&Mode->Ride&&!Mode->bFlying&&!Mode->BelowHill())
                WayHome(*this,*Mode->Ride,Mode->ReviewPosition(PlayerOwner->GetPawn()),X,Y,K,K);
            if(Mode->Chapter&&!Mode->bFlying)
                QuestMap::Draw(*this,*Canvas,*Mode,StoryGuide::Resolve(*Mode),Player,K,X,Y);
            const float U=float(Player.X),V=float(Player.Y),R=Hill?28.f:40.f;
            const float Angle=float(Mode->bFlying?Mode->FlyFacing.Yaw:PlayerOwner->GetControlRotation().Yaw)+(Hill?33.5f:0.f);
            if(U>=0&&U<=2048&&V>=0&&V<=1152)DrawTexture(Papers[Here],X+(U-R)*K,Y+(V-R)*K,2*R*K,2*R*K,0,0,1,1,
                        FLinearColor::White,BLEND_Translucent,1.f,false,Angle,FVector2D(.5,.5));
        }
        Notice();
        return true;
    }
    const auto* Goods=Mode->Market.Get();
    const auto* Object=Goods?Goods->Subject():nullptr;
    const bool ShowGoods=Object&&!Mode->bFlying&&!Mode->bHelp&&!Mode->Trade.Active()&&Mode->Reading<0;
    // A faint dot helps line up small cups from the offset shoulder.
    // Brighten the point only when both sight lines are clear.
    if(!Object&&Goods&&Goods->InReach()&&!Mode->bSignsHidden&&!Mode->bHelp&&!Mode->bFlying)
    {
        const float Radius=FMath::Max(1.f,H/675.f);
        DrawRect(FLinearColor(.01f,.02f,.02f,.4f),W*.5f-1.5f*Radius,H*.5f-1.5f*Radius,3.f*Radius,3.f*Radius);
        DrawRect(FLinearColor(.98f,.92f,.8f,.65f),W*.5f-Radius,H*.5f-Radius,2.f*Radius,2.f*Radius);
    }
    const bool OpenRelic=Mode->Reading==ADistrictMode::Relic;
    const bool OfferRelic=Mode->Nearby==ADistrictMode::Relic&&Mode->Reading<0;
    FString Resident,Reply;
    bool GreetPad=Mode->Trade.bPad;
    const bool Seller=Mode->Chapter&&Mode->Trade.bInReach&&!Mode->Trade.Active()&&Mode->Reading<0;
    if(Seller)Resident=Mode->bPortuguese?TEXT("vendedor de pão"):TEXT("bread seller");
    const bool Meeting=Seller||(Mode->Nearby<0&&Mode->Reading<0&&!Mode->Study.bOpen&&!Mode->bSignsHidden&&
        Mode->Pedestrians.IsValid()&&Mode->Pedestrians->Greeting(Resident,Reply,Mode->bPortuguese,GreetPad));
    // A keeper can be standing directly behind the sluice wheel. Match
    // E/A dispatch, but let an answer already on screen finish first.
    const bool UseAction=!PrimaryAction.IsEmpty()&&!OpenRelic&&(!Meeting||Reply.IsEmpty());
    if((UseAction||Meeting||ShowGoods||OpenRelic||OfferRelic)&&!Mode->bHelp&&!Mode->bFlying&&!Mode->Trade.Active())
    {
        const bool PT=Mode->bPortuguese,Pad=Mode->Trade.bPad;
        const float A=FMath::Min(H/960.f,W/1450.f);
        const auto Ink=Styled?RegiaYardUI::Fade(RegiaYardUI::Ink,.91f):FLinearColor(.005f,.015f,.017f,.91f);
        const auto Gold=Styled?RegiaYardUI::Gold:FLinearColor(.94f,.64f,.277f);
        const auto Ivory=Styled?RegiaYardUI::Ivory:FLinearColor(.98f,.919f,.79f);
        auto* Font=GEngine->GetMediumFont();
        if(!Font)return true;
        auto Line=[&](const FString& Text,float X0,float Y0,float Width,float Size,FLinearColor Tint)
        {
            float DX=0,DY=0;
            GetTextSize(Text,DX,DY,Font,1.f);
            const float Scale=A*FMath::Min(Width/FMath::Max(1.f,DX),Size/FMath::Max(1.f,DY));
            DrawText(Text,Tint,X0,Y0-.5f*Scale*DY,Font,Scale);
        };
        if(ShowGoods)
        {
            const bool PadKeys=Goods->UsingPad()||Pad;
            const bool Held=Goods->Holding();
            struct FLabel {FName K;const TCHAR* En;const TCHAR* Pt;};
            static const FLabel Names[]={
                {TEXT("Amphora_Tall"),TEXT("Tall amphora"),TEXT("Ânfora alta")},
                {TEXT("Amphora_Round"),TEXT("Round amphora"),TEXT("Ânfora redonda")},
                {TEXT("Jug"),TEXT("Jug"),TEXT("Jarro")},
                {TEXT("Cup"),TEXT("Clay cup"),TEXT("Copo de barro")},
                {TEXT("Bowl"),TEXT("Bowl"),TEXT("Tigela")},
                {TEXT("CookingPot"),TEXT("Cooking pot"),TEXT("Panela")},
                {TEXT("Basket_Round"),TEXT("Basket"),TEXT("Cesta")},
                {TEXT("Basket_Shallow"),TEXT("Shallow basket"),TEXT("Cesto raso")},
                {TEXT("Sack"),TEXT("Sack"),TEXT("Saco")},
                {TEXT("Box_Wooden"),TEXT("Wooden crate"),TEXT("Caixa de madeira")},
                {TEXT("Stool"),TEXT("Stool"),TEXT("Banquinho")},
                {TEXT("Bench"),TEXT("Bench"),TEXT("Banco")},
                {TEXT("TrestleTable"),TEXT("Table"),TEXT("Mesa")},
                {TEXT("Bucket"),TEXT("Bucket"),TEXT("Balde")},
                {TEXT("Barrel"),TEXT("Barrel"),TEXT("Barril")},
                {TEXT("BreadLoaf"),TEXT("Loaf"),TEXT("Pão")},
                {TEXT("Melon"),TEXT("Melon"),TEXT("Melão")},
                {TEXT("Fish"),TEXT("Fish"),TEXT("Peixe")},
                {TEXT("OilLamp"),TEXT("Clay lamp"),TEXT("Lamparina")},
                {TEXT("Balance"),TEXT("Scales"),TEXT("Balança")},
                {TEXT("Weight_Bronze"),TEXT("Bronze weight"),TEXT("Peso de bronze")},
                {TEXT("Broom"),TEXT("Broom"),TEXT("Vassoura")},
                {TEXT("Ladder"),TEXT("Ladder"),TEXT("Escada")},
                {TEXT("SilkBolt"),TEXT("Silk"),TEXT("Seda")},
                {TEXT("HandCart"),TEXT("Handcart"),TEXT("Carroça")},
                {TEXT("RoastingPan"),TEXT("Roasting pan"),TEXT("Frigideira")},
                {TEXT("CoffeeCup"),TEXT("Small cup"),TEXT("Copinho")},
                {TEXT("Mortar"),TEXT("Mortar"),TEXT("Almofariz")},
                {TEXT("Pestle"),TEXT("Pestle"),TEXT("Mão de pilão")},
            };
            FString Caption;
            for(const auto& L:Names)if(L.K==Object->Key){Caption=PT?L.Pt:L.En;break;}
            if(Iron)
            {
                Street::Market(*this,*Canvas,Held,Object->Lift,PadKeys,Caption,PT);
                return true;
            }
            const float Centre=W*.5f,Left=Centre-204.f*A,Top=H-118.f*A;
            DrawRect(Ink,Left,Top,408*A,55*A);
            DrawRect(Gold,Left,Top,2*A,55*A);
            Line(PadKeys?TEXT("A"):TEXT("E"),Left+22*A,Top+28*A,29,23,Gold);
            if(Held)
            {
                Line(PT?TEXT("Soltar"):TEXT("Drop"),Left+57*A,Top+28*A,112,22,Ivory);
                Line(PadKeys?TEXT("RT"):(PT?TEXT("Clique"):TEXT("LMB")),Left+164*A,Top+28*A,76,21,Gold);
                Line(PT?TEXT("Arremessar"):TEXT("Throw"),Left+251*A,Top+28*A,145,22,Ivory);
            }
            else
            {
                const TCHAR* Verb=Object->Lift?(PT?TEXT("Pegar"):TEXT("Pick up")):(PT?TEXT("Empurrar"):TEXT("Push"));
                Line(Verb,Left+59*A,Top+28*A,113,21,Ivory);
                Line(Caption,Left+183*A,Top+28*A,201,21,Gold);
                DrawRect(Ink,Centre-3*A,H*.5f-3*A,6*A,6*A);
                DrawRect(Ivory,Centre-2*A,H*.5f-2*A,4*A,4*A);
            }
        }
        else if(UseAction)
        {
            DrawLocation(Mode);
            ActionHint(PrimaryAction);
            Notice();
        }
        else if(Meeting)
        {
            // The greeting owns the lower strip. Time and mosaic changes
            // still need their upper caption while the neighbour is in reach.
            if(Mode->NoticeSeconds<=0.f)Notice();
            if(Iron)
            {
                Street::Greeting(*this,*Canvas,Resident,Reply,GreetPad,PT);
                return true;
            }
            const float Centre=W*.5f;
            if(Reply.IsEmpty())
            {
                const float Left=Centre-168*A,Top=H-118*A;
                DrawRect(Ink,Left,Top,336*A,53*A);
                DrawRect(Gold,Left,Top,2*A,53*A);
                Line(GreetPad?TEXT("A"):TEXT("E"),Left+22*A,Top+26*A,32,24,Gold);
                Line((PT?TEXT("Falar com "):TEXT("Talk to "))+Resident,Left+59*A,Top+26*A,263,24,Ivory);
            }
            else
            {
                const float Left=Centre-344*A,Top=H-146*A;
                DrawRect(Ink,Left,Top,688*A,88*A);
                DrawRect(Gold,Left,Top,2*A,88*A);
                Line(Resident,Left+24*A,Top+25*A,613,22,Gold);
                Line(Reply,Left+24*A,Top+59*A,637,25,Ivory);
            }
        }
        else if(OpenRelic)
        {
            if(Iron)
            {
                Street::Inscription(*this,*Canvas,ADistrictMode::Relic,PT,Pad);
                return true;
            }
            const float Left=.66f*W,Top=H*.49f-128.f*A;
            DrawRect(Ink,Left,Top,438*A,256*A);
            DrawRect(Gold,Left,Top,2*A,256*A);
            Line(PT?TEXT("SANTA SOFIA   /   SANTUÁRIO"):TEXT("HAGIA SOPHIA   /   SANCTUARY"),
                 Left+27*A,Top+30*A,382,18,Gold);
            Line(PT?TEXT("A Vera Cruz"):TEXT("The True Cross"),Left+27*A,Top+67*A,382,31,Ivory);
            Line(PT?TEXT("Na festa da Exaltação, o patriarca"):TEXT("On the feast of the Exaltation, the"),
                 Left+27*A,Top+113*A,383,21,Ivory);
            Line(PT?TEXT("erguia a relíquia no ambão. O formato"):TEXT("patriarch raised the relic at the ambo."),
                 Left+27*A,Top+141*A,383,21,Ivory);
            Line(PT?TEXT("e o estojo são uma interpretação."):TEXT("The shape and case are reconstructed."),
                 Left+27*A,Top+169*A,383,21,Ivory);
            Line(Pad?(PT?TEXT("B    Voltar"):TEXT("B    Back")):
                 (PT?TEXT("Esc    Voltar       P    English"):TEXT("Esc    Back       P    Português")),
                 Left+27*A,Top+221*A,382,19,Gold);
        }
        else
        {
            if(Iron)
            {
                RegiaStreetUI::Prompt(*this,*Canvas,{Pad?TEXT("A"):TEXT("E"),
                    PT?TEXT("Observar o relicário"):TEXT("Examine the reliquary")});
                return true;
            }
            const float Left=W*.5f-176*A,Top=H-118*A;
            DrawRect(Ink,Left,Top,352*A,53*A);
            DrawRect(Gold,Left,Top,2*A,53*A);
            Line(Pad?TEXT("A"):TEXT("E"),Left+23*A,Top+27*A,31,24,Gold);
            Line(PT?TEXT("Observar o relicário"):TEXT("Examine the reliquary"),
                 Left+61*A,Top+27*A,271,24,Ivory);
        }
        return true;
    }
    DrawLocation(Mode);
    if(Mode->bHelp)
    {
        DrawRect(Styled?RegiaYardUI::Fade(RegiaYardUI::Ink,.57f):FLinearColor(.002f,.009f,.012f,.51f),0,0,W,H);
        if(Iron)
        {
            Street::HelpOverlay(*this,*Canvas,*Mode,HoverX,HoverY);
            return true;
        }
        if(Mode->IsFirstHill()&&!Mode->bSources)
        {
            RegiaHillHelp::Draw(*this,*Canvas,Mode->bPortuguese,Mode->BelowHill(),Mode->bFlying,Mode->IsMilionWalk());
            return true;
        }
        const float A=FMath::Min(W/1046.f,H/1040.f);
        const int32 Page=Mode->bSources?(Mode->bPortuguese?SourcesPT:SourcesEN):(Mode->bPortuguese?HelpPT:Help);
        DrawTexture(Papers[Page],(W-986*A)*.5f,(H-956*A)*.5f,986*A,956*A,0,0,1,1);
    }
    else if(Mode->Intro>0&&Mode->NoticeSeconds<=0.f&&Mode->Reading==INDEX_NONE&&Mode->Nearby==INDEX_NONE&&!Mode->Trade.Active())
    {
        if(Mode->IsMilionWalk())
        {
            // Context actions and dialogue own the lower edge whenever they are available.
            if(!Mode->bFlying&&!Mode->Trade.bInReach&&Mode->Trade.Reminder<=0.f&&
               Mode->FlightNotice<=0.f&&Mode->ArrivalFade<=0.f&&!Mode->bSignsHidden)
                RegiaHillHelp::Welcome(*this,*Canvas,Mode->bPortuguese,Mode->Intro,ADistrictMode::MilionIntroSeconds);
        }
        else if(Iron)Street::Opening(*this,*Canvas,*Mode);
        else
        {
            const float A=FMath::Min(H/1190.f,W/875.f);
            DrawTexture(Papers[Mode->bPortuguese?StartPT:Start],W*.03f,H-225*A,756*A,174*A,0,0,1,1,
                FLinearColor(1,1,1,FMath::Min(1.f,2.f*Mode->Intro)));
        }
    }
    if(!Mode->bFlying&&!Mode->bHelp&&Mode->NoticeSeconds<=0.f)
    {
        const auto& T=Mode->Trade;
        int32 Key=INDEX_NONE;
        if(Mode->Reading!=INDEX_NONE)Key=11;
        else if(Mode->Nearby!=INDEX_NONE&&!T.Active()&&!T.bInReach)Key=10;
        else if(T.State==ETrade::Waiting)Key=4;
        else if(T.State==ETrade::Approach||T.State==ETrade::Exchange)Key=5;
        else if(T.State==ETrade::Examine)Key=6;
        else if(!T.Active())
        {
            if(T.Reminder>0.f)Key=T.Miss>0.f?9:T.bBread?12:8;
            else if(T.bInReach)Key=T.bBread?7:T.Coins<=0?3:T.Coins-1;
        }
        if(Key!=INDEX_NONE&&Iron)Street::Counter(*this,*Canvas,T,Key,Mode->bPortuguese);
        else if(Key!=INDEX_NONE)
        {
            const int32 I=14*(2*int32(T.bPad)+int32(Mode->bPortuguese))+Key;
            const float A=FMath::Min(W/1010.f,H/1012.f);
            DrawTexture(Papers[Actions],W*.5f-480*A,H-113*A,960*A,72*A,0,I/56.f,1,1.f/56);
        }
    }
    if(Mode->ArrivalFade>0)
    {
        const float T=FMath::Min(1.f,Mode->ArrivalFade*2.1f);
        DrawRect(FLinearColor(.006f,.014f,.017f,T*T*(3.f-2.f*T)),0,0,W,H);
    }
    Notice();
    return true;
}

namespace RegiaGuide
{
    struct FSite
    {
        const TCHAR* Key;
        double X,Y,Z,CentreX,CentreY,RX,RY;
    };
    static constexpr FSite Sites[]={
        #include "GuideSites.inl"
    };
    static constexpr int32 SitesCount=UE_ARRAY_COUNT(Sites),Regions=SitesCount+10;
    // Keep the titles aligned with AREAS in places.py even when an
    // optional object study or a new plaque changes the size of Sites.
    static constexpr int32 Gardens=SitesCount+5,CoastRoad=SitesCount+6,Landing=SitesCount+7;
    static constexpr int32 BurialGrove=SitesCount+8,UnderGrove=SitesCount+9;
    static constexpr int32 George=Regions+6,VinesLane=Regions+7,SouthWing=Regions+8;
    static constexpr int32 GardenCistern=Regions+9,Undercroft=Regions+10,WineHouse=Regions+11;
    static_assert(HillTitles==12);
    static constexpr int32 Extra=Regions+HillTitles;
    static const TCHAR* DiscoveryKey(int32 Zone)
    {
        if(Zone>=Extra&&Zone<Extra+RegiaAtlas::PlaceCount)return RegiaAtlas::Places[Zone-Extra].Key;
        if(Zone>=0&&Zone<SitesCount)
        {
            // The avenue already has a district banner on both maps.
            return FCString::Strcmp(Sites[Zone].Key,TEXT("Mese"))==0?nullptr:Sites[Zone].Key;
        }
        switch(Zone)
        {
            case Gardens:return TEXT("UpperGardens");
            case Landing:return TEXT("ManganaLanding");
            case BurialGrove:return TEXT("BurialGrove");
            case UnderGrove:return TEXT("GroveCrypt");
            case Regions+3:return TEXT("Hippodrome");
            case George:return TEXT("SaintGeorge");
            case SouthWing:return TEXT("SouthWing");
            case GardenCistern:return TEXT("GardenCistern");
            case Undercroft:return TEXT("Undercroft");
            case WineHouse:return TEXT("WineHouse");
            default:return nullptr;  // Local street names stay on the chart.
        }
    }
    static_assert(UE_ARRAY_COUNT(Street::Titles)==Regions+HillTitles&&UE_ARRAY_COUNT(Street::Inscriptions)==SitesCount);
    static int32 AbbeyZone(const FVector& World,int32 Default)
    {
        const auto P=FRotator(0.,AbbeyBearing,0.).UnrotateVector(World-FVector(AbbeyX,AbbeyY,AbbeyZ));
        if(P.X>=-90.&&P.X<=22.&&P.Y>=-25.&&P.Y<=58.)
        {
            if(P.X< -54.&&P.Y> -6.3&&P.Y<11.3&&P.Z<1.66)return GardenCistern;
            if(P.X> -19.&&P.X<14.&&P.Y> -13.&&P.Y<44.&&P.Z<-.43)return Undercroft;
            if(P.X> -19.&&P.X<14.&&P.Y>20.&&P.Y<44.5)return SouthWing;
            if(P.X> -67.&&P.X< -43.&&P.Y>46.5&&P.Y<57.)return WineHouse;
            return George;
        }
        if((P.X>=-128.&&P.X< -87.&&P.Y>=58.&&P.Y<=115.)||
           (P.X>=-90.&&P.X< -30.&&P.Y>=58.&&P.Y<62.))return VinesLane;
        return Default;
    }
    #include "DaphneInset.inl"
    static constexpr int32 Columns=3,Rows=(SitesCount+Columns-1)/Columns;
    static_assert(Columns*1024<=4096 && Rows*444<=4096 && Regions*120<=4096);
}
bool ADistrictMode::CheckedAreaRun() const
{
    using namespace RegiaGuide;
    return SeenLandmarks.Num()==2&&SeenLandmarks.Contains(DiscoveryKey(Gardens))&&
        SeenLandmarks.Contains(DiscoveryKey(Landing))&&(!Acoustics->IsEnabled()||Acoustics->Discoveries()==2);
}
void ADistrictMode::FindSite(AVisitor* V,APlayerController* PC,float Dt)
{
    using namespace RegiaGuide;
    const bool CheckTitles=bInspect&&(Test==TEXT("AreaRun")||Test==TEXT("DistrictTitles")||
        (bPreviewUI&&(Test==TEXT("ManganaWalk")||Test==TEXT("ManganaDusk")||
                     Test==TEXT("CivicFaces")||IsGroveReview())));
    // Show the same action strip beside the keeper as in a normal visit.
    // Preserve unlabelled architecture plates when PreviewUI is absent.
    const bool CheckSluice=bPreviewUI&&Test==TEXT("SluiceWalk");
    const bool Hide=GalataIndex>=0||bPhotograph||Study.bOpen||(bInspect&&!bFlying&&Test!=TEXT("Plaques")&&
        Test!=TEXT("PlaqueText")&&Test!=TEXT("RelicStudy")&&Test!=TEXT("Minimap")&&
        Test!=TEXT("Neighbour")&&Test!=TEXT("WellGreetings")&&!CheckTitles&&!CheckSluice&&!(bPreviewUI&&Test==TEXT("MilionEntry")));
    if(bSignsHidden!=Hide)
    {
        for(auto& Ref:Guides)if(auto* Guide=Ref.Get())Guide->SetActorHiddenInGame(Hide);
        bSignsHidden=Hide;
    }
    Nearby=INDEX_NONE;
    if(GalataIndex>=0||bOptions||bMap||bHelp||Trade.Active()||Reading>=0)
    {
        Titles.Hide();
        bTitleSurface=false;
        return;
    }
    const auto P=ReviewPosition(V)*.01;
    const auto Eye=P+FVector(0.,0.,.8);
    const auto Look=PC->GetControlRotation().Vector();
    int32 Zone=SitesCount+(P.Y< -34.?2:P.X>26.?1:P.X< -113.?3:P.Y>143.?4:0);
    // The old north-portico catchment extended all the way to the sea.
    if(P.Y<-102.&&P.X>8.)Zone=Gardens;
    if(P.Y<-197.&&P.X>135.)Zone=CoastRoad;
    if(P.Y<-340.&&P.X>403.)Zone=Landing;
    if(bFirstHill)
    {
        // Indices follow campaign_guide.ADDITIONS. The original upper
        // road, detailed grove and individual landmarks retain priority.
        if(RegiaAtlas::Hippodrome(P.X,P.Y))Zone=Regions+3;
        else if(P.Y>384.&&P.X>-100.)Zone=Regions+4;
        else if(P.X>368.&&P.Y>=-339.&&P.Y<64.)Zone=Regions;
        else if(P.X>=286.&&P.Y>=-249.&&P.Y<36.)Zone=Regions+1;
        else if(P.X>=146.&&P.X<286.&&P.Y>=-66.&&P.Y<69.)Zone=Regions+2;
        else if(P.X>114.&&P.Y>32.&&P.Y<136.)Zone=Regions+5;
        Zone=AbbeyZone(P,Zone);
        const int32 PalacePlace=RegiaAtlas::LandmarkAt(P.X,P.Y,P.Z);
        if(PalacePlace>=0)Zone=Extra+PalacePlace;
    }
    // The chambers share their plan coordinates with the burial ground.
    // A walking pawn's centre is 90 cm above the terrace at -12.42 m.
    if(P.X>=164.&&P.X<=284.&&P.Y>=-222.&&P.Y<=-66.)
    {
        const bool WithinMap=P.X>=CryptX&&P.X<CryptX+CryptSpan&&P.Y>=CryptY&&P.Y<CryptY+CryptSpan;
        Zone=WithinMap&&P.Z<-13. ? UnderGrove : BurialGrove;
    }
    double Priority=1.e8;
    for(int32 I=0;I<SitesCount;I++)
    {
        const auto& D=Sites[I];
        const double Weight=D.RX*D.RY;
        const double Margin=Area==I?.77:0.;
        if(Weight<Priority&&FMath::Abs(P.X-D.CentreX)<=D.RX+Margin&&FMath::Abs(P.Y-D.CentreY)<=D.RY+Margin)
        {
            Zone=I;Priority=Weight;
        }
        if(bFlying||Hide)continue;
        FVector Centre(D.X,D.Y,D.Z+1.069);
        FVector Offset=Centre-Eye;
        if(Offset.SizeSquared2D()>5.45||FMath::Abs(Offset.Z)>1.42||Offset.GetSafeNormal().Dot(Look)<.632)continue;
        FCollisionQueryParams Params(SCENE_QUERY_STAT(Reader),false,V);
        Params.AddIgnoredActor(Pedestrians.Get());
        if(!GetWorld()->LineTraceTestByChannel(Eye*100.,Centre*100.,ECC_Visibility,Params))Nearby=I;
    }
    // The small double cross on the Holy Table can be examined in
    // place. Never put it in the physics prop library or the inventory.
    if(!Hide&&!bFlying&&Eye.X<33.62&&Eye.X>31.25&&FMath::Abs(Eye.Y)<1.98)
    {
        const FVector Offset=RelicFocus()*.01-Eye;
        if(Offset.SizeSquared()<6.51&&FMath::Abs(Offset.Z)<.85&&Look.Dot(Offset.GetSafeNormal())>.823)
        {
            FCollisionQueryParams Params(SCENE_QUERY_STAT(RelicView),false,V);
            Params.AddIgnoredActor(Pedestrians.Get());
            if(!GetWorld()->LineTraceTestByChannel(Eye*100.,RelicFocus(),ECC_Visibility,Params))
                Nearby=Relic;
        }
    }
    // Keep the corner map current even when a full-size title would
    // interrupt the walk. Only a sustained arrival can earn a chime.
    if(PendingArea!=Zone)
    {
        AreaDwell=0.f;
        PendingArea=Zone;
        bEntryChecked=false;
    }
    AreaDwell+=FMath::Min(Dt,.125f);
    if(Zone!=Area&&(Area==INDEX_NONE||bFlying||AreaDwell>.24f))
    {
        Area=Zone;
    }
    if(!bEntryChecked&&AreaDwell>=1.45f&&Zone==Area)
    {
        bEntryChecked=true;
        if(IsGroveReview())
        {
            if(Zone==BurialGrove)bSawGroveArea=true;
            if(Zone==UnderGrove)bSawCryptArea=true;
        }
    }
    // A frame obscured by a conversation, the photo tools or a modal
    // screen cannot spend a discovery. AreaRun also has a silent CPU test.
    const bool Surface=bTitleSurface||(bInspect&&CheckTitles&&(!bPreviewUI||GUsingNullRHI));
    bTitleSurface=false;
    if(!Surface||Hide||bFilm||bFlying||bInBackground||bFreeze||V->bFocus||
       ArrivalFade>0.f||NoticeSeconds>0.f||(bInspect&&(!CheckTitles||(!bApproach&&Leg==0))))
    {
        Titles.Hide();
        return;
    }
    const auto* Region=Districts::Current(P,bFirstHill);
    const int32 Index=Region?int32(Region-RegiaAtlas::Labels):INDEX_NONE;
    const TCHAR* Key=DiscoveryKey(Zone);
    Titles.Step(Index,Key?Zone:INDEX_NONE,Key&&SeenLandmarks.Contains(Key),Dt);
    if(bInspect&&Titles.NewDistrict&&Region)
        DiscoveryAudit+=FString::Printf(TEXT("district.%s=%.4f\n"),ANSI_TO_TCHAR(Region->Id),Time);
    if(Titles.NewLandmark)
    {
        SeenLandmarks.Add(Key);
        SaveDiscoveries();
        Acoustics->DiscoverPlace();
        if(bInspect)
            DiscoveryAudit+=FString::Printf(TEXT("area.%d=%.4f\nlandmark.%s=%.4f\n"),Zone,Time,Key,Time);
    }
}
bool ADistrictMode::UsePlaque(AVisitor* V,bool Open,bool Close,bool Pad)
{
    if(Reading>=0)
    {
        if(Open||Close){Reading=INDEX_NONE;bSkipMouse=true;Titles.Hide();}
        return true;
    }
    if(!Open||Nearby<0||bSignsHidden||Trade.bInReach||Trade.Active())return false;
    V->GetCharacterMovement()->StopMovementImmediately();
    V->bFocus=false;V->Sight->SetFieldOfView(Preferences.Get(RegiaGuide::Lens));
    Trade.bPad=Pad;
    Reading=Nearby;
    NoticeSeconds=Intro=0.f;
    return true;
}
bool ADistrictMode::PlaqueInput(AVisitor* V,APlayerController* PC)
{
    if(Reading<0&&Nearby<0)return false;
    auto Press=[PC](FKey Key){return PC->WasInputKeyJustPressed(Key);};
    const bool Pad=Press(EKeys::Gamepad_FaceButton_Bottom);
    if(Reading>=0)
    {
        if(Press(EKeys::P)){bPortuguese=!bPortuguese;SavePreferences();}
        if(Press(EKeys::Tab)){Reading=INDEX_NONE;bPhotograph=true;bSkipMouse=true;return true;}
    }
    return UsePlaque(V,Pad||Press(EKeys::E),Press(EKeys::Escape)||Press(EKeys::Gamepad_FaceButton_Right),Pad);
}
void ADistrictHUD::DrawLocation(ADistrictMode* Mode)
{
    using namespace RegiaGuide;
    if(Mode->bHelp||Mode->Trade.Active()||!PlayerOwner)return;
    const auto* Pawn=Cast<AVisitor>(PlayerOwner->GetPawn());
    if(!Pawn||Pawn->bFocus)return;
    const float W=Canvas->SizeX,H=Canvas->SizeY;
    const float A=FMath::Min(W/1500.f,H/1080.f);
    const bool PT=Mode->bPortuguese;
    const float Centre=W*.5f;
    const bool Iron=RegiaInterface::IronActive();
    const FLinearColor Brass=Iron?RegiaYardUI::Gold:FLinearColor(.851f,.581f,.272f);
    const FLinearColor Dark=Iron?RegiaYardUI::Fade(RegiaYardUI::Ink,.923f):FLinearColor(.005f,.016f,.02f,.913f);
    if(Mode->Reading>=0&&Mode->Reading<SitesCount)
    {
        const float K=FMath::Min(W/1140.f,H/997.f);
        const int32 Index=Mode->Reading;
        if(RegiaInterface::IronActive()&&GEngine&&GEngine->GetMediumFont())
        {
            Street::Inscription(*this,*Canvas,Index,PT,Mode->Trade.bPad);
            return;
        }
        DrawRect(FLinearColor(.002f,.008f,.011f,.398f),0,0,W,H);
        DrawTexture(Papers[PT?ReadPT:ReadEN],Centre-512*K,H*.495f-222*K,1024*K,444*K,
            (Index%Columns)/float(Columns),(Index/Columns)/float(Rows),1.f/Columns,1.f/Rows);
        return;
    }
    if(Mode->bInspect&&Mode->bSignsHidden)return;
    if(Mode->CryptHome&&!Mode->bFlying&&!Mode->bSignsHidden&&
        DrawDaphneInset(*this,*Canvas,*Mode->CryptHome,*Pawn,float(PlayerOwner->GetControlRotation().Yaw),PT))return;
    const bool Hill=Mode->IsFirstHill();
    if(Mode->Area<0||Mode->Area>=(Hill?Extra+RegiaAtlas::PlaceCount:Regions))return;
    auto Title=[&](int32 Slot,float Mid,float Top,float K,float Alpha)
    {
        if(Slot>=Extra&&Slot<Extra+RegiaAtlas::PlaceCount)
        {
            Districts::Caption(*this,*Canvas,RegiaAtlas::Places[Slot-Extra].Name(PT),
                Mid,Top+59*K,K,77,895,Alpha);
            return;
        }
        const int32 Key=PT?PlacePT:PlaceEN;
        const int32 TitleRows=Papers[Key]->GetSizeY()/120;
        const int32 TitleColumns=Hill?2:1;
        if(TitleRows<=0||Slot>=TitleRows*TitleColumns)return;
        const float TitleU=(Slot/TitleRows)/float(TitleColumns);
        const float V=(Slot%TitleRows)/float(TitleRows);
        for(int32 I=2;I>=0;--I)
        {
            const FLinearColor Tint=I==0?FLinearColor(1,1,1,Alpha):FLinearColor(.002f,.006f,.009f,.84f*Alpha);
            DrawTexture(Papers[Key],Mid-512*K+I*A,Top+I*2*A,1024*K,120*K,TitleU,V,1.f/TitleColumns,1.f/TitleRows,Tint);
        }
    };
    // Retain the mini-map while either title is fading. A simultaneous
    // district and landmark arrival uses two independent lines.
    Mode->bTitleSurface=true;
    const auto& Cue=Mode->Titles;
    const float DistrictFade=FVisitorTitles::Opacity(Cue.DistrictAge);
    if(!Mode->bFlying&&DistrictFade>.001f&&Cue.District>=0)
    {
        const auto& D=RegiaAtlas::Labels[Cue.District];
        const float Top=H*.185f;
        DrawTexture(Papers[AreaShade],Centre-530*A,Top-116*A,1060*A,232*A,0,0,1,1,
                    FLinearColor(.003f,.008f,.012f,DistrictFade*.70f));
        Districts::Banner(*this,*Canvas,D.Name(PT),D.Colour,Centre,Top,A,DistrictFade);
    }
    const float Fade=FVisitorTitles::Opacity(Cue.LandmarkAge);
    if(!Mode->bFlying&&Fade>.001f&&Cue.Landmark>=0)
    {
        const float Top=H*.312f;
        const float K=.903f*A;
        DrawTexture(Papers[AreaShade],Centre-684*K,Top-87*K,1368*K,292*K,0,0,1,1,
            FLinearColor(.003f,.008f,.012f,Fade*.57f));
        Title(Cue.Landmark,Centre,Top,K,Fade);
        if(Iron)DrawRect(RegiaYardUI::Fade(RegiaYardUI::Mist,Fade*.65f),Centre-111*K,Top+107*K,222*K,FMath::Max(1.f,1.3f*A));
        else for(float Side:{-1.f,1.f})
        {
            DrawLine(Centre+Side*16*K,Top+108*K,Centre+Side*138*K,Top+108*K,FLinearColor(.85f,.54f,.229f,Fade),1.52f*A);
            for(float Y:{-1.f,1.f})DrawLine(Centre,Top+(108+7*Y)*K,Centre+Side*7*K,Top+108*K,FLinearColor(.973f,.681f,.289f,Fade),1.8f*A);
        }
    }
    // The grove crypt uses a separate plan. Surface routes would point
    // through its walls. The chapter crypt has its own map in ChapterMap.
    const bool Below=Mode->Area==UnderGrove;
    const bool UnderAbbey=Hill&&(Mode->Area==GardenCistern||Mode->Area==Undercroft)&&
        AbbeyPlans.Num()==3&&AbbeyPlans[2];
    const auto Goal=Mode->Chapter&&!Mode->bFlying&&!Below&&!UnderAbbey?StoryGuide::Resolve(*Mode):FStoryGoal{};
    const bool Track=Goal.Spatial&&!Goal.Title.IsEmpty();
    const auto P=Mode->ReviewPosition(Pawn)*.01;
    auto Local=[Hill](double Px,double Py)
    {
        return Hill?ProjectHill(Px,Py,true):FVector2D(MapX+PixelsPerMetre*Px,MapY+PixelsPerMetre*Py);
    };
    const auto MapPoint=UnderAbbey?AbbeySheet(P.X,P.Y):Local(P.X,P.Y);
    const float U=float(MapPoint.X),V=float(MapPoint.Y);
    const float ChartWidth=UnderAbbey?AbbeySheetSide:2048.f;
    const float ChartHeight=Hill?ChartWidth:1152.f;
    const float Span=UnderAbbey?42.f*AbbeySheetScale:58.43f*(Hill?HillLocalScale:PixelsPerMetre),Side=202*A,Mid=W-173*A,Top=84*A;
    const float X=Mid-Side*.5f,R=Side/Span;
    const float Left=FMath::Clamp(U-.5f*Span,0.f,ChartWidth-Span);
    const float Upper=FMath::Clamp(V-.5f*Span,0.f,ChartHeight-Span);
    DrawRect(Dark,Mid-154*A,26*A,308*A,51*A);
    const auto* Region=Below||UnderAbbey?nullptr:Districts::Current(P,Hill);
    if(Region)
    {
        Districts::DrawName(*this,*Canvas,*Region,PT,Mid,A);
        // Ignore the old broad street captions, including the blanket
        // First Hill title. Keep local landmarks, workplaces and the abbey.
        const bool Specific=Mode->Area<SitesCount||Mode->Area==Gardens||Mode->Area==Landing||
            Mode->Area==BurialGrove||(Hill&&Mode->Area>=Regions&&Mode->Area!=Regions+5);
        if(Specific)
        {
            DrawRect(Dark,Mid-154*A,293*A,308*A,48*A);
            Title(Mode->Area,Mid,293*A,.318f*A,1.f);
        }
    }
    else Title(Mode->Area,Mid,26*A,.346f*A,1.f);
    DrawRect(Dark,X-6*A,Top-6*A,Side+12*A,Side+12*A);
    DrawRect(Iron?RegiaYardUI::Edge:Brass,X-1.4f*A,Top-1.4f*A,Side+2.8f*A,Side+2.8f*A);
    if(Below)DrawTexture(Papers[CryptPlan],X,Top,Side,Side,0,0,1,1);
    else DrawTexture(UnderAbbey?AbbeyPlans[2].Get():Papers[Overview].Get(),X,Top,Side,Side,
                     Left/ChartWidth,Upper/ChartHeight,Span/ChartWidth,Span/ChartHeight,FLinearColor(.863f,.901f,.878f,.96f));
    if(Hill&&Mode->Ride&&!Mode->bFlying&&!Below&&!UnderAbbey)
        WayHome(*this,*Mode->Ride,P*100.,X,Top,R,A,true,Left,Upper,Span);
    for(int32 I=0;!Below&&!UnderAbbey&&I<SitesCount;I++)
    {
        const auto& D=Sites[I];
        const auto Pin=Local(D.X,D.Y);
        const float Dx=float(Pin.X)-Left,Dy=float(Pin.Y)-Upper;
        if(Dx<8||Dy<8||Dx>Span-8||Dy>Span-8)continue;
        const float Px=X+Dx*R,Py=Top+Dy*R;
        const float Q=I==Mode->Area?7.6f:6.f;
        for(float Sign:{-1.f,1.f})for(float Corner:{-1.f,1.f})
        {
            DrawLine(Px+Q*Sign*A,Py,Px,Py+Q*Corner*A,Dark,A*4.46f);
            DrawLine(Px+Q*Sign*A,Py,Px,Py+Q*Corner*A,Brass,2.f*A);
        }
        DrawRect(Dark,Px-2*A,Py-2*A,4*A,4*A);
    }
    const float CX=Below?X+(float(P.X)-CryptX)*Side/CryptSpan:X+(U-Left)*R;
    const float CY=Below?Top+(float(P.Y)-CryptY)*Side/CryptSpan:Top+(V-Upper)*R;
    if(Track&&A>0)
    {
        const FVector2D Player((CX-X)/A,(CY-Top)/A);
        // Both endpoints need the local chart's scale and north rotation.
        const auto Target=Local(Goal.Target.X*.01,Goal.Target.Y*.01);
        QuestMap::Bearing(*this,*Canvas,Goal,Player,(Target-MapPoint)*(R/A),X,Top,A);
    }
    const float Radius=(Below||UnderAbbey?14.f:23.f)*A;
    if(CX>=X&&CX<=X+Side&&CY>=Top&&CY<=Top+Side)
        DrawTexture(Papers[Here],CX-Radius,CY-Radius,2*Radius,2*Radius,0,0,1,1,FLinearColor::White,
            BLEND_Translucent,1.f,false,float(Mode->bFlying?Mode->FlyFacing.Yaw:PlayerOwner->GetControlRotation().Yaw)
                +(Hill&&!Below?33.5f:0.f),FVector2D(.5,.5));
    const float NorthX=X+21*A,NorthY=Top+32*A;
    DrawRect(Dark,X,Top,43*A,53*A);
    for(float S:{-1.f,1.f})
    {
        if(Hill&&!Below)DrawLine(NorthX,NorthY-9*A,NorthX+S*7*A,NorthY+11*A,Brass,A*2.03f);
        else DrawLine(NorthX-7*A,NorthY-9*A,NorthX+(8+S*6)*A,NorthY+(10-S*4)*A,Brass,A*2.03f);
    }
    if(auto* Font=GEngine->GetMediumFont())DrawText(TEXT("N"),Brass,X+9*A,Top+3*A,Font,1.46f*A);
}

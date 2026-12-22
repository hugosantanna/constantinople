#include "ChapterMap.h"
#include "ChapterRun.h"
#include "ChapterStory.h"
#include "DistrictMode.h"
#include "StoryGuide.h"
#include "StoryHUD.h"
#include "ValleyHomes.h"
#include "YardMenuArt.h"
#include "Folio.h"

namespace ChapterMap
{
bool Target(const FChapterRun& Run,const FVector& Local,FVector& To,int32& Tag)
{
    const auto& S=Run.State;
    Tag=INDEX_NONE;
    if(Run.Outside){To=Gate;return S.Step<8;}
    if(Run.Fighting||Run.Talk||Run.Failed)return false;
    if((Run.SideVisit||S.TracksSide)&&!S.SideDone&&S.Step>=3)
    {
        double Nearest=MAX_dbl;
        for(int32 I=0;I<UE_ARRAY_COUNT(Tags);++I)
        {
            if((S.Rescued&(1<<I))!=0)continue;
            const double Distance=FVector::DistSquared2D(Local,Tags[I]);
            if(Distance<Nearest){Nearest=Distance;Tag=I;To=Tags[I];}
        }
        if(Tag!=INDEX_NONE)return true;
    }
    if(Run.SideVisit)return false;
    if(S.Step==3){To=Seal;return true;}
    if(S.Step==5){To=Bell;return true;}
    return false;
}

namespace
{
using namespace RegiaYardUI;

// A local floor plan, with +X to the right and +Y down, as on the street
// map. Keep the passage and clues tied to the same centimetres as movement.
struct FPlan final : FPaint
{
    const ADistrictMode& Mode;
    const FChapterRun& Run;
    const FChapterState& S;
    const bool PT,Pad,Tall;
    const float W,H;
    const FVector Local;
    const float Width,Depth,CX,CY,Ratio;
    const bool Dark=Folio::Iron();
    const FTint Sea=Dark?Ink:Pigment(0x0c2023),Stone=Dark?Mix(Slate,Edge,.26f):Pigment(0x274345);
    const FTint Bone=Dark?Mist:Pigment(0xdcc99f),Blue=Dark?Azure:Pigment(0xa6d9f9);
    int32 Tag=INDEX_NONE;
    FVector To=FVector::ZeroVector;
    bool Mark=false;

    FPlan(AHUD& Owner,UCanvas& Canvas,const ADistrictMode& District,bool Portrait,float Wide,float High,float K):
        FPaint(Owner,Canvas,K,(Canvas.SizeX-Wide*K)*.5f,(Canvas.SizeY-High*K)*.5f),
        Mode(District),Run(*Mode.Chapter),S(Run.State),PT(Mode.bPortuguese),Pad(Run.Pad),Tall(Portrait),
        W(Wide),H(High),Local(Mode.Yard->Fighters[0].Feet-Run.Centre),Width(800),Depth(510),
        CX(454),CY(392),Ratio(Run.Outside?.165f:.38f)
    {
        UseGuideType();
        FineLines=true;
        Mark=Target(Run,Local,To,Tag);
    }

    FString L(const TCHAR* EN,const TCHAR* BR)const {return PT?BR:EN;}
    FPoint Place(FVector P)const
    {
        return FPoint(CX+(P.X+(Run.Outside?225.:0.))*Ratio,CY+P.Y*Ratio);
    }
    void Wall(FVector A,FVector B,float T)
    {
        const auto U=Place(A),V=Place(B);
        Line(U.X,U.Y,V.X,V.Y,Bone,T);
    }
    void Approach()
    {
        const auto Start=Place(FVector(RoadStart,-RoadHalf,0)),Finish=Place(FVector(RoadEnd,RoadHalf,0));
        const float Span=Finish.X-Start.X;
        Gradient(Start.X,Start.Y,Span,Finish.Y-Start.Y,Stone,Fade(Stone,.48f),true);
        for(float Side:{-1.f,1.f})
        {
            Wall(FVector(RoadStart,Side*RoadHalf,0),FVector(RoadEnd,Side*RoadHalf,0),2.f);
            for(float Along:{-1450.f,375.f})
            {
                const auto Site=Place(FVector(Along,Side*980.f,0));
                Plate(Site.X-49,Site.Y-37,98,74,Fade(Bone,.7f),Stone,4);
                Line(Site.X-49,Site.Y,Site.X+49,Site.Y,Brass,2);
                for(float Sign:{-1.f,1.f})
                    Line(Site.X+Sign*49,Site.Y-37,Site.X+Sign*17,Site.Y,Brass);
                const auto Front=Site.Y-Side*38;
                Line(Site.X-9,Front,Site.X+9,Front,Sea,4);
                Line(Site.X,Front,Site.X,Site.Y-Side*58,Gold,1.5f);
            }
        }
        const auto Door=Place(Gate);
        Rect(Door.X-6,CY-71,62,142,Stone);
        Arc(Door.X+56,CY,37,-90,90,Bone,2);
        Line(Door.X-6,CY-71,Door.X+56,CY-71,Bone,3);
        Line(Door.X-6,CY+71,Door.X+56,CY+71,Bone,3);
        Line(Door.X-6,CY-71,Door.X-6,CY-27,Bone,3);
        Line(Door.X-6,CY+27,Door.X-6,CY+71,Bone,3);
        if(Dark)Diamond(Door.X+32,CY,9,Gold,1.4f);
        else Star(Door.X+32,CY,15,Gold);
        End(L(TEXT("Saint Thekla’s"),TEXT("Santa Tecla")),CX+Width*.5f-24,CY-103,20,Gold,169);
        const bool Shut=Run.Homes&&Run.Homes->Shut();
        Mid(Shut?L(TEXT("Shutters closed"),TEXT("Janelas fechadas")):
                 L(TEXT("Households"),TEXT("Moradias")),CX-42,CY-158,19,Mist,154);
    }
    void Room()
    {
        auto A=Place(FVector(West,-Half,0)),B=Place(FVector(East,Half,0));
        Plate(A.X-8,A.Y-8,B.X-A.X+16,B.Y-A.Y+16,Brass,Ink,11,2);
        Plate(A.X,A.Y,B.X-A.X,B.Y-A.Y,Fade(Bone,.78f),Stone,7);
        for(float Sign:{-1.f,1.f})
        {
            for(int32 I=-2;I<=2;++I)
            {
                auto P=Place(FVector(I*280.,Sign*252.,0));
                Rect(P.X-11,P.Y-11,22,22,Sea);
                Disk(P.X,P.Y,9,Stone,Bone,10);
            }
        }
        for(int32 I=0;I<6;++I)Rect(A.X-27+5*I,CY-36,3,72,Brass);
        if(!Run.Under)return;
        // Only show the objective once it is known. Recovered burial tags
        // stay marked, without disclosing later evidence or either ending.
        for(int32 I=0;I<UE_ARRAY_COUNT(Tags);++I)
        {
            const bool Found=(S.Rescued&(1<<I))!=0;
            const auto P=Place(Tags[I]);
            const float DY=Tags[I].Y>0?53.f:-53.f;
            Plate(P.X-46,P.Y-16,92,32,Found?Up:Blue,Sea,4);
            if(I!=Tag)
            {
                if(Found)
                {
                    Line(P.X-10,P.Y,P.X-2,P.Y+7,Up,3);
                    Line(P.X-2,P.Y+7,P.X+11,P.Y-7,Up,3);
                }
                else Diamond(P.X,P.Y,7,Blue,2);
            }
            Mid(ChapterStory::NameTag(I,PT),P.X,P.Y+DY,18,Found?Up:Blue,150);
        }
        if(!Run.SideVisit&&Tag>=0&&(S.Step==3||S.Step==5))
        {
            const auto Main=Place(S.Step==3?Seal:Bell);
            Diamond(Main.X,Main.Y,10,Gold,2);
        }
    }
    void Route()
    {
        // A single read-only objective. The tracker can change during a
        // visit, so read the actual target chosen by gameplay on each draw.
        const float X=Tall?52.f:914.f,Y=Tall?684.f:169.f,Span=Tall?394.f:330.f;
        const bool Side=Tag>=0||Run.SideVisit;
        const bool Done=Side?S.SideDone:S.Step>=8;
        const auto Tone=Side?Blue:Gold;
        if(Tall)Rect(X,Y-32,W-2*X,1,Edge);
        else Rect(X-31,Y-22,1,477,Fade(Edge,.72f));
        Label(Side?L(TEXT("OPTIONAL"),TEXT("OPCIONAL")):L(TEXT("MAIN QUEST"),TEXT("MISSÃO PRINCIPAL")),
            X,Y,18,Tone,Span-97);
        if(Side)
        {
            const int32 TagsFound=(S.Rescued&1)+((S.Rescued>>1)&1)+((S.Rescued>>2)&1);
            End(FString::Printf(TEXT("%d / 3"),TagsFound),X+Span,Y,19,Done?Up:Mist,80);
        }
        Label(Side?ChapterStory::SideTitle(PT):ChapterStory::Title(S.Step,PT),X,Y+41,31,Ivory,Span);
        FString Objective=ChapterStory::Objective(S.Step,PT);
        if(Side)Objective=Done?L(TEXT("All three names are home. Return to the city."),
            TEXT("Os três nomes foram devolvidos. Volte à cidade.")):
            L(TEXT("Return each missing name to its shroud."),TEXT("Devolva cada nome à sua mortalha."));
        if(Run.Outside&&!Done)Objective=L(TEXT("Follow the lane to the church doors. Speak to the residents before dusk."),
            TEXT("Siga pela rua até a porta da igreja. Fale com os moradores antes do anoitecer."));
        Folio::TextBlock(*this,Objective,X,Y+72,Span,108,22,Ivory,0,false);

        const float U=Tall?491.f:X,V=Tall?Y:Y+196,Box=Tall?W-U-51:Span;
        if(Mark)
        {
            const FString Name=Run.Outside?L(TEXT("Church door"),TEXT("Porta da igreja")):
                Tag>=0?ChapterStory::NameTag(Tag,PT):S.Step==3?
                    L(TEXT("Broken seal"),TEXT("Selo partido")):L(TEXT("Bronze bell"),TEXT("Sino de bronze"));
            FString Distance=FString::Printf(TEXT("%.1f m"),FVector::Dist2D(Local,To)/100.);
            if(PT)Distance.ReplaceInline(TEXT("."),TEXT(","));
            Label(Name,U,V,24,Tone,Box-90);
            End(Distance,U+Box,V,22,Ivory,86);
        }
        else Label(Run.Fighting?L(TEXT("In combat"),TEXT("Em combate")):
            Done?L(TEXT("Complete"),TEXT("Concluída")):
            L(TEXT("No active marker"),TEXT("Sem marcador ativo")),U,V,22,Done?Up:Mist,Box);
        Rect(U,V+26,Box,1,Fade(Edge,.74f));
        Diamond(U+10,V+58,7,Gold,1.6f);
        Label(L(TEXT("Main objective"),TEXT("Objetivo principal")),U+34,V+58,21,Mist,Box-34);
        Diamond(U+10,V+94,7,Blue,1.6f);
        Label(Run.Under?ChapterStory::SideTitle(PT):L(TEXT("Optional objective"),TEXT("Objetivo opcional")),
            U+34,V+94,21,Mist,Box-34);
        Tri({U+22,V+130},{U+3,V+121},{U+3,V+139},Ivory);
        Label(L(TEXT("You and your facing"),TEXT("Você e sua direção")),U+34,V+130,21,Mist,Box-34);
    }

    void Legend()
    {
        if(Dark){Route();return;}
        const float X=Tall?69.f:896.f,Y=Tall?689.f:157.f;
        const float Span=Tall?W-138:W-X-62;
        const bool Side=Tag>=0;
        const bool Travel=Run.Outside;
        const auto Accent=Side?Blue:Gold;
        const float Pitch=Tall?0.f:202.f;
        const float Col=Tall?Span*.51f:0.f;
        const float Box=Tall?Span*.46f:Span;
        const FString Story=Side?ChapterStory::SideTitle(PT):ChapterStory::Title(S.Step,PT);
        Label(Side?L(TEXT("SIDE QUEST"),TEXT("MISSÃO SECUNDÁRIA")):L(TEXT("MAIN QUEST"),TEXT("MISSÃO PRINCIPAL")),
            X,Y,18,Accent,Box);
        Label(Story,X,Y+38,31,Ivory,Box);
        Rule(X,Y+67,Box);
        FString LineText=Side?ChapterStory::SideGoal(S.Rescued,PT):ChapterStory::Objective(S.Step,PT);
        if(Travel&&S.Step<8)LineText=L(TEXT("Follow the lane to the church doors. Speak to the residents before dusk."),
            TEXT("Siga pela rua até a porta da igreja. Fale com os moradores antes do anoitecer."));
        if(Run.SideVisit&&S.SideDone)LineText=L(TEXT("All three names are home. Return to the city."),
            TEXT("Os três nomes foram devolvidos. Volte à cidade."));
        Paragraph(LineText,X,Y+94,Box,22,Ivory,4);
        const float U=X+Col,V=Y+Pitch;
        if(Mark)
        {
            FString PlaceName=Travel?L(TEXT("Church door"),TEXT("Porta da igreja")):
                Side?ChapterStory::NameTag(Tag,PT):
                S.Step==3?L(TEXT("Broken seal"),TEXT("Selo partido")):L(TEXT("Bronze bell"),TEXT("Sino de bronze"));
            Label(PlaceName,U,V,23,Accent,Box-83);
            End(FString::Printf(TEXT("%.1f m"),FVector::Dist2D(Local,To)/100.),U+Box,V,21,Ivory,79);
        }
        else Label(Run.Fighting?L(TEXT("In combat"),TEXT("Em combate")):
            L(TEXT("No active marker"),TEXT("Sem marcador ativo")),U,V,22,Mist,Box);
        Rule(U,V+24,Box);
        Diamond(U+10,V+54,8,Gold,2);
        Label(L(TEXT("Main objective"),TEXT("Objetivo principal")),U+34,V+54,20,Mist,Box-34);
        Diamond(U+10,V+87,8,Blue,2);
        Label(Run.Under?ChapterStory::SideTitle(PT):
              L(TEXT("Optional objective"),TEXT("Objetivo opcional")),U+34,V+87,20,Mist,Box-34);
        Tri({U+23,V+120},{U+2,V+111},{U+2,V+129},Ivory);
        Label(L(TEXT("You and your facing"),TEXT("Você e sua direção")),U+34,V+120,20,Mist,Box-34);
        if(!Tall)
        {
            const float Length=Ratio*500.f;
            Line(U,V+179,U+Length,V+179,Brass,2);
            for(float N:{0.f,.5f,1.f})Line(U+Length*N,V+172,U+Length*N,V+183,Brass,2);
            Label(TEXT("5 m"),U+Length+11,V+179,19,Bone);
        }
    }
    void Paint()
    {
        Rect(-Left/Scale,-Top/Scale,Surface.SizeX/Scale,Surface.SizeY/Scale,Fade(Ink,.72f));
        if(Dark)
        {
            Folio::Stone(*this,20,18,W-40,H-36,.984f);
            // The apse extends past the road. Its western and eastern bounds
            // are independent of the label rail at either aspect ratio.
            Gradient(44,137,826,506,Fade(Ink,.56f),Fade(Ink,.91f));
            const float Length=Ratio*500.f;
            const float U=807.f-Length;
            Line(U,99,U+Length,99,Mist,1.6f);
            for(float N:{0.f,.5f,1.f})Line(U+Length*N,92,U+Length*N,104,Mist,1.6f);
            Label(TEXT("5 m"),816,99,19,Mist,53);
        }
        else Plate(20,18,W-40,H-36,Brass,Sea,15,1.5f);
        Label(L(TEXT("CHAPTER I    /    LOCAL MAP"),TEXT("CAPÍTULO I    /    MAPA LOCAL")),57,58,18,Gold);
        const auto Title=Run.Outside?L(TEXT("Upper Lykos Valley"),TEXT("Alto vale do Lico")):
            Run.Under?L(TEXT("Saint Thekla’s crypt"),TEXT("Cripta de Santa Tecla")):
                      L(TEXT("Saint Thekla’s nave"),TEXT("Nave de Santa Tecla"));
        Label(Title,56,99,37,Ivory,Dark?523:605);
        End(L(TEXT("P   Português"),TEXT("P   English")),W-57,Dark?57:82,19,Mist,184);
        if(!Dark)
        {
            Plate(CX-Width*.5f,CY-Depth*.5f,Width,Depth,Fade(Brass,.86f),Ink,8,1.2f);
            for(int32 I=-6;I<=6;++I)Line(CX+I*57,CY-245,CX+I*57,CY+245,Fade(Mist,.06f));
            for(int32 I=-4;I<=4;++I)Line(CX-389,CY+I*57,CX+389,CY+I*57,Fade(Mist,.06f));
        }
        if(Run.Outside)Approach();
        else Room();
        const auto Player=Place(Local);
        if(Mark)
        {
            const auto Point=Place(To);
            FStoryGoal Goal;
            Goal.Side=Tag>=0;
            const auto D=Point-Player;
            for(double I=26.;I+25.<D.Size();I+=15.)
            {
                const auto P=Player+D.GetSafeNormal()*I;
                Disk(P.X,P.Y,1.9f,Tag>=0?Blue:Gold,Tag>=0?Blue:Gold,8);
            }
            StoryHUD::Seal(*this,Goal,Point.X,Point.Y,44);
        }
        const double Angle=FMath::DegreesToRadians(Run.Fighting?Mode.Yard->View.Yaw:double(Run.FreeYaw));
        const FPoint Ahead(FMath::Cos(Angle),FMath::Sin(Angle)),Across(-Ahead.Y,Ahead.X);
        Disk(Player.X,Player.Y,16,Sea,Ink,22);
        Tri(Player+Ahead*18,Player-Ahead*10+Across*10,Player-Ahead*5,Ivory);
        Tri(Player+Ahead*18,Player-Ahead*5,Player-Ahead*10-Across*10,Mist);
        Legend();
        const float Y=H-65;
        if(Dark)Rect(48,Y-39,W-96,1,Fade(Edge,.68f));
        else FlowerRule(48,Y-39,W-96);
        Label((Pad?FString(TEXT("View  /  B")):FString(TEXT("M  /  Esc")))+L(TEXT("   Back"),TEXT("   Voltar")),57,Y,21,Gold,218);
        if(!Run.Fighting&&Run.Under&&!S.SideDone&&(S.Step==3||S.Step==5))
            End((Pad?FString(TEXT("X")):FString(TEXT("T")))+L(TEXT("   Track   ·   "),TEXT("   Seguir   ·   "))+
                (Tag>=0?ChapterStory::Title(S.Step,PT):ChapterStory::SideTitle(PT)),W-57,Y,22,Tag>=0?Gold:Blue,W-350);
        else
            End(L(TEXT("Illustrated plan   ·   Distances in metres"),TEXT("Planta ilustrada   ·   Distâncias em metros")),
                W-57,Y,19,Mist,W-350);
        Flush();
    }
};
}

void Draw(AHUD& H,UCanvas& C,const ADistrictMode& Mode)
{
    if(!Mode.Chapter||!Mode.Yard||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||C.SizeX<2||C.SizeY<2)return;
    const bool Portrait=C.SizeX<C.SizeY*1.19;
    const float Wide=Portrait?908.f:1300.f,High=Portrait?982.f:780.f;
    const float K=FMath::Min(C.SizeX/Wide,C.SizeY/High);
    FPlan(H,C,Mode,Portrait,Wide,High,K).Paint();
}
}

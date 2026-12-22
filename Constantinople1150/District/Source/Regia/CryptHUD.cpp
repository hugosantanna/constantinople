#include "CryptHUD.h"
#include "ChapterState.h"
#include "ChapterStory.h"
#include "YardMenuArt.h"
#include "IronSpeech.inl"
#include "GameFramework/PlayerController.h"

namespace RegiaCryptUI
{
using namespace RegiaYardUI;

struct FScene final : FPaint
{
    const FTint Night=PanelTint(0x070e18,Ink);
    const FTint Enamel=PanelTint(0x172a40,Slate);
    const FTint Thread=PanelTint(0x82c9ee,Azure);
    const FTint Silk=PanelTint(0xc9d9e6,Mist);

    using FRegion=TFunctionRef<void(int32,float,float,float,float)>;
    const FChapterState& State;
    const bool PT,Pad,InYard;
    const float W,H,Centre;
    FRegion Region;

    FScene(AHUD& Owner,UCanvas& Canvas,const FChapterState& Chapter,bool Portuguese,
           bool Controller,bool Counted,float K,FRegion Map):
        FPaint(Owner,Canvas,K,0,0),State(Chapter),PT(Portuguese),Pad(Controller),InYard(Counted),
        W(Canvas.SizeX/K),H(Canvas.SizeY/K),Centre(W*.5f),Region(Map)
    {
        UseGuideType();
        FineLines=true;
    }

    // Measure once per line with the actual face. Favour a full sentence
    // when a stop falls near the natural break in a centred subtitle.
    TArray<FString> Wrap(FString Text,float Width,float Size,int32 Limit)const
    {
        TArray<FString> Rows;
        while(Rows.Num()+1<Limit)
        {
            const int32 Count=FMath::Min(Limit-Rows.Num(),FMath::CeilToInt(Measure(Text,Size)/Width));
            if(Count<2)break;
            const float Ideal=float(Text.Len())/Count;
            float Best=float(Text.Len());
            int32 At=INDEX_NONE;
            for(int32 I=1;I<Text.Len();++I)
            {
                if(Text[I]!=' ')continue;
                const TCHAR Last=Text[I-1];
                const bool Stop=Last=='.'||Last=='!'||Last=='?';
                const float Rank=FMath::Abs(I-Ideal)-Ideal*(Stop?.38f:Last==','?.23f:0.f);
                if(Rank<Best){At=I;Best=Rank;}
            }
            if(At==INDEX_NONE)break;
            // A natural sentence break can be wider than the whole subtitle.
            // Back up by whole words before fitting the glyphs on the canvas.
            if(Folio::Iron())
                while(Measure(Text.Left(At),Size)>Width)
                {
                    int32 Previous=At-1;
                    while(Previous>0&&Text[Previous]!=' ')--Previous;
                    if(!Previous)break;
                    At=Previous;
                }
            Rows.Add(Text.Left(At));
            Text=Text.Mid(At+1);
            Text.TrimStartInline();
        }
        Rows.Add(MoveTemp(Text));
        return Rows;
    }

    // A cast bell on a loop of the blue linen thread from the quay.
    void Bell(float X,float Y,float Diameter)
    {
        FMark M(*this,X,Y,Diameter);
        M.Dot(50,52,49,Enamel,Fade(Enamel,0),24);
        M.Arc(50,20,10,150,390,Thread,4,16);
        M.Dot(50,77,9,Light,Brass,14);
        M.Dot(50,46,22,Light,Brass,20);
        M.Q(28,44,50,39,50,72,23,62,Gold,Honey);
        M.Q(50,39,72,44,77,62,50,72,Honey,Brass);
        M.Q(23,62,77,62,87,73,13,73,Gold,Brass);
        M.L(13,74,87,74,Light,3);
        M.L(31,42,27,59,Light,3);
        M.Q(25,52,75,52,76,58,24,58,Enamel,Slate);
        M.L(26,55,74,55,Thread,2.4f);
        M.Jewel(50,54,7,Enamel);
        M.Jewel(50,54,4,Light);
    }

    void Key(float X,float Y,float Width,const FString& Name,FTint Color,FTint Fill)
    {
        Cut(X,Y-15,Width,30,Color,Fade(Color,.8f),5);
        Cut(X+1.4f,Y-13.6f,Width-2.8f,27.2f,Fill,Fill,4);
        Mid(Name,X+Width*.5f,Y,18,Color,Width-6);
    }

    bool Over(float X,float Y,float Width,float Height)const
    {
        if(Pad)return false;
        const auto* PC=Hud.GetOwningPlayerController();
        float U=0,V=0;
        return PC&&PC->bShowMouseCursor&&PC->GetMousePosition(U,V)&&
            U>=X*Scale&&U<(X+Width)*Scale&&V>=Y*Scale&&V<(Y+Height)*Scale;
    }

    void IronGoal(const FString& Title,const FString& Goal,bool Side,int32 Kills,int32 Total)
    {
        const float X=24,Y=InYard?113.f:22.f,Max=InYard?338.f:397.f,Size=InYard?20.f:22.f;
        const auto Rows=Wrap(Goal,Max-12,Size,3);
        const float Lead=InYard?37.f:44.f,Pitch=Size+4;
        const float Height=Lead+Rows.Num()*Pitch+(InYard?0.f:28.f);
        float Span=FMath::Min(Max,Measure(Title,InYard?24.f:30.f)+(InYard?78.f:0.f));
        for(const auto& Row:Rows)Span=FMath::Max(Span,Measure(Row,Size));
        Span=FMath::Clamp(Span,216.f,Max);
        IronSpeech::Tracker(*this,X,Y,Span,Height);
        Label(Title,X,Y+17,InYard?24:30,Side?Thread:Gold,Span-(InYard?78.f:0.f));
        if(InYard)
            End(FString::Printf(TEXT("%d / %d"),FMath::Min(Kills,Total),Total),X+Span,Y+17,21,Light,72);
        for(int32 I=0;I<Rows.Num();++I)
            Label(Rows[I],X,Y+Lead+(I+.5f)*Pitch,Size,Ivory,Span);
        if(!InYard)
            Label(FString(Pad?TEXT("View"):TEXT("M"))+(PT?TEXT("   Mapa local"):TEXT("   Local map")),
                X,Y+Height-10,19,Silk,Span);
    }

    void IronAction(float X,float Y,float Width,const FString& Action)
    {
        const float Cap=Pad?34.f:61.f;
        const float Words=FMath::Min(Measure(Action,22),Width-Cap-38);
        const float Start=X+.5f*(Width-Cap-10-Words);
        Region(0,X,Y,Width,54);
        const auto Color=Folio::Button(*this,X,Y,Width,54,Over(X,Y,Width,54),true,true);
        Folio::Border(*this,Start,Y+13,Cap,28,Fade(Color,.6f));
        Mid(Pad?TEXT("A"):TEXT("Enter"),Start+.5f*Cap,Y+27,18,Color,Cap-6);
        Label(Action,Start+Cap+10,Y+27,22,Color,Words);
    }

    void IronChoice(int32 Id,bool Selected,float X,float Y,float Width)
    {
        constexpr float Height=111;
        // Hover is intentionally visual. Only an explicit selection changes
        // the token's destination, even on the way to the confirm button.
        Region(Id,X,Y,Width,Height);
        const bool Hover=Over(X,Y,Width,Height);
        Rect(X,Y,Width,Height,Fade(Slate,.78f));
        const auto Accent=Folio::Row(*this,X,Y,Width,Height,Selected,Hover);
        if(Pad)DPad(*this,Id==1?0:2,X+28,Y+27,Accent,24);
        else Mid(FString::FromInt(Id),X+28,Y+27,21,Accent,28);
        if(Selected)IronSpeech::Next(*this,X+Width-19,Y+27,Light);
        const float U=X+51,Span=Width-86;
        Label(ChapterStory::Ending(Id,PT),U,Y+27,25,Selected?Light:Ivory,Span);
        const FString Cost=ChapterStory::Consequence(Id,PT);
        const int32 At=Cost.Find(TEXT(". "));
        if(At==INDEX_NONE)Folio::TextBlock(*this,Cost,U,Y+44,Span,58,21,Silk);
        else
        {
            Label(Cost.Left(At+1),U,Y+62,21,Selected?Ivory:Silk,Span);
            Label(Cost.Mid(At+2),U,Y+87,21,Selected?Ivory:Silk,Span);
        }
    }

    void IronTalk(const FString& Body,const FString& Reveal,int32 Focus)
    {
        const bool Verdict=State.Step==7;
        const float Width=FMath::Min(1034.f,W-96),X=Centre-.5f*Width,U=X+28,Span=Width-56;
        const auto Rows=Wrap(Body,Span-91,25,4);
        const float Height=73+Rows.Num()*30+(Verdict?132.f:Reveal.IsEmpty()?0.f:62.f)+89;
        const float Y=H-30-Height;
        IronSpeech::Dialogue(*this,X,Y,Width,Height);
        IronSpeech::Voice(*this,ChapterStory::Voice(State.Step,PT),FString(),U,Y+35,Span*.42f);
        FString Stage=ChapterStory::Heading(PT)+TEXT("    ·    ")+ChapterStory::Title(State.Step,PT);
        if(State.Step==8)Stage+=PT?TEXT("    ·    Epílogo"):TEXT("    ·    Epilogue");
        End(Stage,U+Span,Y+37,20,Silk,Span*.55f);
        for(int32 I=0;I<Rows.Num();++I)Label(Rows[I],U,Y+80+30*I,25,Ivory,Span);
        const float ActionY=Y+Height-75;
        if(Verdict)
        {
            const float Slot=(Span-18)*.5f;
            IronChoice(1,Focus!=2,U,ActionY-130,Slot);
            IronChoice(2,Focus==2,U+Slot+18,ActionY-130,Slot);
        }
        else if(!Reveal.IsEmpty())
            Label(Reveal,U,ActionY-42,35,Light,Span);
        Label(Pad?(PT?TEXT("B   Voltar à rua"):TEXT("B   Return to the street")):
                  (PT?TEXT("Esc   Pausar"):TEXT("Esc   Pause")),U,ActionY+27,20,Silk,258);
        if(!State.Writable)
            End(PT?TEXT("O progresso não será salvo"):TEXT("Progress won't be saved"),
                U+Span-366,ActionY+27,20,Down,Span-640);
        IronAction(U+Span-336,ActionY,336,Verdict?
            FString(PT?TEXT("Confirmar escolha"):TEXT("Confirm choice")):ChapterStory::Action(State.Step,PT));
    }

    void IronFallen()
    {
        const float Width=562,X=Centre-.5f*Width,Y=H-292;
        IronSpeech::Dialogue(*this,X,Y,Width,236);
        Mid(PT?TEXT("Você caiu"):TEXT("You fell"),Centre,Y+41,42,Ivory,Width-48);
        Mid(ChapterStory::Title(State.Step,PT),Centre,Y+85,22,Gold,Width-48);
        IronAction(Centre-147,Y+115,294,PT?TEXT("Reiniciar luta"):TEXT("Restart fight"));
        Mid(PT?TEXT("B   Voltar à rua"):TEXT("B   Return to the street"),Centre,Y+204,20,Mist,Width-48);
    }

    void Tracker(int32 Kills,int32 Total,const FString& Prompt,bool CanUse,bool Outside)
    {
        const bool Side=State.TracksSide&&!State.SideDone&&!InYard&&!Outside;
        FString Title,Goal;
        if(Outside)
        {
            Title=PT?TEXT("Alto vale do Lico"):TEXT("Upper Lykos Valley");
            Goal=PT?TEXT("Chegue à porta da igreja. "):TEXT("Reach the church door. ");
            Goal+=Pad?TEXT("Y"):TEXT("T");
            Goal+=PT?TEXT(" para esperar anoitecer ou amanhecer."):TEXT(" to wait for dusk or dawn.");
        }
        else
        {
            Title=Side?ChapterStory::SideTitle(PT):ChapterStory::Title(State.Step,PT);
            Goal=Side?ChapterStory::SideGoal(State.Rescued,PT):ChapterStory::Objective(State.Step,PT);
        }
        if(Folio::Iron())
        {
            if(!Goal.IsEmpty()||InYard)IronGoal(Title,Goal,Side,Kills,Total);
        }
        else if(!Goal.IsEmpty()||InYard)
        {
            // In a fight, stay below the Yard heading and to the left of
            // the round banner, even on its narrowest 1410-unit canvas.
            const float X=InYard?21.f:30.f,Y=InYard?126.f:30.f;
            const float MaxWidth=InYard?311.f:378.f,Size=InYard?19.f:21.f;
            const auto Rows=Wrap(Goal,MaxWidth-Size,Size,3);
            float Span=MaxWidth;
            if(!InYard)
            {
                Span=Measure(Title,20);
                for(const auto& Row:Rows)Span=FMath::Max(Span,Measure(Row,Size));
                Span=FMath::Clamp(Span,240.f,MaxWidth);
            }
            const float Height=48+Rows.Num()*(Size+3)+(InYard?0.f:26.f);
            const float U=X+69;
            Cut(X,Y,Span+87,Height,Fade(Night,.89f),Fade(Night,.78f),7);
            Line(X,Y+9,X,Y+Height-9,Side?Thread:Gold,2);
            Bell(X+34,Y+Height*.5f,56);
            Label(Title,U,Y+20,20,Side?Thread:Gold,Span-(InYard?75.f:0.f));
            if(InYard)
                End(FString::Printf(TEXT("%d / %d"),FMath::Min(Kills,Total),Total),U+Span,Y+20,20,Light,69);
            for(int32 I=0;I<Rows.Num();++I)Label(Rows[I],U,Y+47+I*(Size+3),Size,Ivory,Span);
            if(!InYard)Label(FString(Pad?TEXT("View"):TEXT("M"))+(PT?TEXT("   Mapa local"):TEXT("   Local map")),
                U,Y+Height-18,17,Thread,Span);
        }
        if(Prompt.IsEmpty()&&(CanUse||InYard))return;
        const FString Binding=CanUse?(Pad?TEXT("A"):TEXT("E")):
            Pad?(PT?TEXT("Analógico esquerdo"):TEXT("Left stick")):TEXT("WASD");
        const FString Caption=Prompt.IsEmpty()?FString(PT?TEXT("Andar"):TEXT("Walk")):Prompt;
        const float Cap=CanUse?33.f:Measure(Binding,18)+21;
        const float Width=FMath::Min(820.f,Measure(Caption,23)+Cap+52);
        const float U=Centre-Width*.5f,V=H-(InYard?286.f:164.f);
        if(Folio::Iron())
        {
            const float Middle=H-96;
            Rect(U,Middle-25,Width,50,Fade(Night,.9f));
            Mid(Binding,U+17+Cap*.5f,Middle,19,Gold,Cap);
            Label(Caption,U+Cap+30,Middle,23,Ivory,Width-Cap-47);
            return;
        }
        Cut(U,V-28,Width,56,Fade(Night,.89f),Night,8);
        Key(U+17,V,Cap,Binding,Gold,Enamel);
        Label(Caption,U+Cap+30,V,23,Ivory,Width-Cap-47);
    }

    void Choice(int32 Id,bool Selected,float X,float Y,float Width)
    {
        constexpr float Height=112;
        Region(Id,X,Y,Width,Height);
        const auto Accent=Selected?Light:Silk;
        const auto Base=Selected?Pigment(0x283c50):Night;
        const float Inset=Selected?2.f:1.f;
        Cut(X,Y,Width,Height,Selected?Light:Fade(Silk,.53f),Selected?Honey:Fade(Silk,.25f),10);
        Cut(X+Inset,Y+Inset,Width-2*Inset,Height-2*Inset,Base,Selected?Enamel:Night,9);
        const float U=X+40,V=Y+Height*.5f;
        if(Selected)
        {
            Diamond(X+Width*.5f,Y,6,Gold,1.25f);
            Diamond(X+Width*.5f,Y,3,Night,1.25f);
        }
        if(Pad)DPad(*this,Id==1?0:2,U,V,Accent,32);
        else
        {
            const float Sign=Id==1?-1.f:1.f;
            Line(U-11*Sign,V,U+11*Sign,V,Accent,2);
            for(float D:{-1.f,1.f})Line(U+11*Sign,V,U+3*Sign,V+D*8,Accent,2);
        }
        const float TextX=X+75,Space=Width-94;
        Label(ChapterStory::Ending(Id,PT),TextX,Y+29,25,Accent,Space);
        // Each answer has two consequences. Keep them on corresponding
        // lines even when a translation would fit on a single line.
        const FString Outcome=ChapterStory::Consequence(Id,PT);
        const int32 At=Outcome.Find(TEXT(". "));
        const auto Rows=At==INDEX_NONE?Wrap(Outcome,Space-21,21,2):
            TArray<FString>{Outcome.Left(At+1),Outcome.Mid(At+2)};
        for(int32 I=0;I<Rows.Num();++I)
            Label(Rows[I],TextX,Y+72+(I-.5f*(Rows.Num()-1))*25,21,Selected?Ivory:Silk,Space);
    }

    void Confirm(float Y,const FString& Action)
    {
        const float Cap=Pad?33.f:62.f;
        const float TextWidth=FMath::Min(428.f,Measure(Action,23));
        const float Width=FMath::Max(250.f,Cap+TextWidth+66);
        const float X=Centre-.5f*Width,Start=Centre-.5f*(Cap+TextWidth+13);
        Region(0,X,Y-28,Width,56);
        Cut(X,Y-28,Width,56,Light,Honey,8);
        Key(Start,Y,Cap,Pad?TEXT("A"):TEXT("Enter"),Night,Gold);
        Label(Action,Start+Cap+13,Y,23,Night,TextWidth);
    }

    void Fallen()
    {
        if(Folio::Iron()){IronFallen();return;}
        // Keep the existing Yard gauges visible until the player decides.
        const float X=Centre-274,Y=(H-274-(InYard?88.f:0.f))*.5f;
        Cut(X-3,Y+5,554,276,Fade(Night,.46f),Fade(Night,.78f),16);
        Cut(X,Y,548,274,Gold,Brass,15);
        Cut(X+1.5f,Y+1.5f,545,271,Enamel,Night,14);
        Rule(X+47,Y+42,166,Brass);
        Rule(X+335,Y+42,166,Brass);
        Bell(Centre,Y+41,66);
        Mid(PT?TEXT("Você caiu"):TEXT("You fell"),Centre,Y+99,43,Ivory,464);
        Confirm(Y+167,PT?TEXT("Tentar de novo"):TEXT("Retry"));
        const FString Street=PT?TEXT("Voltar à rua"):TEXT("Return to the street");
        const float Cap=Pad?33.f:47.f;
        const float Start=Centre-.5f*(Cap+12+Measure(Street,20));
        Key(Start,Y+231,Cap,TEXT("B"),Silk,Night);
        Label(Street,Start+Cap+12,Y+231,20,Silk,386);
    }

    void Talk(int32 Focus)
    {
        const bool Verdict=State.Step==7,Epilogue=State.Step==8;
        const float Footer=H-(InYard?292.f:63.f);
        const float Span=FMath::Min(1080.f,W-126.f);
        const float X=Centre-Span*.5f;
        FString Body=ChapterStory::Line(State.Step,State.Path,State.Choice,PT),Reveal;
        if(Epilogue)
        {
            // Both endings close with the same two short sentences.
            const int32 Last=Body.Find(TEXT(". "),ESearchCase::CaseSensitive,ESearchDir::FromEnd);
            const int32 At=Last<0?INDEX_NONE:Body.Left(Last).Find(TEXT(". "),ESearchCase::CaseSensitive,ESearchDir::FromEnd);
            if(At!=INDEX_NONE){Reveal=Body.Mid(At+2);Body=Body.Left(At+1);}
        }
        if(Folio::Iron()){IronTalk(Body,Reveal,Focus);return;}
        const auto Rows=Wrap(MoveTemp(Body),Span*.78f,27,4);
        const float Speech=Footer-(Verdict?212.f:Reveal.IsEmpty()?78.f:134.f)-35*(Rows.Num()-1);
        const float Voice=Speech-51;
        const float ShadeTop=FMath::Max(InYard?166.f:0.f,Voice-172);
        const float ShadeBottom=InYard?Footer+28:H;
        Gradient(0,ShadeTop,W,Voice-ShadeTop,Fade(Night,0),Fade(Night,.87f));
        Gradient(0,Voice,W,ShadeBottom-Voice,Fade(Night,.87f),Night);
        if(InYard)Gradient(0,ShadeBottom,W,12,Night,Fade(Night,0));
        else
        {
            Gradient(0,0,W,87,Fade(Night,.94f),Fade(Night,.81f));
            Gradient(0,87,W,101,Fade(Night,.81f),Fade(Night,0));
            Bell(69,57,73);
            FString Heading=ChapterStory::Heading(PT);
            if(Epilogue)Heading+=PT?TEXT("    ·    Epílogo"):TEXT("    ·    Epilogue");
            Label(Heading,121,37,20,Gold,Span);
            Label(ChapterStory::Title(State.Step,PT),120,73,36,Ivory,Span);
        }
        const FString Speaker=ChapterStory::Voice(State.Step,PT);
        const float Half=FMath::Min(Measure(Speaker,33)*.5f,Span*.32f);
        Mid(Speaker,Centre,Voice,33,Gold,Half*2);
        for(float Sign:{-1.f,1.f})
        {
            const float U=Centre+(Half+25)*Sign;
            Diamond(U,Voice,4,Gold,1.4f);
            const auto A=Fade(Brass,.92f),B=Fade(Brass,0);
            Gradient(Sign<0?U-157:U+7,Voice,150,1.4f,Sign<0?B:A,Sign<0?A:B,true);
        }
        for(int32 I=0;I<Rows.Num();++I)Mid(Rows[I],Centre,Speech+35*I,27,Ivory,Span);
        if(!Reveal.IsEmpty())Mid(Reveal,Centre,Footer-78,36,Light,Span);
        if(Verdict)
        {
            const float Width=Span*.5f-11;
            Choice(1,Focus!=2,X,Footer-165,Width);
            Choice(2,Focus==2,Centre+11,Footer-165,Width);
        }
        Confirm(Footer,Verdict?FString(PT?TEXT("Confirmar escolha"):TEXT("Confirm choice")):
            ChapterStory::Action(State.Step,PT));
        const float Cap=Pad?33.f:47.f;
        Key(X,Footer,Cap,Pad?TEXT("B"):TEXT("Esc"),Silk,Night);
        Label(Pad?(PT?TEXT("Voltar"):TEXT("Back")):(PT?TEXT("Pausar"):TEXT("Pause")),X+Cap+11,Footer,20,Silk,142);
        if(!State.Writable)
            End(PT?TEXT("O progresso não será salvo"):TEXT("Progress won't be saved"),X+Span,Footer,18,Gold,248);
    }
};
}

int32 FCryptHUD::Hit(float X,float Y)const
{
    for(const auto& B:Buttons)
        if(X>=B.X&&X<B.X+B.W&&Y>=B.Y&&Y<B.Y+B.H)return B.Id;
    return INDEX_NONE;
}

void FCryptHUD::Draw(AHUD& HUD,UCanvas& Canvas,const FChapterState& State,bool PT,bool Pad,
                     bool Talk,int32 Focus,int32 Kills,int32 Total,const FString& Prompt)
{
    Buttons.Reset();
    if(State.Step<1||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||Canvas.SizeX<2||Canvas.SizeY<2)return;
    const bool InYard=Kills>=0&&Total>0;
    const bool Iron=RegiaYardUI::Folio::Iron();
    const float K=InYard?FMath::Min(Canvas.SizeX/(Iron?1160.f:1410.f),Canvas.SizeY/855.f):
                         FMath::Min(Canvas.SizeX/(Iron?1150.f:1240.f),Canvas.SizeY/900.f);
    auto Region=[&](int32 Id,float X,float Y,float Width,float Height)
    {
        Buttons.Add(FButton{X*K,Y*K,Width*K,Height*K,Id});
    };
    RegiaCryptUI::FScene Scene(HUD,Canvas,State,PT,Pad,InYard,K,Region);
    if(Retry)Scene.Fallen();
    else if(Talk)Scene.Talk(Focus);
    else Scene.Tracker(Kills,Total,Prompt,CanUse,Outside);
    Scene.Flush();
}

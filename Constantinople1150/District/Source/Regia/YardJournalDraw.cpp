#include "YardJournal.h"
#include "YardMenuArt.h"
#include "Folio.h"
#include "GameFramework/PlayerController.h"

// An invented pocket journal for the visitor. The square remains visible to
// the left. All copy, decisions and the irreversible story state live in the
// journal itself. The drawing code only reads the current page.
namespace RegiaJournalArt
{
using namespace RegiaYardUI;

#define REGIA_NOTE(En,Pt) (PT?TEXT(Pt):TEXT(En))

// The renderer and input handler share a single layout. Hit testing works
// in normalized viewport coordinates. There is no cached box from a previous
// frame, so changing the aspect ratio cannot select a neighbouring branch.
struct FJournalLayout
{
    const float W,H;
    const int32 Count;
    const float Wide,Tall,X,Y,A,Space;
    static constexpr float ChoiceHeight=148.f,Gap=16.f;
    FJournalLayout(const FYardJournal& Source,float Width,float Height):
        W(Width),H(Height),Count(FMath::Min(2,Source.Choices.Num())),
        Wide(FMath::Clamp(.49f*W,720.f,810.f)),Tall(Count?836.f:702.f),
        X(FMath::Min(W-Wide-40,W*.5f+240)),Y((H-Tall)*.5f),A(X+44),Space(Wide-88){}
    float ChoiceTop()const{return Y+613;}
    float ChoiceStep()const{return (Space+Gap)/FMath::Max(Count,1);}
    float ChoiceLeft(int32 I)const{return A+I*ChoiceStep();}
    float ChoiceWidth()const{return ChoiceStep()-Gap;}
    int32 Hit(float NormalX,float NormalY)const
    {
        if(NormalY<ChoiceTop()/H||NormalY>=(ChoiceTop()+ChoiceHeight)/H)return INDEX_NONE;
        for(int32 I=0;I<Count;++I)
            if(NormalX>=ChoiceLeft(I)/W&&NormalX<(ChoiceLeft(I)+ChoiceWidth())/W)return I;
        return INDEX_NONE;
    }
};

struct FFolio final : FPaint,FJournalLayout
{
    const FTint Indigo=PanelTint(0x101933,Ink);
    const FTint Velvet=PanelTint(0x1a2949,Slate);
    const FTint Silk=PanelTint(0x344c7a,Mix(Slate,Azure,.12f));
    const FTint Thread=PanelTint(0xeab86b,Gold);
    const FTint Ice=PanelTint(0x9fcaf0,Azure);
    const FTint Chalk=PanelTint(0xc7d3e6,Mist);
    const FTint Bound=PanelTint(0x090f1e,Mix(Ink,FTint::Black,.35f));
    const FTint Wax=PanelTint(0x963e34,Mix(Ink,Rose,.25f));
    const FTint Wine=PanelTint(0x531d28,Mix(Ink,Rose,.12f));

    const FYardJournal& Entry;
    const bool PT;

    FFolio(AHUD& Owner,UCanvas& Canvas,const FYardJournal& Source,bool Language,float K):
        FPaint(Owner,Canvas,K,0,0),FJournalLayout(Source,Canvas.SizeX/K,Canvas.SizeY/K),
        Entry(Source),PT(Language)
    {
        UseGuideType();
        FineLines=true;
    }

    // A ligature of two elliptical cord loops. Draw the crossing back over
    // its neighbour on just one side so both strands really weave through.
    void Knot(float U,float V,float Radius)
    {
        const float Stroke=FMath::Max(1.6f,Radius*.135f);
        const int32 Steps=Radius>24?28:16;
        auto Point=[=](int32 Sign,float Angle)
        {
            const float Along=Radius*(Sign*.34f+.56f*FMath::Cos(Angle));
            const float Across=Radius*(.34f*FMath::Sin(Angle));
            return FPoint(U+.7071f*(Along+Across),V+.7071f*(Across-Along));
        };
        auto Strand=[&](int32 Sign,float Start,float EndAngle,int32 Segments)
        {
            for(int32 Pass=0;Pass<3;++Pass)
            {
                const float Width=Stroke*(Pass==0?1.64f:Pass==1?1.f:.29f);
                FPoint Last=Point(Sign,Start);
                for(int32 I=1;I<=Segments;++I)
                {
                    const float Angle=Start+(EndAngle-Start)*I/Segments;
                    const auto Next=Point(Sign,Angle);
                    const FTint Base=Sign<0?Mix(Brass,Gold,.64f-.32f*FMath::Sin(Angle)):Mix(Silk,Ice,.66f-.31f*FMath::Sin(Angle));
                    const FTint C=Pass==0?Bound:Pass==1?Base:Sign<0?Light:Ivory;
                    const float Offset=Pass==2?-.22f*Stroke:0.f;
                    Line(float(Last.X),float(Last.Y)+Offset,float(Next.X),float(Next.Y)+Offset,C,Width);
                    Last=Next;
                }
            }
        };
        Strand(-1,0,2*PI,Steps);
        Strand(1,0,2*PI,Steps);
        Strand(-1,.53f,1.29f,5);
    }
    void Closure(float U,float V,float Radius)
    {
        Disk(U+2,V+5,Radius*1.18f,Fade(Bound,.93f),Fade(Bound,0),24);
        Disk(U,V,Radius,Light,Brass,20);
        Disk(U,V,Radius*.965f,Velvet,Indigo,20);
        Arc(U,V,Radius*.83f,-10,350,Fade(Gold,.68f),1.1f,32);
        for(int32 I=0;I<12;++I)
        {
            const float Angle=I*PI/6;
            Diamond(U+Radius*.895f*FMath::Cos(Angle),V+Radius*.895f*FMath::Sin(Angle),I%3?1.5f:2.5f,Gold);
        }
        Knot(U,V,Radius*.9f);
    }
    void Proof(float U,float V,float Radius,bool Enabled)
    {
        const auto Rim=Enabled?Honey:Smoke;
        Disk(U+1,V+2,Radius+1,Fade(Bound,.95f),Fade(Bound,.6f),12);
        Disk(U,V,Radius,Rim,Enabled?Brass:Slate,12);
        Disk(U,V,Radius-1.6f,Enabled?Wax:Velvet,Enabled?Wine:Indigo,12);
        Arc(U,V,Radius*.72f,190,330,Fade(Rim,.81f),1.15f,10);
    }
    void Stitch()
    {
        // Sunlit selvedge, a line of running stitches, and a darker turn of
        // cloth under the cover. The scene itself is never recoloured.
        Gradient(X-197,0,W-X+197,H,Fade(Bound,0),Fade(Bound,.57f),true);
        Cut(X-7,Y+6,Wide+14,Tall+9,Fade(Bound,.3f),Fade(Bound,.64f),24);
        Cut(X-3,Y+3,Wide+6,Tall+4,Fade(Bound,.4f),Fade(Bound,.87f),20);
        Cut(X,Y,Wide,Tall,Gold,Brass,18);
        Cut(X+1.6f,Y+1.6f,Wide-3.2f,Tall-3.2f,Velvet,Pigment(0x0d162d),17);
        Gradient(X+4,Y+23,30,Tall-46,Fade(Silk,.78f),Fade(Silk,0),true);
        Gradient(X+Wide-25,Y+24,23,Tall-48,Fade(Bound,0),Fade(Bound,.5f),true);
        Rect(X+23,Y+11,1.3f,Tall-22,Fade(Brass,.54f));
        Rect(X+26,Y+13,1,Tall-26,Fade(Ice,.17f));
        for(int32 I=0;I<25;++I)
        {
            const float V=Y+38+(Tall-76)*I/24;
            if(I%4==0)
            {
                Diamond(X+13,V,5,Fade(Brass,.74f),1.65f);
                Diamond(X+13,V,3,Indigo,1.65f);
                Diamond(X+13,V,1.5f,Gold);
            }
            else Line(X+11,V-4,X+15,V+4,Fade(Ice,.43f),1.25f);
        }
        for(const int32 I:{-1,1})
        {
            const float V=Y+(I<0?12:Tall-12);
            Gradient(X+26,V,Wide-64,1.2f,Fade(Brass,.36f),Fade(Gold,.64f),true);
            Line(X+Wide-38,V,X+Wide-12,V-I*26,Brass);
            Diamond(X+Wide-26,V-I*12,4,Thread);
        }
        Rect(X+Wide-12,Y+38,1,Tall-76,Fade(Brass,.65f));
    }
    void Cover()
    {
        const float M=A+Space-53;
        if(Entry.Stage>=6&&Entry.Path)
            FMark(*this,M,Y+61,112).Seal(Entry.Path==1?"balance":"knot");
        else Closure(M,Y+78,49);
        Label(REGIA_NOTE("QUEST JOURNAL","DIÁRIO DE MISSÕES"),A,Y+43,17.5f,Thread,Space-154);
        Label(Entry.Title,A-1,Y+82,45,Ivory,Space-133);
        Label(Entry.Chapter,A,Y+121,22,Ice,Space-137);
        if(Entry.Path==1||Entry.Path==2)
        {
            const FString Path=Entry.Path==1?REGIA_NOTE("Balance seal","Selo da balança"):REGIA_NOTE("Knot seal","Selo do nó");
            const float Span=FMath::Min(160.f,Measure(Path,17.5f)+28);
            Cut(M-Span*.5f,Y+110,Span,28,Brass,Wine,7);
            Cut(M-Span*.5f+1,Y+111,Span-2,26,Wax,Wine,6);
            Mid(Path,M,Y+124,17.5f,Light,Span-14);
        }
    }
    void ThreadLine()
    {
        const int32 N=FMath::Min(5,Entry.Marks.Num());
        if(N<=0)return;
        const int32 Active=FMath::Clamp(Entry.Stage-1,0,N-1);
        const float Span=Space/N,V=Y+167;
        for(int32 I=0;I<N;++I)
        {
            const float U=A+(I+.5f)*Span;
            const bool Done=I<Active||Entry.Stage>=6,Current=I==Active&&!Done;
            const FTint C=Current?Light:Done?Gold:Chalk;
            if(I<N-1)
            {
                const auto Color=Done?Thread:Fade(Ice,.27f);
                Line(U+10,V,U+Span-10,V,Color,1.6f);
                Diamond(U+Span*.5f,V,2.5f,Color);
            }
            if(Done)
            {
                Proof(U,V,12,true);
                Line(U-5,V,U-1,V+4,Light,1.9f);
                Line(U-1,V+4,U+6,V-4,Light,1.9f);
            }
            else if(Current)
            {
                Disk(U,V,24,Fade(Thread,.33f),Fade(Thread,0),16);
                Diamond(U,V,15,Thread);
                Diamond(U,V,13,Indigo);
                Star(U,V,9,Light);
            }
            else
            {
                Diamond(U,V,8,Fade(Ice,.65f));
                Diamond(U,V,6,Indigo);
            }
            Mid(Entry.Marks[I],U,V+29,17.5f,C,Span-7);
        }
    }

    // Reserve predictable vertical space for both languages. Break on words
    // before considering a smaller size. Keep every word of the player's clue.
    void Prose(const FString& S,float U,float V,float Width,float Height,float Size,FTint C,int32 MaxLines)
    {
        if(S.IsEmpty()||MaxLines<1)return;
        TArray<FString> Words,Rows;
        S.ParseIntoArrayWS(Words);
        for(int32 Attempt=0;Attempt<4;++Attempt)
        {
            FString Current;
            Rows.Reset();
            for(const FString& Word:Words)
            {
                FString Next=Current.IsEmpty()?Word:Current+TEXT(" ")+Word;
                const bool Split=!Current.IsEmpty()&&Measure(Next,Size)>Width;
                if(Split&&(Attempt<3||Rows.Num()+1<MaxLines))
                {
                    Rows.Add(Current);
                    Current=Word;
                }
                else Current=MoveTemp(Next);
            }
            if(!Current.IsEmpty())Rows.Add(MoveTemp(Current));
            if(Rows.Num()<=MaxLines)break;
            Size-=1.f;
        }
        const float Advance=FMath::Min(Size*1.17f,Height/FMath::Max(Rows.Num(),1));
        float Baseline=V+.5f*(Height-(Rows.Num()-1)*Advance);
        for(const FString& Row:Rows)
        {
            Label(Row,U,Baseline,Size,C,Width);
            Baseline+=Advance;
        }
    }
    void Evidence()
    {
        const bool Spoken=!Entry.Voice.IsEmpty()||!Entry.Line.IsEmpty();
        const float Extra=Count?0.f:12.f;
        if(Spoken)
        {
            Label(Entry.Voice.ToUpper(),A,Y+234+Extra,18.5f,Thread,Space-110);
            const float Indent=FMath::Min(Space-82,Measure(Entry.Voice.ToUpper(),18.5f)+17);
            Gradient(A+Indent,Y+234+Extra,Space-Indent,1,Fade(Brass,.81f),Fade(Brass,0),true);
            const FString Speech=Entry.Line.IsEmpty()?FString():TEXT("“")+Entry.Line+TEXT("”");
            Rect(A,Y+256+Extra,2,54,Fade(Thread,.73f));
            Prose(Speech,A+17,Y+246+Extra,Space-20,75,23,Ivory,3);
        }
        const float Start=Spoken?326.f:227.f;
        const FString Aside=Entry.FirstThought(PT);
        if(Aside.IsEmpty())Prose(Entry.Body,A,Y+Start+Extra,Space,424-Start,Spoken?21.f:23.f,Chalk,Spoken?4:6);
        else
        {
            // Keep the anonymous note, the description of the knot and
            // the player's observation on separate lines.
            Prose(Entry.Body,A,Y+Start+Extra,Space,395.f-Start,21.f,Chalk,3);
            Diamond(A+5,Y+411+Extra,3.5f,Thread,1.35f);
            Label(Aside,A+19,Y+411+Extra,19.5f,Gold,Space-19);
        }
        const float Bar=Y+435+Extra*2;
        Cut(A-9,Bar,Space+18,86,Fade(Bound,.61f),Fade(Bound,.32f),10);
        Line(A-7,Bar+12,A-7,Bar+74,Thread,2.1f);
        Diamond(A-7,Bar+11,3.5f,Gold);
        Diamond(A-7,Bar+75,3.5f,Gold);
        Star(A+23,Bar+43,15,Gold);
        const TCHAR* Goal=Entry.Stage>=6?REGIA_NOTE("OUTCOME","DESFECHO"):REGIA_NOTE("OBJECTIVE","OBJETIVO");
        Label(Goal,A+55,Bar+17,16.5f,Thread,Space-70);
        Prose(Entry.Goal,A+55,Bar+28,Space-67,50,21.5f,Ivory,2);
        if(!Entry.Hint.IsEmpty())
        {
            const float V=Bar+120;
            Arc(A+23,V+11,19,216,324,Ice,1.8f,9);
            Arc(A+23,V-11,19,36,144,Ice,1.8f,9);
            Diamond(A+23,V,5.5f,Ice);
            Prose(Entry.Hint,A+55,V-25,Space-67,50,19.5f,Ice,2);
        }
    }
    void Choices()
    {
        const float MidX=A+Space*.5f,Joint=Y+592,BoxY=ChoiceTop();
        const float BoxW=ChoiceWidth();
        const int32 Focus=FMath::Clamp(Entry.Focus,0,Count-1);
        for(int32 I=0;I<Count;++I)
        {
            const bool On=I==Focus;
            const float U=ChoiceLeft(I),Branch=U+.5f*BoxW;
            const FTint Trace=On?Gold:Fade(Ice,.37f);
            if(Count>1)
            {
                Line(MidX,Joint,Branch,Joint,Trace,On?2.f:1.f);
                Diamond(Branch,Joint,3.5f,Trace);
            }
            Line(Branch,Joint,Branch,BoxY,Trace,On?2.f:1.f);
            Cut(U,BoxY,BoxW,ChoiceHeight,Trace,On?Brass:Fade(Silk,.58f),10);
            Cut(U+1.7f,BoxY+1.7f,BoxW-3.4f,ChoiceHeight-3.4f,On?Pigment(0x2a3e60):Indigo,On?Pigment(0x1a2b4f):Bound,9);
            if(On)
            {
                Gradient(U+14,BoxY+2,BoxW-28,46,Fade(Gold,.077f),Fade(Gold,0));
                Diamond(Branch,BoxY,5,Thread);
            }
            Proof(U+29,BoxY+36,17,On);
            const FString Key=Entry.Pad?FString(Count==1?TEXT("A"):I==0?TEXT("<"):TEXT(">")):FString::FromInt(I+1);
            Mid(Key,U+29,BoxY+36,18.5f,On?Light:Chalk,22);
            Prose(Entry.Choices[I],U+57,BoxY+9,BoxW-69,54,21.5f,On?Light:Ivory,2);
            Rule(U+12,BoxY+69,BoxW-24,On?Brass:Fade(Smoke,.37f));
            if(Entry.Details.IsValidIndex(I))
            {
                const bool Verdict=Entry.Stage==5&&Count==2;
                if(Verdict)FMark(*this,U+35,BoxY+106,53).Seal(I?"knot":"balance");
                const float Inset=Verdict?66.f:17.f;
                Prose(Entry.Details[I],U+Inset,BoxY+74,BoxW-Inset-17,64,18.5f,On?Ivory:Chalk,3);
            }
        }
        Diamond(MidX,Joint,10,Indigo);
        Star(MidX,Joint,9,Gold);
    }
    void Key(float U,float V,float Width,const FString& S,FTint Color)
    {
        Plate(U,V-14,Width,28,Fade(Color,.75f),Bound,5);
        Mid(S,U+Width*.5f,V,17.5f,Color,Width-8);
    }
    void Controls()
    {
        const bool Pad=Entry.Pad;
        const float V=Y+Tall-36;
        Rule(A,V-25,Space,Brass);
        Key(A,V,Pad?29.f:72.f,Pad?TEXT("B"):Entry.Confirm?TEXT("Esc"):TEXT("J / Esc"),Chalk);
        Label(Entry.Confirm?REGIA_NOTE("Cancel","Cancelar"):REGIA_NOTE("Close","Fechar"),A+(Pad?38:81),V,18.5f,Chalk,77);
        if(!Pad)
        {
            Key(A+169,V,29,TEXT("P"),Chalk);
            Label(PT?TEXT("EN"):TEXT("PT"),A+206,V,18.5f,Chalk,37);
        }
        if(Count==2)
        {
            const float U=A+Space-(Pad?284:348);
            Key(U,V,Pad?58.f:90.f,Pad?TEXT("D-pad"):REGIA_NOTE("Click · 1 / 2","Clique · 1 / 2"),Chalk);
            Label(REGIA_NOTE("Choose","Escolher"),U+(Pad?67:98),V,18.5f,Chalk,Pad?86:65);
        }
        if(Count>0)
        {
            const float U=A+Space-(Pad?115:181);
            Key(U,V,Pad?29.f:84.f,Pad?TEXT("A"):TEXT("E / Enter"),Gold);
            Label(Entry.Confirm?REGIA_NOTE("Seal choice","Selar opção"):REGIA_NOTE("Confirm","Confirmar"),U+(Pad?38:93),V,18.5f,Light,Pad?77.f:88.f);
        }
    }
    void LinenNote()
    {
        // A witness statement sewn into the player's darker field book.
        // Keep the street at left and reserve the full line for the clue.
        Gradient(X-200,0,200,H,Fade(Folio::Indigo,0),Fade(Folio::Indigo,.45f),true);
        Folio::Book(*this,X,Y,Wide,Tall);
        const float PrintX=X+10,PrintY=Y+10,PrintW=Wide-20;
        Folio::Print(*this,Folio::EPlate::Knot,PrintX,PrintY,PrintW,133,.5f,.5f);
        Gradient(PrintX,PrintY,PrintW,133,Folio::Indigo,Fade(Folio::Indigo,.12f),true);
        Gradient(PrintX,PrintY+72,PrintW,61,Fade(Folio::Indigo,0),Fade(Folio::Indigo,.82f));
        Rect(PrintX,PrintY+132,PrintW,1,Brass);
        Label(Entry.Stage==5?REGIA_NOTE("VERDICT","VEREDITO"):
            Entry.Stage>=6?REGIA_NOTE("PROLOGUE COMPLETE","PRÓLOGO CONCLUÍDO"):
            REGIA_NOTE("WITNESS BOOK","LIVRO DE RELATOS"),A,Y+37,17.5f,Gold,Space-162);
        Label(Entry.Title,A,Y+77,46,Ivory,Space-175);
        Label(Entry.Chapter,A,Y+118,22,Ivory,Space-171);
        if(Entry.Stage>=6&&!Entry.Reward().IsNone())
        {
            const float M=A+Space-61;
            Disk(M,Y+64,45,Folio::Indigo,Folio::Indigo,32);
            FMark(*this,M,Y+64,87).Seal(Entry.Reward());
            const FString Path=Entry.Path==1?REGIA_NOTE("Balance seal","Selo da balança"):REGIA_NOTE("Knot seal","Selo do nó");
            Rect(M-78,Y+105,156,29,Folio::Rubric);
            Mid(Path,M,Y+119,18,Ivory,144);
        }
        ThreadLine();
        const float TopY=Y+217,Height=Count?211.f:238.f;
        Folio::Leaf(*this,X+21,TopY,Wide-41,Height);
        const bool Spoken=!Entry.Voice.IsEmpty()||!Entry.Line.IsEmpty();
        const FString Aside=Entry.FirstThought(PT);
        const float Bottom=TopY+Height-(Aside.IsEmpty()?9:39);
        if(Spoken)
        {
            Label(Entry.Voice.ToUpper(),A+5,TopY+22,18.5f,Folio::Rubric,Space-12);
            Rect(A+6,TopY+40,3,56,Folio::Lapis);
            const FString Speech=Entry.Line.IsEmpty()?FString():TEXT("“")+Entry.Line+TEXT("”");
            Folio::TextBlock(*this,Speech,A+25,TopY+34,Space-32,72,22.5f,Folio::Script);
        }
        const float BodyY=TopY+(Spoken?108:12);
        Folio::TextBlock(*this,Entry.Body,A+5,BodyY,Space-12,Bottom-BodyY,Spoken?20.f:22.f,Folio::Sepia);
        if(!Aside.IsEmpty())
        {
            Diamond(A+9,Bottom+14,4,Folio::Rubric);
            Label(Aside,A+24,Bottom+14,19,Folio::Rubric,Space-29);
        }

        const float RuleY=TopY+Height+10;
        Folio::Bookmark(*this,A-2,RuleY,43,72,Folio::Wax);
        Knot(A+19,RuleY+26,16);
        Label(Entry.Stage>=6?REGIA_NOTE("OUTCOME","DESFECHO"):REGIA_NOTE("NEXT STEP","PRÓXIMO PASSO"),
            A+55,RuleY+13,17.5f,Gold,Space-57);
        Folio::TextBlock(*this,Entry.Goal,A+55,RuleY+23,Space-56,54,22,Ivory);
        Folio::TextBlock(*this,Entry.Hint,A+55,RuleY+80,Space-56,57,19.5f,Ice);
        if(Count>0)
        {
            const float Y0=ChoiceTop();
            const float Width=ChoiceWidth();
            if(Entry.Confirm)Mid(REGIA_NOTE("Confirm your verdict","Confirme seu veredito"),A+.5f*Space,Y0-20,19,Gold,Space);
            for(int32 I=0;I<Count;++I)
            {
                const bool Selected=Entry.Focus==I;
                const float U=ChoiceLeft(I);
                Folio::Row(*this,U,Y0,Width,ChoiceHeight,Selected,false);
                Folio::Border(*this,U,Y0,Width,ChoiceHeight,Selected?Gold:Brass,Selected?2:1);
                const FString KeyName=Entry.Pad?FString(Count==1?TEXT("A"):I==0?TEXT("<"):TEXT(">")):FString::FromInt(I+1);
                Proof(U+32,Y0+35,18,Selected);
                Mid(KeyName,U+32,Y0+35,19,Ivory,25);
                Folio::TextBlock(*this,Entry.Choices[I],U+61,Y0+8,Width-74,53,22,Selected?Gold:Ivory);
                Rect(U+16,Y0+68,Width-32,1,Fade(Brass,.75f));
                if(Entry.Details.IsValidIndex(I))
                {
                    const bool Verdict=Entry.Stage==5&&Count==2;
                    if(Verdict)FMark(*this,U+37,Y0+108,56).Seal(I?"knot":"balance");
                    const float Inset=Verdict?70.f:16.f;
                    Folio::TextBlock(*this,Entry.Details[I],U+Inset,Y0+74,Width-Inset-13,66,19,Ivory);
                }
            }
        }
        Controls();
        Flush();
    }
    void Alternatives()
    {
        // A click only inspects a reply. Enter / A owns both confirmation
        // steps. Hover must not revoke or silently change a pending verdict.
        int32 Over=INDEX_NONE;
        float PX=0,PY=0;
        auto* PC=Hud.GetOwningPlayerController();
        if(PC&&PC->bShowMouseCursor&&PC->GetMousePosition(PX,PY))
            Over=Entry.ChoiceAt(PX,PY,Surface.SizeX,Surface.SizeY);
        const float TopY=ChoiceTop(),Span=ChoiceWidth();
        if(Entry.Confirm&&Entry.Choices.IsValidIndex(Entry.Focus))
        {
            const FString Prompt=FString(REGIA_NOTE("Confirm","Confirmar"))+TEXT("   ·   ")+Entry.Choices[Entry.Focus];
            Label(Prompt,A,TopY-24,21,Gold,Space);
        }
        for(int32 I=0;I<Count;++I)
        {
            const bool Selected=Entry.Focus==I;
            const float U=ChoiceLeft(I);
            Rect(U,TopY,Span,ChoiceHeight,Fade(Slate,.76f));
            Folio::Row(*this,U,TopY,Span,ChoiceHeight,Selected,Over==I);
            const auto Tone=Selected?Light:Ivory;
            if(Count>1)
            {
                const FString KeyName=Entry.Pad?FString(I==0?TEXT("<"):TEXT(">")):FString::FromInt(I+1);
                Mid(KeyName,U+26,TopY+35,22,Tone,22);
            }
            const float Inset=Count>1?49.f:21.f;
            Folio::TextBlock(*this,Entry.Choices[I],U+Inset,TopY+5,Span-Inset-15,58,24,Tone);
            Rect(U+17,TopY+67,Span-34,1,Fade(Edge,.76f));
            if(Entry.Details.IsValidIndex(I))
                Folio::TextBlock(*this,Entry.Details[I],U+19,TopY+73,Span-34,67,20,Selected?Ivory:Mist);
        }
    }

    void Case()
    {
        // Keep a clear view of the witness. The next move and route are on
        // the same two lines for every investigation stage and both verdicts.
        Gradient(X-128,Y,128,Tall,Fade(Ink,0),Fade(Ink,.36f),true);
        Folio::Stone(*this,X,Y,Wide,Tall,.986f);
        Rect(X,Y,1,Tall,Fade(Edge,.58f));
        const int32 Steps=Entry.Marks.Num();
        const int32 Done=FMath::Clamp(Entry.Stage-1,0,Steps);
        const bool Closed=Entry.Stage>=6;
        const bool Deciding=Entry.Stage==5;
        Label(Deciding?REGIA_NOTE("VERDICT","VEREDITO"):
            Closed?REGIA_NOTE("PROLOGUE COMPLETE","PRÓLOGO CONCLUÍDO"):
            REGIA_NOTE("PROLOGUE","PRÓLOGO"),A,Y+39,19,Closed?Up:Gold,Space-120);
        End(FString::Printf(TEXT("%d / %d"),Done,Steps),A+Space,Y+39,19,Mist,114);
        Label(Entry.Title,A,Y+84,46,Ivory,Space);
        const float Pitch=(Space+10)/FMath::Max(1,Steps);
        for(int32 I=0;I<Steps;++I)
        {
            const bool Active=I+1==Entry.Stage;
            const float U=A+I*Pitch;
            Rect(U,Y+122,Pitch-10,Active?3.f:2.f,I<Done?Up:Active?Gold:Edge);
            Mid(Entry.Marks[I],U+(Pitch-10)*.5f,Y+145,19,Active?Light:I<Done?Mist:Smoke,Pitch-12);
        }
        Label(Entry.Chapter,A,Y+196,31,Gold,Space);
        Folio::TextBlock(*this,Entry.Goal,A,Y+223,Space,65,25,Ivory,0,false);
        Folio::TextBlock(*this,Entry.Hint,A,Y+294,Space,66,21,Entry.Writable?Mist:Down,0,false);
        Rect(A,Y+368,Space,1,Fade(Edge,.78f));

        const FString Aside=Entry.FirstThought(PT);
        const float Stop=Y+(Count?(Entry.Confirm?565.f:594.f):Closed?573.f:616.f);
        const bool Quoted=!Entry.Line.IsEmpty();
        if(Quoted)
        {
            Label(Entry.Voice.ToUpper(),A,Y+399,18.5f,Gold,Space);
            const FString Words=TEXT("“")+Entry.Line+TEXT("”");
            Folio::TextBlock(*this,Words,A,Y+421,Space,62,23,Ivory,0,false);
        }
        const float Start=Y+(Quoted?488.f:395.f);
        Folio::TextBlock(*this,Entry.Body,A,Start,Space,Stop-Start-(Aside.IsEmpty()?0:31),20.5f,Mist,0,false);
        if(!Aside.IsEmpty())Label(Aside,A,Stop-10,20,Ivory,Space);
        if(Closed&&!Entry.Reward().IsNone())
        {
            // The verdict unlocks a charm, it does not equip it. Match the
            // neck bonuses in YardProfile.cpp only when describing wear.
            const auto Effect=Entry.Reward()=="balance"?
                REGIA_NOTE("When worn   ·   +12 poise and 15% lower guard cost",
                    "Ao equipar   ·   +12 de firmeza e custo de guarda 15% menor"):
                REGIA_NOTE("When worn   ·   +2 mana and +3 stamina per second",
                    "Ao equipar   ·   +2 de mana e +3 de vigor por segundo");
            Label(Effect,A,Y+600,21,Up,Space);
        }
        if(Count)Alternatives();
        Controls();
        Flush();
    }

    void Page()
    {
        if(Folio::Iron()){Case();return;}
        if(Folio::On()){LinenNote();return;}
        Stitch();
        Cover();
        ThreadLine();
        Evidence();
        if(Count>0)Choices();
        else FlowerRule(A+Space*.32f,Y+612,Space*.36f);
        Controls();
        Flush();
    }
    void Notification()
    {
        const float Remaining=FMath::Clamp(Entry.Flash,0.f,5.f);
        const float In=FMath::SmoothStep(0.f,.3f,5-Remaining);
        const float Out=FMath::SmoothStep(0.f,.48f,Remaining);
        const bool Dark=Folio::Iron();
        const float Width=FMath::Min(W*(Dark?.40f:.38f),520.f);
        const float U=W-Width-34+16*(1-In),V=48;
        if(Dark)
        {
            Gradient(U,V,Width,114,Fade(Ink,.95f),Fade(Ink,.76f),true);
            Rect(U,V,3,114,Entry.Stage>=6?Up:Gold);
        }
        else if(Folio::On())
        {
            Gradient(U,V,Width,116,Folio::Indigo,Fade(Folio::Indigo,.91f),true);
            Rect(U,V,Width,2,Gold);
            Folio::Bookmark(*this,U+21,V,62,98,Folio::Wax);
            Knot(U+52,V+40,24);
        }
        else
        {
            Cut(U-2,V+3,Width+4,118,Fade(Bound,.51f),Fade(Bound,.68f),14);
            Cut(U,V,Width,116,Fade(Thread,.87f),Fade(Brass,.87f),12);
            Cut(U+1.3f,V+1.3f,Width-2.6f,113.4f,Velvet,Indigo,11);
            Closure(U+52,V+57,37);
        }
        const auto Title=Entry.Chapter.IsEmpty()?Entry.Title:Entry.Chapter;
        const float Button=Entry.Pad?75.f:30.f;
        const float Offset=Dark?21.f:106.f;
        Label(Title,U+Offset,V+27,22,Gold,Width-Offset-35-Button);
        Key(U+Width-18-Button,V+26,Button,Entry.Pad?TEXT("RB + L3"):TEXT("J"),Light);
        Prose(Entry.Goal,U+Offset,V+43,Width-Offset-17,65,19.5f,Ivory,3);
        const float Alpha=In*Out;
        for(auto& Triad:Triangles.TriangleList)
        {
            Triad.V0_Color.A*=Alpha;
            Triad.V1_Color.A*=Alpha;
            Triad.V2_Color.A*=Alpha;
        }
        for(auto& Row:Labels)Row.C.A*=Alpha;
        Flush();
    }
};

static float Fit(int32 PixelsX,int32 PixelsY)
{
    if(Folio::Iron()&&PixelsX<PixelsY*1.18f)
        return FMath::Min(PixelsY/927.f,PixelsX/975.f);
    return FMath::Min(PixelsY/900.f,PixelsX/1240.f);
}

static float Fit(const UCanvas& Canvas)
{
    if(!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return 0;
    return Fit(Canvas.SizeX,Canvas.SizeY);
}

#undef REGIA_NOTE
}

int32 FYardJournal::ChoiceAt(float PointerX,float PointerY,int32 PixelsX,int32 PixelsY)const
{
    if(PixelsX<=0||PixelsY<=0||Choices.IsEmpty())return INDEX_NONE;
    const float K=RegiaJournalArt::Fit(PixelsX,PixelsY);
    return RegiaJournalArt::FJournalLayout(*this,PixelsX/K,PixelsY/K).Hit(PointerX/PixelsX,PointerY/PixelsY);
}

void FYardJournal::Draw(AHUD& Hud,UCanvas& Canvas,bool PT)const
{
    const float K=RegiaJournalArt::Fit(Canvas);
    if(K>0)RegiaJournalArt::FFolio(Hud,Canvas,*this,PT,K).Page();
}

void FYardJournal::Toast(AHUD& Hud,UCanvas& Canvas,bool PT)const
{
    const float K=RegiaJournalArt::Fit(Canvas);
    if(K>0&&Flash>0)RegiaJournalArt::FFolio(Hud,Canvas,*this,PT,K).Notification();
}

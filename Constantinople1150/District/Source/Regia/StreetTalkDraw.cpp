#include "StreetTalkDraw.h"
#include "YardMenuArt.h"
#include "Folio.h"
#include "IronSpeech.inl"
#include "ChapterStory.h"

namespace RegiaStreetTalk
{
using namespace RegiaYardUI;

static constexpr float SpeechSize=23.f;
static constexpr float ReplySize=21.f;
static constexpr float ReplyInset=75.f;
static constexpr float Footer=54.f;
static constexpr float Gap=6.f;

// Approximate advances in ems for Source Sans. Counting characters alone
// reserves a second line for many answers that fit comfortably on one.
// The painter still measures and fits each finished line in the live font.
static float Advance(const FString& Text)
{
    float Units=0;
    for(const TCHAR C:Text)
    {
        if(C==' ')Units+=.22f;
        else if(C=='i'||C=='I'||C=='l'||C=='j'||C=='.'||C==','||C==':'||C==';'||C=='!'||C=='\'')Units+=.25f;
        else if(C=='t'||C=='r'||C=='f'||C=='('||C==')')Units+=.33f;
        else if(C=='m'||C=='M'||C=='w'||C=='W')Units+=.77f;
        else Units+=C>='A'&&C<='Z'?.61f:.51f;
    }
    return Units;
}

struct FReply
{
    float X,Y,W,H;
    int32 Lines;

    bool Contains(float U,float V)const
    {
        // The four bevels belong to the panel behind the button.
        const float DX=FMath::Min(U-X,X+W-U);
        const float DY=FMath::Min(V-Y,Y+H-V);
        if(Folio::On())return U>=X&&V>=Y&&U<X+W&&V<Y+H;
        return DX>=0&&DY>=0&&DX+DY>=7*CornerScale;
    }
};

// Keep all replies in reading order. In a narrow window the speaker
// moves above the list. Both paths leave the world above the panel alone.
// Reserve rows from the text itself, without consulting Slate in a hit test.
struct FLayout
{
    const bool Stacked;
    const int32 Count;
    const float K,W,Left,ReplyX,ReplyW,SpeechW;
    const int32 SpeechRows;
    float H,Top,SpeechY;
    FReply Replies[4]{};

    static int32 Rows(const FString& Text,float Size,float Span,int32 Limit,float Scale)
    {
        const float Em=FMath::Clamp(FMath::RoundToFloat(Size*Scale*.92f),10.f,96.f)/Scale;
        return FMath::Clamp(FMath::CeilToInt(Advance(Text)*Em/Span),1,Limit);
    }

    FLayout(const FStreetTalkView& View,int32 Width,int32 Height):
        Stacked(Width<Height*(Folio::Iron()?1.24f:1.17f)),Count(FMath::Min(View.Choices.Num(),4)),
        K(Folio::Iron()?FMath::Min(Width/(Stacked?698.f:1110.f),Height/(Stacked?1100.f:866.f)):
            FMath::Min(Width/(Stacked?650.f:1030.f),Height/(Stacked?1040.f:760.f))),
        W(Folio::Iron()?FMath::Min(Width/K-(Stacked?44.f:80.f),Stacked?840.f:1090.f):
            FMath::Min(Width/K-(Stacked?38.f:60.f),Stacked?900.f:1190.f)),
        Left((Width-K*W)*.5f),ReplyX(Stacked?21.f:W*(Folio::Iron()?.435f:.472f)+17),
        ReplyW(W-ReplyX-21),SpeechW((Stacked?W:ReplyX-14)-58),
        SpeechRows(Rows(View.Line,SpeechSize,SpeechW*.94f,6,K))
    {
        const bool Iron=Folio::Iron();
        float ListH=0;
        for(int32 I=0;I<Count;++I)
        {
            const int32 N=Rows(View.Choices[I],ReplySize,ReplyW-ReplyInset,2,K);
            const float Size=N==1?(Iron?43.f:45.f):62.f;
            Replies[I]={ReplyX,ListH,ReplyW,Size,N};
            ListH+=Size+(I+1<Count?(Iron?3.f:Gap):0);
        }
        const float SpeechH=(Iron?46.f:55.f)+SpeechRows*27.f;
        const float Inner=Stacked?SpeechH+ListH+17:FMath::Max(SpeechH,ListH);
        SpeechY=18+(Stacked?0:(Inner-SpeechH)*.5f);
        const float Start=18+(Stacked?SpeechH+17:(Inner-ListH)*.5f);
        for(int32 I=0;I<Count;++I)Replies[I].Y+=Start;
        H=18+Inner+Footer;
        Top=Height-(H+22)*K;
    }
};

struct FConversation final : FPaint
{
    const FTint Night=PanelTint(0x071519,Ink);
    const FTint Sea=PanelTint(0x12353b,Slate);
    const FTint Teal=PanelTint(0x194248,Mix(Slate,Gold,.05f));
    const FTint Linen=PanelTint(0xffefce,Ivory);
    const FTint Saffron=PanelTint(0xdfb476,Honey);
    const FTint Lacquer=PanelTint(0x762f26,Mix(Ink,Rose,.12f));

    const FStreetTalkView& View;
    const FLayout& L;

    FConversation(AHUD& Owner,UCanvas& Canvas,const FStreetTalkView& Data,const FLayout& Layout):
        FPaint(Owner,Canvas,Layout.K,Layout.Left,Layout.Top),View(Data),L(Layout)
    {
        UseGuideType();
        FineLines=true;
    }

    // Balance the two lines of a long answer instead of leaving its final
    // word alone. Avoid invoking the Slate font service for every word.
    void Passage(const FString& Text,float X,float Y,float Width,int32 Count,float Size,FTint Tint)
    {
        if(Text.IsEmpty())return;
        if(Count==1)
        {
            Label(Text,X,Y,Size,Tint,Width);
            return;
        }

        TArray<FString> Words;
        Text.ParseIntoArrayWS(Words);
        int32 At=0;
        const float Pitch=Size+4;
        float Remaining=Advance(Text);
        const float Space=.22f;
        for(int32 I=0;I<Count&&At<Words.Num();++I)
        {
            const int32 LeftRows=Count-I;
            const float Target=Remaining/LeftRows;
            FString Row;
            float Span=0;
            while(At<Words.Num())
            {
                const float Next=Span+(Row.IsEmpty()?0:Space)+Advance(Words[At]);
                if(!Row.IsEmpty()&&LeftRows>1&&Next-Target>Target-Span)break;
                if(!Row.IsEmpty())Row+=TEXT(" ");
                Row+=Words[At++];
                Span=Next;
            }
            Label(Row,X,Y+(I-.5f*(Count-1))*Pitch,Size,Tint,Width);
            Remaining-=Span+Space;
        }
    }

    void Frame()
    {
        const float W=L.W,H=L.H;
        if(Folio::Iron())
        {
            IronSpeech::Dialogue(*this,0,0,W,H);
            if(!L.Stacked)
                Gradient(L.ReplyX-16,18,1,H-Footer-18,Fade(Mist,.16f),Fade(Mist,.04f));
            Rect(21,H-Footer+9,W-42,1,Fade(Mist,.17f));
            return;
        }
        if(Folio::On())
        {
            Folio::Book(*this,0,0,W,H);
            const float PageWidth=(L.Stacked?W-10:L.ReplyX-14)-10;
            const float PageHeight=L.Stacked?L.Replies[0].Y-21:H-Footer;
            const float Tall=L.Stacked&&L.Count==0?H-Footer:PageHeight;
            Folio::Leaf(*this,10,10,PageWidth,Tall,false);
            if(View.Quest)Rect(10,10,5,Tall,Folio::Wax);
            Line(22,H-Footer+14,W-22,H-Footer+14,Fade(Gold,.46f));
            return;
        }
        Cut(-5,3,W+10,H+5,Fade(Night,.23f),Fade(Night,.54f),18);
        Cut(0,0,W,H,Fade(Sea,.97f),Fade(Night,.98f),14);
        Gradient(15,1,W-30,2,Fade(Saffron,.89f),Fade(Saffron,.20f),true);
        Line(14,1,1,14,Saffron,2);
        Line(1,14,1,H-14,Fade(Saffron,.8f),2);
        Line(1,H-14,14,H-1,Fade(Saffron,.65f),2);
        Line(15,H-1,W-15,H-1,Edge);
        const float Base=H-Footer+12;
        Line(24,Base,W-24,Base,Fade(Brass,.51f));
        if(!L.Stacked)
        {
            const float X=L.ReplyX-16;
            Gradient(X,15,1,Base-15,Fade(Saffron,.09f),Fade(Saffron,.55f));
            Diamond(X,Base,4,Gold,1.4f);
        }
    }

    void Identity()
    {
        const float X=29,Y=L.SpeechY+18;
        if(Folio::Iron())
        {
            const bool QuestLine=L.Stacked&&View.Quest;
            IronSpeech::Voice(*this,View.Speaker,View.Role,X,Y,L.SpeechW-(QuestLine?146.f:0.f));
            if(QuestLine)End(ChapterStory::Title(0,View.PT),X+L.SpeechW,Y+3,20,Azure,137);
            Passage(View.Line,X,L.SpeechY+46+L.SpeechRows*13.5f,L.SpeechW,L.SpeechRows,SpeechSize,Ivory);
            return;
        }
        if(Folio::On())
        {
            if(View.Quest)
            {
                Disk(X+19,Y,17,Folio::Lapis,Folio::Indigo,24);
                Star(X+19,Y,12,Gold);
            }
            else Folio::Seal(*this,X+19,Y,16);
            const float Start=X+51,Room=L.SpeechW-51;
            const float NameWidth=FMath::Min(Measure(View.Speaker,33),Room*(View.Role.IsEmpty()?1.f:.58f));
            Label(View.Speaker,Start,Y,33,Folio::Rubric,NameWidth);
            if(!View.Role.IsEmpty())
            {
                Diamond(Start+NameWidth+14,Y+2,3,Folio::Sepia);
                Label(View.Role,Start+NameWidth+28,Y+2,21,Folio::Sepia,Room-NameWidth-28);
            }
            const float Base=L.SpeechY+55;
            Rect(X,Base-10,L.SpeechW,1,Folio::Ruling);
            Passage(View.Line,X,Base+L.SpeechRows*13.5f,L.SpeechW,L.SpeechRows,SpeechSize,Folio::Script);
            return;
        }
        // The quest rosette carries a blue cord back to the bakery journal.
        if(View.Quest)
        {
            for(int32 S:{-1,1})
                Tri({X+17.f+S*4,Y+5},{X+17.f+S*12,Y+25},{X+17.f,Y+18},S<0?Azure:Teal);
            Disk(X+17,Y,18,Gold,Brass,16);
            Disk(X+17,Y,15,Teal,Night,16);
            Star(X+17,Y,13,Light);
        }
        else
        {
            Diamond(X+12,Y,11,Saffron,1.34f);
            Diamond(X+12,Y,8,Sea,1.34f);
            Diamond(X+12,Y,4,Gold,1.34f);
        }
        const float Start=X+(View.Quest?47:36);
        const float Span=X+L.SpeechW-Start;
        const float Name=FMath::Min(Measure(View.Speaker,32),View.Role.IsEmpty()?Span:Span*.63f);
        Label(View.Speaker,Start,Y,32,Gold,Name);
        if(!View.Role.IsEmpty())
        {
            Diamond(Start+Name+17,Y+2,2.6f,Brass);
            Label(View.Role,Start+Name+34,Y+2,21,Mist,Span-Name-34);
        }
        const float Base=L.SpeechY+55;
        Line(X,Base-10,X+L.SpeechW,Base-10,Fade(Brass,.55f));
        Passage(View.Line,X,Base+L.SpeechRows*13.5f,L.SpeechW,L.SpeechRows,SpeechSize,Ivory);
    }

    void Reply(int32 I)
    {
        const FReply& B=L.Replies[I];
        const bool Hot=I==FMath::Clamp(View.Focus,0,L.Count-1);
        if(Folio::Iron())
        {
            const float X=B.X+23,Y=B.Y+.5f*B.H;
            Folio::Row(*this,B.X,B.Y,B.W,B.H,Hot,false);
            if(Hot)IronSpeech::Next(*this,B.X+B.W-16,Y,Light);
            if(View.Pad&&!Hot)Rect(X-4,Y,8,1.5f,Smoke);
            else Mid(View.Pad?FString(TEXT("A")):FString::FromInt(I+1),X,Y,20,Hot?Light:Gold,24);
            Passage(View.Choices[I],B.X+44,Y,B.W-ReplyInset,B.Lines,ReplySize,Hot?Light:Ivory);
            return;
        }
        if(Folio::On())
        {
            const float X=B.X+28,Y=B.Y+.5f*B.H;
            Folio::Row(*this,B.X,B.Y,B.W,B.H,Hot,false);
            if(Hot)Folio::Pointer(*this,B.X+B.W-15,Y,Gold,5);
            if(!Hot&&View.Pad)Diamond(X,Y,4,Gold);
            else
            {
                Disk(X,Y,15,Hot?Folio::Wax:Folio::Lapis,Hot?Folio::Rubric:Folio::Indigo,20);
                Arc(X,Y,15,0,360,Gold,1.1f,20);
                Mid(View.Pad?FString(TEXT("A")):FString::FromInt(I+1),X,Y,20,Ivory,23);
            }
            Passage(View.Choices[I],B.X+50,Y,B.W-ReplyInset-3,B.Lines,ReplySize,Hot?Gold:Ivory);
            return;
        }
        const FTint Border=Hot?Light:Fade(Saffron,.52f);
        const FTint Color=Hot?Night:Ivory;
        Cut(B.X,B.Y,B.W,B.H,Border,Hot?Honey:Fade(Brass,.43f));
        Cut(B.X+1.5f,B.Y+1.5f,B.W-3,B.H-3,Hot?Linen:Sea,Hot?Saffron:Night,6);
        const float X=B.X+24,Y=B.Y+B.H*.5f;
        if(View.Pad&&!Hot)Diamond(X,Y,4,Gold,1.35f);
        else
        {
            const FTint Fill=Hot?Lacquer:Teal;
            if(View.Pad)Disk(X,Y,14,Fill,Fill);
            else Cut(X-14,Y-14,28,28,Fill,Fill,6);
            Mid(View.Pad?FString(TEXT("A")):FString::FromInt(I+1),X,Y,21,Hot?Light:Gold,21);
        }
        Passage(View.Choices[I],B.X+49,Y,B.W-ReplyInset,B.Lines,ReplySize,Color);
        if(Hot)
        {
            const float A=B.X+B.W-14;
            Line(A-6,Y-6,A,Y,Lacquer,2.5f);
            Line(A,Y,A-6,Y+6,Lacquer,2.5f);
        }
    }

    void Hints()
    {
        const bool PT=View.PT,Pad=View.Pad;
        const float Y=L.H-21;
        const bool Iron=Folio::Iron();
        const float Space=FMath::Min(Iron?162.f:177.f,(L.W-38)/4);
        auto Hint=[&](int32 I,const TCHAR* Key,const TCHAR* Text,bool Direction=false)
        {
            const float Start=L.W-20-(4-I)*Space;
            const float Cap=Direction&&Pad?54.f:FMath::Max(28.f,Measure(Key,18)+(Iron?6.f:15.f));
            const float Words=FMath::Min(Measure(Text,19),Space-Cap-15);
            const float X=Start+(Space-Cap-Words-8)*.5f;
            if(Direction&&Pad)
            {
                DPad(*this,1,X+13,Y,Gold,22);
                DPad(*this,3,X+41,Y,Gold,22);
            }
            else
            {
                if(!Iron)Plate(X,Y-12,Cap,24,Brass,Night,4);
                Mid(Key,X+.5f*Cap,Y,18,Gold,Cap-6);
            }
            Label(Text,X+Cap+8,Y,19,Mist,Words);
        };
        if(Iron&&View.Quest&&!L.Stacked)
            Label(ChapterStory::Title(0,PT),29,Y,20,Azure,L.W-4*Space-67);
        else if(!L.Stacked&&View.Quest)
            Label(PT?TEXT("MISSÃO"):TEXT("QUEST"),29,Y,18,Gold,L.W-4*Space-67);
        if(L.Count>1)Hint(0,PT?TEXT("Setas"):TEXT("Arrows"),PT?TEXT("Escolher"):TEXT("Choose"),true);
        if(L.Count>0)Hint(1,Pad?TEXT("A"):TEXT("Enter"),PT?TEXT("Responder"):TEXT("Reply"));
        Hint(2,Pad?TEXT("B"):TEXT("Esc"),PT?TEXT("Sair"):TEXT("Leave"));
        Hint(3,TEXT("P"),PT?TEXT("English"):TEXT("Português"));
    }
};
}

void FStreetTalkView::Draw(AHUD& H,UCanvas& C)const
{
    if(C.SizeX<=0||C.SizeY<=0||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return;
    const RegiaStreetTalk::FLayout Layout(*this,C.SizeX,C.SizeY);
    RegiaStreetTalk::FConversation Panel(H,C,*this,Layout);
    Panel.Frame();
    Panel.Identity();
    for(int32 I=0;I<Layout.Count;++I)Panel.Reply(I);
    Panel.Hints();
    Panel.Flush();
}

int32 FStreetTalkView::ChoiceAt(float X,float Y,int32 W,int32 H)const
{
    if(W<=0||H<=0)return INDEX_NONE;
    const RegiaStreetTalk::FLayout Layout(*this,W,H);
    const float U=(X-Layout.Left)/Layout.K,V=(Y-Layout.Top)/Layout.K;
    for(int32 I=0;I<Layout.Count;++I)
        if(Layout.Replies[I].Contains(U,V))return I;
    return INDEX_NONE;
}

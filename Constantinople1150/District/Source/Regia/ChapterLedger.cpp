#include "ChapterLedger.h"
#include "ChapterState.h"
#include "ChapterStory.h"
#include "YardJournal.h"
#include "Folio.h"
#include "YardMenuArt.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

namespace RegiaLedger
{
using namespace RegiaYardUI;

enum ETarget : int32 { Main, Side, Knot, Back, Act, Track };
static constexpr int32 LastStep=8;
static constexpr int32 NumQuests=3;

struct FArea
{
    float X,Y,W,H;
    bool Has(float U,float V)const{return U>=X&&U<X+W&&V>=Y&&V<Y+H;}
};

// The register becomes a row of tabs above the leaf on narrow windows.
// Recreate the same boxes at input time so resizing cannot leave a stale
// button over a different action.
struct FLayout
{
    const bool Narrow,Dark;
    const float Height,K,Width,OX,OY,Seam,Nav,Span,PageX,PageY,PageW;

    FLayout(int32 W,int32 H):
        Narrow(W<H*1.13f),Dark(Folio::Iron()),Height(Narrow?1176.f:900.f),
        K(FMath::Min(W/(Narrow?774.f:1120.f),H/Height)),
        Width(FMath::Min(W/K,Narrow?1090.f:1460.f)),
        OX(.5f*(W-Width*K)),OY(.5f*(H-Height*K)),
        // In Iron the current task gets the wide left field. The queue sits
        // at the right edge, or above it on a tall display.
        Seam(Width*(Dark?.637f:.398f)),Nav(Dark&&!Narrow?Seam+23.f:53.f),
        Span(Narrow?Width-2*Nav:Dark?Width-Nav-48.f:Seam-Nav-29.f),
        PageX(Narrow||Dark?31.f:Seam+7.f),PageY(Narrow?312.f:36.f),
        PageW(Dark&&!Narrow?Seam-PageX-7.f:Width-PageX-31.f){}

    FArea Box(int32 Id,bool Toggle)const
    {
        if(Id==Back)return Narrow?FArea{Width-Nav-154,40,154,49}:FArea{Nav,766,Span,60};
        if(Id<NumQuests)
        {
            const float Pitch=(Span+10.f)/NumQuests;
            if(Narrow)return {Nav+Pitch*Id,103,Pitch-10,104};
            if(Dark)return {Nav,163.f+101*Id,Span,92};
            return {Nav,176.f+118*Id,Span,106};
        }
        const float X=PageX+39,Y=PageY+730,W=PageW-78;
        const float Tab=Toggle?W*.44f:0;
        if(Id==Track)return {X,Y,Tab,60};
        return {X+Tab+(Toggle?12:0),Y,W-Tab-(Toggle?12:0),60};
    }

    int32 Hit(float X,float Y,bool Toggle)const
    {
        for(int32 I=Main;I<=(Toggle?Track:Act);++I)
            if(Box(I,Toggle).Has((X-OX)/K,(Y-OY)/K))return I;
        return INDEX_NONE;
    }
};

static bool CanTrack(const FChapterState& State,int32 Quest)
{
    return Quest==Side&&State.Step>0&&!State.SideDone;
}

static int32 Action(const FChapterState& State,int32 Quest)
{
    if(Quest==Knot||State.Step<=0)return 2;
    if(Quest==Side)return State.SideDone?1:5;
    // Revisiting the quiet valley remains possible after the final tag.
    return 3;
}

static int32 Tracked(const FChapterState& State)
{
    if(State.Step<=0)return Knot;
    if(State.TracksSide&&!State.SideDone)return Side;
    return State.Step<LastStep?Main:INDEX_NONE;
}

#define LEDGER(En,Pt) (PT?TEXT(Pt):TEXT(En))

struct FBook final : FPaint
{
    const FTint Night=PanelTint(0x08151c,Ink);
    const FTint Teal=PanelTint(0x15373b,Slate);
    const FTint Jasper=PanelTint(0x275158,Mix(Slate,Mist,.14f));
    const FTint Linen=PanelTint(0xf5e7c8,Ivory);
    const FTint Ochre=PanelTint(0xc89e62,Honey);
    const FTint Russet=Folio::On()?Folio::Sepia:PanelTint(0x784120,Mix(Ink,Brass,.34f));
    const FTint Wine=Folio::On()?Folio::Rubric:PanelTint(0x782e2c,Mix(Ink,Rose,.13f));
    const FTint Sepia=Folio::On()?Folio::Sepia:PanelTint(0x4f3829,Mix(Ink,Brass,.20f));
    const FTint Pen=Folio::On()?Folio::Script:PanelTint(0x22272b,Ink);
    const FTint Laurel=Folio::On()?Folio::Verdigris:PanelTint(0x17574a,Mix(Ink,Up,.13f));

    const FLayout& Layout;
    const FChapterState& State;
    const FYardJournal& Journal;
    const bool PT,Pad;
    const int32 Quest,Over,Current;
    const float X,Y,W;

    FBook(AHUD& Owner,UCanvas& Canvas,const FLayout& L,const FChapterState& Chapter,
          const FYardJournal& Prologue,bool Language,bool UsingPad,int32 Selected,int32 Hot):
        FPaint(Owner,Canvas,L.K,L.OX,L.OY),Layout(L),State(Chapter),Journal(Prologue),
        PT(Language),Pad(UsingPad),Quest(Selected),Over(Hot),Current(Tracked(Chapter)),
        X(L.PageX+39),Y(L.PageY),W(L.PageW-78)
    {
        UseGuideType();
        FineLines=true;
    }

    int32 Total(int32 Id)const{return Id==Main?LastStep-1:Id==Side?3:5;}
    int32 Done(int32 Id)const
    {
        if(Id==Side)
        {
            const int32 Tags=State.Rescued;
            return (Tags&1)+((Tags>>1)&1)+((Tags>>2)&1);
        }
        return FMath::Clamp((Id==Main?State.Step:Journal.Stage)-1,0,Total(Id));
    }
    bool Locked(int32 Id)const{return Id!=Knot&&State.Step<=0;}
    FString Title(int32 Id)const
    {
        if(Id==Main)return ChapterStory::Heading(PT);
        if(Id==Side)return ChapterStory::SideTitle(PT);
        return Journal.Title.IsEmpty()?FString(LEDGER("The Blue Knot","O nó azul")):Journal.Title;
    }
    FString Objective(int32 Id)const
    {
        if(Locked(Id))
            return LEDGER("Finish The Blue Knot and choose whose name goes in the book.",
                          "Conclua O nó azul e escolha qual nome fica no livro.");
        if(Id==Knot)return Journal.Goal;
        if(Id==Side)
        {
            if(State.Step<3)
                return LEDGER("Defend the nave to reach the crypt. Then restore the three names.",
                              "Defenda a nave para chegar à cripta. Depois, devolva os três nomes.");
            if(State.SideDone)return ChapterStory::SideGoal(State.Rescued,PT);
            return LEDGER("Return the name tags to the shrouds in the crypt.",
                          "Devolva as placas com os nomes às mortalhas na cripta.");
        }
        if(State.Step>=LastStep)return ChapterStory::Line(LastStep,State.Path,State.Choice,PT);
        return ChapterStory::Objective(State.Step,PT);
    }

    // A fixed-height block preserves the whole clue in both typefaces.
    // Let a long paragraph use a smaller body size before fitting the last row.
    void Block(const FString& Text,float U,float V,float Wide,float High,float Size,FTint Color)
    {
        TArray<FString> Words,Rows;
        Text.ParseIntoArrayWS(Words);
        if(Words.IsEmpty())return;
        for(int32 Try=0;Try<=4;++Try)
        {
            Rows.Reset();
            FString Row;
            const int32 Limit=FMath::Max(1,FMath::FloorToInt(High/(Size*1.1f)));
            for(const FString& Word:Words)
            {
                FString Next=Row.IsEmpty()?Word:Row+TEXT(" ")+Word;
                if(!Row.IsEmpty()&&Measure(Next,Size)>Wide&&(Try<4||Rows.Num()+1<Limit))
                {
                    Rows.Add(MoveTemp(Row));
                    Row=Word;
                }
                else Row=MoveTemp(Next);
            }
            Rows.Add(MoveTemp(Row));
            if(Rows.Num()<=Limit||Try==4)break;
            Size-=1;
        }
        const float Pitch=FMath::Min(Size*1.17f,High/Rows.Num());
        float Base=V+.5f*(High-Pitch*(Rows.Num()-1));
        for(const FString& Row:Rows)
        {
            Label(Row,U,Base,Size,Color,Wide);
            Base+=Pitch;
        }
    }

    // Bell with a suspended clapper, three punched burial tags and the
    // linked cords of the original journal. Each has a different silhouette.
    void Badge(int32 Id,float U,float V,float Size)
    {
        FMark M(*this,U,V,Size);
        if(Id==Knot)
        {
            const FName Seal=Journal.Reward();
            M.Seal(Seal.IsNone()?FName("knot"):Seal);
            return;
        }
        if(Id==Side)
        {
            for(int32 I:{-1,1,0})
            {
                const float A=50+I*26,B=I?33.f:42.f;
                const auto Face=I?Pigment(0x94bdc0):Light;
                const auto Shade=I?Pigment(0x437981):Honey;
                M.L(50,9,A,B+7,Gold,2.6f);
                M.Q(A-10,B+8,A+10,B+8,A+10,B+48,A-10,B+48,Face,Shade);
                M.T(A-10,B+8,A+10,B+8,A,B-2,Face);
                M.Dot(A,B+7,3,Teal,Night);
                M.Jewel(A,B+25,4,Teal);
                M.L(A-5,B+36,A+5,B+36,Teal,2);
            }
            M.Dot(50,9,4,Light,Brass);
            return;
        }
        M.Arc(50,17,8,0,360,Gold,4,14);
        M.Dot(50,79,9,Light,Brass,16);
        M.Dot(50,46,23,Light,Brass,24);
        M.Q(27,44,73,44,77,65,23,65,Honey,Brass);
        M.Q(23,65,77,65,87,76,13,76,Gold,Brass);
        M.Q(38,40,45,30,42,65,31,65,Light,Honey);
        M.L(27,49,73,49,Gold,3);
        M.L(22,66,78,66,Light,2);
        M.L(14,77,86,77,Light,4);
        M.Jewel(51,56,4,Wine);
        for(int32 I:{-1,1})
        {
            M.L(50+I*32,29,50+I*38,23,Gold,3);
            M.L(50+I*34,43,50+I*44,42,Gold,3);
        }
    }

    void Binding()
    {
        const auto& L=Layout;
        const float A=L.PageX,B=L.PageY,C=L.PageW;
        if(L.Dark)
        {
            Folio::Shade(*this,.58f);
            Folio::Stone(*this,21,25,L.Width-42,L.Height-50,.986f);
            if(L.Narrow)
            {
                Rect(21,25,L.Width-42,284,Fade(Ink,.53f));
                Rect(43,309,L.Width-86,1,Fade(Edge,.65f));
            }
            else
            {
                Rect(L.Seam,25,L.Width-L.Seam-21,L.Height-50,Fade(Ink,.66f));
                Rect(L.Seam,58,1,L.Height-116,Fade(Edge,.52f));
            }
            return;
        }
        if(Folio::On())
        {
            Folio::Shade(*this,.59f);
            Folio::Book(*this,18,24,L.Width-36,L.Height-48);
            Folio::Leaf(*this,A,B,C,828,!L.Narrow);
            return;
        }
        const float Wide=L.Width-36,Tall=L.Height-48;
        Rect(-Left/Scale,-Top/Scale,L.Width+2*Left/Scale,L.Height+2*Top/Scale,Fade(Night,.65f));
        Cut(11,26,Wide+14,Tall+12,Fade(Night,.4f),Fade(Night,.82f),24);
        Cut(18,24,Wide,Tall,Gold,Brass,17);
        Cut(20,26,Wide-4,Tall-4,Teal,Night,16);
        Gradient(22,47,33,Tall-46,Fade(Jasper,.64f),Fade(Jasper,0),true);
        for(int32 I=0;I<29;++I)
        {
            const float V=55+(Tall-62)*I/28;
            if(I%4)Line(30,V-4,34,V+4,Fade(Gold,.47f),1.2f);
            else
            {
                Diamond(32,V,5,Brass,1.6f);
                Diamond(32,V,3,Teal,1.6f);
                Diamond(32,V,1.3f,Light);
            }
        }
        // A pair of visible leaf edges under the ruled page.
        Cut(A-3,B+6,C+8,828,Ochre,Brass,10);
        Cut(A-1,B+3,C+4,828,Linen,Ochre,9);
        Cut(A,B,C,828,Linen,Pigment(0xeed8b2),8);
        Gradient(A,B+9,38,810,Fade(Russet,.21f),Fade(Russet,0),true);
        Gradient(A+C-23,B+9,23,810,Fade(Russet,0),Fade(Russet,.13f),true);
        for(float U:{A+17,A+C-17})
        {
            Line(U,B+19,U,B+809,Fade(Russet,.54f));
            for(float V:{B+17,B+811})Diamond(U,V,4.3f,Russet);
        }
        for(float V:{B+17,B+811})Line(A+19,V,A+C-19,V,Fade(Russet,.54f));
        if(!L.Narrow)
        {
            Gradient(A-26,B,25,828,Fade(Night,0),Night,true);
            for(float V:{B+60,B+85,B+403,B+425,B+743,B+768})
            {
                for(float U:{A-14,A+9})Disk(U,V,4,Pen,Brass,10);
                Line(A-14,V,A+9,V,Brass,4);
                Line(A-14,V-1,A+9,V-1,Light,1.3f);
            }
        }
    }

    void Tab(int32 Id)
    {
        const FArea B=Layout.Box(Id,false);
        const int32 Count=Total(Id),Made=Done(Id);
        const bool Selected=Quest==Id,Hot=Over==Id,Small=Layout.Narrow;
        const bool Complete=Count==Made;
        const auto Accent=Selected?Light:Hot?Gold:Fade(Mist,.72f);
        if(Folio::On())Folio::Row(*this,B.X,B.Y,B.W,B.H,Selected,Hot);
        else
        {
            const auto Fill=Selected?Jasper:Hot?Teal:Night;
            Cut(B.X,B.Y,B.W,B.H,Selected?Gold:Hot?Mist:Edge,Selected?Brass:Edge,8);
            Cut(B.X+1.5f,B.Y+1.5f,B.W-3,B.H-3,Fill,Mix(Fill,Night,.56f),7);
            if(Selected)
            {
                Line(B.X,B.Y+13,B.X,B.Y+B.H-13,Gold,3);
                Diamond(B.X,B.Y+B.H*.5f,6,Light,1.55f);
            }
        }
        if(!Small&&!Layout.Dark)Badge(Id,B.X+44,B.Y+52,64);
        const float U=B.X+(Small?14:Layout.Dark?18:87),R=B.X+B.W-15,Room=R-U;
        const TCHAR* Kind=Id==Main?LEDGER("MAIN QUEST","MISSÃO PRINCIPAL"):
            Id==Side?LEDGER("OPTIONAL","OPCIONAL"):LEDGER("PROLOGUE","PRÓLOGO");
        Label(Kind,U,B.Y+20,17,Selected?Gold:Mist,Room-48);
        End(FString::Printf(TEXT("%d / %d"),Made,Count),R,B.Y+20,17.5f,Complete?Up:Ivory,44);
        Label(Title(Id),U,B.Y+47,Small?25.f:30.f,Layout.Dark&&Locked(Id)?Mist:Ivory,Room);
        const bool Following=Current==Id;
        const TCHAR* Status=Locked(Id)?LEDGER("Locked","Bloqueada"):Complete?
            (Id==Knot?LEDGER("Complete","Concluído"):LEDGER("Complete","Concluída")):
            Following?LEDGER("Tracked","Em foco"):Made>0?LEDGER("In progress","Em andamento"):
            LEDGER("Available","Disponível");
        if(Layout.Dark)
        {
            const auto C=Complete?Up:Following?(Id==Side?Azure:Gold):Mist;
            if(Following)Diamond(U+6,B.Y+80,5,C);
            Label(Status,U+(Following?19:0),B.Y+80,18,C,Room-22);
            return;
        }
        if(Following)Star(U+7,B.Y+76,7,Gold);
        Label(Status,U+(Following?20:0),B.Y+76,18,Following?Gold:Complete?Up:Mist,Room-22);
        const float Pitch=(Room+4)/Count;
        for(int32 I=0;I<Count;++I)
        {
            const bool Recorded=Id==Side?(State.Rescued&(1<<I))!=0:I<Made;
            Rect(U+I*Pitch,B.Y+92,Pitch-4,3,Recorded?Complete?Up:Gold:Fade(Accent,.32f));
        }
    }

    void Register()
    {
        const auto& L=Layout;
        const float U=L.Nav,Room=L.Span;
        if(L.Narrow)
        {
            Label(LEDGER("Campaign","Campanha"),U,65,39,Ivory,Room*.39f);
            Mid(Pad?LEDGER("D-pad to browse","Direcional para navegar"):
                LEDGER("Arrows to browse","Setas para navegar"),U+Room*.54f,L.Dark&&!Pad?51:66,19,Mist,Room*.3f);
            if(L.Dark&&!Pad)
                Mid(PT?TEXT("P    English"):TEXT("P    Português"),U+Room*.54f,77,18,Gold,Room*.3f);
        }
        else if(L.Dark)
        {
            Label(LEDGER("QUESTS","MISSÕES"),U,69,19,Gold,Room);
            Label(LEDGER("Campaign","Campanha"),U,112,42,Ivory,Room);
            Rect(U,146,Room,1,Edge);
        }
        else
        {
            Label(LEDGER("CONSTANTINOPLE   ·   1150","CONSTANTINOPLA   ·   1150"),U,70,18,Gold,Room-76);
            Label(LEDGER("Campaign","Campanha"),U,116,49,Ivory,Room-79);
            if(Folio::On())
            {
                Folio::Seal(*this,U+Room-38,99,32);
                Folio::Band(*this,U,155,Room,Folio::Foil,.81f);
            }
            else
            {
                FMark(*this,U+Room-38,98,78).Signet();
                FlowerRule(U,155,Room);
            }
        }
        for(int32 I=0;I<NumQuests;++I)Tab(I);
        const bool Temporary=!State.Writable||!Journal.Writable;
        const float V=L.Narrow?232.f:L.Dark?514.f:565.f;
        const bool All=State.Step>=LastStep&&State.SideDone;
        const bool Context=Folio::On()&&Current==Quest;
        const auto Heading=Context?(Quest==Knot&&!Journal.Voice.IsEmpty()?Journal.Voice.ToUpper():
            FString(LEDGER("WHY IT MATTERS","POR QUE IMPORTA"))):
            All?LEDGER("COMPLETE","CONCLUÍDA"):
            Current==INDEX_NONE?LEDGER("NO QUEST TRACKED","NENHUMA MISSÃO EM FOCO"):
            LEDGER("TRACKED OBJECTIVE","OBJETIVO EM FOCO");
        const float Offset=L.Dark?0.f:33.f;
        if(!L.Dark)Star(U+11,V,11,Gold);
        Label(Heading,U+Offset,V,18,Gold,Temporary&&L.Narrow?Room*.47f-Offset:Room-Offset);
        FString Text=All?FString(LEDGER("Chapter closed. All three names restored.",
                                            "Capítulo concluído e três nomes recuperados.")):
            Current==INDEX_NONE?FString(LEDGER("Select the optional quest to return for the missing names.",
                                            "Escolha a missão opcional para buscar os nomes que faltam.")):
            Objective(Current);
        if(Context)
        {
            if(Quest==Knot&&!Journal.Line.IsEmpty())Text=Journal.Line;
            if(Quest==Main)Text=State.Step>=7?
                LEDGER("The bell is silent. The wheat claim bears a dead man’s name.",
                    "O sino se calou. A ordem de retirada traz o nome de um morto."):
                LEDGER("At dusk the dead leave the church. The upper valley bolts its doors until dawn.",
                    "Ao anoitecer, os mortos saem da igreja. No alto do vale, as portas ficam trancadas até o amanhecer.");
            if(Quest==Side)Text=LEDGER("Three cut cords. Each tag belongs to someone buried beneath the church.",
                "Três cordões cortados. Cada placa pertence a alguém sepultado sob a igreja.");
        }
        if(L.Dark)Folio::TextBlock(*this,Text,U,V+18,Room,L.Narrow?50.f:116.f,20.5f,Mist,0,false);
        else Block(Text,U,V+13,Room,L.Narrow?54.f:94.f,L.Narrow?20.f:22.f,Ivory);
        if(Temporary)
        {
            const FString Notice=State.Recovered?
                LEDGER("Backup restored. Progress is temporary.","Cópia restaurada. Progresso temporário."):
                LEDGER("Saving unavailable. Progress is temporary.",
                       "Não foi possível salvar. O progresso é temporário.");
            if(L.Narrow)End(Notice,U+Room,V,17,Down,Room*.5f);
            else if(L.Dark)Folio::TextBlock(*this,Notice,U,656,Room,44,18,Down);
            else Label(Notice,U,687,18,Down,Room);
        }
        if(!L.Narrow)
        {
            Rule(U,708,Room,Brass);
            if(Pad)
            {
                DPad(*this,1,U+17,736,Gold);
                DPad(*this,3,U+48,736,Gold);
                Label(LEDGER("Browse quests","Navegar pelas missões"),U+75,736,19,Mist,Room-75);
            }
            else
            {
                Label(LEDGER("Up / Down    Browse","Cima / Baixo    Navegar"),U,736,19,Mist,Room-102);
                End(PT?TEXT("P    English"):TEXT("P    Português"),U+Room,736,19,Gold,97);
            }
        }
    }

    FString Dest()const
    {
        if(Locked(Quest))return LEDGER("After The Blue Knot","Depois de O nó azul");
        if(Quest==Knot)
        {
            if(Journal.Stage==3)return LEDGER("Bronze Yard   ·   Leon","Pátio de Bronze   ·   Leão");
            if(Journal.Stage==2)return LEDGER("Mese bakery   ·   Bread seller","Padaria da Mese   ·   Vendedor de pão");
            if(Layout.Dark&&Journal.Stage==5)return Journal.Meeting=="Anna"?
                LEDGER("At the well   ·   Anna","No poço   ·   Anna"):
                LEDGER("At the well   ·   Leontios","No poço   ·   Leontios");
            if(Journal.Stage>=5)return LEDGER("The baker’s case","O caso do padeiro");
            return LEDGER("At the well   ·   Anna or Leontios","No poço   ·   Anna ou Leontios");
        }
        if(Quest==Side&&State.Step>=3)return LEDGER("Saint Thekla’s   ·   Burial shrouds","Santa Tecla   ·   Mortalhas");
        if(State.Step==1)return LEDGER("Upper Lykos Valley   ·   Saint Thekla’s","Alto vale do Lico   ·   Santa Tecla");
        if(State.Step==2)return LEDGER("Saint Thekla’s   ·   Nave","Santa Tecla   ·   Nave");
        if(State.Step>=LastStep)return LEDGER("Upper Lykos Valley","Alto vale do Lico");
        return LEDGER("Saint Thekla’s   ·   Crypt","Santa Tecla   ·   Cripta");
    }
    FString NextTask()const
    {
        if(Locked(Quest))return LEDGER("Before you can begin","Antes de começar");
        if(Done(Quest)==Total(Quest))return LEDGER("Resolution","Desfecho");
        if(Quest==Main)return ChapterStory::Title(State.Step,PT);
        if(Quest==Knot)return Journal.Chapter.IsEmpty()?FString(LEDGER("Next step","Próximo passo")):Journal.Chapter;
        if(State.Step==1)return LEDGER("Reach Saint Thekla’s","Chegue a Santa Tecla");
        if(State.Step==2)return LEDGER("Defend the nave","Defenda a nave");
        const int32 Count=Done(Side);
        if(Count==2)
        {
            for(int32 I=0;I<3;++I)if(!(State.Rescued&(1<<I)))
                return FString(LEDGER("Recover the name of ","Recupere o nome de "))+ChapterStory::NameTag(I,PT);
        }
        return Count==0?LEDGER("Find the three shrouds","Encontre as três mortalhas"):
            LEDGER("Two names remain","Faltam dois nomes");
    }

    void QuestDetail()
    {
        const bool Complete=Done(Quest)==Total(Quest);
        const bool Following=Quest==Current;
        const auto Tint=Quest==Side?Azure:Gold;
        const auto Group=Quest==Main?LEDGER("MAIN QUEST","MISSÃO PRINCIPAL"):
            Quest==Side?LEDGER("OPTIONAL","OPCIONAL"):LEDGER("PROLOGUE","PRÓLOGO");
        const auto Status=Locked(Quest)?LEDGER("Locked","Bloqueada"):
            Complete?(Quest==Knot?LEDGER("Complete","Concluído"):LEDGER("Complete","Concluída")):
            Following?LEDGER("Tracked","Em foco"):Done(Quest)>0?LEDGER("In progress","Em andamento"):
            LEDGER("Available","Disponível");
        Label(Group,X,Y+36,19,Tint,W*.58f);
        End(Status,X+W,Y+36,20,Complete?Up:Following?Tint:Mist,W*.40f);
        Label(Title(Quest),X,Y+85,48,Ivory,W);
        Label(Dest(),X,Y+132,22,Mist,W);
        Rect(X,Y+159,W,1,Fade(Edge,.77f));
        if(Following)Diamond(X+7,Y+198,6,Tint);
        Label(NextTask(),X+(Following?24:0),Y+198,31,Tint,W-24);
        Folio::TextBlock(*this,Objective(Quest),X,Y+226,W,72,23,Ivory,0,false);
    }

    void Illumination()
    {
        const auto Subject=Quest==Knot?Folio::EPlate::Knot:Quest==Side?Folio::EPlate::Names:Folio::EPlate::Bell;
        const float A=Layout.PageX+11,Span=Layout.PageW-22;
        const bool Finished=Done(Quest)==Total(Quest);
        const bool Sealed=Locked(Quest);
        const bool Following=Quest==Current;
        const auto Status=Sealed?LEDGER("LOCKED","BLOQUEADA"):Finished?LEDGER("OUTCOME","DESFECHO"):
            Following?LEDGER("TRACKED","EM FOCO"):Done(Quest)>0?LEDGER("IN PROGRESS","EM ANDAMENTO"):
            LEDGER("AVAILABLE","DISPONÍVEL");
        const auto Kind=Quest==Knot?LEDGER("PROLOGUE","PRÓLOGO"):Quest==Side?LEDGER("OPTIONAL","OPCIONAL"):
            LEDGER("MAIN QUEST","MISSÃO PRINCIPAL");
        Rect(A,Y+11,Span,183,Folio::Indigo);
        Folio::Print(*this,Subject,A,Y+11,Span,183,.5f,.48f);
        Gradient(A,Y+11,Span,183,Fade(Folio::Indigo,.88f),Fade(Folio::Indigo,0),true);
        Gradient(A,Y+11,Span,183,Fade(Folio::Indigo,0),Fade(Folio::Indigo,.91f));
        Folio::Border(*this,A,Y+11,Span,183,Brass);
        Folio::Bookmark(*this,X+1,Y+11,57,82,Folio::Wax);
        Badge(Quest,X+29,Y+45,51);
        Label(FString(Kind)+TEXT("     ·     ")+Status,X+79,Y+46,18,Light,W-85);
        Label(Title(Quest),X,Y+121,49,Ivory,W);
        Label(Dest(),X+2,Y+168,21,Gold,W-4);
        const FString Caption=NextTask();
        Label(Caption,X,Y+224,30,Folio::Rubric,W-8);
        Folio::TextBlock(*this,Objective(Quest),X,Y+244,W,58,21,Folio::Script);
    }

    void Heading()
    {
        if(Layout.Dark){QuestDetail();return;}
        if(Folio::On()){Illumination();return;}
        const bool Finish=Done(Quest)==Total(Quest);
        FString Kind=Locked(Quest)?LEDGER("REQUIRES THE PROLOGUE","REQUER O PRÓLOGO"):
            Finish?LEDGER("OUTCOME","DESFECHO"):Quest==Main?LEDGER("CHAPTER I","CAPÍTULO I"):
            Quest==Side?LEDGER("OPTIONAL QUEST","MISSÃO OPCIONAL"):LEDGER("PROLOGUE","PRÓLOGO");
        if(Quest!=Knot)Kind+=LEDGER("    ·    UPPER LYKOS VALLEY","    ·    ALTO VALE DO LICO");
        const FString Caption=Locked(Quest)?Title(Quest):Quest==Knot?Journal.Chapter:
            Quest==Main?ChapterStory::Title(State.Step,PT):Title(Quest);
        Label(Kind,X,Y+52,18.5f,Wine,W-110);
        Label(Caption,X-1,Y+96,44,Pen,W-106);
        const float M=X+W-46;
        Cut(M-38,Y+17,76,90,Wine,Pigment(0x542025),2);
        Tri({M-38,Y+106},{M,Y+106},{M-38,Y+128},Pigment(0x542025));
        Tri({M+38,Y+106},{M,Y+106},{M+38,Y+128},Pigment(0x542025));
        for(int32 Sign:{-1,1})Line(M+Sign*32,Y+18,M+Sign*32,Y+116,Ochre,1.1f);
        Badge(Quest,M,Y+67,68);
        const float Depth=110;
        Rect(X,Y+135,3,Depth,Fade(Wine,.74f));
        // The register always carries the tracked instruction. Use its own
        // leaf for context, and show the next instruction on other leaves.
        FString Passage=Objective(Quest);
        if(Quest==Current)
        {
            if(Quest==Knot&&!Journal.Line.IsEmpty())Passage=Journal.Line;
            if(Quest==Main&&State.Step>=7)
                Passage=LEDGER("The bell is silent. The wheat claim bears a dead man’s name.",
                               "O sino se calou. A ordem de retirada traz o nome de um morto.");
            else if(Quest==Main&&State.Step>0)
                Passage=LEDGER("At dusk the dead leave the church. People in the upper valley bolt their doors until dawn.",
                               "Ao anoitecer, os mortos saem da igreja. No alto do vale, os moradores trancam as portas até o amanhecer.");
            if(Quest==Side)
                Passage=LEDGER("Three shrouds, three cut cords. Each tag belongs to someone buried beneath the church.",
                               "Três mortalhas, três cordões cortados. Cada placa pertence a alguém sepultado sob a igreja.");
        }
        Block(Passage,X+18,Y+133,W-22,Depth+4,24,Pen);
    }

    void Progress()
    {
        const int32 Count=Total(Quest),Made=Done(Quest);
        if(Layout.Dark)
        {
            const auto Tint=Quest==Side?Azure:Gold;
            Label(Quest==Side?LEDGER("BURIAL TAGS","PLACAS FUNERÁRIAS"):LEDGER("PROGRESS","PROGRESSO"),
                X,Y+312,18,Mist,W-92);
            End(FString::Printf(TEXT("%d / %d"),Made,Count),X+W,Y+312,19,Mist,86);
            Rect(X,Y+333,W,1,Fade(Edge,.7f));
            const float Step=235.f/Count;
            for(int32 I=0;I<Count;++I)
            {
                const float V=Y+338+(I+.5f)*Step;
                const bool Recorded=Quest==Side?(State.Rescued&(1<<I))!=0:I<Made;
                const bool Active=Quest!=Side&&I==Made&&!Locked(Quest);
                if(Active)Gradient(X,V-15,W,30,Fade(Tint,.1f),Fade(Tint,0),true);
                if(Recorded)
                {
                    Line(X+9,V,X+14,V+5,Up,1.8f);
                    Line(X+14,V+5,X+23,V-5,Up,1.8f);
                }
                else
                {
                    Diamond(X+16,V,7,Active?Tint:Smoke);
                    if(!Active)Diamond(X+16,V,5,Slate);
                }
                const FString Name=Quest==Side?ChapterStory::NameTag(I,PT):
                    Quest==Main?ChapterStory::Title(I+1,PT):
                    Journal.Marks.IsValidIndex(I)?Journal.Marks[I]:FString::FromInt(I+1);
                Label(Name,X+37,V,Quest==Side?27.f:21.f,Active?Light:Recorded?Mist:Smoke,
                    Quest==Side?W*.47f:W-(Active?148:41));
                if(Quest==Side)
                    End(Recorded?LEDGER("Name restored","Nome devolvido"):LEDGER("Missing tag","Sem placa"),
                        X+W,V,20,Recorded?Up:Tint,W*.42f);
                else if(Active)End(LEDGER("Current","Atual"),X+W,V,18,Tint,99);
            }
            return;
        }
        const float TopY=Y+(Folio::On()?323:274);
        Label(Quest==Side?LEDGER("BURIAL TAGS","PLACAS FUNERÁRIAS"):LEDGER("STEPS","ETAPAS"),
              X,TopY,18,Wine,W-99);
        End(FString::Printf(TEXT("%d / %d"),Made,Count),X+W,TopY,19,Sepia,76);
        Line(X,TopY+18,X+W,TopY+18,Fade(Russet,.55f));
        const float Pitch=(Folio::On()?223.f:267.f)/Count,V0=TopY+23+Pitch*.5f;
        if(Quest!=Side)Line(X+20,V0,X+20,V0+(Count-1)*Pitch,Fade(Russet,.62f),1.5f);
        for(int32 I=0;I<Count;++I)
        {
            const float V=V0+I*Pitch,U=X+20;
            const bool Recorded=Quest==Side?(State.Rescued&(1<<I))!=0:I<Made;
            const bool Active=Quest!=Side&&I==Made&&!Locked(Quest);
            if(Active)Cut(X,V-Pitch*.44f,W,Pitch*.88f,Fade(Ochre,.48f),Fade(Ochre,.21f),5);
            else if(Quest==Side&&I)Rule(X,V-Pitch*.5f,W,Fade(Russet,.65f));
            if(Recorded)
            {
                Disk(U,V,11,Laurel,Teal,18);
                Line(U-5,V,U-1,V+4,Ivory,2.1f);
                Line(U-1,V+4,U+6,V-4,Ivory,2.1f);
            }
            else if(Active)
            {
                Diamond(U,V,14,Wine);
                Diamond(U,V,8,Gold);
                Diamond(U,V,4,Wine);
            }
            else
            {
                Diamond(U,V,8,Russet);
                Diamond(U,V,5,Linen);
            }
            if(Quest==Side)
            {
                Label(ChapterStory::NameTag(I,PT),X+51,V,31,Pen,W*.45f);
                End(Recorded?LEDGER("Name restored","Nome devolvido"):LEDGER("Missing tag","Sem placa"),
                    X+W-10,V,21,Recorded?Laurel:Sepia,W*.41f);
            }
            else
            {
                const FString Name=Quest==Main?ChapterStory::Title(I+1,PT):
                    Journal.Marks.IsValidIndex(I)?Journal.Marks[I]:FString::FromInt(I+1);
                Label(Name,X+47,V,Quest==Main?21.5f:24.f,Active?Wine:Recorded?Laurel:Sepia,W-166);
                if(Active)End(LEDGER("Current","Atual"),X+W-13,V,18.5f,Wine,98);
            }
        }
    }

    void Payoff()
    {
        const bool Complete=Done(Quest)==Total(Quest);
        const float V=Y+580;
        const auto Frame=Fade(Russet,.76f);
        if(Layout.Dark)Rect(X,V,W,1,Fade(Edge,.7f));
        else if(Folio::On())
        {
            Rect(X,V,W,126,Fade(Folio::Sepia,.069f));
            Rect(X,V,4,126,Complete?Folio::Verdigris:Folio::Wax);
        }
        else
        {
            Cut(X,V,W,126,Frame,Frame,8);
            Cut(X+1.3f,V+1.3f,W-2.6f,123.4f,Linen,Pigment(0xebd4ac),7);
        }
        FString Detail;
        if(Quest==Knot)
        {
            if(Complete)Detail=Journal.Path==1?
                LEDGER("Balance seal. Greater poise and lower guard cost.",
                       "Selo da balança. Mais firmeza e menor custo de guarda."):
                LEDGER("Knot seal. Recover mana and stamina more quickly.",
                       "Selo do nó. Recupere mana e vigor mais rápido.");
            else Detail=LEDGER("Choose a seal for the Bronze Yard and open Chapter I.",
                               "Escolha um selo para o Pátio de Bronze e abra o capítulo I.");
        }
        else if(Quest==Side)
            Detail=Complete?LEDGER("All three shrouds bear a name again.",
                                   "As três mortalhas voltaram a ter nome."):
                LEDGER("Give each soul a name. You can return to the crypt after the chapter ends.",
                       "Devolva o nome a cada alma. Você pode voltar à cripta após o fim do capítulo.");
        else if(Complete)Detail=ChapterStory::Consequence(State.Choice,PT);
        else if(Locked(Quest))Detail=LEDGER("Your decision at the well follows you to the church.",
                                         "Sua decisão no poço terá consequências na igreja.");
        else Detail=LEDGER("Decide the fate of the wheat and uncover a lead for the next chapter.",
                           "Decida o destino do trigo e descubra uma pista para o próximo capítulo.");
        if(Layout.Dark)
        {
            Label(Complete?LEDGER("RESULT","RESULTADO"):LEDGER("WHAT’S AT STAKE","O QUE ESTÁ EM JOGO"),
                X,V+28,18,Complete?Up:Gold,W);
            Folio::TextBlock(*this,Detail,X,V+47,W,85,21,Ivory,0,false);
            return;
        }
        Label(Complete?LEDGER("RESULT","RESULTADO"):LEDGER("WHAT’S AT STAKE","O QUE ESTÁ EM JOGO"),
              X+20,V+25,18,Wine,W-40);
        Block(Detail,X+20,V+39,W-40,76,21,Pen);
    }

    void Button(int32 Id,const FString& Key,const FString& Caption)
    {
        const FArea B=Layout.Box(Id,CanTrack(State,Quest));
        const bool Hot=Over==Id,Primary=Id==Act;
        if(Folio::On())
        {
            const auto Colour=Folio::Button(*this,B.X,B.Y,B.W,B.H,Hot,true,Primary,Id!=Back);
            const float KeyWidth=FMath::Max(29.f,Measure(Key,18)+12.f);
            const float TextWidth=FMath::Min(Measure(Caption,21),B.W-KeyWidth-30);
            const float U=B.X+(B.W-KeyWidth-TextWidth-10)*.5f,V=B.Y+B.H*.5f;
            Folio::Border(*this,U,V-13,KeyWidth,26,Fade(Colour,.77f));
            Mid(Key,U+KeyWidth*.5f,V,18,Colour,KeyWidth-6);
            Label(Caption,U+KeyWidth+10,V,21,Colour,TextWidth);
            return;
        }
        const auto Outline=Hot?Light:Id==Back?Brass:Sepia;
        const auto Fill=Primary?Wine:Id==Back?Teal:Sepia;
        const auto Body=Hot?Mix(Fill,Gold,.13f):Fill;
        Cut(B.X,B.Y,B.W,B.H,Outline,Hot?Gold:Outline,8);
        Cut(B.X+1.7f,B.Y+1.7f,B.W-3.4f,B.H-3.4f,Body,Mix(Body,Night,.26f),7);
        const float Chip=FMath::Max(30.f,Measure(Key,17.5f)+16.f);
        const float Size=Primary?23.f:21.f;
        const float Words=FMath::Min(Measure(Caption,Size),B.W-Chip-37);
        const float U=B.X+.5f*(B.W-Chip-11-Words),V=B.Y+.5f*B.H;
        Plate(U,V-14,Chip,28,Gold,Body,4);
        Mid(Key,U+.5f*Chip,V,17.5f,Light,Chip-7);
        Label(Caption,U+Chip+11,V,Size,Ivory,Words);
    }
    void Read()
    {
        Binding();
        Register();
        Heading();
        Progress();
        Payoff();
        Button(Back,Pad?TEXT("B"):TEXT("Esc"),LEDGER("Return","Voltar"));
        if(CanTrack(State,Quest))
            Button(Track,Pad?TEXT("X"):TEXT("T"),State.TracksSide?LEDGER("Stop tracking","Tirar do foco"):
                LEDGER("Track quest","Pôr em foco"));
        const int32 Result=Action(State,Quest);
        const TCHAR* LabelText=Result==2?LEDGER("Read The Blue Knot","Ler O nó azul"):
            Result==1?(Layout.Dark?LEDGER("Return to the street","Voltar à rua"):LEDGER("Close book","Fechar livro")):
            Result==5&&State.Step==1?LEDGER("Travel to the valley","Ir ao vale"):
            Result==5&&State.Step==2?LEDGER("Defend the nave","Defender a nave"):
            Result==5?LEDGER("Return to the crypt","Voltar à cripta"):
            State.Step>=LastStep?LEDGER("Revisit the valley","Voltar ao vale"):
            State.Step==1?LEDGER("Begin chapter","Iniciar capítulo"):LEDGER("Resume chapter","Retomar capítulo");
        Button(Act,Pad?TEXT("A"):TEXT("Enter"),LabelText);
        Flush();
    }
};
#undef LEDGER
}

void FChapterLedger::Show(bool UsingPad,const FChapterState& Chapter)
{
    Open=true;
    Pad=UsingPad;
    Hover=INDEX_NONE;
    const int32 Page=RegiaLedger::Tracked(Chapter);
    Focus=Page==INDEX_NONE?RegiaLedger::Main:Page;
}

void FChapterLedger::Draw(AHUD& Hud,UCanvas& Canvas,bool PT,const FChapterState& Chapter,const FYardJournal& Journal)
{
    if(!Open||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||Canvas.SizeX<=0||Canvas.SizeY<=0)return;
    const RegiaLedger::FLayout L(Canvas.SizeX,Canvas.SizeY);
    RegiaLedger::FBook(Hud,Canvas,L,Chapter,Journal,PT,Pad,FMath::Clamp(Focus,0,RegiaLedger::NumQuests-1),
                       Pad?INDEX_NONE:Hover).Read();
}

int32 FChapterLedger::Handle(APlayerController& PC,const FChapterState& Chapter,const FYardJournal&)
{
    using namespace RegiaLedger;
    if(!Open)return 0;
    Focus=FMath::Clamp(Focus,0,NumQuests-1);
    auto Press=[&PC](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    if(Press(EKeys::Escape)||Press(EKeys::RightMouseButton)||Press(EKeys::Gamepad_FaceButton_Right)||
       Press(EKeys::J)||Press(EKeys::Tab)||Press(EKeys::Gamepad_Special_Left))return 1;
    const bool Toggle=CanTrack(Chapter,Focus);
    const bool Click=Press(EKeys::LeftMouseButton);
    float MX=0,MY=0;
    int32 Width=0,Height=0;
    PC.GetViewportSize(Width,Height);
    Hover=Width>0&&Height>0&&PC.GetMousePosition(MX,MY)?
        FLayout(Width,Height).Hit(MX,MY,Toggle):INDEX_NONE;
    if(Click)
    {
        Pad=false;
        if(Hover>=Main&&Hover<=Knot)Focus=Hover;
        else if(Hover==Back)return 1;
        else if(Hover==Track&&Toggle)return 4;
        else if(Hover==Act)return Action(Chapter,Focus);
        return 0;
    }
    const bool Prev=Press(EKeys::Gamepad_DPad_Up)||Press(EKeys::Gamepad_DPad_Left);
    const bool Next=Press(EKeys::Gamepad_DPad_Down)||Press(EKeys::Gamepad_DPad_Right);
    const bool Before=Prev||Press(EKeys::Up)||Press(EKeys::Left)||Press(EKeys::MouseScrollUp);
    const bool After=Next||Press(EKeys::Down)||Press(EKeys::Right)||Press(EKeys::MouseScrollDown);
    if(Before||After)
    {
        Pad=Prev||Next;
        Focus=(Focus+NumQuests+(After?1:-1))%NumQuests;
        return 0;
    }
    const bool ControllerTrack=Press(EKeys::Gamepad_FaceButton_Left);
    if(ControllerTrack||Press(EKeys::T))
    {
        Pad=ControllerTrack;
        return Toggle?4:0;
    }
    const bool Accept=Press(EKeys::Gamepad_FaceButton_Bottom);
    if(Accept||Press(EKeys::Enter)||Press(EKeys::E))
    {
        Pad=Accept;
        return Action(Chapter,Focus);
    }
    return 0;
}

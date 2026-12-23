// The street stays live. Keep these strips outside the sight line and
// the bottom-centre space reserved for interactions. Nothing here pauses,
// travels or writes a profile.
namespace RegiaGuide::Street
{
using namespace RegiaYardUI;
using RegiaStreetUI::Prompt;
using RegiaStreetUI::Strip;
using RegiaStreetUI::Badge;

struct FCaption
{
    const TCHAR* EN;
    const TCHAR* BR;
    const TCHAR* In(bool PT)const{return PT?BR:EN;}
};
struct FView
{
    FCaption Title,Body;
};
#include "IronGuideText.inl"

static void Opening(AHUD& Hud,UCanvas& Canvas,const ADistrictMode& M)
{
    if(M.bFlying||M.Trade.bInReach||M.Trade.Reminder>0||M.FlightNotice>0||M.ArrivalFade>0)return;
    const bool PT=M.bPortuguese;
    const float K=FMath::Min(Canvas.SizeY/864.f,Canvas.SizeX/1090.f);
    if(K<=0)return;
    FPaint P(Hud,Canvas,K,0,float(Canvas.SizeY));
    P.UseGuideType();
    const float A=FMath::Min(1.f,M.Intro*2);
    // Anchor the city name to the path, leaving the active map and the
    // architecture visible. Scale with the short side on portrait displays.
    const float X=46.f;
    const auto Name=M.Area>=0&&M.Area<int32(UE_ARRAY_COUNT(Titles))?Titles[M.Area].In(PT):
        M.IsManganaHome()?TEXT("Mangana"):
        M.IsFirstHill()?(PT?TEXT("Primeira Colina"):TEXT("First Hill")):(PT?TEXT("Santa Sofia"):TEXT("Hagia Sophia"));
    P.Gradient(0,-213,365,213,Fade(Ink,.84f*A),Fade(Ink,.96f*A));
    P.Quad({365,-213},{645,-213},{645,0},{365,0},Fade(Ink,.84f*A),Fade(Ink,0),Fade(Ink,0),Fade(Ink,.96f*A));
    P.Label(PT?TEXT("CONSTANTINOPLA   ·   1150"):TEXT("CONSTANTINOPLE   ·   1150"),
        X,-176,19,Fade(Gold,A),419);
    P.Label(Name,X-2,-130,49,Fade(Ivory,A),457);
    P.Gradient(X,-91,422,1,Fade(Brass,.78f*A),Fade(Brass,0),true);
    auto Hint=[&](float Left,const TCHAR* Key,float KeyW,const TCHAR* Word,float Width)
    {
        Badge(P,Key,Left,-52,KeyW,17,A);
        P.Label(Word,Left+KeyW+9,-52,19,Fade(Ivory,A),Width);
    };
    Hint(X,TEXT("WASD"),66,PT?TEXT("Andar"):TEXT("Walk"),54);
    Hint(X+142,TEXT("M"),29,PT?TEXT("Mapa"):TEXT("Map"),50);
    Hint(X+246,TEXT("H"),29,PT?TEXT("Ajuda"):TEXT("Help"),55);
    Hint(X+353,TEXT("P"),29,PT?TEXT("English"):TEXT("Português"),92);
    P.Flush();
}

static void Notice(AHUD& Hud,UCanvas& Canvas,const ADistrictMode& M,float Alpha)
{
    static constexpr FCaption Messages[]={
        {TEXT("View saved   ·   F9 to return"),TEXT("Vista salva   ·   F9 para voltar")},
        {TEXT("Back at your saved view"),TEXT("De volta à vista salva")},
        {TEXT("Press F5 to save your first view"),TEXT("Aperte F5 para salvar uma vista")},
        {TEXT("Stand on clear ground to save"),TEXT("Pare em um local livre para salvar")},
        {TEXT("The path is blocked. Try again shortly."),TEXT("Passagem obstruída. Tente de novo em breve.")},
        {TEXT("Could not write to the save folder"),TEXT("Não foi possível salvar na pasta do jogo")},
        {TEXT("Settings restored"),TEXT("Opções restauradas")},
        {TEXT("Saved view unavailable in this district"),TEXT("Vista salva indisponível neste bairro")},
        {TEXT("Gear kept for this visit only"),TEXT("Equipamento salvo só nesta sessão")}
    };
    static_assert(UE_ARRAY_COUNT(Messages)==int32(ENotice::Count));
    const int32 I=int32(M.Message);
    const float K=FMath::Min(Canvas.SizeY/936.f,Canvas.SizeX/1060.f);
    if(K<=0||I<0||I>=int32(UE_ARRAY_COUNT(Messages)))return;
    const bool PT=M.bPortuguese;
    const bool Kept=M.Message==ENotice::GearTemporary;
    const bool Success=M.Message==ENotice::Saved||M.Message==ENotice::Restored||M.Message==ENotice::Reset;
    FPaint P(Hud,Canvas,K,Canvas.SizeX*.5f,float(Canvas.SizeY));
    P.UseGuideType();
    const FString Title=Messages[I].In(PT);
    const float Span=Kept?702.f:FMath::Clamp(P.Measure(Title,23)+47,272.f,868.f);
    Strip(P,-Span*.5f,Kept?-112.f:-75.f,Span,Kept?87.f:51.f,Alpha);
    P.Mid(Title,0,Kept?-86.f:-49.f,23,Fade(Success?Ivory:Down,Alpha),Span-23);
    if(Kept)P.Mid(PT?TEXT("Alterações no pátio serão perdidas ao sair do jogo."):
        TEXT("Changes in the yard will be lost when you quit the game."),0,-52,20,Fade(Mist,Alpha),Span-22);
    P.Flush();
}

static void Counter(AHUD& Hud,UCanvas& Canvas,const FRegiaTrade& T,int32 Key,bool PT)
{
    const TCHAR* Use=T.bPad?TEXT("A"):TEXT("E");
    const TCHAR* Turn=T.bPad?(PT?TEXT("Analógico direito"):TEXT("Right stick")):TEXT("Mouse");
    const TCHAR* Eat=T.bPad?(PT?TEXT("Baixo"):TEXT("Down")):TEXT("F");
    const TCHAR* Examine=T.bPad?(PT?TEXT("Cima"):TEXT("Up")):TEXT("I");
    const TCHAR* Back=T.bPad?TEXT("B"):TEXT("Esc");
    const auto Price=PT?TEXT("Pão   ·   1 moeda"):TEXT("Bread   ·   1 coin");
    const auto Look=PT?TEXT("Examinar pão"):TEXT("Examine bread");
    switch(Key)
    {
        case 0: case 1: case 2:
        {
            const FString Coins=FString::Printf(TEXT("%s   %d    ·    %s   %d"),
                PT?TEXT("Bolsa"):TEXT("Purse"),T.Coins,PT?TEXT("Saldo final"):TEXT("After"),T.Coins-1);
            Prompt(Hud,Canvas,{Use,PT?TEXT("Comprar pão   ·   1 moeda"):TEXT("Buy bread   ·   1 coin")},{TEXT(""),Coins,Gold});
            break;
        }
        case 3:Prompt(Hud,Canvas,{TEXT(""),PT?TEXT("Sem moedas"):TEXT("Your purse is empty"),Down},
            {TEXT(""),Price,Mist});break;
        case 4:Prompt(Hud,Canvas,{Back,PT?TEXT("Sair da fila"):TEXT("Leave the queue")},{TEXT(""),Price,Gold});break;
        case 5:Prompt(Hud,Canvas,{Back,PT?TEXT("Cancelar a compra"):TEXT("Cancel purchase")},{TEXT(""),Price,Gold});break;
        case 6:Prompt(Hud,Canvas,{Turn,PT?TEXT("Girar"):TEXT("Turn")},{Use,PT?TEXT("Guardar"):TEXT("Stow")},
            {Eat,PT?TEXT("Comer"):TEXT("Eat")});break;
        case 7:Prompt(Hud,Canvas,{Examine,Look});break;
        case 8:Prompt(Hud,Canvas,{TEXT(""),PT?TEXT("Sem pão na bolsa"):TEXT("You have no bread"),Mist});break;
        case 9:Prompt(Hud,Canvas,{TEXT(""),PT?TEXT("Aproxime-se pelo centro do balcão"):TEXT("Approach the middle of the counter")});break;
        case 10:Prompt(Hud,Canvas,{Use,PT?TEXT("Ler"):TEXT("Read")});break;
        case 11:Prompt(Hud,Canvas,{Use,PT?TEXT("Fechar"):TEXT("Close")},{TEXT("P"),PT?TEXT("English"):TEXT("Português"),Mist});break;
        case 12:Prompt(Hud,Canvas,{TEXT(""),PT?TEXT("Pão guardado"):TEXT("Bread stowed"),Gold},{Examine,Look});break;
        default:break;
    }
}

static void Market(AHUD& Hud,UCanvas& Canvas,bool Held,bool Lift,bool Pad,const FString& Caption,bool PT)
{
    const auto Use=Pad?TEXT("A"):TEXT("E");
    if(Held)Prompt(Hud,Canvas,{Use,PT?TEXT("Soltar"):TEXT("Drop")},
        {Pad?TEXT("RT"):(PT?TEXT("Clique"):TEXT("LMB")),PT?TEXT("Arremessar"):TEXT("Throw")},{},Caption);
    else
    {
        const auto Verb=Lift?(PT?TEXT("Pegar"):TEXT("Pick up")):(PT?TEXT("Empurrar"):TEXT("Push"));
        Prompt(Hud,Canvas,{Use,Verb},{TEXT(""),Caption,Gold});
        const float R=FMath::Max(1.f,Canvas.SizeY/540.f);
        Hud.DrawRect(Ink,Canvas.SizeX*.5f-1.6f*R,Canvas.SizeY*.5f-1.6f*R,3.2f*R,3.2f*R);
        Hud.DrawRect(Light,Canvas.SizeX*.5f-R,Canvas.SizeY*.5f-R,2*R,2*R);
    }
}

static void Greeting(AHUD& Hud,UCanvas& Canvas,const FString& Resident,const FString& Reply,bool Pad,bool PT)
{
    if(Reply.IsEmpty())
    {
        Prompt(Hud,Canvas,{Pad?TEXT("A"):TEXT("E"),(PT?TEXT("Falar com "):TEXT("Talk to "))+Resident});
        return;
    }
    const float K=FMath::Min(Canvas.SizeX/1080.f,Canvas.SizeY/867.f);
    if(K<=0)return;
    FPaint P(Hud,Canvas,K,Canvas.SizeX*.5f,float(Canvas.SizeY));
    P.UseGuideType();
    const float W=FMath::Clamp(P.Measure(Reply,25)+57,402.f,889.f);
    Strip(P,-W*.5f,-167,W,111);
    P.Mid(Resident,0,-142,21,Gold,W-32);
    Folio::TextBlock(P,Reply,-W*.5f+18,-126,W-36,61,25,Ivory,.5f);
    P.Flush();
}

static void Inscription(AHUD& Hud,UCanvas& Canvas,int32 Index,bool PT,bool Pad)
{
    const bool Cross=Index==ADistrictMode::Relic;
    if(!Cross&&(Index<0||Index>=int32(UE_ARRAY_COUNT(Inscriptions))))return;
    const float K=FMath::Min(Canvas.SizeY/858.f,Canvas.SizeX/1248.f);
    if(K<=0)return;
    const float W=Canvas.SizeX/K;
    const float X=W-599;
    const FString Heading=Cross?(PT?TEXT("A Vera Cruz"):TEXT("The True Cross")):Titles[Index].In(PT);
    const FString Body=Cross?(PT?
        TEXT("Na festa da Exaltação, o patriarca erguia a relíquia no ambão. O formato e o estojo são uma interpretação."):
        TEXT("On the feast of the Exaltation, the patriarch raised the relic at the ambo. The shape and case are reconstructed.")):
        Inscriptions[Index].In(PT);
    const float H=Cross?354.f:442.f;
    FPaint P(Hud,Canvas,K,0,(Canvas.SizeY-H*K)*.5f);
    P.UseGuideType();
    Folio::Stone(P,X,0,563,H,.967f);
    const FString Id=Cross?FString(PT?TEXT("SANTA SOFIA   ·   SANTUÁRIO"):TEXT("HAGIA SOPHIA   ·   SANCTUARY")):
        FString::Printf(TEXT("%s     ·     1150     /     %02d"),PT?TEXT("CONSTANTINOPLA"):TEXT("CONSTANTINOPLE"),Index+1);
    P.Label(Id,X+36,37,19,Gold,477);
    P.Label(Heading,X+35,85,43,Ivory,495);
    P.Rect(X+36,129,490,1,Edge);
    Folio::TextBlock(P,Body,X+36,155,491,H-192,24,Ivory,0,false);
    P.Flush();
    if(Cross)Prompt(Hud,Canvas,{Pad?TEXT("B"):TEXT("Esc"),PT?TEXT("Voltar"):TEXT("Back")},
        {TEXT("P"),PT?TEXT("English"):TEXT("Português"),Mist});
}

static void Galata(AHUD& Hud,UCanvas& Canvas,const ADistrictMode& M,float MouseX,float MouseY)
{
    namespace Nav=RegiaGuide::Skyline;
    const Nav::FLayout Plan(Canvas.SizeX,Canvas.SizeY);
    if(Plan.K<=0||M.GalataIndex<0||M.GalataIndex>=int32(UE_ARRAY_COUNT(Views[0])))return;
    const int32 Hot=Plan.Pick(MouseX,MouseY,M.bBarrierReady);
    const bool PT=M.bPortuguese,Early=!M.bLaterTower;
    const auto& View=Views[Early?1:0][M.GalataIndex];
    FPaint P(Hud,Canvas,Plan.K,0,0);
    P.UseGuideType();
    P.FineLines=true;
    const float X=Plan.W-554;
    Folio::Stone(P,X,32,520,295,.947f);
    P.Label(Early?(PT?TEXT("MARGEM BIZANTINA"):TEXT("BYZANTINE SHORE")):
        (PT?TEXT("GÁLATA   ·   DUAS ÉPOCAS"):TEXT("GALATA   ·   TWO PERIODS")),X+26,62,18,Gold,350);
    P.End(FString::Printf(TEXT("0%d    /    05"),M.GalataIndex+1),X+493,62,19,Mist,100);
    P.Label(View.Title.In(PT),X+24,106,36,Ivory,475);
    Folio::TextBlock(P,View.Body.In(PT),X+26,142,470,122,21,Ivory,0,false);
    P.Rect(X+26,276,468,1,Edge);
    P.Label(TEXT("© OpenStreetMap contributors   ·   openstreetmap.org/copyright"),X+27,300,17,Mist,469);
    for(int32 I=0;I<Nav::Count;++I)
    {
        if(I==Nav::Lever&&!M.bBarrierReady)continue;
        const auto B=Plan.Box(I);
        const float U=B.X+B.W*.5f,V=B.Y+B.H*.5f;
        const bool Hover=Hot==I;
        const FTint Tint=Folio::Button(P,B.X,B.Y,B.W,B.H,Hover,true,I==Nav::Lever&&Hover);
        if(I==Nav::Earlier||I==Nav::Later)
        {
            const float D=I==Nav::Earlier?-1.f:1.f;
            for(float Sign:{1.f,-1.f})P.Line(U-4*D,V+Sign*9,U+4*D,V,Tint,2.2f);
            continue;
        }
        const auto Key=I==Nav::Lever?TEXT("C  /  RB"):I==Nav::Tower?TEXT("T  /  Y"):
            I==Nav::Hour?TEXT("L  /  X"):I==Nav::Language?TEXT("P"):TEXT("Esc  /  B");
        const auto Value=I==Nav::Lever?(M.bBarrierUp?(PT?TEXT("Baixar corrente"):TEXT("Lower chain")):
                (PT?TEXT("Erguer corrente"):TEXT("Raise chain"))):
            I==Nav::Tower?(Early?(PT?TEXT("Mostrar torre genovesa"):TEXT("Show later tower")):
                (PT?TEXT("Ocultar torre genovesa"):TEXT("Hide later tower"))):
            I==Nav::Hour?(PT?TEXT("Hora"):TEXT("Time")):
            I==Nav::Language?(PT?TEXT("English"):TEXT("Português")):(PT?TEXT("Voltar ao passeio"):TEXT("Return to walk"));
        const float Span=I==Nav::Language?30.f:I==Nav::Close?75.f:69.f;
        const float LabelSize=I==Nav::Lever?23.f:20.f;
        const float Room=B.W-Span-34;
        const float Start=U-(Span+11+FMath::Min(Room,P.Measure(Value,LabelSize)))*.5f;
        Badge(P,Key,Start,V,Span,17);
        P.Label(Value,Start+Span+11,V,LabelSize,Tint,Room);
        if(I==Nav::Lever)
        {
            P.Rect(B.X+2,B.Y+B.H-5,B.W-4,3,Edge);
            P.Rect(B.X+2,B.Y+B.H-5,(B.W-4)*float(M.BarrierPhase),3,Gold);
        }
    }
    P.Flush();
}

struct FHelp
{
    enum : int32 { Page, Options, Language, Close, Count, Glass=Count };
    static constexpr float W=1132.f,H=846.f;
    const float K,X,Y;
    FHelp(float SX,float SY):K(FMath::Min(SX/(W+77),SY/(H+60))),X((SX-K*W)*.5f),Y((SY-K*H)*.5f){}
    static Skyline::FBox Footer(int32 I)
    {
        return {40.f+266.f*I,755.f,254.f,54.f};
    }
    static Skyline::FBox Figures(){return {40,626,1052,78};}
    int32 Pick(float PX,float PY,bool Source=false)const
    {
        if(K<=0)return INDEX_NONE;
        if(Source&&Figures().Contains((PX-X)/K,(PY-Y)/K))return Glass;
        for(int32 I=0;I<Count;++I)
            if(Footer(I).Contains((PX-X)/K,(PY-Y)/K))return I;
        return INDEX_NONE;
    }
};

static void Credits(FPaint& P,const ADistrictMode& M,bool Hover)
{
    const bool PT=M.bPortuguese;
    const auto First=PT?
        TEXT("Da Porta Imperial, olhe para leste para ver Maria e o Menino. À direita está Gabriel. À esquerda, recriamos a figura de Miguel."):
        TEXT("From the Imperial Door, look east for Mary and the Child. Gabriel stands on the right. We have imagined Michael on the left.");
    const auto Second=PT?
        TEXT("De frente para a parede norte, conte sete nichos da esquerda para a direita. Resta boa parte dos retratos 1, 4 e 5. São Inácio, o Jovem, João Crisóstomo e Inácio de Antioquia."):
        TEXT("Face the north wall. Count seven niches from left to right. Three portraits survive in substantial part, in positions 1, 4 and 5. They are Ignatios the Younger, John Chrysostom and Ignatios of Antioch.");
    const auto Third=PT?
        TEXT("Os demais retratos se baseiam em fragmentos e desenhos antigos. Um dos bispos da parede sul continua sem identificação. O Cristo da cúpula e as figuras de seis asas são hipóteses."):
        TEXT("The other portraits draw on fragments and old drawings. One bishop on the south wall remains unnamed. Christ in the dome and the six-winged figures are a hypothesis.");
    const auto Fourth=PT?
        TEXT("As novas pinturas usam o gerador de imagens da OpenAI. Veja Mosaics / Credits.html ao lado da pasta Windows."):
        TEXT("The new paintings use OpenAI image generation. See Mosaics / Credits.html beside the Windows folder.");
    auto Section=[&](float X,float Y,const TCHAR* Title,const TCHAR* Body)
    {
        P.Label(Title,X,Y,31,Gold,481);
        Folio::TextBlock(P,Body,X,Y+34,471,166,23,Ivory,0,false);
    };
    Section(51,177,PT?TEXT("Do portal à abside"):TEXT("From the door to the apse"),First);
    Section(51,399,PT?TEXT("Sob as janelas altas"):TEXT("Below the high windows"),Second);
    Section(600,177,PT?TEXT("O que é hipotético"):TEXT("Conjectural details"),Third);
    Section(600,399,PT?TEXT("Imagens e fontes"):TEXT("Images and sources"),Fourth);
    P.Rect(51,604,1028,1,Edge);
    const auto Figures=FHelp::Figures();
    Folio::Button(P,Figures.X,Figures.Y,Figures.W,Figures.H,Hover);
    Badge(P,TEXT("K"),66,665,41,22);
    P.Label(M.bShowInferred?(PT?TEXT("Ocultar as figuras mais incertas"):TEXT("Hide the more uncertain figures")):
        (PT?TEXT("Mostrar as figuras mais incertas"):TEXT("Show the more uncertain figures")),129,665,24,Ivory,652);
    P.End(M.bShowInferred?(PT?TEXT("Visíveis"):TEXT("Shown")):(PT?TEXT("Ocultas"):TEXT("Hidden")),1068,665,22,Mist,282);
}

static void Keys(FPaint& P,const ADistrictMode& M)
{
    const bool PT=M.bPortuguese,Room=M.BelowHill(),Flying=M.bFlying,Hill=M.IsFirstHill();
    const bool Resident=M.CryptHome.IsValid();
    const bool Quest=M.Chapter.IsValid()||M.Journal.IsValid();
    P.Label(Flying?(PT?TEXT("Em voo"):TEXT("Flight")):(PT?TEXT("A pé"):TEXT("On foot")),51,167,30,Gold,481);
    P.Label(Room?(PT?TEXT("A travessia"):TEXT("The crossing")):
        Flying?(PT?TEXT("Observação"):TEXT("Survey")):(PT?TEXT("Ruas e destinos"):TEXT("Streets and landmarks")),
        600,167,30,Gold,481);
    int32 Slots[]={0,0};
    auto Item=[&](int32 Col,const TCHAR* Key,const TCHAR* EN,const TCHAR* BR)
    {
        const float X=Col?600.f:51.f;
        const float Y=211+38*Slots[Col]++;
        const float W=FMath::Clamp(P.Measure(Key,19)+22,39.f,145.f);
        Badge(P,Key,X,Y,W,19);
        P.Label(PT?BR:EN,X+158,Y,23,Ivory,326);
    };
    Item(0,TEXT("W A S D"),Flying?TEXT("Fly"):TEXT("Walk"),Flying?TEXT("Voar"):TEXT("Andar"));
    Item(0,TEXT("Mouse"),TEXT("Look around"),TEXT("Olhar ao redor"));
    Item(0,TEXT("Shift"),Flying?TEXT("Fly faster"):TEXT("Run"),Flying?TEXT("Acelerar"):TEXT("Correr"));
    if(Flying)
    {
        Item(0,PT?TEXT("Espaço"):TEXT("Space"),TEXT("Rise"),TEXT("Subir"));
        Item(0,TEXT("Ctrl"),TEXT("Descend"),TEXT("Descer"));
        Item(0,PT?TEXT("Roda"):TEXT("Wheel"),TEXT("Adjust speed"),TEXT("Ajustar velocidade"));
        Item(0,TEXT("T"),TEXT("Land here"),TEXT("Pousar aqui"));
        Item(0,TEXT("G"),TEXT("Return to the street"),TEXT("Voltar à rua"));
        Item(0,TEXT("C"),TEXT("Toggle collision"),TEXT("Alternar colisão"));
        Item(0,TEXT("N"),TEXT("Pause people"),TEXT("Pausar pedestres"));
        Item(1,PT?TEXT("Botão dir."):TEXT("Right click"),TEXT("Hold to zoom"),TEXT("Segure para ampliar"));
        Item(1,TEXT("M"),TEXT("District map"),TEXT("Mapa do bairro"));
    }
    else
    {
        Item(0,TEXT("Ctrl"),TEXT("Walk slowly"),TEXT("Andar devagar"));
        Item(0,PT?TEXT("Botão dir."):TEXT("Right click"),TEXT("Hold and scroll to zoom"),TEXT("Segure e role para ampliar"));
        Item(0,TEXT("V"),TEXT("Change camera"),TEXT("Mudar câmera"));
        Item(0,TEXT("T"),TEXT("Torch"),TEXT("Tocha"));
        Item(0,Room?TEXT("R  /  View"):TEXT("R"),Room?TEXT("Back to the stairs"):TEXT("Return to start"),
            Room?TEXT("Voltar à escada"):TEXT("Voltar ao início"));
        if(Room)
        {
            Item(1,TEXT("E  /  A"),TEXT("Turn a winch"),TEXT("Girar um guincho"));
            Item(1,TEXT("E  /  A"),TEXT("Examine the stone"),TEXT("Examinar a pedra"));
            Item(1,TEXT("E  /  A"),TEXT("Close the inscription"),TEXT("Fechar a inscrição"));
            Item(1,TEXT("E  /  A"),TEXT("Leave at the stairs"),TEXT("Sair pela escada"));
            P.Label(PT?TEXT("A ponte"):TEXT("The bridge"),600,435,29,Gold,473);
            Folio::TextBlock(P,PT?
                TEXT("Cada guincho acende um losango. Espere a ponte baixar e siga a seta. O mapa e as vistas salvas voltam à superfície."):
                TEXT("Each winch lights one diamond. Wait for the bridge to lower, then follow the arrow. The map and saved views return outside."),
                600,469,469,126,23,Ivory,0,false);
        }
        else
        {
            Item(0,TEXT("E  /  A"),TEXT("Talk, pick up or read"),TEXT("Falar, pegar ou ler"));
            Item(0,TEXT("F5  /  F9"),TEXT("Save or restore a view"),TEXT("Salvar ou restaurar vista"));
            Item(0,TEXT("G"),TEXT("Fly or return"),TEXT("Voar ou voltar"));
            Item(1,TEXT("M  /  View"),TEXT("District map"),TEXT("Mapa do bairro"));
            Item(1,TEXT("0–9, B"),TEXT("Travel on the map"),TEXT("Viajar pelo mapa"));
            Item(1,TEXT("M   Y"),M.IsManganaHome()?TEXT("St George or return"):TEXT("Mangana Grove or return"),
                M.IsManganaHome()?TEXT("São Jorge ou voltar"):TEXT("Bosque de Mangana ou voltar"));
            Item(1,TEXT("M   G"),Hill?TEXT("Hippodrome"):TEXT("Galata"),Hill?TEXT("Hipódromo"):TEXT("Gálata"));
            if(Hill)Item(1,TEXT("M   C"),TEXT("Basilica Cistern"),TEXT("Cisterna da Basílica"));
            if(Resident)
            {
                Item(1,TEXT("I"),TEXT("Open chest at home"),TEXT("Abrir o baú em casa"));
                Item(1,TEXT("J"),TEXT("From home to Daphne"),TEXT("De casa até Dafne"));
            }
            else if(Quest)
            {
                Item(1,TEXT("J"),TEXT("Journal"),TEXT("Diário"));
                Item(1,TEXT("Tab"),Hill?TEXT("Bakery case"):TEXT("Campaign book"),Hill?TEXT("Caso da padaria"):TEXT("Campanha"));
                Item(1,TEXT("I  /  F"),TEXT("Examine or eat bread"),TEXT("Examinar ou comer pão"));
            }
            if(Quest||Resident)Item(1,TEXT("B"),TEXT("Bronze Yard"),TEXT("Pátio de Bronze"));
        }
    }
    if(!Room)
    {
        Item(1,TEXT("L  /  Shift + L"),TEXT("Change hour or pause time"),TEXT("Mudar hora ou pausar tempo"));
        Item(1,TEXT("U"),TEXT("Sky speed"),TEXT("Ritmo do céu"));
        Item(1,TEXT("K"),TEXT("Mosaic hypotheses"),TEXT("Mosaicos hipotéticos"));
    }
    P.Rect(51,711,1028,1,Edge);
    auto Tip=[&](float X,const TCHAR* Key,const TCHAR* EN,const TCHAR* BR)
    {
        Badge(P,Key,X,669,55,18);
        P.Label(PT?BR:EN,X+69,669,20,Mist,163);
    };
    Tip(51,TEXT("F10"),TEXT("Hide guides"),TEXT("Ocultar texto"));
    Tip(320,TEXT("F12"),TEXT("Capture"),TEXT("Capturar"));
    Tip(600,TEXT("F3"),TEXT("Light study"),TEXT("Estudo de luz"));
    Tip(867,TEXT("Esc"),TEXT("Pause on street"),TEXT("Pausar na rua"));
}

static void HelpOverlay(AHUD& Hud,UCanvas& Canvas,const ADistrictMode& M,float MouseX,float MouseY)
{
    const bool PT=M.bPortuguese,Source=M.bSources;
    const FHelp L(Canvas.SizeX,Canvas.SizeY);
    if(L.K<=0)return;
    const int32 Hot=L.Pick(MouseX,MouseY,Source);
    FPaint P(Hud,Canvas,L.K,L.X,L.Y);
    P.UseGuideType();
    Folio::Stone(P,0,0,L.W,L.H,.985f);
    P.Label(PT?TEXT("CONSTANTINOPLA   ·   1150"):TEXT("CONSTANTINOPLE   ·   1150"),51,38,18,Gold,465);
    P.Label(Source?(PT?TEXT("Os mosaicos de Santa Sofia"):TEXT("The mosaics of Hagia Sophia")):
        (PT?TEXT("Controles"):TEXT("Controls")),50,85,47,Ivory,747);
    P.End(Source?(PT?TEXT("IMAGENS E FONTES"):TEXT("IMAGES AND SOURCES")):
        M.BelowHill()?(PT?TEXT("CISTERNA DA BASÍLICA"):TEXT("BASILICA CISTERN")):
        M.bFlying?(PT?TEXT("VISTA AÉREA"):TEXT("AERIAL VIEW")):
        M.IsFirstHill()?(PT?TEXT("PRIMEIRA COLINA"):TEXT("FIRST HILL")):(PT?TEXT("SANTA SOFIA"):TEXT("HAGIA SOPHIA")),
        1078,86,20,Mist,274);
    P.Rect(51,130,1028,1,Edge);
    if(Source)Credits(P,M,Hot==FHelp::Glass);else Keys(P,M);
    for(int32 I=0;I<FHelp::Count;++I)
    {
        const auto B=L.Footer(I);
        const auto Key=I==FHelp::Page?(Source?TEXT("H"):TEXT("F4")):
            I==FHelp::Options?TEXT("O  /  X"):I==FHelp::Language?TEXT("P"):TEXT("Esc  /  B");
        const auto Value=I==FHelp::Page?(Source?(PT?TEXT("Controles"):TEXT("Controls")):
            (PT?TEXT("Créditos dos mosaicos"):TEXT("Mosaic credits"))):
            I==FHelp::Options?(PT?TEXT("Opções"):TEXT("Settings")):
            I==FHelp::Language?(PT?TEXT("English"):TEXT("Português")):(PT?TEXT("Voltar"):TEXT("Resume"));
        const FTint C=Folio::Button(P,B.X,B.Y,B.W,B.H,Hot==I);
        const float Span=FMath::Max(P.Measure(Key,17)+19,35.f);
        const float Words=FMath::Min(P.Measure(Value,20),B.W-Span-36);
        const float X=B.X+(B.W-Span-Words-12)*.5f;
        Badge(P,Key,X,B.Y+B.H*.5f,Span,17);
        P.Label(Value,X+Span+12,B.Y+B.H*.5f,20,C,Words);
    }
    P.Flush();
}
}

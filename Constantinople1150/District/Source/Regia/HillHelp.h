#pragma once
#include "YardMenuPaint.h"

// First Hill has no campaign book, and the street shortcuts are unavailable
// while a room streams. H follows the same context as local controls. The
// original city card and the illustrated mosaic credits keep their own pages.
namespace RegiaHillHelp
{
// A single line below the traveller. A narrow window uses two lines of three.
// No input handler or focus change. H opens the longer, context-specific guide.
inline void Welcome(AHUD& Hud,UCanvas& Canvas,bool PT,float Remaining,float Duration)
{
    using namespace RegiaYardUI;
    const float W=Canvas.SizeX,H=Canvas.SizeY;
    const float FadeIn=FMath::SmoothStep(0.f,.25f,Duration-Remaining);
    const float Alpha=FadeIn*FMath::SmoothStep(0.f,.65f,Remaining);
    if(Alpha<=0.f||W<=0.f||H<=0.f||!GWhiteTexture||!GEngine||!GEngine->GetMediumFont())return;

    struct FHint {const TCHAR* Key;const TCHAR* En;const TCHAR* Br;float Cap,Max;};
    static const FHint Hints[]={
        {TEXT("WASD"),TEXT("Walk"),TEXT("Andar"),84,80},
        {TEXT("Shift"),TEXT("Run"),TEXT("Correr"),72,90},
        {TEXT("E"),TEXT("Interact"),TEXT("Interagir"),38,112},
        {TEXT("G"),TEXT("Free flight"),TEXT("Voo livre"),38,128},
        {TEXT("M"),TEXT("Map"),TEXT("Mapa"),38,75},
        {TEXT("H"),TEXT("Help"),TEXT("Ajuda"),38,77}
    };
    const bool Narrow=W<1.28f*H;
    const int32 Columns=Narrow?3:6;
    const float S=FMath::Min(H/1000.f,W/(Narrow?706.f:1200.f));
    const float Height=Narrow?113.f:65.f;
    FPaint P(Hud,Canvas,S,W*.5f,H-(Height+37.f)*S);
    P.UseGuideType();
    P.FineLines=true;
    constexpr float Gap=30.f,Margin=24.f;
    for(int32 Row=0;Row<(Narrow?2:1);++Row)
    {
        const int32 Start=Row*Columns;
        float Widths[6],Width=Margin*2+Gap*(Columns-1);
        for(int32 J=0;J<Columns;++J)
        {
            const auto& Hint=Hints[Start+J];
            Widths[J]=Hint.Cap+11.f+FMath::Min(Hint.Max,P.Measure(PT?Hint.Br:Hint.En,24));
            Width+=Widths[J];
        }
        const float Y=32.5f+Row*48.f;
        const float Panel=Narrow?660.f:Width;
        if(!Row)
        {
            P.Cut(-Panel*.5f,0,Panel,Height,Fade(Slate,.94f*Alpha),Fade(Ink,.94f*Alpha),10);
            P.Rule(-Panel*.5f+10,0,Panel-20,Fade(Gold,.88f*Alpha));
            P.Rule(-Panel*.5f+10,Height-1,Panel-20,Fade(Brass,.81f*Alpha));
        }
        float X=Margin-Width*.5f;
        for(int32 J=0;J<Columns;++J)
        {
            const auto& Hint=Hints[Start+J];
            const bool Flight=Start+J==3;
            P.Cut(X,Y-17,Hint.Cap,34,Fade(Flight?Gold:Ink,Alpha),Fade(Flight?Honey:Ink,Alpha),5);
            P.Mid(Hint.Key,X+Hint.Cap*.5f,Y,22,Fade(Flight?Ink:Gold,Alpha),Hint.Cap-9);
            P.Label(PT?Hint.Br:Hint.En,X+Hint.Cap+11,Y,24,Fade(Ivory,Alpha),Widths[J]-Hint.Cap-11);
            X+=Widths[J]+Gap;
        }
    }
    P.Flush();
}

inline void Draw(AHUD& Hud,UCanvas& Canvas,bool PT,bool Room,bool Flying,bool Visit)
{
    using namespace RegiaYardUI;
    constexpr float W=1140,H=932;
    const float S=FMath::Min(Canvas.SizeX/(W+66),Canvas.SizeY/(H+62));
    if(S<.01f)return;
    FPaint P(Hud,Canvas,S,(Canvas.SizeX-W*S)*.5f,(Canvas.SizeY-H*S)*.5f);
    P.UseGuideType();
    P.FineLines=true;
    P.Gradient(0,0,W,H,Fade(Slate,.984f),Fade(Ink,.989f));
    const FTint Accent=Room?Azure:Gold;
    const auto Border=Fade(Brass,.87f);
    P.Line(15,15,W-15,15,Border);
    P.Line(15,H-15,W-15,H-15,Border);
    P.Line(15,15,15,H-15,Border);
    P.Line(W-15,15,W-15,H-15,Border);
    P.Label(PT?TEXT("CONSTANTINOPLA    /    1150"):TEXT("CONSTANTINOPLE    /    1150"),62,63,20,Gold,418);
    P.Label(Room?(PT?TEXT("Cisterna da Basílica"):TEXT("Basilica Cistern")):
            Flying?(PT?TEXT("Vista aérea"):TEXT("Above First Hill")):
                   (PT?TEXT("Primeira Colina"):TEXT("First Hill")),60,113,52,Ivory,670);
    P.End(PT?TEXT("P    English"):TEXT("P    Português"),W-62,63,22,Mist,288);
    P.End(PT?TEXT("Esc    Controles e opções"):TEXT("Esc    Controls & settings"),W-62,115,24,Light,347);
    P.FlowerRule(59,163,W-118);
    P.Label(Flying?(PT?TEXT("Em voo"):TEXT("Flight")):(PT?TEXT("A pé"):TEXT("On foot")),62,204,32,Accent,454);
    P.Label(Room?(PT?TEXT("A travessia"):TEXT("The crossing")):
            Flying?(PT?TEXT("Observação"):TEXT("Survey")):
                   (PT?TEXT("Ruas e destinos"):TEXT("Streets & landmarks")),594,204,32,Accent,466);
    // Key caps always fit their column, even with a fallback font.
    auto Entry=[&](float X,float Y,float Width,const TCHAR* Key,const TCHAR* En,const TCHAR* Br)
    {
        const float Span=FMath::Clamp(P.Measure(Key,22)+28,45.f,143.f);
        P.Plate(X,Y-19,Span,38,Fade(Brass,.94f),Ink,5,1.2f);
        P.Mid(Key,X+Span*.5f,Y,22,Gold,Span-16);
        const float Start=Width>400?154.f:Span+18;
        P.Label(PT?Br:En,X+Start,Y,Width>400?26:24,Ivory,Width-Start);
    };
    int32 I=0,J=0;
    auto Left=[&](const TCHAR* Key,const TCHAR* En,const TCHAR* Br)
    {
        Entry(62,258+50*I++,486,Key,En,Br);
    };
    auto Right=[&](const TCHAR* Key,const TCHAR* En,const TCHAR* Br)
    {
        Entry(594,258+50*J++,484,Key,En,Br);
    };
    Left(TEXT("W A S D"),Flying?TEXT("Fly"):TEXT("Walk"),Flying?TEXT("Voar"):TEXT("Andar"));
    Left(TEXT("Mouse"),TEXT("Look around"),TEXT("Olhar ao redor"));
    Left(TEXT("Shift"),Flying?TEXT("Fly faster"):TEXT("Run"),Flying?TEXT("Acelerar"):TEXT("Correr"));
    if(Flying)
    {
        Left(PT?TEXT("Espaço"):TEXT("Space"),TEXT("Rise"),TEXT("Subir"));
        Left(TEXT("Ctrl"),TEXT("Descend"),TEXT("Descer"));
        Left(PT?TEXT("Roda"):TEXT("Wheel"),TEXT("Adjust speed"),TEXT("Ajustar velocidade"));
        Left(TEXT("T"),TEXT("Land here"),TEXT("Pousar aqui"));
        Left(TEXT("G"),TEXT("Return to the street"),TEXT("Voltar à rua"));
        Right(TEXT("C"),TEXT("Toggle collision"),TEXT("Alternar colisão"));
        Right(TEXT("N"),TEXT("Pause people"),TEXT("Pausar pedestres"));
        Right(PT?TEXT("Botão dir."):TEXT("Right click"),TEXT("Hold to zoom"),TEXT("Segurar para ampliar"));
        Right(TEXT("M"),TEXT("District map"),TEXT("Mapa do bairro"));
        Right(TEXT("L"),TEXT("Change time of day"),TEXT("Mudar a hora"));
        Right(TEXT("Shift + L"),TEXT("Pause time"),TEXT("Pausar o tempo"));
        Right(TEXT("U"),TEXT("Sky speed"),TEXT("Ritmo do céu"));
        Right(TEXT("K"),TEXT("Mosaic hypotheses"),TEXT("Mosaicos hipotéticos"));
    }
    else
    {
        Left(TEXT("Ctrl"),TEXT("Walk slowly"),TEXT("Andar devagar"));
        Left(PT?TEXT("Botão dir."):TEXT("Right click"),TEXT("Hold + wheel to zoom"),TEXT("Segurar e rolar p/ ampliar"));
        Left(TEXT("V"),TEXT("Change camera"),TEXT("Mudar câmera"));
        Left(TEXT("T"),TEXT("Torch"),TEXT("Tocha"));
        Left(Room?TEXT("R  /  View"):TEXT("R"),Room?TEXT("Back to the stairs"):TEXT("Return to start"),
             Room?TEXT("Voltar à escada"):TEXT("Voltar ao início"));
        if(Room)
        {
            Right(TEXT("E  /  A"),TEXT("Turn a winch"),TEXT("Girar um guincho"));
            Right(TEXT("E  /  A"),TEXT("Examine the stone"),TEXT("Examinar a pedra"));
            Right(TEXT("E  /  A"),TEXT("Close the inscription"),TEXT("Fechar a inscrição"));
            Right(TEXT("E  /  A"),TEXT("Leave at the stairs"),TEXT("Sair pela escada"));
            P.Gradient(594,456,481,170,Fade(Azure,.115f),Fade(Azure,.015f),true);
            P.Rect(594,456,3,170,Fade(Azure,.71f));
            P.Label(PT?TEXT("As duas metades da ponte"):TEXT("The two halves of the bridge"),617,491,29,Light,433);
            P.Label(PT?TEXT("Cada guincho acende um losango."):TEXT("Each winch lights one diamond."),617,533,24,Ivory,433);
            P.Label(PT?TEXT("Espere a ponte baixar e siga a seta."):TEXT("Wait for the span to lower, then follow"),617,566,24,Ivory,433);
            P.Label(PT?TEXT("O mapa fica disponível ao sair."):TEXT("the arrow. The map returns outside."),617,599,24,Ivory,433);
        }
        else
        {
            Right(TEXT("E"),TEXT("Talk, pick up or read"),TEXT("Falar, pegar ou ler"));
            if(Visit)Right(TEXT("Tab / F10"),TEXT("Hide or show guides"),TEXT("Ocultar ou exibir guias"));
            else Right(TEXT("J  /  Tab"),TEXT("Bakery case"),TEXT("Caso da padaria"));
            Right(TEXT("B"),TEXT("Bronze Yard"),TEXT("Pátio de Bronze"));
            Right(TEXT("M"),TEXT("District map"),TEXT("Mapa do bairro"));
            Right(TEXT("0–9, B"),TEXT("Travel on the map"),TEXT("Viajar pelo mapa"));
            Right(TEXT("M   Y"),TEXT("Mangana Grove"),TEXT("Bosque de Mangana"));
            Right(TEXT("M   G"),TEXT("Hippodrome"),TEXT("Hipódromo"));
            Right(TEXT("M   C"),TEXT("Basilica Cistern"),TEXT("Cisterna da Basílica"));
        }
    }
    P.FlowerRule(59,653,W-118);
    if(!Room&&!Flying)
    {
        Entry(62,703,326,TEXT("F5 / F9"),TEXT("Save / restore view"),TEXT("Salvar / voltar à vista"));
        Entry(410,703,287,TEXT("L"),TEXT("Change time"),TEXT("Mudar a hora"));
        Entry(725,703,353,TEXT("G"),TEXT("Fly / return"),TEXT("Voar / voltar"));
        Entry(62,758,326,TEXT("I"),TEXT("Examine bread"),TEXT("Examinar pão"));
        Entry(410,758,287,TEXT("F"),TEXT("Eat bread"),TEXT("Comer o pão"));
        Entry(725,758,353,TEXT("K"),TEXT("Mosaic hypotheses"),TEXT("Mosaicos hipotéticos"));
    }
    else
    {
        P.Mid(Room?(Visit?(PT?TEXT("Volte à rua para acessar as vistas salvas."):TEXT("Return to the street to use saved views.")):
                          (PT?TEXT("O diário e as vistas salvas voltam à superfície."):TEXT("The journal and saved views return on the street."))):
                  (PT?TEXT("Procure um trecho aberto de rua antes de pousar."):TEXT("Look for a clear stretch of street before landing.")),
              W*.5f,701,26,Light,W-174);
        Entry(62,758,326,TEXT("F10"),TEXT("Hide guides"),TEXT("Ocultar texto"));
        Entry(410,758,287,TEXT("F12"),TEXT("Capture"),TEXT("Capturar"));
        Entry(725,758,353,TEXT("F3"),TEXT("Light study"),TEXT("Estudo de luz"));
    }
    P.Rule(58,809,W-116);
    Entry(62,861,326,TEXT("H  /  Esc"),TEXT("Close help"),TEXT("Fechar ajuda"));
    Entry(410,861,287,TEXT("O"),TEXT("Settings"),TEXT("Opções"));
    Entry(725,861,353,TEXT("F4"),TEXT("Mosaic credits"),TEXT("Créditos dos mosaicos"));
    P.Flush();
}
}

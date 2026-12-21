#include "DelveTuning.h"
#include "DelveView.h"
#include "YardMenuArt.h"

namespace RegiaDelveTuning
{
struct FKnob
{
    int32 FDelveTuning::* Field;
    int32 Min,Max,Step;
    const TCHAR* EN;
    const TCHAR* PT;
};
static const FKnob Options[]={
    {&FDelveTuning::Speed,70,150,5,TEXT("Attack speed"),TEXT("Velocidade de ataque")},
    {&FDelveTuning::Power,60,160,5,TEXT("Weapon and spell damage"),TEXT("Dano de armas e feitiços")},
    {&FDelveTuning::Force,50,200,10,TEXT("Enemy damage"),TEXT("Dano dos inimigos")},
    {&FDelveTuning::Wind,70,160,5,TEXT("Enemy warning time"),TEXT("Tempo de aviso inimigo")},
    {&FDelveTuning::Aim,0,160,10,TEXT("Aim assist"),TEXT("Auxílio de mira")},
    {&FDelveTuning::Stop,0,180,10,TEXT("Pause on impact"),TEXT("Pausa no impacto")},
    {&FDelveTuning::Shake,0,150,10,TEXT("Camera shake"),TEXT("Tremor da câmera")},
    {&FDelveTuning::Digits,0,2,1,TEXT("Damage numbers"),TEXT("Números de dano")},
    {&FDelveTuning::Compact,0,1,1,TEXT("Combat HUD"),TEXT("Interface de combate")},
    {&FDelveTuning::TrackAction,0,3,1,TEXT("Combat camera"),TEXT("Câmera de combate")},
    {&FDelveTuning::Outline,0,100,10,TEXT("Player outline in crowds"),TEXT("Contorno na multidão")},
    {&FDelveTuning::Trails,0,2,1,TEXT("Weapon trails"),TEXT("Rastros das armas")}
};
static_assert(UE_ARRAY_COUNT(Options)==FDelveTuning::Count);

struct FLayout
{
    float Size,W,H,L,T;
    FLayout(int32 Width,int32 Height)
    {
        Size=FMath::Min(Width/810.f,Height/760.f);
        W=Width/Size;H=Height/Size;L=(W-754)*.5f;T=(H-704)*.5f;
    }
    float Y(int32 I) const{return T+139+I*40.f;}
    FDelveTuning::FCell At(float X,float V)const
    {
        X=X/Size-L;V/=Size;
        if(X<22||X>732)return {};
        for(int32 I=0;I<FDelveTuning::Count;++I)
            if(FMath::Abs(V-Y(I))<20.f)return {I,X<344?0:X<402?-1:X>=674?1:0};
        if(V<T+618||V>T+673)return {};
        if(X<=346)return {FDelveTuning::Reset,0};
        if(X>=365)return {FDelveTuning::Done,0};
        return {};
    }
};
}

void FDelveTuning::Change(int32 Row,int32 Direction,int32 Selected,bool Restore)
{
    if(Restore)
    {
        const bool Visible=Open,Locked=Expedition;
        *this=FDelveTuning{};
        Open=Visible;Expedition=Locked;
        if(Locked)Focus=FirstDisplay;
        return;
    }
    const int32 Start=Expedition?FirstDisplay:0;
    if(Selected>=0&&Selected<Start)return;
    if(Selected>=Start&&Selected<Count)Focus=Selected;
    Focus=Start+(FMath::Max(Start,Focus)-Start+FMath::Clamp(Row,-1,1)+Count-Start)%(Count-Start);
    const auto& Knob=RegiaDelveTuning::Options[Focus];
    int32& Value=this->*Knob.Field;
    Value=FMath::Clamp(Value+FMath::Clamp(Direction,-1,1)*Knob.Step,Knob.Min,Knob.Max);
}

FDelveTuning::FCell FDelveTuning::Pick(int32 Width,int32 Height,float X,float Y)
{
    Hover=Width>0&&Height>0?RegiaDelveTuning::FLayout(Width,Height).At(X,Y):FCell{};
    if(Expedition&&Hover.Row<FirstDisplay)Hover={};
    return Hover;
}

void FDelveTuning::Draw(AHUD& Hud,UCanvas& Canvas,const FDelveView& V)const
{
    using namespace RegiaYardUI;
    if(Canvas.SizeX<=0||Canvas.SizeY<=0||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return;
    const RegiaDelveTuning::FLayout L(Canvas.SizeX,Canvas.SizeY);
    const float X=L.L,Y=L.T;
    FPaint P(Hud,Canvas,L.Size,0,0);
    P.UseGuideType();P.FineLines=true;
    const auto T=[&](const TCHAR* EN,const TCHAR* PT){return V.PT?PT:EN;};
    P.Rect(0,0,L.W,L.H,Fade(Ink,.53f));
    P.Plate(X,Y,754,704,Brass,Fade(Ink,.97f),16,2);
    P.Label(T(TEXT("Combat tuning"),TEXT("Ajustes de combate")),X+33,Y+44,38,Ivory,489);
    P.End(T(TEXT("PAUSED"),TEXT("PAUSA")),X+719,Y+43,18,Gold,144);
    P.Label(V.Pad?T(TEXT("D-pad to select and adjust"),TEXT("Use o direcional para selecionar e ajustar")):
        T(TEXT("Arrow keys or mouse wheel to adjust"),TEXT("Use as setas ou a roda do mouse para ajustar")),
        X+34,Y+85,20,Mist,407);
    P.End(T(TEXT("Settings last for this visit"),TEXT("Ajustes só nesta visita")),X+719,Y+85,20,Gold,255);
    P.FlowerRule(X+25,Y+112,704);
    for(int32 I=0;I<Count;++I)
    {
        const auto& Knob=RegiaDelveTuning::Options[I];
        const int32 Value=this->*Knob.Field;
        const float At=L.Y(I);
        const bool Active=Focus==I;
        if(Active)P.Cut(X+20,At-20,714,40,Fade(Brass,.31f),Fade(Brass,.23f),7);
        if(Active)P.Diamond(X+36,At,4,Light);
        P.Label(T(Knob.EN,Knob.PT),X+54,At,22,Active?Ivory:Mist,282);
        if(Expedition&&I<FirstDisplay)
        {
            P.End(T(TEXT("Practice only"),TEXT("Só no treino")),X+714,At,19,Mist,280);
            continue;
        }
        for(int32 D:{-1,1})
        {
            const float Mid=X+(D<0?373:703);
            const bool Hot=!V.Pad&&Hover.Row==I&&Hover.Side==D;
            const bool Disabled=D<0?Value<=Knob.Min:Value>=Knob.Max;
            const auto Tint=Disabled?Edge:Hot?Ink:Gold;
            P.Plate(Mid-23,At-18,46,36,Disabled?Edge:Brass,Hot&&!Disabled?Light:Slate,5);
            P.Line(Mid-8,At,Mid+8,At,Tint,2);
            if(D>0)P.Line(Mid,At-8,Mid,At+8,Tint,2);
        }
        if(Knob.Field==&FDelveTuning::Compact)
            P.Mid(Value?T(TEXT("Compact"),TEXT("Compacta")):T(TEXT("Detailed"),TEXT("Detalhada")),X+538,At,20,Ivory,252);
        else if(Knob.Field==&FDelveTuning::TrackAction)
        {
            const auto* Label=Value==3?T(TEXT("Right diagonal"),TEXT("Diagonal direita")):
                Value==2?T(TEXT("Left diagonal"),TEXT("Diagonal esquerda")):
                Value==1?T(TEXT("Adaptive"),TEXT("Adaptável")):T(TEXT("Player"),TEXT("Jogador"));
            P.Mid(Label,X+538,At,20,Ivory,252);
        }
        else if(Knob.Field==&FDelveTuning::Trails)
        {
            const auto* Label=Value==2?T(TEXT("Full"),TEXT("Intensos")):Value==1?
                T(TEXT("Soft"),TEXT("Suaves")):T(TEXT("Off"),TEXT("Desligados"));
            P.Mid(Label,X+538,At,22,Active?Light:Ivory,252);
        }
        else if(Knob.Field==&FDelveTuning::Digits)
        {
            const auto* Label=Value==2?T(TEXT("All"),TEXT("Todos")):Value==1?
                T(TEXT("Critical and incoming"),TEXT("Críticos e dano sofrido")):T(TEXT("Off"),TEXT("Desligados"));
            P.Mid(Label,X+538,At,20,Ivory,252);
        }
        else
        {
            const float Ratio=float(Value-Knob.Min)/(Knob.Max-Knob.Min);
            P.Rect(X+412,At-3,166,6,Edge);
            if(Ratio>0)P.Rect(X+412,At-3,166*Ratio,6,Active?Gold:Brass);
            P.Diamond(X+412+166*Ratio,At,5,Active?Light:Ivory);
            P.End(FString::Printf(TEXT("%d%%"),Value),X+661,At,21,Ivory,70);
        }
    }
    P.Rule(X+27,Y+609,700);
    const bool HotDone=!V.Pad&&Hover.Row==Done;
    P.Plate(X+23,Y+619,322,53,Brass,!V.Pad&&Hover.Row==Reset?Brass:Slate,8);
    P.Mid((V.Pad?FString(TEXT("X    ")):FString(TEXT("R    ")))+T(TEXT("Defaults"),TEXT("Restaurar")),X+184,Y+645,22,Ivory,290);
    P.Cut(X+365,Y+619,366,53,HotDone?Ivory:Light,HotDone?Gold:Honey,8);
    P.Mid((V.Pad?FString(TEXT("B    ")):FString(TEXT("F2    ")))+T(TEXT("Resume"),TEXT("Continuar")),X+548,Y+645,22,Ink,330);
    P.Flush();
}

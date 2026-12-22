#include "DelveTuning.h"
#include "DelveView.h"
#include "YardMenuArt.h"
#include "Folio.h"
#include "IronSettings.inl"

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
    using FBox=RegiaYardUI::IronSettings::FRect;
    bool Dark,Restricted;
    float Size,W,H,L,T,Extra;
    FLayout(int32 Width,int32 Height,bool Expedition)
    {
        Dark=RegiaYardUI::Folio::Iron();
        Restricted=Dark&&Expedition;
        Size=FMath::Min(Width/810.f,Height/760.f);
        W=Width/Size;H=Height/Size;
        Extra=!Dark&&RegiaYardUI::Folio::On()&&W>=1070?FMath::Min(321.f,W-810):0.f;
        L=Dark?FMath::Min(W*.04f,(W-754)*.5f):(W-754+Extra)*.5f;
        T=(H-PanelHeight())*.5f;
    }
    float PanelHeight()const{return Restricted?640.f:704.f;}
    float Y(int32 I)const
    {
        if(Restricted)return T+211+(I-FDelveTuning::FirstDisplay)*43.f;
        if(Dark&&I<FDelveTuning::FirstDisplay)return T+125+I*36.f;
        return T+139+I*40.f;
    }
    FBox Row(int32 I)const
    {
        const float Height=Restricted?42.f:Dark&&I<FDelveTuning::FirstDisplay?34.f:40.f;
        return {L+20,Y(I)-.5f*Height,714,Height};
    }
    FBox Arrow(int32 I,int32 D)const
    {
        const auto B=Row(I);
        return {L+(D<0?350.f:680.f),B.Y+2,46,B.H-4};
    }
    FBox Footer(int32 Id)const
    {
        const float B=T+PanelHeight()-85;
        return Id==FDelveTuning::Reset?FBox{L+23,B,322,53}:FBox{L+365,B,366,53};
    }
    FDelveTuning::FCell At(float X,float V)const
    {
        X/=Size;V/=Size;
        for(int32 I=Restricted?FDelveTuning::FirstDisplay:0;I<FDelveTuning::Count;++I)
        {
            if(!Row(I).Has(X,V))continue;
            for(const int32 D:{-1,1})if(Arrow(I,D).Has(X,V))return {I,D};
            return {I,0};
        }
        for(const int32 Id:{FDelveTuning::Reset,FDelveTuning::Done})if(Footer(Id).Has(X,V))return {Id,0};
        return {};
    }
};

static FString Reading(const FDelveTuning& State,const FKnob& Knob,bool Portuguese)
{
    const auto T=[&](const TCHAR* EN,const TCHAR* PT){return Portuguese?PT:EN;};
    const int32 Value=State.*Knob.Field;
    if(Knob.Field==&FDelveTuning::Compact)
        return Value?T(TEXT("Compact"),TEXT("Compacta")):T(TEXT("Detailed"),TEXT("Detalhada"));
    if(Knob.Field==&FDelveTuning::TrackAction)
        return Value==3?T(TEXT("Right diagonal"),TEXT("Diagonal direita")):
            Value==2?T(TEXT("Left diagonal"),TEXT("Diagonal esquerda")):
            Value==1?T(TEXT("Adaptive"),TEXT("Adaptável")):T(TEXT("Player"),TEXT("Jogador"));
    if(Knob.Field==&FDelveTuning::Trails)
        return Value==2?T(TEXT("Full"),TEXT("Intensos")):Value==1?
            T(TEXT("Soft"),TEXT("Suaves")):T(TEXT("Off"),TEXT("Desligados"));
    if(Knob.Field==&FDelveTuning::Digits)
        return Value==2?T(TEXT("All"),TEXT("Todos")):Value==1?
            T(TEXT("Critical and incoming"),TEXT("Críticos e dano sofrido")):T(TEXT("Off"),TEXT("Desligados"));
    return FString::Printf(TEXT("%d%%"),Value);
}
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
    Hover=Width>0&&Height>0?RegiaDelveTuning::FLayout(Width,Height,Expedition).At(X,Y):FCell{};
    if(Expedition&&Hover.Row<FirstDisplay)Hover={};
    return Hover;
}

void FDelveTuning::Draw(AHUD& Hud,UCanvas& Canvas,const FDelveView& V)const
{
    using namespace RegiaYardUI;
    if(Canvas.SizeX<=0||Canvas.SizeY<=0||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return;
    const RegiaDelveTuning::FLayout L(Canvas.SizeX,Canvas.SizeY,Expedition);
    const float X=L.L,Y=L.T;
    FPaint P(Hud,Canvas,L.Size,0,0);
    P.UseGuideType();P.FineLines=true;
    const auto T=[&](const TCHAR* EN,const TCHAR* PT){return V.PT?PT:EN;};
    const bool Book=Folio::On();
    if(Book)
    {
        Folio::Shade(P,L.Dark?.16f:.61f);
        const int32 Row=FMath::Clamp(Focus,Expedition?FirstDisplay:0,Count-1);
        const auto& Selected=RegiaDelveTuning::Options[Row];
        const int32 Current=this->*Selected.Field;
        const TCHAR* Notes[]={
            T(TEXT("Affects new swings. A strike already in motion keeps its timing."),TEXT("Muda os próximos ataques. Um golpe iniciado mantém o tempo.")),
            T(TEXT("Scales the damage you deal with weapons and spells."),TEXT("Ajusta o dano causado por suas armas e feitiços.")),
            T(TEXT("Scale incoming damage to practise against stronger or weaker blows."),TEXT("Treine contra golpes mais leves ou mais fortes.")),
            T(TEXT("Higher values give you longer to read the next enemy attack."),TEXT("Um valor maior dá mais tempo para ler o próximo ataque.")),
            T(TEXT("Set how strongly a strike turns towards a nearby target."),TEXT("Ajuste o quanto o golpe se volta para um alvo próximo.")),
            T(TEXT("Adjust the short freeze when a blow lands. Zero removes the pause."),TEXT("Ajuste a breve pausa no acerto. Zero remove a pausa.")),
            T(TEXT("Reduce the jolt on impact. Zero keeps the camera steady."),TEXT("Reduza o tremor no impacto. Zero mantém a câmera estável.")),
            T(TEXT("Choose which hits show numbers over the fighters."),TEXT("Escolha quais golpes mostram valores sobre os lutadores.")),
            T(TEXT("Compact leaves more of the floor visible. Detailed adds labels and timings."),TEXT("A interface compacta mostra mais do chão. A detalhada inclui nomes e tempos.")),
            T(TEXT("Follow the player or frame the action. Diagonals also turn movement."),TEXT("Siga o jogador ou a luta. As diagonais também giram o movimento.")),
            T(TEXT("Make your silhouette easier to follow when enemies surround you."),TEXT("Destaque a silhueta do personagem quando os inimigos o cercam.")),
            T(TEXT("Change the light left by a swing. Reach and damage stay the same."),TEXT("Regule a luz do golpe. Alcance e dano continuam iguais."))
        };
        static_assert(UE_ARRAY_COUNT(Notes)==Count);
        const TCHAR* Device=V.Pad?T(TEXT("D-pad to select and adjust"),TEXT("Selecione e ajuste com o direcional")):
            T(TEXT("Arrows or mouse wheel to adjust"),TEXT("Ajuste com as setas ou a roda do mouse"));
        if(L.Dark)
        {
            // Compare the camera and silhouettes against the frozen encounter.
            // In an expedition the five training rules share one lock notice.
            const FDelveTuning Defaults;
            const int32 First=Expedition?FirstDisplay:0;
            const float Height=L.PanelHeight();
            Folio::Book(P,X,Y,754,Height);
            P.Label(Expedition?T(TEXT("Combat display"),TEXT("Visão de combate")):
                T(TEXT("Combat tuning"),TEXT("Ajustes de combate")),X+26,Y+32,35,Ivory,384);
            P.End(T(TEXT("Paused   ·   This visit only"),TEXT("Pausa   ·   Só nesta visita")),X+727,Y+32,20,Gold,300);
            if(Expedition)
            {
                P.Rect(X+20,Y+67,714,82,Fade(Slate,.86f));
                P.Label(T(TEXT("Practice only"),TEXT("Só no treino")),X+33,Y+89,20,Gold,683);
                Folio::TextBlock(P,T(TEXT("Attack speed, damage dealt and taken, enemy warnings and aim assist stay fixed."),
                    TEXT("Velocidade de ataque, dano causado e sofrido, avisos e auxílio de mira ficam fixos.")),
                    X+33,Y+100,685,44,19,Mist);
            }
            const auto Heading=[&](float At,bool Rules)
            {
                const bool Focused=Rules==(Row<FirstDisplay);
                P.Label(Rules?T(TEXT("PRACTICE RULES"),TEXT("REGRAS DE TREINO")):
                    T(TEXT("DISPLAY & FEEDBACK"),TEXT("VISÃO E IMPACTO")),
                    X+26,At,18,Focused?Gold:Smoke,301);
                if(Focused)
                    P.End(FString(T(TEXT("Default   "),TEXT("Padrão   ")))+
                        RegiaDelveTuning::Reading(Defaults,Selected,V.PT),X+727,At,19,Mist,388);
            };
            if(!Expedition)Heading(Y+94,true);
            Heading(Y+(Expedition?171:302),false);
            Folio::TextBlock(P,Notes[Row],X+26,Y+(Expedition?497.f:52.f),702,
                Expedition?47.f:29.f,19.5f,Ivory);
            for(int32 I=First;I<Count;++I)
            {
                const auto& Knob=RegiaDelveTuning::Options[I];
                const auto B=L.Row(I);
                const bool Active=I==Row;
                const int32 Value=this->*Knob.Field;
                Folio::Row(P,B.X,B.Y,B.W,B.H,Active,!V.Pad&&Hover.Row==I&&!Hover.Side);
                if(Active)P.Diamond(B.X+14,B.CY(),3.5f,Light,1.35f);
                P.Label(T(Knob.EN,Knob.PT),B.X+29,B.CY(),21,Active?Light:Mist,286);
                const auto A=L.Arrow(I,-1),Z=L.Arrow(I,1);
                for(const int32 D:{-1,1})
                    IronSettings::Step(P,D<0?A:Z,D,Active,!V.Pad&&Hover.Row==I&&Hover.Side==D,
                        D<0?Value>Knob.Min:Value<Knob.Max);
                const FString Text=RegiaDelveTuning::Reading(*this,Knob,V.PT);
                const int32 Segments=(Knob.Max-Knob.Min)/Knob.Step;
                if(Segments<=3)P.Mid(Text,(A.CX()+Z.CX())*.5f,B.CY(),20,Active?Light:Ivory,Z.X-A.X-A.W-12);
                else
                {
                    // These steps show progression. Arrows, wheel or d-pad
                    // change a value one step at a time.
                    const float Pitch=(Z.X-A.X-A.W-111.f)/Segments;
                    for(int32 J=0;J<Segments;++J)
                        P.Rect(A.X+A.W+16+J*Pitch,B.CY()-3,Pitch-2,6,
                            Value>Knob.Min+J*Knob.Step?(Active?Gold:Mist):Edge);
                    P.End(Text,Z.X-16,B.CY(),21,Active?Light:Ivory,72);
                }
            }
            for(const int32 Id:{Reset,Done})
            {
                const auto B=L.Footer(Id);
                const bool Resume=Id==Done;
                const FTint Dye=Folio::Button(P,B.X,B.Y,B.W,B.H,!V.Pad&&Hover.Row==Id,true,Resume);
                const auto Key=Resume?(V.Pad?TEXT("B"):TEXT("F2")):(V.Pad?TEXT("X"):TEXT("R"));
                const auto Action=Resume?T(TEXT("Resume"),TEXT("Continuar")):
                    T(TEXT("Reset this visit"),TEXT("Redefinir nesta visita"));
                P.Mid(FString(Key)+TEXT("    ")+Action,B.CX(),B.CY(),22,Dye,B.W-19);
            }
            P.Mid(Device,X+377,Y+Height-16,18,Mist,686);
            P.Flush();
            return;
        }
        const TCHAR* Scope=Expedition?T(TEXT("Expedition   ·   Visit only"),TEXT("Expedição   ·   Só nesta visita")):
            T(TEXT("Practice   ·   Visit only"),TEXT("Treino   ·   Só nesta visita"));
        Folio::Book(P,X-L.Extra,Y,754+L.Extra,704);
        if(L.Extra>0)
        {
            const float A=X-L.Extra+10,Span=L.Extra-11;
            Folio::Leaf(P,A,Y+9,Span,686,false);
            Folio::Print(P,Row<FirstDisplay?Folio::EPlate::Guard:Folio::EPlate::Catacomb,
                A+5,Y+14,Span-10,295,.5f,.34f);
            Folio::Bookmark(P,A+23,Y+9,43,74,Folio::Wax);
            P.Mid(Row<FirstDisplay?TEXT("I"):TEXT("II"),A+44,Y+38,24,Ivory,30);
            Folio::Band(P,A+16,Y+329,Span-32,Folio::Ruling,.8f);
            P.Label(Row<FirstDisplay?T(TEXT("PRACTICE"),TEXT("TREINO")):T(TEXT("PRESENTATION"),TEXT("APRESENTAÇÃO")),
                A+20,Y+365,17,Folio::Rubric,Span-40);
            Folio::TextBlock(P,T(Selected.EN,Selected.PT),A+20,Y+380,Span-40,63,27,Folio::Script);
            Folio::TextBlock(P,Notes[Row],A+20,Y+456,Span-40,102,20,Folio::Sepia,0,false);
            const int32 Total=(Selected.Max-Selected.Min)/Selected.Step;
            const float Range=Span-54;
            if(Total<=3)
            {
                for(int32 I=0;I<=Total;++I)P.Diamond(A+27+I*Range/Total,Y+587,7,
                    Current==Selected.Min+I*Selected.Step?Folio::Rubric:Folio::Ruling);
            }
            else
            {
                const float RangeFill=Range*(Current-Selected.Min)/(Selected.Max-Selected.Min);
                P.Rect(A+27,Y+584,Range,6,Folio::Ruling);
                if(RangeFill>0)P.Rect(A+27,Y+584,RangeFill,6,Folio::Rubric);
                P.Diamond(A+27+RangeFill,Y+587,7,Folio::Rubric);
            }
            Folio::TextBlock(P,T(TEXT("Changes end when you leave the vault."),TEXT("Os ajustes terminam ao sair da cripta.")),
                A+20,Y+613,Span-40,60,18,Folio::Rubric);
        }
        P.Label(T(TEXT("Combat tuning"),TEXT("Ajustes de combate")),X+29,Y+38,36,Ivory,384);
        P.End(Scope,X+723,Y+37,20,Gold,319);
        P.Label(Device,X+30,Y+72,18.5f,Mist,472);
        P.End(T(TEXT("PAUSED"),TEXT("PAUSA")),X+722,Y+72,17,Gold,180);
        if(L.Extra<=0)P.Label(Notes[Row],X+30,Y+97,18,Ivory,694);
        else Folio::Band(P,X+26,Y+102,702,Folio::Foil,.77f);
    }
    else
    {
        P.Rect(0,0,L.W,L.H,Fade(Ink,.53f));
        P.Plate(X,Y,754,704,Brass,Fade(Ink,.97f),16,2);
        P.Label(T(TEXT("Combat tuning"),TEXT("Ajustes de combate")),X+33,Y+44,38,Ivory,489);
        P.End(T(TEXT("PAUSED"),TEXT("PAUSA")),X+719,Y+43,18,Gold,144);
        P.Label(V.Pad?T(TEXT("D-pad to select and adjust"),TEXT("Use o direcional para selecionar e ajustar")):
            T(TEXT("Arrow keys or mouse wheel to adjust"),TEXT("Use as setas ou a roda do mouse para ajustar")),
            X+34,Y+85,20,Mist,407);
        P.End(T(TEXT("Settings last for this visit"),TEXT("Ajustes só nesta visita")),X+719,Y+85,20,Gold,255);
        P.FlowerRule(X+25,Y+112,704);
    }
    for(int32 I=0;I<Count;++I)
    {
        const auto& Knob=RegiaDelveTuning::Options[I];
        const int32 Value=this->*Knob.Field;
        const float At=L.Y(I);
        const bool Active=Focus==I;
        if(Book)
        {
            Folio::Row(P,X+20,At-20,714,40,Active,!V.Pad&&Hover.Row==I);
            if(I==FirstDisplay)P.Rect(X+20,At-20,714,1.7f,Gold);
            if(!Active)P.Mid(I<FirstDisplay?TEXT("I"):TEXT("II"),X+36,At,15,Gold,17);
        }
        else if(Active)P.Cut(X+20,At-20,714,40,Fade(Brass,.31f),Fade(Brass,.23f),7);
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
            const auto Tint=Book?Folio::Button(P,Mid-23,At-18,46,36,Hot,!Disabled):Disabled?Edge:Hot?Ink:Gold;
            if(!Book)P.Plate(Mid-23,At-18,46,36,Disabled?Edge:Brass,Hot&&!Disabled?Light:Slate,5);
            P.Line(Mid-8,At,Mid+8,At,Tint,2);
            if(D>0)P.Line(Mid,At-8,Mid,At+8,Tint,2);
        }
        if(Knob.Field==&FDelveTuning::Compact||Knob.Field==&FDelveTuning::TrackAction||
           Knob.Field==&FDelveTuning::Trails||Knob.Field==&FDelveTuning::Digits)
        {
            const bool Trail=Knob.Field==&FDelveTuning::Trails;
            P.Mid(RegiaDelveTuning::Reading(*this,Knob,V.PT),X+538,At,Trail?22.f:20.f,Trail&&Active?Light:Ivory,252);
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
    if(Book)
    {
        const auto Back=Folio::Button(P,X+23,Y+619,322,53,!V.Pad&&Hover.Row==Reset);
        const auto DoneTint=Folio::Button(P,X+365,Y+619,366,53,HotDone,true,true);
        P.Mid((V.Pad?FString(TEXT("X   ")):FString(TEXT("R   ")))+
            T(TEXT("Reset this visit"),TEXT("Restaurar esta visita")),X+184,Y+645,21,Back,298);
        P.Mid((V.Pad?FString(TEXT("B   ")):FString(TEXT("F2   ")))+
            T(TEXT("Resume"),TEXT("Continuar")),X+548,Y+645,22,DoneTint,330);
        P.Flush();
        return;
    }
    P.Plate(X+23,Y+619,322,53,Brass,!V.Pad&&Hover.Row==Reset?Brass:Slate,8);
    P.Mid((V.Pad?FString(TEXT("X    ")):FString(TEXT("R    ")))+T(TEXT("Defaults"),TEXT("Restaurar")),X+184,Y+645,22,Ivory,290);
    P.Cut(X+365,Y+619,366,53,HotDone?Ivory:Light,HotDone?Gold:Honey,8);
    P.Mid((V.Pad?FString(TEXT("B    ")):FString(TEXT("F2    ")))+T(TEXT("Resume"),TEXT("Continuar")),X+548,Y+645,22,Ink,330);
    P.Flush();
}

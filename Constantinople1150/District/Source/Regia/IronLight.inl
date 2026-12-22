// A/B grading shares one set of control positions between paint, input,
// resize and TestStudy. Local units are independent of world render scale.
namespace RegiaLight
{
struct FDesk
{
    static constexpr float W=536,H=765;
    static constexpr float Start=219,Length=200;
    enum EId : int32 { Page, Row=FLightStudy::Pages, Button=Row+FLightStudy::Rows, Hour=Button+4, Close, Last };
    struct FBox
    {
        float X,Y,Width,Height;
        bool Contains(float U,float V)const{return U>=X&&U<X+Width&&V>=Y&&V<Y+Height;}
        float Mid()const{return Y+Height*.5f;}
    };
    const float K,X,Y;
    FDesk(float SX,float SY):K(FMath::Min(SX/1056.f,SY/825.f)),
        X(SX*.029f),Y((SY-H*K)*.5f){}
    static FBox Box(int32 Id)
    {
        if(Id==Close)return {467,21,44,44};
        if(Id==Hour)return {307,21,149,44};
        if(Id>=Button)return {25.f+123*(Id-Button),599,117,47};
        if(Id>=Row)return {25,150.f+55*(Id-Row),486,50};
        return {25.f+123*(Id-Page),83,117,44};
    }
    int32 Hit(float PX,float PY)const
    {
        if(!(K>0))return INDEX_NONE;
        for(int32 I=0;I<Last;++I)
            if(Box(I).Contains((PX-X)/K,(PY-Y)/K))return I;
        return INDEX_NONE;
    }
    float Fraction(float PX)const{return K>0?FMath::Clamp(((PX-X)/K-Start)/Length,0.f,1.f):0.f;}
    bool Valid()const
    {
        for(int32 I=0;I<Last;++I)
        {
            const auto B=Box(I);
            for(float A:{.01f,.5f,.99f})
                if(Hit(X+K*(B.X+B.Width*A),Y+K*(B.Y+B.Height*A))!=I)return false;
            if(Hit(X+K*(B.X+B.Width+1),Y+K*B.Mid())!=INDEX_NONE)return false;
        }
        for(int32 N=0;N<=100;++N)
            if(FMath::RoundToInt(100*Fraction(X+K*(Start+Length*N/100)))!=N)return false;
        return true;
    }
};

static FString Reading(int32 Index,float Value)
{
    const auto Unit=Index==FLightStudy::Heat?TEXT(" K"):
        Index==FLightStudy::Elevation||Index==FLightStudy::Azimuth||Index==FLightStudy::CameraTilt||Index==FLightStudy::RunWide?
        TEXT("°"):Index==FLightStudy::Arm||Index==FLightStudy::Across||Index==FLightStudy::Height?TEXT(" cm"):TEXT("");
    return FString::Printf(TEXT("%.*f%s"),Controls[Index].Precision,Value,Unit);
}

static void GradePanel(AHUD& Hud,UCanvas& Canvas,const ADistrictMode& M,float PX,float PY)
{
    using namespace RegiaYardUI;
    const auto& S=M.Study;
    const bool PT=M.bPortuguese;
    const FDesk Layout(Canvas.SizeX,Canvas.SizeY);
    if(Layout.K<=0)return;
    const int32 Hit=Layout.Hit(PX,PY);
    FPaint P(Hud,Canvas,Layout.K,Layout.X,Layout.Y);
    P.UseGuideType();
    P.FineLines=true;
    Folio::Stone(P,0,0,FDesk::W,FDesk::H,.98f);
    P.Label(PT?TEXT("Estudo de luz"):TEXT("Light study"),25,42,34,Ivory,263);
    auto Control=[&](int32 Id,const FString& Label,bool On=false,bool Action=false)
    {
        const auto B=Layout.Box(Id);
        const auto C=On?Folio::Row(P,B.X,B.Y,B.Width,B.Height,true,Hit==Id):
            Folio::Button(P,B.X,B.Y,B.Width,B.Height,Hit==Id,true,Action);
        P.Mid(Label,B.X+.5f*B.Width,B.Mid(),19,C,B.Width-12);
    };
    Control(FDesk::Hour,M.bNight?(PT?TEXT("L   ·   Noite"):TEXT("L   ·   Night")):(PT?TEXT("L   ·   Dia"):TEXT("L   ·   Day")));
    Control(FDesk::Close,TEXT("×"));
    const TCHAR* Titles[]={TEXT("Sun"),TEXT("Air & fire"),TEXT("Colour"),TEXT("Camera"),
        TEXT("Sol"),TEXT("Ar e fogo"),TEXT("Cor"),TEXT("Câmera")};
    for(int32 I=0;I<S.Pages;++I)Control(FDesk::Page+I,Titles[I+4*PT],I==S.Page);
    const auto Bar=S.bCompare?Smoke:Gold;
    for(int32 I=0;I<S.Rows;++I)
    {
        const auto B=Layout.Box(FDesk::Row+I);
        const int32 Index=S.Page*S.Rows+I;
        const auto& C=Controls[Index];
        const float V=M.LightValue(FLightStudy::EField(Index));
        float T=FMath::Clamp((V-C.Lo)/(C.Hi-C.Lo),0.f,1.f);
        if(Index==FLightStudy::Energy)T=FMath::Pow(T,1.f/3.f);
        const bool Active=I==S.Row;
        const float Mid=B.Mid(),Handle=FDesk::Start+T*FDesk::Length;
        Folio::Row(P,B.X,B.Y,B.Width,B.Height,Active,!S.bCompare&&Hit==FDesk::Row+I);
        P.Label(PT?C.LabelPT:C.Label,39,Mid,21,Active?Light:Ivory,158);
        P.Rect(FDesk::Start,Mid-1,FDesk::Length,3,Pigment(0x655f5a));
        P.Rect(FDesk::Start,Mid-1,T*FDesk::Length,3,Bar);
        P.Rect(Handle-3,Mid-9,6,19,S.bCompare?Mist:Active?Light:Gold);
        P.End(Reading(Index,V),503,Mid,19,Active?Light:Mist,74);
    }
    const int32 At=S.Page*S.Rows+S.Row;
    const auto& C=Controls[At];
    P.Label(S.bCompare?(PT?TEXT("A    Referência fixa"):TEXT("A    Locked reference")):
        (PT?TEXT("B    Edição ao vivo"):TEXT("B    Live adjustment")),27,562,21,Gold,233);
    P.End(Reading(At,C.Lo)+TEXT("   –   ")+Reading(At,C.Hi),508,562,19,Mist,219);
    Control(FDesk::Button,S.bCompare?(PT?TEXT("Ver B"):TEXT("Show B")):(PT?TEXT("Ver A"):TEXT("Show A")));
    Control(FDesk::Button+1,FString::Printf(TEXT("%s %d"),PT?TEXT("Banco"):TEXT("Slot"),S.Bank));
    Control(FDesk::Button+2,PT?TEXT("K   Salvar"):TEXT("K   Save"),false,!S.bCompare&&Hit==FDesk::Button+2);
    Control(FDesk::Button+3,PT?TEXT("J   Abrir"):TEXT("J   Load"));
    P.Mid(PT?TEXT("Espaço   A/B     A   Fixar A     R   Restaurar     F3   Fechar"):
        TEXT("Space   A/B     A   Set reference     R   Reset     F3   Close"),268,681,18,Ivory,478);
    FString Tip=PT?TEXT("Tab   Grupo      D   Meio-dia      G   Fim de tarde"):TEXT("Tab   Group      D   Midday      G   Late sun");
    const bool Show=S.Seconds>0&&S.Feedback!=0;
    if(Show)
    {
        switch(S.Feedback)
        {
            case 1:Tip=PT?TEXT("Ajustes de dia e noite salvos"):TEXT("Day and night saved");break;
            case 2:Tip=PT?TEXT("Ajustes carregados"):TEXT("Preset loaded");break;
            case 4:Tip=PT?TEXT("Luz de dia e noite restaurada"):TEXT("Day and night lighting reset");break;
            case 5:Tip=PT?TEXT("Referência A atualizada"):TEXT("Reference A updated");break;
            case 6:Tip=PT?TEXT("Volte a B para salvar"):TEXT("Switch to B to save");break;
            case -2:Tip=PT?TEXT("Não foi possível salvar o ajuste"):TEXT("Could not save the preset");break;
            default:Tip=PT?TEXT("Banco vazio ou inacessível"):TEXT("Slot empty or unavailable");break;
        }
    }
    P.Mid(Tip,268,721,19,Show?(S.Feedback<0||S.Feedback==6?Down:Gold):Mist,478);
    P.Flush();
}
}

#include "IronSettings.inl"

// City settings in the Folio variant. Owned by Guide.cpp. The seven original
// indices are the file format, not the reading order. Mouse speed and inversion
// live in that same file and a city reset has always affected all nine.
namespace RegiaGuide::CityOptions
{
using namespace RegiaYardUI;

inline constexpr int32 Mouse=SettingCount,Invert=SettingCount+1,Rows=SettingCount+2;
inline constexpr int32 Order[]={Lens,Speed,Mouse,Invert,Brightness,RegiaGuide::Scale,Sharpen,Limit,Volume};
static_assert(UE_ARRAY_COUNT(Order)==Rows);
inline constexpr int32 Sections[]={0,4,8};
enum ECommand : int32 { Camera=Rows, Picture, Sound, Reset, Close, Language, Gauge };

struct FControl
{
    int32 Id=INDEX_NONE,Step=0;
};
using FBox=IronSettings::FRect;
struct FLayout
{
    float K,L,T;
    explicit FLayout(float W,float H):K(Folio::Iron()?FMath::Min(W/900.f,H/954.f):FMath::Min(W/856.f,H/1032.f)),
        L(FMath::Min(W*(Folio::Iron()?.038f:.05f),(W-780*K)*.5f)),T((H-(Folio::Iron()?920:992)*K)*.5f){}
    static FBox Row(int32 I)
    {
        if(Folio::Iron())return {32,181.f+49*I+(I/4)*14,716,46};
        return {32,150.f+55*I+(I/4)*50,716,53};
    }
    static FBox Arrow(int32 I,int32 D)
    {
        if(Folio::Iron())return {D<0?470.f:702.f,Row(I).Y+2,42,42};
        return {D<0?473.f:699.f,Row(I).Y+3,47,47};
    }
    static FBox Title(int32 I)
    {
        if(Folio::Iron())return {32.f+242*I,118,232,46};
        return {32,104.f+270*I,716,42};
    }
    static FBox Footer(int32 Id)
    {
        if(Folio::Iron())
        {
            if(Id==Language)return {550,17,198,45};
            if(Id==Reset)return {32,812,346,54};
            return {390,812,358,54};
        }
        if(Id==Language)return {593,33,153,49};
        if(Id==Reset)return {34,897,346,61};
        return {394,897,352,61};
    }
    static FBox Track()
    {
        if(Folio::Iron())return {54,702,671,31};
        return {54,789,671,26};
    }
    float Fraction(float U)const
    {
        const auto B=Track();
        return K>0?FMath::Clamp(((U-L)/K-B.X-10)/(B.W-20),0.f,1.f):0.f;
    }
    FControl Pick(float U,float V)const
    {
        if(K<=0)return {};
        const float X=(U-L)/K,Y=(V-T)/K;
        if(Track().Has(X,Y))return {Gauge,0};
        for(int32 I=0;I<Rows;++I)
            if(Row(I).Has(X,Y))return {I,Arrow(I,-1).Has(X,Y)?-1:Arrow(I,1).Has(X,Y)?1:0};
        for(int32 I=0;I<3;++I)if(Title(I).Has(X,Y))return {Camera+I,0};
        for(int32 Id:{int32(Reset),int32(Close),int32(Language)})
            if(Footer(Id).Has(X,Y))return {Id,0};
        return {};
    }
};
static int32 Selected(const ADistrictMode& M)
{
    if(M.MouseOption==1)return 2;
    if(M.MouseOption==2)return 3;
    for(int32 I=0;I<Rows;++I)if(Order[I]==M.Preferences.Row)return I;
    return 0;
}
static void Focus(ADistrictMode& M,int32 At)
{
    const int32 Id=Order[(At+Rows)%Rows];
    M.MouseOption=Id==Mouse?1:Id==Invert?2:0;
    if(!M.MouseOption)M.Preferences.Row=Id;
}
static bool Adjust(ADistrictMode& M,int32 D)
{
    auto& Options=M.Preferences;
    const auto Before=Options;
    if(M.MouseOption==1)Options.MousePercent=FMath::Clamp(Options.MousePercent+5*D,25,300);
    else if(M.MouseOption==2)Options.InvertMouse=D>0;
    else Options.Change(D);
    return Options.InvertMouse!=Before.InvertMouse||Options.MousePercent!=Before.MousePercent||
        Options.Values[Options.Row]!=Before.Values[Options.Row];
}

#define SET_CITY(En,Pt) (PT?TEXT(Pt):TEXT(En))
static FString TitleOf(int32 Id,bool PT)
{
    switch(Id)
    {
    case Lens:return SET_CITY("Field of view","Campo de visão");
    case Speed:return SET_CITY("Key and stick look speed","Giro por tecla e analógico");
    case Mouse:return SET_CITY("Mouse sensitivity","Sensibilidade do mouse");
    case Invert:return SET_CITY("Invert vertical mouse","Inverter eixo Y do mouse");
    case Brightness:return SET_CITY("Brightness","Brilho");
    case RegiaGuide::Scale:return SET_CITY("Render scale","Resolução interna");
    case Sharpen:return SET_CITY("Sharpness","Nitidez");
    case Limit:return SET_CITY("Frame limit","Limite de quadros");
    default:return SET_CITY("Sound volume","Volume do jogo");
    }
}
static const TCHAR* Explain(int32 Id,bool PT)
{
    switch(Id)
    {
    case Lens:return SET_CITY("A wider angle reveals more of the street. Distant people look smaller.",
        "Um ângulo maior mostra mais da rua. As pessoas ao longe parecem menores.");
    case Speed:return SET_CITY("Sets how quickly the camera turns with the keys or right stick.",
        "Controla a velocidade da câmera ao usar as teclas ou o analógico direito.");
    case Mouse:return SET_CITY("Raise this to turn farther with the same mouse movement.",
        "Aumente para girar mais com o mesmo movimento do mouse.");
    case Invert:return SET_CITY("When inverted, pushing the mouse forward looks down. The stick is unchanged.",
        "Com o eixo invertido, mover o mouse para a frente faz você olhar para baixo. O analógico não muda.");
    case Brightness:return SET_CITY("Raise exposure to see in shadow. Check the sunlit stone for lost detail.",
        "Aumente a exposição para ver nas sombras. Confira os detalhes das pedras ao sol.");
    case RegiaGuide::Scale:return SET_CITY("Lower the internal resolution for smoother movement. Fine detail may soften.",
        "Reduza a resolução interna para ganhar fluidez. Os detalhes podem ficar menos nítidos.");
    case Sharpen:return SET_CITY("Adds contrast to edges. Check fine lines on roofs and distant masonry.",
        "Aumenta o contraste nas bordas. Observe as linhas dos telhados e das pedras ao longe.");
    case Limit:return SET_CITY("Caps frames per second while the game is in focus. A lower cap can reduce GPU load.",
        "Limita os quadros por segundo com o jogo em foco. Um limite menor pode aliviar a carga da placa de vídeo.");
    default:return SET_CITY("Adjust the whole soundscape, including combat, music and city sounds.",
        "Ajuste todo o som do jogo, incluindo combate, música e sons da cidade.");
    }
}
static FString Value(const FPreferences& Set,int32 Id,bool PT)
{
    if(Id==Mouse)return FString::FromInt(Set.MousePercent)+TEXT("%");
    if(Id==Invert)return Set.InvertMouse?SET_CITY("Inverted","Invertido"):SET_CITY("Normal","Normal");
    const float V=Set.Get(Id);
    if(Id==Brightness)
    {
        FString S=FString::SanitizeFloat(V,0);
        if(PT)S.ReplaceInline(TEXT("."),TEXT(","));
        return (V>0?FString(TEXT("+")):FString())+S+TEXT(" EV");
    }
    const bool Percent=Id==Speed||Id==Sharpen||Id==Volume;
    return FString::FromInt(FMath::RoundToInt(V*(Percent?100.f:1.f)))+
        (Id==Lens?TEXT("°"):Id==Limit?TEXT(" fps"):TEXT("%"));
}
static int32 Position(const FPreferences& Set,int32 Id)
{
    return Id==Mouse?(Set.MousePercent-25)/5:Id==Invert?int32(Set.InvertMouse):Set.Values[Id];
}
static int32 Count(const FPreferences& Set,int32 Id)
{
    return Id==Mouse?56:Id==Invert?2:Set.Count(Id);
}

static void Draw(AHUD& HUD,UCanvas& Canvas,ADistrictMode& M)
{
    const FLayout Frame(Canvas.SizeX,Canvas.SizeY);
    if(Frame.K<=0)return;
    FPaint P(HUD,Canvas,Frame.K,Frame.L,Frame.T);
    const bool PT=M.bPortuguese,Pad=M.bOptionsPad;
    const auto& Set=M.Preferences;
    const int32 Current=Selected(M),Id=Order[Current];
    FControl Hot;
    float PX=0,PY=0;
    if(!Pad&&M.GetWorld())
        if(auto* PC=M.GetWorld()->GetFirstPlayerController();PC&&PC->GetMousePosition(PX,PY))Hot=Frame.Pick(PX,PY);
    const bool Error=M.OptionsWrite==EOptionsWrite::Failed;
    const bool Restored=M.Message==ENotice::Reset&&M.NoticeSeconds>0;
    const auto Status=Error?SET_CITY("Not saved   ·   Changes apply this session","Falha ao salvar   ·   Só nesta sessão"):
        Restored?SET_CITY("All nine defaults restored and saved","Nove padrões restaurados e salvos"):
        M.OptionsWrite==EOptionsWrite::Saved?SET_CITY("Saved   ·   Changes apply immediately","Salvo   ·   Alterações imediatas"):
        SET_CITY("Changes save automatically","Alterações salvas automaticamente");
    const auto Button=[&](int32 Key,const FString& Text)
    {
        const auto B=FLayout::Footer(Key);
        const auto Dye=Folio::Button(P,B.X,B.Y,B.W,B.H,Hot.Id==Key,true,Key==Close);
        P.Mid(Text,B.X+.5f*B.W,B.Y+.5f*B.H,Key==Language?20:23,Dye,B.W-24);
    };
    if(Folio::Iron())
    {
        // The exposed scene is the preview for view, exposure and detail.
        // Hover is a separate cue. Crossing other rows on the way to the
        // shared range control must not change the selected setting.
        P.UseGuideType();
        P.FineLines=true;
        const float Left=-Frame.L/Frame.K,Top=-Frame.T/Frame.K,H=Canvas.SizeY/Frame.K;
        P.Gradient(Left,Top,780-Left,H,Fade(Ink,.99f),Fade(Ink,.94f),true);
        P.Rect(780,Top,1,H,Edge);
        P.Gradient(781,Top,52,H,Fade(Ink,.43f),Fade(Ink,0),true);
        P.Label(SET_CITY("City settings","Opções da cidade"),32,39,41,Ivory,493);
        P.Label(Status,34,84,21,Error?Down:M.OptionsWrite==EOptionsWrite::Saved?Up:Mist,463);
        P.End(Pad?SET_CITY("LB / RB   Group","LB / RB   Grupo"):
            SET_CITY("PgUp / PgDn   Group","PgUp / PgDn   Grupo"),748,84,20,Gold,231);
        Button(Language,SET_CITY("P    Português","P    English"));
        for(int32 I=0;I<3;++I)
            IronSettings::Tab(P,FLayout::Title(I),I==0?SET_CITY("View & controls","Visão e controles"):
                I==1?SET_CITY("Picture","Imagem"):SET_CITY("Sound","Som"),I==Current/4,Hot.Id==Camera+I);
        for(int32 I=0;I<Rows;++I)
        {
            const int32 Key=Order[I];
            const auto B=FLayout::Row(I);
            const bool Active=I==Current;
            Folio::Row(P,B.X,B.Y,B.W,B.H,Active,Hot.Id==I&&!Hot.Step);
            if(Active)P.Diamond(B.X+16,B.CY(),4,Light,1.25f);
            P.Label(TitleOf(Key,PT),B.X+31,B.CY(),24,Active?Light:Ivory,388);
            const auto A=FLayout::Arrow(I,-1),Z=FLayout::Arrow(I,1);
            P.Mid(Value(Set,Key,PT),(A.CX()+Z.CX())*.5f,B.CY(),24,Active?Light:Mist,Z.X-A.X-A.W-12);
            for(int32 D:{-1,1})
            {
                const int32 Next=Position(Set,Key)+D;
                IronSettings::Step(P,D<0?A:Z,D,Active,Hot.Id==I&&Hot.Step==D,Next>=0&&Next<Count(Set,Key));
            }
        }
        const FPreferences Defaults;
        P.Rect(32,656,716,144,Fade(Slate,.87f));
        P.Label(TitleOf(Id,PT),54,679,22,Ivory,406);
        P.End(FString(SET_CITY("Default   ","Padrão   "))+Value(Defaults,Id,PT),725,679,21,Gold,250);
        const float N=Count(Set,Id)-1;
        IronSettings::Track(P,FLayout::Track(),10,Position(Set,Id)/N,Position(Defaults,Id)/N,true,Hot.Id==Gauge);
        Folio::TextBlock(P,Explain(Id,PT),54,737,671,55,21,Mist);
        Button(Reset,Pad?SET_CITY("Y    Reset all nine","Y    Redefinir os nove"):
            SET_CITY("R    Reset all nine","R    Redefinir os nove"));
        Button(Close,Pad?SET_CITY("A    Resume","A    Voltar ao jogo"):
            SET_CITY("Enter    Resume","Enter    Voltar ao jogo"));
        P.Mid(Pad?SET_CITY("D-pad   Choose and adjust      ·      B   Back","Direcional   Escolher e ajustar      ·      B   Voltar"):
            SET_CITY("Click a row to select     ·     Arrows to adjust     ·     Esc   Back",
                "Clique para selecionar     ·     Setas para ajustar     ·     Esc   Voltar"),
            390,892,20,Mist,710);
        P.Flush();
        return;
    }
    Folio::Book(P,0,0,780,992);
    Folio::Bookmark(P,39,-3,47,92,Folio::Wax);
    Folio::Seal(P,62.5f,49,28);
    P.Label(SET_CITY("City settings","Opções da cidade"),108,38,42,Ivory,452);
    P.Label(Status,109,84,20,Error?Down:Gold,463);
    Button(Language,SET_CITY("P    Português","P    English"));
    for(int32 I=0;I<3;++I)
    {
        const auto B=FLayout::Title(I);
        const bool Active=I==Current/4;
        const auto Color=Folio::Row(P,B.X,B.Y,B.W,B.H,Active,Hot.Id==Camera+I);
        P.Diamond(B.X+21,B.Y+21,5,Active?Gold:Brass);
        P.Label(I==0?SET_CITY("VIEW & CONTROLS","VISÃO E CONTROLES"):
            I==1?SET_CITY("PICTURE","IMAGEM"):SET_CITY("SOUND","SOM"),
            B.X+39,B.Y+21,19,Color,341);
        if(Active)P.End(Pad?SET_CITY("LB / RB    Section","LB / RB    Seção"):
            SET_CITY("PgUp / PgDn    Section","PgUp / PgDn    Seção"),B.X+B.W-17,B.Y+21,18,Light,300);
    }
    for(int32 I=0;I<Rows;++I)
    {
        const int32 Key=Order[I];
        const auto B=FLayout::Row(I);
        const float Y=B.Y+.5f*B.H;
        const bool Active=I==Current;
        const auto Color=Folio::Row(P,B.X,B.Y,B.W,B.H,Active,Hot.Id==I&&!Hot.Step);
        P.Label(TitleOf(Key,PT),B.X+23,Y,24,Color,401);
        P.Mid(Value(Set,Key,PT),609.5f,Y,25,Active?Light:Ivory,163);
        for(int32 D:{-1,1})
        {
            const auto A=FLayout::Arrow(I,D);
            const float U=A.X+.5f*A.W;
            const int32 Next=Position(Set,Key)+D;
            const bool Enabled=Next>=0&&Next<Count(Set,Key);
            const auto C=Folio::Button(P,A.X,A.Y,A.W,A.H,Hot.Id==I&&Hot.Step==D,Enabled);
            P.Line(U-4*D,Y-8,U+4*D,Y,C,2);
            P.Line(U-4*D,Y+8,U+4*D,Y,C,2);
        }
    }
    // The right side of the scene remains fully visible. Compare the precise
    // live step with the default, even for non-linear ranges such as exposure.
    const FPreferences Defaults;
    Folio::Leaf(P,34,753,712,130);
    if(Hot.Id==Gauge)
    {
        const auto B=FLayout::Track();
        Folio::Border(P,B.X,B.Y,B.W,B.H,Folio::Ruling);
    }
    P.Label(TitleOf(Id,PT),58,777,21,Folio::Rubric,377);
    P.End(FString(SET_CITY("Default    ","Padrão    "))+Value(Defaults,Id,PT),723,777,20,Folio::Sepia,264);
    const int32 N=Count(Set,Id)-1;
    const float Step=651.f/N;
    const float At=64+Step*Position(Set,Id),DefaultX=64+Step*Position(Defaults,Id);
    P.Rect(64,800,651,4,Folio::Ruling);
    P.Rect(64,800,At-64,4,Folio::Verdigris);
    for(int32 I=0;I<=N;++I)P.Rect(63+I*Step,798,2,8,Folio::Sepia);
    P.Diamond(DefaultX,802,6,Folio::Lapis);
    P.Diamond(At,802,9,Folio::Wax);
    P.Diamond(At,802,3,Folio::Paper);
    Folio::TextBlock(P,Explain(Id,PT),58,815,664,60,21,Folio::Script);
    Button(Reset,Pad?SET_CITY("Y    Reset all nine","Y    Restaurar as nove"):
        SET_CITY("R    Reset all nine","R    Restaurar as nove"));
    Button(Close,Pad?SET_CITY("A    Resume","A    Voltar ao jogo"):
        SET_CITY("Enter    Resume","Enter    Voltar ao jogo"));
    P.Mid(Pad?SET_CITY("D-pad    Choose and adjust      ·      B    Back","Direcional    Escolher e ajustar      ·      B    Voltar"):
        SET_CITY("Arrow keys    Choose and adjust      ·      Esc    Back","Setas    Escolher e ajustar      ·      Esc    Voltar"),
        390,972,18,Mist,698);
    P.Flush();
}
#undef SET_CITY
}

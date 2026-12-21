// Included in RegiaPauseArt::FMenu. Leave the world visible from the pause
// rail. Open the full panel only to read controls or compare a setting.
// The development entry opens on the resident's actual room. Keep
// the window and the space above the stairs out of the action column.
void Welcome()
{
    const float X=L.X,W=L.Span,Right=X+W;
    const float A=-Left/Scale,B=-Top/Scale,H=Surface.SizeY/Scale;
    const float Room=Surface.SizeX/Scale+A;
    Gradient(A,B,Right-A,H,Fade(Ink,.99f),Fade(Ink,.87f),true);
    Gradient(Right,B,FMath::Max(0.f,Room-Right),H,Fade(Ink,.87f),Fade(Ink,.045f),true);
    Gradient(A,B,Room-A,130,Fade(Ink,.64f),Fade(Ink,0));
    Gradient(A,B+H-198,Room-A,198,Fade(Ink,0),Fade(Ink,.79f));
    Label(PAUSE_TX("CONSTANTINOPLE   /   1150","CONSTANTINOPLA   /   1150"),X+2,53,19,Gold,W);
    Label(View.Scene,X,108,66,Light,W);
    Rect(X,155,W,1,Fade(Brass,.75f));
    Rect(X,154,47,2,Gold);
    if(View.ChestUnavailable)
    {
        Folio::TextBlock(*this,PAUSE_TX("Your chest is unavailable. You can explore the city, but expeditions need the chest.",
            "O baú está indisponível. Você pode explorar a cidade. As expedições precisam do baú."),
            X,555,W,116,21,Down,0,false);
        return;
    }
    if(View.Row==4)
    {
        Folio::TextBlock(*this,Consequence(),X,555,W,120,21,Mist,0,false);
        return;
    }
    const float Col=X+85;
    FMark(*this,X+32,590,69).Item(CryptLoot::Weapon(View.HomeWeapon));
    Label(PAUSE_TX("MANGANA   /   HOME","MANGANA   /   CASA"),Col,562,17,Gold,W-85);
    Label(CryptLoot::Label(View.HomeWeapon,View.PT),Col,592,27,Ivory,W-88);
    const FString Rank=FString(PAUSE_TX("Rank ","Nível "))+FString::FromInt(View.HomeRank);
    const FString Best=View.Returns?
        FString(PAUSE_TX("Deepest floor  ","Andar mais fundo  "))+FString::FromInt(View.BestFloor):
        FString(PAUSE_TX("First expedition","Primeira expedição"));
    Label(Rank+TEXT("   ·   ")+Best,Col,623,19,Mist,W-86);
    if(View.SaveError)
    {
        Label(PAUSE_TX("Could not save settings","Não foi possível salvar os ajustes"),X,670,19,Down,W);
        return;
    }
    Label(View.Pad?PAUSE_TX("D-pad up   Chest      RB + Up   Daphne","Direcional cima   Baú      RB + cima   Dafne"):
        PAUSE_TX("I   Home chest         J   Palace of Daphne","I   Baú de casa         J   Palácio de Dafne"),X,670,19,Ivory,W);
}

void IronFrame()
{
    if(L.Page!=0)
    {
        Folio::Shade(*this,.51f);
        Folio::Book(*this,14,14,L.W-28,L.H-28);
        return;
    }
    if(View.Opening){Welcome();return;}
    Folio::Shade(*this,.18f);
    const float A=-Left/Scale,B=-Top/Scale,H=Surface.SizeY/Scale;
    Gradient(A,B,L.W-A,H,Fade(Ink,.99f),Fade(Ink,.91f),true);
    Rect(L.W,B,1,H,Fade(Edge,.6f));
    Gradient(L.W+1,B,75,H,Fade(Ink,.42f),Fade(Ink,0),true);
    Label(PAUSE_TX("PAUSED","PAUSA"),L.X+2,67,20,Gold,L.Span);
    Label(View.Scene,L.X,115,44,Ivory,L.Span);
    Rect(L.X,153,L.Span,1,Edge);
    // Keep the consequence available before the confirmation opens.
    if(View.Row>=3)
        Folio::TextBlock(*this,Consequence(),L.X+3,562,L.Span-6,114,21,
            View.Expedition&&!View.Banked?Down:Mist,0,false);
}

void IronAction(int32 Id,const FString& Text,bool Alert)
{
    const auto B=L.Box(Id);
    const bool Locked=L.Page==0&&Id==3&&!View.CanLeave&&!View.Opening;
    const bool Hot=Id==View.Row&&!Locked;
    if(L.Page==0)
    {
        if(Hot)
        {
            Folio::Button(*this,B.X,B.Y,B.W,B.H,true,true,true);
            Diamond(B.X+24,B.CY(),5,Light,1.45f);
        }
        else if(View.Opening)
        {
            Gradient(B.X,B.Y,B.W,B.H,Fade(Slate,.53f),Fade(Slate,.14f),true);
            Rect(B.X,B.Y+B.H-1,B.W,1,Fade(Edge,.33f));
        }
        else Rect(B.X,B.Y,B.W,B.H,Fade(Slate,Locked?.26f:.60f));
        if(Locked)Icon(Id,B.X+B.W-29,B.CY(),Smoke,true);
        if(View.Opening&&Id==3&&!View.Pad)End(TEXT("P"),B.X+B.W-25,B.CY(),19,Hot?Light:Gold,24);
        Label(Text,B.X+46,B.CY(),26,Locked?Smoke:Hot?Light:Ivory,B.W-104);
        return;
    }
    const auto C=Folio::Button(*this,B.X,B.Y,B.W,B.H,Hot,true,Alert&&Hot);
    if(Hot)Diamond(B.X+19,B.CY(),4,Alert?Light:Gold,1.5f);
    Mid(Text,B.CX(),B.CY(),24,C,B.W-56);
}

void IronConfirm()
{
    Label(View.Scene,L.X,76,22,Mist,L.Span);
    Label(ConfirmationTitle(),L.X,129,44,Ivory,L.Span);
    Rect(L.X,168,L.Span,1,Edge);
    Folio::TextBlock(*this,Consequence(),L.X,191,L.Span,103,24,
        View.Expedition&&!View.Banked?Down:Ivory,0,false);
    ConfirmationActions();
}

void IronControls()
{
    Label(PAUSE_TX("Controls & settings","Controles e ajustes"),L.X,63,42,Ivory,L.Span-190);
    End(View.Pad?PAUSE_TX("LB / RB   Group","LB / RB   Grupo"):PAUSE_TX("Tab   Group","Tab   Grupo"),
        L.X+L.Span,64,20,Mist,172);
    const int32 Active=View.Row;
    for(const int32 I:{0,3})
        IronSettings::Tab(*this,L.Section(I),I?PAUSE_TX("Sound & view","Som e visão"):
            PAUSE_TX("Look controls","Câmera"),Active>=I&&Active<(I?5:3),false);

    // Source the reference marks from the same defaults as the Reset action.
    const RegiaGuide::FPreferences Default;
    const int32 Values[]={View.Mouse,int32(View.Invert),View.Stick,View.Volume,View.Lens};
    const int32 Base[]={Default.MousePercent,int32(Default.InvertMouse),
        FMath::RoundToInt(Default.Get(RegiaGuide::Speed)*100.f),
        FMath::RoundToInt(Default.Get(RegiaGuide::Volume)*100.f),
        FMath::RoundToInt(Default.Get(RegiaGuide::Lens))};
    const int32 Low[]={25,0,40,0,65},High[]={300,1,220,100,103};
    const auto Reading=[&](int32 I,int32 Value)->FString
    {
        if(I==1)return Value?PAUSE_TX("On","Sim"):PAUSE_TX("Off","Não");
        return FString::FromInt(Value)+(I==4?TEXT("°"):TEXT("%"));
    };
    for(int32 I=0;I<5;++I)
    {
        const auto B=L.Box(I),T=L.Track(I);
        const bool Current=Active==I;
        const float Y=L.Narrow&&I!=1?B.Y+21:B.CY();
        Folio::Row(*this,B.X,B.Y,B.W,B.H,Current,false);
        if(Current)Diamond(B.X+17,Y,4,Light,1.35f);
        Label(SettingName(I),B.X+32,Y,23,Current?Light:Ivory,L.Narrow?B.W-182:T.X-B.X-59);
        End(Reading(I,Values[I]),B.X+B.W-17,Y,23,Current?Light:Ivory,76);
        if(I==1)
        {
            const float U=B.X+B.W-129;
            Rect(U-14,Y-14,28,28,Ink);
            Folio::Border(*this,U-14,Y-14,28,28,Current?Ivory:Smoke);
            if(View.Invert)
            {
                Line(U-8,Y,U-2,Y+6,Light,3.f);
                Line(U-2,Y+6,U+8,Y-7,Light,3.f);
            }
            continue;
        }
        const float Range=High[I]-Low[I];
        IronSettings::Track(*this,{T.X-14,T.Y,T.W+28,T.H},14,
            (Values[I]-Low[I])/Range,(Base[I]-Low[I])/Range,Current,View.Pending&&Current);
    }

    const float X=L.Narrow?L.X:L.X+L.Span+54;
    const float W=L.Narrow?L.Span:L.W-X-52;
    if(L.Narrow)
    {
        Rect(X,630,W,1,Edge);
        const float Indent=Active<5?159.f:0.f;
        if(Active<5)
        {
            Demonstration(X+69,704,53);
            End(FString(PAUSE_TX("Default   ","Padrão   "))+Reading(Active,Base[Active]),
                X+W,664,20,Gold,141);
        }
        Label(SettingName(Active),X+Indent,664,24,Ivory,W-Indent-(Active<5?152:0));
        Folio::TextBlock(*this,SettingHelp(),X+Indent,689,W-Indent,86,21,Mist,0,false);
    }
    else
    {
        Rect(X-27,109,1,547,Edge);
        Mid(SettingName(Active),X+W*.5f,169,35,Ivory,W);
        if(Active<5)
        {
            Demonstration(X+W*.5f,299,78);
            Mid(Reading(Active,Values[Active]),X+W*.5f,396,36,Ivory,W);
            Mid(FString(PAUSE_TX("Default   ","Padrão   "))+Reading(Active,Base[Active]),
                X+W*.5f,437,21,Gold,W);
        }
        else
        {
            // Reset previews the exact five replacements. Back shows what
            // stays active, even if the most recent save failed.
            for(int32 I=0;I<5;++I)
            {
                const float Y=246+I*46;
                const int32 Amount=Active==5?Base[I]:Values[I];
                Label(SettingName(I),X,Y,20,Mist,W-85);
                End(Reading(I,Amount),X+W,Y,21,Amount==Values[I]?Ivory:Gold,79);
            }
        }
        Rect(X,479,W,1,Edge);
        Folio::TextBlock(*this,SettingHelp(),X,511,W,134,22,Mist,0,false);
    }
    Button(5,PAUSE_TX("Reset this page","Redefinir esta página"));
    Button(6,SettingName(6));
}

void IronFooter()
{
    const bool IsSettings=L.Page==1;
    const float Width=IsSettings?L.W-L.X*2:L.Span;
    const float MidX=L.X+Width*.5f;
    const float Y=L.H-106;
    if(View.SaveError||IsSettings)
    {
        const auto State=View.Pending?PAUSE_TX("Release to save","Solte para salvar"):
            View.SaveError?PAUSE_TX("Save failed. Changes apply to this session only.",
                "Falha ao salvar. Ajustes válidos só nesta sessão."):
            View.Saved?PAUSE_TX("Settings saved","Ajustes salvos"):
            PAUSE_TX("Changes save automatically","As alterações são salvas automaticamente");
        const bool Error=View.SaveError&&!View.Pending;
        if(Error)Rect(L.X,Y-21,Width,42,Mix(Ink,Folio::Wax,.35f));
        Mid(State,MidX,Y,21,Error?Down:View.Pending?Gold:View.Saved?Up:Mist,Width-14);
    }
    else Rect(L.X,Y,Width,1,Edge);
    const bool Slider=IsSettings&&View.Row<5&&View.Row!=1;
    const bool Paired=L.Page>=3||(IsSettings&&View.Row>=5);
    const float Cell=FMath::Min(272.f,Width/3);
    auto Hint=[&](int32 I,const TCHAR* Key,const TCHAR* Title)
    {
        const float KeySize=IsSettings?21.f:19.f;
        const float A=FMath::Min(Measure(Key,KeySize),Cell*.43f);
        const float B=FMath::Min(Measure(Title,20),Cell-A-22);
        const float Start=MidX+I*Cell-(A+B+9)*.5f;
        Label(Key,Start,L.H-58,KeySize,Gold,A);
        Label(Title,Start+9+A,L.H-58,20,Mist,B);
    };
    Hint(-1,View.Pad?PAUSE_TX("D-pad","Dir."):PAUSE_TX("Arrows","Setas"),
        Paired?PAUSE_TX("Choose","Escolher"):PAUSE_TX("Move","Navegar"));
    if(Slider)Hint(0,PAUSE_TX("Left / right","Esq. / dir."),
        PAUSE_TX("Adjust","Ajustar"));
    else Hint(0,View.Pad?TEXT("A"):TEXT("Enter"),PAUSE_TX("Select","Selecionar"));
    Hint(1,View.Pad?TEXT("B"):TEXT("Esc"),L.Page==0?View.Opening?PAUSE_TX("Quit","Sair"):PAUSE_TX("Resume","Continuar"):PAUSE_TX("Back","Voltar"));
}

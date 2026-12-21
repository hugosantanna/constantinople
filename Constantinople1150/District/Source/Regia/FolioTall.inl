    // Taller windows get two full rows of navigation and separate resource
    // and bout controls. Keep the fighter and its projected joints centred.
    float Spare()const
    {
        return Folio::On()&&Top>=90*Scale?FMath::Min(197.f,Top/Scale-3):0.f;
    }
    void TwoRows()
    {
        const float T=-Spare(),Height=Spare()+8;
        Gradient(0,T,W,83-T,Folio::Indigo,Pigment(0x0c1126));
        Folio::Print(*this,Folio::EPlate::Marmara,0,T,W,Height,.5f,.475f);
        Gradient(0,T,W,Height,Fade(Folio::Indigo,.67f),Fade(Folio::Indigo,.91f),true);
        Folio::Bookmark(*this,Margin+9,T,63,FMath::Min(Height,120.f),Folio::Wax);
        Folio::Seal(*this,Margin+40.5f,T+FMath::Min(Height*.4f,58.f),33);
        const float V=T+.5f*Height;
        if(Game.ProfileReadOnly)
            Label(YARD("GEAR FOR THIS VISIT ONLY","EQUIPAMENTO TEMPORÁRIO"),Margin+98,V-28,19,Light,492);
        else Label(YARD("CONSTANTINOPLE    /    1150","CONSTANTINOPLA    /    1150"),Margin+98,V-28,19,Gold,492);
        Label(YARD("The Bronze Yard","Pátio de Bronze"),Margin+96,V+10,45,Ivory,491);
        const FTarget Leave{"leave",NAME_None};
        FString Back=Menu.Controller?TEXT("B"):TEXT("Esc");
        if(Menu.Inspecting)Back+=YARD("  Back","  Voltar");
        else if(MidBout())Back+=YARD("  Pause","  Pausa");
        Button(W-Margin-454,V-27,164,54,Portuguese?TEXT("English"):TEXT("Português"),{"lang",NAME_None});
        Button(W-Margin-273,V-27,134,54,Menu.Confirm==Leave?YARD("Leave?","Sair?"):YARD("City","Cidade"),Leave);
        Button(W-Margin-122,V-27,122,54,Back,{"close",NAME_None});
        const FName Tabs[]={"gear","spells","talents","train"};
        const TCHAR* Names[]={YARD("Equipment","Equipamento"),YARD("Spells","Feitiços"),YARD("Talents","Talentos"),YARD("Training","Treino")};
        const float Step=(W-2*Margin)/4;
        for(int32 I=0;I<4;++I)
        {
            const float X=Margin+I*Step;
            const bool On=Menu.Tab==Tabs[I];
            const bool Over=Target(X,8,Step,75,{"tab",Tabs[I]});
            const auto Colour=On?Folio::Script:Over?Gold:Ivory;
            if(On)
            {
                Gradient(X,8,Step,75,Folio::Paper,Pigment(0xdfc69f));
                Rect(X,80,Step,3,Folio::Wax);
            }
            else
            {
                if(Over)Folio::Border(*this,X,8,Step,75,Gold);
                Rect(X,19,1,52,Fade(Brass,.56f));
            }
            const FString Cue=Menu.Controller?FString(I==0?TEXT("LB"):I==3?TEXT("RB"):TEXT("")):FString::FromInt(I+1);
            if(!Cue.IsEmpty())Mid(Cue,X+30,46,20,On?Folio::Rubric:Gold,40);
            Mid(Names[I],X+.5f*Step+9,46,27,Colour,Step-91);
            if(I==2&&Profile.Points>0)Diamond(X+Step-22,46,6,On?Folio::Rubric:Gold);
        }
        Rect(0,83,W,1,Brass);
    }
    void TwoBands()
    {
        const float Ext=Spare(),Height=98+Ext;
        Gradient(0,802,W,Height,Folio::Indigo,Pigment(0x0c1126));
        Rect(0,802,W,1,Brass);
        const float Span=(W-2*Margin)/3;
        const float Row=802+.26f*Height;
        Resource(Margin,Span,4,YARD("Health","Vida"),"red",Now.HP,Now.HPRegen,Then.HP,Rose,Row);
        Resource(Margin+Span,Span,5,TEXT("Mana"),"blue",Now.Mana,Now.ManaRegen,Then.Mana,Azure,Row);
        Resource(Margin+2*Span,Span,6,YARD("Stamina","Vigor"),"green",Now.Stamina,Now.StaminaRegen,Then.Stamina,Up,Row);
        const float Break=802+.535f*Height;
        Folio::Band(*this,Margin,Break,W-2*Margin,Folio::Foil,.9f);
        const float Centre=802+.7675f*Height;
        const float B=Margin,BW=1.65f*Span,A=B+BW+28,AW=W-Margin-A;
        const bool Hot=Target(B,Centre-35,BW,70,{"tab","train",1});
        const auto Tone=Folio::Button(*this,B,Centre-35,BW,70,Hot);
        Mid(Mode(Profile.Mode)+TEXT("   /   ")+Name(Game.Difficulties,Profile.Difficulty),
            B+BW*.5f,Centre-14,23,Tone,BW-24);
        Mid(OpponentText(),B+BW*.5f,Centre+16,20,Hot?Folio::Sepia:Gold,BW-24);
        const bool Again=Profile.Locked||MidBout();
        const auto Start=Again?YARD("Restart bout","Reiniciar luta"):Game.Crossing()?YARD("Start crossing","Iniciar travessia"):
            Game.Hunting()?YARD("Start hunt","Iniciar caçada"):YARD("Start bout","Iniciar luta");
        Button(A,Centre-35,AW,MidBout()?44:70,Prompt(Start,TEXT("F"),TEXT("Y")),{"fight",NAME_None},false,true);
        if(MidBout())
            Mid(YARD("Changes apply next bout","Mudanças valem na próxima luta"),A+.5f*AW,Centre+24,19,Light,AW);
    }

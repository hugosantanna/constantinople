// Practice uses the equipped loadout. Replacing the whole build is an
// explicit secondary page. It never happens just by choosing a mode.
    void PracticeChoice(float X,float Y,float Width,const FString& S,FTarget T,bool On)
    {
        const bool Lit=!Profile.Locked&&Target(X,Y-23,Width,46,T);
        if(Lit)Rect(X,Y-23,Width,46,Fade(Ivory,.13f));
        if(On||Lit)Rect(X+2,Y+20,Width-4,Lit?2.5f:1.5f,On?Gold:Ivory);
        Mid(S,X+.5f*Width,Y,21,Lit?Ivory:On?Gold:Mist,Width-9);
    }

    void Presets(float X,float EndX,float Span)
    {
        Label(YARD("Change class","Mudar classe"),X,143,39,Ivory,Span);
        int32 J=0;
        for(const auto Id:Menu.Entries)
        {
            const auto& B=Game.Builds.FindChecked(Id);
            const auto Weapon=B.Gear.FindRef("weapon");
            const float CY=237.f+J++*80.f;
            const bool Hover=Target(X-8,CY-39,Span+8,78,{"pick",Id});
            if(Id==Menu.Selected)ActiveRow(X-8,CY-36,Span+8,72,Hover);
            else if(Hover)Rect(X,CY-36,Span,72,Fade(Ivory,.1f));
            FMark(*this,X+34,CY,54).Item(Weapon);
            Label(B.Name(Portuguese),X+83,CY-12,25,Ivory,Span-107);
            Label(Name(Game.Items,Weapon),X+83,CY+15,19.5f,Mist,Span-88);
            if(Profile.Build==Id)Check(X+Span-13,CY-12);
        }
        const auto* B=Game.Builds.Find(Menu.Selected);
        if(!B)return;
        const float U=EndX-Span;
        Label(Trying?YARD("Preview","Prévia"):YARD("Current class","Classe atual"),U,125,20,Gold,Span);
        Label(B->Name(Portuguese),U,176,42,Ivory,Span);
        Paragraph(B->Description(Portuguese),U,227,Span,22,Mist,3);
        Label(YARD("Spells","Feitiços"),U,352,20,Gold,Span);
        const float Cell=Span/3;
        for(int32 I=0;I<B->Spells.Num();++I)
        {
            const float CX=U+Cell*(I+.5f);
            FMark(*this,CX,406,48).Spell(B->Spells[I]);
            Mid(Name(Game.Spells,B->Spells[I]),CX,457,20,Ivory,Cell-8);
        }
        Label(YARD("Talents","Talentos"),U,523,20,Gold,Span);
        FString List;
        for(auto Id:B->Talents)
        {
            if(!List.IsEmpty())List+=TEXT("  ·  ");
            if(const auto* Talent=Game.Talents.Find(Id))List+=Talent->Name(Portuguese);
        }
        Paragraph(List,U,563,Span,21,Ivory,3);
        if(Trying&&!Profile.Locked)
        {
            Paragraph(YARD("Replaces gear, spells and talents.","Substitui itens, feitiços e talentos."),
                      U,694,Span,21.5f,Mist,2);
            FitControl(U,763,Span,YARD("Apply class","Aplicar classe"),Menu.Controller?TEXT("X"):TEXT("E"),
                {"action",NAME_None});
        }
        else Label(YARD("Class equipped","Classe em uso"),U,763,22,Up,Span);
        FitLink(X,763,Span,YARD("Return to training","Voltar ao treino"),Menu.Controller?TEXT("RT"):TEXT("V"),
            {"classes",NAME_None});
    }

    void ShadedStage()
    {
        const float PX=FMath::Max(0.f,Left/Scale),PY=FMath::Max(0.f,Top/Scale);
        const float M=W*.044f,U=W-M,Span=FitDetailWidth(),X=U-Span;
        const float Wide=W+2*PX,Tall=900+2*PY,Reach=M+Span+PX;
        const auto Soft=Fade(Ink,0);
        Rect(-PX,-PY,Wide,Tall,Fade(Ink,.09f));
        Gradient(-PX,-PY,Reach,Tall,Ink,Fade(Ink,.83f),true);
        Gradient(M+Span,-PY,152,Tall,Fade(Ink,.83f),Soft,true);
        Gradient(X-152,-PY,152,Tall,Soft,Fade(Ink,.86f),true);
        Gradient(X,-PY,Reach,Tall,Fade(Ink,.86f),Ink,true);
        Gradient(-PX,-PY,Wide,PY+147,Ink,Soft);
        Gradient(-PX,630,Wide,PY+270,Soft,Ink);
        FitHeader(M,false);
        Menu.List={M,185,Span,507,{}};
        Menu.Stage={M+Span,98,X-M-Span,711,{}};
    }

    void Practice()
    {
        ShadedStage();
        const float M=W*.044f,U=W-M,Span=FitDetailWidth(),X=U-Span;
        const bool Pad=Menu.Controller;
        if(Menu.ShowClasses){Presets(M,U,Span);return;}
        const bool Duel=Profile.Mode=="duel",Drill=Profile.Mode=="drill",Dummy=Profile.Mode=="dummy";
        const auto* Quarry=Game.Hunting()?YardHunt::Find(Profile.Quarry):nullptr;
        const bool Pair=Quarry&&YardHunt::Guardian(Quarry->Id);
        const FName Modes[]={"duel","drill","dummy","hunt"};
        const TCHAR* Summary[]={
            YARD("Face Leon in the yard","Enfrente Leão no pátio"),
            YARD("Parry or dodge five blows","Apare ou esquive de cinco golpes"),
            YARD("Practise without a score","Treine sem placar"),
            YARD("Challenge a creature","Desafie uma criatura")};
        Label(YARD("Bronze Yard","Pátio de Bronze"),M,145,40,Ivory,Span);
        for(int32 J=0;J<4;++J)
        {
            const float Y=237+94*J;
            const bool Active=Profile.Mode==Modes[J];
            const bool Hot=!Profile.Locked&&Target(M-9,Y-43,Span+9,86,{"mode",Modes[J]});
            if(Active)ActiveRow(M-9,Y-40,Span+9,80,Hot);
            else if(Hot)Rect(M-9,Y-39,Span+9,78,Fade(Ivory,.12f));
            Label(Mode(Modes[J]),M+19,Y-14,26,Active?Gold:Ivory,Span-77);
            Label(Summary[J],M+19,Y+15,20,Mist,Span-25);
            if(Hot&&Menu.Keyboard)FitKey(M+Span-30,Y-14,Pad?TEXT("A"):TEXT("Enter"));
        }
        Rect(M,595,Span,1,Fade(Ivory,.25f));
        const auto Id=Profile.Gear.FindRef("weapon");
        FMark(*this,M+36,658,59).Item(Id);
        Label(Class(Profile.Build),M+83,641,25,Ivory,Span-87);
        Label(Name(Game.Items,Id),M+83,673,20,Mist,Span-87);
        FitLink(M,751,Span,YARD("Change class","Mudar classe"),Pad?TEXT("RT"):TEXT("V"),{"classes",NAME_None});
        const auto Step=Span/3;
        const float Centre=X+.5f*Span;
        if(Duel||Quarry)
        {
            Label(Quarry?YARD("Quarry","Presa"):YARD("Opponent","Oponente"),X,147,19.5f,Gold,Span*.53f);
            if(Quarry)End(Number(Game.Seals.Num())+TEXT(" / ")+Number(YardHunt::All().Num())+
                YARD(" seals"," selos"),U,147,19.5f,Mist,Span*.47f);
            PracticeChoice(X,210,46,TEXT("←"),{"cycle",NAME_None,-1},false);
            PracticeChoice(U-46,210,46,TEXT("→"),{"cycle",NAME_None,1},false);
            Mid(Quarry?Quarry->Name(Portuguese):Class(Profile.Trainer),Centre,206,32,Ivory,Span-108);
            if(Quarry)Paragraph(Quarry->Hint(Portuguese),X,269,Span,20.5f,Mist,4);
            else if(const auto* Trainer=Game.Builds.Find(Profile.Trainer))
                Paragraph(Trainer->Description(Portuguese),X,269,Span,21.5f,Mist,3);
            Label(YARD("Difficulty","Dificuldade"),X,396,20,Gold,Span);
            const FName Difficulty[]={"easy","regular","expert"};
            for(int32 I=0;I<3;++I)PracticeChoice(X+I*Step,445,Step-5,
                Name(Game.Difficulties,Difficulty[I]),{"difficulty",Difficulty[I]},Profile.Difficulty==Difficulty[I]);
            Label(Pair?YARD("The Last Crossing","A Última Travessia"):YARD("Best of","Melhor de"),X,522,20,Gold,Span);
            if(Pair)
            {
                PracticeChoice(X,569,Step-5,YARD("Solo","Só um"),{"relay",NAME_None,0},!Game.Crossing());
                PracticeChoice(X+Step,569,2*Step-5,YARD("Both guards","Dois guardas"),{"relay",NAME_None,1},Game.Crossing());
            }
            else for(int32 J=0;J<3;++J)
                PracticeChoice(X+J*Step,569,Step-5,Number(J*2+1),{"rounds",NAME_None,J*2+1},Profile.Rounds==J*2+1);
        }
        else
        {
            Label(Drill?YARD("Defence drill","Treino de defesa"):YARD("Free practice","Prática livre"),
                X,156,37,Ivory,Span);
            Paragraph(Drill?YARD("Parry or dodge five attacks from the Warden. Each clean defence counts.",
                "Apare ou esquive de cinco ataques do Guardião. Cada defesa conta."):
                YARD("Try your weapon on a stationary target. Its health resets when it reaches zero.",
                    "Teste sua arma em um alvo imóvel. A vida do alvo é restaurada ao chegar a zero."),
                    X,226,Span,23,Mist,4);
            Label(Drill?YARD("Defence","Defesa"):YARD("Attack","Ataque"),X,407,20,Gold,Span);
            const FString How=Drill?(Pad?YARD("LT   Guard       A   Dodge","LT   Guarda       A   Esquiva"):
                YARD("X   Guard       Space   Dodge","X   Guarda       Espaço   Esquiva")):
                (Pad?YARD("RT   Strike       RB   Heavy","RT   Golpe       RB   Forte"):
                YARD("Z   Strike       C   Heavy","Z   Golpe       C   Forte"));
            Label(How,X,451,22,Ivory,Span);
        }
        FitLink(X,660,Span,Game.Site==0?TEXT("Augustaion"):YARD("Chalke approach","Acesso à Chalke"),
            Pad?TEXT(""):TEXT("Y"),{"site",NAME_None},false,Profile.Locked,21);
        const FString Start=Dummy?YARD("Start practice","Iniciar prática"):Drill?YARD("Start drill","Iniciar exercício"):
            Duel?YARD("Start duel","Iniciar duelo"):YARD("Start hunt","Iniciar caçada");
        FitControl(X,751,Span,Start,Pad?TEXT("Y"):TEXT("F"),{"fight",NAME_None});
        if(MidBout())Label(YARD("Replaces the paused bout","Encerra a luta em pausa"),X,802,19.5f,Gold,Span);
        if(Game.HuntPreview())HuntRibbon();
        const float Available=W-2*(M+Span+10);
        const auto Cue=Game.LeonCue();
        if(Cue==FYard::ELeonCue::Trial)
            Mid(YARD("The Blue Knot   ·   Win a duel or finish the drill",
                "O nó azul   ·   Vença um duelo ou conclua o exercício"),Half,769,20,Gold,Available);
        else if(Cue==FYard::ELeonCue::Well)
            Mid(YARD("Well by day   ·   Anna or Leontios","Poço de dia   ·   Anna ou Leontios"),Half,769,20,Gold,Available);
        else if(Game.Feedback>0&&!Game.Notice.IsEmpty())Mid(Game.Notice,Half,769,20,Gold,Available);
        Mid(Pad?YARD("RS   Turn and zoom      Menu   Study","RS   Girar e aproximar      Menu   Estudo"):
            YARD("A D   Turn      W S   Zoom      F7   Study","A D   Girar      W S   Zoom      F7   Estudo"),
            Half,855,19.5f,Mist,Available);
    }

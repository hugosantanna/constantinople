    // The right page is a real reading order. Preserve the list, quick keys
    // and compare against the spell currently occupying the chosen binding.
    void Lesson(const FYardItem& D,const FString& LineText,bool Talent)
    {
        const float X=R+.5f*Inside;
        if(Folio::Iron())
        {
            Label(LineText,R,140,18,Folio::Foil,Inside);
            const float S=FMath::Min(105.f,Inside*.30f);
            const float Centre=R+S*.5f;
            Disk(Centre,222,S*.54f,Slate,Fade(Ink,.65f),30);
            Arc(Centre,222,S*.5f,0,360,Edge,1.f,36);
            if(Talent)FMark(*this,Centre,222,S*.85f).Talent(D.Id);
            else FMark(*this,Centre,222,S*.91f).Spell(D.Id);
            Folio::TextBlock(*this,D.Name(Portuguese),R+S+21,167,Inside-S-21,110,33,Ivory);
            Rule(R,292,Inside,Folio::Ruling);
            Folio::TextBlock(*this,D.Description(Portuguese),R,306,Inside,92,21,Mist);
            Rule(R,416,Inside,Folio::Ruling);
            return;
        }
        Mid(LineText,X,139,19,Folio::Rubric,Inside-6);
        const float Y=222;
        Folio::Band(*this,R,Y,Inside,Folio::Ruling,.91f);
        Disk(X,Y,66,Folio::Indigo,Ink,44);
        Arc(X,Y,63,0,360,Folio::Foil,1.5f,48);
        if(Talent)FMark(*this,X,Y,104).Talent(D.Id);
        else FMark(*this,X,Y,116).Spell(D.Id);
        Mid(D.Name(Portuguese),X,313,38,Folio::Script,Inside-8);
        Folio::TextBlock(*this,D.Description(Portuguese),R+2,338,Inside-4,70,21,Folio::Sepia,.5f);
        Rule(R,416,Inside,Folio::Ruling);
    }
    void Incantation(const FYardItem& D)
    {
        Lesson(D,Element(D.Type).ToUpper(),false);
        const bool Refuge=Profile.Talents.Contains("refuge");
        const float X=R+.5f*Inside;
        const int32 N=Menu.SpellSlot;
        const bool Filled=Profile.Spells.IsValidIndex(N);
        const FName Old=Filled?Profile.Spells[N]:NAME_None;
        const int32 Previous=Profile.Spells.IndexOfByKey(D.Id);
        const bool Already=Old==D.Id,Swap=Previous!=INDEX_NONE&&!Already;
        const auto Stat=[&](int32 I,const FString& Title,const FString& LineText)
        {
            const float Y=440+32*I;
            if(I==2)Rect(R,Y-16,Inside,32,Fade(Folio::Sepia,.082f));
            Label(Title,R+6,Y,20,Folio::Sepia,Inside*.63f);
            End(LineText,R+Inside-6,Y,22,Folio::Script,Inside*.31f);
        };
        Stat(0,YARD("Mana cost","Custo de mana"),Number(D.Cost));
        Stat(1,YARD("Cooldown","Recarga"),Number(D.Cooldown,1)+TEXT(" s"));
        if(D.Heal>0)Stat(2,YARD("Healing","Cura"),Number(D.Heal*Now.SpellPower+(Refuge?12:0),1));
        else if(D.Ward>0)Stat(2,YARD("Duration","Duração"),Number(D.Ward+(Refuge?2:0))+TEXT(" s"));
        else Stat(2,YARD("Base damage","Dano base"),Number(D.Damage*Now.SpellPower,1));
        const auto Bind=[&](int32 J)
        {
            return Menu.Controller?Direction(J):FString(YARD("Key ","Tecla "))+Number(J+1);
        };
        Mid(Menu.Controller?YARD("Choose a direction","Escolha uma direção"):
            YARD("Choose a battle key","Escolha uma tecla de combate"),X,548,19,Folio::Rubric,Inside);
        const float Step=(Inside+8)/3;
        for(int32 J=0;J<3;++J)
        {
            const float U=R+J*Step;
            Button(U,569,Step-8,43,Bind(J),{"slot",NAME_None,J},J==N);
        }
        const auto OldName=Name(Game.Spells,Old);
        const FString From=Folio::Polished()&&!Already?OldName+TEXT("   →   ")+D.Name(Portuguese):
            Bind(N)+TEXT("    ·    ")+OldName;
        Mid(From,X,639,20,Folio::Script,Inside-4);
        const auto Hint=Profile.Locked?FString(YARD("Spells locked during the bout","Feitiços bloqueados na luta")):
            Already?FString(Menu.Controller?YARD("Choose another direction","Escolha outra direção"):YARD("Choose another key to move it","Escolha outra tecla para mover")):
            Swap?OldName+YARD(" moves to "," vai para ")+Bind(Previous):
                Folio::Polished()?D.Name(Portuguese)+YARD(" goes to "," vai para ")+Bind(N):
                    FString(YARD("Replaces this spell","Substitui este feitiço"));
        Mid(Hint,X,667,19,Folio::Rubric,Inside-4);
        const auto Action=Already?FString(YARD("Assigned","Atribuído")):
            Prompt(Swap?YARD("Swap spells","Trocar feitiços"):YARD("Assign spell","Atribuir feitiço"));
        Button(R,698,Inside,55,Action,{"action",NAME_None},false,true,Already||!Filled||Profile.Locked);
    }

    void ResetNote(const FTarget& Reset)
    {
        // Reset affects the whole build, even if a locked talent is selected.
        // Name the actual losses and keep Cancel in the old reset rectangle.
        const int32 Count=Profile.Talents.Num();
        Label(YARD("Reset talents?","Zerar talentos?"),R,148,32,Ivory,Inside);
        Label(YARD("All learned talents will be removed.","Todos os talentos aprendidos serão removidos."),
            R,192,20,Mist,Inside);
        Rule(R,221,Inside,Folio::Ruling);
        const float Row=FMath::Min(56.f,284.f/FMath::Max(1,Count));
        float Y=228.f+Row*.5f;
        for(const auto Id:Profile.Talents)
        {
            if(const auto* Talent=Game.Talents.Find(Id))
            {
                FMark(*this,R+Row*.42f,Y,Row*.78f).Talent(Id);
                Label(Talent->Name(Portuguese),R+Row+4,Y,FMath::Min(22.f,Row*.92f),Ivory,Inside-Row-4);
                Y+=Row;
            }
        }
        Rule(R,524,Inside,Folio::Ruling);
        Label(YARD("Unspent points","Pontos disponíveis"),R,558,21,Mist,Inside*.65f);
        End(Number(Profile.Points)+TEXT("  →  ")+Number(Profile.Points+Count),R+Inside,558,23,Ivory,Inside*.34f);
        const bool Accept=Menu.Focus==Reset;
        const FString Refund=YARD("Refund ","Devolver ")+Number(Count)+(Count==1?
            YARD(" point"," ponto"):YARD(" points"," pontos"));
        const FString Cancel=YARD("Cancel","Cancelar");
        Button(R,600,Inside,53,Accept?Prompt(Refund,TEXT("Enter"),TEXT("A")):Refund,Reset,false,Accept);
        Rule(R,670,Inside,Folio::Ruling);
        Button(R,688,Inside,46,Accept?Prompt(Cancel,TEXT("Esc"),TEXT("B")):Prompt(Cancel,TEXT("Enter"),TEXT("A")),{"cancel"});
    }
    void TrainingNote(const FYardTalent& Skill,const FYardTalent* Parent,const FName* Child)
    {
        const FTarget Reset{"reset",NAME_None};
        const bool Confirming=Menu.Confirm==Reset;
        if(Folio::Polished()&&Confirming){ResetNote(Reset);return;}
        Lesson(Skill,School(Skill.School).ToUpper()+YARD("   /   TIER ","   /   NÍVEL ")+Number(Skill.Tier),true);
        const bool Known=Profile.Talents.Contains(Skill.Id);
        const bool NeedsParent=Parent&&!Profile.Talents.Contains(Parent->Id);
        const float X=R+Inside*.5f;
        if(Parent)
        {
            Mid(NeedsParent?YARD("REQUIRED FIRST","REQUISITO"):YARD("REQUIREMENT MET","REQUISITO CUMPRIDO"),
                X,441,18,NeedsParent?Folio::Rubric:Folio::Verdigris,Inside);
            Button(R+10,462,Inside-20,44,Parent->Name(Portuguese),{"pick",Parent->Id,1});
        }
        else Mid(YARD("First talent in this school","Primeiro talento desta escola"),X,470,21,Folio::Script,Inside);
        FString Hint=Known?YARD("Learned   ·   1 point","Aprendido   ·   1 ponto"):YARD("Cost   ·   1 point","Custo   ·   1 ponto");
        if(Child)
        {
            if(const auto* D=Game.Talents.Find(*Child))Hint=YARD("Refund first   ·   ","Devolva antes   ·   ")+D->Name(Portuguese);
        }
        else if(NeedsParent&&!Folio::Polished())Hint=YARD("Learn the previous talent first","Aprenda o talento anterior");
        else if(!Known&&!Profile.Points)Hint=YARD("No points available","Sem pontos disponíveis");
        if(Profile.Locked)Hint=YARD("Talents locked during the bout","Talentos bloqueados na luta");
        const bool Can=Trying&&!Profile.Locked;
        Folio::TextBlock(*this,Hint,R+6,511,Inside-12,52,21,Can?Folio::Script:Folio::Rubric,.5f);
        const auto After=Profile.Points+(Known?1:-1);
        if(Can)Mid(FString(YARD("Unspent after    ","Saldo de pontos    "))+Number(After),
            X,578,20,Folio::Verdigris,Inside);
        const FString Verb=Known?YARD("Refund point","Recuperar ponto"):YARD("Learn talent","Aprender talento");
        const bool Unavailable=!Can;
        Button(R,600,Inside,53,Folio::Polished()&&Unavailable?Verb:Prompt(Verb),
            {"action",NAME_None},false,!Confirming,Unavailable);
        Rule(R,670,Inside,Folio::Ruling);
        Button(R,688,Inside,46,Confirming?YARD("Refund all points?","Devolver todos os pontos?"):YARD("Reset talents","Zerar talentos"),
            Reset,Confirming,false,Profile.Talents.IsEmpty()||Profile.Locked);
        Mid(Confirming?YARD("Removes every learned talent","Remove todos os talentos aprendidos"):
            YARD("Refunds are free","Devolução sem custo"),X,755,18,Confirming?Folio::Rubric:Folio::Sepia,Inside);
    }

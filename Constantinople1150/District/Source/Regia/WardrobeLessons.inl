// The selected spell and the destination are independent. Preview the
// whole three-key loadout so a swap cannot look like a lost spell.
    void SpellLesson()
    {
        ShadedStage();
        const float M=W*.044f,U=W-M,Span=FitDetailWidth(),X=U-Span;
        Label(YARD("Spellbook","Grimório"),M,143,39,Ivory,Span);
        int32 I=0;
        for(const auto Id:Menu.Entries)
        {
            const auto& Spell=Game.Spells.FindChecked(Id);
            const float Y=230+I++*82;
            const bool Hover=Target(M-8,Y-40,Span+8,80,{"pick",Id});
            const bool On=Menu.Selected==Id;
            if(On)ActiveRow(M-8,Y-37,Span+8,74,Hover);
            else if(Hover)Rect(M,Y-37,Span,74,Fade(Ivory,.1f));
            FMark(*this,M+34,Y,60).Spell(Id);
            Label(Spell.Name(Portuguese),M+81,Y-13,25,On?Gold:Ivory,Span-89);
            Label(Element(Spell.Type)+TEXT("   ·   ")+Number(Spell.Cost)+TEXT(" mana"),
                M+81,Y+15,20,Mist,Span-90);
        }
        Rect(M,702,Span,1,Fade(Mist,.27f));
        Label(YARD("Spell power","Poder mágico"),M,744,21,Mist,Span*.66f);
        End(Number(Now.SpellPower*100)+TEXT("%"),M+Span,744,23,Ivory,Span*.32f);
        Label(YARD("Mana recovery","Recuperação de mana"),M,786,21,Mist,Span*.66f);
        End(TEXT("+")+Number(Now.ManaRegen,1)+TEXT(" /s"),M+Span,786,22,Ivory,Span*.32f);
        const auto* D=Game.Spells.Find(Menu.Selected);
        if(!D)return;
        Label(D->Name(Portuguese),X,143,39,Ivory,Span);
        Paragraph(D->Description(Portuguese),X,200,Span,22,Mist,3);
        const bool Refuge=Profile.Talents.Contains("refuge");
        const auto Stat=[&](int32 Row,const FString& Caption,const FString& Value)
        {
            const float Y=301+39*Row;
            Label(Caption,X,Y,21,Mist,Span*.66f);
            End(Value,U,Y,23,Ivory,Span*.32f);
        };
        if(D->Heal>0)Stat(0,YARD("Healing","Cura"),Number(D->Heal*Now.SpellPower+(Refuge?12:0),1));
        else if(D->Ward>0)Stat(0,YARD("Duration","Duração"),Number(D->Ward+(Refuge?2:0))+TEXT(" s"));
        else Stat(0,YARD("Base damage","Dano base"),Number(D->Damage*Now.SpellPower,1));
        Stat(1,YARD("Mana cost","Custo de mana"),Number(D->Cost));
        Stat(2,YARD("Cooldown","Recarga"),Number(D->Cooldown,1)+TEXT(" s"));

        const int32 N=Menu.SpellSlot,Previous=Profile.Spells.IndexOfByKey(D->Id);
        const bool Filled=Profile.Spells.IsValidIndex(N);
        const FName Old=Filled?Profile.Spells[N]:NAME_None;
        const bool Already=Old==D->Id,Swap=Previous!=INDEX_NONE&&!Already;
        const bool Pad=Menu.Controller;
        const float Col=(Span-57)*.5f;
        Label(Pad?YARD("In combat","Em combate"):YARD("Battle keys","Teclas de combate"),X,458,22,Gold,Span*.7f);
        End(YARD("←  →  Select","←  →  Escolher"),U,458,19,Mist,Span*.39f);
        Rect(X,483,Span,1,Fade(Mist,.27f));
        Label(YARD("Now","Agora"),X+54,512,19,Mist,Col);
        Label(YARD("After","Depois"),X+54+Col,512,19,Mist,Col);
        for(int32 J=0;J<3;++J)
        {
            const FName From=Profile.Spells.IsValidIndex(J)?Profile.Spells[J]:NAME_None;
            const FName To=J==N?D->Id:J==Previous?Old:From;
            const float Y=567+54*J;
            const bool Hot=Target(X-6,Y-26,Span+6,52,{"slot",NAME_None,J});
            if(J==N)ActiveRow(X-6,Y-24,Span+6,48,Hot);
            else if(Hot)Rect(X,Y-24,Span,48,Fade(Ivory,.10f));
            if(Pad)DPad(*this,J,X+24,Y,J==N?Gold:Mist);
            else FitKey(X+24,Y,Number(J+1),J==N?Gold:Mist);
            Label(Name(Game.Spells,From),X+54,Y,21,From==To?Mist:Ivory,Col-11);
            // Keep an unchanged spell visible. A dash reads as an empty key.
            Label(Name(Game.Spells,To),X+54+Col,Y,21,From!=To?Gold:Smoke,Col-2);
        }
        if(Profile.Locked||!Filled)Label(YARD("Spells locked during the bout","Feitiços bloqueados na luta"),
            X,767,21,Mist,Span);
        else if(Already)Label(YARD("Assigned   ·   Choose a new slot to move it",
            "Em uso   ·   Escolha outro espaço para mover"),X,767,21,Up,Span);
        else FitControl(X,767,Span,Swap?YARD("Swap spells","Trocar feitiços"):YARD("Assign spell","Atribuir feitiço"),
            Pad?TEXT("X"):TEXT("E"),{"action",NAME_None});
        const float Centre=W-2*(M+Span+10);
        if(Game.Feedback>0&&!Game.Notice.IsEmpty())Mid(Game.Notice,Half,794,21,Gold,Centre);
        Mid(Pad?YARD("RS   Turn and zoom","RS   Girar e aproximar"):
            YARD("A D   Turn      W S   Zoom","A D   Girar      W S   Zoom"),Half,851,20,Mist,Centre);
    }

    void SkillState(float X,float Y,bool Learned,bool Ready)
    {
        if(Learned)
        {
            Line(X-6,Y,X-2,Y+4,Ivory,2.2f);
            Line(X-2,Y+4,X+6,Y-5,Ivory,2.2f);
        }
        else if(Ready)
        {
            Line(X-6,Y,X+6,Y,Ivory,1.8f);
            Line(X,Y-6,X,Y+6,Ivory,1.8f);
        }
        else
        {
            Arc(X,Y-1,4,180,360,Smoke,1.6f,8);
            Rect(X-5,Y-1,10,8,Smoke);
        }
    }

    void SkillNote(const FYardTalent& Skill,const FYardTalent* Parent,const FName* Child)
    {
        const bool Known=Profile.Talents.Contains(Skill.Id);
        const bool NeedsParent=Parent&&!Profile.Talents.Contains(Parent->Id);
        const bool Can=Trying&&!Profile.Locked;
        const FTarget Reset{"reset",NAME_None};
        const bool Resetting=Menu.Confirm==Reset;
        const auto Key=Menu.Controller?TEXT("X"):TEXT("E");
        const float Centre=R+Inside*.5f;
        Label(School(Skill.School)+YARD("   ·   Tier ","   ·   Nível ")+Number(Skill.Tier),R,141,21,Gold,Inside);
        FMark(*this,R+47,236,92).Talent(Skill.Id);
        Label(Skill.Name(Portuguese),R+104,232,33,Ivory,Inside-104);
        Paragraph(Skill.Description(Portuguese),R,329,Inside,22,Ivory,4);
        Rect(R,446,Inside,1,Fade(Ivory,.27f));
        if(Resetting)
        {
            Label(YARD("Refund every talent?","Devolver todos os talentos?"),R,490,26,Ivory,Inside);
            Paragraph(YARD("Removes all learned skills and returns the points.",
                "Remove todos os talentos e devolve os pontos."),R,536,Inside,21,Mist,2);
            FitControl(R,626,Inside,YARD("Refund all","Devolver tudo"),Key,{"action",NAME_None},true);
        }
        else
        {
            const auto* Branch=Child?Game.Talents.Find(*Child):Parent;
            if(Branch)
            {
                Label(Child?YARD("Refund first","Devolva primeiro"):NeedsParent?
                    YARD("Learn first","Aprenda primeiro"):YARD("Requirement met","Requisito cumprido"),
                    R,482,20,NeedsParent||Child?Gold:Up,Inside);
                FitLink(R,520,Inside,Branch->Name(Portuguese),TEXT(""),{"pick",Branch->Id,1},false,false,23);
            }
            else Label(YARD("First talent in this school","Primeiro talento desta escola"),R,505,21,Mist,Inside);
            if(Can)
            {
                Label(YARD("Points left after","Pontos restantes"),R,561,20,Mist,Inside*.73f);
                End(Number(Profile.Points+(Known?1:-1)),R+Inside,561,23,Ivory,Inside*.25f);
                FitControl(R,626,Inside,Known?YARD("Refund point","Recuperar ponto"):
                    YARD("Learn for 1 point","Aprender por 1 ponto"),Key,{"action",NAME_None});
            }
            else if(!Profile.Locked&&Branch&&(Child||NeedsParent))
                FitControl(R,626,Inside,FString(YARD("View ","Ver "))+Branch->Name(Portuguese),Key,
                    {"pick",Branch->Id,2});
            else Label(Profile.Locked?YARD("Talents locked during the bout","Talentos bloqueados na luta"):
                YARD("No points left","Sem pontos disponíveis"),R,626,22,Gold,Inside);
        }
        if(!Profile.Talents.IsEmpty()&&!Profile.Locked)
        {
            FitLink(R,711,Inside,Resetting?YARD("Cancel","Cancelar"):YARD("Refund all points","Devolver todos os pontos"),
                Resetting?(Menu.Controller?TEXT("B"):TEXT("Esc")):(Menu.Controller?TEXT("Y"):TEXT("Del")),Reset,false,false,21);
            Mid(YARD("Refunds are free","Devolução sem custo"),Centre,765,19,Smoke,Inside);
        }
    }

    void SkillLesson()
    {
        const float PX=FMath::Max(0.f,Left/Scale),PY=FMath::Max(0.f,Top/Scale);
        Rect(-PX,-PY,W+2*PX,900+2*PY,Fade(Ink,.94f));
        FitHeader(W*.044f,false);
        Talents();
    }

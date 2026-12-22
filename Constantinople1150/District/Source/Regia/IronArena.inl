    void IronMoves(float X,float Y,bool Bow,bool Recovering)
    {
        // Keep the bindings stationary while recovering or low on stamina.
        const bool Pad=Game.UsingPad;
        const auto Strike=Bow?T(TEXT("Hold to draw"),TEXT("Segure para puxar")):
            You.Weapon()=="crossbow"?T(TEXT("Shoot"),TEXT("Atirar")):T(TEXT("Strike"),TEXT("Golpe"));
        const FName Moves[]={"light","heavy","block","bash","dodge"};
        const TCHAR* Keys[]={Pad?TEXT("RT"):TEXT("Z"),Pad?TEXT("RB"):TEXT("C"),Pad?TEXT("LT"):TEXT("X"),
                             Pad?TEXT("LB"):TEXT("E"),Pad?TEXT("A"):PT?TEXT("Espaço"):TEXT("Space")};
        const FString MoveText[]={Strike,T(TEXT("Heavy"),TEXT("Forte")),T(TEXT("Guard"),TEXT("Guarda")),
                                T(TEXT("Bash"),TEXT("Empurrar")),T(TEXT("Dodge"),TEXT("Esquiva"))};
        float Total=0.f,KeySize[5],NameSize[5];
        for(int32 I=0;I<5;++I)
        {
            KeySize[I]=Measure(Keys[I],18.f);
            NameSize[I]=Measure(MoveText[I],17.5f);
            Total+=KeySize[I]+NameSize[I]+6.f+(I?19.f:0.f);
        }
        const float Fit=FMath::Min(1.f,542.f/Total);
        float At=X-.5f*Total*Fit;
        for(int32 I=0;I<5;++I)
        {
            const bool Enough=!Recovering&&(Moves[I]=="block"?You.Guarding||YardEffort::CanRaiseGuard(You):
                YardEffort::Enough(You,YardEffort::Cost(You,Moves[I])));
            const float KeyW=KeySize[I]*Fit,NameW=NameSize[I]*Fit;
            Halo(Keys[I],At+.5f*KeyW,Y,18.f*Fit,Enough?Gold:Mist,KeyW);
            if(!Enough)Line(At-1,Y+7,At+KeyW+1,Y-7,Down,1.8f);
            At+=KeyW+6.f*Fit;
            Halo(MoveText[I],At+.5f*NameW,Y,17.5f*Fit,Enough?Ivory:Smoke,NameW);
            At+=NameW+19.f*Fit;
        }
    }

    void IronArena()
    {
        const bool Polish=Folio::Polished()&&!Game.ChapterCombat;
        // A late press can buffer, but nothing starts before the stagger
        // gauge completes. Keep the player’s stock and costs readable.
        const bool Recovering=Polish&&YardEffort::Recovering(You);
        UseGuideType(Polish);FineLines=true;
        // The training bar has three spells and a group of three flasks.
        // Daphne uses a smaller bar with a single heal and different keys.
        const float Y=H-84,X=MidX;
        Gradient(0,H-184,W,184,Fade(Ink,0),Fade(Ink,.82f));
        Gradient(0,0,W,118,Fade(Ink,.71f),Fade(Ink,0));
        const bool Bow=You.Weapon()=="bow"||You.Weapon()=="longbow";
        const float Pause=You.Cooldowns.FindRef("flask");
        const FName Keys[]={"red","blue","green"};
        for(int32 I=0;I<6;++I)
        {
            const bool Bottle=I>=3;
            const float U=X+(I-2.5f)*84+(Bottle?4.f:-4.f);
            const FName Id=Bottle?Keys[I-3]:You.Spells.IsValidIndex(I)?You.Spells[I]:NAME_None;
            const auto* S=Bottle?nullptr:Game.Spells.Find(Id);
            const int32 Count=Bottle?You.Stock.FindRef(Id):0;
            const float Time=Bottle?Pause:You.Cooldowns.FindRef(Id);
            const bool Low=Bottle?!Count:!S||You.Mana<S->Cost;
            const bool Cast=S&&You.Action.Spell==Id&&!You.Action.Fired;
            if(Polish)Folio::Well(*this,U-39,Y-33,78,68,Fade(Slate,.94f),Cast,false);
            else
            {
                Gradient(U-39,Y-33,78,68,Cast?Pigment(0x51382a):Fade(Slate,.9f),Fade(Ink,.94f));
                Folio::Border(*this,U-39,Y-33,78,68,Cast?Gold:Edge,Cast?1.8f:1.f);
            }
            if(Bottle)FMark(*this,U,Y+3,42).Flask(Id);
            else if(S)FMark(*this,U,Y+3,39).Spell(Id);
            if(Recovering)Rect(U-38,Y-32,76,66,Fade(Ink,.58f));
            if(Low||Time>0)Disk(U,Y+3,24,Fade(Ink,.92f),Fade(Ink,.6f),18);
            if(Time>0&&S)
            {
                Arc(U,Y+3,20,-90,270-360*Ratio(Time,S->Cooldown),Azure,2.1f);
                Mid(Amount(Time),U,Y+3,20,Light,32);
            }
            if(Low)Line(U-13,Y+15,U+13,Y-8,Down,1.7f);
            const auto KeyTone=Polish&&(Recovering||Low||Time>0||YardEffort::Full(You,Id))?Mist:Gold;
            if(Game.UsingPad&&I<=3)DPad(*this,I,U-25,Y-18,KeyTone,21);
            else Mid(Game.UsingPad?FString(I==4?TEXT("X"):TEXT("B")):FString::FromInt(I+1),
                U-26,Y-19,17.5f,KeyTone,21);
            if(Recovering)Line(U-33,Y-12,U-19,Y-26,Down,1.8f);
            if(Bottle||S)
            {
                const auto Mark=Bottle?FString::FromInt(Count):Amount(S->Cost);
                End(Mark,U+34,Y-19,16.5f,Low?Down:Bottle?Ivory:Azure,22);
            }
        }
        const auto StaminaHue=IronHUD::Stamina(*this,X-253,Y-45,506,You.Stamina,You.Stats.Stamina);
        const auto StaminaText=T(TEXT("Stamina "),TEXT("Vigor "))+Amount(You.Stamina);
        if(Polish)
        {
            Gradient(X-254,Y-73,193,27,Fade(Ink,.94f),Fade(Ink,0),true);
            Label(StaminaText,X-248,Y-60,18.5f,StaminaHue,143);
        }
        if(Pause>0)
        {
            Rect(X+7,Y-71,246,24,Fade(Ink,.97f));
            Mid(T(TEXT("Flasks in "),TEXT("Poções em "))+Amount(Pause)+TEXT(" s"),X+130,Y-60,16,Gold,230);
        }
        IronHUD::Basin(*this,X-323,Y-4,108,You.HP,You.Stats.HP,false,PT?TEXT("Vida"):TEXT("Health"),RecentLoss(0));
        IronHUD::Basin(*this,X+323,Y-4,108,You.Mana,You.Stats.Mana,true,TEXT("Mana"));
        if(Polish)IronMoves(X,H-27,Bow,Recovering);
        else
        {
            const FString Defence=Game.UsingPad?T(TEXT("    RB Heavy    LT Guard    LB Bash    A Dodge"),TEXT("    RB Forte    LT Guarda    LB Empurrar    A Esquiva")):
                T(TEXT("    C Heavy    X Guard    E Bash    Space Dodge"),TEXT("    C Forte    X Guarda    E Empurrar    Espaço Esquiva"));
            const FString Tap=Game.UsingPad?FString(TEXT("RT ")):FString(TEXT("Z "));
            const auto Attack=Tap+(Bow?T(TEXT("Hold to draw"),TEXT("Segure para puxar")):T(TEXT("Strike"),TEXT("Golpe")));
            Halo(Attack+Defence,X,H-27,16.5f,Ivory,530);
        }
        const float Wing=FMath::Min(X-423,285.f);
        Label(Weapon(You),24,H-74,20,Ivory,Wing);
        if(Polish)Label(T(TEXT("Distance  "),TEXT("Distância  "))+RangeText(),24,H-45,18,Mist,Wing);
        else
        {
            Label(RangeText(),24,H-45,17,Mist,Wing*.39f);
            End(StaminaText,24+Wing,H-45,17,Up,Wing*.60f);
        }
        End(Game.UsingPad?T(TEXT("Menu   Pause"),TEXT("Menu   Pausa")):
            T(TEXT("Esc   Pause"),TEXT("Esc   Pausa")),W-24,H-45,17,Ivory,Wing);
        if(!Game.ChapterCombat)End(Game.UsingPad?T(TEXT("View   Gear"),TEXT("View   Itens")):
            T(TEXT("I   Gear    K   Talents"),TEXT("I   Itens    K   Talentos")),W-24,H-74,17,Mist,Wing);
        Effects(You,20,H-222,false);

        const auto Kind=Game.Crossing()?T(TEXT("Crossing"),TEXT("Travessia")):Game.Hunting()?T(TEXT("Hunt"),TEXT("Caçada")):
            Game.Profile.Mode=="dummy"?T(TEXT("Target"),TEXT("Alvo")):Game.Profile.Mode=="drill"?T(TEXT("Drill"),TEXT("Exercício")):
            T(TEXT("Duel"),TEXT("Duelo"));
        const float Rail=FMath::Min(X-263,325.f);
        Label(Title(),24,30,22,Ivory,Rail);
        if(!Game.ChapterCombat)
        {
            const auto Match=FString::Printf(TEXT("   ·   %d / %d     %d – %d"),Game.Round,FMath::Max(1,Game.ContestLength()),Game.Score[0],Game.Score[1]);
            const auto Summary=Polish&&Game.Profile.Mode=="dummy"?T(TEXT("Free practice"),TEXT("Prática livre")):
                Polish&&Game.Profile.Mode=="drill"?Kind:Kind+Match;
            Label(Summary,24,58,18,Polish?Mist:Gold,Rail);
        }
        if(Game.Profile.Mode=="drill")Label(T(TEXT("Parry or dodge   "),TEXT("Apare ou esquive   "))+
            FString::Printf(TEXT("%d / 5"),Game.Passes),24,86,17,Light,Rail);
        if(Polish)
        {
            End(FString(Game.UsingPad?TEXT("R3"):TEXT("Q"))+T(TEXT("   Swap shoulder"),TEXT("   Trocar lado")),
                W-24,30,18,Mist,Rail);
            End(FString(Game.UsingPad?TEXT("L3"):TEXT("B"))+T(TEXT("   Exit"),TEXT("   Sair")),
                W-24,58,18,Mist,Rail);
            if(!Game.Sound)End(T(TEXT("Sound off"),TEXT("Sem som")),W-24,86,17,Gold,Rail);
        }
        else
        {
            End(Game.Sound?T(TEXT("M   Sound on"),TEXT("M   Som ligado")):
                T(TEXT("M   Sound off"),TEXT("M   Som desligado")),W-24,29,16.5f,Mist,Rail);
            End(Game.UsingPad?T(TEXT("R3   Swap shoulder"),TEXT("R3   Trocar lado")):
                T(TEXT("P   PT     Q   Camera"),TEXT("P   EN     Q   Câmera")),W-24,55,16.5f,Mist,Rail);
            if(!Game.ChapterCombat)
                End(Game.UsingPad?T(TEXT("L3   Exit"),TEXT("L3   Sair")):
                    T(TEXT("T   Light     B   Exit"),TEXT("T   Luz     B   Sair")),W-24,81,16,Mist,Rail);
        }
        Halo(Trainer(),X,29,24,Ivory,352);
        Gauge(X-209,49,418,10,Pigment(0xca3727),Ratio(Foe.HP,Foe.Stats.HP),RecentLoss(1));
        Gauge(X-142,69,284,3,Leaf,Ratio(Foe.Stamina,Foe.Stats.Stamina));
        Halo(Amount(Foe.HP),X+197,29,18,Ivory,41);
        if(YardHunt::Guardian(Foe.Creature))
        {
            Diamond(X,54,8,Ink);
            Diamond(X,54,6,Foe.Creature=="lion"?Ice:Gold);
            if(Foe.AwakenedAt<0.f)Diamond(X,54,4,Ink);
        }
        Effects(Foe,MidX,96,true);
    }

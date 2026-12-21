// Inside RegiaYardDisplay::FPanel. The hands, the opponent's wind-up and
// the space between the two fighters are left clear during a bout.
    bool WardrobeBout()const{return RegiaInterface::WardrobeActive()&&!Game.ChapterCombat;}

    void YardTrack(float X,float Y,float Length,float Tall,FTint Colour,float U,float Loss=0.f)
    {
        Rect(X-1,Y-1,Length+2,Tall+2,Fade(Ink,.88f));
        Rect(X,Y,Length,Tall,Fade(Ivory,.16f));
        const float Fill=Length*FMath::Clamp(U,0.f,1.f);
        if(Loss>0)Rect(X+Fill,Y,FMath::Min(Length-Fill,Loss*Length),Tall,Fade(Gold,.85f));
        if(Fill>.1f)
        {
            Gradient(X,Y,Fill,Tall,Mix(Colour,Ivory,.19f),Colour);
            Rect(X+Fill-1,Y-1,1.5f,Tall+2,Ivory);
        }
    }

    void YardBind(float X,float Y,int32 I)
    {
        if(Game.UsingPad&&I<4){DPad(*this,I,X,Y,Gold,25);return;}
        const auto S=Game.UsingPad?FString(I==4?TEXT("X"):TEXT("B")):FString::FromInt(I+1);
        Rect(X-12,Y-12,24,24,Fade(Ivory,.15f));
        Mid(S,X,Y,19.5f,Gold,21);
    }

    void WardrobeFight()
    {
        UseGuideType();FineLines=true;
        const bool Pad=Game.UsingPad;
        const float Mar=FMath::Clamp(.036f*W,36.f,79.f);
        const float Span=FMath::Clamp(W*.249f,327.f,392.f);
        const float Gap=MidX-Span-Mar;
        const auto Empty=Fade(Ink,0);
        Gradient(0,0,W,150,Fade(Ink,.89f),Empty);
        Gradient(0,H-245,W,245,Empty,Fade(Ink,.94f));
        // The light paving needs local shade, without a hard rectangle
        // through the middle of a fighter when the camera turns.
        for(int32 Sign:{-1,1})
        {
            const float EdgeX=Sign<0?0.f:W;
            const float Inner=EdgeX-Sign*(Mar+Span+12),EndX=Inner-Sign*103;
            const auto Base=Fade(Ink,.64f);
            Gradient(FMath::Min(EdgeX,Inner),H-212,Mar+Span+12,212,Empty,Base);
            Quad({Inner,H-212},{EndX,H-212},{EndX,H},{Inner,H},Empty,Empty,Empty,Base);
        }

        const float LineX=MidX-208;
        Label(Trainer(),LineX,36,23,Ivory,318);
        End(Amount(Foe.HP),LineX+416,36,23,Ivory,89);
        YardTrack(LineX,56,416,8,Blood,Ratio(Foe.HP,Foe.Stats.HP),RecentLoss(1));
        if(Game.Profile.Mode!="dummy")YardTrack(LineX,69,416,3.5f,Leaf,Ratio(Foe.Stamina,Foe.Stats.Stamina));
        if(YardHunt::Guardian(Foe.Creature))
        {
            Diamond(MidX,60,8,Ink);
            Diamond(MidX,60,6,Foe.Creature=="lion"?Ice:Gold);
            if(Foe.AwakenedAt<0.f)Diamond(MidX,60,4,Ink);
        }
        Effects(Foe,MidX,94,true);
        const float Wing=MidX-Mar-244;
        if(Game.Profile.Mode=="drill")
            Label(T(TEXT("Parry or dodge    "),TEXT("Apare ou esquive    "))+FString::Printf(TEXT("%d / 5"),Game.Passes),
                Mar,37,22,Gold,Wing);
        else if(Game.Crossing())
            Label(T(TEXT("Crossing    "),TEXT("Travessia    "))+FString::Printf(TEXT("%d / 2"),Game.Round),Mar,37,22,Gold,Wing);
        else if(Game.Profile.Mode!="dummy"&&Game.ContestLength()>1)
        {
            const auto Round=T(TEXT("Round "),TEXT("Rodada "))+FString::FromInt(Game.Round);
            Label(Round+FString::Printf(TEXT("      %d   –   %d"),Game.Score[0],Game.Score[1]),Mar,37,22,Ivory,Wing);
        }
        End((Pad?TEXT("Menu   "):TEXT("Esc   "))+T(TEXT("Pause"),TEXT("Pausa")),W-Mar,37,19.5f,Ivory,Wing);
        if(Game.Profile.Mode=="dummy"||Game.Profile.Mode=="drill")
        {
            if(Game.Profile.Mode=="dummy")
                Label(Pad?T(TEXT("RT   Strike       RB   Heavy       LB   Bash"),TEXT("RT   Golpe       RB   Forte       LB   Empurrar")):
                    T(TEXT("Z   Strike       C   Heavy       E   Bash"),TEXT("Z   Golpe       C   Forte       E   Empurrar")),
                    Mar,37,20,Ivory,Wing);
            Label(Pad?T(TEXT("LT   Guard       A   Dodge"),TEXT("LT   Guarda       A   Esquiva")):
                T(TEXT("X   Guard       Space   Dodge"),TEXT("X   Guarda       Espaço   Esquiva")),Mar,74,20,Ivory,Wing);
        }

        const float HP=H-152,St=H-100,Base=H-42;
        const float EdgeX=Mar+Span;
        const bool Broken=You.Action.Kind=="break"||You.Action.Kind=="stagger";
        const bool Defend=You.Guarding;
        const bool Low=You.Stamina<You.Stats.Cost;
        Effects(You,Mar,H-193,false);
        Label(T(TEXT("Health"),TEXT("Vida")),Mar,HP,21,Ivory,Span*.4f);
        End(Amount(You.HP),EdgeX,HP,23,Ivory,Span*.28f);
        YardTrack(Mar,HP+16,Span,9,Blood,Ratio(You.HP,You.Stats.HP),RecentLoss(0));
        Label(T(TEXT("Stamina"),TEXT("Vigor")),Mar,St,21,Broken&&Low?Down:Ivory,Span*.32f);
        if(Defend&&!WardrobeMelee())
        {
            const auto State=You.GuardWindow>0?T(TEXT("Parrying"),TEXT("Aparando")):
                T(TEXT("Guard"),TEXT("Guarda"));
            Mid(State,Mar+Span*.54f,St,21.5f,Azure,Span*.49f);
        }
        End(Amount(You.Stamina),EdgeX,St,23,Low?Down:Ivory,Span*.19f);
        YardTrack(Mar,St+16,Span,7,Leaf,Ratio(You.Stamina,You.Stats.Stamina));

        // One cooldown disables the whole set. The counts stay visible.
        const float Next=You.Cooldowns.FindRef("flask");
        const FName Flasks[]={"red","blue","green"};
        const float Cell=Span/3;
        for(int32 I=0;I<3;++I)
        {
            const float X=Mar+(I+.5f)*Cell;
            const int32 Count=You.Stock.FindRef(Flasks[I]);
            YardBind(X-33,Base,I+3);
            FMark(*this,X,Base,41).Flask(Flasks[I]);
            if(Next>0.f||Count==0)Disk(X,Base,20,Fade(Ink,.79f),Fade(Ink,.5f),18);
            if(Count==0)Line(X-11,Base+12,X+11,Base-12,Down,2.f);
            Mid(FString::FromInt(Count),X+29,Base,21,Count?Ivory:Down,29);
        }
        if(Next>0.f)
        {
            const auto Wait=T(TEXT("Flasks   "),TEXT("Poções   "))+Amount(Next)+TEXT(" s");
            Label(Wait,EdgeX+16,Base,19.5f,Gold,Gap-22);
        }

        const float RightX=W-Mar-Span;
        Label(TEXT("Mana"),RightX,HP,21,Ivory,Span*.48f);
        End(Amount(You.Mana),W-Mar,HP,23,Ivory,Span*.3f);
        YardTrack(RightX,HP+16,Span,7,Water,Ratio(You.Mana,You.Stats.Mana));
        for(int32 I=0;I<3;++I)
        {
            if(!You.Spells.IsValidIndex(I))continue;
            const auto Id=You.Spells[I];
            const auto* Spell=Game.Spells.Find(Id);
            if(!Spell)continue;
            const float X=RightX+(I+.5f)*Cell,Y=H-81;
            const bool Casting=You.Action.Spell==Id&&!You.Action.Fired;
            const bool Short=You.Mana<Spell->Cost;
            const float Delay=You.Cooldowns.FindRef(Id);
            YardBind(X-37,Y,I);
            if(Casting)Gradient(X-Cell*.44f,Y-31,Cell*.88f,79,Fade(Gold,0),Fade(Gold,.22f));
            FMark(*this,X,Y,47).Spell(Id);
            if(Delay>0.f||Short)Disk(X,Y,24,Fade(Ink,.95f),Fade(Ink,.61f),20);
            if(Delay>0.f)
            {
                Arc(X,Y,22,-90,270-360*Ratio(Delay,Spell->Cooldown),Azure,2.2f);
                Mid(Amount(Delay),X,Y,21,Ivory,34);
            }
            else if(Short)Line(X-14,Y+13,X+14,Y-13,Down,2.f);
            Mid(Amount(Spell->Cost),X+36,Y,19.5f,Short?Down:Azure,31);
            Mid(Spell->Name(PT),X,H-35,20,Casting?Gold:Ivory,Cell-8);
        }
        if(You.Weapon()=="bow"||You.Weapon()=="longbow"||You.Weapon()=="crossbow")
            Halo(RangeText(),MidX,H-47,21,Ivory,Gap*1.4f);
    }

    // Use contact time only for physical melee. The contact on a bow is
    // the release of the arrow, and magic and bashes cannot be parried.
    bool WardrobeMelee()const
    {
        const auto& Attack=Foe.Action;
        const auto* WeaponData=Game.Items.Find(Foe.Weapon());
        return !Attack.Fired&&(Attack.Kind=="light"||Attack.Kind=="heavy")&&
            Attack.Spell.IsNone()&&Attack.Contact>0.f&&WeaponData&&WeaponData->Family!="bow";
    }

    bool WardrobeResponse(bool Status)
    {
        const bool Hurt=You.Action.Kind=="stagger"||You.Action.Kind=="break";
        if(Hurt)
        {
            WardrobeTell(GuardBroke(You)?T(TEXT("Your guard broke"),TEXT("Sua guarda foi rompida")):
                T(TEXT("You lost balance"),TEXT("Você se desequilibrou")),Down,false,Status);
            return true;
        }
        for(int32 I=Game.Events.Num()-1;I>=0;--I)
        {
            const auto& Event=Game.Events[I];
            if(Game.Clock-Event.Clock>.55f)break;
            if(Event.Kind!="parry"||Event.Target!=0)continue;
            WardrobeTell(You.CounterTime>0?T(TEXT("Parried   ·   Counter now"),TEXT("Aparou   ·   Contra-ataque")):
                T(TEXT("Parried"),TEXT("Aparou")),Up,false,Status);
            return true;
        }
        return false;
    }

    // The timing marks close on the anticipated instant of contact.
    // Keep them above the opponent and inside the safe area when circling.
    void WardrobeTell(const FString& S,FTint Hue,bool Incoming,bool Status)
    {
        const auto Point=Hud.Project(Foe.Feet+FVector(0.,0.,191.));
        const auto& Attack=Foe.Action;
        const bool Melee=Incoming&&WardrobeMelee();
        const float Window=FYardFighter::ParrySeconds(You.Shield());
        const bool Free=You.Action.Kind=="move"||You.Action.Kind=="idle";
        const bool Raised=You.Guarding&&You.GuardWindow>0.f;
        const bool InTime=Melee&&Attack.Contact-Attack.Elapsed<=Window;
        // Report the actual stance. No prediction that the weapons will
        // connect, and no instruction to tap guard while recovering.
        const bool Ready=InTime&&Free&&You.GuardDelay<=0.f&&You.Stamina>3.f&&!You.Reload&&
            FVector::DotProduct(You.Facing(),(Foe.Feet-You.Feet).GetSafeNormal2D())>.33;
        const auto Stance=Raised?T(TEXT("Parrying"),TEXT("Aparando")):
            You.Guarding?T(TEXT("Guard"),TEXT("Guarda")):
            (Game.UsingPad?TEXT("LT  "):TEXT("X  "))+T(TEXT("Parry"),TEXT("Aparar"));
        const bool Show=Melee&&(You.Guarding||Ready);
        const float Width=FMath::Max(Melee?277.f:166.f,Measure(S,22.f)+57.f);
        const float X=Point.Z>0?FMath::Clamp(float(Point.X)/Scale,Width*.5f+18,W-Width*.5f-18):MidX;
        const float MinY=Status?135.f:112.f;
        const float Y=Point.Z>0?FMath::Clamp(float(Point.Y)/Scale-31.f,MinY,H*.34f):MinY;
        const float Band=Width*.5f;
        Gradient(X-Band-23,Y-19,54,38,Fade(Ink,0),Fade(Ink,.92f),true);
        Rect(X-Band+31,Y-19,Width-62,38,Fade(Ink,.92f));
        Gradient(X+Band-31,Y-19,54,38,Fade(Ink,.92f),Fade(Ink,0),true);
        if(Show)
        {
            Halo(S,X-Band*.5f,Y,21.5f,Hue,Band-12);
            Diamond(X,Y,3,Smoke);
            Halo(Stance,X+Band*.5f,Y,21.5f,Azure,Band-15);
        }
        else Halo(S,X,Y,22,Hue,Width-25);
        if(!Incoming)return;
        const float D=(1-Progress(Attack))*Band;
        const auto PointColour=Show&&(Raised||Ready)?Azure:Hue;
        for(int32 Sign:{-1,1})
        {
            const float Tip=X+Sign*D;
            Line(X+Sign*Band,Y+18,X,Y+18,Ink,5.8f);
            if(Melee)
            {
                const float Start=X+Sign*Band*Ratio(Window,Attack.Contact);
                Line(X,Y+18,Start,Y+18,Fade(Azure,.62f),3.f);
                Line(Start,Y+14,Start,Y+22,Azure,1.5f);
            }
            Line(X+Sign*Band,Y+18,Tip,Y+18,PointColour,2.5f);
            Tri({Tip,Y+18},{Tip+Sign*10,Y+12},{Tip+Sign*10,Y+24},PointColour);
        }
        if(Melee)
        {
            Diamond(X,Y+18,8,Ink);
            if(Show&&(Raised||Ready))Star(X,Y+18,10,Azure);
            else {Diamond(X,Y+18,6,Azure);Diamond(X,Y+18,4,Ink);}
        }
    }

    void WardrobePage(bool Pause,bool WrongMode)
    {
        FineLines=true;
        const FolioBout::FLayout Page(Surface.SizeX,Surface.SizeY);
        const bool Pad=Game.UsingPad;
        const bool Won=Game.Winner==0,Draw=Game.Winner<0;
        const auto Tint=Pause||Draw?Gold:Won?Up:Down;
        const auto& Record=Game.Record[0];
        const auto& Ring=Game.Menu?Game.Menu->Bout:FolioBout::FFocus{};
        const float X=Page.X+17,Y=Page.Y,Span=489,EndX=X+Span;
        const float A=Page.Start(),B=Page.Width;
        const auto Clear=Fade(Ink,0.f),Shade=Fade(Ink,.94f);
        Rect(0,0,W,H,Fade(Ink,.20f));
        Gradient(0,0,EndX,H,Ink,Fade(Ink,.82f),true);
        Gradient(EndX,0,175,H,Fade(Ink,.82f),Clear,true);
        Gradient(A-145,0,145,H,Clear,Shade,true);
        Rect(A,0,W-A,H,Shade);
        const auto Heading=Pause?T(TEXT("Paused"),TEXT("Pausa")):
            Draw?T(TEXT("Draw"),TEXT("Empate")):Won?T(TEXT("Victory"),TEXT("Vitória")):T(TEXT("Defeat"),TEXT("Derrota"));
        const auto Time=FString::Printf(TEXT("%d:%02d"),int32(Game.FightSeconds)/60,int32(Game.FightSeconds)%60);
        Label(Title(),X,Y+78,23,Gold,Span-110);
        End(Time,EndX,Y+78,22,Mist,105);
        Label(Heading,X,Y+141,62,Ivory,Span);
        const auto Against=Game.Profile.Mode=="dummy"?Trainer():T(TEXT("Against   "),TEXT("Contra   "))+Trainer();
        Label(Against,X,Y+208,23,Mist,Span-110);
        if(Game.Profile.Mode=="drill")
            End(FString::Printf(TEXT("%d / 5"),Game.Passes),EndX,Y+208,26,Tint,102);
        else if(Game.Profile.Mode!="dummy")
            End(FString::Printf(TEXT("%d   –   %d"),Game.Score[0],Game.Score[1]),EndX,Y+208,27,Tint,102);
        Rect(X,Y+242,Span,1,Fade(Ivory,.26f));
        Rect(X,Y+241,55,2.5f,Tint);
        if(Pause)
        {
            FMark(*this,X+28,Y+298,53).Item(You.Weapon());
            Label(Weapon(You),X+72,Y+285,24,Ivory,Span-73);
            if(Game.HasNext)
            {
                const auto* NextWeapon=Game.Items.Find(Game.NextBuild.Gear.FindRef("weapon"));
                const bool SwitchWeapon=NextWeapon&&NextWeapon->Id!=You.Weapon();
                Label(SwitchWeapon?T(TEXT("Next bout   "),TEXT("Próxima luta   "))+NextWeapon->Name(PT):
                    T(TEXT("Changes apply next bout"),TEXT("Mudanças na próxima luta")),X+72,Y+316,20,Gold,Span-73);
            }
            else Label(T(TEXT("In hand"),TEXT("Em uso")),X+72,Y+316,19,Mist,Span-73);
            if(WrongMode)
                Paragraph(Pad?T(TEXT("The Blue Knot     View, then LB. Choose a duel or drill."),
                    TEXT("O nó azul     View e LB. Escolha duelo ou exercício.")):
                    T(TEXT("The Blue Knot     I, then 4. Choose a duel or drill."),
                      TEXT("O nó azul     I e 4. Escolha duelo ou exercício.")),X,Y+374,Span,21,Gold,2);
            else Label(T(TEXT("During combat"),TEXT("Em combate")),X,Y+391,20,Mist,Span);
            const auto Strike=You.Weapon()=="bow"||You.Weapon()=="longbow"?
                T(TEXT("Hold to draw"),TEXT("Segure para puxar")):T(TEXT("Strike"),TEXT("Golpe"));
            const auto Help=[&](float U,float V,const TCHAR* Key,const FString& Verb)
            {
                const float K=Measure(Key,20.f);
                Label(Key,U,Y+V,20,Gold,83);
                Label(Verb,U+K+13,Y+V,20,Ivory,Span*.5f-K-24);
            };
            Help(X,444,Pad?TEXT("RT"):PT?TEXT("Z / M1"):TEXT("Z / LMB"),Strike);
            Help(X+Span*.52f,444,Pad?TEXT("RB"):TEXT("C"),T(TEXT("Heavy"),TEXT("Forte")));
            Help(X,481,Pad?TEXT("LT"):PT?TEXT("X / M2"):TEXT("X / RMB"),T(TEXT("Guard"),TEXT("Guarda")));
            Help(X+Span*.52f,481,Pad?TEXT("LB"):TEXT("E"),T(TEXT("Bash"),TEXT("Empurrar")));
            Help(X,518,Pad?TEXT("A"):PT?TEXT("Espaço"):TEXT("Space"),T(TEXT("Dodge"),TEXT("Esquiva")));
            Help(X+Span*.52f,518,Pad?TEXT("R3"):TEXT("Q"),T(TEXT("Shoulder"),TEXT("Ombro")));
            if(!Pad)
                Label((Game.Sound?T(TEXT("M    Sound on"),TEXT("M    Som ligado")):
                    T(TEXT("M    Sound off"),TEXT("M    Som desligado")))+
                    T(TEXT("       T    Light"),TEXT("       T    Luz")),X,Y+583,18.5f,Mist,Span);
        }
        else
        {
            // Put the simulation's own diagnosis immediately under the score.
            // On story victories this is Leon's testimony or an earned clue.
            Folio::TextBlock(*this,Coaching(),X,Y+283,Span,115,26,Ivory,0.f,false);
            const int32 Tries=Record.Landed+Record.Missed+Record.Deflected;
            const auto Fact=[&](int32 I,const FString& Key,const FString& Value)
            {
                const float U=X+(I%2)*Span*.53f,V=Y+429+(I/2)*42;
                Label(Key,U,V,19.5f,Mist,Span*.28f);
                End(Value,U+Span*.46f,V,22,Ivory,Span*.18f);
            };
            Fact(0,T(TEXT("Hits"),TEXT("Acertos")),FString::Printf(TEXT("%d / %d"),Record.Landed,Tries));
            Fact(1,T(TEXT("Parries"),TEXT("Aparadas")),FString::FromInt(Record.Parried));
            Fact(2,T(TEXT("Damage dealt"),TEXT("Dano causado")),FString::FromInt(FMath::RoundToInt(Record.Damage)));
            Fact(3,T(TEXT("Taken"),TEXT("Dano sofrido")),FString::FromInt(FMath::RoundToInt(Game.Record[1].Damage)));
            if(Game.WonCoins>0)
            {
                FMark(*this,X+16,Y+547,29).Coin();
                FString Gain=TEXT("+")+FString::FromInt(Game.WonCoins)+T(TEXT(" coins"),TEXT(" moedas"));
                if(Game.Hunting())Gain+=T(TEXT("       Seals   "),TEXT("       Selos   "))+FString::FromInt(Game.Seals.Num())+
                    TEXT(" / ")+FString::FromInt(YardHunt::All().Num());
                Label(Gain,X+44,Y+547,23,Gold,Span-44);
            }
        }

        const FString Captions[]={
            Pause?T(TEXT("Resume"),TEXT("Retomar")):T(TEXT("Rematch"),TEXT("Revanche")),
            Pause?T(TEXT("Restart bout"),TEXT("Reiniciar luta")):T(TEXT("Training"),TEXT("Treino")),
            T(TEXT("Equipment"),TEXT("Equipamento")),T(TEXT("Talents"),TEXT("Talentos")),
            PT?TEXT("English"):TEXT("Português"),T(TEXT("Return to city"),TEXT("Voltar à cidade"))};
        const TCHAR* Back=Pad?TEXT("B"):TEXT("Esc");
        const TCHAR* Keys[]={Pause?Back:TEXT(""),Pause?TEXT(""):Back,Pad?TEXT("View"):TEXT("I"),
            Pad?TEXT(""):TEXT("K"),Pad?TEXT(""):TEXT("P"),Pad?TEXT("L3"):TEXT("B")};
        const int32 Current=Ring.Choice!=INDEX_NONE?Ring.Choice:Ring.Hover!=INDEX_NONE?Ring.Hover:0;
        for(int32 I=0;I<FolioBout::Count;++I)
        {
            const bool Pick=Current==I;
            const float V=Page.Top(I)+Page.Height*.5f;
            if(Pick)
            {
                Gradient(A-5,V-29,B+11,58,Fade(Gold,.21f),Fade(Gold,0.f),true);
                Tri({A-5,V-28},{A+1,V},{A-5,V+28},Gold);
                Tri({A-5,V-9},{A+7,V},{A-5,V+9},Gold);
            }
            const FString Key=Pick?FString(Pad?TEXT("A"):TEXT("Enter")):FString(Keys[I]);
            Label(Captions[I],A+17,V,25,Pick?Gold:Ivory,B-(Key.IsEmpty()?24:95));
            if(!Key.IsEmpty())End(Key,A+B-5,V,19.5f,Pick?Gold:Smoke,69);
        }
        if(Pause&&Current==1)
            Paragraph(T(TEXT("Restarting ends this bout."),TEXT("Reiniciar encerra esta luta.")),A,Y+570,B,20,Gold,2);
    }

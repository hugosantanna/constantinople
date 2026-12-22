    // Keep the visitor on the optical axis. A wide viewport extends the
    // street at both edges without stretching the item wells or their hits.
    void IronField(float PadX,float PadY,bool Full)
    {
        const float Width=W+2*PadX;
        const float Height=900+2*PadY;
        Rect(-PadX,-PadY,Width,Height,Fade(Ink,Full?.87f:.15f));
        const float Span=PadX+Side+Margin+128;
        Gradient(-PadX,-PadY,Span,Height,Fade(Ink,.97f),Fade(Ink,0),true);
        Gradient(W+PadX-Span,-PadY,Span,Height,Fade(Ink,0),Fade(Ink,.97f),true);
        Gradient(-PadX,-PadY,Width,PadY+204,Ink,Fade(Ink,0));
        Gradient(-PadX,630,Width,270+PadY,Fade(Ink,0),Ink);
        const float Rail=Full?W-Side-3*Margin:Side;
        Folio::Stone(*this,Margin,PanelTop,Rail,Bottom-PanelTop,.965f);
        Folio::Stone(*this,R-22,PanelTop,Side,Bottom-PanelTop,.985f,true);
        if(!Folio::Polished())
        {
            Rect(Margin,PanelTop,Rail,1,Folio::Ruling);
            Rect(R-22,PanelTop,Side,1,Folio::Ruling);
        }
    }

    void IronTabs()
    {
        const float Extra=FMath::Min(Spare()*.38f,64.f);
        const float V=39-Extra;
        const float Pad=FMath::Max(0.f,Left/Scale);
        Gradient(-Pad,V-50,W+2*Pad,98,Fade(Ink,.99f),Fade(Ink,.75f));
        Rect(-Pad,V+47,W+2*Pad,1,Folio::Ruling);
        const float NamesW=FMath::Clamp(W*.216f,242.f,335.f);
        const float FirstX=Margin+NamesW;
        const float Step=(W-Margin-249-FirstX)*.25f;
        if(Game.ProfileReadOnly)
            Label(YARD("GEAR FOR THIS VISIT ONLY","EQUIPAMENTO TEMPORÁRIO"),Margin+4,V-14,15,Down,NamesW-12);
        else Label(YARD("CONSTANTINOPLE  /  1150","CONSTANTINOPLA  /  1150"),Margin+4,V-14,Folio::Polished()?16.5f:15.f,Smoke,NamesW-12);
        Label(YARD("Bronze Yard","Pátio de Bronze"),Margin+3,V+15,30,Ivory,NamesW-12);

        const FName Tabs[]={"gear","spells","talents","train"};
        const TCHAR* Names[]={YARD("Equipment","Equipamento"),YARD("Spells","Feitiços"),YARD("Talents","Talentos"),YARD("Training","Treino")};
        for(int32 I=0;I<4;++I)
        {
            const float X=FirstX+Step*I;
            const bool Active=Menu.Tab==Tabs[I];
            const bool Hot=Target(X,V-32,Step-1,74,{"tab",Tabs[I]});
            if(Folio::Polished())
            {
                if(Active||Hot)
                {
                    Gradient(X,V-32,Step-1,74,Fade(Folio::Foil,0),Fade(Folio::Foil,Active?.13f:.07f));
                    if(Active)Rect(X+13,V+39,Step-27,3,Light);
                    if(Hot)Folio::Border(*this,X,V-32,Step-1,74,Folio::Foil,1.6f);
                }
            }
            else if(Active||Hot)
            {
                Gradient(X,V-32,Step-1,74,Fade(Ink,0),Active?Pigment(0x531c19,.92f):Fade(Slate,.92f));
                Rect(X,V+39,Step-1,3,Active?Pigment(0xd54233):Folio::Foil);
                if(Hot)Folio::Border(*this,X,V-32,Step-1,74,Fade(Light,.54f));
            }
            const FString Cue=Menu.Controller?FString(I==0?TEXT("LB"):I==3?TEXT("RB"):TEXT("")):Number(I+1);
            Mid(Cue,X+.5f*Step,V-14,Folio::Polished()?18.f:16.5f,Active?(Folio::Polished()?Ivory:Gold):Smoke,Step-42);
            Mid(Names[I],X+.5f*Step,V+14,22.5f,Hot||Active?Light:Mist,Step-10);
            if(I==2&&Profile.Points>0)Mid(TEXT("+")+Number(Profile.Points),X+Step-20,V-14,16,Gold,36);
        }
        const float EndX=W-Margin;
        const FTarget Leave{"leave",NAME_None};
        const bool Long=MidBout()||Menu.Inspecting;
        FString Back=Menu.Controller?TEXT("B"):TEXT("Esc");
        if(Menu.Inspecting)Back+=YARD("  Back","  Voltar");
        else if(MidBout())Back+=YARD("  Pause","  Pausa");
        Button(EndX-227,V-16,50,42,Portuguese?TEXT("EN"):TEXT("PT"),{"lang",NAME_None});
        Button(EndX-169,V-16,Long?68:96,42,Menu.Confirm==Leave?YARD("Leave?","Sair?"):YARD("City","Cidade"),Leave);
        Button(EndX-(Long?93:65),V-16,Long?93:65,42,Back,{"close",NAME_None});
    }

    void IronStock()
    {
        // PageRows is a capacity, not a mapping of object classes to cells.
        // The catalogue, filters, actor preview and purchase transaction each
        // use the original item key, even on the last partially filled row.
        const int32 Count=Menu.Entries.Num();
        const float Pitch=(Inside+6)/FYardMenu::Columns;
        const float Width=Pitch-6;
        constexpr float Height=90;
        for(int32 I=0;I<Menu.PageRows;++I)
        {
            const int32 N=Menu.First+I;
            const float X=L+(I%FYardMenu::Columns)*Pitch;
            const float Y=274+(I/FYardMenu::Columns)*(Height+6);
            if(!Menu.Entries.IsValidIndex(N))
            {
                if(Folio::Polished()&&Menu.Market)break;
                Rect(X,Y,Width,Height,Fade(Ink,.55f));
                Folio::Border(*this,X,Y,Width,Height,Fade(Smoke,.12f));
                continue;
            }
            const FName Id=Menu.Entries[N];
            const auto* D=Game.Items.Find(Id);
            if(!D)continue;
            const bool Worn=Profile.Gear.FindRef(D->Slot)==Id;
            const bool Picked=Id==Menu.Selected;
            const bool Hot=Target(X,Y,Width,Height,{"pick",Id});
            const bool Magic=D->Magic>0;
            const auto Colour=Magic?(D->Element=="fire"?Pigment(0xe48351):Azure):
                D->Price<0?Gold:Worn?Pigment(0xacc8b6):Pigment(0x96928a);
            if(Folio::Polished())
            {
                Folio::Well(*this,X,Y,Width,Height,Mix(Slate,Colour,Magic?.072f:Worn?.035f:.012f),Picked,Hot);
                if(Magic)Disk(X+.5f*Width,Y+43,Width*.45f,Fade(Colour,.12f),Fade(Colour,0),24);
            }
            else
            {
                const auto Wall=Picked?Pigment(0x50221f):Hot?Pigment(0x423a32):Mix(Slate,Colour,Magic?.16f:.041f);
                Gradient(X,Y,Width,Height,Wall,Pigment(0x0b0a0b));
                Folio::Border(*this,X,Y,Width,Height,Hot?Light:Picked?Pigment(0xe47a60):Fade(Colour,.45f),Hot||Picked?1.9f:1.f);
                if(Picked)Rect(X+2,Y+Height-4,Width-4,3,Folio::Wax);
                if(Magic)Disk(X+.5f*Width,Y+43,Width*.46f,Fade(Colour,.15f),Fade(Colour,0),24);
            }
            const float Size=FMath::Min(Width-10,Menu.Market?62.f:78.f);
            FMark(*this,X+.5f*Width,Y+(Menu.Market?35.f:44.f),Size).Item(Id,D->Slot,D->Type);
            if(Worn)
            {
                Disk(X+14,Y+14,11,Ink,Ink,12);
                Check(X+14,Y+14);
            }
            else if(D->Price<0)Star(X+13,Y+13,7,Gold);
            if(Menu.Market)
            {
                const float A=X+.5f*Width;
                FMark(*this,A-18,Y+74,18).Coin();
                Mid(Number(D->Price),A+9,Y+74,18,Profile.Coins>=D->Price?Gold:Down,Width-29);
            }
        }
        const auto* Active=Game.Items.Find(Menu.Selected);
        if(Active)
        {
            const float EndX=L+Inside;
            if(Folio::Polished()&&Menu.Market&&Count<=FYardMenu::Columns*2)
            {
                const int32 Balance=Profile.Coins-Active->Price;
                Rect(L,502,Inside,1,Folio::Ruling);
                Label(YARD("Purse","Saldo"),L,530,19,Mist,Inside*.6f);
                End(Number(Profile.Coins),EndX,530,21,Ivory,Inside*.35f);
                Label(YARD("Price","Preço"),L,561,19,Mist,Inside*.6f);
                End(TEXT("− ")+Number(Active->Price),EndX,561,21,Ivory,Inside*.35f);
                Rect(L,581,Inside,1,Folio::Ruling);
                Label(Balance<0?YARD("Short by","Faltam"):YARD("After purchase","Após a compra"),L,610,21,Ivory,Inside*.66f);
                FMark(*this,EndX-60,610,24).Coin();
                End(Number(FMath::Abs(Balance)),EndX,610,23,Balance<0?Down:Gold,46);
            }
            const auto LabelText=Active->Name(Portuguese);
            Label(LabelText,L,678,22,Ivory,Inside);
            const FString Cue=Menu.Controller?TEXT("RT"):TEXT("V");
            Label(Cue+YARD("   Show slot","   Ver posição"),L,705,17.5f,Mist,Inside*.49f);
            if(Count>Menu.PageRows)
            {
                Button(EndX-137,691,33,32,TEXT("<"),{"scroll",NAME_None,-Menu.PageRows},false,false,Menu.First==0);
                Mid(Number(Menu.First+1)+TEXT("–")+Number(FMath::Min(Menu.First+Menu.PageRows,Count))+TEXT("/")+Number(Count),
                    EndX-69,707,16.5f,Mist,68);
                Button(EndX-33,691,33,32,TEXT(">"),{"scroll",NAME_None,Menu.PageRows},false,false,Menu.First>=Menu.LastStart());
            }
            else End(Number(Count)+(Count==1?YARD(" item"," item"):YARD(" items"," itens")),EndX,705,17.5f,Mist,Inside*.43f);
        }
        if(Folio::Polished())
        {
            const bool Shift=Trying&&Number(Now.Weight,1)!=Number(Then.Weight,1);
            const bool Heavy=Then.Weight>Then.Capacity;
            const auto Amount=[](const FYardStats& S){return FMath::Clamp(S.Weight/FMath::Max(S.Capacity,1.f),0.f,1.f);};
            const float Old=Inside*Amount(Now),Next=Inside*Amount(Then);
            const auto Tone=Heavy?Down:Next<Old?Up:Honey;
            Label(YARD("Load","Carga"),L,742,19,Mist,Inside*.26f);
            const FString Values=Number(Now.Weight,1)+(Shift?TEXT("  →  ")+Number(Then.Weight,1):FString());
            End(Values+TEXT(" / ")+Number(Then.Capacity)+TEXT(" kg"),L+Inside,742,20,Heavy?Down:Ivory,Inside*.72f);
            Rect(L,761,Inside,5,Edge);
            Rect(L,761,FMath::Min(Old,Next),5,Heavy?Rose:Honey);
            if(Shift)
            {
                Rect(L+FMath::Min(Old,Next),761,FMath::Abs(Old-Next),5,Fade(Tone,.44f));
                Rect(L+Next-1,758,2,11,Heavy?Down:Light);
            }
            return;
        }
        const bool Heavy=Now.Weight>Now.Capacity;
        const float Load=FMath::Clamp(Now.Weight/FMath::Max(Now.Capacity,1.f),0.f,1.f);
        Label(YARD("Load","Carga"),L,742,18.5f,Smoke,Inside*.3f);
        End(Number(Now.Weight,1)+TEXT(" / ")+Number(Now.Capacity)+TEXT(" kg"),L+Inside,742,19.5f,Heavy?Down:Ivory,Inside*.65f);
        Rect(L,761,Inside,4,Edge);
        Rect(L,761,Inside*Load,4,Heavy?Rose:Honey);
    }

    void IronItem(const FYardItem& D,bool Worn)
    {
        const bool Weapon=D.Slot=="weapon",Shield=D.Slot=="shield",Seal=D.Slot=="charm";
        const bool Bought=Menu.Purchase==D.Id;
        const FString State=Bought?YARD("Bought · In pack","Compra na bolsa"):Worn?YARD("Equipped","Em uso"):
            Menu.Market?YARD("For sale","À venda"):YARD("In pack","Na bolsa");
        Label(State,R,135,18.5f,Bought||Worn?Up:Menu.Market?Gold:Mist,Inside*.41f);
        End(Name(Game.Slots,D.Slot)+TEXT("   ·   ")+Number(D.Weight,2)+TEXT(" kg"),R+Inside,135,18.5f,Mist,Inside*.58f);
        Label(D.Name(Portuguese),R,175,33,Ivory,Inside);

        const float Size=FMath::Min(124.f,Inside*.38f);
        const float A=R+Size+18,Space=Inside-Size-18;
        Disk(R+Size*.5f,250,.55f*Size,Fade(Folio::Foil,.08f),Fade(Folio::Foil,0),32);
        FMark(*this,R+Size*.5f,250,Size).Item(D.Id,D.Slot,D.Type);
        if(Seal)
        {
            const auto Effect=D.Id=="sun"?YARD("Health","Vida"):D.Id=="wave"?YARD("Stamina","Vigor"):
                D.Id=="owl"?TEXT("Mana"):D.Id=="fare"?YARD("Parry","Aparar"):
                D.Id=="balance"?YARD("Guard","Guarda"):YARD("Recovery","Recuperação");
            Label(Effect,A,235,25,Ivory,Space);
            Label(YARD("One seal at a time","Um selo por vez"),A,265,19,Mist,Space);
        }
        else
        {
            const FString Value=Weapon?Number(D.Damage):Shield?Number(100*D.Block)+TEXT("%"):Number(D.Armor);
            const FString Unit=Weapon?YARD("base hit","dano base"):Shield?YARD("block","bloqueio"):YARD("armour","armadura");
            const float Digits=Measure(Value,42);
            Label(Value,A,235,42,Light,Space*.48f);
            Label(Unit,A+Digits+10,241,19.5f,Mist,Space-Digits-10);
            FString Detail=Element(D.Type);
            if(Weapon)Detail+=D.Hands==2?YARD("   ·   Two hands","   ·   Duas mãos"):YARD("   ·   One hand","   ·   Uma mão");
            Label(Detail,A,274,19.5f,Ivory,Space);
        }
        if(D.PlainArmour())
        {
            const auto Range=[&](float Before,float After)
            {
                const FString Old=Number(Before,1),Next=Number(After,1);
                return Trying&&Old!=Next?Old+TEXT("  →  ")+Next:Old;
            };
            Label(YARD("Poise","Firmeza"),R,319,18.5f,Mist,Inside*.55f);
            End(Range(Now.Poise,Then.Poise),R+Inside,319,18.5f,Ivory,Inside*.43f);
            Label(YARD("Stamina recovery","Recuperação de vigor"),R,343,18.5f,Mist,Inside*.55f);
            End(Range(Now.StaminaRegen,Then.StaminaRegen)+TEXT(" /s"),R+Inside,343,18.5f,Ivory,Inside*.43f);
        }
        else Folio::TextBlock(*this,D.Description(Portuguese),R,309,Inside,44,18.5f,Mist);
    }

    void IronDetails(const FYardItem& D,const FString& Status,bool Worn)
    {
        if(Folio::Polished()){IronItem(D,Worn);return;}
        const float EndX=R+Inside;
        Label(Status,R,137,17,Worn?Up:Gold,Inside*.40f);
        End(Name(Game.Slots,D.Slot)+TEXT("  ·  ")+Number(D.Weight,2)+TEXT(" kg"),EndX,137,18,Mist,Inside*.59f);
        const float Size=FMath::Min(140.f,.42f*Inside);
        const float C=R+Size*.5f;
        Disk(C,225,.59f*Size,Fade(Smoke,.12f),Fade(Smoke,0),32);
        FMark(*this,C,225,Size).Item(D.Id,D.Slot,D.Type);
        const float A=R+Size+12,Room=Inside-Size-12;
        const bool Weapon=D.Slot=="weapon",Shield=D.Slot=="shield",Seal=D.Slot=="charm";
        const auto Unit=Weapon?YARD("Base hit","Dano base"):Shield?YARD("Block","Bloqueio"):
            Seal?YARD("Seal","Selo"):YARD("Armour","Armadura");
        Label(Unit,A,187,18,Mist,Room);
        if(Seal)
        {
            const auto Effect=D.Id=="sun"?YARD("Health","Vida"):D.Id=="wave"?YARD("Stamina","Vigor"):
                D.Id=="owl"?TEXT("Mana"):D.Id=="fare"?YARD("Parry","Aparar"):
                D.Id=="balance"?YARD("Guard","Guarda"):YARD("Recovery","Recuperação");
            Label(Effect,A,224,27,Ivory,Room);
        }
        else
        {
            const auto Value=Weapon?Number(D.Damage):Shield?Number(100*D.Block)+TEXT("%"):Number(D.Armor);
            Label(Value,A,224,43,Ivory,Room);
        }
        const FString Detail=Weapon?(D.Hands==2?YARD("Two hands","Duas mãos"):YARD("One hand","Uma mão")):
            Seal?YARD("One at a time","Um por vez"):*Element(D.Type);
        Label(Detail,A,266,19,Smoke,Room);
        Label(D.Name(Portuguese),R,312,30,Ivory,Inside);
        FString Desc=D.Description(Portuguese);
        if(D.PlainArmour())
        {
            // Weight affects recovery even when the base armour stays similar.
            // Take both values from the real fighter, including active talents.
            const auto Range=[&](float Before,float After)
            {
                return Number(Before,1)+(Trying&&FMath::Abs(After-Before)>.05f?
                    FString(TEXT(" → "))+Number(After,1):FString());
            };
            Label(YARD("Poise","Equilíbrio"),R,343,18,Mist,Inside*.54f);
            End(Range(Now.Poise,Then.Poise),EndX,343,18,Ivory,Inside*.45f);
            Label(YARD("Stamina recovery","Recuperação de vigor"),R,364,18,Mist,Inside*.54f);
            End(Range(Now.StaminaRegen,Then.StaminaRegen)+TEXT(" /s"),EndX,364,18,Ivory,Inside*.45f);
            return;
        }
        Folio::TextBlock(*this,Desc,R,332,Inside,42,18.5f,Mist);
    }

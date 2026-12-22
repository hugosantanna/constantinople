// Inside RegiaYardDisplay::FPanel. Figured leaves are painted only on a
// stopped frame. Combat keeps the outer rails and the live simulation clock.
void BoutPage(bool Pause,bool WrongMode)
{
    const FolioBout::FLayout Page(Surface.SizeX,Surface.SizeY);
    const float X=Page.X,Y=Page.Y,LeftX=X+38,EdgeX=X+584;
    const bool Won=Game.Winner==0,Drawn=Game.Winner<0;
    const FTint Prize=Pause||Drawn?Gold:Won?Up:Rose;
    const FString Heading=Pause?T(TEXT("Bout paused"),TEXT("Combate em pausa")):
        Drawn?T(TEXT("Draw"),TEXT("Empate")):Won?T(TEXT("Victory"),TEXT("Vitória")):T(TEXT("Defeat"),TEXT("Derrota"));
    const auto D=Game.Difficulties.Find(Game.Profile.Difficulty);
    const FString Difficulty=D?D->Name(PT):FString();
    const auto& Record=Game.Record[0];
    Folio::Shade(*this,.42f);
    const bool Iron=Folio::Iron();
    const bool Polish=Folio::Polished()&&!Game.ChapterCombat;
    const bool Free=Polish&&Game.Profile.Mode=="dummy";
    const bool Drill=Polish&&Game.Profile.Mode=="drill";
    if(Iron)
    {
        Folio::Stone(*this,X,Y,980,620,.955f);
        Gradient(X,Y,610,200,Fade(Prize,.088f),Fade(Prize,0));
        Rect(X+610,Y+26,1,568,Folio::Ruling);
        Rect(LeftX,Y+108,55,2,Prize);
    }
    else
    {
        Folio::Book(*this,X,Y,980,620);
        Folio::Print(*this,Folio::EPlate::Marmara,X+9,Y+8,601,203,.58f,.58f,.64f);
        Gradient(X+9,Y+8,601,203,Fade(Folio::Indigo,.51f),Folio::Indigo);
        Folio::Bookmark(*this,LeftX,Y,58,98,Folio::Wax);
        const FName Subject=Pause?FName("yard"):Won&&!Drawn?FName("victory"):Drawn?FName("balance"):FName("defeat");
        if(!Folio::Roundel(*this,Subject,LeftX+29,Y+46,65))Folio::Seal(*this,LeftX+29,Y+46,30);
    }
    const float HeadingX=Iron?LeftX:LeftX+79;
    Label(Title().ToUpper(),HeadingX,Y+32,19,Gold,Iron?351:272);
    End(Free?T(TEXT("Free practice"),TEXT("Prática livre")):Drill?T(TEXT("Drill"),TEXT("Exercício")):
        Difficulty,EdgeX,Y+32,19,Ivory,167);
    Label(Heading,HeadingX,Iron?Y+76:Y+80,53,Ivory,Iron?528:454);
    const float CX=X+311;
    const auto Badge=[&](float U,FName Item)
    {
        if(!Folio::Roundel(*this,Item,U,Y+151,54))
            FMark(*this,U,Y+151,46).Item(Item);
    };
    Badge(LeftX+28,You.Weapon());
    Badge(EdgeX-28,Foe.Creature.IsNone()?Foe.Weapon():Foe.Creature);
    const float L=LeftX+65,R=EdgeX-65;
    Label(T(TEXT("YOU"),TEXT("VOCÊ")),L,Y+136,16,Gold,139);
    Label(Weapon(You),L,Y+162,20,Ivory,141);
    End(T(TEXT("OPPONENT"),TEXT("OPONENTE")),R,Y+136,16,Gold,139);
    End(Trainer(),R,Y+162,20,Ivory,142);
    if(Drill)Mid(FString::Printf(TEXT("%d / 5"),Game.Passes),CX,Y+150,31,Prize,115);
    else if(!Free)Mid(FString::Printf(TEXT("%d    /    %d"),Game.Score[0],Game.Score[1]),CX,Y+150,35,Prize,115);
    Folio::Band(*this,LeftX,Y+199,EdgeX-LeftX,Folio::Foil,.9f);

    if(!Iron)Folio::Leaf(*this,X+17,Y+211,585,390);
    const int32 Attempts=Record.Landed+Record.Missed+Record.Deflected;
    const FString ScoreLine=T(TEXT("Time in combat"),TEXT("Tempo em combate"));
    Label(ScoreLine,LeftX+12,Y+247,22,Folio::Script,300);
    End(FString::Printf(TEXT("%d:%02d"),int32(Game.FightSeconds)/60,int32(Game.FightSeconds)%60),
        EdgeX-14,Y+247,27,Folio::Rubric,143);
    Rule(LeftX+12,Y+270,EdgeX-LeftX-26,Folio::Ruling);
    const auto Cell=[&](int32 Index,const FString& Name,const FString& Value,FTint Colour)
    {
        const float U=CX+(Index-1.5f)*133;
        if(Index)Line(U-66,Y+280,U-66,Y+342,Folio::Ruling);
        Mid(Name,U,Y+294,17.5f,Folio::Sepia,126);
        Mid(Value,U,Y+325,27,Colour,120);
    };
    Cell(0,T(TEXT("Hits"),TEXT("Acertos")),FString::Printf(TEXT("%d / %d"),Record.Landed,Attempts),Folio::Script);
    Cell(1,T(TEXT("Dealt"),TEXT("Dano causado")),FString::FromInt(FMath::RoundToInt(Record.Damage)),Folio::Verdigris);
    Cell(2,T(TEXT("Taken"),TEXT("Dano sofrido")),FString::FromInt(FMath::RoundToInt(Game.Record[1].Damage)),Folio::Rubric);
    Cell(3,T(TEXT("Parries"),TEXT("Aparadas")),FString::FromInt(Record.Parried),Folio::Script);
    Rule(LeftX+12,Y+352,EdgeX-LeftX-26,Folio::Ruling);

    FString Note,Advice;
    FName NoteItem=You.Weapon();
    if(Pause)
    {
        Note=Game.HasNext?T(TEXT("Changes apply to the next bout"),TEXT("Mudanças valem no próximo combate")):
            T(TEXT("Current equipment"),TEXT("Equipamento atual"));
        if(Polish&&Game.HasNext)
        {
            if(const auto* Next=Game.Items.Find(Game.NextBuild.Gear.FindRef("weapon"));Next&&Next->Id!=You.Weapon())
            {
                NoteItem=Next->Id;
                Note=T(TEXT("Next bout   ·   "),TEXT("Próximo combate   ·   "))+Next->Name(PT);
            }
        }
        Advice=WrongMode?(Game.UsingPad?T(TEXT("The Blue Knot   ·   View, then LB for Training. Pick Duel or Drill."),
            TEXT("O nó azul   ·   View e LB para Treino. Escolha Duelo ou Exercício.")):
            T(TEXT("The Blue Knot   ·   I, then 4 for Training. Pick Duel or Drill."),
            TEXT("O nó azul   ·   I e 4 para Treino. Escolha Duelo ou Exercício."))):
            Game.HasNext?T(TEXT("Resume with the gear, flask charges and health you had when you stopped."),
                TEXT("Retome com o equipamento, os frascos e a vida que tinha antes da pausa.")):
            T(TEXT("You can inspect other gear now. Your current weapon stays in hand until the next bout."),
                TEXT("Examine outros itens. Sua arma atual fica na mão até o próximo combate."));
    }
    else
    {
        Note=Won&&Game.WonCoins>0?T(TEXT("Purse   +"),TEXT("Recompensa   +"))+
            FString::FromInt(Game.WonCoins)+T(TEXT(" coins"),TEXT(" moedas")):
            Game.Profile.Mode=="drill"&&Game.Passes>=5?T(TEXT("Drill complete"),TEXT("Treino concluído")):
            T(TEXT("No coins earned"),TEXT("Nenhuma moeda recebida"));
        if(Won&&Game.Hunting())Note+=T(TEXT("    ·    Seals  "),TEXT("    ·    Selos  "))+
            FString::FromInt(Game.Seals.Num())+TEXT(" / ")+FString::FromInt(YardHunt::All().Num());
        Advice=Coaching();
    }
    if(Pause)FMark(*this,LeftX+32,Y+397,46).Item(NoteItem);
    else FMark(*this,LeftX+32,Y+397,43).Coin();
    Label(Note,LeftX+68,Y+396,24,Folio::Rubric,EdgeX-LeftX-78);
    if(Iron)Rule(LeftX+12,Y+436,EdgeX-LeftX-26,Folio::Ruling);
    Label(Pause?T(TEXT("WHEN YOU RETURN"),TEXT("AO VOLTAR")):T(TEXT("FIELD NOTES"),TEXT("ANOTAÇÕES")),
          LeftX+12,Y+465,18,Folio::Sepia,476);
    Folio::TextBlock(*this,Advice,LeftX+12,Y+485,EdgeX-LeftX-25,87,23,Folio::Script,0.f,false);

    const bool Pad=Game.UsingPad;
    if(Polish&&!Pad)
    {
        const auto Audio=Game.Sound?T(TEXT("M   Mute"),TEXT("M   Silenciar")):T(TEXT("M   Unmute"),TEXT("M   Ativar som"));
        Label(Audio+T(TEXT("       T   Toggle light"),TEXT("       T   Mudar luz")),LeftX+12,Y+584,18,Mist,EdgeX-LeftX-25);
    }
    const auto& Ring=Game.Menu?Game.Menu->Bout:FolioBout::FFocus{};
    const float A=Page.Start(),S=Page.Width;
    Label(Pause?T(TEXT("Continue"),TEXT("Continuar")):T(TEXT("After the bout"),TEXT("Após o combate")),
          A,Y+61,35,Ivory,S);
    Folio::Band(*this,A,Y+94,S,Brass);
    const FString Names[]={Pause?T(TEXT("Resume"),TEXT("Retomar")):T(TEXT("Training"),TEXT("Treino")),
        T(TEXT("New bout"),TEXT("Novo combate")),T(TEXT("Equipment"),TEXT("Equipamento")),
        T(TEXT("Talents"),TEXT("Talentos")),PT?TEXT("English"):TEXT("Português"),T(TEXT("City"),TEXT("Cidade"))};
    const TCHAR* Keys[]={Pad?TEXT("B"):TEXT("Esc"),Pad?TEXT("A"):TEXT("Enter"),Pad?TEXT("View"):TEXT("I"),
                         Pad?TEXT(""):TEXT("K"),Pad?TEXT(""):TEXT("P"),Pad?TEXT("L3"):TEXT("B")};
    for(int32 I=0;I<FolioBout::Count;++I)
    {
        const bool Active=I==(Polish?Ring.Current(Pause):Ring.Choice),Hot=I==Ring.Hover||Active;
        const float V=Page.Top(I);
        const auto C=Folio::Button(*this,A,V,S,Page.Height,Hot,true,Polish?Active:I==FolioBout::Return);
        const float At=V+Page.Height*.5f;
        if(Active)Folio::Pointer(*this,A-9,At,Folio::Foil,4);
        const FString Key=Active||(!Polish&&I==FolioBout::Again&&Ring.Choice==INDEX_NONE)?
            FString(Pad?TEXT("A"):TEXT("Enter")):I==FolioBout::Again?FString():FString(Keys[I]);
        Label(Names[I],A+17,At,22,C,S-(Key.IsEmpty()?35:105));
        if(!Key.IsEmpty())End(Key,A+S-17,At,18,C,78);
    }
    Mid(Pad?T(TEXT("D-pad    Choose     A    Confirm"),TEXT("Direcional    Escolher     A    Confirmar")):
        T(TEXT("Arrows    Choose     Enter    Confirm"),TEXT("Setas    Escolher     Enter    Confirmar")),
        A+S*.5f,Y+571,17,Mist,S);
}

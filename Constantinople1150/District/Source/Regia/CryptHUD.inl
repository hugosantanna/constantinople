// Expedition pages of DelveHUD. Painting and hit testing read one fixed-step
// view. Only the game can award a room, bank the satchel or change the route.
FString FDelvePanel::Location()const
{
    return FString::Printf(TEXT("%s %d  ·  %s %d/%d"),T(TEXT("Floor"),TEXT("Andar")),V.Room.Depth,
        T(TEXT("Room"),TEXT("Sala")),V.Room.Index+1,V.Room.Count);
}

void FDelvePanel::CryptSummary(float X,float Y,float Span)
{
    const bool Ready=V.Phase==EDelvePhase::Ready,Won=V.Phase==EDelvePhase::Won;
    if(Folio::On())
    {
        IllustratedHead(X,Y,Span);
        Label(Ready?T(TEXT("EXPEDITION"),TEXT("EXPEDIÇÃO")):Won?T(TEXT("RETURN"),TEXT("RETORNO")):
            T(TEXT("DEFEAT"),TEXT("DERROTA")),X+89,Y+31,18,Ready?Gold:Won?Up:Light,132);
        End(Location(),X+Span-22,Y+31,18,Ivory,Span-250);
        const FString Heading=Ready?CryptThreats::Title(V.Room,PT):Won?
            FString(T(TEXT("Stored at home"),TEXT("No baú de casa"))):FString(T(TEXT("You fell"),TEXT("Você caiu")));
        Label(Heading,X+88,Y+70,36,Ivory,Span-108);
        const bool Palace=V.Pack.PalaceSeed!=0;
        Label(Ready?T(TEXT("At risk"),TEXT("Em risco")):Won?T(TEXT("Stored"),TEXT("Guardado")):
            T(TEXT("Lost"),TEXT("Perdido")),X+24,Y+130,19,Won?Folio::Verdigris:Folio::Rubric,90);
        End(V.Pack.Carried.Empty()?FString(T(TEXT("Nothing"),TEXT("Nada"))):CryptLoot::Summary(V.Pack.Carried,PT),
            X+Span-24,Y+130,20,Folio::Script,Span-146);
        Rect(X+24,Y+149,Span-48,1,Folio::Ruling);
        if(Ready)
        {
            Folio::TextBlock(*this,Palace?
                T(TEXT("Clear the room. Take the stairs to the workshop to secure your finds."),
                  TEXT("Limpe a sala. Suba à oficina pela escada para guardar o saque.")):
                T(TEXT("Clear the room. The stairs store your loot at home. Ring the bell to go deeper."),
                  TEXT("Vença os inimigos. A escada guarda o saque em casa. O sino leva à próxima sala.")),
                X+24,Y+153,Span-48,56,20,Folio::Script);
            Label(T(TEXT("Death or quitting costs only your satchel."),TEXT("Ao morrer ou sair, perde só o que está na bolsa.")),
                X+24,Y+222,18.5f,Folio::Rubric,Span-48);
            Label(Pad?T(TEXT("D-pad down   ·   Map and next rooms"),TEXT("Direcional baixo   ·   Mapa e próximas salas")):
                T(TEXT("Tab   ·   Map and next rooms"),TEXT("Tab   ·   Mapa e próximas salas")),X+24,Y+251,19,Folio::Script,Span-48);
        }
        else
        {
            const auto Figure=[&](int32 I,const TCHAR* Key,const FString& Value)
            {
                const float Cell=(Span-38)/3,At=X+19+Cell*(I+.5f);
                Mid(Key,At,Y+170,17,Folio::Sepia,Cell-8);
                Mid(Value,At,Y+198,24,Folio::Script,Cell-8);
            };
            Figure(0,T(TEXT("Time"),TEXT("Tempo")),Time());
            Figure(1,T(TEXT("Kills"),TEXT("Abates")),FString::FromInt(V.Kills));
            const int32 Finds=CryptLoot::DropCount(V.Pack);
            Figure(2,Finds?T(TEXT("Weapons"),TEXT("Armas")):T(TEXT("Damage"),TEXT("Dano")),
                Finds?(Finds==1?CryptLoot::WeaponSummary(V.Pack,PT):FString::FromInt(Finds)):Amount(V.Damage));
            Rect(X+24,Y+220,Span-48,1,Folio::Ruling);
            const TCHAR* Next=!Won?T(TEXT("Your gear and home chest are safe."),TEXT("Seu equipamento e o baú de casa estão a salvo.")):
                Palace?(Pad?T(TEXT("Workshop to chest   ·   RB + D-pad up"),TEXT("Da oficina ao baú   ·   RB + Direcional cima")):
                    T(TEXT("At the workshop, press J to reach your chest."),TEXT("Na oficina, aperte J para visitar o baú."))):
                T(TEXT("Improve your weapons at the chest upstairs."),TEXT("Melhore as armas no baú no andar de cima."));
            Mid(Next,X+.5f*Span,Y+246,19,Folio::Sepia,Span-46);
        }
        return;
    }
    const FTint Accent=Ready?Gold:Won?Up:Down;
    Plate(X,Y,Span,278,Brass,Back,15,1.6f);
    Bell(*this,X+49,Y+53,65);
    Label(Ready?T(TEXT("EXPEDITION"),TEXT("EXPEDIÇÃO")):
        Won?T(TEXT("RETURN"),TEXT("RETORNO")):T(TEXT("DEFEAT"),TEXT("DERROTA")),
        X+92,Y+30,18,Accent,128);
    End(Location(),X+Span-25,Y+30,18,Mist,Span-253);
    const FString Heading=Ready?CryptThreats::Title(V.Room,PT):Won?
        FString(T(TEXT("Stored at home"),TEXT("No baú de casa"))):
        FString(T(TEXT("You fell"),TEXT("Você caiu")));
    Label(Heading,X+90,Y+67,36,Ivory,Span-111);
    FlowerRule(X+23,Y+102,Span-46);
    Label(Ready?T(TEXT("Satchel"),TEXT("Bolsa")):Won?T(TEXT("Stored"),TEXT("Guardado")):
        T(TEXT("Lost"),TEXT("Perdido")),X+25,Y+132,20,Accent,80);
    End(V.Pack.Carried.Empty()?FString(T(TEXT("Nothing"),TEXT("Nada"))):CryptLoot::Summary(V.Pack.Carried,PT),
        X+Span-25,Y+132,21,Ivory,Span-138);
    if(Ready)
    {
        Paragraph(T(TEXT("Defeat every foe, then take the stairs to store your finds at home."),
            TEXT("Vença os inimigos e suba a escada para guardar os achados no baú de casa.")),
            X+25,Y+164,Span-50,21,Ivory,2);
        Label(T(TEXT("Die or quit and you lose only your satchel."),
            TEXT("Se morrer ou sair, perde só o que está na bolsa.")),X+25,Y+226,20,Down,Span-50);
        Label(Pad?T(TEXT("D-pad down   ·   Map and next rooms"),TEXT("Direcional baixo   ·   Mapa e próximas salas")):
            T(TEXT("Tab   ·   Map and next rooms"),TEXT("Tab   ·   Mapa e próximas salas")),X+25,Y+251,19,Gold,Span-50);
        return;
    }
    const auto Stat=[&](int32 I,const TCHAR* Key,const FString& Value)
    {
        const float Cell=(Span-38)/3,At=X+19+Cell*(I+.5f);
        Mid(Key,At,Y+170,17,Mist,Cell-8);
        Mid(Value,At,Y+197,25,Ivory,Cell-8);
    };
    Stat(0,T(TEXT("Time"),TEXT("Tempo")),Time());
    Stat(1,T(TEXT("Kills"),TEXT("Abates")),FString::FromInt(V.Kills));
    const int32 Finds=CryptLoot::DropCount(V.Pack);
    if(Finds)
        Stat(2,T(TEXT("Weapons"),TEXT("Armas")),Finds==1?CryptLoot::WeaponSummary(V.Pack,PT):FString::FromInt(Finds));
    else Stat(2,T(TEXT("Damage"),TEXT("Dano")),Amount(V.Damage));
    Rule(X+23,Y+221,Span-46);
    Mid(V.Pack.PalaceSeed?(Pad?
        T(TEXT("Workshop to chest   ·   Hold RB + D-pad up"),TEXT("Oficina ao baú   ·   Segure RB + Direcional cima")):
        T(TEXT("At the workshop press J to visit your chest."),TEXT("Na oficina, aperte J para visitar o baú."))):
        Won?T(TEXT("Improve your weapons at the chest upstairs."),
        TEXT("Melhore as armas no baú no andar de cima.")):
        T(TEXT("Your gear and home chest are safe."),TEXT("Seu equipamento e o baú de casa estão a salvo.")),
        X+Span*.5f,Y+248,20,Mist,Span-42);
}

void FDelvePanel::CryptStatus()
{
    // Keep the centre free for the boss bar and the urgent attack warning.
    // These heights match the compact and detailed lanes in DelveMarks.
    const float X=W-354,Y=V.Compact?17.f:18.f,Height=V.Compact?73.f:90.f;
    const float A=X+13,B=W-31,Row=Y+Height*.5f,Step=V.Compact?22.f:27.f;
    const bool Choosing=V.Phase==EDelvePhase::Offer;
    if(Folio::On())EdgeWash(X,Y,336,Height+WeaponSpace(),Choosing?Gold:Brass,true);
    else Plate(X,Y,336,Height+WeaponSpace(),Choosing?Brass:Edge,Back,11);
    Label(Location(),A,Row-Step,V.Compact?18:20,Ivory,205);
    const int32 Finds=CryptLoot::DropCount(V.Pack);
    if(Finds)
    {
        const float PrizeY=Y+Height;
        Line(A,PrizeY,B,PrizeY,Edge);
        Label(T(TEXT("Weapons"),TEXT("Armas")),A,PrizeY+16,18,Mist,83);
        End(Finds==1?CryptLoot::WeaponSummary(V.Pack,PT):FString::FromInt(Finds),B,PrizeY+16,19,Gold,213);
    }
    if(Choosing)
    {
        FMark(*this,B-39,Row-Step,25).Flask("red");
        End(FString::FromInt(V.Flasks),B,Row-Step,20,V.Flasks?Ivory:Down,23);
        Label(T(TEXT("Satchel at risk"),TEXT("Bolsa em risco")),A,Row,18,Gold,148);
        End(Pad?T(TEXT("D-pad down · Map"),TEXT("Dir. baixo · Mapa")):T(TEXT("Tab · Map"),TEXT("Tab · Mapa")),
            B,Row,18,Ivory,B-A-154);
        Label(CryptLoot::Summary(V.Pack.Carried,PT),A,Row+Step,19,Ivory,B-A);
        return;
    }
    const TCHAR* Kind=V.Room.Treasure?T(TEXT("Treasure"),TEXT("Tesouro")):
        V.Room.Boss?T(TEXT("Boss"),TEXT("Chefe")):T(TEXT("Expedition"),TEXT("Expedição"));
    End(Kind,B,Row-Step,17,V.Room.Treasure?Light:Gold,97);
    Label(T(TEXT("Satchel"),TEXT("Bolsa")),A,Row,17,Mist,52);
    End(V.Pack.Carried.Empty()?FString(T(TEXT("Empty"),TEXT("Vazia"))):CryptLoot::Summary(V.Pack.Carried,PT),
        B,Row,18,Gold,B-A-60);
    Label(TEXT("Combo"),A,Row+Step,17,Mist,55);
    End(FString::FromInt(V.Combo),A+92,Row+Step,19,Light,34);
    const float Life=Ratio(V.ComboTime,2.4f);
    Bar(A+101,Row+Step-2,59,4,Life,Life<.3f?Down:Honey);
    Label(T(TEXT("Damage"),TEXT("Dano")),A+175,Row+Step,17,Mist,62);
    End(Amount(V.Damage),B,Row+Step,19,Ivory,67);
}

// Repeat the three silhouettes over their actual room positions and in
// the matching destination cards. The bell is shared with practice.
void StationSign(FPaint& P,int32 Station,float X,float Y,float Size)
{
    if(Station==2){Bell(P,X,Y,Size);return;}
    FMark M(P,X,Y,Size);
    if(Station==1)
    {
        for(int32 I=0;I<3;++I)
        {
            const float U=13+I*23,V=24+I*20;
            M.Q(U,V,U+26,V,U+26,V+14,U,V+14,Azure,Slate);
            M.L(U-2,V,U+27,V,Ivory,4);
        }
        return;
    }
    const FTint Plum=PanelTint(0xb58acc,Azure);
    M.Q(13,45,87,45,87,79,13,79,Plum,Brass);
    M.Q(13,45,24,22,76,22,87,45,Gold,Plum);
    M.L(13,46,87,46,Ink,6);
    for(int32 I:{26,74})M.L(I,24,I,77,Gold,5);
    M.Jewel(50,50,12,Light);
    M.Jewel(50,50,5,Ink);
}

void FDelvePanel::CryptOffer()
{
    const float Centre=W*.5f,At=HeadingTop(V.Compact,Narrow,WeaponSpace());
    const float Height=V.Compact?48.f:78.f;
    Caption(Centre-207,At,414,Height,Brass,Back,11);
    Mid(V.Room.Boss?T(TEXT("Floor cleared  ·  +1 flask if you descend"),
            TEXT("Andar concluído  ·  +1 frasco ao descer")):
            T(TEXT("Room cleared"),TEXT("Sala concluída")),
        Centre,At+Height*.27f,V.Compact?19:23,Gold,387);
    Mid(FString::Printf(TEXT("%s  ·  %s"),T(TEXT("Found"),TEXT("Achados")),*CryptLoot::Summary(V.Found,PT)),
        Centre,At+Height*.73f,V.Compact?18:21,Ivory,387);

    float TopEdge=NoticeTop(V.Compact,Narrow,WeaponSpace());
    const auto Notice=[&](const FString& Text,FTint Tone)
    {
        Plate(Centre-337,TopEdge,674,38,Tone,Back,7);
        Mid(Text,Centre,TopEdge+19,20,Tone,650);
        TopEdge+=NoticeStep;
    };
    if(V.Pack.LastWeapon!=INDEX_NONE)
        Notice(FString::Printf(TEXT("%s   ·   %s   ·   %s"),T(TEXT("Weapon found"),TEXT("Arma encontrada")),
            *CryptLoot::Label(V.Pack.LastWeapon,PT),T(TEXT("Take the stairs to keep it"),TEXT("Suba a escada para guardar"))),Gold);
    if(V.SaveFailed)
        Notice(T(TEXT("Could not save. Your finds are still at risk. Retry at the stairs."),
            TEXT("Falha ao salvar. Os achados ainda estão em risco. Tente de novo na escada.")),Down);
    if(!V.Notice.IsEmpty())Notice(V.Notice,Light);

    float LastX=-20;
    for(const int32 Id:{1,3,2})
    {
        const bool Stairs=Id==1,Coffer=Id==3,Near=V.Near==Id;
        const auto Card=L.Route(Id);
        const float X=Card.X,Y=Card.Y,Span=Card.Wide;
        const FVector Goal=V.Centre+CryptLayout::Station(Id);
        const FVector Point=Surface.Project(Goal+FVector(0,0,222),true);
        if(Point.Z>0.)
        {
            // The exits can be past the far edge at close zoom. Keep all
            // three in physical order, leaving space for the next badge.
            const float U=float(Point.X)/Scale,D=float(Point.Y)/Scale;
            const float A=FMath::Clamp(U,LastX+54,W-34-(Stairs?108:Coffer?54:0));
            const float B=FMath::Clamp(D,TopEdge+34,Y-34);
            const FTint Outline=Near?Light:Stairs?Azure:Gold;
            Disk(A,B,22,Back,Ink);
            Arc(A,B,22,0,360,Outline,Near?2.8f:1.2f);
            StationSign(*this,Id,A,B,38);
            const FPoint Delta(U-A,D-B);
            const FPoint Dir=Delta.SizeSquared()>16.?Delta.GetSafeNormal():FPoint(0,1);
            const FPoint Base=FPoint(A,B)+Dir*23.,Wing=FPoint(-Dir.Y,Dir.X)*5.;
            Tri(Base+Wing,Base+Dir*8.,Base-Wing,Outline);
            LastX=A;
        }
        if(Folio::On())
        {
            Gradient(X,Y,Span,Card.Tall,Near?Folio::Lapis:Folio::Indigo,Fade(Folio::Indigo,.94f));
            const auto Trim=Near?Gold:Stairs?Azure:Coffer?Rose:Up;
            Rect(X,Y,Span,Near?4:2,Trim);
            if(Near)Folio::Border(*this,X,Y,Span,Card.Tall,Trim,2);
            else if(!Folio::Iron())Diamond(Card.CX(),Y,5,Trim);
        }
        else Plate(X,Y,Span,Card.Tall,Near?Gold:Edge,Back,Card.Corner,Near?2.4f:1.f);
        const float TitleY=Y+(Narrow?28:20);
        StationSign(*this,Id,X+28,TitleY,38);
        Label(Stairs?T(TEXT("Stairs"),TEXT("Escada")):Coffer?T(TEXT("Coffer"),TEXT("Cofre")):
            T(TEXT("Bell"),TEXT("Sino")),X+54,TitleY,24,Near?Light:Ivory,Span-124);
        if(!Near)
        {
            const int32 Metres=FMath::CeilToInt(float(FVector::Dist2D(Goal,Hero.Feet)*.01));
            End(FString::Printf(TEXT("%d m"),Metres),X+Span-15,TitleY,18,Mist,49);
        }
        else Diamond(X+Span-24,TitleY,6,Gold,1.4f);
        const TCHAR* Destination=V.Room.Boss?T(TEXT("Next floor"),TEXT("Próximo andar")):
            T(TEXT("Next room"),TEXT("Próxima sala"));
        // Keep the price of leaving and both possible prizes visible at
        // the same time. The map uses the identical forecast before a clear.
        FString Action,Effect,Reward;
        if(Stairs)
        {
            Action=V.Pack.PalaceSeed?T(TEXT("To workshop"),TEXT("À oficina")):
                T(TEXT("Return home"),TEXT("Voltar para casa"));
            Effect=T(TEXT("Store all finds in your chest"),TEXT("Guardar todo o saque no baú"));
            Reward=CryptLoot::Summary(V.Pack.Carried,PT);
        }
        else
        {
            const auto Choice=FCryptChoice::Preview(V.Pack,V.Room,true,Coffer);
            Action=CryptThreats::Title(Choice.Room,PT);
            if(Choice.Weapon!=INDEX_NONE)
                Action+=TEXT("  ·  + ")+CryptLoot::Label(Choice.Weapon,PT);
            if(Coffer)Effect=T(TEXT("Tougher foes  ·  No healing"),TEXT("Luta difícil  ·  Sem cura"));
            else Effect=FCryptChoice::Rest(Hero.HP,Hero.Stats.HP,PT);
            Reward=CryptLoot::Summary(Choice.Reward,PT);
        }
        Mid(Action,Card.CX(),Y+(Narrow?59:46),20,Ivory,Span-24);
        Mid(Effect,Card.CX(),Y+(Narrow?85:69),18,Coffer?Down:Up,Span-24);
        Mid(Reward,Card.CX(),Y+(Narrow?111:92),18,Gold,Span-24);
        if(Near)
        {
            const TCHAR* Use=Stairs?(V.SaveFailed?T(TEXT("Retry"),TEXT("Tentar de novo")):
                T(TEXT("Store loot"),TEXT("Guardar saque"))):
                Coffer?Destination:T(TEXT("Ring the bell"),TEXT("Tocar o sino"));
            const auto& Go=L.Buttons[FLayout::Go];
            const bool On=Hot(FLayout::Go);
            if(Folio::Iron())Folio::Button(*this,Go.X,Go.Y,Go.Wide,Go.Tall,On,true,true);
            else if(Folio::On())Plate(Go.X,Go.Y,Go.Wide,Go.Tall,On?Light:Gold,On?Folio::Wax:Folio::Rubric,Go.Corner);
            else Cut(Go.X,Go.Y,Go.Wide,Go.Tall,On?Ivory:Light,On?Gold:Honey,Go.Corner);
            Mid(FString::Printf(TEXT("%s   ·   %s"),Pad?TEXT("Y"):TEXT("F"),Use),
                Go.CX(),Go.CY(),20,Folio::On()?Ivory:Ink,Go.Wide-20);
        }
        else Mid(T(TEXT("Move closer"),TEXT("Aproxime-se")),Card.CX(),Y+Card.Tall-25,18,Mist,Span-20);
    }
}

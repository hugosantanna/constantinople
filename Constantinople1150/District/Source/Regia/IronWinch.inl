    void IronHeading()
    {
        Folio::Shade(*this,.38f);
        Folio::Stone(*this,16,15,W-32,714,.976f);
        Rect(16,15,W-32,1,Folio::Ruling);
        Label(FString::Printf(TEXT("%s    /    %s %u"),T(TEXT("DAPHNE"),TEXT("DAFNE")),
                T(TEXT("Seed"),TEXT("Semente")),S.Seed),49,51,17,Smoke,W-354);
        Label(Solved?T(TEXT("Choose a route"),TEXT("Escolha uma rota")):
            T(TEXT("Balance the winch"),TEXT("Equilibre o guincho")),47,88,40,Ivory,W-354);
        const int32 Total=S.Total();
        Mid(T(TEXT("Raised"),TEXT("Erguido")),W-228,56,18,Mist,114);
        Mid(FString::FromInt(Total),W-228,91,36,Solved?Up:Total>S.Goal?Down:Ivory,104);
        Rect(W-165,51,1,54,Folio::Ruling);
        Mid(T(TEXT("Target"),TEXT("Meta")),W-103,56,18,Gold,100);
        Mid(FString::FromInt(S.Goal),W-103,91,36,Light,98);
        Rect(48,126,W-96,1,Folio::Ruling);
        Label(Solved?T(TEXT("Balanced. Select a route, then confirm it."),
                TEXT("Em equilíbrio. Selecione uma rota e confirme.")):
            T(TEXT("Raise the weights that add up to the target."),TEXT("Erga os pesos até que a soma atinja a meta.")),
            49,155,21.5f,Mist,W-98);
    }

    void IronGate(int32 I)
    {
        const auto B=Board.Route(I);
        const bool Selected=I==S.Selected,Hot=I==Hover,Risk=I==1;
        const int32 Room=S.Route(I);
        const auto Route=FCryptChoice::PalaceEntrance(S.Seed,Risk);
        const float X=B.X+23,Span=B.W-46;
        Cut(B.X,B.Y,B.W,B.H,Hot?Light:Selected?Pigment(0xb05345):Edge,Hot?Gold:Edge,B.Corner);
        Cut(B.X+1.5f,B.Y+1.5f,B.W-3,B.H-3,Selected?Pigment(0x35201e):Folio::Lapis,Ink,B.Corner-1);
        if(Selected)Rect(B.X+2,B.Y+2,B.W-4,3,Folio::Wax);
        Label(Risk?T(TEXT("SOUTH"),TEXT("SUL")):T(TEXT("WEST"),TEXT("OESTE")),X,216,17,Gold,Span*.43f);
        if(Selected)End(T(TEXT("SELECTED"),TEXT("SELECIONADA")),X+Span,216,17,Ivory,Span*.56f);
        Label(RouteName(Room,PT),X,254,32,Ivory,Span);
        // The motif identifies the actual door landmark. The choice below
        // continues to be deliberate even if the pointer crosses its peer.
        FEmblem Mark(*this,X+45,333,95);
        if(Room==DaphneWinch::Watchers)Mark.Watchers(S.Cue(I)==1);
        else if(Room==DaphneWinch::Rack)Mark.Rack(S.Cue(I)==1);
        else Mark.Coffer(S.Cue(I)==1);
        Folio::TextBlock(*this,Landmark(S,I,PT),X+106,283,Span-106,100,21.5f,Ivory);
        Rect(X,394,Span,1,Folio::Ruling);
        Label(T(TEXT("Encounter"),TEXT("Encontro")),X,421,18,Mist,Span*.56f);
        End(Risk?T(TEXT("3 foes"),TEXT("3 inimigos")):T(TEXT("1 foe"),TEXT("1 inimigo")),
            X+Span,421,19,Risk?Down:Ivory,Span*.4f);
        Label(CryptThreats::Title(Route.Room,PT),X,453,23,Risk?Down:Ivory,Span);
        Rect(X,480,Span,1,Folio::Ruling);
        Label(T(TEXT("Loot on victory"),TEXT("Saque ao vencer")),X,506,18,Mist,Span);
        Label(CryptLoot::Summary(Route.Reward,PT),X,537,21,Gold,Span);
    }

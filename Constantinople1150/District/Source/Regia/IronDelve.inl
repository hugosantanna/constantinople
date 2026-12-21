    // Keep full kit names on the loadout. A compact, distinct name per
    // weapon leaves room for the combo meter and the attack binding.
    FString RailWeapon()const
    {
        const auto Id=Weapon->Id;
        if(Id=="sword")return T(TEXT("Sword"),TEXT("Espada"));
        if(Id=="axe")return T(TEXT("Axe"),TEXT("Machado"));
        if(Id=="longsword")return T(TEXT("Longsword"),TEXT("Espadão"));
        if(Id=="mace")return T(TEXT("Mace"),TEXT("Maça"));
        if(Id=="staff")return T(TEXT("Staff"),TEXT("Bastão"));
        if(Id=="spear")return T(TEXT("Spear"),TEXT("Lança"));
        if(Id=="bow")return T(TEXT("Bow"),TEXT("Arco"));
        if(Id=="longbow")return T(TEXT("Longbow"),TEXT("Arco longo"));
        if(Id=="emberblade")return T(TEXT("Ember"),TEXT("Brasa"));
        if(Id=="froststaff")return T(TEXT("Rime"),TEXT("Geada"));
        return Name(*Weapon);
    }

    void ExpeditionBar()
    {
        const auto Rail=FIronRail(W,H,V.Compact);
        const float MidX=Rail.Mid;
        const float BaseY=Rail.Y,CentreY=BaseY+Rail.Tall*.5f;
        const float MarginX=2.5f*Rail.Step;
        const bool Compact=V.Compact;
        Gradient(0,BaseY-51,W,H-BaseY+51,Fade(Ink,0),Fade(Ink,.71f));

        // A weapon click remains a world-space attack. It has a plain
        // ground and a combo counter, unlike the four actionable controls.
        const auto Arm=Rail.Slot(0);
        const bool Ready=FDelveSequence::Steps(Hero)==2;
        const auto Return=Ratio(Hero.CounterTime,FDelveParry::Counter);
        const auto Cue=Return>0?Up:Ready?Light:Gold;
        const auto Tap=Pad?TEXT("RT"):T(TEXT("LMB"),TEXT("Esq."));
        Rect(Arm.X,Arm.Y,Arm.Wide,Arm.Tall,Fade(Ink,.78f));
        Mid(Ready?FString(Tap)+T(TEXT("  Finish"),TEXT("  Final")):FString(Tap),Arm.CX(),Arm.Y+13,16,Cue,Arm.Wide-5);
        if(Weapon)
        {
            FMark(*this,Arm.CX(),BaseY+41,Compact?42:47).Item(Weapon->Id);
            if(!Compact)Mid(RailWeapon(),Arm.CX(),BaseY+76,17.5f,Ivory,Arm.Wide-5);
        }
        Sequence(Arm.X+8,BaseY+41,Arm.Wide-18,true);
        if(Return>0)Bar(Arm.X+4,Arm.Y+Arm.Tall-5,Arm.Wide-8,3,Return,Up);

        for(int32 I=0;I<3;++I)
        {
            const int32 Index=FLayout::FirstSpell+I;
            const auto& B=L.Buttons[Index];
            Chip(Index,true);
            Spell(I,B.X,B.Y,B.Wide,false,Compact);
        }
        const auto& B=L.Buttons[FLayout::Flask];
        Chip(FLayout::Flask,true);
        Label(Pad?TEXT("X"):TEXT("R"),B.X+8,B.Y+15,18,Gold,21);
        End(FString::FromInt(V.Flasks),B.X+B.Wide-9,B.Y+15,19,V.Flasks?Ivory:Down,28);
        FMark(*this,B.CX(),B.Y+40,40).Flask("red");
        if(V.Flask>0&&V.Flasks)
        {
            Disk(B.CX(),B.Y+40,20,Fade(Ink,.9f),Fade(Ink,.62f));
            Mid(Amount(V.Flask),B.CX(),B.Y+40,18,Light,B.Wide-11);
            Bar(B.X+6,B.Y+B.Tall-6,B.Wide-12,3,1.f-Ratio(V.Flask,V.FlaskMax),Rose);
        }
        if(!V.Flasks)Line(B.CX()-14,B.Y+55,B.CX()+14,B.Y+25,Down,2);
        if(!Compact)Mid(T(TEXT("Heal"),TEXT("Cura")),B.CX(),B.Y+76,17.5f,V.Flasks?Ivory:Down,B.Wide-7);

        IronHUD::Stamina(*this,MidX-MarginX+2,BaseY-10,MarginX*2-4,Hero.Stamina,Hero.Stats.Stamina);
        IronHUD::Basin(*this,MidX-Rail.Reach,CentreY,Rail.Radius*2,Hero.HP,Hero.Stats.HP,false,
            Compact?TEXT(""):T(TEXT("Health"),TEXT("Vida")));
        IronHUD::Basin(*this,MidX+Rail.Reach,CentreY,Rail.Radius*2,Hero.Mana,Hero.Stats.Mana,true,
            Compact?TEXT(""):TEXT("Mana"));
        const float EndX=W-14;
        if(!Compact)
        {
            const auto Energy=FString(T(TEXT("Stamina   "),TEXT("Vigor   ")))+Amount(Hero.Stamina)+
                TEXT(" / ")+Amount(Hero.Stats.Stamina);
            Mid(Energy,MidX,H-15,16.5f,Mist,320);
        }
        Button(FLayout::Help,HelpKey(),17);
        End(Pad?T(TEXT("Menu   Pause"),TEXT("Menu   Pausa")):T(TEXT("Esc   Pause"),TEXT("Esc   Pausa")),
            EndX,CentreY-16,17,Mist,Rail.Room-2);
    }

    void TechniqueStrip(const TCHAR* TechniqueName,const TCHAR* GuardName,const TCHAR* RollName,
        bool Primed,FTint PrimeColor,bool Parry,FTint ParryColor,bool Aiming,float LoadFraction)
    {
        const FIronRail Rail(W,H,V.Compact);
        const auto X=14.f,Pitch=V.Compact?24.f:31.f;
        const auto At=Rail.Y+Rail.Tall*.5f;
        const float Binding=FMath::Clamp(Rail.Room*.36f,45.f,61.f);
        Rect(X-6,At-1.5f*Pitch,Rail.Room+8,Pitch*3,Fade(Ink,.64f));
        const auto Hint=[&](int32 Row,const TCHAR* Key,const TCHAR* Title,FTint Colour)
        {
            const float Y=At+Row*Pitch;
            const float KeySpan=FMath::Min(Binding,FMath::Max(21.f,Measure(Key,17)+6.f));
            Label(Key,X,Y,17,Gold,KeySpan-5);
            Label(Title,X+KeySpan,Y,18,Colour,Rail.Room-KeySpan);
        };
        Hint(-1,Pad?TEXT("RB"):T(TEXT("RMB"),TEXT("Dir.")),TechniqueName,Primed?PrimeColor:Hero.Reload?Mist:Ivory);
        Hint(0,Pad?TEXT("LT"):TEXT("Q"),GuardName,Parry?ParryColor:Ivory);
        Hint(1,Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")),RollName,V.CanRecover?Gold:V.Evade>0?Mist:Ivory);
        if(Hero.Reload||Aiming)Bar(X,At-Pitch+10,Rail.Room,2.5f,Aiming?Hero.Draw:LoadFraction,Aiming?PrimeColor:Up);
        if(V.Evade>0)Bar(X,At+Pitch+10,Rail.Room,2.5f,1.f-Ratio(V.Evade,V.EvadeMax),Up);
    }

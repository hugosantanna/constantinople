// Member functions of RegiaYardUI::FPanel. The Wardrobe uses the live
// fighter and existing object marks. No inventory art or figures are baked.
    void Inlay(float X,float Y,float Width,float Height,bool Hot=false)
    {
        // A single tapered ray, taken from the Warden's shield. The solid
        // edge identifies the selection even if the tint is lost.
        const auto C=Hot?Ivory:Gold;
        Gradient(X,Y,Width,Height,Fade(C,Hot?.22f:.16f),Fade(C,0),true);
        const float MidY=Y+Height*.5f;
        Tri({X-1,Y+1},{X+4,MidY},{X-1,Y+Height-1},C);
        Tri({X-1,MidY-9},{X+10,MidY},{X-1,MidY+9},C);
    }

    void FitKey(float X,float Y,const FString& Key,FTint Hue=Ivory)
    {
        const float Span=FMath::Max(25.f,Measure(Key,17.f)+12.f);
        Rect(X-.5f*Span,Y-12,Span,24,Fade(Hue,.115f));
        Mid(Key,X,Y,17.5f,Hue,Span-6);
    }

    void FitLink(float X,float Y,float Size,const FString& Title,const FString& Key,
        FTarget T,bool Mark=false,bool Disabled=false,float TypeSize=20.f)
    {
        const bool Hot=!Disabled&&Target(X,Y-20,Size,40,T);
        const float Cap=Key.IsEmpty()?0:FMath::Max(25.f,Measure(Key,17.f)+12.f);
        const auto Colour=Disabled?Fade(Mist,.58f):Hot?Light:Mark?Gold:Mist;
        if(Cap>0)FitKey(X+Cap*.5f,Y,Key,Colour);
        const float Offset=Cap>0?Cap+9:0;
        Label(Title,X+Offset,Y,TypeSize,Colour,Size-Offset-2);
        if(Hot)Rect(X+Offset,Y+16,FMath::Min(Measure(Title,TypeSize),Size-Offset),1.6f,Light);
    }

    void FitHeader(float M,bool Small)
    {
        const float Y=42;
        const bool Back=Menu.ShowClasses||Menu.Inspecting||Menu.Market||!Menu.Confirm.Op.IsNone()||!Menu.ReturnShield.IsNone();
        const FString Close=Back?YARD("Back","Voltar"):MidBout()?YARD("Pause","Pausa"):
            Game.HasKept?YARD("Result","Resultado"):YARD("Close","Fechar");
        FitLink(M,Y,119,Close,Menu.Controller?TEXT("B"):TEXT("Esc"),{"close",NAME_None});
        const float X=Small?M+125:Half-FMath::Min(W*.247f,383.f);
        const float EndX=Small?W-M-191:W-X;
        const float Step=(EndX-X)/4;
        const FName Tabs[]={"gear","spells","talents","train"};
        const TCHAR* Texts[]={YARD("Equipment","Equipamento"),YARD("Spells","Feitiços"),
            YARD("Talents","Talentos"),YARD("Training","Treino")};
        for(int32 J=0;J<4;++J)
        {
            const bool Active=Menu.Tab==Tabs[J];
            const float A=X+Step*J;
            const bool Hot=Target(A,Y-24,Step,50,{"tab",Tabs[J]});
            const float TextSize=Small?20.f:23.f;
            const bool Cue=!Menu.Controller||J==0||J==3;
            const float Offset=Cue?30.f:0.f;
            const float Room=Step-Offset-12;
            const float Span=FMath::Min(Measure(Texts[J],TextSize),Room);
            const float U=A+.5f*(Step-Span-Offset);
            if(Cue)FitKey(U+10,Y,Menu.Controller?FString(J==0?TEXT("LB"):TEXT("RB")):Number(J+1),Active?Gold:Smoke);
            Label(Texts[J],U+Offset,Y,TextSize,Active||Hot?Ivory:Smoke,Room);
            if(Active||Hot)
            {
                Rect(U+Offset,Y+22,Span,Active?2.f:1.f,Active?Gold:Ivory);
            }
            if(J==2&&Profile.Points>0&&Step>145)Label(TEXT("+")+Number(Profile.Points),U+Offset+Span+5,Y-8,16,Gold,26);
        }
        const FTarget Leave{"leave",NAME_None};
        const float EdgeX=W-M;
        FitLink(EdgeX-167,Y,56,Portuguese?TEXT("EN"):TEXT("PT"),TEXT(""),{"lang",NAME_None});
        const bool Leaving=Menu.Confirm==Leave;
        const bool Hot=Target(EdgeX-108,Y-21,108,42,Leave);
        End(Leaving?YARD("Leave?","Sair?"):YARD("City","Cidade"),EdgeX,Y,20,
            Leaving?Down:Hot?Ivory:Mist,106);
        if(Hot)Rect(EdgeX-48,Y+16,48,1,Light);
    }

    void FitBackground(const Wardrobe::FLayout& A)
    {
        const float PX=FMath::Max(0.f,Left/Scale),PY=FMath::Max(0.f,Top/Scale);
        const float Wide=W+2*PX,Tall=A.Height+2*PY;
        const auto Clear=Fade(Ink,0);
        const auto Dark=Fade(Ink,.985f);
        Rect(-PX,-PY,Wide,Tall,Fade(Ink,.075f));
        Gradient(-PX,-PY,Wide,PY+145,Ink,Clear);
        const float MarginX=A.Margin(),LeftEnd=MarginX+A.LeftWidth();
        Rect(-PX,-PY,PX+MarginX,Tall,Dark);
        Gradient(MarginX,-PY,A.LeftWidth(),Tall,Dark,Fade(Ink,.83f),true);
        Gradient(LeftEnd,-PY,FMath::Min(.16f*W,230.f),Tall,Fade(Ink,.83f),Clear,true);
        if(!A.Stacked)
        {
            const float EndX=W-MarginX,Span=FitDetailWidth();
            Rect(EndX,-PY,PX+MarginX,Tall,Dark);
            Gradient(EndX-Span,-PY,Span,Tall,Fade(Ink,.87f),Dark,true);
            Gradient(EndX-Span-.117f*W,-PY,.117f*W,Tall,Clear,Fade(Ink,.87f),true);
        }
        else
        {
            Gradient(W-65,-PY,65+PX,Tall,Clear,Fade(Ink,.8f),true);
            Gradient(-PX,A.Divider()-82,Wide,82,Clear,Dark);
            Rect(-PX,A.Divider(),Wide,A.Height+PY-A.Divider(),Dark);
        }
        Gradient(-PX,A.Foot()-97,Wide,97,Clear,Fade(Ink,.90f));
        Gradient(-PX,A.Foot(),Wide,A.Height+PY-A.Foot(),Fade(Ink,.90f),Ink);
        Rect(MarginX,A.Foot(),W-2*MarginX,1,Fade(Ivory,.27f));
    }

    float FitDetailWidth()const{return FMath::Clamp(W*.257f,325.f,446.f);}

    void WornList(const Wardrobe::FLayout& A)
    {
        const float X=A.Margin(),Width=A.LeftWidth(),EdgeX=X+Width;
        const float Head=A.Stacked?112:129;
        const bool Hot=Target(X,Head-29,Width,56,{"tab","train",2});
        Label(Class(Profile.Build),X,Head,A.Stacked?35.f:41.f,Ivory,Width*.61f);
        End(YARD("Change class","Mudar classe"),EdgeX,Head+5,18.5f,Hot?Gold:Smoke,Width*.38f);
        if(Hot)Rect(EdgeX-Width*.32f,Head+19,Width*.32f,1,Gold);
        const auto Parts=FYardMenu::Fittings();
        const float Start=Head+(A.Stacked?37.f:48.f);
        const float Pitch=(A.Divider()-Start-(A.Stacked?52.f:66.f))/Parts.Num();
        const auto* Trial=Game.Items.Find(Menu.Selected);
        const auto Part=Trial?Trial->Slot:Menu.Socket;
        const bool Stow=Trial&&Trying&&Trial->Hands==2&&!Profile.Gear.FindRef("shield").IsNone();
        for(int32 I=0;I<Parts.Num();++I)
        {
            const FName Id=Parts[I],Worn=Profile.Gear.FindRef(Id);
            const float At=Start+Pitch*I,CY=At+.5f*Pitch;
            const bool Active=Part==Id;
            const bool Over=Target(X-9,At,Width+18,Pitch,{"socket",Id});
            if(Active)Inlay(X-10,At+1,Width+8,Pitch-2,Over);
            else if(Over)Gradient(X-9,At+1,Width+15,Pitch-2,Fade(Ivory,.13f),Fade(Ivory,0),true);
            const auto* Item=Game.Items.Find(Worn);
            if(Item)FMark(*this,X+29,CY,FMath::Min(48.f,Pitch-7)).Item(Worn,Id,Item->Type);
            else
            {
                Arc(X+29,CY,13,-65,243,Smoke,1.f,24);
                Line(X+23,CY,X+35,CY,Smoke,1.6f);
            }
            const bool Removed=Stow&&Id=="shield";
            const float NX=X+66;
            const float Space=Width-69;
            const float LineSpace=FMath::Min(Pitch*.207f,12.f);
            Label(Name(Game.Slots,Id),NX,CY-LineSpace,17.5f,Active?Gold:Smoke,Space*.68f);
            Label(Name(Game.Items,Worn),NX,CY+LineSpace,Pitch<54.f?21.f:23.5f,Item?Ivory:Smoke,Space);
            if(Removed)End(YARD("Will stow","Vai guardar"),EdgeX,CY-LineSpace,17.5f,Gold,Space*.41f);
            if(Active&&!Menu.Market)
            {
                for(int32 Sign:{-1,1})
                {
                    const float V=CY+Sign*8;
                    Line(EdgeX-14,V,EdgeX-9,V+Sign*4,Gold,1.8f);
                    Line(EdgeX-4,V,EdgeX-9,V+Sign*4,Gold,1.8f);
                }
            }
            if(Over&&!Active)
            {
                Line(EdgeX-6,CY-5,EdgeX-1,CY,Light,1.6f);
                Line(EdgeX-6,CY+5,EdgeX-1,CY,Light,1.6f);
            }
        }
        const float CY=A.Divider()-(A.Stacked?28.f:39.f);
        const bool Compare=Trying&&!Menu.Restored&&Number(Now.Weight,1)!=Number(Then.Weight,1);
        const auto Load=Number(Now.Weight,1)+(Compare?TEXT(" → ")+Number(Then.Weight,1):FString())+
            TEXT(" / ")+Number(Now.Capacity)+TEXT(" kg");
        const float Total=FMath::Max(1.f,Now.Capacity);
        const float U=Width*FMath::Clamp(Now.Weight/Total,0.f,1.f);
        const float V=Compare?Width*FMath::Clamp(Then.Weight/Total,0.f,1.f):U;
        Label(YARD("Load","Carga"),X,CY,19.5f,Mist,Width*.23f);
        End(Load,EdgeX,CY,20,Compare?Gold:Ivory,Width*.75f);
        Rect(X,CY+17,Width,3,Fade(Smoke,.3f));
        Rect(X,CY+17,FMath::Min(U,V),3,Smoke);
        if(Compare)
        {
            Rect(X+FMath::Min(U,V),CY+17,FMath::Abs(V-U),3,V>U?Gold:Fade(Up,.57f));
            Rect(X+V-1,CY+14,2,9,Light);
        }
    }

    // Put the combat outcome first. The extra figures use the very same
    // trial used by the actor, including talents, seals and the off hand.
    void FitTotals(const FYardItem& D,float X,float Start,float Width,float Available,bool Stack)
    {
        const bool TryingOn=Trying&&!Menu.Restored;
        const bool More=Menu.ShowFigures;
        const bool Weapon=D.Slot=="weapon",Shield=D.Slot=="shield",Seal=D.Slot=="charm";
        const bool Stow=Weapon&&TryingOn&&!Profile.Gear.FindRef("shield").IsNone()&&D.Hands==2;
        const bool Magic=D.Id=="robe"||Profile.Gear.FindRef("torso")=="robe";
        const float RowHeight=FMath::Min(More?32.f:43.f,Available/(More?9.f:5.f));
        const float EdgeX=X+Width,MiddleX=X+Width*.67f;
        const float Caption=More&&Stack?17.5f:19.f;
        const float Body=More?(Stack?18.5f:20.f):Stack?21.f:23.f;
        const auto& After=TryingOn?Then:Now;
        Label(More?YARD("Character","Personagem"):YARD("Total","Total"),X,Start,Caption,Smoke,Width*.4f);
        End(YARD("Now","Atual"),TryingOn?MiddleX:EdgeX,Start,Caption,Smoke,Width*.23f);
        if(TryingOn)End(YARD("If worn","Se usar"),EdgeX,Start,Caption,Gold,Width*.26f);
        Rect(X,Start+.5f*RowHeight,Width,1,Fade(Ivory,.25f));

        int32 Row=0;
        auto Pair=[&](const TCHAR* Word,float Before,float Proposed,int32 Digits=0,
            const TCHAR* Unit=TEXT(""),bool Lower=false)
        {
            if(Row>=(More?8:4))return;
            const float Y=Start+RowHeight*(++Row)+3;
            const auto From=Number(Before,Digits)+Unit;
            const auto To=Number(Proposed,Digits)+Unit;
            const bool Changed=TryingOn&&From!=To;
            Label(Word,X,Y,Body,Mist,Width*.425f);
            End(From,TryingOn?MiddleX:EdgeX,Y,Body,TryingOn?Smoke:Ivory,Width*.245f);
            if(!TryingOn)return;
            const auto Colour=Changed?((Proposed>Before)!=Lower?Up:Down):Mist;
            if(Changed)
            {
                const float U=X+Width*.715f,Tip=Proposed>Before?4.f:-4.f;
                Line(U-4,Y+Tip*.55f,U,Y-Tip*.55f,Colour,1.8f);
                Line(U+4,Y+Tip*.55f,U,Y-Tip*.55f,Colour,1.8f);
            }
            End(To,EdgeX,Y,Body,Colour,Width*.252f);
        };
        auto Block=[&](){Pair(YARD("Block","Bloqueio"),Now.Block*100,After.Block*100,0,TEXT("%"));};
        auto Armour=[&](){Pair(YARD("Armour","Armadura"),Now.Armor,After.Armor);};
        auto Health=[&](){Pair(YARD("Health","Vida"),Now.HP,After.HP);};
        auto Vigor=[&](){Pair(YARD("Stamina","Vigor"),Now.Stamina,After.Stamina);};
        auto Mana=[&](){Pair(TEXT("Mana"),Now.Mana,After.Mana);};
        auto Speed=[&](){Pair(YARD("Strikes/s","Ataques/s"),Now.Speed,After.Speed,2);};
        auto Move=[&](){Pair(YARD("Move speed","Movimento"),Now.Move*.01f,After.Move*.01f,2,TEXT(" m/s"));};
        auto Recovery=[&](){Pair(YARD("Stamina/s","Vigor/s"),Now.StaminaRegen,After.StaminaRegen,1);};
        auto Poise=[&](){Pair(YARD("Poise","Equilíbrio"),Now.Poise,After.Poise,1);};
        auto Resist=[&](){Pair(YARD("Resistance","Resistência"),Now.Resist*100,After.Resist*100,0,TEXT("%"));};
        auto Parry=[&]()
        {
            const auto Time=[](FName Hand){return 1000.f*FYardFighter::ParrySeconds(Hand);};
            Pair(YARD("Parry window","Tempo de aparo"),Time(Profile.Gear.FindRef("shield")),
                 Time(TryingOn?Peek.Gear.FindRef("shield"):Profile.Gear.FindRef("shield")),0,TEXT(" ms"));
        };
        if(Weapon)
        {
            Pair(YARD("Damage","Dano"),Now.Damage,After.Damage,1);
            Pair(YARD("Reach","Alcance"),Now.Reach*.01f,After.Reach*.01f,2,TEXT(" m"));
            Speed();
            auto Cost=[&](){Pair(YARD("Stamina cost","Custo de vigor"),Now.Cost,After.Cost,1,TEXT(""),true);};
            if(Stow)Block();else Cost();
            Pair(YARD("Penetration","Perfuração"),Now.Pierce*100,After.Pierce*100,0,TEXT("%"));
            if(Stow)Cost();else Block();
            Armour();
            if(After.SpellPower!=Now.SpellPower)
                Pair(YARD("Spell power","Poder mágico"),Now.SpellPower*100,After.SpellPower*100,0,TEXT("%"));
            else Parry();
        }
        else if(Shield)
        {
            Block();Parry();Armour();Move();Poise();Recovery();Speed();Vigor();
        }
        else if(Seal)
        {
            // Put the specific seal effects ahead of unchanged resources.
            const FName Old=Profile.Gear.FindRef("charm");
            if(Old=="fare"||D.Id=="fare")
            {
                Resist();
                Pair(YARD("Parry mana","Mana ao aparar"),Old=="fare"?10.f:0.f,
                    (TryingOn?D.Id:Old)=="fare"?10.f:0.f);
            }
            if(Old=="balance"||D.Id=="balance")
            {
                Poise();
                Pair(YARD("Guard cost","Custo de guarda"),Now.GuardCost*100,After.GuardCost*100,0,TEXT("%"),true);
            }
            if(Old=="sun"||D.Id=="sun")Health();
            if(Old=="owl"||D.Id=="owl")Mana();
            if(Old=="wave"||D.Id=="wave")Vigor();
            if(Old=="knot"||D.Id=="knot")Recovery();
            Pair(YARD("Mana/s","Mana/s"),Now.ManaRegen,After.ManaRegen,1);
            if(Old!="knot"&&D.Id!="knot")Recovery();
            Pair(YARD("Health/s","Vida/s"),Now.HPRegen,After.HPRegen,1);
        }
        else
        {
            Armour();
            if(Magic){Mana();Resist();}
            if(D.Slot=="hands")Speed();
            Move();Recovery();Poise();
            if(D.Slot!="hands")Speed();
            Block();
            if(!Magic){Health();Vigor();}
        }
    }

    void FitControl(float X,float Y,float Span,const FString& NameText,const FString& Key,FTarget T,bool Danger=false)
    {
        const bool Hot=Target(X,Y-25,Span,50,T);
        const auto Ground=Danger?(Hot?Pigment(0xffb6a2):Down):Hot?Light:Gold;
        Rect(X,Y-25,Span,50,Ground);
        const float Cap=FMath::Max(26.f,Measure(Key,18)+12.f);
        Rect(X+12,Y-14,Cap,28,Fade(Ink,.90f));
        Mid(Key,X+12+Cap*.5f,Y,18,Light,Cap-5);
        Label(NameText,X+26+Cap,Y,23,Ink,Span-Cap-42);
    }

    void FitVerdict(const Wardrobe::FLayout& A)
    {
        const bool Small=A.Stacked;
        const float Gap=Small?54.f:0.f;
        const float Space=Small?(W-2*A.Margin()-Gap)*.5f:FitDetailWidth();
        const float X=Small?A.Margin():W-A.Margin()-Space;
        const float Y=Small?A.Divider()+31:133.f;
        const float Base=A.Foot()-37;
        const auto* Item=Game.Items.Find(Menu.Selected);
        const bool Pad=Menu.Controller;
        if(!Item)
        {
            Label(YARD("Sold out","Esgotado"),X,Y+37,38,Ivory,Space);
            Paragraph(YARD("You own every piece the merchant sells.","Você já tem tudo o que o mercador vende."),
                X,Y+94,Space,22,Mist,2);
            FitControl(X,Base-46,Space,YARD("Return to gear","Voltar ao equipamento"),
                Pad?TEXT("LT"):TEXT("Q"),{"market",NAME_None,0});
            return;
        }
        const auto& D=*Item;
        const FName Current=Profile.Gear.FindRef(D.Slot);
        const bool Worn=Current==D.Id;
        const auto Command=Menu.Command(Game);
        const bool Buying=Command.Op=="buy";
        const bool Stow=Trying&&D.Hands==2&&!Profile.Gear.FindRef("shield").IsNone();
        const bool Blocked=D.Slot=="shield"&&Game.Items.FindChecked(Profile.Gear.FindRef("weapon")).Hands==2;
        const int32 Cost=D.Price,Refund=D.Price*3/5;
        FYardProfile Trial=Profile,Other=Profile;
        const bool Allowed=!Command.Op.IsNone()&&Game.Trial(Trial,Command.Op,Command.Id);
        const bool Salable=Game.Trial(Other,"sell",D.Id);
        const bool Selling=Salable&&Menu.Confirm==FTarget{"sell",D.Id};
        const bool Preview=Trying&&!Menu.Restored;
        const bool Expanded=Menu.ShowFigures&&!Selling;
        const FString Status=Selling?YARD("Confirm sale","Confirmar venda"):
            Buying?YARD("For sale","À venda"):Worn?YARD("Equipped","Em uso"):
            Menu.LastPurchase==D.Id?YARD("Bought · In pack","Comprado · Na bolsa"):
            D.Price<0?YARD("Earned","Conquistado"):D.Price==0?YARD("Yard loan","Empréstimo"):YARD("In pack","Na bolsa");
        const auto Hand=D.Hands==2?YARD("Two hands","Duas mãos"):YARD("One hand","Uma mão");
        const FString Detail=D.Slot=="weapon"?FString(Hand):Element(D.Type);
        Label(Status,X,Y,19.5f,Selling?Down:Gold,Space*.49f);
        End(Detail+TEXT("  ·  ")+Number(D.Weight,2)+TEXT(" kg"),X+Space,Y,18.5f,Mist,Space*.50f);
        Label(D.Name(Portuguese),X,Y+(Small?40.f:50.f),Small?34.f:41.f,Ivory,Space);
        const float EffectY=Y+(Small?84.f:103.f);
        if(Selling)
        {
            Paragraph(YARD("Sell for ","Vender por ")+Number(Refund)+
                YARD(" coins? Buying it back costs "," moedas? A recompra custa ")+Number(Cost)+TEXT("."),
                X,EffectY,Space,21.5f,Ivory,2);
        }
        else if(Small||!Expanded)
        {
            FString Note=D.Description(Portuguese);
            if(Note.IsEmpty())Note=Number(D.Armor)+YARD(" armour"," de armadura");
            Paragraph(Note,X,EffectY,Space,Small?20.5f:22.f,Mist,Small?2:3);
        }
        const float StatsX=Small?X+Space+Gap:X;
        const float StatsY=Small?Y:Y+(Expanded?103.f:186.f);
        const float Reserved=Small?Base+16:Base-160;
        if(!Selling)FitTotals(D,StatsX,StatsY,Space,Reserved-StatsY,Small);

        FString Message;
        auto Hue=Mist;
        if(Profile.Locked){Message=YARD("Equipment locked during this bout","Equipamento bloqueado na luta");Hue=Down;}
        else if(Selling)Message=Number(Profile.Coins)+TEXT(" → ")+Number(Other.Coins)+YARD(" coins"," moedas");
        else if(Blocked)
        {
            Message=Name(Game.Items,Profile.Gear.FindRef("weapon"))+YARD(" needs both hands"," ocupa as duas mãos");
            Hue=Gold;
        }
        else if(Buying&&Profile.Coins<Cost)
        {
            Message=YARD("Short by ","Faltam ")+Number(Cost-Profile.Coins)+YARD(" coins"," moedas");Hue=Down;
        }
        else if(Buying)
        {
            Message=Number(Profile.Coins)+TEXT(" → ")+Number(Profile.Coins-Cost)+
                YARD(" coins  ·  Goes to pack"," moedas  ·  Vai para a bolsa");
        }
        else if(Stow){Message=YARD("Stows ","Guarda ")+Name(Game.Items,Profile.Gear.FindRef("shield"));Hue=Gold;}
        else if(!Menu.ReturnShield.IsNone())Message=YARD("Then try ","Depois, teste ")+Name(Game.Items,Menu.ReturnShield);
        else if(!Worn&&!Trying&&!Menu.Restored){Message=YARD("Exceeds your load limit","Excede o limite de carga");Hue=Down;}
        else if(Preview&&!Current.IsNone())Message=YARD("Wearing ","Em uso  ")+Name(Game.Items,Current);
        else if(Menu.Restored)Message=YARD("Slot now empty","Espaço livre");
        else if(MidBout())Message=YARD("For the next bout","Para a próxima luta");
        else if(Game.Feedback>0&&Worn)Message=YARD("Equipped","Equipado");
        const float ActionY=Base-56;
        if(!Message.IsEmpty())Label(Message,X,ActionY-49,Small?19.5f:21.5f,Hue,Space);
        const bool Ready=Allowed||(Blocked&&!Profile.Locked)||Selling;
        if(Ready)
        {
            const FString Caption=Selling?YARD("Confirm sale","Confirmar venda"):
                Blocked?YARD("Choose one-handed weapon","Escolher arma de uma mão"):
                Buying?YARD("Buy for ","Comprar por ")+Number(Cost)+YARD(" coins"," moedas"):
                Worn?(MidBout()?YARD("Remove for next bout","Tirar na próxima luta"):YARD("Remove","Tirar")):
                MidBout()?YARD("Equip for next bout","Equipar na próxima luta"):YARD("Equip","Equipar");
            FitControl(X,ActionY,Space,Caption,Pad?TEXT("X"):TEXT("E"),{"action",NAME_None},Selling);
        }
        else if(Buying||(!Worn&&!Command.Op.IsNone())||Profile.Locked)
        {
            Rect(X,ActionY-24,Space,48,Fade(Mist,.09f));
            Label(Buying?YARD("Buy for ","Comprar por ")+Number(Cost)+YARD(" coins"," moedas"):
                FString(YARD("Cannot equip","Não é possível equipar")),X+14,ActionY,21,Smoke,Space-28);
        }
        else
        {
            const FString Suggest=Pad?YARD("D-pad left or right to try a weapon","Use o direcional para testar outra arma"):
                YARD("←  →    Try another weapon","←  →    Testar outra arma");
            Label(Suggest,X,ActionY,21.5f,Gold,Space);
        }
        if(Salable)
        {
            const auto Verb=Selling?FString(YARD("Cancel","Cancelar")):
                YARD("Sell for ","Vender por ")+Number(Refund);
            FitLink(X,Base,.5f*Space,Verb,Selling?(Pad?TEXT("B"):TEXT("Esc")):(Pad?TEXT("Y"):TEXT("Del")),
                Selling?FTarget{"cancel",NAME_None}:FTarget{"sell",D.Id});
        }
        else
        {
            FitLink(X,Base,.5f*Space,Menu.Inspecting?YARD("Full view","Visão geral"):YARD("Inspect","Examinar"),
                Pad?TEXT("R3"):TEXT("R"),{"inspect",NAME_None},Menu.Inspecting);
        }
        if(!Selling)FitLink(X+.51f*Space,Base,.49f*Space,Expanded?YARD("Summary","Resumo"):YARD("More stats","Mais dados"),
            Pad?TEXT("RT"):TEXT("V"),{"figures",NAME_None},Expanded);
    }

    void FitShelf(const Wardrobe::FLayout& A)
    {
        const bool Shop=Menu.Market;
        const int32 Count=Menu.Entries.Num();
        const float M=A.Margin(),Y=A.Foot();
        const float Start=M+(A.Stacked?182.f:224.f);
        const float Space=W-Start-M;
        Menu.List={Start,Y,Space,154,{}};
        const float TextSize=A.Stacked?18.5f:20.f;
        // A single named row of compatible gear. The account stays on
        // screen through the transaction. Never draw empty item wells.
        FMark(*this,M+12,Y+48,26).Coin();
        Label(Number(Profile.Coins)+YARD(" coins"," moedas"),M+34,Y+47,22,Ivory,Start-M-43);
        FitLink(M,Y+99,Start-M-15,Shop?YARD("My gear","Meus itens"):YARD("Merchant","Mercador"),
            Menu.Controller?TEXT("LT"):TEXT("Q"),{"market",NAME_None,Shop?0:1},Shop,false,TextSize);
        if(!Count)return;
        const float Pitch=FMath::Min(Space/Count,Shop?212.f:Count>7?113.f:173.f);
        const float FirstX=Start+.5f*(Space-Pitch*Count);
        const auto Subject=Shop?FString(YARD("Merchant","Mercador")):
            !Menu.ReturnShield.IsNone()?FString(YARD("One-handed weapons","Armas de uma mão")):
            Name(Game.Slots,Menu.Socket);
        FName UnderPointer;
        for(int32 I=0;I<Count;++I)
        {
            const auto& D=Game.Items.FindChecked(Menu.Entries[I]);
            const float X=FirstX+I*Pitch,CX=X+.5f*Pitch;
            const bool Worn=Profile.Gear.FindRef(D.Slot)==D.Id;
            const bool Focus=D.Id==Menu.Selected;
            const bool ForSale=!Profile.Owned.Contains(D.Id);
            const bool Over=Target(X,Y+37,Pitch,111,{"pick",D.Id});
            if(Over&&!Menu.Keyboard)UnderPointer=D.Id;
            const float MarkW=FMath::Min(Pitch-4,105.f);
            if(Focus||Over)
            {
                Gradient(CX-.5f*MarkW,Y+37,MarkW,99,Fade(Gold,0),Fade(Over?Ivory:Gold,.16f));
                Rect(CX-.5f*MarkW,Y+135,MarkW,Focus?2.7f:1.f,Focus?Gold:Ivory);
                if(Focus)Tri({CX-6,Y+143},{CX+6,Y+143},{CX,Y+136},Gold);
            }
            const bool NameFits=Pitch>=130.f||Shop;
            const float Size=FMath::Min(NameFits&&ForSale?44.f:NameFits||ForSale?58.f:76.f,Pitch-9.f);
            FMark(*this,CX,Y+(NameFits&&ForSale?59:NameFits||ForSale?68:84),Size).Item(D.Id,D.Slot,D.Type);
            if(Worn)Check(CX-MarkW*.37f,Y+50);
            if(ForSale)
            {
                FMark(*this,CX-21,Y+(NameFits?91:116),16).Coin();
                Mid(Number(D.Price),CX+8,Y+(NameFits?91:116),18.5f,Profile.Coins>=D.Price?Gold:Down,Pitch-26);
            }
            if(NameFits)Mid(D.Name(Portuguese),CX,Y+116,TextSize,Focus?Gold:Ivory,Pitch-9);
        }
        // Pointer labels belong to the shelf. The actor, comparison and
        // action all keep referring to the selected piece until clicked.
        const bool Hovered=!UnderPointer.IsNone()&&UnderPointer!=Menu.Selected;
        const FString Caption=Hovered?Name(Game.Items,UnderPointer):Subject;
        const float MiddleX=FirstX+Pitch*Count*.5f;
        Mid(Caption,MiddleX,Y+22,20,Hovered?Light:Mist,Space-56);
        if(Count>1&&!Hovered)
        {
            const float D=.5f*FMath::Min(Measure(Caption,20),Space-56)+14.f;
            for(int32 Sign:{-1,1})
            {
                const float U=MiddleX+Sign*(D+4);
                const bool Hot=Target(U-17,Y+3,34,34,{"scroll",NAME_None,Sign});
                Line(MiddleX+Sign*D,Y+17,MiddleX+Sign*(D+5),Y+22,Hot?Gold:Mist,1.5f);
                Line(MiddleX+Sign*D,Y+27,MiddleX+Sign*(D+5),Y+22,Hot?Gold:Mist,1.5f);
            }
        }
    }

    void DressingRoom(const Wardrobe::FLayout& A)
    {
        FitBackground(A);
        FitHeader(A.Margin(),A.Stacked);
        WornList(A);
        FitVerdict(A);
        FitShelf(A);
        const float LeftEnd=A.Margin()+A.LeftWidth()+15;
        const float RightEnd=A.Stacked?W-A.Margin():W-A.Margin()-FitDetailWidth()-15;
        const float Space=RightEnd-LeftEnd,CX=.5f*(LeftEnd+RightEnd);
        const float BottomY=A.Divider();
        Menu.Stage={LeftEnd,77,Space,BottomY-77,{}};
        const auto* Chosen=Game.Items.Find(Menu.Selected);
        const bool Preview=Chosen&&Trying&&!Menu.Restored;
        const bool Pad=Menu.Controller;
        const bool Vital=Menu.ShowFigures;
        const bool Hot=Target(CX-Space*.30f,BottomY-56,Space*.60f,49,{"view",NAME_None});
        const bool Warning=Game.ProfileReadOnly;
        const FString Tag=Warning?YARD("Changes for this visit only","Alterações só nesta visita"):
            MidBout()?YARD("Next bout only","Só na próxima luta"):
            Menu.Inspecting?YARD("Inspecting","Examinando"):Preview?YARD("Trying on","Provando"):TEXT("");
        if(!Tag.IsEmpty())
        {
            const float Span=FMath::Min(Measure(Tag,20)+43.f,Space);
            const float TopY=108;
            Gradient(CX-.5f*Span,TopY-18,.5f*Span,36,Fade(Ink,.1f),Fade(Ink,.95f),true);
            Gradient(CX,TopY-18,.5f*Span,36,Fade(Ink,.95f),Fade(Ink,.1f),true);
            Mid(Tag,CX,TopY,20,Warning?Down:Ivory,Span-20);
        }
        if(A.Stacked)Gradient(LeftEnd,BottomY-70,Space,70,Fade(Ink,0),Fade(Ink,.91f));
        const bool SaleItem=Chosen&&Profile.Owned.Contains(Chosen->Id)&&Chosen->Price>0&&
            Profile.Gear.FindRef(Chosen->Slot)!=Chosen->Id;
        if(Vital)
        {
            const float Unit=Space/3.f;
            const auto Values=[&](int32 J,const TCHAR* Word,float Value,FTint Colour)
            {
                Mid(FString(Word)+TEXT("  ")+Number(Value),LeftEnd+Unit*(J+.5f),BottomY-30,20.5f,Colour,Unit-5);
            };
            Values(0,YARD("Health","Vida"),Now.HP,Down);
            Values(1,YARD("Stamina","Vigor"),Now.Stamina,Up);
            Values(2,TEXT("Mana"),Now.Mana,Azure);
        }
        else
        {
            const bool Zoomed=Menu.Inspecting||!FMath::IsNearlyZero(Game.PreviewYaw,.15f)||
                !FMath::IsNearlyEqual(Game.PreviewZoom,1.f,.015f);
            const FString Orbit=Pad?YARD("RS   Turn and zoom","RS   Girar e aproximar"):Menu.Keyboard?
                YARD("A D   Turn      W S   Zoom","A D   Girar      W S   Zoom"):
                YARD("Drag to turn     Scroll to zoom","Arraste para girar     Roda para zoom");
            const float TextY=BottomY-32;
            if(Hot&&Zoomed)Mid(YARD("Reset view","Restaurar visão"),CX,TextY,20,Light,Space*.6f);
            else Mid(Orbit,CX,TextY,18.5f,Mist,Space*.57f);
        }
        // Gallery and reset have separate targets, even at 4:3.
        if(!Vital&&Chosen)
        {
            const float LinkW=Space*.19f;
            FitLink(RightEnd-LinkW,BottomY-32,LinkW,YARD("Gallery","Galeria"),Pad?TEXT("Menu"):TEXT("F8"),
                {"gallery",NAME_None},false,false,18.f);
            if(SaleItem)FitLink(LeftEnd,BottomY-32,LinkW,Menu.Inspecting?YARD("Back","Voltar"):YARD("Inspect","Examinar"),
                Pad?TEXT("R3"):TEXT("R"),{"inspect",NAME_None},Menu.Inspecting,false,18.f);
        }
    }

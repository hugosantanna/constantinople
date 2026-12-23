#include "YardMenu.h"
#include "Yard.h"
#include "YardHunt.h"
#include "YardArms.h"
#include "YardMenuArt.h"
#include "Folio.h"
#include "WardrobeLayout.h"
#include "WardrobeGroups.h"

namespace RegiaYardUI
{
// Screen-space layout uses a 900 unit baseline. Narrow windows trade inventory
// width before reducing the type size. The visitor always stays centred.
#define YARD(En,Pt) (Portuguese?TEXT(Pt):TEXT(En))

struct FPanel final : FPaint
{
    using FTarget=FYardMenu::FTarget;
    using FHit=FYardMenu::FHit;

    FYardMenu& Menu;
    FYard& Game;
    const FYardProfile& Profile;
    FYardProfile Peek;
    FYardStats Now,Then;
    const bool Portuguese;
    bool Trying=false;
    const float W,Half,Side,Inside,L,R,Middle;
    static constexpr float Margin=30,PanelTop=105,Bottom=785;

    FPanel(AHUD& HUD,UCanvas& Canvas,FYardMenu& State,FYard& InGame,float Width):
        FPaint(HUD,Canvas,State.Scale,State.OffsetX,State.OffsetY),
        Menu(State),Game(InGame),Profile(InGame.Profile),Portuguese(InGame.Portuguese),
        W(Width),Half(W*.5f),Side(FMath::Clamp(W*.267f,354.f,453.f)),Inside(Side-44),
        L(Margin+22),R(W-Margin-Side+22),Middle(W-2*(Side+Margin))
    {
        UseGuideType(Folio::Polished()||RegiaInterface::WardrobeActive());
        FineLines=true;
        Menu.Controller=Game.UsingPad;
        if(Menu.Controller)Menu.Keyboard=true;
        Now=Game.Attributes(Profile);
        Trying=Menu.Project(Game,Peek);
        Then=Trying?Game.Attributes(Peek):Now;
        Menu.Hits.Reset(44);
        Menu.Stage={Margin+Side,PanelTop,Middle,Bottom-PanelTop,{}};
        Menu.List={Margin,PanelTop,Side,Bottom-PanelTop,{}};
    }

    FString Number(float Value,int32 Digits=0)const
    {
        FString Result=FString::Printf(TEXT("%.*f"),Digits,Value);
        if(Portuguese)Result.ReplaceInline(TEXT("."),TEXT(","));
        return Result;
    }
    FString Name(const TMap<FName,FYardItem>& Map,FName Id)const
    {
        const auto* Item=Map.Find(Id);
        return Item?Item->Name(Portuguese):FString(YARD("Empty","Vazio"));
    }
    FString Class(FName Id)const
    {
        const auto* Build=Game.Builds.Find(Id);
        return Build?Build->Name(Portuguese):FString(YARD("Custom","Livre"));
    }
    FString Mode(FName Id)const
    {
        if(Id=="hunt")return YARD("Hunt","Caçada");
        if(Id=="drill")return YARD("Drill","Exercício");
        if(Id=="dummy")return YARD("Target","Alvo");
        return YARD("Duel","Duelo");
    }
    FString School(FName Id)const
    {
        if(Id=="wind")return YARD("Wind","Vento");
        if(Id=="veil")return YARD("Veil","Véu");
        return YARD("Steel","Aço");
    }
    FTint SchoolColor(FName Id)const{return Id=="wind"?Up:Id=="veil"?Azure:Gold;}
    FString Element(FName Id)const
    {
        if(Id=="pierce")return YARD("Pierce","Perfuração");
        if(Id=="crush")return YARD("Impact","Impacto");
        if(Id=="cut")return YARD("Slash","Corte");
        if(Id=="fire")return YARD("Fire","Fogo");
        if(Id=="frost")return YARD("Frost","Gelo");
        if(Id=="shock")return YARD("Shock","Choque");
        if(Id=="heal")return YARD("Restoration","Cura");
        if(Id=="ward")return YARD("Protection","Proteção");
        if(Id=="plate")return YARD("Metal","Metal");
        if(Id=="cloth")return YARD("Cloth","Tecido");
        if(Id=="mail")return YARD("Mail","Malha");
        if(Id=="leather")return YARD("Leather","Couro");
        if(Id=="wood")return YARD("Wood","Madeira");
        return YARD("Seal","Selo");
    }
    bool Target(float X,float Y,float Width,float Height,FTarget T)
    {
        if(T.Op.IsNone())return false;
        const FHit H{X,Y,Width,Height,T};
        Menu.Hits.Add(H);
        return Menu.Keyboard?Menu.Focus==T:H.Contains(Menu.PointerX,Menu.PointerY);
    }
    void HotRule(float X,float Y,float Width)
    {
        if(Folio::Polished()){Rect(X,Y,Width,2.5f,Folio::Foil);return;}
        if(Folio::Iron()){Rect(X,Y,Width,2.5f,Folio::Wax);return;}
        Gradient(X,Y,Width*.5f,2,Fade(Gold,0),Gold,true);
        Gradient(X+Width*.5f,Y,Width*.5f,2,Gold,Fade(Gold,0),true);
        Diamond(X+Width*.5f,Y+1,5,Gold);
    }
    void Keycap(const FString& S,float X,float Y,float Width,FTint C=Gold)
    {
        Plate(X-Width*.5f,Y-12,Width,24,Fade(C,.68f),Ink,4);
        Mid(S,X,Y,16,C,Width-6);
    }
    void Button(float X,float Y,float Width,float H,const FString& S,FTarget T,bool Active=false,bool Bright=false,bool Disabled=false)
    {
        const bool Hover=!Disabled&&Target(X,Y,Width,H,T);
        if(Folio::On())
        {
            const bool Pale=X>=R-2&&Y>=PanelTop&&Y+H<=Bottom&&Menu.Tab!="train";
            // A selected filter is a retained state, not the main action.
            const bool Marked=Folio::Iron()&&Active&&!Bright&&T.Op!="sell";
            const bool Priority=Bright&&(!Folio::Iron()||T.Op!="fight"||(Menu.Tab=="train"&&(!Folio::Polished()||!Trying)));
            const auto C=Folio::Button(*this,X,Y,Width,H,Hover||(Marked&&!Folio::Polished()),!Disabled,Priority||(Active&&!Marked),Pale);
            if(Marked)Rect(X+1,Y+H-3,Width-2,3,Folio::Polished()?Folio::Foil:Folio::Wax);
            const float TextSize=Bright?22.f:H>43?20.f:19.f;
            FString Words,Key;
            if(Folio::Iron()&&S.Split(TEXT("\t"),&Words,&Key))
            {
                // The price belongs to the verb. Its shortcut gets a
                // separate keycap inside the same visible button.
                const float Cap=FMath::Min(Width*(T.Op=="gallery"?.39f:.32f),FMath::Max(25.f,Measure(Key,16)+12));
                const float Room=FMath::Max(1.f,Width-Cap-22);
                const float Length=FMath::Min(Measure(Words,TextSize),Room);
                const float Start=X+(Width-Length-Cap-8)*.5f;
                Mid(Words,Start+.5f*Length,Y+.5f*H,TextSize,C,Room);
                Keycap(Key,Start+Length+8+Cap*.5f,Y+.5f*H,Cap,Disabled?Smoke:Ivory);
            }
            else Mid(S,X+.5f*Width,Y+.5f*H,TextSize,C,Width-(Bright||Active?20.f:12.f));
            return;
        }
        const FTint Border=Disabled?Fade(Smoke,.3f):Hover?Light:Active||Bright?Honey:Edge;
        if(Bright&&!Disabled)
        {
            Cut(X,Y,Width,H,Light,Brass,8);
            Cut(X+1.5f,Y+1.5f,Width-3,H-3,Hover?Ivory:Gold,Hover?Gold:Honey,7);
            if(Width>100)
            {
                Diamond(X+11,Y+H*.5f,2,Brass);
                Diamond(X+Width-11,Y+H*.5f,2,Brass);
            }
        }
        else Plate(X,Y,Width,H,Border,Hover?Pigment(0x304142):Active?Pigment(0x473924):Ink,6,Hover?2.f:1.1f);
        const FTint C=Disabled?Smoke:Bright?Ink:Hover?Ivory:Active?Light:Mist;
        Mid(S,X+Width*.5f,Y+H*.5f,Bright?22.f:H>43?20.f:18.5f,C,Width-(Bright?36.f:14.f));
        if(Active&&!Bright)HotRule(X+7,Y+H-2,Width-14);
        if(Hover&&Bright)HotRule(X+12,Y+H+3,Width-24);
    }
    void Frame(float X,float Width)
    {
        const float Height=Bottom-PanelTop;
        if(Folio::On())
        {
            Folio::Book(*this,X,PanelTop,Width,Height);
            if(X>=R-22.1f&&Menu.Tab!="train")
                Folio::Leaf(*this,X+7,PanelTop+6,Width-13,Height-12);
            return;
        }
        Cut(X-1,PanelTop-1,Width+2,Height+2,Fade(Brass,.8f),Fade(Brass,.45f),13);
        Cut(X,PanelTop,Width,Height,Pigment(0x142629,.97f),Pigment(0x091517,.98f),12);
        Gradient(X+14,PanelTop+1,Width-28,71,Fade(Brass,.045f),Fade(Brass,0));
        for(const int32 J:{-1,1})
        {
            const float A=X+(J>0?Width:0);
            Line(A-J*12,PanelTop,A,PanelTop+12,Honey,1.6f);
            Line(A-J*12,Bottom,A,Bottom-12,Brass,1.6f);
            Diamond(A,PanelTop+35,3,Gold);
        }
        Rule(X+18,PanelTop,Width-36,Gold);
    }
    void Background()
    {
        const float PadX=FMath::Max(0.f,Left/Scale),PadY=FMath::Max(0.f,Top/Scale);
        const bool Full=Menu.Tab=="talents";
        if(Folio::Iron()){IronField(PadX,PadY,Full);return;}
        if(Folio::On())
        {
            if(Full)Folio::Shade(*this,.86f);
            else
            {
                for(float EdgeX:{-PadX,W})Rect(EdgeX,-PadY,PadX,900+2*PadY,Fade(Folio::Indigo,.88f));
                Gradient(0,-PadY,W,PadY+195,Folio::Indigo,Fade(Folio::Indigo,0));
                Gradient(0,665,W,235+PadY,Fade(Folio::Indigo,0),Folio::Indigo);
                Gradient(0,84,Half-65,720,Fade(Folio::Indigo,.89f),Fade(Folio::Indigo,0),true);
                Gradient(Half+65,84,Half-65,720,Fade(Folio::Indigo,0),Fade(Folio::Indigo,.86f),true);
            }
            Frame(Margin,Full?W-3*Margin-Side:Side);
            Frame(R-22,Side);
            return;
        }
        Rect(-PadX,-PadY,W+2*PadX,900+2*PadY,Fade(Ink,Full?.82f:.08f));
        Rect(-PadX,-PadY,PadX,900+2*PadY,Fade(Ink,.92f));
        Rect(W,-PadY,PadX,900+2*PadY,Fade(Ink,.92f));
        Gradient(0,-PadY,W,PadY+210,Fade(Ink,.97f),Fade(Ink,0));
        Gradient(0,680,W,220+PadY,Fade(Ink,0),Fade(Ink,.99f));
        Gradient(0,0,Half-78,900,Fade(Ink,.9f),Fade(Ink,0),true);
        Gradient(Half+78,0,Half-78,900,Fade(Ink,0),Fade(Ink,.9f),true);
        if(Full)Frame(Margin,W-3*Margin-Side);
        else Frame(Margin,Side);
        Frame(R-22,Side);
    }
    // Inspecting equipment during a bout edits the next loadout. The
    // pause screen still owns the fighter and resources from this bout.
    bool MidBout()const{return Game.HasKept&&Game.FromMenu!="result";}
    FString OpponentText()const
    {
        const auto* Q=Game.Hunting()?YardHunt::Find(Profile.Quarry):nullptr;
        return Game.Crossing()?FString(YARD("The Last Crossing","A Última Travessia")):
            Q?Q->Name(Portuguese):Profile.Mode=="dummy"?FString(YARD("Free practice","Prática livre")):
            Profile.Mode=="drill"?FString(YARD("Warden counters","Contra-ataques do guardião")):
                Class(Profile.Trainer)+TEXT("   ·   ")+YARD("Best of ","Melhor de ")+Number(Profile.Rounds);
    }
    #include "FolioTall.inl"
    #include "IronArmoury.inl"
    #include "WardrobePaint.inl"
    #include "WardrobeTraining.inl"
    #include "WardrobeLessons.inl"
    void Header()
    {
        if(Folio::Iron()){IronTabs();return;}
        if(Spare()>0.f){TwoRows();return;}
        const bool Book=Folio::On();
        if(Book)
        {
            Gradient(0,0,W,83,Folio::Indigo,Pigment(0x0c1126));
            Rect(0,82,W,1,Brass);
            Folio::Bookmark(*this,Margin+4,0,48,82,Folio::Wax);
            Folio::Seal(*this,Margin+28,38,23);
        }
        else
        {
            Gradient(0,0,W,83,Pigment(0x091518),Pigment(0x0c1a1c,.96f));
            Rect(0,82,W,1,Edge);
            FMark(*this,Margin+28,41,62).Signet();
        }
        if(Game.ProfileReadOnly)
            Label(YARD("GEAR FOR THIS VISIT ONLY","EQUIPAMENTO TEMPORÁRIO"),Margin+71,23,17,Down,Side-98);
        else Label(YARD("CONSTANTINOPLE  /  1150","CONSTANTINOPLA  /  1150"),Margin+71,23,15,Honey,Side-98);
        Label(YARD("The Bronze Yard","Pátio de Bronze"),Margin+70,52,33,Ivory,Side-100);
        const FName Tabs[]={"gear","spells","talents","train"};
        const TCHAR* Names[]={YARD("Equipment","Equipamento"),YARD("Spells","Feitiços"),YARD("Talents","Talentos"),YARD("Training","Treino")};
        const float Start=Margin+Side-12,Span=(W-Start-Margin-248)*.25f;
        for(int32 I=0;I<4;++I)
        {
            const float X=Start+Span*I;
            const bool Active=Menu.Tab==Tabs[I];
            const bool Hover=Target(X,3,Span,79,{"tab",Tabs[I]});
            if(Book)
            {
                const auto C=Active?Folio::Script:Hover?Gold:Ivory;
                if(Active)
                {
                    Gradient(X,3,Span,79,Folio::Paper,Pigment(0xdfc69f));
                    Rect(X,79,Span,3,Folio::Wax);
                }
                else
                {
                    if(Hover)Folio::Border(*this,X,3,Span,79,Gold);
                    Rect(X,21,1,40,Fade(Brass,.45f));
                }
                const bool Key=!Menu.Controller||I==0||I==3;
                const FString Cue=Menu.Controller?FString(I?TEXT("RB"):TEXT("LB")):FString::FromInt(I+1);
                if(Key)Mid(Cue,X+.5f*Span,22,17,Active?Folio::Rubric:Gold,Span-16);
                else Diamond(X+.5f*Span,22,4,Active?Folio::Rubric:Gold);
                Mid(Names[I],X+.5f*Span,52,23,C,Span-12);
                if(I==2&&Profile.Points>0)Diamond(X+Span-14,22,5,Active?Folio::Rubric:Gold);
                continue;
            }
            const auto C=Hover?Ivory:Active?Gold:Mist;
            if(Active||Hover)Gradient(X,4,Span,78,Fade(Honey,0),Fade(Honey,Active?.16f:.08f));
            if(Active)HotRule(X+4,81,Span-8);
            const FString S(Names[I]);
            const float TextWidth=FMath::Min(Measure(S,23.f),Span-46);
            const bool Key=!Menu.Controller||I==0||I==3;
            const float KeyWidth=Key?34.f:0.f;
            const float A=X+(Span-TextWidth-KeyWidth)*.5f;
            if(Key)Keycap(Menu.Controller?FString(I?TEXT("RB"):TEXT("LB")):FString::FromInt(I+1),A+12,42,27,C);
            Label(S,A+KeyWidth,42,23,C,TextWidth);
            if(I==2&&Profile.Points>0)Diamond(X+Span-8,26,4,Gold);
        }
        Button(W-Margin-226,22,51,40,Portuguese?TEXT("EN"):TEXT("PT"),{"lang",NAME_None});
        const FTarget Leave{"leave",NAME_None};
        const float CloseWidth=MidBout()||Menu.Inspecting?95.f:63.f;
        FString Back=Menu.Controller?TEXT("B"):TEXT("Esc");
        if(Menu.Inspecting)Back+=YARD("  Back","  Voltar");
        else if(MidBout())Back+=YARD("  Pause","  Pausa");
        Button(W-Margin-167,22,159-CloseWidth,40,Menu.Confirm==Leave?YARD("Leave?","Sair?"):YARD("City","Cidade"),Leave);
        Button(W-Margin-CloseWidth,22,CloseWidth,40,Back,{"close",NAME_None});
    }
    FString Direction(int32 Index)const
    {
        if(Index==0)return YARD("Left","Esquerda");
        if(Index==1)return YARD("Up","Cima");
        if(Index==2)return YARD("Right","Direita");
        return YARD("Down","Baixo");
    }
    void Resource(float X,float Width,int32 Index,const FString& Title,FName Stock,float Value,float Rate,float Candidate,FTint C,float Y=847.f)
    {
        FMark(*this,X+18,Y+4,39).Flask(Stock);
        const float A=X+44,Room=Width-54;
        const bool Change=Trying&&FMath::Abs(Candidate-Value)>.01f;
        if(Folio::Polished()&&Change)
        {
            Label(Title,A,Y-16,19.5f,Ivory,Room*.42f);
            End(Number(Value)+TEXT(" → ")+Number(Candidate),A+Room,Y-17,22,Candidate>Value?Up:Down,Room*.56f);
        }
        else
        {
            Label(Title,A,Y-16,19.5f,Ivory,Room*.53f);
            End(Number(Value),A+Room,Y-17,24,C,Room*.28f);
            if(Change)
            {
                const float Diff=Candidate-Value;
                End((Diff>0?TEXT("+"):TEXT(""))+Number(Diff),A+Room*.69f,Y-16,17,Diff>0?Up:Down,Room*.2f);
            }
        }
        Cut(A,Y+1,Room,6,C,Mix(C,Ink,.42f),2);
        Label(TEXT("+")+Number(Rate,FMath::IsNearlyEqual(Rate,FMath::RoundToFloat(Rate))?0:1)+TEXT(" /s"),A,Y+24,17.5f,Mist,Room*.49f);
        if(Folio::Polished())
        {
            End(TEXT("× ")+Number(Profile.Stock.FindRef(Stock)),A+Room,Y+24,18.5f,Ivory,Room*.32f);
            return;
        }
        End(TEXT("x")+Number(Profile.Stock.FindRef(Stock)),A+Room-34,Y+24,17.5f,Ivory,Room*.23f);
        if(Menu.Controller&&Index==4)DPad(*this,3,A+Room-12,Y+24,C);
        else Keycap(Menu.Controller?FString(Index==5?TEXT("X"):TEXT("B")):FString::FromInt(Index),A+Room-12,Y+24,24,C);
    }
    void Footer()
    {
        if(Spare()>0.f&&!Folio::Iron()){TwoBands();return;}
        if(Folio::On())
        {
            if(Folio::Iron())
            {
                const float Pad=FMath::Max(0.f,Left/Scale);
                Gradient(-Pad,802,W+2*Pad,98,Ink,Fade(Ink,.84f));
            }
            else Gradient(0,802,W,98,Folio::Indigo,Pigment(0x0c1126));
            Rect(0,802,W,1,Brass);
        }
        else
        {
            Gradient(0,802,W,98,Fade(Ink,.98f),Pigment(0x061011));
            Rect(0,802,W,1,Edge);
        }
        const float Action=FMath::Clamp(W*.185f,209.f,315.f);
        const float Settings=FMath::Clamp(W*.19f,210.f,310.f);
        const float A=W-Margin-Action;
        const float B=A-Settings-18;
        const float Span=(B-Margin-24)/3;
        Resource(Margin,Span,4,YARD("Health","Vida"),"red",Now.HP,Now.HPRegen,Then.HP,Rose);
        Resource(Margin+Span,Span,5,TEXT("Mana"),"blue",Now.Mana,Now.ManaRegen,Then.Mana,Azure);
        Resource(Margin+2*Span,Span,6,YARD("Stamina","Vigor"),"green",Now.Stamina,Now.StaminaRegen,Then.Stamina,Up);
        Rect(B-11,819,1,62,Edge);
        const bool Hover=Target(B,811,Settings,80,{"tab","train",1});
        if(Folio::On())
        {
            Rect(B,811,Settings,80,Hover?Folio::Lapis:Fade(Folio::Lapis,.32f));
            Folio::Border(*this,B,811,Settings,80,Hover?Gold:Fade(Brass,.65f));
        }
        const bool Practice=Folio::Polished()&&(Profile.Mode=="dummy"||Profile.Mode=="drill");
        const FString Session=Practice?Mode(Profile.Mode):Mode(Profile.Mode)+TEXT("   /   ")+Name(Game.Difficulties,Profile.Difficulty);
        Mid(Session,B+Settings*.5f,835,21,Hover?Light:Folio::Polished()?Ivory:Gold,Settings-12);
        const FString Match=OpponentText();
        Mid(Match,B+Settings*.5f,864,18,Mist,Settings-12);
        if(Hover)HotRule(B+16,882,Settings-32);
        const bool Restart=Profile.Locked||MidBout();
        const FString Start=Restart?YARD("Restart bout","Reiniciar luta"):
            Game.Crossing()?YARD("Start crossing","Iniciar travessia"):
            Game.Hunting()?YARD("Start hunt","Iniciar caçada"):YARD("Start bout","Iniciar luta");
        const bool Caption=MidBout()||Folio::Polished();
        Button(A,Caption?812:822,Action,Caption?51:59,Prompt(Start,TEXT("F"),TEXT("Y")),{"fight",NAME_None},false,true);
        if(MidBout())
            Mid(YARD("Changes apply next bout","Mudanças valem na próxima luta"),A+Action*.5f,882,17.5f,Light,Action);
        else if(Folio::Polished())
        {
            const auto Weapon=Name(Game.Items,Profile.Gear.FindRef("weapon"));
            const auto LineText=Menu.Tab=="train"?Class(Profile.Build)+TEXT("  ·  ")+Weapon:YARD("With ","Com ")+Weapon;
            Mid(LineText,A+Action*.5f,881,18.5f,Ivory,Action-6);
        }
    }

    FString Prompt(const FString& Caption,const TCHAR* Key=TEXT("E"),const TCHAR* Pad=TEXT("X"))const
    {
        return Caption+(Folio::Iron()?TEXT("\t"):TEXT("    "))+(Menu.Controller?Pad:Key);
    }
    bool Context()
    {
        const FTarget Hover=Menu.Hover();
        const bool BySlot=Hover.Op=="socket";
        if(Menu.Tab!="gear"||(!BySlot&&(Hover.Op!="pick"||Hover.Id==Menu.Selected)))return false;
        const auto* D=Game.Items.Find(BySlot?Profile.Gear.FindRef(Hover.Id):Hover.Id);
        if(!BySlot&&!D)return false;
        const FName Part=BySlot?Hover.Id:D->Slot;
        const FName Worn=Profile.Gear.FindRef(Part);
        const FString Position=Name(Game.Slots,Part);
        const float Width=FMath::Min(536.f,Middle-18);
        const float X=Half-Width*.5f;
        Plate(X,723,Width,62,Edge,Ink,11);
        if(D)FMark(*this,X+35,754,52).Item(D->Id,D->Slot,D->Type);
        else FMark(*this,X+35,754,45).Item(Part,Part,"cloth");
        const FString Caption=Position+TEXT("   /   ")+(D?D->Name(Portuguese):FString(YARD("Empty","Vazio")));
        Label(Caption,X+73,742,20.5f,Folio::Polished()?Ivory:Gold,Width-86);
        FString Description;
        if(BySlot)
        {
            const auto* Weapon=Game.Items.Find(Profile.Gear.FindRef("weapon"));
            if(Folio::Polished()&&Part=="shield"&&Weapon&&Weapon->Hands==2)
                Description=Weapon->Name(Portuguese)+YARD(" uses both hands"," ocupa as duas mãos");
            else if(const auto* Slot=Game.Slots.Find(Part))Description=Slot->Description(Portuguese);
            Description+=TEXT("    ·    ");
            if(Menu.Keyboard)Description+=Menu.Controller?TEXT("A   "):TEXT("Enter   ");
            Description+=Menu.Socket==Part?YARD("Show all","Ver tudo"):YARD("See items","Ver itens");
        }
        else if(Worn==D->Id)Description=YARD("Currently equipped","Em uso");
        else
        {
            FYardProfile Preview=Profile;
            Preview.Locked=false;
            Preview.Owned.AddUnique(D->Id);
            if(Game.Trial(Preview,"equip",D->Id))
            {
                const auto Sample=Game.Attributes(Preview);
                const FString To=Folio::Polished()?TEXT(" → "):TEXT(" > ");
                if(Part=="weapon")
                    Description=(Folio::Polished()?YARD("Physical hit ","Dano físico "):YARD("Damage ","Dano "))+Number(Now.Damage,1)+To+Number(Sample.Damage,1)+
                        YARD("    ·    Block ","    ·    Bloqueio ")+Number(100*Now.Block)+TEXT("%")+To+Number(100*Sample.Block)+TEXT("%");
                else if(Part=="charm")Description=D->Description(Portuguese);
                else Description=YARD("Armour ","Armadura ")+Number(Now.Armor)+To+Number(Sample.Armor)+
                        YARD("    ·    Load ","    ·    Carga ")+Number(Now.Weight,1)+To+Number(Sample.Weight,1)+TEXT(" kg");
            }
            else Description=Part=="shield"?YARD("A shield needs a free hand","O escudo requer uma mão livre"):
                YARD("That load exceeds capacity","Esse peso ultrapassa o limite");
        }
        Label(Description,X+73,766,17.5f,Mist,Width-86);
        return true;
    }

    void PresetSwitch(float Centre,float Width)
    {
        const float X=Centre-.5f*Width;
        const FString Current=YARD("Current","Atual");
        const FString Trial=YARD("Preset","Padrão");
        const FString Key=Menu.Controller?TEXT("View"):Portuguese?TEXT("Espaço"):TEXT("Space");
        const float Cap=Measure(Key,16)+14;
        const float Span=(Width-Cap-12)*.5f;
        Rect(X,101,Width,41,Ink);
        Folio::Border(*this,X,101,Width,41,Brass);
        for(int32 I=0;I<2;++I)
        {
            const bool Selected=Menu.Restored==(I==0);
            const float A=X+Span*I;
            const bool Hot=Target(A,101,Span,41,{"compare",I?FName("preview"):FName("worn")});
            if(Hot||Selected)Rect(A+1,102,Span-2,39,Fade(Folio::Foil,Hot?.18f:.09f));
            if(Selected)Rect(A+6,139,Span-12,3,Folio::Foil);
            if(Hot)Folio::Border(*this,A,101,Span,41,Light);
            Mid(I?Trial:Current,A+Span*.5f,121,19,Selected||Hot?Ivory:Mist,Span-10);
        }
        const bool Hot=Target(X+2*Span,101,Cap+12,41,{"compare"});
        Keycap(Key,X+Width-Cap*.5f-6,121,Cap,Hot?Light:Ivory);
    }
    void Stage()
    {
        const bool Gear=Menu.Tab=="gear";
        // Above the narrow fighter there is room for a full second row.
        // Keep the class, inspection and gallery labels at reading size.
        const float Extra=Folio::Polished()&&Gear?FMath::Min(Spare()*.38f,64.f):0.f;
        const bool Raised=Extra>=42.f;
        const float RowY=Raised?75.f-.5f*Extra:101.f;
        const float Space=Raised?FMath::Max(660.f,Middle):Middle;
        const float Tool=Gear?FMath::Min(312.f,.551f*Space):0.f;
        const float Width=FMath::Min(302.f,Space-(Gear?Tool+46.f:128.f));
        const float Centre=Half-(Gear?(Tool+10)*.5f:0.f);
        const bool Preview=Trying&&!Menu.Restored&&(Menu.Tab=="gear"||Menu.Tab=="train");
        if(Folio::Polished()&&Trying&&Menu.Tab=="train"&&!Game.HuntPreview())
            PresetSwitch(Centre,Width);
        else if(!Game.HuntPreview())
        {
            const FString Title=Class(Preview?Peek.Build:Profile.Build);
            FString Tag=Profile.Locked?YARD("PAUSED","PAUSA"):Preview?YARD("PREVIEW","PRÉVIA"):
                MidBout()?YARD("NEXT BOUT","PRÓXIMA LUTA"):YARD("CLASS","CLASSE");
            if(Folio::Polished())Tag=Profile.Locked?YARD("Paused","Pausa"):
                MidBout()?YARD("Next bout","Próxima luta"):YARD("Class","Classe");
            const bool Hot=Target(Centre-.5f*Width,RowY,Width,41,{"tab","train",2});
            if(Folio::On())
            {
                Rect(Centre-.5f*Width,RowY,Width,41,Folio::Indigo);
                Folio::Border(*this,Centre-.5f*Width,RowY,Width,41,Hot?(Folio::Polished()?Light:Gold):Brass);
            }
            else Plate(Centre-.5f*Width,RowY,Width,41,Hot?Light:Edge,Ink,16);
            const FString LineText=Tag+TEXT("  ·  ")+Title;
            if(Hot)Mid(YARD("Choose a class","Escolher classe"),Centre-7,RowY+20,19.5f,Ivory,Width-30);
            else if(Measure(LineText,19.5f)<=Width-30)Mid(LineText,Centre-7,RowY+20,19.5f,Folio::Polished()?Light:Gold,Width-30);
            else
            {
                Mid(Tag,Centre-7,RowY+10,15,Gold,Width-30);
                Mid(Title,Centre-7,RowY+29,19,Ivory,Width-30);
            }
            const float Arrow=Centre+Width*.5f-14;
            Line(Arrow-3,RowY+15,Arrow+2,RowY+20,Gold,1.7f);
            Line(Arrow+2,RowY+20,Arrow-3,RowY+25,Gold,1.7f);
        }
        if(Gear)
        {
            const float HalfTool=(Tool-7)*.5f;
            const bool Compact=Folio::Polished()&&HalfTool<133;
            const FString Caption=Menu.Inspecting?(Compact?YARD("Full","Geral"):YARD("Full view","Corpo inteiro")):
                Compact?TEXT("Zoom"):YARD("Inspect","Examinar");
            Button(Centre+Width*.5f+10,RowY,HalfTool,41,Prompt(Caption,TEXT("R"),TEXT("R3")),
                {"inspect",NAME_None},Menu.Inspecting,false,Menu.Selected.IsNone());
            Button(Centre+Width*.5f+17+HalfTool,RowY,HalfTool,41,
                Prompt(YARD("Gallery","Galeria"),TEXT("F8"),TEXT("Menu")),{"gallery",NAME_None});
            Sockets();
        }
        if(Game.HuntPreview())HuntRibbon();
        else if(Menu.Tab=="train")ClassRibbon();
        if(Menu.Tab=="spells")SpellRibbon();
        if(Context())return;
        if(Folio::Polished()&&Menu.Tab=="train"&&Trying&&!Game.HuntPreview())
        {
            const float Size=FMath::Min(516.f,Middle-20);
            const bool Reset=Target(Half-Size*.5f,742,Size,39,{"view",NAME_None});
            TArray<FString> Changes;
            FName Slot;
            int32 Pieces=0,Bindings=0;
            for(const auto& Part:Game.Slots)
                if(Peek.Gear.FindRef(Part.Key)!=Profile.Gear.FindRef(Part.Key)){++Pieces;Slot=Part.Key;}
            for(int32 I=0;I<Peek.Spells.Num();++I)
                if(!Profile.Spells.IsValidIndex(I)||Profile.Spells[I]!=Peek.Spells[I])++Bindings;
            if(Pieces==1)Changes.Add(Name(Game.Items,Profile.Gear.FindRef(Slot))+TEXT(" → ")+Name(Game.Items,Peek.Gear.FindRef(Slot)));
            else if(Pieces)Changes.Add(Number(Pieces)+YARD(" gear changes"," peças alteradas"));
            if(Bindings)Changes.Add(Number(Bindings)+(Bindings==1?YARD(" spell key"," tecla de feitiço"):YARD(" spell keys"," teclas de feitiço")));
            if(Peek.Talents!=Profile.Talents)Changes.Add(YARD("New talents","Novos talentos"));
            Rect(Half-Size*.5f,742,Size,39,Fade(Ink,.97f));
            Mid(Reset?FString(YARD("Reset view","Restaurar visão")):FString::Join(Changes,TEXT("   ·   ")),
                Half,762,19,Reset?Light:Ivory,Size-22);
        }
        else if(Game.Feedback>0&&!Game.Notice.IsEmpty()&&(!Folio::Polished()||Menu.Purchase.IsNone()))
        {
            if(Folio::Polished())Rect(Half-Middle*.45f,735,Middle*.9f,49,Fade(Ink,.95f));
            else Plate(Half-Middle*.45f,735,Middle*.9f,49,Honey,Ink,16);
            Mid(Game.Notice,Half,760,21,Light,Middle*.9f-32);
        }
        else
        {
            const float Size=FMath::Min(408.f,Middle-20);
            const bool HotReset=Target(Half-Size*.5f,742,Size,39,{"view",NAME_None});
            Plate(Half-Size*.5f,742,Size,39,HotReset?Gold:Edge,Ink,15);
            const FString Camera=Menu.Controller&&Menu.Tab=="train"&&Folio::Iron()?
                YARD("RS   Orbit   /   Menu   Study","RS   Girar   /   Menu   Estudo"):
                Menu.Controller?YARD("Right stick   /   Turn and zoom","Analógico direito   /   Girar e aproximar"):
                Menu.Keyboard?YARD("A D   Turn    /    W S   Zoom    /    F7   Study","A D   Girar    /    W S   Zoom    /    F7   Estudo"):
                YARD("Drag to turn    /    Scroll to zoom    /    F7   Study","Arraste para girar    /    Roda para zoom    /    F7   Estudo");
            Mid(HotReset?FString(YARD("Reset view","Restaurar visão")):Camera,Half,762,18.5f,HotReset?Gold:Mist,Size-30);
        }
    }

    void Sockets()
    {
        // Left and right refer to the viewer. The weapon follows the actor's
        // right hand. Keep the face, chest and both silhouettes unobstructed.
        struct FSocket { FName Part,Pin;int32 Sign;float Y,Height,Offset; };
        const FSocket Row[]={
            {"head","uiHead",-1,183,196,27},{"charm","uiCharm",1,220,276,24},
            {"torso","uiTorso",-1,311,305,66},{"hands","uiHands",1,349,375,94},
            {"weapon","uiWeapon",-1,439,341,122},{"shield","shield",1,477,375,89},
            {"legs","uiLegs",-1,574,561,55},{"feet","uiFeet",1,623,675,46}
        };
        const float Inset=FMath::Min(75.f,Middle*.105f);
        const float Box=FMath::Clamp(Inset*.94f,54.f,68.f);
        const float Room=FMath::Min(130.f,2*Inset-4);
        const auto* Chosen=Game.Items.Find(Menu.Selected);
        const bool Preview=Trying&&!Menu.Restored;
        bool Hovering=Menu.Keyboard&&Menu.Focus.Op=="socket";
        if(!Menu.Keyboard)for(const auto& S:Row)
        {
            const float X=Half+S.Sign*(Middle*.5f-Inset);
            if(FMath::Abs(Menu.PointerX-X)<=Room*.5f&&Menu.PointerY>=S.Y-Box*.5f&&Menu.PointerY<S.Y+Box*.5f+32)
                Hovering=true;
        }
        for(const FSocket& S:Row)
        {
            const float X=Half+S.Sign*(Middle*.5f-Inset),Y=S.Y;
            const auto* Current=Game.Items.Find(Profile.Gear.FindRef(S.Part));
            const auto* Fitted=Preview?Game.Items.Find(Peek.Gear.FindRef(S.Part)):Current;
            const bool Stowed=Preview&&Current&&!Fitted;
            const auto* Item=Folio::Polished()&&!Stowed?Current:Fitted;
            const auto* Arm=Game.Items.Find(Profile.Gear.FindRef("weapon"));
            const bool Blocked=Folio::Polished()&&S.Part=="shield"&&Arm&&Arm->Hands==2;
            const bool Hot=Target(X-Room*.5f,Y-Box*.5f,Room,Box+32,{"socket",S.Part});
            const bool Active=Menu.Socket==S.Part||(Chosen&&Chosen->Slot==S.Part);
            const auto C=Hot?Ivory:Active?(Folio::Polished()?Light:Gold):Item?Mist:Smoke;
            const auto Border=Hot?Light:Active?Honey:Edge;
            const bool PinVisible=Hot||(Active&&!Hovering);
            if(PinVisible&&Menu.CloseBlend<.08f&&FMath::Abs(Game.PreviewYaw)<28&&FMath::Abs(Game.PreviewZoom-1)<.16f)
            {
                const float A=X-S.Sign*((Folio::On()?Room:Box)*.5f+5);
                float B=Half+S.Sign*S.Offset,H=S.Height;
                if(Game.Arms)
                {
                    const FVector Pin=Game.Arms->Socket(0,S.Pin);
                    if(!Pin.IsNearlyZero())
                    {
                        // Resolve the holding hand as well as the blade. A long
                        // blade tip may lie off screen or under a neighbouring slot.
                        FVector Point=Pin;
                        if(S.Part=="weapon")
                        {
                            const auto* Weapon=Game.Items.Find(Game.Fighters[0].Weapon());
                            const FVector Hand=Game.Arms->Socket(0,Weapon&&Weapon->Family=="bow"?"left":"right");
                            if(!Hand.IsNearlyZero())Point=FMath::Lerp(Hand,Pin,.37);
                        }
                        const FVector Pos=Hud.Project(Point);
                        B=(float(Pos.X)-Left)/Scale;
                        H=(float(Pos.Y)-Top)/Scale;
                    }
                }
                const bool Clear=S.Sign*(A-B)>38&&FMath::Abs(B-Half)<Middle*.42f&&H>145&&H<728;
                const bool Held=S.Part!="shield"||Fitted;
                if(Clear&&Held)
                {
                    const float D=FMath::Lerp(A,B,.32f);
                    const auto Guide=Fade(Folio::Polished()?Light:Gold,Hot?.99f:.86f);
                    Line(A,Y,D,Y,Fade(Ink,.58f),3.9f);
                    Line(D,Y,B,H,Fade(Ink,.58f),3.9f);
                    Line(A,Y,D,Y,Guide,1.4f);
                    Line(D,Y,B,H,Guide,1.4f);
                    Diamond(B,H,Hot?6.f:3.5f,Ink);
                    Diamond(B,H,Hot?4.f:2.2f,Guide);
                }
            }
            if(Folio::Polished())
            {
                const float A=X-Room*.5f,B=Y-Box*.5f;
                Gradient(A,B,Room,Box+32,Fade(Active?Folio::Lapis:Slate,.94f),Fade(Ink,.93f));
                Folio::Lip(*this,A,B,Room,Box+32,true);
                if(Active)Rect(A+(S.Sign<0?Room-3:0.f),B,3,Box+32,Light);
                if(Hot)Folio::Border(*this,A,B,Room,Box+32,Light,2.f);
            }
            else if(Folio::Iron())
            {
                const float A=X-Room*.5f,B=Y-Box*.5f;
                Gradient(A,B,Room,Box+32,Active?Pigment(0x462220,.97f):Fade(Slate,.91f),Fade(Ink,.95f));
                Folio::Border(*this,A,B,Room,Box+32,Hot?Ivory:Active?Folio::Foil:Edge,Hot?1.7f:1.f);
                if(Active)Rect(A+1,B+Box+29,Room-2,3,Folio::Wax);
            }
            else if(Folio::On())
            {
                const float A=X-Room*.5f,B=Y-Box*.5f;
                Rect(A,B,Room,Box+32,Fade(Folio::Indigo,Hot?.99f:.89f));
                if(Active)Gradient(A,B,Room,Box+32,Folio::Lapis,Folio::Indigo);
                Folio::Border(*this,A,B,Room,Box+32,Hot?Light:Active?Gold:Fade(Brass,.85f),Hot||Active?1.9f:1.f);
                if(Active)
                {
                    const float Outside=A+(S.Sign==1?Room-5:0);
                    Rect(Outside,B,5,Box+32,Folio::Wax);
                    Diamond(Outside+2.5f,Y,4,Gold);
                }
                Arc(X,Y+2,Box*.43f,-65,65,Fade(Brass,.72f),1,14);
                Arc(X,Y+2,Box*.43f,115,245,Fade(Brass,.72f),1,14);
            }
            else
            {
                Disk(X,Y,Box*.86f,Fade(Ink,.86f),Fade(Ink,0),12);
                Plate(X-Box*.5f,Y-Box*.5f,Box,Box,Border,Active?Pigment(0x433621):Ink,10,Hot||Active?2.f:1.2f);
            }
            if(Item)FMark(*this,X,Y,Box*.88f).Item(Item->Id,Item->Slot,Item->Type);
            else if(Stowed)
            {
                FMark(*this,X,Y,Box*.79f).Item(Current->Id,Current->Slot,Current->Type);
                Cut(X-Box*.5f+3,Y-Box*.5f+3,Box-6,Box-6,Fade(Ink,.65f),Fade(Ink,.74f),8);
                Line(X-Box*.28f,Y+Box*.28f,X+Box*.28f,Y-Box*.28f,Down,2.4f);
            }
            else if(Blocked)
            {
                FMark(*this,X,Y,Box*.77f).Item(Arm->Id,Arm->Slot,Arm->Type);
                Rect(X-Box*.42f,Y-Box*.42f,Box*.84f,Box*.84f,Fade(Ink,.24f));
            }
            else
            {
                FMark(*this,X,Y,Box*.72f).Item(S.Part,S.Part,"cloth");
                Cut(X-Box*.5f+3,Y-Box*.5f+3,Box-6,Box-6,Fade(Ink,.57f),Fade(Ink,.74f),8);
                Line(X-6,Y,X+6,Y,Gold,2);
                Line(X,Y-6,X,Y+6,Gold,2);
            }
            if(Active&&!Folio::On())Diamond(X,Y-Box*.5f,4,Gold);
            FString Part=Name(Game.Slots,S.Part);
            // The hover/focus context still names the full equipment slot.
            if(Folio::On()&&Room<96.f)
            {
                if(S.Part=="weapon")Part=YARD("Weapon","Arma");
                if(S.Part=="shield")Part=YARD("Shield","Escudo");
            }
            if(Blocked)Part=YARD("Two hands","Duas mãos");
            const float Size=Folio::Polished()?18.5f:17.5f;
            const float Tag=FMath::Min(Room,Measure(Part,Size)+22);
            const float TextY=Y+Box*.5f+15;
            if(!Folio::On())Cut(X-Tag*.5f,TextY-13,Tag,26,Fade(Ink,.97f),Fade(Ink,.9f),7);
            Mid(Part,X,TextY,Size,C,Tag-12);
        }
    }
    void InventoryTitle()
    {
        const auto* Offer=Folio::Polished()&&Menu.Market?Game.Items.Find(Menu.Selected):nullptr;
        const bool Affordable=Offer&&Offer->Price<=Profile.Coins&&!Profile.Locked;
        FString Purse=Number(Profile.Coins);
        if(Affordable)Purse+=TEXT("  →  ")+Number(Profile.Coins-Offer->Price);
        const float Digits=Affordable?FMath::Min(Inside*.39f,Measure(Purse,23.5f)+2):53.f;
        Label(YARD("Inventory","Inventário"),L,140,32,Ivory,Affordable?Inside-Digits-41:Inside*.63f);
        FMark(*this,L+Inside-Digits-16,139,30).Coin();
        End(Purse,L+Inside,139,23.5f,Gold,Digits);
        const float Width=(Inside-6)*.5f;
        const bool Iron=Folio::Polished(),SoldOut=Iron&&!Menu.HasStock(Game);
        const FString Owned=YARD("Owned","Meus itens"),Trade=YARD("Merchant","Mercador");
        Button(L,171,Width,39,Iron&&Menu.Market?Prompt(Owned,TEXT("Q"),TEXT("LT")):Owned,{"market",NAME_None,0},!Menu.Market);
        const auto Stock=SoldOut?FString(YARD("Sold out","Esgotado")):Iron&&!Menu.Market?Prompt(Trade,TEXT("Q"),TEXT("LT")):Trade;
        Button(L+Width+6,171,Width,39,Stock,{"market",NAME_None,1},Menu.Market,false,SoldOut);
        if(!Menu.ReturnShield.IsNone())
        {
            Button(L,222,Inside,39,YARD("One hand   /   Back to shield","Uma mão   /   Voltar ao escudo"),{"backshield"},true);
            return;
        }
        if(!Menu.Socket.IsNone())
        {
            Button(L,222,Inside,39,Name(Game.Slots,Menu.Socket)+TEXT("     /     ")+YARD("Show all","Ver tudo"),{"filter",NAME_None},true);
            return;
        }
        const FName Filters[]={NAME_None,"weapon","shield","armor","charm"};
        const TCHAR* Names[]={YARD("All","Tudo"),YARD("Arms","Armas"),YARD("Shields","Escudos"),YARD("Armour","Armadura"),YARD("Seals","Selos")};
        const float Parts[]={.135f,.181f,.23f,.255f,.199f};
        float X=L;
        for(int32 I=0;I<5;++I)
        {
            const float Span=Inside*Parts[I];
            const bool Hot=Target(X,219,Span,44,{"filter",Filters[I]});
            const bool On=Menu.Filter==Filters[I];
            if(Folio::On()&&Hot)Folio::Border(*this,X,219,Span,44,Fade(Iron?Light:Gold,.76f));
            Mid(Names[I],X+.5f*Span,239,18.5f,Hot?Ivory:On?(Iron?Light:Gold):Mist,Span-6);
            if(Hot||On)HotRule(X+3,258,Span-6);
            X+=Span;
        }
    }
    void Check(float X,float Y)
    {
        Diamond(X,Y,11,Fade(Up,.15f));
        Line(X-6,Y-1,X-1,Y+4,Up,2.8f);
        Line(X-1,Y+4,X+7,Y-5,Up,2.8f);
    }
    bool Choice(FName Id,float Y,float H)
    {
        const bool Picked=Id==Menu.Selected;
        const bool Hot=Target(L-7,Y,Inside+14,H,{"pick",Id});
        if(Folio::On())
        {
            Folio::Row(*this,L-7,Y,Inside+14,H,Picked,Hot);
            return Hot||Picked;
        }
        if(Picked||Hot)
        {
            const FTint C=Picked?Gold:Mist;
            Gradient(L-7,Y+1,Inside+14,H-2,Fade(C,Picked?.17f:.1f),Fade(C,.015f),true);
            Rect(L-7,Y+2,3,H-4,C);
            if(Hot)Rect(L+Inside+5,Y+5,2,H-10,Light);
        }
        Rect(L,Y+H,Inside,1,Fade(Edge,.45f));
        return Hot||Picked;
    }
    void Inventory()
    {
        InventoryTitle();
        if(Menu.Grid()&&!Menu.Entries.IsEmpty()){IronStock();return;}
        const float RowHeight=61,Start=272;
        const int32 Count=Menu.Entries.Num();
        for(int32 I=0;I<Menu.PageRows;++I)
        {
            const int32 N=Menu.First+I;
            if(!Menu.Entries.IsValidIndex(N))break;
            const FName Id=Menu.Entries[N];
            const auto* Item=Game.Items.Find(Id);
            if(!Item)continue;
            const float Y=Start+I*RowHeight;
            const bool Lit=Choice(Id,Y,RowHeight);
            const bool Equipped=Profile.Gear.FindRef(Item->Slot)==Id;
            FMark(*this,L+28,Y+30,51).Item(Id,Item->Slot,Item->Type);
            Label(Item->Name(Portuguese),L+61,Y+20,21.5f,Lit?Gold:Ivory,Inside-(Menu.Market?134:88));
            FString Caption;
            if(Item->Slot=="weapon")
                Caption=Number(Item->Damage)+TEXT("  ")+Element(Item->Type)+TEXT("   /   ")+
                    (Item->Hands==2?YARD("Two hands","Duas mãos"):YARD("One hand","Uma mão"));
            else Caption=Name(Game.Slots,Item->Slot)+TEXT("   /   ")+Element(Item->Type);
            Label(Caption,L+61,Y+43,17.5f,Mist,Inside-(Menu.Market?130:82));
            if(Equipped)Check(L+Inside-9,Y+30);
            else if(Item->Price<0)Star(L+Inside-10,Y+30,10,Gold);
            else if(Menu.Market)
            {
                FMark(*this,L+Inside-48,Y+29,21).Coin();
                End(Number(Item->Price),L+Inside,Y+29,19,Profile.Coins>=Item->Price?Gold:Down,36);
            }
        }
        const float Track=RowHeight*Menu.PageRows;
        if(Count>Menu.PageRows)
        {
            const float Unit=Track/Count;
            Rect(L+Inside+12,Start,2,Track,Edge);
            Rect(L+Inside+11,Start+Menu.First*Unit,4,Menu.PageRows*Unit,Honey);
        }
        if(Count==0)
        {
            FMark(*this,L+Inside*.5f,394,86).Signet();
            Paragraph(Menu.Market?YARD("No more items here. Try another category.","Sem mais itens aqui. Escolha outra categoria."):
                YARD("Nothing here yet. Visit the merchant.","Nada aqui. Visite o mercador."),
                L+Inside*.5f,473,Inside-30,21,Mist,3,true);
            Button(L+32,570,Inside-64,46,Folio::Polished()&&Menu.Market?YARD("Show all stock","Ver todo o estoque"):
                YARD("Show all","Ver tudo"),{"filter",NAME_None,1});
        }
        const FString Weight=Number(Now.Weight,1)+TEXT(" / ")+Number(Now.Capacity)+TEXT(" kg");
        Label(Weight,L,741,18.5f,Now.Weight>Now.Capacity?Down:Mist,Inside*.47f);
        const float Unit=FMath::Clamp(Now.Weight/FMath::Max(Now.Capacity,1.f),0.f,1.f);
        Rect(L,759,Inside*.45f,4,Slate);
        Rect(L,759,Inside*.45f*Unit,4,Now.Weight>Now.Capacity?Rose:Honey);
        const float EndX=L+Inside;
        if(Count>Menu.PageRows)
        {
            Button(EndX-139,723,34,42,TEXT("<"),{"scroll",NAME_None,-Menu.PageRows},false,false,Menu.First==0);
            Mid(Number(Menu.First+1)+TEXT("-")+Number(FMath::Min(Menu.First+Menu.PageRows,Count))+TEXT("/")+Number(Count),EndX-70,744,17.5f,Mist,65);
            Button(EndX-34,723,34,42,TEXT(">"),{"scroll",NAME_None,Menu.PageRows},false,false,Menu.First+Menu.PageRows>=Count);
        }
        else End(Number(Count)+(Count==1?YARD(" item"," item"):YARD(" items"," itens")),EndX,744,18,Mist,Inside*.42f);
    }
    void Insignia(FName Id,float Y,FTint Color)
    {
        const float X=R+Inside*.5f;
        Disk(X,Y,92,Fade(Color,.17f),Fade(Color,0),24);
        Arc(X,Y,61,-73,73,Edge,1.2f,21);
        Arc(X,Y,61,107,253,Edge,1.2f,21);
        Arc(X,Y,65,-21,21,Color,1.35f,8);
        Arc(X,Y,65,159,201,Color,1.35f,8);
        for(const int32 I:{-1,1})
        {
            const float A=X+I*74,B=X+I*Inside*.43f;
            Diamond(A,Y,3.5f,Color);
            Line(A,Y,B,Y,Edge);
            Diamond(B,Y,2.3f,Brass);
        }
        if(Menu.Tab=="talents")FMark(*this,X,Y,99).Talent(Id);
        else if(Menu.Tab=="spells")FMark(*this,X,Y,106).Spell(Id);
        else if(const auto* D=Game.Items.Find(Id))FMark(*this,X,Y,113).Item(D->Id,D->Slot,D->Type);
    }
    void Comparison(float Y,const FString& S,float Value,float Proposed,int32 Digits=0,const FString& Suffix=TEXT(""),bool Lower=false)
    {
        const float EdgeX=R+Inside;
        if(Menu.Tab=="gear"&&Folio::On())
        {
            const FString FirstValue=Number(Value,Digits)+Suffix;
            const FString TrialValue=Number(Proposed,Digits)+Suffix;
            const bool Changed=Trying&&FirstValue!=TrialValue;
            const auto Tint=Changed?((Proposed>Value)!=Lower?Folio::Verdigris:Folio::Iron()?Down:Folio::Rubric):Folio::Script;
            if(Folio::Polished())
            {
                Label(S,R,Y,19,Changed?Ivory:Mist,Inside*(Trying?.43f:.65f));
                if(!Trying){End(FirstValue,EdgeX,Y,20,Ivory,Inside*.32f);return;}
                End(FirstValue,R+Inside*.685f,Y,19,Mist,Inside*.24f);
                if(Changed)
                {
                    const float A=R+Inside*.735f;
                    const float D=Proposed>Value?5.f:-5.f;
                    Line(A,Y+D,A,Y-D,Tint,1.6f);
                    Line(A-3.5f,Y,A,Y-D,Tint,1.6f);
                    Line(A+3.5f,Y,A,Y-D,Tint,1.6f);
                }
                End(TrialValue,EdgeX,Y,20,Changed?Tint:Smoke,Inside*.237f);
                return;
            }
            if(Changed)Rect(R+Inside*.715f,Y-12,Inside*.285f,25,Fade(Tint,.08f));
            Label(S,R+4,Y,18.5f,Folio::Script,Inside*.425f);
            End(FirstValue,R+Inside*.687f,Y,18.5f,Folio::Sepia,Inside*.236f);
            if(Trying)
            {
                if(Changed)
                {
                    const float A=R+Inside*.737f;
                    const float D=Proposed>Value?4.f:-4.f;
                    Line(A-3,Y+D*.5f,A,Y-D*.5f,Tint,1.6f);
                    Line(A+3,Y+D*.5f,A,Y-D*.5f,Tint,1.6f);
                }
                End(TrialValue,EdgeX-4,Y,19.5f,Tint,Inside*.229f);
            }
            else End(TEXT("—"),EdgeX-4,Y,17,Folio::Sepia,Inside*.23f);
            return;
        }
        Label(S,R,Y,19.5f,Mist,Inside*.47f);
        const FString First=Number(Value,Digits)+Suffix;
        if(Trying)
        {
            End(First,EdgeX-Inside*.27f,Y,19,Smoke,Inside*.24f);
            const float A=EdgeX-Inside*.219f;
            const FString Last=Number(Proposed,Digits)+Suffix;
            const FTint C=First==Last?Ivory:(Proposed>Value)!=Lower?Up:Down;
            Line(A-3,Y-4,A+1,Y,C,1.6f);
            Line(A+1,Y,A-3,Y+4,C,1.6f);
            End(Last,EdgeX,Y,20.5f,C,Inside*.19f);
        }
        else End(First,EdgeX,Y,20.5f,Ivory,Inside*.48f);
    }
    void CompareHeader(bool Confirm)
    {
        const float NowX=R+Inside*.685f,EdgeX=R+Inside;
        const bool Interactive=Trying&&!Confirm;
        const float A=R+Inside*.45f,B=R+Inside*.735f;
        Rect(R-5,401,Inside+10,31,Fade(Folio::Foil,.073f));
        if(Interactive)
        {
            const FString Key=Menu.Controller?TEXT("View"):Portuguese?TEXT("Espaço"):TEXT("Space");
            const float Cap=Measure(Key,16)+12;
            const bool Swap=Target(R-5,401,A-R+5,31,{"compare"});
            Label(YARD("Compare","Comparar"),R,416,18,Swap?Light:Ivory,A-R-Cap-9);
            Keycap(Key,A-Cap*.5f-2,416,Cap,Swap?Light:Mist);
            if(Swap)Folio::Border(*this,R-5,401,A-R+5,31,Light);
            const bool HoverWorn=Target(A,401,B-A,31,{"compare","worn"});
            const bool HoverTrial=Target(B,401,EdgeX+5-B,31,{"compare","preview"});
            if(HoverWorn||HoverTrial)Folio::Border(*this,HoverWorn?A:B,401,HoverWorn?B-A:EdgeX+5-B,31,Light);
            const float OnBody=Menu.Restored?NowX:EdgeX;
            Rect(OnBody-Inside*.18f,430,Inside*.18f,2,Folio::Foil);
        }
        else Label(Class(Profile.Build),R,416,18,Mist,Inside*.42f);
        if(Trying)End(YARD("Now","Atual"),NowX,416,18,Menu.Restored?Ivory:Mist,Inside*.22f);
        End(Trying?YARD("Preview","Prévia"):YARD("Now","Atual"),EdgeX,416,18,Trying&&Menu.Restored?Mist:Ivory,Inside*.24f);
    }
    void Stats(const FYardItem& D)
    {
        const bool Weapon=D.Slot=="weapon";
        const bool Iron=Folio::Polished();
        const float Y=Iron?446.f:Folio::On()?460.f:435.f,Step=Iron?29.f:Folio::On()?27.7f:31.f;
        if(D.Slot=="charm")
        {
            if(D.Id=="fare"||Profile.Gear.FindRef("charm")=="fare")
            {
                Comparison(Y,YARD("Resistance","Resistência"),Now.Resist*100,Then.Resist*100,0,TEXT("%"));
                Comparison(Y+Step,YARD("Parry mana","Mana ao aparar"),Profile.Gear.FindRef("charm")=="fare"?10.f:0.f,
                    Peek.Gear.FindRef("charm")=="fare"?10.f:0.f);
                Comparison(Y+2*Step,YARD("Health","Vida"),Now.HP,Then.HP);
                Comparison(Y+3*Step,YARD("Poise","Firmeza"),Now.Poise,Then.Poise,1);
                Comparison(Y+4*Step,TEXT("Mana"),Now.Mana,Then.Mana);
                Comparison(Y+5*Step,YARD("Stamina","Vigor"),Now.Stamina,Then.Stamina);
                return;
            }
            if(D.Id=="balance"||Profile.Gear.FindRef("charm")=="balance")
            {
                Comparison(Y,YARD("Poise","Firmeza"),Now.Poise,Then.Poise,1);
                Comparison(Y+Step,YARD("Guard cost","Custo de guarda"),Now.GuardCost*100,Then.GuardCost*100,0,TEXT("%"),true);
            }
            else
            {
                Comparison(Y,YARD("Health","Vida"),Now.HP,Then.HP);
                Comparison(Y+Step,YARD("Health /s","Vida /s"),Now.HPRegen,Then.HPRegen,1);
            }
            Comparison(Y+2*Step,TEXT("Mana"),Now.Mana,Then.Mana);
            Comparison(Y+3*Step,TEXT("Mana /s"),Now.ManaRegen,Then.ManaRegen,1);
            Comparison(Y+4*Step,YARD("Stamina","Vigor"),Now.Stamina,Then.Stamina);
            Comparison(Y+5*Step,YARD("Stamina /s","Vigor /s"),Now.StaminaRegen,Then.StaminaRegen,1);
        }
        else if(Weapon)
        {
            Comparison(Y,Iron?YARD("Physical hit","Dano físico"):YARD("Damage","Dano"),Now.Damage,Then.Damage,1);
            const auto* Arm=Game.Items.Find(Profile.Gear.FindRef("weapon"));
            const bool Magic=Iron&&Arm&&(D.Magic>0||Arm->Magic>0);
            if(Magic)
            {
                const auto OnHit=[&](const FYardItem& Item)->FString
                {
                    if(Item.Magic<=0)return YARD("None","Nenhum");
                    return TEXT("+")+Number(Item.Magic)+TEXT(" ")+Element(Item.Element);
                };
                const auto Gain=Trying&&D.Magic!=Arm->Magic;
                Label(YARD("On hit","Ao acertar"),R,Y+Step,19,Ivory,Inside*.39f);
                if(Trying)End(OnHit(*Arm),R+Inside*.685f,Y+Step,19,Mist,Inside*.28f);
                End(OnHit(Trying?D:*Arm),R+Inside,Y+Step,20,Gain?(D.Magic>Arm->Magic?Up:Down):Ivory,Inside*.29f);
            }
            const bool Ranged=Iron&&(D.Family=="bow"||(Arm&&Arm->Family=="bow"));
            const float Base=Magic?Y+Step:Y;
            Comparison(Base+Step,YARD("Strikes /s","Ataques /s"),Now.Speed,Then.Speed,2);
            Comparison(Base+2*Step,Ranged?YARD("Range","Alcance"):YARD("Reach","Alcance"),Now.Reach*.01f,Then.Reach*.01f,2,TEXT(" m"));
            Comparison(Base+3*Step,YARD("Penetration","Perfuração"),Now.Pierce*100,Then.Pierce*100,0,TEXT("%"));
            Comparison(Base+4*Step,YARD("Stamina cost","Custo de vigor"),Now.Cost,Then.Cost,1,TEXT(""),true);
            Comparison(Base+5*Step,YARD("Block","Bloqueio"),Now.Block*100,Then.Block*100,0,TEXT("%"));
        }
        else if(Iron)
        {
            // Put each effect of the piece on the same scale. The load
            // gauge already gives both weights and remaining capacity.
            int32 At=0;
            Comparison(Y+At++*Step,YARD("Armour","Armadura"),Now.Armor,Then.Armor);
            if(D.Slot=="shield")
            {
                Comparison(Y+At++*Step,YARD("Block","Bloqueio"),Now.Block*100,Then.Block*100,0,TEXT("%"));
                Comparison(Y+At++*Step,YARD("Parry window","Tempo p/ aparar"),
                    1000.f*FYardFighter::ParrySeconds(Profile.Gear.FindRef("shield")),
                    1000.f*FYardFighter::ParrySeconds(Peek.Gear.FindRef("shield")),0,TEXT(" ms"));
            }
            else if(!FMath::IsNearlyEqual(Now.Block,Then.Block))
                Comparison(Y+At++*Step,YARD("Block","Bloqueio"),Now.Block*100,Then.Block*100,0,TEXT("%"));
            Comparison(Y+At++*Step,YARD("Poise","Firmeza"),Now.Poise,Then.Poise,1);
            if(D.Slot!="shield"&&(Now.Resist>0||Then.Resist>0))
                Comparison(Y+At++*Step,YARD("Element resist.","Resist. elemental"),Now.Resist*100,Then.Resist*100,0,TEXT("%"));
            Comparison(Y+At++*Step,YARD("Stamina /s","Vigor /s"),Now.StaminaRegen,Then.StaminaRegen,1);
            Comparison(Y+At++*Step,YARD("Move speed","Movimento"),Now.Move*.01f,Then.Move*.01f,2,TEXT(" m/s"));
            Comparison(Y+At*Step,YARD("Strikes /s","Ataques /s"),Now.Speed,Then.Speed,2);
        }
        else
        {
            Comparison(Y,YARD("Armour","Armadura"),Now.Armor,Then.Armor);
            Comparison(Y+Step,YARD("Block","Bloqueio"),Now.Block*100,Then.Block*100,0,TEXT("%"));
            Comparison(Y+2*Step,YARD("Element resist.","Resist. elemental"),Now.Resist*100,Then.Resist*100,0,TEXT("%"));
            Comparison(Y+3*Step,YARD("Move speed","Movimento"),Now.Move*.01f,Then.Move*.01f,2,TEXT(" m/s"));
            Comparison(Y+4*Step,YARD("Strikes /s","Ataques /s"),Now.Speed,Then.Speed,2);
            Comparison(Y+5*Step,YARD("Load","Carga"),Now.Weight,Then.Weight,1,TEXT(" kg"),true);
        }
    }
    // A purchase only moves the item to the pack. Attributes come from the
    // wear trial; prices and eligibility come from separate transaction trials.
    void InventoryLeaf()
    {
        const float X=R+Inside*.5f,EdgeX=R+Inside;
        const auto* D=Game.Items.Find(Menu.Selected);
        if(!D)
        {
            if(Folio::Iron())
            {
                const auto Slot=Menu.Socket.IsNone()?Menu.Filter:Menu.Socket;
                const auto Part=Slot=="armor"?FName("torso"):Slot.IsNone()?FName("weapon"):Slot;
                const auto* Item=Game.Items.Find(Profile.Gear.FindRef(Part));
                if(Item)
                {
                    FMark(*this,X,322,214).Item(Item->Id,Part,Item->Type);
                    Mid(YARD("EQUIPPED","EM USO"),X,467,17,Up,Inside);
                    Mid(Item->Name(Portuguese),X,503,24,Ivory,Inside);
                }
                else FMark(*this,X,345,158).Item(Part,Part,"cloth");
            }
            else Folio::Print(*this,Folio::EPlate::Guard,R+8,137,Inside-16,370,.5f,.4f);
            Mid(YARD("Equipment","Equipamento"),X,556,33,Folio::Script,Inside);
            Folio::TextBlock(*this,YARD("Select a body part to see what fits there.",
                "Escolha uma parte do corpo para ver o que pode usar."),R+12,593,Inside-24,82,21,Folio::Sepia,.5f);
            return;
        }
        const FName Current=Profile.Gear.FindRef(D->Slot);
        const bool Worn=Current==D->Id,Owned=Profile.Owned.Contains(D->Id);
        const bool Purchased=Owned&&D->Price>0&&!Profile.Starter.Contains(D->Id);
        const bool Sale=Purchased&&!Worn;
        const FTarget Sell{"sell",D->Id};
        const bool Confirm=Sale&&Menu.Confirm==Sell;
        const auto Action=Menu.Command(Game);
        const auto* Arm=Game.Items.Find(Profile.Gear.FindRef("weapon"));
        const bool NeedsHand=D->Slot=="shield"&&Arm&&Arm->Hands==2;
        const bool Stowing=D->Hands==2&&!Profile.Gear.FindRef("shield").IsNone();
        const bool Buying=Action.Op=="buy";
        const int32 Owed=Buying?FMath::Max(0,D->Price-Profile.Coins):0;
        FYardProfile After=Profile,AfterSale=Profile;
        const bool CanAct=!Action.Op.IsNone()&&Game.Trial(After,Action.Op,Action.Id);
        const bool CanSell=Sale&&Game.Trial(AfterSale,"sell",D->Id);

        const FString Status=Worn?YARD("WORN","EM USO"):Owned?YARD("IN PACK","NA BOLSA"):YARD("FOR SALE","À VENDA");
        if(Folio::Iron())IronDetails(*D,Status,Worn);
        else
        {
            Label(Status,R+5,139,17,Folio::Rubric,Inside*.43f);
            End(Name(Game.Slots,D->Slot)+TEXT("  ·  ")+Number(D->Weight,2)+TEXT(" kg"),EdgeX-3,139,18,Folio::Sepia,Inside*.54f);
            const float CentreY=218;
            Folio::Band(*this,R+4,CentreY,Inside-8,Folio::Ruling,.87f);
            Disk(X,CentreY,67,Folio::Sepia,Folio::Sepia,48);
            Disk(X,CentreY,65,Folio::Indigo,Folio::Indigo,48);
            Arc(X,CentreY,60,0,360,Brass,1.3f,48);
            for(int32 I:{-1,1})Diamond(X+I*67,CentreY,6,Folio::Foil);
            FMark(*this,X,CentreY,111).Item(D->Id,D->Slot,D->Type);
            Mid(D->Name(Portuguese),X,305,32,Folio::Script,Inside-8);
            FString Detail=D->Description(Portuguese);
            if(D->PlainArmour())Detail=Element(D->Type)+YARD("   ·   Armour ","   ·   Armadura ")+Number(D->Armor);
            Folio::TextBlock(*this,Detail,R+4,326,Inside-8,44,19,Folio::Sepia,.5f);
        }
        if(Folio::Polished())
        {
            Rect(R,364,Inside,1,Folio::Ruling);
            if(Trying||Confirm)
            {
                Label(YARD("Equipped","Em uso"),R,385,19,Mist,Inside*.30f);
                End(Name(Game.Items,Current),EdgeX,385,20,Ivory,Inside*.69f);
            }
            else if(NeedsHand)
            {
                Label(YARD("Both hands","Duas mãos"),R,385,19,Mist,Inside*.34f);
                End(Arm->Name(Portuguese),EdgeX,385,20,Ivory,Inside*.64f);
            }
            else Label(YARD("Current equipment","Equipamento atual"),R,385,21,Ivory,Inside);
            CompareHeader(Confirm);
            Stats(*D);
            Rect(R,638,Inside,1,Folio::Ruling);
        }
        else
        {
            Rect(R,378,Inside,1,Folio::Ruling);
            Label(YARD("Wearing","Em uso"),R+4,398,19,Folio::Script,Inside*.32f);
            End(Name(Game.Items,Current),EdgeX-4,398,20,Folio::Rubric,Inside*.66f);
            Rect(R,416,Inside,28,Fade(Folio::Sepia,.105f));
            Label(TEXT("Total"),R+5,430,17,Folio::Sepia,Inside*.4f);
            End(YARD("Now","Atual"),R+Inside*.687f,430,17,Folio::Sepia,Inside*.22f);
            End(Trying?YARD("If worn","Prévia"):TEXT("—"),EdgeX-4,430,17,Folio::Rubric,Inside*.26f);
            Stats(*D);
            Rect(R,615,Inside,1,Folio::Ruling);
        }

        FString Hint,Note;
        bool Alert=false;
        if(Profile.Locked)
        {
            Hint=YARD("Gear is locked during this bout","Equipamento bloqueado nesta luta");
            Alert=true;
        }
        else if(Owed>0)
        {
            Hint=Portuguese?(Owed==1?TEXT("Falta "):TEXT("Faltam "))+Number(Owed)+(Owed==1?TEXT(" moeda"):TEXT(" moedas")):
                Number(Owed)+(Owed==1?TEXT(" more coin needed"):TEXT(" more coins needed"));
            Alert=true;
        }
        else if(Confirm)
        {
            Hint=YARD("Sell this item?","Vender este item?");
            Alert=true;
        }
        else if(Sale&&!CanSell)
        {
            Hint=YARD("No room in your purse for this sale","Não cabe o valor da venda na bolsa");
            Alert=true;
        }
        else if(NeedsHand)
        {
            Hint=YARD("Equip a one-handed weapon first","Equipe uma arma de uma mão primeiro");
            Alert=true;
        }
        else if(!Worn&&!Trying)
        {
            Hint=YARD("Too heavy to equip","Peso acima do limite para equipar");
            Alert=true;
        }
        else if(Stowing&&Folio::Polished())
        {
            const auto Shield=Name(Game.Items,Profile.Gear.FindRef("shield"));
            Hint=Portuguese?Shield+TEXT(" guardado"):TEXT("Stows ")+Shield;
        }
        else if(Stowing)Hint=YARD("Two hands stow your shield","Usar as duas mãos guarda o escudo");
        else if(Folio::Polished()&&!Menu.ReturnShield.IsNone())
            Hint=YARD("Then choose ","Depois, selecione ")+Name(Game.Items,Menu.ReturnShield);
        else if(Folio::Polished()&&Buying)Hint=YARD("Buy for your pack. Equip separately.","Vai para a bolsa. Equipe depois.");
        else if(Folio::Polished()&&Worn&&Purchased)Hint=YARD("Unequip to sell","Retire para vender");
        else if(Folio::Polished()&&Worn&&D->Slot=="weapon")
            Hint=YARD("Equip another weapon to switch","Equipe outra arma para trocar");
        else if(Folio::Polished())Hint.Reset();
        else if(D->Magic>0)Hint=TEXT("+")+Number(D->Magic)+TEXT("  ")+Element(D->Element);
        else if(D->Slot=="weapon")Hint=Element(D->Type)+TEXT("   ·   ")+(D->Hands==2?YARD("Two hands","Duas mãos"):YARD("One hand","Uma mão"));
        else if(D->Slot=="charm")Hint=YARD("One seal at a time","Um selo por vez");
        else if(D->Slot=="shield")Hint=YARD("Shield block   ","Bloqueio do escudo   ")+Number(D->Block*100)+TEXT("%");
        else if(Buying)Hint=YARD("Buy now, equip from your pack","Compre e equipe pela bolsa");
        else if(Worn&&Purchased)Hint=YARD("Unequip to sell","Retire para vender");
        else Hint=YARD("Armour rating   ","Proteção   ")+Number(D->Armor);

        if(Buying&&Owed>0)Note=YARD("Price  ","Preço  ")+Number(D->Price)+YARD("    ·    Purse  ","    ·    Saldo  ")+Number(Profile.Coins);
        else if(Buying&&CanAct)Note=YARD("Purse after purchase  ","Saldo após a compra  ")+Number(After.Coins);
        else if(Confirm&&CanSell)Note=YARD("Purse after sale  ","Saldo após a venda  ")+Number(AfterSale.Coins);
        else if(Purchased)Note=YARD("Sale value  ","Valor de venda  ")+Number(D->Price*3/5);
        else if(D->Id=="fare")Note=YARD("Earned on the hunt","Conquistado na caçada");
        else if(D->Price<0)Note=YARD("Earned in the city","Conquistado na cidade");
        else if(Owned)Note=YARD("On loan from the yard","Empréstimo do pátio");

        FString Verb=Buying?YARD("Buy","Comprar"):Action.Op=="equip"?YARD("Equip","Equipar"):
            Action.Op=="remove"?YARD("Unequip","Retirar"):YARD("Equipped","Em uso");
        if(Buying)Verb+=TEXT("  ·  ")+Number(D->Price);
        if(CanAct)Verb=Prompt(Verb);
        if(Folio::Polished())
        {
            const float Y=709,Height=52,Width=Inside*.5f-4;
            if(Confirm)
            {
                Mid(YARD("Sell ","Vender ")+D->Name(Portuguese)+TEXT("?"),X,658,20,Light,Inside);
                Mid(Note,X,685,18.5f,Gold,Inside);
                // A second click in the original Sell rectangle cancels.
                // Confirming with the pointer requires a deliberate move.
                const bool Accept=Menu.Focus==Sell;
                const FString Cancel=YARD("Cancel","Cancelar");
                const FString Return=YARD("Sell  ","Vender  ")+Number(AfterSale.Coins-Profile.Coins);
                Button(X+4,Y,Width,Height,Accept?Prompt(Cancel,TEXT("Esc"),TEXT("B")):Prompt(Cancel,TEXT("Enter"),TEXT("A")),{"cancel"});
                Button(R,Y,Width,Height,Accept?Prompt(Return,TEXT("Enter"),TEXT("A")):Return,Sell,false,Accept,!CanSell);
                return;
            }
            if(Buying&&(CanAct||Owed>0))Note.Reset();
            if(Sale&&CanSell)Note.Reset();
            if(NeedsHand)Note.Reset();
            const bool Both=!Hint.IsEmpty()&&!Note.IsEmpty();
            if(!Hint.IsEmpty())Mid(Hint,X,Both?658:673,20,Alert?Down:Stowing?Light:Ivory,Inside);
            if(!Note.IsEmpty())Mid(Note,X,Both?685:673,18.5f,Mist,Inside);
            if(Menu.NeedsHand(Game))
                Button(R,Y,Inside,Height,Prompt(YARD("Choose a weapon","Escolher arma"),TEXT("Enter"),TEXT("A")),{"freehand"});
            else Button(R,Y,Sale?Width:Inside,Height,Verb,{"action",NAME_None},false,!Worn,!CanAct);
            if(Sale)
                Button(X+4,Y,Width,Height,YARD("Sell  ","Vender  ")+Number(D->Price*3/5),Sell,false,false,!CanSell);
            return;
        }
        Mid(Hint,X,638,20,Alert?(Folio::Iron()?Down:Folio::Rubric):Folio::Script,Inside-6);
        Mid(Note,X,665,18,Folio::Sepia,Inside-6);
        Button(R,690,Sale?Inside*.5f-4:Inside,51,Verb,{"action",NAME_None},false,!Worn&&!Confirm,!CanAct);
        if(Sale)
        {
            const FString Text=(Confirm?YARD("Confirm  ","Confirmar  "):YARD("Sell  ","Vender  "))+Number(D->Price*3/5);
            Button(X+4,690,Inside*.5f-4,51,Text,Sell,Confirm,false,!CanSell);
        }
        if(Confirm)
        {
            Rect(X+4,744,(Inside*.5f-4)*FMath::Clamp(Menu.ConfirmTime/3,0.f,1.f),3,Folio::Wax);
            Mid(Menu.Controller?YARD("B   Cancel sale","B   Cancelar venda"):YARD("Esc   Cancel sale","Esc   Cancelar venda"),
                X,761,17,Folio::Rubric,Inside);
        }
        else if(!Folio::Iron())Folio::Band(*this,R+10,760,Inside-20,Folio::Ruling,.7f);
    }

    void ItemDetail()
    {
        if(Folio::On()){InventoryLeaf();return;}
        const auto* D=Game.Items.Find(Menu.Selected);
        const float X=R+Inside*.5f;
        if(!D)
        {
            FMark(*this,X,301,132).Signet();
            Mid(YARD("Equipment","Equipamento"),X,414,30,Gold,Inside);
            Paragraph(YARD("Select a body part to inspect its equipment.","Selecione uma parte do corpo para ver o equipamento."),
                X,464,Inside,22,Mist,3,true);
            return;
        }
        const FName Current=Profile.Gear.FindRef(D->Slot);
        const bool Worn=Current==D->Id;
        const bool Owned=Profile.Owned.Contains(D->Id);
        const bool Purchased=Owned&&D->Price>0&&!Profile.Starter.Contains(D->Id);
        const bool Sale=Purchased&&!Worn;
        const auto* Arm=Game.Items.Find(Profile.Gear.FindRef("weapon"));
        const bool NeedsHand=D->Slot=="shield"&&Arm&&Arm->Hands==2;
        const bool Stowing=D->Hands==2&&!Profile.Gear.FindRef("shield").IsNone();
        const auto Action=Menu.Command(Game);
        const FString Place=Name(Game.Slots,D->Slot).ToUpper();
        Mid(Place+TEXT("    /    ")+Number(D->Weight,2)+TEXT(" kg"),X,135,18.5f,Gold,Inside);
        Insignia(D->Id,217,Honey);
        Mid(D->Name(Portuguese),X,305,30,Ivory,Inside);
        FString Detail=D->Description(Portuguese);
        if(D->PlainArmour())
        {
            const TCHAR* Status=Worn?YARD("Equipped","Em uso"):Owned?YARD("In inventory","No inventário"):YARD("For sale","À venda");
            Detail=Element(D->Type)+TEXT("   /   ")+Status;
        }
        Paragraph(Detail,X,342,Inside,19.5f,Mist,2,true);
        FlowerRule(R,386,Inside);
        Label(Owned?Worn?YARD("EQUIPPED","EM USO"):YARD("CURRENT","EM USO"):YARD("TRY ON","EXPERIMENTAR"),R,406,16,Gold,Inside*.39f);
        End(Name(Game.Items,Current),R+Inside,406,17.5f,Ivory,Inside*.6f);
        Stats(*D);
        Rule(R,613,Inside);
        FString Hint;
        if(Profile.Locked)Hint=YARD("Equipment locked during a bout","Equipamento bloqueado na luta");
        else if(NeedsHand)Hint=YARD("Equip a one-handed weapon first","Equipe uma arma de uma mão");
        else if(Owned&&!Worn&&!Trying)Hint=YARD("That load exceeds capacity","Essa carga passa do limite");
        else if(Stowing)Hint=YARD("Using both hands stows the shield","Com as duas mãos, o escudo é guardado");
        else if(D->Magic>0)Hint=TEXT("+")+Number(D->Magic)+TEXT("   ")+Element(D->Element);
        else if(!Owned&&Profile.Coins<D->Price)Hint=YARD("Not enough coins","Moedas insuficientes");
        else if(D->Slot=="weapon")Hint=Element(D->Type)+TEXT("    /    ")+(D->Hands==2?YARD("Two hands","Duas mãos"):YARD("One hand","Uma mão"));
        else if(D->Slot=="charm")Hint=YARD("One seal at a time","Um selo por vez");
        else if(D->Slot=="shield")Hint=YARD("Shield block   ","Bloqueio do escudo   ")+Number(D->Block*100)+TEXT("%");
        else Hint=YARD("Armour rating   ","Proteção   ")+Number(D->Armor);
        const bool Blocked=NeedsHand||(Owned&&!Worn&&!Trying)||(!Owned&&Profile.Coins<D->Price);
        Mid(Hint,X,646,19.5f,Blocked?Down:Gold,Inside);
        const bool Disabled=Profile.Locked||Action.Op.IsNone()||Blocked;
        FString Verb=Action.Op=="buy"?YARD("Buy","Comprar"):Action.Op=="equip"?YARD("Equip","Equipar"):
            Action.Op=="remove"?YARD("Unequip","Retirar"):YARD("Equipped","Em uso");
        if(Action.Op=="buy")Verb+=TEXT("  ·  ")+Number(D->Price);
        if(!Disabled)Verb=Prompt(Verb);
        const FTarget Sell{"sell",D->Id};
        const bool ConfirmingSale=Sale&&Menu.Confirm==Sell;
        Button(R,687,Sale?Inside*.55f:Inside,54,Verb,{"action",NAME_None},false,!Worn&&!ConfirmingSale,Disabled);
        if(Sale)
        {
            const FString Price=Number(D->Price*3/5);
            const FString Text=ConfirmingSale?YARD("Sell for ","Vender por ")+Price+TEXT("?"):
                YARD("Sell  ","Vender  ")+Price;
            Button(R+Inside*.55f+6,687,Inside*.45f-6,54,Text,Sell,ConfirmingSale,false,Profile.Locked);
            if(ConfirmingSale)Rect(R+Inside*.70f,738,Inside*.15f,3,Gold);
        }
        const auto Note=D->Id=="fare"?YARD("Earned on the hunt","Conquistado na caçada"):
            D->Price<0?YARD("Earned in the city","Conquistado na cidade"):
            Purchased?YARD("Merchant gear","Compra no mercador"):Owned?YARD("On loan from the yard","Empréstimo do pátio"):YARD("Preview only","Apenas prévia");
        Mid(Note,X,762,16.5f,Smoke,Inside);
    }

    void SpellRibbon()
    {
        const float Span=FMath::Min((Middle-34)/3,176.f);
        for(int32 I=0;I<3;++I)
        {
            const float X=Half+(I-1)*Span;
            const bool Hot=Target(X-Span*.5f+3,663,Span-6,62,{"slot","ribbon",I});
            const bool Active=I==Menu.SpellSlot;
            const FName Id=Profile.Spells.IsValidIndex(I)?Profile.Spells[I]:NAME_None;
            if(Folio::On())
            {
                Rect(X-Span*.5f+3,663,Span-6,62,Folio::Indigo);
                Folio::Row(*this,X-Span*.5f+3,663,Span-6,62,Active,Hot);
            }
            else Plate(X-Span*.5f+3,663,Span-6,62,Hot?Light:Active?Gold:Edge,Active?Pigment(0x393521):Ink,10,Active?2.f:1.2f);
            const FString Caption=Menu.Controller?Direction(I).ToUpper():YARD("KEY ","TECLA ")+Number(I+1);
            const FString SpellName=Name(Game.Spells,Id);
            if(Span<164.f)
            {
                FMark(*this,X-Span*.5f+30,681,32).Spell(Id);
                if(Menu.Controller&&Folio::On())DPad(*this,I,X+17,681,Hot?Ivory:Gold,26);
                else Label(Caption,X-Span*.5f+53,681,16,Hot?Ivory:Gold,Span-64);
                Mid(SpellName,X,708,19,Hot?Light:Ivory,Span-18);
            }
            else
            {
                FMark(*this,X-Span*.5f+33,694,51).Spell(Id);
                Label(Caption,X-Span*.5f+60,682,15,Hot?Ivory:Gold,Span-74);
                Label(SpellName,X-Span*.5f+60,706,18.5f,Hot?Light:Ivory,Span-71);
            }
        }
    }
    #include "FolioLessons.inl"
    void Spellbook()
    {
        Label(YARD("Spellbook","Grimório"),L,141,32,Ivory,Inside*.74f);
        End(Number(Profile.Spells.Num())+TEXT(" / 3"),L+Inside,141,20,Azure,Inside*.25f);
        Rule(L,175,Inside,Brass);
        int32 I=0;
        for(const auto Id:Menu.Entries)
        {
            const auto* Art=Game.Spells.Find(Id);
            if(!Art)continue;
            const float Y=186+I*84;
            const bool Lit=Choice(Id,Y,84);
            const int32 Equipped=Profile.Spells.IndexOfByKey(Id);
            FMark(*this,L+34,Y+42,68).Spell(Id);
            Label(Art->Name(Portuguese),L+75,Y+28,24,Lit?Gold:Ivory,Inside-110);
            Label(Element(Art->Type)+TEXT("   /   ")+Number(Art->Cost)+TEXT(" mana"),L+75,Y+56,18.5f,Mist,Inside-110);
            if(Equipped!=INDEX_NONE)
            {
                if(Menu.Controller)DPad(*this,Equipped,L+Inside-15,Y+42,Up);
                else Keycap(Number(Equipped+1),L+Inside-15,Y+42,29,Up);
            }
            ++I;
        }
        Label(YARD("Spell power","Poder mágico"),L,718,20,Mist,Inside*.64f);
        End(Number(Now.SpellPower*100)+TEXT("%"),L+Inside,718,22,Azure);
        Label(YARD("Mana recovery","Recuperação de mana"),L,753,20,Mist,Inside*.68f);
        End(TEXT("+")+Number(Now.ManaRegen,1)+TEXT(" /s"),L+Inside,753,20,Azure,Inside*.29f);
        const auto* D=Game.Spells.Find(Menu.Selected);
        if(!D)return;
        if(Folio::On()){Incantation(*D);return;}
        const float X=R+Inside*.5f;
        Mid(Element(D->Type).ToUpper(),X,135,19,Azure,Inside);
        Insignia(D->Id,217,Azure);
        Mid(D->Name(Portuguese),X,305,31,Ivory,Inside);
        Paragraph(D->Description(Portuguese),X,345,Inside,20,Mist,3,true);
        FlowerRule(R,414,Inside);
        Comparison(447,YARD("Mana cost","Custo de mana"),D->Cost,D->Cost);
        Comparison(483,YARD("Cooldown","Recarga"),D->Cooldown,D->Cooldown,1,TEXT(" s"));
        const bool Refuge=Profile.Talents.Contains("refuge");
        if(D->Heal>0)Comparison(519,YARD("Healing","Cura"),D->Heal*Now.SpellPower+(Refuge?12:0),0,1);
        else if(D->Ward>0)Comparison(519,YARD("Duration","Duração"),D->Ward+(Refuge?2:0),0,0,TEXT(" s"));
        else Comparison(519,YARD("Damage","Dano"),D->Damage*Now.SpellPower,0,1);
        Rule(R,551,Inside);
        const auto Battle=Menu.Controller?YARD("Choose a D-pad direction","Escolha a direção no direcional"):
            YARD("Choose a battle key","Escolha uma tecla de combate");
        Mid(Battle,X,582,20,Gold,Inside-54);
        if(Menu.Keyboard&&Menu.Focus.Op=="pick")for(int32 Sign:{-1,1})
        {
            const float U=X+Sign*(.5f*Inside-18);
            Line(U,582,U-6*Sign,576,Gold,2);
            Line(U,582,U-6*Sign,588,Gold,2);
        }
        const int32 N=Menu.SpellSlot;
        const bool Filled=Profile.Spells.IsValidIndex(N);
        const auto Old=Filled?Profile.Spells[N]:NAME_None;
        const bool Already=Old==D->Id;
        const bool Swap=Profile.Spells.Contains(D->Id);
        const float Span=(Inside+8)/3;
        for(int32 J=0;J<3;++J)
        {
            const float U=R+J*Span;
            Button(U,605,Span-8,42,Menu.Controller?FString():Number(J+1),{"slot",NAME_None,J},J==N);
            if(Menu.Controller)
            {
                DPad(*this,J,U+21,626,J==N?Light:Mist);
                Mid(Direction(J),U+Span*.5f+10,626,17.5f,J==N?Light:Mist,Span-48);
            }
        }
        const FString Cmd=Already?FString(YARD("Assigned","Atribuído")):Prompt(Swap?YARD("Swap spells","Trocar feitiços"):YARD("Assign spell","Atribuir feitiço"));
        Button(R,685,Inside,54,Cmd,{"action",NAME_None},false,true,Already||Profile.Locked);
        const FString ActiveKey=Menu.Controller?Direction(N):YARD("Key ","Tecla ")+Number(N+1);
        Mid(ActiveKey+TEXT("   /   ")+Name(Game.Spells,Old),X,761,18,Mist,Inside);
    }
    void HuntRibbon()
    {
        const auto* Q=YardHunt::Find(Profile.Quarry);
        if(!Q)return;
        const float Width=FMath::Min(Middle-30,561.f);
        const float LeftEdge=Half-Width*.5f;
        const bool Earned=Game.Seals.Contains(Q->Id);
        const bool Relay=Game.Crossing();
        const float RibbonY=Earned||Relay?591.f:640.f;
        if(Folio::On())
        {
            Rect(LeftEdge,RibbonY,Width,727.f-RibbonY,Fade(Folio::Indigo,.96f));
            Folio::Border(*this,LeftEdge,RibbonY,Width,727.f-RibbonY,Brass);
        }
        else Plate(LeftEdge,RibbonY,Width,727.f-RibbonY,Edge,Ink,10);
        const float X=LeftEdge+42;
        if(!Folio::On()||!Folio::Roundel(*this,Q->Id,X,RibbonY+43,65))
            FMark(*this,X,RibbonY+43,57).Spell(Q->Spell);
        else
        {
            Disk(X+22,RibbonY+64,15,Ink,Ink,16);
            FMark(*this,X+22,RibbonY+64,27).Spell(Q->Spell);
        }
        const FString Known=Relay?(Game.Crossed?YARD("Crossed","Travessia feita"):YARD("First pair   +20","1ª dupla   +20")):
            Earned?YARD("Seal earned","Selo obtido"):YARD("First win   +12","1ª vitória   +12");
        Label(Q->Name(Portuguese),X+44,RibbonY+26,23,Gold,Width-224);
        End(Known,Half+Width*.5f-16,RibbonY+26,16,Light,119);
        const FString Vitals=Number(Q->Health(Profile.Difficulty))+
            (Folio::On()?YARD(" HP  ·  Armour "," PV  ·  Armadura "):YARD(" HP     /     Armour   "," PV     /     Armadura   "))+Number(Q->Armour)+
            (Folio::On()?YARD("  ·  Reach ","  ·  Alcance "):YARD("     /     Reach   ","     /     Alcance   "))+Number(Q->Reach*.01f,2)+TEXT(" m");
        Label(Vitals,X+44,RibbonY+61,17.5f,Ivory,Width-105);
        if(Relay)
        {
            const auto* Next=YardHunt::Find(YardHunt::Partner(Q->Id));
            const FString Rule=FString(YARD("Then ","Depois "))+Next->Name(Portuguese)+
                YARD(". Recover 25% health and all stamina. Keep remaining mana and flasks.",
                     ". Recupere 25% de vida e todo o vigor. Mantenha a mana e os frascos restantes.");
            Paragraph(Rule,Half,RibbonY+92,Width-38,17.5f,Light,2,true);
        }
        else if(Earned)Paragraph(Q->Clue(Portuguese),Half,RibbonY+92,Width-38,17.5f,Light,2,true);
    }
    void ClassRibbon()
    {
        const bool Current=Folio::Polished()&&Trying&&Menu.Restored;
        const auto* B=Game.Builds.Find(Current?Profile.Build:Menu.Selected);
        if(!B)return;
        const float Width=FMath::Min(Middle-30,548.f);
        Plate(Half-Width*.5f,640,Width,87,Edge,Ink,10);
        const float X=Half-Width*.5f+45;
        if(!Folio::On()||!Folio::Roundel(*this,B->Id,X,683,65))FMark(*this,X,683,65).Item(B->Gear.FindRef("weapon"));
        Label(B->Name(Portuguese),X+47,660,21,Gold,Width-114);
        Paragraph(B->Description(Portuguese),X+47,684,Width-111,17.5f,Mist,2);
    }
    void Classes()
    {
        Label(YARD("Fighting class","Classe de combate"),L,141,31,Ivory,Inside);
        Rule(L,171,Inside,Brass);
        int32 I=0;
        for(const auto Id:Menu.Entries)
        {
            const auto* B=Game.Builds.Find(Id);
            if(!B)continue;
            const float Y=178+I*71;
            const bool Lit=Choice(Id,Y,71);
            const auto Arm=B->Gear.FindRef("weapon");
            if(!Folio::On()||!Folio::Roundel(*this,B->Id,L+30,Y+35,58))FMark(*this,L+30,Y+35,58).Item(Arm);
            Label(B->Name(Portuguese),L+67,Y+23,23,Lit?Gold:Ivory,Inside-96);
            Label(Name(Game.Items,Arm),L+67,Y+49,18.5f,Mist,Inside-95);
            if(Profile.Build==Id)Check(L+Inside-10,Y+35);
            ++I;
        }
        const auto* Chosen=Game.Builds.Find(Menu.Selected);
        if(!Chosen)return;
        for(int32 J=0;J<3;++J)
        {
            const float X=L+Inside*(J+.5f)/3;
            if(Chosen->Spells.IsValidIndex(J))
            {
                FMark(*this,X,631,39).Spell(Chosen->Spells[J]);
                Mid(Name(Game.Spells,Chosen->Spells[J]),X,660,16.5f,Mist,Inside/3-6);
            }
        }
        const bool Restore=Profile.Build==Chosen->Id;
        const FString Action=Trying?Prompt(Folio::Polished()?(Restore?YARD("Restore ","Restaurar "):YARD("Apply ","Usar "))+Chosen->Name(Portuguese):
            FString(YARD("Apply class","Aplicar classe"))):FString(YARD("Class equipped","Classe em uso"));
        Button(L,685,Inside,53,Action,{"action",NAME_None},false,true,Profile.Locked||!Trying);
        Mid(YARD("Replaces gear, spells and talents","Substitui itens, feitiços e talentos"),L+Inside*.5f,762,17,Mist,Inside);
    }
    void Training()
    {
        const auto* Q=Game.Hunting()?YardHunt::Find(Profile.Quarry):nullptr;
        Label(YARD("Training","Treino"),R,141,32,Ivory,Inside*.48f);
        const FString Hunt=Menu.Controller?FString(YARD("Hunt","Caçada")):
            FString(YARD("Hunt    H","Caçada    H"));
        Button(R+Inside*.52f,119,Inside*.48f,45,Hunt,{"mode","hunt"},Q!=nullptr,false,Profile.Locked);
        const bool Duel=Profile.Mode=="duel"||Q!=nullptr,Drill=Profile.Mode=="drill";
        const bool Disabled=Profile.Locked;
        const auto Title=[this](float Y,const FString& S)
        {
            if(Folio::Polished())Label(S,R,Y,20,Ivory,Inside);
            else Label(S.ToUpper(),R,Y,17.5f,Gold,Inside);
        };
        const float X=R+Inside*.5f,Span=(Inside+6)/3;
        const auto Cue=Game.LeonCue();
        if(Cue==FYard::ELeonCue::Trial)
        {
            const TCHAR* Goal=Drill?YARD("Blue Knot   ·   5 parries or dodges","Nó azul   ·   5 aparadas ou esquivas"):
                Profile.Mode=="duel"?YARD("Blue Knot   ·   Defeat Leon","Nó azul   ·   Vença Leão"):
                YARD("Blue Knot   ·   Pick Duel or Drill","Nó azul   ·   Escolha Duelo ou Exercício");
            Label(Goal,R,190,18,Gold,Inside);
        }
        else if(Cue==FYard::ELeonCue::Well)
            Label(YARD("Well by day   ·   Anna or Leontios","Poço de dia   ·   Anna ou Leontios"),R,190,18,Gold,Inside);
        else Title(190,YARD("Practice","Prática"));
        const auto Modes=TrainingModes();
        for(int32 I=0;I<Modes.Num();++I)Button(R+I*Span,211,Span-6,43,Mode(Modes[I]),{"mode",Modes[I]},Profile.Mode==Modes[I],false,Disabled);
        const auto Trainer=Drill?FName("warden"):Profile.Trainer;
        if(Q)
        {
            Title(291,YARD("Bestiary","Bestiário"));
            const bool Pair=YardHunt::Guardian(Q->Id);
            const int32 Stories=YardHunt::Stories(Game.Seals);
            End(Pair?Number(Game.Seals.Num()-Stories)+YARD(" / 2 guards"," / 2 guardas"):
                Number(Stories)+YARD(" / 6 stories"," / 6 relatos"),R+Inside,291,17,Mist,Inside*.52f);
        }
        else Title(291,YARD("Trainer","Instrutor"));
        if(Folio::Polished()&&!Duel)
        {
            const FName Arm=Profile.Gear.FindRef("weapon");
            const float C=R+Inside*.5f;
            Mid(Drill?Class(Trainer):FString(YARD("Stationary target","Alvo imóvel")),C,335,24,Light,Inside);
            Rule(R,371,Inside,Folio::Ruling);
            Title(405,Drill?YARD("Five defences","Cinco defesas"):YARD("Free practice","Prática livre"));
            const FString Goal=Drill?YARD("Parry or dodge five attacks from the Warden. Both count toward the same goal.",
                "Apare ou esquive de cinco golpes do Guardião. As duas defesas contam para o mesmo objetivo."):
                YARD("Try your attacks and spells against a target that stays still.",
                "Teste seus ataques e feitiços em um alvo que fica parado.");
            Folio::TextBlock(*this,Goal,R,427,Inside,79,19.5f,Mist,0,false);
            Rule(R,525,Inside,Folio::Ruling);
            FMark(*this,R+41,586,70).Item(Arm);
            Label(YARD("Starting weapon","Arma inicial"),R+94,566,18.5f,Mist,Inside-94);
            Label(Name(Game.Items,Arm),R+94,598,23,Ivory,Inside-94);
        }
        else
        {
            Button(R,312,44,54,TEXT("<"),{"cycle",NAME_None,-1},false,false,Disabled||!Duel);
            Button(R+Inside-44,312,44,54,TEXT(">"),{"cycle",NAME_None,1},false,false,Disabled||!Duel);
            if(Q)
            {
                Mid(Q->Name(Portuguese),X,327,23,Ivory,Inside-100);
                Mid(Q->Trait(Portuguese),X,353,17.5f,Mist,Inside-100);
            }
            else if(Duel||Drill)
            {
                Mid(Class(Trainer),X,327,23,Ivory,Inside-100);
                const auto* B=Game.Builds.Find(Trainer);
                if(B)Mid(Name(Game.Items,B->Gear.FindRef("weapon")),X,353,17.5f,Mist,Inside-100);
            }
            else Mid(YARD("Stationary target","Alvo imóvel"),X,339,20,Smoke,Inside-96);
            Title(405,YARD("Difficulty","Dificuldade"));
            const FName Difficulty[]={"easy","regular","expert"};
            for(int32 I=0;I<3;++I)
                Button(R+I*Span,427,Span-6,43,Name(Game.Difficulties,Difficulty[I]),{"difficulty",Difficulty[I]},Profile.Difficulty==Difficulty[I],false,Disabled||!Duel);
            FString Details;
            if(Q)Details=Q->Hint(Portuguese);
            else if(!Duel)Details=Drill?YARD("Practise parrying and dodging the warden.","Treine aparar e esquivar do guardião."):
                YARD("Try a weapon against a stationary target.","Teste uma arma contra um alvo imóvel.");
            else if(const auto* Skill=Game.Difficulties.Find(Profile.Difficulty))Details=Skill->Description(Portuguese);
            Paragraph(Details,R,Q?492.f:497.f,Inside,Q?17.5f:18.5f,Mist,Q?3:2);
            if(Q&&YardHunt::Guardian(Q->Id))
            {
                Title(570,YARD("The Last Crossing","A Última Travessia"));
                Button(R,592,Span-6,43,YARD("Solo","Só um"),{"relay",NAME_None,0},!Game.Crossing(),false,Disabled);
                const FString Both=Menu.Controller?YARD("Both guards","Dois guardas"):YARD("Both guards    C","Dois guardas    C");
                Button(R+Span,592,2*Span-6,43,Both,{"relay",NAME_None,1},Game.Crossing(),false,Disabled);
            }
            else
            {
                Title(570,YARD("Best of","Melhor de"));
                for(int32 I=0;I<3;++I)Button(R+I*Span,592,Span-6,43,Number(1+2*I),{"rounds",NAME_None,1+2*I},Profile.Rounds==1+2*I,false,Disabled||!Duel);
            }
        }
        Title(675,YARD("Training ground","Local de treino"));
        const FString Ground=Game.Site==0?TEXT("Augustaion"):YARD("Chalke approach","Acesso à Chalke");
        Button(R,699,Inside,53,Menu.Controller?Ground:Prompt(Ground,TEXT("Y")),{"site",NAME_None},false,false,Disabled);
    }

    struct FNode
    {
        const FYardTalent* Talent=nullptr;
        float X=0,Y=0;
        bool Learned=false,Ready=false;
    };
    void Tree(FName Id,float X,float Width)
    {
        const bool Fitted=RegiaInterface::WardrobeActive();
        const FTint C=Fitted||Folio::Iron()?Ivory:SchoolColor(Id);
        const float Dist=Width*.234f;
        TArray<FNode,TInlineAllocator<5>> Nodes;
        int32 Order=0,Known=0;
        for(const auto& Pair:Game.Talents)
        {
            const auto& Talent=Pair.Value;
            if(Talent.School!=Id)continue;
            const int32 Sign=Talent.Tier==1?0:Order%2==0?-1:1;
            if(Talent.Tier>1)++Order;
            const bool Learned=Profile.Talents.Contains(Talent.Id);
            const bool Ready=(Talent.Parent.IsNone()||Profile.Talents.Contains(Talent.Parent))&&Profile.Points>0;
            if(Learned)++Known;
            Nodes.Add(FNode{&Talent,X+Sign*Dist,292.f+(Talent.Tier-1)*160.f,Learned,Ready});
        }
        if(!Fitted)Disk(X,444,Width*.47f,Fade(C,.052f),Fade(C,0),16,1.44f);
        const FString Legend=(Fitted?School(Id):School(Id).ToUpper())+TEXT("   ·   ")+Number(Known)+TEXT("/")+Number(Nodes.Num());
        const float Caption=FMath::Min(Measure(Legend,23),Width-69);
        const bool Badge=Folio::On()&&Folio::Roundel(*this,Id,X-Caption*.5f-6,203,38);
        Mid(Legend,X+(Badge?24.f:0),203,23,C,Width-(Badge?69:20));
        if(!Fitted)Rule(X-Width*.41f,227,Width*.82f,Fade(C,.55f));
        for(const auto& N:Nodes)
        {
            const auto* From=Nodes.FindByPredicate([&N](const FNode& A){return A.Talent->Id==N.Talent->Parent;});
            if(!From)continue;
            const FTint Path=Fitted?(N.Learned?Ivory:From->Learned?Smoke:Fade(Edge,.69f)):
                Folio::Iron()?(N.Learned?(Folio::Polished()?Folio::Verdigris:Pigment(0xe4523f)):From->Learned?Folio::Foil:Edge):
                Fade(C,N.Learned?.92f:From->Learned?.51f:.19f);
            const float Thickness=Fitted?(N.Learned?2.f:1.f):N.Learned?3.2f:1.8f;
            const float Joint=N.Y-(Folio::On()?68.f:75.f);
            // Route the connector clear of both lines of the parent's name.
            Line(From->X,From->Y+(Folio::On()?80.f:69.f),From->X,Joint,Path,Thickness);
            Line(From->X,Joint,N.X,Joint,Path,Thickness);
            Line(N.X,Joint,N.X,N.Y-(Folio::On()?57.f:45.f),Path,Thickness);
            if(!Fitted)Diamond(N.X,Joint,4,Path);
        }
        for(const auto& N:Nodes)
        {
            const FName Key=N.Talent->Id;
            const bool Active=Menu.Selected==Key;
            const float A=N.X-Dist+3,B=N.Y-(Folio::On()?57.f:46.f),Wide=2*Dist-6,Tall=Folio::On()?137.f:111.f;
            const bool Hot=Target(A,B,Wide,Tall,{"pick",Key});
            if(Fitted)
            {
                // The path ends at the symbol. Bright strokes mark a
                // learned node, a small lock explains an unmet requirement.
                const float CX=N.X,CY=N.Y;
                if(Active||Hot)Rect(A+2,B+5,Wide-4,Tall-9,Fade(Ivory,Active?.088f:.05f));
                if(Active)Rect(A+2,B+Tall-4,Wide-4,2,Ivory);
                FMark(*this,CX,CY-6.f,55.f).Talent(Key);
                if(!N.Ready&&!N.Learned)Rect(CX-29,CY-35,58,58,Fade(Ink,.44f));
                SkillState(CX+32,CY+11,N.Learned,N.Ready);
                const auto TextColour=Active||Hot?Light:N.Learned?Ivory:N.Ready?Mist:Smoke;
                Mid(N.Talent->Name(Portuguese),CX,CY+41,20.5f,TextColour,Wide-9);
                continue;
            }
            else if(Folio::Iron())
            {
                if(Active||Hot)
                {
                    Gradient(A,B,Wide,Tall,Fade(Ink,0),Active&&!Folio::Polished()?Pigment(0x4b211f,.91f):Folio::Lapis);
                    Rect(A,B+Tall-2,Wide,2,Active?(Folio::Polished()?Light:Folio::Wax):Folio::Foil);
                    if(Hot)Folio::Border(*this,A,B,Wide,Tall,Fade(Folio::Foil,.62f));
                }
            }
            else if(Folio::On())
            {
                if(Active||Hot)
                {
                    Rect(A,B,Wide,Tall,Fade(Folio::Lapis,.6f));
                    Folio::Border(*this,A,B,Wide,Tall,Hot?Light:Folio::Foil,1.35f);
                }
                else Folio::Border(*this,A,B,Wide,Tall,Fade(C,.22f));
            }
            const auto Colour=Active||Hot?Light:N.Learned?C:N.Ready?Mist:Smoke;
            const float X0=N.X,Y0=N.Y-(Folio::On()?8.f:0.f);
            if(Active||Hot||N.Learned)Disk(X0,Y0,65,Fade(Folio::Iron()&&!Folio::Polished()?Folio::Wax:C,Active?.27f:.15f),Fade(C,0),18);
            Disk(X0,Y0,40,Slate,Ink,12);
            const auto Rim=Folio::On()?(N.Learned?Up:N.Ready?Gold:Smoke):N.Learned?C:Fade(Colour,.76f);
            Arc(X0,Y0,40,0,360,Rim,N.Learned?3.4f:1.5f,Folio::On()?32:12);
            if((Active||Hot)&&Folio::Iron())Arc(X0,Y0,44,0,360,Hot||Folio::Polished()?Light:Folio::Wax,2.2f,40);
            else if(Active||Hot)
            {
                for(int32 I=0;I<4;++I)Arc(X0,Y0,46,I*90.f-31,I*90.f+31,Gold,2.1f,6);
                for(int32 J:{-1,1})Diamond(X0+J*46,Y0,4,Light);
            }
            FMark(*this,X0,Y0,Folio::On()?70:59).Talent(Key);
            if(N.Learned)
            {
                Disk(X0+29,Y0+27,12,Slate,Ink,8);
                Check(X0+29,Y0+27);
            }
            else if(!N.Ready)
            {
                Disk(X0,Y0,38,Fade(Ink,.44f),Fade(Ink,.54f),12);
                Disk(X0+27,Y0+27,12,Slate,Ink,8);
                Arc(X0+27,Y0+25,4,180,360,Mist,1.6f,6);
                Rect(X0+21,Y0+25,12,8,Mist);
            }
            if(Folio::On())Folio::TextBlock(*this,N.Talent->Name(Portuguese),A+4,N.Y+37,Wide-8,41,18.5f,Colour,.5f);
            else Mid(N.Talent->Name(Portuguese),X0,Y0+58,19.5f,Colour,2.f*Dist-8);
        }
    }
    void Talents()
    {
        const bool Fitted=RegiaInterface::WardrobeActive();
        const float Panel=W-3*Margin-Side;
        const float Span=(Panel-24)/3;
        Label(YARD("Talents","Talentos"),L,141,32,Ivory,Span);
        const float EndX=Margin+Panel-23;
        const auto Units=Profile.Points==1?YARD(" unspent point"," ponto disponível"):YARD(" unspent points"," pontos disponíveis");
        End(Number(Profile.Points)+Units,EndX,141,22,Gold,Span);
        if(!Fitted)for(int32 I=0;I<5;++I)
        {
            const float X=Margin+Panel*.5f+(I-2)*26;
            Diamond(X,141,8,Gold);
            if(I>=Profile.Points)Diamond(X,141,6,Ink);
        }
        if(Fitted)Rect(L,173,Panel-44,1,Fade(Mist,.22f));
        else Rule(L,173,Panel-44,Brass);
        const FName Ids[]={"steel","wind","veil"};
        for(int32 I=0;I<3;++I)
        {
            const float A=Margin+12+Span*I;
            if(I>0)
            {
                Gradient(A,185,1,240,Fade(Edge,0),Edge);
                Gradient(A,425,1,275,Edge,Fade(Edge,0));
            }
            Tree(Ids[I],A+Span*.5f,Span);
        }
        if(Fitted)Rect(L,703,Panel-44,1,Fade(Mist,.22f));
        else Rule(L,703,Panel-44);
        const float A=Margin+Panel*.5f;
        if(Game.Feedback>0&&!Game.Notice.IsEmpty())Mid(Game.Notice,A,746,20,Gold,Panel-75);
        else
        {
            const TCHAR* Notes[]={YARD("Learned","Aprendido"),YARD("Available","Disponível"),YARD("Locked","Bloqueado")};
            for(int32 I=0;I<3;++I)
            {
                const float X=A+(I-1)*Span*.70f;
                if(Fitted)SkillState(X-59,746,I==0,I==1);
                else if(I==0)Check(X-59,746);
                else Arc(X-59,746,8,0,360,I==1?Gold:Smoke,2,12);
                Mid(Notes[I],X+12,746,18,Mist,Span*.54f);
            }
        }
        const auto* T=Game.Talents.Find(Menu.Selected);
        if(!T)return;
        const auto* Parent=Game.Talents.Find(T->Parent);
        const auto* Child=Profile.Talents.FindByPredicate([this,T](FName Key)
        {
            const auto* D=Game.Talents.Find(Key);
            return D&&D->Parent==T->Id;
        });
        if(RegiaInterface::WardrobeActive()){SkillNote(*T,Parent,Child);return;}
        if(Folio::On()){TrainingNote(*T,Parent,Child);return;}
        const bool Known=Profile.Talents.Contains(T->Id);
        const bool NeedsParent=Parent&&!Profile.Talents.Contains(Parent->Id);
        const float X=R+Inside*.5f;
        const auto Color=SchoolColor(T->School);
        Mid(School(T->School).ToUpper()+YARD("   /   TIER ","   /   NÍVEL ")+Number(T->Tier),X,135,19,Color,Inside);
        Insignia(T->Id,217,Color);
        Mid(T->Name(Portuguese),X,305,31,Ivory,Inside);
        Paragraph(T->Description(Portuguese),X,344,Inside,20,Mist,3,true);
        FlowerRule(R,419,Inside);
        if(Parent)
        {
            Mid(YARD("REQUIRES","REQUISITO"),X,454,16.5f,Gold,Inside);
            Button(R+16,476,Inside-32,44,Parent->Name(Portuguese),{"pick",Parent->Id,1});
        }
        else Mid(YARD("First talent in this school","Primeiro talento desta escola"),X,475,19.5f,Mist,Inside);
        FString Hint=Known?YARD("Learned   ·   1 point","Aprendido   ·   1 ponto"):YARD("Cost   ·   1 point","Custo   ·   1 ponto");
        if(Child)
        {
            if(const auto* D=Game.Talents.Find(*Child))Hint=YARD("Refund first   /   ","Devolva antes   /   ")+D->Name(Portuguese);
        }
        else if(NeedsParent)Hint=YARD("Learn the previous talent first","Aprenda o talento anterior");
        else if(!Known&&!Profile.Points)Hint=YARD("No points available","Sem pontos disponíveis");
        if(Profile.Locked)Hint=YARD("Talents locked during the bout","Talentos bloqueados na luta");
        Mid(Hint,X,571,19,Trying?Gold:Mist,Inside);
        const FTarget Reset{"reset",NAME_None};
        const bool ConfirmingReset=Menu.Confirm==Reset;
        Button(R,606,Inside,54,Prompt(Known?YARD("Refund point","Recuperar ponto"):YARD("Learn talent","Aprender talento")),
            {"action",NAME_None},false,!ConfirmingReset,!Trying||Profile.Locked);
        Button(R,689,Inside,48,ConfirmingReset?YARD("Refund all points?","Devolver todos os pontos?"):YARD("Reset talents","Zerar talentos"),
            Reset,ConfirmingReset,false,Profile.Talents.IsEmpty()||Profile.Locked);
        if(ConfirmingReset)Rect(R+Inside*.42f,734,Inside*.16f,3,Gold);
        Mid(YARD("Refunds are free","Devolução sem custo"),X,760,17,Smoke,Inside);
    }
    void Paint()
    {
        if(Menu.Fitting())
        {
            DressingRoom(Wardrobe::FLayout(Surface.SizeX,Surface.SizeY));
            Flush();
            return;
        }
        if(RegiaInterface::WardrobeActive())
        {
            if(Menu.Tab=="spells")SpellLesson();
            else if(Menu.Tab=="talents")SkillLesson();
            else Practice();
            Flush();
            return;
        }
        Background();
        Header();
        if(Menu.Tab=="talents")Talents();
        else
        {
            if(Menu.Tab=="gear"){Inventory();ItemDetail();}
            if(Menu.Tab=="spells")Spellbook();
            if(Menu.Tab=="train"){Classes();Training();}
            Stage();
        }
        Footer();
        Flush();
    }
};
#undef YARD
}

void FYardMenu::Draw(AHUD& HUD,UCanvas& Surface,FYard& Game)
{
    if(!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||Surface.SizeX<=0||Surface.SizeY<=0)return;
    if(Tab!=Game.Tab)Switch(Game,Game.Tab);
    if(Fitting())
    {
        const Wardrobe::FLayout Layout(Surface.SizeX,Surface.SizeY);
        Scale=Layout.Scale;
        OffsetX=.5f*(Surface.SizeX-Layout.Width*Scale);
        OffsetY=.5f*(Surface.SizeY-Layout.Height*Scale);
        RegiaYardUI::FPanel(HUD,Surface,*this,Game,Layout.Width).Paint();
        return;
    }
    const bool Tall=RegiaYardUI::Folio::On()&&Surface.SizeX<1.045f*Surface.SizeY;
    Scale=FMath::Min(Surface.SizeY/900.f,Surface.SizeX/(Tall?1160.f:1240.f));
    const float Width=FMath::Min(1800.f,Surface.SizeX/Scale);
    OffsetX=.5f*(Surface.SizeX-Width*Scale);
    OffsetY=.5f*(Surface.SizeY-900*Scale);
    RegiaYardUI::FPanel(HUD,Surface,*this,Game,Width).Paint();
}

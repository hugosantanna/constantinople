#include "DelveHUD.h"
#include "DelveView.h"
#include "YardMenuArt.h"

// Screen furniture only. Projected bars, targets and impacts live in DelveMarks.
namespace DelveHUD
{
using namespace RegiaYardUI;

// The two pierced ears, flared skirt and split rim of the vault bell.
static void Bell(FPaint& P,float X,float Y,float Size)
{
    FMark M(P,X,Y,Size);
    M.Arc(43,18,9,120,386,Gold,4);
    M.Arc(57,18,9,154,420,Gold,4);
    M.Dot(50,84,8,Honey,Brass);
    M.Q(34,24,66,24,76,66,24,66,Gold,Brass);
    M.Q(24,65,76,65,88,78,12,78,Gold,Brass);
    M.L(14,80,86,80,Light,4);
    M.L(26,64,74,64,Ink,2);
    M.L(32,26,68,26,Light,4);
    M.L(69,79,60,65,Ink,4);
    M.L(60,65,66,60,Ink,4);
    M.L(66,60,58,47,Ink,4);
    M.Jewel(44,46,7,Ink);
    M.Jewel(44,46,3,Light);
}

struct FDelvePanel final : FPaint
{
    const FDelveView& V;
    const FYardFighter& Hero;
    const FYardItem* Weapon;
    const bool PT,Pad,Narrow;
    const float W,H;
    const FTint Back=Fade(Ink,.93f);

    FDelvePanel(AHUD& Owner,UCanvas& Canvas,const FDelveView& View,bool Slim,float K):
        FPaint(Owner,Canvas,K,0,0),V(View),Hero(View.Game->Fighters[0]),
        Weapon(View.Game->Items.Find(Hero.Weapon())),PT(View.PT),Pad(View.Pad),Narrow(Slim),
        W(Canvas.SizeX/K),H(Canvas.SizeY/K)
    {
        UseGuideType();
        FineLines=true;
    }
    const TCHAR* T(const TCHAR* EN,const TCHAR* BR)const{return PT?BR:EN;}
    const TCHAR* Mode()const
    {
        if(V.Mode==EDelveMode::Solo)return T(TEXT("Bell Keeper"),TEXT("Guardiã do Sino"));
        if(V.Mode==EDelveMode::Pack)return T(TEXT("The Crowd"),TEXT("A multidão"));
        return T(TEXT("The Bell Vault"),TEXT("A cripta do sino"));
    }
    const FString& Name(const FYardItem& Item)const{return PT?Item.PT:Item.EN;}
    const TCHAR* Heavy()const
    {
        return Weapon&&Weapon->Family=="bow"?T(TEXT("Volley"),TEXT("Rajada")):T(TEXT("Heavy"),TEXT("Forte"));
    }
    FString Time()const
    {
        const int32 S=FMath::Max(0,FMath::FloorToInt(V.Elapsed));
        return FString::Printf(TEXT("%d:%02d"),S/60,S%60);
    }
    static float Ratio(float Value,float Maximum)
    {
        return Maximum>0?FMath::Clamp(Value/Maximum,0.f,1.f):0.f;
    }
    static FString Amount(float N){return FString::FromInt(FMath::Max(0,FMath::CeilToInt(N)));}

    void Bar(float X,float Y,float Span,float Tall,float Fraction,FTint Colour)
    {
        Rect(X,Y,Span,Tall,Fade(Mist,.16f));
        const float Fill=Span*Fraction;
        if(Fill<.1f)return;
        Gradient(X,Y,Fill,Tall,Mix(Colour,Light,.18f),Mix(Colour,Ink,.45f));
        Rect(X+Fill-1,Y,1,Tall,Fade(Ivory,.8f));
    }
    void Vitals()
    {
        Plate(18,18,325,90,Edge,Back,12);
        const auto Row=[&](const TCHAR* Key,float Y,float Value,float Cap,FTint Colour,float Tall)
        {
            const float Fraction=Ratio(Value,Cap);
            Label(Key,34,Y,18,Ivory,69);
            Bar(108,Y-Tall*.5f,167,Tall,Fraction,Colour);
            if(Fraction<.24f)Diamond(285,Y,3,Light,1.7f);
            End(Amount(Value),327,Y,20,Fraction<.24f?Light:Ivory,36);
        };
        // Keep the three combat hues consistent with the Yard across styles.
        Row(T(TEXT("Health"),TEXT("Vida")),39,Hero.HP,Hero.Stats.HP,Pigment(0xdf5141),11);
        Row(TEXT("Mana"),64,Hero.Mana,Hero.Stats.Mana,Pigment(0x4095ef),8);
        Row(T(TEXT("Stamina"),TEXT("Vigor")),88,Hero.Stamina,Hero.Stats.Stamina,Pigment(0x4fca92),8);
    }
    void Score()
    {
        const float X=W-286;
        Plate(X,18,268,90,V.Combo>1?Brass:Edge,Back,12);
        Label(TEXT("Combo"),X+15,41,19,Gold,78);
        End(FString::FromInt(V.Combo),X+146,41,27,V.Combo>0?Light:Mist,50);
        const float Fraction=Ratio(V.ComboTime,2.4f);
        Bar(X+16,57,129,4,Fraction,Fraction<.3f?Down:Honey);
        if(Fraction>0)Diamond(X+16+129*Fraction,59,3.5f,Light,1.5f);
        Label(T(TEXT("Damage"),TEXT("Dano")),X+15,83,19,Ivory,78);
        End(Amount(V.Damage),X+146,83,20,Ivory,65);
        Line(X+158,30,X+158,95,Edge);
        Mid(Time(),X+212,42,21,Ivory,85);
        Mid(T(TEXT("Iron"),TEXT("Ferro")),X+212,67,16,Mist,84);
        Mid(FString::FromInt(V.Iron),X+212,87,20,Gold,84);
    }
    void Encounter()
    {
        const float X=W*.5f,Y=Narrow?119:18;
        const FYardFighter* Boss=nullptr;
        for(const auto& Enemy:V.Enemies)if(Enemy.Boss&&Enemy.Body){Boss=Enemy.Body;break;}
        if(Boss&&V.Phase==EDelvePhase::Fight)
        {
            Plate(X-210,Y,420,78,Brass,Back,14);
            Bell(*this,X-177,Y+30,42);
            Label(T(TEXT("Bell Keeper"),TEXT("Guardiã do Sino")),X-144,Y+28,32,Ivory,250);
            End(Amount(Boss->HP),X+188,Y+29,22,Gold,72);
            Bar(X-188,Y+55,376,10,Ratio(Boss->HP,Boss->Stats.HP),Pigment(0xdf5141));
            for(int32 I=-1;I<=1;++I)Line(X+94*I,Y+54,X+94*I,Y+66,Fade(Ink,.75f),2);
        }
        else if(V.Phase==EDelvePhase::Offer)
        {
            Plate(X-184,Y,368,63,Brass,Back,12);
            Mid(T(TEXT("Stairs or bell?"),TEXT("Escada ou sino?")),X,Y+31,32,Ivory,322);
        }
        else
        {
            Plate(X-200,Y,400,63,Edge,Back,12);
            Bell(*this,X-168,Y+32,38);
            Label(Mode(),X-137,Y+31,29,Ivory,232);
            Line(X+107,Y+12,X+107,Y+51,Edge);
            Mid(T(TEXT("Foes"),TEXT("Inimigos")),X+151,Y+18,17,Mist,75);
            Mid(FString::FromInt(V.Alive),X+151,Y+41,22,Gold,75);
        }
        if(!V.Notice.IsEmpty())
        {
            const float At=Narrow?209:119;
            Cut(X-305,At,610,38,Back,Ink);
            Mid(V.Notice,X,At+19,21,Light,578);
        }
    }

    void Spell(int32 Slot,float X,float Y,float Span,bool Preview)
    {
        const FName Id=Hero.Spells.IsValidIndex(Slot)?Hero.Spells[Slot]:NAME_None;
        const auto* Art=V.Game->Spells.Find(Id);
        const float Remaining=Preview?0.f:Hero.Cooldowns.FindRef(Id);
        const bool Waiting=Art&&Remaining>0.f,Short=Art&&!Preview&&Hero.Mana<Art->Cost;
        const float CX=X+.5f*Span;
        if(Pad)DPad(*this,Slot,X+16,Y+17,Gold,20);
        else Mid(FString::FromInt(Slot+1),X+15,Y+17,20,Gold,20);
        if(Art)
        {
            End(Amount(Art->Cost),X+Span-7,Y+17,17,Short?Down:Azure,26);
            FMark(*this,CX,Y+35,44).Spell(Id);
            if(Waiting)
            {
                Disk(CX,Y+35,24,Ink,Fade(Ink,.85f));
                Arc(CX,Y+35,22,-90,270,Edge,2);
                Arc(CX,Y+35,22,-90,270-360*Ratio(Remaining,Art->Cooldown),Azure,3);
                Mid(Amount(Remaining),CX,Y+35,23,Ivory,34);
            }
            else if(Short)
            {
                Disk(CX,Y+35,24,Fade(Ink,.58f),Fade(Ink,.53f));
                Line(CX-14,Y+50,CX+14,Y+20,Down,2);
            }
            Mid(Name(*Art),CX,Y+75,18,Waiting||Short?Mist:Ivory,Span-8);
        }
        else Diamond(CX,Y+35,5,Smoke);
    }
    void Armament()
    {
        const float Y=H-120,First=Narrow?150:196,Span=Narrow?110:122;
        Plate(18,Y,First-18+3*Span,102,Edge,Back,12);
        Label(Pad?TEXT("RT"):T(TEXT("LMB"),TEXT("Esq.")),30,Y+21,18,Gold,44);
        if(Weapon)
        {
            FMark(*this,18+(First-18)*.59f,Y+36,57).Item(Weapon->Id);
            if(Narrow&&Weapon->Id=="sword")
                Mid(T(TEXT("Sword"),TEXT("Espada")),(First+18)*.5f,Y+78,18,Ivory,First-32);
            else Mid(Name(*Weapon),(First+18)*.5f,Y+78,18,Ivory,First-32);
        }
        for(int32 I=0;I<3;++I)
        {
            const float X=First+I*Span;
            Line(X,Y+11,X,Y+91,Edge);
            Spell(I,X,Y+3,Span,false);
        }
    }
    void Actions()
    {
        const float X=W-(Narrow?259:404),Y=H-(Narrow?200:130),Span=W-X-18;
        Plate(X,Y,Span,H-Y-18,Edge,Back,12);
        const auto Cell=[&](int32 I,const TCHAR* Binding,const TCHAR* Action,float Delay,float Total)
        {
            const float A=X+14+(Narrow?0:188*(I%2)),B=Y+22+36*(Narrow?I:I/2);
            const float Width=Narrow?211:170;
            const bool Empty=I==3&&V.Flasks<=0;
            Label(Binding,A,B,18,Gold,57);
            Label(Action,A+62,B,19,Empty||Delay>0?Mist:Ivory,Width-(I==3?105:62));
            if(I==3)
            {
                FMark(*this,A+Width-30,B,22).Flask("red");
                End(FString::FromInt(V.Flasks),A+Width,B,19,Empty?Down:Ivory,18);
            }
            if(Delay>0&&!Empty)Bar(A,B+14,Width,3,1.f-Ratio(Delay,Total),I==3?Rose:Up);
        };
        Cell(0,Pad?TEXT("RB"):T(TEXT("RMB"),TEXT("Dir.")),Heavy(),0,0);
        Cell(1,Pad?TEXT("LT"):TEXT("Q"),T(TEXT("Guard"),TEXT("Guarda")),0,0);
        Cell(2,Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")),T(TEXT("Evade"),TEXT("Esquiva")),V.Evade,V.EvadeMax);
        Cell(3,Pad?TEXT("X"):TEXT("R"),T(TEXT("Heal"),TEXT("Cura")),V.Flask,V.FlaskMax);
        Rule(X+12,H-51,Span-24);
        Label(Pad?T(TEXT("View  Help"),TEXT("View  Ajuda")):T(TEXT("F1  Help"),TEXT("F1  Ajuda")),X+15,H-35,18,Gold,104);
        End(Pad?T(TEXT("Menu  Pause"),TEXT("Menu  Pausa")):T(TEXT("Esc  Pause"),TEXT("Esc  Pausa")),W-33,H-35,18,Mist,105);
    }
    void Offer()
    {
        const float Span=FMath::Min(418.f,.5f*W-30),Y=H-119;
        for(int32 I=1;I<=2;++I)
        {
            const bool Exit=I==1,Near=I==V.Near;
            const float X=Exit?18:W-18-Span;
            Plate(X,Y,Span,101,Near?Gold:Edge,Back,12,Near?2.f:1.f);
            if(Exit)
            {
                for(int32 N=0;N<3;++N)
                    Rect(X+24+N*8,Y+33+N*8,12,6,Gold);
            }
            else Bell(*this,X+39,Y+42,44);
            const TCHAR* Title=Exit?T(TEXT("Stairs on the left"),TEXT("Escada à esquerda")):
                                    T(TEXT("Bell on the right"),TEXT("Sino à direita"));
            Label(Title,X+74,Y+25,26,Near?Light:Ivory,Span-153);
            if(Near)
            {
                Diamond(X+Span-32,Y+27,18,Gold);
                Mid(Pad?TEXT("Y"):TEXT("F"),X+Span-32,Y+27,21,Ink);
            }
            Label(Exit?T(TEXT("Leave with your iron"),TEXT("Saia com o ferro")):
                       T(TEXT("Risk it against the Bell Keeper"),TEXT("Arrisque o ferro contra a Guardiã")),
                  X+74,Y+52,19,Mist,Span-88);
            const TCHAR* Use=Exit?T(TEXT("Climb the stairs"),TEXT("Suba a escada")):
                                  T(TEXT("Ring the bell"),TEXT("Toque o sino"));
            Label(Near?Use:T(TEXT("Move closer"),TEXT("Aproxime-se")),X+74,Y+78,18,Near?Gold:Mist,Span-88);
        }
    }

    void Summary(float X,float Y,float Span)
    {
        const bool Ready=V.Phase==EDelvePhase::Ready,Won=V.Phase==EDelvePhase::Won;
        Plate(X,Y,Span,278,Brass,Back,15,1.6f);
        Bell(*this,X+52,Y+54,68);
        const TCHAR* State=Ready?T(TEXT("PRACTICE"),TEXT("TREINO")):
            Won?T(TEXT("VICTORY"),TEXT("VITÓRIA")):T(TEXT("DEFEAT"),TEXT("DERROTA"));
        Label(State,X+99,Y+31,19,Ready?Gold:Won?Up:Down,145);
        if(Pad)DPad(*this,3,X+Span-107,Y+31,Gold,23);
        else End(TEXT("Tab"),X+Span-89,Y+31,19,Gold,57);
        End(T(TEXT("Mode"),TEXT("Modo")),X+Span-26,Y+31,19,Ivory,58);
        Label(Mode(),X+97,Y+69,38,Ivory,Span-120);
        FlowerRule(X+21,Y+104,Span-42);
        if(Ready)
        {
            const TCHAR* Brief=V.Mode==EDelveMode::Passage?
                T(TEXT("Defeat the crowd. Take your iron up the stairs or ring the bell and risk it against the Bell Keeper."),
                  TEXT("Vença a multidão. Suba a escada com o ferro ou toque o sino e arrisque tudo contra a Guardiã do Sino.")):
                V.Mode==EDelveMode::Solo?
                T(TEXT("Face the Bell Keeper alone. Watch the ground for warning signs and evade before the blow lands."),
                  TEXT("Enfrente a Guardiã do Sino a sós. Observe os avisos no chão e esquive-se antes do golpe.")):
                T(TEXT("Defeat the crowd. Keep moving and land another hit before your combo runs out."),
                  TEXT("Vença a multidão. Continue em movimento e acerte outro golpe antes de perder o combo."));
            Paragraph(Brief,X+28,Y+137,Span-56,23,Ivory,4);
        }
        else
        {
            const auto Stat=[&](int32 Slot,const TCHAR* Key,const FString& Value)
            {
                const float Cell=(Span-32)/3,A=X+16+(Slot%3+.5f)*Cell,B=Y+129+60*(Slot/3);
                Mid(Key,A,B,17,Mist,Cell-8);
                Mid(Value,A,B+25,25,Ivory,Cell-8);
            };
            Stat(0,T(TEXT("Time"),TEXT("Tempo")),Time());
            Stat(1,T(TEXT("Kills"),TEXT("Abates")),FString::FromInt(V.Kills));
            Stat(2,T(TEXT("Iron"),TEXT("Ferro")),FString::FromInt(V.Iron));
            Stat(3,T(TEXT("Damage"),TEXT("Dano")),Amount(V.Damage));
            Stat(4,T(TEXT("Best hit"),TEXT("Maior golpe")),Amount(V.BestHit));
            Stat(5,T(TEXT("Best combo"),TEXT("Melhor combo")),FString::FromInt(V.BestCombo));
        }
        Mid(T(TEXT("Practice only. Iron is not saved."),TEXT("Treino. O ferro não fica salvo.")),
            X+Span*.5f,Y+254,18,Mist,Span-42);
    }
    void Loadout(float X,float Y,float Span)
    {
        Plate(X,Y,Span,354,Brass,Back,15,1.6f);
        Label(V.Phase==EDelvePhase::Ready?T(TEXT("WEAPON"),TEXT("ARMA")):T(TEXT("NEXT WEAPON"),TEXT("PRÓXIMA ARMA")),
              X+25,Y+28,18,Mist,194);
        End(Pad?TEXT("LB  /  RB"):T(TEXT("Left / Right arrows"),TEXT("Setas esq. / dir.")),X+Span-25,Y+28,19,Gold,201);
        if(Weapon)
        {
            FMark(*this,X+60,Y+81,76).Item(Weapon->Id);
            Label(Name(*Weapon),X+116,Y+80,27,Ivory,Span-142);
        }
        Rule(X+18,Y+124,Span-36);
        const float Cell=(Span-46)/3;
        for(int32 I=0;I<3;++I)Spell(I,X+23+I*Cell,Y+131,Cell,true);
        Cut(X+22,Y+236,Span-44,58,Light,Honey,9);
        const TCHAR* Begin=V.Phase==EDelvePhase::Ready?T(TEXT("Begin"),TEXT("Começar")):
            T(TEXT("Try again"),TEXT("Tentar de novo"));
        Mid(Pad?TEXT("Y"):TEXT("F  /  Enter"),X+Span*.28f,Y+265,22,Ink,Span*.32f);
        Line(X+Span*.46f,Y+247,X+Span*.46f,Y+283,Fade(Ink,.45f));
        Mid(Begin,X+Span*.69f,Y+265,24,Ink,Span*.39f);
        Label(Pad?T(TEXT("View  Help"),TEXT("View  Ajuda")):T(TEXT("F1  Help"),TEXT("F1  Ajuda")),X+24,Y+324,18,Gold,111);
        Mid(PT?TEXT("P  English"):TEXT("P  Português"),X+Span*.5f,Y+324,18,Ivory,133);
        End(Pad?T(TEXT("Menu  Pause"),TEXT("Menu  Pausa")):T(TEXT("B  City"),TEXT("B  Cidade")),X+Span-24,Y+324,18,Ivory,114);
    }
    void Briefing()
    {
        // Wide screens keep a single folio on the left. Stack the two leaves
        // above and below the preview on a narrow screen, clear of the hero.
        const float Span=Narrow?FMath::Min(W-48,760.f):456.f;
        const float X=Narrow?(W-Span)*.5f:32,StartY=Narrow?24:(H-646)*.5f;
        Summary(X,StartY,Span);
        Loadout(X,Narrow?H-378:StartY+292,Span);
        if(Narrow)return;
        const float A=W-362,B=H-292;
        Plate(A,B,330,254,Edge,Back,12);
        const auto Hint=[&](int32 Row,const TCHAR* Action,const TCHAR* Key)
        {
            const float At=B+26+33*Row;
            Label(Action,A+20,At,19,Ivory,138);
            End(Key,A+310,At,19,Gold,145);
        };
        Hint(0,T(TEXT("Move"),TEXT("Mover")),Pad?T(TEXT("Left stick"),TEXT("Analógico esq.")):T(TEXT("WASD or click"),TEXT("WASD ou clique")));
        Hint(1,T(TEXT("Aim"),TEXT("Mirar")),Pad?T(TEXT("Right stick"),TEXT("Analógico dir.")):TEXT("Mouse"));
        Hint(2,T(TEXT("Strike"),TEXT("Atacar")),Pad?TEXT("RT"):T(TEXT("Left mouse"),TEXT("Botão esq.")));
        Hint(3,Heavy(),Pad?TEXT("RB"):T(TEXT("Right mouse"),TEXT("Botão dir.")));
        Hint(4,T(TEXT("Guard"),TEXT("Guarda")),Pad?TEXT("LT"):TEXT("Q"));
        Hint(5,T(TEXT("Evade"),TEXT("Esquiva")),Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")));
        Hint(6,T(TEXT("Heal"),TEXT("Cura")),Pad?TEXT("X"):TEXT("R"));
    }

    void Help()
    {
        const float Span=FMath::Min(W-48,866.f),X=(W-Span)*.5f,Y=(H-700)*.5f;
        Rect(0,0,W,H,Fade(Ink,.54f));
        Plate(X,Y,Span,700,Brass,Back,17,1.8f);
        Bell(*this,X+49,Y+45,55);
        Label(T(TEXT("Controls"),TEXT("Comandos")),X+94,Y+44,37,Ivory,Span-315);
        End(T(TEXT("F1  /  View   Close"),TEXT("F1  /  View   Fechar")),X+Span-30,Y+44,20,Gold,202);
        FlowerRule(X+24,Y+84,Span-48);
        const auto Row=[&](int32 I,const TCHAR* Action,const TCHAR* Keys,const TCHAR* Controller)
        {
            const float At=Y+111+I*31+(I>=10?11:0)+(I>=14?11:0);
            if(I==10||I==14)Rule(X+23,At-21,Span-46);
            Label(Action,X+30,At,20,I?Ivory:Mist,Span*.44f-42);
            Mid(Keys,X+Span*.59f,At,19,Pad?Mist:Gold,Span*.27f);
            if(I==8)
                for(int32 J=0;J<3;++J)DPad(*this,J,X+Span*.85f+(J-1)*39,At,Pad?Gold:Mist,22);
            else Mid(Controller,X+Span*.85f,At,19,Pad?Gold:Mist,Span*.235f);
        };
        Row(0,T(TEXT("ACTION"),TEXT("AÇÃO")),T(TEXT("KEYBOARD / MOUSE"),TEXT("TECLADO / MOUSE")),T(TEXT("GAMEPAD"),TEXT("CONTROLE")));
        Row(1,T(TEXT("Move"),TEXT("Mover")),T(TEXT("WASD / click ground"),TEXT("WASD / clique no chão")),T(TEXT("Left stick"),TEXT("Analógico esq.")));
        Row(2,T(TEXT("Aim"),TEXT("Mirar")),TEXT("Mouse"),T(TEXT("Right stick"),TEXT("Analógico dir.")));
        Row(3,T(TEXT("Strike · hold to repeat"),TEXT("Atacar · segure para repetir")),T(TEXT("Left mouse"),TEXT("Botão esq.")),TEXT("RT"));
        Row(4,T(TEXT("Plant feet"),TEXT("Firmar os pés")),TEXT("Shift"),TEXT("—"));
        Row(5,T(TEXT("Heavy strike / volley"),TEXT("Golpe forte / rajada")),T(TEXT("Right mouse"),TEXT("Botão dir.")),TEXT("RB"));
        Row(6,T(TEXT("Guard · time it to parry"),TEXT("Guarda · apare no impacto")),TEXT("Q"),TEXT("LT"));
        Row(7,T(TEXT("Evade"),TEXT("Esquiva")),T(TEXT("Space"),TEXT("Espaço")),TEXT("A"));
        Row(8,T(TEXT("Cast a spell"),TEXT("Lançar feitiço")),TEXT("1   2   3"),TEXT(""));
        Row(9,T(TEXT("Healing draught"),TEXT("Poção de cura")),TEXT("R"),TEXT("X"));
        Row(10,T(TEXT("Weapon before a fight"),TEXT("Arma antes da luta")),T(TEXT("Left / Right arrows"),TEXT("Setas esq. / dir.")),TEXT("LB  /  RB"));
        Row(11,T(TEXT("Mode before a fight"),TEXT("Modo antes da luta")),TEXT("Tab"),T(TEXT("D-pad down"),TEXT("Direcional baixo")));
        Row(12,T(TEXT("Begin / try again"),TEXT("Começar / tentar de novo")),TEXT("F  /  Enter"),TEXT("Y"));
        Row(13,T(TEXT("Use stairs / ring bell"),TEXT("Subir escada / tocar sino")),TEXT("F"),TEXT("Y"));
        Row(14,T(TEXT("Camera / zoom"),TEXT("Câmera / zoom")),T(TEXT("C / wheel"),TEXT("C / roda do mouse")),TEXT("R3  /  —"));
        Row(15,T(TEXT("Language"),TEXT("Idioma")),TEXT("P"),TEXT("—"));
        Row(16,T(TEXT("Pause"),TEXT("Pausar")),TEXT("Esc"),TEXT("Menu"));
        Row(17,T(TEXT("Return to the city"),TEXT("Voltar à cidade")),TEXT("B"),T(TEXT("Pause menu"),TEXT("Menu de pausa")));
    }
    void Paint()
    {
        if(V.Help)Help();
        else if(V.Phase==EDelvePhase::Fight||V.Phase==EDelvePhase::Offer)
        {
            Vitals();
            Score();
            Encounter();
            if(V.Phase==EDelvePhase::Offer)Offer();
            else{Armament();Actions();}
        }
        else Briefing();
        Flush();
    }
};

void Draw(AHUD& Hud,UCanvas& C,const FDelveView& V)
{
    if(!V.Game||C.SizeX<=0||C.SizeY<=0||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return;
    const bool Narrow=C.SizeX<C.SizeY*1.28f;
    const float K=FMath::Min(C.SizeX/(Narrow?756.f:1160.f),C.SizeY/(Narrow?1000.f:760.f));
    FDelvePanel(Hud,C,V,Narrow,K).Paint();
}
}

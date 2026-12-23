#include "YardStudio.h"
#include "YardHunt.h"
#include "YardMenuPaint.h"
#include "IronStudio.h"
#include "Folio.h"

FString FYardReview::Describe(int32 Row,bool Alternate)const
{
    const bool PT=Test.Portuguese;
    const int32 V=FMath::RoundToInt((Alternate?Compare:Values)[Row]);
    if(Row==Move)
    {
        if(V>=5)return Test.Spells.FindChecked(Base.Spells[V-5]).Name(PT);
        const TCHAR* EN[]={TEXT("Light"),TEXT("Heavy"),TEXT("Bash"),TEXT("Dodge"),TEXT("Guard")};
        const TCHAR* BR[]={TEXT("Rápido"),TEXT("Pesado"),TEXT("Empurrão"),TEXT("Esquiva"),TEXT("Guarda")};
        return PT?BR[V]:EN[V];
    }
    if(Row==Reply)
    {
        if(Test.Hunting())
        {
            if(V==1)return PT?TEXT("Leve"):TEXT("Light");
            if(V==2)return Test.Spells.FindChecked(Test.Fighters[1].Spells[0]).Name(PT);
        }
        const TCHAR* EN[]={TEXT("Still"),TEXT("Block"),TEXT("Late guard"),TEXT("Heavy"),TEXT("Live AI")};
        const TCHAR* BR[]={TEXT("Parado"),TEXT("Bloqueio"),TEXT("Guarda tardia"),TEXT("Pesado"),TEXT("IA ativa")};
        return PT?BR[V]:EN[V];
    }
    if(Row==Height||Row==Distance)return FString::Printf(TEXT("%d cm"),V);
    if(Row==Angle||Row==Lens)return FString::Printf(TEXT("%d°"),V);
    if(Row==Pierce)return FString::Printf(TEXT("%+d pp"),V);
    return FString::Printf(TEXT("%d%%"),V);
}

#include "IronStudio.inl"

void FYardReview::Draw(AHUD& HUD,UCanvas& C)const
{
    using namespace RegiaYardUI;
    if(!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||C.SizeX<=0||C.SizeY<=0)return;
    if(Folio::Iron()){IronStudio::Draw(*this,HUD,C);return;}
    const float K=FMath::Min(C.SizeY/900.f,C.SizeX/1240.f);
    const float W=C.SizeX/K,H=C.SizeY/K;
    FPaint P(HUD,C,K,0,0);
    P.UseGuideType();
    const bool PT=Test.Portuguese;
    const auto& Player=Test.Fighters[0];
    const auto& Other=Test.Fighters[1];
    const FString Weapon=Test.Items.FindChecked(Player.Weapon()).Name(PT);
    const FTint Accent=Second?Azure:Gold;
    const float Y0=(H-900)*.5f;
    P.Plate(20,Y0+24,360,852,Fade(Brass,.85f),Fade(Ink,.95f),13);
    P.Label(PT?TEXT("ESTUDO DE COMBATE"):TEXT("COMBAT STUDY"),44,Y0+53,18,Accent,245);
    P.Diamond(336,Y0+62,23,Fade(Accent,.16f));
    P.Mid(Second?TEXT("B"):TEXT("A"),336,Y0+62,25,Accent);
    P.Label(Weapon,44,Y0+88,30,Ivory,292);
    P.Rule(44,Y0+116,310);
    for(int32 I=0;I<Count;++I)
    {
        const bool Active=I==Selected;
        const FSetting& S=Options[I];
        const float Y=Y0+144+40*I+(I>=Damage?9:0)+(I>=Tempo?9:0);
        if(Active)
        {
            P.Cut(34,Y-17,331,38,Fade(Accent,.21f),Fade(Accent,.06f),5);
            P.Diamond(45,Y,3.5f,Accent);
        }
        P.Label(PT?S.PT:S.EN,57,Y,19,Active?Ivory:Mist,163);
        P.End(Describe(I),348,Y,19,Active?Accent:Ivory,127);
        if(I>Reply)
        {
            const float Unit=289.f/(S.High-S.Low);
            P.Rect(57,Y+14,289,1.5f,Fade(Smoke,.24f));
            P.Rect(57,Y+14,Unit*(Values[I]-S.Low),1.5f,Active?Accent:Fade(Brass,.66f));
            const float Mark=57+Unit*(Compare[I]-S.Low);
            P.Line(Mark,Y+11,Mark,Y+17,Second?Gold:Azure,1.5f);
        }
    }
    P.Rule(44,Y0+761,310);
    P.Label(PT?TEXT("Setas   Selecionar e ajustar"):TEXT("Arrows   Select and adjust"),44,Y0+787,18,Ivory,314);
    P.Label(PT?TEXT("Tab   Trocar A/B      R   Padrão"):TEXT("Tab   Switch A/B      R   Defaults"),44,Y0+815,18,Mist,310);
    P.Label(PT?TEXT("S   Salvar       L   Carregar"):TEXT("S   Save study       L   Load"),44,Y0+843,18,Mist,310);
    const float X=417,Wide=W-X-36,V=H-143;
    P.Cut(X,V,Wide,116,Fade(Ink,.97f),Fade(Slate,.94f),10);
    P.Label(Playing?(PT?TEXT("EM CURSO"):TEXT("PLAYING")):(PT?TEXT("PAUSADO"):TEXT("PAUSED")),X+22,V+24,18,Accent,107);
    P.Label(FString::Printf(TEXT("%03d  /  %03d     %.3f s"),Frame,LastFrame,double(Frame)/120.),X+143,V+24,19,Ivory,202);
    const float Lost=Other.Stats.HP-Other.HP;
    P.End(FString::Printf(TEXT("%s  %.1f      %s  %.0f      Mana  %.0f"),PT?TEXT("Dano"):TEXT("Damage"),
                    Lost,PT?TEXT("Vigor"):TEXT("Stamina"),Player.Stamina,Player.Mana),
                    X+Wide-24,V+24,19,Ivory,Wide-372);
    const float L=X+23,D=Wide-46,At=D*Frame/LastFrame;
    P.Rect(L,V+54,D,2,Fade(Mist,.4f));P.Rect(L,V+54,At,2,Accent);
    for(int32 I=0;I<=30;++I)
    {
        const float X1=L+D*I/30;
        P.Line(X1,V+50,X1,V+(I%5?58:63),Fade(Ivory,.48f));
    }
    for(const auto& E:Test.Events)
    {
        const bool Hit=E.Kind=="impact"||E.Kind=="block"||E.Kind=="parry"||E.Kind=="break"||E.Kind=="miss";
        if(Hit)P.Diamond(L+D*E.Clock/3.f,V+54,6,E.Kind=="impact"?Rose:Azure);
    }
    P.Diamond(L+At,V+54,7,Accent);
    const FString Transport=PT?(Playing?TEXT("Espaço   Pausa"):TEXT("Espaço   Retomar")):
                               (Playing?TEXT("Space   Pause"):TEXT("Space   Resume"));
    P.Label(Transport+(PT?TEXT("      , / .   Quadro      Shift   Passo maior      Home   Início"):
                         TEXT("       , / .   Step       Shift   Larger step       Home   Start")),L,V+88,18,Mist,D-132);
    P.End(PT?TEXT("F7   Sair"):TEXT("F7   Exit"),X+Wide-23,V+88,19,Accent,115);
    const float Box=W-383;
    P.Cut(Box,25,347,61,Fade(Ink,.94f),Fade(Ink,.86f),8);
    const auto* Q=YardHunt::Find(Other.Creature);
    const FString Status=Q?Q->Name(PT)+(PT?TEXT("   ·   Estudo"):TEXT("   ·   Study")):
        FString(PT?TEXT("Simulação   ·   Treino sem prêmios"):TEXT("Simulation   ·   No rewards"));
    P.Mid(FlashTime>0?Message:Status,
          Box+173,55,19,FlashTime>0?Up:Ivory,322);
    P.Flush();
}

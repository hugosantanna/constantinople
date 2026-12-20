#include "StoryGuide.h"
#include "DistrictMode.h"
#include "Passers.h"
#include "ChapterRun.h"
#include "ChapterStory.h"
#include "YardJournal.h"

// A read-only projection of the save and the same live targets used by E.
// Story transitions stay in the journal, chapter and district controllers.
FStoryGoal StoryGuide::Resolve(const ADistrictMode& Mode)
{
    FStoryGoal G;
    if(!Mode.Journal||!Mode.Chapter)return G;
    const auto& J=*Mode.Journal;
    const auto& Run=*Mode.Chapter;
    const auto& S=Run.State;
    const bool PT=Mode.bPortuguese;
    const bool Pad=Run.Pad;
    auto L=[PT](const TCHAR* EN,const TCHAR* BR){return FString(PT?BR:EN);};
    const FString Book=Pad?TEXT("RB + View"):TEXT("Tab");
    if(Run.Active)
    {
        if(!Run.HasTarget||Run.Fighting||Run.Talk||Run.Failed)return G;
        G.Title=Run.OptionalTarget?ChapterStory::SideTitle(PT):ChapterStory::Title(S.Step,PT);
        G.Side=Run.OptionalTarget;
        G.Spatial=true;
        G.Target=Run.WalkTarget;
        G.Action=Run.Prompt;
        return G;
    }
    if(J.Stage<6)
    {
        G.Title=L(TEXT("The Blue Knot"),TEXT("O nó azul"));
        G.Available=J.Stage==0;
        G.Return=J.Stage==4;
        if(J.Stage==3)
        {
            G.Action=L(TEXT("Beat Leon in a duel or parry or dodge five blows in his drill."),
                       TEXT("Vença Leão em duelo ou faça cinco aparadas ou esquivas no treino."));
            G.Hint=Pad?L(TEXT("L3   Yard   ·   LB   Training   ·   Duel or Drill   ·   Y   Start"),TEXT("L3   Pátio   ·   LB   Treino   ·   Duelo ou Exercício   ·   Y   Iniciar")):
                       L(TEXT("B   Yard   ·   4   Training   ·   Duel or Drill   ·   F   Start"),TEXT("B   Pátio   ·   4   Treino   ·   Duelo ou Exercício   ·   F   Iniciar"));
            return G;
        }
        if(J.Stage==5)
        {
            G.Action=L(TEXT("Decide who pays for the missing sack."),TEXT("Decida quem vai pagar pelo saco que sumiu."));
            G.Hint=(Pad?FString(TEXT("RB + L3")):FString(TEXT("J")))+
                L(TEXT("   Open your journal and review both verdicts"),TEXT("   Abra o diário e veja as duas decisões"));
            return G;
        }
        const bool Oven=J.Stage==2;
        G.Stop=Oven?2:9;
        const auto* People=Mode.Pedestrians.Get();
        const bool DayOff=!Oven&&Mode.bNight;
        if(People&&!DayOff)
            G.Spatial=People->StoryTarget(Oven,Mode.bNight,G.Target,G.Person);
        const FString Use=Pad?TEXT("A"):TEXT("E");
        if(Oven)
        {
            G.Action=L(TEXT("Buy a loaf from the seller at the Mese bakery."),
                       TEXT("Compre um pão do vendedor na padaria da Mese."));
            G.Hint=Mode.bMap?L(TEXT("Go through the middle arch and turn left."),TEXT("Passe pelo arco central e vire à esquerda.")):
                Mode.Trade.bInReach?Use+L(TEXT("   Talk to the seller   ·   One coin"),TEXT("   Falar com o vendedor   ·   Uma moeda")):
                Pad?L(TEXT("View   Mese bakery   ·   Left through the middle arch"),
                      TEXT("View   Padaria da Mese   ·   À esquerda no arco central")):
                    L(TEXT("M   3   ·   Through the middle arch, then left   ·   E"),
                      TEXT("M   3   ·   Entre pelo arco central e vire à esquerda   ·   E"));
            return G;
        }
        if(J.Stage==0)
            G.Action=L(TEXT("Meet Anna or Leontios at the well about a linen note."),
                       TEXT("Fale com Anna ou Leontios no poço sobre o bilhete."));
        else if(J.Stage==1)
            G.Action=L(TEXT("Show the blue thread to Anna or Leontios at the well."),
                       TEXT("Mostre o fio azul a Anna ou Leontios no poço."));
        else
            G.Action=L(TEXT("Bring Leon’s seal to Anna or Leontios at the well."),
                       TEXT("Leve o selo de Leão a Anna ou Leontios no poço."));
        if(DayOff)
        {
            // On the map, gamepad Y visits a landmark. On foot it advances time.
            G.Hint=Mode.bMap?L(TEXT("Close the map. "),TEXT("Feche o mapa. ")):
                             L(TEXT("They return by day. "),TEXT("Eles voltam de dia. "));
            G.Hint+=Pad?L(TEXT("Press Y on the gamepad until morning."),TEXT("Use Y no controle até amanhecer.")):
                        L(TEXT("Press L until morning."),TEXT("Aperte L até amanhecer."));
        }
        else if(Mode.bMap)
            G.Hint=L(TEXT("Look left on arrival. Talk to the marked witness."),TEXT("Ao chegar, olhe à esquerda e fale com a testemunha."));
        else if(Pad)
            G.Hint=L(TEXT("View   Lane by the well   ·   A   Talk"),
                     TEXT("View   Rua do poço   ·   A   Falar"));
        else if(J.Stage==0)
            G.Hint=L(TEXT("M   0   Well   ·   E   Talk   ·   J   Read the note"),
                     TEXT("M   0   Poço   ·   E   Falar   ·   J   Ler o bilhete"));
        else
            G.Hint=L(TEXT("M   0   Lane by the well   ·   Look left   ·   E   Talk"),
                     TEXT("M   0   Rua do poço   ·   Olhe à esquerda   ·   E   Falar"));
        return G;
    }

    if(Mode.IsFirstHill())return G;

    // Upper Lykos is beyond the edges of the illustrated precinct map.
    // Travel is through the ledger, never via a fictional pin in the city.
    if(S.Step>=8&&S.SideDone)return G;
    G.Side=!S.SideDone&&(S.TracksSide||S.Step>=8);
    G.Available=S.Step>=8&&!S.TracksSide;
    G.Title=G.Side?ChapterStory::SideTitle(PT):ChapterStory::Heading(PT);
    if(G.Side&&S.Step>=3)
    {
        G.Action=ChapterStory::SideGoal(S.Rescued,PT);
        G.Hint=Book+(G.Available?
            L(TEXT("   Choose the optional quest and enter the crypt"),TEXT("   Escolha a missão secundária e entre na cripta")):
            L(TEXT("   Return to the crypt"),TEXT("   Voltar à cripta")));
    }
    else
    {
        if(S.Step<=1)G.Action=L(TEXT("Find Saint Thekla’s in the Upper Lykos Valley."),
                                TEXT("Encontre Santa Tecla no alto vale do Lico."));
        else if(G.Side)G.Action=L(TEXT("Defend the nave to reach the burial tags."),
                                  TEXT("Defenda a nave para chegar às placas funerárias."));
        else G.Action=ChapterStory::Objective(S.Step,PT);
        G.Hint=Book+L(TEXT("   Campaign   ·   "),TEXT("   Campanha   ·   "))+FString(Pad?TEXT("A"):TEXT("Enter"))+
            (S.Step<=1?L(TEXT("   Travel"),TEXT("   Viajar")):L(TEXT("   Resume"),TEXT("   Continuar")));
    }
    return G;
}

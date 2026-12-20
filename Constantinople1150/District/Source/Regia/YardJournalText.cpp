#include "YardJournal.h"

// The line belongs to the passenger who landed, even after changing
// equipment in the yard. The note itself never changes between readings.
FString FYardJournal::FirstThought(bool PT)const
{
    if(Stage!=0||Calling.IsNone())return {};
    if(Calling=="warden")return PT?TEXT("Fico pensando com quem o menino dividiu o pão."):
        TEXT("I wonder who the boy shared his loaf with.");
    if(Calling=="breaker")return PT?TEXT("Já amarrei barcos ao cais com menos força."):
        TEXT("I’ve tied ships to the quay with a gentler hand.");
    if(Calling=="scout")return PT?TEXT("Já segui rastros menores entre os juncos."):
        TEXT("I’ve followed smaller tracks through the reeds.");
    if(Calling=="lancer")return PT?TEXT("Bato duas vezes no nó. Desta vez nada responde."):
        TEXT("I tap the knot twice. No answer this time.");
    if(Calling=="sage")return PT?TEXT("Repito os dois números sem emitir um som."):
        TEXT("I mouth both numbers again, without a sound.");
    if(Calling=="duelist")return PT?TEXT("Mantenho o linho bem longe da minha lâmina."):
        TEXT("I keep the linen well away from my blade.");
    return {};
}

// The Blue Knot is original fiction. Keep the period parallel about loaf
// weight separate from the witnesses' claims. See Docs/TheBlueKnot.md.
void FYardJournal::Compose(bool PT)
{
    auto L=[PT](const TCHAR* EN,const TCHAR* BR){return FString(PT?BR:EN);};
    Title=L(TEXT("The Blue Knot"),TEXT("O nó azul"));
    Marks={L(TEXT("Well"),TEXT("Poço")),L(TEXT("Oven"),TEXT("Forno")),L(TEXT("Yard"),TEXT("Pátio")),
        L(TEXT("Witness"),TEXT("Relato")),L(TEXT("Seal"),TEXT("Selo"))};
    Choices.Reset();Details.Reset();
    const FString Leon=L(TEXT("Leon"),TEXT("Leão"));
    const FString Meet=Pad?L(TEXT("By day, press View. Choose Lane by the well, look left and greet with A."),
                         TEXT("De dia, use View e escolha Rua do poço. Olhe à esquerda e cumprimente com A.")):
                        L(TEXT("In daylight, press M then 0. Look left and use E to greet them."),
                         TEXT("De dia, aperte M e 0. Olhe à esquerda e use E para cumprimentar."));
    const FString People=L(TEXT("Greet Anna or Leontios beside the well."),TEXT("Fale com Anna ou Leontios perto do poço."));
    if(Stage==0)
    {
        Chapter=L(TEXT("A note without a name"),TEXT("Um bilhete sem nome"));
        Voice=L(TEXT("A scrap of linen"),TEXT("Um retalho de linho"));
        Line=L(TEXT("Twelve sacks left the oven. Eleven reached the watch. By dusk they’ll blame the baker."),
               TEXT("Doze sacos saíram do forno. Onze chegaram à guarda. Até o anoitecer vão culpar o padeiro."));
        Body=L(TEXT("A blue thread holds the linen shut. Someone has tied it twice, so tightly that a sliver of pale crust is caught under the second knot."),
               TEXT("Um fio azul fecha o retalho. Alguém deu dois nós tão apertados que uma lasca de pão ficou presa sob o segundo."));
        Goal=L(TEXT("Find out who tied the thread."),TEXT("Descubra quem amarrou o fio."));
        Hint=L(TEXT("The trail begins at the well. You can return to this note at any time."),
               TEXT("A pista começa no poço. Você pode voltar a este bilhete quando quiser."));
        Choices={L(TEXT("Follow the thread"),TEXT("Seguir o fio"))};
        Details={L(TEXT("Start at the well. Your place in the city stays the same."),
                   TEXT("Comece no poço. Você fica onde está na cidade."))};
    }
    else if(Stage==1)
    {
        Chapter=L(TEXT("The price of blue"),TEXT("O preço do azul"));
        Voice=L(TEXT("The baker’s boy"),TEXT("O ajudante do padeiro"));
        Line=L(TEXT("Nobody here wastes dye on sackcloth. Ask the two who argue over knots at the well."),
               TEXT("Ninguém aqui gasta tinta em sacaria. Pergunte à dupla que discute os nós no poço."));
        Body=L(TEXT("Most of the blue rubs off on your thumb. One strand stays dark. Beneath the dye it is waxed, like a thread pulled through a seal."),
               TEXT("Quase todo o azul sai no seu polegar. Um fio continua escuro. Sob a tintura há cera, como num cordão passado por um selo."));
        Goal=People;Hint=Meet;
    }
    else if(Stage==2)
    {
        Chapter=L(TEXT("A coin for a loaf"),TEXT("Um pão por uma moeda"));
        Voice=Witness=="Anna"?TEXT("Anna"):TEXT("Leontios");
        Line=Witness=="Anna"?L(TEXT("I tied the first knot. I’d never pull the second one like that. It cuts the bread."),
            TEXT("O primeiro nó é meu. Nunca apertaria o segundo assim. Ele corta o pão.")):
            L(TEXT("Anna counts the sacks. I count the coins. Another hand pulled this thread."),
              TEXT("Anna conta os sacos. Eu conto as moedas. Outra mão puxou esse fio."));
        Body=L(TEXT("The watch says the loaves have grown lighter. Grain costs more this week. A smaller loaf for the same coin would explain the weight. It would hardly explain a missing sack."),
               TEXT("A guarda diz que os pães estão mais leves. O trigo encareceu. Um pão menor pelo mesmo preço explicaria o peso. Ainda falta um saco inteiro."));
        Goal=L(TEXT("Buy a loaf at the bread counter and check the tie."),TEXT("Compre um pão no balcão e examine o laço."));
        Hint=Pad?L(TEXT("View opens the map. Choose Mese bakery. Past the arch, face the seller and press A."),
               TEXT("Use View e escolha Padaria da Mese. Após o arco, olhe para o vendedor e use A.")):
             L(TEXT("M then 3. Go under the central arch. Face the seller on the left and press E."),
               TEXT("M e 3. Passe pelo arco central. Vire para o vendedor à esquerda e use E."));
    }
    else if(Stage==3)
    {
        Chapter=L(TEXT("The other hand"),TEXT("A outra mão"));
        Voice=L(TEXT("The seller"),TEXT("O vendedor"));
        Line=L(TEXT("Watch the thumb. A man who binds a shield ties the cord back on itself."),
               TEXT("Olhe o polegar. Quem amarra um escudo dobra o cordão sobre ele mesmo."));
        Body=L(TEXT("The twist under your loaf is loose. The double knot on the note is a shield knot. Leon has agreed to show you how his watch binds a strap, if you can hold your ground."),
               TEXT("O laço do seu pão está frouxo. O nó duplo do bilhete é de escudo. Leão vai mostrar como a guarda prende a correia se você aguentar o treino."));
        Goal=L(TEXT("Beat Leon in a duel or parry or dodge five blows in his drill."),
               TEXT("Vença Leão em duelo ou faça cinco aparadas ou esquivas no treino."));
        Hint=Pad?L(TEXT("L3 opens the yard. Press LB, pick Duel or Drill, then press Y. Any difficulty counts."),
               TEXT("L3 abre o pátio. Use LB, escolha Duelo ou Exercício e aperte Y. Vale qualquer nível.")):
             L(TEXT("B opens the yard. Press 4, pick Duel or Drill, then press F. Any difficulty counts."),
               TEXT("B abre o pátio. Use 4, escolha Duelo ou Exercício e aperte F. Vale qualquer nível."));
    }
    else if(Stage==4)
    {
        Chapter=L(TEXT("An empty hook"),TEXT("Um gancho vazio"));
        Voice=Leon;
        Line=L(TEXT("I took the twelfth sack. The men had bread. The families sleeping by the well had none."),
               TEXT("Peguei o décimo segundo saco. Meus homens tinham pão. As famílias no poço, não."));
        Body=Method=="drill"?L(TEXT("As you lower your guard Leon shows you the hook beside the scales. His own seal once hung there. He asks you to hear the people who ate before you tell his captain."),
            TEXT("Quando você baixa a guarda, Leão mostra onde pendurava seu selo junto à balança. Pede que ouça quem comeu antes de falar com o capitão.")):
            L(TEXT("Leon yields. His shield strap bears the double knot. He puts his seal in your hand. Before answering the captain, hear the people who ate."),
              TEXT("Leão se rende. A correia do escudo tem o nó duplo. Ele põe o selo na sua mão. Antes de responder ao capitão, ouça quem comeu."));
        Goal=L(TEXT("Take Leon’s seal back to Anna or Leontios."),TEXT("Leve o selo de Leão a Anna ou Leontios."));Hint=Meet;
    }
    else if(Stage==5)
    {
        Chapter=L(TEXT("Whose name goes down?"),TEXT("Qual nome fica no livro?"));
        Voice=Meeting=="Anna"?TEXT("Anna"):TEXT("Leontios");
        Line=Meeting=="Anna"?L(TEXT("I can feed them tomorrow. I can’t do it if the baker loses his oven."),
               TEXT("Amanhã posso dar comida a eles. Se o padeiro perder o forno, não posso.")):
            L(TEXT("There were twelve mouths at that wall. I know every name. Must the captain know them too?"),
              TEXT("Havia doze bocas junto ao muro. Sei cada nome. O capitão também precisa saber?"));
        Body=L(TEXT("The baker can be cleared either way. Leon will sign the true count. Anna can put the bread on the neighbours’ account instead, but they will owe the price of it."),
               TEXT("O padeiro pode ser inocentado. Leão aceita assinar a conta certa. Anna também pode lançar o pão na conta dos vizinhos, que ficam com a dívida."));
        Goal=Confirm?L(TEXT("Confirm your choice to close this case."),TEXT("Confirme sua escolha para encerrar o caso.")):
            L(TEXT("Decide who will carry the cost."),TEXT("Decida quem vai arcar com o custo."));
        Hint=Confirm?(Pad?L(TEXT("Press A again to keep this ending. B cancels."),TEXT("A outra vez para manter o final. B cancela.")):
            L(TEXT("Confirm again to keep this ending. Esc cancels."),TEXT("Confirme de novo para manter o final. Esc cancela."))):
            L(TEXT("Your choice unlocks one seal for the neck slot in the yard."),TEXT("Sua escolha libera um selo para usar no pescoço no pátio."));
        Choices={L(TEXT("Record Leon’s name"),TEXT("Registrar o nome de Leão")),L(TEXT("Take up Anna’s collection"),TEXT("Aceitar a coleta de Anna"))};
        Details={L(TEXT("Balance seal. Greater poise and lower guard cost."),TEXT("Selo da balança. Mais firmeza e menor custo de guarda.")),
                 L(TEXT("Knot seal. Recover mana and stamina more quickly."),TEXT("Selo do nó. Recupere mana e vigor mais rápido."))};
    }
    else
    {
        const bool Scales=Path==1;
        Chapter=Scales?L(TEXT("The honest measure"),TEXT("A medida justa")):L(TEXT("The common purse"),TEXT("A bolsa comum"));
        Voice=Scales?Leon:TEXT("Anna");
        Line=Scales?L(TEXT("Two weeks’ pay. The captain took it from me himself. The oven is still going."),
            TEXT("Duas semanas de soldo. O capitão mesmo descontou. O forno continua aceso.")):
            L(TEXT("He came to pay his share. I made him stand in line like the rest of us."),
              TEXT("Ele veio pagar a parte dele. Fiz com que entrasse na fila como todos nós."));
        Body=Scales?L(TEXT("The baker keeps his place. Leon is off the bread watch. A new copper balance hangs above the counter. There is still a line of people at the wall."),
            TEXT("O padeiro mantém seu posto. Leão deixa de vigiar o pão. Uma balança de cobre nova pende sobre o balcão. Ainda há gente na fila junto ao muro.")):
            L(TEXT("The neighbours pay in small coins and work. The baker tears up the charge. By evening, twelve blue threads hang from the well, each tied only once."),
              TEXT("Os vizinhos pagam com moedas e trabalho. O padeiro rasga a cobrança. À tarde há doze fios azuis no poço, cada um com um só nó."));
        Goal=Scales?L(TEXT("Balance seal earned."),TEXT("Você ganhou o selo da balança.")):
            L(TEXT("Knot seal earned."),TEXT("Você ganhou o selo do nó."));
        Hint=Pad?L(TEXT("L3 opens the yard. Choose Neck in Equipment to wear your seal."),
               TEXT("L3 abre o pátio. Em Equipamento, vá a Pescoço para usar o selo.")):
             L(TEXT("B opens the yard. Choose Neck in Equipment to wear your seal."),
               TEXT("B abre o pátio. Em Equipamento, vá a Pescoço para usar o selo."));
    }
    if(!Writable)Hint=L(TEXT("Journal unavailable. This visit's progress is temporary."),
                        TEXT("Diário indisponível. O progresso desta visita é temporário."));
}

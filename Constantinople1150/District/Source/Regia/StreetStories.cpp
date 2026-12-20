#include "StreetTalk.h"
#include "YardJournal.h"

// Fictional exchanges. Each reply has one identity across both languages.
// Hearing witnesses changes the case only after a question about evidence.
bool FStreetTalk::Knows(FName Speaker)
{
    return Speaker=="Anna"||Speaker=="Leontios"||Speaker=="seller"||
           Speaker=="Thekla"||Speaker=="Kosmas";
}

void FStreetTalk::Compose(const FYardJournal& J,bool PT)
{
    const bool Anna=Who=="Anna",Seller=Who=="seller",Reader=Who=="Kosmas";
    const bool Letter=Reader||Who=="Thekla";
    const int32 At=J.Stage;
    View.PT=PT;
    View.Choices.Reset();
    Replies.Reset();
    auto L=[PT](const TCHAR* English,const TCHAR* Brasil){return FString(PT?Brasil:English);};
    auto Say=[&](const TCHAR* English,const TCHAR* Brasil){View.Line=L(English,Brasil);};
    auto Ask=[&](EReply Key,const TCHAR* English,const TCHAR* Brasil)
    {
        Replies.Add(Key);
        View.Choices.Add(L(English,Brasil));
    };
    auto Goodbye=[&](){Ask(EReply::Leave,TEXT("I’ll leave you to it."),TEXT("Vou deixar você em paz."));};
    auto More=[&](){Ask(EReply::Welcome,TEXT("I wanted to ask something else."),TEXT("Queria perguntar outra coisa."));};
    auto Review=[&](){Ask(EReply::Journal,TEXT("Let me look at both accounts."),TEXT("Quero examinar as duas versões."));};
    View.Speaker=Seller?L(TEXT("Bread seller"),TEXT("Vendedor de pão")):Who.ToString();
    View.Quest=!Letter&&(Seller?At==2:At==0||At==1||At==4||At==5);

    if(Letter)
    {
        View.Role=Reader?L(TEXT("Letter reader"),TEXT("Leitor de cartas")):L(TEXT("Spinner"),TEXT("Fiandeira"));
        if(Topic==EReply::Welcome)
        {
            if(Reader)Say(TEXT("She’s heard the letter four times. On the fifth I left out the bit about the storm. She caught me."),
                          TEXT("Ela ouviu a carta quatro vezes. Na quinta, pulei a parte da tempestade. Ela percebeu."));
            else Say(TEXT("He says my boy is coming home. Read that last line to me again, would you? He keeps swallowing the words."),
                     TEXT("Ele diz que meu filho vem pra casa. Pode ler a última linha de novo? Ele vive engolindo as palavras."));
            Ask(EReply::Sea,TEXT("Which ship should I look for?"),TEXT("Que navio devo procurar?"));
            Ask(EReply::Story,TEXT("What does the last line say?"),TEXT("O que diz a última linha?"));
        }
        else if(Topic==EReply::Sea)
        {
            if(Reader)Say(TEXT("A single sail, patched in three places. She can tell you who stitched each one. Ask her."),
                          TEXT("Uma vela só, com três remendos. Ela sabe quem costurou cada um. Pergunte a ela."));
            else Say(TEXT("Three patches. The small round one is his first try with a needle. He stitched it to his sleeve."),
                     TEXT("Três remendos. O redondo foi a primeira vez que ele pegou numa agulha. Costurou o pano na própria manga."));
            Ask(EReply::Story,TEXT("And the last line?"),TEXT("E a última linha?"));
        }
        else
        {
            if(Reader)Say(TEXT("“Put the blue cup on the shelf.” She put it away when he left. Now she makes me read that line until it sounds like him."),
                          TEXT("“Ponha a caneca azul na prateleira.” Ela guardou a caneca quando ele partiu. Agora me faz repetir a frase até ouvir a voz dele."));
            else Say(TEXT("“Put the blue cup on the shelf.” There. You read it the way he says it. Kosmas gives him such a fine voice."),
                     TEXT("“Ponha a caneca azul na prateleira.” Isso. Você leu do jeito que ele fala. O Kosmas dá uma voz tão elegante ao meu menino."));
            Ask(EReply::Sea,TEXT("I’ll keep an eye out. Which sail?"),TEXT("Vou ficar de olho. Qual é a vela?"));
        }
        Goodbye();
        return;
    }

    if(Seller)
    {
        View.Role=L(TEXT("Mese bakery"),TEXT("Padaria da Mese"));
        if(Topic==EReply::Strap)
            Say(TEXT("Here, put your thumb through this loop. See how it bites? A baker needs the knot to slip. Ask Leon in the Bronze Yard what a guard needs."),
                TEXT("Ponha o polegar nesta volta. Aperta, viu? O nó de padeiro tem que soltar. Pergunte a Leão no Pátio de Bronze que nó um guarda usa."));
        else if(Topic==EReply::Sacks)
            Say(TEXT("Grain went up. The loaf shrank. A man can argue with my scales all morning. Let him show me how a whole sack got lighter than air."),
                TEXT("O trigo subiu. O pão encolheu. Podem discutir com a minha balança a manhã toda. Só quero ver explicar como um saco inteiro virou vento."));
        else if(Topic==EReply::Cart)
        {
            if(Ending==1)Say(TEXT("The cart came back with wheat. The boy sat on the axle all morning. He kept a piece of the first loaf."),
                             TEXT("A carroça voltou com trigo. O menino passou a manhã sentado no eixo. Guardou um pedaço do primeiro pão."));
            else if(Ending==2)Say(TEXT("The watch took the steward. They might have left us the wheat. I’ve been cutting every loaf in two."),
                                  TEXT("A guarda levou o feitor. Bem que podia ter deixado o trigo. Estou cortando cada pão ao meio."));
            else Say(TEXT("The boy went after the wheat cart. A carter saw him take the road to Saint Thekla’s, up the Lykos. Why would he go there after dark?"),
                     TEXT("O menino foi atrás da carroça de trigo. Viram ele na estrada de Santa Tecla, lá no alto vale do Lico. O que foi fazer lá de noite?"));
        }
        else if(Carrying)Say(TEXT("You’ve got one tucked away. Take it out. I’ll show you how it was tied."),
                             TEXT("Você ainda tem um pão guardado. Tire daí. Vou mostrar como foi amarrado."));
        else if(Coins<1)Say(TEXT("Your purse is empty. Questions are still free."),TEXT("Sua bolsa está vazia. Perguntar ainda é de graça."));
        else if(At>=6&&J.Path==2)Say(TEXT("The neighbours put their names down. Now I have to remember which of them like a dark crust."),
                                     TEXT("Os vizinhos deram os nomes. Agora preciso lembrar quem prefere a casca bem tostada."));
        else if(At>=6)Say(TEXT("Try the new scales yourself. Even Leon’s captain comes here for bread now."),
                          TEXT("Experimente a balança nova. Até o capitão de Leão vem buscar pão agora."));
        else if(At==2)Say(TEXT("That blue thread again. Put it beside one of my loaves and you’ll see the difference. One coin."),
                          TEXT("Esse fio azul de novo. Ponha ao lado de um pão meu e vai ver a diferença. Uma moeda."));
        else Say(TEXT("One coin a loaf. Pick the one you want. Mind your fingers on the back row."),
                 TEXT("Uma moeda por pão. Escolha o seu. Cuidado com os dedos na fileira de trás."));
        if(Carrying)Ask(EReply::Bread,TEXT("Let’s look at the loaf I have."),TEXT("Vamos ver o pão que guardei."));
        else if(Coins>0)Ask(EReply::Bread,TEXT("I’ll take a loaf.  (1 coin)"),TEXT("Quero um pão.  (1 moeda)"));
        if(At>=6&&Topic!=EReply::Cart)Ask(EReply::Cart,TEXT("What happened to the delivery?"),TEXT("O que houve com a entrega?"));
        else if(Topic!=EReply::Sacks)Ask(EReply::Sacks,TEXT("Why are the loaves so small?"),TEXT("Por que os pães estão tão pequenos?"));
        if(Topic!=EReply::Strap)Ask(EReply::Strap,TEXT("Show me how you tie a sack."),TEXT("Mostre como se amarra um saco."));
        else More();
        Goodbye();
        return;
    }

    View.Role=Anna?L(TEXT("Cloth seller"),TEXT("Vendedora de tecidos")):L(TEXT("Clerk"),TEXT("Escrivão"));
    auto Evidence=[&]()
    {
        if(At==0)Ask(EReply::TakeNote,TEXT("I have a linen note. I’ll look into it."),TEXT("Tenho um bilhete de linho. Vou investigar."));
        else if(At==1)Ask(EReply::Thread,TEXT("Look at the thread. Who tied these knots?"),TEXT("Veja o fio. Quem deu esses nós?"));
        else if(At==2)Ask(EReply::Sacks,TEXT("How do I prove a sack is missing?"),TEXT("Como provo que falta um saco?"));
        else if(At==3)Ask(EReply::Trial,TEXT("How can I get Leon to talk?"),TEXT("Como faço Leão falar?"));
        else if(At==4)Ask(EReply::Seal,TEXT("Leon showed me his seal. Who ate the bread?"),TEXT("Leão me mostrou o selo. Quem comeu o pão?"));
        else if(At==5)Review();
        else Ask(EReply::Aftermath,TEXT("What came of our decision?"),TEXT("O que aconteceu depois da nossa decisão?"));
    };
    if(Topic==EReply::Welcome)
    {
        if(At==0)
        {
            if(Anna)Say(TEXT("See that boy running? He’s been to the well three times with an empty bucket. This time he left me a scrap of blue thread."),
                        TEXT("Viu aquele menino correndo? Já veio três vezes ao poço com o balde vazio. Dessa vez me deixou um fio azul."));
            else Say(TEXT("The baker’s boy wanted me to write two numbers on linen. Twelve and eleven. Wouldn’t let me sign my name."),
                     TEXT("O ajudante do padeiro me pediu que escrevesse dois números num retalho. Doze e onze. Não deixou que eu assinasse."));
        }
        else if(At==1)
        {
            if(Anna)Say(TEXT("Careful. If you untie it, I can tell you whose thread it is, but I can’t tell you who pulled it."),
                        TEXT("Cuidado. Se desatar os nós, vou saber de quem é o fio, mas não quem o puxou."));
            else Say(TEXT("That’s my hand on the linen. I left a little space between the numbers in case the boy changed his mind."),
                     TEXT("A letra no linho é minha. Deixei um espaço entre os números, caso o menino mudasse de ideia."));
        }
        else if(At==2)Say(TEXT("Have you been to the oven? The seller works on the left as you go in. Ask for bread before you ask for names."),
                          TEXT("Já foi ao forno? O vendedor fica à esquerda de quem entra. Peça pão antes de pedir nomes."));
        else if(At==3)Say(TEXT("Leon’s in the yard. Whatever you do, keep your guard up."),
                          TEXT("Leão está no pátio. Seja o que for fazer, mantenha a guarda alta."));
        else if(At==4)
        {
            if(Anna)Say(TEXT("You’ve been to the yard. I know that red mark a strap leaves on the wrist. Did Leon tell you why?"),
                        TEXT("Você foi ao pátio. Reconheço a marca vermelha da correia no pulso. Leão explicou por quê?"));
            else Say(TEXT("Put the seal down here. My hand shook the last time I had to count in front of the captain."),
                     TEXT("Ponha o selo aqui. Minha mão tremeu da última vez que tive de fazer as contas na frente do capitão."));
        }
        else if(At==5)Say(TEXT("One man can sign for the sack, or twelve families can. The captain is waiting for the book."),
                          TEXT("Um homem pode assinar pelo saco, ou doze famílias. O capitão está esperando o livro."));
        else if(Anna)Say(TEXT("Here to buy cloth this time? I can spare a little blue."),TEXT("Desta vez veio comprar tecido? Ainda sobrou um pouco de azul."));
        else Say(TEXT("You’ve caught me working out how many loaves fit in a tunic. My daughter says seven."),
                 TEXT("Estou calculando quantos pães cabem numa túnica. Minha filha diz que cabem sete."));
        Evidence();
        if(At==4||At==5)Ask(EReply::Neighbours,TEXT("What if I leave Leon’s name out?"),TEXT("E se eu deixar o nome de Leão de fora?"));
        else if(At<4)Ask(EReply::Stranger,TEXT("Why trust someone who just stepped off a boat?"),TEXT("Por que confiar em quem acabou de desembarcar?"));
        Ask(EReply::Family,Anna?TEXT("What makes this blue so dear?"):TEXT("Who is the blue cloth for?"),
            Anna?TEXT("Por que esse azul é tão caro?"):TEXT("Para quem é o pano azul?"));
        Goodbye();
        return;
    }

    switch(Topic)
    {
    case EReply::TakeNote:
        Say(TEXT("Twelve sacks left the oven. The watch signed for eleven. By dusk the baker loses his oven unless someone can account for the last one."),
            TEXT("Doze sacos saíram do forno. A guarda assinou por onze. Ao anoitecer o padeiro perde o forno se ninguém der conta do último saco."));
        Evidence();
        Ask(EReply::Journal,TEXT("Let me read the note myself."),TEXT("Quero ler o bilhete."));
        break;
    case EReply::Thread:
        if(Anna)Say(TEXT("This loose loop is mine. That second knot would cut the bread. Buy a loaf on the Mese. See if the seller ties his that tight."),
                    TEXT("Esta laçada frouxa é minha. O segundo nó cortaria o pão. Compre um pão na Mese e veja se o vendedor aperta o laço assim."));
        else Say(TEXT("Anna counts the sacks. I count the coins. That second knot belongs to neither of us. Buy a loaf at the bakery and compare the ties."),
                 TEXT("Anna conta os sacos. Eu conto as moedas. Nenhum de nós deu o segundo nó. Compre um pão na padaria e compare os laços."));
        Ask(EReply::Leave,TEXT("I’ll go to the bakery."),TEXT("Vou à padaria."));
        Ask(EReply::Sacks,TEXT("Could the watch simply have weighed it wrong?"),TEXT("Será que a guarda só errou na pesagem?"));
        break;
    case EReply::Sacks:
        Say(TEXT("A lighter loaf explains the weight. It can’t explain an empty hook on the cart. Look under your loaf for the twist in the string."),
            TEXT("Um pão menor explica o peso. Não explica um gancho vazio na carroça. Procure a volta do cordão embaixo do pão."));
        break;
    case EReply::Trial:
        Say(TEXT("Go to the Bronze Yard. Beat him in a duel, or stand your ground through five blows. He gives his word to anyone who can do that."),
            TEXT("Vá ao Pátio de Bronze. Vença Leão em duelo ou defenda cinco golpes. A quem consegue isso ele dá sua palavra."));
        break;
    case EReply::Seal:
        if(Anna)Say(TEXT("Twelve families. Here, feel the hem of my apron. Twelve coins sewn inside. The captain can have those or he can have Leon’s name."),
                    TEXT("Doze famílias. Sinta a bainha do meu avental. Doze moedas costuradas por dentro. O capitão pode ficar com elas ou com o nome de Leão."));
        else Say(TEXT("Twelve families by the wall. I know every name. Must the captain know them too? Leon will sign for it. Anna has another way."),
                 TEXT("Doze famílias junto ao muro. Sei cada nome. O capitão também precisa saber? Leão aceita assinar. Anna tem outra saída."));
        Review();
        Ask(EReply::Neighbours,TEXT("Tell me what it will cost them."),TEXT("Diga quanto isso vai custar a eles."));
        break;
    case EReply::Neighbours:
        Say(TEXT("The baker keeps his oven either way. Sign for Leon and he loses his post. Put it on the neighbours’ account and we’ll owe the baker for the winter."),
            TEXT("O padeiro mantém o forno de qualquer jeito. Com o nome de Leão, ele perde o posto. Se ficar na conta dos vizinhos, vamos dever ao padeiro o inverno todo."));
        if(At==5)Review();
        else Evidence();
        break;
    case EReply::Stranger:
        if(Anna)Say(TEXT("Nobody here knows your mother. It’s a rare thing to be able to speak without bringing someone’s mother into it."),
                    TEXT("Ninguém aqui conhece sua mãe. É raro poder falar sem meter a mãe de alguém na conversa."));
        else Say(TEXT("The captain knows my handwriting. He knows where I sleep. I doubt he even knows your name."),
                 TEXT("O capitão conhece a minha letra. Sabe onde durmo. Duvido que saiba sequer seu nome."));
        Evidence();
        break;
    case EReply::Family:
        if(Anna)Say(TEXT("Hold it to the sun. There are two blues in it. The second one is the shade of this well before anyone drops a bucket."),
                    TEXT("Olhe contra o sol. Tem dois azuis aí. O segundo é da cor deste poço antes de alguém baixar o primeiro balde."));
        else Say(TEXT("My daughter. My mother sends linen from Alexandria. I sing the little one the Coptic hymns she sang to me. She’s started correcting my tune."),
                 TEXT("Pra minha filha. Minha mãe manda linho de Alexandria. Canto pra pequena os hinos coptas que ela cantava pra mim. Já começou a corrigir minha afinação."));
        Evidence();
        break;
    case EReply::Aftermath:
        if(J.Path==1)Say(TEXT("They took two weeks’ pay from Leon. He still comes to the well. He brings his own bread now."),
                         TEXT("Tiraram duas semanas de soldo de Leão. Ele ainda vem ao poço. Agora traz o próprio pão."));
        else Say(TEXT("Leon queued with everyone else to pay his share. Twelve threads on the well. Just one knot in each."),
                 TEXT("Leão entrou na fila como todo mundo pra pagar sua parte. Doze fios no poço. Um nó em cada um."));
        break;
    default:break;
    }
    More();
    if(!Replies.Contains(EReply::Leave))Goodbye();
}

// These exchanges are original fiction (evidence grade E). None is an
// attributed quotation or a witness statement in either investigation.
#include "StreetLife.h"
#include "Passers.h"

namespace StreetLife
{
namespace
{
struct FLine
{
    const TCHAR* English;
    const TCHAR* Portuguese;
    const TCHAR* Read(bool PT) const {return PT?Portuguese:English;}
};

struct FRole
{
    FLine Label;
    FLine Lines[4];
};

struct FEastDuty
{
    int32 X,Y,Z;
    const FLine (&Corner)[3];
    FLine Label;
    FLine Lines[2];
};

#include "EastTalk.inl"

const FEastDuty* EastDuty(const FNeighbour& N)
{
    // A duty has an immutable starting mark, even for a moving porter.
    // Match within rounding error only. Never assign by the nearest stall.
    if(N.Course.IsEmpty()||N.Voice||N.Home.Resident()||N.Part==EStreetRole::Home)return nullptr;
    const FVector& Start=N.Course[0];
    for(const auto& Duty:EastDuties)
        if(Start.Equals(FVector(Duty.X,Duty.Y,Duty.Z),.55))return &Duty;
    return nullptr;
}

constexpr FRole Bystander={{TEXT("Passerby"),TEXT("Transeunte")},{
    {TEXT("I know the way by the smells. First the onions, then the bread."),TEXT("Conheço o caminho pelo cheiro. Primeiro a cebola, depois o pão.")},
    {TEXT("My sandal’s been squeaking since I crossed that puddle."),TEXT("Minha sandália range desde que pisei naquela poça.")},
    {TEXT("One day I’ll get across this city without meeting a cousin."),TEXT("Um dia eu atravesso a cidade sem esbarrar num primo.")},
    {TEXT("If you find a little brass pin, I lost one on the way here."),TEXT("Se achar um alfinete de latão, perdi um no caminho.")}
}};

constexpr FRole Seated={{TEXT("Neighbour"),TEXT("Pessoa do bairro")},{
    {TEXT("This end catches the sun. I took my time choosing it."),TEXT("Deste lado bate sol. Escolhi com calma.")},
    {TEXT("Rest your feet a moment. The street will still be there."),TEXT("Descanse os pés um pouco. A rua não vai fugir.")},
    {TEXT("I’ve seen the same dog go by with three different masters."),TEXT("Já vi o mesmo cão passar com três donos diferentes.")},
    {TEXT("I’m saving a place for someone who’s always late."),TEXT("Guardei lugar pra uma pessoa que sempre chega tarde.")}
}};

constexpr FRole Speaker={{TEXT("Neighbour"),TEXT("Pessoa do bairro")},{
    {TEXT("Settle a wager. Would you trade a good knife for a goose?"),TEXT("Tire uma dúvida. Você trocaria uma boa faca por um ganso?")},
    {TEXT("We were just arguing over who saw the first swallows."),TEXT("A gente discutia quem viu as primeiras andorinhas.")},
    {TEXT("I only came out to say hello. That was an hour ago."),TEXT("Só saí pra dar um oi. Isso foi há uma hora.")},
    {TEXT("Don’t tell me the end. I like the way this story starts."),TEXT("Não conte o fim. Gosto de como essa história começa.")}
}};

constexpr FRole Watch={{TEXT("Torch bearer"),TEXT("Porta-tocha")},{
    {TEXT("I walk this stretch twice. The second time I watch the roofs."),TEXT("Faço este trecho duas vezes. Na segunda, olho os telhados.")},
    {TEXT("Someone tied a strip of red cloth to mark a loose stone."),TEXT("Amarraram uma tira vermelha pra marcar uma pedra solta.")},
    {TEXT("I can tell which cart’s coming by the squeak of the axle."),TEXT("Pelo rangido do eixo já sei qual carroça vem aí.")},
    {TEXT("I take the long way round. Too many baskets in the short lane."),TEXT("Dou a volta. Tem cesto demais no atalho.")}
}};

constexpr FRole LampRound={{TEXT("Torch bearer"),TEXT("Porta-tocha")},{
    {TEXT("Walk on this side. The wind blows the sparks the other way."),TEXT("Venha deste lado. O vento leva as faíscas pro outro.")},
    {TEXT("See that shine on the stones? Someone just emptied a basin."),TEXT("Viu o brilho nas pedras? Alguém acabou de esvaziar uma bacia.")},
    {TEXT("Hold still a moment. I thought I heard my name."),TEXT("Espere um pouco. Achei que ouvi meu nome.")},
    {TEXT("A little pitch on my cuff. That smell stays for days."),TEXT("Caiu um pingo de breu no punho. Esse cheiro dura dias.")}
}};

constexpr FRole EveningWalk={{TEXT("Passerby"),TEXT("Transeunte")},{
    {TEXT("Two lamps in the window. That means my sister’s home."),TEXT("Duas candeias na janela. Minha irmã já chegou.")},
    {TEXT("I told them I’d be back before the lentils were soft."),TEXT("Eu disse que voltava antes de a lentilha amolecer.")},
    {TEXT("You hear half the city when the carts stop rolling."),TEXT("Dá pra ouvir metade da cidade quando as carroças param.")},
    {TEXT("Someone’s practising the same three notes again."),TEXT("Tem alguém ensaiando as mesmas três notas de novo.")}
}};

// Tools/routines.py writes these nine duty codes into Visits.regiapath.
// Real household names take precedence over the role labels below.
constexpr FRole Households[]={
    {{TEXT("Gardener"),TEXT("Hortelão")},{
        {TEXT("I pinch off the mint flowers. Then it gives me more leaves."),TEXT("Tiro as flores da hortelã. Assim nascem mais folhas.")},
        {TEXT("The snails took a whole row. They left me one onion."),TEXT("Os caracóis comeram um canteiro inteiro. Sobrou uma cebola.")},
        {TEXT("My neighbour wants parsley. She’ll pay me in soup."),TEXT("A vizinha pediu salsa. Vai me pagar com sopa.")},
        {TEXT("A short shadow means a long walk with the watering jar."),TEXT("Sombra curta, caminho comprido com o jarro de rega.")}
    }},
    {{TEXT("Poultry keeper"),TEXT("Criador de galinhas")},{
        {TEXT("The speckled hen lays in my brother’s spare shoe."),TEXT("A galinha pintada põe ovo no sapato velho do meu irmão.")},
        {TEXT("I count my hens at dusk. Sometimes I get one extra."),TEXT("Conto as galinhas de tardinha. Às vezes sobra uma.")},
        {TEXT("A hen knows the sound of grain better than her own name."),TEXT("Galinha reconhece melhor o barulho do grão que o próprio nome.")},
        {TEXT("We found the lost egg. It was under the cat."),TEXT("Achamos o ovo perdido. Estava debaixo do gato.")}
    }},
    {{TEXT("Weaver"),TEXT("Tecelão")},{
        {TEXT("My mother could hear a missed thread from the next room."),TEXT("Minha mãe ouvia do outro quarto quando eu pulava um fio.")},
        {TEXT("One crooked stripe. I’ll put that end against the wall."),TEXT("Uma listra torta. Vou virar essa ponta pra parede.")},
        {TEXT("I weave a narrow strip first. Saves unpicking the whole width."),TEXT("Começo com uma tira estreita. Assim evito desmanchar a peça toda.")},
        {TEXT("My hands keep weaving long after I leave the loom."),TEXT("Minhas mãos continuam tecendo até longe do tear.")}
    }},
    {{TEXT("Potter"),TEXT("Oleiro")},{
        {TEXT("The first little bowl of every batch is for the cat."),TEXT("A primeira tigelinha de cada fornada é pro gato.")},
        {TEXT("Feel that ridge? That’s where my thumb slipped."),TEXT("Sentiu o ressalto? Foi onde meu polegar escorregou.")},
        {TEXT("A broken jar gives me labels for a whole row of herbs."),TEXT("Com os cacos de um jarro marco um canteiro inteiro de ervas.")},
        {TEXT("I listen for a clear note when I tap the rim."),TEXT("Bato de leve na borda pra ouvir se o som sai limpo.")}
    }},
    {{TEXT("Provisioner"),TEXT("Comerciante")},{
        {TEXT("I carry two measures. One for grain and one for salt."),TEXT("Levo duas medidas. Uma pro grão e outra pro sal.")},
        {TEXT("My best customer buys one onion at a time. Every day."),TEXT("Meu melhor freguês compra uma cebola por vez. Todo dia.")},
        {TEXT("I keep the figs covered. The flies find them before I do."),TEXT("Deixo os figos cobertos. As moscas acham antes de mim.")},
        {TEXT("Half a jar of olives left and all the brine you could want."),TEXT("Sobrou meio jarro de azeitonas e salmoura de sobra.")}
    }},
    {{TEXT("Errand runner"),TEXT("Mensageiro")},{
        {TEXT("Three doors, three messages. I say them in order as I walk."),TEXT("Três portas, três recados. Vou repetindo na ordem pelo caminho.")},
        {TEXT("The house with the green door? They painted it blue."),TEXT("A casa da porta verde? Pintaram a porta de azul.")},
        {TEXT("I took a shortcut and met the very man I was looking for."),TEXT("Peguei um atalho e dei de cara com o homem que eu procurava.")},
        {TEXT("I get paid on delivery. A long goodbye costs me bread."),TEXT("Recebo por entrega. Despedida demorada me custa o pão.")}
    }},
    {{TEXT("Neighbour"),TEXT("Pessoa do bairro")},{
        {TEXT("I washed one sheet twice and missed the other one entirely."),TEXT("Lavei um lençol duas vezes e esqueci o outro.")},
        {TEXT("The wind stole a cloth. A neighbour brought back two."),TEXT("O vento levou um pano. A vizinha devolveu dois.")},
        {TEXT("There’s a patch on that blanket older than I am."),TEXT("Aquela coberta tem um remendo mais velho que eu.")},
        {TEXT("My aunt folds linen with her elbows. Try it sometime."),TEXT("Minha tia dobra a roupa com os cotovelos. Tente um dia.")}
    }},
    {{TEXT("Shipping agent"),TEXT("Agente do cais")},{
        {TEXT("I mark each load before the ropes come off."),TEXT("Marco cada carga antes de soltarem as cordas.")},
        {TEXT("One boat came in so heavy the deck nearly touched the water."),TEXT("Chegou um barco tão carregado que o convés quase tocava a água.")},
        {TEXT("An empty hold carries every word up to the deck."),TEXT("Com o porão vazio, dá pra ouvir tudo lá de cima.")},
        {TEXT("The last jar always takes the longest to stow."),TEXT("O último jarro é sempre o que mais demora pra acomodar.")}
    }},
    {{TEXT("Cloth merchant"),TEXT("Comerciante de tecidos")},{
        {TEXT("A buyer asked for sea blue. Which hour of the day, I asked."),TEXT("Queriam um azul da cor do mar. Perguntei a que horas.")},
        {TEXT("I keep a scrap from every roll. Buyers remember colours."),TEXT("Guardo uma amostra de cada rolo. O freguês lembra das cores.")},
        {TEXT("Look at the edge of the cloth. That’s where haste shows."),TEXT("Olhe a borda do pano. É ali que a pressa aparece.")},
        {TEXT("My finest linen fits through a ring. So does my profit."),TEXT("Meu linho mais fino passa por um anel. Meu lucro também.")}
    }}
};

constexpr FLine Homeward[]={
    {TEXT("Home again. Someone’s expecting me to mend a stool."),TEXT("De volta pra casa. Prometi consertar um banquinho.")},
    {TEXT("I left a pot to soak. It ought to be ready by now."),TEXT("Deixei uma panela de molho. Já deve dar pra lavar.")},
    {TEXT("I’m almost home. Now what was it I went out for?"),TEXT("Já estou quase em casa. O que foi mesmo que eu saí pra fazer?")},
    {TEXT("If I hurry I can catch my brother before he goes out."),TEXT("Se eu correr, pego meu irmão antes de ele sair.")}
};

constexpr FLine AtHome[]={
    {TEXT("Come in. There’s room by the lamp."),TEXT("Entre. Tem lugar perto da candeia.")},
    {TEXT("Please leave the door as you found it. The latch sticks."),TEXT("Deixe a porta como estava, por favor. O trinco emperra.")},
    {TEXT("You’ve arrived just as we’ve run out of clean cups."),TEXT("Você chegou bem na hora em que acabaram os copos limpos.")},
    {TEXT("Sit a moment. I’ve got a story that’s too good to keep."),TEXT("Sente um pouco. Tenho uma história boa demais pra guardar.")}
};

constexpr FLine Closing[]={
    {TEXT("I’m heading home. They’ll start supper without me."),TEXT("Estou indo pra casa. Vão começar a jantar sem mim.")},
    {TEXT("I’ve got just enough oil for one more evening."),TEXT("O azeite lá de casa só dá pra mais uma noite.")},
    {TEXT("I should take the washing in before the dew settles."),TEXT("Vou recolher a roupa antes que caia o sereno.")},
    {TEXT("Listen. Someone’s already singing a child to sleep."),TEXT("Ouça. Já tem gente cantando pra criança dormir.")}
};

constexpr FLine InYard[]={
    {TEXT("A patch of sun and a chair. That’s all this yard needs."),TEXT("Um pouco de sol e uma cadeira. É só o que falta neste pátio.")},
    {TEXT("See those little prints? The cat’s been here before me."),TEXT("Viu as pegadinhas? O gato chegou antes de mim.")},
    {TEXT("I sweep from the corners in. Otherwise I do it twice."),TEXT("Começo a varrer pelos cantos. Senão, faço o serviço duas vezes.")},
    {TEXT("The swallows keep bringing bits of straw. I let them."),TEXT("As andorinhas vivem trazendo palha. Eu deixo.")}
};

constexpr FLine AtWell[]={
    {TEXT("The rope’s rough today. I brought a rag for my hands."),TEXT("A corda está áspera hoje. Trouxe um pano pra proteger as mãos.")},
    {TEXT("Two trips with a half-full jar are easier on my back."),TEXT("Minhas costas preferem duas viagens com meio jarro.")},
    {TEXT("My turn at the well. Save the news till I’ve set this down."),TEXT("É minha vez no poço. Guarde as novidades até eu largar o jarro.")},
    {TEXT("Water first. Then I can stand here and gossip."),TEXT("Primeiro a água. Depois posso ficar aqui de conversa.")}
};

constexpr FLine OnVisit[]={
    {TEXT("I’m calling on a neighbour. We take turns bringing supper."),TEXT("Vim ver uma vizinha. Cada dia uma casa leva a janta.")},
    {TEXT("I promised to listen to a letter from across the water."),TEXT("Prometi ouvir a leitura de uma carta que veio do outro lado do mar.")},
    {TEXT("My neighbour lends me a needle. I lend her an ear."),TEXT("Minha vizinha me empresta a agulha. Eu empresto o ouvido.")},
    {TEXT("A short visit, I said. They’ve put another log on the fire."),TEXT("Eu disse que era visita rápida. Já puseram mais lenha no fogo.")}
};

constexpr FLine AtMarket[]={
    {TEXT("I came for salt. How did I end up with a basket of pears?"),TEXT("Vim buscar sal. Como vim parar com um cesto de peras?")},
    {TEXT("The little olives are best. Nobody else seems to think so."),TEXT("Prefiro as azeitonas miúdas. Acho que só eu gosto delas.")},
    {TEXT("I can talk down any price except the one my sister asks."),TEXT("Consigo pechinchar com todo mundo, menos com minha irmã.")},
    {TEXT("I’ve got a list in my head and one coin in my hand."),TEXT("Tenho uma lista na cabeça e uma moeda na mão.")}
};

// WorkStation 1..4 from APassers::Decode. The counter normally takes
// priority over the seller's fallback. No greeting sells a loaf.
constexpr FRole Bakery[]={
    {{TEXT("Kneader"),TEXT("Amassador de pão")},{
        {TEXT("Mind the flour. I’ve already sneezed twice into my sleeve."),TEXT("Cuidado com a farinha. Já espirrei duas vezes na manga.")},
        {TEXT("The dough springs back. Give it a little more time."),TEXT("A massa volta quando aperto. Precisa de mais um tempo.")},
        {TEXT("That little piece there starts tomorrow’s bread."),TEXT("É aquele pedacinho que vai fermentar o pão de amanhã.")},
        {TEXT("Both hands in the dough and now my nose itches."),TEXT("Foi só enfiar as duas mãos na massa que o nariz começou a coçar.")}
    }},
    {{TEXT("Oven hand"),TEXT("Forneiro")},{
        {TEXT("Mind the handle. It swings wide when I turn."),TEXT("Cuidado com o cabo da pá. Quando me viro, ele vai longe.")},
        {TEXT("The back of the oven browns a loaf before you can blink."),TEXT("Lá no fundo do forno, o pão doura num piscar de olhos.")},
        {TEXT("The first loaf tells me where the heat is."),TEXT("O primeiro pão me mostra onde o forno está mais quente.")},
        {TEXT("A crust that sings when it cools. That’s what I listen for."),TEXT("Fico ouvindo a casca estalar quando o pão esfria.")}
    }},
    {{TEXT("Bread seller"),TEXT("Vendedor de pão")},{
        {TEXT("The loaves on the board are still warm."),TEXT("Os pães na tábua ainda estão quentes.")},
        {TEXT("A little room at the counter, please."),TEXT("Dê um espacinho no balcão, por favor.")},
        {TEXT("I save the crumbs for the birds. They know my hours."),TEXT("Guardo as migalhas pros pássaros. Eles sabem meu horário.")},
        {TEXT("I wrap the hot ones loosely so the crust stays crisp."),TEXT("Embrulho os quentes sem apertar pra casca continuar crocante.")}
    }},
    {{TEXT("Bread customer"),TEXT("Freguês da padaria")},{
        {TEXT("Just a moment. I’m getting out of your way."),TEXT("Um instante. Já vou dar passagem.")},
        {TEXT("I promised to bring a whole loaf home this time."),TEXT("Desta vez prometi levar o pão inteiro pra casa.")},
        {TEXT("It’s that first bite on the way home I can’t resist."),TEXT("Não resisto à primeira mordida no caminho de casa.")},
        {TEXT("One more trip and the baker will know my dog by name."),TEXT("Mais uma visita e o padeiro já vai saber o nome do meu cachorro.")}
    }}
};

constexpr FRole Cooper={{TEXT("Cooper"),TEXT("Tanoeiro")},{
    {TEXT("Hear the difference? That hoop still has a little way to go."),TEXT("Ouviu a diferença? Esse aro ainda precisa descer um pouco.")},
    {TEXT("I turn the cask a little after each blow."),TEXT("Giro o barril um pouquinho depois de cada pancada.")},
    {TEXT("My youngest taps along with a spoon at supper."),TEXT("Na hora da janta, meu caçula imita as batidas com uma colher.")},
    {TEXT("Give me room for the mallet. I like your fingers as they are."),TEXT("Dê espaço pra marreta. Gosto dos seus dedos assim, inteiros.")}
}};

constexpr FRole Sweep={{TEXT("Sweeper"),TEXT("Varredor")},{
    {TEXT("I sweep it into a heap. The wind has other ideas."),TEXT("Junto tudo num monte. O vento tem outros planos.")},
    {TEXT("Someone’s been eating nuts all the way down the street."),TEXT("Alguém andou comendo nozes pela rua inteira.")},
    {TEXT("I found a copper ring in the dust once. Now I look twice."),TEXT("Uma vez achei um anel de cobre na poeira. Agora olho duas vezes.")},
    {TEXT("Mind your feet. I’ve just swept up a piece of broken jug."),TEXT("Cuidado com os pés. Acabei de varrer um caco de jarro.")}
}};

constexpr FRole Porter={{TEXT("Wool porter"),TEXT("Carregador de lã")},{
    {TEXT("Dry wool’s light. Ask me again after it rains."),TEXT("Lã seca é leve. Pergunte de novo depois da chuva.")},
    {TEXT("A little room for the bale, please. It’s wider than I am."),TEXT("Dê espaço pro fardo, por favor. É mais largo que eu.")},
    {TEXT("The rope leaves a mark that lasts till supper."),TEXT("A corda deixa uma marca que dura até a janta.")},
    {TEXT("When the dyer says one more bale, he means three."),TEXT("Quando o tintureiro diz que falta um fardo, faltam três.")}
}};

constexpr FRole Water={{TEXT("Water carrier"),TEXT("Aguadeira")},{
    {TEXT("Keep to the other side unless you want wet shoes."),TEXT("Passe do outro lado se não quiser molhar os sapatos.")},
    {TEXT("I leave a little space at the top for the first few steps."),TEXT("Deixo um espacinho na boca do jarro pros primeiros passos.")},
    {TEXT("You can hear every step I take in this jar."),TEXT("Dá pra ouvir cada passo que eu dou dentro deste jarro.")},
    {TEXT("The jar gets heavier the closer I get to the door."),TEXT("Quanto mais perto da porta, mais pesado fica o jarro.")}
}};

// Expression 3..5 identifies a place in each game, not a permanent
// chaser or a clothing colour. The three courts use different outfits.
constexpr FRole Children[]={
    {{TEXT("Child"),TEXT("Criança")},{
        {TEXT("Quick, pretend you didn’t see which way I went!"),TEXT("Rápido, finja que não viu pra onde eu fui!")},
        {TEXT("I let them catch up a little. Just a little."),TEXT("Deixei eles chegarem perto. Só um pouquinho.")},
        {TEXT("Count to ten. Slowly! You’re doing it too fast."),TEXT("Conte até dez. Devagar! Você está indo rápido demais.")},
        {TEXT("If my sandal comes off, we start again. That’s the rule."),TEXT("Se a sandália escapar, a gente começa de novo. É a regra.")}
    }},
    {{TEXT("Child"),TEXT("Criança")},{
        {TEXT("You saw that, didn’t you? I was a whole step ahead!"),TEXT("Você viu, né? Eu estava um passo na frente!")},
        {TEXT("I can turn on one foot. Can you?"),TEXT("Eu sei fazer a curva num pé só. Você sabe?")},
        {TEXT("Nobody said we couldn’t go round twice!"),TEXT("Ninguém disse que não podia dar duas voltas!")},
        {TEXT("You’re taller. Can you see who’s coming?"),TEXT("Daí de cima, dá pra ver quem vem vindo?")}
    }},
    {{TEXT("Child"),TEXT("Criança")},{
        {TEXT("They always look back. That’s when I catch them."),TEXT("Eles sempre olham pra trás. É aí que eu pego!")},
        {TEXT("My feet are small. I just take more steps."),TEXT("Meu pé é pequeno. É só dar mais passos.")},
        {TEXT("Did I touch that sleeve? I think I did!"),TEXT("Encostei naquela manga? Acho que sim!")},
        {TEXT("One more turn. Then a rest. Then one more turn."),TEXT("Mais uma volta. Aí eu descanso. Depois, mais uma.")}
    }}
};

constexpr FRole Carver={{TEXT("Carver"),TEXT("Entalhador")},{
    {TEXT("You’d be surprised how many people ask me for wooden spoons."),TEXT("Você nem imagina quanta gente me pede colher de pau.")},
    {TEXT("I cut this thumb making a toy horse. A fierce little beast."),TEXT("Cortei o polegar fazendo um cavalinho de brinquedo. Fera brava.")},
    {TEXT("I keep the shavings. They catch a spark beautifully."),TEXT("Guardo as lascas. Pegam fogo que é uma beleza.")},
    {TEXT("Olive wood wears out my tools. Still my favourite."),TEXT("Madeira de oliveira gasta minhas ferramentas. Ainda é a melhor.")}
}};

constexpr FRole Dyer={{TEXT("Dyer"),TEXT("Tintureiro")},{
    {TEXT("You want an honest look at a colour? Take it outside."),TEXT("Quer ver a cor de verdade? Leve o pano lá pra fora.")},
    {TEXT("My hands give away the day’s work before I say a word."),TEXT("Minhas mãos entregam o serviço do dia antes de eu abrir a boca.")},
    {TEXT("I once dyed a sleeve twice. The customer wanted both like it."),TEXT("Tingi uma manga duas vezes. O freguês quis a outra igual.")},
    {TEXT("I hang the pale ones first. Then my hands are still clean."),TEXT("Estendo as peças claras primeiro, com as mãos ainda limpas.")}
}};

constexpr FRole Pilgrim={{TEXT("Pilgrim"),TEXT("Peregrino")},{
    {TEXT("I promised to light a lamp for a friend who couldn’t come."),TEXT("Prometi acender uma candeia por um amigo que não pôde vir.")},
    {TEXT("I wore out one pair of shoes getting here."),TEXT("Gastei um par de sapatos pra chegar aqui.")},
    {TEXT("I remember the first glimpse of the dome from the water."),TEXT("Lembro da primeira vez que avistei a cúpula do barco.")},
    {TEXT("I’ll try to describe the light to my family. I’ll fail."),TEXT("Vou tentar explicar essa luz pra minha família. Não vou conseguir.")}
}};

constexpr FRole Spice={{TEXT("Spice seller"),TEXT("Vendedor de especiarias")},{
    {TEXT("The pepper’s in a double bag. Still makes me sneeze."),TEXT("A pimenta está em dois sacos. Ainda me faz espirrar.")},
    {TEXT("I can smell cumin on a coin that’s passed through my hands."),TEXT("Até a moeda que passa pela minha mão fica com cheiro de cominho.")},
    {TEXT("A little fennel in the bread. Try it once."),TEXT("Um pouquinho de erva-doce no pão. Experimente.")},
    {TEXT("My sister knows which jars I opened by the smell of my coat."),TEXT("Pelo cheiro do meu casaco, minha irmã sabe quais potes abri.")}
}};

constexpr FRole Clerk={{TEXT("Clerk"),TEXT("Escrivão")},{
    {TEXT("The shortest letters take the longest to write."),TEXT("As cartas mais curtas são as que mais demoram pra escrever.")},
    {TEXT("A steady hand is easy. Try keeping ink off your cuffs."),TEXT("Mão firme é fácil. Difícil é não manchar o punho de tinta.")},
    {TEXT("A man paid me to write an apology. Then he took it back."),TEXT("Um homem pagou pra eu escrever um pedido de desculpas. Desistiu.")},
    {TEXT("The last line is always for the mother."),TEXT("A última linha é sempre pra mãe.")}
}};

constexpr FRole Messenger={{TEXT("Courier"),TEXT("Mensageiro")},{
    {TEXT("Don’t ask me what it says. I’m paid to keep the seal whole."),TEXT("Não pergunte o que diz. Me pagam pra manter o selo inteiro.")},
    {TEXT("A door with a brass ring. That narrows it down to a hundred."),TEXT("Uma porta com argola de latão. Agora só faltam umas cem.")},
    {TEXT("A letter can go halfway round the city looking for one man."),TEXT("Uma carta atravessa meia cidade atrás de um homem só.")},
    {TEXT("I know a street by the dogs that bark at me."),TEXT("Reconheço a rua pelos cães que latem pra mim.")}
}};

constexpr FRole Reader={{TEXT("Reader"),TEXT("Leitor")},{
    {TEXT("Read a letter aloud and you’ll hear where the writer smiled."),TEXT("Leia a carta em voz alta e vai ouvir onde a pessoa sorriu.")},
    {TEXT("A sailor asked me to read the same line three times."),TEXT("Um marinheiro pediu que eu lesse a mesma linha três vezes.")},
    {TEXT("My niece knows her letters now. I’m nearly out of a job."),TEXT("Minha sobrinha já sabe ler. Estou quase sem trabalho.")},
    {TEXT("I like the bit squeezed into the margin best."),TEXT("Minha parte favorita é a que vem espremida na margem.")}
}};

constexpr FRole Cook={{TEXT("Cook"),TEXT("Cozinheira")},{
    {TEXT("My sister counts cloves of garlic. I count handfuls."),TEXT("Minha irmã conta os dentes de alho. Eu conto os punhados.")},
    {TEXT("Bread a day old makes the best thick soup."),TEXT("Pão de ontem é o melhor pra engrossar o caldo.")},
    {TEXT("I was going to cook fish. Have you seen the price?"),TEXT("Eu ia fazer peixe. Já viu o preço?")},
    {TEXT("I put out a bowl for the cat. The neighbours came instead."),TEXT("Pus uma tigela pro gato. Quem apareceu foi a vizinhança.")}
}};

constexpr FRole Shop={{TEXT("Trader"),TEXT("Comerciante")},{
    {TEXT("If I say what I paid, will you stop haggling?"),TEXT("Se eu disser quanto paguei, você para de pechinchar?")},
    {TEXT("My first sale today was to the person I bought it from."),TEXT("A primeira venda de hoje foi pra quem me vendeu a mercadoria.")},
    {TEXT("A purse with a hole in it. That’s how my morning started."),TEXT("Uma bolsa furada. Foi assim que minha manhã começou.")},
    {TEXT("A fair price leaves both of us a little unhappy."),TEXT("Um preço justo deixa as duas partes meio insatisfeitas.")}
}};

constexpr FRole Inn={{TEXT("Tavern keeper"),TEXT("Taberneiro")},{
    {TEXT("Every sailor knows a better song than the last one."),TEXT("Cada marinheiro conhece uma canção melhor que a do anterior.")},
    {TEXT("My wife keeps a count of the cups. I count the chairs."),TEXT("Minha mulher conta os copos. Eu conto as cadeiras.")},
    {TEXT("The best table is the one nearest the kitchen."),TEXT("A melhor mesa é a que fica perto da cozinha.")},
    {TEXT("I keep one good jug for people who ask for water."),TEXT("Guardo um jarro bom pra quem pede água.")}
}};

constexpr FRole Spinner={{TEXT("Spinner"),TEXT("Fiandeira")},{
    {TEXT("I can spin in the dark. Finding the end is another matter."),TEXT("Sei fiar no escuro. Difícil é achar a ponta.")},
    {TEXT("My spindle rolls straight under the heaviest chest."),TEXT("Meu fuso sempre rola pra debaixo da arca mais pesada.")},
    {TEXT("I carry a bit of wool wherever I go. Keeps my fingers busy."),TEXT("Levo um pouco de lã aonde vou. Assim ocupo os dedos.")},
    {TEXT("My first thread was thick enough to tie up a boat."),TEXT("Meu primeiro fio era grosso o bastante pra amarrar um barco.")}
}};

// Peripheral gossip. Only the named witnesses and the counter advance
// the case. The later grain shipment has a separate outcome.
constexpr FLine WellNews[]={
    {TEXT("Anna’s by the well in daylight. She’s the one to ask."),TEXT("De dia, a Anna fica perto do poço. Pergunte a ela.")},
    {TEXT("Looking for Leontios? Try the well while it’s light."),TEXT("Procura Leontios? Tente o poço enquanto ainda é dia.")},
    {TEXT("Ask at the well in daylight. Anna knows the price of thread."),TEXT("Pergunte no poço de dia. Anna sabe o preço da linha.")},
    {TEXT("Blue thread? Anna and Leontios were talking about it at the well."),TEXT("Linha azul? Anna e Leontios falavam disso no poço.")}
};

constexpr FLine BreadNews[]={
    {TEXT("For a fresh loaf try the bakery on the Mese."),TEXT("Pra comprar pão fresco, procure a padaria na Mese.")},
    {TEXT("Buy a loaf and feel the weight of it yourself."),TEXT("Compre um pão e sinta o peso dele na mão.")},
    {TEXT("One coin buys a loaf. How big a loaf? Ask the baker."),TEXT("Uma moeda compra um pão. De que tamanho? Pergunte ao padeiro.")},
    {TEXT("People talk about the price. I want to know the weight."),TEXT("Só falam do preço. Eu quero saber o peso.")}
};

constexpr FLine TrialNews[]={
    {TEXT("At the yard you can practise defence without winning a duel."),TEXT("No pátio dá pra treinar a defesa sem vencer um duelo.")},
    {TEXT("Five good defences in the drill. That takes a steady hand."),TEXT("Cinco boas defesas no treino. Pra isso é preciso mão firme.")},
    {TEXT("Win a duel or show you can defend yourself in the drill."),TEXT("Vença um duelo ou mostre no treino que sabe se defender.")},
    {TEXT("Watch the straps when you’re in the yard. Knots tell tales."),TEXT("Repare nas correias lá no pátio. Os nós contam histórias.")}
};

constexpr FLine BalanceNews[]={
    {TEXT("The baker’s name is clear. Leon lost his place on the watch."),TEXT("Limparam o nome do padeiro. Leão perdeu o posto na guarda.")},
    {TEXT("Two weeks’ pay. I keep thinking what that would cost my house."),TEXT("Duas semanas de pagamento. Imagino a falta que faria em casa.")},
    {TEXT("They cleared the baker. There’s still a queue by the wall."),TEXT("Inocentaram o padeiro. Ainda tem fila junto ao muro.")},
    {TEXT("They wrote Leon’s name down. Nobody in the queue said a word."),TEXT("Anotaram o nome de Leão. Ninguém na fila disse uma palavra.")}
};

constexpr FLine KnotNews[]={
    {TEXT("Twelve ties at the well. I counted them myself."),TEXT("Doze laços no poço. Contei um por um.")},
    {TEXT("Anna took work in place of coins. I know a few grateful hands."),TEXT("Anna aceitou trabalho no lugar de moedas. Muita gente agradeceu.")},
    {TEXT("Even Leon queued up to pay his share."),TEXT("Até Leão entrou na fila pra pagar a parte dele.")},
    {TEXT("The baker’s clear. Now it’s our turn to settle the debt."),TEXT("O padeiro foi inocentado. Agora é nossa vez de pagar a dívida.")}
};

constexpr FLine WheatNews[]={
    {TEXT("The wheat came through. People in the queue ate at last."),TEXT("O trigo chegou. Quem estava na fila enfim teve o que comer.")},
    {TEXT("I saw a woman in that queue break her share in two."),TEXT("Vi uma mulher naquela fila dividir a parte dela em duas.")},
    {TEXT("The token paid for wheat. Who’s got the paper now?"),TEXT("A ficha pagou o trigo. E agora, quem ficou com o papel?")},
    {TEXT("They got their bread. I’m glad of that much."),TEXT("O pão chegou às mãos deles. Pelo menos isso me alegra.")}
};

constexpr FLine StewardNews[]={
    {TEXT("The watch took the quay steward away. The queue went hungry."),TEXT("A guarda levou o feitor do cais. Quem estava na fila passou fome.")},
    {TEXT("They had the token as proof. There was no wheat that night."),TEXT("A ficha serviu de prova. Naquela noite faltou trigo.")},
    {TEXT("The steward’s gone. I keep thinking of that empty bowl."),TEXT("Levaram o feitor. Não paro de pensar naquela tigela vazia.")},
    {TEXT("A long wait for a meal that never came that night."),TEXT("Foi uma espera comprida por uma refeição que não veio naquela noite.")}
};

// The same crew may inspect a quay, a paving job or the walls. Only the
// synchronized windlass pair speak about the suspended stone.
constexpr FRole Mason={{TEXT("Stonecutter"),TEXT("Canteiro")},{
    {TEXT("Stand on my left. The chips fly the other way."),TEXT("Fique à minha esquerda. As lascas voam pro outro lado.")},
    {TEXT("Hear that dull note? There’s a crack hiding in there."),TEXT("Ouviu o som abafado? Tem uma rachadura escondida aí.")},
    {TEXT("My boy knows the sound of my hammer from two streets away."),TEXT("Meu filho reconhece meu martelo a duas ruas de distância.")},
    {TEXT("The edge is the last bit I dress. One slip and it’s gone."),TEXT("Deixo a quina pro fim. Um golpe em falso e lá se vai ela.")}
}};

constexpr FRole Surveyor={{TEXT("Surveyor"),TEXT("Medidor")},{
    {TEXT("Wait for the weight to settle. Even a breath will move it."),TEXT("Espere o prumo parar. Até um sopro faz o peso balançar.")},
    {TEXT("They all swear it’s straight until I bring out the line."),TEXT("Todo mundo jura que está reto até eu esticar a linha.")},
    {TEXT("Hold your hand there a moment. I need a little shade."),TEXT("Segure a mão aí um instante. Preciso de um pouco de sombra.")},
    {TEXT("My father used this very weight. I’ve changed the cord twice."),TEXT("Este prumo era do meu pai. Já troquei o cordão duas vezes.")}
}};

constexpr FRole Foreman={{TEXT("Overseer"),TEXT("Encarregado")},{
    {TEXT("One stroke in the wax for every load. Count them if you like."),TEXT("Um risco na cera por carga. Pode contar, se quiser.")},
    {TEXT("I wrote down their names. Now they want their nicknames too."),TEXT("Anotei os nomes. Agora querem que eu ponha os apelidos também.")},
    {TEXT("My thumb wiped out half the morning’s work on this tablet."),TEXT("Passei o polegar na cera e apaguei o trabalho da manhã.")},
    {TEXT("I count twice. I was a labourer once and they missed my pay."),TEXT("Conto duas vezes. Já fui servente e esqueceram de me pagar.")}
}};

constexpr FRole Hauler={{TEXT("Hauler"),TEXT("Carregador")},{
    {TEXT("Leave the rope loose till the next man gets a grip."),TEXT("Deixe a corda frouxa até o outro conseguir pegar.")},
    {TEXT("We lift on the third call. Just listen for my brother."),TEXT("A gente ergue no terceiro grito. Escute a voz do meu irmão.")},
    {TEXT("Mind your toes. This load likes to swing."),TEXT("Cuidado com os pés. Essa carga balança que é uma beleza.")},
    {TEXT("See the scars on my palm? That was before I learnt the rhythm."),TEXT("Vê as marcas na palma? São de antes de eu pegar o ritmo.")}
}};

constexpr FRole Hoist={{TEXT("Windlass hand"),TEXT("Operador do guincho")},{
    {TEXT("Keep clear below. There’s a stone on the sling."),TEXT("Saia de baixo. Tem uma pedra na alça do guincho.")},
    {TEXT("I watch for the signal. An open palm means stop."),TEXT("Fico de olho no sinal. Palma aberta é pra parar.")},
    {TEXT("One turn at a time or the rope rides over itself."),TEXT("Uma volta de cada vez, senão a corda se embola.")},
    {TEXT("We had to grease the axle. You could hear it across the water."),TEXT("Passamos graxa no eixo. Dava pra ouvir do outro lado do mar.")}
}};

constexpr FRole Rammer={{TEXT("Sand tamper"),TEXT("Calceteiro")},{
    {TEXT("Just round the edge, please. I’ve tamped that patch twice."),TEXT("Passe pela beirada, por favor. Já soquei essa areia duas vezes.")},
    {TEXT("Feel the ground shake? My sister says she can feel it in bed."),TEXT("Sentiu o chão tremer? Minha irmã diz que sente lá da cama.")},
    {TEXT("One soft spot and a cart will sink the stone."),TEXT("Basta um ponto fofo e a primeira carroça afunda a laje.")},
    {TEXT("I used to count the blows. Now I sing the same verse all day."),TEXT("Eu contava as pancadas. Agora canto o mesmo verso o dia todo.")}
}};

constexpr FRole Setter={{TEXT("Paver"),TEXT("Assentador de lajes")},{
    {TEXT("Listen to that little click. One corner is still loose."),TEXT("Ouviu o estalo? Ainda tem uma ponta solta.")},
    {TEXT("One more tap here and the rain will run off to the side."),TEXT("Mais uma batida aqui e a chuva vai escoar pela lateral.")},
    {TEXT("My wife tried that row barefoot. She found two sharp edges."),TEXT("Minha mulher passou descalça naquela fileira. Achou duas quinas.")},
    {TEXT("That little ridge there could trip a man carrying a jar."),TEXT("Aquela quina pode derrubar um homem com um jarro nas mãos.")}
}};

constexpr FRole Trainee={{TEXT("Trainee"),TEXT("Aprendiz")},{
    {TEXT("Give us another pace. His reach is longer than it looks."),TEXT("Mais um passo pra trás. Ele alcança mais longe do que parece.")},
    {TEXT("Watch his feet. I keep falling for that little turn."),TEXT("Olhe os pés dele. Sempre caio nessa viradinha.")},
    {TEXT("Hear that knock? He caught the wood instead of my knuckles."),TEXT("Ouviu a batida? Dessa vez ele acertou a madeira e poupou meus dedos.")},
    {TEXT("He’s my cousin. We’ve been at this since we could walk."),TEXT("É meu primo. A gente treina assim desde que aprendeu a andar.")}
}};

constexpr FRole Sentry={{TEXT("Guard"),TEXT("Guarda")},{
    {TEXT("Mind the point when you pass. I’ll turn it aside."),TEXT("Cuidado com a ponta ao passar. Vou virar a lança pro lado.")},
    {TEXT("If you lose a child in the crowd, ask a guard to call out."),TEXT("Se perder uma criança na multidão, peça a um guarda pra chamar.")},
    {TEXT("My relief has a limp. I can hear him coming from a long way."),TEXT("Quem me rende manca. Reconheço os passos dele de longe.")},
    {TEXT("By the end of my watch I know every dog on this street."),TEXT("Até o fim do turno eu já conheço cada cachorro desta rua.")}
}};

constexpr FRole Captain={{TEXT("Watch captain"),TEXT("Capitão da guarda")},{
    {TEXT("I put the young ones in pairs. A second pair of eyes helps."),TEXT("Ponho os novatos em duplas. Quatro olhos enxergam melhor.")},
    {TEXT("A loud voice carries. A quiet word gets a crowd to listen."),TEXT("Um grito vai longe. Falando baixo é que a gente ganha ouvidos.")},
    {TEXT("When the watch changes I count faces before I count spears."),TEXT("Na troca da guarda conto os rostos antes de contar as lanças.")},
    {TEXT("On my first watch I wore borrowed boots two sizes too big."),TEXT("Na primeira ronda usei botas emprestadas, dois números maiores.")}
}};

constexpr FRole SealKeeper={{TEXT("Keeper of seals"),TEXT("Guardião dos selos")},{
    {TEXT("I turn each seal to the light before I put it away."),TEXT("Viro cada selo contra a luz antes de guardar.")},
    {TEXT("A good impression shows even the folds of a sleeve."),TEXT("Num selo bem batido dá pra ver até as dobras de uma manga.")},
    {TEXT("My apprentice reads the letters backwards as easily as forwards."),TEXT("Meu aprendiz lê de trás pra frente com a mesma facilidade.")},
    {TEXT("A whole room goes quiet when I reach for the seal tongs."),TEXT("A sala inteira se cala quando pego a tenaz de selar.")}
}};

constexpr FRole Silk={{TEXT("Silk merchant"),TEXT("Mercadora de seda")},{
    {TEXT("Turn the silk a little. See how the blue becomes green?"),TEXT("Vire a seda um pouquinho. Viu o azul virar verde?")},
    {TEXT("My best buyer judges cloth with her eyes shut."),TEXT("Minha melhor freguesa avalia o tecido de olhos fechados.")},
    {TEXT("A wet bale costs me a season’s work. Keep it off the boards."),TEXT("Um fardo molhado me custa meses de trabalho. Tire das tábuas.")},
    {TEXT("Take a thread out into the sun before you agree on a price."),TEXT("Leve um fio ao sol antes de acertar o preço.")}
}};

constexpr FRole Grove={{TEXT("Neighbour"),TEXT("Pessoa do bairro")},{
    {TEXT("We leave the pots out till the last patch of sun is gone."),TEXT("Deixamos os vasos lá fora até sumir o último raio de sol.")},
    {TEXT("My mother can tell who’s at the door by the sound on the steps."),TEXT("Minha mãe sabe quem está na porta só pelo som dos passos.")},
    {TEXT("When the shadows reach these doors we carry everything inside."),TEXT("Quando a sombra chega às portas, levamos tudo pra dentro.")},
    {TEXT("Our neighbours take turns sweeping these steps. Today it’s me."),TEXT("A vizinhança se reveza pra varrer os degraus. Hoje é a minha vez.")}
}};

// The first twenty models are the ordered TAILORS in Tools/wardrobe.py.
// Only ordinary adults reach this table. The same models can patrol at
// night, and a household member's actual duty supersedes their costume.
constexpr const FRole* StreetRoles[]={
    &Shop,&Carver,&Dyer,&Bystander,&Spinner,                   // Buyer .. Spinner
    &Bakery[0],&Households[3],&Pilgrim,&Spice,&Shop,           // Baker .. Seller
    &Bystander,&Clerk,&Households[3],&Inn,&Messenger,         // Widow .. Courier
    &Reader,&Households[8],&Households[0],&Bystander,&Cook    // Reader .. Cook
};

const FRole& Role(const FNeighbour& N,const FRegiaRig& Rig)
{
    const auto& H=N.Home;
    if(H.Resident())
    {
        if(H.Duty>=0&&H.Duty<int32(UE_ARRAY_COUNT(Households)))return Households[H.Duty];
        return Bystander;
    }
    if(N.WorkStation>=1&&N.WorkStation<=4)return Bakery[N.WorkStation-1];
    if(N.Expression>=3&&N.Expression<=5)return Children[N.Expression-3];
    if(N.Part==EStreetRole::Drill)return Trainee;
    if(N.Part==EStreetRole::Hoist)return Hoist;
    switch(Rig.Occupation)
    {
    case EQuayTrade::Cooper:return Cooper;
    case EQuayTrade::Sweeping:return Sweep;
    case EQuayTrade::Wool:return Porter;
    case EQuayTrade::Water:return Water;
    default:break;
    }
    if(N.bTorchBearer)return Watch;
    if(N.bSeated)return Seated;
    switch(Rig.Job)
    {
    case EStreetJob::Mason:return Mason;
    case EStreetJob::Surveyor:return Surveyor;
    case EStreetJob::Foreman:return Foreman;
    case EStreetJob::Hauler:return Hauler;
    case EStreetJob::Rammer:return Rammer;
    case EStreetJob::Setter:return Setter;
    case EStreetJob::Guard:return Sentry;
    case EStreetJob::Captain:return Captain;
    case EStreetJob::Courier:return Messenger;
    case EStreetJob::SealKeeper:return SealKeeper;
    case EStreetJob::Silk:return Silk;
    default:break;
    }
    if(N.Costume>=0&&N.Costume<int32(UE_ARRAY_COUNT(StreetRoles)))return *StreetRoles[N.Costume];
    return N.Expression==1?Speaker:Bystander;
}

const FLine* Errand(const FNeighbour& N,bool Evening)
{
    const auto& H=N.Home;
    if(H.bIndoors)return AtHome;
    if(Evening)return Closing;
    int32 Place=N.Pause>.1f?H.Task:0;
    if(!Place)
    {
        // While walking, speak about the next surveyed stop.
        const int32 Count=N.Course.Num();
        for(int32 J=0;J<Count;++J)
        {
            const auto* Stop=H.Stops.Find((N.Next+J)%Count);
            if(Stop){Place=Stop->Activity;break;}
        }
    }
    switch(Place)
    {
    case 1:return Homeward;
    case 3:return InYard;
    case 4:return AtWell;
    case 5:return OnVisit;
    case 6:return AtMarket;
    default:return nullptr; // At work, speak about the household trade.
    }
}

const FLine* News(const FNeighbour& N,const FRegiaRig& Rig,int32 Stage,int32 Path,int32 Ending)
{
    const bool Bread=N.WorkStation!=0;
    const bool Market=N.Home.Resident()&&(N.Home.Duty==4||N.Home.Duty==8);
    const bool Quay=Rig.Occupation!=EQuayTrade::None||(N.Home.Resident()&&N.Home.Duty==7);
    if(Stage==6)
    {
        if(Quay||N.bTorchBearer)
        {
            if(Ending==1)return WheatNews;
            if(Ending==2)return StewardNews;
        }
        if(Bread||Market||N.bTorchBearer)
        {
            if(Path==1)return BalanceNews;
            if(Path==2)return KnotNews;
        }
    }
    if((Stage==1||Stage==4)&&(Market||N.bTorchBearer||Bread))return WellNews;
    if(Stage==2&&(Market||N.bTorchBearer||Quay))return BreadNews;
    if(Stage==3&&N.bTorchBearer)return TrialNews;
    return nullptr;
}
}

FString Name(const FNeighbour& N,const FRegiaRig& Rig,bool PT,bool FirstHill)
{
    if(N.Home.Resident())return N.Home.Name;
    if(FirstHill)
        if(const auto* Duty=EastDuty(N))return Duty->Label.Read(PT);
    const auto& Job=Role(N,Rig);
    if(N.Part==EStreetRole::Home && &Job==&Bystander)return Grove.Label.Read(PT);
    return Job.Label.Read(PT);
}

FString Reply(const FNeighbour& N,const FRegiaRig& Rig,int32 Index,int32 Visit,
    bool PT,bool Evening,int32 Stage,int32 Path,int32 Ending,bool FirstHill)
{
    // Choose by person and completed conversations, never by frame or
    // language. Neighbours sharing a trade start at different lines.
    const uint32 Turn=Visit>0?uint32(Visit):0u;
    const uint32 Seed=N.Home.Resident()?uint32(N.Home.Seed):uint32(Index);
    const auto& Job=Role(N,Rig);
    if(N.Part==EStreetRole::Home)
    {
        const uint32 Slot=(Seed+Turn/2)%4;
        return (Turn%2?Job.Lines[Slot]:Grove.Lines[Slot]).Read(PT);
    }
    if(Turn%4==0)
    {
        if(const auto* Gossip=News(N,Rig,Stage,Path,Ending))
            return Gossip[(Seed+Turn/4)%4].Read(PT);
    }
    if(FirstHill)
    {
        if(const auto* Duty=EastDuty(N))
        {
            const uint32 Line=Turn%4;
            if(Line<2)return Duty->Lines[Line].Read(PT);
            return Duty->Corner[Line==2?0:(Evening?2:1)].Read(PT);
        }
    }
    if(N.Home.Resident())
    {
        if(const auto* Task=Errand(N,Evening))
        {
            const uint32 Slot=(Seed+Turn/2)%4;
            return (Turn%2?Job.Lines[Slot]:Task[Slot]).Read(PT);
        }
    }
    if(Evening && &Job==&Watch)return LampRound.Lines[(Seed+Turn)%4].Read(PT);
    if(Evening && &Job==&Bystander)return EveningWalk.Lines[(Seed+Turn)%4].Read(PT);
    return Job.Lines[(Seed+Turn)%4].Read(PT);
}

bool CheckEastDuties()
{
    const FRegiaRig Rig{};
    for(const auto& Duty:EastDuties)
    {
        FNeighbour N;
        N.Course.Emplace(Duty.X+.49,Duty.Y-.49,Duty.Z);
        N.Location=N.Course[0]+FVector(2400.,0.,0.);
        if(EastDuty(N)!=&Duty)return false;
        for(bool PT:{false,true})
        {
            if(Name(N,Rig,PT,true)!=Duty.Label.Read(PT))return false;
            for(bool Dusk:{false,true})
            {
                TSet<FString> Heard;
                for(int32 Turn=0;Turn<4;++Turn)
                {
                    const auto Line=Reply(N,Rig,0,Turn,PT,Dusk,0,0,0,true);
                    if(Line.IsEmpty()||Line.Len()>74||Heard.Contains(Line))return false;
                    if(Turn==3 && Line!=Duty.Corner[Dusk?2:1].Read(PT))return false;
                    Heard.Add(Line);
                }
            }
        }
        const auto Old=Reply(N,Rig,0,0,false,false,0,0,0);
        if(Old==Duty.Lines[0].English)return false;
        N.bTorchBearer=true;
        if(Reply(N,Rig,0,0,false,true,3,0,0,true)!=Reply(N,Rig,0,0,false,true,3,0,0))
            return false;
        N.Course[0].X+=3.;
        if(EastDuty(N))return false;
    }
    return true;
}
}

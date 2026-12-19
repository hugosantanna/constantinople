// The Overturned Table / A banca virada. Public text never depends on a
// saved speaker name, branch label or report from the action controller.
const t = (en, pt) => ({ en, pt });

export const chapter = {
    title: t('The Overturned Table', 'A banca virada'),
    section: t('What a shout can do', 'O que um grito pode fazer'),
    offer: t('A shout at the exchange. Find Menas by the wagon.', 'Um grito no mercado. Procure Menas perto da carroça.'),
    witness: t('Decide how to get Petros away from Leon.', 'Decida como afastar Pedro de Leão.'),
    rush: t('Stay between Petros and Leon. Watch the guard’s shoulders.', 'Fique entre Pedro e Leão. Olhe os ombros do guarda.'),
    held: t('Leon is on his feet. Ask him where the pouch went.', 'Leão está de pé. Pergunte a ele para onde foi a bolsa.'),
    chase: t('Reach the runner with the pale wristband before the alley.',
        'Alcance a mulher com a faixa clara no pulso antes da viela.'),
    truce: t('Speak to Leon at the stalls. The bowl is still in his hands.',
        'Fale com Leão nas bancas. Ele ainda segura a tigela.'),
    bargain: t('Agree on a way to get the wages home.', 'Combine um jeito de entregar a paga.'),
    swap: t('Walk back to Menas. Keep the bowl behind you.', 'Volte a pé até Menas. Deixe a tigela às suas costas.'),
    watched: t('Leave the bowl to Leon. Face away from the stalls.', 'Deixe a tigela com Leão. Fique de costas para as bancas.'),
    quiet: t('Keep walking. Listen for the bowl.', 'Continue andando. Ouça o barulho da tigela.'),
    near: t('Give the bowl a few paces of room.', 'Dê alguns passos para longe da tigela.'),
    returned: t('A bowl scrapes the stone. The heavy pouch is back.', 'Uma tigela raspa na pedra. A bolsa pesada voltou.'),
    reckoning: t('Tell Menas what happened. Decide how much to say.', 'Conte a Menas o que aconteceu. Escolha o que revelar.'),
    caught: t('Hear the runner’s side before you tell Menas.', 'Ouça a versão da mulher antes de falar com Menas.'),
    interrupted: t('You stepped away. Choose whether to take your place again.',
        'Você se afastou. Escolha se quer voltar à posição.'),
    mixed: t('Two pouches, the same knot. The washhouse wages are still at the stalls.',
        'Duas bolsas, o mesmo nó. A paga das lavadeiras ficou nas bancas.'),
    settled: t('The washhouse has its wages. Petros kept his pay. No loose coin was missing from Leon’s bowl.',
        'As lavadeiras receberam. Pedro ficou com a paga dele. Na tigela de Leão não faltava uma moeda sequer.'),
    other: t('While Leon caught the loose coins, another hand took the pouch.',
        'Enquanto Leão aparava as moedas, outra mão pegou a bolsa.'),
    busy: t('Finish the bout first.', 'Termine o combate primeiro.'),
    short: t('This needs one coin.', 'É preciso ter uma moeda.'),
    stale: t('The people at the table have moved. Speak to them again.',
        'O pessoal da banca mudou de lugar. Fale com eles de novo.'),
    full: t('The account could not be settled.', 'Não foi possível fechar a conta.')
};

export const voices = {
    menas: t('Menas', 'Menas'), changer: t('Money changer', 'Cambista'),
    petros: t('Petros', 'Pedro'), guard: t('Hired guard', 'Guarda contratado'),
    maria: t('Maria', 'Maria'), runner: t('Washhouse messenger', 'Mensageira das lavadeiras')
};

// A chosen working arrangement can change the timing of a street action,
// or bring people to the bargaining table under their own conditions.
export const favors = {
    trial: {
        lead: .85,
        sign: t('Anna’s longest route passes the alley. Her runner can point out the turn.',
            'A rota mais longa de Ana passa pela viela. A ajudante dela sabe o caminho.'),
        voice: t('That one blue grip? Anna put it on her farthest round. Her girl knows every turn. If someone runs, follow her finger.',
            'Está vendo aquela alça azul? Ana a mandou na rota mais longa. A ajudante conhece cada curva. Se alguém correr, veja para onde ela aponta.')
    },
    pair: {
        ally: 'knots',
        sign: t('Zoe and Irene now share a window. Each can witness one return.',
            'Zoé e Irene agora dividem uma janela. Cada uma pode testemunhar uma devolução.'),
        voice: t('Zoe and Irene work together now. One could take a pouch to the washhouse and the other bring one back. Will they give up the morning?',
            'Zoé e Irene agora trabalham juntas. Uma pode levar uma bolsa às lavadeiras e a outra trazer a segunda. Será que vão ceder a manhã?')
    },
    six: {
        ally: 'oven',
        sign: t('Zoe’s six grips have a private collection place at the bakery.',
            'As seis alças de Zoé têm um ponto de retirada discreto na padaria.'),
        voice: t('Anna takes delivery of six grips without a buyer going near the door where they’re made. She could do the same for a pouch.',
            'Ana recebe seis alças sem o comprador chegar perto da porta de quem as faz. Pode fazer o mesmo com uma bolsa.')
    },
    circle: {
        warning: .28,
        sign: t('Six women know how to call together. Listen for their warning.',
            'Seis mulheres sabem gritar juntas. Preste atenção ao aviso delas.'),
        voice: t('The six who set their own price are here. Petros used to carry their work. They know when he’s about to move. They’ll call it.',
            'As seis que deram o próprio preço estão aqui. Pedro já carregou o trabalho delas. Sabem quando ele vai avançar. Vão avisar.')
    },
    water: {
        ally: 'pail',
        sign: t('The woman with Zoe’s pail grip knows the washhouse workers.',
            'A mulher que ganhou a alça de Zoé conhece as lavadeiras.'),
        voice: t('There’s a woman who brings water to the washhouse. Blue grip on her pail. Knows every hand there by the way it wrings a shirt.',
            'Uma mulher leva água às lavadeiras. O balde tem uma alça azul. Ela conhece cada uma pelo jeito de torcer uma camisa.')
    }
};

export const speech = {
    offer: t('I cried “Mine!” Over went my table. Leon caught the coins in a bowl. If my pouch stays lost, my guard Petros goes unpaid. He’s after the wrong man!',
        'Gritei “É minha!” A banca virou. Leão aparou as moedas numa tigela. Pedro, meu guarda, perde a paga se a bolsa sumir. Vai pegar o homem errado!'),
    rushAgain: t('Petros is still watching the bowl. Show him where to stop, or give the other hand a way back.',
        'Pedro continua de olho na tigela. Mostre a ele onde parar ou dê à outra pessoa um jeito de voltar.'),
    held: t('I thought I’d have to put the bowl down and fight him. Look! A pale band at the wrist. The one crossing the square has the pouch.',
        'Achei que ia ter que largar a tigela e brigar. Olhe! Uma faixa clara no pulso. A mulher que está cruzando a praça levou a bolsa.'),
    chaseAgain: t('The band is pale, just above the hand. Can you still cut across to the alley? We can stay here and offer a way back.',
        'A faixa é clara, logo acima da mão. Ainda dá para cortar caminho até a viela? Podemos ficar aqui e oferecer uma saída.'),
    truce: t('Petros gets no pay if the heavy pouch stays missing. This light one is the washhouse pay. Same cord. What if someone took the wrong one?',
        'Pedro fica sem paga se a bolsa pesada sumir. A leve é das lavadeiras. Mesmo cordão. E se alguém pegou a bolsa errada?'),
    broken: t('He got past you. I’ll have a bruise. He’ll lose his pay. Look at this little pouch for the washhouse. Same cord as the missing one.',
        'Ele passou por você. Vou ficar com um roxo. Ele vai perder a paga. Olhe a bolsa das lavadeiras. Mesmo cordão da que sumiu.'),
    lost: t('Lost her? Look what she left. The washhouse wages. Same knot as the heavy pouch. If that one stays lost, Petros gets no pay.',
        'Perdeu a mulher de vista? Veja o que ela deixou. A paga das lavadeiras. Mesmo nó da bolsa pesada. Se essa não voltar, Pedro não recebe.'),
    bargain: t('Menas offers a coin for a name. I’ll put the wages under my bowl. Walk away. If the heavy pouch comes back, no name, no fee.',
        'Menas oferece uma moeda por um nome. Vou pôr a paga debaixo da tigela. Saia de perto. Se a bolsa pesada voltar, nada de nome nem de moeda.'),
    screen: t('That bowl is still in sight. Give the hand some cover. Here, I can spread my cloak between you and the stalls.',
        'Ainda dá para ver a tigela. Dê uma chance a quem quer devolver a bolsa. Posso abrir a capa entre você e a banca.'),
    returned: t('The heavy one is back. The light one has gone to the washhouse. I offered you a coin for a name. What shall I spend it on?',
        'A pesada voltou. A leve foi para as lavadeiras. Ofereci uma moeda por um nome. Vou gastar a moeda em quê?'),
    caught: t('I’m Maria. I came for the washhouse wages and Sunday’s soap money. Same knot on both. I only felt the difference when I lifted it.',
        'Sou Maria. Vim buscar a paga das lavadeiras e o dinheiro do sabão de domingo. O mesmo nó nas duas. Só percebi a troca pelo peso.'),
    promise: t('I turned to give it back. A whole street was coming for me. Tell him the knots fooled me. If he hears my name, I lose the work.',
        'Virei para devolver a bolsa. Vi uma rua inteira vindo atrás de mim. Conte que os nós me enganaram. Se ele souber meu nome, perco o trabalho.'),
    identified: t('A mistake? Look at that. I tied both pouches myself. One coin for her name. I’ll want another messenger.',
        'Um engano? Ora essa. Eu mesmo amarrei as duas bolsas. Uma moeda pelo nome dela. Vou querer outra mensageira.')
};

export const replies = {
    step: t('Step between Petros and Leon.', 'Ficar entre Pedro e Leão.'),
    hands: t('Show empty hands. Give the pouch a way back.', 'Mostrar as mãos vazias. Abrir caminho para a devolução.'),
    witness: t('Who can help?', 'Quem pode ajudar?'),
    chase: t('Head her off before the alley.', 'Alcançá-la antes da viela.'),
    stay: t('Stay with Leon. Offer a safe return.', 'Ficar com Leão. Oferecer uma devolução sem risco.'),
    offer: t('How do we get both pouches home?', 'Como entregar cada bolsa a quem é de direito?'),
    turn: t('Leave the bowl. Turn away. No fee.', 'Deixar a tigela. Virar de costas. Abrir mão da moeda.'),
    cloak: t('Open the cloak. I’ll stay here.', 'Abra a capa. Fico aqui.'),
    listen: t('Why did you run?', 'Por que você correu?'),
    return: t('Give me the heavy one. I’ll speak to Menas.', 'Me dê a pesada. Vou falar com Menas.')
};

// The witness speaks now. The result belongs to the journal on a later day.
export const settlements = {
    cords: {
        close: t('Pass me the red cord. I tied them alike. I’ll undo this knot myself, just as soon as my hands stop shaking.',
            'Me passe o cordão vermelho. Dei o mesmo nó nas duas. Eu mesmo vou desatar este, assim que minha mão parar de tremer.'),
        text: t('Buy a second colour of cord. No names.', 'Compre cordão de outra cor. Sem nomes.'),
        result: t('One cord stays pale. The other comes back red. Petros knots them. At the next pay round a hand reaches straight for the red one.',
            'Um cordão fica claro. O outro volta vermelho. Pedro dá os nós. No dia da próxima paga, uma mão vai direto ao vermelho.'),
        leon: t('Next time I see money on the ground I’m putting a foot on it. Just one.', 'Da próxima vez que eu vir dinheiro no chão, ponho o pé em cima. Um pé só.'),
        changer: t('Pale for my money. Red for the washhouse. Even in the dark, two knots on theirs.', 'Claro para o meu dinheiro. Vermelho para o das lavadeiras. E, no escuro, dois nós na bolsa delas.'),
        work: 'two_cords', messenger: 'private', coins: 0
    },
    hired: {
        close: t('Petros, take this. If she wants you beside her, go. If she says six paces behind, give her seven.',
            'Pedro, tome. Se ela quiser você ao lado, vá. Se pedir que fique seis passos atrás, fique sete.'),
        text: t('Send Petros along next time. Pay him that coin.', 'Na próxima, mande Pedro junto. Dê a moeda a ele.'),
        result: t('Petros walks beside the messenger. Once, where the street narrows, he drops behind to let her choose the way.',
            'Pedro caminha ao lado da mensageira. Onde a rua se estreita, ele dá um passo atrás e deixa que ela escolha o caminho.'),
        leon: t('Petros asked me what I charge for a long walk. Very politely.', 'Pedro me perguntou quanto cobro por uma caminhada longa. Com toda a educação.'),
        changer: t('He knows her name. Never had to tell me.', 'Ele sabe o nome dela. Nunca precisou me contar.'),
        work: 'guard_hired', messenger: 'private', coins: 0
    },
    name: {
        close: t('Maria. Take your coin. Petros, tell the women they’ll have to send someone else tomorrow.',
            'Maria. Tome a sua moeda. Pedro, avise às lavadeiras que amanhã vão ter que mandar outra pessoa.'),
        text: t('Give him Maria’s name. Take the coin. She loses the route.',
            'Dizer o nome de Maria. Receber a moeda. Ela perde o serviço.'),
        result: t('Menas pays you. Another messenger comes for the washhouse purse. Maria shows her which knot to look for.',
            'Menas paga a você. Outra mensageira vem pela bolsa das lavadeiras. Maria mostra a ela como reconhecer o nó.'),
        leon: t('He has his name. I have a bowl full of dents.', 'Ele conseguiu um nome. Eu fiquei com uma tigela toda amassada.'),
        changer: t('A new face every week now. I have to ask which house they’re from.', 'Agora aparece um rosto novo por semana. Tenho que perguntar de onde vêm.'),
        work: 'new_messenger', messenger: 'named', coins: 1
    },
    escort: {
        close: t('A coin for the walk, Petros. Leave the bowl with me. Just once I’d like to catch a bit of stew in it.',
            'Uma moeda pela caminhada, Pedro. Deixe a tigela comigo. Para variar, bem que podia cair um pouco de ensopado aqui dentro.'),
        text: t('Hire Petros to walk the wages over. Spend one coin.',
            'Contratar Pedro para levar a paga. Gastar uma moeda.'),
        result: t('At the washhouse Petros meets a woman carrying a pouch the other way. Both of them hesitate. The two purses change hands.',
            'Na porta das lavadeiras, Pedro cruza com uma mulher trazendo uma bolsa. Os dois hesitam. As bolsas trocam de mãos.'),
        leon: t('He carried one pouch each way. Should have charged twice.', 'Ele levou uma bolsa e trouxe outra. Devia ter cobrado duas vezes.'),
        changer: t('Petros brought my purse back. Then he asked to be paid for his time here as well. Fair enough.', 'Pedro trouxe minha bolsa. Depois cobrou pelo tempo que passou aqui também. Justo.'),
        work: 'one_journey', messenger: 'private', coins: -1
    },
    knots: {
        close: t('Those two will be sewing till midnight now. I can at least go up with some oil. Has anyone got a little flask?',
            'Agora as duas vão costurar até meia-noite. Pelo menos posso levar um pouco de azeite. Alguém tem um frasquinho?'),
        text: t('Ask Zoe and Irene to witness the exchange. It takes their morning.',
            'Pedir o testemunho de Zoé e Irene. Elas perdem a manhã.'),
        result: t('Zoe takes the light one. Irene brings the heavy one back. That evening they work by lamplight, the scissors passing between them.',
            'Zoé leva a leve. Irene traz a pesada. À noite as duas trabalham à luz da lamparina, passando a tesoura de mão em mão.'),
        leon: t('I went up with oil for the lamp. They made me thread a needle.', 'Subi para levar azeite para a lamparina. Elas me fizeram passar a linha na agulha.'),
        changer: t('I know the names of both witnesses. That will do.', 'Sei o nome das duas testemunhas. É o que basta.'),
        work: 'lamplight', messenger: 'witnessed', coins: 0
    },
    oven: {
        close: t('At dusk, then. I’ll ask Anna to leave the last loaf on the bench. If I know her, it’ll be in two equal pieces.',
            'Ao anoitecer, então. Vou pedir a Ana que deixe o último pão na bancada. Do jeito que a conheço, vai estar em dois pedaços iguais.'),
        text: t('Ask Anna for the collection bench. Both sides wait till dusk.',
            'Pedir a bancada de Ana. Os dois lados esperam até o anoitecer.'),
        result: t('At dusk Anna holds up two purses. “They feel different. Shall we always make a woman run for her life before we let her weigh them?”',
            'Ao anoitecer Ana ergue duas bolsas. “Os pesos são diferentes. Ela vai ter que correr pela vida toda vez antes de poder pesar as duas?”'),
        leon: t('I never saw the hand. I did get the heel of the last loaf.', 'Não vi a mão. Mas ganhei a ponta do último pão.'),
        changer: t('All that waiting. And no one had to give an address.', 'Tanta espera. E ninguém precisou dar um endereço.'),
        work: 'late_collection', messenger: 'private', coins: 0
    },
    pail: {
        close: t('She can carry water up these steps without spilling a drop. I’ve watched where she puts her feet. It hasn’t helped.',
            'Ela sobe esses degraus com água sem derramar uma gota. Já reparei bem onde ela põe os pés. Não adiantou.'),
        text: t('Let the water carrier make the exchange. Give her the fee.',
            'Pedir a troca à mulher que traz água. Dar a moeda a ela.'),
        result: t('The woman sets her empty pail down at the washhouse. A moment later the pale cord hangs over the rim. Someone inside says thank you.',
            'A mulher deixa o balde vazio na porta das lavadeiras. Logo o cordão claro aparece sobre a borda. Alguém lá dentro agradece.'),
        leon: t('I’ve carried loads lighter than her “empty” pail.', 'Já levei carga mais leve que o balde “vazio” dela.'),
        changer: t('I gave the woman her coin and asked her price for two pails a day.', 'Paguei a moeda à mulher e perguntei quanto queria por dois baldes por dia.'),
        work: 'second_customer', messenger: 'witnessed', coins: 0
    }
};

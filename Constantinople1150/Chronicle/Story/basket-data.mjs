// The Empty Basket is fiction. Research, scope and binding notes are in
// Docs/ChronicleBasket.md. All currency amounts are game abstractions.
const t = (en, pt) => ({ en, pt });

export const chapter = {
    title: t('The Empty Basket', 'A cesta vazia'),
    section: t('A price for a pair of hands', 'O valor de um par de mãos'),
    offer: t('There is a basket hanging from Zoe’s rail. Call up from the well.',
        'Há uma cesta pendurada na varanda de Zoé. Chame por ela junto ao poço.'),
    terms: t('Ask Zoe what she wants for the grip.', 'Pergunte a Zoé quanto quer pela alça.'),
    board: t('Set the terms for a paid trial on Zoe’s counting board.',
        'Combine o pagamento do teste no tabuleiro de Zoé.'),
    bakery: t('Take Zoe’s new grip to Anna at the bakery.',
        'Leve a alça nova de Zoé para Ana na padaria.'),
    load: t('Take the loaves to the scales. A second witness could win six grips.',
        'Leve os pães à balança. Outra testemunha pode garantir seis alças.'),
    vouched: t('Someone saw the load. Bring it to the scales.',
        'Alguém viu a cesta cheia. Leve os pães à balança.'),
    grip: t('At the scales, find a grip that leaves the palm smooth.',
        'Na balança, ajuste a alça para que não marque a palma da mão.'),
    tie: t('Decide how to carry the empty basket home.', 'Decida como levar a cesta vazia de volta.'),
    home: t('Return to the well. Keep the bright knot out of sight.',
        'Volte ao poço. Não deixe que vejam o nó colorido.'),
    cut: t('The bright knot is gone. Take the basket to the well.',
        'O nó já não chama a atenção. Leve a cesta até o poço.'),
    public: t('The street has seen the knot. Ask Zoe what she wants said aloud.',
        'A rua viu o nó. Pergunte a Zoé o que pode dizer em voz alta.'),
    price: t('Let Zoe hear your offer at the well.', 'Faça a oferta a Zoé junto ao poço.'),
    single: t('One grip paid for its trial. Five still to be won.',
        'Uma alça paga pelo teste. Ainda faltam cinco.'),
    double: t('Two samples, two paid hands. Zoe wants Irene in on the order.',
        'Duas amostras, duas mãos pagas. Zoé quer dividir a encomenda com Irene.'),
    six: t('The load had a witness. The knot is whole. Anna will take all six.',
        'Alguém viu a carga e o nó está intacto. Ana aceita as seis alças.'),
    spread: t('The blue grip has been recognised. The yard will hear the bargain.',
        'Reconheceram a alça azul. O pátio vai ouvir a negociação.'),
    memory: t('The clerk remembers you. A neighbour may notice you sooner.',
        'O escrivão se lembra de você. A vizinhança está de olho.'),
    stale: t('That chance has passed.', 'Essa oportunidade já passou.'),
    busy: t('Finish the bout first.', 'Termine o duelo primeiro.'),
    full: t('There is no room for this payment.', 'Não há espaço para esse pagamento.')
};

// The work arrangements at the quay determine who can help and what they
// can credibly offer. An extra hand, a witness or a diversion have distinct uses.
export const ties = {
    oven: {
        help: 'vouch',
        opening: t('Anna gave me work counting bread. I counted six split handles too. I’ve sewn a grip. Want to see the scar that taught me how?',
            'Ana me deu trabalho contando pães. Contei também seis alças rachadas. Costurei uma proteção. Quer ver a cicatriz que me ensinou?'),
        ask: t('Ask Anna’s bread girl to witness the load.', 'Chamar a ajudante de Ana para ver a carga.')
    },
    uncertain: {
        help: 'cover',
        opening: t('The fish seller carried our word. He brought back his basket with a handle like a saw. I’ve made a sleeve for it. Feel.',
            'O peixeiro levou nosso recado. Voltou com uma cesta de alça que nem serrote. Fiz uma capa para ela. Passe a mão.'),
        ask: t('Have the fish seller draw a crowd on the way back.',
            'Pedir ao peixeiro que atraia gente na volta.')
    },
    one_day_rate: {
        help: 'vouch',
        opening: t('Yesterday six of us got the old rate. Today, no order. Look what I made from a strip too short for a belt.',
            'Ontem as seis receberam o preço antigo. Hoje, nada de encomenda. Olhe o que fiz com uma tira curta demais para um cinto.'),
        ask: t('Ask the man who called the rate to witness the load.',
            'Pedir a quem anunciou o preço que veja a carga.')
    },
    half_day_lost: {
        help: 'share',
        opening: t('Irene lost half a day at the loom. She spent half the night teaching me to bind a handle. I’d like the next hour paid.',
            'Irene perdeu meio dia no tear. Passou metade da noite me ensinando a forrar uma alça. A próxima hora eu quero receber.'),
        ask: t('Put Irene’s work into the bargain too.', 'Incluir o trabalho de Irene no trato.')
    },
    relief_paid: {
        help: 'vouch',
        opening: t('The woman who took Irene’s place showed me how to hide the rough edge. Try finding the join with your thumb.',
            'A mulher que cobriu a ausência de Irene me ensinou a esconder a borda áspera. Tente achar a emenda com o polegar.'),
        ask: t('Call the neighbour who sat at Irene’s loom.',
            'Chamar a vizinha que assumiu o tear de Irene.')
    },
    joint_terms: {
        help: 'share',
        opening: t('Irene named a price for all of us. Now I can barely do a morning’s work. I made one good handle. She made another.',
            'Irene acertou um preço por todas nós. Mal aguento uma manhã de trabalho. Fiz uma boa alça. Ela fez outra.'),
        ask: t('Ask for two paid hands at Irene’s rate.', 'Pedir trabalho para duas pelo preço de Irene.')
    },
    porter_free: {
        help: 'cover',
        opening: t('Leon had a rest. A good thing, too. Look what the handle did to his hand. I think I can save him the next blister.',
            'Leão descansou. Ainda bem. Olhe o que a alça fez na mão dele. Acho que posso evitar a próxima bolha.'),
        ask: t('Ask Leon to draw one curious eye away.',
            'Pedir a Leão que distraia um curioso.')
    },
    porter_paid: {
        help: 'rig',
        opening: t('Three lashings on a mast. Leon showed me with a length of thread. I tried it round a basket handle. A little ship for bread.',
            'Três amarras num mastro. Leão me mostrou com um fio. Tentei na alça de uma cesta. Um barquinho de pão.'),
        ask: t('Use Leon’s lashing to keep the seam on top.',
            'Usar a amarra de Leão para deixar a costura por cima.')
    },
    porters_warned: {
        help: 'cover',
        opening: t('Six doors heard the porters’ warning. Six pairs of hands still need work. Look at the grip I stitched round this handle.',
            'Seis portas ouviram o aviso dos carregadores. Seis pares de mãos ainda precisam de trabalho. Veja a capa que costurei nesta alça.'),
        ask: t('Have Leon’s brother distract the first onlooker.',
            'Pedir ao irmão de Leão que distraia o primeiro curioso.')
    }
};

export const speech = {
    terms: t('Anna wants six grips. I want pay for the trial and my door left out of it. Take her this one, or help me answer her boy down there.',
        'Ana quer seis alças. Quero receber pelo teste e deixar minha porta fora disso. Leve esta a ela ou me ajude a responder ao rapaz lá embaixo.'),
    board: t('Six counters, one per grip. Her boy can take two samples, mine and Irene’s. How many should Anna pay for today?',
        'Seis peças, uma por alça. O rapaz pode levar duas amostras, a minha e a de Irene. Quantas Ana deve pagar hoje?'),
    free: t('A free sample? The last buyer asked for one from each of us. By evening he had a whole order. Try again.',
        'Uma amostra de graça? O último comprador pediu uma a cada uma de nós. Ao anoitecer já tinha a encomenda inteira. Tente de novo.'),
    excess: t('The boy turns out his empty pockets. “I can answer for as many as I carry.” One of mine. One of Irene’s, if she agrees.',
        'O rapaz vira os bolsos vazios. “Só respondo pelo que levo.” Uma minha. Uma de Irene, se ela topar.'),
    bakery: t('Three loaves to the scales. A coin for your feet. I’ll pay for her sample. If someone backs my word on the load, I can order six.',
        'Três pães até a balança. Uma moeda pela viagem. Pago a amostra dela. Se mais alguém confirmar a carga, posso encomendar seis.'),
    bakeryKnown: t('The clerk described you to the neighbours. Mind the way back. Three loaves to the scales. A coin for you. Get a witness and I’ll take six.',
        'O escrivão descreveu você aos vizinhos. Cuidado na volta. Três pães à balança. Uma moeda para você. Com testemunha, encomendo seis.'),
    grip: t('The weigher holds out a palm beneath the grip. “A raised seam can cut. A loose end can catch. Set it right before I take the bread.”',
        'Quem pesa o pão abre a mão debaixo da alça. “Costura alta corta. Ponta solta enrosca. Ajuste antes que eu tire os pães.”'),
    raised: t('A red line across the palm. Turn the seam all the way up. Keep the underside smooth.',
        'Um risco vermelho na palma. Vire a costura até ficar no alto. Deixe a parte de baixo lisa.'),
    loose: t('The palm is clear. A loose end snags a nail. Tuck it under the binding.',
        'A palma está livre. Uma ponta solta enrosca na unha. Prenda debaixo da tira.'),
    tie: t('No mark. The loaves come out. A bright knot now proves the grip took the weight. Cut it to hide the work and Anna will pay for one.',
        'Nenhuma marca. Saem os pães. Um nó colorido prova que a alça aguentou o peso. Corte para esconder o trabalho e Ana pagará uma.'),
    tieAlone: t('No mark. Out come the loaves. A bright knot proves the grip held, but no second witness saw the load. Anna promised the trial fee.',
        'Nenhuma marca. Saem os pães. Um nó mostra que a alça resistiu, mas faltou outra testemunha da carga. Ana prometeu pagar o teste.'),
    danger: t('“Don’t look up yet.” A voice at the rail. “Someone’s watching the knot. Cross to the other side or give it to me here.”',
        '“Ainda não olhe para cima.” Uma voz na varanda. “Estão de olho no nó. Passe para o outro lado ou entregue aqui mesmo.”'),
    hand: t('“Hold the basket up by two fingers. Good. Now show me your palm.” Zoe looks for an answering scar.',
        '“Erga a cesta com dois dedos. Muito bem. Agora me mostre a palma.” Zoé procura uma cicatriz igual à dela.'),
    seen: t('“Who made the blue one?” The question reaches the rail before the basket. Zoe leans out. “You can tell them my price.”',
        '“Quem fez a azul?” A pergunta chega à varanda antes da cesta. Zoé se debruça. “Pode dizer a eles o meu preço.”'),
    single: t('One paid trial. Fair. She can have the basket back. Shall I leave the grip on it or use it for the woman who brings me water?',
        'Um teste pago. Justo. Ela pode ficar com a cesta. Deixo a capa na alça ou dou para a mulher que me traz água?'),
    double: t('“Two trials?” Irene’s voice comes through the shutter. “I can finish mine by noon.” Zoe counts the morning’s light left on the wall.',
        '“Dois testes?” A voz de Irene atravessa a veneziana. “Termino o meu até o meio-dia.” Zoé mede na parede a luz que resta da manhã.'),
    six: t('Six grips. I can do two a morning. Let them collect at the bakery. Or I could ask the others. There are six of us, after all.',
        'Seis alças. Consigo fazer duas por manhã. Que busquem na padaria. Ou posso chamar as outras. Afinal, somos seis.'),
    spread: t('Everyone below wants the name of a sick woman who works cheap. I know six women who charge the same. How shall we answer?',
        'Todo mundo lá embaixo quer o nome de uma doente que trabalha barato. Conheço seis mulheres que cobram o mesmo. Como vamos responder?')
};

export const replies = {
    terms: t('What price shall I name?', 'Que preço devo pedir?'),
    carry: t('I’ll take the sample to Anna.', 'Vou levar a amostra para Ana.'),
    board: t('Settle it here on the counting board.', 'Fazer o trato aqui, no tabuleiro.'),
    add: t('Move one counter to today.', 'Passar uma peça para hoje.'),
    back: t('Move one back.', 'Devolver uma peça.'),
    ask: t('Make this offer to the boy.', 'Fazer essa proposta ao rapaz.'),
    alone: t('Let the seller on the road see the load.', 'Mostrar a carga ao vendedor no caminho.'),
    quiet: t('Take the load without asking for help.', 'Levar a carga sem pedir ajuda.'),
    roll: t('Roll the sleeve a quarter turn.', 'Girar a capa um quarto de volta.'),
    tuck: t('Tuck the loose end in.', 'Prender a ponta solta.'),
    test: t('Press a palm underneath.', 'Apoiar a palma por baixo.'),
    guide: t('Let the weigher set it for me.', 'Pedir ajuda para ajustar a alça.'),
    keep: t('Keep the knot intact. Return on foot.', 'Manter o nó intacto. Voltar a pé.'),
    cut: t('Cut the knot. Hide the grip.', 'Cortar o nó. Esconder a capa.'),
    hold: t('Wait. I’ll move out of sight.', 'Espere. Vou sair de vista.'),
    hand: t('Pass up the empty basket.', 'Passar a cesta vazia para cima.'),
    public: t('Pass it up in front of everyone.', 'Entregar à vista de todos.'),
    divert: t('Wait for the distraction and pass it up.', 'Aproveitar a distração e entregar a cesta.')
};

export const sight = {
    seller: t('The seller', 'O vendedor'),
    guest: t('A curious guest', 'Uma visita curiosa'),
    spinner: t('A spinner', 'Fiandeira'),
    cook: t('The cook', 'Cozinheiro'),
    seek: t('Show the load to the seller on the road.', 'Mostre a carga ao vendedor no caminho.'),
    watch: t('Hold the basket in sight a moment.', 'Deixe a cesta à vista por um instante.'),
    vouch: t('A second voice vouches for the load.', 'Mais uma voz confirma a carga.'),
    night: t('A quiet road. Anna will still pay for the trial.', 'Rua vazia. Ana ainda vai pagar o teste.'),
    shield: t('Keep the blue grip out of sight.', 'Mantenha a alça azul fora de vista.'),
    alert: t('They can see the knot. Step aside.', 'Estão vendo o nó. Afaste-se.'),
    divert: t('A familiar shout turns one head away.', 'Um grito conhecido desvia um olhar.'),
    seen: t('“There goes the blue grip!” The whole yard hears.', '“Lá vai a alça azul!” O pátio inteiro ouve.'),
    cut: t('No bright knot to follow. Go to the well.', 'Sem nó à vista. Siga até o poço.'),
    signed: t('The grip has a witness. Unload at the scales.', 'A alça tem testemunha. Vá até a balança.')
};

export const bargains = {
    trial: {
        kinds: ['single', 'double', 'six', 'spread'],
        text: t('One paid grip. No promise for tomorrow.', 'Uma alça paga. Sem promessa para amanhã.'),
        close: t('One, then. I can sleep as late as I like. Irene, where did you leave that needle?',
            'Uma, então. Posso dormir até a hora que eu quiser. Irene, onde você deixou aquela agulha?'),
        result: t('Zoe takes the first payment. Before you reach the corner she’s already threading a needle.',
            'Zoé recebe o primeiro pagamento. Antes que você vire a esquina, ela já passa a linha na agulha.'),
        well: t('I slept till the neighbour’s cock crowed. At noon. A very good bird.', 'Dormi até o galo do vizinho cantar. Ao meio-dia. Que belo galo.'),
        anna: t('A good handle. I left it on the basket that travels furthest.', 'Uma boa alça. Deixei na cesta que vai mais longe.'),
        grips: 1, work: 'one_trial', place: 'bakery'
    },
    pair: {
        kinds: ['double'],
        text: t('One for Zoe, one for Irene. Let them choose the hours.',
            'Uma para Zoé, outra para Irene. Elas decidem os horários.'),
        close: t('Two. Only I get the morning light. Irene, you can have the chair with all four legs.',
            'Duas. Mas a luz da manhã fica para mim. Irene, pode ficar com a cadeira que tem as quatro pernas.'),
        result: t('Irene laughs behind the shutter. A chair scrapes. The two women make room at the window.',
            'Irene ri atrás da veneziana. Uma cadeira arrasta. As duas abrem espaço junto à janela.'),
        well: t('She left me the light and took my good scissors.', 'Ela me deixou a luz e ficou com a minha tesoura boa.'),
        anna: t('Two grips. I know which is Zoe’s by the last long stitch.', 'Duas alças. Reconheço a de Zoé pelo último ponto comprido.'),
        grips: 2, work: 'two_trials', place: 'window'
    },
    six: {
        kinds: ['six'],
        text: t('Offer Zoe all six, collected at the bakery.', 'Oferecer as seis a Zoé com retirada na padaria.'),
        close: t('Two a morning. One day off in the middle. Hold still. Let me see how wide your thumb is.',
            'Duas por manhã. Um dia de folga no meio. Não mexa a mão. Deixe eu ver a largura do seu polegar.'),
        result: t('Zoe sends a thread down to measure six handles. It reaches you with a loop for your thumb.',
            'Zoé baixa um fio para medir seis alças. Ele chega com uma laçada para o seu polegar.'),
        well: t('I can see the baskets coming from up here. One has a sailor’s knot.', 'Daqui de cima vejo as cestas chegando. Uma tem um nó de marinheiro.'),
        anna: t('She asked for a day off. I asked how far ahead she could count.', 'Pediu um dia de folga. Perguntei até onde ela sabia contar.'),
        grips: 6, work: 'six_private', place: 'bakery'
    },
    circle: {
        kinds: ['six', 'spread'],
        text: t('Six women. Six grips at the same price.', 'Seis mulheres. Seis alças pelo mesmo preço.'),
        close: t('Six hands. Six names if we choose. Listen now. I’m going to call the price before anyone can say it for us.',
            'Seis mãos. Seis nomes, se a gente quiser. Escute. Vou anunciar o preço antes que alguém fale por nós.'),
        result: t('Zoe calls the price herself. Five voices answer. A sixth, much lower, asks for a handle for his pot.',
            'Zoé anuncia o preço. Cinco vozes respondem. Uma sexta, bem grossa, pede uma alça para a panela.'),
        well: t('We had to turn him down. We’d have had to carry the pot to test it.',
            'Tivemos que recusar. Para testar a alça teríamos que carregar a panela.'),
        anna: t('They came for their pay together. They took turns counting it.', 'Vieram juntas receber. Cada uma contou um pouco.'),
        grips: 6, work: 'six_shared', place: 'yard'
    },
    water: {
        kinds: ['single', 'double', 'six', 'spread'],
        text: t('Keep the grip for the woman who brings water.', 'Guardar a capa para a mulher que traz água.'),
        close: t('I’d rather pay a debt. See the glove she wears to draw water? You can put two fingers through the hole in the palm.',
            'Prefiro pagar uma dívida. Viu a luva que ela usa para tirar água? Cabem dois dedos no furo da palma.'),
        result: t('Zoe slips the blue grip over a pail handle. That evening the woman at the well takes her glove off.',
            'Zoé encaixa a capa azul na alça de um balde. Ao cair da noite, a mulher do poço tira a luva.'),
        well: t('She brought me water every evening. She never asked for a thing.', 'Toda noite ela me trazia água. Nunca me pediu nada.'),
        anna: t('I’ve seen that pail. I have half a mind to lend her my baskets.', 'Vi aquele balde. Estou pensando em emprestar minhas cestas a ela.'),
        grips: 0, work: 'water_debt', place: 'well'
    }
};

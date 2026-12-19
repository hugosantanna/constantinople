// Original dialogue and observation prompts. Dates and object limits stay
// attached to the claim they qualify. Only the desk opens research links.
const t = (en, pt) => ({ en, pt });

export const references = {
    charter: {
        title: t('Pantokrator foundation charter · 1136, §45', 'Carta de fundação do Pantocrator · 1136, §45'),
        link: 'https://www.persee.fr/doc/rebyz_0766-5598_1974_num_32_1_1481'
    },
    arch: {
        title: t('The Byzantine Legacy · Milion', 'The Byzantine Legacy · Milion'),
        link: 'https://www.thebyzantinelegacy.com/milion'
    },
    patria: {
        title: t('Patria 2.29 · A. Berger, pp. 4–5', 'Patria 2.29 · A. Berger, pp. 4–5'),
        link: 'https://assets.cambridge.org/97811089/58370/excerpt/9781108958370_excerpt.pdf#page=5'
    },
    weights: {
        title: t('The Met · three Byzantine weights', 'The Met · três pesos bizantinos'),
        link: 'https://www.metmuseum.org/art/collection/search/473640'
    },
    agathias: {
        title: t('Agathias · Greek Anthology IX.482', 'Agátias · Antologia Grega IX.482'),
        link: 'https://anthologiagraeca.org/passages/urn:cts:greekLit:tlg7000.tlg001.ag:9.482/'
    },
    thebes: {
        title: t('Museum of Thebes · silk workers', 'Museu de Tebas · trabalhadores da seda'),
        link: 'https://www.mthv.gr/en/permanent-exhibition/middle-byzantine-period/'
    },
    theban: {
        title: t('Gang Wu · Theban weavers, notes 7–8', 'Gang Wu · tecelões de Tebas, notas 7–8'),
        link: 'https://www.cambridge.org/core/journals/byzantine-and-modern-greek-studies/article/metropolitan-and-the-theban-silk-industry-a-hypothetical-reconstruction/F7205EBA0C17B7A82634034FFA74E1B8'
    },
    silk: {
        title: t('Berlin Academy · Michael, no. 25323', 'Academia de Berlim · Miguel, nº 25323'),
        link: 'https://telota.bbaw.de/pmbz/scripts/browse.xql?target=PMBZ27477'
    },
    baths: {
        title: t('Radboud University · Baths of Zeuxippos', 'Universidade Radboud · Termas de Zeuxipo'),
        link: 'https://istanbul-su.rich.ru.nl/installation/details/11/'
    }
};

export const objects = [
    {
        id: 'note_loaf', site: 'Bread', route: 'Bread', stop: 'Walkup',
        offset: { yaw: 66, pitch: -14 },
        name: t('Round loaf', 'Pão redondo'),
        title: t('The baker’s quarter', 'A parte do padeiro'),
        place: t('Bakery on the Mese', 'Padaria da Mese'),
        action: t('Look at the crust', 'Examinar a casca'),
        clue: t('Step inside Anna’s bakery. Look at the right end of the counter, near the oven.',
            'Entre na padaria de Ana. Olhe para a ponta direita do balcão, perto do forno.'),
        prompt: t('A baker wants a quarter of this round loaf. Follow the cuts already in its crust. Which piece comes away?',
            'O padeiro quer um quarto deste pão redondo. Siga os cortes que já existem na casca. Que pedaço se solta?'),
        description: t('Two long cuts cross at the centre. Both run almost to the edge. A few seeds cling to the crust.',
            'Dois cortes compridos se cruzam no centro. Ambos vão quase até a borda. Algumas sementes ficaram presas na casca.'),
        options: [
            t('A ring around the rim', 'Um anel da borda'),
            t('A wedge with a curved edge', 'Uma fatia com a borda curva'),
            t('A square from the middle', 'Um quadrado do meio')
        ],
        correct: 1,
        hint: t('Your thumb is at the crossing. Trace a cut outwards, then follow the rim to the next one.',
            'Seu polegar está no cruzamento. Siga um corte até a borda e contorne o pão até o próximo corte.'),
        finding: t('A pointed piece comes away in your hand. A strand of crumb holds it there a moment longer.',
            'A fatia sai na sua mão. Por um instante, um fio de miolo ainda a prende ao pão.'),
        fact: t('The Pantokrator charter of 1136 allowed a daily white loaf to each hospital patient and to some attendants, including the person who heated water.',
            'A carta do Pantocrator de 1136 previa um pão branco diário para cada paciente do hospital e para alguns funcionários, inclusive quem aquecia a água.'),
        limit: t('This is a hospital rule. The bakery, the score marks and Irene’s arrangement are imagined.',
            'Essa era uma regra do hospital. A padaria, os cortes na casca e o acordo de Irene são invenções.'),
        evidence: 'A', sources: ['charter']
    },
    {
        id: 'note_arch', site: 'Milion', route: 'Headway', stop: 'Mile',
        // West of the covered crossing, leaving space for the speaking actor.
        offset: { x: -4, y: 0, yaw: 0, pitch: 14 },
        name: t('Western arch', 'Arco oeste'),
        title: t('A key under stone', 'Uma chave sob a pedra'),
        place: t('Milion', 'Milion'),
        action: t('Study the piers', 'Examinar os pilares'),
        clue: t('Follow the Mese east. Stop before you reach the middle of the Milion.',
            'Siga pela Mese para leste. Pare um pouco antes do centro do Milion.'),
        prompt: t('A man in the crowd drops his key. He sketches the base of the monument in dust. Which footprint matches the openings?',
            'Um homem na multidão deixa cair a chave. Desenha a base do monumento na poeira. Que planta corresponde às aberturas?'),
        description: t('Four massive piers stand on the corners of a square. From the centre the way is open on each side.',
            'Quatro pilares maciços ocupam os cantos de um quadrado. Do centro, há passagem livre para cada lado.'),
        options: [
            t('A passage with a blind end', 'Uma passagem sem saída'),
            t('A yard enclosed by walls', 'Um pátio cercado de muros'),
            t('Two crossing paths', 'Dois caminhos que se cruzam')
        ],
        correct: 2,
        hint: t('Stand in the middle of the drawing. Both pairs of opposite openings meet your eye.',
            'Imagine que está no meio do desenho. Você vê dois pares de aberturas frente a frente.'),
        finding: t('The key turns up in his sandal. “Wrong key,” he says. “The one that feeds us is still down there.”',
            'A chave aparece na sandália dele. “Não é essa”, diz o homem. “A que nos alimenta ainda está lá embaixo.”'),
        fact: t('A tale in the Patria puts an enchanted chain at the Milion. It kept the city supplied. Its key lay buried at the foot of the columns.',
            'Uma história da Patria situa uma corrente encantada no Milion. Ela garantia o abastecimento da cidade. A chave ficava enterrada ao pé das colunas.'),
        limit: t('The written tale survives. The chain belongs to the legend. The monument’s upper decoration is disputed.',
            'O relato chegou até nós. A corrente faz parte da lenda. A decoração no alto do monumento é incerta.'),
        evidence: 'A', sources: ['patria', 'arch']
    },
    {
        id: 'note_scales', site: 'Mese', route: 'MarketLight', stop: 'Money',
        offset: { yaw: 42, pitch: -7 },
        name: t('Two-pan balance', 'Balança de dois pratos'),
        title: t('The fraying cord', 'O cordão gasto'),
        place: t('Money changer’s stall', 'Banca do cambista'),
        action: t('Study the frayed cord', 'Observar o cordão gasto'),
        clue: t('Look under the portico west of the bakery. Find the hanging pans, just south of the Mese.',
            'Procure os pratos suspensos sob o pórtico a oeste da padaria, logo ao sul da Mese.'),
        prompt: t('One cord on the left pan is fraying. If it snaps, how many cords will still hold that pan?',
            'Um dos cordões do prato esquerdo está puído. Se arrebentar, quantos ainda vão segurar o prato?'),
        description: t('Each shallow pan hangs by three cords. One comes from the back rim and two rise from the front.',
            'Cada prato raso pende de três cordões. Um sai da borda de trás e dois sobem da frente.'),
        options: [t('Two', 'Dois'), t('Three', 'Três'), t('Five', 'Cinco')],
        correct: 0,
        hint: t('Count one pan only. Three cords rise from its rim. Cover the one at the back.',
            'Conte só um prato. Três cordões saem da borda. Cubra o de trás.'),
        finding: t('“Two would hold the pan,” the changer says. He takes it down. “What would hold the money?”',
            '“Dois até seguravam o prato”, diz o cambista, tirando a balança. “Mas quem ia segurar o dinheiro?”'),
        fact: t('Three Byzantine balance weights at the Met bear Greek marks for six, two and one ounces. They date to the eighth or ninth century.',
            'Três pesos bizantinos do acervo do Met trazem marcas gregas de seis, duas e uma onça. São dos séculos VIII ou IX.'),
        limit: t('The weights are earlier examples. The balance and its frayed cord belong to our street.',
            'São exemplos de outra época. A balança e o cordão gasto pertencem à nossa rua.'),
        evidence: 'C', sources: ['weights']
    },
    {
        id: 'note_dice', site: 'Well', route: 'WellHouse', stop: 'Gallery',
        name: t('Three dice', 'Três dados'),
        title: t('One die apart', 'Um dado à parte'),
        place: t('House by the well', 'Casa do poço'),
        action: t('Listen at the gallery', 'Escutar junto à varanda'),
        clue: t('Beyond the well, stand under the wooden gallery. Look up towards the house.',
            'Passe pelo poço e pare sob a varanda de madeira. Olhe para o alto da casa.'),
        prompt: t('Dice clatter upstairs. Someone sketches the throw for you from the gallery. Read the die to the left of the circles.',
            'Dados batem no piso de cima. Alguém na varanda desenha a jogada para você. Leia o dado à esquerda dos círculos.'),
        description: t('One die sits to the left of the rings, marked in two opposite corners. The two on the right show six spots and five.',
            'O dado à esquerda dos anéis tem marcas em dois cantos opostos. Os dois à direita mostram seis pontos e cinco.'),
        options: [t('Five', 'Cinco'), t('Two', 'Dois'), t('Six', 'Seis')],
        correct: 1,
        hint: t('The lone die has a mark in each of two corners. Ignore the counters along the edge.',
            'O dado sozinho tem uma marca em cada um de dois cantos. Deixe de lado as peças junto à borda.'),
        finding: t('Two marks, as far apart as they can get. Above your head, someone shakes the box again.',
            'Dois pontos, o mais longe possível um do outro. Acima da sua cabeça, alguém sacode a caixa outra vez.'),
        fact: t('A poem by Agathias gives the emperor Zeno a disastrous throw. His white pieces stand exposed. All three dice in the sketch follow that poem.',
            'Num poema de Agátias, o imperador Zenão faz uma jogada desastrosa. Suas peças brancas ficam expostas. Os três dados do desenho seguem o poema.'),
        limit: t('The poem is much older than this house. The board and the players here are imagined.',
            'O poema é muito anterior a esta casa. O tabuleiro e os jogadores daqui são imaginados.'),
        evidence: 'A', sources: ['agathias']
    },
    {
        id: 'note_loom', site: 'Exchange', route: 'Courts', stop: 'Stoa',
        // Approach the ground-floor FrameLoom0 from the short lane west of it.
        // The loom in Irene's house is upstairs, above this navigation layer.
        offset: { x: -2.54, y: -7.82, yaw: 4, pitch: -17 },
        name: t('Street loom', 'Tear da rua'),
        title: t('Work for a bare foot', 'Trabalho para o pé descalço'),
        place: t('Lane by the exchange', 'Travessa do mercado'),
        action: t('Look below the cloth', 'Olhar sob o tecido'),
        clue: t('Search the workshop lane east of the market stalls. Look for a loom close to the street.',
            'Procure na travessa das oficinas, a leste das bancas do mercado. Há um tear junto à rua.'),
        prompt: t('One hand holds a shuttle. The other steadies the edge of the cloth. What can the weaver move to lift the threads?',
            'Uma mão segura a lançadeira. A outra firma a borda do tecido. O que a tecelã pode mover para erguer os fios?'),
        description: t('Four narrow boards project below the roll of cloth. Ropes tie each board to a frame of threads above it.',
            'Quatro tábuas estreitas avançam sob o rolo de tecido. Cordas ligam cada tábua a um quadro de fios acima dela.'),
        options: [
            t('The pegs on the roller', 'Os pinos do rolo'),
            t('The crossbar at the top', 'A travessa no alto'),
            t('The treadles below', 'Os pedais embaixo')
        ],
        correct: 2,
        hint: t('Look for a part the weaver can reach with a foot. Follow the ropes down.',
            'Procure uma peça ao alcance do pé da tecelã. Siga as cordas até embaixo.'),
        finding: t('A foot presses down. The warp parts like two hands opening. The shuttle passes through.',
            'Um pé empurra o pedal. Os fios da urdidura se separam como duas mãos que se abrem. A lançadeira passa.'),
        fact: t('In 1147 the forces of Roger II took silk workers from Thebes to Sicily. The value of their craft put the workers themselves in danger.',
            'Em 1147, as forças de Rogério II levaram trabalhadores da seda de Tebas para a Sicília. O valor do ofício pôs em risco quem o exercia.'),
        limit: t('The raid is recorded. This particular loom and the family in the story are inventions.',
            'Há registro do ataque. Este tear específico e a família da história são invenções.'),
        evidence: 'B', sources: ['thebes', 'theban']
    },
    {
        id: 'note_cords', site: 'Silk', route: 'Zeuxippos', stop: 'Work',
        // Stand beside the draw cords so the two outer braces do not hide them.
        offset: { x: -3.2, y: 3, yaw: 18, pitch: 2 },
        name: t('Pattern cords', 'Cordões do desenho'),
        title: t('The unrecorded hand', 'A mão sem nome'),
        place: t('Zeuxippos silk workshops', 'Oficinas de seda de Zeuxipo'),
        action: t('Trace the pattern cords', 'Seguir os cordões do tear'),
        clue: t('Enter the silk workshops east of the Milion. Look high on one of the larger looms.',
            'Entre nas oficinas de seda a leste do Milion. Olhe para o alto de um dos teares maiores.'),
        prompt: t('You need to find one cord among dozens. What hangs from the loose ends, high above the cloth?',
            'Você precisa achar um cordão entre dezenas. O que pende das pontas soltas, bem acima do tecido?'),
        description: t('Short pale cylinders hang from the cords at different heights. A pair of rails carries the cords above the loom.',
            'Pequenos cilindros claros pendem dos cordões em alturas diferentes. Duas barras sustentam os cordões acima do tear.'),
        options: [
            t('Small pale toggles', 'Pequenos pinos claros'),
            t('Blue ribbons', 'Fitas azuis'),
            t('Copper coins', 'Moedas de cobre')
        ],
        correct: 0,
        hint: t('These ends are easy to grasp. They are round in section, pale and longer than they are wide.',
            'É fácil segurar essas pontas. São claras, de seção redonda e mais compridas do que largas.'),
        finding: t('Every cord has a place. You could pick out a single one with your eyes shut, if someone would teach your hand.',
            'Cada cordão tem seu lugar. Se alguém ensinasse o caminho à sua mão, daria para escolher um de olhos fechados.'),
        fact: t('A silk woven with elephants, now in Aachen, names Michael and Peter. Peter held office at Zeuxippos. The inscription leaves the weavers unnamed.',
            'Uma seda com elefantes, hoje em Aachen, traz os nomes de Miguel e Pedro. Pedro ocupava um cargo em Zeuxipo. A inscrição não nomeia os tecelões.'),
        limit: t('The silk’s date is uncertain. The exact layout and cord system in these rooms are conjecture.',
            'A data da seda é incerta. A disposição das salas e o sistema de cordões são hipóteses.'),
        evidence: 'A', sources: ['silk', 'baths']
    }
];

export const pairs = [
    {
        id: 'plenty', members: ['note_loaf', 'note_arch'],
        title: t('The key to the city', 'A chave da cidade'),
        lines: [
            ['given', t('A chain was meant to keep the city fed. Today a stranger opened a bag, and that was enough for two.',
                'Diziam que uma corrente garantia o sustento da cidade. Hoje bastou abrir sua bolsa para dar de comer a dois.')],
            ['bought', t('Below the monument, a key to plenty. Here, the price of plenty came to one coin. You paid it.',
                'Sob o monumento, uma chave para a fartura. Aqui, a fartura custou uma moeda. Quem pagou foi você.')],
            ['porter', t('You gave Leon the loaf. If anything kept the city fed today, it was Anna’s willingness to share her broth.',
                'Você deu o pão a Leão. Se algo matou a fome da cidade hoje, foi a vontade de Ana de repartir o caldo.')],
            ['spinner', t('Zoe has her loaf. An unpaid porter could still give that buried key a turn.',
                'Zoé ficou com o pão. Um carregador sem pagamento bem que podia dar uma volta naquela chave enterrada.')],
            ['shared', t('The chain in the tale keeps whole streets supplied. Anna’s knife made one loaf reach two doors.',
                'A corrente da lenda abastece ruas inteiras. A faca de Ana fez um só pão chegar a duas portas.')]
        ],
        default: t('Somewhere under the Milion, a key to plenty. In the bakery, a knife. One of them you can put to work today.',
            'Em algum lugar sob o Milion, uma chave para a fartura. Na padaria, uma faca. Uma delas já pode servir hoje.')
    },
    {
        id: 'count', members: ['note_scales', 'note_dice'],
        title: t('Two ways to count', 'Duas maneiras de contar'),
        lines: [
            ['answered', t('A changer can check a weight. A throw can only be remembered. You carried thirteen through a crowd without dropping it.',
                'O cambista pode conferir um peso. Uma jogada fica na memória. Você atravessou a multidão sem deixar o treze escapar.')],
            ['tablet', t('The changer asks for the same weight twice. Zoe needs one throw of the dice remembered exactly.',
                'O cambista pede o mesmo peso duas vezes. Zoé precisa que alguém se lembre de uma única jogada sem errar.')]
        ],
        default: t('A changer puts a pan back and wants the same answer. A player rattles the dice and hopes for a different one.',
            'O cambista repõe o prato e quer o mesmo resultado. Quem sacode os dados espera outro.')
    },
    {
        id: 'hands', members: ['note_loom', 'note_cords'],
        title: t('Whose name survives?', 'Qual nome fica?'),
        lines: [
            ['public', t('The silk has room for the names of two officials. The street has room for Zoe’s. The buyer has heard it too.',
                'Na seda cabem os nomes de dois funcionários. Na rua cabe o de Zoé. O comprador também ouviu.')],
            ['#thumb', t('The officials have their names woven in silk. Irene has her thumbprint in wax. She chose that mark herself.',
                'Os funcionários têm os nomes tecidos em seda. Irene tem a marca do polegar na cera. Ela mesma escolheu essa marca.')],
            ['answer', t('A workroom can lose a name. A woman can leave a signature in the length of a stitch.',
                'Numa oficina, um nome pode se perder. Uma mulher pode deixar sua assinatura no comprimento de um ponto.')],
            ['promise', t('A name woven into silk can outlast a workshop. A name spoken too loudly can cost a woman her work. You gave Irene your word.',
                'Um nome tecido em seda pode durar mais que a oficina. Dito em voz alta, pode custar o trabalho de uma mulher. Você deu sua palavra a Irene.')]
        ],
        default: t('The silk remembers the officials. The worn treadle remembers a foot.',
            'A seda guarda os nomes dos funcionários. O pedal gasto guarda a memória de um pé.')
    }
];

export const codas = {
    default: t('Six drawings. The first page still smells of bread. As you close the book, three crumbs fall out.',
        'Seis desenhos. A primeira página ainda tem cheiro de pão. Ao fechar o caderno, você deixa cair três migalhas.'),
    witness: t('In the margin the fish seller draws a tiny ship. “See that bend in the mast? Even with the sail down, I’d know her.”',
        'Na margem, o peixeiro desenha um navio minúsculo. “Viu a curva do mastro? Mesmo de vela arriada, eu reconhecia esse navio.”'),
    thumb: t('Irene runs her scarred thumb over the paper. “Leave the bottom clear. My sister always drew the water there.”',
        'Irene passa o polegar marcado pela página. “Deixe livre a parte de baixo. Minha irmã sempre desenhava a água ali.”'),
    thread: t('Leon left a line along the bottom of the page, from a loaf to a ship. To mark his fee he drew a coin as big as the sun.',
        'Leão deixou um traço no pé da página, de um pão até um navio. Para marcar o pagamento, desenhou uma moeda do tamanho do sol.')
};

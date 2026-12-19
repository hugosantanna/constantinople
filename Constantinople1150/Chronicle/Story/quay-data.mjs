// The Crooked Mast is an optional sequel. Each lead belongs to one of the
// existing endings. Nothing here changes the first two chapters' flags.
const t = (en, pt) => ({ en, pt });

export const chapter = {
    title: t('The Crooked Mast', 'O mastro torto'),
    section: t('A word from the quay', 'Um recado do cais'),
    signal: t('Listen under the Milion about the clerk and his list.',
        'Ouça o que dizem no Milion sobre o escrivão e a lista.'),
    paper: t('Read the marks with the stranger under the Milion.',
        'Interprete as marcas com o viajante no Milion.'),
    trail: t('Keep the clerk in sight. Stay 8–14 m behind. Listen at the cloth stalls.',
        'Fique de olho no escrivão, de 8 a 14 m atrás dele. Escute junto às bancas de tecido.'),
    retry: t('Return to the Milion for another chance, or take what you know back.',
        'Volte ao Milion para tentar de novo ou leve o que já sabe a quem pediu ajuda.'),
    caught: t('He looks you in the eye. “Shall I put your door down too?”',
        'Ele olha bem nos seus olhos. “Anoto a sua porta também?”'),
    lost: t('You catch the last sound of his sandals. At the next turning the lane is empty.',
        'Você ainda ouve o bater das sandálias. Na próxima esquina, a travessa está vazia.'),
    interrupted: t('The clerk has left. Ask about the next errand under the Milion.',
        'O escrivão já foi. Pergunte no Milion quando ele sai de novo.'),
    heard: t('At the cloth stall the clerk calls to the buyer. “Six doors, sir. Half pay will do for the one who coughs.”',
        'Na banca de tecidos, o escrivão chama o comprador. “Seis portas, senhor. Para a que vive tossindo, meia paga basta.”'),
    read: t('Six spindles. The figure for the sick woman is cut in half. The clerk is putting a price on the work of each hand.',
        'Seis fusos. A quantia da doente cai pela metade. O escrivão está dando um preço ao trabalho de cada uma.'),
    noticed: t('The clerk remembers your face.', 'O escrivão se lembra do seu rosto.'),
    empty: t('You need one coin.', 'Você precisa de uma moeda.'),
    busy: t('Finish the bout first.', 'Termine o duelo primeiro.'),
    stale: t('That opportunity has passed.', 'Essa oportunidade já passou.'),
    full: t('There is no room for the reward.', 'Não há espaço para a recompensa.'),
    clerk: t('The clerk', 'O escrivão')
};

export const cues = {
    cross: t('Let him cross to the well.', 'Deixe que ele atravesse até o poço.'),
    walk: t('Watch his shoulders.', 'Fique de olho nos ombros dele.'),
    warn: t('He’s about to look back.', 'Ele vai olhar para trás.'),
    turn: t('Keep back or take cover.', 'Mantenha distância ou se esconda.'),
    cover: t('Around the corner. Listen.', 'Ele virou a esquina. Escute.'),
    close: t('He can see you. Step back.', 'Ele está te vendo. Recue.'),
    far: t('You’re losing him. Close the gap.', 'Ele está escapando. Aproxime-se.'),
    stall: t('Get within earshot of the stall.', 'Chegue mais perto para ouvir a conversa.')
};

export const meeting = {
    signal: t('He says “at the skala.” That could mean half the waterfront. Let him pass the well. Follow him to see who takes the list, or read my copy.',
        'Ele diz “na skala”. Pode ser qualquer canto do cais. Deixe que passe pelo poço. Siga o homem para ver quem recebe a lista ou leia minha cópia.'),
    again: t('He takes that list out every round. Wait for him here, or come closer. I copied a few marks while he counted the doors.',
        'Ele leva a lista toda vez que sai. Espere aqui ou chegue mais perto. Copiei umas marcas enquanto ele contava as portas.'),
    absent: t('The clerk has gone. I copied his marks. Want to see what a place at the skala, the landing, costs these days?',
        'O escrivão foi embora. Copiei as marcas dele. Quer ver quanto anda custando um lugar na skala, lá no cais?'),
    paper: t('A spindle beside each door. Five whole coins. Half a coin beside “the one who coughs”. What is the clerk pricing?',
        'Um fuso junto a cada porta. Cinco moedas inteiras. Meia moeda ao lado de “a que vive tossindo”. O que o escrivão está avaliando?'),
    hint: t('One ship. One landing. Six different hands, each with a spindle. Whose price changes when a woman falls ill?',
        'Um navio. Um cais. Seis pares de mãos, cada qual com seu fuso. Que preço muda quando uma mulher adoece?'),
    investigate: t('I’ll ask at the Milion.', 'Vou perguntar no Milion.'),
    decide: t('Let’s settle this here.', 'Vamos resolver isso aqui mesmo.'),
    shadow: t('Follow the clerk on foot · about a minute', 'Seguir o escrivão a pé · cerca de um minuto'),
    repeat: t('Wait for his next round and try again.', 'Esperar a próxima saída e tentar de novo.'),
    copy: t('Read the copy together.', 'Ler a cópia juntos.'),
    back: t('Take what I know back.', 'Voltar com o que já sei.'),
    berth: t('A berth on the ship.', 'Uma vaga no navio.'),
    wage: t('The pay of a sick worker.', 'O pagamento de uma trabalhadora doente.'),
    letter: t('The cost of carrying a letter.', 'O preço de levar uma carta.')
};

// "work" and "reply" are commitments for later stories. The crossing and
// Thekla's whereabouts remain uncertain in every branch.
export const leads = {
    witness: {
        speaker: 'anna', gesture: 'point',
        objective: t('Ask Anna about the ship drawn in flour.', 'Pergunte a Ana sobre o navio desenhado na farinha.'),
        opening: t('The fish seller drew that bend in the mast. Now a clerk wants the doors of six women waiting for news. Says he can get them a place at the landing.',
            'O peixeiro desenhou a curva do mastro. Agora um escrivão quer saber onde moram seis mulheres à espera de notícias. Diz que arranja lugar no cais.'),
        variant: ['promise', t('Irene keeps her curtain shut. You gave the street two names. The clerk wants six doors now, one for each woman waiting for word from the ship.',
            'Irene mantém a cortina fechada. Você deu dois nomes à rua. Agora o escrivão quer seis portas, uma por mulher à espera de notícias do navio.')],
        return: t('Take the news to Anna at the bakery.', 'Leve a notícia para Ana na padaria.'),
        decision: t('The fish seller knows the ship. His basket can carry a word. My book has room for a new hand. What do we offer Zoe?',
            'O peixeiro conhece o navio. Pode levar um recado. No meu livro cabe mais um nome. O que a gente oferece a Zoé?'),
        choices: [
            {
                id: 'oven', text: t('Offer Zoe work here once she’s well.', 'Oferecer trabalho a Zoé quando ela melhorar.'),
                work: 'oven', reply: 'held',
                close: t('She’ll count loaves her first day back. Nobody has to lift a basket to tell me I’ve got my sums wrong.',
                    'No primeiro dia, ela conta pães. Não precisa levantar uma cesta para me dizer que errei a conta.'),
                result: t('Anna writes Zoe’s name in her own book. The first day back, she’ll count loaves. The fish seller folds the sketch away.',
                    'Ana escreve o nome de Zoé no próprio livro. Quando voltar, ela vai contar pães. O peixeiro guarda o desenho.'),
                echo: t('Zoe asked if she could bring her own counting board. I said she’d better.',
                    'Zoé perguntou se podia trazer o tabuleiro de contas dela. Eu disse que era até bom.')
            },
            {
                id: 'basket', cost: 1,
                text: t('Hire the fish seller to carry a word · 1 coin', 'Pagar ao peixeiro para levar um recado · 1 moeda'),
                work: 'uncertain', reply: 'fish_seller',
                close: t('Thirteen. Tell him that one word. A whole basket of fish, and all I want back is an answer.',
                    'Treze. Basta essa palavra. Uma cesta cheia de peixe, e tudo que eu quero de volta é uma resposta.'),
                result: t('He pockets your coin and repeats one word, “thirteen.” He knows the bent mast. He has no need of anyone’s door.',
                    'Ele guarda sua moeda e repete uma palavra, “treze”. Conhece o mastro torto. Não precisa saber onde ninguém mora.'),
                echo: t('The buyer still asks when Zoe will be back. I wish I knew.', 'O comprador ainda pergunta quando Zoé volta. Quem me dera saber.')
            },
            {
                id: 'call', proof: true,
                text: t('Have the fish seller call out the old rate.', 'Pedir ao peixeiro que anuncie o preço de antes.'),
                work: 'one_day_rate', reply: 'public',
                close: t('He can make a mullet sound worth a fortune. Let’s hear what he can do for a day’s work.',
                    'Ele faz uma tainha valer uma fortuna só no grito. Vamos ver o que consegue por um dia de trabalho.'),
                result: t('He calls the old rate as if selling mullet. Six women answer. The buyer pays it today and takes tomorrow’s order elsewhere.',
                    'Ele grita o preço de antes como se vendesse tainha. Seis mulheres respondem. O comprador paga hoje e leva a encomenda de amanhã para outra oficina.'),
                echo: t('All morning people have been asking the price of a spindle of fish.',
                    'A manhã toda tem gente perguntando quanto custa um fuso de peixe.')
            }
        ]
    },
    thumb: {
        speaker: 'irene', gesture: 'inspect',
        objective: t('Ask Irene who offered her a place on the quay.', 'Pergunte a Irene quem lhe ofereceu lugar no cais.'),
        opening: t('The wax goes with me. A clerk offers a place by the ship with the bent mast if I say where six women work and sleep. Why six?',
            'A cera vai comigo. Um escrivão oferece lugar junto ao navio de mastro torto se eu disser onde seis mulheres trabalham e dormem. Por que seis?'),
        return: t('Find Irene before she leaves the yard.', 'Procure Irene antes que ela saia do pátio.'),
        decision: t('If I leave now, I lose half a day’s work. If I wait, a ship could sail. I’ll carry the wax myself. What can you do here?',
            'Se eu sair agora, perco meio dia de trabalho. Se esperar, talvez o navio zarpe. A cera eu mesma levo. O que você pode fazer por aqui?'),
        choices: [
            {
                id: 'shut', text: t('Keep watch while she closes the workshop.', 'Ficar de guarda enquanto ela fecha a oficina.'),
                work: 'half_day_lost', reply: 'irene',
                close: t('I’ll lock it myself. If anyone asks, say they came too late. As for tomorrow, you know nothing.',
                    'Eu mesma tranco a porta. Se perguntarem, diga que chegaram tarde. De amanhã você não sabe de nada.'),
                result: t('She bars the door and goes with the tablet under her arm. A day’s cloth will take a day and a half. The women keep their addresses.',
                    'Ela tranca a porta e sai com a tabuinha debaixo do braço. O tecido de um dia vai levar um dia e meio. As mulheres guardam seus endereços.'),
                echo: t('Strange to hear that room go quiet. I could hear the water in the well.',
                    'Que coisa, ouvir aquela sala em silêncio. Dava até para ouvir a água do poço.')
            },
            {
                id: 'relief', cost: 1,
                text: t('Pay a weaver to cover her place · 1 coin', 'Pagar a uma tecelã para cobrir a ausência · 1 moeda'),
                work: 'relief_paid', reply: 'irene',
                close: t('Give her the coin. The shuttle catches at the far end. She knows. She taught me how to free it.',
                    'Dê a moeda a ela. A lançadeira prende lá na ponta do tear. Ela sabe. Foi ela que me ensinou a soltar.'),
                result: t('A neighbour takes the coin and settles at the loom. Irene leaves for the water. The shuttle misses a beat, just one.',
                    'Uma vizinha pega a moeda e se senta ao tear. Irene parte para o cais. A lançadeira perde uma batida, uma só.'),
                echo: t('I know the row where she took over. The edge is straighter there.',
                    'Sei em que carreira ela assumiu o tear. Ali a borda fica mais reta.')
            },
            {
                id: 'seal', proof: true,
                text: t('Show Irene how the clerk values a hand.', 'Contar a Irene quanto vale uma mão para o escrivão.'),
                work: 'joint_terms', reply: 'private',
                close: t('Move your elbow a little. I need room to show the others how much he takes off our pay for a cough.',
                    'Afaste um pouco o cotovelo. Preciso de espaço para mostrar às outras quanto ele desconta da nossa paga por uma tosse.'),
                result: t('Irene calls the others. They agree one price for their work. She takes it to the buyer on her tongue, the tablet tucked under her arm.',
                    'Irene reúne as outras. Combinam um só preço pelo trabalho. Ela o leva ao comprador na ponta da língua, com a tabuinha debaixo do braço.'),
                echo: t('They asked who named the price. I brought six stools to the table.',
                    'Perguntaram quem tinha dado o preço. Puxei seis bancos para a mesa.')
            }
        ]
    },
    thread: {
        speaker: 'leon', gesture: 'talk',
        objective: t('Ask Leon about his return from the quay.', 'Pergunte a Leão sobre a volta do cais.'),
        opening: t('The answer went to the water. They say the mast bends like my knee. Now a clerk wants me to fetch six addresses. Who’s paying him?',
            'A resposta foi para o cais. Dizem que o mastro é torto feito o meu joelho. Agora um escrivão quer que eu busque seis endereços. Quem paga a ele?'),
        variant: ['tested', t('Five short stitches and that great leap. You saw her face. Now a clerk wants the doors of six women in exchange for the next thread.',
            'Cinco pontos curtos e aquele salto. Você viu a cara dela. Agora um escrivão quer saber onde moram seis mulheres em troca do próximo fio.')],
        return: t('Meet Leon at the exchange before he takes another hire.',
            'Fale com Leão no mercado antes que ele aceite outro serviço.'),
        decision: t('You and I settled my first trip fairly. A second trip needs a second bargain. Who gets to hire these feet?',
            'Nós dois acertamos um preço justo na primeira viagem. Outra viagem, outro acordo. Quem vai alugar estes pés?'),
        choices: [
            {
                id: 'rest', text: t('One hire was enough. Let the next boat wait.', 'Um serviço basta. O próximo barco que espere.'),
                work: 'porter_free', reply: 'held',
                close: t('The clerk can carry his own list. I’ll sit here and see how long it takes that pigeon to come back for the crumb.',
                    'O escrivão que carregue a lista. Vou sentar aqui e ver quanto tempo o pombo leva para voltar atrás daquela migalha.'),
                result: t('Leon keeps his first fee and turns the clerk away. No one carries the doors. The next sign from the ship must wait.',
                    'Leão fica com a primeira paga e dispensa o escrivão. Ninguém leva os endereços. O próximo sinal do navio vai ter de esperar.'),
                echo: t('I put my feet up. I’d forgotten how good I was at that.',
                    'Estiquei as pernas. Tinha esquecido como eu era bom nisso.')
            },
            {
                id: 'mast', cost: 1,
                text: t('Hire Leon to identify the ship · 1 coin', 'Pagar a Leão para identificar o navio · 1 moeda'),
                work: 'porter_paid', reply: 'ship_confirmed',
                close: t('Find me a bit of charcoal. I’ll show you what I saw above the sail. Don’t ask me what went on below it.',
                    'Me arranje um pouco de carvão. Vou mostrar o que vi acima da vela. Não me pergunte o que aconteceu lá embaixo.'),
                result: t('Leon earns a second coin. He sketches a bent mast bound in three places. He’ll swear to the ship. Ask about the crew and he shrugs.',
                    'Leão ganha outra moeda. Traz o desenho de um mastro torto preso em três lugares. Jura que é o navio. Sobre a tripulação, dá de ombros.'),
                echo: t('Three lashings. That mast has had a worse year than my knees.',
                    'Três amarras. Aquele mastro teve um ano pior que os meus joelhos.')
            },
            {
                id: 'round', proof: true,
                text: t('Give him the terms. Let him name his own fee.', 'Contar o que você sabe. Ele decide quanto cobrar.'),
                work: 'porters_warned', reply: 'warning',
                close: t('I’ll name my fee. Listen to the man behind me when the clerk asks him. We’ve been practising.',
                    'Eu digo o meu preço. Quando o escrivão perguntar ao homem atrás de mim, preste atenção. A gente ensaiou.'),
                result: t('Leon names a price the clerk refuses. The next porter asks twice as much. By sundown six doors have heard the warning.',
                    'Leão pede um preço que o escrivão recusa. O próximo carregador cobra o dobro. Ao pôr do sol, o aviso já chegou a seis portas.'),
                echo: t('He tried to hire the man behind me. That man was my brother.',
                    'Ele tentou contratar o homem atrás de mim. Era meu irmão.')
            }
        ]
    }
};

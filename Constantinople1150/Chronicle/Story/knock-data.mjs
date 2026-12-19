import { dispatches, neighbours, t } from './knock-letters.mjs';

export const copy = {
    title: t('The Third Knock', 'A terceira batida'),
    leave: t('The thread can wait here. I’ll leave the door on the latch.',
        'O fio pode esperar aqui. Vou deixar a porta encostada.'),
    busy: t('Finish the bout first.', 'Termine o duelo primeiro.'),
    full: t('There’s no room for this payment.', 'Não há espaço para esta paga.'),
    stale: t('The letter has changed hands. Ask again.', 'A carta mudou de mãos. Pergunte de novo.')
};

export const signs = {
    cords: t('Maria knows the two cords. She can carry a few words.', 'Maria conhece os dois cordões. Pode levar um recado.'),
    hired: t('Petros passes with the messenger now. He can take a word.', 'Pedro agora passa com a mensageira. Pode levar um recado.'),
    name: t('Maria lost the washhouse round. She will carry no more letters.', 'Maria perdeu a rota das lavadeiras. Não vai mais levar cartas.'),
    escort: t('Petros remembers what you paid him for the walk.', 'Pedro se lembra de quanto você pagou pela caminhada.'),
    knots: t('Leon is up the steps again with oil. Ask him for a hand.', 'Leão subiu a escada de novo com azeite. Peça ajuda a ele.'),
    oven: t('At dusk, Maria collects at the oven. A word can go with her.', 'Ao anoitecer, Maria passa na padaria. Pode levar um recado.'),
    pail: t('The water carrier knows Maria. She’ll pass a word to her.', 'A mulher que traz água conhece Maria. Vai passar o recado a ela.')
};

const freePorter = t('Maria lost the round. Leon has time since you let him rest.', 'Maria perdeu a rota. Leão tem tempo desde que você o deixou descansar.');
const helper = {
    maria: t('Let Maria tell the others. One decoy.', 'Maria avisa o outro lado. Uma isca.'),
    leon: t('Let Leon tell the others. One decoy.', 'Leão avisa o outro lado. Uma isca.'),
    petros: t('Let Petros tell the others. One decoy.', 'Pedro avisa o outro lado. Uma isca.')
};
const reactions = {
    clean: t('No watcher followed the letter here.', 'Nenhum vigia seguiu a carta até aqui.'),
    crowd: t('The footsteps behind you faded away. The tie is still fast.', 'Os passos às suas costas sumiram. O nó continua firme.'),
    guard: t('A hand brushed the knot. The letter is intact.', 'Uma mão roçou o nó. A carta continua intacta.'),
    public: t('The reader takes the courier’s fee. The courtyard will hear.', 'O leitor fica com a paga do mensageiro. O pátio vai ouvir.')
};
const directs = {
    milion: t('Ask the traveller for his reply under the Milion.', 'Peça a resposta do viajante no Milion.'),
    well: t('Call up to Zoe for her reply.', 'Chame Zoé na varanda para ouvir a resposta.'),
    irene: t('Choose what the reader can say in the yard.', 'Escolha o que o leitor pode dizer no pátio.')
};
const cues = {
    offer: t('A piece of blue cloth on Irene’s sill. Speak to her in the yard.', 'Um pedaço de pano azul na janela de Irene. Fale com ela no pátio.'),
    next: t('A reply has come. Return to Irene in the yard.', 'Chegou uma resposta. Volte a falar com Irene no pátio.'),
    plan: t('At Irene’s, choose what to carry past the watchers.', 'Com Irene, escolha o que levar ao passar pelos vigias.'),
    courier: {
        well: t('Reach Zoe at the well with the tied letter.', 'Chegue até Zoé no poço com a carta amarrada.'),
        milion: t('Reach the traveller at the Milion with the tied letter.', 'Chegue até o viajante no Milion com a carta amarrada.')
    },
    retry: t('Go back to Irene. Decide whether to try again.', 'Volte a Irene. Decida se vale tentar de novo.'),
    lost: t('You tore up the note before they could read it. Irene kept the words.', 'Você rasgou o bilhete antes que o lessem. Irene sabe o que estava escrito.'),
    withdraw: t('You turned back with the letter in your hand.', 'Você voltou com a carta na mão.'),
    interrupted: t('The walk was interrupted. Choose again at Irene’s.', 'A travessia foi interrompida. Escolha de novo com Irene.'),
    two: t('Bring both sides into the first two letters. Keep a thread private at least once.',
        'Inclua os dois lados nas duas primeiras cartas. Guarde o segredo do fio pelo menos uma vez.'),
    kin: t('The traveller knows. Let Zoe hear the next word.', 'O viajante já sabe. Faça o próximo recado chegar a Zoé.'),
    workers: t('Zoe knows. Send word to the traveller now.', 'Zoé já sabe. Agora avise o viajante.'),
    tellZoe: t('Give Zoe a private reply to keep.', 'Entregue a Zoé uma resposta em segredo.'),
    tellKin: t('Give the traveller a private reply to keep.', 'Entregue ao viajante uma resposta em segredo.'),
    thread: t('Both sides know. Keep one reply between two people.', 'Os dois lados já sabem. Guarde uma resposta entre duas pessoas.'),
    together: t('A private word and two witnesses. Together they can answer the knock.', 'Um segredo e duas testemunhas. Juntos podem responder à batida.'),
    last: t('There is time for a single answer. Decide who gets it.', 'Só há tempo para uma resposta. Decida quem vai receber.'),
    side: t('The neighbours still write to Irene. Extra rounds are unpaid.', 'Os vizinhos ainda escrevem a Irene. As entregas extras não rendem paga.')
};
const labels = {
    kin: t('Ask the traveller at the Milion about your sister.', 'Perguntar ao viajante no Milion pela sua irmã.'),
    workers: t('Take it to Zoe and the women by the well.', 'Levar a Zoé e às mulheres perto do poço.'),
    public: t('Have it read in the yard. No run or fee.', 'Pedir uma leitura no pátio. Sem corrida nem paga.'),
    read: t('Read the letter to me.', 'Leia a carta para mim.'),
    last: t('Read me the last reply.', 'Leia para mim a última resposta.'),
    decoy: t('Carry two decoys. Draw them off.', 'Levar duas iscas. Desviar a atenção deles.'),
    plain: t('Just the letter. More time to slip away.', 'Só a carta. Mais tempo para escapar.'),
    back: t('Choose another way.', 'Escolher outro caminho.'),
    retry: t('Try the same street again.', 'Tentar a mesma rua de novo.'),
    round: t('Carry a neighbour’s letter. No fee.', 'Levar uma carta da vizinhança. Sem paga.'),
    leave: t('Leave the thread here.', 'Deixar o fio aqui.'),
    enough: t('Set this errand aside.', 'Deixar esse serviço para depois.'),
    ship: t('Find the traveller at the Milion.', 'Procurar o viajante no Milion.'),
    well: t('Ask Zoe at the well.', 'Perguntar a Zoé no poço.')
};

function heading(round, previous) {
    if (round === 1) return dispatches[0].opening;
    if (round === 2) {
        if (previous.result === 'public') return t('Everyone heard us asking. Eudokia left a note. He’s offered her work if she gives up six doors. Can you get her an answer?',
            'Todo mundo nos ouviu. Eudócia deixou um recado. Ele oferece trabalho se ela der seis endereços. Pode levar uma resposta a ela?');
        if (previous.decision === 'keep') return t('Eudokia knew the seam. Now our buyer offers her a place at a loom for six addresses. One of them is mine.',
            'Eudócia conhecia a costura. Agora o comprador oferece um lugar no tear por seis endereços. Um deles é o meu.');
        return t('People remember Eudokia. So does the buyer. He wants six doors before he’ll give her work. One of them is Zoe’s.',
            'O pessoal se lembra de Eudócia. O comprador também. Pede seis endereços para dar trabalho a ela. Um deles é o de Zoé.');
    }
    if (round === 3) return previous.decision === 'keep' ?
        t('She had time to write again. Thekla used to knock twice. Eudokia asks who knocked a third time. It was me. Inside, before I lifted the latch.',
            'Ela teve tempo de escrever de novo. Tecla batia duas vezes. Eudócia pergunta quem dava a terceira batida. Era eu. De dentro, antes de abrir.') :
        t('Eudokia wrote one thing for me alone. “Who gave the third knock?” Me. Thekla knocked twice. I answered once before I let her in.',
            'Eudócia escreveu uma coisa só para mim. “Quem dava a terceira batida?” Eu. Tecla batia duas vezes. Eu respondia uma antes de abrir.');
    return neighbours[round - 4].opening;
}

function clue(proof, round) {
    if (round > 3) return cues.side;
    if (proof.together) return cues.together;
    if (round === 3) return cues.last;
    if (proof.workers && proof.kin) return cues.thread;
    if (proof.kin) return proof.thread ? cues.kin : cues.tellZoe;
    if (proof.workers) return proof.thread ? cues.workers : cues.tellKin;
    return cues.two;
}

function material(round, to) {
    if (round <= 3) return dispatches[round - 1][to];
    return neighbours[round - 4];
}

export function record(row, round, link) {
    const title = (dispatches[round - 1] ?? neighbours[round - 4]).title;
    const answer = material(round, row.to)[row.decision];
    return { ...row, ...answer, round, title, helper: row.plan === 'relay' ? link.helper : null };
}

function sideReply(to) {
    return to === 'well' ?
        t('I read it to the women. We have two answers and one piece of thread left. Which shall we tie up?',
          'Li para as mulheres. Temos duas respostas e só um pedaço de fio. Qual delas vamos amarrar?') :
        t('You’d be surprised how much a man hears standing here. I’ve got two answers for you.',
          'Você se espantaria com o que um homem ouve aqui parado. Tenho duas respostas para você.');
}

export function script({ state, link, interrupted, round, history, proof }) {
    const { phase, to, result } = state;
    const previous = history.at(-1);
    const repeat = round > 3;
    const current = dispatches[round - 1] ?? neighbours[round - 4];
    const notice = clue(proof, round);
    const sign = link.id === 'name' && link.helper ? freePorter : link.sign;
    const page = { section: current.title, objective: repeat ? cues.side : round === 1 ? cues.offer : cues.next,
        noticed: notice, letter: current.letter, evidence: previous?.letter ?? current.letter };
    const send = repeat ? { kin: labels.ship, workers: labels.well } :
        { kin: round === 1 ? labels.kin : labels.ship, workers: labels.workers };
    const paper = { gesture: 'show_letter', prop: 'letter' };
    switch (phase) {
        case 'offer':
            return { ...page, ...paper, text: heading(round, previous),
                answers: repeat ? { ...send, enough: labels.enough } : { ...send, public: labels.public, read: labels.read } };
        case 'read': case 'last':
            return { ...page, ...paper, text: phase === 'read' ? current.letter : previous.letter,
                answers: { ...send, ...(phase === 'last' ? { read: labels.read } : previous ? { last: labels.last } : {}), back: labels.back } };
        case 'plan': {
            const text = interrupted ? t('The letter is still here. The buyer’s three lookouts are back on the street. How do you want to carry it?',
                'A carta ainda está aqui. Os três vigias do comprador voltaram à rua. Como quer levá-la?') :
                link.helper ? t('The buyer has three lookouts watching for our letters. Take a false packet or two. A friend can pass a word to the other side.',
                    'O comprador tem três vigias de olho nas cartas. Leve um ou dois embrulhos falsos. Alguém pode avisar o outro lado.') :
                    t('The three watchers work for the buyer. Maria lost her round. You’ll have to go alone. Want some scraps tied up like letters?',
                    'Os três vigias são do comprador. Maria perdeu a rota. Você vai ter que ir sem ajuda. Quer uns retalhos amarrados como cartas?');
            return { ...page, text, gesture: 'point', objective: cues.plan, evidence: sign, noticed: interrupted ? cues.interrupted : notice,
                answers: { decoy: labels.decoy, ...(link.helper ? { relay: helper[link.helper] } : {}), plain: labels.plain, back: labels.back } };
        }
        case 'courier':
            return { ...page, objective: cues.courier[to], evidence: current.letter, noticed: null };
        case 'reply': {
            const scene = material(round, to);
            const prop = to === 'irene' ? {} : paper;
            let text = scene.text ?? sideReply(to);
            if (proof.together && scene.knock) text = to === 'milion' ?
                t('I can sail or fetch Eudokia. Unless Zoe can make room for her while I take both marks. That would cost them all a day’s pay.',
                  'Posso embarcar ou buscar Eudócia. Se Zoé abrir espaço para ela, levo as duas marcas. Vai custar um dia de paga a todas.') :
                t('We could share my mornings or divide the work seven ways. Or give a day’s pay so both marks can sail and she can stay.',
                  'Podemos dividir minhas manhãs ou repartir o serviço em sete. Ou ceder um dia de paga para mandar as duas marcas e acolher Eudócia.');
            return { ...page, ...prop, objective: directs[to], evidence: reactions[result], text,
                answers: { keep: scene.keep.choice, share: scene.share.choice, ...(scene.knock ? { knock: scene.knock.choice } : {}) } };
        }
        case 'retry': {
            const text = result === 'lost' ?
                t('Good. Let them try to read those shreds. Say it back to me and I’ll have it written again.',
                  'Ótimo. Quero ver se conseguem ler os picotes. Repita o recado para mim que mando escrever outra vez.') :
                t('Still tied. It’s safer in here. If you go out again, try waiting till they turn.',
                  'Ainda amarrada. Aqui dentro é mais seguro. Se sair outra vez, tente esperar até eles se virarem.');
            return { ...page, text, gesture: 'inspect', objective: cues.retry, evidence: cues[result],
                answers: { retry: labels.retry, ...(repeat ? { enough: labels.enough } : { public: labels.public }), back: labels.back } };
        }
        case 'done':
            return { ...page, ...paper, objective: history[2].text, evidence: previous.letter, noticed: cues.side,
                letter: previous.letter, text: previous.letter, answers: { round: labels.round, leave: labels.leave } };
    }
}

// Close a speaker's work here without taking over trade or the porter’s lessons.
const echoes = {
    wake: t('I stood at the top of the steps till the sail went out of sight.', 'Fiquei no alto da escada até a vela sumir.'),
    supper: t('The bowl’s still there. I wash it with the others.', 'A tigela continua lá. Lavo junto com as outras.'),
    mornings: t('She keeps leaving the warm side of the stool for me.', 'Ela sempre me deixa o lado quente do banco.'),
    seven: t('We take it in turns to stand. Today it’s my turn.', 'A gente se reveza para ficar de pé. Hoje é minha vez.'),
    threshold: t('Quiet, now. They’re talking.', 'Silêncio. Elas estão conversando.'),
    chorus: t('I can’t shut a window now without getting an answer.', 'Não consigo mais fechar uma janela sem ouvir uma resposta.'),
    third: t('There’s a stool for her by the window. It cost us a day. Look how straight the edge comes out.',
        'Tem um banco para ela à janela. Custou um dia de trabalho. Olhe como a borda sai reta.')
};

export function speakAgain(row, speaker) {
    const id = dispatches[2][row.to][row.decision].id;
    if (speaker === 'well') return echoes[id];
    if (speaker !== 'milion') return null;
    return ['wake', 'third'].includes(id) ?
        t('I can tell you which boat took it. I don’t know who will open it.', 'Sei qual barco levou a carta. Não sei quem vai abrir.') :
        t('Another ship will come. It always does. No one knows who will be on it.', 'Vai chegar outro navio. Sempre chega. Ninguém sabe quem virá nele.');
}

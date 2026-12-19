// The neighbours can see the finished repair in use and the sample on the roller.
// The player can change that sample later. A visit remembers what was shown.
import { scenes as bands } from './loom-story.mjs';

const t = (en, pt) => ({ en, pt });
const marks = (match, sign) => ({ match, sign });
const favour = (id, text, close, journal, gesture = 'talk', prop = null) =>
    ({ id, text, close, journal, gesture, prop });

export const householdTitle = t('The Last Lamp', 'A última lamparina');

// Ground positions belong to the campaign. Keep the gallery conversation
// on the existing high lens even though the speaker ID is the street stop.
export const householdBlocking = {
    irene: { actor: 'irene', shot: 'yard', focus: 'hands', gesture: 'inspect' },
    well: { actor: 'zoe', shot: 'gallery', focus: 'rail', gesture: 'point' },
    anna: { actor: 'anna', shot: 'door', focus: 'hands', gesture: 'interact' },
    leon: { actor: 'leon', shot: 'street', focus: 'listener', gesture: 'talk' }
};

export const householdScenes = {
    wake: {
        title: t('A watch at the gate', 'Uma vigília no portão'),
        neighbour: 'leon',
        invite: marks(
            t('Leon thinks I’ll rub my wrist raw. Can I show him the mend by the loom? He needn’t know what I wait for.',
              'Leão acha que vou esfolar o pulso. Posso mostrar o conserto a ele junto ao tear? Não precisa saber o que estou esperando.'),
            t('Leon saw the red at my wrist. He asked if I was hurt. Shall I take him to the loom and show him what it means?',
              'Leão viu o vermelho no meu pulso e perguntou se eu tinha me ferido. Levo Leão até o tear para explicar?')),
        band: marks(
            t('She asked me to find the join. I couldn’t. She looked up at every footstep. I’ve a little time before the next load.',
              'Ela me pediu para achar a emenda. Não achei. A cada passo na rua, ela erguia a cabeça. Tenho um tempo até a próxima carga.'),
            t('One red thread on the roller, one around her wrist. I could see her hand shake. I know those gates as well as anyone.',
              'Um fio vermelho no rolo, outro em volta do pulso dela. Vi a mão dela tremer. Conheço bem aqueles portões.')),
        draft: marks(
            t('She said the pattern was yours. Never could see where you’d mended her band. I did see how long she stood at the gate.',
              'Ela disse que o desenho é seu. Não vi onde você consertou a fita dela. Mas vi quanto tempo ela ficou de pé no portão.'),
            t('A sailor stopped to look at your work. She held up the red band. He’d never seen her before. May I take a turn?',
              'Um marinheiro parou para ver seu trabalho. Irene levantou a fita vermelha. Ele nem conhecia Irene. Posso ficar de vigia?')),
        favours: [
            favour('watch', t('Take the first watch for her.', 'Fazer o primeiro turno por ela.'),
                t('I’ll send her home to sleep. If anybody asks for her I know which door to knock on.',
                  'Vou mandar Irene dormir em casa. Se alguém procurar por ela, sei em que porta bater.'),
                t('Leon watches the gate while Irene sleeps.', 'Leão fica de vigia no portão enquanto Irene dorme.'), 'point'),
            favour('seat', t('Sit beside her.', 'Ficar ao lado dela.'),
                t('I’ll take two stools. She can tell me when to keep my mouth shut.',
                  'Vou levar dois bancos. Se eu falar demais, ela me manda calar a boca.'),
                t('Two stools stand inside the gate. Irene has company.', 'Há dois bancos do lado de dentro do portão. Irene tem companhia.'))
        ]
    },
    supper: {
        title: t('The middle of the loaf', 'O miolo do pão'),
        neighbour: 'anna',
        invite: marks(
            t('Anna lent us that third bowl. She’ll want to know how we got it to stand. Could I take her past the loom?',
              'Ana emprestou a terceira tigela. Vai querer saber como fizemos para ela parar de balançar. Passo com Ana pelo tear?'),
            t('Eudokia turns the red end out even when we’re alone. May I show Anna? She might even let us keep her bowl.',
              'Eudócia vira a ponta vermelha para fora até quando estamos a sós. Posso mostrar para Ana? Vai que ela deixa a tigela de vez com a gente.')),
        band: marks(
            t('I knew that strip from the roller. Had to lift the bowl to see it. They held out their hands together. I owe them some bread.',
              'Reconheci a fita do rolo. Tive que erguer a tigela para ver. As duas estenderam a mão ao mesmo tempo. Ainda devo um pão a elas.'),
            t('That last red thread gave the game away. I thought they’d ground the foot of my bowl flat! I’ll send bread with it next time.',
              'O último fio vermelho entregou tudo. Achei que tinham lixado o pé da minha tigela! Da próxima vez, mando pão junto.')),
        draft: marks(
            t('I saw your pattern. Irene asked where I’d put a strip of cloth. I said round a loaf. Never thought to look under the bowl.',
              'Vi seu desenho. Irene perguntou onde eu poria uma fita. Ao redor do pão, eu disse. Nem pensei em olhar embaixo da tigela.'),
            t('First your cloth, then supper. Eudokia tugged the red end. The stew slid my way. I saved it with a heel of bread.',
              'Vimos seu pano e fomos ceiar. Eudócia puxou a ponta vermelha. O caldo veio na minha direção. Salvei com uma ponta de pão.')),
        favours: [
            favour('round', t('One round loaf to share.', 'Um pão redondo para dividir.'),
                t('I’ll score it three ways. Let those two fight over the middle.',
                  'Faço três cortes na casca. Deixo as duas brigarem pelo miolo.'),
                t('Anna cuts three shares into one loaf.', 'Ana marca três porções na casca de um pão.'), 'show_loaf', 'loaf'),
            favour('heels', t('Three little loaves to give away.', 'Três pãezinhos para repartir.'),
                t('One for each pocket and a third for whoever turns up hungry. I know a few.',
                  'Um para cada bolso e o terceiro para quem chegar com fome. Conheço uma porção de gente.'),
                t('Anna sets a third loaf by the door for a hungry caller.', 'Ana deixa o terceiro pão junto à porta para quem chegar com fome.'), 'interact')
        ]
    },
    mornings: {
        title: t('Bread at the change', 'Pão na troca de turno'),
        neighbour: 'anna',
        invite: marks(
            t('Anna always misses one of us on the stairs. If I teach her to feel for the knot, she’ll know when to bring the bread.',
              'Ana nunca nos pega juntas na escada. Se eu ensinar a achar o nó pelo tato, ela vai saber quando trazer o pão.'),
            t('Anna can see the red line from the stairs. She thinks it means we need a loaf. Shall I tell her what it means by the loom?',
              'Ana vê a linha vermelha da escada. Acha que estamos pedindo pão. Explico para ela lá no tear?')),
        band: marks(
            t('I felt the knot. Both of them had a finger on it, holding on for one last word. My bread goes cold quicker than you’d think.',
              'Achei o nó. As duas com um dedo nele, só para dar tempo de dizer mais uma coisinha. Meu pão esfria mais depressa do que parece.'),
            t('That red line taught me when to bring the bread. I heard Zoe try to whistle on the stairs. She got a squeak out.',
              'A linha vermelha me ensinou a hora de levar o pão. Ouvi Zoé tentando assobiar na escada. Saiu um guincho.')),
        draft: marks(
            t('Over your cloth I heard two voices finish the same song. I’d never have guessed they change places by a knot I can barely feel.',
              'Diante do seu pano, ouvi duas vozes acabarem a mesma cantiga. E trocam de lugar por causa de um nozinho que mal dá para sentir.'),
            t('Eudokia was tracing your pattern in the air. Someone waved the red end. Both of them ran. When do those two eat?',
              'Eudócia traçava seu desenho no ar. Alguém acenou com a ponta vermelha. As duas saíram correndo. A que horas elas comem?')),
        favours: [
            favour('break', t('Call both women down together.', 'Chamar as duas para comer juntas.'),
                t('I’ll stand at the foot of the stairs till I hear two pairs of feet.',
                  'Fico no pé da escada até ouvir dois pares de pés.'),
                t('Anna waits for both women to stop for bread.', 'Ana espera as duas pararem para comer pão.'), 'point'),
            favour('warm', t('Keep half warm for the late shift.', 'Guardar metade quente para o outro turno.'),
                t('Here under the cloth, close to the oven. I used to do that for my mother.',
                  'Aqui debaixo do pano, perto do forno. Fazia isso para minha mãe.'),
                t('One half stays warm until Zoe can leave the loom.', 'Metade do pão fica quente até Zoé poder sair do tear.'), 'show_loaf', 'loaf')
        ]
    },
    seven: {
        title: t('Room on the bench', 'Lugar no banco'),
        neighbour: 'leon',
        invite: marks(
            t('Leon carries as much as any two of us. I’d like to see him feel for the strip under the table. Will you let me show him?',
              'Leão carrega o peso de duas de nós. Quero ver se ele acha a fita debaixo da mesa só com a mão. Posso mostrar para ele?'),
            t('The buyer took his stool home. Leon is still laughing about that red tip going round. Shall I show him how it works?',
              'O comprador levou o banco de volta para casa. Leão ainda ri da ponta vermelha passando de mão em mão. Mostro como funciona?')),
        band: marks(
            t('Same plain edge as the sample. Someone slipped it into my palm and there I was on my feet. They could use a long bench.',
              'A mesma borda clara da amostra. Alguém enfiou a fita na minha mão e lá estava eu de pé. Um banco comprido daria jeito.'),
            t('Every time that red tip passed over my head I ducked. They kept it up till I offered the long bench from the stalls.',
              'Cada vez que a ponta vermelha passava sobre a minha cabeça, eu me abaixava. Foram até eu oferecer o banco comprido das barracas.')),
        draft: marks(
            t('I went in to see your work. Came out with a pale tie in my hand and a promise to help them sit seven abreast.',
              'Entrei para ver seu trabalho. Saí com uma fita clara na mão e uma promessa de ajudar as sete a sentarem lado a lado.'),
            t('They lined up in front of your pattern and waved the red tip. That’s the width they need. My bench might just fit.',
              'Ficaram em fila diante do seu desenho e agitaram a ponta vermelha. É dessa largura que precisam. Acho que o meu banco cabe.')),
        favours: [
            favour('lend', t('Lend your bench for this order.', 'Emprestar o banco até o fim da encomenda.'),
                t('I’ll carry it up on my back. They can take the other end at the turn.',
                  'Subo com ele nas costas. Na curva elas pegam a outra ponta.'),
                t('Leon stands at the stalls until the order is done.', 'Leão trabalha de pé nas barracas até a encomenda ficar pronta.'), 'interact'),
            favour('brace', t('Join two stools with a plank.', 'Apoiar uma tábua em dois bancos.'),
                t('Two good lashings. I’ll sit in the middle myself before I let them near it.',
                  'Duas amarras firmes. Eu mesmo sento no meio antes de deixar que elas cheguem perto.'),
                t('A plank and two stools make three places. Leon tests the middle.', 'Uma tábua sobre dois bancos rende três lugares. Leão testa o do meio.'), 'inspect')
        ]
    },
    threshold: {
        title: t('A parcel at the door', 'Um embrulho à porta'),
        neighbour: 'leon',
        invite: marks(
            t('Leon came with torn sheets to mend. Stood outside so long I thought he was another caller. Can I show him the quiet latch?',
              'Leão trouxe uns lençóis para remendar. Esperou tanto lá fora que achei que fosse uma visita. Posso mostrar como o trinco ficou quieto?'),
            t('Leon has a bundle for Eudokia. He saw the red loop and asked who lives here. Can I take him past the loom first?',
              'Leão traz um embrulho para Eudócia. Viu a alça vermelha e quis saber quem mora aqui. Posso passar com ele pelo tear primeiro?')),
        band: marks(
            t('I tried a fold of that sample between my fingers. Soft as the latch. I could leave the bundle without waking a soul.',
              'Apertei uma dobra da amostra entre os dedos. Macia como o trinco. Posso deixar o embrulho sem acordar ninguém.'),
            t('Red on the sample, red at the door. Easy enough to find the place. How do I let her know she’s got a parcel?',
              'Vermelho na amostra, vermelho na porta. Foi fácil achar a casa. Como aviso que tem um embrulho para ela?')),
        draft: marks(
            t('I was telling a friend about your pattern. I never heard the door open. We need some way to tell Eudokia her linen’s here.',
              'Eu contava a um amigo como era seu desenho. Nem ouvi a porta abrir. Como a gente avisa Eudócia que o linho chegou?'),
            t('She showed me your work. Then at the door she took my hand off the red loop. “Ask first,” she said. Fair enough.',
              'Ela me mostrou seu trabalho. Depois tirou minha mão da alça vermelha da porta. “Pergunte primeiro”, disse. Justo.')),
        favours: [
            favour('voice', t('Call for her from the street.', 'Chamar por ela da rua.'),
                t('I’ll call once and watch for a hand at the window. I can wait till she comes down.',
                  'Chamo uma vez. Se ela acenar lá da janela, espero aqui até ela descer.'),
                t('Leon calls from the street. Eudokia chooses when to answer.', 'Leão chama da rua. Eudócia decide quando responder.'), 'point'),
            favour('sill', t('Leave the bundle on the sill.', 'Deixar o embrulho no peitoril.'),
                t('I’ll tuck an end under the shutter. They can pull it in when they please.',
                  'Vou passar uma ponta pela fresta. Elas puxam para dentro quando quiserem.'),
                t('A corner of linen slips under the shutter. The door stays closed.', 'Uma ponta de linho passa pela janela. A porta continua fechada.'), 'interact')
        ]
    },
    chorus: {
        title: t('The mule and the moon', 'A mula e a lua'),
        neighbour: 'anna',
        invite: marks(
            t('Anna has tried three times to finish her story about the mule. Shall I show her what keeps the shutter still now?',
              'Ana já tentou três vezes terminar a história da mula. Mostro para ela o que segura a janela agora?'),
            t('Anna has the other window tonight. She wants to tell her story between those red tails. Shall we let her see the loom first?',
              'Hoje a janela em frente é de Ana. Ela quer contar a história entre as duas pontas vermelhas. Deixamos que ela veja o tear primeiro?')),
        band: marks(
            t('One little strip like the one on the roller, and they let me finish. The mule drank the moon out of the well. Now they want it back.',
              'Uma fitinha igual à do rolo e me deixaram terminar. A mula bebeu a lua do poço. Agora querem a lua de volta.'),
            t('Both red tails kept time. My mule drank the moon out of the well. The neighbours all leaned out to see where it went.',
              'As duas pontas vermelhas marcavam o compasso. Minha mula bebeu a lua do poço. A vizinhança se debruçou para ver onde a lua foi parar.')),
        draft: marks(
            t('We saw your work and walked home. The shutter held. My mule drank the moon out of the well. How do I get it back?',
              'Voltamos em silêncio depois de ver seu pano. A janela nem se mexeu. Minha mula bebeu a lua do poço. Como faço para trazer a lua de volta?'),
            t('We left your cloth and sat under the red tails. The mule drank the moon out of the well. Now both sides of the street want another tale.',
              'Vimos seu pano e sentamos sob as pontas vermelhas. A mula bebeu a lua do poço. Agora os dois lados da rua querem outra história.')),
        favours: [
            favour('laugh', t('Make the mule laugh.', 'Fazer a mula rir.'),
                t('Ah! And when she opens her mouth, out rolls the moon, wet as a fish.',
                  'Ah! E quando ela abre a boca, lá vem a lua rolando, molhada como um peixe.'),
                t('In Anna’s next tale the mule laughs the moon back into the sky.', 'Na história seguinte de Ana, uma risada da mula devolve a lua ao céu.')),
            favour('pail', t('Send a bucket down at dusk.', 'Baixar um balde ao anoitecer.'),
                t('Of course. All those thirsty mules and a fresh moon every evening. That’ll keep us going for years.',
                  'Claro. Tanta mula com sede e uma lua fresquinha a cada anoitecer. Isso vai render história por anos.'),
                t('Every evening there is a moon in the well for another mule.', 'Todo anoitecer há no poço uma lua para outra mula.'), 'point')
        ]
    },
    third: {
        title: t('Feet off the floor', 'Pés no ar'),
        neighbour: 'leon',
        invite: marks(
            t('Eudokia ran a hand over the edge. Smooth. Then she sat down and her feet didn’t touch the floor. Can I show Leon what we’ve done?',
              'Eudócia passou a mão pela beirada. Lisa. Aí sentou e os pés não alcançaram o chão. Mostro a Leão o que a gente fez?'),
            t('She made us leave the red end out. Now I can see her heels swinging underneath. Can I ask Leon to come and have a look?',
              'Ela fez a gente deixar a ponta vermelha de fora. Agora vejo os calcanhares balançando ali embaixo. Posso chamar Leão para dar uma olhada?')),
        band: marks(
            t('I felt along the sample. No snag. Then I saw her at the window, trying to reach the floor with one toe. I’ve a spare board.',
              'Passei a mão na amostra. Nada de farpa. Aí vi Eudócia à janela tentando alcançar o chão com a ponta do pé. Tenho uma tábua sobrando.'),
            t('The red line showed me where to look. She’d hooked a foot round a stool leg. I could fit a board for her feet.',
              'A linha vermelha me mostrou onde olhar. Ela enroscou o pé na perna do banco. Posso pôr uma tábua de apoio.')),
        draft: marks(
            t('She spoke of your pattern all the way upstairs. Then she sat. A lovely smooth seat, and both feet in the air.',
              'Subiu a escada falando do seu desenho. Aí sentou. Um banco bem liso e os dois pés no ar.'),
            t('She traced your work with a finger. Back home she tugged the red end on her stool. “Can you make room for my feet as well?”',
              'Ela seguiu seu desenho com o dedo. Em casa puxou a ponta vermelha no banco. “Será que dá para arrumar lugar para os meus pés também?”')),
        favours: [
            favour('measure', t('Let her set the height.', 'Deixar que ela escolha a altura.'),
                t('She can tap my shoulder when I’ve got the board just right. Then I’ll tie it fast.',
                  'Ela toca no meu ombro quando eu acertar a altura da tábua. Aí amarro bem firme.'),
                t('Eudokia sets the height of her footrest. The lost day is still unpaid.', 'Eudócia escolhe a altura do apoio. O dia perdido continua sem paga.'), 'interact'),
            favour('share', t('Make a rest anyone can move.', 'Fazer um apoio que qualquer uma possa mover.'),
                t('Two low blocks and a short board. They can slide it from the window to the dimmest seat in the room.',
                  'Dois calços baixos e uma tábua curta. Dá para levar da janela até o banco mais escuro da sala.'),
                t('The footrest travels from stool to stool. Nobody recovers the day’s pay.', 'O apoio passa de banco em banco. Ninguém recupera a paga do dia.'), 'inspect')
        ]
    }
};

const copy = {
    irene: t('Ask Irene in the yard at dusk or night.', 'Procure Irene no pátio ao entardecer ou à noite.'),
    well: t('Call up to Zoe at the well at dusk or night.', 'Chame Zoé no poço ao entardecer ou à noite.'),
    anna: t('Find Anna at the bakery at dawn or by day.', 'Procure Ana na padaria ao amanhecer ou de dia.'),
    leon: t('Find Leon by the stalls at dawn or by day.', 'Procure Leão nas barracas ao amanhecer ou de dia.'),
    invite: t('Ask about the last lamp', 'Perguntar pela última lamparina'),
    morning: t('Ask what happened last night', 'Saber como foi a noite'),
    change: t('Press L in the street to change the hour.', 'Na rua, aperte L para mudar a hora.'),
    band: t('Show the household sample.', 'Mostrar a amostra da casa.'),
    draft: t('Show the pattern I hung.', 'Mostrar o desenho que pendurei.'),
    wait: t('Wait. I may change the cloth.', 'Esperar. Talvez eu troque o pano.'),
    later: t('Then I’ll leave the last lamp burning.', 'Então vou deixar a última lamparina acesa.'),
    bring: {
        anna: t('I’ll fetch Anna before the last lamp goes out. Ask her in the morning.',
                'Vou buscar Ana antes que se apague a última lamparina. Fale com ela de manhã.'),
        leon: t('I’ll fetch Leon before the last lamp goes out. Ask him in the morning.',
                'Vou buscar Leão antes que se apague a última lamparina. Fale com ele de manhã.')
    },
    preview: {
        band: t('The household sample hangs on the roller. You can change it before the visit.',
                'A amostra da casa está no rolo. Dá para trocar antes da visita.'),
        draft: t('Your pattern hangs on the roller. You can change it before the visit.',
                 'Seu desenho está no rolo. Dá para trocar antes da visita.')
    },
    seen: {
        band: marks(
            t('They saw the household sample. The seam was hard to find.',
              'Viram a amostra da casa. Foi difícil achar a emenda.'),
            t('They saw the household sample and the red end of the band.',
              'Viram a amostra da casa e a ponta vermelha da fita.')),
        draft: marks(
            t('They saw your pattern. The pale repair blended into the band.',
              'Viram seu desenho. A emenda clara se confundia com o linho.'),
            t('They saw your pattern and the red end of the household band.',
              'Viram seu desenho e a ponta vermelha da fita da casa.'))
    },
    stale: t('The visit has changed. Ask again.', 'A visita mudou. Pergunte de novo.')
};

const hours = { invite: ['dusk', 'night'], morning: ['dawn', 'day'], done: [] };
const fail = () => ({ ok: false, reason: copy.stale });

// The only facts we preserve are the paid ending, actual mend, whose work
// was on display when the invitation was accepted, and the optional favour.
// A neighbourhood delivery can put the visit on hold during either day.
function receipt(band, value) {
    const result = band?.result;
    if (!result || !Object.hasOwn(householdScenes, result.ending) ||
        !['match', 'sign'].includes(result.mark) || result.ending !== band.ending ||
        !value || typeof value !== 'object' || Array.isArray(value) ||
        Object.keys(value).length !== 5 || value.v !== 1 || value.ending !== result.ending ||
        value.mark !== result.mark || !['band', 'draft'].includes(value.display) ||
        (value.choice !== null && !householdScenes[value.ending].favours.some(f => f.id === value.choice))) return null;
    const { v, ending, mark, display, choice } = value;
    return Object.freeze({ v, ending, mark, display, choice });
}

export class Households {
    constructor(band, saved) {
        this.band = band;
        this.visit = saved == null ? null : receipt(band, saved);
        this.damaged = saved != null && !this.visit;
        this.serial = 0;
    }

    serialize() {
        return this.visit ? { ...this.visit } : null;
    }

    get outcome() {
        if (!this.visit?.choice) return null;
        const { ending, mark, display, choice } = this.visit;
        const { neighbour, favours } = householdScenes[ending];
        const selected = favours.find(f => f.id === choice);
        return { id: choice, speaker: neighbour, ending, mark, display, text: selected.journal };
    }

    describe(hour) {
        const { band, visit } = this;
        if (!band?.ready || !band.result) return null;
        const { ending, mark } = band.result;
        if (band.ending !== ending || !Object.hasOwn(householdScenes, ending) ||
            !['match', 'sign'].includes(mark) || (visit && (visit.ending !== ending || visit.mark !== mark)))
            return null;
        const scene = householdScenes[ending], outcome = this.outcome;
        const phase = outcome ? 'done' : visit ? 'morning' : 'invite';
        const display = visit?.display ?? (band.work ? 'draft' : 'band');
        const owner = bands[ending].voice === 'zoe' ? 'well' : 'irene';
        const target = outcome ? null : visit ? scene.neighbour : owner;
        const available = hours[phase].includes(hour);
        return {
            title: householdTitle, section: scene.title, phase, target, available, ending, mark, display,
            objective: outcome?.text ?? copy[target], action: copy[phase] ?? null,
            evidence: visit ? copy.seen[display][mark] : copy.preview[display],
            hint: available || outcome ? null : copy.change,
            complete: !!outcome, outcome
        };
    }

    talk(site, hour) {
        const page = this.describe(hour);
        if (!page?.available || page.target !== site) return null;
        const { phase, ending, mark, display } = page;
        const scene = householdScenes[ending], opening = phase === 'invite';
        const node = ['household', phase, site, ending, mark, display, hour, this.serial].join('.');
        const blocking = householdBlocking[site];
        return {
            node, speaker: site, blocking, gesture: blocking.gesture, prop: null,
            text: opening ? scene.invite[mark] : scene[display][mark],
            choices: opening ? [{ id: 'show', text: copy[display] }, { id: 'wait', text: copy.wait }] :
                scene.favours.map(({ id, text }) => ({ id, text }))
        };
    }

    choose(node, id, hour) {
        const site = typeof node === 'string' && node.split('.')[2];
        const line = this.talk(site, hour);
        if (!line || line.node !== node || !line.choices.some(choice => choice.id === id)) return fail();
        const { ending, mark, display, phase } = this.describe(hour);
        const scene = householdScenes[ending];
        const wait = id === 'wait';
        const favour = phase === 'morning' && scene.favours.find(f => f.id === id);
        const text = wait ? copy.later : favour ? favour.close : copy.bring[scene.neighbour];
        if (!wait) {
            this.visit = receipt(this.band, { v: 1, ending, mark, display, choice: favour ? id : null });
            this.damaged = false;
        }
        this.serial++;
        const dialogue = {
            node: ['household', 'close', site, ending, id].join('.'), speaker: site,
            blocking: line.blocking, gesture: favour ? favour.gesture : 'talk', prop: favour ? favour.prop : null,
            text, choices: []
        };
        return {
            ok: true, household: true, dialogue, events: [], outcome: this.outcome,
            effects: wait ? [] : [{ type: 'journal', id: 'household.' + (favour ? 'done' : 'morning') }]
        };
    }
}

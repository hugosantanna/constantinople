// A strip of work that fits in the hands. These are proposed scenes, not a
// revision of the seven letters. No wage is refunded and no ship turns back.
import { readRepair, repairDraft, startRepair } from '../Engine/loom-repair.mjs';
import { readDraft } from '../Engine/loom.mjs';
import { knockTitles } from './chapter-titles.mjs';

const t = (en, pt) => ({ en, pt });
const thread = (voice, fault, opening, match, sign) => ({ voice, fault, opening, match, sign });

export const loomTitles = knockTitles;
export const scenes = {
    wake: thread('irene', 20,
        t('I wore this round my wrist till the sail was gone. It caught on the gate. Help me put it right.',
          'Usei esta fita no pulso até a vela sumir de vista. Ela enganchou no portão. Me ajuda a consertar?'),
        t('Irene winds the band twice around her wrist. It covers the mark of the gate.',
          'Irene dá duas voltas com a fita no pulso. Ela cobre a marca do portão.'),
        t('Irene holds out her wrist. “If I ever get an answer, I’ll come to the gate in this.”',
          'Irene estende o pulso. “Se um dia chegar uma resposta, vou ao portão com esta fita.”')),
    supper: thread('irene', 19,
        t('The third bowl rocks on the board. Fold a good strip under it and we can both take our hands away.',
          'A terceira tigela fica bamba na tábua. Com uma faixa dobrada embaixo, dá para nós duas soltarmos.'),
        t('The bowl stands firm. When they laugh, the stew stays in it.',
          'A tigela fica firme. Quando as duas riem, o caldo já não derrama.'),
        t('Eudokia tucks the red end under the bowl. At supper she turns it out for you to see.',
          'Eudócia enfia a ponta vermelha debaixo da tigela. Na ceia, vira a ponta para você ver.')),
    mornings: thread('zoe', 21,
        t('We split the pay. Now I need a tie to show her where I left off when the sun moves off this sill.',
          'Dividimos a paga. Agora preciso de uma fita para mostrar onde parei quando o sol sair deste peitoril.'),
        t('At noon Zoe knots the band at her last row. Eudokia touches it, then sits down.',
          'Ao meio-dia, Zoé amarra a fita na última carreira. Eudócia toca na fita e se senta.'),
        t('From the stairs Eudokia spots the red line. For once the two have time to talk before they change places.',
          'Da escada, Eudócia vê a linha vermelha. Desta vez, as duas conseguem conversar antes de trocar de lugar.')),
    seven: thread('zoe', 19,
        t('Seven shares, six stools. We’ll pass this band to the one who stands. My feet say it’s time.',
          'Sete partes, seis bancos. Vamos passar a fita a quem ficar de pé. Meus pés dizem que já está na hora.'),
        t('Zoe passes the soft band under the table. Someone gets up. The buyer goes on counting to six.',
          'Zoé passa a fita macia por baixo da mesa. Alguém se levanta. O comprador continua contando até seis.'),
        t('The red tip travels above their heads. On the seventh turn the buyer finally offers his own stool.',
          'A ponta vermelha passa por cima das cabeças. Na sétima vez, o comprador enfim oferece o próprio banco.')),
    threshold: thread('irene', 20,
        t('That latch shook half the street awake. Wind this round the iron. Next time I want to hear her voice.',
          'Aquele trinco acordou metade da rua. Enrole esta faixa no ferro. Da próxima vez, quero ouvir a voz dela.'),
        t('The latch lifts without a sound. “Come in,” says Irene, barely louder.',
          'O trinco sobe sem fazer barulho. “Pode entrar”, diz Irene, quase num sussurro.'),
        t('Eudokia finds the red loop by the last of the light. This time there is no queue.',
          'Eudócia avista a alça vermelha no fim do dia. Desta vez não há fila.')),
    chorus: thread('irene', 21,
        t('One loose shutter and they all start up again. Give me a sound band. Let the street sleep tonight.',
          'Basta uma janela bater que todos recomeçam. Preciso de uma fita firme. Hoje a rua merece dormir.'),
        t('The wind catches the shutter. The band holds. Downstairs someone finishes a story.',
          'O vento pega a folha da janela. A fita segura. Lá embaixo, alguém termina de contar uma história.'),
        t('A neighbour ties a red strip opposite. All afternoon their two tails wave at one another.',
          'Alguém amarra uma fita vermelha na janela em frente. A tarde inteira, as duas pontas acenam uma para a outra.')),
    third: thread('zoe', 20,
        t('We gave up a day for that place by the window. There’s a splinter in her stool. Help me bind it before she sits.',
          'Demos um dia de trabalho por aquele lugar à janela. Tem uma farpa no banco dela. Me ajude a cobrir antes que ela se sente.'),
        t('Eudokia feels for the splinter. Her hand runs along the whole edge without stopping.',
          'Eudócia procura a farpa. A mão percorre a borda inteira sem parar.'),
        t('Eudokia tugs the red end. “Leave it out. I want to see who made room for me.”',
          'Eudócia puxa a ponta vermelha. “Deixe de fora. Quero ver quem abriu espaço para mim.”'))
};

export const voices = { irene: t('Irene', 'Irene'), zoe: t('Zoe', 'Zoé') };
export const loomName = t('A hand’s breadth', 'Um palmo de pano');

export function beginBand(ending) {
    if (!Object.hasOwn(scenes, ending)) throw RangeError('Unknown letter');
    return startRepair(scenes[ending].fault);
}

export function bandResult(ending, input) {
    const initial = beginBand(ending);
    const state = readRepair(input);
    if (state.fault !== initial.fault || state.phase !== 'finished') throw TypeError('Unfinished band');
    return { ending, mark: state.mark, text: scenes[ending][state.mark], draft: repairDraft(state) };
}

// The campaign should supply the paid letter ending from its own history.
// Several letters share a slipped row. Checking a row alone is insufficient.
export function readLoomState(input, expectedEnding) {
    if (typeof input === 'string') {
        if (input.length > 4096) throw RangeError('Oversize loom save');
        input = JSON.parse(input);
    }
    if (!input || typeof input !== 'object' || Array.isArray(input) ||
        Object.keys(input).length !== 6 || input.v !== 1 ||
        !['en', 'pt'].includes(input.lang) || !['repair', 'design'].includes(input.mode) ||
        typeof input.ending !== 'string' || (expectedEnding !== undefined && input.ending !== expectedEnding) ||
        typeof input.repair !== 'object' || typeof input.draft !== 'object') throw TypeError('Invalid loom save');
    const { ending, lang, mode } = input;
    const repair = readRepair(input.repair);
    if (repair.fault !== beginBand(ending).fault) throw TypeError('Wrong slipped row');
    return Object.freeze({ v: 1, lang, ending, repair, draft: readDraft(input.draft), mode });
}

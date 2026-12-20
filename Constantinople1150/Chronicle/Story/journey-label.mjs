// Compact, localised descriptions for the three journey slots. A label is
// never a substitute for restoring a campaign against the current ground.
import { load } from '../Systems/index.mjs';
import { describe, restoreStory, storyData } from './index.mjs';
import { Basket } from './basket.mjs';
import { Quay } from './quay.mjs';
import { Table } from './table.mjs';
import { Knock } from './knock.mjs';
import { Water, waterTitle } from './water.mjs';
import { knockTitles } from './chapter-titles.mjs';
import { copy as letters } from './knock-data.mjs';
import { chapter as basket } from './basket-data.mjs';
import { chapter as quay } from './quay-data.mjs';
import { chapter as table } from './table-data.mjs';

const t = (en, pt) => ({ en, pt });
const stages = {
    start: t('At the oven', 'Junto ao forno'),
    claims: t('Two claims', 'Dois pedidos'),
    loom: t('Irene’s loom', 'Tear de Irene'),
    market: t('Leon’s account', 'A versão de Leão'),
    counter: t('Dividing the loaf', 'Divisão do pão'),
    house: t('At the well', 'Junto ao poço'),
    arches: t('Under the Milion', 'Sob o Milion'),
    return: t('Back to Irene', 'De volta a Irene'),
    witness: t('Back to Anna', 'De volta a Ana'),
    reply: t('Back to Leon', 'De volta a Leão')
};
const port = {
    signal: t('The stranger', 'O viajante'),
    retry: t('Another chance', 'Outra tentativa'),
    paper: t('Reading the copy', 'Lendo a cópia'),
    shadow: t('Following the clerk', 'Seguindo o escrivão'),
    decision: t('Naming a price', 'Negociação'),
    oven: t('A job at the oven', 'Trabalho no forno'),
    basket: t('Fish seller’s message', 'Recado do peixeiro'),
    call: t('The old rate', 'O preço de antes'),
    shut: t('A silent loom', 'O tear parado'),
    relief: t('The neighbour’s turn', 'A vez da vizinha'),
    seal: t('A price agreed', 'Preço combinado'),
    rest: t('A day of rest', 'Dia de descanso'),
    mast: t('Three lashings', 'Três amarras'),
    round: t('Porters warned', 'Carregadores avisados')
};
const grips = {
    terms: t('Zoe’s request', 'O pedido de Zoé'),
    board: t('Counting the fee', 'Fazendo as contas'),
    bakery: t('Taking the sample', 'Levando a amostra'),
    load: t('Three loaves', 'Três pães'),
    grip: t('Fitting the grip', 'Ajustando a alça'),
    tie: t('The bright knot', 'O nó colorido'),
    home: t('Back to the well', 'De volta ao poço'),
    seen: t('Recognised', 'À vista de todos'),
    price: t('Zoe’s terms', 'O preço de Zoé'),
    trial: t('One paid trial', 'Um teste pago'),
    pair: t('Two paid hands', 'Duas mãos pagas'),
    six: t('Six for Zoe', 'Seis para Zoé'),
    circle: t('A shared order', 'Encomenda dividida'),
    water: t('A debt repaid', 'Dívida paga')
};
const exchange = {
    witness: t('A helping hand', 'Uma ajuda'),
    rush: t('Holding Petros back', 'Contendo Pedro'),
    held: t('A pale wristband', 'A faixa clara'),
    chase: t('Before the alley', 'Antes da viela'),
    truce: t('Two purses', 'Duas bolsas'),
    bargain: t('A safe return', 'Devolução sem risco'),
    swap: t('Leaving the bowl', 'Deixando a tigela'),
    caught: t('Hearing Maria', 'Ouvindo Maria'),
    promise: t('Her work at risk', 'O trabalho em risco'),
    reckoning: t('Back to Menas', 'De volta a Menas'),
    cords: t('The red cord', 'O cordão vermelho'),
    hired: t('The next pay round', 'A próxima paga'),
    name: t('A new messenger', 'Outra mensageira'),
    escort: t('An escort paid', 'A escolta paga'),
    knots: t('Oil for the lamp', 'Azeite para a lamparina'),
    oven: t('Two purses at dusk', 'Duas bolsas ao anoitecer'),
    pail: t('A second customer', 'Mais um freguês')
};
const dispatch = {
    offer: t('A new letter', 'Nova carta'),
    read: t('Reading the letter', 'Lendo a carta'),
    last: t('The last reply', 'Última resposta'),
    plan: t('Choosing a packet', 'Preparando a carta'),
    toWell: t('To the well', 'A caminho do poço'),
    toMilion: t('To the Milion', 'A caminho do Milion'),
    withdraw: t('Turning back', 'De volta a Irene'),
    lost: t('A torn note', 'Bilhete rasgado'),
    milion: t('The traveller’s reply', 'Resposta do viajante'),
    well: t('Zoe’s reply', 'Resposta de Zoé'),
    irene: t('Public reading', 'Leitura no pátio'),
    ...knockTitles
};

const waterSteps = {
    arch: t('Under the portico', 'Sob o pórtico'),
    clue: t('The hanging jar', 'A talha suspensa'),
    lift: t('At the basin', 'Junto à bacia'),
    terms: t('Leon’s account', 'A versão de Leão'),
    carry: t('Fill the cup', 'Encher a caneca'),
    repair: t('A witness at the spout', 'Uma testemunha na bica'),
    return: t('A third journey', 'A terceira viagem'),
    buy: t('A cup paid for', 'Caneca comprada'),
    held: t('Carrying the cup', 'Levando a caneca')
};

function letterStep(knock) {
    if (knock.complete) return knock.post ? knock.describe().section : dispatch[knock.outcome.id];
    const { phase, to, result } = knock.state;
    const action = knock.interrupted ? (to === 'well' ? 'toWell' : 'toMilion') :
        phase === 'reply' ? to : phase === 'retry' ? result : phase;
    const number = ['', 'I', 'II', 'III'][knock.round] ?? '+';
    return t(number + ' · ' + dispatch[action].en, number + ' · ' + dispatch[action].pt);
}

export function journeyLabel(saved, lang = 'en') {
    const language = lang === 'pt' || lang === 'pt-BR' ? 'pt' : 'en';
    const join = (title, subtitle) => subtitle ? title[language] + ' · ' + subtitle[language] : title[language];
    try {
        const row = typeof saved === 'string' ? JSON.parse(saved) : saved;
        if (row?.version !== 1 || row.script !== storyData.id || !Number.isFinite(row.savedAt)) return null;
        const game = load(row.game);
        const story = restoreStory(row.story, { game });
        if (story.ending !== row.story.ending ||
            (story.duel ?? null) !== (game.duel?.id === storyData.duel.id ? storyData.duel.id : null)) return null;
        const q = new Quay({ game, story, saved: row.quay });
        const b = new Basket({ quay: q, saved: row.basket });
        const incident = new Table({ basket: b, saved: row.table });
        const knock = new Knock({ table: incident, saved: row.knock });
        // Validate even an absent enquiry against the ledger. A stray coin
        // claim should never make an inconsistent slot look safe to open.
        const water = new Water({ knock, saved: row.water });
        if (water.ready && !game.duel && water.phase !== 'offer' && !water.complete) {
            const key = water.phase === 'delivery' ?
                (water.state.choice === 'carry' ? 'held' : water.state.choice) : water.phase;
            return join(waterTitle, waterSteps[key]);
        }
        if (knock.serialize()) return join(letters.title, letterStep(knock));
        // A reload returns an intervention to its preceding choice. Keep the
        // saved activity on the slot. Until the first reply, keep Zoe’s terms.
        const phase = incident.interrupted ?? incident.state.phase;
        if (phase !== 'offer') {
            if (game.duel && (incident.active || incident.interrupted || incident.blind)) return null;
            return join(table.title, exchange[incident.outcome?.id ?? phase]);
        }
        if (b.state.phase !== 'offer') {
            const id = b.complete ? b.outcome.id : b.state.phase === 'home' && b.state.seen ? 'seen' : b.state.phase;
            return join(basket.title, grips[id]);
        }
        if (q.state.phase !== 'offer') {
            // The title screen has no resident layer. Quay restores a live
            // attempt as interrupted there. Label the saved activity instead.
            if (row.quay.state.phase === 'shadow') return game.duel ? null : join(quay.title, port.shadow);
            const id = q.complete ? q.outcome.id : q.state.failure ? 'retry' : q.state.phase;
            return join(quay.title, port[id]);
        }
        const status = describe(story, { game });
        const detail = status.duel ? t('Facing Leon', 'Duelo com Leão') : status.ending?.title ?? stages[status.stage];
        return join(status.title, detail);
    } catch {
        // A previous readable copy or another slot may still be usable.
        return null;
    }
}

// Short bilingual scene captions, independent of the game and its assets.
const t = (en, pt) => ({ en, pt });

export const tableTitles = {
    cords: t('Two colours', 'Duas cores'), hired: t('Another day’s work', 'Mais um dia de trabalho'),
    escort: t('A paid escort', 'Escolta paga'), name: t('A name for a coin', 'Um nome por uma moeda'),
    knots: t('By lamplight', 'À luz da lamparina'), oven: t('Wait until dusk', 'Até o anoitecer'),
    pail: t('A second customer', 'Mais um freguês')
};

export const knockTitles = {
    wake: t('A letter at sea', 'Uma carta no mar'),
    supper: t('A third bowl', 'A terceira tigela'),
    mornings: t('A morning each', 'Manhãs divididas'),
    seven: t('Seven places', 'Sete lugares'),
    threshold: t('The open door', 'A porta aberta'),
    chorus: t('The square replies', 'A praça responde'),
    third: t('Two marks together', 'Duas marcas juntas')
};

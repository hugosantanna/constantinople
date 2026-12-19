// The spoken exchange and the shorter record in the journal are kept
// separate. A clue learned by ear is always available as words as well.
export const t = (en, pt) => ({ en, pt });
export const waterTitle = t('The Second Handle', 'A segunda alça');

function point(id, stop, name, action) {
    return { id, kind: 'water', route: 'WellHouse', stop, name, place: name, action };
}

export const waterSites = {
    water_arch: point('water_arch', 'Colonnade', t('Under the portico', 'Sob o pórtico'),
        t('Follow a voice', 'Seguir uma voz')),
    water_gap: point('water_gap', 'Gap', t('The hanging jar', 'A talha suspensa'),
        t('Inspect the handles', 'Examinar as alças')),
    water_pan: point('water_pan', 'Turning', t('Basin by the spout', 'Bacia perto da bica'),
        t('Try a lift', 'Erguer a talha'))
};

export const targets = {
    offer: 'well', arch: 'water_arch', clue: 'water_gap', lift: 'water_pan',
    terms: 'leon', carry: 'water_pan', delivery: 'well', done: null
};
export const labels = {
    offer: t('Ask about the water', 'Perguntar da água'),
    arch: waterSites.water_arch.action,
    clue: waterSites.water_gap.action,
    lift: waterSites.water_pan.action,
    terms: t('Ask about the second trip', 'Perguntar da segunda viagem'),
    carry: t('Fill the cup', 'Encher a caneca'),
    delivery: t('Settle the water account', 'Acertar a conta da água')
};
export const objectives = {
    offer: t('At the well, Zoe has a question about two trips for water.',
        'Junto ao poço, Zoé quer saber o que aconteceu em duas viagens à bica.'),
    arch: t('Stand under the portico on the Mese. The carriers put their loads down there.',
        'Vá até o pórtico da Mese. É ali que os carregadores descansam a carga.'),
    clue: t('Find the two-handled jar hanging in the passage to the well.',
        'Procure a talha de duas alças pendurada na passagem para o poço.'),
    lift: t('Test the jar over the basin at the bend. See which side dips below the waterline.',
        'Teste a talha sobre a bacia na curva da rua. Veja qual lado fica abaixo da linha da água.'),
    terms: t('Find Leon at the stalls. Ask what he did with the rest of Martha’s water.',
        'Procure Leão nas bancas. Pergunte o que ele fez com o resto da água de Marta.'),
    carry: t('Go back to the basin at the bend. Fill the cup for Martha.',
        'Volte à bacia na curva da rua. Encha a caneca para Marta.'),
    delivery: t('Bring the account back to Zoe at the well.', 'Leve o acerto a Zoé, junto ao poço.'),
    withCup: t('Take the cup to Zoe at the well. Martha is waiting upstairs.',
        'Leve a caneca a Zoé, junto ao poço. Marta espera lá em cima.')
};
export const evidence = {
    arch: t('Zoe paid for two full jars. The second arrived a cup short.',
        'Zoé pagou por duas talhas cheias. A segunda veio com uma caneca a menos.'),
    clue: t('At the portico, a voice urged someone to pour water off. A smaller vessel touched the jar.',
        'No pórtico, uma voz pediu que tirassem água. Um vaso menor bateu na talha.'),
    tap: t('The left handle rings. A tap on the right dies short.',
        'A alça esquerda ressoa. A direita dá um som curto e abafado.'),
    look: t('The cord is dry on both sides. Below the right handle, a wet line crosses the clay.',
        'A corda está seca dos dois lados. Sob a alça direita, um fio escuro atravessa o barro.'),
    dry: t('Lifting the right handle tipped the water to the left. The basin stayed dry.',
        'Erguer a alça direita levou a água para a esquerda. A bacia ficou seca.'),
    proof: t('Lifting the left handle put water against a split below the right one. Three drops fell.',
        'Ao erguer a alça esquerda, a água alcançou uma fenda sob a direita. Caíram três gotas.'),
    covered: t('Leon says he drew the full measure twice. He poured off the last part into a cup.',
        'Leão diz que tirou a medida inteira duas vezes. Passou a última parte para uma caneca.'),
    held: t('A cup of fresh water for Martha. Maria wants her cup back by morning.',
        'Uma caneca de água fresca para Marta. Maria quer a caneca de volta até de manhã.')
};

export const lines = {
    offer: t('Martha hurt her hand. I paid Leon to carry two jars. The first came full. The second was a cup short. I know. We counted.',
        'Marta machucou a mão. Paguei a Leão por duas talhas. A primeira veio cheia. Na outra faltava uma caneca. Nós contamos.'),
    ask: t('He told me to count the trips. Martha counts the cups. Try the portico where the carriers rest.',
        'Ele mandou contar as viagens. Marta conta as canecas. Procure no pórtico onde os carregadores descansam.'),
    wait: t('Come back when the street is quiet. A drop carries a long way under those arches.',
        'Volte quando a rua acalmar. Debaixo dos arcos dá pra ouvir uma gota de longe.'),
    arch: t('“…I told him to pour it off before she saw.” A clay rim clicks against another. A higher note answers from the passage to the well.',
        '“…falei pra ele tirar a água antes que ela visse.” Uma borda de barro bate em outra. Um som mais agudo vem da passagem para o poço.'),
    follow: t('Someone sets down a cup. Beyond the columns a two-handled jar hangs from a cord.',
        'Alguém pousa uma caneca. Depois das colunas, uma talha de duas alças pende de uma corda.'),
    clue: t('Two handles. Both knots are tight. The clay below them is cool to the touch. How will you check it?',
        'Duas alças. Os dois nós estão firmes. O barro logo abaixo está frio ao toque. Como examinar a talha?'),
    tap: t('The left handle rings on. The right gives a short, rough knock. A shallow basin stands by the bend.',
        'A alça esquerda ressoa. A direita dá uma batida curta e rouca. Há uma bacia rasa na curva da rua.'),
    look: t('Both knots are dry. A wet line runs down from the right handle, thin as a hair. There’s a basin at the bend.',
        'Os dois nós estão secos. Uma linha molhada, fina como um fio de cabelo, desce da alça direita. Há uma bacia na curva.'),
    lift: t('With the jar level, the water sits just below the joints. Raise one handle and the other side will dip.',
        'Com a talha reta, a água fica logo abaixo das emendas. Erga uma alça e o outro lado vai baixar.'),
    dry: t('The left side dips. The basin stays dry. What happens if you tip the water the other way?',
        'O lado esquerdo baixa. A bacia continua seca. E se você levar a água para o outro lado?'),
    wet: t('Three drops, all from the same split below the right handle. The rim is dry. The leak stops as soon as you set it down.',
        'Três gotas, todas da mesma fenda sob a alça direita. A borda está seca. É só apoiar a talha que a água para de pingar.'),
    leave: t('No proof to show him. Leon is back at the stalls.', 'Sem uma gota para mostrar a ele. Leão voltou às bancas.'),
    test: t('Take my place at the basin. Raise one handle and watch the other.',
        'Vá à bacia por mim. Erga uma alça e fique de olho na outra.'),
    terms: t('I drew twice. Maria told me to take a cupful off. Her jar, her orders. I left the cup at the bend. Martha could lift it herself.',
        'Enchi duas vezes. Maria mandou tirar uma caneca. A talha é dela. Deixei a caneca na curva. Essa, Marta consegue erguer sozinha.'),
    proven: t('Before Zoe saw the split. Yes. Maria lends that jar for a living. I left a cupful at the bend. Martha could lift it herself.',
        'Antes que Zoé visse a fenda. É. Maria vive de alugar essa talha. Deixei uma caneca na curva. Essa, Marta consegue erguer sozinha.'),
    named: t('Maria already lost the washhouse run. Now her jar’s split. I left a cupful at the bend. Martha could lift it herself.',
        'Maria já perdeu o serviço das lavadeiras. Agora a talha rachou. Deixei uma caneca na curva. Essa, Marta consegue erguer sozinha.'),
    pail: t('That woman with the pail could carry both. I need both hands for Maria’s cracked jar. I left a cupful at the bend.',
        'A mulher do balde levava as duas. Eu preciso das duas mãos para a talha rachada de Maria. Deixei uma caneca na curva.'),
    carry: t('An empty cup sits beside the basin. Draw Martha’s last measure from the spout. Fill to the mark on the rim.',
        'Uma caneca vazia ao lado da bacia. Tire a última medida de Marta na bica. Encha até o risco na borda.'),
    fill: t('The water reaches the mark. The handle turns easily under your thumb.',
        'A água chega ao risco. A alça gira fácil sob o polegar.'),
    delivery: t('Martha has her good hand out. What did you settle with Leon?',
        'Marta já estendeu a mão boa. O que você combinou com Leão?'),
    carryBack: t('Gently, now. She wants to pour it herself. May I pass it up?',
        'Com jeito. Ela quer servir a água sozinha. Já posso passar a caneca?')
};

export const choices = {
    ask: t('I’ll find out where the water went.', 'Vou descobrir para onde foi a água.'),
    wait: t('Keep my place. I’ll come back.', 'Guarde meu lugar. Eu volto.'),
    follow: t('Follow the higher note to the passage.', 'Seguir o som mais agudo até a passagem.'),
    tap: t('Tap each handle in turn.', 'Dar uma batida em cada alça.'),
    look: t('Look under the cord in the light.', 'Olhar sob a corda, contra a luz.'),
    left: t('Raise the left handle.', 'Erguer a alça esquerda.'),
    right: t('Raise the right handle.', 'Erguer a alça direita.'),
    leave: t('Ask Leon without testing the seam.', 'Falar com Leão sem provar o vazamento.'),
    test: t('Let me test that jar first.', 'Antes, vou testar a talha.'),
    repair: t('Show the split. Let Maria replace the jar in public.', 'Mostrar a fenda. Maria troca a talha diante de todos.'),
    return: t('Make the extra trip. You took both fees.', 'Faça mais uma viagem. Você recebeu pelas duas.'),
    buy: t('Keep her name quiet. I’ll buy the cup for 1 coin.',
        'Preserve o nome dela. Pago 1 moeda pela caneca.'),
    carry: t('I’ll carry it. Zoe can return the cup later.', 'Eu levo. Zoé devolve a caneca depois.'),
    fill: t('Fill to the mark and carry it to the well.', 'Encher até o risco e levar ao poço.'),
    give: t('Put the cup in Martha’s hand.', 'Entregar a caneca na mão de Marta.'),
    account: t('Tell Zoe what was agreed.', 'Contar a Zoé o que ficou combinado.')
};

export const settlements = {
    repair: {
        title: t('A witness at the spout', 'Uma testemunha na bica'),
        line: t('I’ll show them where it weeps. Maria can give up a morning to find a sound jar. Let her keep this one for beans.',
            'Vou mostrar onde a água escapa. Maria vai perder uma manhã atrás de outra talha. Esta fica para o feijão.'),
        task: t('Everyone saw the flaw. Maria is replacing the jar at the cost of a morning.',
            'Todos viram a fenda. Maria perde uma manhã para trocar a talha.'),
        close: t('Maria came in with a sound jar on her shoulder. Martha went straight past it. “Leave me the cup as well.”',
            'Maria chegou com uma talha boa no ombro. Marta nem olhou. “Deixe a caneca comigo também.”'),
        text: t('Maria lost a morning replacing the jar. The neighbours saw the split. Martha kept a cup beside the new jar.',
            'Maria perdeu a manhã trocando a talha. Os vizinhos viram a fenda. Marta ficou com uma caneca junto à talha nova.')
    },
    return: {
        title: t('A third journey', 'A terceira viagem'),
        line: t('Fair. I’ll fetch a fresh cupful. They’ll give my place on the wagon to someone else. The old jar can hold beans.',
            'É justo. Vou buscar outra caneca de água. O serviço na carroça vai ficar pra outro. A talha velha serve para o feijão.'),
        task: t('Leon must finish the delivery himself. He will miss the wagon.',
            'Leão vai terminar a entrega. Perderá o serviço na carroça.'),
        close: t('Three trips. Two fees. He waited while she poured, too. Tomorrow I’ll have to do the pouring again.',
            'Três viagens. Duas pagas. Ele até esperou que ela se servisse. Amanhã vou ter que voltar a servir a água.'),
        text: t('Leon gave up a place on the wagon to finish the delivery. The cup went back. Martha still needs help tomorrow.',
            'Leão cedeu o serviço na carroça para terminar a entrega. A caneca voltou. Amanhã Marta ainda precisará de ajuda.')
    },
    buy: {
        title: t('A cup of her own', 'Uma caneca só dela'),
        line: t('One coin buys the cup. Turn it over. See what’s underneath? I’ll take it up full. We can keep Maria’s name out of it.',
            'Uma moeda paga a caneca. Vire de cabeça para baixo. Viu o que tem no fundo? Levo cheia. O nome de Maria fica entre nós.'),
        task: t('You paid one coin. Leon will bring the cup to Martha to keep. The flaw stays between you.',
            'Você pagou uma moeda. Leão levará a caneca para Marta ficar com ela. A fenda continua em segredo.'),
        close: t('There’s a little blue fish under the cup. I know because she keeps turning it over to show me. Fourth time now.',
            'Tem um peixinho azul no fundo da caneca. Sei porque ela vira a caneca pra me mostrar. Já é a quarta vez.'),
        text: t('Your coin bought Martha her own cup. Leon carried it up full. Maria kept her neighbours’ trust.',
            'Sua moeda comprou uma caneca para Marta. Leão levou a caneca cheia. Maria conservou a confiança da vizinhança.')
    },
    carry: {
        title: t('Until tomorrow', 'Até amanhã'),
        line: t('Take Maria’s cup. She emptied it while we talked. Draw fresh water at the bend. Zoe must bring it back by morning.',
            'Leve a caneca de Maria. Ela esvaziou enquanto a gente conversava. Encha na curva. Zoé tem de devolver até de manhã.'),
        task: t('Maria lent her cup privately. You promised Zoe would return it in the morning.',
            'Maria emprestou a caneca em segredo. Você prometeu que Zoé a devolveria pela manhã.'),
        close: t('She emptied it herself. So you lent Maria my legs for the morning? Next time I’ll lend her yours.',
            'Ela mesma esvaziou. Então você emprestou minhas pernas pra Maria de manhã? Da próxima vez, vou emprestar as suas.'),
        text: t('You carried the last cupful. Zoe owes Maria a walk in the morning. Martha had one evening to pour for herself.',
            'Você levou a última caneca. Zoé terá que devolvê-la a Maria de manhã. Por uma noite, Marta pôde se servir sozinha.')
    }
};

export const error = {
    stale: t('The arrangement changed. Ask again.', 'O acordo mudou. Pergunte de novo.'),
    fee: t('You need one coin. You can carry the cup yourself.', 'Falta uma moeda. Você pode levar a caneca.'),
    proof: t('First show what happens under the handle.', 'Antes, mostre o que acontece sob a alça.')
};

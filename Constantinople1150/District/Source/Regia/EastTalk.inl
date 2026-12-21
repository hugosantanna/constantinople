// Grade E. Original English and Brazilian Portuguese dialogue for First Hill.
// Use the first waypoint of the authored duty in centimetres. The resident
// keeps that identity on errands regardless of time, roster order or outfit.
// east_talk_check matches each entry and its job to the baked movement file.

// Third and fourth visits point out a nearby place or change of shift.
constexpr FLine EastTribunal[3]={
    {TEXT("From the Chalke, go on to the great court."),TEXT("Do portão da Chalke, siga até o pátio grande.")},
    {TEXT("The ink dries before the petitioner can finish talking."),TEXT("A tinta seca antes que o escrivão acabe de ouvir o pedido.")},
    {TEXT("The office steps are easier to pick out by the lamps."),TEXT("Com as lamparinas fica fácil achar os degraus dos escritórios.")}
};
constexpr FLine EastArcade[3]={
    {TEXT("The old halls lie below that bend in the colonnade."),TEXT("Os salões antigos ficam abaixo da curva da colunata.")},
    {TEXT("When a procession comes through, stand well inside the columns."),TEXT("Quando passa um cortejo, fique bem atrás das colunas.")},
    {TEXT("The guard takes the same turn all night."),TEXT("O guarda faz a mesma curva a noite toda.")}
};
constexpr FLine EastHarbour[3]={
    {TEXT("Look for the lion and the bull to find the western gate."),TEXT("Procure o leão e o touro pra achar o portão do oeste.")},
    {TEXT("Going uphill? Take the wide stair in the middle of the quay."),TEXT("Vai subir? Pegue a escadaria larga no meio do cais.")},
    {TEXT("The nets are in. Watch for lights near the end of the pier."),TEXT("As redes já voltaram. Repare nas luzes da ponta do cais.")}
};
constexpr FLine EastBeds[3]={
    {TEXT("The two beds share one gate. The wheel is on the dry side."),TEXT("Uma comporta rega os dois canteiros. A roda fica no lado seco.")},
    {TEXT("Walk under the vines if you want shade."),TEXT("Se quiser sombra, passe debaixo das parreiras.")},
    {TEXT("The channels go quiet after dark. You can hear the leaves."),TEXT("À noite os canais sossegam. Dá até pra ouvir as folhas.")}
};
constexpr FLine EastReception[3]={
    {TEXT("The side galleries carry half the traffic of the palace."),TEXT("Metade do palácio passa pelas galerias laterais.")},
    {TEXT("The waiting lasts longer than the audience."),TEXT("Aqui a espera dura mais que a audiência.")},
    {TEXT("Listen for the lamp bearer on the steps."),TEXT("Escute os passos de quem leva a luz pela escada.")}
};
constexpr FLine EastHearth[3]={
    {TEXT("The ovens are easy to find. Follow the warm air."),TEXT("É fácil achar os fornos. Siga o ar quente.")},
    {TEXT("You can tell how many guests there are by the baskets coming in."),TEXT("Pelos cestos que chegam dá pra saber quantas visitas teremos.")},
    {TEXT("The first batch goes in while the court is asleep."),TEXT("A primeira fornada entra enquanto a corte dorme.")}
};
constexpr FLine EastMarket[3]={
    {TEXT("Between the herb stalls and the well you can buy half a meal."),TEXT("Entre as bancas de ervas e o poço dá pra comprar meio almoço.")},
    {TEXT("See the shutters? Come back at dusk and watch this lane change."),TEXT("Viu as venezianas? Volte ao anoitecer pra ver como a rua muda.")},
    {TEXT("Come back for the stalls when the shutters go up."),TEXT("Volte às bancas quando abrirem as venezianas.")}
};
constexpr FLine EastPavement[3]={
    {TEXT("Watch your step near the broken paving by Daphne."),TEXT("Cuidado com o piso quebrado perto de Dafne.")},
    {TEXT("You can tell an old repair by the colour of the stone."),TEXT("Dá pra reconhecer um reparo antigo pela cor da pedra.")},
    {TEXT("The old wing is quiet now. The lamps mark a way back."),TEXT("A ala antiga já sossegou. As luzes indicam o caminho de volta.")}
};
constexpr FLine EastSigma[3]={
    {TEXT("There’s a curved court where the water falls from the lions."),TEXT("Há um pátio em meia-lua onde a água cai da boca dos leões.")},
    {TEXT("Look up from the fountain. You can see all three arches."),TEXT("Olhe pra cima junto à fonte. Dá pra ver os três arcos.")},
    {TEXT("You can see the lamplight tremble on the water."),TEXT("Dá pra ver a luz das lamparinas tremendo na água.")}
};
constexpr FLine EastChurch[3]={
    {TEXT("Count the domes of the Nea from the garden."),TEXT("Conte as cúpulas da Nea lá do jardim.")},
    {TEXT("The quietest way through is by the flowers."),TEXT("O caminho mais tranquilo passa pelas flores.")},
    {TEXT("The little lamps bring the gold back to life."),TEXT("As pequenas chamas dão vida ao ouro de novo.")}
};
constexpr FLine EastGate[3]={
    {TEXT("The stair by the gate takes you up to the guards’ walk."),TEXT("A escada do portão leva ao caminho da ronda.")},
    {TEXT("The drill sounds twice as loud inside the yard."),TEXT("O treino faz o dobro do barulho dentro do pátio.")},
    {TEXT("The men on watch take turns carrying the light."),TEXT("Na ronda, os guardas se revezam com a luz.")}
};
constexpr FLine EastWindows[3]={
    {TEXT("For a view over the ships, try the long gallery."),TEXT("Pra ver os barcos do alto, vá até a galeria comprida.")},
    {TEXT("The stair turns towards the harbour at the marble star."),TEXT("Na estrela de mármore a escada vira na direção do porto.")},
    {TEXT("The landing is bright enough to see from the upper rooms."),TEXT("A luz do cais chega aos quartos de cima.")}
};
constexpr FLine EastWall[3]={
    {TEXT("Use the stair to the top of the wall. You can see both piers."),TEXT("Suba a escada da muralha. Dá pra ver os dois molhes.")},
    {TEXT("The stone dust gets all the way to the sail loft."),TEXT("O pó de pedra vai parar lá na oficina de velas.")},
    {TEXT("Walk along the inside of the wall to find the lamp rounds."),TEXT("Pelo lado de dentro da muralha você encontra a ronda.")}
};
constexpr FLine EastHill[3]={
    {TEXT("There’s a lane down to the sea behind the Hippodrome."),TEXT("Atrás do Hipódromo passa uma rua que desce pro mar.")},
    {TEXT("Try the steps beside the fruit stalls for the vineyard."),TEXT("Pra chegar às vinhas, desça a escada junto às frutas.")},
    {TEXT("Look up from the sail loft. You’ll see the lights on the hill."),TEXT("Olhe pra cima da oficina de velas. Há luzes na encosta.")}
};
constexpr FLine EastFeast[3]={
    {TEXT("The stewards use the west door. It opens onto the service lane."),TEXT("A porta do oeste dá pra rua de serviço. É por onde passa a criadagem.")},
    {TEXT("Imagine the sound of a hundred cups on those tables."),TEXT("Imagine o barulho de cem taças naquelas mesas.")},
    {TEXT("The lamps reach the tables. The roof stays dark."),TEXT("A luz chega às mesas. O teto fica no escuro.")}
};

constexpr FEastDuty EastDuties[]={
    // Tribunal
    {-6250,20909,-34,EastTribunal,{TEXT("Wool steward"),TEXT("Fiscal da lã")}, { // weigh wool
        {TEXT("Feel the middle of that bale. Still damp."),TEXT("Toque no meio do fardo. Ainda está úmido.")},
        {TEXT("If I weigh it now, the court pays for the rain."),TEXT("Se eu pesar agora, a corte paga pela chuva.")}
    }},
    {-8518,22700,-34,EastTribunal,{TEXT("Petition clerk"),TEXT("Escrivão")}, { // enter a petition
        {TEXT("The name goes at the head. One name will do."),TEXT("O nome vai no alto da folha. Um só basta.")},
        {TEXT("His whole family signed. Even the boy who held the ink."),TEXT("A família toda assinou. Até o menino que segurava a tinta.")}
    }},
    {-4665,22751,-34,EastTribunal,{TEXT("Water carrier"),TEXT("Aguadeiro")}, { // fill a pitcher
        {TEXT("A full pitcher down those steps is work for two hands."),TEXT("Com a bilha cheia, só desço a escada com as duas mãos.")},
        {TEXT("They ask for water and then give you the heaviest jug."),TEXT("Pedem água e te dão a bilha mais pesada.")}
    }},

    // Tribunal portico
    {-8226,25580,20,EastTribunal,{TEXT("Lamp tender"),TEXT("Acendedor")}, { // check the lamps
        {TEXT("There’s a draught at the turn of the arcade."),TEXT("O vento entra bem na curva da galeria.")},
        {TEXT("Watch the flames. They all lean towards the hall."),TEXT("Repare nas chamas. Todas se inclinam para o salão.")}
    }},
    {-3199,27042,20,EastTribunal,{TEXT("Messenger"),TEXT("Mensageiro")}, { // bring word to the hall
        {TEXT("A letter for the hall. Three seals on half a page."),TEXT("Uma carta para o salão. Três selos em meia página.")},
        {TEXT("I left my lunch with the clerk. I should hurry."),TEXT("Deixei meu almoço com o escrivão. É melhor eu correr.")}
    }},

    // Onopous
    {-5100,26673,20,EastArcade,{TEXT("Guard"),TEXT("Guarda")}, { // patrol the curved arcade
        {TEXT("Follow the curve of the columns down to Daphne."),TEXT("Siga a curva das colunas até Dafne, lá embaixo.")},
        {TEXT("I know every loose stone on that turn."),TEXT("Conheço cada pedra solta naquela curva.")}
    }},
    {-2545,28340,20,EastArcade,{TEXT("Court attendant"),TEXT("Serviço da corte")}, { // receive a guest
        {TEXT("This way for the banquet hall. Leave the trays a little room."),TEXT("Por aqui se chega ao salão. Dê passagem às bandejas.")},
        {TEXT("I know the feast is near when the fruit starts coming in."),TEXT("Sei que o banquete está perto quando chegam as frutas.")}
    }},
    {-1446,27318,20,EastArcade,{TEXT("Visitor"),TEXT("Visitante")}, { // cross to the west passage
        {TEXT("I took the passage to the west. It’s quiet over there."),TEXT("Peguei a passagem do oeste. É bem tranquilo por lá.")},
        {TEXT("Look for the turn in the arcade if you lose your way."),TEXT("Se você se perder, procure a curva da galeria.")}
    }},

    // Boukoleon landing
    {-2696,79887,-3280,EastHarbour,{TEXT("Fish salter"),TEXT("Salgador de peixe")}, { // inspect curing fish
        {TEXT("A pinch for the supper pot. A fistful for the barrel."),TEXT("Uma pitada na panela. Um punhado no barril.")},
        {TEXT("The last jar split. We could smell it from the stairs."),TEXT("O último jarro rachou. Dava pra sentir o cheiro da escada.")}
    }},
    {-2167,80059,-3280,EastHarbour,{TEXT("Fish seller"),TEXT("Venda de peixe")}, { // offer fresh catch
        {TEXT("See how clear the eyes are? Take a closer look."),TEXT("Viu como os olhos estão claros? Chegue mais perto.")},
        {TEXT("The kitchens took the big ones before I could sit down."),TEXT("A cozinha levou os grandes antes que eu pudesse me sentar.")}
    }},
    {-1157,78874,-3280,EastHarbour,{TEXT("Net mender"),TEXT("Reparo de redes")}, { // clear scales from nets
        {TEXT("One scale in a knot and the cord cuts into your palm."),TEXT("Uma escama no nó e a corda corta a palma da mão.")},
        {TEXT("Two more holes. That’s what I said an hour ago."),TEXT("Só mais dois furos. Foi o que eu disse há uma hora.")}
    }},
    {1305,77218,-3280,EastHarbour,{TEXT("Landing clerk"),TEXT("Escrivão do cais")}, { // enter the landing dues
        {TEXT("Six jars came ashore. Five are on the list."),TEXT("Desembarcaram seis jarros. A lista diz cinco.")},
        {TEXT("The sixth held the crew’s dinner. I checked."),TEXT("O sexto era a janta da tripulação. Eu conferi.")}
    }},
    {2313,76689,-3280,EastHarbour,{TEXT("Cooper"),TEXT("Tanoeiro")}, { // shape a loose hoop
        {TEXT("Mind your toes. That hoop still has a spring in it."),TEXT("Cuidado com os pés. Esse aro ainda pode saltar.")},
        {TEXT("One good knock and it should sit square."),TEXT("Mais uma pancada e ele deve ficar no lugar.")}
    }},
    {8806,73060,-3280,EastHarbour,{TEXT("Packet guard"),TEXT("Guarda do cais")}, { // receive the packet
        {TEXT("The packet goes up the marble stair under escort."),TEXT("A encomenda sobe a escada de mármore com escolta.")},
        {TEXT("By the time I get back, there’ll be another boat."),TEXT("Quando eu voltar, já vai ter outro barco.")}
    }},
    {8350,72772,-3280,EastHarbour,{TEXT("Passenger"),TEXT("Passageiro")}, { // wait under the red shade
        {TEXT("I chose this seat for the shade. I stayed for the boats."),TEXT("Sentei aqui pela sombra. Fiquei pelos barcos.")},
        {TEXT("My sister said she’d wave. Every boat has a sister on it."),TEXT("Minha irmã disse que ia acenar. Todo barco tem uma irmã.")}
    }},
    {8437,72717,-3280,EastHarbour,{TEXT("Passenger"),TEXT("Passageiro")}, { // keep a place for the family
        {TEXT("Could you leave that end for my brother?"),TEXT("Pode deixar aquela ponta pro meu irmão?")},
        {TEXT("He’s gone to buy one fish. Just the one, he said."),TEXT("Foi comprar um peixe. Um só, segundo ele.")}
    }},
    {13658,69967,-3280,EastHarbour,{TEXT("Store guard"),TEXT("Guarda do armazém")}, { // guard the east stores
        {TEXT("The shutters rattle when a big vessel comes alongside."),TEXT("As venezianas tremem quando atraca um barco grande.")},
        {TEXT("I count the ropes twice before I turn my back on the sea."),TEXT("Conto as amarras duas vezes antes de dar as costas pro mar.")}
    }},

    // Garden sluice
    {17476,38610,-1360,EastBeds,{TEXT("Keeper of the sluice"),TEXT("Responsável pela comporta")}, { // open the sluice and inspect both beds
        {TEXT("See the wheel? Turn it and watch the channels fill."),TEXT("Está vendo a roda? Gire e veja a água correr pelos canais.")},
        {TEXT("Give both beds a drink. I close the gate at night."),TEXT("Regue os dois canteiros. À noite eu fecho a comporta.")}
    }},

    // West lane
    {11020,27040,-901,EastReception,{TEXT("Laundry clerk"),TEXT("Escrivão da rouparia")}, { // count linen bundles
        {TEXT("I asked for six bundles. They brought me six carts."),TEXT("Pedi seis trouxas. Trouxeram seis carroças.")},
        {TEXT("You can tell a palace sheet by the weight of it."),TEXT("Dá pra reconhecer um lençol do palácio só pelo peso.")}
    }},

    // Magnaura
    {17198,20113,-822,EastReception,{TEXT("Reception guard"),TEXT("Guarda da recepção")}, { // receive a delegation
        {TEXT("Welcome to the Magnaura. Leave the middle aisle clear."),TEXT("Boas-vindas à Magnaura. Deixe livre o corredor central.")},
        {TEXT("The envoys arrive together. Their baggage takes all day."),TEXT("Os emissários chegam juntos. A bagagem leva o dia todo.")}
    }},
    {18842,20546,-822,EastReception,{TEXT("Visitor"),TEXT("Visitante")}, { // wait below the peacocks
        {TEXT("I was told to wait by the peacocks."),TEXT("Disseram pra eu esperar junto aos pavões.")},
        {TEXT("I’ve had plenty of time to count their feathers."),TEXT("Tive tempo de sobra pra contar as penas.")}
    }},

    // Magnaura baths
    {20654,21024,-1310,EastReception,{TEXT("Bath attendant"),TEXT("Serviço dos banhos")}, { // bring the linen
        {TEXT("Dry linen on top. The steps are still wet."),TEXT("A roupa seca vai em cima. Os degraus ainda estão molhados.")},
        {TEXT("Somebody took the folding stool into the gallery again."),TEXT("Levaram o banco dobrável pra galeria de novo.")}
    }},

    // Secretariat
    {14999,23688,-1028,EastReception,{TEXT("Court clerk"),TEXT("Escrivão da corte")}, { // sort petitions
        {TEXT("The top pile is for today. Stop looking at the other one."),TEXT("A pilha de cima é pra hoje. Nem olhe pra outra.")},
        {TEXT("I know the writer by the tail on that last letter."),TEXT("Sei quem escreveu só pelo rabisco da última letra.")}
    }},

    // Eastern galleries
    {19403,30209,-1294,EastReception,{TEXT("Works clerk"),TEXT("Escrivão das obras")}, { // price a stone repair
        {TEXT("A crack that long takes more than a little lime."),TEXT("Uma rachadura dessas vai levar mais que um pouco de cal.")},
        {TEXT("Ask the masons down by the mosaic. They’ve seen worse."),TEXT("Fale com os pedreiros lá no mosaico. Eles já viram pior.")}
    }},

    // KitchenCourts
    {3231,25522,18,EastHearth,{TEXT("Oven hand"),TEXT("Forneiro")}, { // look into the hearth
        {TEXT("The stone stays hot long after the flame dies down."),TEXT("A pedra continua quente muito depois que o fogo baixa.")},
        {TEXT("Leave the embers to me. We’ll need them before dawn."),TEXT("Deixe as brasas comigo. Vamos precisar delas de madrugada.")}
    }},
    {3238,25967,18,EastHearth,{TEXT("Kitchen hand"),TEXT("Ajudante de cozinha")}, { // mix the herbs
        {TEXT("Crush a leaf between your fingers. Smell that?"),TEXT("Esmague uma folha entre os dedos. Sentiu o cheiro?")},
        {TEXT("The cook wants another bunch. Try the herb stalls."),TEXT("A cozinha quer mais um maço. Procure as bancas de ervas.")}
    }},
    {4376,28767,18,EastHearth,{TEXT("Kitchen gardener"),TEXT("Horta da cozinha")}, { // tend the herb pots
        {TEXT("The pots by the hot wall need water twice a day."),TEXT("Os vasos junto à parede quente pedem água duas vezes ao dia.")},
        {TEXT("The cook keeps a pot close enough to pick from the door."),TEXT("A cozinha fica com um vaso ao alcance da porta.")}
    }},
    {2713,34062,-76,EastHearth,{TEXT("Wine carrier"),TEXT("Carregador de vinho")}, { // bring the first wine up
        {TEXT("I take the jars up. Somebody else takes the credit."),TEXT("Eu subo com os jarros. Quem ganha o elogio é outro.")},
        {TEXT("My favourite part of a feast is carrying the empties."),TEXT("A melhor parte do banquete é levar os jarros vazios.")}
    }},

    // Flower court
    {25519,31121,-2028,EastMarket,{TEXT("Garland maker"),TEXT("Grinaldas")}, { // tie fresh garlands
        {TEXT("I bind the stems while they’re still damp."),TEXT("Amarro os talos enquanto ainda estão úmidos.")},
        {TEXT("The small wreaths are spoken for. Try again tomorrow."),TEXT("Já reservaram as coroas pequenas. Volte amanhã.")}
    }},

    // Taper workshop
    {26257,29517,-2028,EastMarket,{TEXT("Taper clerk"),TEXT("Escrivão da oficina")}, { // count the delivery
        {TEXT("We count the tapers in pairs. One for each hand."),TEXT("Contamos as velas aos pares. Uma em cada mão.")},
        {TEXT("I can smell the warm wax halfway down the steps."),TEXT("Dá pra sentir o cheiro da cera quente no meio da escada.")}
    }},

    // Basket room
    {22609,39042,-2093,EastMarket,{TEXT("Basket maker"),TEXT("Cestaria")}, { // separate the cane
        {TEXT("Bend a dry reed and it tells the whole street."),TEXT("Dobre um junco seco e a rua inteira fica sabendo.")},
        {TEXT("Leave it in water first. There’s the trick."),TEXT("Deixe de molho primeiro. Esse é o segredo.")}
    }},

    // East gardens
    {33386,29428,-2892,EastMarket,{TEXT("Herb seller"),TEXT("Venda de ervas")}, { // sell tied garden herbs
        {TEXT("The little bundles are for the houses up the hill."),TEXT("Os maços pequenos são pras casas lá em cima.")},
        {TEXT("A kitchen boy can carry a surprising amount of thyme."),TEXT("É incrível quanto tomilho um ajudante consegue levar.")}
    }},
    {35536,41499,-3087,EastMarket,{TEXT("Cloth merchant"),TEXT("Comércio de tecidos")}, { // show the pattern cloth
        {TEXT("Hold this edge to the sun. You’ll see the pattern."),TEXT("Segure esta ponta contra o sol. Vai ver o desenho.")},
        {TEXT("They want a canopy wide enough to shade a whole table."),TEXT("Querem um toldo largo o bastante pra cobrir a mesa toda.")}
    }},
    {19902,58824,-2850,EastMarket,{TEXT("Pottery seller"),TEXT("Venda de cerâmica")}, { // sell the fired water jugs
        {TEXT("Tap the rim. A good jug sings back."),TEXT("Bata de leve na borda. Uma boa bilha responde cantando.")},
        {TEXT("My daughter always takes the ones with a crooked handle."),TEXT("Minha filha sempre escolhe as de alça torta.")}
    }},
    {34906,42783,-3072,EastMarket,{TEXT("Fruit seller"),TEXT("Venda de frutas")}, { // sort dried fruit
        {TEXT("Keep the figs apart until their skins have dried."),TEXT("Deixe os figos separados até a casca secar.")},
        {TEXT("One tray goes to the kitchens. One stays right here."),TEXT("Uma bandeja vai pra cozinha. A outra fica aqui.")}
    }},
    {19330,63933,-3091,EastMarket,{TEXT("Fibre carrier"),TEXT("Transporte de fibras")}, { // fibre from the end of the lane
        {TEXT("The rope makers are down by the wall. Follow the figs."),TEXT("Os cordoeiros ficam junto à muralha. Siga as figueiras.")},
        {TEXT("They need dry fibre. Take the high side of the lane."),TEXT("Precisam da fibra seca. Vá pelo lado alto da rua.")}
    }},
    {26748,45273,-2629,EastMarket,{TEXT("Evening clerk"),TEXT("Escrivão da ronda")}, { // close the fruit walk
        {TEXT("Count the baskets before you pull the shutters in."),TEXT("Conte os cestos antes de fechar as venezianas.")},
        {TEXT("I hear the fountain best when the shops are quiet."),TEXT("Quando a loja sossega, ouço melhor a fonte.")}
    }},

    // Mosaic court
    {4188,39388,-415,EastPavement,{TEXT("Mosaic mason"),TEXT("Mosaísta")}, { // check the bedding joint
        {TEXT("Don’t lean on that edge. The bedding’s still soft."),TEXT("Não se apoie nessa borda. A argamassa ainda está mole.")},
        {TEXT("See the little cubes? Just one row takes all morning."),TEXT("Viu os cubinhos? Uma fileira só leva a manhã inteira.")}
    }},
    {4084,38676,-415,EastPavement,{TEXT("Stone foreman"),TEXT("Mestre de obras")}, { // wait for a freed slab
        {TEXT("We lifted a slab and found a floor beneath the floor."),TEXT("Levantamos uma laje e achamos um piso debaixo do outro.")},
        {TEXT("Keep to the gallery. You can see the old work from there."),TEXT("Fique na galeria. Dali dá pra ver a obra antiga.")}
    }},
    {4353,40366,-415,EastPavement,{TEXT("Lamp tender"),TEXT("Acendedor")}, { // light the gallery
        {TEXT("The broken court is easier by lamplight. Follow the posts."),TEXT("É mais fácil cruzar o pátio em ruínas seguindo as luzes.")},
        {TEXT("I leave a light for the last mason. He forgets the hour."),TEXT("Deixo uma luz pro último pedreiro. Ele perde a hora.")}
    }},

    // Sigma
    {3257,48289,-825,EastSigma,{TEXT("Court steward"),TEXT("Oficial da corte")}, { // prepare petitions
        {TEXT("Wait by the fountain. You’ll hear your name from there."),TEXT("Espere junto à fonte. De lá você ouve chamarem seu nome.")},
        {TEXT("Please keep the petitions out of the spray this time."),TEXT("Por favor, desta vez não molhe as petições.")}
    }},
    {6944,48809,-825,EastSigma,{TEXT("Wedding guest"),TEXT("Convidado")}, { // discuss a marriage gift
        {TEXT("My brother wants to give the couple a pair of peacocks."),TEXT("Meu irmão quer dar um casal de pavões aos noivos.")},
        {TEXT("I said, give them the money and let the birds go home."),TEXT("Eu disse pra dar o dinheiro e deixar as aves em paz.")}
    }},
    {5100,48277,-825,EastSigma,{TEXT("Water carrier"),TEXT("Aguadeiro")}, { // cross to the fountain
        {TEXT("The lions draw a crowd. Easier to pass on the outside."),TEXT("Os leões juntam gente. Por fora é mais fácil passar.")},
        {TEXT("When the court empties, all you hear is water."),TEXT("Quando o pátio esvazia, só se ouve a água.")}
    }},

    // Water garden
    {13205,38204,-932,EastBeds,{TEXT("Rose gardener"),TEXT("Jardinagem")}, { // finish the rose bed
        {TEXT("I cut the spent flowers before the sun gets too high."),TEXT("Corto as flores murchas antes que o sol suba demais.")},
        {TEXT("Go on to the pool. You’ll catch their scent in the shade."),TEXT("Vá até o espelho d’água. Dá pra sentir o perfume na sombra.")}
    }},
    {12371,38188,-932,EastBeds,{TEXT("Garden visitor"),TEXT("Visitante")}, { // rest by the pool
        {TEXT("Listen. The fountain sounds different under the roof."),TEXT("Escute. O som da fonte muda debaixo do telhado.")},
        {TEXT("I come here for the breeze off the water."),TEXT("Venho aqui por causa da brisa que passa pela água.")}
    }},
    {18594,36493,-1360,EastBeds,{TEXT("Fruit carrier"),TEXT("Carregador de frutas")}, { // take pears out by the east gate
        {TEXT("Leave the bruised pears on top. The cook wants those first."),TEXT("Deixe as peras machucadas por cima. A cozinha usa essas primeiro.")},
        {TEXT("One fell on the way here. That one was mine."),TEXT("Uma caiu no caminho. Essa era minha.")}
    }},
    {16699,41314,-1360,EastBeds,{TEXT("Lamp tender"),TEXT("Acendedor")}, { // walk the vine lights
        {TEXT("The vines catch my sleeves every time I pass."),TEXT("As videiras prendem minha manga toda vez que passo.")},
        {TEXT("I keep a hand over the flame until I reach the arcade."),TEXT("Protejo a chama com a mão até chegar à galeria.")}
    }},
    {16429,46547,-1360,EastBeds,{TEXT("Garden watch"),TEXT("Guarda dos jardins")}, { // watch the church way
        {TEXT("Take the covered walk if you’re going to the Nea."),TEXT("Se vai à Nea, siga pela galeria coberta.")},
        {TEXT("At night I know the turn by the sound of water."),TEXT("À noite reconheço a curva pelo som da água.")}
    }},

    // Nea
    {16515,51352,-1500,EastChurch,{TEXT("Worshipper"),TEXT("Fiel")}, { // keep vigil
        {TEXT("I keep a light here for my husband."),TEXT("Mantenho uma luz acesa aqui pelo meu marido.")},
        {TEXT("He liked to stand where he could see the whole dome."),TEXT("Ele gostava de ficar onde dava pra ver a cúpula inteira.")}
    }},
    {16999,50382,-1500,EastChurch,{TEXT("Candle keeper"),TEXT("Encarregado das velas")}, { // tend the candles
        {TEXT("Let the wax set before you move the stand."),TEXT("Espere a cera endurecer antes de mover o suporte.")},
        {TEXT("I save the little ends. The workshop melts them down."),TEXT("Guardo os toquinhos. A oficina derrete tudo.")}
    }},

    // Lower apartments
    {-581,55306,-940,EastChurch,{TEXT("Keeper of keys"),TEXT("Guardião das chaves")}, { // retain the palace keys
        {TEXT("Every key has its own weight. I can tell them in the dark."),TEXT("Cada chave tem seu peso. No escuro eu sei qual é qual.")},
        {TEXT("That fine door is the one that sticks when it rains."),TEXT("Aquela porta bonita é a que emperra quando chove.")}
    }},
    {-636,56886,-940,EastChurch,{TEXT("Clock keeper"),TEXT("Encarregado do relógio")}, { // check the clock
        {TEXT("When the flow slows, my whole morning gets longer."),TEXT("Quando a água corre devagar, minha manhã fica mais longa.")},
        {TEXT("A speck of grit can hold up a whole procession."),TEXT("Um grão de areia pode atrasar uma procissão inteira.")}
    }},
    {1451,53134,-940,EastChurch,{TEXT("Palace guard"),TEXT("Guarda do palácio")}, { // keep the gilded entrance
        {TEXT("The gilding catches even the smallest lamp."),TEXT("Até a luz de uma lamparina se reflete no ouro.")},
        {TEXT("From here I can see who pauses at the threshold."),TEXT("Daqui eu vejo quem para na soleira.")}
    }},

    // Western grove
    {-4873,41578,-154,EastPavement,{TEXT("Mason"),TEXT("Pedreiro")}, { // sort fallen capitals
        {TEXT("Two broken capitals and only one sound corner between them."),TEXT("Dois capitéis quebrados e só uma quina inteira.")},
        {TEXT("See the old cut under the ivy? Someone got here before us."),TEXT("Viu o corte sob a hera? Alguém chegou antes da gente.")}
    }},
    {-5964,46387,-342,EastPavement,{TEXT("Orchard hand"),TEXT("Pomar")}, { // check the fig tree
        {TEXT("A little shade keeps the figs from splitting too soon."),TEXT("Um pouco de sombra evita que os figos rachem cedo demais.")},
        {TEXT("The birds always know which ones are ripe."),TEXT("Os pássaros sempre sabem quais estão maduros.")}
    }},

    // Lower gate
    {637,52173,-940,EastGate,{TEXT("Gate guard"),TEXT("Guarda do portão")}, { // receive the arriving escort
        {TEXT("Look up before you turn. That passage leads to the wall."),TEXT("Olhe pra cima antes de virar. A passagem leva à muralha.")},
        {TEXT("The guard coming down has a better view than I do."),TEXT("Quem desce da ronda enxerga mais longe que eu.")}
    }},

    // Shield yard
    {13969,55812,-1500,EastGate,{TEXT("Guardsman"),TEXT("Soldado")}, { // practice from the west
        {TEXT("Watch the other man’s feet. His shield can lie."),TEXT("Olhe pros pés do outro. O escudo engana.")},
        {TEXT("My first lesson was how to fall. I learned it twice."),TEXT("A primeira lição foi cair. Aprendi duas vezes.")}
    }},
    {14191,56273,-1500,EastGate,{TEXT("Spectator"),TEXT("Espectador")}, { // watch the drill 4
        {TEXT("The one on the left always takes a step too many."),TEXT("O da esquerda sempre dá um passo a mais.")},
        {TEXT("I was going to tell him. Then I saw the size of his arms."),TEXT("Eu ia avisar. Aí vi o tamanho dos braços dele.")}
    }},
    {13741,61811,-2146,EastGate,{TEXT("Guard"),TEXT("Guarda")}, { // guard the sea descent
        {TEXT("The long stair below the galleries leads to the water."),TEXT("A escadaria debaixo das galerias vai até a água.")},
        {TEXT("Watch the light at the arch. The last turn comes quickly."),TEXT("Preste atenção na luz do arco. A última curva vem logo.")}
    }},

    // Sea court
    {6691,61411,-1350,EastWindows,{TEXT("Lamp tender"),TEXT("Acendedor")}, { // light the sea gallery
        {TEXT("The wind off the water takes the flame sideways."),TEXT("O vento do mar dobra a chama pra um lado.")},
        {TEXT("I light this end last. Saves a second trip."),TEXT("Acendo este lado por último. Poupo uma viagem.")}
    }},
    {5125,66555,-1820,EastWindows,{TEXT("Landing clerk"),TEXT("Escrivão do cais")}, { // keep the passenger ledger
        {TEXT("I need the passengers’ names before the boat casts off."),TEXT("Preciso dos nomes dos passageiros antes da partida.")},
        {TEXT("Three men with the same name. All cousins, of course."),TEXT("Três homens com o mesmo nome. Primos, é claro.")}
    }},
    {2657,74497,-2320,EastWindows,{TEXT("Reader"),TEXT("Leitor")}, { // visit the west sea windows
        {TEXT("I meant to read. Then the first sail went by."),TEXT("Eu ia ler. Aí passou a primeira vela.")},
        {TEXT("The harbour looks small enough to hold from up here."),TEXT("Daqui de cima parece que o porto cabe na mão.")}
    }},

    // Porphyra
    {2960,68775,-1820,EastWindows,{TEXT("Chamber guard"),TEXT("Guarda da câmara")}, { // keep the outer door
        {TEXT("You can see the harbour through the sea windows."),TEXT("Dá pra ver o porto pelas janelas voltadas pro mar.")},
        {TEXT("The purple stone looks almost black at this hour."),TEXT("A pedra púrpura parece quase preta a esta hora.")}
    }},
    {3063,69686,-1820,EastWindows,{TEXT("Linen attendant"),TEXT("Rouparia")}, { // bring linen from the rail
        {TEXT("A sea breeze dries the linen. It also carries it away."),TEXT("A brisa do mar seca a roupa. Também leva tudo embora.")},
        {TEXT("We lost a sheet once. It went down like a sail."),TEXT("Perdemos um lençol uma vez. Desceu feito uma vela.")}
    }},

    // Marmara wall
    {22805,65031,-2443,EastWall,{TEXT("Lamp tender"),TEXT("Acendedor")}, { // bring light to the salt tower
        {TEXT("Salt gets into the hinges of every lantern on this wall."),TEXT("O sal entra nas dobradiças de todas as lanternas da muralha.")},
        {TEXT("A drop of oil buys me a quiet round."),TEXT("Uma gota de óleo me rende uma ronda sossegada.")}
    }},
    {37977,53565,-2443,EastWall,{TEXT("Store guard"),TEXT("Guarda do armazém")}, { // watch for the provision boat
        {TEXT("From the tower I can count the oars on a supply boat."),TEXT("Da torre eu conto os remos dos barcos de mantimentos.")},
        {TEXT("One boat of grain means a long shift at the scales."),TEXT("Um barco de trigo dá muito trabalho na balança.")}
    }},

    // Seawall workshops
    {-7658,83688,-3080,EastWall,{TEXT("Mason"),TEXT("Pedreiro")}, { // dress a replacement coping
        {TEXT("That stone needs a slope. Let the rain run off."),TEXT("Essa pedra precisa de um caimento pra chuva escorrer.")},
        {TEXT("I left the old block there so I can match the cut."),TEXT("Deixei o bloco antigo ali pra copiar o corte.")}
    }},
    {19922,66013,-3080,EastWall,{TEXT("Sail inspector"),TEXT("Revisão de velas")}, { // inspect the new sails
        {TEXT("See where the light comes through? Mark that seam."),TEXT("Viu onde passa a luz? Marque essa costura.")},
        {TEXT("The patch has to give a little when the wind fills it."),TEXT("O remendo precisa ceder um pouco quando a vela enche.")}
    }},
    {23018,64293,-3080,EastWall,{TEXT("Rope maker"),TEXT("Cordoeiro")}, { // measure a new hawser
        {TEXT("Leave the long strip clear. I need the full length."),TEXT("Deixe a faixa comprida livre. Preciso do espaço todo.")},
        {TEXT("Pull evenly. A slack strand spoils the twist."),TEXT("Puxe por igual. Um fio frouxo estraga a torção.")}
    }},

    // Rope makers
    {29522,59287,-3090,EastWall,{TEXT("Cord seller"),TEXT("Venda de cordas")}, { // take a turn at selling the cord
        {TEXT("A handspan for a basket. A whole lane for a ship."),TEXT("Um palmo pra um cesto. Uma rua inteira pra um navio.")},
        {TEXT("Take a loose end up to the workshops. They’ll match it."),TEXT("Leve uma ponta até as oficinas. Vão achar uma igual.")}
    }},

    // Workshop row
    {-10526,49864,-50,EastHill,{TEXT("Wheelwright"),TEXT("Fabricante de rodas")}, { // estimate a replacement hub
        {TEXT("The rim is sound. It’s the hub that’s split."),TEXT("O aro está bom. Foi o cubo que rachou.")},
        {TEXT("A wheel that pulls to one side is hard on the donkey."),TEXT("Uma roda que puxa pro lado castiga o burro.")}
    }},
    {-10513,52378,-50,EastHill,{TEXT("Bread seller"),TEXT("Venda de pães")}, { // offer the last round loaves
        {TEXT("The last loaves go to the sail makers below."),TEXT("Os últimos pães vão pra oficina de velas lá embaixo.")},
        {TEXT("They send someone up as soon as they smell the crust."),TEXT("Assim que sentem o cheiro da casca, mandam alguém subir.")}
    }},
    {-10790,52967,-50,EastHill,{TEXT("Weaver"),TEXT("Tecelagem")}, { // check a loose heddle
        {TEXT("One missed thread. There goes half a morning."),TEXT("Um fio fora do lugar. Lá se vai metade da manhã.")},
        {TEXT("Stand at the end of the loom. You’ll see the fault."),TEXT("Fique na ponta do tear. Dali dá pra ver o defeito.")}
    }},
    {-10535,54168,-50,EastHill,{TEXT("Cook"),TEXT("Cozinha")}, { // portion the stew
        {TEXT("You can have another ladle when the wheelwright gets his."),TEXT("Tem mais uma concha depois que o mestre das rodas se servir.")},
        {TEXT("Bread in the bowl first. Then the stew."),TEXT("Primeiro o pão na tigela. Depois o ensopado.")}
    }},

    // Press yards
    {-6518,53123,-582,EastHill,{TEXT("Oil steward"),TEXT("Fiscal do azeite")}, { // measure an oil delivery
        {TEXT("Take your time with that flask. Oil is dear."),TEXT("Vá com calma com esse frasco. O azeite anda caro.")},
        {TEXT("What spills on the bench goes straight into my lamp."),TEXT("O que cai na bancada vai direto pra minha lamparina.")}
    }},
    {-5044,53135,-743,EastHill,{TEXT("Fruit seller"),TEXT("Venda de frutas")}, { // sell the orchard windfalls
        {TEXT("These fell last night. Eat them today."),TEXT("Estas caíram de noite. É pra comer hoje.")},
        {TEXT("Take the little one. That’s the sweetest tree we have."),TEXT("Leve a pequena. É da árvore mais doce que a gente tem.")}
    }},
    {-4577,53975,-743,EastHill,{TEXT("Vine dresser"),TEXT("Cuidador das vinhas")}, { // check the fruit above the vines
        {TEXT("Come down the steps. The grapes are under the leaves."),TEXT("Desça os degraus. As uvas ficam debaixo das folhas.")},
        {TEXT("The basket stays in the shade till we sort the bunches."),TEXT("O cesto fica na sombra até a gente separar os cachos.")}
    }},

    // Sailmakers
    {-7436,60959,-1110,EastHill,{TEXT("Sail maker"),TEXT("Fabricante de velas")}, { // measure cloth for the long seam
        {TEXT("I can sew this seam by touch. I’d still like more light."),TEXT("Costuro isto só pelo tato. Mesmo assim, queria mais luz.")},
        {TEXT("Keep the cloth off the stones. The grit gets in the fold."),TEXT("Não deixe o pano no chão. A areia entra na dobra.")}
    }},
    {-6200,60701,-1110,EastHill,{TEXT("Dyer"),TEXT("Tinturaria")}, { // watch a dyepot cool
        {TEXT("Let that pot cool before you put your hands near it."),TEXT("Deixe o tacho esfriar antes de chegar perto.")},
        {TEXT("The colour changes again as the cloth dries."),TEXT("A cor muda de novo quando o pano seca.")}
    }},
    {-9482,61669,-931,EastHill,{TEXT("Lamp tender"),TEXT("Acendedor")}, { // light the sail loft
        {TEXT("I carry the lamp the long way round the sailcloth."),TEXT("Dou a volta com a lamparina pra evitar o pano.")},
        {TEXT("One spark and the whole row would be out here with jars."),TEXT("Uma faísca e a rua inteira vem correndo com jarros.")}
    }},

    // Nineteen Couches
    {-8541,32908,20,EastFeast,{TEXT("Banquet cook"),TEXT("Cozinha do salão")}, { // receive dishes at the west hatch
        {TEXT("Dishes come in at this hatch. There’s a door one bay over."),TEXT("Os pratos passam por aqui. A porta fica no vão ao lado.")},
        {TEXT("Please tell them these have to go back to the kitchens hot."),TEXT("Avise que esses pratos têm que voltar quentes pra cozinha.")}
    }},
    {-7694,33961,20,EastFeast,{TEXT("Hall steward"),TEXT("Oficial do salão")}, { // inspect the purple carriers
        {TEXT("When the fruit comes in, look up at those three rings."),TEXT("Quando a fruta chegar, repare nas três argolas lá em cima.")},
        {TEXT("A silver dish that heavy takes more than two hands."),TEXT("Uma travessa de prata dessas pede mais de duas mãos.")}
    }},
    {-8193,30636,20,EastFeast,{TEXT("Hall sweeper"),TEXT("Limpeza do salão")}, { // brush the spare banquet bay
        {TEXT("Nineteen places to sweep and nobody’s eaten yet."),TEXT("Dezenove lugares pra varrer e ninguém comeu ainda.")},
        {TEXT("I always find the lost buttons under the benches."),TEXT("Sempre acho os botões perdidos debaixo dos bancos.")}
    }},
    {-6368,32488,20,EastFeast,{TEXT("Wine carrier"),TEXT("Serviço do vinho")}, { // carry wine between the tables
        {TEXT("Give me room to turn. The jug’s still full."),TEXT("Preciso de espaço pra virar. O jarro ainda está cheio.")},
        {TEXT("My way back is quicker than my way in."),TEXT("Na volta ando muito mais depressa.")}
    }},
    {-6363,27132,20,EastFeast,{TEXT("Hall attendant"),TEXT("Serviço do salão")}, { // lay linen at the front tables
        {TEXT("I set the first tables before they open the doors."),TEXT("Arrumo as primeiras mesas antes de abrirem as portas.")},
        {TEXT("Somebody’s been eating grapes over my clean linen."),TEXT("Alguém andou comendo uvas em cima da toalha limpa.")}
    }},
    {-6857,33335,20,EastFeast,{TEXT("Lamp tender"),TEXT("Acendedor")}, { // keep the banquet lamps
        {TEXT("I light the far end first and work towards the door."),TEXT("Começo lá no fundo e venho acendendo as luzes até a porta.")},
        {TEXT("It takes longer to put them all out."),TEXT("Apagar todas as luzes dá mais trabalho.")}
    }},

    // Bread lane
    {4276,26241,18,EastHearth,{TEXT("Basket carrier"),TEXT("Cestos")}, { // bring wrapped rations from the bakehouse
        {TEXT("Leave me one hand free for the cloth. The loaves are still hot."),TEXT("Deixa uma mão livre pro pano. Os pães ainda estão quentes.")},
        {TEXT("See the ear of wheat across the road? That’s my stop."),TEXT("Viu a espiga do outro lado da rua? É lá que eu entrego.")}
    }},
    {4048,28156,18,EastHearth,{TEXT("Wine carrier"),TEXT("Vinho")}, { // take wine to the stair
        {TEXT("Who put the supper room at the top of those stairs?"),TEXT("Quem foi que pôs a sala da ceia lá no alto da escada?")},
        {TEXT("On the way down the jars weigh next to nothing."),TEXT("Na descida, os jarros quase não pesam.")}
    }},
    {3251,26690,18,EastHearth,{TEXT("Water carrier"),TEXT("Água")}, { // fetch water from the cart
        {TEXT("A little water for the dough. A whole jug for the baker."),TEXT("Um pouco de água pra massa. Uma jarra inteira pro padeiro.")},
        {TEXT("Take a turn by the oven and you’ll see why."),TEXT("Fica um pouco perto do forno que você vai entender.")}
    }},
    {4359,28269,18,EastHearth,{TEXT("Bread counter"),TEXT("Balcão de pães")}, { // divide bread by the stair
        {TEXT("Three for the stair. Two for the guard who missed the bell."),TEXT("Três pra levar lá em cima. Dois pro guarda que perdeu o toque.")},
        {TEXT("I put the split ones aside for the broth."),TEXT("Separo os rachados pra pôr no caldo.")}
    }},
    {4461,28004,18,EastHearth,{TEXT("Supper list"),TEXT("Conta da ceia")}, { // weigh a portion for the table
        {TEXT("Mine has a good crust. Feel how light it is."),TEXT("O meu tem uma casca boa. Sente como é leve.")},
        {TEXT("My sister wants the end piece. She always does."),TEXT("Minha irmã quer a ponta. Como sempre.")}
    }},
    {2799,26829,18,EastHearth,{TEXT("Firewood"),TEXT("Lenha")}, { // inspect the fuel stack
        {TEXT("The dry wood’s on top. Listen to the sound it makes."),TEXT("A lenha seca fica em cima. Ouve o som que ela faz.")},
        {TEXT("I’d trade half that cart for a dry roof in winter."),TEXT("No inverno eu trocava meia carroça por um teto sem goteira.")}
    }},
    {3039,27884,18,EastHearth,{TEXT("Supper guest"),TEXT("Convidado")}, { // save a place at supper
        {TEXT("I’m saving the window seat. You can hear the whole street."),TEXT("Guardei o lugar da janela. Dá pra ouvir a rua inteira.")},
        {TEXT("That’s how I know when the bread is ready."),TEXT("É assim que eu sei quando o pão fica pronto.")}
    }},
    {3174,27888,18,EastHearth,{TEXT("On the steps"),TEXT("Na escada")}, { // ask after the evening loaf
        {TEXT("He says he saved me a seat. Last time it was a sack."),TEXT("Ele disse que guardou um lugar pra mim. Da outra vez era um saco.")},
        {TEXT("If he comes up with the bread, I’ll forgive him."),TEXT("Se ele subir com o pão, eu perdoo.")}
    }},
};

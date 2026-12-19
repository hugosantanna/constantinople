# The Last Lamp · A última lamparina

An optional visit after [A hand’s breadth](ChronicleLoom.md). The household keeps the mended band. The roller in the street carries a sample. Let someone see the sample you choose, then hear what they noticed at the house. Their small favour changes the journal. Nobody recovers a lost day’s pay, summons a ship or learns Thekla’s fate through a piece of cloth.

Uma visita opcional depois de [Um palmo de pano](ChronicleLoom.md). A fita consertada fica com quem precisava dela. O rolo do tear da rua exibe uma amostra. Escolha o que a visita vai ver e depois ouça o que ela reparou na casa. O favor fica registrado no diário. Ninguém recupera a paga do dia perdido, faz um navio voltar ou descobre o paradeiro de Tecla por causa de uma fita.

## Two visits · Duas visitas

1. Finish a band. The last thread on the **original** stays pale (`match`) or red (`sign`). Leave the household sample on the roller or hang your own pattern. Editing alone leaves the roller unchanged.
2. Read the journal. At dusk or night ask Irene in the yard or call up to Zoe at the well. **Wait** leaves the invitation open. **Show** remembers the current display. You can change the cloth afterwards.
3. At dawn or by day find Anna at the bakery or Leon by the stalls. Ask about last night and choose one favour. Use **L** in the street to change the light. There is no real-time deadline.

1. Termine a fita. O último fio da peça **original** fica claro (`match`) ou vermelho (`sign`). Deixe a amostra da casa no rolo ou pendure seu próprio desenho. Só editar não altera o que está no rolo.
2. Consulte o diário. Ao entardecer ou à noite procure Irene no pátio ou chame Zoé no poço. **Esperar** mantém o convite em aberto. **Mostrar** registra a amostra que está no rolo. Depois você pode trocar o pano.
3. Ao amanhecer ou de dia procure Ana na padaria ou Leão nas barracas. Pergunte como foi a noite e escolha um favor. Use **L** na rua para mudar a hora. Não há prazo em tempo real.

The two conversations use the existing stops. The visit between them happens offstage. The second speaker can describe both the sample on the roller and the band's use back at the house. A custom red dye never gives an unsigned original a signature.

As conversas acontecem nos pontos já conhecidos. A visita entre uma e outra fica fora de cena. A segunda pessoa pode falar do que viu no rolo e do uso da fita na casa. Tingir a amostra de vermelho não acrescenta uma assinatura à fita original.

<details>
<summary>Seven scenes and the two favours in each · Sete cenas e os dois favores de cada uma</summary>

| Letter · Carta | Evening → morning | What changes | O que muda |
| --- | --- | --- | --- |
| `wake` | Irene → Leon | Take a watch while she sleeps or bring two stools and sit with her. | Leão fica de vigia enquanto Irene dorme ou leva dois bancos para fazer companhia. |
| `supper` | Irene → Anna | Score one loaf three ways or put a third roll aside for a stranger. | Ana divide o pão em três ou guarda um pãozinho para quem chegar com fome. |
| `mornings` | Zoe → Anna | Bring both women downstairs together or keep a warm share for Zoe. | Ana chama as duas para comer juntas ou deixa uma parte quente para Zoé. |
| `seven` | Zoe → Leon | Give up the market bench or brace a plank across two stools. | Leão cede o banco das barracas ou amarra uma tábua sobre dois bancos. |
| `threshold` | Irene → Leon | Call once for Eudokia or leave the bundle at the window. | Leão chama Eudócia uma só vez ou deixa o embrulho na janela. |
| `chorus` | Irene → Anna | Let a mule laugh the moon back into the sky or let another moon rise out of the well. | Uma risada da mula devolve a lua ao céu ou outra lua aparece no poço. |
| `third` | Zoe → Leon | Tie the footboard at Eudokia’s height or let it travel between all the stools. | Leão amarra o apoio à altura de Eudócia ou faz um que possa passar de banco em banco. |

For instance, after `third`, hang your pattern with a red end on the original. Leon reports what Eudokia asked him.

> She traced your work with a finger. Back home she tugged the red end on her stool. “Can you make room for my feet as well?”

> Ela seguiu seu desenho com o dedo. Em casa puxou a ponta vermelha no banco. “Será que dá para arrumar lugar para os meus pés também?”

With the household sample and a pale repair he first notices a toe trying to reach the floor. A mark gives the wearer a way to make the request herself. Either way she can choose the height.

Com a amostra da casa e a emenda clara, Leão repara na ponta do pé tentando alcançar o chão. A marca dá a Eudócia um jeito de fazer o pedido. Nos dois casos ela pode escolher a altura.

</details>

## Staging · Marcação

| Site → actor | Entry gesture | Framing · Enquadramento |
| --- | --- | --- |
| `irene → irene` | `inspect` | Weaver’s yard. Keep both hands in view. Pátio da tecelã, mãos à vista. |
| `well → zoe` | `point` | Keep the gallery lens and rail. Use the street stop for the player. Varanda e parapeito no enquadramento, visitante na rua. |
| `anna → anna` | `interact` | Bakery door. On `round` and `warm` use `show_loaf` with `loaf`. Porta da padaria. Ana ergue o pão só nessas duas respostas. |
| `leon → leon` | `talk` | Market stalls. Keep hands empty. Barracas do mercado, mãos livres. |

[Source lines and blocking](../Chronicle/Story/households.mjs) carry ordinary `talk`, `inspect`, `interact` and `point` takes. The two loaf cues use the regular item socket. Pass the full localized line to the existing [delivery reader](../Chronicle/Engine/delivery.mjs). No new gestures, root movement, hard-coded mouth times, special props, or borrowed footage are required. Leave the two shutters, gate, stool and bundle to the telling.

As [falas e a marcação](../Chronicle/Story/households.mjs) usam os gestos do elenco atual. As duas falas com pão usam o encaixe habitual da mão. Passe a fala inteira no idioma escolhido para [o sistema de leitura](../Chronicle/Engine/delivery.mjs). O portão, as janelas, o banco e o embrulho aparecem na lembrança de quem fala.

## Binding

- Keep one `new Households(c.band, saved?.household)` per campaign. Persist `household: h.serialize()` alongside the band. It starts as `null`. An accepted invitation stores `{ v: 1, ending, mark, display, choice: null }`. The morning reply adds the chosen favour ID in place of `null`. All legal receipts fit in 100 bytes. No text, actor positions, timers, assets, inventory changes, coins or XP belong in the receipt.
- `h.describe(c.hour)` returns `null` until a repair is finished and the frame is available. A later courier run pauses the side story. Keep its receipt. The journal can display `title`, `section`, `objective`, `evidence`, optional `hint` and a map link to `target` if present. `phase` is `invite`, `morning` or `done`. The last has a permanent `outcome` and no target.
- Keep the usual **E** actions. Add `action` as an optional conversation button only if `available` and `target` matches the speaker. Open `h.talk(site.id,c.hour)`. Route `household.` nodes to `h.choose(node,id,c.hour)`. On success persist, show `dialogue` and let the player exit. The success flag `household: true` keeps the original chapter ending closed. The journal effects only describe the two decisions. `wait` leaves no receipt. Reopen on a stale choice and keep the previous visit when the hour, speaker or installation changes.
- An invalid optional receipt sets `h.damaged` and resets only the invitation. The mark and ending must match the repaired band. The *current* display can differ. The visitor remembers whether the work was the household’s (`band`) or the player’s (`draft`), including an explicitly hung copy with identical colours. Exiting a conversation before choosing retains the current stage.

## Evidence and limits · Fontes e limites

- **B** · [Konstantinos Chryssogelos, 2024](https://www.cambridge.org/core/journals/byzantine-and-modern-greek-studies/article/marriage-comedy-and-the-patristic-tradition-in-the-first-ptochoprodromic-poem/3F1E5737434F62A8BC841A1674DAB234) discusses a comic poem addressed to John II Komnenos, preserved in a later manuscript. The locked cupboard, bread and dining-room door around lines 216–17 and 249 give us a period literary comparison for making household access part of a joke. The satirical household is poor evidence for ordinary family relations. O armário, o pão e a porta servem de paralelo literário. A sátira não estabelece como uma família comum recebia visitas.
- **C** · [Exploring the Byzantine World, household equipment](https://exploringbyzantium.gr/EKBMM/Page?id=44&lang=en&level=2&name=ypomeleti&sub=552) describes low seats, long benches, textile coverings and oil lighting. The [Acropolis Museum](https://www.theacropolismuseum.gr/en/exhibits/illuminating-17-centuries) describes lamps found in Athens, including a raised cup form in the Middle Byzantine period. These comparisons guide the props. They cannot identify a particular household’s equipment in Constantinople. Os bancos, tecidos e meios de iluminação têm paralelos. Os achados de Atenas não identificam os objetos de uma casa de Constantinopla.
- **D** · All seven visits, the roller custom, signatures, favours, mule story and household relationships are original fiction. The loom placement comes from the project’s [street model](ChronicleLoom.md). [The Third Knock](ChronicleKnock.md) gives the separate historical context for Thebes. As visitas, os sinais no pano, os favores, a história da mula e as relações entre as personagens são criações para o jogo. Manter em aberto o destino de Tecla.

## Checks

From `Constantinople1150/Chronicle` run `node --test Tests/households.test.mjs`. The [tests](../Chronicle/Tests/households.test.mjs) use the real repair, daylight changes and the prepared cast when available. They cover all 56 routes, swapping the display after the invitation, pausing for a letter, restoring both phases, stale choices, foreign receipts and both languages. They also exercise real speech timing. Script checks alone do not establish that the host displays a scene correctly.

For a quick playthrough open `/?practice=loom&ending=supper`. This rehearsal leaves the three save slots alone. The journal and the people you visit offer ways to wait for the right hour.

Use `python Tools/band_journey.py --preview --ending supper --visit --mark match --lang pt --width 390 --height 844` for the repair, an evening with Irene and a morning with Anna in a narrow window. The test declines once, returns and accepts, restores the household sample before dawn and checks that Anna still recalls the player's work. The captures include both replies and the last journal destination.

Use `python Tools/knock_journey.py --only split --lamp --require-gallery --require-watch --captures` to enter the same thread from the bakery across four letters in each language. English and Portuguese take opposite paths at the seam, display, morning choice and wait controls. Reload after the evening and again after the morning. Verify the recipient, the journal, the original payment ledger and access to sparring, provisions and further neighbourhood letters.

# The Third Knock · A terceira batida

Development chapter following [The Overturned Table](ChronicleTable.md). A blue edge appears on Irene’s sill. In Thebes her sister always finished a mend with an impatient long stitch. Someone has picked that stitch out.

**EN** · Return to Irene in the yard. Hear the letter if you wish. Choose the traveller under the Milion or Zoe at the well. Decide what to carry past the buyer’s watchers. Leave your answer with the recipient. If you lose the note, turn back to Irene. She can dictate it again. For an untimed choice, ask for a public reading. The reader gets your fee and a whole yard can hear the message.

**PT-BR** · Volte a Irene no pátio. Se quiser, peça que leia a carta. Procure o viajante no Milion ou Zoé no poço. Escolha o que levar ao passar pelos vigias do comprador. Deixe sua resposta com quem recebeu a carta. Se perder o bilhete, volte a Irene. Ela pode ditar outro. Para jogar sem pressa, peça uma leitura em voz alta. O leitor fica com sua paga e o pátio inteiro pode ouvir o recado.

<details>
<summary>Story and outcomes · Spoilers</summary>

1. A woman who claims to have held Thekla’s sleeve on the morning of the raid asks what she kept. Let Eudokia identify the missing stitch herself or ask other people to remember her. The more people see it, the less it can prove.
2. The buyer’s clerk will trade Eudokia a seat at a loom for six addresses. One belongs to Irene. Zoe suspects the seat is hers. Give Eudokia time to think or find out who else was offered the same bargain.
3. Who gave the third knock? Thekla knocked twice on her way home. Irene always answered from inside before lifting the latch. Eudokia asks to hear that answer. The choice now belongs to the people who stayed.

| Last recipient | Keep | Share |
| --- | --- | --- |
| Traveller | `wake` · the answer sails, Eudokia waits outside | `supper` · the ship goes without a letter, two women set out a third bowl |
| Zoe | `mornings` · share Zoe’s time and pay | `seven` · split the order seven ways, the buyer knows who joined |
| Public reader | `threshold` · draw a queue, save the knock until the last person leaves | `chorus` · half the square joins in, the family needs a new signal |

A seventh ending, `third`, takes work. In the first two letters let both the traveller and Zoe hear a message, and choose at least one private **keep** after an actual delivery. A relay can reach the second listener. A public reading cannot establish that a particular witness saw the seam in private. Carry the third letter to either listener. They can send both marks and make room for Eudokia at a day’s cost to the women. Even here the place and fate of Thekla remain open.

The previous choice matters. Maria can carry the oral message after the two cords, bakery or water carrier settlements. Petros can after either paid escort. Leon can after bringing oil to the two witnesses. If Maria lost her work, she is unavailable. Only the player who let Leon rest at the quay can then ask him to help. Every ending remains possible with no helper.

</details>

<details>
<summary>Como ouvir os dois lados · Com revelações</summary>

A primeira carta pergunta o que ficou na mão de Eudócia quando levaram Tecla. A segunda oferece a Eudócia um lugar no tear em troca de seis endereços. Na terceira, as duas batidas de Tecla esperam uma resposta de dentro de casa.

Para abrir uma sétima saída, faça o viajante e Zoé ouvirem pelo menos um recado cada um nas duas primeiras cartas. Um ajudante pode avisar o outro lado. Em pelo menos uma entrega, guarde a resposta entre duas pessoas. A leitura no pátio tem outras consequências. Na terceira entrega, leve a carta a Zoé ou ao viajante. As mulheres podem abrir mão da paga de um dia para acolher Eudócia e mandar as duas marcas ao cais. Nenhum desfecho confirma o destino de Tecla.

Depois, procure Irene se quiser levar uma carta da vizinhança. Essas entregas não pagam moedas nem dão experiência. O diário conserva as três decisões e o recado mais recente.

</details>

## Evidence and invention

Use the [project evidence scale](../../PROJECT_SCOPE.md). Sources checked 19 December 2026.

- **B** · The [Museum of Thebes](https://www.mthv.gr/en/permanent-exhibition/middle-byzantine-period/) describes the transfer of silk specialists to Sicily after the Norman seizure of Thebes in 1147. [Gang Wu, notes 7–8 and 64–65](https://www.cambridge.org/core/journals/byzantine-and-modern-greek-studies/article/metropolitan-and-the-theban-silk-industry-a-hypothetical-reconstruction/F7205EBA0C17B7A82634034FFA74E1B8) distinguishes Tzetzes’ 1148 praise of Theban weaving from Niketas Choniates’ later account of the women taken. No witness in these sources identifies the family in our story.
- **C** · The letter of Theophylact of Ohrid to Niketas the deacon, Gautier II no. 84, shows a sensitive request entrusted to intermediaries in the earlier Komnenian world. See [Bojana Krsmanović and Darko Todorović, pp. 91–92](https://visanu.rs/wp-content/uploads/GLASOVI-SLIKE.pdf#page=95). This is elite intercession. For an explicit comparison with a bearer adding a spoken message, [Dimiter Angelov, *The Byzantine Hellene*, p. 6](https://assets.cambridge.org/97811084/80710/excerpt/9781108480710_excerpt.pdf#page=6) discusses the **thirteenth-century** letters of Theodore II Laskaris. The split between two street recipients is ours.
- **C** · [M. Polychronaki, Museum of Byzantine Culture, pp. 73–74](https://www.mbp.gr/wp-content/uploads/2022/09/MBP_12.pdf#page=75) describes folding a document and threading cord through holes to attach a seal. The author suggests a possible connection between anonymous seals and public scribes. These examples are late Byzantine. Our slip borrows the fold and pierced attachment. Its yellow keeper, size, absent seal and hired reader are **D**.
- **D** · Eudokia, the missing stitch, three watchers, payments, timing, bouts of pursuit, collective bargaining, six neighbourhood errands and all addresses are invented. The buyer’s men have no stated legal authority. No claim is made about a postal service, a usual tariff, the literacy of a whole trade or the exact location of any historical workshop. The dock and the voyage stay offstage.

## Bindings and checks

[Story/knock.mjs](../Chronicle/Story/knock.mjs) owns the chapter. [knock-letters.mjs](../Chronicle/Story/knock-letters.mjs) keeps the in-person reply, spoken closing, journal consequence and later letter separate. [knock-data.mjs](../Chronicle/Story/knock-data.mjs) selects prompts and cues. Use named IDs for voices and stops. The walk to the well ends below the gallery.

- Construct `new Knock({ table, sites, saved })`. Until the table settles, `describe()` and `talk(id)` return null. Give the chapter first refusal before older dialogue. `target` is empty during a run and after closure. Only Irene offers a new round. Keep the other characters’ services and earlier bargains accessible.
- Send `knock.*` lines to `choose(line.node, id)`. A successful result carries `next`, `challenge`, `dialogue`, `events`, `effects` and `outcome`. A closing line with no choices is spoken where the letter arrives, even when the next objective has moved back to Irene. Let `echo(id)` fill idle responses at the well and the Milion.
- Start a street attempt when the result includes a challenge. For rehearsal, [makeDispatch(seed, to, plan, helper, round)](../Chronicle/Story/knock-route.mjs) gives the same three gates without a campaign. Fractions refer to path length, the phase is a fraction of a cycle, the side is a sign. `plain` gives 0.55 seconds of extra grace, `relay` gives 0.20 seconds and one false packet, `decoy` gives two false packets. Every score contains pause, cross and echo in cyclic order. Changing the loadout preserves the path and timing.
- Call `resolve('clean' | 'crowd' | 'guard' | 'lost' | 'withdraw')` once. The first three enable the destination’s reply. The other two return to Irene without paying out. A save during `courier` restores the preceding choice. Arrival, loss, reply and interrupted approaches can all resume without an actor reference or street coordinates.
- Each settled story letter grants 16, 16 or 22 XP in order, plus 2 for a clean arrival. Carried letters pay 1, 1 and 2 coins. At a public reading the fee goes to the reader. The campaign’s three `district.knock.` receipts identify the prior table and quay, round, route, plan, arrival and decision. Only accepting a reply writes a receipt. A restored ledger must agree with its decisions. No script text or helper identity is taken from saved data.
- After closure the player may carry six rotating neighbourhood letters with twelve possible replies. Only the current round, last neighbourhood reply and three paid letters persist. `repeat` means the paid block is complete, `complete` means the player is between rounds. The paid `outcome` stays intact during extra rounds. No further claims accumulate.

From `Constantinople1150/Chronicle`, run `node --test Tests/knock.test.mjs`. All eleven standalone checks passed, including 216 distinct pairs of English and Brazilian Portuguese lines, reload during each loadout, failed payments, corrupted branches, every ending and eighteen extra rounds. The prepared district yielded paths of 67.17 m to the Milion and 55.57 m to the well. The ground check skips when the district is absent. These checks exercise the chapter and route geometry. They do not render the actors, simulate patrols or verify a packaged build.
